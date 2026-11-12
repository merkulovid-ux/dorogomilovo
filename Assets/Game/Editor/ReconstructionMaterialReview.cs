using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Dorogomilovo.Editor
{
    [Serializable] public sealed class BrickMaterialRecord
    {
        public string name, base_color_texture, normal_texture, roughness_texture;
        public float[] texture_scale;
        public float roughness, metallic;
    }
    [Serializable] public sealed class BrickMaterialManifest { public BrickMaterialRecord[] materials; }

    public static class ReconstructionMaterialLibrary
    {
        public const string ManifestPath = "Assets/Game/Art/Reconstruction/BrickMaps/brick-materials.json";
        public static BrickMaterialManifest Load()
        {
            if (!File.Exists(ManifestPath)) throw new Exception("Bake brick materials before Unity review: " + ManifestPath);
            return JsonUtility.FromJson<BrickMaterialManifest>(File.ReadAllText(ManifestPath));
        }
        static Texture2D Import(string path, bool normal, bool color, bool readable)
        {
            if (!File.Exists(path)) throw new Exception("Missing material map: " + path);
            var importer = (TextureImporter)AssetImporter.GetAtPath(path);
            importer.textureType = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
            importer.sRGBTexture = color;
            importer.isReadable = readable;
            importer.mipmapEnabled = true;
            importer.wrapMode = TextureWrapMode.Repeat;
            importer.filterMode = FilterMode.Trilinear;
            importer.anisoLevel = 4;
            importer.textureCompression = TextureImporterCompression.Uncompressed;
            importer.maxTextureSize = 1024;
            if (normal) importer.flipGreenChannel = false; // Blender tangent-space +Y, not a DirectX-flipped map.
            EditorUtility.SetDirty(importer);importer.SaveAndReimport();
            return AssetDatabase.LoadAssetAtPath<Texture2D>(path);
        }
        public static void Apply(Material material, BrickMaterialRecord record)
        {
            material.shader = Shader.Find("Universal Render Pipeline/Lit");
            material.SetColor("_BaseColor", Color.white);
            material.SetTexture("_BaseMap", Import(record.base_color_texture, false, true, false));
            var scale = new Vector2(record.texture_scale[0], record.texture_scale[1]);
            material.SetTextureScale("_BaseMap", scale);material.SetTextureOffset("_BaseMap", Vector2.zero);
            material.SetTexture("_BumpMap", Import(record.normal_texture, true, false, false));
            material.SetFloat("_BumpScale", 1);material.EnableKeyword("_NORMALMAP");
            var roughness = Import(record.roughness_texture, false, false, true);
            var pixels = roughness.GetPixels();
            for (int i = 0; i < pixels.Length; i++) pixels[i] = new Color(record.metallic, 0, 0, 1 - pixels[i].r);
            string packedPath = Path.ChangeExtension(record.roughness_texture, null) + "_MetallicSmoothness.png";
            var packed = new Texture2D(roughness.width, roughness.height, TextureFormat.RGBA32, false, true);
            packed.SetPixels(pixels);packed.Apply();File.WriteAllBytes(packedPath, packed.EncodeToPNG());UnityEngine.Object.DestroyImmediate(packed);
            AssetDatabase.ImportAsset(packedPath, ImportAssetOptions.ForceSynchronousImport);
            material.SetTexture("_MetallicGlossMap", Import(packedPath, false, false, false));
            material.SetFloat("_Metallic", record.metallic);material.SetFloat("_Smoothness", 1);
            material.EnableKeyword("_METALLICSPECGLOSSMAP");
            material.SetFloat("_Surface", 0);material.SetFloat("_Cull", 2);material.enableInstancing = true;
            EditorUtility.SetDirty(material);
        }
    }

    public static class ReconstructionMaterialReview
    {
        const string Out = "Evidence/UnityMaterials";
        const string MaterialDir = "Assets/Game/Generated/MaterialReview";
        public static void Run()
        {
            Directory.CreateDirectory(Out);Directory.CreateDirectory(MaterialDir);
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            var manifest = ReconstructionMaterialLibrary.Load();
            if (manifest.materials.Length != 3) throw new Exception("Expected three independent brick palettes");
            var previousGraphics = GraphicsSettings.defaultRenderPipeline;
            var previousQuality = QualitySettings.renderPipeline;
            try
            {
                var pipeline = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Game/Settings/DistrictURP.asset");
                GraphicsSettings.defaultRenderPipeline = pipeline;QualitySettings.renderPipeline = pipeline;
                var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                RenderSettings.ambientMode = AmbientMode.Flat;RenderSettings.ambientLight = new Color(.65f,.65f,.65f);
                var sh = new SphericalHarmonicsL2();sh.AddAmbientLight(new Color(.65f,.65f,.65f));RenderSettings.ambientProbe = sh;
                RenderSettings.fog = false;
                var camera = new GameObject("Material comparison camera").AddComponent<Camera>();
                camera.transform.position = new Vector3(0,2.6f,8);camera.transform.LookAt(new Vector3(0,1,0));
                camera.fieldOfView = 2 * Mathf.Atan((36f / 2 / 35) / (1280f/720)) * Mathf.Rad2Deg;
                camera.nearClipPlane = .1f;camera.farClipPlane = 100;
                camera.clearFlags = CameraClearFlags.SolidColor;camera.backgroundColor = new Color(.18f,.18f,.18f);
                var light = new GameObject("Neutral key").AddComponent<Light>();light.type = LightType.Directional;
                light.transform.rotation = Quaternion.Euler(35,-25,0);light.intensity = 1;light.shadows = LightShadows.None;
                string[] names = {"Ochre brick", "Light brick", "Warm brick"};
                // Match the actual FBX probe convention: Blender east becomes Unity -X,
                // north becomes -Z and up becomes +Y. This also preserves screen left/right.
                var renderers = names.Select((name,i)=>Panel(name, (1-i)*2.2f)).ToArray();
                var legacy = new Material(Shader.Find("Universal Render Pipeline/Lit"));
                legacy.SetTexture("_BaseMap",AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Game/Art/Reconstruction/OriginalBrick.png"));
                legacy.SetTextureScale("_BaseMap",new Vector2(1,1/.96f));legacy.SetFloat("_Smoothness",.14f);
                foreach(var renderer in renderers)renderer.sharedMaterial=legacy;
                Capture(camera,Out+"/unity-before.png");
                var materials = names.Select(name=>{
                    var record=manifest.materials.Single(m=>m.name==name);
                    string path=MaterialDir+"/"+name.Replace(' ','_')+".mat";
                    var material=AssetDatabase.LoadAssetAtPath<Material>(path);
                    if(!material){material=new Material(Shader.Find("Universal Render Pipeline/Lit"));AssetDatabase.CreateAsset(material,path);}
                    ReconstructionMaterialLibrary.Apply(material,record);return material;
                }).ToArray();
                for(int i=0;i<renderers.Length;i++)renderers[i].sharedMaterial=materials[i];
                Capture(camera,Out+"/unity-after.png");
                var neutralRotation=light.transform.rotation;float neutralIntensity=light.intensity;var neutralAmbient=RenderSettings.ambientProbe;
                light.transform.rotation=Quaternion.LookRotation(new Vector3(.95f,-.05f,-.2f));light.intensity=2;
                var grazingAmbient=new SphericalHarmonicsL2();grazingAmbient.AddAmbientLight(new Color(.02f,.02f,.02f));RenderSettings.ambientProbe=grazingAmbient;
                Capture(camera,Out+"/unity-normal-on.png");
                foreach(var material in materials)material.SetFloat("_BumpScale",0);
                Capture(camera,Out+"/unity-normal-off.png");
                foreach(var material in materials)material.SetFloat("_BumpScale",1);
                light.transform.rotation=neutralRotation;light.intensity=neutralIntensity;RenderSettings.ambientProbe=neutralAmbient;
                // Color-only control removes differences in the two renderers' environment/GI.
                var unlit=materials.Select(mat=>{var m=new Material(Shader.Find("Universal Render Pipeline/Unlit"));m.SetTexture("_BaseMap",mat.GetTexture("_BaseMap"));m.SetTextureScale("_BaseMap",mat.GetTextureScale("_BaseMap"));m.SetColor("_BaseColor",Color.white);return m;}).ToArray();
                for(int i=0;i<renderers.Length;i++)renderers[i].sharedMaterial=unlit[i];
                Capture(camera,Out+"/unity-color-control.png");
                for(int i=0;i<renderers.Length;i++)renderers[i].sharedMaterial=materials[i];
                if(materials.Select(m=>AssetDatabase.GetAssetPath(m.GetTexture("_BaseMap"))).Distinct().Count()!=3)
                    throw new Exception("Brick palettes still share the same map");
                foreach(var material in materials)
                    if(!material.GetTexture("_BumpMap")||!material.IsKeywordEnabled("_NORMALMAP")||!material.GetTexture("_MetallicGlossMap"))throw new Exception("Normal/roughness transfer missing");
                EditorSceneManager.SaveScene(scene,"Assets/Game/Scenes/MaterialReview.unity");AssetDatabase.SaveAssets();
                File.WriteAllText(Out+"/unity-check.txt","MATERIAL_REVIEW_PASS\n3 independent basecolor maps, tangentnormal imported+Y, roughnesspacked as1-r inmetallicalpha; UVscale="+string.Join(";",manifest.materials.Select(m=>m.name+":"+m.texture_scale[0]+","+m.texture_scale[1]))+"\nRig:panels2mx2m Unityx=2.2,0,-2.2; cameraUnity(0,2.6,8) target(0,1,0), lens35/sensor36,1280x720\nOne house4 basepalette; other palettes belong to otherbuildingmaterials. No scene-fidelity, exactphotometricmatching orframerateacceptance claimed.");
                Debug.Log("MATERIAL_REVIEW_PASS");
            }
            finally
            {
                GraphicsSettings.defaultRenderPipeline=previousGraphics;QualitySettings.renderPipeline=previousQuality;
                AssetDatabase.SaveAssets();
            }
        }
        static MeshRenderer Panel(string name,float x)
        {
            var go=new GameObject(name);go.transform.position=new Vector3(x,0,0);
            var mesh=new Mesh{name=name+"_2metre_panel"};
            mesh.vertices=new[]{new Vector3(1,0,0),new Vector3(-1,0,0),new Vector3(-1,2,0),new Vector3(1,2,0)};
            mesh.uv=new[]{new Vector2(0,0),new Vector2(2,0),new Vector2(2,2),new Vector2(0,2)};
            mesh.triangles=new[]{0,2,1,0,3,2};mesh.RecalculateNormals();mesh.RecalculateTangents();mesh.RecalculateBounds();
            string path=MaterialDir+"/"+name.Replace(' ','_')+".asset";AssetDatabase.DeleteAsset(path);AssetDatabase.CreateAsset(mesh,path);
            go.AddComponent<MeshFilter>().sharedMesh=mesh;return go.AddComponent<MeshRenderer>();
        }
        public static void Capture(Camera camera,string path,int width=1280,int height=720)
        {
            var previous=RenderTexture.active;var previousTarget=camera.targetTexture;
            var rt=new RenderTexture(width,height,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);rt.Create();
            var texture=new Texture2D(width,height,TextureFormat.RGB24,false);
            try{camera.targetTexture=rt;camera.Render();RenderTexture.active=rt;texture.ReadPixels(new Rect(0,0,width,height),0,0);texture.Apply();File.WriteAllBytes(path,texture.EncodeToPNG());}
            finally{camera.targetTexture=previousTarget;RenderTexture.active=previous;UnityEngine.Object.DestroyImmediate(texture);rt.Release();UnityEngine.Object.DestroyImmediate(rt);}
        }
    }
}
