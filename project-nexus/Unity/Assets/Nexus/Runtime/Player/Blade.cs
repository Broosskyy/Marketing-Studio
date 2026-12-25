using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Melee. Tap for a four-part chain that ends in the weapon's own finisher, hold after a hit to launch the enemy and follow it up,
    /// tap in the air for an air chain, tap while blocking for a guard break, tap after a parry for a counter, and strike from behind unseen for a takedown.
    /// </summary>
    public sealed partial class Blade : MonoBehaviour
    {
        /// <summary>What a single swing does on contact.</summary>
        enum Move { Chain, Finisher, Launch, Air, Spike, Counter, Kick }

        public const float ParryWindow = .2f;
        static readonly List<ITarget> near = new List<ITarget>();

        Hero hero;
        ItemDef def;
        NxModel weapon, second;
        Grip grip;
        Grip.Item held, heldL;
        Transform hold, holdL;
        TrailRenderer trail, trail2;
        AudioSource hum;
        string clip;
        Move move;
        int step, airStep, hitsInSwing;
        float window, swing, show, blockT, broken, counter;
        bool queued, trailOn, thrown, hidden;
        Foe victim;

        public bool Swinging => swing > 0;
        public bool Blocking { get; private set; }
        /// <summary>What the arms hold between two blows. A heavy weapon stays in both hands, a light one may hang.</summary>
        public string Stance => held == null || !Grips.Heavy(held.D.Class) ? Blocking ? "block" : null : Blocking ? "heavy_block" : show > 0 && swing <= 0 && !hero.Busy && !hero.Flying ? "heavy_ready" : null;
        public bool Parry => Blocking && blockT < ParryWindow;
        public bool CanCounter => counter > 0;
        public bool Out => show > 0;
        public string Clip => clip;
        public float? Dir;
        public int Takedowns { get; private set; }
        public int Launches { get; private set; }
        public int Counters { get; private set; }

        public void Init(Hero h)
        {
            hero = h;
            hold = Kit.Child(h.Rig.HandR, "hilt");
            holdL = Kit.Child(h.Rig.HandL, "hilt");
            grip = h.Rig.Arm(h.Rig.GetComponent<NxModel>(), Fits.Of("juno"));
        }

        public void Load()
        {
            grip.Remove(held);
            grip.Remove(heldL);
            held = heldL = null;
            if (weapon) Destroy(weapon.gameObject);
            if (second) Destroy(second.gameObject);
            if (hum) Destroy(hum.gameObject);
            trail2 = null;
            hum = null;
            show = 0;
            def = Catalog.Get(Game.Profile.Worn(Slot.Melee));
            if (def == null) return;
            weapon = Make(hold);
            held = grip.Add(weapon, Grips.Get(def.Id));
            trail = Edge(weapon);
            if (def.Id == "twinfangs")
            {
                second = Make(holdL);
                heldL = grip.Add(second, Grips.Get(def.Id), true);
                trail2 = Edge(second);
            }
            if (def.Id == "tideblade" || def.Id == "twinfangs") hum = Sfx.Loop("blade_loop", hold, 3);
        }
        bool Hammer => def.Id == "gavel" || def.Id == TollGavel.Id;
        NxModel Make(Transform at)
        {
            int paint = (int)(Catalog.Get(Game.Profile.Worn(Slot.Paint))?.A ?? 0), shiny = (int)(Catalog.Get(Game.Profile.Worn(Slot.Shiny))?.A ?? 0);
            var m = Kit.Spawn(def.Model, at, Looks.Suit(paint, shiny));
            m.Layer(L.Hero);
            if (def.Id == TollGavel.Id) TollGavel.Dress(m);
            foreach (var c in m.GetComponentsInChildren<Collider>()) Destroy(c);
            m.gameObject.SetActive(!hidden);
            return m;
        }
        TrailRenderer Edge(NxModel m)
        {
            var t = m.Node("trail_b") ?? m.Node("muzzle") ?? m.transform;
            var r = Fx.Trail(Kit.Child(t, "edge"), .22f, .55f, Fx.White, Hammer ? Fx.Amber : Fx.Teal);
            r.emitting = false;
            r.minVertexDistance = .04f;
            return r;
        }

        public void Tick(float dt)
        {
            if (def == null) return;
            window -= dt;
            broken -= dt;
            counter -= dt;
            if (hero.Grounded) airStep = 0;
            Chase();
            if (swing > 0 && (swing -= dt) <= 0) EndSwing();
            if (show > 0 && (show -= dt) <= 0) Show(false);
            Guard(dt);
            if (Controls.Down("melee") && !hero.Busy)
            {
                if (swing > .12f) queued = true;
                else if (swing <= 0) Swing();
            }
            if (hum) hum.volume = Mathf.MoveTowards(hum.volume, show > 0 ? .3f*Sfx.Effects : 0, dt*2);
            if (trail) trail.emitting = trailOn;
            if (trail2) trail2.emitting = trailOn;
        }
        void EndSwing()
        {
            trailOn = false;
            Dir = null;
            bool held = Controls.Held("melee") && hitsInSwing > 0 && move == Move.Chain && hero.Grounded;
            if (held) Begin(Move.Launch, "launch_up", 1.1f);
            else if (queued) Swing();
            queued = false;
        }
        void Guard(float dt)
        {
            bool want = Controls.Held("block") && !hero.Busy && broken <= 0 && swing <= 0 && !hero.Flying;
            if (want && !Blocking)
            {
                blockT = 0;
                Show(true);
            }
            Blocking = want;
            if (!want) return;
            blockT += dt;
            show = 1.2f;
        }

        void Show(bool on)
        {
            if (!weapon) return;
            bool was = held.Want;
            held.Want = on && !thrown;
            if (heldL != null) heldL.Want = on;
            Refresh();
            if (!on)
            {
                show = 0;
                return;
            }
            hero.Guns.Holster();
            grip.Main = held;
            show = Mathf.Max(show, 2.4f);
            if (!was && hum) Sfx.Play("blade_on", hero.Center, .6f);
        }

        /// <summary>Away from the hand and onto the body, because a gun is drawn.</summary>
        public void Sheathe()
        {
            if (show > 0 && !Swinging && !Blocking) Show(false);
        }
        /// <summary>The camera is inside the hero.</summary>
        public void Fade(bool on)
        {
            if (hidden == on) return;
            hidden = on;
            Refresh();
        }
        void Refresh()
        {
            if (weapon) weapon.gameObject.SetActive(!thrown && (held.Want || !hidden && carried));
            if (second) second.gameObject.SetActive(heldL.Want || !hidden && carried);
        }
        bool carried = true;
        /// <summary>Vehicles and small rooms: nothing hangs on the body.</summary>
        public void Carried(bool on)
        {
            carried = on;
            Refresh();
        }

        // ---- choosing and starting a swing
        void Swing()
        {
            var t = Seek();
            if (Takedown(t as Foe)) return;
            if (def.Id == "bulwark" && hero.Aiming && !thrown)
            {
                Show(true);
                Throw(t);
                return;
            }
            if (Blocking) Begin(Move.Kick, "guard_kick", 1.15f, t);
            else if (counter > 0) Counter(t);
            else if (!hero.Grounded) Air(t);
            else Chain(t);
        }
        ITarget Seek() => Combat.Seek(hero.Center, Quaternion.Euler(0, Cam.Yaw, 0)*Vector3.forward, 9, 65, 1, false)
            ?? Combat.Seek(hero.Center, hero.transform.forward, 5, 100, 2, false);

        void Chain(ITarget t)
        {
            if (window <= 0) step = 0;
            int s = step;
            step = (step+1)%4;
            if (s == 3) Begin(Move.Finisher, Finisher(), 1, t);
            else Begin(Move.Chain, s == 0 ? "melee_1" : s == 1 ? "melee_2" : Hammer ? "melee_3" : "melee_spin", 1, t);
        }
        string Finisher() => def.Id == "tideblade" ? "fin_tide" : def.Id == "twinfangs" ? "fin_twin" : Hammer ? "fin_gavel" : def.Id == "bulwark" ? "fin_bulwark" : "melee_3";
        void Air(ITarget t)
        {
            airStep = airStep%3+1;
            Begin(airStep == 3 ? Move.Spike : Move.Air, "air_"+airStep, 1, t);
        }
        void Counter(ITarget t)
        {
            counter = 0;
            Counters++;
            hero.Invulnerable = Mathf.Max(hero.Invulnerable, .45f);
            Game.Slow(.45f, .25f);
            Begin(Move.Counter, "counter", 1.15f, t);
        }

        static string Heavy(string name)
        {
            string h = "heavy_"+(name.StartsWith("melee_") ? name.Substring(6) : name);
            return AnimBank.Get(h) != null ? h : name;
        }
        void Begin(Move m, string name, float rate, ITarget t = null)
        {
            Show(true);
            t = t ?? Seek();
            move = m;
            clip = name;
            hitsInSwing = 0;
            float sp = (m == Move.Kick ? 1 : def.C)*rate*(hero.Form == Form.Overdrive ? 1.25f : 1)*hero.Haste;
            string act = Grips.Heavy(Grips.Get(def.Id).Class) ? Heavy(name) : name;                  // both hands have their own set of strikes
            hero.Rig.Do(act, sp, false, .14f);
            swing = AnimBank.Get(act).Length/sp*.80f;
            window = swing+.55f;
            trailOn = m != Move.Kick;
            Dir = Cam.Yaw;
            prey = t;
            open = 0;
            struck.Clear();
            Closest = 0;
            Blows++;
            hitAt = clock+Moment(name)/sp;
            if (t != null) Lunge(t);
        }
        /// <summary>First moment of contact in a clip, seconds.</summary>
        static float Moment(string name)
        {
            foreach (var e in AnimBank.Get(name).events) if (e.name == "hit") return e.t;
            return .2f;
        }
        /// <summary>Close the gap to the target. In the air the hero flies at it.</summary>
        void Lunge(ITarget t)
        {
            Vector3 d = t.Center-hero.Center;
            Dir = Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg;
            float gap = Kit.Flat(d).magnitude-t.Radius-Near;
            if (hero.Flying || !hero.Grounded) hero.Velocity = d.normalized*Mathf.Clamp(gap*5, 0, hero.Armored ? 34 : 9)+Vector3.up*(hero.Flying ? 0 : 2.4f);
            else if (gap > 0) hero.Velocity = Kit.Flat(d).normalized*Mathf.Min(gap*4.6f, hero.Armored ? 30 : 12);
        }

        // ---- contact
        public void OnAnim(string e)
        {
            if (def == null) return;
            if (e == "swing") Sfx.Play(Hammer ? "swing_heavy" : "swing", hero.Center, .7f);
            if (e == "grab") Sfx.Play("cloth", hero.Center);
            if (e == "down") FinishTakedown();
            if (e == "hit" && clip != null && swing > 0) Strike();
        }

        void Strike()
        {
            // The edge is where the picture of this frame shows it only after the hands are placed, so the test runs in Late.
            lastBlow = move == Move.Finisher || move == Move.Counter || move == Move.Spike;
            blow = def.A*hero.Power*Factor();
            open = After;
            fresh = true;
            struck.Clear();
            if (!hero.Grounded && !hero.Flying && move != Move.Launch) hero.Velocity.y = move == Move.Spike ? -4 : 3.2f;
        }
        float Factor()
        {
            switch (move)
            {
                case Move.Finisher: return clip == "fin_twin" ? .8f : 1.8f;
                case Move.Counter: return 2.6f;
                case Move.Spike: return 1.6f;
                case Move.Launch: return 1.1f;
                case Move.Kick: return .35f;
                default: return 1;
            }
        }
        bool Cut(ITarget t, Vector3 c, float dmg, bool last)
        {
            Vector3 d = (t.Center-c).normalized, p = t.Center-d*t.Radius*.8f;
            // The blow travels across the body, so enemies reel to the side the blade came from.
            Vector3 across = hero.transform.right*(clip == "melee_1" || clip == "air_1" ? -.7f : clip == "melee_2" || clip == "air_2" ? .7f : 0);
            var h = new Hit
            {
                Damage = dmg, Kind = Hammer || move == Move.Kick ? Element.Impact : Element.Blade, Dir = (d+across).normalized, Normal = -d, Point = p,
                FromHero = true, Crit = last, Stagger = move == Move.Kick ? 110 : last ? 90 : 38, Push = Push(last), Heavy = last || Hammer, GuardBreak = move == Move.Kick || move == Move.Counter,
            };
            var foe = t as Foe;
            if (foe && move == Move.Launch && foe.Toss(9.5f)) h.Push = 0;
            if (foe && move == Move.Air) foe.Hang();
            if (!t.Take(h)) return false;
            if (foe && foe.Alive && move == Move.Spike && foe.Airborne) foe.Slam(dmg*.6f);
            Fx.Impact(p, -d, t.Surface, 0, true);
            Vector3 r = hero.transform.right*.7f, u = Vector3.up*(move == Move.Launch ? -.9f : .3f);
            Fx.Beam(p-r+u, p+r-u, last ? .24f : .16f, .14f, Fx.White*1.5f, move == Move.Counter ? Fx.Amber : Fx.Teal);
            hero.Guns.Hit(t, last);
            return true;
        }
        float Push(bool last) => move == Move.Kick ? 12 : move == Move.Air || move == Move.Launch || move == Move.Spike ? 0 : last ? 13 : 5;

        void Contact(Vector3 c, bool last, float dmg)
        {
            if (move == Move.Launch) Launches++;
            Sfx.Play(move == Move.Kick ? "hit_metal" : "blade_hit", c, .7f);      // pause, camera and vibration follow from the blow itself, see Impact.Land
            if (Game.Profile.Has("lifeline")) hero.Heal(6*near.Count);
            if (def.Id == TollGavel.Id && last) TollGavel.Ring(hero, c, near[0], dmg);
            if (def.Id == "twinfangs" && last) hero.Powers.Chain(near[0], dmg*.6f, 3);
        }
        /// <summary>Go up with the launched enemy.</summary>
        void Follow()
        {
            hero.Leap(10.5f);
            airStep = 0;
        }

        // ---- finishers
        void FinisherEffect(Vector3 c, Vector3 f, float dmg)
        {
            bool ground = Kit.Ground(c+f*1.4f, out var g, 1, 3);
            if (clip == "fin_tide") Tide(c, f, dmg);
            else if (clip == "fin_gavel" && ground)
            {
                Fx.Explode(g.point, 3.2f, Boom.Impact);
                Fx.Ring(g.point, g.normal, .4f, 6.5f, .5f, Fx.White, Fx.Amber, .16f);
                Combat.Blast(g.point, 5.5f, dmg*.5f, true, Element.Impact, 14, 80, hero.Guns.Hit);
                foreach (var foe in Foe.All.ToArray())
                    if (foe.Alive && (foe.Center-g.point).sqrMagnitude < 28) foe.Toss(6.5f);
            }
            else if (clip == "fin_bulwark")
            {
                hero.Velocity = f*(hero.Armored ? 20 : 11);
                Fx.Ring(c+f, f, .3f, 2.6f, .35f, Fx.White, Fx.Teal, .2f);
                Combat.Blast(c+f*2.5f, 2.6f, dmg*.35f, true, Element.Impact, 20, 130, hero.Guns.Hit);
                Sfx.Play("shockwave", c, .7f, 1.2f);
            }
            else if (ground) Fx.Scorch(g.point, g.normal, 1.6f, Fx.Teal, 7);
        }
        /// <summary>A cutting wave that runs nine metres ahead.</summary>
        void Tide(Vector3 c, Vector3 f, float dmg)
        {
            Vector3 side = Vector3.Cross(Vector3.up, f);
            for (int i = 0; i < 4; i++)
            {
                Vector3 p = c+f*(2+i*2.2f);
                float w = 1.2f+i*.45f;
                Fx.Beam(p-side*w, p+side*w, .5f, .16f+i*.05f, Fx.White, Fx.Teal);
            }
            Sfx.Play("shockwave", c, .6f, 1.5f);
            foreach (var t in Combat.Targets.ToArray())
            {
                if (!t.Alive || t.Side == 0 || struck.Contains(t)) continue;
                Vector3 d = t.Center-c;
                float along = Vector3.Dot(d, f);
                if (along < 0 || along > 10 || Mathf.Abs(d.y) > 2.5f || Mathf.Abs(Vector3.Dot(d, side)) > 1.4f+along*.2f+t.Radius) continue;
                if (t.Take(new Hit { Damage = dmg*.6f, Kind = Element.Blade, Dir = f, Normal = -f, Point = t.Center, FromHero = true, Stagger = 55, Push = 9 })) hero.Guns.Hit(t, false);
            }
        }

        // ---- defence
        /// <summary>A parry opens a second in which the next tap is a counter. The attacker reels, shots go back.</summary>
        public void Parried(Hit h)
        {
            window = 1;
            step = 3;
            counter = 1;
            if (h.From is Foe f) f.Parried();
            if (h.Kind != Element.Energy) return;
            var t = Combat.Seek(hero.Center, -h.Dir, 60, 25);
            Vector3 d = t != null ? t.Center-hero.Center : -h.Dir;
            var b = Bolt.Shoot(hero.Center+d.normalized, d.normalized*60, h.Damage*4+20*hero.Power, true, Fx.White, Fx.Teal, .3f);
            b.OnHit = hero.Guns.Hit;
        }
        public void Break()
        {
            broken = 1.6f;
            Blocking = false;
            Sfx.Play("shield_down", hero.Center);
            hero.Rig.Do("hit", .7f);
            Hud.Note(Loc.T("Guard broken"));
        }

        // ---- takedown
        /// <summary>Unseen, from behind, close: one silent move.</summary>
        bool Takedown(Foe f)
        {
            if (!f || !hero.Grounded || !f.Unaware) return false;
            Vector3 d = f.transform.position-hero.transform.position;
            if (Kit.Flat(d).magnitude > 2.6f+f.Radius || Mathf.Abs(d.y) > 1.2f || Vector3.Dot(Kit.Flat(d).normalized, f.transform.forward) < .2f) return false;
            Vector3 back = f.transform.position-f.transform.forward*.75f;
            hero.Shove(back-hero.transform.position);
            victim = f;
            f.Seize();
            Dir = f.transform.eulerAngles.y;
            clip = "takedown";
            swing = AnimBank.Get(clip).Length/1.1f*.9f;
            hero.Occupy(swing);
            hero.Rig.Do(clip, 1.1f);
            hero.Invulnerable = Mathf.Max(hero.Invulnerable, swing);
            return true;
        }
        void FinishTakedown()
        {
            if (!victim) return;
            Takedowns++;
            Sfx.Play("land_soft", victim.transform.position, .6f, .8f);
            victim.Subdue();
            victim = null;
        }

        // ---- thrown shield
        void Throw(ITarget first)
        {
            thrown = true;
            hero.Rig.Do("throw", 1.3f, true);
            swing = .4f;
            clip = null;
            Sfx.Play("shield_throw", hero.Center);
            Refresh();
            var targets = new List<ITarget>();
            Combat.Around(hero.Center+Cam.Forward*12, 18, 1, targets);
            if (first != null)
            {
                targets.Remove(first);
                targets.Insert(0, first);
            }
            Leg(hero.Center+hero.transform.forward*.8f+Vector3.up*.4f, targets, 0);
        }
        /// <summary>One flight of the shield: from target to target, then home.</summary>
        void Leg(Vector3 from, List<ITarget> targets, int hop)
        {
            bool back = hop > 0 && hop >= Mathf.Min(4, targets.Count);
            ITarget next = !back && targets.Count > hop ? targets[hop] : null;
            Vector3 to = next != null ? next.Center : back ? hero.Center : hero.Guns.AimPoint;
            var b = Bolt.Shoot(from, (to-from).normalized*(back ? 48 : 54), def.A*hero.Power*1.3f, true, Fx.White, Fx.Teal, .5f, def.Model);
            b.Life = back ? 1.6f : Mathf.Min(1.1f, Vector3.Distance(from, to)/50+.1f);
            b.Aim = next;
            b.Turn = 900;
            b.Radius = .05f;
            b.Stagger = 40;
            b.Kind = Element.Impact;
            b.HasPoint = back;
            b.AimPoint = hero.Center;
            b.OnHit = hero.Guns.Hit;
            b.Done = (o, hit) =>
            {
                if (back || !hero) Catch();
                else Leg(o.transform.position, targets, Mathf.Max(1, hop+1));
            };
        }
        void Catch()
        {
            thrown = false;
            Sfx.Play("shield_catch", hero.Center);
            held.Want = show > 0;
            held.Out = show > 0 ? 1 : 0;
            Refresh();
        }
    }
}
