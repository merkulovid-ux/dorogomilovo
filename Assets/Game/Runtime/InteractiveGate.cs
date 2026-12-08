using LitMotion;
using UnityEngine;

namespace Dorogomilovo
{
    public enum GateMotionKind
    {
        SwingAroundUpAxis,
        SlideWorldOffset,
    }

    /// <summary>
    /// Interactive swinging wicket or sliding gate driven by LitMotion (MIT, zero-allocation).
    /// Press E near the gate (handled by ReconstructionWalk) to smoothly open or close it.
    /// </summary>
    public sealed class InteractiveGate : MonoBehaviour
    {
        public string displayName = "Калитка";
        public GateMotionKind motionKind = GateMotionKind.SwingAroundUpAxis;
        public float openAngleDegrees = 90f;
        public Vector3 worldSlideOffset;
        public float durationSeconds = 1.1f;
        public float interactionRadius = 3.6f;

        Vector3 closedPosition;
        Quaternion closedRotation;
        Vector3 interactionCenterLocal;
        bool initialized;
        bool isOpen;
        float progress;
        MotionHandle activeMotion;

        public bool IsOpen => isOpen;

        void Awake()
        {
            InitializeIfNeeded();
        }

        void InitializeIfNeeded()
        {
            if (initialized) return;
            closedPosition = transform.position;
            closedRotation = transform.rotation;

            var renderers = GetComponentsInChildren<MeshRenderer>();
            if (renderers.Length > 0)
            {
                var bounds = renderers[0].bounds;
                for (int i = 1; i < renderers.Length; i++) bounds.Encapsulate(renderers[i].bounds);
                interactionCenterLocal = transform.InverseTransformPoint(bounds.center);
            }
            else
            {
                interactionCenterLocal = Vector3.zero;
            }
            initialized = true;
        }

        public Vector3 GetInteractionWorldPoint()
        {
            InitializeIfNeeded();
            return transform.TransformPoint(interactionCenterLocal);
        }

        public string GetPromptText()
        {
            return isOpen ? $"[E] Закрыть: {displayName}" : $"[E] Открыть: {displayName}";
        }

        public void Toggle()
        {
            InitializeIfNeeded();
            isOpen = !isOpen;
            DistrictAudioController.PlayGateSfx(GetInteractionWorldPoint(), motionKind, isOpen);
            float target = isOpen ? 1f : 0f;
            float remaining = Mathf.Abs(target - progress);
            float moveTime = Mathf.Max(0.15f, durationSeconds * remaining);

            if (activeMotion.IsActive()) activeMotion.Cancel();

            activeMotion = LMotion.Create(progress, target, moveTime)
                .WithEase(Ease.InOutCubic)
                .Bind(this, static (t, self) => self.ApplyProgress(t));
        }

        void ApplyProgress(float t)
        {
            progress = t;
            if (motionKind == GateMotionKind.SlideWorldOffset)
            {
                transform.position = closedPosition + worldSlideOffset * t;
            }
            else
            {
                transform.rotation = Quaternion.AngleAxis(openAngleDegrees * t, Vector3.up) * closedRotation;
            }
        }

        void OnDestroy()
        {
            if (activeMotion.IsActive()) activeMotion.Cancel();
        }
    }
}
