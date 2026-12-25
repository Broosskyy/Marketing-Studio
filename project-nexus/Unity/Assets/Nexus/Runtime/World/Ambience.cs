using System;
using System.Collections.Generic;
using System.Text;
using UnityEngine;

namespace Nexus
{
    /// <summary>Resources/Data/light.json: how the sky looks by the hour, the moods of the districts and the light of every room. All colours are hex, all strengths linear.</summary>
    [Serializable]
    public sealed class LightTable
    {
        [Serializable]
        public sealed class Key
        {
            public float h, power, glow, density;
            public string sun = "#FFFFFF", top = "#000000", mid = "#000000", low = "#000000", fog = "#000000", haze = "#000000";
        }

        /// <summary>A mood is a district (zone of the layout) or a preset with a sky of its own, for regions that do not exist yet.</summary>
        [Serializable]
        public sealed class MoodDef
        {
            public string name = "", zone = "";
            public float warm = 4, tint, contrast = 7, colour = 7, share, exposure;
            public string fog = "#FFFFFF";
            /// <summary>What the ground throws back, light of the street lamps from below at night, how strongly shaded sides are filled.</summary>
            public string ground = "#8C8478", glow = "#FFB070";
            public float street = 1, fill = 1, figure = 1;
            /// <summary>Extra exposure at night only, for places without lamps.</summary>
            public float dark;
            /// <summary>Only presets: fixed sky. sun is the height in degrees, turn the direction, night 0..1.</summary>
            public Key sky;
            public float height = 45, turn = 118, night, cover = .4f, mist, shafts = 1;
        }

        [Serializable]
        public sealed class RoomDef
        {
            public string name = "", title = "";
            /// <summary>Model of the layout the box belongs to, near an anchor when several of them stand in the city. Without a model the box is given in the world.</summary>
            public string model = "", near = "";
            public float[] at = { 0, 0, 0 }, half = { 5, 3, 5 };
            public float yaw, soft = .6f;
            public bool round, inside = true, stage;
            public string up = "#FFFFFF", side = "#FFFFFF", down = "#FFFFFF";
            /// <summary>Brightness on floors, walls and ceilings.</summary>
            public float[] level = { .2f, .15f, .1f };
            /// <summary>Share of the light outside that comes in, how much sun, darker toward the ceiling.</summary>
            public float open, sun = 1, fade = .2f;
            public float exposure, low = -.35f, high = .5f, meter = -3.2f;
            public string fog = "#808080";
            public float haze, lamp = 1.6f;
            public float warm = 4, tint, contrast = 6, colour = 5, figure = 1;
        }

        /// <summary>The curve and the bloom, one set for all profiles.</summary>
        [Serializable]
        public sealed class GradeDef
        {
            public string curve = "neutral";
            public float exposure = .25f, night = .35f, contrast, colour, bloom = .3f, threshold = 1.3f, scatter = .62f, shadow, shadowEnd = .12f;
            public float meterDay = -2.4f, meterNight = -4.4f, low = -.4f, high = .5f, strength = .45f, speed = .5f, still = .12f;
            public float bounce = .16f, corner = .16f, figure = .5f, rim = 1.2f, ground = .8f, facade = .12f, sky = 1, side = 1, moonSide = 1, street = .05f;
            /// <summary>Lamps of the streets: at night, by day under grey weather.</summary>
            public float lampNight = 1.6f, lampGrey = .5f;
            /// <summary>Brightest colour of bulbs and signs. Above it they turn into white spots without a shape.</summary>
            public float bulb = 2.6f;
        }

        public GradeDef grade = new GradeDef();
        public Key[] keys = new Key[0];
        public MoodDef[] moods = new MoodDef[0];
        public RoomDef[] rooms = new RoomDef[0];
    }

    /// <summary>
    /// Light without a direction. Rooms, caves and halls are boxes with their own light, so the hour outside no longer decides whether a room can be seen.
    /// The closest boxes go to the shaders (NexusLight.hlsl), the box around the camera also sets exposure, haze and grading. All of it fades, nothing switches.
    /// </summary>
    public static class Ambience
    {
        public sealed class Room
        {
            public LightTable.RoomDef Def;
            public Vector3 C, Half;
            public float Cos, Sin, Far;
            public Vector4 Up, Side, Down;
            public Color Fog;

