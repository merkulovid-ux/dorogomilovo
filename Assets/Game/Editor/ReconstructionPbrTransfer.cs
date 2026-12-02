using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

namespace Dorogomilovo.Editor
{
    [Serializable]
    public sealed class PbrExportMaterial
    {
        public string name;
        // Raw Blender BSDF Base Color RGBA. BSDF Alpha is a separate input.
        public float[] color;
        public float alpha;
        public string alpha_mode;
        public float roughness, metallic;
        public bool original_brick;
        public string courtyard_base_color_texture, courtyard_base_color_sha256;
        public string courtyard_normal_texture, courtyard_normal_sha256;
        public float courtyard_bump_scale;
        public bool courtyard_alpha_clip;
    }

    [Serializable]
    public sealed class PbrExportManifest
    {
        public int schema_version;
        public string color_space, material_profile;
        public PbrExportMaterial[] materials;
        public int mesh_count;
        public int latest_study_object_count;
        public string latest_study_source, latest_study_sha256;
    }

    // Production adoption of the EXPORT-060 fixture's verified URP17 profile.
    // No scene/pipeline selection or player build is performed by this helper.
    public static class ReconstructionPbrTransfer
    {
        public const string ManifestPath = "Assets/Game/Art/Reconstruction/manifest.json";
        public const string MaterialDirectory = "Assets/Game/Generated/ReconstructionMaterials/";
        public const string Profile = "fbx_urp_explicit_pbr_v2";
        const string EvidenceDirectory = "Evidence/ExportBridgeAudit/";
        const int ExistingProductionMaterialCount = 49;

        [Serializable] sealed class MaterialRefreshReceipt
        {
            public string name, path, guid_before, guid_after;
            public long local_id_before, local_id_after;
            public int cull_before, cull_after, render_queue;
            public bool brick, identity_preserved;
            public string alpha_mode;
            public float source_alpha, metallic, roughness;
            public Color authored_rgba;
        }
        [Serializable] sealed class RefreshReceipt
        {
            public string status, error, manifest_path, manifest_sha256, material_profile;
            public string color_space, unity_version;
            public int material_count, brick_count, constant_count, double_sided_count;
            public bool identities_preserved;
            public MaterialRefreshReceipt[] materials;
            public string scope = "Existing material assets only; no scene or pipeline changes, no player build";
        }
        [Serializable] sealed class ContractReceipt
        {
            public string status, error, unity_version, native_glb_path, fixture_metadata_sha256;
            public Color measured_sample_gamma, measured_alpha;
            public string[] checks;
            public string scope = "In-memory URP materials compared with already imported native GLB fixture; no scene/settings/build changes";
        }
        [Serializable] sealed class GltfMetadata { public GltfMaterial[] materials; }
        [Serializable] sealed class GltfMaterial
        {
            public string name, alphaMode;
            public bool doubleSided;
            public GltfPbr pbrMetallicRoughness;
        }
        [Serializable] sealed class GltfPbr
        {
            public float[] baseColorFactor;
            // glTF omits factors equal to its specification defaults.
            public float roughnessFactor = 1f, metallicFactor = 1f;
        }

        public static PbrExportManifest LoadManifest(string path = ManifestPath)
        {
            if (!File.Exists(path)) throw new InvalidDataException("PBR manifest missing: " + path);
            return ParseManifest(File.ReadAllText(path));
        }

        static PbrExportManifest ParseManifest(string json)
        {
            if (string.IsNullOrWhiteSpace(json)) throw new InvalidDataException("PBR manifest is empty");
            var manifest = JsonUtility.FromJson<PbrExportManifest>(json);
            if (manifest == null || manifest.schema_version != 2)
                throw new InvalidDataException("Expected PBR manifest schema_version 2");
            if (manifest.color_space != "linear" || manifest.material_profile != Profile)
                throw new InvalidDataException("PBR manifest must declare linear BSDF colors and " + Profile);
            if (manifest.mesh_count <= 0 || manifest.materials == null || manifest.materials.Length == 0)
                throw new InvalidDataException("PBR manifest must contain meshes and materials");
            var names = new HashSet<string>(StringComparer.Ordinal);
            var paths = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            foreach (var record in manifest.materials)
            {
                Validate(record);
                if (!names.Add(record.name)) throw new InvalidDataException("Duplicate material name: " + record.name);
                if (!paths.Add(MaterialPath(record.name)))
                    throw new InvalidDataException("Material names collide after safe-path conversion: " + record.name);
            }
            return manifest;
        }

