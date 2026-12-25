using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Resources/Data/climate.json: everything that makes the air of a place. Colours are hex, hours 0 to 24, angles in degrees.</summary>
    [Serializable]
    public sealed class ClimateTable
    {
        /// <summary>Another colour for a shared material while the place is active.</summary>
        [Serializable]
        public sealed class Paint { public string mat = "", color = "#FFFFFF"; }
        [Serializable]
        public sealed class Place
        {
            public string id = "";
            public Paint[] paint = new Paint[0];
            /// <summary>A mood of light.json for the whole place. Empty: the districts of the city decide.</summary>
            public string mood = "";
            /// <summary>Sunrise and sunset, height of the sun at its highest and the direction it stands in then, height of the moon.</summary>
            public float rise = 6, set = 19.8f, height = 52, turn = 190, moon = 45;
            public LightTable.Key[] keys = new LightTable.Key[0];
            /// <summary>Grading in the open: share of the warmth of the districts that stays, what is added, colour of shadows and lights and how far they part.</summary>
            public float warmth = 1, warm, contrast, colour, split;
            public string shadow = "#FFFFFF", light = "#FFFFFF";
            /// <summary>Clouds: metres until the pattern repeats, height of the towers, thin streaks above, cover on top of the weather.</summary>
            public float size = 2600, tower = 1, cirrus = .4f, cover;
            /// <summary>Haze: which colour it takes away first, how fast it thins out with the height, height of the ground.</summary>
            public string extinct = "#FFFFFF";
            public float layer = .0045f, ground;
            /// <summary>Morning mist and its hour.</summary>
            public float mist = .45f, mistHour = 6.6f;
            public float stars = 1, moonSize = 1, wind = 1, shafts = 1;
            /// <summary>Colour of everything that lies in shadow, strength of the bright edge around figures.</summary>
            public string shade = "#FFFFFF";
            public float rim = 1;
            /// <summary>The planet with rings: radius in degrees (0 none), where it stands, colour of the ball and of the rings.</summary>
            public float planet, planetSide = 30, planetUp = 20;
            public string planetColor = "#8E7CE0", ringColor = "#E8C8A8";
            /// <summary>A slow whirl in the sky above a point of the world (metres, w its radius) and how strong it is. Sparks rise around "spark", w is how far.</summary>
            public Vector4 whirl, spark;
            public float whirlPower;
            public string whirlColor = "#8A3CFF";
            /// <summary>What drifts through the air, 0 to 1, and the two colours of the leaves.</summary>
            public float leaves, pollen;
            public string leaf = "#C8742C", leaf2 = "#D8A0A0";
            /// <summary>How often each weather is chosen, seconds it stays.</summary>
            public float clear = 5, haze = 1, overcast = 2, rain = 1, storm = .5f, shortest = 200, longest = 420;
        }
        public Place[] places = new Place[0];
    }

    /// <summary>
    /// The air of the place the player is in: path of the sun, colours of the sky by the hour, haze, clouds, wind, what the weather may do.
    ///
    ///   Climate.Set("harrenmark", 3);    another place, blended over three seconds, 0 = at once
    ///   Climate.Now                      the blended values
    ///   Climate.Old = true;              the picture of 0.3.1 for comparison (-nexus-old, or F4 while the performance panel is open)
    ///
    /// Look asks it every frame. A place is a block in Data/climate.json, nothing in the code knows its name.
    /// </summary>
    public static class Climate
    {
        /// <summary>One place, ready to be used and blended.</summary>
        public struct State
        {
            public float Warmth, Warm, Contrast, Colour, Split, Size, Tower, Cirrus, Cover, Layer, Ground, Mist, Stars, MoonSize, Wind, Shafts, Leaves, Pollen, Rim, Planet, WhirlPower;
            public Color Shadow, Light, Extinct, Leaf, Leaf2, Shade, Ball, Ring, WhirlColour;
            public Vector3 PlanetAt;
            public Vector4 Whirl, Spark;

            public static State Of(ClimateTable.Place p) => new State
            {
                Warmth = p.warmth, Warm = p.warm, Contrast = p.contrast, Colour = p.colour, Split = p.split, Size = p.size, Tower = p.tower, Cirrus = p.cirrus, Cover = p.cover, Layer = p.layer, Ground = p.ground, Mist = p.mist, Stars = p.stars,
                MoonSize = p.moonSize, Wind = p.wind, Shafts = p.shafts, Leaves = p.leaves, Pollen = p.pollen, Shadow = Kit.Hex(p.shadow), Light = Kit.Hex(p.light), Extinct = Kit.Hex(p.extinct), Leaf = Kit.Hex(p.leaf), Leaf2 = Kit.Hex(p.leaf2),
                Rim = p.rim, Planet = p.planet, WhirlPower = p.whirlPower, Shade = Kit.Hex(p.shade), Ball = Kit.Hex(p.planetColor), Ring = Kit.Hex(p.ringColor), WhirlColour = Kit.Hex(p.whirlColor), Whirl = p.whirl, Spark = p.spark,
                PlanetAt = Quaternion.Euler(-p.planetUp, p.planetSide, 0)*Vector3.forward,
            };
            static float Swap(float a, float b, float k) => k < .5f ? a*(1-k*2) : b*(k*2-1);
            public static State Mix(in State a, in State b, float k)
            {
                float M(float x, float y) => x+(y-x)*k;
                return new State
                {
                    Warmth = M(a.Warmth, b.Warmth), Warm = M(a.Warm, b.Warm), Contrast = M(a.Contrast, b.Contrast), Colour = M(a.Colour, b.Colour), Split = M(a.Split, b.Split), Size = k < .5f ? a.Size : b.Size, Tower = M(a.Tower, b.Tower),
                    Cirrus = M(a.Cirrus, b.Cirrus), Cover = M(a.Cover, b.Cover), Layer = M(a.Layer, b.Layer), Ground = M(a.Ground, b.Ground), Mist = M(a.Mist, b.Mist), Stars = M(a.Stars, b.Stars), MoonSize = M(a.MoonSize, b.MoonSize), Wind = M(a.Wind, b.Wind),
                    Shafts = M(a.Shafts, b.Shafts), Leaves = M(a.Leaves, b.Leaves), Pollen = M(a.Pollen, b.Pollen), Shadow = Color.Lerp(a.Shadow, b.Shadow, k), Light = Color.Lerp(a.Light, b.Light, k), Extinct = Color.Lerp(a.Extinct, b.Extinct, k),
                    Leaf = Color.Lerp(a.Leaf, b.Leaf, k), Leaf2 = Color.Lerp(a.Leaf2, b.Leaf2, k), Shade = Color.Lerp(a.Shade, b.Shade, k), Rim = M(a.Rim, b.Rim),
                    // Things that stand at a place of the sky fade out and in again, they do not wander.
                    Planet = Swap(a.Planet, b.Planet, k), WhirlPower = Swap(a.WhirlPower, b.WhirlPower, k), Ball = k < .5f ? a.Ball : b.Ball, Ring = k < .5f ? a.Ring : b.Ring, WhirlColour = k < .5f ? a.WhirlColour : b.WhirlColour,
                    PlanetAt = k < .5f ? a.PlanetAt : b.PlanetAt, Whirl = k < .5f ? a.Whirl : b.Whirl, Spark = k < .5f ? a.Spark : b.Spark,
                };
            }
        }

        sealed class Entry
        {
            public ClimateTable.Place Def;
            public SkyKey[] Keys;
            public State State;
        }

        static readonly Dictionary<string, Entry> all = new Dictionary<string, Entry>();
        static Entry from, to;
        static float share = 1, pace;
        static bool old;

        public static State Now;
        /// <summary>The place that is being blended to, and its table.</summary>
        public static string Id => to != null ? to.Def.id : "";
        public static ClimateTable.Place Def => to?.Def;
        /// <summary>Mood of light.json that covers the whole place, empty in the city.</summary>
        public static string Mood => old || to == null ? "" : to.Def.mood;
        /// <summary>The place changed at once. Look takes the reflections again and lets the eye start fresh.</summary>
        public static bool Jumped;
        /// <summary>The picture of 0.3.1: old keys, old sun, old clouds, no meadow.</summary>
        public static bool Old
        {
            get => old;
            set { if (old == value) return; old = value; Jumped = true; Changed?.Invoke(); }
        }
        public static event Action Changed;

        /// <summary>Reads the table and starts at a place. Called by Look.Create after the light table.</summary>
        public static void Load(string id = "meridian")
        {
            all.Clear();
            Changed = null;
            old = Device.Has("-nexus-old");
            var t = Resources.Load<TextAsset>("Data/climate");
            if (!t) Kit.Lack("Data/climate");
            foreach (var p in (t ? JsonUtility.FromJson<ClimateTable>(t.text) : new ClimateTable()).places)
                all[p.id] = new Entry { Def = p, Keys = p.keys.Length > 1 ? Array.ConvertAll(p.keys, SkyKey.Of) : SkyKey.Day(), State = State.Of(p) };
            if (all.Count == 0) all[id] = new Entry { Def = new ClimateTable.Place { id = id }, Keys = SkyKey.Day(), State = State.Of(new ClimateTable.Place()) };
            from = to = null;
            Set(id, 0);
        }

        public static bool Has(string id) => all.ContainsKey(id);

        /// <summary>Another place. Seconds of blending, 0 changes at once.</summary>
        public static void Set(string id, float seconds)
        {
            if (!all.TryGetValue(id, out var e)) { Kit.Lack("climate "+id); return; }
            if (e == to && (share >= 1 || seconds > 0)) return;
            // A change during a change starts at the place that is closer, so the sky never jumps by more than half a way.
            if (to != null && share >= .5f) from = to;
            to = e;
            share = seconds > 0 && from != null ? 0 : 1;
            pace = seconds > 0 ? 1/seconds : 0;
            if (share < 1) return;
            from = to;
            Now = to.State;
            Jumped = true;
            Changed?.Invoke();
        }

        static readonly Dictionary<string, Color> plain = new Dictionary<string, Color>();
        /// <summary>Gives the shared materials the colours of the place, or their own ones back.</summary>
        public static void Colours()
        {
            foreach (var x in plain) Kit.Mat(x.Key).SetColor(Kit.ColorId, x.Value);
            plain.Clear();
            if (old || to == null) return;
            foreach (var x in to.Def.paint)
            {
                if (Kit.Def(x.mat) == null || !ColorUtility.TryParseHtmlString(x.color, out var c)) { Kit.Lack("climate paint "+x.mat); continue; }
                plain[x.mat] = Kit.C(Kit.Def(x.mat).color);
                Kit.Mat(x.mat).SetColor(Kit.ColorId, c);
            }
        }

        /// <summary>Called by Look once per frame.</summary>
        public static void Tick(float dt)
        {
            if (share >= 1) return;
            share = Mathf.Min(1, share+dt*pace);
            Now = State.Mix(from.State, to.State, Kit.Ease(share));
            if (share < 1) return;
            from = to;
            Changed?.Invoke();
        }

        /// <summary>Colours of the sky at an hour, blended between two places on the way.</summary>
        public static SkyKey At(float hour)
        {
            var b = SkyKey.At(to.Keys, hour);
            return share >= 1 ? b : SkyKey.Mix(SkyKey.At(from.Keys, hour), b, Kit.Ease(share));
        }

        /// <summary>Where the sun or the moon stands: day or night, share of the way from rise to set, night 0 to 1, rotation of the light.</summary>
        public struct Path
        {
            public bool Day;
            public float Arc, Night;
            public Quaternion Turn;
        }
        public static Path Sun(float hour)
        {
            var b = Sun(to.Def, hour);
            if (share >= 1) return b;
            var a = Sun(from.Def, hour);
            float k = Kit.Ease(share);
            // Sun and moon cannot be blended. Where one place has day and the other night the light changes hands in the middle, when it is weakest.
            b.Turn = a.Day == b.Day ? Quaternion.Slerp(a.Turn, b.Turn, k) : k < .5f ? a.Turn : b.Turn;
            b.Arc = Mathf.Lerp(a.Arc, b.Arc, k);
            b.Night = Mathf.Lerp(a.Night, b.Night, k);
            if (a.Day != b.Day && k < .5f) b.Day = a.Day;
            return b;
        }
        static Path Sun(ClimateTable.Place p, float hour)
        {
            bool day = hour > p.rise && hour < p.set;
            float arc = day ? (hour-p.rise)/(p.set-p.rise) : Mathf.Repeat(hour-p.set, 24)/(24-p.set+p.rise);
            // The sun climbs on one side, stands highest over "turn" and sinks on the other. It never passes overhead: light from the side draws every edge.
            float up = Mathf.Lerp(5, day ? p.height : p.moon, Mathf.Sin(arc*Mathf.PI)), side = p.turn+Mathf.Lerp(-104, 104, arc)+(day ? 0 : 24);
            return new Path { Day = day, Arc = arc, Night = day ? Mathf.Max(Mathf.InverseLerp(p.rise+1.2f, p.rise, hour), Mathf.InverseLerp(p.set-1.2f, p.set, hour)) : 1, Turn = Quaternion.Euler(up, side+180, 0) };
        }

        /// <summary>Mist of the morning, strongest at its hour.</summary>
        public static float Dawn(float hour) => Mathf.Clamp01(1-Mathf.Abs(hour-to.Def.mistHour)/1.8f)*Now.Mist;

        /// <summary>The next weather by the weights of the place. Rain comes out of a grey sky and goes back into one, a storm grows out of rain.</summary>
        public static Sky Next(Sky now)
        {
            var d = to.Def;
            // Haze belongs to the morning, thunder to the late afternoon.
            float morning = Look.Hour > 4.5f && Look.Hour < 9 ? 2.5f : 1, sultry = Look.Hour > 14 && Look.Hour < 20 ? 1.8f : .5f;
            switch (now)
            {
                case Sky.Clear: return Draw((Sky.Haze, d.haze*morning), (Sky.Overcast, d.overcast));
                case Sky.Haze: return Draw((Sky.Clear, d.clear), (Sky.Overcast, d.overcast));
                case Sky.Overcast: return Draw((Sky.Clear, d.clear), (Sky.Rain, d.rain*2));
                case Sky.Rain: return Draw((Sky.Overcast, d.overcast), (Sky.Clear, d.clear*.4f), (Sky.Storm, d.storm*sultry));
                case Sky.Storm: return Sky.Rain;
                default: return Sky.Clear;
            }
        }
        static Sky Draw(params (Sky sky, float weight)[] l)
        {
            float sum = 0;
            foreach (var x in l) sum += x.weight;
            float r = UnityEngine.Random.value*sum;
            foreach (var x in l) if ((r -= x.weight) <= 0) return x.sky;
            return l[0].sky;
        }
        /// <summary>Seconds until the weather may change again.</summary>
        public static float Pause => Kit.R(to.Def.shortest, to.Def.longest);
    }
}