            /// <summary>Metres to the wall, negative inside.</summary>
            public float Outside(Vector3 p)
            {
                p -= C;
                float x = Cos*p.x-Sin*p.z, z = Sin*p.x+Cos*p.z, y = Mathf.Abs(p.y)-Half.y;
                if (Def.round) return p.y > 0 ? (Mathf.Sqrt((x*x+z*z)/(Half.x*Half.x)+p.y*p.y/(Half.y*Half.y))-1)*Mathf.Min(Half.x, Half.y) : Mathf.Max(Mathf.Sqrt(x*x+z*z)-Half.x, y);
                return Mathf.Max(Mathf.Abs(x)-Half.x, Mathf.Max(y, Mathf.Abs(z)-Half.z));
            }
        }

        /// <summary>What the place around the camera asks of the picture.</summary>
        public struct Place
        {
            public float Exposure, Low, High, Meter, Haze, Warm, Tint, Contrast, Colour, Figure, Inside, Split;
            public Color Fog;

            public static Place Toward(Place a, Place b, float k)
            {
                float M(float x, float y) => x+(y-x)*k;
                return new Place
                {
                    Exposure = M(a.Exposure, b.Exposure), Low = M(a.Low, b.Low), High = M(a.High, b.High), Meter = M(a.Meter, b.Meter), Haze = M(a.Haze, b.Haze), Warm = M(a.Warm, b.Warm), Tint = M(a.Tint, b.Tint),
                    Contrast = M(a.Contrast, b.Contrast), Colour = M(a.Colour, b.Colour), Figure = M(a.Figure, b.Figure), Inside = M(a.Inside, b.Inside), Split = M(a.Split, b.Split), Fog = Color.Lerp(a.Fog, b.Fog, k),
                };
            }
        }

        const int Most = 8;
        const float See = 130;
        public static LightTable Table;
        public static readonly List<Room> Rooms = new List<Room>();
        /// <summary>Blended state at the camera and the room it stands in, null in the open.</summary>
        public static Place Here;
        public static Room In;
        /// <summary>The six colours of the open air in the order of the shader, w of the first is the brightness of the sides.</summary>
        public static readonly Vector4[] Open = new Vector4[6];

        static readonly Room[] near = new Room[Most];
        static readonly float[] gap = new float[Most];
        static readonly Vector4[] at = new Vector4[Most], size = new Vector4[Most], turn = new Vector4[Most], up = new Vector4[Most], side = new Vector4[Most], down = new Vector4[Most];
        static readonly int AirId = Shader.PropertyToID("_NxAir"), AtId = Shader.PropertyToID("_NxRoomAt"), SizeId = Shader.PropertyToID("_NxRoomSize"), TurnId = Shader.PropertyToID("_NxRoomTurn"), UpId = Shader.PropertyToID("_NxRoomUp"),
            SideId = Shader.PropertyToID("_NxRoomSide"), DownId = Shader.PropertyToID("_NxRoomDown"), RoomsId = Shader.PropertyToID("_NxRooms"), FigureId = Shader.PropertyToID("_NxFigure");
        static Vector3 eyeWas;
        static bool fresh;
        /// <summary>Brightness of the sides at the place where the reflections were taken.</summary>
        public static float Mirror = 1;

        public static void Load()
        {
            var swap = Walkthrough.Swap("-nexus-light");
            var t = swap == null ? Resources.Load<TextAsset>("Data/light") : null;
            if (swap == null && !t) Kit.Lack("Data/light");
            Table = JsonUtility.FromJson<LightTable>(swap != null ? Encoding.UTF8.GetString(swap) : t ? t.text : "{}");
            Rooms.Clear();
            In = null;
            fresh = true;
        }

