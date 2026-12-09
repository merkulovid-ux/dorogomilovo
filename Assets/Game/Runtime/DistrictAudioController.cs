using System;
using UnityEngine;
using UnityEngine.Rendering;

namespace Dorogomilovo
{
    /// <summary>
    /// AUDIO-001 + BUG-001 (Sprint 20 Overhaul): Tactile, quiet, multi-variation procedural PCM audio layer
    /// for Berezhki.exe (zero paid assets, zero binary bloat, 100% batchmode-safe, zero raw white noise):
    /// - 9-second 3-pole low-pass + DC-blocked ambience crossfade (quiet courtyard <-> Berezhkovskaya embankment);
    /// - 6 organic 2-layer snow footstep variations (muffled low sole thump + band-passed Hanning-grain compaction,
    ///   0% raw unfiltered white noise, peak <= 0.34, ~4x quieter, anti-repeat + left/right foot alternation);
    /// - 3 variations each for asphalt, grass, and wood footsteps with realistic stride (1.95m walk / 2.35m run);
    /// - Spatial 3D SFX for InteractiveGate (sliding metal gate roll & wicket latch) and M hotkey mute/unmute.
    /// </summary>
    public sealed class DistrictAudioController : MonoBehaviour
    {
        public const float DefaultFootstepGainScale = 0.22f;

        public SeasonController seasonController;
        public SeasonNightGlowController nightGlowController;
        public Vector3 houseCenterWorld;
        public Vector3 embankmentOutwardDir = Vector3.right;
        public float masterVolume = 0.25f;

        static DistrictAudioController instance;

        AudioSource courtyardAmbience;
        AudioSource embankmentAmbience;
        AudioSource footstepSource;
        CharacterController motor;

        AudioClip[] snowStepClips;
        AudioClip[] asphaltStepClips;
        AudioClip[] grassStepClips;
        AudioClip[] woodStepClips;
        AudioClip slidingGateClip;
        AudioClip wicketClip;

        bool isMuted;
        bool initialized;
        bool leftFoot;
        int lastSnowIdx = -1;
        int lastSurfaceIdx = -1;
        float stepDistanceAccum;
        float nextStrideJitter = 1.0f;
        float lastStepTime = -10f;
        float maxSnowPeakMeasured;
        Vector3 lastPos;

        public static bool IsMuted => instance != null && instance.isMuted;
        public int SnowClipCount => snowStepClips != null ? snowStepClips.Length : 0;
        public float MaxSnowPeak => maxSnowPeakMeasured;
        public float FootstepGainScale => DefaultFootstepGainScale;

        void Start()
        {
            instance = this;
            motor = GetComponent<CharacterController>();
            if (!seasonController) seasonController = FindFirstObjectByType<SeasonController>();
            if (!nightGlowController) nightGlowController = FindFirstObjectByType<SeasonNightGlowController>();

            // Always build clip metadata/peaks even in headless QA smoke, skip AudioSource playback only on Null device
            BuildProceduralClips();

            if (Application.isBatchMode && SystemInfo.graphicsDeviceType == GraphicsDeviceType.Null)
                return;

            courtyardAmbience = CreateLoopSource("Ambience — Courtyard", BuildNoiseLoop("CourtyardWind", 9.0f, 135f, 0.17f, 2001));
            embankmentAmbience = CreateLoopSource("Ambience — Embankment", BuildNoiseLoop("EmbankmentTraffic", 9.0f, 225f, 0.21f, 2002));

            footstepSource = gameObject.AddComponent<AudioSource>();
            footstepSource.spatialBlend = 0f;
            footstepSource.playOnAwake = false;

            lastPos = transform.position;
            initialized = true;
        }

        void OnDestroy()
        {
            if (instance == this) instance = null;
        }

        void Update()
        {
            if (Input.GetKeyDown(KeyCode.M))
                isMuted = !isMuted;

            if (!initialized) return;

            float muteMul = isMuted ? 0f : masterVolume;
            float eveningMul = (nightGlowController && nightGlowController.IsEvening) ? 0.65f : 1.0f;

            // 2-zone ambience crossfade based on signed distance from House 4 toward embankment
            float riverDot = Vector3.Dot(transform.position - houseCenterWorld, embankmentOutwardDir.normalized);
            float riverBlend = Mathf.Clamp01((riverDot + 6f) / 24f);

            if (courtyardAmbience)
                courtyardAmbience.volume = muteMul * eveningMul * Mathf.Lerp(0.28f, 0.09f, riverBlend);
            if (embankmentAmbience)
                embankmentAmbience.volume = muteMul * eveningMul * Mathf.Lerp(0.06f, 0.32f, riverBlend);

            UpdateFootsteps(muteMul);
        }

