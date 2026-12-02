using System;
using System.Collections;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;

namespace Dorogomilovo
{
    [RequireComponent(typeof(CharacterController))]
    public sealed class ReconstructionWalk : MonoBehaviour
    {
        public Vector3 courtyardSpawn, riverSpawn, houseTarget;
        public Vector3 studyYardSpawn, studyFacadeSpawn, studyTarget;
        public string evidenceDirectory;
        public GameObject provisionalStudy;
        CharacterController motor;
        Camera view;
        float yaw, pitch, fall;
        InteractiveGate[] interactiveGates;
        InteractiveGate nearestGate;
        void Start()
        {
            motor = GetComponent<CharacterController>();
            view = GetComponentInChildren<Camera>();
            interactiveGates = FindObjectsByType<InteractiveGate>(FindObjectsSortMode.None);
            Teleport(courtyardSpawn);
            if (Array.IndexOf(Environment.GetCommandLineArgs(), "-south-gable-view") >= 0) FocusSouthGable();
            if (Array.IndexOf(Environment.GetCommandLineArgs(), "-reconstruction-smoke") >= 0) StartCoroutine(Smoke());
        }
        void Teleport(Vector3 position, Vector3? target = null)
        {
            motor.enabled = false; transform.position = position; motor.enabled = true; fall = 0;
            var direction = (target ?? houseTarget) - position; yaw = Mathf.Atan2(direction.x, direction.z) * Mathf.Rad2Deg; pitch = -10;
        }
        void Update()
        {
            if (Input.GetKeyDown(KeyCode.Escape)) { Cursor.lockState = CursorLockMode.None; Cursor.visible = true; }
            if (Input.GetMouseButtonDown(0)) { Cursor.lockState = CursorLockMode.Locked; Cursor.visible = false; }
            if (Input.GetKeyDown(KeyCode.F1)) Teleport(courtyardSpawn);
            if (Input.GetKeyDown(KeyCode.F2)) Teleport(riverSpawn);
            if (Input.GetKeyDown(KeyCode.F4)) FocusSouthGable();
            if (studyYardSpawn != Vector3.zero && Input.GetKeyDown(KeyCode.F5)) Teleport(studyYardSpawn, studyTarget);
            if (studyFacadeSpawn != Vector3.zero && Input.GetKeyDown(KeyCode.F6)) Teleport(studyFacadeSpawn, studyTarget);
            if (Input.GetKeyDown(KeyCode.F3) && provisionalStudy) provisionalStudy.SetActive(!provisionalStudy.activeSelf);
            if (Cursor.lockState == CursorLockMode.Locked)
            {
                yaw += Input.GetAxisRaw("Mouse X") * 2; pitch = Mathf.Clamp(pitch - Input.GetAxisRaw("Mouse Y") * 2, -80, 80);
            }
            transform.rotation = Quaternion.Euler(0, yaw, 0); view.transform.localRotation = Quaternion.Euler(pitch, 0, 0);
            float x = (Input.GetKey(KeyCode.D) ? 1 : 0) - (Input.GetKey(KeyCode.A) ? 1 : 0);
            float z = (Input.GetKey(KeyCode.W) ? 1 : 0) - (Input.GetKey(KeyCode.S) ? 1 : 0);
            if (motor.isGrounded && fall < 0) fall = -2;
            fall += Physics.gravity.y * Time.deltaTime;
            var move = Vector3.ClampMagnitude(transform.right * x + transform.forward * z, 1);
            motor.Move((move * (Input.GetKey(KeyCode.LeftShift) ? 6 : 3.5f) + Vector3.up * fall) * Time.deltaTime);
            if (transform.position.y < -6) Teleport(courtyardSpawn);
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
            {
                nearestGate.Toggle();
            }
        }
        void FocusSouthGable()
        {
            var renderers = FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None);
            MeshRenderer house = null;
            Bounds bounds = default;
            bool found = false;
            foreach (var renderer in renderers)
            {
                if (renderer.name == "Бережковская набережная 4") house = renderer;
                if (!renderer.name.StartsWith("House4 facade south enclosure", StringComparison.Ordinal)) continue;
                if (!found) { bounds = renderer.bounds; found = true; }
                else bounds.Encapsulate(renderer.bounds);
            }
            if (!found || !house) return;
            var outward = bounds.center - house.bounds.center;
            outward.y = 0;
            if (outward.sqrMagnitude < .01f) return;
            var position = bounds.center + outward.normalized * 10;
            position.y = courtyardSpawn.y;
            Teleport(position);
            var direction = (bounds.center - (position + Vector3.up * view.transform.localPosition.y)).normalized;
            yaw = Mathf.Atan2(direction.x, direction.z) * Mathf.Rad2Deg;
            pitch = -Mathf.Asin(Mathf.Clamp(direction.y, -1, 1)) * Mathf.Rad2Deg;
        }
        void OnGUI()
        {
            GUI.Box(new Rect(15, 15, 1000, 60), "Бережковская набережная, 4 — осмотр реконструкции\nWASD • мышь после щелчка • Shift — быстрее • E — открыть/закрыть калитку или ворота • F1 — двор • F2 — набережная • Esc — курсор");
            if (nearestGate != null)
            {
                GUI.Box(new Rect((Screen.width - 420) * 0.5f, Screen.height - 95, 420, 36), nearestGate.GetPromptText());
            }
            if (studyYardSpawn != Vector3.zero) GUI.Label(new Rect(20, 78, 700, 24), "F5 — новый въезд во двор · F6 — новая секция фасада");
            GUI.Label(new Rect(20, Screen.height - 35, 1100, 30), "Предварительная модель гаражей и котельной: "+(provisionalStudy&&provisionalStudy.activeSelf?"показана":"скрыта")+". Индивидуальные входы и размеры ещё уточняются.");
        }
        IEnumerator Smoke()
        {
            yield return new WaitForSeconds(4);
            Physics.SyncTransforms();
            bool grounded = Physics.Raycast(transform.position + Vector3.up * .5f, Vector3.down, out var hit, 3);
            var start = transform.position;
            motor.Move(transform.right * .5f);
            bool movement = Vector3.Distance(start, transform.position) > .1f;
            bool groundAtRiver = Physics.Raycast(riverSpawn + Vector3.up * 2, Vector3.down, 5);
            bool materialPass = true;
            foreach (var r in FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None))
                foreach (var mat in r.sharedMaterials) if (!mat || !mat.shader || !mat.shader.isSupported || mat.shader.name.Contains("InternalErrorShader")) materialPass = false;
            bool pipelinePass=GraphicsSettings.currentRenderPipeline && RenderPipelineManager.currentPipeline!=null && Shader.globalRenderPipeline=="UniversalPipeline";
            yield return new WaitForEndOfFrame();
            var pixels=new Texture2D(Screen.width,Screen.height,TextureFormat.RGB24,false);
            pixels.ReadPixels(new Rect(0,0,Screen.width,Screen.height),0,0);pixels.Apply();var colors=pixels.GetPixels32();
            int magenta=0,samples=0;
            for(int i=0;i<colors.Length;i+=16){samples++;var c=colors[i];if(c.r>235&&c.g<35&&c.b>235)magenta++;}
            float magentaFraction=(float)magenta/samples;Destroy(pixels);bool renderPass=magentaFraction<.01f;
            Directory.CreateDirectory(evidenceDirectory);
            var report = "RECONSTRUCTION_RUNTIME " + (grounded && movement && groundAtRiver && materialPass && pipelinePass && renderPass ? "PASS" : "FAIL") +
                "\nground=" + grounded + " movement=" + movement + " river_ground=" + groundAtRiver + " materials=" + materialPass +
                "\npipeline="+pipelinePass+" active="+(GraphicsSettings.currentRenderPipeline?GraphicsSettings.currentRenderPipeline.name:"none")+" tag="+Shader.globalRenderPipeline+" magenta_fraction="+magentaFraction+
                "\nposition=" + transform.position + " ground_object=" + (grounded ? hit.collider.name : "none");
            Debug.Log(report); File.WriteAllText(Path.Combine(evidenceDirectory, "runtime-result.txt"), report);
            ScreenCapture.CaptureScreenshot(Path.Combine(evidenceDirectory, "player-courtyard.png"));
        }
        void OnDisable() { Cursor.lockState = CursorLockMode.None; Cursor.visible = true; }
    }
}