        /// <summary>Puts the boxes where the layout has the buildings.</summary>
        public static void Build()
        {
            Rooms.Clear();
            foreach (var d in Table.rooms)
            {
                if (d.model.Length == 0) { Add(d, new Vector3(d.at[0], d.at[1], d.at[2]), d.yaw); continue; }
                Vector3 mark = d.near.Length > 0 ? World.At(d.near) : Vector3.zero;
                float best = 9e9f;
                (Vector3 p, float yaw) pick = default;
                foreach (var i in World.Of(d.model))
                {
                    if (d.near.Length == 0) { Put(d, i.p, i.yaw); continue; }
                    float far = (i.p-mark).sqrMagnitude;
                    if (far < best) { best = far; pick = i; }
                }
                if (d.near.Length > 0 && best < 9e8f) Put(d, pick.p, pick.yaw);
            }
        }
        static void Put(LightTable.RoomDef d, Vector3 p, float yaw) => Add(d, p+Quaternion.Euler(0, yaw, 0)*new Vector3(d.at[0], d.at[1], d.at[2]), yaw+d.yaw);

        static void Add(LightTable.RoomDef d, Vector3 c, float yaw)
        {
            float l = d.level[1];
            Rooms.Add(new Room
            {
                Def = d, C = c, Half = new Vector3(d.half[0], d.half[1], d.half[2]), Cos = Mathf.Cos(yaw*Mathf.Deg2Rad), Sin = Mathf.Sin(yaw*Mathf.Deg2Rad), Fog = Kit.Hex(d.fog),
                Up = Tone(d.up, d.level[0], l), Side = Tone(d.side, l, d.open), Down = Tone(d.down, d.level[2], d.fade),
            });
        }

        /// <summary>A colour brought to a brightness, so the table can change one without the other.</summary>
        public static Vector4 Tone(string hex, float level, float w)
        {
            Color c = Kit.Hex(hex);
            float k = level/Mathf.Max(1e-3f, Lum(c));
            return new Vector4(c.r*k, c.g*k, c.b*k, w);
        }
        public static float Lum(Color c) => c.r*.2126f+c.g*.7152f+c.b*.0722f;

        /// <summary>The room at a position, or null.</summary>
        public static Room At(Vector3 p)
        {
            foreach (var r in Rooms) if (r.Outside(p) < 0) return r;
            return null;
        }

        /// <summary>Light on a surface as the shader sees it, without lamps and sun. For checks.</summary>
        public static Vector3 Light(Vector3 p, Vector3 n)
        {
            Vector3 q = Vector3.Scale(n, n);
            Vector3 open = (Vector3)Open[n.x > 0 ? 0 : 1]*q.x+(Vector3)Open[n.y > 0 ? 2 : 3]*q.y+(Vector3)Open[n.z > 0 ? 4 : 5]*q.z, light = open;
            foreach (var r in Rooms)
            {
                float w = Mathf.Clamp01(.5f-r.Outside(p)/r.Def.soft);
                if (w <= 0) continue;
                w = w*w*(3-2*w);
                float mx = r.Cos*n.x-r.Sin*n.z, mz = r.Sin*n.x+r.Cos*n.z;
                Vector3 c = (Vector3)(n.y > 0 ? r.Up : r.Down)*q.y+(Vector3)r.Side*(mx*mx*1.15f+mz*mz*.87f);
                c *= 1-r.Down.w*Mathf.Clamp01((p.y-r.C.y)/r.Half.y*.5f+.5f);
                light = Vector3.Lerp(light, c+open*r.Side.w, w);
            }
            return light;
        }

