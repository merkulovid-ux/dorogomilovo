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
        const string AllScene="Assets/Game/Scenes/Sprint29Benches.unity";
        public static void All()
        {
            EditorSceneManager.OpenScene("Assets/Game/Scenes/Sprint29Bench.unity");
            if(File.Exists(AllScene))throw new IOException(AllScene);
            var axis=new Vector3(-53.57f,0,-91.37f).normalized;
            var depth=new Vector3(91.37f,0,-53.57f).normalized;
            MeshFilter[] Borders()=>UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsSortMode.None)
                .Where(o=>o.name.EndsWith(" :: Q07 lawn border (photo estimate)")).ToArray();
            Vector3[] Points(MeshFilter o)=>o.sharedMesh.vertices.Select(v=>o.transform.TransformPoint(v)).ToArray();
            Vector3 Anchor(MeshFilter o,bool fixedShape)
            {
                var pts=Points(o);
                var s=pts.Select(v=>Vector3.Dot(v,axis)).ToArray();
                var d=pts.Select(v=>Vector3.Dot(v,depth)).ToArray();
                float back=d.Min();
                var stem=pts.Where(v=>Vector3.Dot(v,depth)<back+.01f).Select(v=>Vector3.Dot(v,axis)).ToArray();
                var center=(stem.Min()+stem.Max())*.5f;
                if(Mathf.Abs(stem.Max()-stem.Min()-.18f)>.002f || Mathf.Abs(d.Max()-back-1.11f)>.002f ||
                    Mathf.Abs((fixedShape?center-s.Min():s.Max()-center)-.59f)>.002f)
                    throw new InvalidDataException(o.name+" unexpected orientation");
                return axis*center+depth*back+Vector3.up*pts.Min(v=>v.y);
            }
            var all=Borders();
            if(all.Length!=6)throw new InvalidDataException("Expected 6 Q07");
            var reference=all.Single(o=>o.name.StartsWith("V41"));
            var anchors=all.ToDictionary(o=>o.name,o=>Anchor(o,o==reference));
            foreach(var o in all.Where(o=>o!=reference))
            {
                var old=o.sharedMesh;
                var delta=anchors[o.name]-anchors[reference.name];
                var vertices=Points(reference).Select(v=>o.transform.InverseTransformPoint(v+delta)).ToArray();
                if(o.transform.localToWorldMatrix.determinant*reference.transform.localToWorldMatrix.determinant<=0)
                    throw new InvalidDataException(o.name+" mirrored transform");
                var m=UnityEngine.Object.Instantiate(reference.sharedMesh);
                m.vertices=vertices;
                m.RecalculateBounds();
                m.RecalculateNormals();
                m.RecalculateTangents();
                var path="Assets/Game/Scenes/Bench29_"+o.name.Substring(0,3)+".asset";
                if(File.Exists(path))throw new IOException(path);
                AssetDatabase.CreateAsset(m,path);
                o.sharedMesh=m;
                foreach(var collider in o.GetComponents<MeshCollider>())
                    if(collider.sharedMesh==old)collider.sharedMesh=m;
            }
            if(!EditorSceneManager.SaveScene(reference.gameObject.scene,AllScene,true))throw new IOException(AllScene);
            EditorSceneManager.OpenScene(AllScene);
            var saved=Borders();
            if(saved.Length!=6)throw new InvalidDataException("Lost Q07");
            foreach(var o in saved){
                var err=Vector3.Distance(anchors[o.name],Anchor(o,true));
                if(err>.001f)throw new InvalidDataException(o.name+" stem moved");
                Debug.Log($"Q07_FIXED {o.name} stem_error={err}");
            }
            UnifiedDistrictV41Build.BuildEntry29();
        }

        [Serializable] class SupportData { public Vector3[] vertices; public int[] indices; }
        static MeshRenderer[] Register(SupportData data)
        {
            if(data.vertices.Length!=2400)throw new InvalidDataException("Expected 12 supports");
            var owners=new MeshRenderer[12];
            var targets=UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None)
                .Where(r=>r.name.Contains("Metal") && r.GetComponent<MeshFilter>() && r.GetComponent<MeshFilter>().sharedMesh).ToArray();
            for(int i=0;i<12;i++){
                var point=data.vertices[i*200];
                var match=targets.Where(r=>r.bounds.SqrDistance(point)<.05f)
                    .Select(r=>new {r,gap=r.GetComponent<MeshFilter>().sharedMesh.vertices.Select(v=>r.transform.TransformPoint(v)).Min(v=>Vector3.Distance(v,point))})
                    .OrderBy(x=>x.gap).First();
                Debug.Log($"ARM_DISTANCE {i} {point} {match.r.name} {match.gap}");
                if(match.gap>.055f || data.vertices.Length!=2400)throw new InvalidDataException("Alignment mismatch");
                owners[i]=match.r;
                if(i%2==1 && (owners[i]!=owners[i-1] ||
                    Mathf.Abs(Vector3.Distance(point,data.vertices[(i-1)*200])-1.3f)>.003f))
                    throw new InvalidDataException("Mismatched pair");
            }
            if(owners.Distinct().Count()!=6)throw new InvalidDataException("Duplicate bench");
            return owners;
        }

        public static void TestRegistration30()
        {
            EditorSceneManager.OpenScene(AllScene);
            var data=JsonUtility.FromJson<SupportData>(File.ReadAllText("Evidence/Sprint29/Arms/supports.json"));
            Register(data);
            Array.Copy(data.vertices,600,data.vertices,200,200);
            try { Register(data); }
            catch(InvalidDataException ex) when(ex.Message=="Mismatched pair"){
                Debug.Log("S30_PAIR_OK six verified, swapped pair rejected");
                return;
            }
            throw new InvalidDataException("Bad pair accepted");
        }

        public static void Supports()
        {
            const string dir="Evidence/Sprint29/Arms/";
            const string path="Assets/Game/Scenes/Sprint29Seats.unity";
            const string asset="Assets/Game/Scenes/Q07Seats.asset";
            EditorSceneManager.OpenScene(AllScene);
            var data=JsonUtility.FromJson<SupportData>(File.ReadAllText(dir+"supports.json"));
            var along=new Vector3(-53.57f,0,-91.37f).normalized;
            var outward=new Vector3(91.37f,0,-53.57f).normalized;
            var shift=.145f*outward;
            var owners=Register(data);
            var metal=owners[0];
            for(int i=0;i<12;i++){
                var point=data.vertices[i*200];
                if(i%2==1){
                    var center=(point+data.vertices[(i-1)*200])*.5f;
                    var wood=GameObject.Find(owners[i].name.Replace("Metal.003","Bark.002")).GetComponent<MeshRenderer>();
                    foreach(var part in new[]{wood,owners[i]}){
                        var filter=part.GetComponent<MeshFilter>();
                        var old=filter.sharedMesh;
                        var copy=UnityEngine.Object.Instantiate(old);
                        var vs=copy.vertices;
                        var selected=vs.Select(v=>{
                            var world=part.transform.TransformPoint(v);
                            float depth=Vector3.Dot(world-center,outward);
                            return Mathf.Abs(Vector3.Dot(world-center,along))<.86f && depth>-.61f && depth<.03f && world.y>.13f && world.y<1.12f;
                        }).ToArray();
                        var tri=copy.triangles;
                        int count=0;
                        for(int j=0;j<tri.Length;j+=3){
                            if(selected[tri[j]]!=selected[tri[j+1]] || selected[tri[j]]!=selected[tri[j+2]])
                                throw new InvalidDataException("Partial triangle "+part.name);
                            if(selected[tri[j]])count++;
                        }
                        Debug.Log($"ARM_MOVED {part.name} {count}/{tri.Length/3}");
                        if(count==0)throw new InvalidDataException(part.name);
                        for(int j=0;j<vs.Length;j++)if(selected[j])vs[j]+=part.transform.InverseTransformVector(shift);
                        copy.vertices=vs;
                        copy.RecalculateBounds();
                        var file="Assets/Game/Scenes/Seat"+i+(part==wood?"Wood":"Metal")+".asset";
                        if(File.Exists(file))throw new IOException(file);
                        AssetDatabase.CreateAsset(copy,file);
                        filter.sharedMesh=copy;
                        foreach(var col in part.GetComponents<MeshCollider>())if(col.sharedMesh==old)col.sharedMesh=copy;
                    }
                }
            }
            data.vertices=data.vertices.Select(v=>v+shift).ToArray();
            var mesh=new Mesh {vertices=data.vertices,triangles=data.indices};
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();
            var go=new GameObject("Q07 :: Bench supports");
            go.AddComponent<MeshFilter>().sharedMesh=mesh;
            go.AddComponent<MeshRenderer>().sharedMaterial=metal.sharedMaterial;
            var cam=new GameObject("Bench QA").AddComponent<Camera>();
            cam.fieldOfView=49;
            cam.nearClipPlane=.04f;
            for(int i=0;i<6;i++){
                var c=(data.vertices[i*400]+data.vertices[i*400+200])*.5f;
                cam.transform.position=c+outward*1.95f+along*.7f+Vector3.up*.45f;
                cam.transform.LookAt(c-Vector3.up*.12f);
                if(i==0) ReconstructionMaterialReview.Capture(cam,dir+"warm.png",900,720);
                ReconstructionMaterialReview.Capture(cam,dir+"moved"+i+".png",900,720);
            }
            UnityEngine.Object.DestroyImmediate(cam.gameObject);
            if(File.Exists(path)||File.Exists(asset))throw new IOException(path);
            AssetDatabase.CreateAsset(mesh,asset);
            if(!EditorSceneManager.SaveScene(go.scene,path,true))throw new IOException(path);
        }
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