        static void Validate(PbrExportMaterial record)
        {
            if (record == null || string.IsNullOrWhiteSpace(record.name))
                throw new InvalidDataException("PBR material name is required");
            if (record.color == null || record.color.Length != 4)
                throw new InvalidDataException("Expected raw BSDF color[4]: " + record.name);
            foreach (var value in record.color) Unit(value, record.name + " color");
            Unit(record.alpha, record.name + " BSDF Alpha");
            Unit(record.metallic, record.name + " metallic");
            Unit(record.roughness, record.name + " roughness");
            if (record.alpha_mode != "OPAQUE" && record.alpha_mode != "BLEND")
                throw new InvalidDataException("Unsupported alpha_mode on " + record.name + ": " + record.alpha_mode);
            if (record.alpha_mode == "OPAQUE" && record.alpha != 1f)
                throw new InvalidDataException("OPAQUE requires BSDF Alpha 1: " + record.name);
            if (record.original_brick && record.alpha_mode != "OPAQUE")
                throw new InvalidDataException("Baked production brick requires OPAQUE: " + record.name);
        }

        static void Unit(float value, string label)
        {
            if (float.IsNaN(value) || float.IsInfinity(value) || value < 0 || value > 1)
                throw new InvalidDataException(label + " must be finite and within [0,1]");
        }

        public static string MaterialPath(string name)
        {
            if (string.IsNullOrWhiteSpace(name)) throw new InvalidDataException("Missing material name");
            string safe = string.Concat(name.Select(c => char.IsLetterOrDigit(c) ? c : '_'));
            return MaterialDirectory + safe + ".mat";
        }

        public static void ApplyConstant(Material material, PbrExportMaterial record, int cull)
        {
            Validate(record);
            if (record.original_brick) throw new InvalidOperationException("Brick maps must use ReconstructionMaterialLibrary.Apply");
            if (!material) throw new ArgumentNullException(nameof(material));
            var shader = Shader.Find("Universal Render Pipeline/Lit");
            if (!shader) throw new InvalidOperationException("URP Lit shader missing");
            material.shader = shader;
            material.shaderKeywords = Array.Empty<string>();
            foreach (string property in material.GetTexturePropertyNames())
                material.SetTexture(property, null);
            material.SetTextureScale("_BaseMap", Vector2.one);
            material.SetTextureOffset("_BaseMap", Vector2.zero);
            // Unity material Color properties use authored sRGB, matching the
            // measured UnityGLTF ToUnityColorRaw contract. Gamma preserves alpha.
            material.SetColor("_BaseColor", new Color(record.color[0], record.color[1], record.color[2], record.alpha).gamma);
            material.SetColor("_EmissionColor", Color.black);
            material.SetFloat("_WorkflowMode", 1);
            material.SetFloat("_Metallic", record.metallic);
            material.SetFloat("_Smoothness", 1 - record.roughness);
            material.SetFloat("_SmoothnessTextureChannel", 0);
            material.SetFloat("_BumpScale", 1);
            material.SetFloat("_OcclusionStrength", 1);
            material.SetFloat("_SpecularHighlights", 1);
            material.SetFloat("_EnvironmentReflections", 1);
            material.SetFloat("_ReceiveShadows", 1);
            ApplySurfaceState(material, record.alpha_mode == "BLEND", cull);
            material.enableInstancing = true;
            EditorUtility.SetDirty(material);
        }

