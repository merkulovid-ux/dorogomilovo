using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Dorogomilovo
{
    /// <summary>
    /// SEASON-004 + SEASON-005 (Sprint 15-16): Controls TimeOfDayProfile_Evening via F10 (or -time=evening CLI):
    /// selective window emission (~28% 2800K + ~7% 5000K without breaking Static Batching), storefront/signage/
    /// roofline/keypad/esplanade/bridge/Radisson/clock-face emission, 8 local URP Point Lights, URP Bloom Volume,
    /// warm-grey urban evening overcast sky/fog, and Day <-> Evening ReflectionProbes + DynamicGI.
    /// </summary>
    public sealed class SeasonNightGlowController : MonoBehaviour
    {
        public static readonly int NightWeightShaderId = Shader.PropertyToID("_DorogomilovoNightWeight");
        static readonly int EmissionColorId = Shader.PropertyToID("_EmissionColor");
        static readonly int EmissionMapId = Shader.PropertyToID("_EmissionMap");
        static readonly int BaseMapId = Shader.PropertyToID("_BaseMap");

        public Light mainDirectionalLight;
        public ReflectionProbe[] reflectionProbes;
        public GameObject eveningLightsRoot;
        public Material courtyardLampEveningGlass;
        Material entry5Diffuser;
        public Volume postProcessVolume;
        public SeasonController seasonController;
        public bool startInEvening;

        bool isEvening;
        bool initialized;

        Color daySunColor = Color.white;
        float daySunIntensity = 1.25f;
        float dayShadowStrength = 0.80f;
        Color dayAmbientSky = new Color(0.65f, 0.72f, 0.85f);
        Color dayAmbientEquator = new Color(0.55f, 0.56f, 0.57f);
        Color dayAmbientGround = new Color(0.30f, 0.29f, 0.27f);
        Color dayFogColor = new Color(0.67f, 0.75f, 0.82f);
        float dayFogDensity = 0.0008f;
        Material daySkybox;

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
        readonly List<(MeshRenderer renderer, Material[] day, Material[] evening)> courtyardGlass =
            new List<(MeshRenderer, Material[], Material[])>();

        static readonly (string token, Color color, bool useBaseMap)[] EveningMaterialTargets =
        {
            ("Frieze Interier Salon", new Color(2.8f, 2.85f, 2.95f), true),
            ("Storefront Glass", new Color(0.95f, 0.86f, 0.68f), false),
            ("Baxter Dark Panel", new Color(2.25f, 2.20f, 2.10f), true),
            ("Corner Lightbox", new Color(1.65f, 1.90f, 2.55f), true),
            ("Roofline LED", new Color(2.90f, 2.25f, 1.25f), false),
            ("Wicket Backlit Keypad", new Color(0.55f, 1.65f, 2.50f), false),
            ("Park Lamp Globes", new Color(2.90f, 2.60f, 2.00f), false),
            ("Bridge Hedge Green LED", new Color(0.35f, 3.00f, 0.85f), false),
            ("Radisson Canopy Light", new Color(2.60f, 2.15f, 1.45f), false),
            ("Christmas Tree Gold Lights", new Color(3.00f, 2.35f, 0.75f), false),
            // SEASON-004: 4 verified Moscow urban evening accents (202922 / 202434)
            ("Bridge Green Vault LED", new Color(0.45f, 2.45f, 0.82f), false),
            ("Bridge White Roofline LED", new Color(2.60f, 2.70f, 2.85f), false),
            ("Radisson Purple Arch LED", new Color(1.95f, 0.85f, 2.60f), false),
            ("Radisson Gold Dome LED", new Color(2.65f, 1.95f, 0.68f), false),
            ("Kievsky Clock Face LED", new Color(2.60f, 2.35f, 1.65f), false),
        };

        public bool IsEvening => isEvening;
        public int EmissiveMaterialCount => emissiveEntries.Count;

        void Start()
        {
            // LIGHT-026: retain the cheapest mesh through the 74 m courtyard sightline.
            var lamp = GameObject.Find("CC0 :: StreetLamp Courtyard 01");
            if (lamp && lamp.TryGetComponent<LODGroup>(out var group) && group.lodCount == 3)
            {
                var levels = group.GetLODs();
                levels[2].screenRelativeTransitionHeight = Mathf.Min(0.012f, levels[2].screenRelativeTransitionHeight);
                group.SetLODs(levels);
            }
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
            ApplyCourtyardGlass(false);
            if (entry5Diffuser) Destroy(entry5Diffuser);
        }

        public void SetDayBaseline(
            Color sunCol, float sunInt, float shadowStr,
            Color ambSky, Color ambEq, Color ambGrd,
            Color fogCol, float fogDens, Material sky)
        {
            daySunColor = sunCol;
            daySunIntensity = sunInt;
            dayShadowStrength = shadowStr;
            dayAmbientSky = ambSky;
            dayAmbientEquator = ambEq;
            dayAmbientGround = ambGrd;
            dayFogColor = fogCol;
            dayFogDensity = fogDens;
            daySkybox = sky;
        }

        public void CaptureInitialState()
        {
            if (initialized) return;
            if (!mainDirectionalLight) mainDirectionalLight = RenderSettings.sun;
            if (mainDirectionalLight)
            {
                daySunColor = mainDirectionalLight.color;
                daySunIntensity = mainDirectionalLight.intensity;
                dayShadowStrength = mainDirectionalLight.shadowStrength;
            }
            dayAmbientSky = RenderSettings.ambientSkyColor;
            dayAmbientEquator = RenderSettings.ambientEquatorColor;
            dayAmbientGround = RenderSettings.ambientGroundColor;
            dayFogColor = RenderSettings.fogColor;
            dayFogDensity = RenderSettings.fogDensity;
            daySkybox = RenderSettings.skybox;

            if (reflectionProbes == null || reflectionProbes.Length == 0)
                reflectionProbes = FindObjectsByType<ReflectionProbe>(FindObjectsSortMode.None);

            AlignEntry5Light();
            CollectEmissiveMaterials();
            initialized = true;
        }

        void AlignEntry5Light()
        {
            if (!eveningLightsRoot) return;
            var entranceLight = eveningLightsRoot.transform.Find("EveningLight — Entry5 Warm");
            if (!entranceLight) return;
            foreach (var renderer in FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None))
            {
                if (renderer.name != "V41 :: Entry5 lamp frosted face.001") continue;
                entranceLight.position = renderer.bounds.center - Vector3.up * 0.12f;
                if (entranceLight.TryGetComponent<Light>(out var light))
                {
                    light.intensity = (gameObject.scene.name == "Sprint29Seats" || gameObject.scene.name == "Sprint30Yard") ? .75f : 4f;
                    light.range = 6f;
                    // The generic pool sits at 0.04 m, below the E5 landing (0.1459 m).
                    // Keep the daytime scene intact and reuse the authored soft mask.
                    if (Application.isPlaying && !eveningLightsRoot.transform.Find("E5 Threshold"))
                    {
                        foreach (var source in FindObjectsByType<MeshRenderer>(FindObjectsInactive.Include, FindObjectsSortMode.None))
                        {
                            if (source.name != "EntranceLightPool_2" || !source.sharedMaterial) continue;
                            var pool = Instantiate(source, eveningLightsRoot.transform);
                            pool.name = "E5 Threshold";
                            var center = renderer.bounds.center + new Vector3(1.05f, 0f, -.61f);
                            center.y = .154f;
                            pool.transform.position = center;
                            pool.transform.rotation = Quaternion.Euler(90f, -60f, 0f);
                            pool.transform.localScale = new Vector3(3.6f, 2.55f, 1f);
                            break;
                        }
                    }
                }
                return;
            }
        }

        void CollectEmissiveMaterials()
        {
            emissiveEntries.Clear();
            courtyardGlass.Clear();
            var seen = new HashSet<Material>();
            var renderers = FindObjectsByType<MeshRenderer>(FindObjectsInactive.Include, FindObjectsSortMode.None);
            var courtyardLamp = Application.isPlaying || courtyardLampEveningGlass
                ? GameObject.Find("CC0 :: StreetLamp Courtyard 01") : null;
            foreach (var r in renderers)
            {
                if (!r) continue;
                var mats = Application.isPlaying ? r.materials : r.sharedMaterials;
                if (mats == null) continue;
                bool isCourtyardLamp = r.name=="S30 Park lamp" || r.name=="S30 Podium30" || r.name.StartsWith("S30 River30",StringComparison.Ordinal) || (courtyardLamp && r.transform.IsChildOf(courtyardLamp.transform)) ||
                    (r.name.StartsWith("Utility28 LOD", StringComparison.Ordinal) && r.transform.parent &&
                     r.transform.parent.name.StartsWith("CC0 :: StreetLamp Courtyard ", StringComparison.Ordinal));
                if (Application.isPlaying && courtyardLampEveningGlass &&
                    (r.name == "V41 :: Entry5 lamp frosted face.001" || ((gameObject.scene.name == "Sprint29Seats" || gameObject.scene.name == "Sprint30Yard") && r.name.EndsWith(" :: Entry5 lamp frosted face.001", StringComparison.Ordinal))) && mats.Length == 1)
                {
                    if (!entry5Diffuser)
                    {
                        entry5Diffuser = new Material(courtyardLampEveningGlass) { name = "E5 lit diffuser" };
                        entry5Diffuser.SetColor("_BaseColor", new Color(2.4f, 1.95f, 1.35f));
                    }
                    courtyardGlass.Add((r, mats, new[] { entry5Diffuser }));
                    continue;
                }
                if (isCourtyardLamp && courtyardLampEveningGlass)
                {
                    int slot = Array.FindIndex(mats, IsCourtyardLampGlass);
                    if (slot >= 0)
                    {
                        var evening = (Material[])mats.Clone();
                        evening[slot] = courtyardLampEveningGlass;
                        courtyardGlass.Add((r, mats, evening));
                    }
                }
                foreach (var mat in mats)
                {
                    if (!mat || !seen.Add(mat)) continue;
                    if (Application.isPlaying && r.name == "V41 :: Entry5 lamp frosted face.001")
                    {
                        RegisterEmissive(mat, new Color(2.60f, 1.90f, 1.15f), false);
                        continue;
                    }
                    if (Application.isPlaying && isCourtyardLamp &&
                        mat.name.StartsWith("street_lamp_01_bulb", StringComparison.Ordinal))
                    {
                        RegisterEmissive(mat, new Color(2.30f, 1.75f, 1.05f), false);
                        continue;
                    }
                    if (isCourtyardLamp && IsCourtyardLampGlass(mat))
                    {
                        if (!courtyardLampEveningGlass)
                            RegisterEmissive(mat, new Color(1.45f, 1.10f, 0.68f), false);
                        continue;
                    }
                    string normName = mat.name.Replace('_', ' ');
                    while (normName.Contains("  ")) normName = normName.Replace("  ", " ");
                    foreach (var target in EveningMaterialTargets)
                    {
                        if (normName.IndexOf(target.token, StringComparison.OrdinalIgnoreCase) >= 0)
                        {
                            RegisterEmissive(mat, target.color, target.useBaseMap);
                            break;
                        }
                    }
                }
            }
        }

        static bool IsCourtyardLampGlass(Material material) =>
            material && material.name.StartsWith("street_lamp_01_glass", StringComparison.Ordinal);

        void ApplyCourtyardGlass(bool evening)
        {
            foreach (var entry in courtyardGlass)
                if (entry.renderer)
                    entry.renderer.sharedMaterials = evening ? entry.evening : entry.day;
        }

        void RegisterEmissive(Material material, Color color, bool useBaseMap)
        {
            if (!material.HasProperty(EmissionColorId)) return;
            emissiveEntries.Add(new EmissiveEntry
            {
                material = material,
                eveningEmission = color,
                originalEmission = material.GetColor(EmissionColorId),
                originalEmissionMap = material.HasProperty(EmissionMapId) ? material.GetTexture(EmissionMapId) : null,
                useBaseMapAsEmission = useBaseMap,
                originallyEnabled = material.IsKeywordEnabled("_EMISSION")
            });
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

            if (eveningLightsRoot)
                eveningLightsRoot.SetActive(evening);
            ApplyCourtyardGlass(evening);

            // VIS-009: Bloom & LiftGammaGain are managed centrally by SeasonController.ApplyPostProcessLook (no double overwrite!)

            if (mainDirectionalLight)
            {
                mainDirectionalLight.color = evening ? new Color(0.54f, 0.58f, 0.72f) : daySunColor;
                mainDirectionalLight.intensity = evening ? 0.22f : daySunIntensity;
                mainDirectionalLight.shadowStrength = evening ? 0.30f : dayShadowStrength;
            }

            if (evening)
            {
                // Warm-grey Moscow urban overcast glow (never pitch-black sky, 202922 / 182941)
                var eveFog = new Color(0.20f, 0.18f, 0.20f);
                RenderSettings.ambientSkyColor = new Color(0.20f, 0.19f, 0.21f);
                RenderSettings.ambientEquatorColor = new Color(0.22f, 0.19f, 0.17f);
                RenderSettings.ambientGroundColor = new Color(0.12f, 0.11f, 0.10f);
                RenderSettings.fogColor = eveFog;
                RenderSettings.fogDensity = 0.0046f;
                // VIS-005 + VIS-007: Keep AtmosphericOvercastSky active in evening (seamless horizon-to-fog stitch!)
                RenderSettings.skybox = daySkybox;
                Shader.SetGlobalColor("_DorogomilovoFogHorizonColor", new Color(eveFog.r, eveFog.g, eveFog.b, 1f));
                Shader.SetGlobalColor("_DorogomilovoFogRiverColor", new Color(0.17f, 0.18f, 0.22f, 1f));
                Shader.SetGlobalVector("_DorogomilovoFogParams", new Vector4(2.0f, 0.085f, 0.42f, 1.0f));
                if (Camera.main) Camera.main.backgroundColor = new Color(0.19f, 0.18f, 0.21f);
            }
            else
            {
                RenderSettings.ambientSkyColor = dayAmbientSky;
                RenderSettings.ambientEquatorColor = dayAmbientEquator;
                RenderSettings.ambientGroundColor = dayAmbientGround;
                RenderSettings.fogColor = dayFogColor;
                RenderSettings.fogDensity = dayFogDensity;
                RenderSettings.skybox = daySkybox;
                var curSeason = seasonController ? seasonController.CurrentSeason : SeasonKind.Winter;
                var prof = SeasonProfileData.CreateDefault(curSeason);
                Shader.SetGlobalColor("_DorogomilovoFogHorizonColor", new Color(dayFogColor.r, dayFogColor.g, dayFogColor.b, 1f));
                Shader.SetGlobalColor("_DorogomilovoFogRiverColor", new Color(prof.riverFogColor.r, prof.riverFogColor.g, prof.riverFogColor.b, 1f));
                Shader.SetGlobalVector("_DorogomilovoFogParams", new Vector4(2.0f, 0.085f, prof.heightFogDensity, 1.0f));
                if (Camera.main) Camera.main.backgroundColor = new Color(0.57f, 0.70f, 0.82f);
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

            var activeSeason = seasonController ? seasonController.CurrentSeason : SeasonKind.Winter;
            if (seasonController)
            {
                seasonController.ApplyPostProcessLook(activeSeason, evening);
                seasonController.ApplyEntranceWarmAccents(activeSeason, evening);
            }
            RefreshReflectionProbes(activeSeason, evening);
            DynamicGI.UpdateEnvironment();
        }

        public void RefreshReflectionProbes(SeasonKind season, bool evening)
        {
            if (reflectionProbes == null) return;
            Color bg;
            float baseIntensity;
            if (evening)
            {
                bg = new Color(0.18f, 0.17f, 0.20f);
                baseIntensity = 0.82f;
            }
            else if (season == SeasonKind.Spring)
            {
                bg = new Color(0.58f, 0.66f, 0.75f);
                baseIntensity = 1.12f;
            }
            else if (season == SeasonKind.Summer)
            {
                bg = new Color(0.56f, 0.70f, 0.84f);
                baseIntensity = 1.00f;
            }
            else
            {
                bg = new Color(0.64f, 0.70f, 0.78f);
                baseIntensity = 0.92f;
            }

            foreach (var probe in reflectionProbes)
            {
                if (!probe) continue;
                probe.timeSlicingMode = Application.isPlaying
                    ? ReflectionProbeTimeSlicingMode.IndividualFaces
                    : ReflectionProbeTimeSlicingMode.NoTimeSlicing;
                probe.backgroundColor = bg;
                bool isRiver = probe.name.IndexOf("River", StringComparison.OrdinalIgnoreCase) >= 0;
                probe.intensity = (evening && isRiver) ? 0.95f : baseIntensity;
                probe.RenderProbe();
            }
        }
    }
}
