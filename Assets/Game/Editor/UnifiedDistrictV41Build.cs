using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityMeshSimplifier;

namespace Dorogomilovo.Editor
{
    public static class UnifiedDistrictV41Build
    {
        const string ArtDir = "Assets/Game/Art/UnifiedV41/";
        const string FbxPath = ArtDir + "DorogomilovoUnifiedV41.fbx";
        const string ManifestPath = ArtDir + "manifest.json";
        const string MatDir = "Assets/Game/Generated/UnifiedV41Materials/";
        public const string ScenePath = "Assets/Game/Scenes/DistrictUnifiedV41.unity";
        static string PlayerPath => Environment.GetCommandLineArgs().Contains("-light025-candidate")
            ? "Builds/Light025/Berezhki.exe" : "Builds/DistrictUnifiedV41/Berezhki.exe";

        [MenuItem("Dorogomilovo/Build Unified V41 District Scene")]
        public static void RunMenu() => Run();

        static void ApplyCourtyardTexture(Material material, PbrExportMaterial record)
        {
            const string root = "Assets/Game/Art/Reconstruction/CourtyardMaps/";
            if (!string.IsNullOrEmpty(record.courtyard_base_color_texture))
            {
                var path = record.courtyard_base_color_texture;
                if (path != root + Path.GetFileName(path) || !path.EndsWith(".png", StringComparison.OrdinalIgnoreCase))
                    throw new InvalidDataException("Invalid courtyard texture path: " + path);
                using (var sha = System.Security.Cryptography.SHA256.Create())
                using (var stream = File.OpenRead(path))
                {
                    var digest = BitConverter.ToString(sha.ComputeHash(stream)).Replace("-", "");
                    if (!string.Equals(digest, record.courtyard_base_color_sha256, StringComparison.OrdinalIgnoreCase))
                        throw new InvalidDataException("Courtyard texture hash mismatch: " + path);
                }
                var texture = AssetDatabase.LoadAssetAtPath<Texture2D>(path);
                if (!texture) throw new InvalidDataException("Courtyard texture has not imported: " + path);
                material.SetTexture("_BaseMap", texture);
                if (record.courtyard_alpha_clip)
                {
                    material.SetFloat("_AlphaClip", 1f);
                    material.SetFloat("_Cutoff", .5f);
                    material.SetFloat("_Cull", 0f);
                    material.EnableKeyword("_ALPHATEST_ON");
                    material.SetOverrideTag("RenderType", "TransparentCutout");
                    material.renderQueue = (int)UnityEngine.Rendering.RenderQueue.AlphaTest;
                }
            }
            if (!string.IsNullOrEmpty(record.courtyard_normal_texture))
            {
                var nPath = record.courtyard_normal_texture;
                if (nPath != root + Path.GetFileName(nPath) || !nPath.EndsWith(".png", StringComparison.OrdinalIgnoreCase))
                    throw new InvalidDataException("Invalid courtyard normal texture path: " + nPath);
                using (var sha = System.Security.Cryptography.SHA256.Create())
                using (var stream = File.OpenRead(nPath))
                {
                    var digest = BitConverter.ToString(sha.ComputeHash(stream)).Replace("-", "");
                    if (!string.Equals(digest, record.courtyard_normal_sha256, StringComparison.OrdinalIgnoreCase))
                        throw new InvalidDataException("Courtyard normal texture hash mismatch: " + nPath);
                }
                var tImp = AssetImporter.GetAtPath(nPath) as TextureImporter;
                if (tImp != null && tImp.textureType != TextureImporterType.NormalMap)
                {
                    tImp.textureType = TextureImporterType.NormalMap;
                    tImp.SaveAndReimport();
                }
                var nTex = AssetDatabase.LoadAssetAtPath<Texture2D>(nPath);
                if (!nTex) throw new InvalidDataException("Courtyard normal texture has not imported: " + nPath);
                material.SetTexture("_BumpMap", nTex);
                material.SetFloat("_BumpScale", record.courtyard_bump_scale > 0.001f ? record.courtyard_bump_scale : 0.65f);
                material.EnableKeyword("_NORMALMAP");
            }
        }
        public static void VerifyCourtyardTextures()
        {
            var json = File.ReadAllText("Evidence/Sprint7CourtyardYard010A/texture-transfer-preflight.json");
            var records = JsonUtility.FromJson<PbrExportManifest>("{\"materials\":" + json + "}").materials;
            if (records.Length != 5 || records.Count(m => m.courtyard_alpha_clip) != 1)
                throw new InvalidDataException("Expected five courtyard maps, including one cutout");
            foreach (var record in records)
            {
                var material = new Material(Shader.Find("Universal Render Pipeline/Lit"));
                try
                {
                    ReconstructionPbrTransfer.ApplyConstant(material, record, 2);
                    ApplyCourtyardTexture(material, record);
                    if (!material.GetTexture("_BaseMap") ||
                        material.IsKeywordEnabled("_ALPHATEST_ON") != record.courtyard_alpha_clip)
                        throw new InvalidOperationException("Unexpected material state: " + record.name);
                    Debug.Log("COURTYARD_TEXTURE_PASS " + record.name);
                }
                finally
                {
                    UnityEngine.Object.DestroyImmediate(material);
                }
            }
        }
        public static void Run()
        {
            var baseline = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Game/Settings/DistrictURP.asset");
            var prevGraphics = GraphicsSettings.defaultRenderPipeline;
            var prevQuality = QualitySettings.renderPipeline;
            try
            {
                BuildInternal(!Environment.GetCommandLineArgs().Contains("-scene-only"));
            }
            finally
            {
                GraphicsSettings.defaultRenderPipeline = prevGraphics ? prevGraphics : baseline;
                QualitySettings.renderPipeline = prevQuality;
                // Do not call AssetDatabase.SaveAssets() again here: assets & scene are already saved prior to BuildPlayer,
                // and a redundant reload on batchmode shutdown can trigger native OOM on large FBX scenes.
            }
        }

