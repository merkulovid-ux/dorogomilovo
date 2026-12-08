using System;
using UnityEngine;
using UnityEngine.Rendering;

namespace Dorogomilovo
{
    /// <summary>
    /// AUDIO-001 (Sprint 17): Lightweight procedural PCM audio layer for Berezhki.exe
    /// (zero paid assets, zero binary bloat, 100% batchmode-safe):
    /// - 2-zone ambience crossfade (quiet courtyard <-> Berezhkovskaya embankment) + evening attenuation;
    /// - Season & surface-aware footsteps (winter snow crunch vs asphalt/grass/wood);
    /// - Spatial 3D SFX for InteractiveGate (sliding metal gate roll & wicket latch/creak);
    /// - M hotkey mute/unmute with comfortable 28% startup volume.
    /// </summary>
    public sealed class DistrictAudioController : MonoBehaviour
    {
        public SeasonController seasonController;
        public SeasonNightGlowController nightGlowController;
        public Vector3 houseCenterWorld;
        public Vector3 embankmentOutwardDir = Vector3.right;
        public float masterVolume = 0.28f;

        static DistrictAudioController instance;

        AudioSource courtyardAmbience;
        AudioSource embankmentAmbience;
        AudioSource footstepSource;
        CharacterController motor;

        AudioClip snowStepClip;
        AudioClip asphaltStepClip;
        AudioClip grassStepClip;
        AudioClip woodStepClip;
        AudioClip slidingGateClip;
        AudioClip wicketClip;

        bool isMuted;
        bool initialized;
        float stepDistanceAccum;
        Vector3 lastPos;

        public static bool IsMuted => instance != null && instance.isMuted;

        void Start()
        {
            instance = this;
            if (Application.isBatchMode || SystemInfo.graphicsDeviceType == GraphicsDeviceType.Null)
                return;

            motor = GetComponent<CharacterController>();
            if (!seasonController) seasonController = FindFirstObjectByType<SeasonController>();
            if (!nightGlowController) nightGlowController = FindFirstObjectByType<SeasonNightGlowController>();

            BuildProceduralClips();

            courtyardAmbience = CreateLoopSource("Ambience — Courtyard", BuildNoiseLoop("CourtyardWind", 4.0f, 180f, 0.35f, 1701));
            embankmentAmbience = CreateLoopSource("Ambience — Embankment", BuildNoiseLoop("EmbankmentTraffic", 4.0f, 420f, 0.45f, 1702));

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
                courtyardAmbience.volume = muteMul * eveningMul * Mathf.Lerp(0.55f, 0.18f, riverBlend);
            if (embankmentAmbience)
                embankmentAmbience.volume = muteMul * eveningMul * Mathf.Lerp(0.10f, 0.62f, riverBlend);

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

            float stride = Input.GetKey(KeyCode.LeftShift) ? 1.45f : 1.85f;
            stepDistanceAccum += dist;
            if (stepDistanceAccum >= stride)
            {
                stepDistanceAccum = 0f;
                if (muteMul <= 0.001f || !footstepSource) return;

                AudioClip clip = PickFootstepClip();
                footstepSource.pitch = UnityEngine.Random.Range(0.92f, 1.08f);
                footstepSource.PlayOneShot(clip, muteMul * 0.72f);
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
                return woodStepClip;

            if (winter)
            {
                // Winter: crisp snow crunch on lawns/dogpark/footpaths, damp winter tap on cleared asphalt
                if (hitName.IndexOf("Asphalt", StringComparison.OrdinalIgnoreCase) >= 0)
                    return asphaltStepClip;
                return snowStepClip;
            }

            if (hitName.IndexOf("Grass", StringComparison.OrdinalIgnoreCase) >= 0 ||
                hitName.IndexOf("Lawn", StringComparison.OrdinalIgnoreCase) >= 0)
                return grassStepClip;

            return asphaltStepClip;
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
            src.volume = instance.masterVolume * 0.85f;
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
            snowStepClip = BuildStepClip("Step_Snow", 0.17f, 1650f, true, 1711);
            asphaltStepClip = BuildStepClip("Step_Asphalt", 0.11f, 620f, false, 1712);
            grassStepClip = BuildStepClip("Step_Grass", 0.15f, 920f, true, 1713);
            woodStepClip = BuildStepClip("Step_Wood", 0.13f, 280f, false, 1714);
            slidingGateClip = BuildGateClip("Gate_Slide", 1.85f, 145f, 1721);
            wicketClip = BuildGateClip("Gate_Wicket", 0.65f, 340f, 1722);
        }

        static AudioClip BuildNoiseLoop(string name, float seconds, float cutoffHz, float gain, int seed)
        {
            const int sr = 22050;
            int count = Mathf.RoundToInt(sr * seconds);
            var data = new float[count];
            var rng = new System.Random(seed);
            float alpha = Mathf.Clamp01(2f * Mathf.PI * cutoffHz / sr);
            float lp = 0f;
            for (int i = 0; i < count; i++)
            {
                float white = (float)(rng.NextDouble() * 2.0 - 1.0);
                lp += alpha * (white - lp);
                // Slow organic breeze swell
                float swell = 0.78f + 0.22f * Mathf.Sin(2f * Mathf.PI * i / count);
                data[i] = lp * gain * swell;
            }
            // Seamless crossfade wrap over last 0.15s
            int fade = sr / 6;
            for (int i = 0; i < fade; i++)
            {
                float t = (float)i / fade;
                data[count - fade + i] = Mathf.Lerp(data[count - fade + i], data[i], t);
            }
            var clip = AudioClip.Create(name, count, 1, sr, false);
            clip.SetData(data, 0);
            return clip;
        }

        static AudioClip BuildStepClip(string name, float seconds, float toneHz, bool crunchy, int seed)
        {
            const int sr = 22050;
            int count = Mathf.RoundToInt(sr * seconds);
            var data = new float[count];
            var rng = new System.Random(seed);
            float lp = 0f;
            float alpha = Mathf.Clamp01(2f * Mathf.PI * toneHz / sr);
            for (int i = 0; i < count; i++)
            {
                float t = (float)i / count;
                float env = Mathf.Sin(Mathf.PI * Mathf.Pow(t, 0.45f)) * Mathf.Exp(-3.2f * t);
                float white = (float)(rng.NextDouble() * 2.0 - 1.0);
                lp += alpha * (white - lp);
                float sample = crunchy ? (white * 0.45f + lp * 0.55f) : (lp * 0.80f + Mathf.Sin(2f * Mathf.PI * toneHz * 0.35f * i / sr) * 0.25f);
                data[i] = Mathf.Clamp(sample * env * 0.9f, -1f, 1f);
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
                data[i] = Mathf.Clamp((lp * 0.55f + hum) * env * 0.7f, -1f, 1f);
            }
            var clip = AudioClip.Create(name, count, 1, sr, false);
            clip.SetData(data, 0);
            return clip;
        }
    }
}
