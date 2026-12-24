using UnityEngine;

namespace Nexus
{
    /// <summary>Inner Energy: Sunbeam with its clash, Blink Strike, Ember Volley, Corona, Kindle.</summary>
    public sealed partial class Powers
    {
        float beam = -1, beamTick, volley = -1, volleyTick, kindle, again;
        int volleySide = 1;
        Skill held;
        MeshRenderer beamA, beamB;
        MeshRenderer[] beams;
        AudioSource beamSound;

        public bool Beaming => beam >= 0;
        public Vector3 BeamDir { get; private set; }
        public Vector3 BeamFrom { get; private set; }
        /// <summary>1 at the start, up to 2.4 after three seconds. The energy form adds a half.</summary>
        public float BeamPower => beam < 0 ? 0 : 1+Mathf.Min(1.4f, beam*.47f)+(hero.Form == Form.Ascended ? .5f : 0);
        public bool Kindled => kindle > 0;

        void InitInner()
        {
            beamA = Fx.Surface(transform, Fx.Cross, 5, Fx.White*2, Fx.Amber*1.4f, new Vector4(6, 0, 0, 0), .05f);
            beamB = Fx.Surface(transform, Fx.Cross, 13, Fx.White, Fx.Teal, Vector4.one, .05f);
            beams = new[] { beamA, beamB };
            beamA.enabled = beamB.enabled = false;
            beamSound = Sfx.Loop("beam_loop", transform, 9);
        }
        void TickInner(float dt)
        {
            if (beam >= 0) Beam(dt);
            if (volley >= 0) Volley(dt);
            if (kindle > 0) Burn(dt);
            again -= dt;
            beamSound.volume = Mathf.MoveTowards(beamSound.volume, beam >= 0 ? .8f*Sfx.Effects : 0, dt*5);
        }

        // ---- sunbeam
        void StartBeam(Skill s)
        {
            held = s;
            beam = 0;
            beamTick = 0;
            beamA.enabled = beamB.enabled = true;
            hero.Guns.Holster();
            hero.Rig.Hold("cast", 1, .1f);
            Sfx.Play("beam_start", hero.Center);
        }
        void Beam(float dt)
        {
            beam += dt;
            hero.Energy -= 17*dt;
            hero.Rig.Hold("cast", 1, .1f);
            Vector3 a = (hero.Rig.HandR.position+hero.Rig.HandL.position)*.5f+hero.transform.forward*.25f;
            Vector3 d = (hero.Guns.AimPoint-a).normalized, b = a+d*120;
            BeamFrom = a;
            BeamDir = d;
            bool clash = Meeting(out var meet);
            if (clash) b = meet;
            else if (Physics.SphereCast(a, .35f, d, out var h, 120, L.Shot, QueryTriggerInteraction.Ignore)) b = Touch(h, dt);
            DrawBeam(a, b);
            if ((beamTick -= dt) <= 0)
            {
                beamTick = .1f;
                if (!clash) Combat.Ray(a, d, 120, new Hit { Damage = 17*hero.Power*BeamPower*.8f, Kind = Element.Energy, FromHero = true, Stagger = 9*BeamPower, Push = 2 }, L.Shot, 3, 0, hero.Guns.Hit);
                Cam.Quake(a, .07f*BeamPower, 10);
            }
            if (hero.Grounded) hero.Velocity *= .9f;
            // A clash may run longer than the usual four and a half seconds.
            if (beam > .25f && !Controls.Held(held.Key) || beam > (clash ? 9 : 4.5f) || hero.Energy <= 0) StopBeam();
        }
        static bool Meeting(out Vector3 at)
        {
            at = default;
            foreach (var e in EnemyBeam.Live)
            {
                if (!e.Clashing) continue;
                at = Vector3.Lerp(e.From ? e.From.position : e.Owner.Center, Game.Hero.Powers.BeamFrom, e.Balance);
                return true;
            }
            return false;
        }
        static Vector3 Touch(RaycastHit h, float dt)
        {
            if (Kit.Chance(dt*40))
            {
                Fx.Explode(h.point, .9f, Boom.Gold, false);
                if (Combat.Of(h.collider) == null) Fx.Scorch(h.point, h.normal, 1.2f, Fx.Amber, 6);
            }
            return h.point;
        }
        void DrawBeam(Vector3 a, Vector3 b)
        {
            float w = .32f+.24f*BeamPower+.08f*Mathf.Sin(Time.time*60);
            foreach (var r in beams)
            {
                r.transform.position = a;
                r.transform.rotation = Quaternion.LookRotation(b-a);
                r.transform.localScale = new Vector3(w, w, Vector3.Distance(a, b));
            }
            Fx.Light(a, Fx.Amber, 14*BeamPower, 12, .06f);
        }
        public void StopBeam()
        {
            if (beam < 0) return;
            beam = -1;
            beamA.enabled = beamB.enabled = false;
            hero.Rig.Hold(null);
            Sfx.Play("beam_end", hero.Center);
        }

