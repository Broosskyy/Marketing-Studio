using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>What somebody is doing at a place of the layout.</summary>
    public enum Spot { Bench, Vendor, Chat, Worker, Customer, Cafe, Quay, Inside }

    /// <summary>When people are out. Pure numbers, so the rhythm of the day can be read in one place.</summary>
    public static class DayPlan
    {
        static float Window(float hour, float from, float to, float soft = 1)
        {
            if (hour < from-soft) hour += 24;
            float a = Mathf.InverseLerp(from-soft, from, hour);
            float b = Mathf.InverseLerp(to+soft, to, hour);
            return Mathf.Min(a, b);
        }

        /// <summary>Share of a kind of place that is in use at this hour: markets by day, cafes in the evening.</summary>
        public static float Use(Spot kind, float hour)
        {
            switch (kind)
            {
                case Spot.Vendor: return Window(hour, 6.5f, 19.5f, .5f);
                case Spot.Customer: return Window(hour, 8, 19, 1);
                case Spot.Worker: return Mathf.Max(.25f, Window(hour, 6, 18.5f, 1));
                case Spot.Cafe: return Mathf.Max(Window(hour, 17, 24, 1), .45f*Window(hour, 9, 18, 1));
                case Spot.Bench: return Window(hour, 8, 22, 1.5f);
                case Spot.Chat: return Mathf.Max(.15f, Window(hour, 9, 24, 1));
                case Spot.Quay: return Window(hour, 5, 21.5f, 1);
                default: return Mathf.Max(.2f, Window(hour, 7, 23, 1));
            }
        }

        /// <summary>Share of the full crowd that is outside.</summary>
        public static float Crowd(float hour) => Mathf.Lerp(.35f, 1, Window(hour, 7, 22.5f, 1.5f));
    }

    /// <summary>
    /// The people of the city. A fixed number lives around the hero: whoever falls behind is placed again further ahead,
    /// on a walking line or at a place that is in use at this hour. So every district is busy and the cost stays the same.
    /// </summary>
    public sealed class Crowd
    {
        struct Seat
        {
            public World.PathDef Path;
            public float D;
            public int Spot;
            public Vector3 P;
        }

        const float Cell = 32;
        static readonly int[] budget = { 10, 18, 30, 44, 56 };
        static readonly float[] range = { 48, 62, 90, 110, 120 };
        readonly Dictionary<(int, int), List<Seat>> grid = new Dictionary<(int, int), List<Seat>>();
        readonly List<Citizen> people = new List<Citizen>();
        readonly List<Seat> near = new List<Seat>();
        readonly World.SpotDef[] spots;
        readonly bool[] taken;
        Vector3 nearAt = new Vector3(9e5f, 0, 0);
        float thinkNext;
        int turn;

        public IReadOnlyList<Citizen> People => people;
        public float Range => range[Mathf.Clamp(Settings.Quality, 0, 4)];

        public Crowd(Transform root)
        {
            spots = World.Spots;
            taken = new bool[spots.Length];
            foreach (var p in World.Paths("walk"))
                for (float d = 3; d < p.Length; d += 14) Add(new Seat { Path = p, D = d, Spot = -1, P = World.Along(p, d, out _) });
            for (int i = 0; i < spots.Length; i++) Add(new Seat { Spot = i, P = new Vector3(spots[i].p[0], spots[i].p[1], spots[i].p[2]) });
            int n = budget[Mathf.Clamp(Settings.Quality, 0, 4)];
            for (int i = 0; i < n; i++) people.Add(Citizen.Make(root, i));
        }

        static (int, int) Key(Vector3 p) => (Mathf.FloorToInt(p.x/Cell), Mathf.FloorToInt(p.z/Cell));

        void Add(Seat s)
        {
            var key = Key(s.P);
            if (!grid.TryGetValue(key, out var list)) grid.Add(key, list = new List<Seat>());
            list.Add(s);
        }

        void Collect(Vector3 eye)
        {
            if ((eye-nearAt).sqrMagnitude < 16*16) return;
            nearAt = eye;
            near.Clear();
            float r = Range;
            var a = Key(eye-new Vector3(r, 0, r));
            var b = Key(eye+new Vector3(r, 0, r));
            for (int x = a.Item1; x <= b.Item1; x++)
                for (int z = a.Item2; z <= b.Item2; z++)
                    if (grid.TryGetValue((x, z), out var list))
                        foreach (var s in list)
                            if (Mathf.Abs(s.P.y-eye.y) < 60 && Kit.Flat(s.P-eye).sqrMagnitude < r*r) near.Add(s);
        }

        public void Tick(float dt, Vector3 eye, Hero hero)
        {
            bool jumped = (eye-nearAt).sqrMagnitude > 80*80;
            Collect(eye);
            thinkNext -= dt;
            if (jumped) foreach (var c in people) Place(c, eye, true);
            else if (thinkNext <= 0 && people.Count > 0)
            {
                thinkNext = .1f;
                for (int k = 0; k < 3; k++) Review(turn++%people.Count, eye);
            }
            foreach (var c in people) c.Tick(dt, eye, hero, Range);
        }

        void Review(int i, Vector3 eye)
        {
            var c = people[i];
            bool wanted = i < people.Count*DayPlan.Crowd(Look.Hour);
            float d = c.Active ? (c.Position-eye).magnitude : 9e5f;
            bool seen = d < 28 || d < Range && Vector3.Dot(c.Position-eye, Cam.View.transform.forward) > d*.55f;
            if (c.Active && d < Range+14)
            {
                bool closed = c.Spot >= 0 && Roll(c.Spot) >= DayPlan.Use((Spot)spots[c.Spot].k, Look.Hour);
                if (wanted && !closed || seen) return;
            }
            if (wanted) Place(c, eye, false);
            else Leave(c);
        }

        /// <summary>Fixed random number per place, so that the same tables stay empty during an hour.</summary>
        static float Roll(int spot) => Mathf.Repeat(spot*.6180339f, 1);

        void Leave(Citizen c)
        {
            if (c.Spot >= 0) taken[c.Spot] = false;
            c.Hide();
        }

        void Place(Citizen c, Vector3 eye, bool anywhere)
        {
            Leave(c);
            if (near.Count == 0) return;
            Vector3 forward = Cam.View.transform.forward;
            for (int k = 0; k < 12; k++)
            {
                var s = near[Random.Range(0, near.Count)];
                Vector3 to = s.P-eye;
                float d = to.magnitude;
                if (!anywhere && d < 26) continue;
                if (!anywhere && d < Range*.7f && Vector3.Dot(to, forward) > d*.5f) continue;
                if (s.Spot >= 0)
                {
                    var def = spots[s.Spot];
                    if (taken[s.Spot] || Life.Panic || Roll(s.Spot) >= DayPlan.Use((Spot)def.k, Look.Hour)) continue;
                    taken[s.Spot] = true;
                    c.Settle(s.Spot, (Spot)def.k, s.P, def.yaw);
                    return;
                }
                if (Crowded(s.P)) continue;
                c.Stroll(s.Path, s.D);
                return;
            }
        }

        bool Crowded(Vector3 p)
        {
            foreach (var c in people)
                if (c.Active && (c.Position-p).sqrMagnitude < 9) return true;
            return false;
        }

        /// <summary>Closest walking line to a point, used by people who leave their place in a hurry.</summary>
        public static World.PathDef Closest(Vector3 p, out float at)
        {
            World.PathDef best = null;
            float d = 60*60;
            at = 0;
            foreach (var path in World.Paths("walk"))
            {
                if ((path.P[0]-p).magnitude > path.Length+60) continue;
                float a = World.Nearest(path, p);
                float x = (World.Along(path, a, out _)-p).sqrMagnitude;
                if (x >= d) continue;
                d = x;
                at = a;
                best = path;
            }
            return best;
        }
    }

    /// <summary>One person: walks a line or stays at a place, watches the hero, waves, talks, and runs from danger.</summary>
    public sealed class Citizen
    {
        static readonly string[] names = { "Mara", "Ilyas", "Bettina", "Tomo", "Senna", "Orrin", "Pia", "Dov", "Hanneke", "Rafi", "Lunet", "Casimir" };
        static readonly string[] tops = { "cloth_teal", "cloth_ochre", "cloth_cream", "cloth_sky", "cloth_plum", "cloth_moss", "cloth_rust", "cloth_sand", "cloth_rose", "cloth_jacket" };
        static readonly string[] hairs = { "hair", "hair_auburn", "hair_grey", "hair_black", "hair_sand", "hair" };
        static readonly string[] skins = { "skin", "skin_light", "skin_dark", "skin" };

        public static readonly string[] Lines =
        {
            "You're the courier! My cousin still has the parcel you dropped from 200 metres.",
            "My grandmother remembers the first Fold. She still keeps a square loaf of bread from it.",
            "They say the arcade cabinets were built from what fell out of the sky.",
            "If you go up to Tamarind Heights, stay off the Syndicate's ridge.",
            "The tram is late. The tram has been late since the Fold.",
            "Nice suit. Is that brass real?",
            "Someone put portals in the plaza and nobody asked the district council.",
            "I sell fish. The fish are normal. That is my entire slogan.",
            "The old town has nine cats and one of them is a landlord.",
            "Take the metro. It is the only thing here that has never fallen from the sky.",
            "At night you can see light behind the gorge. Nobody lives there.",
            "The foundry still runs one crucible. For the bells, they say. Nobody has heard a bell.",
            "The customs house has more guards than parcels these days.",
            "There is a flat for rent on Garden Row. Good windows, loud pigeons."
        };
        static readonly string[] trade =
        {
            "Fresh this morning. Ask me again in the evening and I will say the same.",
            "Pears, lamp oil, string. Everything a person needs.",
            "You look like someone who flies past shops. Stop once in a while.",
            "Two for the price of two. I am not a charity."
        };

        static int line;
        readonly Transform t;
        readonly NxModel m;
        readonly Rig rig;
        readonly string name;
        readonly float speed;
        World.PathDef path;
        Spot kind;
        float d, side, mood, skip, watch, fear, look, change;
        int dir = 1;
        float yaw;
        string act = "idle";
        bool shown = true;

        public int Spot { get; private set; } = -1;
        public bool Active { get; private set; }
        public bool Afraid => Life.Panic || fear > 0;
        public Vector3 Position => t.position;

        Citizen(Transform root, int i)
        {
            m = Kit.Spawn("heroes/citizen_"+"abcd"[i%4], root, Dress(i));
            t = m.transform;
            t.localScale = Vector3.one*Kit.R(.94f, 1.05f);
            rig = Rig.On(m);
            speed = Kit.R(1.1f, 1.75f);
            name = names[i%names.Length];
            Use.Add(Vector3.up, 2.2f, () => Loc.T("Talk"), Talk, () => Active && shown && !Afraid, t);
            Hide();
        }

        public static Citizen Make(Transform root, int i) => new Citizen(root, i);

        /// <summary>Every person gets other clothes, hair and skin on the same four bodies.</summary>
        static System.Func<string, Material> Dress(int i)
        {
            string a = tops[i*7%tops.Length], b = tops[(i*3+4)%tops.Length], hair = hairs[(i*5+i/4)%hairs.Length], skin = skins[i*11/3%skins.Length];
            return n =>
            {
                if (n == "cloth_teal" || n == "cloth_jacket" || n == "cloth_ochre") return Kit.Mat(a);
                if (n == "cloth_cream") return Kit.Mat(b);
                if (n.StartsWith("hair")) return Kit.Mat(hair);
                if (n.StartsWith("skin")) return Kit.Mat(skin);
                return null;
            };
        }

        public void Hide()
        {
            Active = false;
            Spot = -1;
            path = null;
            Show(false);
        }

        void Show(bool on)
        {
            if (shown == on) return;
            shown = on;
            m.Show(on);
        }

        public void Stroll(World.PathDef p, float at)
        {
            Active = true;
            Spot = -1;
            path = p;
            d = at;
            dir = Kit.Chance(.5f) ? 1 : -1;
            side = Kit.R(-1, 1)*Mathf.Max(.3f, p.width-.2f);
            watch = 0;
            t.position = World.Along(p, d, out var f)+Vector3.Cross(Vector3.up, f)*side;
            t.rotation = Quaternion.LookRotation(Kit.Flat(f*dir));
            rig.Play("idle", 0);
        }

        public void Settle(int spot, Spot what, Vector3 p, float angle)
        {
            Active = true;
            Spot = spot;
            kind = what;
            path = null;
            yaw = angle;
            watch = 0;
            t.SetPositionAndRotation(p, Quaternion.Euler(0, angle, 0));
            Choose();
            rig.Play(act, 0);
        }

        void Choose()
        {
            change = Kit.R(5, 12);
            switch (kind)
            {
                case Nexus.Spot.Bench:
                case Nexus.Spot.Cafe: act = "sit"; break;
                case Nexus.Spot.Chat: act = Kit.Pick("talk", "idle", "talk"); break;
                case Nexus.Spot.Vendor: act = Kit.Pick("talk", "idle", "cast_one"); break;
                case Nexus.Spot.Worker: act = Kit.Pick("cast_one", "idle", "inspect"); break;
                default: act = "idle"; break;
            }
        }

        void Talk()
        {
            watch = 4;
            if (act != "sit") rig.Do("talk");
            var set = kind == Nexus.Spot.Vendor && Spot >= 0 ? trade : Lines;
            Hud.Say(name, Loc.T(set[line++%set.Length]), 5);
            Game.Report("talk");
        }

        /// <summary>Drop everything and run along the closest street.</summary>
        void Flee(Vector3 from)
        {
            fear = Kit.R(5, 8);
            if (path == null)
            {
                path = Crowd.Closest(t.position, out d);
                side = 0;
                if (path == null) return;
            }
            World.Along(path, d, out var f);
            dir = Vector3.Dot(f, t.position-from) >= 0 ? 1 : -1;
        }

        public void Tick(float dt, Vector3 eye, Hero hero, float range)
        {
            if (!Active) return;
            float far = (t.position-eye).magnitude;
            Show(far < range+20);
            fear -= dt;
            watch -= dt;
            mood -= dt;
            look -= dt;
            if (look <= 0)
            {
                look = Kit.R(.3f, .5f);
                Watch(far, hero);
            }
            float v = 0;
            if (path != null) v = Walk(dt, hero);
            else Stay(dt, hero);
            skip += dt;
            float every = far > 60 ? .1f : far > 25 ? .045f : 0;
            if (!shown || skip < every) return;
            if (v > .1f) rig.Move(v);
            else rig.Play(path == null && watch <= 0 ? act : path == null && act == "sit" ? "sit" : "idle", .3f);
            rig.Tick(skip);
            skip = 0;
        }

        /// <summary>Danger close by, or the hero doing something worth a wave.</summary>
        void Watch(float far, Hero hero)
        {
            if (far > 45) return;
            Vector3 at = t.position;
            foreach (var f in Foe.All)
            {
                if (!f || !f.Alive || (f.transform.position-at).sqrMagnitude > 26*26) continue;
                Flee(f.transform.position);
                return;
            }
            if (Life.Panic && path == null) Flee(From(hero, at));
            if (!hero) return;
            float dh = (hero.transform.position-at).magnitude;
            if (hero.Guns && hero.Guns.Firing && dh < 22)
            {
                Flee(hero.transform.position);
                return;
            }
            if (Afraid || mood > 0 || dh > 14 || act == "sit" && path == null) return;
            if (!(hero.Flying && hero.Velocity.magnitude < 14) && hero.Form != Form.Ascended && hero.Rig.Base != "dance") return;
            mood = Kit.R(10, 20);
            watch = 3;
            rig.Do(Kit.Pick("wave", "cheer", "wave"), 1, false, .3f);
        }

        static Vector3 From(Hero h, Vector3 other) => h ? h.transform.position : other+Vector3.forward;

        void Stay(float dt, Hero hero)
        {
            change -= dt;
            if (change <= 0) Choose();
            if (act == "sit") return;
            Vector3 want = watch > 0 && hero ? Kit.Flat(hero.transform.position-t.position) : Quaternion.Euler(0, yaw, 0)*Vector3.forward;
            if (want.sqrMagnitude > .01f) t.rotation = Kit.Damp(t.rotation, Quaternion.LookRotation(want), 5, dt);
        }

        float Walk(float dt, Hero hero)
        {
            Vector3 at = t.position;
            bool flee = Afraid;
            float v = flee ? speed*3.4f : watch <= 0 ? speed : 0;
            if (hero && !hero.Flying && (hero.transform.position-at).sqrMagnitude < 1.2f)
                side = Mathf.MoveTowards(side, side+Mathf.Sign(Vector3.Dot(at-hero.transform.position, t.right))*dir, dt*2);
            d += v*dir*dt;
            if (!path.closed && (d <= 0 || d >= path.Length))
            {
                dir = -dir;
                d = Mathf.Clamp(d, 0, path.Length);
            }
            side = Mathf.Clamp(side, -path.width-.2f, path.width+.2f);
            Vector3 q = World.Along(path, d, out var f)+Vector3.Cross(Vector3.up, f)*side;
            Vector3 way = q-at;
            if (Kit.Flat(way).sqrMagnitude > 1.4f && way.sqrMagnitude < 60*60)
            {
                q = at+way.normalized*Mathf.Max(v, 1.4f)*dt;
                d -= v*dir*dt;
            }
            if (shown && Physics.Raycast(q+Vector3.up*1.2f, Vector3.down, out var g, 3, L.Sight, QueryTriggerInteraction.Ignore)) q.y = g.point.y;
            t.position = new Vector3(q.x, Mathf.Abs(q.y-at.y) > 3 ? q.y : Mathf.Lerp(at.y, q.y, 1-Mathf.Exp(-12*dt)), q.z);
            Vector3 face = watch > 0 && !flee && hero ? Kit.Flat(hero.transform.position-at) : Kit.Flat(way).sqrMagnitude > 1.4f ? Kit.Flat(way) : f*dir;
            if (face.sqrMagnitude > .01f) t.rotation = Kit.Damp(t.rotation, Quaternion.LookRotation(Kit.Flat(face)), 5, dt);
            return v;
        }
    }
}
