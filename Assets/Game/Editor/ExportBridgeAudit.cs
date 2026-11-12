using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;
using Debug = UnityEngine.Debug;

namespace Dorogomilovo.Editor
{
    // EXPORT-060: fixture-only evidence. This never builds a player or saves a main scene.
    public static class ExportBridgeAudit
    {
        const string Fixtures = "Assets/ExportBridgeAudit/Fixtures/";
        const string Generated = "Assets/ExportBridgeAudit/Generated/";
        const string Evidence = "Evidence/ExportBridgeAudit/";

        [Serializable] public sealed class Identity
        {
            public string name, type, assetPath, guid;
            public long localFileId;
            public bool valid;
        }
        [Serializable] public sealed class TextureReceipt
        {
            public string property, format, graphicsFormat;
            public Identity identity;
            public int width, height;
            public bool readable;
            public Vector2 scale, offset;
        }
        [Serializable] public sealed class FloatReceipt { public string property; public float value; }
        [Serializable] public sealed class ColorReceipt { public string property; public Color value; }
        [Serializable] public sealed class FixtureProfileMetadata
        {
            public float metal_roughness = .3f, glass_alpha = .28f;
        }
        [Serializable] public sealed class GltfMaterialMetadata
        {
            public string name, alphaMode;
            public bool doubleSided;
            public GltfPbrMetadata pbrMetallicRoughness;
        }
        [Serializable] public sealed class GltfPbrMetadata
        {
            public float[] baseColorFactor;
            public float roughnessFactor;
        }
        [Serializable] public sealed class GltfFixtureMetadata { public GltfMaterialMetadata[] materials; }
        [Serializable] public sealed class ExplicitProfileReceipt
        {
            public float metalRoughness, glassAlpha, glassRoughness;
            public bool metalDoubleSided, glassDoubleSided, brickDoubleSided;
            public string metadataSource, materialSource, missingMetadataFallback;
        }
        [Serializable] public sealed class MaterialReceipt
        {
            public Identity identity;
            public string shader, renderType;
            public bool shaderSupported;
            public int renderQueue;
            public string[] keywords;
            public TextureReceipt[] textures;
            public FloatReceipt[] properties;
            public ColorReceipt[] colors;
        }
        [Serializable] public sealed class MeshReceipt
        {
            public string objectName, hierarchyPath;
            public Identity mesh;
            public Vector3 worldCenter, worldSize, sourceCenter, sourceSize, localPosition, localScale;
            public Quaternion localRotation;
            public int vertices, triangles, uvCount, normalCount, tangentCount;
            public bool readable;
            public MaterialReceipt[] materials;
        }
        [Serializable] public sealed class StabilityReceipt
        {
            public string wrapperPath, error;
            public bool mainIdentityStable, meshIdentityStable, wrapperMainReferenceValid, wrapperMeshReferenceValid;
            public Identity mainBefore, mainAfter, meshBefore, meshAfter, referencedMain, referencedMesh;
            public Identity[] subassetsBefore, subassetsAfter;
            public Vector3 wrapperFrameSourceCenter, wrapperBrickSourceSize;
            public bool wrapperUpdatedFrameShiftPass, wrapperUpdatedBrickThicknessPass;
        }
        [Serializable] public sealed class CandidateReceipt
        {
            public string candidate, fixturePath, sourceSha256, importer, status, error, screenshot;
            public double importSeconds, totalSeconds;
            public long editorPeakWorkingSetBytes, editorPrivateMemoryBytes;
            public long unityAllocatedMemoryBytes = -1, unityReservedMemoryBytes = -1, unityMonoUsedBytes = -1, unityMonoHeapBytes = -1;
            public string editorPeakWorkingSetStatus, editorPrivateMemoryStatus, unityMemoryStatus, memoryMeasurementScope, materialProfile;
            public ExplicitProfileReceipt explicitProfile;
            public string[] importMessages;
            public bool imported, axisMetresPass, wallDimensionsPass, sharedFrameMesh;
            public Vector3 axisX, axisY, axisZ, brickBoundsSize;
            public int rendererCount, distinctMeshCount;
            public MeshReceipt[] objects;
            public StabilityReceipt stability;
            public bool updatedFrameShiftPass, updatedBrickThicknessPass, updatedMetalRoughnessPass;
            public float measuredMetalRoughness;
            public string renderStatus;
        }
        [Serializable] public sealed class AuditReceipt
        {
            public string task = "EXPORT-060", mode, fixtureSourcePath, fixtureSourceSha256, unityVersion, limits;
            public string graphicsBefore, graphicsAfter, qualityBefore, qualityAfter;
            public bool settingsReferencesRestored;
            public CandidateReceipt[] candidates;
        }
        struct Basis
        {
            public Vector3 origin, x, y, z;
            public bool valid;
            public Vector3 Point(Vector3 p) => origin + x * p.x + y * p.y + z * p.z;
            public Vector3 ToSource(Vector3 p)
            {
                var d = p - origin;
                return new Vector3(Vector3.Dot(d, x.normalized), Vector3.Dot(d, y.normalized), Vector3.Dot(d, z.normalized));
            }
        }