        static void BuildInternal(bool buildPlayer)
        {
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            var importer = (ModelImporter)AssetImporter.GetAtPath(FbxPath);
            if (!importer) throw new InvalidOperationException("Missing FBX: " + FbxPath);
            importer.isReadable = true;
            importer.importCameras = false;
            importer.importLights = false;
            importer.globalScale = 1f;
            importer.useFileScale = true;
            importer.SaveAndReimport();

            var manifest = ReconstructionPbrTransfer.LoadManifest(ManifestPath);
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            var pipeline = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Game/Art/Lighting/ReconstructionReviewURP.asset");
            if (!pipeline)
            {
                pipeline = UnityEngine.Object.Instantiate(AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Game/Settings/DistrictURP.asset"));
                AssetDatabase.CreateAsset(pipeline, "Assets/Game/Art/Lighting/ReconstructionReviewURP.asset");
            }
            GraphicsSettings.defaultRenderPipeline = pipeline;
            QualitySettings.renderPipeline = pipeline;
            new GameObject("Review scene rendering profile").AddComponent<ReconstructionReviewPipeline>().pipeline = pipeline;

            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(FbxPath);
            var model = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
            PrefabUtility.UnpackPrefabInstance(model, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
            model.name = "Dorogomilovo — Unified V41 District";

            var renderers = model.GetComponentsInChildren<MeshRenderer>();
            Vector3 Probe(string name) => renderers.Single(r => r.name == name).bounds.center;
            Vector3 origin = Probe("Export origin");
            Vector3 east = (Probe("Export east") - origin) / 10f;
            Vector3 north = (Probe("Export north") - origin) / 10f;
            if (Mathf.Abs(east.magnitude - 1f) > 0.002f || Mathf.Abs(north.magnitude - 1f) > 0.002f || Mathf.Abs(Vector3.Dot(east, north)) > 0.002f)
                throw new InvalidOperationException("Unified V41 FBX metre/axes validation failed");

            Vector3 Map(float x, float y, float z) => origin - Vector3.up * 0.5f + east * x + north * y + Vector3.up * z;

            Directory.CreateDirectory(MatDir);
            var shader = Shader.Find("Universal Render Pipeline/Lit");
            if (!shader) throw new InvalidOperationException("URP Lit shader missing");
            var windowNightShader = Shader.Find("Dorogomilovo/WindowNightEmission");
            var riverWaterShader = Shader.Find("Dorogomilovo/MoscowRiverWater");
            var weatherLitShader = Shader.Find("Dorogomilovo/DistrictWeatherLit");
            var wallWeatheringShader = Shader.Find("Dorogomilovo/WallWeatheringLit");
            var windFoliageShader = Shader.Find("Dorogomilovo/WindFoliage");
            var atmosphericSkyShader = Shader.Find("Dorogomilovo/AtmosphericOvercastSky");

            // VIS-005 + VIS-006: Hard build-time shader compilation gate (0 pink/unsupported shaders allowed!)
            var requiredShaders = new (string name, Shader sh)[]
            {
                ("Dorogomilovo/WindowNightEmission", windowNightShader),
                ("Dorogomilovo/MoscowRiverWater", riverWaterShader),
                ("Dorogomilovo/DistrictWeatherLit", weatherLitShader),
                ("Dorogomilovo/WallWeatheringLit", wallWeatheringShader),
                ("Dorogomilovo/WindFoliage", windFoliageShader),
                ("Dorogomilovo/AtmosphericOvercastSky", atmosphericSkyShader),
            };
            foreach (var rs in requiredShaders)
            {
                if (rs.sh == null || !rs.sh.isSupported || ShaderUtil.ShaderHasError(rs.sh))
                    throw new InvalidOperationException($"VIS005_SHADER_COMPILE_FAIL shader={rs.name} found={rs.sh != null} supported={rs.sh != null && rs.sh.isSupported} hasErr={rs.sh != null && ShaderUtil.ShaderHasError(rs.sh)}");
            }
            Debug.Log("VIS005_SHADER_COMPILE_PASS shaders=6");

            static bool IsWallWeatheringMat(string name)
            {
                if (string.IsNullOrEmpty(name)) return false;
                string n = name.Replace('_', ' ');
                string[] blocked = { "Glass", "Curtain", "LED", "Sign", "Plaque", "Mural", "Light brick", "Ochre brick", "Peach brick", "Roof", "Canopy", "Asphalt", "Grass", "Lawn", "Snow" };
                foreach (var b in blocked)
                    if (n.IndexOf(b, StringComparison.OrdinalIgnoreCase) >= 0) return false;
                string[] allowed = { "Plinth", "Green Garage", "GN Rear Ochre Wall", "Garage Yellow Diamond", "Garage Panel Metal", "Retaining Wall Concrete", "Muted Pink Ramp Wall", "Trio Rear White Panel", "4s2 terracotta plaster", "4s2 Concrete Pit", "Concrete Curb", "Curb Concrete", "Sidewalk Curb Grey" };
                foreach (var a in allowed)
                    if (n.IndexOf(a, StringComparison.OrdinalIgnoreCase) >= 0) return true;
                return false;
            }

            static bool IsSafeWeatherLitMat(string name)
            {
                if (string.IsNullOrEmpty(name)) return false;
                string n = name.Replace('_', ' ');
                string[] blocked = { "Brick", "Plinth", "Wall", "Facade", "Plaster", "Border", "Curb", "Lamp", "Deflector", "Flashing", "Vents", "North Ramp Metal", "Glass", "Curtain", "Frieze", "Sign", "Plaque", "Mural", "Bark", "Leaf", "Leaves", "Foliage", "Thuja", "Shrub", "Winter Fresh Snow", "Winter Packed Drift", "LED" };
                foreach (var b in blocked)
                    if (n.IndexOf(b, StringComparison.OrdinalIgnoreCase) >= 0) return false;
                string[] allowed = { "Asphalt", "Paving", "Footpath", "Paver", "Flagstone", "Grass", "Lawn", "Ground", "Natural Sand", "Bitumen", "Shingles" };
                foreach (var a in allowed)
                    if (n.IndexOf(a, StringComparison.OrdinalIgnoreCase) >= 0) return true;
                return false;
            }

            static bool IsWindFoliageMat(string name)
            {
                if (string.IsNullOrEmpty(name)) return false;
                string n = name.Replace('_', ' ');
                string[] tokens = { "Template Birch Bark", "Template Maple Bark", "DoubleTree", "Sapling Leaf", "Courtyard Low Shrub", "Mural Flowerbed Shrub", "Hedge Summer Green Leaves", "Conical Thuja", "Evergreen Thuja", "shrub 01" };
                foreach (var t in tokens)
                    if (n.IndexOf(t, StringComparison.OrdinalIgnoreCase) >= 0) return true;
                return n == "Bark" || n == "Bark.002" || n == "Leaves";
            }

            var brickRecords = ReconstructionMaterialLibrary.Load().materials.ToDictionary(m => m.name, StringComparer.Ordinal);
            int weatherLitMatCount = 0;
            int wallWeatheringMatCount = 0;
            int windFoliageMatCount = 0;
            var mats = manifest.materials.ToDictionary(m => m.name, m =>
            {
                string safe = string.Concat(m.name.Select(c => char.IsLetterOrDigit(c) ? c : '_'));
                string path = MatDir + safe + ".mat";
                var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
                if (!mat)
                {
                    mat = new Material(shader);
                    AssetDatabase.CreateAsset(mat, path);
                }
                bool isNightWindowMat = windowNightShader != null && (
                    m.name == "Glass" || m.name == "Glass pale" || m.name == "Glass dark" || m.name == "Curtain"
                );
                bool isRiverWaterMat = riverWaterShader != null && m.name == "ENV003C :: Moscow River Water";
                if (m.original_brick && brickRecords.TryGetValue(m.name, out var brick))
                {
                    mat.shader = shader;
                    ReconstructionMaterialLibrary.Apply(mat, brick);
                    // VIS-006: Matte brick smoothness = 0.15 (physical roughness contrast vs damp asphalt 0.62)
                    mat.SetFloat("_Smoothness", 0.15f);
                }
                else if (isRiverWaterMat)
                {
                    mat.shader = riverWaterShader;
                    mat.SetColor("_BaseColor", new Color(0.11f, 0.20f, 0.22f, 1f));
                    mat.SetColor("_WinterColor", new Color(0.10f, 0.14f, 0.18f, 1f));
                    mat.SetColor("_ShallowColor", new Color(0.28f, 0.34f, 0.38f, 1f));
                    mat.SetFloat("_BumpScale", 0.55f);
                    mat.SetFloat("_FlowSpeed", 0.025f);
                    mat.SetFloat("_Smoothness", 0.88f);
                    if (!string.IsNullOrEmpty(m.courtyard_normal_texture))
                        ApplyCourtyardTexture(mat, m);
                }
                else if (isNightWindowMat)
                {
                    mat.shader = windowNightShader;
                    // BUG-004 (DEF-09c): manifest.json exports linear RGB; convert via .gamma just like ApplyConstant!
                    var bc = m.color != null && m.color.Length >= 3
                        ? new Color(m.color[0], m.color[1], m.color[2], 1f).gamma
                        : new Color(0.14f, 0.21f, 0.27f, 1f).gamma;
                    mat.SetColor("_BaseColor", bc);
                    mat.SetFloat("_Smoothness", Mathf.Clamp01(1f - m.roughness));
                    mat.SetFloat("_Metallic", Mathf.Clamp01(m.metallic));
                    mat.SetFloat("_NightEmissionWeight", 0f);
                }
                else if (windFoliageShader != null && IsWindFoliageMat(m.name))
                {
                    ReconstructionPbrTransfer.ApplyConstant(mat, m, 2);
                    if (!string.IsNullOrEmpty(m.courtyard_base_color_texture) || !string.IsNullOrEmpty(m.courtyard_normal_texture))
                        ApplyCourtyardTexture(mat, m);
                    mat.shader = windFoliageShader;
                    bool isLeaf = m.name.IndexOf("Leaf", StringComparison.OrdinalIgnoreCase) >= 0 ||
                                  m.name.IndexOf("Leaves", StringComparison.OrdinalIgnoreCase) >= 0 ||
                                  m.name.IndexOf("Foliage", StringComparison.OrdinalIgnoreCase) >= 0 ||
                                  m.name.IndexOf("Shrub", StringComparison.OrdinalIgnoreCase) >= 0;
                    mat.SetFloat("_Cull", isLeaf ? 0f : 2f);
                    mat.SetFloat("_AlphaClip", (!string.IsNullOrEmpty(m.courtyard_base_color_texture) && m.courtyard_base_color_texture.IndexOf("RGBA", StringComparison.OrdinalIgnoreCase) >= 0) ? 1f : 0f);
                    mat.SetFloat("_WindAmp", isLeaf ? 0.036f : 0.020f);
                    mat.SetFloat("_WindFreq", 1.35f);
                    mat.SetFloat("_WindHeightStart", isLeaf ? 0.55f : 1.35f);
                    mat.SetFloat("_WindMode", 0f);
                    windFoliageMatCount++;
                }
                else if (wallWeatheringShader != null && IsWallWeatheringMat(m.name))
                {
                    ReconstructionPbrTransfer.ApplyConstant(mat, m, 2);
                    if (!string.IsNullOrEmpty(m.courtyard_base_color_texture) || !string.IsNullOrEmpty(m.courtyard_normal_texture))
                        ApplyCourtyardTexture(mat, m);
                    mat.shader = wallWeatheringShader;
                    bool isWhitePanel = m.name.IndexOf("Trio Rear White", StringComparison.OrdinalIgnoreCase) >= 0;
                    mat.SetFloat("_Smoothness", 0.15f);
                    mat.SetFloat("_SlushHeight", 0.42f);
                    mat.SetFloat("_SlushStrength", isWhitePanel ? 0.45f : 0.58f);
                    mat.SetFloat("_MacroDirtStrength", isWhitePanel ? 0.18f : 0.26f);
                    mat.SetFloat("_DripStrength", isWhitePanel ? 0.16f : 0.22f);
                    wallWeatheringMatCount++;
                }
                else if (weatherLitShader != null && IsSafeWeatherLitMat(m.name))
                {
                    ReconstructionPbrTransfer.ApplyConstant(mat, m, 2);
                    if (!string.IsNullOrEmpty(m.courtyard_base_color_texture) || !string.IsNullOrEmpty(m.courtyard_normal_texture))
                        ApplyCourtyardTexture(mat, m);
                    mat.shader = weatherLitShader;
                    bool isAsphalt = m.name.IndexOf("Asphalt", StringComparison.OrdinalIgnoreCase) >= 0;
                    mat.SetFloat("_SnowMaskScale", isAsphalt ? 0.36f : 0.72f);
                    mat.SetFloat("_WetnessMaskScale", isAsphalt ? 0.90f : 0.55f);
                    // VIS-009: Raise asphalt albedo floor so evening roadway never crushes into #000000
                    mat.SetFloat("_AlbedoFloor", isAsphalt ? 0.055f : 0.0f);
                    mat.SetColor("_SnowColor", new Color(0.90f, 0.93f, 0.97f, 1f));
                    weatherLitMatCount++;
                }
                else
                {
                    mat.shader = shader;
                    ReconstructionPbrTransfer.ApplyConstant(mat, m, 2);
                    if (!string.IsNullOrEmpty(m.courtyard_base_color_texture) || !string.IsNullOrEmpty(m.courtyard_normal_texture))
                        ApplyCourtyardTexture(mat, m);
                    if (m.name.IndexOf("Leaf", StringComparison.OrdinalIgnoreCase) >= 0 ||
                        m.name.IndexOf("Foliage", StringComparison.OrdinalIgnoreCase) >= 0)
                    {
                        mat.SetFloat("_Cull", 0f);
                    }
                }
                mat.enableInstancing = true;
                EditorUtility.SetDirty(mat);
                return mat;
            }, StringComparer.Ordinal);
            Debug.Log($"VIS005_VIS008_MATS weather_lit={weatherLitMatCount} wall_weathering={wallWeatheringMatCount} wind_foliage={windFoliageMatCount}");

            var matsBySanitized = new System.Collections.Generic.Dictionary<string, Material>(StringComparer.Ordinal);
            foreach (var kv in mats)
                matsBySanitized[kv.Key.Replace(':', '_')] = kv.Value;

            int triangles = 0;
            int colliders = 0;
            int lodGroups = 0;
            int seasonalNodes = 0;
            int seasonalBatched = 0;
            int seasonalColliders = 0;
            int occluderCount = 0;
            int occludeeOnlyCount = 0;
            var occluderFlags = StaticEditorFlags.BatchingStatic | StaticEditorFlags.OccluderStatic | StaticEditorFlags.OccludeeStatic;
            var occludeeOnlyFlags = StaticEditorFlags.BatchingStatic | StaticEditorFlags.OccludeeStatic;

            foreach (var renderer in renderers)
            {
                if (renderer.name.StartsWith("Export ", StringComparison.Ordinal))
                {
                    renderer.gameObject.SetActive(false);
                    continue;
                }
                // The district FBX may collapse the glass and bulb into the metal slot.
                if (renderer.name == "CC0 :: StreetLamp Courtyard 01" &&
                    !renderer.sharedMaterials.Any(m => m && m.name == "street_lamp_01_glass"))
                {
                    var source = AssetDatabase.LoadAssetAtPath<GameObject>(ArtDir + "CourtyardLamp01.fbx");
                    if (!source) throw new InvalidDataException("Missing separate CourtyardLamp01.fbx export");
                    var filter = source.GetComponentInChildren<MeshFilter>();
                    var parts = filter.GetComponent<MeshRenderer>().sharedMaterials;
                    if (filter.sharedMesh.subMeshCount != 3 || parts.Length != 3 ||
                        !parts.Any(m => m && m.name == "street_lamp_01_glass") ||
                        !parts.Any(m => m && m.name == "street_lamp_01_bulb"))
                        throw new InvalidDataException("Invalid courtyard lamp material slots");
                    var prior = renderer.bounds;
                    renderer.GetComponent<MeshFilter>().sharedMesh = filter.sharedMesh;
                    renderer.sharedMaterials = parts;
                    renderer.transform.position += prior.center - renderer.bounds.center;
                    if (Vector3.Distance(prior.size, renderer.bounds.size) > .15f)
                        throw new InvalidDataException($"Lamp size mismatch {prior.size} vs {renderer.bounds.size}");
                    Debug.Log($"LIGHT025_LAMP_MESH old={prior} new={renderer.bounds}");
                }
                renderer.sharedMaterials = renderer.sharedMaterials.Select(m =>
                {
                    if (m && mats.TryGetValue(m.name, out var replacement)) return replacement;
                    if (m && matsBySanitized.TryGetValue(m.name.Replace(':', '_'), out var sanitized)) return sanitized;
                    throw new InvalidOperationException("Unmapped material on " + renderer.name + ": " + (m ? m.name : "null"));
                }).ToArray();

                var mesh = renderer.GetComponent<MeshFilter>().sharedMesh;
                if (!mesh) continue;
                int triCount = mesh.triangles.Length / 3;
                triangles += triCount;

                // SEASON-001 (ADR-0002): Never mark Season_* nodes as BatchingStatic or add MeshCollider
                // so SeasonController can cleanly toggle Winter/Spring/Summer at runtime without breaking walkability!
                bool isSeasonalNode = renderer.name.StartsWith("Season_", StringComparison.Ordinal);
                if (isSeasonalNode) seasonalNodes++;

                // PERF-001: Enable Static Batching & Occlusion Culling on all static world geometry
                // (never batch children of animated gates/wickets or Season_* nodes)
                bool isAnimatedGateChild = false;
                for (var p = renderer.transform.parent; p != null; p = p.parent)
                {
                    if (p.name == "Vehicle sliding gate root" || p.name == "Pedestrian wicket root" || p.name == "Wicket hinge pivot.003")
                    {
                        isAnimatedGateChild = true;
                        break;
                    }
                }
                // PERF-002: Separate opaque solid buildings (OccluderStatic) from glass/fences/foliage/ground/CC0 (OccludeeStatic-only)
                bool hasTransparentOrCutout = renderer.sharedMaterials.Any(m => m != null && m.renderQueue >= 2450);
                bool isThinOrOpen = renderer.name.Contains("Glass") || renderer.name.Contains("Frame") ||
                    renderer.name.Contains("Fence") || renderer.name.Contains("wire") || renderer.name.Contains("Wire") ||
                    renderer.name.Contains("Mesh") || renderer.name.Contains("Railing") || renderer.name.Contains("Lattice") ||
                    renderer.name.Contains("Grille") || renderer.name.Contains("Ladder") || renderer.name.Contains("Galleries") ||
                    renderer.name.Contains("Balconies") || renderer.name.Contains("Gate") || renderer.name.Contains("Wicket") ||
                    renderer.name.StartsWith("CC0 :: ", StringComparison.Ordinal) ||
                    renderer.name.Contains("Water") || renderer.name.Contains("River") ||
                    renderer.name == "District Ground" || renderer.name == "District Asphalt" ||
                    renderer.name == "District Paving" || renderer.name == "District Grass" ||
                    renderer.name.Contains("Lawn") || renderer.name.Contains("Footpath") ||
                    renderer.name.Contains("Bark") || renderer.name.Contains("Leaves") ||
                    renderer.name.Contains("Tree") || renderer.name.Contains("Birch") || renderer.name.Contains("Maple");
                bool isMajorOccluder = !hasTransparentOrCutout && !isThinOrOpen && (
                    renderer.name == "Бережковская набережная 4" ||
                    renderer.name.Contains("Building") ||
                    renderer.name.Contains("Киевский вокзал") ||
                    renderer.name.Contains("Бережковская набережная") ||
                    renderer.name.Contains("Garage") ||
                    renderer.name.Contains("Boilerhouse") ||
                    renderer.name.Contains("Rear06 wall") ||
                    renderer.name.Contains("Retaining") ||
                    renderer.name.Contains("Rotunda Shell") ||
                    renderer.name.Contains("Stone base") ||
                    renderer.name.Contains("White stone") ||
                    renderer.name.Contains("Light brick") ||
                    renderer.name.Contains("Economika"));

                if (isSeasonalNode)
                {
                    // SEASON-001 + PERF-002: OccludeeStatic ONLY (never BatchingStatic, never OccluderStatic, never MeshCollider!)
                    GameObjectUtility.SetStaticEditorFlags(renderer.gameObject, StaticEditorFlags.OccludeeStatic);
                    occludeeOnlyCount++;
                }
                else if (!isAnimatedGateChild)
                {
                    if (isMajorOccluder)
                    {
                        GameObjectUtility.SetStaticEditorFlags(renderer.gameObject, occluderFlags);
                        occluderCount++;
                    }
                    else
                    {
                        GameObjectUtility.SetStaticEditorFlags(renderer.gameObject, occludeeOnlyFlags);
                        occludeeOnlyCount++;
                    }
                }

                // PERF-002: Distance-culling LODGroup on every Season_Summer_Foliage node (no mesh simplifier on leaves!)
                if (renderer.name.StartsWith("Season_Summer_Foliage", StringComparison.Ordinal))
                {
                    float cullFrac = renderer.name.Contains("Leaves") ? 0.025f :
                        (renderer.name.Contains("CC0 :: Shrub") ? 0.020f : 0.015f);
                    var lg = renderer.gameObject.AddComponent<LODGroup>();
                    lg.fadeMode = LODFadeMode.CrossFade;
                    lg.SetLODs(new[] { new LOD(cullFrac, new Renderer[] { renderer }) });
                    lg.RecalculateBounds();
                    lodGroups++;
                }

                // PERF-001: Generate automatic LODGroups via Whinarn/UnityMeshSimplifier (MIT) for heavy trees & CC0 props
                bool isVegetationOrCar = renderer.name.Contains("Maple") || renderer.name.Contains("Birch") ||
                    renderer.name.Contains("Tree") || renderer.name.StartsWith("CC0 :: Shrub", StringComparison.Ordinal) ||
                    renderer.name.StartsWith("CC0 :: ParkedCar", StringComparison.Ordinal) ||
                    renderer.name.StartsWith("CC0 :: StreetLamp", StringComparison.Ordinal);
                bool isSmallProp = renderer.name.StartsWith("CC0 :: TrashCan", StringComparison.Ordinal) ||
                    renderer.name.StartsWith("CC0 :: SecurityCam", StringComparison.Ordinal) ||
                    renderer.name.StartsWith("CC0 :: ManholeCover", StringComparison.Ordinal) ||
                    renderer.name.StartsWith("CC0 :: UtilityBox", StringComparison.Ordinal);

                if (isVegetationOrCar && !isSeasonalNode && triCount > 1200)
                {
                    try
                    {
                        // VIS-004: Disable SmartLink so UnityMeshSimplifier NEVER bridges distant birch/maple twigs into white sail triangles!
                        var simpOpts = SimplificationOptions.Default;
                        simpOpts.EnableSmartLink = false;
                        simpOpts.PreserveBorderEdges = true;
                        bool isTreeBark = renderer.name.Contains("Birch") || renderer.name.Contains("Maple") || renderer.name.Contains("Tree");
                        var lodLevels = isTreeBark
                            ? new[]
                            {
                                new LODLevel(0.18f, 1.0f),
                                new LODLevel(0.07f, 0.55f),
                                new LODLevel(0.015f, 0.25f)
                            }
                            : new[]
                            {
                                new LODLevel(0.35f, 1.0f),
                                new LODLevel(0.14f, 0.40f),
                                new LODLevel(0.03f, 0.15f)
                            };
                        // The levels above do not supply explicit renderer arrays.
                        // Collect this fixture's renderer so its glass and bulb reach the LODs.
                        bool collectLampRenderer = renderer.name == "CC0 :: StreetLamp Courtyard 01";
                        LODGenerator.GenerateLODs(renderer.gameObject, lodLevels, collectLampRenderer, simpOpts);
                        lodGroups++;
                    }
                    catch (Exception ex)
                    {
                        Debug.LogWarning("LODGenerator skipped " + renderer.name + ": " + ex.Message);
                    }
                }
                else if (isSmallProp)
                {
                    var lg = renderer.gameObject.AddComponent<LODGroup>();
                    lg.SetLODs(new[] { new LOD(0.015f, new Renderer[] { renderer }) });
                    lg.RecalculateBounds();
                    lodGroups++;
                }

                // PERF-001: Attach MeshColliders strictly to walkable ground, walls, doors/screens and major obstacles
                bool isGroundSurface = renderer.name == "District Ground" || renderer.name == "District Asphalt" ||
                    renderer.name == "District Paving" || renderer.name == "District Grass" ||
                    renderer.name == "House4 facade — Paving" || renderer.name == "House4 facade — Asphalt" ||
                    renderer.name == "House4 facade — Grass" ||
                    renderer.name.Contains("Courtyard Central Lawn") || renderer.name.Contains("Garage Apron Asphalt") ||
                    renderer.name.Contains("Expanded dog park lawn") || renderer.name.Contains("Palisadnik Base Lawn") ||
                    renderer.name.Contains("ENV003C :: Berezhkovskaya Promenade") || renderer.name.Contains("ENV003C :: Berezhkovskaya Bridge Granite Stairs");
                bool needsCollider = !isSeasonalNode && (isGroundSurface ||
                    renderer.name == "Бережковская набережная 4" ||
                    renderer.name.Contains("Ground proxy") ||
                    renderer.name.Contains("Q07 lawn border") ||
                    renderer.name.Contains("Stone base") ||
                    renderer.name.Contains("Door") ||
                    renderer.name.Contains("screen") ||
                    renderer.name.Contains("Building") ||
                    renderer.name.Contains("Бережковская набережная") ||
                    renderer.name.Contains("Киевский вокзал") ||
                    renderer.name.Contains("Garage") ||
                    renderer.name.Contains("Boilerhouse") ||
                    renderer.name.Contains("ParkedCar") ||
                    renderer.name.Contains("curb") ||
                    renderer.name.Contains("Ballerinas Pedestal") ||
                    renderer.name.Contains("Fence with single entrance") ||
                    renderer.name.Contains("DogPark Bench Wood") ||
                    renderer.name.Contains("Palisadnik Green Bridge") ||
                    renderer.name.Contains("Palisadnik Turquoise Wall") ||
                    renderer.name.Contains("Guard booth") ||
                    renderer.name.Contains("Sliding Gate Housing Box") ||
                    renderer.name.Contains("H4010A :: River Storefront Base") ||
                    renderer.name.Contains("H4010A :: South Orange Slope") ||
                    renderer.name.Contains("H4010B :: North Gable Basement") ||
                    renderer.name.Contains("H4010F :: South Gable Plinth") ||
                    renderer.name.Contains("ENV003B :: Building 2A Shell") ||
                    renderer.name.Contains("ENV003B :: Rotunda Shell") ||
                    renderer.name.Contains("YARD031 :: DogPark Square Gazebo") ||
                    renderer.name.Contains("ENV003C :: Berezhkovskaya Granite Wall & Parapet") ||
                    renderer.name == "Gazebo entrance step");

                if (needsCollider)
                {
                    var collider = renderer.gameObject.AddComponent<MeshCollider>();
                    collider.sharedMesh = mesh;
                    if (isGroundSurface)
                    {
                        var collisionMesh = UnityEngine.Object.Instantiate(mesh);
                        var original = mesh.triangles;
                        var both = new int[original.Length * 2];
                        Array.Copy(original, both, original.Length);
                        for (int i = 0; i < original.Length; i += 3)
                        {
                            both[original.Length + i] = original[i];
                            both[original.Length + i + 1] = original[i + 2];
                            both[original.Length + i + 2] = original[i + 1];
                        }
                        collisionMesh.triangles = both;
                        string safeName = System.Text.RegularExpressions.Regex.Replace(renderer.name, @"[^a-zA-Z0-9_\-\.]", "_");
                        string cPath = MatDir + safeName + "_Collision.asset";
                        AssetDatabase.DeleteAsset(cPath);
                        AssetDatabase.CreateAsset(collisionMesh, cPath);
                        collider.sharedMesh = collisionMesh;
                        // PERF-002: Ground normals fixed upward in Blender — keep single-sided back-face culling on visible ground mats!
                    }
                    colliders++;
                }
            }

            foreach (var r in renderers.Where(r => r.name.StartsWith("Export ", StringComparison.Ordinal)).ToArray())
                UnityEngine.Object.DestroyImmediate(r.gameObject);
            renderers = renderers.Where(r => r).ToArray();

            // SEASON-001 (ADR-0002): Verify zero Season_* nodes have BatchingStatic or MeshCollider
            foreach (var r in renderers)
            {
                if (!r.name.StartsWith("Season_", StringComparison.Ordinal)) continue;
                var fl = GameObjectUtility.GetStaticEditorFlags(r.gameObject);
                if ((fl & StaticEditorFlags.BatchingStatic) != 0) seasonalBatched++;
                if (r.GetComponent<MeshCollider>() != null) seasonalColliders++;
            }
            if (seasonalNodes == 0 || seasonalBatched > 0 || seasonalColliders > 0)
                throw new InvalidOperationException($"SEASON_GUARD_AUDIT_FAIL seasonal_nodes={seasonalNodes} batched={seasonalBatched} colliders={seasonalColliders}");
            Debug.Log($"SEASON_GUARD_AUDIT_PASS seasonal_nodes={seasonalNodes} batched={seasonalBatched} colliders={seasonalColliders}");

            // Attach LitMotion InteractiveGate controllers + thin oriented BoxColliders (never diagonal world AABB!)
            int interactiveGateCount = 0;
            void SetupInteractiveGate(string rootName, string title, GateMotionKind kind, float angleDeg, Vector3 slideOffset, Vector3 leafAxisWorld, float duration, float radius)
            {
                var root = model.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == rootName);
                if (!root)
                {
                    Debug.LogWarning("InteractiveGate root missing in FBX: " + rootName);
                    return;
                }
                var gate = root.gameObject.AddComponent<InteractiveGate>();
                gate.displayName = title;
                gate.motionKind = kind;
                gate.openAngleDegrees = angleDeg;
                gate.worldSlideOffset = slideOffset;
                gate.durationSeconds = duration;
                gate.interactionRadius = radius;

                var childRenderers = root.GetComponentsInChildren<MeshRenderer>();
                if (childRenderers.Length > 0)
                {
                    // Project all child mesh vertices onto leafAxisWorld & Vector3.up so collider is strictly 0.12 m thick
                    // along the gate leaf plane (prevents invisible wall on asphalt near booth & gates!)
                    Vector3 axis = leafAxisWorld;
                    axis.y = 0f;
                    axis = axis.sqrMagnitude > 1e-4f ? axis.normalized : Vector3.right;
                    Vector3 normal = Vector3.Cross(Vector3.up, axis).normalized;

                    float minA = float.MaxValue, maxA = float.MinValue;
                    float minY = float.MaxValue, maxY = float.MinValue;
                    float minN = float.MaxValue, maxN = float.MinValue;
                    foreach (var r in childRenderers)
                    {
                        var mf = r.GetComponent<MeshFilter>();
                        if (!mf || !mf.sharedMesh) continue;
                        var ltow = r.transform.localToWorldMatrix;
                        foreach (var v in mf.sharedMesh.vertices)
                        {
                            var w = ltow.MultiplyPoint3x4(v);
                            float a = Vector3.Dot(w, axis);
                            float n = Vector3.Dot(w, normal);
                            if (a < minA) minA = a; if (a > maxA) maxA = a;
                            if (w.y < minY) minY = w.y; if (w.y > maxY) maxY = w.y;
                            if (n < minN) minN = n; if (n > maxN) maxN = n;
                        }
                    }
                    Vector3 worldCenter = axis * ((minA + maxA) * 0.5f) + Vector3.up * ((minY + maxY) * 0.5f) + normal * ((minN + maxN) * 0.5f);
                    var colGo = new GameObject(rootName + " — ThinCollider");
                    colGo.transform.position = worldCenter;
                    colGo.transform.rotation = Quaternion.LookRotation(normal, Vector3.up);
                    colGo.transform.localScale = Vector3.one;
                    // CRITICAL: worldPositionStays=true cancels 100x FBX parent scale so BoxCollider is 0.12 m thick, not 12 m x 412 m!
                    colGo.transform.SetParent(root, true);
                    var box = colGo.AddComponent<BoxCollider>();
                    box.size = new Vector3(
                        Mathf.Max(0.25f, maxA - minA),
                        Mathf.Max(0.50f, maxY - minY),
                        0.12f);
                    Physics.SyncTransforms();
                    var bsz = box.bounds.size;
                    Debug.Log($"THIN_COLLIDER_AUDIT name={colGo.name} lossyScale={colGo.transform.lossyScale} worldBoundsSize={bsz}");
                    if (bsz.x > 6.5f || bsz.y > 4.0f || bsz.z > 6.5f)
                        throw new InvalidOperationException($"Oversized ThinCollider detected on {colGo.name}: bounds={bsz}");
                    colliders++;
                }
                interactiveGateCount++;
            }

            // Exact canonical AXIS_OUT = (-0.862664, +0.505778) aligned to Sliding Gate Housing Box (YARD-021)
            Vector3 gateSlideDir = (east * -0.862664f + north * 0.505778f).normalized;
            // Relocated dog park wicket sits on the NE fence side (palisadnik bridge): leaf runs along (-0.8628, +0.5055)
            // and swings -90 deg around Unity +Y (CCW from top) = INWARD into the dog park!
            Vector3 dogWicketDir = (east * -0.862664f + north * 0.505778f).normalized;
            SetupInteractiveGate("Vehicle sliding gate root", "въездные ворота (откат в короб)", GateMotionKind.SlideWorldOffset, 0f, gateSlideDir * 4.18f, gateSlideDir, 2.4f, 4.5f);
            SetupInteractiveGate("Pedestrian wicket root", "калитку въезда", GateMotionKind.SwingAroundUpAxis, -90f, Vector3.zero, gateSlideDir, 0.95f, 3.2f);
            SetupInteractiveGate("Wicket hinge pivot.003", "калитку собачьей площадки", GateMotionKind.SwingAroundUpAxis, -90f, Vector3.zero, dogWicketDir, 0.95f, 3.4f);
            Debug.Log("INTERACTIVE_GATES_CONFIGURED count=" + interactiveGateCount);

            var body = renderers.Single(r => r.name == "Бережковская набережная 4");
            if (Mathf.Abs(body.bounds.size.y - 30.35f) > 0.05f)
                throw new InvalidOperationException("House 4 height mismatch: " + body.bounds.size);

            var light = new GameObject("Daylight").AddComponent<Light>();
            light.type = LightType.Directional;
            light.intensity = 1.25f;
            light.shadows = LightShadows.Soft;
            light.shadowStrength = 0.8f;
            light.shadowBias = 0.05f;
            light.shadowNormalBias = 0.2f;
            light.transform.rotation = Quaternion.LookRotation(new Vector3(0.6f, -1f, -0.3f));
            RenderSettings.sun = light;
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = new Color(0.65f, 0.72f, 0.85f);
            RenderSettings.ambientEquatorColor = new Color(0.55f, 0.56f, 0.57f);
            RenderSettings.ambientGroundColor = new Color(0.30f, 0.29f, 0.27f);
            RenderSettings.fog = true;
            RenderSettings.fogColor = new Color(0.67f, 0.75f, 0.82f);
            RenderSettings.fogMode = FogMode.ExponentialSquared;
            RenderSettings.fogDensity = 0.0008f;

            // SEASON-005: ReflectionProbes (courtyard + embankment) & SeasonNightGlowController (F10 Day <-> Evening)
            ReflectionProbe CreateDistrictProbe(string probeName, Vector3 blenderPos, Vector3 boxSize)
            {
                var pGo = new GameObject(probeName);
                pGo.transform.position = Map(blenderPos.x, blenderPos.y, blenderPos.z);
                var rp = pGo.AddComponent<ReflectionProbe>();
                rp.mode = ReflectionProbeMode.Realtime;
                rp.refreshMode = ReflectionProbeRefreshMode.ViaScripting;
                rp.timeSlicingMode = ReflectionProbeTimeSlicingMode.NoTimeSlicing;
                rp.clearFlags = ReflectionProbeClearFlags.SolidColor;
                rp.backgroundColor = new Color(0.58f, 0.68f, 0.80f);
                rp.size = boxSize;
                rp.resolution = 128;
                rp.farClipPlane = 160f;
                rp.shadowDistance = 0f;
                rp.RenderProbe();
                return rp;
            }
            var probeCourtyard = CreateDistrictProbe("ReflectionProbe — Courtyard", new Vector3(-34.0f, -14.0f, 4.00f), new Vector3(95f, 35f, 95f));
            probeCourtyard.blendDistance = 8f;
            var probeCourtyardNorth = CreateDistrictProbe("ReflectionProbe — Courtyard North 2A", new Vector3(-12.0f, 32.0f, 4.00f), new Vector3(95f, 35f, 95f));
            probeCourtyardNorth.farClipPlane = 140f;
            probeCourtyardNorth.blendDistance = 8f;
            var probeEmbankment = CreateDistrictProbe("ReflectionProbe — Embankment", new Vector3(13.43f, -6.54f, 4.00f), new Vector3(150f, 40f, 140f));
            var probeRiver = CreateDistrictProbe("ReflectionProbe — Moscow River", new Vector3(158.24f, -12.62f, 3.00f), new Vector3(420f, 60f, 420f));
            probeRiver.farClipPlane = 450f;

            // VIS-005 (PROCESS-091): Expanded LightProbeGroup (~96 probes covering entrances 1-6, visors, garages, 4s2, gates & embankment — zero APV GPU voxelization!)
            var lpgGo = new GameObject("District LightProbeGroup");
            var lpg = lpgGo.AddComponent<LightProbeGroup>();
            var lpList = new System.Collections.Generic.List<Vector3>();
            var lpAnchors = new[]
            {
                // Courtyard main routes & gates
                new Vector3(-31.07f, -15.22f, 0f), new Vector3(-49.07f, -49.88f, 0f), new Vector3(-42.80f, -26.32f, 0f),
                new Vector3(-39.95f, -10.60f, 0f), new Vector3(-12.42f, 22.53f, 0f), new Vector3(16.17f, 61.41f, 0f),
                new Vector3(-4.20f, -35.62f, 0f), new Vector3(49.98f, 50.86f, 0f), new Vector3(-20.0f, -15.0f, 0f),
                new Vector3(-34.0f, -32.0f, 0f), new Vector3(-29.0f, 15.5f, 0f), new Vector3(4.63f, 49.63f, 0f),
                new Vector3(9.54f, -4.27f, 0f), new Vector3(34.27f, 60.65f, 0f), new Vector3(-52.46f, -30.10f, 0f),
                new Vector3(-18.0f, 42.0f, 0f), new Vector3(26.0f, 20.0f, 0f), new Vector3(-35.0f, 2.0f, 0f),
                new Vector3(0.0f, 30.0f, 0f), new Vector3(42.0f, 57.0f, 0f),
                // Entrances 1-6 niches & visor exterior steps along House 4 courtyard facade
                new Vector3(-30.5f, -37.0f, 0f), new Vector3(-34.0f, -35.5f, 0f),
                new Vector3(-23.0f, -19.5f, 0f), new Vector3(-26.5f, -18.0f, 0f),
                new Vector3(-15.5f, -2.0f, 0f),  new Vector3(-19.0f, -0.5f, 0f),
                new Vector3(-8.0f, 15.5f, 0f),   new Vector3(-11.5f, 17.0f, 0f),
                new Vector3(-0.5f, 33.0f, 0f),   new Vector3(-4.0f, 34.5f, 0f),
                new Vector3(7.0f, 50.5f, 0f),    new Vector3(3.5f, 52.0f, 0f),
                // Garages, Mural A07, Boilerhouse 4s2, Bike Shed A06, Palisadnik, DogPark
                new Vector3(-46.0f, -12.0f, 0f), new Vector3(-54.0f, -14.0f, 0f),
                new Vector3(-38.0f, 14.0f, 0f),  new Vector3(-24.0f, 28.0f, 0f),
                new Vector3(-47.0f, -40.0f, 0f), new Vector3(-56.0f, -24.0f, 0f),
                // River storefronts & Embankment
                new Vector3(1.5f, -18.0f, 0f),   new Vector3(10.0f, 4.0f, 0f),
                new Vector3(18.0f, 24.0f, 0f),   new Vector3(26.0f, 42.0f, 0f),
                new Vector3(55.0f, -20.0f, 0f),  new Vector3(62.0f, 25.0f, 0f),
            };
            foreach (var a in lpAnchors)
            {
                lpList.Add(Map(a.x, a.y, 1.6f));
                lpList.Add(Map(a.x, a.y, 5.2f));
            }
            lpg.probePositions = lpList.ToArray();

            // PERF-002: Bounded OcclusionArea covering courtyard + embankment routes F1-F8 for fast, RAM-safe Umbra bake
            var occAreaGo = new GameObject("District OcclusionArea");
            occAreaGo.transform.position = Map(0f, 20f, 16f);
            var occArea = occAreaGo.AddComponent<OcclusionArea>();
            occArea.size = new Vector3(240f, 36f, 260f);

            // SEASON-004 + VIS-002: Ensure URP Renderer has PostProcessData & ScreenSpaceAmbientOcclusion (SSAO)
            var rendererData = AssetDatabase.LoadAssetAtPath<UniversalRendererData>("Assets/Game/Settings/DistrictRenderer.asset");
            if (rendererData != null)
            {
                bool rendererDirty = false;
                if (rendererData.postProcessData == null)
                {
                    var ppData = AssetDatabase.LoadAssetAtPath<PostProcessData>("Packages/com.unity.render-pipelines.universal/Runtime/Data/PostProcessData.asset");
                    if (ppData != null) { rendererData.postProcessData = ppData; rendererDirty = true; }
                }
                bool hasSsao = rendererData.rendererFeatures != null &&
                    rendererData.rendererFeatures.Any(f => f != null && f.GetType().Name.Contains("AmbientOcclusion"));
                if (!hasSsao)
                {
                    var ssaoType = typeof(UniversalRendererData).Assembly.GetType("UnityEngine.Rendering.Universal.ScreenSpaceAmbientOcclusion");
                    if (ssaoType != null)
                    {
                        var ssao = ScriptableObject.CreateInstance(ssaoType) as ScriptableRendererFeature;
                        if (ssao != null)
                        {
                            ssao.name = "DistrictSSAO";
                            AssetDatabase.AddObjectToAsset(ssao, rendererData);
                            rendererData.rendererFeatures.Add(ssao);
                            rendererData.SetDirty();
                            rendererDirty = true;
                            Debug.Log("VIS002_SSAO_ADDED");
                        }
                    }
                }
                if (rendererDirty) EditorUtility.SetDirty(rendererData);
            }
            // VIS-007: Global Post-Processing Volume ('35MM Look' — fixes missing AddObjectToAsset serialization bug!)
            var volGo = new GameObject("Global PostProcess Volume");
            var ppVol = volGo.AddComponent<Volume>();
            ppVol.isGlobal = true;
            var volProfilePath = "Assets/Game/Art/Seasons/DistrictPostProcessProfile.asset";
            Directory.CreateDirectory("Assets/Game/Art/Seasons");
            var volProfile = AssetDatabase.LoadAssetAtPath<VolumeProfile>(volProfilePath);
            if (!volProfile)
            {
                volProfile = ScriptableObject.CreateInstance<VolumeProfile>();
                AssetDatabase.CreateAsset(volProfile, volProfilePath);
            }
            // Strip any broken {fileID: 0} null slots left over from previous builds
            volProfile.components.RemoveAll(c => c == null);
            T EnsureVolumeComponent<T>() where T : VolumeComponent
            {
                if (!volProfile.TryGet<T>(out var comp) || comp == null)
                {
                    comp = volProfile.Add<T>(true);
                    AssetDatabase.AddObjectToAsset(comp, volProfile);
                }
                else if (string.IsNullOrEmpty(AssetDatabase.GetAssetPath(comp)))
                {
                    AssetDatabase.AddObjectToAsset(comp, volProfile);
                }
                comp.active = true;
                return comp;
            }
            var tone = EnsureVolumeComponent<Tonemapping>();
            tone.mode.overrideState = true; tone.mode.value = TonemappingMode.ACES;
            var colorAdj = EnsureVolumeComponent<ColorAdjustments>();
            colorAdj.postExposure.overrideState = true; colorAdj.postExposure.value = 0.18f;
            colorAdj.contrast.overrideState = true; colorAdj.contrast.value = 8f;
            colorAdj.saturation.overrideState = true; colorAdj.saturation.value = -13f;
            colorAdj.colorFilter.overrideState = true; colorAdj.colorFilter.value = new Color(0.97f, 0.99f, 1.02f);
            var vig = EnsureVolumeComponent<Vignette>();
            vig.intensity.overrideState = true; vig.intensity.value = 0.20f;
            vig.smoothness.overrideState = true; vig.smoothness.value = 0.45f;
            vig.color.overrideState = true; vig.color.value = new Color(0.04f, 0.05f, 0.07f);
            var grain = EnsureVolumeComponent<FilmGrain>();
            grain.type.overrideState = true; grain.type.value = FilmGrainLookup.Thin1;
            grain.intensity.overrideState = true; grain.intensity.value = 0.12f;
            grain.response.overrideState = true; grain.response.value = 0.80f;
            var bloom = EnsureVolumeComponent<Bloom>();
            bloom.threshold.overrideState = true; bloom.threshold.value = 0.95f;
            bloom.intensity.overrideState = true; bloom.intensity.value = 0.28f;
            bloom.scatter.overrideState = true; bloom.scatter.value = 0.68f;
            bloom.highQualityFiltering.overrideState = true; bloom.highQualityFiltering.value = true;
            var lgg = EnsureVolumeComponent<LiftGammaGain>();
            lgg.lift.overrideState = true; lgg.lift.value = new Vector4(0.012f, 0.015f, 0.022f, 0.015f);
            EditorUtility.SetDirty(volProfile);
            AssetDatabase.SaveAssets();
            ppVol.sharedProfile = volProfile;
            int validVolComps = volProfile.components.Count(c => c != null);
            if (validVolComps < 6)
                throw new InvalidOperationException($"VIS007_POSTPROCESS_FAIL valid_components={validVolComps}");
            Debug.Log($"VIS007_POSTPROCESS_PASS components={validVolComps}");

            // VIS-007: 6 warm non-shadow entrance canopy lights (2500K) + soft Fake Snow Bounce light pools
            var entranceWarmLightsRoot = new GameObject("EntranceWarmLightsRoot");
            var entranceLightPoolsRoot = new GameObject("EntranceLightPoolsRoot");
            string poolTexPath = "Assets/Game/Art/Seasons/Textures/WarmLightPool_Soft.png";
            var poolImp = AssetImporter.GetAtPath(poolTexPath) as TextureImporter;
            if (poolImp != null && (!poolImp.alphaIsTransparency || poolImp.wrapMode != TextureWrapMode.Clamp))
            {
                poolImp.alphaIsTransparency = true; poolImp.wrapMode = TextureWrapMode.Clamp; poolImp.SaveAndReimport();
            }
            var poolTex = AssetDatabase.LoadAssetAtPath<Texture2D>(poolTexPath);
            string poolMatPath = "Assets/Game/Art/Seasons/WarmLightPool.mat";
            var poolMat = AssetDatabase.LoadAssetAtPath<Material>(poolMatPath);
            var unlitShader = Shader.Find("Universal Render Pipeline/Unlit");
            if (!poolMat && unlitShader) { poolMat = new Material(unlitShader); AssetDatabase.CreateAsset(poolMat, poolMatPath); }
            if (poolMat && unlitShader)
            {
                poolMat.shader = unlitShader;
                poolMat.SetColor("_BaseColor", new Color(1.0f, 0.72f, 0.36f, 0.18f));
                if (poolTex) { poolMat.SetTexture("_BaseMap", poolTex); poolMat.mainTexture = poolTex; }
                poolMat.SetFloat("_Surface", 1f);
                poolMat.SetFloat("_Blend", 2f); // Additive
                poolMat.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
                poolMat.SetFloat("_DstBlend", (float)BlendMode.One);
                poolMat.SetFloat("_ZWrite", 0f);
                poolMat.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
                poolMat.SetOverrideTag("RenderType", "Transparent");
                poolMat.renderQueue = (int)RenderQueue.Transparent;
                EditorUtility.SetDirty(poolMat);
            }
            var entranceAnchorsB = new[]
            {
                new Vector3(-31.2f, -36.5f, 2.65f),
                new Vector3(-23.8f, -19.2f, 2.65f),
                new Vector3(-16.2f, -1.8f, 2.65f),
                new Vector3(-8.8f, 15.8f, 2.65f),
                new Vector3(-1.3f, 33.2f, 2.65f),
                new Vector3(6.2f, 50.6f, 2.65f),
            };
            for (int ei = 0; ei < entranceAnchorsB.Length; ei++)
            {
                var bp = entranceAnchorsB[ei];
                var lGo = new GameObject($"EntranceWarmLight_{ei + 1}");
                lGo.transform.SetParent(entranceWarmLightsRoot.transform, false);
                lGo.transform.position = Map(bp.x, bp.y, bp.z);
                var pt = lGo.AddComponent<Light>();
                pt.type = LightType.Point;
                pt.color = new Color(1.0f, 0.74f, 0.40f);
                pt.intensity = 3.2f;
                pt.range = 5.5f;
                pt.shadows = LightShadows.None;

                if (poolMat)
                {
                    var qGo = GameObject.CreatePrimitive(PrimitiveType.Quad);
                    qGo.name = $"EntranceLightPool_{ei + 1}";
                    UnityEngine.Object.DestroyImmediate(qGo.GetComponent<Collider>());
                    qGo.transform.SetParent(entranceLightPoolsRoot.transform, false);
                    qGo.transform.position = Map(bp.x - 1.2f, bp.y + 0.5f, 0.04f);
                    qGo.transform.rotation = Quaternion.Euler(90f, 0f, 0f);
                    qGo.transform.localScale = new Vector3(4.2f, 4.2f, 1f);
                    var qr = qGo.GetComponent<MeshRenderer>();
                    qr.sharedMaterial = poolMat;
                    qr.shadowCastingMode = ShadowCastingMode.Off;
                    qr.receiveShadows = false;
                }
            }

            // SEASON-004: 8 local evening URP Point Lights (off by day, enabled on F10 Evening)
            var eveningLightsRoot = new GameObject("EveningLightsRoot");
            void AddEveningLight(string lname, Vector3 bPos, Color col, float intensity, float range)
            {
                var lGo = new GameObject(lname);
                lGo.transform.SetParent(eveningLightsRoot.transform, false);
                lGo.transform.position = Map(bPos.x, bPos.y, bPos.z);
                var pt = lGo.AddComponent<Light>();
                pt.type = LightType.Point;
                pt.color = col;
                pt.intensity = intensity;
                pt.range = range;
                pt.shadows = LightShadows.None;
            }
            AddEveningLight("EveningLight — Entry5 Warm", new Vector3(-24.58f, -19.96f, 4.20f), new Color(1.0f, 0.78f, 0.48f), 14f, 18f);
            AddEveningLight("EveningLight — SouthGate Warm", new Vector3(-47.77f, -43.69f, 3.80f), new Color(1.0f, 0.78f, 0.50f), 14f, 18f);
            AddEveningLight("EveningLight — CentralDrive Warm", new Vector3(-7.39f, 17.26f, 4.50f), new Color(1.0f, 0.80f, 0.52f), 16f, 22f);
            AddEveningLight("EveningLight — NorthTrioGate Warm", new Vector3(34.27f, 60.65f, 4.20f), new Color(1.0f, 0.78f, 0.50f), 14f, 18f);
            AddEveningLight("EveningLight — RiverStorefront Warm", new Vector3(0.87f, -20.04f, 4.20f), new Color(1.0f, 0.85f, 0.65f), 18f, 24f);
            AddEveningLight("EveningLight — EconomikaDogPark CoolLED", new Vector3(-62.34f, -27.03f, 5.20f), new Color(0.75f, 0.88f, 1.0f), 16f, 22f);
            AddEveningLight("EveningLight — EuropeBridge GreenLED", new Vector3(60.67f, 70.09f, 2.20f), new Color(0.30f, 1.0f, 0.52f), 11f, 20f);
            AddEveningLight("EveningLight — RadissonAtrium Purple", new Vector3(21.91f, 87.02f, 14.00f), new Color(0.78f, 0.42f, 1.0f), 28f, 36f);
            // VIS-009: Warm 2500K evening pools on Europe Sq 5-globe streetlamps (unity-pbr20-14)
            AddEveningLight("EveningLight — EuropeSq Lamp South", new Vector3(53.03f, 62.98f, 4.92f), new Color(1.0f, 0.72f, 0.38f), 18f, 22f);
            AddEveningLight("EveningLight — EuropeSq Lamp Mid", new Vector3(60.11f, 75.06f, 4.92f), new Color(1.0f, 0.72f, 0.38f), 18f, 22f);
            AddEveningLight("EveningLight — EuropeSq Lamp East", new Vector3(69.30f, 65.03f, 4.92f), new Color(1.0f, 0.72f, 0.38f), 16f, 22f);
            eveningLightsRoot.SetActive(false);

            var nightCtrl = new GameObject("SeasonNightGlowController").AddComponent<SeasonNightGlowController>();
            nightCtrl.mainDirectionalLight = light;
            nightCtrl.reflectionProbes = new[] { probeCourtyard, probeCourtyardNorth, probeEmbankment, probeRiver };
            nightCtrl.eveningLightsRoot = eveningLightsRoot;
            if (unlitShader)
            {
                string path = MatDir + "CourtyardLampEveningGlass.mat";
                var glass = AssetDatabase.LoadAssetAtPath<Material>(path);
                if (!glass)
                {
                    glass = new Material(unlitShader);
                    AssetDatabase.CreateAsset(glass, path);
                }
                glass.SetColor("_BaseColor", new Color(1f, 0.66f, 0.36f));
                EditorUtility.SetDirty(glass);
                nightCtrl.courtyardLampEveningGlass = glass;
            }
            nightCtrl.postProcessVolume = ppVol;
            nightCtrl.CaptureInitialState();
            Debug.Log("SEASON005_NIGHT_CONTROLLER_CONFIGURED shader=" + (windowNightShader != null ? windowNightShader.name : "MISSING") + " emissive_mats=" + nightCtrl.EmissiveMaterialCount);

            // VIS-005 + VIS-007: Configure AtmosphericOvercastSky material (seamless horizon-to-fog stitch day & evening)
            string skyMatPath = "Assets/Game/Art/Lighting/OvercastSky.mat";
            Directory.CreateDirectory("Assets/Game/Art/Lighting");
            var overcastSkyMat = AssetDatabase.LoadAssetAtPath<Material>(skyMatPath);
            if (!overcastSkyMat)
            {
                overcastSkyMat = new Material(atmosphericSkyShader);
                AssetDatabase.CreateAsset(overcastSkyMat, skyMatPath);
            }
            overcastSkyMat.shader = atmosphericSkyShader;
            overcastSkyMat.SetColor("_ZenithColor", new Color(0.46f, 0.54f, 0.66f, 1f));
            overcastSkyMat.SetColor("_HorizonColor", new Color(0.72f, 0.77f, 0.84f, 1f));
            overcastSkyMat.SetColor("_GroundColor", new Color(0.64f, 0.69f, 0.76f, 1f));
            overcastSkyMat.SetColor("_CloudTint", new Color(0.86f, 0.90f, 0.95f, 1f));
            overcastSkyMat.SetFloat("_CloudAmount", 0.45f);
            overcastSkyMat.SetFloat("_HorizonBlendHeight", 0.18f);
            EditorUtility.SetDirty(overcastSkyMat);

            // SEASON-002: SeasonController (Winter_Day default, F9 Winter->Spring->Summer, zero .mat dirt)
            var seasonCtrl = new GameObject("SeasonController").AddComponent<SeasonController>();
            seasonCtrl.defaultSeason = SeasonKind.Winter;
            seasonCtrl.mainDirectionalLight = light;
            seasonCtrl.nightGlowController = nightCtrl;
            nightCtrl.seasonController = seasonCtrl;
            seasonCtrl.postProcessVolume = ppVol;
            seasonCtrl.overcastSkyMaterial = overcastSkyMat;
            seasonCtrl.entranceWarmLightsRoot = entranceWarmLightsRoot;
            seasonCtrl.entranceLightPoolsRoot = entranceLightPoolsRoot;
            seasonCtrl.winterSnowCover = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Game/Art/Seasons/Textures/Winter_Snow_Cover.png");
            seasonCtrl.winterAsphaltSlush = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Game/Art/Seasons/Textures/Winter_Asphalt_Slush.png");
            seasonCtrl.winterPavingDusted = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Game/Art/Seasons/Textures/Winter_Paving_Dusted.png");
            seasonCtrl.springGrassThaw = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Game/Art/Seasons/Textures/Spring_Grass_Thaw.png");
            seasonCtrl.springAsphaltWet = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Game/Art/Seasons/Textures/Spring_Asphalt_Wet.png");
            seasonCtrl.InitializeIfNeeded();
            var unsafeSnowMats = seasonCtrl.FindUnsafeWallOrFixtureSnowMaterials();
            if (unsafeSnowMats.Count > 0)
                throw new InvalidOperationException("SEASON_WALL_GUARD FAILED — walls/plinths/lamps classified as snow: " + string.Join(", ", unsafeSnowMats));
            Debug.Log($"SEASON_WALL_GUARD_PASS unsafe_count=0 summer_nodes={seasonCtrl.SummerNodeCount} winter_nodes={seasonCtrl.WinterNodeCount} seasonal_mats={seasonCtrl.TrackedMaterialCount}");

            var actor = new GameObject("Player — reconstruction walk");
            var controller = actor.AddComponent<CharacterController>();
            controller.height = 1.76f;
            controller.radius = 0.3f;
            controller.center = new Vector3(0f, 0.88f, 0f);
            controller.stepOffset = 0.3f;

            var cameraObject = new GameObject("Main Camera");
            cameraObject.tag = "MainCamera";
            cameraObject.transform.SetParent(actor.transform);
            cameraObject.transform.localPosition = Vector3.up * 1.64f;
            var camera = cameraObject.AddComponent<Camera>();
            camera.nearClipPlane = 0.08f;
            camera.farClipPlane = 2000f;
            camera.fieldOfView = 65f;
            camera.useOcclusionCulling = true;
            camera.clearFlags = CameraClearFlags.Skybox;
            camera.backgroundColor = new Color(0.57f, 0.70f, 0.82f);
            var mainCamData = camera.GetUniversalAdditionalCameraData();
            if (mainCamData != null) mainCamData.renderPostProcessing = true;
            cameraObject.AddComponent<AudioListener>();

            // VIS-005 + VIS-008: 14m 2-layer Winter Snowfall (2x2 atlas) + Ground Spindrift + Spring Drizzle + Boiler 4s2 Steam
            var snowGo = new GameObject("WinterSnowfall");
            snowGo.transform.SetParent(actor.transform, false);
            snowGo.transform.localPosition = new Vector3(0f, 8.5f, 0f);
            var snowPs = snowGo.AddComponent<ParticleSystem>();
            var mainPs = snowPs.main;
            mainPs.loop = true;
            mainPs.prewarm = true;
            mainPs.startLifetime = 5.5f;
            mainPs.startSpeed = 1.4f;
            mainPs.startSize = new ParticleSystem.MinMaxCurve(0.03f, 0.075f);
            mainPs.startColor = new Color(0.95f, 0.97f, 1.0f, 0.80f);
            mainPs.maxParticles = 320;
            mainPs.simulationSpace = ParticleSystemSimulationSpace.World;
            var em = snowPs.emission;
            em.rateOverTime = 55f;
            var sh = snowPs.shape;
            sh.shapeType = ParticleSystemShapeType.Box;
            sh.scale = new Vector3(28f, 1.5f, 28f);
            var vel = snowPs.velocityOverLifetime;
            vel.enabled = true;
            vel.x = new ParticleSystem.MinMaxCurve(-0.35f, 0.45f);
            vel.y = new ParticleSystem.MinMaxCurve(-1.35f, -0.85f);
            vel.z = new ParticleSystem.MinMaxCurve(-0.35f, 0.35f);
            var snowNoise = snowPs.noise;
            snowNoise.enabled = true;
            snowNoise.quality = ParticleSystemNoiseQuality.Low;
            snowNoise.strength = 0.32f;
            snowNoise.frequency = 0.45f;
            snowNoise.scrollSpeed = 0.20f;
            var tsa = snowPs.textureSheetAnimation;
            tsa.enabled = true;
            tsa.mode = ParticleSystemAnimationMode.Grid;
            tsa.numTilesX = 2;
            tsa.numTilesY = 2;
            tsa.startFrame = new ParticleSystem.MinMaxCurve(0f, 0.99f);
            tsa.frameOverTime = new ParticleSystem.MinMaxCurve(0f);

            var psRend = snowGo.GetComponent<ParticleSystemRenderer>();
            var particleShader = Shader.Find("Universal Render Pipeline/Particles/Unlit") ?? Shader.Find("Sprites/Default");
            Material MakeSoftParticleMat(string matPath, string texPath, Color col)
            {
                var imp = AssetImporter.GetAtPath(texPath) as TextureImporter;
                if (imp != null && (!imp.alphaIsTransparency || imp.wrapMode != TextureWrapMode.Clamp))
                {
                    imp.alphaIsTransparency = true; imp.wrapMode = TextureWrapMode.Clamp; imp.SaveAndReimport();
                }
                var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(texPath);
                var m = AssetDatabase.LoadAssetAtPath<Material>(matPath);
                if (!m) { m = new Material(particleShader); AssetDatabase.CreateAsset(m, matPath); }
                m.shader = particleShader;
                m.SetColor("_BaseColor", col);
                if (tex != null) { m.SetTexture("_BaseMap", tex); m.mainTexture = tex; }
                m.SetFloat("_Surface", 1f);
                m.SetFloat("_Blend", 0f);
                m.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
                m.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
                m.SetFloat("_ZWrite", 0f);
                m.SetFloat("_AlphaClip", 0f);
                m.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
                m.DisableKeyword("_ALPHATEST_ON");
                m.SetOverrideTag("RenderType", "Transparent");
                m.renderQueue = (int)RenderQueue.Transparent;
                EditorUtility.SetDirty(m);
                return m;
            }
            Material snowAtlasMat = null;
            Material softPuffMat = null;
            if (psRend && particleShader)
            {
                snowAtlasMat = MakeSoftParticleMat("Assets/Game/Art/Seasons/WinterSnowflake.mat", "Assets/Game/Art/Seasons/Textures/Winter_Snowflake_Atlas2x2.png", new Color(0.96f, 0.98f, 1.0f, 0.85f));
                softPuffMat = MakeSoftParticleMat("Assets/Game/Art/Seasons/SoftAtmospherePuff.mat", "Assets/Game/Art/Seasons/Textures/Winter_Snowflake_Soft.png", new Color(0.94f, 0.96f, 0.99f, 0.35f));
                psRend.sharedMaterial = snowAtlasMat;
                psRend.maxParticleSize = 0.045f;
            }
            seasonCtrl.winterSnowfallParticles = snowPs;

            // VIS-008: Low ground snow spindrift (0.05..0.55m height, maxParticles=60, Winter only)
            var spindriftGo = new GameObject("WinterGroundSpindrift");
            spindriftGo.transform.SetParent(actor.transform, false);
            spindriftGo.transform.localPosition = new Vector3(0f, 0.30f, 0f);
            var spindriftPs = spindriftGo.AddComponent<ParticleSystem>();
            var spMain = spindriftPs.main;
            spMain.loop = true; spMain.prewarm = true;
            spMain.startLifetime = new ParticleSystem.MinMaxCurve(2.6f, 3.8f);
            spMain.startSpeed = 0.25f;
            spMain.startSize = new ParticleSystem.MinMaxCurve(0.35f, 0.78f);
            spMain.startColor = new Color(0.92f, 0.95f, 0.99f, 0.14f);
            spMain.maxParticles = 60;
            spMain.simulationSpace = ParticleSystemSimulationSpace.World;
            var spEm = spindriftPs.emission; spEm.rateOverTime = 14f;
            var spSh = spindriftPs.shape; spSh.shapeType = ParticleSystemShapeType.Box; spSh.scale = new Vector3(16f, 0.48f, 16f);
            var spVel = spindriftPs.velocityOverLifetime; spVel.enabled = true;
            spVel.x = new ParticleSystem.MinMaxCurve(1.4f, 2.6f);
            spVel.y = new ParticleSystem.MinMaxCurve(-0.04f, 0.09f);
            spVel.z = new ParticleSystem.MinMaxCurve(0.3f, 0.9f);
            // VIS-009: Smooth fade-in/out so spindrift never pops
            var spCol = spindriftPs.colorOverLifetime; spCol.enabled = true;
            var spGrad = new Gradient();
            spGrad.SetKeys(
                new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) },
                new[] { new GradientAlphaKey(0f, 0f), new GradientAlphaKey(1f, 0.18f), new GradientAlphaKey(1f, 0.72f), new GradientAlphaKey(0f, 1f) }
            );
            spCol.color = new ParticleSystem.MinMaxGradient(spGrad);
            var spRend = spindriftGo.GetComponent<ParticleSystemRenderer>();
            if (spRend && softPuffMat) { spRend.sharedMaterial = softPuffMat; spRend.maxParticleSize = 0.12f; }
            seasonCtrl.winterSpindriftParticles = spindriftPs;

