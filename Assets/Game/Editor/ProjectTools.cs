using System;
using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Dorogomilovo.Editor
{
    public static class ProjectTools
    {
        const string ScenePath = "Assets/Game/Scenes/Berezhkovskaya.unity";

        [InitializeOnLoadMethod]
        static void FirstImport()
        {
            if (Application.isBatchMode || File.Exists(ScenePath)) return;
            EditorApplication.delayCall += () => { if (!File.Exists(ScenePath)) CreateProjectScene(); };
        }

        [MenuItem("Dorogomilovo/1. Rebuild district scene")]
        public static void CreateProjectScene()
        {
            if (!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            Directory.CreateDirectory("Assets/Game/Generated/Materials");
            Directory.CreateDirectory("Assets/Game/Scenes");
            Directory.CreateDirectory("Assets/Game/Settings");
            AssetDatabase.Refresh();
            ConfigurePipeline();
            ConfigureInput();
            PlayerSettings.companyName = "Dorogomilovo";
            PlayerSettings.productName = "Москва 2026 — Дорогомиловский рубеж";
            PlayerSettings.defaultScreenWidth = 1280;
            PlayerSettings.defaultScreenHeight = 720;
            PlayerSettings.fullScreenMode = FullScreenMode.Windowed;
            PlayerSettings.runInBackground = false;
            PlayerSettings.colorSpace = ColorSpace.Linear;
            PlayerSettings.SetScriptingBackend(UnityEditor.Build.NamedBuildTarget.Standalone, ScriptingImplementation.Mono2x);
            QualitySettings.vSyncCount = 1;
            QualitySettings.shadows = UnityEngine.ShadowQuality.All;
            QualitySettings.shadowDistance = 45;
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            WorldBuilder.Build();
            EditorSceneManager.SaveScene(scene, ScenePath);
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) };
            AssetDatabase.SaveAssets();
            Debug.Log("DOROGOMILOVO_SCENE_READY " + ScenePath);
        }

        static void ConfigurePipeline()
        {
            const string rendererPath = "Assets/Game/Settings/DistrictRenderer.asset";
            const string pipelinePath = "Assets/Game/Settings/DistrictURP.asset";
            var renderer = AssetDatabase.LoadAssetAtPath<UniversalRendererData>(rendererPath);
            if (!renderer) { renderer = ScriptableObject.CreateInstance<UniversalRendererData>(); AssetDatabase.CreateAsset(renderer, rendererPath); }
            var pipeline = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(pipelinePath);
            if (!pipeline)
            {
                pipeline = ScriptableObject.CreateInstance<UniversalRenderPipelineAsset>();
                var so = new SerializedObject(pipeline);
                var list = so.FindProperty("m_RendererDataList"); list.arraySize = 1; list.GetArrayElementAtIndex(0).objectReferenceValue = renderer;
                so.ApplyModifiedPropertiesWithoutUndo();
                AssetDatabase.CreateAsset(pipeline, pipelinePath);
            }
            pipeline.renderScale = 1;
            pipeline.msaaSampleCount = 2;
            pipeline.shadowDistance = 45;
            pipeline.mainLightShadowmapResolution = 1024;
            var lighting = new SerializedObject(pipeline);
            lighting.FindProperty("m_AdditionalLightsRenderingMode").intValue = (int)LightRenderingMode.PerVertex;
            lighting.ApplyModifiedPropertiesWithoutUndo();
            pipeline.supportsHDR = false;
            GraphicsSettings.defaultRenderPipeline = pipeline;
            QualitySettings.renderPipeline = pipeline;
            EditorUtility.SetDirty(pipeline);
        }

        static void ConfigureInput()
        {
            var assets = AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/InputManager.asset");
            if (assets.Length == 0) return;
            var so = new SerializedObject(assets[0]);
            var axes = so.FindProperty("m_Axes");
            for (int axis = 0; axis < 2; axis++)
            {
                string axisName = axis == 0 ? "Mouse X" : "Mouse Y";
                bool found = false;
                for (int i = 0; i < axes.arraySize; i++) if (axes.GetArrayElementAtIndex(i).FindPropertyRelative("m_Name").stringValue == axisName) found = true;
                if (found) continue;
                axes.InsertArrayElementAtIndex(axes.arraySize);
                var item = axes.GetArrayElementAtIndex(axes.arraySize - 1);
                item.FindPropertyRelative("m_Name").stringValue = axisName;
                item.FindPropertyRelative("type").intValue = 1;
                item.FindPropertyRelative("axis").intValue = axis;
                item.FindPropertyRelative("sensitivity").floatValue = .1f;
                item.FindPropertyRelative("gravity").floatValue = 0;
                item.FindPropertyRelative("dead").floatValue = 0;
            }
            so.ApplyModifiedPropertiesWithoutUndo();
        }

        [MenuItem("Dorogomilovo/2. Build Windows game")]
        public static void BuildWindows()
        {
            if (!File.Exists(ScenePath)) CreateProjectScene();
            Directory.CreateDirectory("Builds/Windows");
            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
            {
                scenes = new[] { ScenePath }, locationPathName = "Builds/Windows/Dorogomilovo.exe",
                target = BuildTarget.StandaloneWindows64, options = BuildOptions.None
            });
            Directory.CreateDirectory("Evidence");
            File.WriteAllText("Evidence/build-result.txt", report.summary.result + "\nBytes: " + report.summary.totalSize + "\nErrors: " + report.summary.totalErrors);
            if (report.summary.result != BuildResult.Succeeded) throw new Exception("Windows build failed: " + report.summary.result);
        }

        [MenuItem("Dorogomilovo/3. Capture scene reference")]
        public static void CaptureReference()
        {
            if (!File.Exists(ScenePath)) CreateProjectScene();
            else EditorSceneManager.OpenScene(ScenePath);
            var camera = Camera.main;
            camera.transform.position = new Vector3(29, 6, -23);
            camera.transform.LookAt(new Vector3(12, 12, -1));
            Directory.CreateDirectory("Evidence");
            var rt = new RenderTexture(1366, 768, 24);
            camera.targetTexture = rt; camera.Render();
            var previous = RenderTexture.active; RenderTexture.active = rt;
            var image = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false);
            image.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0); image.Apply();
            File.WriteAllBytes("Evidence/district-reference.png", image.EncodeToPNG());
            camera.targetTexture = null; RenderTexture.active = previous;
            UnityEngine.Object.DestroyImmediate(image); UnityEngine.Object.DestroyImmediate(rt);
            camera.GetComponent<FirstPersonCamera>().Snap();
        }
    }
}
