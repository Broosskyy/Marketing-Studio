using System.Collections.Generic;
using Nexus.Net;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Shows an arena. Every solid of the shared arena data gets a dressed body of exactly the same size, so that what one sees is what
    /// the server calculates with. Everything decorative stands outside the walls or is too thin to matter.
    /// </summary>
    public sealed class ArenaSet : MonoBehaviour
    {
        sealed class Style
        {
            public string Wall, Trim, Body, Body2, Cap, Floor, Inlay, Metal;
        }

        static readonly Style[] styles =
        {
            new Style { Wall = "limestone", Trim = "copper", Body = "plaster_ochre", Body2 = "plaster_rose", Cap = "limestone_dark", Floor = "paving", Inlay = "paving_dark", Metal = "steel_dark" },
            new Style { Wall = "limestone_dark", Trim = "brass", Body = "plaster_white", Body2 = "ceramic_teal", Cap = "patina", Floor = "paving_dark", Inlay = "limestone", Metal = "iron_black" },
            new Style { Wall = "concrete", Trim = "copper", Body = "concrete_dark", Body2 = "patina", Cap = "steel", Floor = "concrete", Inlay = "concrete_dark", Metal = "steel_dark" },
        };

        /// <summary>Far away from the city, the showroom and the block world.</summary>
        public static readonly Vector3 Home = new Vector3(-2600, 0, 1400);
        public Arena Data { get; private set; }
        readonly List<Material> zones = new List<Material>();
        readonly List<Transform> pads = new List<Transform>();
        Style look;
        Blocks blocks;
        Vector3 side;
        float pulse;

        public static Vector3 P(V3 v) => Home+new Vector3(v.X, v.Y, v.Z);
        public static V3 Q(Vector3 v) => new V3(v.x-Home.x, v.y-Home.y, v.z-Home.z);
        static Vector3 L(V3 v) => new Vector3(v.X, v.Y, v.Z);

        public static ArenaSet Make(Transform parent, Arena a)
        {
            var s = Kit.Child(parent, "arena_"+a.Id).gameObject.AddComponent<ArenaSet>();
            s.transform.position = Home;
            s.Data = a;
            s.look = styles[Arenas.IndexOf(a.Id)%styles.Length];
            s.Dress();
            return s;
        }

        void Dress()
        {
            blocks = new Blocks();
            foreach (var p in Data.Spawns) if (p.Team == 0) side += L(p.P);
            side.y = 0;
            side = side.normalized;
            foreach (var s in Data.Solids) Solid(s);
            foreach (var z in Data.Zones) Zone(z);
            Ground();
            blocks.Build(transform);
            foreach (var p in Data.Pads) Pad(p);
            foreach (var s in Data.Solids) if (s.Tag == "wall") Behind(s);
            Lamps();
            Skyline();
        }

        /// <summary>White light on one half, amber on the other one, to help finding one's way. Teal and coral are kept for friend and foe.</summary>
        string Glow(Vector3 at) => Data.Id != "breakwater" && Vector3.Dot(at, side) > 3 ? "sign_white" : "sign_amber";

        void Solid(Solid s)
        {
            Vector3 a = L(s.Min), b = L(s.Max);
            if (s.Ramp > 0)
            {
                Ramp(a, b, s.Ramp);
                return;
            }
            switch (s.Tag)
            {
                case "wall": Wall(a, b); break;
                case "block": Building(a, b); break;
                case "crate": Crate(a, b); break;
                case "cover": Cover(a, b); break;
                case "pillar": Pillar(a, b); break;
                case "deck": Deck(a, b); break;
                default: Floor(a, b); break;
            }
        }

        static Vector3 Along(Vector3 size) => size.x >= size.z ? Vector3.right : Vector3.forward;

        /// <summary>A band around a box at some height, standing out a little.</summary>
        void Band(string material, Vector3 a, Vector3 b, float y0, float y1, float grow, float bevel = .02f) => blocks.Box(material, new Vector3(a.x-grow, y0, a.z-grow), new Vector3(b.x+grow, y1, b.z+grow), bevel);

        void Wall(Vector3 a, Vector3 b)
        {
            Vector3 size = b-a, d = Along(size), mid = (a+b)*.5f;
            float ground = Mathf.Max(a.y, Data.Id == "locks" ? a.y : 0), top = b.y;
            blocks.Box(look.Wall, a, b, .06f);
            Band(look.Cap, a, b, top-.02f, top+.28f, .14f, .05f);
            Band(look.Cap, a, b, ground, Mathf.Max(ground, 0)+.4f, .05f);
            Band(look.Trim, a, b, 4.1f, 4.24f, .035f);
            Band(Glow(mid), a, b, 4.28f, 4.34f, .03f, .01f);
            float length = Vector3.Dot(size, d);
            Vector3 thick = (Vector3.one-d-Vector3.up)*.5f;
            int n = Mathf.Max(1, Mathf.RoundToInt(length/6));
            for (int i = 0; i <= n; i++)
            {
                Vector3 c = mid+d*(length*(i/(float)n-.5f));
                Vector3 half = d*.35f+Vector3.Scale(size, thick)+(Vector3.one-d-Vector3.up)*.09f;
                blocks.Box(look.Wall, new Vector3(c.x-half.x, ground, c.z-half.z), new Vector3(c.x+half.x, top, c.z+half.z), .04f);
                if (i == n) break;
                // A recessed panel between two pilasters.
                c += d*(length/n*.5f);
                half = d*(length/n*.5f-1)+Vector3.Scale(size, thick)+(Vector3.one-d-Vector3.up)*.03f;
                blocks.Box(i%3 == 1 ? look.Body2 : look.Body, new Vector3(c.x-half.x, 1.1f, c.z-half.z), new Vector3(c.x+half.x, 3.7f, c.z+half.z), .03f);
            }
        }

        void Building(Vector3 a, Vector3 b)
        {
            Vector3 mid = (a+b)*.5f;
            blocks.Box(Vector3.Dot(mid, side) > 0 ? look.Body : look.Body2, a, b, .08f);
            Band(look.Cap, a, b, a.y, a.y+.45f, .05f, .03f);
            Band(look.Trim, a, b, b.y-.5f, b.y-.42f, .05f);
            Band(Glow(mid), a, b, b.y-.4f, b.y-.35f, .035f, .01f);
            Band(look.Cap, a, b, b.y-.22f, b.y, .1f, .04f);
            for (int k = 0; k < 4; k++)
            {
                bool x = k < 2;
                float s = k%2 == 0 ? -1 : 1, length = x ? b.z-a.z : b.x-a.x;
                int n = Mathf.FloorToInt((length-.8f)/2.2f);
                for (int i = 0; i < n; i++)
                {
                    float t = (i-(n-1)*.5f)*2.2f;
                    Vector3 c = x ? new Vector3(s < 0 ? a.x : b.x, a.y, mid.z+t) : new Vector3(mid.x+t, a.y, s < 0 ? a.z : b.z);
                    Window(c, x, a.y+.9f, Mathf.Min(b.y-.8f, a.y+2.6f), i%4 == 2);
                }
            }
        }

        void Window(Vector3 c, bool x, float y0, float y1, bool shutter)
        {
            void Panel(string m, float wide, float grow, float down, float up) => blocks.Box(m, new Vector3(c.x-(x ? grow : wide), y0-down, c.z-(x ? wide : grow)), new Vector3(c.x+(x ? grow : wide), y1+up, c.z+(x ? wide : grow)), .015f);
            Panel(look.Metal, .78f, .05f, .08f, .08f);
            Panel(shutter ? look.Trim : "glass", .68f, .06f, -.02f, -.02f);
            if (!shutter) Panel(look.Metal, .03f, .07f, 0, 0);
        }

        void Crate(Vector3 a, Vector3 b)
        {
            Vector3 size = b-a;
            var m = Kit.Spawn("city/crate", transform);
            m.transform.localPosition = new Vector3((a.x+b.x)*.5f, a.y, (a.z+b.z)*.5f);
            m.transform.localScale = size;
            foreach (var c in m.GetComponentsInChildren<Collider>()) Destroy(c);
        }

        void Cover(Vector3 a, Vector3 b)
        {
            blocks.Box(look.Wall, a, b, .05f);
            Band(look.Cap, a, b, b.y-.14f, b.y, .05f, .03f);
            Band(look.Cap, a, b, a.y, a.y+.16f, .04f);
            Band(Glow((a+b)*.5f), a, b, b.y-.2f, b.y-.16f, .015f, .005f);
        }

        void Pillar(Vector3 a, Vector3 b)
        {
            blocks.Box(look.Body, a, b, .16f);
            Band(look.Cap, a, b, a.y, a.y+.5f, .06f, .05f);
            Band(look.Trim, a, b, b.y-1.1f, b.y-1, .04f);
            Band(look.Cap, a, b, b.y-.3f, b.y, .1f, .06f);
            if (b.y-a.y < 4) return;
            Band(look.Metal, a, b, a.y+2.9f, a.y+3.3f, .05f);
            Band(Glow((a+b)*.5f), a, b, a.y+3.04f, a.y+3.16f, .07f, .01f);
        }

        void Deck(Vector3 a, Vector3 b)
        {
            blocks.Box(look.Metal, a, new Vector3(b.x, b.y-.04f, b.z), .04f);
            Inner(look.Floor, a, b, .22f, b.y-.05f, b.y);
            Band(look.Trim, a, b, b.y-.16f, b.y-.1f, .03f);
            Vector3 mid = (a+b)*.5f;
            Band(Glow(mid), a, b, b.y-.24f, b.y-.2f, .015f, .005f);
            if (a.y < 1) return;
            // The deck floats. Emitters below show why it stays up.
            float nx = Mathf.Max(1, Mathf.Round((b.x-a.x)/4)), nz = Mathf.Max(1, Mathf.Round((b.z-a.z)/4));
            for (int i = 0; i < nx; i++)
                for (int k = 0; k < nz; k++)
                {
                    var c = new Vector3(a.x+(b.x-a.x)*(i+.5f)/nx, a.y, a.z+(b.z-a.z)*(k+.5f)/nz);
                    blocks.Box(look.Trim, c-new Vector3(.7f, .1f, .7f), c+new Vector3(.7f, 0, .7f), .05f);
                    blocks.Box("sign_teal", c-new Vector3(.45f, .13f, .45f), c+new Vector3(.45f, -.05f, .45f), .02f);
                }
        }

        void Inner(string material, Vector3 a, Vector3 b, float edge, float y0, float y1) => blocks.Box(material, new Vector3(a.x+edge, y0, a.z+edge), new Vector3(b.x-edge, y1, b.z-edge), .01f);

        void Floor(Vector3 a, Vector3 b)
        {
            blocks.Box(look.Floor, a, b, .03f);
            // Thin inlays divide the surface into fields.
            float y = b.y+.006f;
            for (float x = Mathf.Ceil(a.x/8)*8; x < b.x; x += 8) Strip(look.Inlay, new Vector3(x-.14f, y, a.z), new Vector3(x+.14f, y, b.z));
            for (float z = Mathf.Ceil(a.z/8)*8; z < b.z; z += 8) Strip(look.Inlay, new Vector3(a.x, y+.001f, z-.14f), new Vector3(b.x, y+.001f, z+.14f));
        }

        void Strip(string material, Vector3 a, Vector3 b) => blocks.Plate(material, Vector3.up, a, new Vector3(b.x, a.y, a.z), b, new Vector3(a.x, a.y, b.z));

        void Ramp(Vector3 a, Vector3 b, int kind)
        {
            Vector3 d = kind == 1 ? Vector3.right : kind == 2 ? Vector3.left : kind == 3 ? Vector3.forward : Vector3.back, across = Vector3.Cross(Vector3.up, d);
            blocks.Wedge(look.Floor, look.Wall, a, b, d);
            Vector3 size = b-a, mid = (a+b)*.5f, slope = d*Mathf.Abs(Vector3.Dot(size, d))+Vector3.up*size.y;
            float length = slope.magnitude, wide = Mathf.Abs(Vector3.Dot(size, across))*.5f;
            slope /= length;
            Vector3 n = Vector3.Cross(slope, across);
            n = n.y < 0 ? -n : n;
            Vector3 foot = new Vector3(mid.x, a.y, mid.z)-d*(Mathf.Abs(Vector3.Dot(size, d))*.5f)+n*.01f;
            for (float t = .35f; t < length-.1f; t += .7f) Slat(look.Inlay, foot+slope*t, slope*.05f, across*(wide-.25f), n);
            foreach (int s in new[] { -1, 1 }) Slat(look.Trim, foot+slope*(length*.5f)+across*(s*(wide-.1f)), slope*(length*.5f), across*.07f, n);
        }

        void Slat(string material, Vector3 c, Vector3 u, Vector3 v, Vector3 n) => blocks.Plate(material, n, c-u-v, c+u-v, c+u+v, c-u+v, .5f);

        void Zone(Zone z)
        {
            Vector3 c = L(z.P)+Vector3.up*.012f;
            blocks.Ring(look.Trim, c, z.R-.12f, z.R);
            blocks.Ring(look.Trim, c, z.R*.42f, z.R*.42f+.07f);
            var disc = Fx.Surface(transform, Fx.Quad, 4, Color.white, Color.white*.4f, new Vector4(.22f, 0, 0, 0));
            disc.transform.localPosition = c+Vector3.up*.03f;
            disc.transform.localRotation = Quaternion.LookRotation(Vector3.down);
            disc.transform.localScale = Vector3.one*z.R*2;
            zones.Add(disc.sharedMaterial);
        }

        /// <summary>Colour of a zone, set from its owner in every frame.</summary>
        public void Paint(int zone, Color c)
        {
            if (zone >= zones.Count) return;
            zones[zone].SetColor("_ColorA", c);
            zones[zone].SetColor("_ColorB", c*.35f);
        }

        void Pad(Pad p)
        {
            var m = Kit.Spawn("city/pk_bumper", transform);
            m.transform.localPosition = L(p.P)+Vector3.down*.12f;
            m.transform.localScale = new Vector3(p.R/1.5f, 1, p.R/1.5f);
            foreach (var c in m.GetComponentsInChildren<Collider>()) Destroy(c);
            pads.Add(m.transform);
        }

        void Update()
        {
            pulse -= Time.deltaTime;
            if (pulse > 0) return;
            pulse = 1.1f;
            foreach (var p in pads) Fx.Ring(p.position+Vector3.up*.35f, Vector3.up, .3f, 1.5f, .9f, Fx.Teal, Fx.White, .12f);
        }

        // ---- surroundings
        void Ground()
        {
            float x = Data.HalfX, z = Data.HalfZ, far = 46;
            blocks.Box("paving_dark", new Vector3(-x-far, -4, z), new Vector3(x+far, -.05f, z+far), .05f);
            blocks.Box("paving_dark", new Vector3(-x-far, -4, -z-far), new Vector3(x+far, -.05f, -z), .05f);
            blocks.Box("paving_dark", new Vector3(-x-far, -4, -z), new Vector3(-x, -.05f, z), .05f);
            blocks.Box("paving_dark", new Vector3(x, -4, -z), new Vector3(x+far, -.05f, z), .05f);
            blocks.Plate("water", Vector3.up, new Vector3(-900, -2.6f, -900), new Vector3(-900, -2.6f, 900), new Vector3(900, -2.6f, 900), new Vector3(900, -2.6f, -900));
        }

        void Put(string model, Vector3 at, float yaw, float scale = 1)
        {
            if (!Kit.Has("city/"+model)) return;
            var m = Kit.Spawn("city/"+model, transform);
            m.transform.localPosition = at;
            m.transform.localRotation = Quaternion.Euler(0, yaw, 0);
            m.transform.localScale = Vector3.one*scale;
            foreach (var c in m.GetComponentsInChildren<Collider>()) Destroy(c);
        }

        /// <summary>Houses and trees look over the walls.</summary>
        void Behind(Solid s)
        {
            Vector3 a = L(s.Min), b = L(s.Max), size = b-a, d = Along(size), mid = (a+b)*.5f, outward = Kit.Flat(mid-d*Vector3.Dot(mid, d)).normalized;
            float length = Vector3.Dot(size, d), yaw = Mathf.Atan2(-outward.x, -outward.z)*Mathf.Rad2Deg;
            string[] houses = { "house_a", "house_c", "house_b", "house_d" };
            int n = Mathf.Max(1, Mathf.FloorToInt(length/19));
            for (int i = 0; i < n; i++)
            {
                Vector3 c = mid+d*((i-(n-1)*.5f)*19);
                c.y = -.05f;
                Put(houses[(i+(int)(mid.x+mid.z+200))%4], c+outward*11.5f, yaw);
                if (i < n-1) Put(i%2 == 0 ? "tree_plane" : "tree_ginkgo", c+d*9.5f+outward*5.5f, i*70);
            }
        }

        void Lamps()
        {
            float x = Data.HalfX, z = Data.HalfZ;
            for (int i = 0; i < 8; i++)
            {
                bool wide = i < 4;
                float s = i%2 == 0 ? -1 : 1, t = i%4 < 2 ? -.5f : .5f;
                Vector3 p = wide ? new Vector3(x*t, 0, s*(z+.9f)) : new Vector3(s*(x+.9f), 0, z*t);
                Put("street_lamp_tall", p, wide ? s < 0 ? 0 : 180 : s < 0 ? 90 : -90);
                var l = Kit.Child(transform, "lamp", p*.93f+Vector3.up*8.4f).gameObject.AddComponent<Light>();
                l.type = LightType.Point;
                l.color = new Color(1, .82f, .58f);
                l.intensity = 9;
                l.range = 20;
                l.shadows = LightShadows.None;
            }
        }

        void Skyline()
        {
            string[] towers = { "tower_sail", "tower_arbor", "tower_lantern", "tower_spindle", "tower_ziggurat", "tower_gate" };
            for (int i = 0; i < towers.Length; i++)
            {
                var d = Quaternion.Euler(0, 25+i*61, 0)*Vector3.forward;
                Put(towers[i], d*(170+i%3*45)+Vector3.down*3, 25+i*61+180);
            }
        }
    }
}
