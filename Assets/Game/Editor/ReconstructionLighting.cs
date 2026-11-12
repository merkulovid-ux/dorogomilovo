using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Dorogomilovo.Editor
{
    public static class ReconstructionLighting
    {
        const string Out="Evidence/UnityLighting";
        public static void CreateTrial()
        {
            var graphics=GraphicsSettings.defaultRenderPipeline;var quality=QualitySettings.renderPipeline;
            try { CreateTrialInternal(); }
            finally { GraphicsSettings.defaultRenderPipeline=graphics;QualitySettings.renderPipeline=quality;AssetDatabase.SaveAssets(); }
        }
        static void CreateTrialInternal()
        {
            Directory.CreateDirectory(Out);
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            var scene=EditorSceneManager.OpenScene("Assets/Game/Scenes/ReconstructionReview.unity");
            var camera=Camera.main;
            var body=Array.Find(UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None),r=>r.name=="Бережковская набережная 4");
            var position=body.bounds.center+new Vector3(.862f,0,-.505f)*42;
            position.y=3;
            camera.transform.position=position;camera.transform.LookAt(new Vector3(body.bounds.center.x,10,body.bounds.center.z));camera.fieldOfView=70;
            Capture(camera,Out+"/before.png");
            const string hdr="Assets/Game/Art/Lighting/KloofendalOvercast.exr";
            var importer=(TextureImporter)AssetImporter.GetAtPath(hdr);
            importer.textureShape=TextureImporterShape.TextureCube;importer.generateCubemap=TextureImporterGenerateCubemap.AutoCubemap;
            importer.sRGBTexture=false;importer.mipmapEnabled=true;importer.maxTextureSize=1024;importer.SaveAndReimport();
            var cube=AssetDatabase.LoadAssetAtPath<Cubemap>(hdr);
            if(!cube)throw new Exception("HDRI cubemap import failed");
            var sky=new Material(Shader.Find("Skybox/Cubemap"));sky.SetTexture("_Tex",cube);sky.SetFloat("_Exposure",.8f);sky.SetFloat("_Rotation",80);
            const string skyPath="Assets/Game/Art/Lighting/OvercastSky.mat";
            AssetDatabase.DeleteAsset(skyPath);AssetDatabase.CreateAsset(sky,skyPath);
            RenderSettings.skybox=sky;RenderSettings.ambientMode=AmbientMode.Skybox;RenderSettings.ambientIntensity=1;
            RenderSettings.defaultReflectionMode=DefaultReflectionMode.Custom;RenderSettings.customReflectionTexture=cube;RenderSettings.reflectionIntensity=.65f;
            RenderSettings.fog=false;
            camera.clearFlags=CameraClearFlags.Skybox;
            var sun=UnityEngine.Object.FindFirstObjectByType<Light>();sun.intensity=.35f;sun.color=new Color(1,.98f,.94f);sun.shadows=LightShadows.Soft;sun.shadowStrength=.55f;sun.shadowBias=.1f;sun.shadowNormalBias=.2f;sun.transform.rotation=Quaternion.Euler(50,-35,0);RenderSettings.sun=sun;
            // The source pipeline remains intact; this asset belongs only to the trial.
            var pipeline=UnityEngine.Object.Instantiate((UniversalRenderPipelineAsset)GraphicsSettings.defaultRenderPipeline);
            const string pipelinePath="Assets/Game/Art/Lighting/OvercastURP.asset";
            AssetDatabase.DeleteAsset(pipelinePath);AssetDatabase.CreateAsset(pipeline,pipelinePath);
            pipeline.mainLightShadowmapResolution=2048;pipeline.shadowDistance=65;pipeline.shadowCascadeCount=2;pipeline.supportsHDR=true;
            GraphicsSettings.defaultRenderPipeline=pipeline;QualitySettings.renderPipeline=pipeline;
            DynamicGI.UpdateEnvironment();
            // No district meshes are marked ContributeGI: this updates environment data,
            // not an expensive full-district lightmap bake. Full GI remains a separate step.
            bool baked=Lightmapping.Bake();
            Capture(camera,Out+"/overcast.png");
            EditorSceneManager.SaveScene(scene,"Assets/Game/Scenes/ReconstructionLightingTrial.unity");
            AssetDatabase.SaveAssets();
            File.WriteAllText(Out+"/result.txt","LIGHTING_TRIAL_READY\nHDRI=PolyHaven KloofendalOvercast1k CC0\nenvironment_bake="+baked+" ambient_probe_L0="+RenderSettings.ambientProbe[0,0]+"\nFull building GI bake not run; frame rate not measured. Fixed camera before/after saved.\nscene=Assets/Game/Scenes/ReconstructionLightingTrial.unity");
            Debug.Log("LIGHTING_TRIAL_READY");
        }
        static void Capture(Camera camera,string path)
        {
            var rt=new RenderTexture(1280,800,24,RenderTextureFormat.ARGBHalf);rt.Create();var previous=RenderTexture.active;
            camera.targetTexture=rt;camera.Render();RenderTexture.active=rt;
            var image=new Texture2D(1280,800,TextureFormat.RGB24,false);image.ReadPixels(new Rect(0,0,1280,800),0,0);image.Apply();File.WriteAllBytes(path,image.EncodeToPNG());
            camera.targetTexture=null;RenderTexture.active=previous;UnityEngine.Object.DestroyImmediate(image);rt.Release();UnityEngine.Object.DestroyImmediate(rt);
        }
    }
}