        public static void Run() => Execute(false);
        public static void RunUpdated() => Execute(true);

        static void Execute(bool updated)
        {
            Directory.CreateDirectory(Evidence);
            Directory.CreateDirectory(Generated);
            var baselinePath = Evidence + "import-report.json";
            AuditReceipt baseline = null;
            if (updated)
            {
                if (!File.Exists(baselinePath)) throw new Exception("Run the v1 fixture audit before RunUpdated");
                baseline = JsonUtility.FromJson<AuditReceipt>(File.ReadAllText(baselinePath));
            }
            var graphics = GraphicsSettings.defaultRenderPipeline;
            var quality = QualitySettings.renderPipeline;
            var oldActive = SceneManager.GetActiveScene();
            if (Application.isBatchMode && string.IsNullOrEmpty(oldActive.path))
            {
                // Batch startup owns this untitled scene. Save an empty audit scratch,
                // so later additive scenes cannot touch or save a production scene.
                oldActive = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                if (!EditorSceneManager.SaveScene(oldActive, Generated + "BatchScratch.unity"))
                    throw new Exception("Cannot create isolated batch scratch scene");
            }
            var report = new AuditReceipt
            {
                mode = updated ? "changed_v2_against_saved_v1" : "v1_and_unchanged_force_reimport",
                fixtureSourcePath = Evidence + "fixture-source.json",
                unityVersion = Application.unityVersion,
                graphicsBefore = AssetDatabase.GetAssetPath(graphics),
                qualityBefore = AssetDatabase.GetAssetPath(quality),
                limits = "Synthetic fixture only. Measured axes are independent per importer. Editor images do not establish Player shader-variant readiness. Unchanged reimport is not changed-source proof. RunUpdated reuses v1 prefabs; it never recreates them before checking."
            };
            var cases = new List<CandidateReceipt>();
            try
            {
                if (File.Exists(report.fixtureSourcePath)) report.fixtureSourceSha256 = Hash(report.fixtureSourcePath);
                foreach (string extension in new[] { "fbx", "glb", "blend" })
                {
                    var previous = baseline?.candidates?.FirstOrDefault(c => c.candidate == extension);
                    cases.Add(TestCandidate(extension, updated, previous));
                }
            }
            finally
            {
                if (oldActive.IsValid() && oldActive.isLoaded) SceneManager.SetActiveScene(oldActive);
                // Do not modify these if no temporary override was needed.
                if (GraphicsSettings.defaultRenderPipeline != graphics) GraphicsSettings.defaultRenderPipeline = graphics;
                if (QualitySettings.renderPipeline != quality) QualitySettings.renderPipeline = quality;
                report.graphicsAfter = AssetDatabase.GetAssetPath(GraphicsSettings.defaultRenderPipeline);
                report.qualityAfter = AssetDatabase.GetAssetPath(QualitySettings.renderPipeline);
                report.settingsReferencesRestored = GraphicsSettings.defaultRenderPipeline == graphics && QualitySettings.renderPipeline == quality;
                report.candidates = cases.ToArray();
                File.WriteAllText(Evidence + (updated ? "import-report-updated.json" : "import-report.json"), JsonUtility.ToJson(report, true));
            }
            Debug.Log("EXPORT_BRIDGE_AUDIT_FINISHED " + string.Join("; ", cases.Select(c => c.candidate + "=" + c.status)));
        }

