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
    /// ADR-0002 / SEASON-002: Orthogonal season parameters (Winter [default], Spring, Summer).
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
        public float fogDensity;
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
                        sunColor = new Color(0.86f, 0.90f, 0.97f),
                        sunIntensity = 0.92f,
                        shadowStrength = 0.38f,
                        ambientSky = new Color(0.68f, 0.74f, 0.84f),
                        ambientEquator = new Color(0.62f, 0.65f, 0.70f),
                        ambientGround = new Color(0.54f, 0.56f, 0.60f),
                        fogColor = new Color(0.76f, 0.80f, 0.86f),
                        fogDensity = 0.0020f,
                        useOvercastSky = true,
                    };
                case SeasonKind.Spring:
                    return new SeasonProfileData
                    {
                        season = SeasonKind.Spring,
                        hudDateLabel = "АПРЕЛЬ 2026",
                        hudSeasonLabel = "ВЕСНА",
                        sunColor = new Color(0.98f, 0.96f, 0.92f),
                        sunIntensity = 1.12f,
                        shadowStrength = 0.62f,
                        ambientSky = new Color(0.64f, 0.72f, 0.84f),
                        ambientEquator = new Color(0.54f, 0.56f, 0.56f),
                        ambientGround = new Color(0.32f, 0.31f, 0.28f),
                        fogColor = new Color(0.70f, 0.76f, 0.82f),
                        fogDensity = 0.0012f,
                        useOvercastSky = false,
                    };
                default:
                    return new SeasonProfileData
                    {
                        season = SeasonKind.Summer,
                        hudDateLabel = "ИЮЛЬ 2026",
                        hudSeasonLabel = "ЛЕТО",
                        sunColor = Color.white,
                        sunIntensity = 1.25f,
                        shadowStrength = 0.80f,
                        ambientSky = new Color(0.65f, 0.72f, 0.85f),
                        ambientEquator = new Color(0.55f, 0.56f, 0.57f),
                        ambientGround = new Color(0.30f, 0.29f, 0.27f),
                        fogColor = new Color(0.67f, 0.75f, 0.82f),
                        fogDensity = 0.0008f,
                        useOvercastSky = false,
                    };
            }
        }
    }
}