        void UpdateFootsteps(float muteMul)
        {
            Vector3 cur = transform.position;
            Vector3 delta = cur - lastPos;
            delta.y = 0f;
            lastPos = cur;

            float dist = delta.magnitude;
            if (dist > 3.0f) return; // Ignore teleports (F1-F8)

            bool grounded = motor == null || motor.isGrounded;
            if (!grounded || dist < 0.002f) return;

            bool running = Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift);
            // Walk speed is 3.5 m/s (~1.8 steps/s at 1.95m); run speed is 6.0 m/s (~2.55 steps/s at 2.35m)
            float baseStride = running ? 2.35f : 1.95f;
            stepDistanceAccum += dist;
            if (stepDistanceAccum >= baseStride * nextStrideJitter && (Time.unscaledTime - lastStepTime) >= 0.26f)
            {
                stepDistanceAccum = 0f;
                lastStepTime = Time.unscaledTime;
                nextStrideJitter = UnityEngine.Random.Range(0.93f, 1.08f);
                if (muteMul <= 0.001f || !footstepSource) return;

                leftFoot = !leftFoot;
                AudioClip clip = PickFootstepClip();
                if (!clip) return;

                float footPitchOffset = leftFoot ? -0.025f : 0.025f;
                float footGainMul = (leftFoot ? 0.96f : 1.04f) * (running ? 1.06f : 0.90f);
                footstepSource.pitch = UnityEngine.Random.Range(0.90f, 1.10f) + footPitchOffset;
                float shotGain = muteMul * DefaultFootstepGainScale * UnityEngine.Random.Range(0.86f, 1.12f) * footGainMul;
                footstepSource.PlayOneShot(clip, shotGain);
            }
        }

        AudioClip PickFootstepClip()
        {
            bool winter = !seasonController || seasonController.CurrentSeason == SeasonKind.Winter;
            string hitName = "";
            if (Physics.Raycast(transform.position + Vector3.up * 0.4f, Vector3.down, out var hit, 1.4f))
                hitName = hit.collider ? hit.collider.name : "";

            if (hitName.IndexOf("Bridge", StringComparison.OrdinalIgnoreCase) >= 0 ||
                hitName.IndexOf("Gazebo", StringComparison.OrdinalIgnoreCase) >= 0)
                return PickNonRepeating(woodStepClips, ref lastSurfaceIdx);

            if (winter)
            {
                if (hitName.IndexOf("Asphalt", StringComparison.OrdinalIgnoreCase) >= 0)
                    return PickNonRepeating(asphaltStepClips, ref lastSurfaceIdx);
                return PickNonRepeating(snowStepClips, ref lastSnowIdx);
            }

            if (hitName.IndexOf("Grass", StringComparison.OrdinalIgnoreCase) >= 0 ||
                hitName.IndexOf("Lawn", StringComparison.OrdinalIgnoreCase) >= 0)
                return PickNonRepeating(grassStepClips, ref lastSurfaceIdx);

            return PickNonRepeating(asphaltStepClips, ref lastSurfaceIdx);
        }

        static AudioClip PickNonRepeating(AudioClip[] pool, ref int lastIdx)
        {
            if (pool == null || pool.Length == 0) return null;
            if (pool.Length == 1) return pool[0];
            int idx = UnityEngine.Random.Range(0, pool.Length);
            if (idx == lastIdx) idx = (idx + 1) % pool.Length;
            lastIdx = idx;
            return pool[idx];
        }

        public static void PlayGateSfx(Vector3 worldPos, GateMotionKind kind, bool opening)
        {
            if (instance == null || !instance.initialized || instance.isMuted) return;
            var clip = kind == GateMotionKind.SlideWorldOffset ? instance.slidingGateClip : instance.wicketClip;
            if (!clip) return;

            var go = new GameObject("GateSfx_OneShot");
            go.transform.position = worldPos;
            var src = go.AddComponent<AudioSource>();
            src.clip = clip;
            src.spatialBlend = 1.0f;
            src.minDistance = 2.0f;
            src.maxDistance = 26.0f;
            src.pitch = opening ? 1.03f : 0.94f;
            src.volume = instance.masterVolume * 0.55f;
            src.Play();
            Destroy(go, clip.length + 0.15f);
        }

