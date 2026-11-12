using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;
namespace Dorogomilovo.Editor {
public static class Entry5PrefabReview {
 const string Out="Evidence/Entry5PrefabReload20261113/";
 [Serializable] class Receipt {public string status,error;public int renderers,materials;public bool geometry,material_references;public string scope="Saved isolated prefab reload only; no main scene placement";}
 public static void Run(){var r=new Receipt();int code=1;
 try{Directory.CreateDirectory(Out);var active=UnityEngine.SceneManagement.SceneManager.GetActiveScene();if(active.IsValid()&&active.rootCount>0)throw new Exception("Refuse nonempty startup scene");
 EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
 var prefab=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Game/Art/Studies/Entry5/Entry5Context.prefab");if(!prefab)throw new Exception("Missing persisted prefab");var go=(GameObject)PrefabUtility.InstantiatePrefab(prefab);
 var rr=go.GetComponentsInChildren<MeshRenderer>();r.renderers=rr.Length;var mm=rr.SelectMany(x=>x.sharedMaterials).Distinct().ToArray();r.materials=mm.Length;
 r.material_references=mm.All(x=>x&&x.shader&&x.shader.name=="Universal Render Pipeline/Lit"&&AssetDatabase.GetAssetPath(x).StartsWith("Assets/Game/Art/Studies/Entry5/Materials/"));
 var b=rr[0].bounds;foreach(var x in rr)b.Encapsulate(x.bounds);r.geometry=rr.Length==148&&(b.size-new Vector3(7,3.7740822f,5)).magnitude<.005f;if(!r.geometry||!r.material_references||mm.Length!=15)throw new Exception("Persisted prefab gate failed");
 RenderSettings.ambientMode=AmbientMode.Flat;RenderSettings.ambientLight=Color.gray;var sh=new SphericalHarmonicsL2();sh.AddAmbientLight(new Color(.6f,.6f,.6f));RenderSettings.ambientProbe=sh;RenderSettings.fog=false;
 var light=new GameObject("Review key").AddComponent<Light>();light.type=LightType.Directional;light.intensity=1;light.transform.rotation=Quaternion.Euler(45,-35,0);
 var c=new GameObject("Review camera").AddComponent<Camera>();c.transform.position=new Vector3(5,4.3f,8);c.transform.LookAt(new Vector3(0,1.55f,.3f));c.orthographic=true;c.orthographicSize=3;c.clearFlags=CameraClearFlags.SolidColor;c.backgroundColor=new Color(.12f,.12f,.12f);c.nearClipPlane=.05f;c.farClipPlane=100;
 for(int i=1;i<=3;i++)ReconstructionMaterialReview.Capture(c,Out+"frame-"+i+".png");
 r.status="persisted_prefab_technical_pass";code=0;
 }catch(Exception e){r.status="failed";r.error=e.ToString();Debug.LogException(e);}finally{Directory.CreateDirectory(Out);File.WriteAllText(Out+"receipt.json",JsonUtility.ToJson(r,true));}EditorApplication.Exit(code);
 }
}}
