using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Dorogomilovo.Editor
{
    public static class DogParkFenceReview
    {
        const string Output = "Evidence/Sprint23/DEF-23-03";

        public static void BuildPlayer()
        {
            string directory = Path.Combine(Output, "Player");
            Directory.CreateDirectory(directory);
            var report = BuildPipeline.BuildPlayer(
                new[] { UnifiedDistrictV41Build.ScenePath },
                Path.Combine(directory, "Berezhki.exe"),
                BuildTarget.StandaloneWindows64, BuildOptions.None);
            if (report.summary.result != BuildResult.Succeeded)
                throw new InvalidOperationException($"Fence review build failed: {report.summary.result}");
        }

        public static void Capture()
        {
            if (SystemInfo.graphicsDeviceType == GraphicsDeviceType.Null)
                throw new InvalidOperationException("Fence review requires a graphics device.");

            var scene = EditorSceneManager.OpenScene(UnifiedDistrictV41Build.ScenePath, OpenSceneMode.Single);
            var fence = scene.GetRootGameObjects()
                .SelectMany(root => root.GetComponentsInChildren<MeshRenderer>(true))
                .Single(renderer => renderer.name == "YARD010A :: Fence with single entrance");
            var mesh = fence.GetComponent<MeshFilter>().sharedMesh;
            Debug.Log($"DEF23_FENCE_IMPORT active={fence.gameObject.activeInHierarchy} " +
                      $"enabled={fence.enabled} vertices={mesh.vertexCount} bounds={fence.bounds}");

            var season = UnityEngine.Object.FindFirstObjectByType<SeasonController>();
            var night = UnityEngine.Object.FindFirstObjectByType<SeasonNightGlowController>();
            season.InitializeIfNeeded();
            season.ApplySeason(SeasonKind.Winter);
            night.ApplyEveningState(false);

            Directory.CreateDirectory(Output);
            var camera = new GameObject("Garage approach review").AddComponent<Camera>();
            try
            {
                camera.fieldOfView = 46.4f;
                camera.clearFlags = CameraClearFlags.Skybox;
                camera.nearClipPlane = 0.08f;
                camera.farClipPlane = 500f;
                camera.GetUniversalAdditionalCameraData().renderPostProcessing = false;
                Frame(camera, "from_a07", new Vector3(27.5f, 28.5f, 1.64f), new Vector3(2.87f, 30f, 1.05f));
                Frame(camera, "along_fence", new Vector3(11.8f, 41.5f, 1.64f), new Vector3(2.87f, 24f, 1.05f));
                Frame(camera, "from_a06", new Vector3(14f, 31.5f, 1.64f), new Vector3(2.87f, 30f, 1.05f));
            }
            finally
            {
                UnityEngine.Object.DestroyImmediate(camera.gameObject);
            }
        }

        static void Frame(Camera camera, string name, Vector3 eye, Vector3 target)
        {
            camera.transform.position = Map(eye);
            camera.transform.LookAt(Map(target));
            string path = Path.Combine(Output, $"unity-{name}.png");
            ReconstructionMaterialReview.Capture(camera, path, 900, 600);
            // A second frame uses a warmed render pipeline in a fresh batch editor.
            ReconstructionMaterialReview.Capture(camera, path, 900, 600);
        }

        static Vector3 Map(Vector3 sdz)
        {
            // Same S/D origin and basis as Tools/courtyard_frame.py; Blender-to-Unity mapping (-X, Z, -Y).
            var along = new Vector2(53.57f, 91.37f).normalized;
            var outward = new Vector2(-along.y, along.x);
            var point = new Vector2(-31.85f, -40.27f) + along * sdz.x + outward * sdz.y;
            return new Vector3(-point.x, sdz.z, -point.y);
        }
    }
}
