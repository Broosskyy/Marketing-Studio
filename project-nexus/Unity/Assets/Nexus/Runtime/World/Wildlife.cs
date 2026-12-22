using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Gulls that circle over the water and pigeons that rise from the squares when somebody comes too close.</summary>
    public sealed class Birds
    {
        sealed class Bird
        {
            public Transform T, L, R;
            public NxModel M;
            public Vector3 Off, P, V;
            public float Beat, Phase;
        }

        sealed class Flock
        {
            public Vector3 Home;
            public float Radius, Height, Angle, Up, Rest;
            public bool Ground, Shown = true;
            public readonly List<Bird> Birds = new List<Bird>();
        }

        const float Far = 190;
        static readonly (string anchor, bool ground, float x, float z)[] places =
        {
            ("plaza_center", true, 14, -6), ("oldtown_center", true, 4, 5), ("blocks_center", true, -4, -6), ("station_center", true, 12, 4), ("tech_center", true, -8, -10),
            ("harbour_center", false, 0, 0), ("customs_exit", false, -20, 0), ("rook_post", false, 0, 30), ("home_street", true, 5, 6), ("gorge_falls", false, 0, 0), ("canal", false, -60, 0)
        };
        readonly List<Flock> flocks = new List<Flock>();

        public Birds(Transform root)
        {
            int size = new[] { 3, 5, 8, 11, 13 }[Mathf.Clamp(Settings.Quality, 0, 4)];
            foreach (var (anchor, ground, x, z) in places)
            {
                if (!World.Has(anchor) || !Kit.Has("city/gull")) continue;
                Vector3 home = World.At(anchor)+new Vector3(x, 0, z);
                if (ground && Kit.Ground(home, out var h, 3, 8)) home = h.point;
                var f = new Flock { Home = home, Ground = ground, Radius = ground ? 7 : Kit.R(22, 34), Height = ground ? 13 : Kit.R(12, 22), Angle = Kit.R(0, 6) };
                for (int i = 0; i < size; i++) f.Birds.Add(Make(root, ground, i));
                flocks.Add(f);
            }
        }

        static Bird Make(Transform root, bool ground, int i)
        {
            var m = Kit.Spawn(ground ? "city/pigeon" : "city/gull", root);
            Vector2 o = Random.insideUnitCircle;
            return new Bird { M = m, T = m.transform, L = m.Node("wing_l"), R = m.Node("wing_r"), Off = new Vector3(o.x*4.5f, Kit.R(-1.5f, 1.5f), o.y*4.5f), Phase = Kit.R(0, 6), Beat = Kit.R(.85f, 1.2f) };
        }

        public void Tick(float dt, Vector3 eye, Hero hero)
        {
            foreach (var f in flocks)
            {
                bool show = (f.Home-eye).sqrMagnitude < Far*Far && Look.Hour > 5 && Look.Hour < 21;
                if (show != f.Shown)
                {
                    f.Shown = show;
                    foreach (var b in f.Birds)
                    {
                        b.M.gameObject.SetActive(show);
                        b.P = f.Home+b.Off;
                    }
                }
                if (show) Fly(f, dt, hero);
            }
        }

        void Fly(Flock f, float dt, Hero hero)
        {
            bool scared = Life.Panic || hero && Kit.Flat(hero.transform.position-f.Home).magnitude < (hero.Velocity.magnitude > 4 ? 10 : 5) && Mathf.Abs(hero.transform.position.y-f.Home.y) < 14;
            if (f.Ground)
            {
                if (scared) f.Rest = 9;
                f.Rest -= dt;
                f.Up = Mathf.MoveTowards(f.Up, f.Rest > 0 ? 1 : 0, dt/(f.Rest > 0 ? 1.6f : 5));
            }
            else f.Up = 1;
            f.Angle += dt*(f.Ground ? .75f : .28f);
            foreach (var b in f.Birds)
            {
                Vector3 want = f.Home+new Vector3(b.Off.x, 0, b.Off.z);
                bool air = f.Up > .02f;
                if (air)
                {
                    float a = f.Angle+b.Phase*.22f;
                    float r = f.Radius*(1+.25f*Mathf.Sin(b.Phase*3));
                    Vector3 ring = f.Home+new Vector3(Mathf.Cos(a)*r, f.Height+b.Off.y*2, Mathf.Sin(a)*r)+b.Off*.5f;
                    want = Vector3.Lerp(want, ring, Mathf.SmoothStep(0, 1, f.Up));
                }
                Vector3 old = b.P;
                b.P = Vector3.Lerp(b.P, want, 1-Mathf.Exp(-4*dt));
                Vector3 v = b.P-old;
                float turn = Mathf.Sin(Time.time*.7f+b.Phase*5);
                Quaternion q = air && v.sqrMagnitude > 1e-6f ? Quaternion.LookRotation(v) : Quaternion.Euler(Mathf.Max(0, Mathf.Sin(Time.time*3*b.Beat+b.Phase*4))*34, b.Phase*57+turn*40, 0);
                b.T.SetPositionAndRotation(b.P, Kit.Damp(b.T.rotation, q, 7, dt));
                float glide = f.Ground ? 1 : Mathf.Clamp01(Mathf.Sin(Time.time*.5f+b.Phase)*2);
                float flap = air ? Mathf.Lerp(8, Mathf.Sin(Time.time*(f.Ground ? 26 : 11)*b.Beat+b.Phase)*42, glide) : 0;
                float fold = air ? 0 : 72;
                if (b.L) b.L.localRotation = Quaternion.Euler(0, fold, -flap);
                if (b.R) b.R.localRotation = Quaternion.Euler(0, -fold, flap);
            }
        }
    }

    /// <summary>Boats under way on the open water around the islands.</summary>
    public sealed class Boats
    {
        sealed class Boat
        {
            public Transform T;
            public World.PathDef P;
            public float D, V, Phase;
        }

        readonly List<Boat> boats = new List<Boat>();

        public Boats(Transform root)
        {
            string[] models = { "city/barge", "city/boat_sail", "city/boat_fish", "city/boat_sail" };
            int k = 0;
            foreach (var p in World.Paths("boat"))
            {
                int n = Mathf.Clamp(Mathf.RoundToInt(p.Length/260), 1, Settings.Quality < 2 ? 2 : 5);
                for (int i = 0; i < n; i++)
                {
                    var m = Kit.Spawn(models[k%models.Length], root);
                    m.gameObject.AddComponent<Mover>();
                    var b = m.gameObject.AddComponent<Rigidbody>();
                    b.isKinematic = true;
                    boats.Add(new Boat { T = m.transform, P = p, D = p.Length*i/n, V = k%models.Length == 0 ? 3.2f : Kit.R(3.5f, 5.5f), Phase = Kit.R(0, 6) });
                    k++;
                }
            }
        }

        public void Tick(float dt)
        {
            foreach (var b in boats)
            {
                b.D += b.V*dt;
                Vector3 p = World.Along(b.P, b.D, out _), q = World.Along(b.P, b.D+9, out _);
                float s = Time.time+b.Phase;
                p.y = World.Water+Mathf.Sin(s*.9f)*.09f;
                Quaternion sway = Quaternion.Euler(Mathf.Sin(s*.8f)*1.2f, 0, Mathf.Sin(s*.62f)*2);
                b.T.SetPositionAndRotation(p, Kit.Damp(b.T.rotation, Quaternion.LookRotation(Kit.Flat(q-p))*sway, 1.5f, dt));
            }
        }
    }
}
