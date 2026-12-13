using UnityEngine;
using UnityEditor;
using System.Collections.Generic;
namespace Dorogomilovo.Editor {
public static class Park30 {
    public static void Install(Material iron,Material glass){
        var v=new List<Vector3>();
        var t=new[]{new List<int>(),new List<int>()};
        void Profile(int slot,int n,params (float y,float radius)[] rings){
            var tris=t[slot];
            int start=v.Count;
            foreach(var ring in rings)
                for(int j=0;j<n;j++){
                    float a=2*Mathf.PI*(j+.5f)/n;
                    v.Add(new Vector3(Mathf.Cos(a)*ring.radius,ring.y,Mathf.Sin(a)*ring.radius));
                }
            for(int k=0;k<rings.Length-1;k++)
                for(int j=0;j<n;j++){
                    int a=start+k*n+j,b=start+k*n+(j+1)%n;
                    tris.AddRange(new[]{a,a+n,b,b,a+n,b+n});
                }
            int top=start+(rings.Length-1)*n;
            for(int j=1;j<n-1;j++){
                tris.AddRange(new[]{start,start+j,start+j+1,top,top+j+1,top+j});
            }
        }
        Profile(0,12,(0,.148f),(.13f,.148f),(.18f,.109f),(.45f,.085f),(.49f,.096f),
            (.55f,.056f),(2.47f,.042f),(2.5f,.069f),(2.56f,.063f),(2.65f,.14f));
        Profile(0,6,(2.64f,.159f),(2.71f,.159f));
        Profile(1,6,(2.71f,.134f),(3.04f,.201f));
        for(int i=0;i<6;i++){
            int first=v.Count;
            Profile(0,6,(2.703f,.012f),(3.052f,.014f));
            float a=2*Mathf.PI*(i+.5f)/6;
            for(int j=first;j<v.Count;j++)
                v[j]+=new Vector3(Mathf.Cos(a),0,Mathf.Sin(a))*(j-first<6?.135f:.205f);
        }
        Profile(0,6,(3.04f,.238f),(3.079f,.238f),(3.21f,.048f));
        Profile(0,8,(3.207f,.047f),(3.26f,.032f),(3.33f,.008f));
        const string path="Assets/Game/Art/Entry30/Park30.asset";
        var mesh=AssetDatabase.LoadAssetAtPath<Mesh>(path);
        if(!mesh){mesh=new Mesh();AssetDatabase.CreateAsset(mesh,path);}
        mesh.Clear();
        mesh.SetVertices(v);
        mesh.subMeshCount=2;
        for(int i=0;i<2;i++)mesh.SetTriangles(t[i],i);
        mesh.RecalculateNormals();
        mesh.RecalculateBounds();
        EditorUtility.SetDirty(mesh);
        var post=new GameObject("S30 Park lamp");
        var along=new Vector3(-53.57f,0,-91.37f).normalized;
        var depth=new Vector3(91.37f,0,-53.57f).normalized;
        post.transform.position=new Vector3(31.85f,.046f,40.27f)-along*6.92f+depth*32.94f;
        post.AddComponent<MeshFilter>().sharedMesh=mesh;
        post.AddComponent<MeshRenderer>().sharedMaterials=new[]{iron,glass};
        var night=Object.FindFirstObjectByType<SeasonNightGlowController>();
        var bulb=new GameObject("EveningLight Park30").AddComponent<Light>();
        bulb.transform.SetParent(night.eveningLightsRoot.transform);
        bulb.transform.position=post.transform.position+Vector3.up*2.88f;
        bulb.type=LightType.Point;
        bulb.color=new Color(1,.86f,.69f);
        bulb.intensity=2.2f;
        bulb.range=4.8f;
        bulb.shadows=LightShadows.None;
        Debug.Log($"PARK30 {post.transform.position} tris={mesh.triangles.Length/3}");
    }
}
}
