using System;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Dorogomilovo
{
    /// <summary>
    /// VIS-005 (Intel UHD Graphics 0x4628 / 8GB RAM profile):
    /// Lightweight runtime FPS Quality Governor with hysteresis (0 disk .asset mutations!).
    /// Smoothly steps URP renderScale (1.0 -> 0.92 -> 0.85), shadowDistance (80 -> 50m),
    /// and precipitation particle emission scale to guarantee fluid FPS on integrated graphics.
    /// </summary>
    public sealed class DorogomilovoQualityGovernor : MonoBehaviour
    {
        public ParticleSystem[] managedParticles;
        public bool showQualityHud;

        UniversalRenderPipelineAsset urpAsset;
        float initialRenderScale = 1f;
        float initialShadowDistance = 80f;
        float[] baseEmissionRates;

        int currentTier;
        float emaFrameMs = 20f;
        float belowTimer;
        float aboveTimer;
        float cooldownTimer = 3.0f;
        bool disabledByCli;

        static readonly float[] TierRenderScale = { 1.00f, 0.92f, 0.85f, 0.85f };
        static readonly float[] TierParticleScale = { 1.00f, 0.80f, 0.60f, 0.35f };
        static readonly float[] TierShadowDistance = { 80f, 70f, 60f, 50f };

        public int CurrentTier => currentTier;
        public float CurrentRenderScale => urpAsset ? urpAsset.renderScale : 1f;
        public float SmoothedFps => emaFrameMs > 0.1f ? (1000f / emaFrameMs) : 60f;

        void Start()
        {
            disabledByCli = Array.IndexOf(Environment.GetCommandLineArgs(), "-nogovernor") >= 0;
            urpAsset = GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;
            if (urpAsset)
            {
                initialRenderScale = Mathf.Clamp(urpAsset.renderScale, 0.85f, 1.0f);
                initialShadowDistance = urpAsset.shadowDistance;
                // VIS-009: Sync starting tier with actual URP asset renderScale so governor never steps wrong direction
                if (initialRenderScale <= 0.87f) currentTier = 2;
                else if (initialRenderScale <= 0.95f) currentTier = 1;
                else currentTier = 0;
            }

            if (managedParticles != null && managedParticles.Length > 0)
            {
                baseEmissionRates = new float[managedParticles.Length];
                for (int i = 0; i < managedParticles.Length; i++)
                {
                    if (managedParticles[i])
                        baseEmissionRates[i] = managedParticles[i].emission.rateOverTimeMultiplier;
                }
            }
        }

        void Update()
        {
            if (Input.GetKeyDown(KeyCode.F11))
                showQualityHud = !showQualityHud;

            if (disabledByCli || Application.isEditor || !urpAsset)
                return;

            float dt = Time.unscaledDeltaTime;
            if (dt <= 0.0001f || dt > 0.25f) return;

            emaFrameMs = Mathf.Lerp(emaFrameMs, dt * 1000f, 0.08f);
            if (cooldownTimer > 0f)
            {
                cooldownTimer -= dt;
                return;
            }

            float fps = SmoothedFps;
            if (fps < 27.0f && currentTier < TierRenderScale.Length - 1)
            {
                belowTimer += dt;
                aboveTimer = 0f;
                if (belowTimer >= 2.5f)
                {
                    belowTimer = 0f;
                    ApplyTier(currentTier + 1);
                    cooldownTimer = 3.0f;
                }
            }
            else if (fps > 38.0f && currentTier > 0)
            {
                aboveTimer += dt;
                belowTimer = 0f;
                if (aboveTimer >= 5.0f)
                {
                    aboveTimer = 0f;
                    ApplyTier(currentTier - 1);
                    cooldownTimer = 4.0f;
                }
            }
            else
            {
                belowTimer = Mathf.Max(0f, belowTimer - dt * 0.5f);
                aboveTimer = Mathf.Max(0f, aboveTimer - dt * 0.5f);
            }
        }

        void ApplyTier(int tier)
        {
            currentTier = Mathf.Clamp(tier, 0, TierRenderScale.Length - 1);
            if (urpAsset)
            {
                urpAsset.renderScale = TierRenderScale[currentTier];
                urpAsset.shadowDistance = TierShadowDistance[currentTier];
            }
            if (managedParticles != null && baseEmissionRates != null)
            {
                float scale = TierParticleScale[currentTier];
                for (int i = 0; i < managedParticles.Length && i < baseEmissionRates.Length; i++)
                {
                    if (!managedParticles[i]) continue;
                    var em = managedParticles[i].emission;
                    em.rateOverTimeMultiplier = baseEmissionRates[i] * scale;
                }
            }
        }

        void OnDestroy()
        {
            if (urpAsset)
            {
                urpAsset.renderScale = initialRenderScale;
                urpAsset.shadowDistance = initialShadowDistance;
            }
        }

        void OnGUI()
        {
            if (!showQualityHud) return;
            GUI.Box(new Rect(Screen.width - 210f, 14f, 196f, 26f),
                $"FPS {SmoothedFps:F0} · RS {CurrentRenderScale:F2} · T{currentTier}");
        }
    }
}