        /// <summary>
        /// Six colours of the open air from sky, sun and ground. Shaded walls do not only see the sky: they face walls that stand in the sun, and the ground throws light up.
        /// At night the moon does the same in blue and the street lamps shine back from the ground.
        /// </summary>
        public static void Sky(Color top, Color mid, Color low, Color fog, Color sun, Vector3 toLight, float night, Mood mood)
        {
            var g = Table.grade;
            Color skyUp = Color.Lerp(top, mid, .55f)*(1.15f*g.sky), edge = Color.Lerp(mid, low, .5f)*(.82f*Mathf.Lerp(g.side, g.moonSide, night));
            Color earth = mood.Ground, back = earth*(sun*(Mathf.Clamp01(toLight.y)*.55f)+skyUp*.6f);
            Color street = mood.Glow*(g.street*mood.Street*night);
            Vector3 flat = new Vector3(toLight.x, 0, toLight.z);
            float level = 0;
            for (int i = 0; i < 6; i++)
            {
                float s = i%2 == 0 ? 1 : -1;
                Vector3 n = i < 2 ? new Vector3(s, 0, 0) : i < 4 ? new Vector3(0, s, 0) : new Vector3(0, 0, s);
                Color c;
                if (i == 2) c = skyUp;
                else if (i == 3) c = Color.Lerp(fog*.42f, back, g.ground)+street;
                else
                {
                    float away = Mathf.Clamp01(-Vector3.Dot(n, flat))+.25f;
                    c = edge+back*.22f+earth*sun*(g.facade*away*flat.magnitude*mood.Fill)+street*.45f;
                    level += Lum(c)*.25f;
                }
                Open[i] = new Vector4(c.r, c.g, c.b, 0);
            }
            Open[0].w = level;
        }

        static Vector4 Dim(Vector4 c, float k) => new Vector4(c.x*k, c.y*k, c.z*k, c.w);

        /// <summary>Forgets all fading. After a jump the new place is there at once.</summary>
        public static void Snap() => fresh = true;

        /// <summary>Chooses the boxes for the shaders and blends the state at the camera. Returns true when the camera changed into another place.</summary>
        public static bool Tick(Vector3 eye, float dt, Place open, int most)
        {
            most = Mathf.Min(most, Most);
            int n = 0;
            Room inside = null;
            float best = 9e9f;
            foreach (var r in Rooms)
            {
                float d = r.Outside(eye);
                r.Far = d;
                if (d < 0 && r.Half.sqrMagnitude < best) { best = r.Half.sqrMagnitude; inside = r; }
                if (d > See || n == most && d >= gap[n-1]) continue;
                int k = n < most ? n++ : n-1;
                while (k > 0 && gap[k-1] > d) { gap[k] = gap[k-1]; near[k] = near[k-1]; k--; }
                gap[k] = d;
                near[k] = r;
            }
            for (int i = 0; i < n; i++)
            {
                // Far boxes come and go gently: the last one that fits fades out toward the distance of the next.
                var r = near[n-1-i];
                float reach = n == most ? Mathf.Min(See, gap[n-1]+.01f) : See;
                at[i] = new Vector4(r.C.x, r.C.y, r.C.z, Mathf.Max(.05f, r.Def.soft));
                size[i] = new Vector4(r.Half.x, r.Half.y, r.Half.z, r.Def.round ? 1 : 0);
                turn[i] = new Vector4(r.Cos, r.Sin, r.Far < 12 ? 1 : Mathf.Clamp01((reach-r.Far)/14), r.Def.sun);
                float dim = r.Def.stage ? Stage : 1;
                up[i] = Dim(r.Up, dim);
                side[i] = Dim(r.Side, dim);
                down[i] = Dim(r.Down, dim);
            }

            // The picture follows the room as soon as the camera is in the doorway.
            var to = open;
            foreach (var r in Rooms)
            {
                float w = Mathf.Clamp01(.5f-r.Far/2.4f);
                if (w <= 0) continue;
                var d = r.Def;
                to = Place.Toward(to, new Place { Exposure = d.exposure, Low = d.low, High = d.high, Meter = d.meter, Haze = d.haze, Warm = d.warm, Tint = d.tint, Contrast = d.contrast, Colour = d.colour, Figure = d.figure, Inside = d.inside ? 1 : 0, Fog = r.Fog }, w*w*(3-2*w));
            }
            bool jump = fresh || (eye-eyeWas).sqrMagnitude > 22*22, other = inside != In || jump;
            Here = jump ? to : Place.Toward(Here, to, 1-Mathf.Exp(-Mathf.Min(dt, .05f)*2.6f));
            Jumped = jump;
            eyeWas = eye;
            In = inside;
            fresh = false;

            var g = Table.grade;
            Shader.SetGlobalVectorArray(AirId, Open);
            if (n > 0)
            {
                Shader.SetGlobalVectorArray(AtId, at);
                Shader.SetGlobalVectorArray(SizeId, size);
                Shader.SetGlobalVectorArray(TurnId, turn);
                Shader.SetGlobalVectorArray(UpId, up);
                Shader.SetGlobalVectorArray(SideId, side);
                Shader.SetGlobalVectorArray(DownId, down);
            }
            Shader.SetGlobalVector(RoomsId, new Vector4(n, g.bounce, Mathf.Max(.002f, Mirror), g.corner));
            // Figures get a share of the light on the walls around them, a little cooler than the room, so they stay part of the picture.
            Vector3 wall = inside != null ? (Vector3)inside.Side : ((Vector3)Open[0]+(Vector3)Open[1]+(Vector3)Open[4]+(Vector3)Open[5])*.25f;
            float f = g.figure*Here.Figure*(inside != null && inside.Def.stage ? Stage : 1);
            // At night bodies and walls have the same brightness. There figures get more of the light and a stronger edge, or nobody sees who comes.
            float dark = inside == null && !Look.Studio ? Look.Night : 0, edge = g.rim*(1+.5f*dark*Lift);
            f *= 1+.7f*dark*Lift;
            Shader.SetGlobalVector(FigureId, new Vector4(wall.x*f, wall.y*f, wall.z*f, edge/Mathf.Max(.1f, g.figure)));
            return other;
        }
        /// <summary>How much of the extra light figures get at night. Tests compare values, the game leaves it at 1.</summary>
        public static float Lift = 1;
        public static bool Jumped;
        /// <summary>Share of the light without direction on the stage of the atelier. A silhouette needs a dark room.</summary>
        public static float Stage = 1;

