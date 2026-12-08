using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Dorogomilovo
{
    /// <summary>
    /// SEASON-005 (Sprint 15): Controls selective evening window emission (~28% 2800K + ~7% 5000K via
    /// world-space cell hash without breaking Static Batching), storefront/signage/roofline/keypad/esplanade
    /// emission, and Day <-> Evening ReflectionProbe + DynamicGI switching via F10 (or -time=evening CLI).
    /// Designed to plug directly into SeasonController (SEASON-002 / SEASON-004).
    /// </summary>
    public sealed class SeasonNightGlowController : MonoBehaviour
    {
        public static readonly int NightWeightShaderId = Shader.PropertyToID("_DorogomilovoNightWeight");
        static readonly int EmissionColorId = Shader.PropertyToID("_EmissionColor");
        static readonly int EmissionMapId = Shader.PropertyToID("_EmissionMap");
        static readonly int BaseMapId = Shader.PropertyToID("_BaseMap");

        public Light mainDirectionalLight;
        public ReflectionProbe[] reflectionProbes;
        public bool startInEvening;

        bool isEvening;
        bool initialized;

        Color daySunColor = Color.white;
        float daySunIntensity = 1.25f;
        Color dayAmbientSky = new Color(0.65f, 0.72f, 0.85f);
        Color dayAmbientEquator = new Color(0.55f, 0.56f, 0.57f);
        Color dayAmbientGround = new Color(0.30f, 0.29f, 0.27f);
        Color dayFogColor = new Color(0.67f, 0.75f, 0.82f);
        float dayFogDensity = 0.0008f;

        struct EmissiveEntry
        {
            public Material material;
            public Color eveningEmission;
            public Color originalEmission;
            public Texture originalEmissionMap;
            public bool useBaseMapAsEmission;
            public bool originallyEnabled;
        }

        readonly List<EmissiveEntry> emissiveEntries = new List<EmissiveEntry>();

        static readonly (string token, Color color, bool useBaseMap)[] EveningMaterialTargets =
        {
            ("Frieze Interier Salon", new Color(2.4f, 2.45f, 2.55f), true),
            ("Storefront Glass", new Color(0.85f, 0.78f, 0.62f), false),
            ("Baxter Dark Panel", new Color(1.85f, 1.82f, 1.75f), true),
            ("Corner Lightbox", new Color(1.55f, 1.75f, 2.25f), true),
            ("Roofline LED", new Color(2.60f, 2.05f, 1.15f), false),
            ("Wicket Backlit Keypad", new Color(0.45f, 1.45f, 2.20f), false),
            ("Park Lamp Globes", new Color(2.35f, 2.15f, 1.75f), false),
            ("Bridge Hedge Green LED", new Color(0.30f, 2.40f, 0.75f), false),
            ("Radisson Canopy Light", new Color(2.20f, 1.85f, 1.25f), false),
            ("Christmas Tree Gold Lights", new Color(2.60f, 2.05f, 0.65f), false),
        };

        public bool IsEvening => isEvening;

        void Start()
        {
            CaptureInitialState();
            bool cliEvening = Array.IndexOf(Environment.GetCommandLineArgs(), "-time=evening") >= 0;
            ApplyEveningState(startInEvening || cliEvening);
        }

        void Update()
        {
            if (Input.GetKeyDown(KeyCode.F10))
            {
                ApplyEveningState(!isEvening);
            }
        }

        void OnDestroy()
        {
            Shader.SetGlobalFloat(NightWeightShaderId, 0f);
            RestoreEmissiveMaterials();
        }

        public void CaptureInitialState()
        {
            if (initialized) return;
            if (!mainDirectionalLight) mainDirectionalLight = RenderSettings.sun;
            if (mainDirectionalLight)
            {
                daySunColor = mainDirectionalLight.color;
                daySunIntensity = mainDirectionalLight.intensity;
            }
            dayAmbientSky = RenderSettings.ambientSkyColor;
            dayAmbientEquator = RenderSettings.ambientEquatorColor;
            dayAmbientGround = RenderSettings.ambientGroundColor;
            dayFogColor = RenderSettings.fogColor;
            dayFogDensity = RenderSettings.fogDensity;

            if (reflectionProbes == null || reflectionProbes.Length == 0)
                reflectionProbes = FindObjectsByType<ReflectionProbe>(FindObjectsSortMode.None);

            CollectEmissiveMaterials();
            initialized = true;
        }

        void CollectEmissiveMaterials()
        {
            emissiveEntries.Clear();
            var seen = new HashSet<Material>();
            var renderers = FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None);
            foreach (var r in renderers)
            {
                if (!r) continue;
                var mats = Application.isPlaying ? r.materials : r.sharedMaterials;
                if (mats == null) continue;
                foreach (var mat in mats)
                {
                    if (!mat || !seen.Add(mat)) continue;
                    string normName = mat.name.Replace('_', ' ');
                    foreach (var target in EveningMaterialTargets)
                    {
                        if (normName.IndexOf(target.token, StringComparison.OrdinalIgnoreCase) >= 0)
                        {
                            emissiveEntries.Add(new EmissiveEntry
                            {
                                material = mat,
                                eveningEmission = target.color,
                                originalEmission = mat.HasProperty(EmissionColorId) ? mat.GetColor(EmissionColorId) : Color.black,
                                originalEmissionMap = mat.HasProperty(EmissionMapId) ? mat.GetTexture(EmissionMapId) : null,
                                useBaseMapAsEmission = target.useBaseMap,
                                originallyEnabled = mat.IsKeywordEnabled("_EMISSION")
                            });
                            break;
                        }
                    }
                }
            }
        }

        void RestoreEmissiveMaterials()
        {
            foreach (var entry in emissiveEntries)
            {
                if (!entry.material) continue;
                if (entry.material.HasProperty(EmissionColorId))
                    entry.material.SetColor(EmissionColorId, entry.originalEmission);
                if (entry.material.HasProperty(EmissionMapId))
                    entry.material.SetTexture(EmissionMapId, entry.originalEmissionMap);
                if (entry.originallyEnabled) entry.material.EnableKeyword("_EMISSION");
                else entry.material.DisableKeyword("_EMISSION");
            }
        }

        public void ApplyEveningState(bool evening)
        {
            CaptureInitialState();
            isEvening = evening;
            Shader.SetGlobalFloat(NightWeightShaderId, evening ? 1f : 0f);

            if (mainDirectionalLight)
            {
                mainDirectionalLight.color = evening ? new Color(0.55f, 0.62f, 0.78f) : daySunColor;
                mainDirectionalLight.intensity = evening ? 0.24f : daySunIntensity;
            }

            if (evening)
            {
                RenderSettings.ambientSkyColor = new Color(0.16f, 0.17f, 0.21f);
                RenderSettings.ambientEquatorColor = new Color(0.18f, 0.16f, 0.15f);
                RenderSettings.ambientGroundColor = new Color(0.10f, 0.09f, 0.08f);
                RenderSettings.fogColor = new Color(0.16f, 0.16f, 0.18f);
                RenderSettings.fogDensity = 0.0022f;
            }
            else
            {
                RenderSettings.ambientSkyColor = dayAmbientSky;
                RenderSettings.ambientEquatorColor = dayAmbientEquator;
                RenderSettings.ambientGroundColor = dayAmbientGround;
                RenderSettings.fogColor = dayFogColor;
                RenderSettings.fogDensity = dayFogDensity;
            }

            foreach (var entry in emissiveEntries)
            {
                if (!entry.material) continue;
                if (evening)
                {
                    entry.material.EnableKeyword("_EMISSION");
                    if (entry.useBaseMapAsEmission && entry.material.HasProperty(EmissionMapId) && entry.material.HasProperty(BaseMapId))
                        entry.material.SetTexture(EmissionMapId, entry.material.GetTexture(BaseMapId));
                    if (entry.material.HasProperty(EmissionColorId))
                        entry.material.SetColor(EmissionColorId, entry.eveningEmission);
                }
                else
                {
                    if (entry.material.HasProperty(EmissionColorId))
                        entry.material.SetColor(EmissionColorId, entry.originalEmission);
                    if (entry.material.HasProperty(EmissionMapId))
                        entry.material.SetTexture(EmissionMapId, entry.originalEmissionMap);
                    if (entry.originallyEnabled) entry.material.EnableKeyword("_EMISSION");
                    else entry.material.DisableKeyword("_EMISSION");
                }
            }

            if (reflectionProbes != null)
            {
                foreach (var probe in reflectionProbes)
                {
                    if (!probe) continue;
                    probe.backgroundColor = evening ? new Color(0.15f, 0.15f, 0.18f) : new Color(0.58f, 0.68f, 0.80f);
                    probe.intensity = evening ? 0.85f : 1.0f;
                    probe.RenderProbe();
                }
            }

            DynamicGI.UpdateEnvironment();
        }
    }
}
