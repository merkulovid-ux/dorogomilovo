using System;
using System.Collections;
using System.IO;
using UnityEngine;

namespace Dorogomilovo
{
    // Opt-in built-player verification; never runs during ordinary play.
    public sealed class BuildSmoke : MonoBehaviour
    {
        string output;
        int errors;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Install()
        {
            var args = Environment.GetCommandLineArgs();
            int index = Array.IndexOf(args, "-smokeOutput");
            if (index < 0 || index + 1 >= args.Length) return;
            var smoke = new GameObject("Build verification").AddComponent<BuildSmoke>();
            smoke.output = Path.GetFullPath(args[index + 1]);
            Directory.CreateDirectory(smoke.output);
            Application.runInBackground = true;
        }
        void OnEnable() { Application.logMessageReceived += Log; }
        void OnDisable() { Application.logMessageReceived -= Log; }
        void Log(string message, string stack, LogType type)
        { if (type == LogType.Error || type == LogType.Exception || type == LogType.Assert) errors++; }
        void Check(bool condition, string message)
        { if (!condition) { errors++; Debug.LogWarning("SMOKE FAILED: " + message); } }
        IEnumerator Start()
        {
            yield return new WaitForSeconds(3);
            yield return new WaitForEndOfFrame();
            ScreenCapture.CaptureScreenshot(Path.Combine(output, "01-menu.png"));
            var session = SessionController.Instance;
            Check(session && session.player && Camera.main, "Scene bindings");
            if (!session) { Application.Quit(1); yield break; }
            session.NewGame();
            yield return new WaitForSeconds(2);
            Check(session.player.transform.position.y > -.5f, "Player supported by ground");
            session.Interact(InteractionKind.Sergey);
            Check(session.Choices.Count > 0, "Sergey dialogue");
            yield return new WaitForEndOfFrame();
            ScreenCapture.CaptureScreenshot(Path.Combine(output, "02-dialogue.png"));
            yield return null;
            session.Choices[0].action(); session.Close();
            session.Interact(InteractionKind.Passage);
            Check(session.State.gateOpened && !session.gate.activeSelf, "Gate projection");
            session.Interact(InteractionKind.Medicine);
            session.Interact(InteractionKind.Sergey); session.Choices[0].action(); session.Close();
            session.Interact(InteractionKind.Fuse);
            session.Interact(InteractionKind.Generator); session.Choices[0].action();
            Check(session.State.generatorRepaired, "Quest controller integration");
            foreach (var light in session.restoredLights) Check(light.enabled, "Restored light");
            var save = Path.Combine(output, "smoke-save.json");
            SaveStore.Write(save, session.State);
            Check(SaveStore.TryRead(save, out var restored, out _) && restored.generatorRepaired, "Player JSON round trip");
            Camera.main.GetComponent<FirstPersonCamera>().enabled = false;
            Camera.main.transform.SetPositionAndRotation(new Vector3(25, 2, -23), Quaternion.Euler(-7, -22, 0));
            yield return new WaitForSeconds(2);
            yield return new WaitForEndOfFrame();
            ScreenCapture.CaptureScreenshot(Path.Combine(output, "03-district.png"));
            yield return new WaitForSeconds(2);
            File.WriteAllText(Path.Combine(output, "result.txt"), "Errors: " + errors + "\nAutomated controller, rendering and serialization checks; manual movement not tested.");
            Application.Quit(errors == 0 ? 0 : 1);
        }
    }
}
