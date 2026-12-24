using System;
using System.Collections;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Aurel Vane in the CINDERMAIL: a duel with the franking hammer on a roof of about 30 m. Three phases. Every attack is announced and
    /// ends in an opening; four attacks overheat the suit, then its chest core lies open. Blows can be parried, the beam can be met head on.
    /// This file holds life, damage and choice of attacks, PostmasterAttacks.cs the attacks themselves.
    /// </summary>
    public sealed partial class Postmaster : Foe
    {
        enum Act { Enter, Stalk, Stamp, Sweep, Lunge, Cards, Beam, Call, Rise, Hover, Dive, Open }

        public static Postmaster Now { get; private set; }
        public const string Speaker = "Aurel Vane";
        /// <summary>Radius of the arena around Home.</summary>
        public float Arena = 14;
        /// <summary>Raised once, after the last words.</summary>
        public Action Fallen;
        /// <summary>Raised when phase 2 or 3 begins.</summary>
        public Action<int> PhaseBegan;
        /// <summary>Whether he may call a hornet in the last phase.</summary>
        public bool Support = true;
        /// <summary>Off in the story, which has its own lines for every phase.</summary>
        public bool OwnWords = true;
        public int Phase { get; private set; } = 1;
        public string Title => Loc.T("THE POSTMASTER");
        public string Sub => Loc.T(act == Act.Open ? "The core is open: strike now" : Flier ? "He holds the sky: meet his beam or bring him down" : Phase == 1 ? "Parry the hammer, jump the shockwave" : Phase == 2 ? "Four blows and the suit runs hot" : "Final notice: leave the marked ground");
        /// <summary>Core open, takes more damage.</summary>
        public bool Exposed => act == Act.Open;
        /// <summary>Name of the current attack and its age, for companions and tests.</summary>
        public string Doing => act.ToString();
        public float DoingFor => t;
        public EnemyBeam LastBeam => beam;
        public override bool Humanoid => true;
        public override Vector3 Center => transform.position+Vector3.up*(act == Act.Open ? .85f : 1.25f);
        protected override float Resist => .75f;
        protected override bool Stays => true;

        const float Guard = 300;     // stagger and parries that break his stance
        const float Limit = .045f;   // share of the health one burst of 1.2 s may take
        Act act;
        float t, wait, poise, burst, burstT, openFor, sayT;
        int heat, last = -1, repeat;
        bool falling;
        Rig rig;
        NxModel hammer;
        Grip hands;
        Grip.Item held;
        Transform core, head, trailAt;
        TrailRenderer trail;
        GameObject coreHit;

        public static Postmaster Spawn(Vector3 at, float yaw)
        {
            var b = Foe.Spawn<Postmaster>(at+Vector3.up*24, yaw);
            b.Home = at;
            b.Awake = true;
            Now = b;
            Hud.Boss(true);
            Sfx.Song("boss_base", "boss_top");
            Sfx.Intensity(.6f);
            return b;
        }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Clear() => Now = null;

        protected override void Setup()
        {
            Name = "The Postmaster";
            Pixel = false;
            Max = 12500;
            Size = .5f;
            Height = 2.15f;
            Pace = 5.2f;
            Weight = 3.2f;
            Tier = 3;
            Sense = 200;
            Leash = 999;
            bool own = Kit.Has("heroes/cindermail");
            M = own ? Kit.Spawn("heroes/cindermail", transform) : Kit.Spawn("heroes/basalt", transform, Looks.Suit(3, 0));
            M.transform.localScale = Vector3.one*1.12f;
            Plates.Hang(M);
            rig = Rig.On(M, Gaits.Get("heavy"));
            rig.Event += OnAnim;
            rig.Play("fall", 0);
            head = rig.HeadBone;
            Weak(head, .17f, Vector3.up*.09f);
            core = Kit.Child(rig.Chest, "core", new Vector3(0, .1f, .16f));
            Weak(core, .3f);
            coreHit = core.Find("weak").gameObject;
            coreHit.SetActive(false);
            Hammer();
            act = Act.Enter;
        }
        void Hammer()
        {
            var hilt = Kit.Child(rig.HandR, "hilt");
            hammer = Kit.Spawn("weapons/gavel", hilt, Looks.Suit(3, 0));
            hammer.transform.localScale = Vector3.one*1.3f;
            hammer.Layer(L.Foe);
            hands = rig.Arm(M, Fits.Of("cindermail"));
            held = hands.Add(hammer, Grips.Get("gavel"));
            held.Want = true;
            held.Out = 1;
            hands.Main = held;
            foreach (var c in hammer.GetComponentsInChildren<Collider>()) Destroy(c);
            trailAt = hammer.Node("trail_b") ?? hammer.Node("muzzle") ?? hammer.transform;
            trail = Fx.Trail(trailAt, .22f, .5f, Fx.Amber, Fx.Coral);
            trail.emitting = false;
        }
        void OnDisable()
        {
            if (Now != this) return;
            Now = null;
            Hud.Boss(false);
            Game.Music();
        }

        // ---- choice
        void Enter(Act a)
        {
            act = a;
            t = 0;
            stage = 0;
            trail.emitting = false;
        }
        protected override void Think(float dt)
        {
            t += dt;
            sayT -= dt;
            poise = Mathf.Max(0, poise-dt*9);
            switch (act)
            {
                case Act.Enter: Arriving(); break;
                case Act.Stalk: Stalk(dt); break;
                case Act.Open: Opened(dt); break;
                default: Attack(dt); break;
            }
            Stay();
        }
        /// <summary>The duel does not leave the roof.</summary>
        void Stay()
        {
            Vector3 d = Kit.Flat(transform.position-Home);
            float over = d.magnitude-(Arena-1);
            if (over <= 0) return;
            Vector3 n = d.normalized;
            float outward = Vector3.Dot(V, n);
            if (outward > 0) V -= n*outward;
            V -= n*Mathf.Min(6, over*2)*Time.deltaTime*8;
        }
        void Arriving()
        {
            if (!grounded) return;
            Arrived();
            rig.Do("land_hero");
            Hud.Banner(Title, Loc.T("Aurel Vane in the CINDERMAIL"));
            Say(Loc.T("Every parcel in this city is mine. You are overdue."), 4);
            Rest(1.6f);
            if (stunNext > 0) Expose(stunNext);
            stunNext = 0;
        }
        /// <summary>His landing opens the duel. It pushes, but hurts little: nobody could know where he comes down.</summary>
        void Arrived()
        {
            Vector3 p = transform.position;
            Fx.Explode(p+Vector3.up*.3f, 4, Boom.Impact, false);
            Fx.Emit(Puff.Dust, p, Vector3.up, .7f, 16, 7, .9f, 1.2f, new Color(.8f, .75f, .67f, .6f), 1);
            Sfx.Play("hammer_slam", p, 1, .9f, 40);
            Cam.Quake(p, .5f, 34);
            var h = Game.Hero;
            if (h && h.Alive && (h.Center-Center).magnitude < 5) h.Take(new Hit { Damage = 12*Settings.EnemyDamage, Dir = Kit.Flat(To).normalized, Point = h.Center, Kind = Element.Blast, Push = 13, Attack = Attacks.Get("postmaster.stamp") });
            ShockRing.Open(p, 7, 17*Force, this);
        }
        void Rest(float seconds)
        {
            Flier = false;
            Enter(Act.Stalk);
            wait = seconds*(Phase == 1 ? .9f : Phase == 2 ? .8f : .65f);
        }
        void Stalk(float dt)
        {
            Vector3 d = Kit.Flat(To);
            Vector3 round = Quaternion.Euler(0, 90, 0)*d.normalized*Mathf.Sin(age*.6f);
            Walk(d.normalized*Mathf.Clamp(d.magnitude-4.5f, -2, 4)+round*2, Phase == 3 ? .95f : .7f, dt, false);
            Face(To, 6, dt);
            if (t < wait || !grounded) return;
            if (heat >= (Phase == 1 ? 4 : 5))
            {
                Overheat();
                return;
            }
            Choose(d.magnitude);
        }
        void Choose(float far)
        {
            bool high = To.y > 4;
            var pick = new[] { Act.Stamp, Act.Sweep, Act.Lunge, Act.Cards, Act.Beam, Act.Call, Act.Rise };
            float best = -1;
            Act a = Act.Cards;
            foreach (var x in pick)
            {
                float w = Wish(x, far, high)*Kit.R(.5f, 1);
                if ((int)x == last) w *= repeat > 0 ? 0 : .35f;
                if (w <= best) continue;
                best = w;
                a = x;
            }
            repeat = (int)a == last ? repeat+1 : 0;
            last = (int)a;
            heat++;
            Enter(a);
            Begin();
        }
        float Wish(Act a, float far, bool high)
        {
            switch (a)
            {
                case Act.Stamp: return high ? .1f : far < 12 ? 1 : .6f;
                case Act.Sweep: return high || far > 6.5f ? 0 : 1.5f;
                case Act.Lunge: return far > 5 ? high ? 1.3f : 1.1f : .2f;
                case Act.Cards: return high || far > 8 ? 1.1f : .4f;
                case Act.Beam: return Phase == 3 || high ? .9f : .35f;
                case Act.Call: return Phase == 3 && Posting.Count == 0 ? 1.3f : Phase == 2 ? .5f : 0;
                default: return Phase == 2 ? 1.5f : Phase == 3 ? .5f : 0;
            }
        }

        // ---- openings
        void Overheat()
        {
            Sfx.Play("servo", Center, 1, .5f);
            Hud.Note(Loc.T("The Cindermail overheats"));
            Expose(Phase == 3 ? 2.8f : 3.2f);
        }
        /// <summary>For the story: he hesitates, the core lies open.</summary>
        public void Stun(float seconds)
        {
            if (!Alive || falling || act == Act.Enter) stunNext = Mathf.Max(stunNext, seconds);
            else Expose(seconds);
        }
        float stunNext;
        void Expose(float seconds)
        {
            Flier = false;
            heat = 0;
            poise = 0;
            openFor = seconds;
            rig.Cancel();
            rig.Hold(null);
            Telegraph.Cancel(this);
            Enter(Act.Open);
            coreHit.SetActive(true);
            Fx.Flare(core.position, 2.2f, .4f, Fx.White, Fx.Amber, core);
        }
        void Opened(float dt)
        {
            Brake(dt);
            if (Kit.Chance(dt*22)) Fx.Emit(Puff.Smoke, core.position, Vector3.up, .4f, 1, 2.5f, .4f, .9f, new Color(1, .7f, .5f, .5f));
            if (Kit.Chance(dt*14)) Fx.Emit(Puff.Spark, core.position, transform.forward, .7f, 3, 5, .05f, .5f, Fx.Amber);
            Vector3 p = transform.position;
            var vent = Attacks.Get("postmaster.vent");
            if (stage == 0 && t > openFor-vent.Warn)
            {
                // The way back up pushes everybody off. It used to come without a word.
                stage = 1;
                Telegraph.Mark(this, "postmaster.vent", p, tied: true, span: openFor-t);
            }
            if (t < openFor) return;
            coreHit.SetActive(false);
            Telegraph.Strike(this, "postmaster.vent");
            Fx.Ring(p, Vector3.up, .4f, 4, .35f, Fx.White, Fx.Coral);
            Sfx.Play("shockwave", p, .6f, 1.2f);
            if (Far < vent.Radius) Game.Hero.Take(new Hit { Damage = vent.Damage*Settings.EnemyDamage, Dir = Kit.Flat(To).normalized, Point = Game.Hero.Center, Kind = Element.Blast, Push = vent.Push, Attack = vent });
            if (rising)
            {
                rising = false;
                NextPhase();
            }
            else Rest(.5f);
        }
        bool rising;
        void NextPhase()
        {
            if (Phase == 2)
            {
                Say(Loc.T("Then I deliver from above."), 3);
                last = (int)Act.Rise;
                Enter(Act.Rise);
            }
            else
            {
                Say(Loc.T("Final notice! Return to sender!"), 3);
                last = (int)Act.Call;
                Enter(Act.Call);
            }
            Begin();
        }
        void Say(string text, float seconds)
        {
            if (sayT > 0 || !OwnWords) return;
            sayT = seconds+4;
            Hud.Say(Speaker, text, seconds);
        }

        // ---- damage
        public override bool Take(Hit h)
        {
            if (dead || falling || act == Act.Enter) return false;
            if (act == Act.Open) h.Damage *= 1.5f;
            if (Time.time > burstT)
            {
                burst = Max*Limit;
                burstT = Time.time+1.2f;
            }
            // The next phase always starts at its mark, no matter how strong the blow was.
            float floor = Phase == 1 ? Max*.66f : Phase == 2 ? Max*.33f : -1;
            float full = h.Damage;
            h.Damage = Mathf.Min(h.Damage, burst, Health-floor);
            burst -= h.Damage;
            // What the suit swallows is shown as armour, never as "no effect": the blow was right, only too much at once.
            if (h.Damage < full*.98f) h.Kept = Mathf.Max(.1f, h.Damage/full);
            poise += h.Stagger*.3f+(h.Kind == Element.Shock ? 5 : 0)+(h.Heavy ? 14 : 0);
            h.Stagger = h.Push = 0;
            bool took = base.Take(h);
            if (dead) return took;
            if (frozen <= 0) stun = 0;
            if (Phase < 3 && Health <= floor+.5f) Break();
            else if (poise > Guard && act != Act.Open)
            {
                Hud.Note(Loc.T("Guard broken"));
                Fx.Explode(Center, 1.4f, Boom.Gold, false);
                Expose(2.6f);
            }
            return took;
        }
        void Break()
        {
            Phase++;
            rising = true;
            Clean();
            Sfx.Play("guard_break", Center, 1, .8f, 14);
            Sfx.Intensity(Phase == 2 ? .75f : 1);
            Fx.Explode(Center, 2.6f, Boom.Fire);
            Game.HitStop(.12f);
            Expose(3.4f);
            PhaseBegan?.Invoke(Phase);
        }
        // Only a broken guard, a parry or an opening stops him.
        protected override bool Steady => true;
        public override void Parried()
        {
            poise += 90;
            Telegraph.Cancel(this);
            rig.Do("reel_back", 1);
            Fx.Emit(Puff.Spark, trailAt.position, Vector3.up, .8f, 18, 9, .06f, .5f, Fx.Amber);
            if (poise > Guard) Expose(2.6f);
            else
            {
                Rest(1.1f);
                Flier = false;
            }
        }

        // ---- the end
        protected override bool Collapse(Hit h)
        {
            falling = true;
            Awake = false;
            Clean();
            StartCoroutine(Ending());
            return true;
        }
        IEnumerator Ending()
        {
            Hud.Boss(false);
            coreHit.SetActive(false);
            Fx.Explode(core.position, 2.4f, Boom.Gold);
            Game.HitStop(.2f);
            rig.Cancel();
            rig.Hold(null);
            rig.Do("boss_fall", 1, false, .01f);
            rig.Play("boss_kneel", .1f);
            float v = 0;
            bool told = false;
            for (float s = 0; s < 6.5f; s += Time.deltaTime)
            {
                Vector3 p = transform.position;
                if (Kit.Ground(p, out var g, 1, 60) && p.y > g.point.y+.02f)
                {
                    v += 22*Time.deltaTime;
                    transform.position = new Vector3(p.x, Mathf.Max(g.point.y, p.y-v*Time.deltaTime), p.z);
                }
                rig.AimWeight = 0;
                rig.Tick(Time.deltaTime);
                if (Kit.Chance(Time.deltaTime*12)) Fx.Emit(Puff.Smoke, core.position, Vector3.up, .4f, 1, 1.6f, .4f, 1.4f, new Color(.4f, .36f, .34f, .5f));
                if (!told && s > 1.8f)
                {
                    told = true;
                    sayT = 0;
                    Say(Loc.T("The Fold keeps its own ledger. You only signed for it."), 4);
                }
                yield return null;
            }
            Now = null;
            Game.Music();
            Fallen?.Invoke();
            yield return new WaitForSeconds(4);
            Fx.Emit(Puff.Glow, Center, Vector3.up, .6f, 30, 2, .3f, 1.4f, Fx.Amber, .8f);
            Fx.Flare(Center, 2.4f, .4f, Fx.White, Fx.Amber);
            Destroy(gameObject);
        }
        protected override void Drops()
        {
            for (int i = 0; i < 8; i++) Pickup.Drop(i < 5 ? "credits" : "alloy", i < 5 ? 40 : 2, Center);
            Pickup.Drop(Loot.Gear(Game.Rng, 5), 1, Center+Vector3.up);
        }

        // ---- pose
        protected override void Motion(float dt)
        {
            Vector3 l = transform.InverseTransformDirection(Kit.Flat(V));
            float speed = l.magnitude;
            if (act == Act.Open) rig.Play("boss_kneel", .2f);
            else if (Flier) rig.Play(speed > 9 ? "fly" : "hover", .25f);
            else if (!grounded) rig.Play("fall", .15f);
            else if (speed > .4f) rig.Go(l);
            else rig.Play("boss_idle", .25f);
            rig.Hold(act == Act.Beam || act == Act.Hover && beam ? "cast" : null, 1, .12f);
            rig.LeanForward = Kit.Damp(rig.LeanForward, Flier ? Mathf.Clamp(l.z*2, -16, 24) : 0, 6, dt);
            rig.Tick(dt);
            if (Flier) Jets(dt);
            if (hammer) hammer.State(new Vector4(1, 0, 0, trail.emitting ? .5f : 0), Fx.Coral);
        }
        void Jets(float dt)
        {
            foreach (var f in new[] { rig.FootL, rig.FootR })
                if (Kit.Chance(dt*50)) Fx.Emit(Puff.Fire, f.position, Vector3.down, .1f, 1, 7, .28f, .3f, Color.white);
        }
    }
}
