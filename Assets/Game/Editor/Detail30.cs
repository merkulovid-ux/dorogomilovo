using UnityEngine;
using UnityEditor.SceneManagement;
using System.Linq;
namespace Dorogomilovo.Editor {
public static class Detail30 {
    static readonly Vector3 Out=new Vector3(91.37f,0,-53.57f).normalized;
    static readonly Vector3 Left=new Vector3(-53.57f,0,-91.37f).normalized;
    public static void Scan(){
        EditorSceneManager.OpenScene("Assets/Game/Scenes/Sprint29Seats.unity");
        foreach(var code in new[]{"E01","V41","E06","E04","E03","E02"}){
            var o=GameObject.Find(code+" :: Entry5 lamp frosted face.001").GetComponent<Renderer>().bounds.center;
            var depths=new System.Collections.Generic.List<string>();
            foreach(var m in Object.FindObjectsByType<MeshFilter>(FindObjectsSortMode.None)){
                if(!m.sharedMesh||!m.TryGetComponent<Renderer>(out var r)||!r.enabled||r.bounds.SqrDistance(o)>30)continue;
                var mm=m.sharedMesh;
                var vs=mm.vertices.Select(v=>m.transform.TransformPoint(v)-o).Select(v=>new Vector3(Vector3.Dot(v,Left),v.y+o.y,Vector3.Dot(v,Out))).ToArray();
                var tri=mm.triangles;
                for(int i=0;i<tri.Length;i+=3){
                    var a=vs[tri[i]];var b=vs[tri[i+1]];var c=vs[tri[i+2]];
                    var n=Vector3.Cross(b-a,c-a);
                    if(Mathf.Abs(n.z)<.001f || Mathf.Abs(a.z)>3)continue;
                    foreach(float x in new[]{.94f,1.36f,-2.7f}){
                        var t=new Vector3(x,x<0?3.9f:1.55f,0)-a;
                        var u=Vector3.Cross(t,c-a).z/n.z;
                        var v=Vector3.Cross(b-a,t).z/n.z;
                        if(u<0||v<0||u+v>1)continue;
                        var z=a.z+u*(b.z-a.z)+v*(c.z-a.z);
                        depths.Add($"{x:F2} {z:F3} {m.name}");
                    }
                }
            }
            Debug.Log("WALL30 "+code+" "+string.Join(" | ",depths.Distinct()));
        }
    }
    public static void Bake(){
        const string folder="Assets/Game/Art/Entry30/";
        const string target="Assets/Game/Scenes/Sprint30Yard.unity";
        var scene=EditorSceneManager.OpenScene("Assets/Game/Scenes/Sprint29Seats.unity");
        var root=new GameObject("S30 Entry fittings");
        Material Mat(string key,Color tint,bool mapped=false){
            var path=folder+key+".mat";
            var mat=UnityEditor.AssetDatabase.LoadAssetAtPath<Material>(path);
            if(!mat){
                mat=new Material(Shader.Find("Universal Render Pipeline/Lit"));
                UnityEditor.AssetDatabase.CreateAsset(mat,path);
            }
            mat.color=tint;
            mat.SetFloat("_Smoothness",.21f);
            if(mapped){
                var tex=UnityEditor.AssetDatabase.LoadAssetAtPath<Texture2D>(folder+key+".png");
                if(!tex)throw new System.IO.IOException(key);
                mat.SetTexture("_BaseMap",tex);
            }
            UnityEditor.EditorUtility.SetDirty(mat);
            return mat;
        }
        var edge=Mat("Frame",new Color(.48f,.47f,.44f));
        var notice=Mat("Notice",Color.white,true);
        var panel=Mat("Panel",Color.white,true);
        var street=Mat("Street",Color.white,true);
        var codes=new[]{"E06","E02","E04","E03","V41","E01"};
        for(int i=0;i<6;i++){
            string code=codes[i];
            var center=GameObject.Find(code+" :: Entry5 lamp frosted face.001").GetComponent<Renderer>().bounds.center;
            center.y=0;
            center-=Out*(code=="V41"?.195f:.305f);
            void Plate(string key,float x,float y,float w,float h,float z,float depth,Material material){
                var part=GameObject.CreatePrimitive(PrimitiveType.Cube);
                Object.DestroyImmediate(part.GetComponent<Collider>());
                part.name="E"+(i+1)+" "+key;
                part.transform.SetParent(root.transform);
                part.transform.SetPositionAndRotation(center+Left*x+Vector3.up*y+Out*(z+depth/2),Quaternion.LookRotation(-Out)*Quaternion.Euler(0,0,180));
                part.transform.localScale=new Vector3(w,h,depth);
                part.GetComponent<Renderer>().sharedMaterial=material;
            }
            Plate("Notice frame",i==0?1.52f:1.43f,1.52f,.82f,1.04f,-.003f,.055f,edge);
            Plate("Notice",i==0?1.52f:1.43f,1.52f,.764f,.984f,.051f,.006f,notice);
            Plate("Panel",.827f,i==0?1.23f:1.52f,.14f,.29f,-.003f,.055f,panel);
            if(i==5)Plate("Street",-4.05f,3.8f,1.61f,.314f,-.003f,.036f,street);
        }
        if(root.transform.childCount!=19 || root.GetComponentsInChildren<Collider>().Length!=0)
            throw new System.IO.InvalidDataException("Entry fittings");
        Park30.Install(Mat("ParkIron",new Color(.115f,.12f,.119f)),Mat("street_lamp_01_glass_park",new Color(.87f,.85f,.78f)));
        Area30.Install(Mat("AreaIron",new Color(.14f,.155f,.16f)),Mat("AreaMetal",new Color(.54f,.56f,.54f)),Mat("street_lamp_01_glass_zone",new Color(.96f,.94f,.87f)),Mat("UtilityPaint",new Color(.46f,.54f,.49f)));
        Seat30.Install();
        ParkBench30.Install();
        Gallery30.Install();
        Store30.Install(Mat("PortalIron",new Color(.115f,.12f,.125f)));
        UnityEditor.AssetDatabase.SaveAssets();
        if(!EditorSceneManager.SaveScene(scene,target))throw new System.IO.IOException(target);
        UnifiedDistrictV41Build.BuildEntry29();
    }
}
}