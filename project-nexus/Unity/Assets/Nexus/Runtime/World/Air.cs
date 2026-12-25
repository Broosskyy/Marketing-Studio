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

        public static SkyKey Of(LightTable.Key k)
        {
            return new SkyKey { H = k.h, Sun = Kit.Hex(k.sun), Power = k.power, Top = Kit.Hex(k.top), Mid = Kit.Hex(k.mid), Low = Kit.Hex(k.low), Fog = Kit.Hex(k.fog), FogSun = Kit.Hex(k.haze, k.glow), Density = k.density };
        }

        /// <summary>The keys of Data/light.json from midnight to midnight.</summary>
        public static SkyKey[] Day()
        {
            var keys = System.Array.ConvertAll(Ambience.Table.keys, Of);
            return keys.Length > 1 ? keys : new[] { Of(new LightTable.Key { power = 1, density = .001f }), Of(new LightTable.Key { h = 24, power = 1, density = .001f }) };
        }

        public static SkyKey At(SkyKey[] keys, float hour)
        {
            int i = 0;
            while (i < keys.Length-2 && keys[i+1].H <= hour) i++;
            SkyKey a = keys[i], b = keys[i+1];
            var m = Mix(a, b, Mathf.InverseLerp(a.H, b.H, hour));
            m.H = hour;
            return m;
        }
        public static SkyKey Mix(in SkyKey a, in SkyKey b, float k) => new SkyKey
        {
            H = b.H, Power = Mathf.Lerp(a.Power, b.Power, k), Density = Mathf.Lerp(a.Density, b.Density, k), Sun = Color.Lerp(a.Sun, b.Sun, k), Top = Color.Lerp(a.Top, b.Top, k), Mid = Color.Lerp(a.Mid, b.Mid, k), Low = Color.Lerp(a.Low, b.Low, k),
            Fog = Color.Lerp(a.Fog, b.Fog, k), FogSun = Color.Lerp(a.FogSun, b.FogSun, k),
        };
    }
}
