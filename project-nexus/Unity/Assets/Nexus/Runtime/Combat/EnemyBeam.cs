using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// A held beam of an enemy: thin warning line, then the real thing. The hero's own beam can meet it head on;
    /// whoever pushes harder wins, tapping fire helps.
    /// </summary>
    public sealed class EnemyBeam : MonoBehaviour
    {
        public static readonly List<EnemyBeam> Live = new List<EnemyBeam>();
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() => Live.Clear();

        public Foe Owner;
        public Transform From;
        public float Warn = .9f, Length = 60, Width = .5f, Dps = 30, Follow = 40, Strength = 1;
        public Color A = Fx.White, B = Fx.Coral;
        /// <summary>The attack in the table. Set it and the beam announces itself.</summary>
        public string Attack;
        /// <summary>Called when the hero wins the clash.</summary>
        public Action Broken;
        public Vector3 Dir { get; private set; }
        public bool Firing => age > Warn;
        public bool Clashing { get; private set; }
        /// <summary>Meeting point between the enemy (0) and the hero (1).</summary>
        public float Balance { get; private set; } = .5f;

        MeshRenderer line;
        float age, life, tick, spark;
        bool told;

        public static EnemyBeam Fire(Foe owner, Transform from, Vector3 dir, float seconds)
        {
            var b = new GameObject("enemy beam").AddComponent<EnemyBeam>();
            b.Owner = owner;
            b.From = from;
            b.Dir = dir.normalized;
            b.life = seconds;
            return b;
        }
        void Start()
        {
            line = Fx.Surface(transform, Fx.Cross, 5, A, B, new Vector4(6, 0, 0, 0), .05f);
            Live.Add(this);
            if (Attack != null) Warn = Telegraph.Begin(Owner, Attack, From);
        }
        void OnDestroy() => Live.Remove(this);

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0) return;
            age += dt*(Owner ? TimeField.Rate(Owner.Center) : 1);
            if (!Owner || !Owner.Alive || Owner.Stunned || age > Warn+life)
            {
                End();
                return;
            }
            var h = Game.Hero;
            if (Firing && !told)
            {
                told = true;
                if (Attack != null) Telegraph.Strike(Owner, Attack);
            }
            Vector3 a = From ? From.position : Owner.Center, to = h ? h.Center-a : Dir;
            float turn = Follow*(Firing ? .55f : 1.6f)*(age > Warn-.25f && !Firing ? 0 : 1);
            Dir = Vector3.RotateTowards(Dir, to.normalized, turn*Mathf.Deg2Rad*dt, 0);
            Clashing = Firing && h && h.Powers.Beaming && Vector3.Angle(-Dir, h.Powers.BeamDir) < 26 && Vector3.Angle(Dir, to) < 22;
            Vector3 end;
            if (Clashing) end = Clash(h, a, dt);
            else end = Burn(h, a, dt);
            Draw(a, end);
        }

        Vector3 Burn(Hero h, Vector3 a, float dt)
        {
            Vector3 end = a+Dir*Length;
            if (Physics.SphereCast(a, .1f, Dir, out var hit, Length, L.Sight, QueryTriggerInteraction.Ignore)) end = hit.point;
            if (!Firing) return end;
            if (Kit.Chance(dt*30)) Fx.Impact(end, -Dir, 0, 0, true);
            if ((tick -= dt) > 0 || !h || !h.Alive) return end;
            tick = .12f;
            Vector3 d = h.Center-a;
            float along = Mathf.Clamp(Vector3.Dot(d, Dir), 0, (end-a).magnitude);
            if ((d-Dir*along).magnitude < Width+h.Radius*.7f)
                h.Take(new Hit { Damage = Dps*.12f*Settings.EnemyDamage, Dir = Dir, Point = h.Center, Kind = Element.Shock, From = Owner, Attack = Attack == null ? null : Attacks.Get(Attack) });
            return end;
        }

        /// <summary>Two beams meet. The balance drifts with the strength of both sides.</summary>
        Vector3 Clash(Hero h, Vector3 a, float dt)
        {
            Vector3 b = h.Powers.BeamFrom;
            float push = h.Powers.BeamPower*.34f-Strength*.30f;
            if (Controls.Down("fire") || Controls.Down("melee")) push += .035f/dt;
            Balance = Mathf.Clamp01(Balance-push*dt);
            Vector3 meet = Vector3.Lerp(a, b, Balance);
            if ((spark -= dt) <= 0)
            {
                spark = .05f;
                Fx.Flare(meet, Kit.R(1.6f, 2.6f), .1f, Fx.White, B);
                Fx.Emit(Puff.Spark, meet, Vector3.up, 1, 8, 12, .07f, .4f, Fx.Amber);
                Fx.Light(meet, Fx.White, 40, 20, .08f);
                Cam.Quake(meet, .12f, 30);
            }
            if (Balance <= .02f) Win(h, a);
            else if (Balance >= .98f)
            {
                h.Take(new Hit { Damage = 26*Settings.EnemyDamage, Dir = Dir, Point = h.Center, Kind = Element.Blast, Push = 14, From = Owner });
                Fx.Explode(h.Center, 2.4f, Boom.Fire);
                h.Powers.StopBeam();
                Balance = .5f;
            }
            return meet;
        }
        void Win(Hero h, Vector3 a)
        {
            Fx.Explode(a, 3.2f, Boom.Gold);
            Hud.Note(Loc.T("Beam broken"));
            Broken?.Invoke();
            if (Owner) Owner.Take(new Hit { Damage = 160*h.Power, Stagger = 150, Heavy = true, Dir = -Dir, Point = Owner.Center, Kind = Element.Energy, FromHero = true });
            End();
        }

        void Draw(Vector3 a, Vector3 end)
        {
            Vector3 d = end-a;
            float w = Firing ? Width*(1+.12f*Mathf.Sin(Time.time*55)) : .05f+.06f*age/Warn;
            line.transform.position = a;
            line.transform.rotation = Quaternion.LookRotation(d.sqrMagnitude > .01f ? d : Dir);
            line.transform.localScale = new Vector3(w, w, Mathf.Max(.1f, d.magnitude));
            if (Firing) Fx.Light(a, B, 12, 10, .06f);
        }
        public void End()
        {
            if (this) Destroy(gameObject);
        }
    }
}
