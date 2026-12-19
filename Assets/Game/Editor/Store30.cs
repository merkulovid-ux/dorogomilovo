using UnityEngine;
using UnityEditor;
using System.Collections.Generic;
namespace Dorogomilovo.Editor {
public static class Store30 {
    public static void Install(Material iron){
        var s=new Vector3(-53.57f,0,-91.37f).normalized;
        var d=new Vector3(91.37f,0,-53.57f).normalized;
        Vector3 P(float x,float y,float h)=>new Vector3(31.85f,0,40.27f)+s*x+d*y+Vector3.up*h;
        var pieces=new List<CombineInstance>();
        var cube=GameObject.CreatePrimitive(PrimitiveType.Cube);
        var source=cube.GetComponent<MeshFilter>().sharedMesh;
        Object.DestroyImmediate(cube);
        void Box(float x,float depth,float h,float w,float t,float height){
            pieces.Add(new CombineInstance{mesh=source,transform=Matrix4x4.TRS(P(x,depth,h),Quaternion.LookRotation(d),new Vector3(w,height,t))});
        }
        foreach(float x in new[]{52f,83f}){
            foreach(float sign in new[]{-1f,1f})Box(x+sign*1.164f,-14.87f,1.51f,.072f,.095f,2.44f);
            Box(x,-14.87f,2.715f,2.4f,.095f,.07f);
        }
        for(int i=11;i<=84;i++)Box(115.95f-i*1.5f,-15.41f,3.274f,.011f,1.24f,.013f);
        // F0009. Tangent-continuous offset beside the jamb. Dimensions estimated.
        var verts=new List<Vector3>();var tris=new List<int>();
        void Ring(float x,float h,float slope){
            int k=verts.Count;
            var side=(s-Vector3.up*slope).normalized;
            for(int j=0;j<16;j++){
                float a=j*Mathf.PI/8;
                verts.Add(P(x,-15.004f-Mathf.Clamp01((h-2.86f)/.36f)*.104f,h)+.048f*(Mathf.Cos(a)*side+Mathf.Sin(a)*d));
                if(k==0)continue;
                int u=k+j,v=k+(j+1)%16;
                tris.AddRange(new[]{u-16,u,v,v,v-16,u-16});
            }
        }
        Ring(85.26f,.22f,0);
        for(int i=0;i<=24;i++){
            float t=i/24f;
            Ring(85.26f-.205f*t*t*(3-2*t),2.86f+.36f*t,-.205f*6*t*(1-t)/.36f);
        }
        Ring(85.055f,3.29f,0);
        var bend=new Mesh{vertices=verts.ToArray(),triangles=tris.ToArray()};
        bend.RecalculateNormals();
        pieces.Add(new CombineInstance{mesh=bend,transform=Matrix4x4.identity});
        var mesh=new Mesh();mesh.CombineMeshes(pieces.ToArray());
        Object.DestroyImmediate(bend);
        const string path="Assets/Game/Art/Entry30/Store30.asset";
        var asset=AssetDatabase.LoadAssetAtPath<Mesh>(path);
        if(!asset){AssetDatabase.CreateAsset(mesh,path);asset=mesh;}
        else{EditorUtility.CopySerialized(mesh,asset);EditorUtility.SetDirty(asset);}
        var root=new GameObject("S30 river portal profiles and pipe");
        root.AddComponent<MeshFilter>().sharedMesh=asset;
        root.AddComponent<MeshRenderer>().sharedMaterial=iron;
    }
}
}