        AudioSource CreateLoopSource(string childName, AudioClip clip)
        {
            var go = new GameObject(childName);
            go.transform.SetParent(transform, false);
            var src = go.AddComponent<AudioSource>();
            src.clip = clip;
            src.loop = true;
            src.spatialBlend = 0f;
            src.volume = 0f;
            src.Play();
            return src;
        }

        void BuildProceduralClips()
        {
            snowStepClips = new AudioClip[6];
            float[] snowDurs = { 0.185f, 0.210f, 0.195f, 0.235f, 0.200f, 0.225f };
            float[] snowCutoffs = { 1380f, 1620f, 1490f, 1740f, 1420f, 1580f };
            int[] snowGrains = { 5, 6, 5, 7, 6, 6 };
            maxSnowPeakMeasured = 0f;
            for (int i = 0; i < 6; i++)
            {
                snowStepClips[i] = BuildSnowStepClip(
                    $"Step_Snow_{i + 1}", snowDurs[i], snowCutoffs[i], snowGrains[i], 2011 + i * 17, out float pk);
                if (pk > maxSnowPeakMeasured) maxSnowPeakMeasured = pk;
            }

            asphaltStepClips = new[]
            {
                BuildSurfaceStepClip("Step_Asphalt_1", 0.105f, 440f, 115f, 0.28f, 2101),
                BuildSurfaceStepClip("Step_Asphalt_2", 0.115f, 510f, 128f, 0.26f, 2102),
                BuildSurfaceStepClip("Step_Asphalt_3", 0.100f, 470f, 108f, 0.27f, 2103),
            };
            grassStepClips = new[]
            {
                BuildSurfaceStepClip("Step_Grass_1", 0.150f, 760f, 105f, 0.25f, 2201),
                BuildSurfaceStepClip("Step_Grass_2", 0.165f, 840f, 112f, 0.24f, 2202),
                BuildSurfaceStepClip("Step_Grass_3", 0.145f, 710f, 98f, 0.25f, 2203),
            };
            woodStepClips = new[]
            {
                BuildSurfaceStepClip("Step_Wood_1", 0.125f, 320f, 145f, 0.30f, 2301),
                BuildSurfaceStepClip("Step_Wood_2", 0.135f, 360f, 158f, 0.28f, 2302),
                BuildSurfaceStepClip("Step_Wood_3", 0.120f, 295f, 138f, 0.29f, 2303),
            };

            slidingGateClip = BuildGateClip("Gate_Slide", 1.85f, 145f, 1721);
            wicketClip = BuildGateClip("Gate_Wicket", 0.65f, 340f, 1722);
        }

