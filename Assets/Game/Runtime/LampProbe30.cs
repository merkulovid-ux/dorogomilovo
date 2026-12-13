using UnityEngine;

namespace Dorogomilovo
{
    // Attached only for a QA walk. A mask retains simultaneous cross-fade levels.
    public sealed class LampProbe30 : MonoBehaviour
    {
        Camera target;
        int[] seen;
        int index, bit;

        public void Bind(Camera camera, int[] buffer, int lamp, int lod)
        {
            target=camera;
            seen=buffer;
            index=lamp;
            bit=1<<lod;
        }

        void OnWillRenderObject()
        {
            if(seen!=null && Camera.current==target)seen[index]|=bit;
        }
    }
}
