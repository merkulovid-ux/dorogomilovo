using UnityEngine;
using UnityEngine.Rendering;

namespace Dorogomilovo
{
    public sealed class ReconstructionReviewPipeline : MonoBehaviour
    {
        public RenderPipelineAsset pipeline;
        // Reference only. Configure URP before building; changing the pipeline during
        // scene OnEnable is too early for Unity6's current global settings in Player.
    }
}