        // ---- blink strike
        void Blink(PowerDef d)
        {
            again = Game.Profile.Has("i_afterimage") ? 2.6f : 0;
            Step(d);
        }
        /// <summary>The second step of Afterimage is free.</summary>
        bool Again()
        {
            if (again <= 0 || hero.Busy || Channeling) return false;
            again = 0;
            Step(PowerBook.Get("blink"));
            return true;
        }
        void Step(PowerDef d)
        {
            Vector3 from = hero.Center;
            var t = Combat.Seek(from, Cam.Forward, 24, 24);
            Vector3 dir = t != null ? t.Center-from : hero.Flying ? Cam.Forward*11 : Kit.Flat(Cam.Forward).normalized*11;
            float len = Mathf.Max(0, dir.magnitude-(t != null ? t.Radius+1.1f : 0));
            if (Physics.SphereCast(from, .35f, dir.normalized, out var wall, len, L.Sight, QueryTriggerInteraction.Ignore)) len = Mathf.Max(0, wall.distance-.3f);
            Ghost(from);
            hero.Blink(dir.normalized*len);
            Vector3 to = hero.Center;
            Fx.Beam(from, to, .5f, .22f, Fx.White, Fx.Amber);
            Fx.Warp(to, 3.4f, .3f, .07f);
            Sfx.Play("teleport", to, .8f, 1.2f);
            hero.Invulnerable = Mathf.Max(hero.Invulnerable, .3f);
            hero.Rig.Do("counter", 1.5f);
            Cam.Quake(to, .25f, 12);
            Slash(from, to, t, d.Damage*hero.Power);
        }
        /// <summary>Everything along the way is cut, the target gets the full blow.</summary>
        void Slash(Vector3 from, Vector3 to, ITarget main, float dmg)
        {
            Vector3 d = (to-from).normalized;
            foreach (var t in Combat.Targets.ToArray())
            {
                if (!t.Alive || t.Side == 0) continue;
                float along = Mathf.Clamp(Vector3.Dot(t.Center-from, d), 0, (to-from).magnitude+1.6f);
                if (t != main && (t.Center-from-d*along).magnitude > t.Radius+1) continue;
                bool full = t == main;
                var h = new Hit { Damage = dmg*(full ? 1 : .6f), Kind = Element.Blade, FromHero = true, Heavy = full, Crit = full, Stagger = full ? 85 : 40, Push = 7, Dir = d, Normal = -d, Point = t.Center-d*t.Radius*.8f };
                if (!t.Take(h)) continue;
                hero.Guns.Hit(t, full);
                Fx.Beam(h.Point+new Vector3(-.8f, .6f, 0), h.Point+new Vector3(.8f, -.6f, 0), .2f, .16f, Fx.White, Fx.Amber);
            }
        }
        void Ghost(Vector3 at)
        {
            Fx.Flare(at, 2.2f, .35f, Fx.Amber, Fx.Coral);
            Fx.Emit(Puff.Glow, at, Vector3.up, .7f, 14, 1.4f, .4f, .6f, Fx.Amber, .5f);
            if (!Game.Profile.Has("i_afterimage")) return;
            StartCoroutine(After(.45f, () =>
            {
                Fx.Explode(at, 2.6f, Boom.Gold);
                Combat.Blast(at, 3.4f, 55*hero.Power, true, Element.Energy, 12, 60, hero.Guns.Hit);
            }));
        }

