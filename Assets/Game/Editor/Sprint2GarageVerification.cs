using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
namespace Dorogomilovo.Editor {
public static class Sprint2GarageVerification {
 public static void BuildPlayer(){Directory.CreateDirectory("Builds/Sprint2Garage");Directory.CreateDirectory("Evidence/Sprint2GarageVerification");var report=BuildPipeline.BuildPlayer(new BuildPlayerOptions{scenes=new[]{"Assets/Game/Scenes/ReconstructionReview.unity"},locationPathName="Builds/Sprint2Garage/Berezhki.exe",target=BuildTarget.StandaloneWindows64,options=BuildOptions.None});File.WriteAllText("Evidence/Sprint2GarageVerification/build.txt",report.summary.result+"\nerrors="+report.summary.totalErrors+"\nbytes="+report.summary.totalSize);EditorApplication.Exit(report.summary.result==UnityEditor.Build.Reporting.BuildResult.Succeeded?0:1);}
 [Serializable] class Receipt {public string status,error,scope="Current saved scene garage study; no placement accuracy or human acceptance";public int components,wallRayProbes,wallRayHits,renderers;public bool colliderPresent,studyHiddenInitially,toggleBinding;public Vector3 garageSize;}
 static string Key(Vector3 p)=>Mathf.RoundToInt(p.x*100000)+","+Mathf.RoundToInt(p.y*100000)+","+Mathf.RoundToInt(p.z*100000);
 public static void CaptureIntegrated()
 {
  var previousPipeline = UnityEngine.Rendering.GraphicsSettings.defaultRenderPipeline;
  var previousQuality = QualitySettings.renderPipeline;
  var previousAsync = ShaderUtil.allowAsyncCompilation;
  try
  {
   EditorSceneManager.OpenScene("Assets/Game/Scenes/ReconstructionReview.unity");
   var oldWalk = UnityEngine.Object.FindFirstObjectByType<ReconstructionWalk>();
   oldWalk.provisionalStudy.SetActive(true);
   var target = oldWalk.provisionalStudy.GetComponentsInChildren<MeshRenderer>()
      .Single(renderer => renderer.name == "Garage connected provisional wall envelope").bounds.center;

   EditorSceneManager.OpenScene("Assets/Game/Scenes/IntegratedDistrictWalk.unity");
   var pipeline = AssetDatabase.LoadAssetAtPath<UnityEngine.Rendering.RenderPipelineAsset>(
      "Assets/Game/Art/Lighting/ReconstructionReviewURP.asset");
   UnityEngine.Rendering.GraphicsSettings.defaultRenderPipeline = pipeline;
   QualitySettings.renderPipeline = pipeline;
   ShaderUtil.allowAsyncCompilation = false;
   var study = UnityEngine.Object.FindFirstObjectByType<ReconstructionWalk>().provisionalStudy;
   var camera = new GameObject("Garage comparison camera").AddComponent<Camera>();
   camera.transform.position = target + new Vector3(18, 26, -30);
   camera.transform.LookAt(target);
   camera.fieldOfView = 55;
   camera.farClipPlane = 500;
   camera.nearClipPlane = .1f;
   camera.clearFlags = CameraClearFlags.SolidColor;
   camera.backgroundColor = new Color(.4f, .5f, .6f);
   var ambient = new SphericalHarmonicsL2();
   ambient.AddAmbientLight(new Color(.4f, .4f, .4f));
   RenderSettings.ambientProbe = ambient;
   const string root = "Evidence/IntegratedGarageMaterialCheck";
   Directory.CreateDirectory(root);
   study.SetActive(true);
   ReconstructionMaterialReview.Capture(camera, root + "/garage-on-first.png");
   ReconstructionMaterialReview.Capture(camera, root + "/garage-on.png");
   study.SetActive(false);
   ReconstructionMaterialReview.Capture(camera, root + "/garage-off.png");
   Debug.Log("INTEGRATED_GARAGE_CAPTURE_PASS");
  }
  finally
  {
   ShaderUtil.allowAsyncCompilation = previousAsync;
   UnityEngine.Rendering.GraphicsSettings.defaultRenderPipeline = previousPipeline;
   QualitySettings.renderPipeline = previousQuality;
  }
 }
 public static void Run(){var r=new Receipt();const string root="Evidence/Sprint2GarageVerification";Directory.CreateDirectory(root);bool oldAsync=ShaderUtil.allowAsyncCompilation;ShaderUtil.allowAsyncCompilation=false;
 try {
  var scene=EditorSceneManager.OpenScene("Assets/Game/Scenes/ReconstructionReview.unity");var all=Resources.FindObjectsOfTypeAll<MeshRenderer>().Where(x=>x.gameObject.scene==scene).ToArray();var wall=all.Single(x=>x.name=="Garage connected provisional wall envelope");var walk=UnityEngine.Object.FindFirstObjectByType<ReconstructionWalk>();var study=walk.provisionalStudy;r.studyHiddenInitially=!study.activeSelf;r.toggleBinding=wall.transform.IsChildOf(study.transform);r.renderers=study.GetComponentsInChildren<MeshRenderer>(true).Length;
  var mf=wall.GetComponent<MeshFilter>();var mesh=mf.sharedMesh;var vertices=mesh.vertices;var ix=mesh.triangles;var ids=new Dictionary<string,int>();var map=new int[vertices.Length];for(int i=0;i<vertices.Length;i++){string k=Key(vertices[i]);if(!ids.ContainsKey(k))ids[k]=ids.Count;map[i]=ids[k];}
  var graph=Enumerable.Range(0,ids.Count).Select(_=>new HashSet<int>()).ToArray();for(int i=0;i<ix.Length;i+=3)for(int j=0;j<3;j++){int a=map[ix[i+j]],b=map[ix[i+(j+1)%3]];graph[a].Add(b);graph[b].Add(a);}var unseen=new HashSet<int>(Enumerable.Range(0,ids.Count));while(unseen.Count>0){r.components++;var stack=new Stack<int>();int first=unseen.First();unseen.Remove(first);stack.Push(first);while(stack.Count>0)foreach(int next in graph[stack.Pop()])if(unseen.Remove(next))stack.Push(next);}
  study.SetActive(true);Physics.SyncTransforms();var collider=wall.GetComponent<MeshCollider>();r.colliderPresent=collider&&collider.sharedMesh;r.garageSize=wall.bounds.size;
  if(!r.colliderPresent)throw new Exception("Garagewallcollidermissing");
  for(int i=0;i<ix.Length;i+=3){var a=wall.transform.TransformPoint(vertices[ix[i]]);var b=wall.transform.TransformPoint(vertices[ix[i+1]]);var c=wall.transform.TransformPoint(vertices[ix[i+2]]);var normal=Vector3.Cross(b-a,c-a);if(normal.sqrMagnitude<1e-10)continue;normal/=Mathf.Sqrt(normal.sqrMagnitude);if(Mathf.Abs(normal.y)>.2f)continue;var middle=(a+b+c)/3; r.wallRayProbes++;if(collider.Raycast(new Ray(middle+normal*.25f,-normal),out var hit,.5f)&&Mathf.Abs(hit.distance-.25f)<.01f)r.wallRayHits++;}
  if(r.components!=1||!r.studyHiddenInitially||!r.toggleBinding||r.wallRayProbes==0||r.wallRayHits!=r.wallRayProbes)throw new Exception("Garageconnectivity/rays/togglebindingfailed");
  var camera=new GameObject("Garage review camera").AddComponent<Camera>();var bounds=wall.bounds;camera.transform.position=bounds.center+new Vector3(18,26,-30);camera.transform.LookAt(bounds.center);camera.fieldOfView=55;camera.farClipPlane=500;camera.nearClipPlane=.1f;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=new Color(.4f,.5f,.6f);var sh=new SphericalHarmonicsL2();sh.AddAmbientLight(new Color(.4f,.4f,.4f));RenderSettings.ambientProbe=sh;
  ReconstructionMaterialReview.Capture(camera,root+"/first-frame.png");ReconstructionMaterialReview.Capture(camera,root+"/garage-study-on.png");study.SetActive(false);ReconstructionMaterialReview.Capture(camera,root+"/garage-study-off.png");UnityEngine.Object.DestroyImmediate(camera.gameObject);r.status="scene_geometry_physics_togglebinding_pass";
 }catch(Exception e){r.status="failed";r.error=e.ToString();}finally{ShaderUtil.allowAsyncCompilation=oldAsync;File.WriteAllText(root+"/receipt.json",JsonUtility.ToJson(r,true));}EditorApplication.Exit(r.status=="scene_geometry_physics_togglebinding_pass"?0:1);
 }
}
}
