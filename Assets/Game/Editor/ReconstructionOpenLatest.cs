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
    [InitializeOnLoad]
    public static class ReconstructionOpenLatest
    {
        static ReconstructionOpenLatest()
        {
            EditorApplication.quitting+=RestoreBaseline;
            EditorSceneManager.activeSceneChangedInEditMode+=OnSceneChanged;
        }
        public static void ApplyAndOpen()
        {
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            if(Environment.GetCommandLineArgs().Contains("-run-material-review"))ReconstructionMaterialReview.Run();
            var scene=EditorSceneManager.OpenScene(ReconstructionBuild.ScenePath);
            ReconstructionPbrTransfer.RefreshExistingSceneMaterials();
            var sun=GameObject.Find("Daylight").GetComponent<Light>();
            sun.transform.rotation=Quaternion.LookRotation(new Vector3(.6f,-1,-.3f));sun.intensity=1.2f;
            sun.shadows=LightShadows.Soft;sun.shadowBias=.05f;sun.shadowNormalBias=.2f;RenderSettings.sun=sun;
            var ambient=new SphericalHarmonicsL2();ambient.AddAmbientLight(new Color(.3f,.32f,.35f));RenderSettings.ambientProbe=ambient;
            // Explicit review session: restore the baseline before switching to a different scene or quitting.
            var pipeline=AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Game/Art/Lighting/ReconstructionReviewURP.asset");
            if(!pipeline)throw new Exception("Review pipeline asset missing");
            GraphicsSettings.defaultRenderPipeline=pipeline;QualitySettings.renderPipeline=null;
            EditorSceneManager.SaveScene(scene);AssetDatabase.SaveAssets();
            if(!Application.isBatchMode)
            {
                var house=UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None).Single(r=>r.name=="Бережковская набережная 4");
                Selection.activeGameObject=house.gameObject;
                var view=EditorWindow.GetWindow<SceneView>();view.LookAt(house.bounds.center,Quaternion.LookRotation(new Vector3(-.3f,-.15f,-1)),house.bounds.extents.magnitude*1.2f);
            }
            EditorApplication.quitting-=RestoreBaseline;EditorApplication.quitting+=RestoreBaseline;
            EditorSceneManager.activeSceneChangedInEditMode-=OnSceneChanged;EditorSceneManager.activeSceneChangedInEditMode+=OnSceneChanged;
            Directory.CreateDirectory("Evidence/UnityMaterials");
            File.WriteAllText("Evidence/UnityMaterials/editor-latest-loaded.txt","LATEST_REVIEW_LOADED\nVersioned PBR manifest refreshed in place; linear RGB converted once, source BSDF Alpha preserved; brick maps retained.\nScene ReconstructionReview.unity; source geometry unchanged; provisional study remains F3.\nReview URP is explicit for this editor session; quitting or switching restores District URP.\nPlayer verification is recorded separately in build/runtime receipts.");
            Debug.Log("LATEST_REVIEW_LOADED");
        }
        public static void ApplyAndBuildProfilePlayer()
        {
            ReconstructionPbrTransfer.RunContractChecks();
            ApplyAndOpen();
            BuildLatestPlayer();
        }
        public static void BuildLatestPlayer()
        {
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            var scene=EditorSceneManager.OpenScene(ReconstructionBuild.ScenePath);
            var baseline=AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Game/Settings/DistrictURP.asset");
            var profile=AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Game/Art/Lighting/ReconstructionReviewURP.asset");
            GraphicsSettings.defaultRenderPipeline=profile;QualitySettings.renderPipeline=null;
            if(!GraphicsSettings.GetSettingsForRenderPipeline<UniversalRenderPipeline>())throw new Exception("URP global settings are not registered before build");
            QualitySettings.renderPipeline=profile;AssetDatabase.SaveAssets();
            Debug.Log("PLAYER_URP_BUILD_CONFIGURATION "+GraphicsSettings.defaultRenderPipeline.name+" / "+QualitySettings.renderPipeline.name);
            var house=UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None).Single(r=>r.name=="Бережковская набережная 4");
            Physics.SyncTransforms();
            if(!house.GetComponent<MeshCollider>().Raycast(new Ray(house.bounds.center+Vector3.up*100,Vector3.down),out var roofHit,100)||roofHit.normal.y<.9f)
                throw new Exception("House4 roof missing or inward-facing from above");
            Debug.Log("HOUSE4_UPWARD_ROOF_RAY_PASS "+roofHit.point);
            try
            {
                string output=Environment.GetCommandLineArgs().Contains("-latest-source-review")?"Builds/LatestSourceFix/Berezhki.exe":Environment.GetCommandLineArgs().Contains("-walk-current-build")?"Builds/CurrentWalk/Berezhki.exe":Environment.GetCommandLineArgs().Contains("-south-gable-build")?"Builds/SouthGableVerified/Berezhki.exe":Environment.GetCommandLineArgs().Contains("-bridge-profile-build")?"Builds/BridgeProfileVerified/Berezhki.exe":Environment.GetCommandLineArgs().Contains("-verified-roof-build")?"Builds/ReconstructionVerified/Berezhki.exe":"Builds/ReconstructionMaterials/Berezhki.exe";
                Directory.CreateDirectory(Path.GetDirectoryName(output));
                var report=BuildPipeline.BuildPlayer(new BuildPlayerOptions{scenes=new[]{scene.path},locationPathName=output,target=BuildTarget.StandaloneWindows64,options=BuildOptions.None});
                File.WriteAllText("Evidence/UnityMaterials/latest-player-build.txt",report.summary.result+" errors="+report.summary.totalErrors+" bytes="+report.summary.totalSize);
                if(report.summary.result!=UnityEditor.Build.Reporting.BuildResult.Succeeded)throw new Exception("Latest player build failed");
                Debug.Log("LATEST_PLAYER_BUILD_PASS");
            }
            finally { GraphicsSettings.defaultRenderPipeline=baseline;QualitySettings.renderPipeline=null;AssetDatabase.SaveAssets(); }
        }
        static void OnSceneChanged(UnityEngine.SceneManagement.Scene previous,UnityEngine.SceneManagement.Scene next)
        {
            if(BuildPipeline.isBuildingPlayer)return;
            if(next.path!="Assets/Game/Scenes/ReconstructionReview.unity")RestoreBaseline();
        }
        static void RestoreBaseline()
        {
            if(BuildPipeline.isBuildingPlayer)return;
            GraphicsSettings.defaultRenderPipeline=AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Game/Settings/DistrictURP.asset");
            QualitySettings.renderPipeline=null;AssetDatabase.SaveAssets();
        }
    }
}
