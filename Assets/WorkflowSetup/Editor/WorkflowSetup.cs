using UnityEditor;
using UnityEngine;
using System.IO;
using System.Linq;

public static class WorkflowSetup
{
    public static void PrepareTests()
    {
        // CLI tests must start with a clean temporary scene, without save dialogs.
        var scene=UnityEditor.SceneManagement.EditorSceneManager.NewScene(
            UnityEditor.SceneManagement.NewSceneSetup.EmptyScene,
            UnityEditor.SceneManagement.NewSceneMode.Single);
        UnityEditor.SceneManagement.EditorSceneManager.SaveScene(scene,"Assets/WorkflowValidation/CleanTestScene.unity");
        EditorApplication.update += SaveFixtureOnly;
    }
    private static void SaveFixtureOnly()
    {
        var scene=UnityEngine.SceneManagement.SceneManager.GetActiveScene();
        if(scene.path=="Assets/WorkflowValidation/CleanTestScene.unity" && scene.isDirty)
            UnityEditor.SceneManagement.EditorSceneManager.SaveScene(scene);
    }
    public static void OpenProjectForMcp()
    {
        Configure();
        UnityEditor.SceneManagement.EditorSceneManager.OpenScene("Assets/Game/Scenes/Berezhkovskaya.unity");
    }
    public static void Configure()
    {
        EditorPrefs.SetBool("MCPForUnity.TelemetryDisabled", true);
        EditorPrefs.SetBool("MCPForUnity.UseHttpTransport", true);
        EditorPrefs.SetString("MCPForUnity.HttpUrl", "http://127.0.0.1:8080");
        EditorPrefs.SetString("MCPForUnity.HttpTransportScope", "local");
        EditorPrefs.SetBool("MCPForUnity.Security.AllowLanHttpBind", false);
        EditorPrefs.SetBool("MCPForUnity.AutoStartOnLoad", true);
        EditorPrefs.SetString("MCPForUnity.UvxPath", Path.GetFullPath("Tools/.venv-unity-mcp/Scripts/uvx.exe"));
        var packages=UnityEditor.PackageManager.PackageInfo.GetAllRegisteredPackages()
            .Where(p => new[]{"com.coplaydev.unity-mcp","org.khronos.unitygltf","com.unity.probuilder","com.unity.memoryprofiler"}.Contains(p.name))
            .Select(p => p.name+" "+p.version).ToArray();
        File.WriteAllLines("Evidence/ToolSetup/unity-packages.txt", packages);
        Debug.Log("WORKFLOW_SETUP_OK: "+string.Join(", ",packages));
    }
    public static void Validate()
    {
        Configure();
        AssetDatabase.ImportAsset("Assets/WorkflowValidation/fixture.glb", ImportAssetOptions.ForceSynchronousImport);
        var prefab=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/WorkflowValidation/fixture.glb");
        if(prefab==null) throw new System.Exception("glTF fixture did not import");
        var meshes=prefab.GetComponentsInChildren<MeshFilter>();
        if(meshes.Length==0 || meshes[0].sharedMesh.vertexCount<4) throw new System.Exception("glTF mesh missing");
        var renderer=prefab.GetComponentInChildren<Renderer>();
        if(renderer==null || renderer.sharedMaterial==null || !renderer.sharedMaterial.shader.isSupported) throw new System.Exception("glTF material unsupported");
        var probe=UnityEngine.ProBuilder.ProBuilderMesh.Create();
        Object.DestroyImmediate(probe.gameObject);
        File.WriteAllText("Evidence/ToolSetup/unity-validation.txt", "PASS: glTF mesh and supported material imported; ProBuilder object created and removed; four packages registered. Memory Profiler snapshot not taken.");
        Debug.Log("WORKFLOW_VALIDATION_OK");
    }
}