        static void ApplySurfaceState(Material material, bool transparent, int cull)
        {
            if (cull < 0 || cull > 2) throw new ArgumentOutOfRangeException(nameof(cull));
            // Same Alpha/Opaque subset verified by ExportBridgeAudit, without
            // URP Editor BaseShaderGUI dependency in Dorogomilovo.Editor.asmdef.
            material.SetFloat("_Surface", transparent ? 1 : 0);
            material.SetFloat("_Blend", 0);
            material.SetFloat("_AlphaClip", 0);
            material.SetFloat("_Cull", cull);
            material.SetFloat("_QueueOffset", 0);
            material.SetFloat("_ZWriteControl", 0);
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
        }

        public static void RefreshExistingSceneMaterials()
        {
            var receipt = new RefreshReceipt { status = "preflight", manifest_path = ManifestPath,
                material_profile = Profile, color_space = "linear", unity_version = Application.unityVersion };
            try
            {
                var manifest = LoadManifest();
                receipt.manifest_sha256 = Hash(ManifestPath);
                bool reviewedLatestStudy = manifest.materials.Length == ExistingProductionMaterialCount + 7
                    && manifest.latest_study_object_count == 44
                    && manifest.latest_study_source?.Replace('\\','/') == "ArtSource/Blender/District/Berezhkovskaya800SouthServicesCandidate.blend"
                    && File.Exists(manifest.latest_study_source) && Hash(manifest.latest_study_source) == manifest.latest_study_sha256;
                if (manifest.materials.Length != ExistingProductionMaterialCount && !reviewedLatestStudy)
                    throw new InvalidDataException("Expected49 base materials or reviewed44-object source extension with7materials");
                var brickRecords = ReconstructionMaterialLibrary.Load().materials.ToDictionary(r => r.name, StringComparer.Ordinal);
                var assets = new Dictionary<string, Material>(StringComparer.Ordinal);
                var entries = new List<MaterialRefreshReceipt>();
                // Complete path/identity/map preflight before changing any material.
                foreach (var record in manifest.materials)
                {
                    string path = MaterialPath(record.name);
                    var material = AssetDatabase.LoadAssetAtPath<Material>(path);
                    if (!material) throw new InvalidDataException("Existing scene material missing; creation forbidden: " + path);
                    if (!AssetDatabase.TryGetGUIDAndLocalFileIdentifier(material, out string guid, out long localId))
                        throw new InvalidDataException("Material identity unavailable: " + path);
                    if (!material.HasProperty("_Cull")) throw new InvalidDataException("Cannot preserve material culling: " + path);
                    float sourceCull = material.GetFloat("_Cull");
                    if (float.IsNaN(sourceCull) || float.IsInfinity(sourceCull) || sourceCull != Mathf.Round(sourceCull) || sourceCull < 0 || sourceCull > 2)
                        throw new InvalidDataException("Invalid existing material culling: " + path);
                    if (record.original_brick)
                    {
                        if (!brickRecords.TryGetValue(record.name, out var brick))
                            throw new InvalidDataException("Brick map record missing: " + record.name);
                        foreach (var map in new[] { brick.base_color_texture, brick.normal_texture, brick.roughness_texture })
                            if (string.IsNullOrEmpty(map) || !File.Exists(map) || !(AssetImporter.GetAtPath(map) is TextureImporter))
                                throw new InvalidDataException("Imported brick texture missing: " + map);
                        if (brick.texture_scale == null || brick.texture_scale.Length != 2 || brick.texture_scale.Any(v => float.IsNaN(v) || float.IsInfinity(v) || v <= 0))
                            throw new InvalidDataException("Invalid brick texture scale: " + record.name);
                    }
                    assets.Add(record.name, material);
                    entries.Add(new MaterialRefreshReceipt { name = record.name, path = path, guid_before = guid,
                        local_id_before = localId, cull_before = (int)sourceCull, brick = record.original_brick,
                        alpha_mode = record.alpha_mode, source_alpha = record.alpha });
                }
                receipt.materials = entries.ToArray();
                receipt.material_count = entries.Count;
                receipt.status = "applying";
                foreach (var entry in entries)
                {
                    var record = manifest.materials.Single(r => r.name == entry.name);
                    var material = assets[entry.name];
                    if (record.original_brick)
                    {
                        ReconstructionMaterialLibrary.Apply(material, brickRecords[record.name]);
                        ApplySurfaceState(material, false, entry.cull_before);
                        receipt.brick_count++;
                    }
                    else
                    {
                        ApplyConstant(material, record, entry.cull_before);
                        receipt.constant_count++;
                    }
                    EditorUtility.SetDirty(material);
                }
                AssetDatabase.SaveAssets();
                foreach (var entry in entries)
                {
                    var material = AssetDatabase.LoadAssetAtPath<Material>(entry.path);
                    bool found = AssetDatabase.TryGetGUIDAndLocalFileIdentifier(material, out string guid, out long localId);
                    entry.guid_after = guid; entry.local_id_after = localId;
                    entry.identity_preserved = found && entry.guid_before == guid && entry.local_id_before == localId;
                    entry.cull_after = (int)material.GetFloat("_Cull");
                    entry.render_queue = material.renderQueue; entry.authored_rgba = material.GetColor("_BaseColor");
                    entry.metallic = material.GetFloat("_Metallic");
                    entry.roughness = 1 - material.GetFloat("_Smoothness");
                    if (entry.cull_after == 0) receipt.double_sided_count++;
                    if (!entry.identity_preserved || entry.cull_before != entry.cull_after)
                        throw new InvalidOperationException("Material identity/culling changed: " + entry.path);
                    if (entry.brick && entry.authored_rgba != Color.white)
                        throw new InvalidOperationException("Brick texture tint must remain white: " + entry.path);
                    if (!entry.brick && Mathf.Abs(entry.authored_rgba.a - entry.source_alpha) > .000001f)
                        throw new InvalidOperationException("BSDF alpha transfer failed: " + entry.path);
                }
                receipt.identities_preserved = entries.All(e => e.identity_preserved);
                receipt.status = "passed";
                Debug.Log("PRODUCTION_PBR_REFRESH_PASS materials=" + entries.Count + " brick=" + receipt.brick_count + " constants=" + receipt.constant_count);
            }
            catch (Exception error) { receipt.status = "failed"; receipt.error = error.ToString(); throw; }
            finally { WriteReceipt("production-material-refresh.json", receipt); }
        }

