// Copy only into an isolated Unity project's Assets/Editor after source review.
using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.Rendering;
using BlenderSyncVNext.SessionCore;

public static class Export060TriSyncSmoke
{
    [Serializable] public class MeshState { public string name,meshPath,meshGuid,materialPath,materialGuid,shader; public float[] center,size,localPosition; public int vertices,triangles,uv,normals,tangents; public float roughness; }
    [Serializable] public class BasisState { public float[] origin,x,y,z; public float determinant; public bool metreLengths,orthogonal,valid; }
    [Serializable] public class Result { public string status,error,unityVersion,sessionStatus; public MeshState[] before,after; public BasisState axisBasis; public float sourceXDelta,perpendicularDelta; public bool stableMeshGuids,stableMaterialGuids,sharedFrameMesh,geometryUpdated,transformUpdated,materialUpdated; public string autoSync="not_exercised_manual_update_only",undo="not_tested; isolated workspace supplies rollback"; }
    static string output;static SessionClient session;static double start,readyAt;static int phase;static MeshState[] initial;
    static Result result;
    // Compile/import warmup only. No SessionClient/Connect/listener is created.
    public static void Preflight()
    {
        if(File.Exists("Assets/Game/Scenes/ReconstructionReview.unity"))throw new Exception("Use an isolated project, not Game");
        var root=Environment.GetEnvironmentVariable("EXPORT060_TRISYNC_OUT")??Path.Combine(Directory.GetCurrentDirectory(),"Preflight");
        Directory.CreateDirectory(root);
        var shader=Shader.Find("TriSync/Principled Lit URP");
        bool shaderError=shader&&ShaderUtil.ShaderHasError(shader);
        var pipeline=GraphicsSettings.defaultRenderPipeline;
        var ok=shader&&!shaderError&&pipeline;
        File.WriteAllText(Path.Combine(root,"unity-preflight.json"),"{\"status\":\""+(ok?"compile_import_ready":"failed")+"\",\"unityVersion\":\""+Application.unityVersion+"\",\"shaderExists\":"+(shader?"true":"false")+",\"shaderError\":"+(shaderError?"true":"false")+",\"pipelineAssigned\":"+(pipeline?"true":"false")+",\"sessionStarted\":false}");
        if(!ok)throw new Exception("TriSync preflight: shader/pipeline missing or shader error");
        Debug.Log("TRISYNC_PREFLIGHT_READY_NO_SESSION");
    }
    public static void Run()
    {
        output=Environment.GetEnvironmentVariable("EXPORT060_TRISYNC_OUT");
        if(string.IsNullOrWhiteSpace(output))throw new Exception("EXPORT060_TRISYNC_OUT is required");
        output=Path.GetFullPath(output);Directory.CreateDirectory(output);
        // Never run inside the main district project.
        if(File.Exists("Assets/Game/Scenes/ReconstructionReview.unity"))throw new Exception("Use an isolated project, not Game");
        if(File.Exists(Path.Combine(output,"unity-result.json")))throw new Exception("Use a fresh output folder");
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        start=EditorApplication.timeSinceStartup;result=new Result{status="running",unityVersion=Application.unityVersion};
        session=new SessionClient();session.OnError+=e=>Debug.LogWarning("TRISYNC_SESSION: "+e);
        var port=Environment.GetEnvironmentVariable("EXPORT060_TRISYNC_PORT")??"19765";
        if(!int.TryParse(port,out int numeric)||numeric<1024||numeric>65535)throw new Exception("Invalid test port");
        session.Connect("ws://127.0.0.1:"+numeric+"/ws/");
        EditorApplication.update+=Tick;
        EditorApplication.quitting+=Disconnect;
    }
    static MeshFilter[] Meshes()=>UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsSortMode.None).Where(x=>x.sharedMesh).OrderBy(x=>x.name).ToArray();
    static float[] V(Vector3 p)=>new[]{p.x,p.y,p.z};
    static Vector3 P(float[] v)=>new Vector3(v[0],v[1],v[2]);
    static BasisState MeasureBasis(MeshState[] data)
    {
        var root=GameObject.Find("AuditRoot");
        // The sender independently asserts the fixture root is identity.
        // Selected-resource transfer did not include that empty; record this separately.
        var origin=root ? root.transform.position : Vector3.zero;
        // Probe coordinates in the immutable source fixture: X=(3,0,.06),Y=(0,4,.06),Z=(0,0,5).
        var z=(P(Named(data,"AxisZ").center)-origin)/5f;
        var x=(P(Named(data,"AxisX").center)-origin-z*.06f)/3f;
        var y=(P(Named(data,"AxisY").center)-origin-z*.06f)/4f;
        bool metre=Mathf.Abs(x.magnitude-1)<.002f&&Mathf.Abs(y.magnitude-1)<.002f&&Mathf.Abs(z.magnitude-1)<.002f;
        bool ortho=Mathf.Abs(Vector3.Dot(x,y))<.002f&&Mathf.Abs(Vector3.Dot(x,z))<.002f&&Mathf.Abs(Vector3.Dot(y,z))<.002f;
        float det=Vector3.Dot(Vector3.Cross(x,y),z);
        return new BasisState{origin=V(origin),x=V(x),y=V(y),z=V(z),determinant=det,metreLengths=metre,orthogonal=ortho,valid=metre&&ortho&&Mathf.Abs(Mathf.Abs(det)-1)<.003f};
    }
    static MeshState[] Snapshot()=>Meshes().Select(f=>{
        var m=f.sharedMesh;var r=f.GetComponent<MeshRenderer>();var mat=r?r.sharedMaterial:null;
        var mp=AssetDatabase.GetAssetPath(m);var ap=mat?AssetDatabase.GetAssetPath(mat):"";
        return new MeshState{name=f.name,meshPath=mp,meshGuid=AssetDatabase.AssetPathToGUID(mp),materialPath=ap,materialGuid=AssetDatabase.AssetPathToGUID(ap),shader=mat&&mat.shader?mat.shader.name:"",center=V(r?r.bounds.center:f.transform.position),size=V(r?r.bounds.size:m.bounds.size),localPosition=V(f.transform.localPosition),vertices=m.vertexCount,triangles=m.triangles.Length/3,uv=m.uv.Length,normals=m.normals.Length,tangents=m.tangents.Length,roughness=mat&&mat.HasProperty("_BSG_Roughness")?mat.GetFloat("_BSG_Roughness"):-1};
    }).ToArray();
    static MeshState Named(MeshState[] a,string name)=>a.Single(x=>x.name==name);
    static void Tick()
    {
        try
        {
            if(EditorApplication.timeSinceStartup-start>180)throw new Exception("TriSync isolated smoke timeout; phase="+phase+" session="+session.Status);
            if(phase==0)
            {
                if(Meshes().Length!=11)return;
                if(readyAt==0){readyAt=EditorApplication.timeSinceStartup;return;}
                if(EditorApplication.timeSinceStartup-readyAt<2)return;
                initial=Snapshot();result.before=initial;
                result.axisBasis=MeasureBasis(initial);
                if(!result.axisBasis.valid)throw new Exception("Axis/metre probe basis failed");
                if(initial.Any(x=>x.shader==""||x.shader.Contains("InternalErrorShader")))throw new Exception("Missing/error material");
                File.WriteAllText(Path.Combine(output,"unity-before.json"),JsonUtility.ToJson(result,true));
                File.WriteAllText(Path.Combine(output,"request-update.json"),"{\"phase\":\"update\"}");phase=1;
            }
            if(phase==1&&File.Exists(Path.Combine(output,"blender-update-sent.json")))
            {
                var a=Snapshot();if(a.Length!=11)return;
                var brick=Named(a,"Brick_Right");var frame=Named(a,"Frame_B");var metal=Named(a,"Metal");
                var oldFrame=Named(initial,"Frame_B");
                result.geometryUpdated=Mathf.Abs(brick.size.Min()-.30f)<.005f;
                var delta=P(frame.center)-P(oldFrame.center);
                var sourceX=P(result.axisBasis.x).normalized;
                result.sourceXDelta=Vector3.Dot(delta,sourceX);
                result.perpendicularDelta=(delta-sourceX*result.sourceXDelta).magnitude;
                result.transformUpdated=Mathf.Abs(result.sourceXDelta-.1f)<.005f&&result.perpendicularDelta<.005f;
                result.materialUpdated=Mathf.Abs(metal.roughness-.6f)<.005f;
                if(!result.geometryUpdated||!result.transformUpdated||!result.materialUpdated)return;
                result.after=a;
                result.stableMeshGuids=a.All(x=>x.meshGuid!=""&&Named(initial,x.name).meshGuid==x.meshGuid);
                result.stableMaterialGuids=a.All(x=>x.materialGuid!=""&&Named(initial,x.name).materialGuid==x.materialGuid);
                result.sharedFrameMesh=Named(a,"Frame_A").meshGuid==Named(a,"Frame_B").meshGuid;
                AssetDatabase.SaveAssets();EditorSceneManager.SaveScene(SceneManager.GetActiveScene(),"Assets/TriSyncSmokeResult.unity");
                TriSyncFixtureReview.Capture(output);
                result.status=result.stableMeshGuids&&result.stableMaterialGuids&&result.sharedFrameMesh?"technical_smoke_pass":"technical_smoke_partial";
                Finish(result.status=="technical_smoke_pass"?0:2);
            }
        }
        catch(Exception e){result.status="failed";result.error=e.ToString();Finish(1);}
    }
    static void Disconnect(){session?.Disconnect();}
    static void Finish(int exit)
    {
        EditorApplication.update-=Tick;result.sessionStatus=session?.Status;Disconnect();
        File.WriteAllText(Path.Combine(output,"unity-result.json"),JsonUtility.ToJson(result,true));
        Debug.Log("TRISYNC_SMOKE_RESULT "+result.status);
        EditorApplication.Exit(exit);
    }
}
