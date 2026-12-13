using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Dorogomilovo
{
    /// <summary>
    /// SEASON-002 (ADR-0002): Runtime season controller.
    /// Defaults to Winter_Day (January 2026), cycles Winter -> Spring -> Summer on F9 (or CLI -season=...),
    /// toggles Season_Summer_Foliage / Season_Winter_Snow nodes without touching Static Batching or colliders,
    /// swaps seasonal textures/tints via runtime material instances (never dirtying .mat assets on disk),
    /// and coordinates cleanly with SeasonNightGlowController (F10 Day <-> Evening).
    /// </summary>
    public sealed class SeasonController : MonoBehaviour
    {
        static readonly int BaseMapId = Shader.PropertyToID("_BaseMap");
        static readonly int BaseColorId = Shader.PropertyToID("_BaseColor");
        static readonly int SmoothnessId = Shader.PropertyToID("_Smoothness");
        static readonly int WinterWeightId = Shader.PropertyToID("_DorogomilovoWinterWeight");
        static readonly int WetnessId = Shader.PropertyToID("_DorogomilovoWetness");
        static readonly int WindStrengthId = Shader.PropertyToID("_DorogomilovoWindStrength");
        static readonly int FogHorizonColorId = Shader.PropertyToID("_DorogomilovoFogHorizonColor");
        static readonly int FogRiverColorId = Shader.PropertyToID("_DorogomilovoFogRiverColor");
        static readonly int FogParamsId = Shader.PropertyToID("_DorogomilovoFogParams");

        public SeasonKind defaultSeason = SeasonKind.Winter;
        public Light mainDirectionalLight;
        public Material overcastSkyMaterial;
        public SeasonNightGlowController nightGlowController;
        public Volume postProcessVolume;
        public ParticleSystem winterSnowfallParticles;
        public ParticleSystem winterSpindriftParticles;
        public ParticleSystem springDrizzleParticles;
        public ParticleSystem boilerSteamParticles;
        public GameObject entranceWarmLightsRoot;
        public GameObject entranceLightPoolsRoot;

        public Texture2D winterSnowCover;
        public Texture2D winterAsphaltSlush;
        public Texture2D winterPavingDusted;
        public Texture2D springGrassThaw;
        public Texture2D springAsphaltWet;

        public bool showSeasonHud = true;

        SeasonKind currentSeason = SeasonKind.Winter;
        bool initialized;
        Material originalSkybox;

        readonly List<GameObject> summerFoliageNodes = new List<GameObject>();
        readonly List<GameObject> winterSnowNodes = new List<GameObject>();

        enum MaterialSeasonCategory
        {
            None,
            GrassOrSoil,
            Asphalt,
            PavingOrSteps,
            RoofOrCanopy,
            BenchWood,
            EvergreenThuja,
        }

        struct SeasonalMaterialRecord
        {
            public Material material;
            public MaterialSeasonCategory category;
            public Texture originalBaseMap;
            public Color originalBaseColor;
            public float originalSmoothness;
            public bool hasBaseMap;
            public bool hasBaseColor;
            public bool hasSmoothness;
        }

        readonly List<SeasonalMaterialRecord> materialRecords = new List<SeasonalMaterialRecord>();
        GUIStyle hudStyle;

        public SeasonKind CurrentSeason => currentSeason;
        public int SummerNodeCount => summerFoliageNodes.Count;
        public int WinterNodeCount => winterSnowNodes.Count;
        public int TrackedMaterialCount => materialRecords.Count;
        public int SummerNodesActiveCount
        {
            get
            {
                int c = 0;
                for (int i = 0; i < summerFoliageNodes.Count; i++)
                    if (summerFoliageNodes[i] && summerFoliageNodes[i].activeInHierarchy) c++;
                return c;
            }
        }
        public int WinterNodesActiveCount
        {
            get
            {
                int c = 0;
                for (int i = 0; i < winterSnowNodes.Count; i++)
                    if (winterSnowNodes[i] && winterSnowNodes[i].activeInHierarchy) c++;
                return c;
            }
        }

        static readonly string[] ExcludedTokens =
        {
            "Dark Steel Trim",
            "Gate Housing Frame",
            "Cast Iron Manhole",
            "Frieze",
            "Soffit",
            "Canopy Light",
            "Roofline LED",
            "WindowNightEmission",
            "Winter Fresh Snow",
            "Winter Packed Drift",
            "Brick",
            "Plinth",
            "Wall",
            "Facade",
            "Plaster",
            "Border",
            "Curb",
            "Lamp",
            "Deflector",
            "Flashing",
            "Vents",
            "North Ramp Metal",
        };

        void Start()
        {
            InitializeIfNeeded();
            SeasonKind startSeason = ParseCliSeason(defaultSeason);
            ApplySeason(startSeason);
        }

        void Update()
        {
            if (Input.GetKeyDown(KeyCode.F9))
            {
                SeasonKind next = (SeasonKind)(((int)currentSeason + 1) % 3);
                ApplySeason(next);
            }
        }

        void OnDestroy()
        {
            RestoreOriginalMaterials();
        }

        void OnGUI()
        {
            if (!showSeasonHud) return;
            if (hudStyle == null)
            {
                hudStyle = new GUIStyle(GUI.skin.box)
                {
                    fontSize = 14,
                    alignment = TextAnchor.MiddleLeft,
                    padding = new RectOffset(10, 10, 5, 5),
                };
                hudStyle.normal.textColor = new Color(0.95f, 0.97f, 1f, 0.95f);
            }
            var profile = SeasonProfileData.CreateDefault(currentSeason);
            bool evening = nightGlowController && nightGlowController.IsEvening;
            string tod = evening ? "ВЕЧЕР" : "ДЕНЬ";
            string text = $"{profile.hudDateLabel} · {profile.hudSeasonLabel} · {tod}   [F9 Сезон | F10 Вечер]";
            GUI.Box(new Rect(14f, 14f, 430f, 30f), text, hudStyle);
        }

        static SeasonKind ParseCliSeason(SeasonKind fallback)
        {
            foreach (var arg in Environment.GetCommandLineArgs())
            {
                if (string.Equals(arg, "-season=winter", StringComparison.OrdinalIgnoreCase)) return SeasonKind.Winter;
                if (string.Equals(arg, "-season=spring", StringComparison.OrdinalIgnoreCase)) return SeasonKind.Spring;
                if (string.Equals(arg, "-season=summer", StringComparison.OrdinalIgnoreCase)) return SeasonKind.Summer;
            }
            return fallback;
        }

        public void InitializeIfNeeded()
        {
            if (initialized) return;
            if (!mainDirectionalLight) mainDirectionalLight = RenderSettings.sun;
            if (!nightGlowController) nightGlowController = FindFirstObjectByType<SeasonNightGlowController>();
            originalSkybox = RenderSettings.skybox;

            summerFoliageNodes.Clear();
            winterSnowNodes.Clear();
            materialRecords.Clear();

            var seenMats = new HashSet<Material>();
            var renderers = FindObjectsByType<MeshRenderer>(FindObjectsInactive.Include, FindObjectsSortMode.None);
            foreach (var r in renderers)
            {
                if (!r) continue;
                string n = r.gameObject.name;
                if (n.StartsWith("Season_Summer_Foliage", StringComparison.Ordinal))
                    summerFoliageNodes.Add(r.gameObject);
                else if (n.StartsWith("Season_Winter_Snow", StringComparison.Ordinal))
                    winterSnowNodes.Add(r.gameObject);

                // Play Mode uses runtime material instances so disk .mat assets stay 100% clean in git!
                var mats = Application.isPlaying ? r.materials : r.sharedMaterials;
                if (mats == null) continue;
                foreach (var mat in mats)
                {
                    if (!mat || !seenMats.Add(mat)) continue;
                    var cat = ClassifyMaterial(mat.name);
                    if (cat == MaterialSeasonCategory.None) continue;
                    materialRecords.Add(new SeasonalMaterialRecord
                    {
                        material = mat,
                        category = cat,
                        hasBaseMap = mat.HasProperty(BaseMapId),
                        hasBaseColor = mat.HasProperty(BaseColorId),
                        hasSmoothness = mat.HasProperty(SmoothnessId),
                        originalBaseMap = mat.HasProperty(BaseMapId) ? mat.GetTexture(BaseMapId) : null,
                        originalBaseColor = mat.HasProperty(BaseColorId) ? mat.GetColor(BaseColorId) : Color.white,
                        originalSmoothness = mat.HasProperty(SmoothnessId) ? mat.GetFloat(SmoothnessId) : 0.25f,
                    });
                }
            }
            initialized = true;
        }

        static MaterialSeasonCategory ClassifyMaterial(string rawName)
        {
            if (string.IsNullOrEmpty(rawName)) return MaterialSeasonCategory.None;
            // SPRINT 15 RETRO LESSON: Unity sanitizes material names with underscores!
            string norm = rawName.Replace('_', ' ');
            while (norm.Contains("  ")) norm = norm.Replace("  ", " ");

            foreach (var ex in ExcludedTokens)
            {
                if (norm.IndexOf(ex, StringComparison.OrdinalIgnoreCase) >= 0)
                    return MaterialSeasonCategory.None;
            }

            if (ContainsAny(norm, "Conical Thuja", "Evergreen Thuja"))
                return MaterialSeasonCategory.EvergreenThuja;
            if (ContainsAny(norm, "Grass", "Lawn", "Natural Sand", "REF025 :: sand", "REF025   sand", "Soil", "Rubber Surface", "Burgundy rubber", "Ground"))
                return MaterialSeasonCategory.GrassOrSoil;
            if (ContainsAny(norm, "Asphalt"))
                return MaterialSeasonCategory.Asphalt;
            if (ContainsAny(norm, "Paving", "Footpath", "Paver", "Flagstone", "Portal Steps", "Parking Line White"))
                return MaterialSeasonCategory.PavingOrSteps;
            if (ContainsAny(norm, "Roof", "Canopy", "Polycarbonate", "Shingles", "Bitumen", "Ramp Concrete Cover"))
                return MaterialSeasonCategory.RoofOrCanopy;
            if (ContainsAny(norm, "Bench Timber", "Bench Wood", "Wood Slats"))
                return MaterialSeasonCategory.BenchWood;
            return MaterialSeasonCategory.None;
        }

        static bool ContainsAny(string hay, params string[] needles)
        {
            foreach (var n in needles)
                if (hay.IndexOf(n, StringComparison.OrdinalIgnoreCase) >= 0) return true;
            return false;
        }

        public void ApplySeason(SeasonKind season)
        {
            InitializeIfNeeded();
            currentSeason = season;

            bool showSummer = season != SeasonKind.Winter;
            bool showWinter = season == SeasonKind.Winter;
            bool showSpring = season == SeasonKind.Spring;
            var prof = SeasonProfileData.CreateDefault(season);

            Shader.SetGlobalFloat(WinterWeightId, prof.winterWeight);
            Shader.SetGlobalFloat(WetnessId, prof.wetness);
            Shader.SetGlobalFloat(WindStrengthId, prof.windStrength);

            foreach (var go in summerFoliageNodes)
                if (go) go.SetActive(showSummer);
            foreach (var go in winterSnowNodes)
                if (go) go.SetActive(showWinter);

            ToggleParticleSystem(winterSnowfallParticles, showWinter);
            ToggleParticleSystem(winterSpindriftParticles, showWinter);
            ToggleParticleSystem(springDrizzleParticles, showSpring);
            if (boilerSteamParticles)
            {
                bool showSteam = showWinter || showSpring;
                if (showSteam)
                {
                    var em = boilerSteamParticles.emission;
                    em.rateOverTime = showWinter ? 5.5f : 3.0f;
                    if (!boilerSteamParticles.isPlaying) boilerSteamParticles.Play();
                }
                else
                {
                    boilerSteamParticles.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
                }
            }

            ApplyMaterialsForSeason(season);
            ApplyAtmosphereForSeason(season);
        }

        static void ToggleParticleSystem(ParticleSystem ps, bool active)
        {
            if (!ps) return;
            if (active)
            {
                if (!ps.isPlaying) ps.Play();
            }
            else
            {
                ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            }
        }

        void ApplyMaterialsForSeason(SeasonKind season)
        {
            foreach (var rec in materialRecords)
            {
                if (!rec.material) continue;
                if (season == SeasonKind.Summer)
                {
                    if (rec.hasBaseMap) rec.material.SetTexture(BaseMapId, rec.originalBaseMap);
                    if (rec.hasBaseColor) rec.material.SetColor(BaseColorId, rec.originalBaseColor);
                    if (rec.hasSmoothness) rec.material.SetFloat(SmoothnessId, rec.originalSmoothness);
                    continue;
                }

                if (season == SeasonKind.Winter)
                {
                    switch (rec.category)
                    {
                        case MaterialSeasonCategory.GrassOrSoil:
                            if (rec.hasBaseMap && winterSnowCover) rec.material.SetTexture(BaseMapId, winterSnowCover);
                            if (rec.hasBaseColor) rec.material.SetColor(BaseColorId, new Color(0.93f, 0.95f, 0.99f, 1f));
                            if (rec.hasSmoothness) rec.material.SetFloat(SmoothnessId, 0.24f);
                            break;
                        case MaterialSeasonCategory.Asphalt:
                            if (rec.hasBaseMap && winterAsphaltSlush) rec.material.SetTexture(BaseMapId, winterAsphaltSlush);
                            if (rec.hasBaseColor) rec.material.SetColor(BaseColorId, new Color(0.84f, 0.87f, 0.92f, 1f));
                            // VIS-006: Inside/35MM physical roughness contrast (matte brick 0.15 vs damp slush asphalt 0.62)
                            if (rec.hasSmoothness) rec.material.SetFloat(SmoothnessId, 0.62f);
                            break;
                        case MaterialSeasonCategory.PavingOrSteps:
                            if (rec.hasBaseMap && winterPavingDusted) rec.material.SetTexture(BaseMapId, winterPavingDusted);
                            if (rec.hasBaseColor) rec.material.SetColor(BaseColorId, new Color(0.90f, 0.92f, 0.96f, 1f));
                            if (rec.hasSmoothness) rec.material.SetFloat(SmoothnessId, 0.30f);
                            break;
                        case MaterialSeasonCategory.RoofOrCanopy:
                            if (rec.hasBaseMap && winterSnowCover) rec.material.SetTexture(BaseMapId, winterSnowCover);
                            if (rec.hasBaseColor) rec.material.SetColor(BaseColorId, new Color(0.86f, 0.89f, 0.94f, 1f));
                            if (rec.hasSmoothness) rec.material.SetFloat(SmoothnessId, 0.22f);
                            break;
                        case MaterialSeasonCategory.BenchWood:
                            if (rec.hasBaseMap) rec.material.SetTexture(BaseMapId, rec.originalBaseMap);
                            if (rec.hasBaseColor) rec.material.SetColor(BaseColorId, Color.Lerp(rec.originalBaseColor, new Color(0.75f, 0.78f, 0.84f, 1f), 0.35f));
                            if (rec.hasSmoothness) rec.material.SetFloat(SmoothnessId, 0.30f);
                            break;
                        case MaterialSeasonCategory.EvergreenThuja:
                            if (rec.hasBaseMap) rec.material.SetTexture(BaseMapId, rec.originalBaseMap);
                            if (rec.hasBaseColor)
                            {
                                // QA-006: Desaturate & cool winter thuja foliage so it never glows summer-bright in January
                                float luma = rec.originalBaseColor.grayscale;
                                var desat = Color.Lerp(rec.originalBaseColor, new Color(luma, luma, luma, 1f), 0.55f);
                                rec.material.SetColor(BaseColorId, Color.Lerp(desat, new Color(0.20f, 0.25f, 0.23f, 1f), 0.50f));
                            }
                            if (rec.hasSmoothness) rec.material.SetFloat(SmoothnessId, 0.14f);
                            break;
                    }
                }
                else // Spring
                {
                    switch (rec.category)
                    {
                        case MaterialSeasonCategory.GrassOrSoil:
                            if (rec.hasBaseMap && springGrassThaw) rec.material.SetTexture(BaseMapId, springGrassThaw);
                            if (rec.hasBaseColor) rec.material.SetColor(BaseColorId, new Color(0.86f, 0.88f, 0.82f, 1f));
                            if (rec.hasSmoothness) rec.material.SetFloat(SmoothnessId, 0.36f);
                            break;
                        case MaterialSeasonCategory.Asphalt:
                            if (rec.hasBaseMap && springAsphaltWet) rec.material.SetTexture(BaseMapId, springAsphaltWet);
                            if (rec.hasBaseColor) rec.material.SetColor(BaseColorId, new Color(0.76f, 0.78f, 0.82f, 1f));
                            if (rec.hasSmoothness) rec.material.SetFloat(SmoothnessId, 0.72f);
                            break;
                        default:
                            if (rec.hasBaseMap) rec.material.SetTexture(BaseMapId, rec.originalBaseMap);
                            if (rec.hasBaseColor) rec.material.SetColor(BaseColorId, rec.originalBaseColor);
                            if (rec.hasSmoothness) rec.material.SetFloat(SmoothnessId, Mathf.Max(rec.originalSmoothness, 0.45f));
                            break;
                    }
                }
            }
        }

        public void ApplyAtmosphereForSeason(SeasonKind season)
        {
            var prof = SeasonProfileData.CreateDefault(season);
            Material activeSky = (prof.useOvercastSky && overcastSkyMaterial) ? overcastSkyMaterial : originalSkybox;

            // Update Day baseline inside nightGlowController so F10 Evening <-> Day always returns to active season!
            if (nightGlowController)
            {
                nightGlowController.SetDayBaseline(
                    prof.sunColor, prof.sunIntensity, prof.shadowStrength,
                    prof.ambientSky, prof.ambientEquator, prof.ambientGround,
                    prof.fogColor, prof.fogDensity, activeSky
                );
                if (nightGlowController.IsEvening)
                {
                    nightGlowController.ApplyEveningState(true);
                    ApplyPostProcessLook(season, true);
                    ApplyEntranceWarmAccents(season, true);
                    return;
                }
            }

            if (mainDirectionalLight)
            {
                mainDirectionalLight.color = prof.sunColor;
                mainDirectionalLight.intensity = prof.sunIntensity;
                mainDirectionalLight.shadowStrength = prof.shadowStrength;
            }
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = prof.ambientSky;
            RenderSettings.ambientEquatorColor = prof.ambientEquator;
            RenderSettings.ambientGroundColor = prof.ambientGround;
            RenderSettings.fog = true;
            RenderSettings.fogColor = prof.fogColor;
            RenderSettings.fogMode = FogMode.ExponentialSquared;
            RenderSettings.fogDensity = prof.fogDensity;
            RenderSettings.skybox = activeSky;

            // VIS-005 + VIS-007: Synchronize global horizon & river height-mist fog 1:1 with skybox
            Shader.SetGlobalColor(FogHorizonColorId, new Color(prof.fogColor.r, prof.fogColor.g, prof.fogColor.b, 1f));
            Shader.SetGlobalColor(FogRiverColorId, new Color(prof.riverFogColor.r, prof.riverFogColor.g, prof.riverFogColor.b, 1f));
            Shader.SetGlobalVector(FogParamsId, new Vector4(2.0f, 0.085f, prof.heightFogDensity, 1.0f));

            ApplyPostProcessLook(season, false);
            ApplyEntranceWarmAccents(season, false);
            if (nightGlowController) nightGlowController.RefreshReflectionProbes(season, false);
            DynamicGI.UpdateEnvironment();
        }

        public void ApplyEntranceWarmAccents(SeasonKind season, bool isEvening)
        {
            bool enable = (season == SeasonKind.Winter) || isEvening;
            if (entranceWarmLightsRoot)
            {
                entranceWarmLightsRoot.SetActive(enable);
                if (enable)
                {
                    var lights = entranceWarmLightsRoot.GetComponentsInChildren<Light>(true);
                    float intensity = isEvening ? ((gameObject.scene.name == "Sprint29Seats" || gameObject.scene.name == "Sprint30Yard") ? 2.6f : 8.8f) : 3.2f;
                    float range = isEvening ? 9.0f : 5.5f;
                    foreach (var l in lights)
                    {
                        if (!l) continue;
                        l.intensity = intensity;
                        l.range = range;
                    }
                }
            }
            if (entranceLightPoolsRoot)
            {
                entranceLightPoolsRoot.SetActive(enable);
            }
        }

        public void ApplyPostProcessLook(SeasonKind season, bool isEvening)
        {
            var vol = postProcessVolume ? postProcessVolume : (nightGlowController ? nightGlowController.postProcessVolume : null);
            if (!vol) return;
            // In Play Mode use runtime profile instance so disk .asset stays 100% clean; in Editor QA use sharedProfile
            var profile = Application.isPlaying ? vol.profile : vol.sharedProfile;
            if (!profile) return;

            if (profile.TryGet<Tonemapping>(out var tone))
            {
                tone.mode.overrideState = true;
                tone.mode.value = TonemappingMode.ACES;
            }
            if (profile.TryGet<ColorAdjustments>(out var ca))
            {
                ca.postExposure.overrideState = true;
                ca.contrast.overrideState = true;
                ca.saturation.overrideState = true;
                ca.colorFilter.overrideState = true;
                if (isEvening)
                {
                    ca.postExposure.value = 0.06f;
                    ca.contrast.value = 11f;
                    ca.saturation.value = -8f;
                    ca.colorFilter.value = new Color(0.98f, 0.96f, 1.00f);
                }
                else if (season == SeasonKind.Winter)
                {
                    ca.postExposure.value = 0.18f;
                    ca.contrast.value = 8f;
                    ca.saturation.value = -13f;
                    ca.colorFilter.value = new Color(0.97f, 0.99f, 1.02f);
                }
                else if (season == SeasonKind.Spring)
                {
                    ca.postExposure.value = 0.12f;
                    ca.contrast.value = 6f;
                    ca.saturation.value = -6f;
                    ca.colorFilter.value = new Color(1.00f, 1.00f, 0.99f);
                }
                else
                {
                    ca.postExposure.value = 0.10f;
                    ca.contrast.value = 5f;
                    ca.saturation.value = 2f;
                    ca.colorFilter.value = new Color(1.01f, 1.00f, 0.98f);
                }
            }
            if (profile.TryGet<Vignette>(out var vig))
            {
                vig.intensity.overrideState = true;
                vig.smoothness.overrideState = true;
                vig.color.overrideState = true;
                vig.intensity.value = isEvening ? 0.24f : 0.20f;
                vig.smoothness.value = 0.45f;
                vig.color.value = new Color(0.04f, 0.05f, 0.07f);
            }
            if (profile.TryGet<FilmGrain>(out var grain))
            {
                grain.type.overrideState = true;
                grain.intensity.overrideState = true;
                grain.response.overrideState = true;
                grain.type.value = FilmGrainLookup.Thin1;
                grain.intensity.value = isEvening ? 0.15f : 0.12f;
                grain.response.value = 0.80f;
            }
            if (profile.TryGet<Bloom>(out var bloom))
            {
                bloom.threshold.overrideState = true;
                bloom.intensity.overrideState = true;
                bloom.scatter.overrideState = true;
                bloom.highQualityFiltering.overrideState = true;
                bloom.highQualityFiltering.value = true;
                bloom.threshold.value = isEvening ? 0.95f : 1.05f;
                bloom.intensity.value = isEvening ? 0.28f : 0.14f;
                bloom.scatter.value = 0.68f;
            }
            if (profile.TryGet<LiftGammaGain>(out var lgg))
            {
                // VIS-009: Filmic toe lift eliminates digital crushed blacks on evening asphalt & dark facades
                lgg.lift.overrideState = true;
                lgg.lift.value = isEvening
                    ? new Vector4(0.015f, 0.018f, 0.028f, 0.022f)
                    : new Vector4(0.008f, 0.010f, 0.015f, 0.010f);
            }
        }

        public void RestoreOriginalMaterials()
        {
            foreach (var rec in materialRecords)
            {
                if (!rec.material) continue;
                if (rec.hasBaseMap) rec.material.SetTexture(BaseMapId, rec.originalBaseMap);
                if (rec.hasBaseColor) rec.material.SetColor(BaseColorId, rec.originalBaseColor);
                if (rec.hasSmoothness) rec.material.SetFloat(SmoothnessId, rec.originalSmoothness);
            }
            RenderSettings.skybox = originalSkybox;
        }

        public List<string> FindUnsafeWallOrFixtureSnowMaterials()
        {
            InitializeIfNeeded();
            var bad = new List<string>();
            string[] forbidden = { "Brick", "Plinth", "Wall", "Facade", "Plaster", "Border", "Curb", "Lamp", "Deflector", "Flashing", "Vents" };
            foreach (var rec in materialRecords)
            {
                if (!rec.material) continue;
                if (rec.category != MaterialSeasonCategory.GrassOrSoil && rec.category != MaterialSeasonCategory.RoofOrCanopy)
                    continue;
                string norm = rec.material.name.Replace('_', ' ');
                foreach (var tok in forbidden)
                {
                    if (norm.IndexOf(tok, StringComparison.OrdinalIgnoreCase) >= 0)
                    {
                        bad.Add($"{rec.material.name} ({rec.category})");
                        break;
                    }
                }
            }
            return bad;
        }
    }
}