        static CandidateReceipt TestCandidate(string extension, bool updated, CandidateReceipt baseline)
        {
            var result = new CandidateReceipt { candidate = extension, fixturePath = Fixtures + "Audit." + extension, status = "not_run", renderStatus = "not_run" };
            var messages = new List<string>();
            Application.LogCallback capture = (condition, trace, kind) =>
            {
                if (kind == LogType.Error || kind == LogType.Exception || kind == LogType.Assert || kind == LogType.Warning)
                    messages.Add(kind + ": " + condition);
            };
            var total = Stopwatch.StartNew();
            var activeBefore = SceneManager.GetActiveScene();
            Scene temporary = default;
            Application.logMessageReceived += capture;
            try
            {
                if (!File.Exists(result.fixturePath)) throw new FileNotFoundException("Missing root-generated fixture", result.fixturePath);
                result.sourceSha256 = Hash(result.fixturePath);
                var watch = Stopwatch.StartNew();
                Import(result.fixturePath);
                ConfigureImporter(result.fixturePath, extension);
                var importer = AssetImporter.GetAtPath(result.fixturePath);
                result.importer = importer ? importer.GetType().FullName : "none";
                if (extension == "glb" && result.importer != "UnityGLTF.GLTFImporter")
                    throw new Exception("GLB was not imported by the installed UnityGLTF importer: " + result.importer);
                var prefab = LoadFixture(result.fixturePath);
                if (extension != "glb")
                {
                    result.materialProfile = "explicit_manifest_brick_metal_glass";
                    result.explicitProfile = ApplyExplicitPbrProfile(result.fixturePath, prefab, extension);
                    prefab = LoadFixture(result.fixturePath);
                }
                else result.materialProfile = "native_automatic_UnityGLTF_PBRGraph";
                watch.Stop(); result.importSeconds = watch.Elapsed.TotalSeconds;
                result.imported = true;
                temporary = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Additive);
                SceneManager.SetActiveScene(temporary);
                var instance = (GameObject)PrefabUtility.InstantiatePrefab(prefab, temporary);
                var renderers = instance.GetComponentsInChildren<MeshRenderer>(true);
                var basis = MeasureBasis(instance, renderers);
                result.axisX = basis.x; result.axisY = basis.y; result.axisZ = basis.z;
                result.axisMetresPass = basis.valid;
                result.objects = renderers.Select(r => DescribeMesh(r, instance.transform, basis)).ToArray();
                result.rendererCount = renderers.Length;
                result.distinctMeshCount = renderers.Select(r => r.GetComponent<MeshFilter>()?.sharedMesh).Where(m => m).Distinct().Count();
                var frameA = Find(renderers, "Frame_A")?.GetComponent<MeshFilter>()?.sharedMesh;
                var frameB = Find(renderers, "Frame_B")?.GetComponent<MeshFilter>()?.sharedMesh;
                result.sharedFrameMesh = frameA && frameB && frameA == frameB;
                result.brickBoundsSize = SourceBounds(renderers.Where(r => r.name.StartsWith("Brick_")), basis).size;
                result.wallDimensionsPass = basis.valid && Near(result.brickBoundsSize.x, 2) && Near(result.brickBoundsSize.y, updated ? .30f : .24f) && Near(result.brickBoundsSize.z, 3);
                result.stability = CheckReferences(result.fixturePath, prefab, instance, extension, updated, baseline);
                if (updated) CheckUpdates(result, baseline);
                // Reimport can replace model-instance children. Render a fresh instance;
                // the measurement receipts above contain values, not live renderer refs.
                if (instance) Object.DestroyImmediate(instance);
                instance = (GameObject)PrefabUtility.InstantiatePrefab(LoadFixture(result.fixturePath), temporary);
                basis = MeasureBasis(instance, instance.GetComponentsInChildren<MeshRenderer>(true));
                try
                {
                    result.screenshot = Evidence + extension + (updated ? "-updated.png" : "-initial.png");
                    RenderFixture(instance, basis, temporary, result.screenshot);
                    result.renderStatus = "captured_visual_review_pending";
                }
                catch (Exception renderError) { result.renderStatus = "failed"; result.error = "Render: " + renderError; }
                bool referencesPass = result.stability.error == null && result.stability.mainIdentityStable && result.stability.meshIdentityStable &&
                    result.stability.wrapperMainReferenceValid && result.stability.wrapperMeshReferenceValid;
                result.status = result.error != null ? "imported_with_render_error" : result.axisMetresPass && result.wallDimensionsPass && referencesPass ? "imported_and_measured" : "imported_with_check_failures";
            }
            catch (Exception error)
            {
                result.status = result.imported ? "partial_failure" : "import_failed";
                result.error = error.ToString();
            }
            finally
            {
                Application.logMessageReceived -= capture;
                if (activeBefore.IsValid() && activeBefore.isLoaded) SceneManager.SetActiveScene(activeBefore);
                if (temporary.IsValid() && temporary.isLoaded) EditorSceneManager.CloseScene(temporary, true);
                total.Stop(); result.totalSeconds = total.Elapsed.TotalSeconds;
                result.editorPeakWorkingSetBytes = -1;
                result.editorPrivateMemoryBytes = -1;
                result.editorPeakWorkingSetStatus = "not_available";
                result.editorPrivateMemoryStatus = "not_available";
                try
                {
                    using (var editorProcess = Process.GetCurrentProcess())
                    {
                        editorProcess.Refresh();
                        if (editorProcess.PeakWorkingSet64 > 0)
                        {
                            result.editorPeakWorkingSetBytes = editorProcess.PeakWorkingSet64;
                            result.editorPeakWorkingSetStatus = "available_whole_editor_session_peak";
                        }
                        if (editorProcess.PrivateMemorySize64 > 0)
                        {
                            result.editorPrivateMemoryBytes = editorProcess.PrivateMemorySize64;
                            result.editorPrivateMemoryStatus = "available_whole_editor_current";
                        }
                    }
                }
                catch (Exception memoryError) { result.editorPrivateMemoryStatus = result.editorPeakWorkingSetStatus = "not_available: " + memoryError.GetType().Name; }
                try
                {
                    result.unityAllocatedMemoryBytes = AvailableBytes(UnityEngine.Profiling.Profiler.GetTotalAllocatedMemoryLong());
                    result.unityReservedMemoryBytes = AvailableBytes(UnityEngine.Profiling.Profiler.GetTotalReservedMemoryLong());
                    result.unityMonoUsedBytes = AvailableBytes(UnityEngine.Profiling.Profiler.GetMonoUsedSizeLong());
                    result.unityMonoHeapBytes = AvailableBytes(UnityEngine.Profiling.Profiler.GetMonoHeapSizeLong());
                    result.unityMemoryStatus = result.unityAllocatedMemoryBytes > 0 ? "available_current_whole_editor" : "not_available";
                }
                catch (Exception memoryError) { result.unityMemoryStatus = "not_available: " + memoryError.GetType().Name; }
                result.memoryMeasurementScope = "Sample after temporary-scene cleanup, whole Editor including caches/assets. Process peak is cumulative across the Editor session. Neither these samples nor zero/unavailable Process counters measure per-importer peak/cost; order and warm caches affect results.";
                result.importMessages = messages.ToArray();
            }
            return result;
        }

