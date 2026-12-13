using UnityEngine;
using UnityEditor.SceneManagement;
using System.Linq;
namespace Dorogomilovo.Editor {
public static class Zone30 {
    static readonly Vector3 O=new Vector3(31.85f,0,40.27f);
    static readonly Vector3 S=new Vector3(-53.57f,0,-91.37f).normalized;
    static readonly Vector3 D=new Vector3(91.37f,0,-53.57f).normalized;
    public static void Scan(){
        EditorSceneManager.OpenScene("Assets/Game/Scenes/Sprint30Yard.unity");
        foreach(var f in Object.FindObjectsByType<MeshFilter>(FindObjectsSortMode.None)){
            if(!f.sharedMesh||!f.TryGetComponent<Renderer>(out var r)||!r.enabled)continue;
            var pts=f.sharedMesh.vertices.Select(v=>f.transform.TransformPoint(v)-O).Select(v=>new Vector3(Vector3.Dot(v,S),Vector3.Dot(v,D),v.y)).ToArray();
            if(pts.Length==0)continue;
            float a=pts.Min(p=>p.x),b=pts.Max(p=>p.x),c=pts.Min(p=>p.y),d=pts.Max(p=>p.y);
            if((a<135 && b>110 && c<42 && d>5)||(a<95 && b>15 && c< -19 && d> -55))
                Debug.Log($"Z30 {a:F1} {b:F1} / {c:F1} {d:F1} / {pts.Min(p=>p.z):F2} {pts.Max(p=>p.z):F2} {f.name}");
        }
    }
}
}