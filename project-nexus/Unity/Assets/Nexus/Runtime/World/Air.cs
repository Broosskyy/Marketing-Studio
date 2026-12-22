using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Clear to Storm keep their old order. Haze is golden dust, Fold is the weather of the other side.</summary>
    public enum Sky { Clear, Overcast, Rain, Storm, Haze, Fold }

    /// <summary>One state of the air. All values blend, so every change of weather is a transition.</summary>
    public struct Air
    {
        /// <summary>Cloud cover, how grey the light gets, rain on surfaces, wind, falling rain.</summary>
        public float Cover, Grey, Wet, Wind, Rain;
        /// <summary>Fog density factor, extra mist near the ground, strength of light shafts, cloud shadow.</summary>
        public float Fog, Mist, Shafts, CloudShadow;
        /// <summary>Exposure offset, saturation offset, share of the other side (colours, squares in the sky).</summary>
        public float Light, Colour, Fold;

        public static readonly Dictionary<Sky, Air> Of = new Dictionary<Sky, Air>
        {
            { Sky.Clear, new Air { Cover = .40f, Wind = .12f, Fog = 1, Shafts = 1, CloudShadow = .45f } },
            { Sky.Haze, new Air { Cover = .30f, Grey = .10f, Wind = .06f, Fog = 2.6f, Mist = .5f, Shafts = 1.7f, CloudShadow = .25f, Light = .06f, Colour = -4 } },
            { Sky.Overcast, new Air { Cover = .72f, Grey = .55f, Wind = .25f, Fog = 1.5f, Mist = .1f, Shafts = .35f, CloudShadow = .2f, Light = .04f, Colour = -5 } },
            { Sky.Rain, new Air { Cover = .84f, Grey = .80f, Wet = 1, Wind = .5f, Rain = .6f, Fog = 2.1f, Mist = .35f, Shafts = .15f, Light = .08f, Colour = -7 } },
            { Sky.Storm, new Air { Cover = .95f, Grey = 1, Wet = 1, Wind = 1, Rain = 1, Fog = 2.4f, Mist = .25f, Shafts = .1f, Light = .12f, Colour = -9 } },
            { Sky.Fold, new Air { Cover = .62f, Grey = .35f, Wind = .7f, Fog = 1.7f, Mist = .4f, Shafts = .8f, CloudShadow = .3f, Light = .05f, Colour = 10, Fold = 1 } },
        };

        /// <summary>Move toward a target. Surfaces get wet faster than they dry.</summary>
        public static Air Toward(Air a, Air b, float dt)
        {
            float M(float x, float y, float perSecond) => Mathf.MoveTowards(x, y, perSecond*dt);
            a.Cover = M(a.Cover, b.Cover, .05f);
            a.Grey = M(a.Grey, b.Grey, .07f);
            a.Wet = M(a.Wet, b.Wet, b.Wet > a.Wet ? .06f : .018f);
            a.Wind = M(a.Wind, b.Wind, .1f);
            a.Rain = M(a.Rain, a.Cover > .7f ? b.Rain : 0, .12f);
            a.Fog = M(a.Fog, b.Fog, .14f);
            a.Mist = M(a.Mist, b.Mist, .05f);
            a.Shafts = M(a.Shafts, b.Shafts, .12f);
            a.CloudShadow = M(a.CloudShadow, b.CloudShadow, .05f);
            a.Light = M(a.Light, b.Light, .03f);
            a.Colour = M(a.Colour, b.Colour, 1.5f);
            a.Fold = M(a.Fold, b.Fold, .12f);
            return a;
        }
    }

    /// <summary>Colours of the sky at one hour. Linear values.</summary>
    public struct SkyKey
    {
        public float H, Power, Density;
        public Color Sun, Top, Mid, Low, Fog, FogSun;

        static SkyKey K(float hour, string sun, float power, string top, string mid, string low, string fog, string fogSun, float glow, float density)
        {
            return new SkyKey { H = hour, Sun = Kit.Hex(sun), Power = power, Top = Kit.Hex(top), Mid = Kit.Hex(mid), Low = Kit.Hex(low), Fog = Kit.Hex(fog), FogSun = Kit.Hex(fogSun, glow), Density = density };
        }

        public static SkyKey[] Day() => new[]
        {
            K(0, "#7FA0E8", .38f, "#0B1430", "#1A2A52", "#2C3B60", "#1C2946", "#2A3A66", .3f, .0011f),
            K(5.2f, "#8FA8E0", .40f, "#16254E", "#43507E", "#B0808A", "#4E5878", "#C08070", .4f, .0014f),
            K(7, "#FFB47A", 1.7f, "#3E6CA8", "#9FB4CC", "#F5C6A0", "#C9B9AE", "#FFB070", .8f, .0013f),
            K(11, "#FFF1DC", 2.5f, "#2F6FBE", "#7FB2DE", "#CFE2EA", "#B4CBD8", "#FFF0D0", .35f, .0008f),
            K(15.5f, "#FFE6C0", 2.4f, "#2F68B0", "#86B0D4", "#E2DCCB", "#C2C8C6", "#FFDDA0", .55f, .0009f),
            K(17.4f, "#FFC184", 2.3f, "#35609E", "#A9B2BE", "#FFCF9A", "#D6BFA2", "#FFB060", 1.1f, .0011f),
            K(19.2f, "#FF8450", 1.2f, "#24386E", "#8A6F92", "#FF9C6A", "#94707A", "#FF7A48", .9f, .0013f),
            K(20.6f, "#8FA0E0", .42f, "#0F1A3C", "#2C3866", "#5A4E74", "#2C3556", "#403C66", .3f, .0012f),
            K(24, "#7FA0E8", .38f, "#0B1430", "#1A2A52", "#2C3B60", "#1C2946", "#2A3A66", .3f, .0011f),
        };

        public static SkyKey At(SkyKey[] keys, float hour)
        {
            int i = 0;
            while (i < keys.Length-2 && keys[i+1].H <= hour) i++;
            SkyKey a = keys[i], b = keys[i+1];
            float k = Mathf.InverseLerp(a.H, b.H, hour);
            Color C(Color x, Color y) => Color.Lerp(x, y, k);
            return new SkyKey { H = hour, Power = Mathf.Lerp(a.Power, b.Power, k), Density = Mathf.Lerp(a.Density, b.Density, k), Sun = C(a.Sun, b.Sun), Top = C(a.Top, b.Top), Mid = C(a.Mid, b.Mid), Low = C(a.Low, b.Low), Fog = C(a.Fog, b.Fog), FogSun = C(a.FogSun, b.FogSun) };
        }
    }

    /// <summary>Colour grading of a part of the city. Blends while the camera travels.</summary>
    public struct Mood
    {
        public float Warm, Tint, Contrast, Colour;
        public Color Fog;
        public float FogShare;

        static Mood M(float warm, float tint, float contrast, float colour, string fog = "#FFFFFF", float share = 0)
        {
            return new Mood { Warm = warm, Tint = tint, Contrast = contrast, Colour = colour, Fog = Kit.Hex(fog), FogShare = share };
        }

        public static readonly Mood Default = M(4, 0, 7, 7);
        /// <summary>By zone name of the layout. Names of districts that are not built yet simply never match.</summary>
        public static readonly (string zone, Mood mood)[] Of =
        {
            ("undercroft", M(-14, 6, 12, -4, "#2C5A5E", .5f)),
            ("customs", M(-3, 2, 11, 2, "#8FA3A8", .25f)),
            ("ruin_ring", M(-8, 12, 10, 12, "#8A6CB8", .3f)),
            ("camp", M(9, 0, 12, 4, "#C08A5C", .2f)),
            ("waterfall", M(-4, -4, 7, 12)),
            ("wild", M(2, -5, 6, 13)),
            ("market", M(8, 1, 7, 12)),
            ("harbour", M(-2, -1, 8, 5, "#A8C0C8", .2f)),
            ("oldtown", M(10, 2, 8, 6, "#D8B48C", .2f)),
            ("works", M(6, 3, 12, -4, "#B08A66", .3f)),
            ("tech", M(-7, 0, 9, 8, "#A8CCD8", .2f)),
            ("station", M(3, 0, 9, 4)),
            ("canal", M(1, -1, 7, 9)),
        };

        public static Mood At(Vector3 p)
        {
            foreach (var m in Of) if (World.In(m.zone, p)) return m.mood;
            return Default;
        }
        public static Mood Toward(Mood a, Mood b, float k)
        {
            return new Mood { Warm = Mathf.Lerp(a.Warm, b.Warm, k), Tint = Mathf.Lerp(a.Tint, b.Tint, k), Contrast = Mathf.Lerp(a.Contrast, b.Contrast, k), Colour = Mathf.Lerp(a.Colour, b.Colour, k), Fog = Color.Lerp(a.Fog, b.Fog, k), FogShare = Mathf.Lerp(a.FogShare, b.FogShare, k) };
        }
    }
}
