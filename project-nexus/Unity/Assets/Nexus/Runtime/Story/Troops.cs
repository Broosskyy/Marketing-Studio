using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    public enum Troop { Rifle, Shield, Scout, Officer }

    /// <summary>The one place that decides who the Cinder Syndicate sends to a mission: people on the ground, drones as scouts.</summary>
    public static class Troops
    {
        public static Foe Spawn(Troop kind, Vector3 p, float yaw)
        {
            switch (kind)
            {
                case Troop.Shield: return Foe.Spawn<Breacher>(p, yaw);
                case Troop.Scout: return Foe.Spawn<Hornet>(p+Vector3.up*4, yaw);
                case Troop.Officer: return Foe.Spawn<Engineer>(p, yaw);
                default: return Foe.Spawn<Trooper>(p, yaw);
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
            if (Foe is Human h && h.Seized) Tied = true;   // the silent takedown of the blade counts as well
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
}
