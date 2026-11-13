using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;
namespace Dorogomilovo.Editor {
public static class GP09PipeStudyImport {
 const string Root="Assets/Game/Art/Studies/GP09Pipe/", Evidence="Evidence/GP09PipeRefinement20261113/Unity";
 [Serializable] class Metadata {public float[] bounds_min,bounds_max;}
 [Serializable] class Receipt {public string status,error,scope="Isolated candidate prefab only; no main scene placement";public int renderers,materials;public bool bounds_pass,materials_pass;public Vector3 actual_size;}
 public static void Run() {
  var r=new Receipt();var original=SceneManager.GetActiveScene();Scene temporary=default;bool oldAsync=ShaderUtil.allowAsyncCompilation;ShaderUtil.allowAsyncCompilation=false;Directory.CreateDirectory(Evidence);
  try {
   AssetDatabase.Refresh();var importer=(ModelImporter)AssetImporter.GetAtPath(Root+"GP09Pipe.fbx");importer.globalScale=1;importer.useFileScale=true;importer.bakeAxisConversion=false;importer.importCameras=false;importer.importLights=false;importer.SaveAndReimport();
   var manifest=ReconstructionPbrTransfer.LoadManifest(Root+"manifest.json");var metadata=JsonUtility.FromJson<Metadata>(File.ReadAllText(Root+"manifest.json"));Directory.CreateDirectory(Root+"Materials");AssetDatabase.Refresh();var mats=new Dictionary<string,Material>();
   foreach(var record in manifest.materials){var safe=string.Concat(record.name.Select(c=>char.IsLetterOrDigit(c)?c:'_'));var path=Root+"Materials/"+safe+".mat";var m=AssetDatabase.LoadAssetAtPath<Material>(path);if(!m){m=new Material(Shader.Find("Universal Render Pipeline/Lit"));AssetDatabase.CreateAsset(m,path);}ReconstructionPbrTransfer.ApplyConstant(m,record,2);mats.Add(record.name,m);}
   // A fresh batch editor starts with an untitled scene which cannot accept additive scenes.
   var mode=Application.isBatchMode&&string.IsNullOrEmpty(original.path)?NewSceneMode.Single:NewSceneMode.Additive;
   temporary=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,mode);SceneManager.SetActiveScene(temporary);var model=AssetDatabase.LoadAssetAtPath<GameObject>(Root+"GP09Pipe.fbx");var go=(GameObject)PrefabUtility.InstantiatePrefab(model,temporary);go.name="GP09Pipe_CANDIDATE_NOT_REGISTERED";var renderers=go.GetComponentsInChildren<MeshRenderer>(true);r.renderers=renderers.Length;r.materials=mats.Count;
   foreach(var renderer in renderers)renderer.sharedMaterials=renderer.sharedMaterials.Select(m=>mats[m.name]).ToArray();var b=renderers[0].bounds;foreach(var renderer in renderers)b.Encapsulate(renderer.bounds);r.actual_size=b.size;
   var min=new Vector3(-metadata.bounds_max[0],metadata.bounds_min[2],-metadata.bounds_max[1]);var max=new Vector3(-metadata.bounds_min[0],metadata.bounds_max[2],-metadata.bounds_min[1]);r.bounds_pass=(b.size-(max-min)).magnitude<.001f&&(b.center-(max+min)/2).magnitude<.001f&&b.size.z<.5f&&b.size.x<6&&b.size.y<4;r.materials_pass=renderers.All(x=>x.sharedMaterials.All(m=>m&&m.shader&&m.shader.name=="Universal Render Pipeline/Lit"&&m.GetFloat("_Surface")==0));if(!r.bounds_pass||!r.materials_pass||r.renderers!=manifest.mesh_count)throw new Exception("Pipe import bounds/material/count mismatch");
   PrefabUtility.SaveAsPrefabAsset(go,Root+"GP09Pipe.prefab");AssetDatabase.SaveAssets();RenderSettings.ambientMode=AmbientMode.Flat;RenderSettings.ambientLight=Color.gray;var sh=new SphericalHarmonicsL2();sh.AddAmbientLight(Color.gray);RenderSettings.ambientProbe=sh;
   var camera=new GameObject("Pipe review camera").AddComponent<Camera>();SceneManager.MoveGameObjectToScene(camera.gameObject,temporary);camera.transform.position=b.center+new Vector3(1,.4f,8);camera.transform.LookAt(b.center);camera.orthographic=true;camera.orthographicSize=2.1f;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=new Color(.12f,.12f,.12f);camera.nearClipPlane=.05f;camera.farClipPlane=50;
   var light=new GameObject("Pipe review key").AddComponent<Light>();SceneManager.MoveGameObjectToScene(light.gameObject,temporary);light.type=LightType.Directional;light.intensity=1;light.transform.rotation=Quaternion.Euler(40,150,0);foreach(var m in mats.Values)ShaderUtil.CompilePass(m,0,true);
   ReconstructionMaterialReview.Capture(camera,Evidence+"/first-frame-diagnostic.png");ReconstructionMaterialReview.Capture(camera,Evidence+"/pipe-unity.png");r.status="import_prefab_checks_pass";
  }catch(Exception e){r.status="failed";r.error=e.ToString();Debug.LogException(e);}finally{ShaderUtil.allowAsyncCompilation=oldAsync;if(temporary.IsValid())EditorSceneManager.CloseScene(temporary,true);if(original.IsValid())SceneManager.SetActiveScene(original);File.WriteAllText(Evidence+"/receipt.json",JsonUtility.ToJson(r,true));}EditorApplication.Exit(r.status=="import_prefab_checks_pass"?0:1);
 }
}
}