        static void Import(string path) => AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceUpdate | ImportAssetOptions.ForceSynchronousImport);
        static GameObject LoadFixture(string path) => AssetDatabase.LoadAssetAtPath<GameObject>(path) ? AssetDatabase.LoadAssetAtPath<GameObject>(path) : throw new Exception("No imported GameObject at " + path);

        static void ConfigureImporter(string path, string extension)
        {
            var importer = AssetImporter.GetAtPath(path);
            if (!importer) throw new Exception("No importer registered for " + path);
            if (importer is ModelImporter model)
            {
                model.isReadable = true;
                model.globalScale = 1;
                model.useFileScale = true;
                model.importCameras = false; model.importLights = false;
                model.importNormals = ModelImporterNormals.Import;
                model.importTangents = ModelImporterTangents.CalculateMikk;
                model.materialImportMode = ModelImporterMaterialImportMode.ImportViaMaterialDescription;
                model.materialLocation = ModelImporterMaterialLocation.InPrefab;
                model.SaveAndReimport();
            }
            else if (extension == "glb")
            {
                var settings = new SerializedObject(importer);
                foreach (string name in new[] { "_readWriteEnabled", "_texturesReadWriteEnabled", "_importMaterials" })
                {
                    var property = settings.FindProperty(name);
                    if (property == null) throw new Exception("Installed GLB importer field changed: " + name);
                    property.boolValue = true;
                }
                settings.FindProperty("_scaleFactor").floatValue = 1;
                settings.FindProperty("_removeEmptyRootObjects").boolValue = false;
                settings.ApplyModifiedPropertiesWithoutUndo(); importer.SaveAndReimport();
            }
        }

        static ExplicitProfileReceipt ApplyExplicitPbrProfile(string path, GameObject prefab, string extension)
        {
            var metadata = new FixtureProfileMetadata();
            string metadataPath = Evidence + "fixture-source.json";
            string metadataText = File.Exists(metadataPath) ? File.ReadAllText(metadataPath) : "{}";
            // FromJsonOverwrite retains v1 defaults for absent fields. Updated values come
            // from fixture metadata, never from the expected-v2 assertions or run mode.
            JsonUtility.FromJsonOverwrite(metadataText, metadata);
            if (metadata.metal_roughness < 0 || metadata.metal_roughness > 1 || metadata.glass_alpha < 0 || metadata.glass_alpha > 1)
                throw new Exception("Fixture PBR metadata is outside normalized ranges");
            var gltf = ReadGltfMaterialMetadata(Fixtures + "Audit.glb");
            GltfMaterialMetadata SourceMaterial(string name) => gltf.materials?.SingleOrDefault(m => m.name == name) ?? throw new Exception("Missing common-source material metadata: " + name);
            var metalSource = SourceMaterial("AuditMetal");
            var glassSource = SourceMaterial("AuditGlass");
            var brickSource = SourceMaterial("Ochre brick");
            var receipt = new ExplicitProfileReceipt
            {
                metalRoughness = metadata.metal_roughness, glassAlpha = metadata.glass_alpha,
                glassRoughness = glassSource.pbrMetallicRoughness != null ? glassSource.pbrMetallicRoughness.roughnessFactor : .12f,
                metalDoubleSided = metalSource.doubleSided, glassDoubleSided = glassSource.doubleSided, brickDoubleSided = brickSource.doubleSided,
                metadataSource = metadataPath, materialSource = Fixtures + "Audit.glb JSON material metadata",
                missingMetadataFallback = "v1 absent metal_roughness=.3 and glass_alpha=.28; retained only when fields absent, not chosen from run mode"
            };
            var source = ReconstructionMaterialLibrary.Load().materials.Single(m => m.name == "Ochre brick");
            var record = JsonUtility.FromJson<BrickMaterialRecord>(JsonUtility.ToJson(source));
            string mapFolder = Generated + "Maps/";
            Directory.CreateDirectory(mapFolder);
            string Copy(string original)
            {
                string copy = mapFolder + Path.GetFileName(original);
                if (!File.Exists(copy) || Hash(copy) != Hash(original)) File.Copy(original, copy, true);
                return copy;
            }
            record.base_color_texture = Copy(source.base_color_texture);
            record.normal_texture = Copy(source.normal_texture);
            record.roughness_texture = Copy(source.roughness_texture);
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            string materialPath = Generated + extension + "-verified-brick.mat";
            var material = AssetDatabase.LoadAssetAtPath<Material>(materialPath);
            if (!material) { material = new Material(Shader.Find("Universal Render Pipeline/Lit")); AssetDatabase.CreateAsset(material, materialPath); }
            ReconstructionMaterialLibrary.Apply(material, record);
            material.SetFloat("_Cull", brickSource.doubleSided ? 0 : 2);
            EditorUtility.SetDirty(material);
            var importer = AssetImporter.GetAtPath(path);
            var brickMaterials = prefab.GetComponentsInChildren<MeshRenderer>(true).Where(r => r.name.StartsWith("Brick_")).SelectMany(r => r.sharedMaterials).Where(m => m).Distinct().ToArray();
            if (brickMaterials.Length == 0) throw new Exception("Cannot locate fixture brick material for explicit profile");
            foreach (var original in brickMaterials)
                if (AssetDatabase.GetAssetPath(original) == path)
                    importer.AddRemap(new AssetImporter.SourceAssetIdentifier(original), material);
            var metal = ExplicitSurface(extension, "metal", SourceColor(metalSource, new Color(.22f, .3f, .34f)), 1,
                metadata.metal_roughness, false, metalSource.doubleSided);
            var glassColor = SourceColor(glassSource, new Color(.1f, .26f, .38f));
            glassColor.a = metadata.glass_alpha;
            if (glassSource.alphaMode != "BLEND") throw new Exception("Fixture glass is not the expected source alpha BLEND material");
            var glass = ExplicitSurface(extension, "glass", glassColor, 0, receipt.glassRoughness, true, glassSource.doubleSided);
            var renderers = prefab.GetComponentsInChildren<MeshRenderer>(true);
            foreach (var pair in new[] { (objectName: "Metal", material: metal), (objectName: "Glass", material: glass) })
            {
                var originals = Find(renderers, pair.objectName).sharedMaterials.Where(m => m).Distinct();
                foreach (var original in originals)
                    if (AssetDatabase.GetAssetPath(original) == path)
                        importer.AddRemap(new AssetImporter.SourceAssetIdentifier(original), pair.material);
            }
            importer.SaveAndReimport(); AssetDatabase.SaveAssets();
            return receipt;
        }

        static GltfFixtureMetadata ReadGltfMaterialMetadata(string path)
        {
            using (var input = new BinaryReader(File.OpenRead(path)))
            {
                if (input.ReadUInt32() != 0x46546c67 || input.ReadUInt32() != 2) throw new Exception("Expected common-source GLB2 fixture");
                input.ReadUInt32();
                int length = checked((int)input.ReadUInt32());
                if (input.ReadUInt32() != 0x4e4f534a) throw new Exception("Expected GLB JSON first chunk");
                return JsonUtility.FromJson<GltfFixtureMetadata>(Encoding.UTF8.GetString(input.ReadBytes(length)).TrimEnd('\0', ' '));
            }
        }

        static Color SourceColor(GltfMaterialMetadata source, Color fallback)
        {
            var color = source.pbrMetallicRoughness?.baseColorFactor;
            return color != null && color.Length >= 3 ? new Color(color[0], color[1], color[2], color.Length > 3 ? color[3] : 1) : fallback;
        }

        static Material ExplicitSurface(string extension, string family, Color color, float metallic, float roughness, bool transparent, bool doubleSided)
        {
            string path = Generated + extension + "-verified-" + family + ".mat";
            var shader = Shader.Find("Universal Render Pipeline/Lit");
            if (!shader) throw new Exception("URP Lit is unavailable for the explicit manifest profile");
            var material = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (!material) { material = new Material(shader); AssetDatabase.CreateAsset(material, path); }
            material.shader = shader;
            material.shaderKeywords = Array.Empty<string>();
            material.SetTexture("_BaseMap", null); material.SetTexture("_BumpMap", null); material.SetTexture("_MetallicGlossMap", null);
            // glTF/Blender factors are linear; Unity material Color properties are
            // authored as sRGB (also done by UnityGLTF ToUnityColorRaw).
            material.SetColor("_BaseColor", color.gamma);
            material.SetFloat("_WorkflowMode", 1); material.SetFloat("_Metallic", metallic); material.SetFloat("_Smoothness", 1 - roughness);
            material.SetFloat("_Surface", transparent ? 1 : 0); material.SetFloat("_Blend", 0); material.SetFloat("_AlphaClip", 0);
            material.SetFloat("_Cull", doubleSided ? 0 : 2); material.SetFloat("_QueueOffset", 0);
            material.SetFloat("_ZWriteControl", 0);
            // This Editor asmdef references URP Runtime, not URP's inspector assembly.
            // Configure the small Alpha/Opaque subset explicitly (URP17 blend rules).
            material.SetFloat("_BlendModePreserveSpecular", 0);
            material.SetFloat("_SrcBlend", transparent ? (float)BlendMode.SrcAlpha : (float)BlendMode.One);
            material.SetFloat("_DstBlend", transparent ? (float)BlendMode.OneMinusSrcAlpha : (float)BlendMode.Zero);
            material.SetFloat("_SrcBlendAlpha", (float)BlendMode.One);
            material.SetFloat("_DstBlendAlpha", transparent ? (float)BlendMode.OneMinusSrcAlpha : (float)BlendMode.Zero);
            material.SetFloat("_ZWrite", transparent ? 0 : 1);
            material.SetFloat("_AlphaToMask", 0);
            material.SetOverrideTag("RenderType", transparent ? "Transparent" : "Opaque");
            material.renderQueue = transparent ? (int)RenderQueue.Transparent : (int)RenderQueue.Geometry;
            CoreUtils.SetKeyword(material, "_SURFACE_TYPE_TRANSPARENT", transparent);
            CoreUtils.SetKeyword(material, "_ALPHATEST_ON", false);
            CoreUtils.SetKeyword(material, "_ALPHAPREMULTIPLY_ON", false);
            CoreUtils.SetKeyword(material, "_ALPHAMODULATE_ON", false);
            material.SetShaderPassEnabled("DepthOnly", !transparent);
            material.SetShaderPassEnabled("ShadowCaster", !transparent);
            EditorUtility.SetDirty(material);
            return material;
        }

        static long AvailableBytes(long value) => value > 0 ? value : -1;

        static StabilityReceipt CheckReferences(string path, GameObject prefab, GameObject instance, string extension, bool updated, CandidateReceipt baseline)
        {
            string wrapperPath = Generated + extension + "-references.prefab";
            var targetScene = instance.scene;
            var result = new StabilityReceipt { wrapperPath = wrapperPath };
            try
            {
                var targetMesh = instance.GetComponentsInChildren<MeshFilter>(true).Single(f => f.name == "Brick_Right").sharedMesh;
                result.mainBefore = updated ? baseline?.stability?.mainBefore : Id(prefab);
                result.meshBefore = updated ? baseline?.stability?.meshBefore : Id(targetMesh);
                result.subassetsBefore = updated ? baseline?.stability?.subassetsBefore : AssetDatabase.LoadAllAssetsAtPath(path).Select(Id).ToArray();
                if (!updated)
                {
                    var wrapper = new GameObject("AuditReferences_" + extension);
                    var nested = (GameObject)PrefabUtility.InstantiatePrefab(prefab, targetScene);
                    nested.transform.SetParent(wrapper.transform, false);
                    var meshReference = new GameObject("ExternalMeshReference");
                    meshReference.transform.SetParent(wrapper.transform, false);
                    meshReference.AddComponent<MeshFilter>().sharedMesh = targetMesh;
                    meshReference.SetActive(false);
                    if (!PrefabUtility.SaveAsPrefabAsset(wrapper, wrapperPath)) throw new Exception("Could not save reference wrapper");
                    Object.DestroyImmediate(wrapper);
                }
                else if (baseline?.stability == null || !File.Exists(wrapperPath))
                    throw new Exception("Saved v1 reference receipt/prefab missing; do not recreate it in updated audit");
                Import(path); Import(path); // unchanged explicit reimports; changed v2 is supplied by the root.
                var current = LoadFixture(path);
                result.mainAfter = Id(current);
                result.meshAfter = Id(current.GetComponentsInChildren<MeshFilter>(true).Single(f => f.name == "Brick_Right").sharedMesh);
                result.subassetsAfter = AssetDatabase.LoadAllAssetsAtPath(path).Select(Id).ToArray();
                var wrapperAsset = AssetDatabase.LoadAssetAtPath<GameObject>(wrapperPath);
                if (!wrapperAsset) throw new Exception("Saved reference wrapper could not be loaded");
                var nestedRoot = wrapperAsset.transform.GetChild(0).gameObject;
                result.referencedMain = Id(PrefabUtility.GetCorrespondingObjectFromSource(nestedRoot));
                var holder = wrapperAsset.GetComponentsInChildren<MeshFilter>(true).Single(f => f.name == "ExternalMeshReference");
                result.referencedMesh = Id(holder.sharedMesh);
                result.mainIdentityStable = Same(result.mainBefore, result.mainAfter);
                result.meshIdentityStable = Same(result.meshBefore, result.meshAfter);
                result.wrapperMainReferenceValid = Same(result.referencedMain, result.mainAfter);
                result.wrapperMeshReferenceValid = Same(result.referencedMesh, result.meshAfter);
                // Inspect the old saved wrapper itself, not only a fresh direct model instance.
                var loadedWrapper = (GameObject)PrefabUtility.InstantiatePrefab(wrapperAsset, targetScene);
                try
                {
                    var wrappedModel = loadedWrapper.transform.GetChild(0).gameObject;
                    var wrappedRenderers = wrappedModel.GetComponentsInChildren<MeshRenderer>(true);
                    var wrappedBasis = MeasureBasis(wrappedModel, wrappedRenderers);
                    result.wrapperFrameSourceCenter = wrappedBasis.ToSource(Find(wrappedRenderers, "Frame_B").bounds.center);
                    result.wrapperBrickSourceSize = SourceBounds(new[] { Find(wrappedRenderers, "Brick_Right") }, wrappedBasis).size;
                    if (updated && baseline?.stability != null)
                    {
                        result.wrapperUpdatedFrameShiftPass = Near(result.wrapperFrameSourceCenter.x - baseline.stability.wrapperFrameSourceCenter.x, .1f);
                        result.wrapperUpdatedBrickThicknessPass = Near(result.wrapperBrickSourceSize.y, .30f);
                    }
                }
                finally { Object.DestroyImmediate(loadedWrapper); }
            }
            catch (Exception error) { result.error = error.ToString(); }
            return result;
        }

        static Basis MeasureBasis(GameObject instance, MeshRenderer[] renderers)
        {
            var origin = instance.transform.position;
            var z = (Find(renderers, "AxisZ").bounds.center - origin) / 5;
            var x = (Find(renderers, "AxisX").bounds.center - origin - z * .06f) / 3;
            var y = (Find(renderers, "AxisY").bounds.center - origin - z * .06f) / 4;
            return new Basis { origin = origin, x = x, y = y, z = z,
                valid = Near(x.magnitude, 1) && Near(y.magnitude, 1) && Near(z.magnitude, 1) && Mathf.Abs(Vector3.Dot(x, y)) < .002f && Mathf.Abs(Vector3.Dot(x, z)) < .002f && Mathf.Abs(Vector3.Dot(y, z)) < .002f };
        }
        static MeshRenderer Find(IEnumerable<MeshRenderer> renderers, string name) => renderers.FirstOrDefault(r => r.name == name) ?? throw new Exception("Missing fixture object " + name);
        static bool Near(float actual, float expected) => Mathf.Abs(actual - expected) <= .02f;

        static Bounds SourceBounds(IEnumerable<MeshRenderer> renderers, Basis basis)
        {
            var points = renderers.SelectMany(r => r.GetComponent<MeshFilter>().sharedMesh.vertices.Select(v => basis.ToSource(r.transform.TransformPoint(v)))).ToArray();
            if (points.Length == 0) throw new Exception("No readable source vertices");
            var bounds = new Bounds(points[0], Vector3.zero);
            foreach (var point in points) bounds.Encapsulate(point);
            return bounds;
        }
        static MeshReceipt DescribeMesh(MeshRenderer renderer, Transform root, Basis basis)
        {
            var mesh = renderer.GetComponent<MeshFilter>().sharedMesh;
            var source = mesh.isReadable ? SourceBounds(new[] { renderer }, basis) : default;
            return new MeshReceipt { objectName = renderer.name, hierarchyPath = AnimationUtility.CalculateTransformPath(renderer.transform, root),
                mesh = Id(mesh), readable = mesh.isReadable, vertices = mesh.vertexCount,
                triangles = mesh.isReadable ? mesh.triangles.Length / 3 : -1,
                uvCount = mesh.isReadable ? mesh.uv.Length : -1, normalCount = mesh.isReadable ? mesh.normals.Length : -1, tangentCount = mesh.isReadable ? mesh.tangents.Length : -1,
                worldCenter = renderer.bounds.center, worldSize = renderer.bounds.size, sourceCenter = source.center, sourceSize = source.size,
                localPosition = renderer.transform.localPosition, localRotation = renderer.transform.localRotation, localScale = renderer.transform.localScale,
                materials = renderer.sharedMaterials.Where(m => m).Select(DescribeMaterial).ToArray() };
        }
        static MaterialReceipt DescribeMaterial(Material material)
        {
            string[] floats = { "_Metallic", "_Smoothness", "_Glossiness", "_Surface", "_Blend", "_AlphaClip", "_Cutoff", "_Cull", "_ZWrite", "_SrcBlend", "_DstBlend", "roughnessFactor", "metallicFactor", "normalScale", "alphaCutoff" };
            return new MaterialReceipt { identity = Id(material), shader = material.shader ? material.shader.name : "none", shaderSupported = material.shader && material.shader.isSupported,
                renderQueue = material.renderQueue, renderType = material.GetTag("RenderType", false), keywords = material.shaderKeywords,
                properties = floats.Where(material.HasProperty).Select(p => new FloatReceipt { property = p, value = material.GetFloat(p) }).ToArray(),
                colors = new[] { "_BaseColor", "_Color", "baseColorFactor" }.Where(material.HasProperty).Select(p => new ColorReceipt { property = p, value = material.GetColor(p) }).ToArray(),
                textures = material.GetTexturePropertyNames().Where(p => material.GetTexture(p)).Select(p => {
                    var texture = material.GetTexture(p); var t2 = texture as Texture2D;
                    return new TextureReceipt { property = p, identity = Id(texture), width = texture.width, height = texture.height,
                        format = t2 ? t2.format.ToString() : texture.GetType().Name, graphicsFormat = texture.graphicsFormat.ToString(), readable = t2 && t2.isReadable,
                        scale = material.GetTextureScale(p), offset = material.GetTextureOffset(p) };
                }).ToArray() };
        }
        static void CheckUpdates(CandidateReceipt result, CandidateReceipt baseline)
        {
            if (baseline?.objects == null) return;
            var frame = result.objects.Single(o => o.objectName == "Frame_B");
            var previous = baseline.objects.Single(o => o.objectName == "Frame_B");
            result.updatedFrameShiftPass = Near(frame.sourceCenter.x - previous.sourceCenter.x, .1f);
            result.updatedBrickThicknessPass = Near(result.objects.Single(o => o.objectName == "Brick_Right").sourceSize.y, .30f);
            var material = result.objects.Single(o => o.objectName == "Metal").materials.First();
            var roughness = material.properties.FirstOrDefault(p => p.property == "roughnessFactor");
            var smoothness = material.properties.FirstOrDefault(p => p.property == "_Smoothness" || p.property == "_Glossiness");
            result.measuredMetalRoughness = roughness != null ? roughness.value : smoothness != null ? 1 - smoothness.value : -1;
            result.updatedMetalRoughnessPass = Near(result.measuredMetalRoughness, .6f);
        }

        static void RenderFixture(GameObject instance, Basis basis, Scene scene, string output)
        {
            if (!basis.valid) throw new Exception("Cannot establish equal source-space camera without verified axes");
            if (!(GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset))
                throw new Exception("URP must be active before this isolated audit; no runtime pipeline mutation is attempted");
            foreach (var renderer in instance.GetComponentsInChildren<MeshRenderer>(true).Where(r => r.name.StartsWith("Axis"))) renderer.enabled = false;
            RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = new Color(.65f, .65f, .65f);
            var sh = new SphericalHarmonicsL2(); sh.AddAmbientLight(new Color(.65f, .65f, .65f)); RenderSettings.ambientProbe = sh;
            RenderSettings.fog = false;
            var camera = new GameObject("Export audit camera").AddComponent<Camera>();
            camera.transform.position = basis.Point(new Vector3(4, -8, 3.6f));
            camera.transform.rotation = Quaternion.LookRotation(basis.Point(new Vector3(0, 0, 1.5f)) - camera.transform.position, basis.z.normalized);
            camera.fieldOfView = 42; camera.clearFlags = CameraClearFlags.SolidColor; camera.backgroundColor = new Color(.18f, .18f, .18f);
            camera.nearClipPlane = .05f; camera.farClipPlane = 100;
            var light = new GameObject("Export audit key").AddComponent<Light>();
            light.type = LightType.Directional; light.intensity = 1; light.shadows = LightShadows.None;
            light.transform.rotation = Quaternion.LookRotation(basis.x * .3f + basis.y * .5f - basis.z, basis.z);
            ReconstructionMaterialReview.Capture(camera, output);
            Object.DestroyImmediate(camera.gameObject); Object.DestroyImmediate(light.gameObject);
        }
        static Identity Id(Object value)
        {
            var result = new Identity { valid = false };
            if (!value) return result;
            result.name = value.name; result.type = value.GetType().FullName; result.assetPath = AssetDatabase.GetAssetPath(value);
            result.valid = AssetDatabase.TryGetGUIDAndLocalFileIdentifier(value, out string guid, out long localId);
            result.guid = guid; result.localFileId = localId;
            return result;
        }
        static bool Same(Identity a, Identity b) => a != null && b != null && a.valid && b.valid && a.guid == b.guid && a.localFileId == b.localFileId;
        static string Hash(string path) { using (var sha = SHA256.Create()) return BitConverter.ToString(sha.ComputeHash(File.ReadAllBytes(path))).Replace("-", "").ToLowerInvariant(); }
    }
}
