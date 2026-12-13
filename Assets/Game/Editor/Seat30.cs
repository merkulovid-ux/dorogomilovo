using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
namespace Dorogomilovo.Editor {
public static class Seat30 {
    static readonly Vector3 S=new Vector3(-53.57f,0,-91.37f).normalized;
    static readonly Vector3 D=new Vector3(91.37f,0,-53.57f).normalized;
    static readonly Vector3 Y=Vector3.up;
    static float A(Vector3 p)=>Vector3.Dot(p,S);
    static float B(Vector3 p)=>Vector3.Dot(p,D);
    static Mesh Save(Mesh m,string key){
        var path="Assets/Game/Art/Entry30/"+key+".asset";
        var saved=AssetDatabase.LoadAssetAtPath<Mesh>(path);
        if(saved){EditorUtility.CopySerialized(m,saved);EditorUtility.SetDirty(saved);return saved;}
        AssetDatabase.CreateAsset(m,path);return m;
    }
    public static void Install(){
        var supports=GameObject.Find("Q07 :: Bench supports").GetComponent<MeshFilter>();
        var rails=supports.sharedMesh.vertices.Select(p=>supports.transform.TransformPoint(p)).ToArray();
        var all=UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsSortMode.None);
        var borders=all.Where(f=>f.name.EndsWith(" :: Q07 lawn border (photo estimate)")).ToList();
        if(borders.Count!=6 || rails.Length!=2400)throw new IOException("Missing benches");
        for(int i=0;i<6;i++){
            Vector3 Foot(int side){
                var p=Vector3.zero;
                for(int k=0;k<10;k++)p+=rails[i*400+side*200+180+k];
                return p/10+D*.397f-Y*.4135f;
            }
            var p0=Foot(0);var p1=Foot(1);
            var border=borders.OrderBy(f=>f.GetComponent<Renderer>().bounds.SqrDistance((p0+p1)/2)).First();
            if(border.GetComponent<Renderer>().bounds.SqrDistance((p0+p1)/2)>2)throw new IOException("Pair mismatch");
            borders.Remove(border);
            var key=border.name.Substring(0,3);
            var curb=border.sharedMesh.vertices.Select(p=>border.transform.TransformPoint(p)).ToArray();
            float s=curb.Max(A),d=curb.Max(B),z=curb.Max(v=>v.y);
            var legs=new List<Vector3>();var indices=new List<int>();
            var filter=all.Single(f=>AssetDatabase.GetAssetPath(f.sharedMesh)=="Assets/Game/Scenes/Seat"+(i*2+1)+"Metal.asset");
            var copy=UnityEngine.Object.Instantiate(filter.sharedMesh);
            var world=copy.vertices.Select(p=>filter.transform.TransformPoint(p)).ToArray();
            var remove=new bool[world.Length];
            foreach(var p in new[]{p0,p1})foreach(bool front in new[]{false,true}){
                var c=front?p:p-D*.36f;
                int found=0;
                for(int j=0;j<world.Length;j++){
                    var delta=world[j]-c;
                    if(delta.y<-.002f||delta.y>.422f||Mathf.Abs(A(delta))>.033f||Mathf.Abs(B(delta))>.033f)continue;
                    remove[j]=true;found++;
                }
                if(found<8)throw new IOException($"Leg missing {key} {found} {c}");
                int start=legs.Count;
                var profile=new (float height,float bend,float radius)[]{
                  (0,.044f,.042f),(.024f,.044f,.042f),(.05f,.012f,.026f),(.11f,-.008f,.023f),
                  (.19f,-.012f,.023f),(.27f,.002f,.027f),(.33f,.027f,.036f),(.38f,.024f,.043f),(.422f,0,.033f)};
                foreach(var ring in profile)for(int j=0;j<12;j++){
                    float a=j*Mathf.PI/6;
                    float k=front?1:-.55f;
                    legs.Add(c+Y*ring.height+D*(ring.bend*k)+ring.radius*(S*Mathf.Cos(a)+D*Mathf.Sin(a)));
                }
                for(int j=0;j<12;j++){
                    int a=start+j,b=start+(j+1)%12;
                    if(j>0&&j<11)indices.AddRange(new[]{start,a,b,start+96,b+96,a+96});
                    for(int h=0;h<8;h++,a+=12,b+=12)indices.AddRange(new[]{a,a+12,b,b,a+12,b+12});
                }
            }
            if(key=="E01"){
                // 210725 at 00:12–00:14 shows the entire empty bay. Keep the bin and wall.
                var mid=(p0+p1)/2;
                for(int j=0;j<world.Length;j++){
                    var delta=world[j]-mid;
                    if(Mathf.Abs(A(delta))<.86f && B(delta)>-.52f && B(delta)<.16f && world[j].y>.13f && world[j].y<1.12f)
                        remove[j]=true;
                }
                var wood=all.Single(f=>AssetDatabase.GetAssetPath(f.sharedMesh)=="Assets/Game/Scenes/Seat"+(i*2+1)+"Wood.asset");
                if(wood.sharedMesh.triangles.Length!=360)throw new IOException("E6 slats");
                wood.gameObject.SetActive(false);
                var frame=UnityEngine.Object.Instantiate(supports.sharedMesh);
                var parts=frame.triangles;
                var keepFrame=new List<int>();
                for(int j=0;j<parts.Length;j+=3){
                    if(parts[j]/400!=parts[j+1]/400 || parts[j]/400!=parts[j+2]/400)throw new IOException("Cross-seat face");
                    if(parts[j]/400!=i)keepFrame.AddRange(new[]{parts[j],parts[j+1],parts[j+2]});
                }
                if(keepFrame.Count*6!=parts.Length*5)throw new IOException("E6 arm count");
                frame.triangles=keepFrame.ToArray();
                supports.sharedMesh=Save(frame,"Q07Seats30");
            }
            int removed=0;
            for(int sub=0;sub<copy.subMeshCount;sub++){
                var tri=copy.GetTriangles(sub);var keep=new List<int>();
                for(int j=0;j<tri.Length;j+=3){
                    bool flag=remove[tri[j]];
                    if(flag!=remove[tri[j+1]]||flag!=remove[tri[j+2]])throw new IOException("Partial leg "+key);
                    if(flag)removed++;else keep.AddRange(new[]{tri[j],tri[j+1],tri[j+2]});
                }
                copy.SetTriangles(keep,sub);
            }
            if(removed!=(key=="E01"?224:112))throw new IOException("No removed legs");
            filter.sharedMesh=Save(copy,"Frame30"+key);
            var m=new Mesh{vertices=legs.ToArray(),triangles=indices.ToArray()};
            m.RecalculateNormals();
            var go=new GameObject("S30 Feet "+key);
            go.AddComponent<MeshFilter>().sharedMesh=Save(m,"Feet30"+key);
            go.AddComponent<MeshRenderer>().sharedMaterial=supports.GetComponent<MeshRenderer>().sharedMaterial;
            if(key=="E01")go.SetActive(false);
            float gap=s-.18f-legs.Max(A),turn=d-.35f-legs.Max(B);
            if(gap<.012f||turn<.012f||Mathf.Abs(legs.Min(v=>v.y)-curb.Min(v=>v.y))>.004f)
                throw new IOException($"Bad clearance {key} {gap} {turn}");
            Debug.Log($"SEAT30 {key} removed={removed} gap={gap:F4} turn={turn:F4} z={z:F4}");
            var parent=new GameObject("S30 Coping "+key);
            void Cap(float a,float b,float w,float l){
                var part=GameObject.CreatePrimitive(PrimitiveType.Cube);
                UnityEngine.Object.DestroyImmediate(part.GetComponent<Collider>());
                part.transform.SetParent(parent.transform);
                part.transform.SetPositionAndRotation(S*a+D*b+Y*(z+.006f),Quaternion.LookRotation(D));
                part.transform.localScale=new Vector3(w-.004f,.012f,l-.004f);
                part.GetComponent<Renderer>().sharedMaterial=border.GetComponent<Renderer>().sharedMaterial;
                var slab=part.GetComponent<MeshFilter>();
                var tile=UnityEngine.Object.Instantiate(slab.sharedMesh);
                tile.uv=tile.uv.Select(uv=>new Vector2(uv.x*w+a,uv.y*l+b)).ToArray();
                slab.sharedMesh=Save(tile,"Cap"+key+parent.transform.childCount);
            }
            for(int j=0;j<4;j++)Cap(s-.09f,d-.35f-(j+.5f)*.19f,.18f,.19f);
            for(int j=0;j<3;j++)for(int k=0;k<2;k++)Cap(s-(j+.5f)*.68f/3,d-(k+.5f)*.175f,.68f/3,.175f);
        }
    }
}
}