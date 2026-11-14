using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Dorogomilovo.Editor
{
    public static class CurrentWalkBuild
    {
        public static void Run()
        {
            Directory.CreateDirectory("Evidence/CurrentWalk20261114");
            try
            {
                EditorSceneManager.OpenScene("Assets/Game/Scenes/ReconstructionReview.unity");
                var walk = UnityEngine.Object.FindFirstObjectByType<ReconstructionWalk>();
                if (!walk || Mathf.Abs(walk.GetComponent<CharacterController>().height - 1.76f) > .001f)
                    throw new Exception("Expected existing first-person controller height1.76m");
                ReconstructionPbrTransfer.RunContractChecks();
                ReconstructionOpenLatest.BuildLatestPlayer();
                File.Copy("Evidence/UnityMaterials/latest-player-build.txt", "Evidence/CurrentWalk20261114/build.txt", true);
                EditorApplication.Exit(0);
            }
            catch (Exception error)
            {
                File.WriteAllText("Evidence/CurrentWalk20261114/error.txt", error.ToString());
                Debug.LogException(error);
                EditorApplication.Exit(1);
            }
        }
    }
}