        public static void RunContractChecks()
        {
            var checks = new List<string>();
            var receipt = new ContractReceipt { status = "running", unity_version = Application.unityVersion,
                native_glb_path = "Assets/ExportBridgeAudit/Fixtures/Audit.glb" };
            Material material = null;
            try
            {
                var shader = Shader.Find("Universal Render Pipeline/Lit");
                Require(shader, "URP Lit missing");
                material = new Material(shader);
                var sample = new PbrExportMaterial { name = "Observed native GLB sample", color = new[] { .22f, .3f, .34f, .91f },
                    alpha = 1, alpha_mode = "OPAQUE", metallic = 1, roughness = .6f };
                ApplyConstant(material, sample, 0);
                receipt.measured_sample_gamma = material.GetColor("_BaseColor");
                ColorNear(receipt.measured_sample_gamma, new Color(.5063863f, .5838314f, .6180314f, 1), "observed GLB sample RGB gamma");
                Require(material.GetFloat("_Metallic") == 1 && Mathf.Abs(material.GetFloat("_Smoothness") - .4f) < .000001f, "metal/roughness constants");
                checks.Add("Observed GLB sample linear(.22,.30,.34) -> authored(.5063863,.5838314,.6180314), metallic1/roughness.6");
                sample.alpha = .28f; sample.alpha_mode = "BLEND";
                ApplyConstant(material, sample, 0);
                receipt.measured_alpha = material.GetColor("_BaseColor");
                Require(Mathf.Abs(receipt.measured_alpha.a - .28f) < .000001f, "Separate BSDF alpha .28 must override raw BaseColor alpha .91 without gamma");
                CheckSurface(material, true, 0);
                sample.alpha = 1; sample.alpha_mode = "OPAQUE";
                ApplyConstant(material, sample, 2); CheckSurface(material, false, 2);
                Require(material.GetTexturePropertyNames().All(p => !material.GetTexture(p)), "Constant material retains stale texture");
                Require(!material.IsKeywordEnabled("_NORMALMAP") && !material.IsKeywordEnabled("_METALLICSPECGLOSSMAP"), "Constant material retains stale map keyword");
                checks.Add("OPAQUE -> BLEND -> OPAQUE resets alpha, blend/queue/ZWrite/cull/passes; constants have no map bindings");

                CompareNativeGltf(material, receipt.native_glb_path, checks);
                receipt.fixture_metadata_sha256 = Hash(receipt.native_glb_path);
                const string valid = "{\"schema_version\":2,\"color_space\":\"linear\",\"material_profile\":\"fbx_urp_explicit_pbr_v2\",\"mesh_count\":1,\"materials\":[{\"name\":\"Test\",\"color\":[0.22,0.3,0.34,1],\"alpha\":1,\"alpha_mode\":\"OPAQUE\",\"roughness\":0.6,\"metallic\":1,\"original_brick\":false}]}";
                ParseManifest(valid);
                var invalid = new[] {
                    "", "{}", valid.Replace("\"schema_version\":2", "\"schema_version\":1"),
                    valid.Replace("\"linear\"", "\"srgb\""), valid.Replace(Profile, "unknown_profile"),
                    valid.Replace("\"mesh_count\":1", "\"mesh_count\":0"),
                    valid.Replace("[0.22,0.3,0.34,1]", "[0.22,0.3,0.34]"),
                    valid.Replace("[0.22,0.3,0.34,1]", "[1.22,0.3,0.34,1]"),
                    valid.Replace("\"alpha\":1", "\"alpha\":0.28"),
                    valid.Replace("\"OPAQUE\"", "\"MASK\""),
                    valid.Replace("\"roughness\":0.6", "\"roughness\":-0.1"),
                    valid.Replace("\"metallic\":1", "\"metallic\":1e999") };
                foreach (string json in invalid) Reject(json);
                var nan = new PbrExportMaterial { name = "Nonfinite", color = new[] { .2f, .3f, .4f, 1f }, alpha = 1,
                    alpha_mode = "OPAQUE", roughness = float.NaN };
                bool rejectedNan = false;
                try { Validate(nan); } catch (InvalidDataException) { rejectedNan = true; }
                Require(rejectedNan, "Nonfinite roughness accepted");
                checks.Add("Valid v2 manifest accepted; 12 malformed/schema/range/mode cases plus NaN rejected");
                receipt.status = "passed";
                Debug.Log("PRODUCTION_PBR_CONTRACT_CHECKS_PASS");
            }
            catch (Exception error) { receipt.status = "failed"; receipt.error = error.ToString(); throw; }
            finally
            {
                if (material) Object.DestroyImmediate(material);
                receipt.checks = checks.ToArray(); WriteReceipt("production-pbr-contract-checks.json", receipt);
            }
        }

