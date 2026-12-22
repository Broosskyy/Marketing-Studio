using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Mystic: Gravity Well, Rime, Storm Chain, Updraft, Slow Hour. The elements feed each other.</summary>
    public sealed partial class Powers
    {
        // ---- gravity well
        void Well()
        {
            hero.Rig.Do("cast_one", 1, true);
            Vector3 from = hero.Rig.HandL.position, at = Spot(45)+Vector3.up*2.2f;
            var b = Bolt.Shoot(from, (at-from).normalized*46, 5, true, Fx.Violet, Fx.Violet, .6f);
            b.Life = Mathf.Min(1.1f, Vector3.Distance(from, at)/46);
            b.Done = (o, t) => new GameObject("well").AddComponent<GravityWell>().Begin(o.transform.position, hero);
        }

        // ---- rime
        void Frost(PowerDef d)
        {
            hero.Rig.Do("cast_fan", 1.15f, true);
            StartCoroutine(After(.14f, () => Fan(d)));
        }
        void Fan(PowerDef d)
        {
            const float range = 13, half = 34;
            Vector3 o = hero.Center, f = (hero.Guns.AimPoint-o).normalized;
            Sfx.Play("glass_break", o, .5f, 1.8f);
            Sfx.Play("time_slow_in", o, .5f, 1.7f);
            for (int i = -5; i <= 5; i++)
            {
                Vector3 v = Quaternion.AngleAxis(i*half/5, Vector3.up)*f;
                Fx.Beam(o+v*.6f, o+v*Kit.R(8, range), .28f, .3f, Fx.White, Fx.Cyan);
                Fx.Emit(Puff.Smoke, o+v, v, .08f, 3, 16, .9f, .7f, new Color(.75f, .93f, 1, .55f));
                Fx.Emit(Puff.Chip, o+v, v, .1f, 2, 14, .07f, .8f, Color.white);
            }
            foreach (var w in GravityWell.All.ToArray())
                if (w && (w.transform.position-o).magnitude < range+8) w.Feed(Element.Frost);
            foreach (var t in Combat.Targets.ToArray())
            {
                if (!t.Alive || t.Side == 0) continue;
                Vector3 to = t.Center-o;
                if (to.magnitude > range+t.Radius || to.magnitude > 2 && Vector3.Angle(f, to) > half+8) continue;
                if (Physics.Linecast(o, t.Center, L.Sight, QueryTriggerInteraction.Ignore)) continue;
                if (t is Foe foe) foe.Chill(.62f);
                if (t.Take(new Hit { Damage = d.Damage*hero.Power, Kind = Element.Frost, FromHero = true, Stagger = 20, Push = 2, Dir = to.normalized, Normal = -to.normalized, Point = t.Center })) hero.Guns.Hit(t, false);
                if (Kit.Ground(t.Center, out var g, 0, 4)) Fx.Scorch(g.point, g.normal, 2.6f, Fx.Cyan, 7);
            }
        }

        // ---- storm chain
        void Storm(PowerDef d)
        {
            hero.Rig.Do("cast_bolt", 1.2f, true);
            StartCoroutine(After(.15f, () => Discharge(d)));
        }
        void Discharge(PowerDef d)
        {
            Vector3 p = hero.Rig.HandR.position;
            Sfx.Play("chain", p, 1, .9f, 14);
            Fx.Light(p, Fx.Cyan, 40, 24, .15f);
            foreach (var w in GravityWell.All.ToArray())
                if (w && Vector3.Angle(Cam.Forward, w.transform.position-Cam.Position) < 14)
                {
                    Fx.Beam(p, w.transform.position, .8f, .3f, Fx.White, Fx.Violet, true);
                    w.Feed(Element.Shock);
                    return;
                }
            var t = Combat.Seek(hero.Center, Cam.Forward, 34, 22);
            if (t == null)
            {
                Fx.Beam(p, hero.Guns.AimPoint, .6f, .25f, Fx.White, Fx.Cyan, true);
                return;
            }
            Fx.Beam(p, t.Center, .8f, .3f, Fx.White, Fx.Cyan, true);
            float dmg = d.Damage*hero.Power;
            Jolt(t, p, dmg);
            Chain(t, dmg*.85f, 4+(Game.Profile.Has("m_conduct") ? 3 : 0));
        }
        void Jolt(ITarget t, Vector3 from, float dmg)
        {
            Vector3 dir = (t.Center-from).normalized;
            if (t.Take(new Hit { Damage = dmg, Kind = Element.Shock, FromHero = true, Dir = dir, Normal = -dir, Point = t.Center, Stagger = 60 })) hero.Guns.Hit(t, false);
            Fx.Emit(Puff.Spark, t.Center, Vector3.up, 1, 12, 8, .06f, .4f, Fx.Cyan);
        }
        /// <summary>Jump from target to target. Cold conducts: the gap may be half as wide again after a chilled one.</summary>
        public void Chain(ITarget from, float dmg, int hops)
        {
            var done = new HashSet<ITarget> { from };
            var at = from;
            for (int i = 0; i < hops; i++)
            {
                float reach = 11*(Game.Profile.Has("m_conduct") && at is Foe f && f.Chilled ? 1.6f : 1);
                ITarget next = null;
                Combat.Around(at.Center, reach, 1, list);
                foreach (var t in list)
                    if (done.Add(t))
                    {
                        next = t;
                        break;
                    }
                if (next == null) break;
                Fx.Beam(at.Center, next.Center, .5f, .26f, Fx.White, Fx.Violet, true);
                Jolt(next, at.Center, dmg);
                Sfx.Play("chain", next.Center);
                dmg *= .9f;
                at = next;
            }
        }

        // ---- updraft
        void Rise(PowerDef d)
        {
            hero.Rig.Do("cast_up", 1.2f);
            hero.Occupy(.4f);
            Vector3 at = Spot(32);
            StartCoroutine(After(.25f, () =>
            {
                if (Kit.Ground(at, out var g, 3, 12)) at = g.point;
                Sfx.Play("gravity_well", at, .8f, 1.4f, 12);
                Fx.Ring(at, Vector3.up, 6.5f, .6f, .6f, Fx.White, Fx.Violet, .1f);
                for (int i = 0; i < 9; i++)
                {
                    Vector3 p = at+Quaternion.Euler(0, i*40, 0)*Vector3.forward*Kit.R(1, 6);
                    Fx.Beam(p, p+Vector3.up*Kit.R(4, 8), .22f, .5f, Fx.White, Fx.Violet);
                }
                Fx.Emit(Puff.Chip, at, Vector3.up, .15f, 30, 9, .12f, 2, Color.white, 5);
                Combat.Around(at+Vector3.up, 6.5f, 1, list);
                foreach (var t in list.ToArray())
                {
                    if (t is Foe f) f.Lift(2.8f, 5);
                    if (t.Take(new Hit { Damage = d.Damage*hero.Power, Kind = Element.Gravity, FromHero = true, Stagger = 20, Dir = Vector3.up, Normal = Vector3.up, Point = t.Center })) hero.Guns.Hit(t, false);
                }
            }));
        }

        // ---- slow hour
        void Bubble()
        {
            hero.Rig.Do("cast_one", 1, true);
            Vector3 at = Spot(30);
            StartCoroutine(After(.12f, () => TimeField.Open(at, 7.5f, 6.5f)));
        }
    }

    /// <summary>Pulls enemies and loose things together, then collapses. Lightning or frost thrown into it changes the collapse.</summary>
    public sealed class GravityWell : MonoBehaviour
    {
        public static readonly List<GravityWell> All = new List<GravityWell>();
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() => All.Clear();
        static readonly Collider[] cols = new Collider[40];

        Hero hero;
        float age;
        Transform core;
        Element fed = Element.Gravity;
        public Element Fed => fed;

        public void Begin(Vector3 p, Hero h)
        {
            hero = h;
            transform.position = p;
            All.Add(this);
            core = Fx.Surface(transform, Fx.Quad, 7, Fx.White, Fx.Violet, new Vector4(.3f, 0, 0, 0), .4f).transform;
            for (int i = 0; i < 3; i++)
            {
                var r = Fx.Surface(transform, Fx.Quad, 4, Fx.Violet, Fx.Cyan, new Vector4(.08f, 0, 0, 0));
                r.transform.localRotation = Quaternion.Euler(70+i*20, i*55, 0);
                r.transform.localScale = Vector3.one*(5+i*2);
            }
            Sfx.Play("gravity_well", p, 1, 1, 14);
        }
        void OnDestroy() => All.Remove(this);

        /// <summary>Charge the well with another element.</summary>
        public void Feed(Element e)
        {
            fed = e;
            age = Mathf.Min(age, 2.4f);
            Fx.Shell(transform.position, 1, 5, .4f, Fx.White, e == Element.Frost ? Fx.Cyan : Fx.Violet);
            Hud.Note(Loc.T(e == Element.Frost ? "Frozen well" : "Charged well"));
        }

        void Update()
        {
            float dt = Time.deltaTime;
            age += dt;
            float k = Kit.OutBack(age*3);
            if (core)
            {
                core.rotation = Cam.View.transform.rotation;
                core.localScale = Vector3.one*3.2f*k*(1+.06f*Mathf.Sin(age*30));
            }
            transform.Rotate(0, 220*dt, 0);
            Dust(dt);
            Pull(dt);
            if (age > 3.6f) Collapse();
        }
        void Dust(float dt)
        {
            Color c = fed == Element.Frost ? Fx.Cyan : Fx.Violet;
            if (Kit.Chance(dt*50))
            {
                var r = Random.onUnitSphere*Kit.R(5, 10);
                Fx.Emit(Puff.Glow, transform.position+r, -r, .1f, 1, 11, .3f, .8f, c);
            }
            if (Kit.Chance(dt*6)) Fx.Warp(transform.position, 12, .4f, -.05f);
            if (fed == Element.Shock && Kit.Chance(dt*24)) Fx.Beam(transform.position, transform.position+Random.onUnitSphere*Kit.R(3, 6), .3f, .14f, Fx.White, Fx.Cyan, true);
        }
        void Pull(float dt)
        {
            foreach (var f in Foe.All.ToArray())
            {
                if (!f || !f.Alive) continue;
                Vector3 d = transform.position-f.Center;
                if (d.magnitude < 14) f.Pull(d.normalized*Mathf.Lerp(26, 9, d.magnitude/14)*dt/Mathf.Max(.4f, f.Weight));
            }
            int n = Physics.OverlapSphereNonAlloc(transform.position, 13, cols, 1 << L.Debris);
            for (int i = 0; i < n; i++)
                if (cols[i].attachedRigidbody) cols[i].attachedRigidbody.AddForce((transform.position-cols[i].transform.position)*5, ForceMode.Acceleration);
        }
        void Collapse()
        {
            Vector3 p = transform.position;
            float dmg = PowerBook.Get("well").Damage*hero.Power*(fed == Element.Gravity ? 1 : 1.35f);
            Fx.Explode(p, 7, fed == Element.Gravity ? Boom.Void : Boom.Plasma);
            Combat.Blast(p, 9, dmg, true, fed == Element.Gravity ? Element.Blast : fed, 18, 120, hero.Guns.Hit);
            if (fed == Element.Frost)
                foreach (var f in Foe.All.ToArray())
                    if (f.Alive && (f.Center-p).sqrMagnitude < 110) f.Chill(1.6f);
            if (fed == Element.Shock)
                for (int i = 0; i < 10; i++) Fx.Beam(p, p+Random.onUnitSphere*Kit.R(5, 9), .5f, .25f, Fx.White, Fx.Cyan, true);
            Destroy(gameObject);
        }
    }
}
