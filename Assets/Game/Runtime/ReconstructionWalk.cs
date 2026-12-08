using System;
using System.Collections;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;

namespace Dorogomilovo
{
    [Serializable]
    public struct WalkWaypoint
    {
        public string label;
        public Vector3 position;
        public Vector3 lookTarget;
    }

    [RequireComponent(typeof(CharacterController))]
    public sealed class ReconstructionWalk : MonoBehaviour
    {
        public Vector3 courtyardSpawn, riverSpawn, houseTarget;
        public Vector3 studyYardSpawn, studyFacadeSpawn, studyTarget;
        public string evidenceDirectory;
        public GameObject provisionalStudy;
        public WalkWaypoint[] waypoints;

        CharacterController motor;
        Camera view;
        float yaw, pitch, fall;
        InteractiveGate[] interactiveGates;
        InteractiveGate nearestGate;
        bool showWaypointsPanel;
        string toastMessage;
        float toastTimer;
        GUIStyle barStyle;
        GUIStyle panelStyle;

        static readonly KeyCode[] WaypointKeys =
        {
            KeyCode.F1, KeyCode.F2, KeyCode.F3, KeyCode.F4,
            KeyCode.F5, KeyCode.F6, KeyCode.F7, KeyCode.F8,
        };

        void Start()
        {
            motor = GetComponent<CharacterController>();
            view = GetComponentInChildren<Camera>();
            interactiveGates = FindObjectsByType<InteractiveGate>(FindObjectsSortMode.None);
            if (waypoints != null && waypoints.Length > 0)
                Teleport(waypoints[0].position, waypoints[0].lookTarget, waypoints[0].label);
            else
                Teleport(courtyardSpawn);
            if (Array.IndexOf(Environment.GetCommandLineArgs(), "-reconstruction-smoke") >= 0)
                StartCoroutine(Smoke());
        }

        void Teleport(Vector3 position, Vector3? target = null, string toast = null)
        {
            motor.enabled = false;
            transform.position = position;
            motor.enabled = true;
            fall = 0f;
            var eye = position + Vector3.up * (view ? view.transform.localPosition.y : 1.64f);
            var direction = ((target ?? houseTarget) - eye);
            if (direction.sqrMagnitude > 0.001f)
            {
                var flat = new Vector3(direction.x, 0f, direction.z);
                if (flat.sqrMagnitude > 0.0001f)
                    yaw = Mathf.Atan2(flat.x, flat.z) * Mathf.Rad2Deg;
                pitch = Mathf.Clamp(-Mathf.Asin(Mathf.Clamp(direction.normalized.y, -0.95f, 0.95f)) * Mathf.Rad2Deg, -65f, 65f);
            }
            if (!string.IsNullOrEmpty(toast))
            {
                toastMessage = toast;
                toastTimer = 2.6f;
            }
        }

        void Update()
        {
            if (Input.GetKeyDown(KeyCode.Escape)) { Cursor.lockState = CursorLockMode.None; Cursor.visible = true; }
            if (Input.GetMouseButtonDown(0)) { Cursor.lockState = CursorLockMode.Locked; Cursor.visible = false; }
            if (Input.GetKeyDown(KeyCode.Tab)) showWaypointsPanel = !showWaypointsPanel;

            if (waypoints != null && waypoints.Length > 0)
            {
                int count = Mathf.Min(waypoints.Length, WaypointKeys.Length);
                for (int i = 0; i < count; i++)
                {
                    if (Input.GetKeyDown(WaypointKeys[i]))
                        Teleport(waypoints[i].position, waypoints[i].lookTarget, waypoints[i].label);
                }
            }
            else
            {
                if (Input.GetKeyDown(KeyCode.F1)) Teleport(courtyardSpawn);
                if (Input.GetKeyDown(KeyCode.F2)) Teleport(riverSpawn);
            }

            if (toastTimer > 0f) toastTimer -= Time.deltaTime;

            if (Cursor.lockState == CursorLockMode.Locked)
            {
                yaw += Input.GetAxisRaw("Mouse X") * 2f;
                pitch = Mathf.Clamp(pitch - Input.GetAxisRaw("Mouse Y") * 2f, -80f, 80f);
            }
            transform.rotation = Quaternion.Euler(0f, yaw, 0f);
            if (view) view.transform.localRotation = Quaternion.Euler(pitch, 0f, 0f);

            float x = (Input.GetKey(KeyCode.D) ? 1f : 0f) - (Input.GetKey(KeyCode.A) ? 1f : 0f);
            float z = (Input.GetKey(KeyCode.W) ? 1f : 0f) - (Input.GetKey(KeyCode.S) ? 1f : 0f);
            if (motor.isGrounded && fall < 0f) fall = -2f;
            fall += Physics.gravity.y * Time.deltaTime;
            var move = Vector3.ClampMagnitude(transform.right * x + transform.forward * z, 1f);
            motor.Move((move * (Input.GetKey(KeyCode.LeftShift) ? 6f : 3.5f) + Vector3.up * fall) * Time.deltaTime);
            if (transform.position.y < -8f) Teleport(courtyardSpawn);
            UpdateGateInteraction();
        }

