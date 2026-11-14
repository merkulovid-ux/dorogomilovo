// Additional measurements and a fresh frame for the isolated TriSync harness only.
using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

public static class TriSyncFixtureReview
{
    [Serializable] public class MaterialSample
    {
        public string name, shader, baseMap, normalMap, roughnessMap;
        public Color color;
        public float roughness, metallic, surface;
    }
    [Serializable] public class Report
    {
        public int meshCount, triangles, missingNormals, missingUVs, nonUnitNormals, opposedNormals, shaderErrors;
        public MaterialSample[] materials;
        public string scope = "Actual isolated imported fixture; not house fidelity or player validation";
    }
    static float Value(Material material, string property) => material.HasProperty(property) ? material.GetFloat(property) : -1;
    static string TexturePath(Material material, string property) => material.HasProperty(property) ? AssetDatabase.GetAssetPath(material.GetTexture(property)) : "";

    public static void Capture(string output)
    {
        var filters = UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsSortMode.None).Where(f => f.sharedMesh).ToArray();
        var report = new Report { meshCount = filters.Length };
        var bounds = filters[0].GetComponent<Renderer>().bounds;
        foreach (var filter in filters)
        {
            var mesh = filter.sharedMesh;
            var vertices = mesh.vertices;
            var normals = mesh.normals;
            var indices = mesh.triangles;
            report.triangles += indices.Length / 3;
            if (normals.Length != vertices.Length) report.missingNormals++;
            if (mesh.uv.Length != vertices.Length) report.missingUVs++;
            report.nonUnitNormals += normals.Count(n => Math.Abs(n.magnitude - 1) > .005f);
            if (normals.Length == vertices.Length)
                for (int i = 0; i < indices.Length; i += 3)
                {
                    var a = indices[i]; var b = indices[i + 1]; var c = indices[i + 2];
                    var face = Vector3.Cross(vertices[b] - vertices[a], vertices[c] - vertices[a]);
                    if (face.sqrMagnitude < 1e-15f) continue;
                    if (Vector3.Dot(face / Mathf.Sqrt(face.sqrMagnitude), (normals[a] + normals[b] + normals[c]) / 3) < -.001f)
                        report.opposedNormals++;
                }
            bounds.Encapsulate(filter.GetComponent<Renderer>().bounds);
        }
        var materials = filters.Select(f => f.GetComponent<Renderer>().sharedMaterial).Where(m => m).Distinct().ToArray();
        report.shaderErrors = materials.Count(m => !m.shader || ShaderUtil.ShaderHasError(m.shader));
        report.materials = materials.Select(m => new MaterialSample {
            name = m.name, shader = m.shader ? m.shader.name : "", color = m.GetColor("_BSG_BaseColor"),
            roughness = Value(m, "_BSG_Roughness"), metallic = Value(m, "_BSG_Metallic"), surface = Value(m, "_Surface"),
            baseMap = TexturePath(m, "_BSG_BaseMap"), normalMap = TexturePath(m, "_BSG_NormalMap"), roughnessMap = TexturePath(m, "_BSG_RoughnessMap")
        }).ToArray();
        File.WriteAllText(Path.Combine(output, "fixture-review.json"), JsonUtility.ToJson(report, true));
        RenderSettings.ambientMode = AmbientMode.Flat;
        RenderSettings.ambientLight = new Color(.45f, .45f, .45f);
        var sunObject = new GameObject("ReviewSun");
        var sun = sunObject.AddComponent<Light>(); sun.type = LightType.Directional; sun.intensity = 1;
        sun.transform.rotation = Quaternion.Euler(45, -30, 0);
        var cameraObject = new GameObject("ReviewCamera");
        var camera = cameraObject.AddComponent<Camera>();
        camera.transform.position = bounds.center + new Vector3(1, .7f, -1) * bounds.size.magnitude;
        camera.transform.LookAt(bounds.center);
        camera.orthographic = true; camera.orthographicSize = bounds.extents.magnitude * .8f;
        camera.clearFlags = CameraClearFlags.SolidColor; camera.backgroundColor = new Color(.18f, .18f, .18f);
        var texture = new RenderTexture(960, 720, 24);
        var previous = RenderTexture.active;
        try
        {
            camera.targetTexture = texture; camera.Render(); RenderTexture.active = texture;
            var image = new Texture2D(960, 720, TextureFormat.RGB24, false);
            image.ReadPixels(new Rect(0, 0, 960, 720), 0, 0); image.Apply();
            File.WriteAllBytes(Path.Combine(output, "unity-fixture.png"), image.EncodeToPNG());
            UnityEngine.Object.DestroyImmediate(image);
        }
        finally
        {
            RenderTexture.active = previous; camera.targetTexture = null;
            UnityEngine.Object.DestroyImmediate(texture); UnityEngine.Object.DestroyImmediate(cameraObject); UnityEngine.Object.DestroyImmediate(sunObject);
        }
    }
}