            // VIS-005: Spring Drizzle (active only in Spring, StretchedBillboard, maxParticles=240)
            var drizzleGo = new GameObject("SpringDrizzle");
            drizzleGo.transform.SetParent(actor.transform, false);
            drizzleGo.transform.localPosition = new Vector3(0f, 9.5f, 0f);
            var drizzlePs = drizzleGo.AddComponent<ParticleSystem>();
            var drMain = drizzlePs.main;
            drMain.loop = true; drMain.prewarm = false;
            drMain.startLifetime = 1.4f; drMain.startSpeed = 0.2f;
            drMain.startSize = 0.014f;
            drMain.startColor = new Color(0.84f, 0.89f, 0.95f, 0.32f);
            drMain.maxParticles = 240;
            drMain.simulationSpace = ParticleSystemSimulationSpace.World;
            var drEm = drizzlePs.emission; drEm.rateOverTime = 70f;
            var drSh = drizzlePs.shape; drSh.shapeType = ParticleSystemShapeType.Box; drSh.scale = new Vector3(24f, 1f, 24f);
            var drVel = drizzlePs.velocityOverLifetime; drVel.enabled = true;
            drVel.x = new ParticleSystem.MinMaxCurve(0.2f, 0.5f);
            drVel.y = new ParticleSystem.MinMaxCurve(-9.2f, -7.4f);
            drVel.z = new ParticleSystem.MinMaxCurve(-0.2f, 0.2f);
            var drRend = drizzleGo.GetComponent<ParticleSystemRenderer>();
            if (drRend && softPuffMat)
            {
                drRend.sharedMaterial = softPuffMat;
                drRend.renderMode = ParticleSystemRenderMode.Stretch;
                drRend.lengthScale = 6.0f;
            }
            drizzlePs.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            seasonCtrl.springDrizzleParticles = drizzlePs;