        void UpdateGateInteraction()
        {
            nearestGate = null;
            if (interactiveGates == null || interactiveGates.Length == 0) return;
            float bestDist = float.MaxValue;
            Vector3 playerPos = transform.position + Vector3.up * 1.0f;
            foreach (var gate in interactiveGates)
            {
                if (!gate) continue;
                float d = Vector3.Distance(playerPos, gate.GetInteractionWorldPoint());
                if (d <= gate.interactionRadius && d < bestDist)
                {
                    bestDist = d;
                    nearestGate = gate;
                }
            }
            if (nearestGate != null && Input.GetKeyDown(KeyCode.E))
                nearestGate.Toggle();
        }

        void OnGUI()
        {
            if (barStyle == null)
            {
                barStyle = new GUIStyle(GUI.skin.box)
                {
                    fontSize = 13,
                    alignment = TextAnchor.MiddleLeft,
                    padding = new RectOffset(10, 10, 4, 4),
                };
                barStyle.normal.textColor = new Color(0.95f, 0.96f, 0.98f, 0.95f);
            }
            if (panelStyle == null)
            {
                panelStyle = new GUIStyle(GUI.skin.box)
                {
                    fontSize = 13,
                    alignment = TextAnchor.UpperLeft,
                    padding = new RectOffset(10, 10, 8, 8),
                };
                panelStyle.normal.textColor = new Color(0.95f, 0.97f, 1f, 0.95f);
            }

            // Positioned cleanly below SeasonController HUD bar (y=14..44) — zero overlap!
            string audioTxt = DistrictAudioController.IsMuted ? "Звук: ВЫКЛ [M]" : "Звук: ВКЛ [M]";
            GUI.Box(
                new Rect(14f, 48f, 680f, 26f),
                $"WASD · Shift Бег · E Ворота · F1–F8 Локации · {audioTxt} · Tab Маршрут · Esc Курсор",
                barStyle
            );

            if (showWaypointsPanel && waypoints != null && waypoints.Length > 0)
            {
                var lines = "Маршрутные точки (F1–F8):";
                for (int i = 0; i < waypoints.Length && i < 8; i++)
                    lines += "\n" + waypoints[i].label;
                GUI.Box(new Rect(14f, 80f, 360f, 28f + waypoints.Length * 19f), lines, panelStyle);
            }

            if (toastTimer > 0f && !string.IsNullOrEmpty(toastMessage))
            {
                GUI.Box(new Rect((Screen.width - 420f) * 0.5f, 16f, 420f, 30f), toastMessage, barStyle);
            }

            if (nearestGate != null)
            {
                GUI.Box(new Rect((Screen.width - 420f) * 0.5f, Screen.height - 80f, 420f, 34f), nearestGate.GetPromptText(), barStyle);
            }
        }

        IEnumerator Smoke()
        {
            yield return new WaitForSeconds(4);
            Physics.SyncTransforms();
            bool grounded = Physics.Raycast(transform.position + Vector3.up * 0.5f, Vector3.down, out var hit, 3f);
            var start = transform.position;
            motor.Move(transform.right * 0.5f);
            bool movement = Vector3.Distance(start, transform.position) > 0.1f;
            bool groundAtRiver = Physics.Raycast(riverSpawn + Vector3.up * 2f, Vector3.down, 5f);
            bool materialPass = true;
            foreach (var r in FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None))
                foreach (var mat in r.sharedMaterials)
                    if (!mat || !mat.shader || !mat.shader.isSupported || mat.shader.name.Contains("InternalErrorShader"))
                        materialPass = false;
            bool pipelinePass = GraphicsSettings.currentRenderPipeline && RenderPipelineManager.currentPipeline != null && Shader.globalRenderPipeline == "UniversalPipeline";
            yield return new WaitForEndOfFrame();
            var pixels = new Texture2D(Screen.width, Screen.height, TextureFormat.RGB24, false);
            pixels.ReadPixels(new Rect(0, 0, Screen.width, Screen.height), 0, 0);
            pixels.Apply();
            var colors = pixels.GetPixels32();
            int magenta = 0, samples = 0;
            for (int i = 0; i < colors.Length; i += 16)
            {
                samples++;
                var c = colors[i];
                if (c.r > 235 && c.g < 35 && c.b > 235) magenta++;
            }
            float magentaFraction = (float)magenta / samples;
            Destroy(pixels);
            bool renderPass = magentaFraction < 0.01f;
            Directory.CreateDirectory(evidenceDirectory);
            var report = "RECONSTRUCTION_RUNTIME " + (grounded && movement && groundAtRiver && materialPass && pipelinePass && renderPass ? "PASS" : "FAIL") +
                "\nground=" + grounded + " movement=" + movement + " river_ground=" + groundAtRiver + " materials=" + materialPass +
                "\npipeline=" + pipelinePass + " active=" + (GraphicsSettings.currentRenderPipeline ? GraphicsSettings.currentRenderPipeline.name : "none") +
                " tag=" + Shader.globalRenderPipeline + " magenta_fraction=" + magentaFraction +
                "\nposition=" + transform.position + " ground_object=" + (grounded ? hit.collider.name : "none");
            Debug.Log(report);
            File.WriteAllText(Path.Combine(evidenceDirectory, "runtime-result.txt"), report);
            ScreenCapture.CaptureScreenshot(Path.Combine(evidenceDirectory, "player-courtyard.png"));
        }

        void OnDisable() { Cursor.lockState = CursorLockMode.None; Cursor.visible = true; }
    }
}
