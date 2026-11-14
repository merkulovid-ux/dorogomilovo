using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.Build.Reporting;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Dorogomilovo.Editor
{
    public static class ReconstructionBuild
    {
        const string Art = "Assets/Game/Art/Reconstruction/";
        public static string ScenePath => Environment.GetCommandLineArgs().Contains("-latest-source-review") || File.Exists("Assets/Game/Scenes/ReconstructionLatestReview.unity") ? "Assets/Game/Scenes/ReconstructionLatestReview.unity" : "Assets/Game/Scenes/ReconstructionReview.unity";
        public static void BuildVisualIncrement() { ReconstructionMaterialReview.Run(); Build(); }
        public static void Build()
        {
            var baseline=AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Game/Settings/DistrictURP.asset");
            var graphics=GraphicsSettings.defaultRenderPipeline;var quality=QualitySettings.renderPipeline;
            try { BuildInternal(!Environment.GetCommandLineArgs().Contains("-scene-only")); }
            finally { GraphicsSettings.defaultRenderPipeline=graphics?graphics:baseline;QualitySettings.renderPipeline=quality;AssetDatabase.SaveAssets(); }
        }
        static void BuildInternal(bool buildPlayer)
        {
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            var importer = (ModelImporter)AssetImporter.GetAtPath(Art + "Reconstruction.fbx");
            importer.isReadable = true; importer.importCameras = false; importer.importLights = false;
            importer.globalScale = 1; importer.useFileScale = true; importer.SaveAndReimport();
            var manifest = ReconstructionPbrTransfer.LoadManifest(Art + "manifest.json");
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var pipeline=AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Game/Art/Lighting/ReconstructionReviewURP.asset");
            if(!pipeline){pipeline=UnityEngine.Object.Instantiate(AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Game/Settings/DistrictURP.asset"));AssetDatabase.CreateAsset(pipeline,"Assets/Game/Art/Lighting/ReconstructionReviewURP.asset");}
            pipeline.mainLightShadowmapResolution=2048;pipeline.shadowDistance=80;pipeline.shadowCascadeCount=4;
            var serializedPipeline=new SerializedObject(pipeline);serializedPipeline.FindProperty("m_SoftShadowsSupported").boolValue=true;serializedPipeline.ApplyModifiedPropertiesWithoutUndo();
            pipeline.cascade4Split=new Vector3(.1f,.25f,.5f);EditorUtility.SetDirty(pipeline);
            GraphicsSettings.defaultRenderPipeline=pipeline;QualitySettings.renderPipeline=pipeline;
            new GameObject("Review scene rendering profile").AddComponent<ReconstructionReviewPipeline>().pipeline=pipeline;
            var model = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(Art + "Reconstruction.fbx"));
            PrefabUtility.UnpackPrefabInstance(model, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
            model.name = "Район — Blender / двор предварительный";
            var renderers = model.GetComponentsInChildren<MeshRenderer>();
            Vector3 Probe(string name) => renderers.Single(r => r.name == name).bounds.center;
            Vector3 origin = Probe("Export origin");
            Vector3 east = (Probe("Export east") - origin) / 10;
            Vector3 north = (Probe("Export north") - origin) / 10;
            if (Mathf.Abs(east.magnitude - 1) > .001f || Mathf.Abs(north.magnitude - 1) > .001f || Mathf.Abs(Vector3.Dot(east, north)) > .001f)
                throw new Exception("FBX metre/axes validation failed");
            Vector3 Map(float x,float y,float z) => origin - Vector3.up * .5f + east*x + north*y + Vector3.up*z;
            Directory.CreateDirectory("Assets/Game/Generated/ReconstructionMaterials");
            var shader = Shader.Find("Universal Render Pipeline/Lit");
            if (!shader) throw new Exception("URP Lit shader missing");
            var brickRecords=ReconstructionMaterialLibrary.Load().materials.ToDictionary(m=>m.name);
            var mats = manifest.materials.ToDictionary(m => m.name, m => {
                string safe = string.Concat(m.name.Select(c => char.IsLetterOrDigit(c) ? c : '_'));
                string path = "Assets/Game/Generated/ReconstructionMaterials/" + safe + ".mat";
                var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
                if (!mat) { mat = new Material(shader); AssetDatabase.CreateAsset(mat,path); }
                if(m.original_brick) ReconstructionMaterialLibrary.Apply(mat,brickRecords[m.name]);
                else ReconstructionPbrTransfer.ApplyConstant(mat,m,2);
                EditorUtility.SetDirty(mat); return mat;
            });
            int triangles=0,colliders=0;
            foreach(var renderer in renderers)
            {
                if(renderer.name.StartsWith("Export ")) { renderer.gameObject.SetActive(false); continue; }
                renderer.sharedMaterials=renderer.sharedMaterials.Select(m => {
                    if(m && mats.TryGetValue(m.name,out var replacement)) return replacement;
                    throw new Exception("Unmapped material on " + renderer.name + ": " + (m?m.name:"null"));
                }).ToArray();
                var mesh=renderer.GetComponent<MeshFilter>().sharedMesh; triangles+=mesh.triangles.Length/3;
                // Fixed world geometry; vegetation and small facade details do not need physics cooking.
                bool detail=renderer.name.Contains("Leaves") || renderer.name.Contains("Bark") || renderer.name.Contains("Glass") || renderer.name.Contains("Frame") || renderer.name.Contains("Curtain") || renderer.name.Contains("gate seam");
                if(!detail)
                {
                    var collider=renderer.gameObject.AddComponent<MeshCollider>();collider.sharedMesh=mesh;
                    if(renderer.name=="District Ground" || renderer.name=="District Asphalt" || renderer.name=="District Paving")
                    {
                        // Map-derived ribbons can have either winding. Physics must work from above.
                        var collisionMesh=UnityEngine.Object.Instantiate(mesh);
                        var original=mesh.triangles;var both=new int[original.Length*2];Array.Copy(original,both,original.Length);
                        for(int i=0;i<original.Length;i+=3) { both[original.Length+i]=original[i];both[original.Length+i+1]=original[i+2];both[original.Length+i+2]=original[i+1]; }
                        collisionMesh.triangles=both;
                        string path="Assets/Game/Generated/ReconstructionMaterials/"+renderer.name.Replace(' ','_')+"_Collision.asset";
                        AssetDatabase.DeleteAsset(path);AssetDatabase.CreateAsset(collisionMesh,path);collider.sharedMesh=collisionMesh;
                        foreach(var mat in renderer.sharedMaterials) { mat.SetFloat("_Cull",0);EditorUtility.SetDirty(mat); }
                    }
                    colliders++;
                }
            }
            var body=renderers.Single(r => r.name=="Бережковская набережная 4");
            if(Mathf.Abs(body.bounds.size.y-30.35f)>.02f) throw new Exception("House4 height mismatch: "+body.bounds.size);
            var bodyCollider=body.GetComponent<MeshCollider>();
            foreach(var direction in new[]{east,-east,north,-north})
                if(!bodyCollider.Raycast(new Ray(body.bounds.center+direction*120,-direction),out var wallHit,120))
                    throw new Exception("House4 exterior wall absent or inward-facing: "+direction);
            Debug.Log("HOUSE4_FOUR_EXTERIOR_WALL_RAYS_PASS");
            var study=new GameObject("Provisional courtyard study — F3");
            foreach(var renderer in renderers.Where(r=>r.name.StartsWith("Garage connected")||r.name.StartsWith("Boilerhouse4s2")||r.name.StartsWith("G-N ")||r.name.StartsWith("G-SW ")||r.name.StartsWith("Latest source study")))
                renderer.transform.SetParent(study.transform,true);
            study.SetActive(false);
            foreach(var r in renderers.Where(r=>r.name.StartsWith("Export ")).ToArray()) UnityEngine.Object.DestroyImmediate(r.gameObject);
            renderers=renderers.Where(r=>r).ToArray();
            var light=new GameObject("Daylight").AddComponent<Light>();light.type=LightType.Directional;light.intensity=1.2f;light.shadows=LightShadows.Soft;light.shadowStrength=.8f;light.shadowBias=.05f;light.shadowNormalBias=.2f;light.transform.rotation=Quaternion.LookRotation(new Vector3(.6f,-1,-.3f));RenderSettings.sun=light;
            RenderSettings.ambientMode=AmbientMode.Trilight;RenderSettings.ambientSkyColor=new Color(.65f,.72f,.85f);RenderSettings.ambientEquatorColor=new Color(.55f,.56f,.57f);RenderSettings.ambientGroundColor=new Color(.30f,.29f,.27f);
            var ambientProbe=new SphericalHarmonicsL2();ambientProbe.AddAmbientLight(new Color(.3f,.32f,.35f));RenderSettings.ambientProbe=ambientProbe;
            RenderSettings.fog=true;RenderSettings.fogColor=new Color(.67f,.75f,.82f);RenderSettings.fogMode=FogMode.ExponentialSquared;RenderSettings.fogDensity=.0008f;
            var actor=new GameObject("Player — reconstruction walk");
            var controller=actor.AddComponent<CharacterController>();controller.height=1.76f;controller.radius=.3f;controller.center=new Vector3(0,.88f,0);controller.stepOffset=.3f;
            var cameraObject=new GameObject("Main Camera");cameraObject.tag="MainCamera";cameraObject.transform.SetParent(actor.transform);cameraObject.transform.localPosition=Vector3.up*1.64f;
            var camera=cameraObject.AddComponent<Camera>();camera.nearClipPlane=.08f;camera.farClipPlane=2000;camera.fieldOfView=65;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=new Color(.57f,.70f,.82f);cameraObject.AddComponent<AudioListener>();
            var walk=actor.AddComponent<ReconstructionWalk>();walk.evidenceDirectory=Path.GetFullPath("Evidence/UnityReconstruction");
            walk.provisionalStudy=study;
            // Open courtyard approach, with independent ground rays validated below.
            walk.courtyardSpawn=Map(-12,7,.4f);walk.riverSpawn=Map(28,-24,.4f);walk.houseTarget=body.bounds.center;
            Physics.SyncTransforms();
            Vector3 Ground(Vector3 point) { if(!Physics.Raycast(point+Vector3.up*40,Vector3.down,out var hit,80))throw new Exception("No ground at spawn "+point); if(hit.point.y>2)throw new Exception("Spawn landed on roof "+hit.collider.name);return hit.point+Vector3.up*.1f; }
            walk.courtyardSpawn=Ground(walk.courtyardSpawn);walk.riverSpawn=Ground(walk.riverSpawn);actor.transform.position=walk.courtyardSpawn;
            Directory.CreateDirectory("Evidence/UnityMaterials");
            void SourceCamera(float x,float y,float yaw,float pitch)
            {
                camera.transform.position=Map(x,y,2.15f);
                float a=yaw*Mathf.Deg2Rad,b=pitch*Mathf.Deg2Rad;
                camera.transform.rotation=Quaternion.LookRotation(east*Mathf.Sin(a)*Mathf.Cos(b)+north*Mathf.Cos(a)*Mathf.Cos(b)+Vector3.up*Mathf.Sin(b),Vector3.up);
                camera.fieldOfView=60;
            }
            SourceCamera(-7.896008f,-73.582520f,285,18);
            var brickSet=manifest.materials.Where(m=>m.original_brick).Select(m=>mats[m.name]).ToHashSet();
            var originalArrays=renderers.ToDictionary(r=>r,r=>r.sharedMaterials);
            var legacy=new Material(shader);legacy.SetTexture("_BaseMap",AssetDatabase.LoadAssetAtPath<Texture2D>(Art+"OriginalBrick.png"));legacy.SetTextureScale("_BaseMap",new Vector2(1,1/.96f));legacy.SetFloat("_Smoothness",.14f);
            foreach(var renderer in renderers)renderer.sharedMaterials=renderer.sharedMaterials.Select(m=>brickSet.Contains(m)?legacy:m).ToArray();
            ReconstructionMaterialReview.Capture(camera,"Evidence/UnityMaterials/district-before-material.png",1536,472);
            foreach(var pair in originalArrays)pair.Key.sharedMaterials=pair.Value;
            ReconstructionMaterialReview.Capture(camera,"Evidence/UnityMaterials/district-after-material.png",1536,472);
            light.shadows=LightShadows.None;
            ReconstructionMaterialReview.Capture(camera,"Evidence/UnityMaterials/district-without-shadows.png",1536,472);
            light.shadows=LightShadows.Soft;
            SourceCamera(8.021341f,1.669800f,288.7737f,0);
            ReconstructionMaterialReview.Capture(camera,"Evidence/UnityMaterials/district-portal.png",1536,472);
            camera.transform.localPosition=Vector3.up*1.64f;camera.transform.localRotation=Quaternion.identity;camera.fieldOfView=65;
            UnityEngine.Object.DestroyImmediate(legacy);
            File.WriteAllText("Evidence/UnityMaterials/district-review.txt","Fixed source-camera candidates: P004B local(-7.896008,-73.582520,2.15) yaw285pitch18; P006H3(8.021341,1.669800,2.15) yaw288.7737pitch0; vFOV60/res1536x472. Height2m above flatground is estimate, notphotofit.\nHouse4 uses oneOchrebasepalette; Light/Warm belong to otherbuildings. Provisional study disabledbydefault, F3toggle.\nShadow profile:2048/4cascades/80m/soft, lightbias.05/normalbias.2. NobuildingGIbakeorFPSacceptance. Compare no-shadow variant before assigning shadowcause.");
            PlayerSettings.productName="Бережковская 4 — реконструкция";PlayerSettings.defaultScreenWidth=1280;PlayerSettings.defaultScreenHeight=800;PlayerSettings.fullScreenMode=FullScreenMode.Windowed;
            Directory.CreateDirectory("Evidence/UnityReconstruction");
            File.WriteAllText("Evidence/UnityReconstruction/import-result.txt","IMPORT_PASS\nmeshes="+renderers.Length+" triangles="+triangles+" colliders="+colliders+"\nmetre_east="+east+" north="+north+"\nhouse_bounds="+body.bounds+"\nsource_mesh_count="+manifest.mesh_count);
            EditorSceneManager.SaveScene(scene,ScenePath);AssetDatabase.SaveAssets();
            if(!buildPlayer)return;
            string buildOutput=Environment.GetCommandLineArgs().Contains("-south-gable-build")?"Builds/SouthGableVerified/Berezhki.exe":"Builds/ReconstructionMaterials/Berezhki.exe";
            Directory.CreateDirectory(Path.GetDirectoryName(buildOutput));
            var report=BuildPipeline.BuildPlayer(new BuildPlayerOptions{scenes=new[]{ScenePath},locationPathName=buildOutput,target=BuildTarget.StandaloneWindows64,options=BuildOptions.None});
            File.WriteAllText("Evidence/UnityReconstruction/build-result.txt",report.summary.result+"\nerrors="+report.summary.totalErrors+" bytes="+report.summary.totalSize);
            if(report.summary.result!=BuildResult.Succeeded)throw new Exception("Reconstruction build failed");
            Debug.Log("RECONSTRUCTION_BUILD_PASS");
        }
    }
}
