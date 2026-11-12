using UnityEngine;

namespace Dorogomilovo
{
    public enum InteractionKind { Sergey, Guard, Medicine, Fuse, Generator, Notice, Passage, Memorial }
    public sealed class Interactable : MonoBehaviour
    {
        public InteractionKind kind;
        public string title;
        public float radius = 2.9f;
        public bool Available(StoryState s)
        {
            if (kind == InteractionKind.Medicine) return !s.medicineTaken;
            if (kind == InteractionKind.Fuse) return !s.fuseTaken;
            return true;
        }
    }
}
