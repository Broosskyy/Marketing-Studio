using System;
using UnityEngine;

namespace Nexus
{
    /// <summary>States that powers leave on an enemy (chill, frost, lift, slow time), the combos between them, and hit reactions.</summary>
    public abstract partial class Foe
    {
        /// <summary>Raised once per enemy when it notices the player's side. For the story and for modes.</summary>
        public static event Action<Foe> Alerted;
        /// <summary>A sound that watchful enemies may hear: place and radius in metres.</summary>
        public static event Action<Vector3, float> Noise;
        public static void MakeNoise(Vector3 at, float radius) => Noise?.Invoke(at, radius);

        bool awake;
        public bool Awake
        {
            get => awake;
            set
            {
                if (value && !awake)
                {
                    awake = true;
                    Alerted?.Invoke(this);
                }
                else awake = value;
            }
        }

        /// <summary>Uses its own senses instead of the simple distance check.</summary>
        protected virtual bool Watchful => false;
        public virtual bool Humanoid => false;
        /// <summary>0 takes every status fully, 1 none of them. Bosses sit in between.</summary>
        protected virtual float Resist => 0;

        protected float chill, frozen, lifted, juggle;
        float chillRest, liftTop, drop, prone, proneFor;
        Vector3 tilt, tiltV, proneAxis;

        public bool Chilled => chill > .3f || frozen > 0;
        public bool Frozen => frozen > 0;
        public bool Lifted => lifted > 0;
        public bool Airborne => !Flier && !grounded;
        public bool Stunned => stun > 0 || frozen > 0;
        /// <summary>Lies on the ground after a blow and gets up again.</summary>
        public bool Prone => prone > 0;
        /// <summary>How fast this enemy's own clock runs: cold and time fields slow it, frost stops it.</summary>
        public float Tempo { get; private set; } = 1;
        Color Glow => frozen > 0 || chill > .3f ? Fx.Cyan : lifted > 0 ? Fx.Violet : Pixel ? Fx.Magenta : Fx.Amber;

        /// <summary>Advance all states and return the enemy's own time step.</summary>
        float Statuses(float dt)
        {
            if ((chillRest -= dt) < 0) chill = Mathf.MoveTowards(chill, 0, dt*.22f);
            juggle -= dt;
            if (frozen > 0)
            {
                frozen -= dt;
                V = new Vector3(0, V.y, 0);
                if (Kit.Chance(dt*7)) Fx.Emit(Puff.Glow, Center+UnityEngine.Random.insideUnitSphere*Size, Vector3.up, .6f, 1, .3f, .16f, .9f, Fx.Cyan);
                if (frozen <= 0) Thaw();
            }
            if (lifted > 0 && (lifted -= dt) <= 0) Drop();
            float rate = TimeField.Rate(Center)*(1-.45f*Mathf.Clamp01(chill)*(1-Resist));
            Tempo = frozen > 0 ? 0 : rate;
            return dt*rate;
        }
        /// <summary>Goes on with its attack whatever hits it. Then its sign must stay as well, or the attack comes without a warning.</summary>
        protected virtual bool Steady => false;
        /// <summary>Stop the enemy in what it does: the attack, its sign and its place among the attackers are gone.</summary>
        protected void Halt(float seconds)
        {
            if (seconds <= 0 || Steady) return;
            stun = Mathf.Max(stun, seconds);
            Release();
            Telegraph.Cancel(this);
            Staggered();
        }