        static void CompareNativeGltf(Material target, string path, List<string> checks)
        {
            GltfMetadata metadata;
            using (var input = new BinaryReader(File.OpenRead(path)))
            {
                Require(input.ReadUInt32() == 0x46546c67 && input.ReadUInt32() == 2, "Expected GLB2 fixture");
                input.ReadUInt32(); int length = checked((int)input.ReadUInt32());
                Require(length > 0 && length <= input.BaseStream.Length - 20 && input.ReadUInt32() == 0x4e4f534a, "Expected bounded GLB JSON chunk");
                metadata = JsonUtility.FromJson<GltfMetadata>(Encoding.UTF8.GetString(input.ReadBytes(length)).TrimEnd('\0', ' '));
            }
            var native = AssetDatabase.LoadAllAssetsAtPath(path).OfType<Material>().ToArray();
            foreach (string name in new[] { "AuditMetal", "AuditGlass" })
            {
                var source = metadata.materials.Single(m => m.name == name);
                var pbr = source.pbrMetallicRoughness;
                var reference = native.SingleOrDefault(m => m.name == name);
                Require(reference && reference.HasProperty("baseColorFactor"), "Native GLB material missing: " + name);
                var record = new PbrExportMaterial { name = name, color = pbr.baseColorFactor,
                    alpha = pbr.baseColorFactor[3], alpha_mode = source.alphaMode == "BLEND" ? "BLEND" : "OPAQUE",
                    metallic = pbr.metallicFactor, roughness = pbr.roughnessFactor };
                ApplyConstant(target, record, source.doubleSided ? 0 : 2);
                ColorNear(target.GetColor("_BaseColor"), reference.GetColor("baseColorFactor"), name + " native GLB RGBA");
                Near(target.GetFloat("_Metallic"), reference.GetFloat("metallicFactor"), name + " native metallic");
                Near(1 - target.GetFloat("_Smoothness"), reference.GetFloat("roughnessFactor"), name + " native roughness");
                foreach (string prop in new[] { "_Surface", "_Blend", "_AlphaClip", "_Cull", "_ZWrite", "_SrcBlend", "_DstBlend" })
                    Near(target.GetFloat(prop), reference.GetFloat(prop), name + " native " + prop);
                Require(target.renderQueue == reference.renderQueue, name + " native queue mismatch");
                checks.Add(name + ": helper compared with current native GLB imported RGBA, metallic, roughness, cull, surface, blend, ZWrite and queue");
            }
        }

