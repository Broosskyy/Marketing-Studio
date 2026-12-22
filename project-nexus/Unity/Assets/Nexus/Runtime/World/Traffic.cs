using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Cars on the lanes around the hero. The number is fixed per quality level; cars left behind join the next street ahead.</summary>
    public sealed class Traffic
    {
        sealed class Car
        {
            public Transform T;
            public Rigidbody B;
            public NxModel M;
            public World.PathDef P;
            public Transform[] W;
            public float D, V, Max, Len, Horn;
            public bool Shown = true;
        }

        struct Entry
        {
            public World.PathDef P;
            public float D;
            public Vector3 At;
        }

        static readonly int[] budget = { 8, 14, 22, 30, 36 };
        static readonly string[] models = { "traffic_sedan", "traffic_sedan", "traffic_taxi", "traffic_van", "traffic_sedan", "traffic_bus", "traffic_sedan", "traffic_van" };
        static readonly string[] paints = { "car_paint", "car_paint_b", "car_paint_c", "car_paint_d" };
        readonly List<Car> cars = new List<Car>();
        readonly List<Entry> entries = new List<Entry>();
        readonly List<int> near = new List<int>();
        float placeNext;
        int turn;
        Vector3 last = new Vector3(9e5f, 0, 0);

        float Range => Settings.Quality < 2 ? 170 : 260;
        public int Count => cars.Count;

        public Traffic(Transform root)
        {
            foreach (var p in World.Paths("traffic"))
                for (float d = 0; d < p.Length-10; d += 22) entries.Add(new Entry { P = p, D = d, At = World.Along(p, d, out _) });
            if (entries.Count == 0) return;
            int n = budget[Mathf.Clamp(Settings.Quality, 0, 4)];
            for (int i = 0; i < n; i++) cars.Add(Make(root, i));
        }

        static Car Make(Transform root, int i)
        {
            string id = "vehicles/"+models[i%models.Length];
            if (!Kit.Has(id)) id = "vehicles/kestrel";
            string to = paints[i*3%paints.Length], second = paints[(i+1)%paints.Length];
            var m = Kit.Spawn(id, root, s => s == "car_paint" || s == "car_paint_b" ? Kit.Mat(to) : s == "car_paint_c" ? Kit.Mat(second) : null);
            m.Layer(L.Vehicle);
            var c = new Car { T = m.transform, M = m, Max = Kit.R(8, 11.5f), W = new[] { m.Node("wheel_fl"), m.Node("wheel_fr"), m.Node("wheel_rl"), m.Node("wheel_rr") } };
            var b = m.Bounds;
            c.Len = Mathf.Max(b.size.x, b.size.z);
            c.B = m.gameObject.AddComponent<Rigidbody>();
            c.B.isKinematic = true;
            c.B.interpolation = RigidbodyInterpolation.None;
            Hide(c);
            return c;
        }

        static void Hide(Car c)
        {
            c.P = null;
            c.T.position = new Vector3(0, -400, 0);
            Show(c, false);
        }

        static void Show(Car c, bool on)
        {
            if (c.Shown == on) return;
            c.Shown = on;
            c.M.gameObject.SetActive(on);
        }

        public void Tick(float dt, Vector3 eye, Hero hero)
        {
            bool jumped = (eye-last).sqrMagnitude > 150*150;
            last = eye;
            placeNext -= dt;
            if (jumped) foreach (var c in cars) Place(c, eye, true);
            else if (placeNext <= 0 && cars.Count > 0)
            {
                placeNext = .15f;
                var c = cars[turn++%cars.Count];
                bool late = Mathf.Repeat(Look.Hour, 24) < 5.5f && turn%cars.Count > cars.Count/3;
                if (c.P == null || (c.T.position-eye).magnitude > Range+30)
                {
                    if (late) Hide(c);
                    else Place(c, eye, false);
                }
            }
            foreach (var c in cars)
                if (c.P != null) Drive(c, dt, eye, hero);
        }

        void Place(Car c, Vector3 eye, bool anywhere)
        {
            Hide(c);
            near.Clear();
            float r = Range;
            for (int i = 0; i < entries.Count; i++)
            {
                float d = Kit.Flat(entries[i].At-eye).sqrMagnitude;
                if (d < r*r && (anywhere ? d > 14*14 : d > 110*110)) near.Add(i);
            }
            for (int k = 0; k < 10 && near.Count > 0; k++)
            {
                var e = entries[near[Random.Range(0, near.Count)]];
                if (Occupied(e.At)) continue;
                c.P = e.P;
                c.D = e.D;
                c.V = c.Max*.7f;
                World.Along(c.P, c.D, out var dir);
                c.T.SetPositionAndRotation(e.At, Quaternion.LookRotation(dir));
                Show(c, true);
                return;
            }
        }

        bool Occupied(Vector3 p)
        {
            foreach (var o in cars)
                if (o.P != null && (o.T.position-p).sqrMagnitude < 15*15) return true;
            foreach (var v in Vehicle.All)
                if (v && (v.transform.position-p).sqrMagnitude < 12*12) return true;
            return false;
        }

        void Drive(Car c, float dt, Vector3 eye, Hero hero)
        {
            Vector3 p = c.T.position, f = c.T.forward, right = c.T.right;
            float want = Life.Panic ? 0 : c.Max;
            foreach (var o in cars)
            {
                if (o == c || o.P == null) continue;
                Vector3 to = o.T.position-p;
                float a = Vector3.Dot(to, f);
                if (a <= 0 || a >= 16 || Mathf.Abs(Vector3.Dot(to, right)) >= 2.4f || Mathf.Abs(to.y) > 4) continue;
                if (Vector3.Dot(o.T.forward, f) < -.4f && a > 5) continue;
                want = Mathf.Min(want, Mathf.Max(0, (a-(c.Len+o.Len)*.5f-2.2f)*1.2f));
            }
            bool blocked = false;
            void Avoid(Vector3 x, float width)
            {
                Vector3 to = x-p;
                float a = Vector3.Dot(to, f);
                if (a <= -1 || a >= 14 || Mathf.Abs(to.y) >= 3 || Mathf.Abs(Vector3.Dot(to, right)) >= width) return;
                want = Mathf.Min(want, Mathf.Max(0, a-c.Len*.5f-3));
                blocked = true;
            }
            if (hero && !hero.Flying) Avoid(hero.transform.position, 1.9f);
            foreach (var v in Vehicle.All)
                if (v) Avoid(v.transform.position, 2.6f);
            if (blocked && c.V < .4f)
            {
                c.Horn -= dt;
                if (c.Horn <= 0)
                {
                    c.Horn = Kit.R(2.5f, 6);
                    Sfx.Play("horn", p, .35f, Kit.R(.85f, 1.15f), 8);
                }
            }
            c.V = Mathf.MoveTowards(c.V, want, (want < c.V ? 13 : 3.6f)*dt);
            c.D += c.V*dt;
            Vector3 front = World.Along(c.P, c.D+c.Len*.32f, out _), back = World.Along(c.P, c.D-c.Len*.32f, out var way);
            Vector3 dir = front-back;
            if (dir.sqrMagnitude < .01f) dir = way;
            c.T.SetPositionAndRotation((back+front)*.5f, Kit.Damp(c.T.rotation, Quaternion.LookRotation(dir), 9, dt));
            if ((p-eye).sqrMagnitude > 70*70) return;
            foreach (var w in c.W)
                if (w) w.Rotate(c.V/.34f*Mathf.Rad2Deg*dt, 0, 0, Space.Self);
        }
    }
}
