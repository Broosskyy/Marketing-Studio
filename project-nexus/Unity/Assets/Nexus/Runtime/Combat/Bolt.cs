using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Pooled projectile: plasma, missiles, thrown shield, grenades and enemy shots share the same flight code.</summary>
    public sealed class Bolt : MonoBehaviour
    {
        public static readonly List<Bolt> Live = new List<Bolt>();
        static readonly int A = Shader.PropertyToID("_ColorA"), B = Shader.PropertyToID("_ColorB");

        public float Damage, Blast, Gravity, Turn, Life, Radius, Stagger, Push;
        public Vector3 V, AimPoint;
        public bool Hero, HasPoint;
        public ITarget Aim;
        public Boom Style;
        public Element Kind;
        public WeaponDef Gun;
        /// <summary>The announced attack it belongs to.</summary>
        public AttackDef Attack;
        public Action<Bolt, ITarget> Done;
        public Action<ITarget, bool> OnHit;

        string key;
        TrailRenderer trail;
        Transform body, glow;
        MeshRenderer glowR;
        float age, spent = -1;
        int bounces;
        bool plain;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() => Live.Clear();

        public static Bolt Shoot(Vector3 p, Vector3 v, float damage, bool hero, Color a, Color b, float size = .35f, string model = null)
        {
            string key = "bolt:"+model;
            var go = Pool.Take(key, () => Make(model));
            var o = go.GetComponent<Bolt>();
            o.key = key;
            o.Launch(p, v, damage, hero, a, b, size);
            return o;
        }

        static GameObject Make(string model)
        {
            var go = new GameObject("bolt");
            var o = go.AddComponent<Bolt>();
            o.plain = model == null;
            if (model != null)
            {
                var m = Kit.Spawn(model, go.transform);
                foreach (var c in m.GetComponentsInChildren<Collider>()) Destroy(c);
                o.body = m.transform;
            }
            o.glowR = Fx.Surface(go.transform, Fx.Quad, 0, Fx.White, Fx.White, Vector4.zero, .1f);
            o.glow = o.glowR.transform;
            o.trail = Fx.Trail(go.transform, o.plain ? .12f : .5f, 1, Fx.White, Fx.White);
            return go;
        }

        void Launch(Vector3 p, Vector3 v, float damage, bool hero, Color a, Color b, float size)
        {
            transform.SetPositionAndRotation(p, Quaternion.LookRotation(v));
            V = v;
            Damage = damage;
            Hero = hero;
            Life = 5;
            Radius = .12f;
            Blast = Gravity = Turn = 0;
            Stagger = 8;
            Push = 3;
            Kind = Element.Energy;
            Style = Boom.Fire;
            Gun = null;
            Attack = null;
            Aim = null;
            HasPoint = false;
            Done = null;
            OnHit = null;
            age = 0;
            spent = -1;
            bounces = 0;
            Tint(a, b, size);
            Show(true);
            trail.Clear();
            Live.Add(this);
        }

        void Tint(Color a, Color b, float size)
        {
            a.a = b.a = 1;
            glow.localScale = Vector3.one*size*(plain ? 2.6f : 1.4f);
            glowR.sharedMaterial.SetColor(A, a);
            glowR.sharedMaterial.SetColor(B, b);
            trail.widthMultiplier = size;
            trail.sharedMaterial.SetColor(A, a);
            trail.sharedMaterial.SetColor(B, b);
        }
        void Show(bool on)
        {
            glowR.enabled = on;
            trail.emitting = on;
            if (body) body.gameObject.SetActive(on);
        }

        public Bolt Bouncy(int n)
        {
            bounces = n;
            return this;
        }

        /// <summary>Turn a hostile shot into one of the hero's.</summary>
        public void Reflect(Vector3 dir, float power)
        {
            Hero = true;
            Attack = null;
            Aim = null;
            HasPoint = false;
            Turn = Gravity = 0;
            V = dir.normalized*Mathf.Max(40, V.magnitude);
            Damage *= power;
            age = 0;
            Life = 2;
            OnHit = Game.Hero.Guns.Hit;
            Tint(Fx.White, Fx.Teal, .3f);
        }

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0) return;
            if (spent >= 0)
            {
                spent += dt;
                if (spent > .5f) Park();
                return;
            }
            if (!Hero) dt *= TimeField.Rate(transform.position);
            age += dt;
            if (age > Life)
            {
                End(null, transform.position, Vector3.up);
                return;
            }
            Steer(dt);
            Fly(dt);
        }

        void Steer(float dt)
        {
            V += Vector3.down*Gravity*dt;
            if (Turn <= 0) return;
            Vector3 at;
            if (Aim != null && Aim.Alive) at = Aim.Center;
            else if (HasPoint) at = AimPoint;
            else return;
            V = Vector3.RotateTowards(V, (at-transform.position).normalized*V.magnitude, Turn*Mathf.Deg2Rad*dt*Mathf.Clamp01(age*3), 0);
        }

        void Fly(float dt)
        {
            Vector3 p = transform.position, step = V*dt;
            float len = step.magnitude;
            if (Cam.View && glow) glow.rotation = Cam.View.transform.rotation;
            if (Physics.SphereCast(p, Radius, V.normalized, out var h, len, Hero ? L.Shot : L.Solid, QueryTriggerInteraction.Ignore))
            {
                var t = Combat.Of(h.collider);
                if (t == null || !Hero || t.Side != 0)
                {
                    if (bounces > 0 && t == null) Bounce(h);
                    else End(t, h.point, h.normal, h.collider);
                    return;
                }
            }
            if (!Hero && Meets(p, len, out var hit)) return;
            transform.position = p+step;
            if (V.sqrMagnitude > .1f) transform.rotation = Quaternion.LookRotation(V);
            if (body && bounces > 0) body.Rotate(500*dt, 300*dt, 0);
        }
        void Bounce(RaycastHit h)
        {
            bounces--;
            V = Vector3.Reflect(V, h.normal)*.62f;
            transform.position = h.point+h.normal*(Radius+.02f);
            Sfx.Play("casing", h.point, .8f, .6f);
        }

        /// <summary>Hostile shots test the player's side by distance, because the hero is not on a layer they collide with.</summary>
        bool Meets(Vector3 p, float len, out ITarget who)
        {
            Vector3 dir = V.normalized;
            foreach (var t in Combat.Targets)
            {
                if (t.Side != 0 || !t.Alive) continue;
                Vector3 d = t.Center-p;
                float along = Mathf.Clamp(Vector3.Dot(d, dir), 0, len), r = t.Radius+Radius;
                if ((d-dir*along).sqrMagnitude >= r*r) continue;
                who = t;
                End(t, p+dir*along, -dir);
                return true;
            }
            who = null;
            return false;
        }

        void End(ITarget t, Vector3 p, Vector3 n, Collider part = null)
        {
            spent = 0;
            Live.Remove(this);
            Show(false);
            transform.position = p;
            if (Blast > 0)
            {
                Fx.Explode(p, Blast, Style);
                Combat.Blast(p, Blast, Damage, Hero, Kind == Element.Energy ? Element.Blast : Kind, 12, 45, OnHit, Attack);
            }
            else if (t != null) Strike(t, p, n, part);
            else if (age < Life) Fx.Hit(p, n, Fx.On(part), .8f);
            var done = Done;
            Done = null;
            done?.Invoke(this, t);
        }
        void Strike(ITarget t, Vector3 p, Vector3 n, Collider part)
        {
            var h = new Hit { Damage = Damage, Point = p, Normal = n, Dir = V.normalized, Kind = Kind, FromHero = Hero, Stagger = Stagger, Push = Push, Gun = Gun, Part = part, Attack = Attack, Via = Hero ? Source.Unknown : Source.Gun };
            if (Hero && part)
            {
                h.Zone = Zones.Of(part, t, p);
                h.Crit = h.Zone == HitZone.Head || h.Zone == HitZone.Weak;
                if (h.Crit) h.Damage *= 1.6f;
            }
            bool ok = t.Take(h);
            if (Hero) Fx.Impact(p, n, t.Surface, 0, h.Crit);
            if (ok) OnHit?.Invoke(t, h.Crit);
        }

        void Park()
        {
            spent = -1;
            Aim = null;
            OnHit = null;
            Gun = null;
            Attack = null;
            Pool.Give(key, gameObject);
        }
        void OnDestroy() => Live.Remove(this);
    }
}