        static void CheckSurface(Material material, bool transparent, int cull)
        {
            Require(material.renderQueue == (transparent ? 3000 : 2000), "Surface queue mismatch");
            Near(material.GetFloat("_Surface"), transparent ? 1 : 0, "Surface type");
            Near(material.GetFloat("_ZWrite"), transparent ? 0 : 1, "ZWrite");
            Near(material.GetFloat("_SrcBlend"), transparent ? 5 : 1, "Source blend");
            Near(material.GetFloat("_DstBlend"), transparent ? 10 : 0, "Destination blend");
            Near(material.GetFloat("_Cull"), cull, "Culling");
            Require(material.IsKeywordEnabled("_SURFACE_TYPE_TRANSPARENT") == transparent, "Surface keyword mismatch");
            Require(material.GetShaderPassEnabled("DepthOnly") != transparent && material.GetShaderPassEnabled("ShadowCaster") != transparent, "Surface pass mismatch");
        }
        static void Reject(string json)
        {
            bool rejected = false;
            try { ParseManifest(json); } catch (Exception) { rejected = true; }
            Require(rejected, "Malformed manifest was accepted: " + json);
        }
        static void ColorNear(Color actual, Color expected, string label)
        {
            Near(actual.r, expected.r, label + " R"); Near(actual.g, expected.g, label + " G");
            Near(actual.b, expected.b, label + " B"); Near(actual.a, expected.a, label + " A");
        }
        static void Near(float actual, float expected, string label) => Require(!float.IsNaN(actual) && !float.IsInfinity(actual) && Mathf.Abs(actual - expected) < .00001f, label + " mismatch: " + actual + " / " + expected);
        static void Require(bool condition, string message) { if (!condition) throw new InvalidOperationException(message); }
        static string Hash(string path) { using (var sha = SHA256.Create()) return BitConverter.ToString(sha.ComputeHash(File.ReadAllBytes(path))).Replace("-", "").ToLowerInvariant(); }
        static void WriteReceipt<T>(string filename, T receipt)
        {
            Directory.CreateDirectory(EvidenceDirectory);
            File.WriteAllText(EvidenceDirectory + filename, JsonUtility.ToJson(receipt, true));
        }
    }
}
