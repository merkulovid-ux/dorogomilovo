using UnityEngine;
using UnityEditor;
using System.IO;
using System.Linq;
using System.Collections.Generic;
namespace Dorogomilovo.Editor {
public static class Gallery30 {
    public static void Install(){
        const float sc=42.37f;
        var origin=new Vector3(31.85f,0,40.27f);
        var s=new Vector3(-53.57f,0,-91.37f).normalized;
        var d=new Vector3(91.37f,0,-53.57f).normalized;
        var f=GameObject.Find("S27 H4010D :: Courtyard Upper Galleries, Ladders & Roof").GetComponent<MeshFilter>();
        var mats=f.GetComponent<MeshRenderer>().sharedMaterials;
        var m=Object.Instantiate(f.sharedMesh);
        var pts=m.vertices.Select(v=>f.transform.TransformPoint(v)-origin).Select(v=>new Vector3(Vector3.Dot(v,s)-sc,Vector3.Dot(v,d),v.y)).ToArray();
        int shell=-1,pane=-1,count=0;
        bool On(float x,float a,float b)=>Mathf.Min(Mathf.Abs(x-a),Mathf.Abs(x-b))<.006f;
        bool Wall(Vector3 p)=>On(p.x,-3.4f,3.4f)&&On(p.y,-4.6f,-.11f)&&On(p.z,31.65f,33.10f);
        bool Panel(Vector3 p)=>On(p.x,-.34f,.34f)&&On(p.y,-.13f,-.06f)&&On(p.z,31.82f,32.82f);
        for(int i=0;i<m.subMeshCount;i++){
            int[] t=m.GetTriangles(i);
            var keep=new List<int>();
            for(int j=0;j<t.Length;j+=3){
                var a=pts[t[j]];var b=pts[t[j+1]];var c=pts[t[j+2]];
                if(Wall(a)&&Wall(b)&&Wall(c)){shell=i;count++;}
                else if(Panel(a)&&Panel(b)&&Panel(c)){pane=i;count++;}
                else keep.AddRange(new[]{t[j],t[j+1],t[j+2]});
            }
            m.SetTriangles(keep,i);
        }
        Debug.Log($"NICHE30 {count} shell={shell} pane={pane}");
        if(count!=24||shell<0||pane<0||shell==pane)throw new IOException("Unexpected attic geometry");
        Mesh Save(Mesh mesh,string key){
            var path="Assets/Game/Art/Entry30/"+key+".asset";
            var asset=AssetDatabase.LoadAssetAtPath<Mesh>(path);
            if(!asset){AssetDatabase.CreateAsset(mesh,path);return mesh;}
            EditorUtility.CopySerialized(mesh,asset);EditorUtility.SetDirty(asset);return asset;
        }
        f.sharedMesh=Save(m,"Gallery30");
        var root=new GameObject("S30 recessed attic trial");
        void Box(string key,float a,float b,float back,float front,float bottom,float top,Material mat){
            var part=GameObject.CreatePrimitive(PrimitiveType.Cube);
            Object.DestroyImmediate(part.GetComponent<Collider>());
            part.name="S30 "+key;
            part.transform.SetParent(root.transform);
            part.transform.SetPositionAndRotation(origin+s*(sc+(a+b)/2)+d*((back+front)/2)+Vector3.up*((bottom+top)/2),Quaternion.LookRotation(d));
            part.transform.localScale=new Vector3(b-a,top-bottom,front-back);
            part.GetComponent<Renderer>().sharedMaterial=mat;
            var filter=part.GetComponent<MeshFilter>();
            var mesh=Object.Instantiate(filter.sharedMesh);
            var ns=mesh.normals;
            mesh.uv=mesh.vertices.Select((v,i)=>{
                var w=part.transform.TransformPoint(v)-origin;
                return new Vector2(Vector3.Dot(w,Mathf.Abs(ns[i].x)>.5f?d:s),Mathf.Abs(ns[i].y)>.5f?Vector3.Dot(w,d):w.y)/2.4f;
            }).ToArray();
            filter.sharedMesh=Save(mesh,"Attic30"+key);
        }
        var brick=GameObject.Find("V41 :: Batch :: V41 - Facade and openings :: Light brick").GetComponent<Renderer>().sharedMaterial;
        Debug.Log($"NICHE_FINISH {mats[shell].name} -> {brick.name}");
        Box("Left",-3.40f,-.34f,-4.6f,-.11f,31.65f,33.10f,brick);
        Box("Right",.34f,3.40f,-4.6f,-.11f,31.65f,33.10f,brick);
        Box("Head",-.34f,.34f,-4.6f,-.11f,32.82f,33.10f,brick);
        Box("Base",-.34f,.34f,-4.6f,-.11f,31.65f,31.82f,brick);
        Box("Back",-.34f,.34f,-4.6f,-.39f,31.82f,32.82f,mats[pane]);
        Box("Drip",-.38f,.38f,-.112f,.035f,31.78f,31.821f,mats[pane]);
    }
}
}