        // ---- ember volley
        void StartVolley(Skill s)
        {
            held = s;
            volley = 0;
            volleyTick = 0;
            hero.Guns.Holster();
        }
        void Volley(float dt)
        {
            volley += dt;
            hero.Energy -= 11*dt;
            hero.Rig.Hold("volley", 1, .08f);
            if ((volleyTick -= dt) <= 0)
            {
                volleyTick = .11f/hero.Haste;
                volleySide = -volleySide;
                Vector3 p = (volleySide > 0 ? hero.Rig.HandR : hero.Rig.HandL).position+hero.transform.forward*.2f;
                Vector3 d = (hero.Guns.AimPoint-p).normalized+Random.insideUnitSphere*.025f;
                var b = Bolt.Shoot(p, d*62, held.Def.Damage*hero.Power, true, Fx.White, Fx.Amber, .24f);
                b.Aim = hero.Guns.Target;
                b.Turn = 60;
                b.Stagger = 12;
                b.OnHit = hero.Guns.Hit;
                Fx.Flare(p, .7f, .06f, Fx.White, Fx.Amber);
                Sfx.Play("shot_helix", p, .4f, 1.5f, 6, .05f);
            }
            if (volley > .2f && !Controls.Held(held.Key) || volley > 3.5f || hero.Energy <= 0)
            {
                volley = -1;
                hero.Rig.Hold(null);
            }
        }

        // ---- corona
        void Corona(PowerDef d)
        {
            hero.Rig.Do("burst", 1.3f);
            hero.Occupy(.5f);
            hero.Invulnerable = Mathf.Max(hero.Invulnerable, .45f);
            StartCoroutine(After(.21f, () =>
            {
                Vector3 c = hero.Center;
                Fx.Wave(c, 9, .45f, Fx.White, Fx.Amber);
                Fx.Warp(c, 16, .5f, .12f);
                Fx.Light(c, Fx.Amber, 70, 30, .5f);
                if (Kit.Ground(c, out var g, 0, 3)) Fx.Ring(g.point, g.normal, .5f, 9, .5f, Fx.White, Fx.Amber, .18f);
                Sfx.Play("shockwave", c, 1, 1.1f, 20);
                Cam.Quake(c, .5f, 25);
                Combat.Blast(c, 9, d.Damage*hero.Power, true, Element.Energy, 24, 130, hero.Guns.Hit);
                foreach (var b in Bolt.Live.ToArray())
                    if (!b.Hero && (b.transform.position-c).sqrMagnitude < 130) b.Reflect(b.transform.position-c, 3*hero.Power);
            }));
        }

        // ---- kindle
        void Kindle()
        {
            kindle = 9;
            hero.Rig.Do("burst", 1.1f);
            hero.Occupy(.45f);
            Sfx.Play("overdrive_on", hero.Center, .6f, 1.3f);
            Fx.Emit(Puff.Fire, hero.Center+Vector3.down*.7f, Vector3.up, .12f, 9, 4.5f, .45f, .55f, Color.white, .45f);
        }
        void Burn(float dt)
        {
            kindle -= dt;
            if (hero.Health > hero.MaxHealth*.15f) hero.Health -= 3*dt;
            if (Kit.Chance(dt*40)) Fx.Emit(Puff.Fire, hero.Center+Random.insideUnitSphere*.45f, Vector3.up, .3f, 1, 1.8f, .3f, .4f, Color.white);
            if (Kit.Chance(dt*20)) Fx.Emit(Puff.Glow, hero.Center, Vector3.up, .5f, 1, 2, .3f, .5f, Fx.Amber, .5f);
        }
    }
}
