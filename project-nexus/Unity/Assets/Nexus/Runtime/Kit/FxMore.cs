using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>What was hit. Decides dust, sparks, splinters and the mark that stays.</summary>
    public enum Ground { Stone, Metal, Wood, Glass, Soil, Plant, Water, Cloth, Pixel, Energy }
    /// <summary>Weapon families as far as the flash is concerned.</summary>
    public enum MuzzleKind { Pistol, Rifle, Shotgun, Heavy, Precision, Energy, Pixel, Silent }

    /// <summary>Composed effects and the budgets. See the list at the top of Fx.cs.</summary>
    public sealed partial class Fx
    {
        const float Shrink = .5f, Spring = .38f, Grip = .62f;

        /// <summary>One thrown particle. Heavy ones know the floor below and are thrown again when they reach it.</summary>
        struct Piece
        {
            public Puff Kind;
            public Vector3 At, V;
            public float Size, Life, Floor, Due;
            public Color Colour;
            public int Left;
        }
        readonly List<Piece> bounces = new List<Piece>();
        int alive;

        /// <summary>Living particles of all shared systems and open surfaces, for the performance panel.</summary>
        public static int Particles => me ? me.alive : 0;
        public static int Surfaces => me ? me.live.Count : 0;

        // ---------------------------------------------------------------- budgets
        void Count()
        {
            alive = 0;
            foreach (var s in sys) alive += s.particleCount;
        }

        /// <summary>Makes room for one more surface: the oldest that is not a mark on the ground ends first.</summary>
        void Room()
        {
            if (live.Count < Profiles.Now.Surfaces) return;
            int old = 0;
            for (int i = 0; i < live.Count; i++) if (live[i].Fade || live[i].Quick > 0) { old = i; break; }
            Drop(live[old]);
            live.RemoveAt(old);
        }

        // ---------------------------------------------------------------- particles that bounce without physics
        void Throw(Piece p)
        {
            var system = sys[(int)p.Kind];
            float life = p.Life;
            if (p.Left > 0 && !float.IsInfinity(p.Floor) && bounces.Count < 500)
            {
                float g = -Physics.gravity.y*system.main.gravityModifier.constant;
                float t = Bounce.Lands(p.At.y-p.Floor, p.V.y, g);
                if (t < life*.9f && t > .02f)
                {
                    life = t;
                    var next = p;
                    next.At = new Vector3(p.At.x+p.V.x*t, p.Floor, p.At.z+p.V.z*t);
                    next.V = new Vector3(p.V.x*Grip, Bounce.Up(p.V.y, g, t, Spring), p.V.z*Grip);
                    next.Size = p.Size*Shrink*1.15f;
                    next.Life = (p.Life-t)*.8f;
                    next.Left--;
                    next.Due = Time.time+t;
                    if (next.V.y > .4f && next.Life > .08f) bounces.Add(next);
                }
            }
            var e = new ParticleSystem.EmitParams { position = p.At, velocity = p.V, startSize = p.Size, startLifetime = life, startColor = p.Colour, rotation = Kit.R(0, 360) };
            if (p.Kind == Puff.Chip) e.rotation3D = Random.rotation.eulerAngles;
            system.Emit(e, 1);
        }

        void Bounces()
        {
            float now = Time.time;
            for (int i = bounces.Count-1; i >= 0; i--)
            {
                var p = bounces[i];
                if (p.Due > now) continue;
                bounces[i] = bounces[bounces.Count-1];
                bounces.RemoveAt(bounces.Count-1);
                Throw(p);
            }
        }

        // ---------------------------------------------------------------- surfaces
        static Item Put(Mesh mesh, int mode, Vector3 pos, float from, float to, float life, Color a, Color b, Vector4 p)
        {
            var i = me.Get(mesh, mode);
            i.T.position = pos;
            i.S0 = Vector3.one*from;
            i.S1 = Vector3.one*to;
            i.Span = life;
            i.A = a;
            i.B = b;
            i.P = p;
            return i;
        }
        static void Decal(int mode, Vector3 pos, Vector3 normal, float size, float life, Color a, Color b, Vector4 p)
        {
            var i = Put(quad, mode, pos+normal*Kit.R(.015f, .03f), size, size, life, a, b, p);
            i.T.rotation = Quaternion.LookRotation(-normal)*Quaternion.Euler(0, 0, Kit.R(0, 360));
            i.Fade = false;
            me.decals.Enqueue(i);
            if (me.decals.Count <= Profiles.Now.Surfaces/2) return;
            var old = me.decals.Dequeue();
            if (live_(old)) old.Age = old.Span;
        }
        static void Pressure(Vector3 pos, float size, float life, Color tint, float power) => Put(sphere, 23, pos, size*.15f, size, life, tint, tint, new Vector4(power, 0, 0, 0));

        // ---------------------------------------------------------------- energy
        /// <summary>Beam with a white core, a wound sheath and an impact. Call it every frame with a short life for a steady beam.</summary>
        public static void Ray(Vector3 a, Vector3 b, float width, Color core, Color sheath, float life = .12f, bool impact = true)
        {
            if (!me) return;
            Beam(a, b, width, life, core, sheath);
            if (Profiles.Now.Tier > 0)
            {
                var i = me.Get(cross, 18);
                i.Beam = true;
                i.Va = a;
                i.Vb = b;
                i.S0 = new Vector3(width*2.6f, width*2.6f, 1);
                i.S1 = new Vector3(width*1.6f, width*1.6f, 1);
                i.Span = life;
                i.A = core;
                i.B = sheath;
                i.P.x = Mathf.Max(1, Vector3.Distance(a, b)*.5f);
            }
            if (!impact) return;
            Vector3 back = (a-b).normalized;
            Flare(b+back*.1f, width*3.4f, life, core, sheath);
            Emit(Puff.Spark, b, back, .5f, 3, 9, .06f, .35f, sheath);
            Light(b+back*.4f, sheath, 9, 7, Mathf.Max(life, .08f));
        }

        /// <summary>Bolt of several jagged pieces with thinner branches.</summary>
        public static void Lightning(Vector3 a, Vector3 b, float width, Color core, Color glow, float life = .22f, int forks = 2)
        {
            if (!me) return;
            float length = Vector3.Distance(a, b);
            if (length < .05f) return;
            int parts = Mathf.Clamp((int)(length/4)+2, 2, Profiles.Now.Tier > 1 ? 7 : 4);
            Vector3 last = a, along = (b-a)/length;
            for (int k = 1; k <= parts; k++)
            {
                float t = k/(float)parts;
                Vector3 side = Vector3.ProjectOnPlane(Random.onUnitSphere, along)*length*.07f*Mathf.Sin(t*Mathf.PI);
                Vector3 p = k == parts ? b : Vector3.Lerp(a, b, t)+side;
                Beam(last, p, width*(1.1f-t*.35f), life*Kit.R(.75f, 1.1f), core, glow, true);
                if (k < parts && k <= forks) Beam(p, p+(along+Random.onUnitSphere*.8f).normalized*length*Kit.R(.12f, .26f), width*.45f, life*.7f, core, glow, true);
                last = p;
            }
            if (length > 60) return;   // far bolts of the sky are lit by the sky itself
            Flare(b, width*5, life*.7f, core, glow);
            Light(b, glow, 14, 5+length*.4f, life);
            Emit(Puff.Spark, b, -along, .6f, 6, 8, .05f, .5f, glow);
        }

        /// <summary>Pressure wave: bends the picture, throws a ring and dust along the ground.</summary>
        public static void Shock(Vector3 pos, float radius, float life, Color colour)
        {
            if (!me) return;
            Meadow.Gust(pos, radius*1.4f, .8f);
            Pressure(pos, radius*2, life, Color.black, .13f);      // only the air bends, a visible sphere would be a shield
            if (!Kit.Ground(pos, out var h, .5f, radius)) return;
            Ring(h.point, h.normal, radius*.1f, radius, life, colour, colour*.5f, .16f);
            Ring(h.point, h.normal, radius*.05f, radius*.7f, life*1.3f, colour*.6f, colour*.3f, .4f);
            int n = Profiles.Now.Tier > 1 ? 14 : 7;
            for (int k = 0; k < n; k++)
            {
                Vector3 d = Quaternion.AngleAxis(k*360f/n+Kit.R(-8, 8), h.normal)*Vector3.ProjectOnPlane(Vector3.forward, h.normal).normalized;
                Emit(Puff.Dust, h.point+d*radius*.25f, d+h.normal*.12f, .08f, 1, radius*1.3f, radius*.28f, 1.1f, new Color(.78f, .73f, .65f, .45f));
            }
        }

        public static void Plasma(Vector3 pos, float size, float life, Color a, Color b, Transform follow = null)
        {
            if (!me) return;
            var i = Put(sphere, 22, pos, size*.35f, size, life, a, b, Vector4.zero);
            i.Follow = follow;
            if (follow) i.Offset = follow.InverseTransformPoint(pos);
        }

        // ---------------------------------------------------------------- matter and space
        /// <summary>Ice on a surface. It stays for life seconds and fades.</summary>
        public static void Frost(Vector3 pos, Vector3 normal, float size, float life = 6)
        {
            if (!me) return;
            Color ice = Kit.Hex("#DDF4FF", 1.3f), blue = Kit.Hex("#5FA8D8", .8f);
            Decal(19, pos, normal, size, life, ice, blue, new Vector4(1, 0, 0, 0));
            Ring(pos, normal, size*.1f, size*.62f, .35f, ice*1.6f, blue*2, .3f);
            Emit(Puff.Dust, pos, normal, .7f, 5, 1.1f, size*.5f, 1.6f, new Color(.82f, .92f, 1, .4f), size*.3f);
            Emit(Puff.Glow, pos, normal, .8f, 6, 2.4f, .07f, .9f, ice*1.4f, size*.3f);
        }

        /// <summary>Light bends around a dark point. Power 1 is strong.</summary>
        public static void Lens(Vector3 pos, float size, float life, float power = 1)
        {
            if (!me) return;
            var i = Put(quad, 20, pos, size*.5f, size, life, Kit.Hex("#FFE6C0", 1.6f), Kit.Hex("#A05CFF", 1.4f), new Vector4(power, 0, 0, 0));
            i.Face = true;
            int n = Mathf.CeilToInt(8*Density);
            for (int k = 0; k < n; k++)
            {
                Vector3 d = Random.onUnitSphere;
                Emit(Puff.Glow, pos+d*size*.75f, -d, 0, 1, size*1.7f, .10f, .45f, Violet);
            }
        }

        /// <summary>Rip into the other dimension, seen best from the direction it faces.</summary>
        public static void Tear(Vector3 pos, Vector3 facing, float size, float life, Color rim, Color inside)
        {
            if (!me) return;
            var i = Put(quad, 21, pos, size, size, life, rim, inside, Vector4.zero);
            i.T.rotation = Quaternion.LookRotation(facing.sqrMagnitude > .001f ? -facing : Vector3.forward);
            i.Open = true;
            Warp(pos, size*1.3f, .4f, .05f);
            Light(pos+facing.normalized*.5f, rim, 8*size, size*4, life);
            Emit(Puff.Pixel, pos, facing, .7f, 10, 4, .12f, 1, Color.white, size*.25f);
        }

        /// <summary>Smoke lit by sun and sky.</summary>
        public static void Smoke(Vector3 pos, float size, Color colour, int count = 5, float life = 2)
        {
            Emit(Puff.Smoke, pos, Vector3.up, .45f, count, .8f+size*.3f, size, life, colour, size*.3f);
        }

        // ---------------------------------------------------------------- weapons
        static void Star(Transform at, float size, float life, Color a, Color b, float spikes, float reach, float core)
        {
            var i = Put(quad, 24, at.position+at.forward*.06f, size, size*.7f, life, a, b, new Vector4(spikes, reach, core, 0));
            i.Face = true;
            i.Follow = at;
            i.Offset = at.InverseTransformPoint(i.T.position);
        }
        static void Jet(Transform at, float length, float width, float life, Color a, Color b) => Beam(at.position, at.position+at.forward*length, width, life, a, b);

        /// <summary>Flash that fits a weapon.</summary>
        public static void Muzzle(Transform at, WeaponDef d, Color c)
        {
            var kind = d.Mode == FireMode.Charge || d.Mode == FireMode.Projectile ? MuzzleKind.Energy
                : d.Pellets > 1 ? MuzzleKind.Shotgun
                : d.Zoom >= 4 ? MuzzleKind.Precision
                : d.Aim == "aim_pistol" ? MuzzleKind.Pistol : MuzzleKind.Rifle;
            Muzzle(at, kind, c, .35f+d.Kick*.16f);
        }

        /// <summary>Muzzle flash by weapon family. Short and never brighter than the target behind it.</summary>
        public static void Muzzle(Transform at, MuzzleKind kind, Color c, float size)
        {
            if (!me || !at) return;
            Vector3 p = at.position, f = at.forward;
            Color hot = c*1.4f, dim = c*.6f, grey = new Color(.8f, .78f, .74f, .35f);
            switch (kind)
            {
                case MuzzleKind.Shotgun:
                    Star(at, size*2.4f, .07f, hot, dim, 7, .6f, .30f);
                    Emit(Puff.Spark, p, f, .30f, 10, 15, .05f, .22f, c);
                    Emit(Puff.Smoke, p, f, .35f, 3, 3, .45f*size, .8f, grey);
                    break;
                case MuzzleKind.Heavy:
                    Star(at, size*3, .09f, hot, dim, 5, .9f, .36f);
                    Jet(at, size*2.4f, size*.5f, .08f, hot, dim);
                    Emit(Puff.Smoke, p, f, .5f, 5, 3.4f, .7f*size, 1.3f, grey);
                    Warp(p+f*.4f, size*2.4f, .16f, .04f);
                    break;
                case MuzzleKind.Precision:
                    Star(at, size*1.9f, .06f, hot, dim, 4, 1, .16f);
                    Jet(at, size*4, size*.20f, .07f, hot, dim);
                    Emit(Puff.Smoke, p, f, .08f, 3, 4.5f, .3f*size, .9f, grey);
                    break;
                case MuzzleKind.Energy:
                    Plasma(p+f*.05f, size*.5f, .09f, hot, c, at);
                    Ring(p+f*.12f, f, size*.08f, size*.55f, .14f, hot, dim, .25f);
                    Emit(Puff.Glow, p, f, .35f, 3, 3, .12f*size, .25f, c);
                    break;
                case MuzzleKind.Pixel:
                    Star(at, size*1.6f, .06f, hot, dim, 4, .5f, .3f);
                    Emit(Puff.Pixel, p, f, .35f, 5, 6, .07f, .35f, Color.white);
                    break;
                case MuzzleKind.Silent:
                    Emit(Puff.Smoke, p, f, .2f, 2, 1.8f, .22f*size, .7f, grey);
                    return;   // no light, no star: that is the point of it
                default:
                    bool rifle = kind == MuzzleKind.Rifle;
                    Star(at, size*(rifle ? 1.9f : 1.5f), .05f, hot, dim, rifle ? 5 : 3, rifle ? .8f : .5f, .24f);
                    Emit(Puff.Spark, p, f, .16f, rifle ? 4 : 2, 14, .04f, .14f, c);
                    Emit(Puff.Smoke, p, f, .25f, 1, 2.2f, .28f*size, .55f, grey);
                    break;
            }
            Light(p, c, (kind == MuzzleKind.Heavy ? 9 : 5)*size, 7, .06f);
        }

        // ---------------------------------------------------------------- impacts
        static readonly Dictionary<int, Ground> known = new Dictionary<int, Ground>();
        static readonly (string word, Ground ground)[] words =
        {
            ("glass", Ground.Glass), ("window", Ground.Glass), ("water", Ground.Water), ("tree", Ground.Wood), ("trunk", Ground.Wood), ("wood", Ground.Wood), ("crate", Ground.Wood), ("bench", Ground.Wood),
            ("bush", Ground.Plant), ("grass", Ground.Plant), ("fern", Ground.Plant), ("hedge", Ground.Plant), ("terrain", Ground.Soil), ("rock", Ground.Stone), ("cliff", Ground.Stone),
            ("car", Ground.Metal), ("van", Ground.Metal), ("tram", Ground.Metal), ("tank", Ground.Metal), ("lamp", Ground.Metal), ("rail", Ground.Metal), ("container", Ground.Metal), ("metal", Ground.Metal), ("steel", Ground.Metal), ("gantry", Ground.Metal), ("robot", Ground.Metal), ("bus", Ground.Metal),
            ("awning", Ground.Cloth), ("tent", Ground.Cloth), ("banner", Ground.Cloth), ("pixel", Ground.Pixel), ("voxel", Ground.Pixel),
        };

        /// <summary>Surface of a hit, read from the names of the object and its parents. Remembered per collider.</summary>
        public static Ground On(RaycastHit hit) => On(hit.collider);
        public static Ground On(Collider c)
        {
            if (!c) return Ground.Stone;
            int id = c.GetInstanceID();
            if (known.TryGetValue(id, out var g)) return g;
            if (known.Count > 4000) known.Clear();
            g = Ground.Stone;
            var t = c.transform;
            for (int up = 0; up < 4 && t; up++, t = t.parent)
            {
                string name = t.name.ToLowerInvariant();
                int k = global::System.Array.FindIndex(words, w => name.Contains(w.word));
                if (k < 0) continue;
                g = words[k].ground;
                break;
            }
            return known[id] = g;
        }

        /// <summary>Impact by surface: particles and a mark that stays. Power 1 is a rifle bullet.</summary>
        public static void Hit(Vector3 pos, Vector3 normal, Ground ground, float power = 1, bool crit = false)
        {
            if (!me) return;
            float s = Mathf.Sqrt(Mathf.Max(.2f, power));
            Color warm = Kit.Hex("#FFD9A0", 2);
            void Mark(Color rim, float cracks, float heat, float size) => Decal(25, pos, normal, size*s, 14, warm, rim, new Vector4(cracks, heat, 0, 0));
            void Dust(Color c, int n, float size) => Emit(Puff.Dust, pos, normal, .35f, n, 1.6f*s, size*s, .8f, c);
            switch (ground)
            {
                case Ground.Metal:
                    Emit(Puff.Spark, pos, normal, .5f, 10, 10*s, .05f, .5f, warm);
                    Mark(new Color(.45f, .46f, .48f), 0, 1, .16f);
                    break;
                case Ground.Wood:
                    Dust(new Color(.62f, .48f, .33f, .5f), 2, .3f);
                    Emit(Puff.Chip, pos, normal, .45f, 4, 4*s, .035f, .9f, Color.white);
                    Mark(new Color(.55f, .40f, .25f), 0, 0, .18f);
                    break;
                case Ground.Glass:
                    Emit(Puff.Glow, pos, normal, .6f, 7, 4*s, .05f, .5f, Kit.Hex("#CFEFFF", 1.6f));
                    Mark(new Color(.7f, .8f, .85f), 1, 0, .7f);
                    break;
                case Ground.Soil:
                    Dust(new Color(.42f, .33f, .24f, .7f), 4, .5f);
                    Emit(Puff.Chip, pos, normal, .3f, 3, 4*s, .04f, 1, Color.white);
                    break;
                case Ground.Plant:
                    Dust(new Color(.36f, .50f, .24f, .5f), 3, .25f);
                    break;
                case Ground.Water:
                    Ring(pos, Vector3.up, .05f, .9f*s, .7f, Color.white*.8f, Kit.Hex("#8FD0D0", .6f), .2f);
                    Emit(Puff.Dust, pos, Vector3.up, .15f, 4, 4.5f*s, .28f*s, .6f, new Color(.85f, .94f, .96f, .55f));
                    break;
                case Ground.Cloth:
                    Dust(new Color(.75f, .72f, .68f, .4f), 2, .3f);
                    break;
                case Ground.Pixel:
                    Emit(Puff.Pixel, pos, normal, .55f, 8, 5*s, .13f, .7f, Color.white);
                    break;
                case Ground.Energy:
                    Ring(pos, normal, .05f, .8f*s, .25f, Cyan, Teal, .3f);
                    Emit(Puff.Glow, pos, normal, .6f, 4, 3, .14f, .35f, Cyan);
                    break;
                default:
                    Emit(Puff.Spark, pos, normal, .45f, 4, 8*s, .04f, .3f, warm);
                    Emit(Puff.Chip, pos, normal, .4f, 3, 4*s, .045f, .9f, Color.white);
                    Dust(new Color(.78f, .74f, .68f, .55f), 2, .4f);
                    Mark(new Color(.62f, .60f, .57f), .15f, 0, .22f);
                    break;
            }
            Color c2 = crit ? Amber*1.5f : warm;
            Flare(pos+normal*.05f, crit ? 1.1f : .45f*s, .06f, c2, c2*.5f);
        }
    }
}