        /// <summary>
        /// Two-layer physical snow compaction step (0% raw white noise!):
        /// Layer A: soft muffled boot sole thump (2-pole LPF at ~125 Hz + damped low sine thud 88->48 Hz).
        /// Layer B: soft snow compaction grains (HPF 440 Hz + 2-pole LPF 1380..1740 Hz modulated by 5-7 smooth Hanning micro-grains).
        /// Normalized cleanly to peak <= 0.34f with smooth sine attack & cosine tail.
        /// </summary>
        static AudioClip BuildSnowStepClip(string name, float seconds, float lpCutoffHz, int grainCount, int seed, out float measuredPeak)
        {
            const int sr = 44100;
            int count = Mathf.RoundToInt(sr * seconds);
            var data = new float[count];
            var rng = new System.Random(seed);

            // Pre-generate smooth overlapping Hanning compaction micro-grains across the step
            var grainCenter = new float[grainCount];
            var grainWidth = new float[grainCount];
            var grainAmp = new float[grainCount];
            for (int g = 0; g < grainCount; g++)
            {
                float frac = (g + 0.35f + 0.35f * (float)rng.NextDouble()) / (grainCount + 0.3f);
                grainCenter[g] = Mathf.Lerp(0.022f, seconds - 0.032f, frac);
                grainWidth[g] = Mathf.Lerp(0.020f, 0.038f, (float)rng.NextDouble());
                grainAmp[g] = Mathf.Lerp(0.55f, 1.0f, (float)rng.NextDouble()) * (1.0f - 0.30f * frac);
            }

            float alphaThump = Mathf.Clamp01(2f * Mathf.PI * 128f / sr);
            float alphaLow1 = Mathf.Clamp01(2f * Mathf.PI * lpCutoffHz / sr);
            float alphaLow2 = Mathf.Clamp01(2f * Mathf.PI * (lpCutoffHz * 0.85f) / sr);
            float alphaHp = Mathf.Clamp01(2f * Mathf.PI * 440f / sr);

            float thumpLp1 = 0f, thumpLp2 = 0f;
            float crunchLp1 = 0f, crunchLp2 = 0f, crunchHpLp = 0f;
            float phase = 0f;
            float rawPeak = 1e-4f;

            for (int i = 0; i < count; i++)
            {
                float timeSec = (float)i / sr;
                float tNorm = (float)i / count;

                float n = (float)(rng.NextDouble() * 2.0 - 1.0);

                // Layer A: Low muffled sole thump
                thumpLp1 += alphaThump * (n - thumpLp1);
                thumpLp2 += alphaThump * (thumpLp1 - thumpLp2);
                float thudFreq = Mathf.Lerp(88f, 48f, Mathf.Clamp01(timeSec / 0.055f));
                phase += 2f * Mathf.PI * thudFreq / sr;
                float thudEnv = Mathf.Exp(-38f * timeSec) * Mathf.Sin(Mathf.PI * Mathf.Clamp01(timeSec / 0.065f));
                float layerA = thumpLp2 * 1.35f * Mathf.Exp(-14f * timeSec) + Mathf.Sin(phase) * 0.32f * thudEnv;

                // Layer B: Band-limited soft snow compaction (strictly 0% unfiltered HF hiss!)
                crunchHpLp += alphaHp * (n - crunchHpLp);
                float hp = n - crunchHpLp;
                crunchLp1 += alphaLow1 * (hp - crunchLp1);
                crunchLp2 += alphaLow2 * (crunchLp1 - crunchLp2);

                float grainEnv = 0.14f;
                for (int g = 0; g < grainCount; g++)
                {
                    float u = (timeSec - grainCenter[g]) / grainWidth[g];
                    if (u > -1f && u < 1f)
                    {
                        float hanning = 0.5f * (1f + Mathf.Cos(Mathf.PI * u));
                        grainEnv += grainAmp[g] * hanning * hanning;
                    }
                }
                float layerB = crunchLp2 * grainEnv * 1.45f;

                // Smooth click-free macro envelope (24ms sine-in, 32ms cosine-out)
                float attack = timeSec < 0.024f ? Mathf.Sin(0.5f * Mathf.PI * (timeSec / 0.024f)) : 1f;
                float release = (seconds - timeSec) < 0.032f
                    ? 0.5f * (1f - Mathf.Cos(Mathf.PI * Mathf.Clamp01((seconds - timeSec) / 0.032f)))
                    : 1f;
                float macroDecay = Mathf.Exp(-2.6f * tNorm);

                float sample = (layerA * 0.46f + layerB * 0.54f) * attack * release * macroDecay;
                data[i] = sample;
                float absS = Mathf.Abs(sample);
                if (absS > rawPeak) rawPeak = absS;
            }

            // Normalize to soft comfortable peak (0.33f)
            const float targetPeak = 0.33f;
            float scale = targetPeak / rawPeak;
            measuredPeak = 0f;
            for (int i = 0; i < count; i++)
            {
                data[i] = Mathf.Clamp(data[i] * scale, -targetPeak, targetPeak);
                float a = Mathf.Abs(data[i]);
                if (a > measuredPeak) measuredPeak = a;
            }

            var clip = AudioClip.Create(name, count, 1, sr, false);
            clip.SetData(data, 0);
            return clip;
        }