            // VIS-008 + VIS-009: Soft boiler steam plume pinned strictly to north roof deflector of 4s2 (-36.21, 17.93, 4.85)
            var boiler4s2Renderer = renderers.FirstOrDefault(r => r.name.IndexOf("Boilerhouse", StringComparison.OrdinalIgnoreCase) >= 0 || r.name.IndexOf("YARD030", StringComparison.OrdinalIgnoreCase) >= 0);
            Vector3 boilerCenterW = boiler4s2Renderer != null ? boiler4s2Renderer.bounds.center : Map(-33.5f, 13.5f, 1.8f);
            Vector3 boilerSteamW = Map(-36.21f, 17.93f, 4.85f);
            var steamGo = new GameObject("Boiler4s2Steam");
            steamGo.transform.position = boilerSteamW;
            var steamPs = steamGo.AddComponent<ParticleSystem>();
            var stMain = steamPs.main;
            stMain.loop = true; stMain.prewarm = true;
            stMain.startLifetime = new ParticleSystem.MinMaxCurve(4.5f, 6.2f);
            stMain.startSpeed = new ParticleSystem.MinMaxCurve(0.45f, 0.70f);
            stMain.startSize = new ParticleSystem.MinMaxCurve(0.55f, 1.10f);
            stMain.startColor = new Color(0.92f, 0.94f, 0.97f, 0.22f);
            stMain.maxParticles = 32;
            stMain.simulationSpace = ParticleSystemSimulationSpace.World;
            var stEm = steamPs.emission; stEm.rateOverTime = 5.5f;
            var stSh = steamPs.shape; stSh.shapeType = ParticleSystemShapeType.Circle; stSh.radius = 0.18f; stSh.rotation = new Vector3(-90f, 0f, 0f);
            var stVel = steamPs.velocityOverLifetime; stVel.enabled = true;
            stVel.x = new ParticleSystem.MinMaxCurve(0.55f, 0.95f);
            stVel.y = new ParticleSystem.MinMaxCurve(0.40f, 0.65f);
            stVel.z = new ParticleSystem.MinMaxCurve(0.10f, 0.30f);
            var stSize = steamPs.sizeOverLifetime; stSize.enabled = true;
            stSize.size = new ParticleSystem.MinMaxCurve(1f, new AnimationCurve(new Keyframe(0f, 0.55f), new Keyframe(1f, 2.25f)));
            var stCol = steamPs.colorOverLifetime; stCol.enabled = true;
            var stGrad = new Gradient();
            stGrad.SetKeys(
                new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) },
                new[] { new GradientAlphaKey(0f, 0f), new GradientAlphaKey(1f, 0.15f), new GradientAlphaKey(0.85f, 0.58f), new GradientAlphaKey(0f, 1f) }
            );
            stCol.color = new ParticleSystem.MinMaxGradient(stGrad);
            var stRend = steamGo.GetComponent<ParticleSystemRenderer>();
            if (stRend && softPuffMat) { stRend.sharedMaterial = softPuffMat; stRend.maxParticleSize = 0.16f; }
            seasonCtrl.boilerSteamParticles = steamPs;

            // VIS-008: 4 subtle catenary courtyard wires (estimate between 4s2/garages/lamps, < 300 tris, 0 colliders, WindFoliage _WindMode=1)
            if (windFoliageShader != null)
            {
                string wireMatPath = "Assets/Game/Art/Seasons/CatenaryWire.mat";
                var wireMat = AssetDatabase.LoadAssetAtPath<Material>(wireMatPath);
                if (!wireMat) { wireMat = new Material(windFoliageShader); AssetDatabase.CreateAsset(wireMat, wireMatPath); }
                wireMat.shader = windFoliageShader;
                wireMat.SetColor("_BaseColor", new Color(0.06f, 0.06f, 0.07f, 1f));
                wireMat.SetFloat("_Cull", 0f);
                wireMat.SetFloat("_AlphaClip", 0f);
                wireMat.SetFloat("_WindAmp", 0.025f);
                wireMat.SetFloat("_WindFreq", 1.15f);
                wireMat.SetFloat("_WindMode", 1f);
                EditorUtility.SetDirty(wireMat);

                var wiresRoot = new GameObject("CourtyardCatenaryWires");
                void AddCatenarySpan(string wName, Vector3 aB, Vector3 bB, float sag)
                {
                    Vector3 aW = Map(aB.x, aB.y, aB.z);
                    Vector3 bW = Map(bB.x, bB.y, bB.z);
                    const int segs = 10;
                    const float radius = 0.014f;
                    var verts = new System.Collections.Generic.List<Vector3>();
                    var norms = new System.Collections.Generic.List<Vector3>();
                    var uvs = new System.Collections.Generic.List<Vector2>();
                    var tris = new System.Collections.Generic.List<int>();
                    Vector3 side = Vector3.Cross((bW - aW).normalized, Vector3.up).normalized;
                    if (side.sqrMagnitude < 0.01f) side = Vector3.right;
                    for (int s = 0; s <= segs; s++)
                    {
                        float t = (float)s / segs;
                        Vector3 p = Vector3.Lerp(aW, bW, t);
                        p.y -= 4f * sag * t * (1f - t);
                        verts.Add(p - side * radius); norms.Add(Vector3.up); uvs.Add(new Vector2(t, 0f));
                        verts.Add(p + side * radius); norms.Add(Vector3.up); uvs.Add(new Vector2(t, 1f));
                        verts.Add(p + Vector3.up * radius); norms.Add(side); uvs.Add(new Vector2(t, 0.5f));
                        if (s < segs)
                        {
                            int i0 = s * 3;
                            int i1 = (s + 1) * 3;
                            tris.Add(i0); tris.Add(i1); tris.Add(i0 + 1);
                            tris.Add(i0 + 1); tris.Add(i1); tris.Add(i1 + 1);
                            tris.Add(i0 + 1); tris.Add(i1 + 1); tris.Add(i0 + 2);
                            tris.Add(i0 + 2); tris.Add(i1 + 1); tris.Add(i1 + 2);
                        }
                    }
                    var mesh = new Mesh { name = wName };
                    mesh.SetVertices(verts); mesh.SetNormals(norms); mesh.SetUVs(0, uvs); mesh.SetTriangles(tris, 0);
                    mesh.RecalculateBounds();
                    var wGo = new GameObject(wName);
                    wGo.transform.SetParent(wiresRoot.transform, false);
                    wGo.AddComponent<MeshFilter>().sharedMesh = mesh;
                    var mr = wGo.AddComponent<MeshRenderer>();
                    mr.sharedMaterial = wireMat;
                    mr.shadowCastingMode = ShadowCastingMode.Off;
                    GameObjectUtility.SetStaticEditorFlags(wGo, StaticEditorFlags.OccludeeStatic);
                }
                AddCatenarySpan("CatenaryWire_4s2_SouthPole", new Vector3(-34.5f, 10.5f, 3.85f), new Vector3(-40.5f, -4.5f, 5.20f), 0.35f);
                AddCatenarySpan("CatenaryWire_4s2_GarageNorth", new Vector3(-36.0f, 15.0f, 3.85f), new Vector3(-45.5f, 4.0f, 3.45f), 0.28f);
                AddCatenarySpan("CatenaryWire_Drive_Lamp1_2", new Vector3(-40.5f, -4.5f, 5.20f), new Vector3(-34.0f, -24.0f, 5.20f), 0.40f);
                AddCatenarySpan("CatenaryWire_North_4s2_Lamp", new Vector3(-31.0f, 18.0f, 3.85f), new Vector3(-18.0f, 28.0f, 5.20f), 0.38f);
            }

            var v41Renderers = renderers.Where(r => r.name.StartsWith("V41 :: ", StringComparison.Ordinal)).ToArray();
            if (v41Renderers.Length == 0)
                throw new InvalidOperationException("Missing V41 courtyard facade meshes in Unified V41 FBX");
            var v41Bounds = v41Renderers[0].bounds;
            for (int i = 1; i < v41Renderers.Length; i++) v41Bounds.Encapsulate(v41Renderers[i].bounds);

            var doors = renderers
                .Where(r => r.name.IndexOf("entrance", StringComparison.OrdinalIgnoreCase) >= 0
                    && r.name.IndexOf("Door", StringComparison.OrdinalIgnoreCase) >= 0)
                .OrderBy(r => r.name, StringComparer.Ordinal)
                .ToArray();
            Vector3 along;
            Vector3 outward;
            if (doors.Length >= 2)
            {
                along = doors[doors.Length - 1].bounds.center - doors[0].bounds.center;
                along.y = 0f;
                along.Normalize();
                outward = Vector3.Cross(along, Vector3.up).normalized;
                if (Vector3.Dot(outward, doors[0].bounds.center - body.bounds.center) < 0f) outward = -outward;
            }
            else
            {
                // Fallback: derive courtyard normal from V41 section vs House 4 center
                outward = v41Bounds.center - body.bounds.center;
                outward.y = 0f;
                outward = outward.sqrMagnitude > 0.01f ? outward.normalized : -east;
                along = Vector3.Cross(Vector3.up, outward).normalized;
            }
            Debug.Log($"UNIFIED_V41_FRAME doors={doors.Length} along={along} outward={outward} v41={v41Bounds}");

            var entry5Parts = v41Renderers.Where(r => r.name.IndexOf("Entry5", StringComparison.OrdinalIgnoreCase) >= 0).ToArray();
            var entry5Bounds = entry5Parts.Length > 0 ? entry5Parts[0].bounds : v41Bounds;
            for (int i = 1; i < entry5Parts.Length; i++) entry5Bounds.Encapsulate(entry5Parts[i].bounds);
            var entry5Anchor = new Vector3(entry5Bounds.center.x, Mathf.Max(0f, entry5Bounds.min.y), entry5Bounds.center.z);

            var walk = actor.AddComponent<ReconstructionWalk>();
            walk.evidenceDirectory = Path.GetFullPath("Evidence/UnityUnifiedV41");
            walk.courtyardSpawn = Map(-12f, 7f, 0.4f);
            walk.riverSpawn = Map(28f, -24f, 0.4f);
            walk.houseTarget = v41Bounds.center;

            Physics.SyncTransforms();
            Vector3 Ground(Vector3 pt)
            {
                if (!Physics.Raycast(pt + Vector3.up * 40f, Vector3.down, out var hit, 80f))
                    throw new InvalidOperationException("No ground at spawn " + pt);
                return hit.point + Vector3.up * 0.1f;
            }
            walk.courtyardSpawn = Ground(walk.courtyardSpawn);
            walk.riverSpawn = Ground(walk.riverSpawn);

            // PLAY-073: 8 verified route waypoints (F1-F8) — all automatically checked in WALKABILITY_AUDIT below!
            var wpSpecs = new (string label, Vector3 bPos, Vector3 bLook)[]
            {
                ("F1 · Центр двора / Подъезд 5 (V41)", new Vector3(-31.07f, -15.22f, 0f), new Vector3(-21.13f, -21.98f, 2.20f)),
                ("F2 · Южный въезд и консольные ворота", new Vector3(-49.07f, -49.88f, 0f), new Vector3(-47.33f, -43.94f, 1.80f)),
                ("F3 · Собачья площадка и палисадник", new Vector3(-42.80f, -26.32f, 0f), new Vector3(-59.43f, -27.00f, 1.50f)),
                ("F4 · Гаражи, мурал A07 и котельная 4с2", new Vector3(-39.95f, -10.60f, 0f), new Vector3(-40.10f, 3.98f, 1.80f)),
                ("F5 · Спортплощадка и аллея A-08", new Vector3(-12.42f, 22.53f, 0f), new Vector3(-29.11f, 27.67f, 2.20f)),
                ("F6 · Северный выезд, 2А и ротонда", new Vector3(16.17f, 61.41f, 0f), new Vector3(39.45f, 57.61f, 1.80f)),
                ("F7 · Речной фасад: ТРИО и Baxter", new Vector3(-4.20f, -35.62f, 0f), new Vector3(-13.77f, -38.70f, 2.00f)),
                ("F8 · Набережная, пл. Европы и мост", new Vector3(49.98f, 50.86f, 0f), new Vector3(61.75f, 99.60f, 6.00f)),
            };
            walk.waypoints = wpSpecs.Select(w => new WalkWaypoint
            {
                label = w.label,
                position = Ground(Map(w.bPos.x, w.bPos.y, 0f)),
                lookTarget = Map(w.bLook.x, w.bLook.y, w.bLook.z),
            }).ToArray();
            actor.transform.position = walk.waypoints[0].position;

            // AUDIO-001 + VIS-008: Procedural PCM ambient + seasonal footsteps + 4-layer spatial courtyard audio (M mute)
            var audioCtrl = actor.AddComponent<DistrictAudioController>();
            audioCtrl.seasonController = seasonCtrl;
            audioCtrl.nightGlowController = nightCtrl;
            audioCtrl.houseCenterWorld = body.bounds.center;
            audioCtrl.embankmentOutwardDir = -outward;
            audioCtrl.boiler4s2WorldPos = boilerCenterW;
            audioCtrl.metalCreakAnchors = new[]
            {
                Map(-44.0f, -48.0f, 1.6f),
                Map(-40.5f, -31.0f, 1.4f),
                boilerCenterW,
            };
            audioCtrl.kievskyDirWorld = (Map(60f, 210f, 0f) - body.bounds.center).normalized;

            // VIS-005: Intel UHD Graphics FPS Quality Governor (renderScale 0.85..1.0, zero disk .asset dirt)
            var gov = actor.AddComponent<DorogomilovoQualityGovernor>();
            gov.managedParticles = new[] { snowPs, spindriftPs, drizzlePs };

            // Automated walkability audit: verify player CharacterController capsule (r=0.30, h=1.76) is NOT blocked
            // along key courtyard routes (spawn, booth approach, dog park gate approach, garage road turn, Ballerinas, Mural)
            var walkCheckPoints = new (string label, Vector3 blPos)[]
            {
                ("CourtyardSpawn", new Vector3(-12f, 7f, 0f)),
                ("EntranceGateApproach", new Vector3(-43.5f, -52.5f, 0f)),
                ("NearGuardBooth", new Vector3(-41.0f, -43.0f, 0f)),
                ("CourtyardDriveSouth", new Vector3(-34.0f, -32.0f, 0f)),
                ("Entrance5RoadTurn", new Vector3(-20.0f, -15.0f, 0f)),
                ("GarageAccessRoad", new Vector3(-34.0f, -9.0f, 0f)),
                ("InFrontOfMural", new Vector3(-48.5f, -12.5f, 0f)),
                ("NearDogParkGate", new Vector3(-37.46f, -28.60f, 0f)),
                ("InsideDogParkWicket", new Vector3(-41.46f, -32.60f, 0f)),
                ("InsideDogParkCenter", new Vector3(-52.46f, -30.10f, 0f)),
                ("Boilerhouse4s2Entrance", new Vector3(-29.0f, 15.5f, 0f)),
                ("RiverSidewalkTrio", new Vector3(9.54f, -4.27f, 0f)),
                ("SouthGableBaxterWalk", new Vector3(-32.36f, -57.94f, 0f)),
                ("NorthGableSidewalk", new Vector3(42.11f, 57.21f, 0f)),
                ("NorthCourtyardTo2A", new Vector3(4.63f, 49.63f, 0f)),
                ("PLAY073_F1_CourtyardV41", new Vector3(-31.07f, -15.22f, 0f)),
                ("PLAY073_F2_SouthGate", new Vector3(-49.07f, -49.88f, 0f)),
                ("PLAY073_F3_DogPark", new Vector3(-42.80f, -26.32f, 0f)),
                ("PLAY073_F4_MuralA07_4s2", new Vector3(-39.95f, -10.60f, 0f)),
                ("PLAY073_F5_SportsCourt", new Vector3(-12.42f, 22.53f, 0f)),
                ("PLAY073_F6_NorthGate2A", new Vector3(16.17f, 61.41f, 0f)),
                ("PLAY073_F7_RiverBaxter", new Vector3(-4.20f, -35.62f, 0f)),
                ("PLAY073_F8_EuropeSq", new Vector3(49.98f, 50.86f, 0f)),
                ("ENV003C_Promenade", new Vector3(58.14f, -35.07f, 0f)),
            };
            int blockedWalkPts = 0;
            foreach (var wp in walkCheckPoints)
            {
                var g = Ground(Map(wp.blPos.x, wp.blPos.y, 0f));
                Vector3 pBot = g + Vector3.up * 0.45f;
                Vector3 pTop = g + Vector3.up * 1.45f;
                var hits = Physics.OverlapCapsule(pBot, pTop, 0.28f);
                var blockers = hits.Where(c => c.name != "District Ground" && c.name != "District Asphalt" && c.name != "District Paving" && c.name != "District Grass" && c.name != "House4 facade — Paving" && c.name != "House4 facade — Asphalt" && c.name != "House4 facade — Grass" && !c.name.Contains("Courtyard Central Lawn") && !c.name.Contains("Garage Apron Asphalt") && !c.name.Contains("Expanded dog park lawn") && !c.name.Contains("Palisadnik Base Lawn") && !c.name.Contains("ENV003C :: Berezhkovskaya Promenade") && !c.name.Contains("ENV003C :: Berezhkovskaya Bridge Granite Stairs")).ToArray();
                if (blockers.Length > 0)
                {
                    blockedWalkPts++;
                    Debug.LogError($"WALKABILITY_BLOCKED at {wp.label} ({wp.blPos}): " + string.Join(", ", blockers.Select(b => b.name + " bounds=" + b.bounds.size)));
                }
            }
            if (blockedWalkPts > 0)
                throw new InvalidOperationException($"Courtyard walkability audit FAILED: {blockedWalkPts} key points blocked by colliders!");
            Debug.Log($"WALKABILITY_AUDIT_PASS checked={walkCheckPoints.Length} blocked=0");

            Directory.CreateDirectory("Evidence/UnityUnifiedV41");
            var qaCam = new GameObject("Unified V41 QA Camera").AddComponent<Camera>();
            qaCam.clearFlags = CameraClearFlags.SolidColor;
            qaCam.backgroundColor = new Color(0.57f, 0.70f, 0.82f);
            qaCam.nearClipPlane = 0.08f;
            qaCam.farClipPlane = 2000f;

            // 1. Oblique overview of mounted V41 facade + House 4 seamless brick join
            qaCam.transform.position = entry5Anchor + outward * 24f - along * 11f + Vector3.up * 9.0f;
            qaCam.transform.LookAt(v41Bounds.center);
            qaCam.fieldOfView = 52f;
            ReconstructionMaterialReview.Capture(qaCam, "Evidence/UnityUnifiedV41/unity-v41-oblique-first.png", 1200, 960);
            ReconstructionMaterialReview.Capture(qaCam, "Evidence/UnityUnifiedV41/unity-v41-oblique.png", 1200, 960);

            // 2. Close-up of Entry 5 vestibule, perforated screen, visor, glass & grille
            qaCam.transform.position = entry5Anchor + outward * 9.5f - along * 2.4f + Vector3.up * 2.2f;
            qaCam.transform.LookAt(entry5Anchor + Vector3.up * 2.0f);
            qaCam.fieldOfView = 48f;
            ReconstructionMaterialReview.Capture(qaCam, "Evidence/UnityUnifiedV41/unity-v41-entry5.png", 1200, 960);

            // 3. Close-up of Q07 bench lawn border masonry corner in Unity URP
            var q07Obj = renderers.FirstOrDefault(r => r.name.Contains("Q07 lawn border"));
            if (q07Obj != null)
            {
                var qC = q07Obj.bounds.center;
                qaCam.transform.position = qC + outward * 2.15f + along * 0.75f + Vector3.up * 0.85f;
                qaCam.transform.LookAt(qC + Vector3.up * 0.05f);
                qaCam.fieldOfView = 45f;
                ReconstructionMaterialReview.Capture(qaCam, "Evidence/UnityUnifiedV41/unity-q07-closeup.png", 1200, 960);
            }

            // 4. Upgraded Entrance 04 close-up + courtyard row with CC0 props
            var door4 = renderers.FirstOrDefault(r => r.name == "House4 entrance 04 — Door");
            if (door4 != null)
            {
                var d4c = door4.bounds.center;
                qaCam.transform.position = d4c + outward * 8.5f + along * 2.4f + Vector3.up * 1.4f;
                qaCam.transform.LookAt(d4c + Vector3.up * 0.6f);
                qaCam.fieldOfView = 48f;
                ReconstructionMaterialReview.Capture(qaCam, "Evidence/UnityUnifiedV41/unity-entry4-check.png", 1200, 960);

                qaCam.transform.position = d4c - along * 7.5f + outward * 16.5f + Vector3.up * 3.8f;
                qaCam.transform.LookAt(entry5Anchor + along * 4.0f + Vector3.up * 2.0f);
                qaCam.fieldOfView = 50f;
                ReconstructionMaterialReview.Capture(qaCam, "Evidence/UnityUnifiedV41/unity-entrances-row.png", 1200, 960);
            }
            // 5. S7-02 (YARD-010A): Ballerinas, Dog Park, and Palisadnik QA captures
            var ballerinasObj = renderers.FirstOrDefault(r => r.name.Contains("Ballerinas Pedestal"));
            if (ballerinasObj != null)
            {
                var bc = ballerinasObj.bounds.center;
                qaCam.transform.position = bc - outward * 5.2f - along * 2.4f + Vector3.up * 1.9f;
                qaCam.transform.LookAt(bc + Vector3.up * 0.7f);
                qaCam.fieldOfView = 48f;
                ReconstructionMaterialReview.Capture(qaCam, "Evidence/UnityUnifiedV41/unity-yard010a-ballerinas.png", 1200, 960);
            }
            var dogParkObj = renderers.FirstOrDefault(r => r.name.Contains("Fence with single entrance") || r.name.Contains("DogPark Pink Fence"));
            if (dogParkObj != null)
            {
                var dc = dogParkObj.bounds.center;
                qaCam.transform.position = Map(-36.5f, -24.5f, 2.2f);
                qaCam.transform.LookAt(Map(-50.0f, -33.0f, 1.0f));
                qaCam.fieldOfView = 54f;
                ReconstructionMaterialReview.Capture(qaCam, "Evidence/UnityUnifiedV41/unity-yard010a-dogpark.png", 1200, 960);
            }
            var palisadnikObj = renderers.FirstOrDefault(r => r.name.Contains("Flagstone Arched Bridge") || r.name.Contains("Palisadnik Green Bridge"));
            if (palisadnikObj != null)
            {
                qaCam.transform.position = Map(-38.0f, -22.0f, 1.85f);
                qaCam.transform.LookAt(Map(-44.0f, -25.0f, 0.45f));
                qaCam.fieldOfView = 48f;
                ReconstructionMaterialReview.Capture(qaCam, "Evidence/UnityUnifiedV41/unity-yard010a-palisadnik.png", 1200, 960);
            }
            // 6. YARD-010A/B & Sprint 10 refined pass (02.12.2026)
            void CaptureBlenderView(Vector3 pos, Vector3 look, float fov, string file)
            {
                qaCam.transform.position = Map(pos.x, pos.y, pos.z);
                qaCam.transform.LookAt(Map(look.x, look.y, look.z));
                qaCam.fieldOfView = fov;
                ReconstructionMaterialReview.Capture(qaCam, "Evidence/UnityUnifiedV41/" + file, 1200, 960);
            }
            CaptureBlenderView(new Vector3(-44.3f, -52.5f, 1.76f), new Vector3(-40.6f, -44.5f, 1.35f), 46f, "unity-yard010a-entry-pedestrian.png");
            CaptureBlenderView(new Vector3(-41.3f, -47.3f, 1.75f), new Vector3(-37.0f, -43.0f, 1.25f), 39f, "unity-yard010a-booth.png");
            CaptureBlenderView(new Vector3(-43.6f, -26.3f, 1.15f), new Vector3(-44.8f, -23.6f, 0.35f), 37f, "unity-yard010a-foliage.png");
            CaptureBlenderView(new Vector3(-55.4f, -29.9f, 1.55f), new Vector3(-58.8f, -27.9f, 0.45f), 37f, "unity-yard010a-gazebo-step.png");
            // 7. Sprint 10 Courtyard QA views (02.12.2026)
            CaptureBlenderView(new Vector3(-44.5f, -15.5f, 1.7f), new Vector3(-56.0f, -7.8f, 1.15f), 48f, "unity-yard010a-mural.png");
            CaptureBlenderView(new Vector3(-20.0f, -11.0f, 1.65f), new Vector3(-27.8f, -4.0f, 1.25f), 48f, "unity-yard010a-ballerinas.png");
            CaptureBlenderView(new Vector3(-20.0f, -4.0f, 1.75f), new Vector3(-35.5f, 11.5f, 1.65f), 48f, "unity-yard010b-4s2.png");
            CaptureBlenderView(new Vector3(-11.0f, 22.0f, 1.75f), new Vector3(-25.0f, 36.0f, 1.45f), 54f, "unity-yard010b-playgrounds.png");
            CaptureBlenderView(new Vector3(-43.5f, -53.2f, 2.2f), new Vector3(-45.8f, -44.2f, 1.1f), 44f, "unity-yard010a-gate-housing.png");
            CaptureBlenderView(new Vector3(-43.0f, -2.5f, 1.65f), new Vector3(-52.5f, 7.5f, 1.45f), 50f, "unity-yard013-garage-yellow.png");
            CaptureBlenderView(new Vector3(14.5f, 55.0f, 1.65f), new Vector3(21.7f, 51.1f, 1.45f), 46f, "unity-h4009-entrance1.png");
            // 8. Sprint 11 QA views (H4-011 relocated V41 on Entrance 5, restored Entrance 2, YARD-018 north gate, YARD-019 A08 footpath)
            CaptureBlenderView(new Vector3(-30.5f, -14.5f, 1.75f), new Vector3(-21.0f, -21.5f, 2.40f), 54f, "unity-h4011-entrance5-v41.png");
            CaptureBlenderView(new Vector3(2.5f, 37.5f, 1.75f), new Vector3(11.0f, 32.8f, 1.85f), 48f, "unity-h4011-entrance2-restored.png");
            CaptureBlenderView(new Vector3(17.5f, 72.0f, 1.85f), new Vector3(26.0f, 61.0f, 1.30f), 52f, "unity-yard018-north-gate.png");
            CaptureBlenderView(new Vector3(-19.5f, -4.0f, 1.65f), new Vector3(-8.0f, 15.5f, 1.10f), 50f, "unity-yard019-a08-footpath.png");
            // 9. Sprint 12 QA views (YARD-021 aligned gate housing box + clean dog park fence, ENV-003A House 6 Economika)
            CaptureBlenderView(new Vector3(-43.0f, -50.5f, 1.80f), new Vector3(-47.0f, -43.5f, 1.10f), 52f, "unity-yard021-gate-box.png");
            CaptureBlenderView(new Vector3(-55.0f, -35.0f, 2.20f), new Vector3(-80.0f, -40.0f, 6.50f), 56f, "unity-env003a-economika.png");
            // 10. Sprint 13 QA views (H4-010A river storefront & south gable, ENV-003B Building 2A & rotunda, H4-010B north gable)
            CaptureBlenderView(new Vector3(19.90f, -10.33f, 1.75f), new Vector3(5.41f, -1.83f, 2.30f), 54f, "unity-h4010a-river-trio.png");
            CaptureBlenderView(new Vector3(-35.90f, -63.98f, 1.75f), new Vector3(-31.76f, -52.96f, 2.00f), 52f, "unity-h4010a-south-gable-baxter.png");
            CaptureBlenderView(new Vector3(-1.93f, 45.36f, 1.85f), new Vector3(-11.43f, 77.59f, 5.20f), 56f, "unity-env003b-2a-rotunda.png");
            CaptureBlenderView(new Vector3(47.07f, 57.77f, 1.75f), new Vector3(32.07f, 56.92f, 2.80f), 54f, "unity-h4010b-north-gable.png");
            // 11. Sprint 14 QA views (YARD-029 green garage A07 + cat house + Face2 2nd bay; YARD-031 cantilever gate + dogpark alpha mesh & square gazebo)
            CaptureBlenderView(new Vector3(-43.58f, -7.89f, 1.64f), new Vector3(-43.09f, 2.84f, 1.35f), 54f, "unity-yard029-a07-green-garage.png");
            CaptureBlenderView(new Vector3(-34.45f, 4.72f, 1.64f), new Vector3(-39.70f, 3.28f, 0.95f), 50f, "unity-yard029-cat-house-4s2.png");
            CaptureBlenderView(new Vector3(-47.17f, -52.16f, 1.64f), new Vector3(-44.54f, -45.70f, 1.25f), 52f, "unity-yard031-gate-console.png");
            CaptureBlenderView(new Vector3(-49.57f, -25.01f, 1.64f), new Vector3(-59.71f, -27.29f, 1.35f), 54f, "unity-yard031-dogpark-gazebo.png");
            CaptureBlenderView(new Vector3(-37.02f, -29.71f, 1.64f), new Vector3(-40.83f, -33.84f, 1.20f), 52f, "unity-yard031-dogpark-wicket.png");
            // 12. Sprint 15 Wave 2-5 QA views (H4-012, YARD-035, YARD-037, H4-010E/F, ENV-003G/H, SEASON-005)
            CaptureBlenderView(new Vector3(-33.98f, -25.11f, 1.85f), new Vector3(-14.83f, -10.84f, 2.20f), 52f, "unity-entrances-row.png");
            CaptureBlenderView(new Vector3(31.25f, 62.42f, 1.65f), new Vector3(40.06f, 56.67f, 1.45f), 54f, "unity-yard035-ne-gate-inside.png");
            CaptureBlenderView(new Vector3(48.00f, 51.44f, 1.75f), new Vector3(40.29f, 57.47f, 1.45f), 54f, "unity-yard035-ne-gate-outside.png");
            CaptureBlenderView(new Vector3(5.82f, 67.48f, 1.75f), new Vector3(-8.80f, 63.30f, 1.45f), 54f, "unity-yard037-nw-workout.png");
            CaptureBlenderView(new Vector3(-4.20f, -35.62f, 1.65f), new Vector3(-13.77f, -38.70f, 1.85f), 52f, "unity-h4010e-river-baxter.png");
            CaptureBlenderView(new Vector3(-36.88f, -68.62f, 1.80f), new Vector3(-31.76f, -52.96f, 9.50f), 58f, "unity-h4010f-south-upper.png");
            CaptureBlenderView(new Vector3(5.40f, 74.67f, 1.80f), new Vector3(10.34f, 94.96f, 2.20f), 54f, "unity-env003g-north-retaining.png");
            CaptureBlenderView(new Vector3(47.06f, 50.83f, 1.70f), new Vector3(25.90f, 66.14f, 1.60f), 54f, "unity-env003g-trio-drive.png");
            CaptureBlenderView(new Vector3(49.98f, 50.86f, 1.85f), new Vector3(61.75f, 99.60f, 6.00f), 54f, "unity-env003h-europe-sq.png");
            CaptureBlenderView(new Vector3(72.28f, 176.88f, 3.00f), new Vector3(26.30f, 213.12f, 10.50f), 46f, "unity-env003h-christmas-tree.png");
            // SEASON-005 evening preview capture (toggle Evening -> capture -> cleanly restore Day before saving scene!)
            var qaCamData = qaCam.GetUniversalAdditionalCameraData();
            if (qaCamData != null) qaCamData.renderPostProcessing = true;
            qaCam.clearFlags = CameraClearFlags.Skybox;

            // 13. Sprint 16-17 Paired Seasonal, 4s2 & Evening QA views
            seasonCtrl.ApplySeason(SeasonKind.Winter);
            nightCtrl.ApplyEveningState(false);
            CaptureBlenderView(new Vector3(-33.98f, -25.11f, 1.85f), new Vector3(-14.83f, -10.84f, 2.20f), 52f, "unity-s16-winter-day-courtyard.png");
            CaptureBlenderView(new Vector3(-43.58f, -7.89f, 1.64f), new Vector3(-43.09f, 2.84f, 1.35f), 54f, "unity-s16-winter-day-a07.png");
            CaptureBlenderView(new Vector3(-49.57f, -25.01f, 1.64f), new Vector3(-59.71f, -27.29f, 1.35f), 54f, "unity-s16-winter-day-dogpark.png");
            CaptureBlenderView(new Vector3(-4.20f, -35.62f, 1.65f), new Vector3(-13.77f, -38.70f, 1.85f), 52f, "unity-s16-winter-day-river.png");
            CaptureBlenderView(new Vector3(-20.0f, -4.0f, 1.75f), new Vector3(-35.5f, 11.5f, 1.65f), 48f, "unity-s17-4s2-winter.png");

            // Summer Day via F9 logic (foliage restored, snow & Christmas tree hidden)
            seasonCtrl.ApplySeason(SeasonKind.Summer);
            nightCtrl.ApplyEveningState(false);
            CaptureBlenderView(new Vector3(-33.98f, -25.11f, 1.85f), new Vector3(-14.83f, -10.84f, 2.20f), 52f, "unity-s16-summer-day-courtyard.png");
            CaptureBlenderView(new Vector3(-20.0f, -4.0f, 1.75f), new Vector3(-35.5f, 11.5f, 1.65f), 48f, "unity-s17-4s2-summer.png");

            // Winter Evening via F10 logic (selective windows + storefront/signage Bloom + 8 local Point Lights + bridge/Radisson accents)
            seasonCtrl.ApplySeason(SeasonKind.Winter);
            nightCtrl.ApplyEveningState(true);
            qaCam.backgroundColor = new Color(0.19f, 0.18f, 0.21f);
            CaptureBlenderView(new Vector3(26.82f, -7.43f, 2.00f), new Vector3(3.64f, -5.44f, 11.00f), 56f, "unity-s16-winter-evening-river.png");
            CaptureBlenderView(new Vector3(-33.98f, -25.11f, 1.85f), new Vector3(-14.83f, -10.84f, 2.20f), 52f, "unity-s16-winter-evening-courtyard.png");
            CaptureBlenderView(new Vector3(49.98f, 50.86f, 1.85f), new Vector3(61.75f, 99.60f, 6.00f), 56f, "unity-s16-winter-evening-europe.png");
            // 14. Sprint 19 Embankment, River Water & 6-Lane Roadway QA views (Winter Day & Summer Day)
            seasonCtrl.ApplySeason(SeasonKind.Winter);
            nightCtrl.ApplyEveningState(false);
            qaCam.backgroundColor = new Color(0.57f, 0.70f, 0.82f);
            CaptureBlenderView(new Vector3(58.14f, -35.07f, 2.20f), new Vector3(145.0f, 30.0f, -1.50f), 58f, "unity-s19-embankment-winter.png");
            CaptureBlenderView(new Vector3(36.0f, -15.0f, 2.50f), new Vector3(85.0f, 55.0f, 1.80f), 56f, "unity-s19-roadway-winter.png");

            // 15. Sprint 20 (BUG-004 / DEF-12): Mandatory 12-Angle Winter_Day User Feedback QA Suite (strictly in Winter_Day!)
            CaptureBlenderView(new Vector3(-1.93f, 45.36f, 1.85f), new Vector3(-11.43f, 77.59f, 5.20f), 56f, "unity-pbr20-01-2a-winter.png");
            CaptureBlenderView(new Vector3(-11.26f, 26.48f, 1.75f), new Vector3(21.91f, 87.02f, 18.00f), 60f, "unity-pbr20-02-radisson-sky.png");
            CaptureBlenderView(new Vector3(33.89f, 64.93f, 1.75f), new Vector3(21.93f, 60.35f, 2.80f), 54f, "unity-pbr20-03-north-gable.png");
            CaptureBlenderView(new Vector3(49.98f, 50.86f, 1.85f), new Vector3(61.75f, 99.60f, 6.00f), 56f, "unity-pbr20-04-europe-sq.png");
            CaptureBlenderView(new Vector3(-44.30f, -52.50f, 1.76f), new Vector3(-40.60f, -44.50f, 1.35f), 48f, "unity-pbr20-05-south-wicket.png");
            CaptureBlenderView(new Vector3(-18.50f, 5.23f, 1.75f), new Vector3(-7.47f, 1.31f, 4.20f), 54f, "unity-pbr20-06-h4-downspouts-1f.png");
            CaptureBlenderView(new Vector3(-37.02f, -29.71f, 1.64f), new Vector3(-40.83f, -33.84f, 1.20f), 52f, "unity-pbr20-07-dogpark-entry.png");
            CaptureBlenderView(new Vector3(-54.22f, -16.14f, 1.64f), new Vector3(-58.50f, -10.39f, 1.20f), 50f, "unity-pbr20-08-bike-shed.png");
            CaptureBlenderView(new Vector3(-33.26f, 5.77f, 2.15f), new Vector3(-50.92f, -3.59f, 2.80f), 58f, "unity-pbr20-09-garages-roof-4s2.png");
            CaptureBlenderView(new Vector3(-39.50f, -5.50f, 3.20f), new Vector3(-14.15f, -10.08f, 9.50f), 58f, "unity-pbr20-10-courtyard-v41-full.png");
            CaptureBlenderView(new Vector3(-29.34f, 9.49f, 1.64f), new Vector3(-32.88f, 15.11f, 2.05f), 48f, "unity-pbr20-11-4s2-canopy-close.png");
            CaptureBlenderView(new Vector3(-31.80f, -25.11f, 1.85f), new Vector3(-14.83f, -10.84f, 4.50f), 54f, "unity-pbr20-12-winter-snow-sky.png");

            seasonCtrl.ApplySeason(SeasonKind.Summer);
            CaptureBlenderView(new Vector3(58.14f, -35.07f, 2.20f), new Vector3(145.0f, 30.0f, -1.50f), 58f, "unity-s19-embankment-summer.png");

            // Strictly restore clean disk .mat assets before SaveScene/SaveAssets (Play Mode starts in Winter_Day via SeasonController.Start!)
            nightCtrl.ApplyEveningState(false);
            seasonCtrl.ApplySeason(SeasonKind.Summer);
            seasonCtrl.RestoreOriginalMaterials();
            UnityEngine.Object.DestroyImmediate(qaCam.gameObject);

            // PERF-002: Switch ReflectionProbes to IndividualFaces time-slicing for smooth runtime F9/F10 transitions
            probeCourtyard.timeSlicingMode = ReflectionProbeTimeSlicingMode.IndividualFaces;
            probeCourtyardNorth.timeSlicingMode = ReflectionProbeTimeSlicingMode.IndividualFaces;
            probeEmbankment.timeSlicingMode = ReflectionProbeTimeSlicingMode.IndividualFaces;
            probeRiver.timeSlicingMode = ReflectionProbeTimeSlicingMode.IndividualFaces;

            // PERF-002: Verify visible ground materials keep single-sided back-face culling (_Cull == 2)
            int groundDoubleSided = 0;
            foreach (var r in renderers)
            {
                if (r.name == "District Ground" || r.name == "District Asphalt" || r.name == "District Paving" || r.name == "District Grass")
                {
                    foreach (var m in r.sharedMaterials)
                        if (m && m.HasProperty("_Cull") && Mathf.Approximately(m.GetFloat("_Cull"), 0f))
                            groundDoubleSided++;
                }
            }
            if (groundDoubleSided > 0)
                throw new InvalidOperationException($"PERF002_GROUND_CULL_FAIL double_sided={groundDoubleSided}");
            string groundCullStatus = "PASS";

            // PERF-002: Save scene first (Umbra needs valid saved scene path), bake StaticOcclusionCulling, assert umbraDataSize > 0, save again
            EditorSceneManager.SaveScene(scene, ScenePath);
            AssetDatabase.SaveAssets();

            StaticOcclusionCulling.smallestOccluder = 2.0f;
            StaticOcclusionCulling.smallestHole = 0.25f;
            StaticOcclusionCulling.backfaceThreshold = 100f;
            StaticOcclusionCulling.Clear();
            bool occOk = StaticOcclusionCulling.Compute();
            string occAssetPath = Path.ChangeExtension(ScenePath, null) + "/OcclusionCullingData.asset";
            long occAssetBytes = File.Exists(occAssetPath) ? new FileInfo(occAssetPath).Length : 0L;
            long umbraSize = Math.Max((long)StaticOcclusionCulling.umbraDataSize, occAssetBytes);
            Debug.Log($"PERF002_UMBRA_BAKE ok={occOk} umbraDataSize={StaticOcclusionCulling.umbraDataSize} occAssetBytes={occAssetBytes} occluders={occluderCount} occludees={occludeeOnlyCount} lod_groups={lodGroups} light_probes={lpList.Count} ground_cull_back={groundCullStatus}");
            if (!occOk || umbraSize <= 0)
                throw new InvalidOperationException($"PERF002_UMBRA_BAKE_FAIL ok={occOk} umbraDataSize={StaticOcclusionCulling.umbraDataSize} occAssetBytes={occAssetBytes}");

            EditorSceneManager.SaveScene(scene, ScenePath);
            AssetDatabase.SaveAssets();

            File.WriteAllText("Evidence/UnityUnifiedV41/import-result.txt",
                $"IMPORT_PASS\nmeshes={renderers.Length}\nv41_meshes={v41Renderers.Length}\ntriangles={triangles}\ncolliders={colliders}\nlod_groups={lodGroups}\nseasonal_nodes={seasonalNodes}\nseasonal_batched={seasonalBatched}\nseasonal_colliders={seasonalColliders}\noccluders={occluderCount}\noccludees={occludeeOnlyCount}\numbra_data_size={umbraSize}\nreflection_probes=4\nlight_probes={lpList.Count}\nground_cull_back={groundCullStatus}\nhouse_bounds={body.bounds}\nv41_bounds={v41Bounds}\n");
            EditorUtility.UnloadUnusedAssetsImmediate();

            if (!buildPlayer) return;
            BuildSavedPlayer(PlayerPath);
        }

        public static void BuildLightRoute()
        {
            var pipeline = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Game/Art/Lighting/ReconstructionReviewURP.asset");
            if (!pipeline) throw new InvalidDataException("Missing district review pipeline");
            var graphics = GraphicsSettings.defaultRenderPipeline;
            var quality = QualitySettings.renderPipeline;
            try
            {
                GraphicsSettings.defaultRenderPipeline = pipeline;
                QualitySettings.renderPipeline = pipeline;
                BuildSavedPlayer(Array.IndexOf(Environment.GetCommandLineArgs(), "-light026") >= 0 ? "Builds/Light026/Berezhki.exe" : "Builds/Light025Threshold/Berezhki.exe");
            }
            finally
            {
                GraphicsSettings.defaultRenderPipeline = graphics;
                QualitySettings.renderPipeline = quality;
            }
        }

        static void BuildSavedPlayer(string output)
        {
            Directory.CreateDirectory(Path.GetDirectoryName(output));
            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
            {
                scenes = new[] { ScenePath },
                locationPathName = output,
                target = BuildTarget.StandaloneWindows64,
                options = BuildOptions.None
            });
            File.WriteAllText("Evidence/UnityUnifiedV41/build-result.txt",
                $"{report.summary.result}\nerrors={report.summary.totalErrors}\nbytes={report.summary.totalSize}\n");
            if (report.summary.result != BuildResult.Succeeded)
                throw new InvalidOperationException("Unified V41 Windows build failed");
            Debug.Log("UNIFIED_V41_BUILD_PASS " + report.summary.totalSize);
        }

        [Serializable] class S26Part { public float[] rgb; public string mat; public int[] tri; }
        [Serializable] class S26Mesh { public string name; public float[] xyz; public S26Part[] parts; }
        [Serializable] class S26View { public string name; public float[] eye, aim; public float fov; }
        [Serializable] class S26Preview { public S26Mesh[] meshes; public S26View[] views; }

        const string Dir27="Evidence/Sprint27/Visual/";
        const string Scene27="Assets/Game/Scenes/Sprint27District.unity";
        static void MountDistrict(S26Preview src,string folder=null)
        {
            bool persist=folder!=null;
            int index=0;
            Vector3 Map(float[] a,int i=0) => new Vector3(-a[i],a[i+2],-a[i+1]);
            var cache = new System.Collections.Generic.Dictionary<string,Material>();
            foreach (var item in src.meshes)
            {
                if (!item.name.StartsWith("REF066",StringComparison.Ordinal))
                {
                    var existing = GameObject.Find(item.name);
                    if (!existing) throw new InvalidDataException(item.name);
                    existing.SetActive(false);
                }
                var go = new GameObject((persist ? "S27 " : "S26 ") + item.name);
                var mesh = new Mesh { indexFormat=IndexFormat.UInt32 };
                mesh.vertices=Enumerable.Range(0,item.xyz.Length/3).Select(i=>Map(item.xyz,3*i)).ToArray();
                mesh.subMeshCount=item.parts.Length;
                var mats=new Material[item.parts.Length];
                for(int i=0;i<item.parts.Length;i++)
                {
                    var part=item.parts[i];
                    Array.Reverse(part.tri);
                    mesh.SetTriangles(part.tri,i);
                    if(!cache.TryGetValue(part.mat,out var mat))
                    {
                        mat = new Material(Shader.Find("Universal Render Pipeline/Lit"));
                        mat.color = new Color(part.rgb[0],part.rgb[1],part.rgb[2]).gamma;
                        mat.SetFloat("_Smoothness",.27f);
                        if(part.mat=="S26_e9faff"){
                            mat.EnableKeyword("_EMISSION");
                            mat.SetColor("_EmissionColor",new Color(2,3,4));
                        }
                        if(persist)
                        {
                            if(part.mat.Contains("Balcony Cold Glass") || part.mat=="S26_456072")
                            {
                                mat.SetFloat("_Surface",1);
                                mat.SetFloat("_SrcBlend",(float)BlendMode.SrcAlpha);
                                mat.SetFloat("_DstBlend",(float)BlendMode.OneMinusSrcAlpha);
                                mat.SetFloat("_ZWrite",0);
                                mat.SetOverrideTag("RenderType","Transparent");
                                mat.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
                                mat.SetShaderPassEnabled("ShadowCaster",false);
                                mat.renderQueue=(int)RenderQueue.Transparent;
                                var col=mat.color;
                                col.a=.44f;
                                mat.color=col;
                                mat.SetFloat("_Smoothness",.68f);
                            }
                            AssetDatabase.CreateAsset(mat,folder+"/m"+cache.Count+".mat");
                        }
                        cache.Add(part.mat,mat);
                    }
                    mats[i]=mat;
                }
                mesh.RecalculateNormals();
                if(persist) AssetDatabase.CreateAsset(mesh,folder+"/mesh"+(index++)+".asset");
                go.AddComponent<MeshFilter>().sharedMesh=mesh;
                go.AddComponent<MeshRenderer>().sharedMaterials=mats;
            }
        }

        // Remove a single closed box from the imported copy. All UV and material slots survive.
        static void CutBox(string name, Vector3 low, Vector3 high,string file)
        {
            var filter=GameObject.Find(name).GetComponent<MeshFilter>();
            var mesh=UnityEngine.Object.Instantiate(filter.sharedMesh);
            var along=new Vector2(53.57f,91.37f).normalized;
            var outside=new Vector2(-along.y,along.x);
            var inside=mesh.vertices.Select(v=>{
                var w=filter.transform.TransformPoint(v);
                var xy=new Vector2(31.85f-w.x,40.27f-w.z);
                var q=new Vector3(Vector2.Dot(xy,along),Vector2.Dot(xy,outside),w.y);
                return Mathf.Min(Mathf.Abs(q.x-low.x),Mathf.Abs(q.x-high.x))<.005f &&
                    Mathf.Min(Mathf.Abs(q.y-low.y),Mathf.Abs(q.y-high.y))<.005f &&
                    Mathf.Min(Mathf.Abs(q.z-low.z),Mathf.Abs(q.z-high.z))<.005f;
            }).ToArray();
            int removed=0;
            for(int i=0;i<mesh.subMeshCount;i++){
                var tri=mesh.GetTriangles(i);
                var keep=new System.Collections.Generic.List<int>();
                for(int j=0;j<tri.Length;j+=3){
                    if(inside[tri[j]] && inside[tri[j+1]] && inside[tri[j+2]]) removed++;
                    else {keep.Add(tri[j]);keep.Add(tri[j+1]);keep.Add(tri[j+2]);}
                }
                mesh.SetTriangles(keep,i);
            }
            Debug.Log("S27_CUT "+name+" "+removed);
            if(removed!=12) throw new InvalidDataException(name);
            AssetDatabase.CreateAsset(mesh,file);
            filter.sharedMesh=mesh;
        }

        public static void Save27()
        {
            var scene=EditorSceneManager.OpenScene(ScenePath,OpenSceneMode.Single);
            var src=JsonUtility.FromJson<S26Preview>(File.ReadAllText(Dir27+"preview.json"));
            var folder=AssetDatabase.GenerateUniqueAssetPath("Assets/Game/Generated/Sprint27");
            AssetDatabase.CreateFolder("Assets/Game/Generated",Path.GetFileName(folder));
            MountDistrict(src,folder);
            CutBox("H4010E :: River Storefront Gallery, Frieze & Baxter",new Vector3(116.05f,-14.88f,.24f),new Vector3(116.25f,-12.68f,3.28f),folder+"/return.asset");
            CutBox("YARD029 :: Green Garage A07 & Cat House",new Vector3(33.50f,28.16f,.04f),new Vector3(34.06f,28.66f,.36f),folder+"/house.asset");
            AssetDatabase.SaveAssets();
            if(!EditorSceneManager.SaveScene(scene,Scene27,true)) throw new IOException(Scene27);
            Debug.Log("S27_SAVED "+src.meshes.Length+" "+folder);
        }

        [MenuItem("Dorogomilovo/Open verified district and use for local builds")]
        public static void SelectCurrentDistrict() => SelectLocalDistrict(BenchScene29);

        public static void SelectDistrict28() => SelectLocalDistrict(Scene28);
        public static void SelectDistrict27() => SelectLocalDistrict(Scene27);

        static void SelectLocalDistrict(string district)
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode || EditorApplication.isCompiling)
                throw new InvalidOperationException("Wait for edit mode.");
            for (int i=0; i<UnityEngine.SceneManagement.SceneManager.sceneCount; i++)
                if (UnityEngine.SceneManagement.SceneManager.GetSceneAt(i).isDirty)
                    throw new InvalidOperationException("Save open scenes first.");
            if (!AssetDatabase.LoadAssetAtPath<SceneAsset>(district))
                throw new FileNotFoundException(district);
            var setup=EditorSceneManager.GetSceneManagerSetup();
            var original=EditorBuildSettings.scenes;
            try
            {
                var scene=EditorSceneManager.OpenScene(district,OpenSceneMode.Single);
                var roots=scene.GetRootGameObjects().Where(x=>x.name.StartsWith("S27 ",StringComparison.Ordinal)).ToArray();
                if (roots.Length!=15 || !roots.Any(x=>x.name=="S27 REF066FDoors") ||
                    !roots.Any(x=>x.name=="S27 REF066EHouse") || !roots.Any(x=>x.name=="S27 REF066HReturn"))
                    throw new InvalidDataException("Incomplete S27 district");
                foreach (var go in roots)
                {
                    var mesh=go.GetComponent<MeshFilter>().sharedMesh;
                    var mats=go.GetComponent<MeshRenderer>().sharedMaterials;
                    if(!go.activeInHierarchy || !mesh || mesh.subMeshCount!=mats.Length ||
                       mats.Any(m=>!m || !m.shader || m.shader.name=="Hidden/InternalErrorShader"))
                        throw new InvalidDataException(go.name);
                }
                if(district==Scene28 || district==EntryScene29 || district==GarageScene29 || district==BenchScene29){
                    var night=UnityEngine.Object.FindFirstObjectByType<SeasonNightGlowController>();
                    if(!night.eveningLightsRoot.transform.Find("EveningLight — Booth canopy") ||
                       scene.GetRootGameObjects().Count(r=>r.name.StartsWith("CC0 :: StreetLamp Courtyard ") && r.activeSelf)!=5 ||
                       GameObject.Find("S27 REF066HReturn").GetComponent<Renderer>().sharedMaterial.shader.name!="Dorogomilovo/CornerGlass28")
                        throw new InvalidDataException("S28 lighting or glazing missing");
                }
                var list=original.Where(x=>x.path!=district)
                    .Select(x=>new EditorBuildSettingsScene(x.path,false)).ToList();
                list.Insert(0,new EditorBuildSettingsScene(district,true));
                EditorBuildSettings.scenes=list.ToArray();
                if(EditorBuildSettings.scenes.Single(x=>x.enabled).path!=scene.path)
                    throw new InvalidDataException("Wrong build scene");
                Debug.Log("S28_SELECTED "+scene.path+" roots="+roots.Length);
            }
            catch
            {
                EditorBuildSettings.scenes=original;
                if(setup.Length>0 && setup.All(x=>!string.IsNullOrEmpty(x.path)))
                    EditorSceneManager.RestoreSceneManagerSetup(setup);
                throw;
            }
        }

        const string Scene28="Assets/Game/Scenes/Sprint28District.unity";
        const string Dir28="Evidence/Sprint28/Visual/";
        static Vector3 Local28(Vector3 w)
        {
            var xy=new Vector2(31.85f-w.x,40.27f-w.z);
            var axis=new Vector2(53.57f,91.37f).normalized;
            return new Vector3(Vector2.Dot(xy,axis),Vector2.Dot(xy,new Vector2(-axis.y,axis.x)),w.y);
        }

        static void Gallery28(string folder)
        {
            var labels=new[]{"Frame","Brown frame","Frame white","Curtain","Glass","Glass pale","Glass dark","Recess","Doors"};
            var expected=new[]{48,120,120,12,12,24,12,48,48};
            for(int i=0;i<labels.Length;i++)
            {
                bool door=i==8;
                var go=GameObject.Find(door?"S27 REF066FDoors":"House4 facade — "+labels[i]);
                if(!go) throw new InvalidDataException(labels[i]);
                var mf=go.GetComponent<MeshFilter>();
                var old=mf.sharedMesh;
                var mesh=UnityEngine.Object.Instantiate(old);
                var verts=mesh.vertices;
                var cut=new bool[verts.Length];
                int raised=0,removed=0;
                for(int j=0;j<verts.Length;j++)
                {
                    var q=Local28(go.transform.TransformPoint(verts[j]));
                    if(!door)
                        cut[j]=((q.x>28.08f && q.x<29.49f)||(q.x>31.10f && q.x<32.82f)) &&
                               q.y>-.07f && q.y<.27f && ((q.z>24.07f && q.z<25.78f)||(q.z>27.32f && q.z<29.03f));
                    else
                    {
                        float dz=q.z-(q.z<26.5f?23.41f:26.66f);
                        cut[j]=q.y>.143f && q.y<.20f && Mathf.Abs(Mathf.Abs(dz-.78f)-.027f)<.001f;
                        if(q.y>.11f && q.y<.161f && Mathf.Abs(dz-.845f)<.001f)
                        {
                            verts[j]+=go.transform.InverseTransformVector(Vector3.up*1.38f);
                            raised++;
                        }
                    }
                }
                if(door){
                    if(raised!=16)throw new InvalidDataException("Glass vertices "+raised);
                    mesh.vertices=verts;
                }
                for(int sub=0;sub<mesh.subMeshCount;sub++){
                    var t=mesh.GetTriangles(sub);
                    var keep=new System.Collections.Generic.List<int>();
                    for(int j=0;j<t.Length;j+=3)
                        if(cut[t[j]] && cut[t[j+1]] && cut[t[j+2]])removed++;
                        else {keep.Add(t[j]);keep.Add(t[j+1]);keep.Add(t[j+2]);}
                    mesh.SetTriangles(keep,sub);
                }
                Debug.Log("S28_CUT "+labels[i]+" "+removed);
                if(removed!=expected[i])throw new InvalidDataException(go.name+" triangles "+removed);
                AssetDatabase.CreateAsset(mesh,folder+"/gallery"+i+".asset");
                mf.sharedMesh=mesh;
                foreach(var collider in go.GetComponents<MeshCollider>())
                    if(collider.sharedMesh==old)collider.sharedMesh=mesh;
            }
        }

        static void Storefront28(string folder)
        {
            var side=GameObject.Find("S27 REF066HReturn").GetComponent<MeshRenderer>();
            var shop=GameObject.Find("H4010E :: River Storefront Gallery, Frieze & Baxter").GetComponent<MeshRenderer>();
            var glass=new Material(Shader.Find("Dorogomilovo/CornerGlass28"));
            glass.SetColor("_BaseColor",new Color(.83f,.92f,1));
            AssetDatabase.CreateAsset(glass,folder+"/corner.mat");
            var materials=shop.sharedMaterials;
            int index=Array.FindIndex(materials,m=>m.name.Contains("Storefront_Glass"));
            if(index<0)throw new InvalidDataException(string.Join(",",materials.Select(m=>m.name)));
            materials[index]=glass;

            var axis=new Vector3(-53.57f,0,-91.37f).normalized;
            var river=new Vector3(axis.z,0,-axis.x);
            var position=side.bounds.center + axis*1.35f + river*2.7f;
            var cube=CaptureReflection(position,Dir28);
            AssetDatabase.CreateAsset(cube,folder+"/river.asset");
            glass.SetTexture("_Environment",cube);
            EditorUtility.SetDirty(glass);
            shop.sharedMaterials=materials;
            side.sharedMaterial=glass;
        }

        static Cubemap CaptureReflection(Vector3 position,string output)
        {
            var cube=new Cubemap(256,TextureFormat.RGBA32,true);
            var camera=new GameObject("Corner capture").AddComponent<Camera>();
            camera.transform.position=position;
            camera.nearClipPlane=.1f;
            camera.farClipPlane=500;
            camera.clearFlags=CameraClearFlags.SolidColor;
            camera.backgroundColor=new Color(.55f,.65f,.76f);
            camera.enabled=false;
            camera.fieldOfView=90;
            camera.aspect=1;
            var axes=new[]{Vector3.right,Vector3.left,Vector3.up,Vector3.down,Vector3.forward,Vector3.back};
            var rt=RenderTexture.GetTemporary(256,256,24);
            var prior=RenderTexture.active;
            var tex=new Texture2D(256,256,TextureFormat.RGBA32,false);
            camera.targetTexture=rt;
            for(int i=0;i<6;i++)
            {
                camera.transform.rotation=Quaternion.LookRotation(axes[i],i==2?Vector3.back:i==3?Vector3.forward:Vector3.up);
                camera.Render();
                RenderTexture.active=rt;
                tex.ReadPixels(new Rect(0,0,256,256),0,0);
                tex.Apply();
                File.WriteAllBytes(output+"env"+i+".png",tex.EncodeToPNG());
                var pixels=tex.GetPixels();
                for(int y=0;y<128;y++)
                    for(int x=0;x<256;x++){
                        int a=y*256+x,b=(255-y)*256+x;
                        (pixels[a],pixels[b])=(pixels[b],pixels[a]);
                    }
                cube.SetPixels(pixels,(CubemapFace)i);
            }
            camera.targetTexture=null;
            RenderTexture.active=prior;
            RenderTexture.ReleaseTemporary(rt);
            UnityEngine.Object.DestroyImmediate(tex);
            cube.Apply(true,false);
            UnityEngine.Object.DestroyImmediate(camera.gameObject);
            return cube;
        }

        const string GalleryScene29="Assets/Game/Scenes/Sprint29GalleryB.unity";
        const string ShopScene29="Assets/Game/Scenes/Sprint29Shop.unity";
        const string BenchScene29="Assets/Game/Scenes/Sprint30Yard.unity";
        const string GarageScene29="Assets/Game/Scenes/Sprint29Garage.unity";
        public static void AlignGarage29()
        {
            const string folder="Assets/Game/Scenes/Garage29";
            if(File.Exists(GarageScene29)||Directory.Exists(folder))throw new IOException(GarageScene29);
            var scene=EditorSceneManager.OpenScene(ShopScene29,OpenSceneMode.Single);
            AssetDatabase.CreateFolder("Assets/Game/Scenes","Garage29");
            int count=0;
            foreach(var r in UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None))
            {
                if(!r.name.Contains("Courtyard - garages"))continue;
                var mf=r.GetComponent<MeshFilter>();
                var original=mf.sharedMesh;
                var mesh=UnityEngine.Object.Instantiate(original);
                var v=mesh.vertices;
                int moved=0;
                for(int j=0;j<v.Length;j++)
                {
                    var world=r.transform.TransformPoint(v[j]);
                    var q=Local28(world);
                    if(q.x>36)continue;
                    if(q.x<32 || q.y<41.9f || q.y>62.6f)throw new InvalidDataException(r.name);
                    // Match the revised S15 wall while keeping the leaf and seam relief.
                    float delta=(34.89602f-30.25f)*(62.538245f-q.y)/(62.538245f-41.97347f);
                    v[j]=r.transform.InverseTransformPoint(world+new Vector3(53.57f,0,91.37f).normalized*delta);
                    moved++;
                }
                if(moved==0)throw new InvalidDataException(r.name);
                mesh.vertices=v;
                mesh.RecalculateNormals();
                mesh.RecalculateBounds();
                if(mesh.tangents.Length>0 && mesh.uv.Length==v.Length)mesh.RecalculateTangents();
                AssetDatabase.CreateAsset(mesh,folder+"/doors"+count+".asset");
                mf.sharedMesh=mesh;
                foreach(var collider in r.GetComponents<MeshCollider>())
                    if(collider.sharedMesh==original)collider.sharedMesh=mesh;
                Debug.Log($"ALIGN29 {r.name} {moved}");
                count++;
            }
            if(count!=2 || !EditorSceneManager.SaveScene(scene,GarageScene29,true))throw new IOException(GarageScene29);
            GarageViews29(GarageScene29,"Evidence/Sprint29/Aligned/");
        }

        public static void GarageAudit29()=>GarageViews29(ShopScene29,"Evidence/Sprint29/Garage/");
        static void GarageViews29(string path,string dir)
        {
            Directory.CreateDirectory(dir);
            EditorSceneManager.OpenScene(path,OpenSceneMode.Single);
            using(var output=new StreamWriter(dir+"geometry.csv"))
            foreach(var r in UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None))
            {
                if(!r.name.Contains("Courtyard - garages") && !r.name.StartsWith("YARD013") && !r.name.StartsWith("Garage connected") && !r.name.Contains("Third garage row")
                    && !r.name.Contains("Green Garage A07") && !r.name.StartsWith("Boilerhouse4s2"))continue;
                var mesh=r.GetComponent<MeshFilter>().sharedMesh;
                var vertices=mesh.vertices.Select(v=>Local28(r.transform.TransformPoint(v))).ToArray();
                var t=mesh.triangles;
                for(int i=0;i<t.Length;i+=3)
                {
                    var x=vertices[t[i]]; var y=vertices[t[i+1]]; var z=vertices[t[i+2]];
                    output.WriteLine(FormattableString.Invariant($"{r.name};{x.x};{x.y};{x.z};{y.x};{y.y};{y.z};{z.x};{z.y};{z.z}"));
                }
            }
            Vector3 At(float s,float d,float h)=>new Vector3(31.85f,h,40.27f)+
                new Vector3(-53.57f,0,-91.37f).normalized*s+new Vector3(91.37f,0,-53.57f).normalized*d;
            var cam=new GameObject("Garage QA").AddComponent<Camera>();
            cam.fieldOfView=64;
            cam.nearClipPlane=.1f;
            void Shot(string name,Vector3 eye,Vector3 target)
            {
                cam.transform.position=eye;
                cam.transform.rotation=Quaternion.LookRotation(target-eye,cam.orthographic?new Vector3(91.37f,0,-53.57f):Vector3.up);
                ReconstructionMaterialReview.Capture(cam,dir+name+".png",960,720);
            }
            Shot("flank",At(32,38,3),At(30,46,1.4f));
            Shot("third",At(21,40,1.64f),At(16,54,1.4f));
            Shot("approach",At(37,39,1.64f),At(36,58,1.7f));
            Shot("reverse",At(36,73,6),At(35,58,2));
            Shot("inside",At(37,49,1.64f),At(36,58,1.6f));
            cam.orthographic=true;
            cam.orthographicSize=25;
            Shot("plan",At(32,46,70),At(32,46,0));
            Debug.Log("GARAGE29_OK");
        }

        public static void ShopReview29()
        {
            const string dir="Evidence/Sprint29/ShopReview/";
            Directory.CreateDirectory(dir);
            InspectSavedDistrict(ShopScene29,dir);
            Debug.Log("SHOP29_REVIEW_OK");
        }

        public static void Shop29()
        {
            const string dir="Evidence/Sprint29/Shop/";
            const string matPath="Assets/Game/Scenes/Shop29.mat";
            if(File.Exists(ShopScene29)||File.Exists(matPath))throw new IOException(ShopScene29);
            Directory.CreateDirectory(dir);
            var scene=EditorSceneManager.OpenScene(GalleryScene29,OpenSceneMode.Single);
            var side=GameObject.Find("S27 REF066HReturn").GetComponent<MeshRenderer>();
            var shop=GameObject.Find("H4010E :: River Storefront Gallery, Frieze & Baxter").GetComponent<MeshRenderer>();
            var mats=shop.sharedMaterials;
            int slot=Array.IndexOf(mats,side.sharedMaterial);
            if(slot<0 || !mats[slot].HasProperty("_DisplayGlow"))throw new InvalidDataException("Glass slot");
            var glass=new Material(mats[slot]);
            glass.SetFloat("_DisplayGlow",1f);
            AssetDatabase.CreateAsset(glass,matPath);
            mats[slot]=glass;
            shop.sharedMaterials=mats;
            side.sharedMaterial=glass;
            if(!EditorSceneManager.SaveScene(scene,ShopScene29,true))throw new IOException(ShopScene29);
            InspectSavedDistrict(ShopScene29,dir);
            Debug.Log("SHOP29_OK");
        }

        public static void Glass29()
        {
            const string dir="Evidence/Sprint29/GalleryB/";
            const string folder="Assets/Game/Scenes/Gallery29B";
            if(File.Exists(GalleryScene29)||Directory.Exists(folder))throw new IOException("Preserve gallery");
            Directory.CreateDirectory(dir);
            AssetDatabase.CreateFolder("Assets/Game/Scenes","Gallery29B");
            var scene=EditorSceneManager.OpenScene(YardScene29,OpenSceneMode.Single);
            var doors=GameObject.Find("S27 REF066FDoors").GetComponent<Renderer>();
            var materials=doors.sharedMaterials;
            int slot=Array.FindIndex(materials,m=>m.name=="m45");
            if(slot<0)throw new InvalidDataException("Glass slot");
            var cameraPosition=new Vector3(16.748f,25.9f,14.116f)+new Vector3(.863f,0,-.506f)*1.6f;
            bool previous=ShaderUtil.allowAsyncCompilation;
            Cubemap cube;
            try
            {
                ShaderUtil.allowAsyncCompilation=false;
                cube=CaptureReflection(cameraPosition,dir);
            }
            finally { ShaderUtil.allowAsyncCompilation=previous; }
            AssetDatabase.CreateAsset(cube,folder+"/yard.asset");
            var glass=new Material(Shader.Find("Dorogomilovo/CornerGlass28"));
            glass.SetColor("_BaseColor",new Color(.72f,.78f,.84f,1));
            glass.SetTexture("_Environment",cube);
            AssetDatabase.CreateAsset(glass,folder+"/doors.mat");
            materials[slot]=glass;
            doors.sharedMaterials=materials;
            if(!EditorSceneManager.SaveScene(scene,GalleryScene29,true))throw new IOException(GalleryScene29);
            InspectSavedDistrict(GalleryScene29,dir);
            Debug.Log("GLASS29_OK");
        }

        // Trial dimensions, metres. Keep authored positions and three independently testable LODs.
        static void DriveLights28(string folder,Transform evening)
        {
            Material Lit(string key,Color color)
            {
                var m=new Material(Shader.Find("Universal Render Pipeline/Lit"));
                m.color=color;
                m.SetFloat("_Smoothness",.23f);
                AssetDatabase.CreateAsset(m,folder+"/"+key+".mat");
                return m;
            }
            var concrete=Lit("pole_concrete",new Color(.58f,.57f,.54f));
            var steel=Lit("pole_bracket",new Color(.32f,.34f,.35f));
            var glass=Lit("street_lamp_01_glass_utility",new Color(.78f,.79f,.76f));
            var models=new Mesh[3];
            for(int lod=0;lod<3;lod++)
            {
                var verts=new System.Collections.Generic.List<Vector3>();
                var faces=Enumerable.Range(0,3).Select(_=>new System.Collections.Generic.List<int>()).ToArray();
                int n=new[]{16,10,6}[lod];
                void Tube(Vector3 a,Vector3 b,float r,float end,int slot,float width=1)
                {
                    var t=faces[slot];
                    var axis=(b-a).normalized;
                    var u=Vector3.right;
                    var v=Vector3.Cross(axis,u);
                    int k=verts.Count;
                    for(int i=0;i<n;i++){
                        float phi=2*Mathf.PI*i/n;
                        var p=u*(Mathf.Cos(phi)*width)+v*Mathf.Sin(phi);
                        verts.Add(a+r*p);
                        verts.Add(b+end*p);
                    }
                    for(int i=0;i<n;i++){
                        int j=k+i*2,h=k+((i+1)%n)*2;
                        t.AddRange(new[]{j,h,j+1,j+1,h,h+1});
                        if(i>0 && i<n-1)t.AddRange(new[]{k,h,j,k+1,j+1,h+1});
                    }
                }
                Tube(new Vector3(0,-.08f,0),new Vector3(0,7.12f,0),.159f,.087f,0);
                if(lod<2)
                    foreach(float y in new[]{.22f,6.42f,6.94f})
                        Tube(Vector3.up*y,Vector3.up*(y+.047f),y<1?.165f:.1f,y<1?.165f:.1f,1);
                Tube(new Vector3(0,6.96f,0),new Vector3(0,7.38f,1.42f),.037f,.034f,1);
                Tube(new Vector3(0,6.43f,0),new Vector3(0,7.26f,1.04f),.022f,.022f,1);
                Tube(new Vector3(0,7.30f,1.62f),new Vector3(0,7.46f,1.62f),.45f,.29f,1,.46f);
                Tube(new Vector3(0,7.175f,1.62f),new Vector3(0,7.30f,1.62f),.30f,.432f,2,.48f);
                var mesh=models[lod]=new Mesh{vertices=verts.ToArray(),subMeshCount=3};
                for(int s=0;s<3;s++)mesh.SetTriangles(faces[s],s);
                mesh.RecalculateNormals();
                AssetDatabase.CreateAsset(mesh,folder+"/drive"+lod+".asset");
            }
            for(int i=1;i<=5;i++)
            {
                var key="CC0 :: StreetLamp Courtyard 0"+i;
                var original=GameObject.Find(key);
                var pos=original.transform.position;
                original.name="Legacy "+key;
                original.SetActive(false);
                var pole=new GameObject(key);
                pole.transform.position=pos;
                pole.transform.rotation=Quaternion.LookRotation(new Vector3(-91.37f,0,53.57f));
                var group=pole.AddComponent<LODGroup>();
                var levels=new LOD[3];
                for(int l=0;l<3;l++){
                    var child=new GameObject("Utility28 LOD"+l);
                    child.transform.SetParent(pole.transform,false);
                    child.AddComponent<MeshFilter>().sharedMesh=models[l];
                    var r=child.AddComponent<MeshRenderer>();
                    r.sharedMaterials=new[]{concrete,steel,glass};
                    // V41 baked occlusion predates these taller fixtures.
                    r.allowOcclusionWhenDynamic=false;
                    levels[l]=new LOD(new[]{.21f,.09f,.006f}[l],new Renderer[]{r});
                }
                group.SetLODs(levels);
                group.RecalculateBounds();
                var lamp=new GameObject("Drive28 "+i).AddComponent<Light>();
                lamp.transform.SetParent(evening,false);
                lamp.transform.position=pole.transform.TransformPoint(0,7.12f,1.62f);
                lamp.transform.rotation=Quaternion.LookRotation(Vector3.down,Vector3.forward);
                lamp.type=LightType.Spot;
                lamp.range=13;
                lamp.spotAngle=108;
                lamp.intensity=39;
                lamp.color=new Color(.94f,.96f,1);
            }
        }

        static void AnchorDriveWire28(string folder)
        {
            // Preserve sag, topology, materials and non-drive endpoints.
            Vector3 Top(int n)=>GameObject.Find("CC0 :: StreetLamp Courtyard 0"+n).transform.position+Vector3.up*6.92f;
            void MoveEnds(string name,Vector3? start,Vector3? end)
            {
                var mf=GameObject.Find(name).GetComponent<MeshFilter>();
                var m=UnityEngine.Object.Instantiate(mf.sharedMesh);
                var v=m.vertices;
                if(v.Length<6 || v.Length%3!=0)throw new InvalidDataException(name);
                Vector3 Center(int k)=>mf.transform.TransformPoint((v[k]+v[k+1])*.5f);
                var da=start.HasValue ? start.Value-Center(0) : Vector3.zero;
                var db=end.HasValue ? end.Value-Center(v.Length-3) : Vector3.zero;
                for(int i=0;i<v.Length;i++)
                    v[i]+=mf.transform.InverseTransformVector(Vector3.Lerp(da,db,(float)(i/3)/(v.Length/3-1)));
                if((start.HasValue && Vector3.Distance(Center(0),start.Value)>.001f) ||
                   (end.HasValue && Vector3.Distance(Center(v.Length-3),end.Value)>.001f))
                    throw new InvalidDataException("Anchor mismatch: "+name);
                m.vertices=v;
                m.RecalculateBounds();
                AssetDatabase.CreateAsset(m,folder+"/"+name+".asset");
                mf.sharedMesh=m;
                Debug.Log($"S28_WIRE {name} {Center(0)} {Center(v.Length-3)}");
            }
            MoveEnds("CatenaryWire_Drive_Lamp1_2",Top(2),Top(1));
            MoveEnds("CatenaryWire_4s2_SouthPole",null,Top(2));
            MoveEnds("CatenaryWire_North_4s2_Lamp",null,Top(4));
        }

        public static void Save28()
        {
            var scene=EditorSceneManager.OpenScene(Scene27,OpenSceneMode.Single);
            var folder=AssetDatabase.GenerateUniqueAssetPath("Assets/Game/Generated/Sprint28");
            AssetDatabase.CreateFolder("Assets/Game/Generated",Path.GetFileName(folder));
            Gallery28(folder);
            Storefront28(folder);
            var season=UnityEngine.Object.FindFirstObjectByType<SeasonController>();
            var lenses=UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsInactive.Include,FindObjectsSortMode.None)
                .Where(r=>r.name.Contains(":: Entry5 lamp frosted face")).OrderBy(r=>Local28(r.bounds.center).x).ToArray();
            if(lenses.Length!=6)throw new InvalidDataException("Entrance lenses "+lenses.Length);
            var outward=new Vector3(91.37f,0,-53.57f).normalized;
            for(int i=0;i<6;i++)
            {
                var point=season.entranceWarmLightsRoot.transform.Find("EntranceWarmLight_"+(i+1));
                var source=lenses[i].bounds.center;
                Debug.Log($"S28_LENS {lenses[i].name} {Local28(source)} old distance {Vector3.Distance(point.position,source)}");
                point.position=source+outward*.22f-Vector3.up*.14f;
                var pool=season.entranceLightPoolsRoot.transform.Find("EntranceLightPool_"+(i+1));
                var center=source+outward*1.35f;
                center.y=pool.position.y;
                pool.position=center;
            }

            var night=UnityEngine.Object.FindFirstObjectByType<SeasonNightGlowController>();
            DriveLights28(folder,night.eveningLightsRoot.transform);
            AnchorDriveWire28(folder);
            var booth=new GameObject("EveningLight — Booth canopy").AddComponent<Light>();
            booth.transform.SetParent(night.eveningLightsRoot.transform,false);
            booth.type=LightType.Spot;
            booth.transform.position=new Vector3(39.394f,2.15f,46.766f);
            booth.transform.rotation=Quaternion.LookRotation(new Vector3(3.55f,-2,-.87f));
            booth.spotAngle=112;
            booth.range=8;
            booth.intensity=23;
            booth.color=new Color(.73f,.86f,1);
            AssetDatabase.SaveAssets();
            if(!EditorSceneManager.SaveScene(scene,Scene28,true))throw new IOException(Scene28);
            InspectSavedDistrict(Scene28,Dir28);
            Debug.Log("S28_SAVED "+folder);
        }

        public static void Inspect29()
        {
            InspectSavedDistrict(Scene29,"Evidence/Sprint29/Visual/");
            Debug.Log("S29_REOPENED");
        }

        static void InspectSavedDistrict(string scenePath,string output)
        {
            var saved=EditorSceneManager.OpenScene(scenePath,OpenSceneMode.Single);
            if(saved.path!=scenePath)throw new InvalidDataException(saved.path);
            var src=JsonUtility.FromJson<S26Preview>(File.ReadAllText(Dir27+"views.json"));
            UnityEngine.Object.FindFirstObjectByType<SeasonController>().ApplySeason(SeasonKind.Winter);
            UnityEngine.Object.FindFirstObjectByType<SeasonNightGlowController>().ApplyEveningState(false);
            var cam=new GameObject("QA28").AddComponent<Camera>();
            cam.nearClipPlane=.08f;
            cam.farClipPlane=2000;
            cam.GetUniversalAdditionalCameraData().renderPostProcessing=true;
            Vector3 Map(float[] a)=>new Vector3(-a[0],a[2],-a[1]);
            var polePosition=GameObject.Find("CC0 :: StreetLamp Courtyard 01").transform.position;
            cam.transform.position=polePosition+new Vector3(6,1.61f,11);
            cam.transform.LookAt(polePosition+Vector3.up*3.9f);
            cam.fieldOfView=43;
            ReconstructionMaterialReview.Capture(cam,output+"u_pole.png",900,720);
            foreach(var shot in src.views)
            {
                cam.transform.position=Map(shot.eye);
                cam.transform.LookAt(Map(shot.aim));
                cam.fieldOfView=shot.fov;
                VolumeManager.instance.Update(cam.transform,1<<cam.gameObject.layer);
                ReconstructionMaterialReview.Capture(cam,output+"u_"+shot.name+".png",900,720);
            }
            var night=UnityEngine.Object.FindFirstObjectByType<SeasonNightGlowController>();
            var booth=night.eveningLightsRoot.transform.Find("EveningLight — Booth canopy").GetComponent<Light>();
            if(booth.isActiveAndEnabled)throw new InvalidDataException("Booth active by day");
            night.ApplyEveningState(true);
            if(!booth.isActiveAndEnabled)throw new InvalidDataException("Booth inactive at night");
            foreach(var shot in src.views.Where(x=>x.name=="A" || x.name=="A_road" || x.name=="C" || (scenePath==ShopScene29 && (x.name=="H_side" || x.name=="H" || x.name=="F_face"))))
            {
                cam.transform.position=Map(shot.eye);
                cam.transform.LookAt(Map(shot.aim));
                cam.fieldOfView=shot.fov;
                VolumeManager.instance.Update(cam.transform,1<<cam.gameObject.layer);
                if(scenePath==ShopScene29 && (shot.name.StartsWith("H") || shot.name=="F_face"))
                {
                    var r=GameObject.Find("S27 REF066HReturn").GetComponent<Renderer>();
                    var front=GameObject.Find("H4010E :: River Storefront Gallery, Frieze & Baxter").GetComponent<Renderer>();
                    var block=new MaterialPropertyBlock();
                    block.SetFloat("_DisplayGlow",0f);
                    int slot=Array.IndexOf(front.sharedMaterials,r.sharedMaterial);
                    ReconstructionMaterialReview.Capture(cam,output+"u_"+shot.name+"_night.png",900,720);
                    r.SetPropertyBlock(block);
                    front.SetPropertyBlock(block,slot);
                    ReconstructionMaterialReview.Capture(cam,output+"u_"+shot.name+"_off.png",900,720);
                    r.SetPropertyBlock(null);
                    front.SetPropertyBlock(null,slot);
                    continue;
                }
                foreach(bool active in new[]{true,false}){
                    booth.enabled=active;
                    ReconstructionMaterialReview.Capture(cam,output+"u_"+shot.name+(active?"_night":"_off")+".png",900,720);
                }
                booth.enabled=true;
            }
            night.ApplyEveningState(false);
            if(booth.isActiveAndEnabled)throw new InvalidDataException("Booth light stuck");
        }

        const string Scene29="Assets/Game/Scenes/Sprint29District.unity";
        public static void Lens29()
        {
            const string asset="Assets/Game/Scenes/DriveLens29.asset";
            if(File.Exists(Scene29) || File.Exists(asset)) throw new IOException("Preserve Sprint29 candidate");
            var scene=EditorSceneManager.OpenScene(Scene28,OpenSceneMode.Single);
            Mesh source=null, candidate=null;
            for(int i=1;i<=5;i++)
            {
                var pole=GameObject.Find("CC0 :: StreetLamp Courtyard 0"+i);
                var filter=pole.transform.Find("Utility28 LOD2").GetComponent<MeshFilter>();
                if(i==1)
                {
                    source=filter.sharedMesh;
                    candidate=UnityEngine.Object.Instantiate(source);
                    candidate.name="DriveLens29";
                    var v=candidate.vertices;
                    var glass=candidate.GetTriangles(2).Distinct().ToArray();
                    if(glass.Length==0 || glass.Intersect(candidate.GetTriangles(0).Concat(candidate.GetTriangles(1))).Any())
                        throw new InvalidDataException("Glass shares housing vertices");
                    float top=glass.Max(j=>v[j].y), bottom=glass.Min(j=>v[j].y);
                    if(Mathf.Abs(top-bottom-.125f)>.001f)throw new InvalidDataException("Unexpected lens height");
                    // Preserve the mount. Give the distant diffuser at least one raster row at 74 m.
                    foreach(int j in glass)v[j].y=top-(top-v[j].y)*1.6f;
                    candidate.vertices=v;
                    candidate.RecalculateNormals();
                    candidate.RecalculateBounds();
                    AssetDatabase.CreateAsset(candidate,asset);
                }
                if(filter.sharedMesh!=source)throw new InvalidDataException("Unexpected pole mesh");
                filter.sharedMesh=candidate;
            }
            if(!EditorSceneManager.SaveScene(scene,Scene29,true))throw new IOException(Scene29);
            EditorSceneManager.OpenScene(Scene29,OpenSceneMode.Single);
            for(int i=1;i<=5;i++)
                if(GameObject.Find("CC0 :: StreetLamp Courtyard 0"+i).transform.Find("Utility28 LOD2").GetComponent<MeshFilter>().sharedMesh!=AssetDatabase.LoadAssetAtPath<Mesh>(asset))
                    throw new InvalidDataException("Lens persistence");
            Player29Candidate();
        }

        const string EntryScene29="Assets/Game/Scenes/Sprint29EntryC.unity";
        const string YardScene29="Assets/Game/Scenes/Sprint29DriveNeutral.unity";
        public static void Yard29()
        {
            if(File.Exists(YardScene29))throw new IOException(YardScene29);
            var scene=EditorSceneManager.OpenScene(EntryScene29,OpenSceneMode.Single);
            var night=UnityEngine.Object.FindFirstObjectByType<SeasonNightGlowController>();
            var root=night.eveningLightsRoot.transform;
            var pool=night.eveningLightsRoot.transform.Find("E6 Threshold");
            const string matPath="Assets/Game/Scenes/Drive29Neutral.mat";
            if(File.Exists(matPath))throw new IOException(matPath);
            var roadMat=new Material(pool.GetComponent<MeshRenderer>().sharedMaterial);
            roadMat.SetColor("_BaseColor",new Color(.83f,.84f,.87f,.14f));
            AssetDatabase.CreateAsset(roadMat,matPath);
            for(int i=1;i<=5;i++)
            {
                var pole=GameObject.Find("CC0 :: StreetLamp Courtyard 0"+i).transform;
                var lamp=root.Find("Drive28 "+i).GetComponent<Light>();
                var pos=pole.TransformPoint(0,0,3.55f);
                var patch=UnityEngine.Object.Instantiate(pool,root);
                patch.name="Drive29 road pool "+i;
                patch.GetComponent<MeshRenderer>().sharedMaterial=roadMat;
                pos.y=.056f; // raycast asphalt y=.050 m
                patch.position=pos;
                patch.rotation=Quaternion.LookRotation(Vector3.down,pole.right);
                patch.localScale=new Vector3(6.6f,16f,1f);
                Debug.Log($"DRIVE29 {i} {pos} intensity={lamp.intensity}");
                foreach(var hit in Physics.RaycastAll(pos+Vector3.up*2,Vector3.down,3))
                    Debug.Log($"SURFACE29 {hit.collider.name} {hit.point.y}");
            }
            if(!EditorSceneManager.SaveScene(scene,YardScene29,true))throw new IOException(YardScene29);
            PreviewYard29();
        }

        public static void PreviewYard29()
        {
            const string dir="Evidence/Sprint29/DriveNeutral/";
            Directory.CreateDirectory(dir);

            foreach(var path in new[]{EntryScene29,YardScene29})
            {
                EditorSceneManager.OpenScene(path,OpenSceneMode.Single);
                var night=UnityEngine.Object.FindFirstObjectByType<SeasonNightGlowController>();
                UnityEngine.Object.FindFirstObjectByType<SeasonController>().ApplySeason(SeasonKind.Winter);
                night.ApplyEveningState(true);
                var c=new GameObject("Drive preview").AddComponent<Camera>();

                c.fieldOfView=65f;
                c.GetUniversalAdditionalCameraData().renderPostProcessing=true;
                var first=GameObject.Find("CC0 :: StreetLamp Courtyard 01").transform.position;
                var last=GameObject.Find("CC0 :: StreetLamp Courtyard 05").transform.position;
                var axis=(first-last).normalized;
                var side=new Vector3(-axis.z,0,axis.x);
                foreach(int direction in new[]{1,-1})
                foreach(int metres in new[]{0,19,40,61,79})
                {
                    c.transform.position=(direction==1?last:first)+axis*(metres-4)*direction+side*3.5f+Vector3.up*1.74f;
                    c.transform.rotation=Quaternion.LookRotation(axis*direction+Vector3.up*.105f);
                    VolumeManager.instance.Update(c.transform,1<<c.gameObject.layer);
                    ReconstructionMaterialReview.Capture(c,dir+(path==EntryScene29?"old":"new")+direction+"_"+metres+".png",960,540);
                }
                night.ApplyEveningState(false);
            }
            Debug.Log("DRIVE29_PREVIEW_OK");
        }

        public static void SaveEntry29()
        {
            if(File.Exists(EntryScene29))throw new IOException(EntryScene29);
            var scene=EditorSceneManager.OpenScene(Scene29,OpenSceneMode.Single);
            var night=UnityEngine.Object.FindFirstObjectByType<SeasonNightGlowController>();
            var season=UnityEngine.Object.FindFirstObjectByType<SeasonController>();
            // The door marked 6 in C uses the E01 instance, not E06.
            var lens=GameObject.Find("E01 :: Entry5 lamp frosted face.001").GetComponent<Renderer>();
            var source=season.entranceLightPoolsRoot.transform.Find("EntranceLightPool_1");
            var pool=UnityEngine.Object.Instantiate(source,night.eveningLightsRoot.transform);
            pool.name="E6 Threshold";
            var outward=new Vector3(91.37f,0,-53.57f).normalized;
            var center=lens.bounds.center+outward*1.12f;
            center.y=.154f;
            pool.position=center;
            // Small local bounce under the canopy, separate from the lit glass.
            var bounce=new GameObject("E6 Canopy bounce").AddComponent<Light>();
            bounce.transform.SetParent(night.eveningLightsRoot.transform,false);
            bounce.transform.position=lens.bounds.center+outward*1.1f-Vector3.up*.83f;
            bounce.type=LightType.Point;
            bounce.shadows=LightShadows.None;
            bounce.color=new Color(1f,.88f,.72f);
            bounce.range=4.2f;
            bounce.intensity=2.2f;
            pool.rotation=Quaternion.LookRotation(Vector3.down,outward);
            pool.localScale=new Vector3(3.2f,2.2f,1f);
            pool.gameObject.SetActive(true);
            Debug.Log($"ENTRY29 pool={center} source={source.position} lens={lens.bounds.center}");
            foreach(var r in UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None))
                if(r.bounds.Contains(new Vector3(center.x,.14f,center.z)))
                    Debug.Log($"ENTRY29 ground {r.name} {r.bounds.max.y}");
            if(!EditorSceneManager.SaveScene(scene,EntryScene29,true))throw new IOException(EntryScene29);
            EditorSceneManager.OpenScene(EntryScene29,OpenSceneMode.Single);
            BuildEntry29();
        }

        [MenuItem("Dorogomilovo/Build current Windows game")]
        public static void BuildEntry29()
        {
            SelectCurrentDistrict();
            var night=UnityEngine.Object.FindFirstObjectByType<SeasonNightGlowController>();
            if(!night.eveningLightsRoot.transform.Find("E6 Threshold") ||
               !night.eveningLightsRoot.transform.Find("E6 Canopy bounce"))
                throw new InvalidDataException("Missing E6 lighting");
            var deps=AssetDatabase.GetDependencies(BenchScene29);
            foreach(var asset in new[]{"Bench29.asset","Bench29_E01.asset","Bench29_E02.asset","Bench29_E03.asset","Bench29_E04.asset","Bench29_E06.asset","Shop29.mat","Drive29Neutral.mat","Garage29/doors0.asset","Garage29/doors1.asset"})
                if(!deps.Contains("Assets/Game/Scenes/"+asset)) throw new InvalidDataException(asset);
            if(!deps.Contains("Assets/Game/Art/Entry30/Q07Seats30.asset"))throw new InvalidDataException("S30 arms");
            Debug.Log("S29_DEPENDENCIES "+deps.Length+" "+BenchScene29);
            var report=BuildPipeline.BuildPlayer(new BuildPlayerOptions {
                scenes=new[]{BenchScene29},locationPathName="Builds/Berezhki/Berezhki.exe",
                target=BuildTarget.StandaloneWindows64,options=BuildOptions.None});
            if(report.summary.result!=BuildResult.Succeeded)throw new IOException(report.summary.result.ToString());
            Debug.Log("S29_ENTRY_BUILT "+report.summary.totalSize);
        }

        public static void Player29Candidate()
        {
            var report=BuildPipeline.BuildPlayer(new BuildPlayerOptions {
                scenes=new[]{Scene29},locationPathName=Array.IndexOf(Environment.GetCommandLineArgs(), "-walk29")>=0
                    ? "Builds/Sprint29Walk/Berezhki.exe" : "Builds/Sprint29Candidate/Berezhki.exe",
                target=BuildTarget.StandaloneWindows64,options=BuildOptions.None});
            if(report.summary.result!=BuildResult.Succeeded)throw new IOException(report.summary.result.ToString());
            Debug.Log("S29_CANDIDATE_BUILT "+report.summary.totalSize);
        }

        public static void Player29Probe()
        {
            var report=BuildPipeline.BuildPlayer(new BuildPlayerOptions {
                scenes=new[]{Scene28},locationPathName="Builds/Sprint29Probe/Berezhki.exe",
                target=BuildTarget.StandaloneWindows64,options=BuildOptions.None});
            if(report.summary.result!=BuildResult.Succeeded)throw new IOException(report.summary.result.ToString());
            Debug.Log("S29_PROBE_BUILT "+report.summary.totalSize);
        }

        public static void Player28()
        {
            var report=BuildPipeline.BuildPlayer(new BuildPlayerOptions {
                scenes=new[]{Scene28},locationPathName="Builds/Sprint28/Berezhki.exe",
                target=BuildTarget.StandaloneWindows64,options=BuildOptions.None});
            if(report.summary.result!=BuildResult.Succeeded)throw new IOException(report.summary.result.ToString());
            Debug.Log("S28_BUILT "+report.summary.totalSize);
        }

        public static void Player27()
        {
            var report=BuildPipeline.BuildPlayer(new BuildPlayerOptions {
                scenes=new[]{Scene27},locationPathName="Builds/Sprint27/Berezhki.exe",
                target=BuildTarget.StandaloneWindows64,options=BuildOptions.None});
            if(report.summary.result!=BuildResult.Succeeded)throw new IOException(report.summary.result.ToString());
            Debug.Log("S27_BUILT "+report.summary.totalSize);
        }

        static void Capture26(Camera cam, SeasonNightGlowController night,bool saved=false)
        {
            string dir=saved ? Dir27 : "Evidence/Sprint26/Visual/";
            var src=JsonUtility.FromJson<S26Preview>(File.ReadAllText(dir+"preview.json"));
            Vector3 Map(float[] a,int i=0) => new Vector3(-a[i],a[i+2],-a[i+1]);
            if(!saved) MountDistrict(src);
            else foreach(var item in src.meshes)
            {
                var obj=GameObject.Find("S27 "+item.name);
                var mesh=obj.GetComponent<MeshFilter>().sharedMesh;
                var verts=mesh.vertices;
                if(!AssetDatabase.Contains(mesh)||verts.Length*3!=item.xyz.Length||
                    verts.Where((v,i)=>Vector3.Distance(obj.transform.TransformPoint(v),Map(item.xyz,3*i))>.0001f).Any())
                    throw new InvalidDataException(item.name);
            }
            var lamp=new GameObject("QA26 booth").AddComponent<Light>();
            lamp.type=LightType.Spot;
            lamp.transform.position=new Vector3(39.394f,2.15f,46.766f);
            lamp.transform.rotation=Quaternion.LookRotation(new Vector3(3.55f,-2,-.87f));
            lamp.spotAngle=112;
            lamp.range=8;
            lamp.intensity=23;
            lamp.color=new Color(.73f,.86f,1);
            lamp.enabled=false;
            foreach(var shot in src.views)
            {
                cam.transform.position=Map(shot.eye);
                cam.transform.LookAt(Map(shot.aim));
                cam.fieldOfView=shot.fov;
                VolumeManager.instance.Update(cam.transform,1<<cam.gameObject.layer);
                void Save(string key)
                {
                    var rt=RenderTexture.GetTemporary(900,720,24);
                    cam.targetTexture=rt;
                    cam.Render();
                    cam.targetTexture=null;
                    RenderTexture.ReleaseTemporary(rt);
                    ReconstructionMaterialReview.Capture(cam,dir+"u_"+key+".png",900,720);
                }
                Save(shot.name);
                if(saved && shot.name=="G")
                {
                    var r=GameObject.Find("S27 "+src.meshes.Single(x=>x.name.StartsWith("H4010D :: Courtyard Balconies")).name).GetComponent<MeshRenderer>();
                    var old=r.sharedMaterials;
                    var test=r.materials;
                    foreach(var m in test.Where(m=>m.renderQueue==3000)){
                        var col=m.color; col.a=1; m.color=col;
                    }
                    Save("G_opaque");
                    r.sharedMaterials=old;
                }
                if(saved) continue;
                if(shot.name=="A" || shot.name=="A_road")
                {
                    night.ApplyEveningState(true);
                    Save(shot.name=="A" ? "dark" : "road_dark");
                    lamp.enabled=true;
                    Save(shot.name=="A" ? "evening" : "road_evening");
                    lamp.enabled=false;
                    night.ApplyEveningState(false);
                }
            }
            Debug.Log((saved?"S27_REOPENED ":"S26_PREVIEW_OK ") + src.views.Length);
        }

        [MenuItem("Dorogomilovo/Capture PBR-20 Winter QA Views Only")]
        public static void CapturePbr20WinterViewsOnly()
        {
            if (SystemInfo.graphicsDeviceType == GraphicsDeviceType.Null)
                throw new InvalidOperationException("CapturePbr20WinterViewsOnly requires a real GPU (run WITHOUT -nographics)!");

            bool saved27=Environment.GetCommandLineArgs().Contains("-s27");
            EditorSceneManager.OpenScene(saved27?Scene27:ScenePath, OpenSceneMode.Single);
            var seasonCtrl = UnityEngine.Object.FindFirstObjectByType<SeasonController>();
            var nightCtrl = UnityEngine.Object.FindFirstObjectByType<SeasonNightGlowController>();
            if (seasonCtrl == null || nightCtrl == null)
                throw new InvalidOperationException("SeasonController or SeasonNightGlowController missing in DistrictUnifiedV41.unity");

            seasonCtrl.InitializeIfNeeded();
            var unsafeSnowMats = seasonCtrl.FindUnsafeWallOrFixtureSnowMaterials();
            if (unsafeSnowMats.Count > 0)
                throw new InvalidOperationException("SEASON_WALL_GUARD FAILED: " + string.Join(", ", unsafeSnowMats));

            seasonCtrl.ApplySeason(SeasonKind.Winter);
            nightCtrl.ApplyEveningState(false);

            var mainCam = Camera.main;
            if (mainCam != null)
            {
                mainCam.allowHDR = true;
                var mainCamData = mainCam.GetUniversalAdditionalCameraData();
                if (mainCamData != null) mainCamData.renderPostProcessing = true;
            }

            var qaCam = new GameObject("PBR20 Winter QA Camera").AddComponent<Camera>();
            qaCam.clearFlags = CameraClearFlags.Skybox;
            qaCam.backgroundColor = new Color(0.57f, 0.70f, 0.82f);
            qaCam.nearClipPlane = 0.08f;
            qaCam.farClipPlane = 2000f;
            qaCam.allowHDR = true;
            var qaCamData = qaCam.GetUniversalAdditionalCameraData();
            if (qaCamData != null) qaCamData.renderPostProcessing = true;

            if (saved27 || Environment.GetCommandLineArgs().Contains("-s26-preview"))
            {
                Capture26(qaCam,nightCtrl,saved27);
                return;
            }

            Vector3 Map(float bx, float by, float bz) => new Vector3(-bx, bz, -by);
            void WarmupRenderTarget(Vector3 pos, Vector3 look, float fov)
            {
                qaCam.transform.position = Map(pos.x, pos.y, pos.z);
                qaCam.transform.LookAt(Map(look.x, look.y, look.z));
                qaCam.fieldOfView = fov;
                VolumeManager.instance.Update(qaCam.transform, 1 << qaCam.gameObject.layer);
                var prevRt = RenderTexture.active;
                var prevTarget = qaCam.targetTexture;
                var warmRt = new RenderTexture(1200, 960, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
                warmRt.Create();
                try { qaCam.targetTexture = warmRt; qaCam.Render(); }
                finally { qaCam.targetTexture = prevTarget; RenderTexture.active = prevRt; warmRt.Release(); UnityEngine.Object.DestroyImmediate(warmRt); }
            }
            void CaptureView(Vector3 pos, Vector3 look, float fov, string file)
            {
                qaCam.transform.position = Map(pos.x, pos.y, pos.z);
                qaCam.transform.LookAt(Map(look.x, look.y, look.z));
                qaCam.fieldOfView = fov;
                VolumeManager.instance.Update(qaCam.transform, 1 << qaCam.gameObject.layer);
                ReconstructionMaterialReview.Capture(qaCam, "Evidence/UnityUnifiedV41/" + file, 1200, 960);
            }

            Directory.CreateDirectory("Evidence/UnityUnifiedV41");
            // QA-006: Warm up 1 dummy frame before unity-pbr20-01 so cold RenderTexture never corrupts shot 01
            WarmupRenderTarget(new Vector3(-1.93f, 45.36f, 1.85f), new Vector3(-11.43f, 77.59f, 5.20f), 56f);
            CaptureView(new Vector3(-1.93f, 45.36f, 1.85f), new Vector3(-11.43f, 77.59f, 5.20f), 56f, "unity-pbr20-01-2a-winter.png");
            CaptureView(new Vector3(-11.26f, 26.48f, 1.75f), new Vector3(21.91f, 87.02f, 18.00f), 60f, "unity-pbr20-02-radisson-sky.png");
            CaptureView(new Vector3(33.89f, 64.93f, 1.75f), new Vector3(21.93f, 60.35f, 2.80f), 54f, "unity-pbr20-03-north-gable.png");
            CaptureView(new Vector3(49.98f, 50.86f, 1.85f), new Vector3(61.75f, 99.60f, 6.00f), 56f, "unity-pbr20-04-europe-sq.png");
            CaptureView(new Vector3(-44.30f, -52.50f, 1.76f), new Vector3(-40.60f, -44.50f, 1.35f), 48f, "unity-pbr20-05-south-wicket.png");
            CaptureView(new Vector3(-18.50f, 5.23f, 1.75f), new Vector3(-7.47f, 1.31f, 4.20f), 54f, "unity-pbr20-06-h4-downspouts-1f.png");
            CaptureView(new Vector3(-37.02f, -29.71f, 1.64f), new Vector3(-40.83f, -33.84f, 1.20f), 52f, "unity-pbr20-07-dogpark-entry.png");
            CaptureView(new Vector3(-54.22f, -16.14f, 1.64f), new Vector3(-58.50f, -10.39f, 1.20f), 50f, "unity-pbr20-08-bike-shed.png");
            CaptureView(new Vector3(-33.26f, 5.77f, 2.15f), new Vector3(-50.92f, -3.59f, 2.80f), 58f, "unity-pbr20-09-garages-roof-4s2.png");
            CaptureView(new Vector3(-39.50f, -5.50f, 3.20f), new Vector3(-14.15f, -10.08f, 9.50f), 58f, "unity-pbr20-10-courtyard-v41-full.png");
            CaptureView(new Vector3(-29.34f, 9.49f, 1.64f), new Vector3(-32.88f, 15.11f, 2.05f), 48f, "unity-pbr20-11-4s2-canopy-close.png");
            CaptureView(new Vector3(-31.80f, -25.11f, 1.85f), new Vector3(-14.83f, -10.84f, 4.50f), 54f, "unity-pbr20-12-winter-snow-sky.png");

            // Sprint 22 (H4-010C + VIS-006): 3 new Winter_Day QA views (river facade wide/detail + plinth slush closeup)
            CaptureView(new Vector3(39.31f, -21.71f, 1.85f), new Vector3(5.41f, -1.83f, 16.50f), 58f, "unity-pbr22-15-river-facade-wide.png");
            CaptureView(new Vector3(21.76f, -16.06f, 1.85f), new Vector3(5.66f, -1.99f, 10.50f), 50f, "unity-pbr22-16-river-central-detail.png");
            CaptureView(new Vector3(-28.50f, -15.50f, 1.55f), new Vector3(-22.80f, -18.80f, 1.10f), 50f, "unity-pbr22-17-plinth-slush-closeup.png");

            // QA-006 + VIS-007: 2 Winter_Evening GPU QA views (35MM Look, aerial perspective, warm entrance pools)
            nightCtrl.ApplyEveningState(true);
            qaCam.backgroundColor = new Color(0.19f, 0.18f, 0.21f);
            WarmupRenderTarget(new Vector3(-39.50f, -5.50f, 3.20f), new Vector3(-14.15f, -10.08f, 9.50f), 58f);
            CaptureView(new Vector3(-39.50f, -5.50f, 3.20f), new Vector3(-14.15f, -10.08f, 9.50f), 58f, "unity-pbr20-13-courtyard-v41-evening.png");
            CaptureView(new Vector3(49.98f, 50.86f, 1.85f), new Vector3(61.75f, 99.60f, 6.00f), 56f, "unity-pbr20-14-europe-sq-evening.png");

            nightCtrl.ApplyEveningState(false);
            seasonCtrl.ApplySeason(SeasonKind.Summer);
            seasonCtrl.RestoreOriginalMaterials();
            UnityEngine.Object.DestroyImmediate(qaCam.gameObject);
            Debug.Log("PBR20_WINTER_QA_CAPTURE_PASS count=17 (day=15 evening=2)");
        }
    }
}
