using UnityEngine;

namespace Dorogomilovo
{
    public sealed class FirstPersonCamera : MonoBehaviour
    {
        public Transform target;
        public float sensitivity = 2;
        float yaw;
        float pitch;
        public void Snap()
        {
            if (!target) return;
            transform.position = target.position + Vector3.up * 1.65f;
            transform.rotation = Quaternion.Euler(pitch, yaw, 0);
        }
        void LateUpdate()
        {
            var session = SessionController.Instance;
            bool playing = session && !session.HasOverlay && Application.isFocused;
            if (!playing) { Cursor.lockState = CursorLockMode.None; Cursor.visible = true; Snap(); return; }
            if (Cursor.lockState != CursorLockMode.Locked)
            {
                // A click intentionally recaptures the mouse after alt-tab or closing a menu.
                if (Input.GetMouseButtonDown(0)) Cursor.lockState = CursorLockMode.Locked;
            }
            Cursor.visible = Cursor.lockState != CursorLockMode.Locked;
            if (Cursor.lockState == CursorLockMode.Locked)
            {
                yaw += Input.GetAxisRaw("Mouse X") * sensitivity;
                pitch = Mathf.Clamp(pitch - Input.GetAxisRaw("Mouse Y") * sensitivity, -78, 78);
            }
            Snap();
        }
        void OnDisable() { Cursor.lockState = CursorLockMode.None; Cursor.visible = true; }
    }
}
