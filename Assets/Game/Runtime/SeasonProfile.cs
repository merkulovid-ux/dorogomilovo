using System;
using UnityEngine;

namespace Dorogomilovo
{
    public enum SeasonKind
    {
        Winter = 0,
        Spring = 1,
        Summer = 2,
    }

    public enum TimeOfDayKind
    {
        Day = 0,
        Evening = 1,
    }

    /// <summary>
    /// ADR-0002 / SEASON-002 + VIS-005 + VIS-007: Orthogonal season parameters (Winter [default], Spring, Summer)
    /// with 3-plane aerial perspective fog, river height-mist, wetness, and wind strength.
    /// </summary>
    [Serializable]
    public struct SeasonProfileData
    {
        public SeasonKind season;
        public string hudDateLabel;
        public string hudSeasonLabel;
        public Color sunColor;
        public float sunIntensity;
        public float shadowStrength;
        public Color ambientSky;
        public Color ambientEquator;
        public Color ambientGround;
        public Color fogColor;
        public Color riverFogColor;
        public float fogDensity;
        public float heightFogDensity;
        public float winterWeight;
        public float wetness;
        public float windStrength;
        public bool useOvercastSky;

        public static SeasonProfileData CreateDefault(SeasonKind kind)
        {
            switch (kind)
            {
                case SeasonKind.Winter:
                    return new SeasonProfileData
                    {
                        season = SeasonKind.Winter,
                        hudDateLabel = "ЯНВАРЬ 2026",
                        hudSeasonLabel = "ЗИМА",
                        sunColor = new Color(0.83f, 0.89f, 0.98f),
                        sunIntensity = 0.88f,
                        shadowStrength = 0.35f,
                        ambientSky = new Color(0.65f, 0.73f, 0.85f),
                        ambientEquator = new Color(0.59f, 0.63f, 0.70f),
                        ambientGround = new Color(0.49f, 0.52f, 0.58f),
                        fogColor = new Color(0.72f, 0.77f, 0.84f),
                        riverFogColor = new Color(0.76f, 0.81f, 0.88f),
                        fogDensity = 0.0029f,
                        heightFogDensity = 0.40f,
                        winterWeight = 1.0f,
                        wetness = 0.28f,
                        windStrength = 1.0f,
                        useOvercastSky = true,
                    };
                case SeasonKind.Spring:
                    return new SeasonProfileData
                    {
                        season = SeasonKind.Spring,
                        hudDateLabel = "АПРЕЛЬ 2026",
                        hudSeasonLabel = "ВЕСНА",
                        sunColor = new Color(0.97f, 0.95f, 0.91f),
                        sunIntensity = 1.08f,
                        shadowStrength = 0.58f,
                        ambientSky = new Color(0.62f, 0.70f, 0.82f),
                        ambientEquator = new Color(0.54f, 0.56f, 0.57f),
                        ambientGround = new Color(0.32f, 0.31f, 0.28f),
                        fogColor = new Color(0.68f, 0.75f, 0.82f),
                        riverFogColor = new Color(0.72f, 0.78f, 0.85f),
                        fogDensity = 0.0018f,
                        heightFogDensity = 0.26f,
                        winterWeight = 0.25f,
                        wetness = 0.85f,
                        windStrength = 0.85f,
                        useOvercastSky = true,
                    };
                default:
                    return new SeasonProfileData
                    {
                        season = SeasonKind.Summer,
                        hudDateLabel = "ИЮЛЬ 2026",
                        hudSeasonLabel = "ЛЕТО",
                        sunColor = Color.white,
                        sunIntensity = 1.24f,
                        shadowStrength = 0.78f,
                        ambientSky = new Color(0.65f, 0.72f, 0.85f),
                        ambientEquator = new Color(0.55f, 0.56f, 0.57f),
                        ambientGround = new Color(0.30f, 0.29f, 0.27f),
                        fogColor = new Color(0.66f, 0.75f, 0.84f),
                        riverFogColor = new Color(0.68f, 0.77f, 0.86f),
                        fogDensity = 0.0010f,
                        heightFogDensity = 0.10f,
                        winterWeight = 0.0f,
                        wetness = 0.0f,
                        windStrength = 0.55f,
                        useOvercastSky = true,
                    };
            }
        }
    }
}
