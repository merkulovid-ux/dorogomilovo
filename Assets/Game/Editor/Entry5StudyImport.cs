using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using Object=UnityEngine.Object;
namespace Dorogomilovo.Editor {
public static class Entry5StudyImport {
 static string Root="Assets/Game/Art/Studies/Entry5/";
 static string EvidenceRoot="Evidence/Entry5UnityStudy20261112";
 [Serializable] class Metadata { public float[] bounds_min,bounds_max; public string source_sha256; }
 [Serializable] class Receipt { public string status,error,source_sha256,scope="Isolated study prefab/import; no main scene placement or Player build"; public int renderers,materials; public bool bounds_pass,material_pass; public bool async_before,shader_compiling_before,all_forward_passes_compiled; public string render_pipeline; public Color door_color; public Vector3 actual_size,expected_size; }
 public static void Run() {
  if(Environment.GetCommandLineArgs().Contains("-entry5V8")){Root="Assets/Game/Art/Studies/Entry5V8/";EvidenceRoot="Evidence/Entry5GroundSurface20261113/Unity";}
  if(Environment.GetCommandLineArgs().Contains("-entry5V7")){Root="Assets/Game/Art/Studies/Entry5V7/";EvidenceRoot="Evidence/Entry5Consolidated20261113/Unity";}
  var r=new Receipt(); Scene temporary=default;var active=SceneManager.GetActiveScene();bool oldAsync=ShaderUtil.allowAsyncCompilation;r.async_before=oldAsync;r.shader_compiling_before=ShaderUtil.anythingCompiling;ShaderUtil.allowAsyncCompilation=false;
  try {
   Directory.CreateDirectory(EvidenceRoot);
   AssetDatabase.Refresh(); var importer=(ModelImporter)AssetImporter.GetAtPath(Root+"Entry5Context.fbx");
   importer.globalScale=1;importer.useFileScale=true;importer.bakeAxisConversion=false;importer.isReadable=true;importer.importCameras=false;importer.importLights=false;importer.SaveAndReimport();
   var manifest=ReconstructionPbrTransfer.LoadManifest(Root+"manifest.json");var meta=JsonUtility.FromJson<Metadata>(File.ReadAllText(Root+"manifest.json"));r.source_sha256=meta.source_sha256;
   Directory.CreateDirectory(Root+"Materials");AssetDatabase.Refresh();var mats=new Dictionary<string,Material>();
   foreach(var record in manifest.materials) {string safe=string.Concat(record.name.Select(c=>char.IsLetterOrDigit(c)?c:'_'));string path=Root+"Materials/"+safe+".mat";var mat=AssetDatabase.LoadAssetAtPath<Material>(path);if(!mat){mat=new Material(Shader.Find("Universal Render Pipeline/Lit"));AssetDatabase.CreateAsset(mat,path);}ReconstructionPbrTransfer.ApplyConstant(mat,record,2);mats.Add(record.name,mat);}
   if(active.IsValid() && string.IsNullOrEmpty(active.path)) { if(active.rootCount!=0) throw new Exception("Refuse to save a nonempty untitled scene"); EditorSceneManager.SaveScene(active,Root+"ImportBootstrap.unity"); }
   temporary=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Additive);SceneManager.SetActiveScene(temporary);
   var model=AssetDatabase.LoadAssetAtPath<GameObject>(Root+"Entry5Context.fbx");var go=(GameObject)PrefabUtility.InstantiatePrefab(model,temporary);go.name="Entry5Context_CANDIDATE_NOT_PLACED";
   var renderers=go.GetComponentsInChildren<MeshRenderer>(true);r.renderers=renderers.Length;r.materials=mats.Count;
   foreach(var renderer in renderers)renderer.sharedMaterials=renderer.sharedMaterials.Select(m=>mats[m.name]).ToArray();
   var bounds=renderers[0].bounds;foreach(var renderer in renderers)bounds.Encapsulate(renderer.bounds);
   Vector3 expectedMin=new Vector3(-meta.bounds_max[0],meta.bounds_min[2],-meta.bounds_max[1]);Vector3 expectedMax=new Vector3(-meta.bounds_min[0],meta.bounds_max[2],-meta.bounds_min[1]);
   r.actual_size=bounds.size;r.expected_size=expectedMax-expectedMin;r.bounds_pass=(r.actual_size-r.expected_size).magnitude<.005f && (bounds.center-(expectedMin+expectedMax)/2).magnitude<.005f;
   r.material_pass=renderers.All(x=>x.sharedMaterials.All(m=>m&&m.shader&&m.shader.name=="Universal Render Pipeline/Lit"&&m.GetFloat("_Surface")==0));
   if(!r.bounds_pass||!r.material_pass||r.renderers!=manifest.mesh_count)throw new Exception("Study import checks failed");
   PrefabUtility.SaveAsPrefabAsset(go,Root+"Entry5Context.prefab");AssetDatabase.SaveAssets();
   r.render_pipeline=GraphicsSettings.currentRenderPipeline?GraphicsSettings.currentRenderPipeline.name:"none"; if(!(GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset))throw new Exception("Expected active URP for material render");r.door_color=mats["Door"].GetColor("_BaseColor");
   RenderSettings.ambientMode=AmbientMode.Flat;RenderSettings.ambientLight=new Color(.6f,.6f,.6f);var sh=new SphericalHarmonicsL2();sh.AddAmbientLight(new Color(.6f,.6f,.6f));RenderSettings.ambientProbe=sh;RenderSettings.fog=false;
   var camera=new GameObject("Study camera").AddComponent<Camera>();SceneManager.MoveGameObjectToScene(camera.gameObject,temporary);camera.scene=temporary;camera.transform.position=new Vector3(5,4.3f,8);camera.transform.LookAt(new Vector3(0,1.55f,.3f));camera.orthographic=true;camera.orthographicSize=3;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=new Color(.12f,.12f,.12f);camera.nearClipPlane=.05f;camera.farClipPlane=100;
   var light=new GameObject("Study key").AddComponent<Light>();SceneManager.MoveGameObjectToScene(light.gameObject,temporary);light.type=LightType.Directional;light.intensity=1;light.transform.rotation=Quaternion.Euler(45,-35,0);
   foreach(var material in mats.Values)ShaderUtil.CompilePass(material,0,true);r.all_forward_passes_compiled=mats.Values.All(m=>ShaderUtil.IsPassCompiled(m,0));
   ReconstructionMaterialReview.Capture(camera,EvidenceRoot+"/entry5-lit-first-frame.png");
   ReconstructionMaterialReview.Capture(camera,EvidenceRoot+"/entry5-unity.png");
   // Diagnostic clone materials only: isolate texture/material assignment from Lit lighting.
   var saved=renderers.Select(x=>x.sharedMaterials).ToArray();var controls=new List<Material>();
   try { foreach(var renderer in renderers) renderer.sharedMaterials=renderer.sharedMaterials.Select(m=>{var c=new Material(Shader.Find("Universal Render Pipeline/Unlit"));c.SetColor("_BaseColor",m.GetColor("_BaseColor"));controls.Add(c);return c;}).ToArray();
    ReconstructionMaterialReview.Capture(camera,EvidenceRoot+"/entry5-unlit-control.png");
   } finally {for(int i=0;i<renderers.Length;i++)renderers[i].sharedMaterials=saved[i];foreach(var c in controls)Object.DestroyImmediate(c);}
// Single-variable control: transferred material state with an explicit white base texture.
   foreach(var m in mats.Values)m.SetTexture("_BaseMap",Texture2D.whiteTexture);
   ReconstructionMaterialReview.Capture(camera,EvidenceRoot+"/entry5-white-basemap-control.png");
   foreach(var m in mats.Values)m.SetTexture("_BaseMap",null);
   // Compare freshly constructed Lit defaults with transferred material state.
   var fresh=new List<Material>();
   try {foreach(var renderer in renderers)renderer.sharedMaterials=renderer.sharedMaterials.Select(m=>{var c=new Material(Shader.Find("Universal Render Pipeline/Lit"));c.SetColor("_BaseColor",m.GetColor("_BaseColor"));fresh.Add(c);return c;}).ToArray();
    ReconstructionMaterialReview.Capture(camera,EvidenceRoot+"/entry5-fresh-lit-control.png");
   }finally{for(int i=0;i<renderers.Length;i++)renderers[i].sharedMaterials=saved[i];foreach(var c in fresh)Object.DestroyImmediate(c);}
   r.status="import_and_prefab_checks_pass";
  }catch(Exception e){r.status="failed";r.error=e.ToString();Debug.LogException(e);}
  finally {ShaderUtil.allowAsyncCompilation=oldAsync;if(temporary.IsValid())EditorSceneManager.CloseScene(temporary,true);if(active.IsValid())SceneManager.SetActiveScene(active);Directory.CreateDirectory(EvidenceRoot);File.WriteAllText(EvidenceRoot+"/receipt.json",JsonUtility.ToJson(r,true));}
  EditorApplication.Exit(r.status=="import_and_prefab_checks_pass"?0:1);
 }
}}