        /// <summary>Brightness of the sides at a position, for the reflections.</summary>
        public static float Level(Vector3 p)
        {
            var r = At(p);
            return r != null ? r.Up.w+r.Side.w*Open[0].w : Open[0].w;
        }
    }

    /// <summary>Colour grading and light of a part of the city. Blends while the camera travels.</summary>
    public struct Mood
    {
        public float Warm, Tint, Contrast, Colour, FogShare, Exposure, Dark, Street, Fill, Figure;
        public Color Fog, Ground, Glow;
        /// <summary>Set for presets: their own sky instead of the hour.</summary>
        public LightTable.MoodDef Preset;

        public static Mood Of(LightTable.MoodDef d)
        {
            return new Mood { Warm = d.warm, Tint = d.tint, Contrast = d.contrast, Colour = d.colour, FogShare = d.share, Exposure = d.exposure, Dark = d.dark, Street = d.street, Fill = d.fill, Figure = d.figure, Fog = Kit.Hex(d.fog), Ground = Kit.Hex(d.ground), Glow = Kit.Hex(d.glow), Preset = d.sky != null && d.sky.power > 0 ? d : null };
        }

        /// <summary>First mood of the table whose zone contains the position, otherwise the one called city.</summary>
        public static Mood At(Vector3 p)
        {
            foreach (var m in Ambience.Table.moods) if (m.zone.Length > 0 && World.In(m.zone, p)) return Of(m);
            return Named("city");
        }
        public static Mood Named(string name)
        {
            foreach (var m in Ambience.Table.moods) if (m.name == name) return Of(m);
            return Of(new LightTable.MoodDef());
        }
        public static Mood Toward(Mood a, Mood b, float k)
        {
            float M(float x, float y) => x+(y-x)*k;
            Color C(Color x, Color y) => Color.Lerp(x, y, k);
            return new Mood
            {
                Warm = M(a.Warm, b.Warm), Tint = M(a.Tint, b.Tint), Contrast = M(a.Contrast, b.Contrast), Colour = M(a.Colour, b.Colour), FogShare = M(a.FogShare, b.FogShare), Exposure = M(a.Exposure, b.Exposure), Dark = M(a.Dark, b.Dark),
                Street = M(a.Street, b.Street), Fill = M(a.Fill, b.Fill), Figure = M(a.Figure, b.Figure), Fog = C(a.Fog, b.Fog), Ground = C(a.Ground, b.Ground), Glow = C(a.Glow, b.Glow), Preset = b.Preset,
            };
        }
    }
}
