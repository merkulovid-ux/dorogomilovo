using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
namespace Dorogomilovo.Editor {
public static class Sprint1ExportVerification {
 [Serializable] class Receipt {public string status,error,scope="Current production material contract and imported fixture normals/tangents; no scene/build changes";public int materials,constants,bricks,meshes,triangles,opposedNormals;public List<string> differences=new List<string>();}
 public static void Run(){var r=new Receipt();string output="Evidence/Sprint1Close20261114";Directory.CreateDirectory(output);
 try {
  ReconstructionPbrTransfer.RunContractChecks();var manifest=ReconstructionPbrTransfer.LoadManifest("Assets/Game/Art/Reconstruction/manifest.json");
  foreach(var record in manifest.materials){r.materials++;string safe=string.Concat(record.name.Select(c=>char.IsLetterOrDigit(c)?c:'_'));var m=AssetDatabase.LoadAssetAtPath<Material>("Assets/Game/Generated/ReconstructionMaterials/"+safe+".mat");if(!m)throw new Exception("Missingmaterial "+record.name);
   if(record.original_brick){r.bricks++;if(!m.GetTexture("_BaseMap"))r.differences.Add(record.name+": missing brick base map");continue;}
   r.constants++;var reference=new Material(Shader.Find("Universal Render Pipeline/Lit"));try{ReconstructionPbrTransfer.ApplyConstant(reference,record,2);foreach(var prop in new[]{"_Metallic","_Smoothness","_Surface","_ZWrite"})if(Mathf.Abs(m.GetFloat(prop)-reference.GetFloat(prop))>.0001f)r.differences.Add(record.name+":"+prop);if((Vector4)(m.GetColor("_BaseColor")-reference.GetColor("_BaseColor")) is Vector4 delta&&delta.magnitude>.001f)r.differences.Add(record.name+":BaseColor");}finally{UnityEngine.Object.DestroyImmediate(reference);}
  }
  foreach(var path in new[]{"Assets/ExportBridgeAudit/Fixtures/Audit.fbx","Assets/ExportBridgeAudit/Fixtures/Audit.blend"})foreach(var mesh in AssetDatabase.LoadAllAssetsAtPath(path).OfType<Mesh>()){r.meshes++;var v=mesh.vertices;var n=mesh.normals;var t=mesh.tangents;var ix=mesh.triangles;if(n.Length!=v.Length||t.Length!=v.Length)throw new Exception("Missingnormal/tangentarray");for(int i=0;i<n.Length;i++)if(Mathf.Abs(n[i].magnitude-1)>.01f||Mathf.Abs(Vector3.Dot(n[i],new Vector3(t[i].x,t[i].y,t[i].z)))>.01f)throw new Exception("Nonunitnormal or nonorthogonaltangent");for(int j=0;j<ix.Length;j+=3){var face=Vector3.Cross(v[ix[j+1]]-v[ix[j]],v[ix[j+2]]-v[ix[j]]);if(face.sqrMagnitude<1e-12)continue;float dot=Vector3.Dot(face/Mathf.Sqrt(face.sqrMagnitude),n[ix[j]]);if(Mathf.Abs(dot)<.9f)throw new Exception("Normaldisagreeswithfaceplane mesh="+mesh.name+" dot="+dot+" face="+face.normalized+" normal="+n[ix[j]]);if(dot<0)r.opposedNormals++;r.triangles++;}}
  r.status=r.differences.Count==0?"passed":"material_differences_found";
 }catch(Exception e){r.status="failed";r.error=e.ToString();}File.WriteAllText(output+"/current-export-verification.json",JsonUtility.ToJson(r,true));EditorApplication.Exit(r.status=="passed"?0:1);}
}
}
