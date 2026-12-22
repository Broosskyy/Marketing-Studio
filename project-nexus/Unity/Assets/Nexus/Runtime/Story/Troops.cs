using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    public enum Troop { Rifle, Shield, Scout, Officer }

    /// <summary>
    /// The one place that decides who the Cinder Syndicate sends. Human troops come from the combat area; until they are merged
    /// the armoured warden stands in for them. To switch, change the four lines in <see cref="Spawn"/>.
    /// </summary>
    public static class Troops
    {
        public static Foe Spawn(Troop kind, Vector3 p, float yaw)
        {
            switch (kind)
            {
                case Troop.Shield: return Foe.Spawn<Warden>(p, yaw);
                case Troop.Scout: return Foe.Spawn<Hornet>(p+Vector3.up*4, yaw);
                case Troop.Officer: return Foe.Spawn<Warden>(p, yaw);
                default: return Foe.Spawn<Warden>(p, yaw);
            }
        }
    }

    /// <summary>
    /// Makes an enemy a guard: walks between posts, looks around, notices Juno by sight and noise, can be taken down quietly from behind.
    /// While it is unaware its own senses stay off.
    /// </summary>
    public sealed class Guard : MonoBehaviour
    {
        public Foe Foe { get; private set; }
        public Vector3[] Posts;
        /// <summary>0 to 1. At 1 the guard raises the alarm.</summary>
        public float Notice { get; private set; }
        public bool Aware { get; private set; }
        /// <summary>Called once with the guard that noticed Juno.</summary>
        public Action<Guard> Alarm;
        public Action<Guard> Down;
        public static readonly List<Guard> All = new List<Guard>();
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() => All.Clear();
        /// <summary>True while guards are about who have not noticed Juno: Motte holds its fire then.</summary>
        public static bool Hush
        {
            get
            {
                foreach (var g in All) if (g && g.Aware) return false;
                return All.Count > 0;
            }
        }
        int at;
        float wait;
        Use take;
        MeshRenderer eye;
        float beep;

        public static Guard On(Foe f, params Vector3[] posts)
        {
            var g = f.gameObject.AddComponent<Guard>();
            g.Foe = f;
            g.Posts = posts;
            f.Sense = 0;
            f.Leash = 200;
            f.Duty = g.Patrol;
            g.take = Use.Add(Vector3.up, 2.3f, Loc.T("Tie up quietly"), g.Tie, g.Behind, f.transform);
            f.Died += x => g.Gone();
            g.eye = Fx.Surface(f.transform, Fx.Quad, 0, Fx.Amber, Fx.Coral, Vector4.zero, .2f);
            g.eye.transform.localPosition = Vector3.up*(f.Height+.55f);
            g.eye.transform.localScale = Vector3.zero;
            g.eye.gameObject.AddComponent<Facing>();
            All.Add(g);
            return g;
        }
        void OnDestroy()
        {
            All.Remove(this);
            take?.Remove();
        }
        void Gone()
        {
            take?.Remove();
            All.Remove(this);
            Down?.Invoke(this);
        }
        bool Behind()
        {
            if (Aware || !Foe.Alive || Foe.Flier) return false;
            Vector3 d = Kit.Flat(Game.Hero.transform.position-transform.position);
            return Vector3.Angle(transform.forward, d) > 80;
        }
        void Tie()
        {
            Tied = true;
            Game.Hero.Rig.Do("cast_one");
            Sfx.Play("ui_objective", Foe.Center, .5f);
            Fx.Emit(Puff.Dust, Foe.Center, Vector3.up, .6f, 6, 1.5f, .4f, .6f, new Color(.9f, .8f, .6f, .5f));
            Foe.Take(new Hit { Damage = 5000, FromHero = true, Kind = Element.Impact, Dir = transform.forward, Point = Foe.Center });
        }
        /// <summary>True when the guard was taken down without a fight.</summary>
        public bool Tied { get; private set; }

        /// <summary>Wakes the guard for a fight.</summary>
        public void Wake()
        {
            if (Aware) return;
            Aware = true;
            Notice = 1;
            Foe.Sense = 120;
            Foe.Awake = true;
        }

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0 || !Foe.Alive) return;
            float s = Aware ? .5f : Notice;
            eye.transform.localScale = Vector3.one*(s > .02f ? .25f+.45f*s : 0);
            if (Aware) return;
            if (Foe.Awake)
            {
                // Shot at, or a neighbour was: that is as good as seeing her.
                Raise();
                return;
            }
            Look(dt);
        }

        void Patrol(float dt)
        {
            if (Aware) return;
            Foe.Home = transform.position;
            if (Notice > .35f)
            {
                Foe.Gaze(Game.Hero.transform.position-transform.position, dt);
                return;
            }
            if (Posts.Length < 2)
            {
                wait -= dt;
                if (wait < 0) wait = 7;
                Foe.Gaze(Quaternion.Euler(0, wait > 3.5f ? 40 : -40, 0)*start, dt*.4f);
                return;
            }
            Vector3 d = Kit.Flat(Posts[at%Posts.Length]-transform.position);
            if (d.magnitude > 1.2f)
            {
                Foe.Go(Posts[at%Posts.Length], .36f, dt);
                return;
            }
            Foe.Gaze(transform.forward, dt);
            wait -= dt;
            if (wait > 0) return;
            wait = Kit.R(1.6f, 3.2f);
            at++;
        }
        Vector3 start;
        void Start() => start = transform.forward;

        void Look(float dt)
        {
            var h = Game.Hero;
            if (!h || h.Dead || Cam.Directing) return;
            Vector3 d = h.Center-Foe.Center;
            bool sees = d.sqrMagnitude < Suspicion.Range*Suspicion.Range && !Physics.Linecast(Foe.Center+Vector3.up*.5f, h.Center, L.Sight, QueryTriggerInteraction.Ignore);
            float noise = h.Flying ? 2 : h.Low ? .2f : Mathf.Clamp01(Kit.Flat(h.Velocity).magnitude/7)+(h.Armored ? .15f : 0);
            float r = Suspicion.Rate(d.magnitude, Vector3.Angle(transform.forward, Kit.Flat(d)), sees, noise, Director.Level.Detection);
            Notice = Mathf.Clamp01(Notice+r*dt);
            beep -= dt;
            if (Notice > .3f && beep < 0)
            {
                beep = .9f-.5f*Notice;
                Sfx.Play("ui_move", Foe.Center, .5f, 1+Notice);
            }
            if (Notice >= 1) Raise();
        }
        void Raise()
        {
            Wake();
            Alarm?.Invoke(this);
        }
    }

    /// <summary>
    /// The Postmaster on stage. The real boss comes from the combat area with the same shape as Mawgrid (Spawn, Fallen, Now). Until then this
    /// stand-in fights as an oversized warden who calls post drones and speeds up in three phases. Only <see cref="Spawn"/> has to change.
    /// </summary>
    public sealed class PostmasterStage : MonoBehaviour
    {
        public Action Fallen;
        public Action<int> Phase;
        public Foe Body { get; private set; }
        public int Stage { get; private set; } = 1;
        public float Ratio => Body && Body.Alive ? Body.Ratio : 0;
        float call = 6, blink = 4;
        bool over;
        /// <summary>Whether he can call post drones.</summary>
        public bool Drones = true;
        /// <summary>He hesitates for a moment and can be hit freely.</summary>
        public void Stun(float seconds)
        {
            hold = seconds;
            Fx.Shell(Body.Center, 1, 5, .6f, Fx.Cyan, Fx.White);
        }
        float hold;

        public static PostmasterStage Spawn(Vector3 at, float yaw, Transform parent)
        {
            var go = new GameObject("Postmaster");
            go.transform.SetParent(parent, false);
            go.transform.position = at;
            var s = go.AddComponent<PostmasterStage>();
            var f = Foe.Spawn<Warden>(at, yaw);
            f.Name = "CINDERMAIL";
            f.Health = f.Max = 2600*Director.Level.EnemyHealth;
            f.Weight = 5;
            f.Tier = 3;
            f.transform.SetParent(go.transform, true);
            f.M.transform.localScale = Vector3.one*1.18f;
            f.Awake = true;
            f.Sense = 300;
            f.Leash = 40;
            s.Body = f;
            f.Died += x => s.End();
            return s;
        }
        void End()
        {
            if (over) return;
            over = true;
            Fallen?.Invoke();
        }

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0 || !Body || !Body.Alive) return;
            hold -= dt;
            Body.enabled = hold <= 0;
            if (hold > 0) return;
            int want = Ratio > .66f ? 1 : Ratio > .33f ? 2 : 3;
            if (want > Stage)
            {
                Stage = want;
                Fx.Shell(Body.Center, 1, 9, .8f, Fx.Coral, Fx.Amber);
                Fx.Warp(Body.Center, 12, .6f, .08f);
                Combat.Blast(Body.Center, 8, 14*Director.Level.EnemyDamage, false, Element.Shock, 18);
                Cam.Quake(Body.Center, .6f, 40);
                Sfx.Play("overdrive_on", Body.Center);
                call = 1;
                Phase?.Invoke(Stage);
            }
            call -= dt;
            if (call <= 0)
            {
                call = 15-Stage*2;
                if (Drones) Call();
            }
            blink -= dt;
            if (blink <= 0 && Stage > 1)
            {
                blink = 7-Stage;
                Volley();
            }
        }
        void Call()
        {
            int n = 0;
            foreach (var f in Foe.All) if (f is Hornet && f.Alive) n++;
            for (int i = n; i < 1+Stage; i++)
            {
                Vector3 p = transform.position+Quaternion.Euler(0, Kit.R(0, 360), 0)*Vector3.forward*Kit.R(8, 13)+Vector3.up*Kit.R(5, 8);
                var f = Foe.Spawn<Hornet>(p, 0);
                f.transform.SetParent(transform, true);
                f.Awake = true;
                f.Sense = 200;
            }
        }
        /// <summary>A ring of letters that burst where Juno stood a second ago.</summary>
        void Volley()
        {
            var h = Game.Hero;
            Vector3 at = h.transform.position;
            for (int i = 0; i < 3+Stage; i++)
            {
                Vector3 p = at+(i == 0 ? Vector3.zero : Quaternion.Euler(0, i*360f/(2+Stage), 0)*Vector3.forward*5);
                if (Kit.Ground(p, out var g, 6, 12)) Drop.At(g.point, .95f, 2.6f, 16*Director.Level.EnemyDamage, transform);
            }
        }

        /// <summary>A telegraphed burst on the ground.</summary>
        sealed class Drop : MonoBehaviour
        {
            float t, power, radius;
            public static void At(Vector3 p, float delay, float r, float damage, Transform parent)
            {
                var d = Kit.Child(parent, "letter").gameObject.AddComponent<Drop>();
                d.transform.position = p;
                d.t = delay;
                d.radius = r;
                d.power = damage;
                Fx.Ring(p+Vector3.up*.06f, Vector3.up, r, r*.2f, delay, Fx.Coral, Fx.Amber);
            }
            void Update()
            {
                t -= Time.deltaTime;
                if (t > 0) return;
                Fx.Explode(transform.position+Vector3.up*.4f, radius, Boom.Fire);
                Sfx.Play("boom_small", transform.position, .7f);
                Combat.Blast(transform.position+Vector3.up*.5f, radius, power, false, Element.Blast, 10);
                Destroy(gameObject);
            }
        }
    }
}
