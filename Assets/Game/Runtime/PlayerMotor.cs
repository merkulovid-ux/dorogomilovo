using UnityEngine;

namespace Dorogomilovo
{
    [RequireComponent(typeof(CharacterController))]
    public sealed class PlayerMotor : MonoBehaviour
    {
        public Transform visual;
        public bool blocked;
        CharacterController controller;
        float fall;
        public float Speed { get; private set; }
        void Awake() { controller = GetComponent<CharacterController>(); }
        void Update()
        {
            if (blocked || (SessionController.Instance && SessionController.Instance.HasOverlay)) { Speed = 0; return; }
            float x = (Input.GetKey(KeyCode.D) || Input.GetKey(KeyCode.RightArrow) ? 1 : 0) - (Input.GetKey(KeyCode.A) || Input.GetKey(KeyCode.LeftArrow) ? 1 : 0);
            float z = (Input.GetKey(KeyCode.W) || Input.GetKey(KeyCode.UpArrow) ? 1 : 0) - (Input.GetKey(KeyCode.S) || Input.GetKey(KeyCode.DownArrow) ? 1 : 0);
            Vector3 forward = Camera.main.transform.forward; forward.y = 0; forward.Normalize();
            Vector3 right = Camera.main.transform.right; right.y = 0; right.Normalize();
            Vector3 move = Vector3.ClampMagnitude(right * x + forward * z, 1);
            Speed = move.magnitude * (Input.GetKey(KeyCode.LeftShift) ? 6 : 4);
            if (controller.isGrounded && fall < 0) fall = -2;
            fall += Physics.gravity.y * Time.deltaTime;
            controller.Move((move * Speed + Vector3.up * fall) * Time.deltaTime);
            if (visual && move.sqrMagnitude > 0.01f) visual.rotation = Quaternion.Slerp(visual.rotation, Quaternion.LookRotation(move), Time.deltaTime * 12);
            if (transform.position.y < -8) Teleport(new Vector3(-17, .1f, -19));
        }
        public void Teleport(Vector3 position)
        {
            if (!controller) controller = GetComponent<CharacterController>();
            controller.enabled = false; transform.position = position; fall = 0; controller.enabled = true;
        }
    }
}
