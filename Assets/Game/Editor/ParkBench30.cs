using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
namespace Dorogomilovo.Editor {
public static class ParkBench30 {
    public static void Install(){
        var o=new Vector3(31.85f,0,40.27f);
        var s=new Vector3(-53.57f,0,-91.37f).normalized;
        var d=new Vector3(91.37f,0,-53.57f).normalized;
        var f=Object.FindObjectsByType<MeshFilter>(FindObjectsSortMode.None).Single(x=>x.name.StartsWith("S27 YARD033 :: DogPark Sand"));
        var m=Object.Instantiate(f.sharedMesh);
        var vs=m.vertices;
        var pick=new bool[vs.Length];
        float theta=18*Mathf.Deg2Rad;
        var axis=s*Mathf.Cos(theta)+d*Mathf.Sin(theta);
        var depth=d*Mathf.Cos(theta)-s*Mathf.Sin(theta);
        var center=o-s*6.66f+d*28.67f;
        int n=0,bin=0;
        for(int i=0;i<vs.Length;i++){
            var p=f.transform.TransformPoint(vs[i])-o;
            float x=Vector3.Dot(p,s)+6.45f,y=Vector3.Dot(p,d)-31.50f;
            if(x< -1.47f||x>.9f||Mathf.Abs(y)>.29f||p.y<.005f||p.y>.91f)continue;
            pick[i]=true;
            if(x< -1)bin++;
            n++;
            vs[i]=f.transform.InverseTransformPoint(center+axis*x+depth*y+Vector3.up*p.y);
        }
        var t=m.triangles;
        int moved=0;
        for(int i=0;i<t.Length;i+=3){
            if(pick[t[i]]!=pick[t[i+1]]||pick[t[i]]!=pick[t[i+2]])throw new IOException("Partial triangle in park");
            if(pick[t[i]])moved++;
        }
        Debug.Log($"PARK_BENCH30 {n} verts bin={bin} faces={moved} center={center}");
        if(bin<12||moved<100||moved>240)throw new IOException("Check component count");
        var rot=Quaternion.FromToRotation(s,axis);
        var ns=m.normals;var ts=m.tangents;
        Vector3 Rotate(Vector3 a)=>f.transform.InverseTransformDirection(rot*f.transform.TransformDirection(a));
        for(int i=0;i<vs.Length;i++)if(pick[i]){
            ns[i]=Rotate(ns[i]);
            if(i<ts.Length){var r=Rotate(ts[i]);ts[i]=new Vector4(r.x,r.y,r.z,ts[i].w);}
        }
        m.vertices=vs;m.normals=ns;m.tangents=ts;m.RecalculateBounds();
        const string path="Assets/Game/Art/Entry30/ParkBench30.asset";
        var old=AssetDatabase.LoadAssetAtPath<Mesh>(path);
        if(old){EditorUtility.CopySerialized(m,old);EditorUtility.SetDirty(old);}
        else AssetDatabase.CreateAsset(m,path);
        foreach(var c in f.GetComponents<MeshCollider>())if(c.sharedMesh==f.sharedMesh)c.sharedMesh=old?old:m;
        f.sharedMesh=old?old:m;
    }
}
}