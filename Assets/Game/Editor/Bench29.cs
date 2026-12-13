using System.IO;
using System;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
namespace Dorogomilovo.Editor
{
    public static class Bench29
    {
        public static void Check()=>Capture(false);
        public static void Fix()=>Capture(true);
        static void Capture(bool fix)
        {
            var dir=fix?"Evidence/Sprint29/BenchFixed/":"Evidence/Sprint29/Bench/";
            Directory.CreateDirectory(dir);
            EditorSceneManager.OpenScene("Assets/Game/Scenes/Sprint29Garage.unity");
            var r=GameObject.Find("V41 :: Q07 lawn border (photo estimate)").GetComponent<MeshRenderer>();
            var mesh=r.GetComponent<MeshFilter>().sharedMesh;
            var m=r.sharedMaterial;
            var v=mesh.vertices;
            var uv=mesh.uv;
            var c=r.bounds.center;
            var along=new Vector3(-53.57f,0,-91.37f).normalized;
            var outward=new Vector3(91.37f,0,-53.57f).normalized;
            if(fix)
            {
                const string scenePath="Assets/Game/Scenes/Sprint29Bench.unity";
                const string assetPath="Assets/Game/Scenes/Bench29.asset";
                if(File.Exists(scenePath)||File.Exists(assetPath))throw new IOException(scenePath);
                var old=mesh;
                mesh=UnityEngine.Object.Instantiate(old);
                float S(Vector3 local)=>Vector3.Dot(r.transform.TransformPoint(local)-c,along);
                var axis=v.Min(S)+.09f;
                if(v.Length!=uv.Length || Mathf.Abs(v.Max(S)-v.Min(S)-.68f)>.001f)
                    throw new InvalidDataException("Unexpected Q07 shape");
                for(int i=0;i<v.Length;i++){
                    var world=r.transform.TransformPoint(v[i]);
                    world+=2*(axis-S(v[i]))*along;
                    v[i]=r.transform.InverseTransformPoint(world);
                    if(uv[i].y<.2f)uv[i].x=3.58f-uv[i].x;
                    else uv[i]=new Vector2(Vector3.Dot(world,along),Vector3.Dot(world,outward));
                }
                mesh.vertices=v;
                mesh.uv=uv;
                for(int j=0;j<mesh.subMeshCount;j++){
                    var t=mesh.GetTriangles(j);
                    Array.Reverse(t);
                    mesh.SetTriangles(t,j);
                }
                mesh.RecalculateNormals();
                mesh.RecalculateTangents();
                mesh.RecalculateBounds();
                AssetDatabase.CreateAsset(mesh,assetPath);
                r.GetComponent<MeshFilter>().sharedMesh=mesh;
                foreach(var collider in r.GetComponents<MeshCollider>())
                    if(collider.sharedMesh==old)collider.sharedMesh=mesh;
                if(!EditorSceneManager.SaveScene(r.gameObject.scene,scenePath,true))throw new IOException(scenePath);
                EditorSceneManager.OpenScene(scenePath);
                r=GameObject.Find("V41 :: Q07 lawn border (photo estimate)").GetComponent<MeshRenderer>();
                mesh=r.GetComponent<MeshFilter>().sharedMesh;
                if(AssetDatabase.GetAssetPath(mesh)!=assetPath)throw new IOException(assetPath);
                v=mesh.vertices;
                uv=mesh.uv;
                m=r.sharedMaterial;
            }
            using(var f=new StreamWriter(dir+"mesh.txt")){
                f.WriteLine($"{r.name} {r.bounds} {m.name} {m.mainTexture} {m.mainTextureScale} {mesh.subMeshCount}");
                foreach(var i in mesh.triangles){
                    var p=r.transform.TransformPoint(v[i])-c;
                    f.WriteLine(FormattableString.Invariant($"{Vector3.Dot(p,along):F4} {Vector3.Dot(p,outward):F4} {p.y:F4} {uv[i].x:F4} {uv[i].y:F4}"));
                }
            }
            var cam=new GameObject("Q07").AddComponent<Camera>();
            cam.fieldOfView=48;
            cam.nearClipPlane=.04f;
            void Shot(string id,float s,float d,float h){
                cam.transform.position=c+along*s+outward*d+Vector3.up*h;
                cam.transform.LookAt(c+Vector3.up*.12f,Vector3.up);
                ReconstructionMaterialReview.Capture(cam,dir+id+".png",960,720);
            }
            Shot("warm",0,3,1);
            Shot("front",0,3,1);
            Shot("left",2,1.8f,.9f);
            Shot("right",-2,1.8f,.9f);
            Shot("plan",0,.01f,4);
        }
    }
}