        // ---- frost
        /// <summary>Add cold. At 1 the enemy freezes solid.</summary>
        public void Chill(float amount)
        {
            if (dead || frozen > 0) return;
            chill += amount*(1-Resist)/Mathf.Max(1, Weight*.55f);
            chillRest = 3;
            if (chill < 1) return;
            chill = 1;
            frozen = Mathf.Lerp(3, .9f, Resist);
            Release();
            if (Resist < .5f)
            {
                Telegraph.Cancel(this);
                Staggered();
            }
            if (Kit.Ground(Center, out var floor, 0, Height+1)) Fx.Crystals(floor.point, floor.normal, Size*1.5f, 9, frozen);     // the ice stands as long as it holds
            Fx.Emit(Puff.Chip, Center, Vector3.up, .8f, 10, 3, .08f, .9f, Color.white, Size*.6f);
            Sfx.Play("glass_break", Center, .4f, 1.7f);
        }
        void Thaw() => chill = .5f;
        void Shatter(ref Hit h)
        {
            frozen = 0;
            chill = 0;
            h.Damage = h.Damage*2.2f+30*Game.Hero.Power;
            h.Crit = true;
            h.Stagger += 60;
            Vector3 c = Center;
            Fx.Crystals(c, Vector3.up, Size*1.5f, 6, .3f);
            Fx.Crystals(c, Vector3.down, Size*1.5f, 6, .3f);
            Fx.Emit(Puff.Chip, c, Vector3.up, .95f, 26, 9, .16f, 1.4f, Color.white, Size*.5f);
            Fx.Emit(Puff.Spark, c, Vector3.up, 1, 18, 10, .06f, .5f, Fx.Cyan);
            Sfx.Play("glass_break", c, 1, 1, 14);
            Hud.Note(Loc.T("Shatter"));
            if (!Game.Profile.Has("m_shatter")) return;
            foreach (var f in All.ToArray())
            {
                if (f == this || !f.Alive || (f.Center-c).sqrMagnitude > 30) continue;
                Fx.Beam(c, f.Center, .12f, .15f, Fx.White, Fx.Cyan);
                f.Chill(.5f);
                f.Take(new Hit { Damage = 28*Game.Hero.Power, Kind = Element.Frost, FromHero = true, Dir = (f.Center-c).normalized, Point = f.Center, Stagger = 15 });
            }
        }

        // ---- gravity
        /// <summary>Hold the enemy in the air for a while, then drop it.</summary>
        public void Lift(float seconds, float height)
        {
            if (dead || Resist > .8f) return;
            lifted = Mathf.Max(lifted, seconds*(1-Resist)/Mathf.Max(1, Weight*.45f));
            liftTop = transform.position.y+height/Mathf.Max(1, Weight*.5f);
            grounded = false;
            Halt(lifted+.3f);
        }
        void Rise(float dt)
        {
            float up = Mathf.Clamp((liftTop-transform.position.y)*3.2f, -2, 9);
            V = Kit.Damp(V, new Vector3(0, up+Mathf.Sin(age*3)*.3f, 0), 5, dt);
        }
        void Drop()
        {
            lifted = 0;
            if (Flier) return;
            V.y = -24;
            drop = 34*Game.Hero.Power;
        }
        /// <summary>Slam a lifted enemy down at once.</summary>
        public void Slam(float damage)
        {
            lifted = 0;
            juggle = 0;
            V = Vector3.down*34;
            drop = damage;
        }
        void Dropped(float speed)
        {
            juggle = 0;
            if (drop <= 0) return;
            float d = drop;
            drop = 0;
            Fx.Ring(transform.position, Vector3.up, .3f, 2.8f, .4f, Fx.White, Fx.Violet);
            Fx.Emit(Puff.Dust, transform.position, Vector3.up, .8f, 9, 4, .7f, 1, new Color(.8f, .75f, .67f, .6f));
            Sfx.Play("land_heavy", transform.position, .8f, .9f);
            Take(new Hit { Damage = d, Stagger = 45, Kind = Element.Impact, FromHero = true, Dir = Vector3.down, Point = Center });
        }
        /// <summary>Knock into the air for an air combo. Returns false for enemies that are too heavy.</summary>
        public bool Toss(float up)
        {
            if (Weight > 3 || Resist > 0)
            {
                stagger += 25;
                return false;
            }
            V = new Vector3(V.x*.2f, Flier ? up*.4f : up, V.z*.2f);
            grounded = false;
            juggle = 1.3f;
            Halt(1.2f);
            return true;
        }
        /// <summary>Hold height for the next blow of an air combo.</summary>
        public void Hang()
        {
            if (Weight > 3 || Flier || grounded) return;
            V = new Vector3(0, 2.6f, 0);
            juggle = 1;
            stun = Mathf.Max(stun, .8f);
        }