        static AudioClip BuildSurfaceStepClip(string name, float seconds, float cutoffHz, float bodyHz, float targetPeak, int seed)
        {
            const int sr = 44100;
            int count = Mathf.RoundToInt(sr * seconds);
            var data = new float[count];
            var rng = new System.Random(seed);
            float alpha = Mathf.Clamp01(2f * Mathf.PI * cutoffHz / sr);
            float lp1 = 0f, lp2 = 0f;
            float phase = 0f;
            float rawPeak = 1e-4f;
            for (int i = 0; i < count; i++)
            {
                float timeSec = (float)i / sr;
                float t = (float)i / count;
                float white = (float)(rng.NextDouble() * 2.0 - 1.0);
                lp1 += alpha * (white - lp1);
                lp2 += alpha * (lp1 - lp2);
                float freq = Mathf.Lerp(bodyHz, bodyHz * 0.62f, Mathf.Clamp01(timeSec / 0.045f));
                phase += 2f * Mathf.PI * freq / sr;
                float attack = timeSec < 0.012f ? (timeSec / 0.012f) : 1f;
                float env = attack * Mathf.Exp(-5.2f * t) * Mathf.Clamp01((1f - t) * 6f);
                float sample = (lp2 * 0.78f + Mathf.Sin(phase) * 0.22f * Mathf.Exp(-32f * timeSec)) * env;
                data[i] = sample;
                float a = Mathf.Abs(sample);
                if (a > rawPeak) rawPeak = a;
            }
            float scale = targetPeak / rawPeak;
            for (int i = 0; i < count; i++)
                data[i] = Mathf.Clamp(data[i] * scale, -targetPeak, targetPeak);

            var clip = AudioClip.Create(name, count, 1, sr, false);
            clip.SetData(data, 0);
            return clip;
        }

        static AudioClip BuildNoiseLoop(string name, float seconds, float cutoffHz, float gain, int seed)
        {
            const int sr = 44100;
            int count = Mathf.RoundToInt(sr * seconds);
            var data = new float[count];
            var rng = new System.Random(seed);
            float alphaLp = Mathf.Clamp01(2f * Mathf.PI * cutoffHz / sr);
            float alphaHp = Mathf.Clamp01(2f * Mathf.PI * 34f / sr);
            float lp1 = 0f, lp2 = 0f, lp3 = 0f, hpLp = 0f;
            for (int i = 0; i < count; i++)
            {
                float white = (float)(rng.NextDouble() * 2.0 - 1.0);
                // 3-pole LPF (-18 dB/oct) + 34 Hz HPF completely eliminates both HF hiss and DC sub-rumble
                lp1 += alphaLp * (white - lp1);
                lp2 += alphaLp * (lp1 - lp2);
                lp3 += alphaLp * (lp2 - lp3);
                hpLp += alphaHp * (lp3 - hpLp);
                float clean = lp3 - hpLp;

                float phase = 2f * Mathf.PI * i / count;
                float swell = 0.88f + 0.07f * Mathf.Sin(phase) + 0.05f * Mathf.Sin(2f * phase + 1.2f);
                data[i] = clean * gain * swell * 2.2f;
            }
            // Equal-power cos/sin crossfade over last 0.45s so loop seam has zero dip or click
            int fade = Mathf.RoundToInt(sr * 0.45f);
            for (int i = 0; i < fade; i++)
            {
                float t = (float)i / fade;
                float wOut = Mathf.Cos(0.5f * Mathf.PI * t);
                float wIn = Mathf.Sin(0.5f * Mathf.PI * t);
                data[count - fade + i] = data[count - fade + i] * wOut + data[i] * wIn;
            }
            var clip = AudioClip.Create(name, count, 1, sr, false);
            clip.SetData(data, 0);
            return clip;
        }

        static AudioClip BuildGateClip(string name, float seconds, float baseFreq, int seed)
        {
            const int sr = 22050;
            int count = Mathf.RoundToInt(sr * seconds);
            var data = new float[count];
            var rng = new System.Random(seed);
            float lp = 0f;
            for (int i = 0; i < count; i++)
            {
                float t = (float)i / count;
                float env = Mathf.SmoothStep(0f, 1f, Mathf.Min(t * 8f, (1f - t) * 5f));
                float white = (float)(rng.NextDouble() * 2.0 - 1.0);
                lp += 0.08f * (white - lp);
                float hum = Mathf.Sin(2f * Mathf.PI * baseFreq * i / sr) * 0.22f
                          + Mathf.Sin(2f * Mathf.PI * baseFreq * 1.48f * i / sr) * 0.12f;
                data[i] = Mathf.Clamp((lp * 0.55f + hum) * env * 0.55f, -1f, 1f);
            }
            var clip = AudioClip.Create(name, count, 1, sr, false);
            clip.SetData(data, 0);
            return clip;
        }
    }
}
