using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace Dorogomilovo.Editor
{
    public static class LatestSourceFixBuild
    {
        public static void Run()
        {
            const string output = "Evidence/GarageLatestFix20261114";
            Directory.CreateDirectory(output);
            try
            {
                ReconstructionBuild.Build();
                ReconstructionPbrTransfer.RefreshExistingSceneMaterials();
                var walk = UnityEngine.Object.FindFirstObjectByType<ReconstructionWalk>();
                var parts = walk.provisionalStudy.GetComponentsInChildren<MeshRenderer>(true);
                if (parts.Count(r => r.name.StartsWith("Latest source study")) != 44)
                    throw new Exception("Latest44sourceparts not present in review scene");
                walk.provisionalStudy.SetActive(true);
                Physics.SyncTransforms();
                var wall = parts.Single(r => r.name == "Garage connected provisional wall envelope");
                var cameraObject = new GameObject("Garage cleanup review camera");
                var camera = cameraObject.AddComponent<Camera>();
                camera.transform.position = wall.bounds.center + new Vector3(32,32,-40);
                camera.transform.LookAt(wall.bounds.center); camera.fieldOfView = 55; camera.farClipPlane = 500;
                ReconstructionMaterialReview.Capture(camera, output + "/garage-cleaned-unity.png");
                UnityEngine.Object.DestroyImmediate(cameraObject);
                UnityEditor.SceneManagement.EditorSceneManager.SaveScene(UnityEditor.SceneManagement.EditorSceneManager.GetActiveScene());
                ReconstructionOpenLatest.BuildLatestPlayer();
                File.Copy("Evidence/UnityMaterials/latest-player-build.txt", output + "/build.txt", true);
                File.WriteAllText(output + "/latest-import.txt", "Latest44sourceparts present; provisional enabled; old4s2 decoration removed in export; new scene saved separately");
                EditorApplication.Exit(0);
            }
            catch (Exception error)
            {
                File.WriteAllText(output + "/error.txt", error.ToString());
                Debug.LogException(error); EditorApplication.Exit(1);
            }
        }
    }
}