        // ---- stealth and parry
        /// <summary>Has not noticed the hero. Only watchful families can be surprised.</summary>
        public virtual bool Unaware => Watchful && !Awake && !Stunned;
        /// <summary>Held by a takedown.</summary>
        public virtual void Seize() => stun = 3;
        public virtual void Subdue() => Take(new Hit { Damage = 8000, Dir = Vector3.down, Point = Center, Kind = Element.Impact, FromHero = true });
        /// <summary>The hero parried this enemy's blow.</summary>
        public virtual void Parried()
        {
            Halt(1.8f*(1-Resist*.6f)/Mathf.Max(1, Weight*.5f));
        }

        /// <summary>Own way of going down instead of bursting into parts. True when it took over.</summary>
        protected virtual bool Collapse(Hit h) => false;
        /// <summary>The object is kept after Collapse and removes itself.</summary>
        protected virtual bool Stays => false;
        /// <summary>Leave the fight alive. Counts as gone for the story and for modes.</summary>
        protected void Retire()
        {
            if (dead) return;
            dead = true;
            Release();
            Telegraph.Cancel(this);
            Died?.Invoke(this);
            Destroy(gameObject);
        }

        // ---- reactions
        /// <summary>Rules, element combos and the visible recoil of the body. Runs before the damage is applied.</summary>
        Hit React(Hit h)
        {
            if (h.FromHero && h.Damage < 9000)
            {
                h.Damage *= Rules.Now.Dealt*Law.Dealt(this, h);
                bool heavy = h.Heavy || h.Stagger >= 60 || h.Kind == Element.Blast || h.Kind == Element.Impact;
                if (frozen > 0 && heavy) Shatter(ref h);
                else if (h.Kind == Element.Shock && Chilled)
                {
                    h.Damage *= 1.35f;
                    if (Resist < .5f) Halt(1.4f*(1-Resist));
                    else stun = Mathf.Max(stun, 1.4f*(1-Resist));
                }
                if (lifted > 0 && h.Kind != Element.Gravity) h.Damage *= 1.25f;
                if (h.Kind == Element.Frost) Chill(.12f);
            }
            if (h.Damage < 9000) EliteGuard(ref h);
            float push = Impacts.Jolt(h.Stagger, h.Push, Weight);
            Vector3 local = Quaternion.Inverse(transform.rotation)*h.Dir;
            tiltV += new Vector3(local.z, 0, -local.x)*push*260;
            Struck(h, local);
            return h;
        }
        /// <summary>For families with their own hit animation. Local is the direction of the blow in the enemy's space.</summary>
        protected virtual void Struck(Hit h, Vector3 local) { }

        void Flinch(float dt)
        {
            if (Humanoid) return;
            Kit.Spring(ref tilt, ref tiltV, Vector3.zero, 2.6f, .42f, dt);
            tilt = Vector3.ClampMagnitude(tilt, 26);
            if (!(M.Node("body") || M.Node("pelvis") || M.Node("torso"))) return;
            var q = Quaternion.Euler(tilt);
            float lie = 0;
            if (prone > 0 && frozen <= 0)
            {
                prone -= dt;
                // Down fast, up slowly.
                lie = Kit.Ease(Mathf.Min((proneFor-prone)*6, prone*2.4f));
                q = Quaternion.AngleAxis(82*lie, proneAxis)*q;
            }
            M.transform.localRotation = q;
            M.transform.localPosition = Vector3.up*Size*.55f*lie;
        }

        /// <summary>Bodies without clips for it are thrown over by a hard blow as well: away from it, on the ground for a moment, then up again.</summary>
        void Thrown(in Hit h)
        {
            if (Humanoid || Flier || Resist > 0 || Weight >= 3 || prone > 0 || h.Damage >= 9000 || lifted > 0 || juggle > 0) return;
            if (Impacts.React(h.Stagger, h.Push, Weight, Airborne) < Reaction.Fall) return;
            Vector3 d = Kit.Flat(h.Dir);
            if (d.sqrMagnitude < .02f) d = -transform.forward;
            proneAxis = Quaternion.Inverse(transform.rotation)*Vector3.Cross(Vector3.up, d.normalized);
            prone = proneFor = Mathf.Clamp(.9f+.4f/Weight, 1, 1.6f);
            Halt(proneFor);
        }
    }
}
