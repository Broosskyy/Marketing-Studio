using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    public enum GuardMood { Idle, Patrol, Suspicious, Search, Fight, Surrender }

    /// <summary>
    /// A person of the Cinder Syndicate on the shared skeleton: eyes and ears, moods from idle to fight, cover, weapon in hand.
    /// The classes in Troops.cs only add how they fight.
    /// </summary>
    public abstract partial class Human : Foe
    {
        public Squad Squad;
        public GuardMood Mood { get; private set; }
        /// <summary>0 to 1. At 1 the hero is recognised.</summary>
        public float Suspicion { get; private set; }
        /// <summary>Did this one see the hero within the last moment?</summary>
        public bool Eyes { get; private set; }

        protected Rig rig;
        protected NxModel gun;
        protected Transform muzzle;
        protected float moodT, shotT, lostT;
        protected bool low, aiming;
        /// <summary>What this one carries: gun in the hands or on the back, shield on the arm.</summary>
        protected Grip hands;
        Grip.Item piece;
        Transform grip;
        Vector3 clue, goal;
        float lookT, alertIn = -1, reelT, turnYaw, homeYaw, downT, senseT, talkT;
        bool seized, armed = true;
        /// <summary>Held by a silent takedown.</summary>
        public bool Seized => seized;
        MeshRenderer mark;

        protected abstract string Body { get; }
        protected abstract string Spare { get; }
        protected abstract string Weapon { get; }
        protected virtual string AimClip => "aim";
        /// <summary>How the arms carry what this one holds while moving in a fight.</summary>
        protected virtual string Carries => "ready";
        protected virtual float Range => 42;
        public virtual string Call => Name;
        public bool TakesAim => aiming && rig.AimWeight > .95f && piece != null && piece.Out >= 1;
        /// <summary>Clip playing now, for tests.</summary>
        public string Clip => rig.Current;

        protected override bool Watchful => true;
        public override bool Humanoid => true;
        public override int Side => Mood == GuardMood.Surrender ? 0 : 1;
        public override Vector3 Center => transform.position+Vector3.up*(downT > 0 ? .5f : low ? .75f : 1.1f);
        public Vector3 Eye => transform.position+Vector3.up*(low ? 1.05f : 1.62f);

        /// <summary>Way of moving (see Gaits). The one with the shield is heavy on the feet, riflemen carry their shoulders first.</summary>
        protected virtual string Way => Body.EndsWith("_b") ? "knight" : Body.EndsWith("_c") ? "human" : "fighter";
        static int born;

        // ---- setup
        protected void Person(string name, float health, float pace)
        {
            Name = name;
            homeYaw = turnYaw = yaw;
            Pixel = false;
            Max = health;
            Size = .45f;
            Height = 1.85f;
            Pace = pace;
            Weight = 1;
            M = Kit.Spawn(Kit.Has(Body) ? Body : Spare, transform);
            Plates.Hang(M);
            rig = Rig.On(M, Gaits.Get(Way).Vary(++born));
            rig.Event += OnAnim;
            rig.Play("guard", 0);
            Weak(rig.HeadBone, .17f, Vector3.up*.09f);
            Hand();
            mark = Fx.Surface(transform, Fx.Quad, 0, Fx.Amber, Fx.Coral, Vector4.zero, .1f);
            mark.transform.localPosition = Vector3.up*2.25f;
            mark.enabled = false;
            Noise += Heard;
        }
        void Hand()
        {
            if (Weapon == null) return;
            grip = Kit.Child(rig.HandR, "grip");
            gun = Kit.Spawn(Weapon, grip);
            foreach (var c in gun.GetComponentsInChildren<Collider>()) Destroy(c);
            muzzle = gun.Node("muzzle");
            hands = rig.Arm(M, Fits.Of(Kit.Has(Body) ? Body : Spare));
            piece = hands.Add(gun, Grips.Of(Weapon) ?? Grips.Get("lark"));
            piece.Want = !Slung;
            piece.Out = Slung ? 0 : 1;
            hands.Main = piece;
        }
        /// <summary>Every third one is calm enough to carry the long gun on the back until something happens.</summary>
        bool Slung => (GetInstanceID() & 0x7fffffff)%6 < 2 && AimClip != "aim_pistol" && Mood < GuardMood.Suspicious && Suspicion < .3f;
        void OnDisable() => Noise -= Heard;

        // ---- senses
        void Look(float dt)
        {
            var h = Game.Hero;
            if (!h || !h.Alive)
            {
                Eyes = false;
                return;
            }
            if ((senseT -= dt) <= 0)
            {
                senseT = .1f;
                float rate = See(h);
                Eyes = rate > 0;
                Suspicion = Mathf.Clamp01(Suspicion+(Eyes ? rate*.13f : -.012f));
                if (Eyes && Squad != null && Mood == GuardMood.Fight) Squad.Report(h.Center);
            }
        }
        float See(Hero h)
        {
            Vector3 d = h.Center-Eye;
            float range = Range*(Mood == GuardMood.Fight ? 2 : 1)*Rules.Now.Stealth;
            float angle = Mood == GuardMood.Fight ? 0 : Vector3.Angle(transform.forward, d);
            float rate = Senses.Sight(d.magnitude, angle, range, h.Low, h.Speed > 1 || h.Flying);
            return rate > 0 && !Physics.Linecast(Eye, h.Center, L.Sight, QueryTriggerInteraction.Ignore) ? rate : 0;
        }
        void Heard(Vector3 at, float radius)
        {
            if (!Alive || Mood >= GuardMood.Fight || seized || Duty != null) return;
            float d = (at-Eye).magnitude;
            if (d > radius) return;
            bool wall = Physics.Linecast(Eye, at+Vector3.up, L.Sight, QueryTriggerInteraction.Ignore);
            if (!Senses.Hears(d, radius, wall)) return;
            if (radius > 20) Investigate(at, true);
            else Suspect(at);
        }
        void FindFallen()
        {
            foreach (var c in Fallen.All)
            {
                if (c.Found || (c.transform.position-Eye).sqrMagnitude > 200) continue;
                if (Vector3.Angle(transform.forward, c.transform.position-Eye) > 65 || Physics.Linecast(Eye, c.transform.position+Vector3.up*.4f, L.Sight)) continue;
                c.Found = true;
                Say("Man down. Spread out.");
                Investigate(c.transform.position, true);
            }
        }

        // ---- moods
        void Enter(GuardMood m)
        {
            Mood = m;
            moodT = 0;
            aiming = false;
            low = false;
        }
        void Suspect(Vector3 at)
        {
            clue = at;
            if (Mood >= GuardMood.Suspicious) return;
            Enter(GuardMood.Suspicious);
            Say(Kit.Pick("Did you hear that?", "Hold on. Something moved.", "Checking it."));
        }
        void Investigate(Vector3 at, bool all)
        {
            clue = at;
            if (Mood >= GuardMood.Fight) return;
            if (Mood != GuardMood.Search) Enter(GuardMood.Search);
            goal = at;
            if (all) Squad?.Check(this, at);
        }
        /// <summary>Called by the squad.</summary>
        public void Assist(Vector3 at) => Investigate(at, false);
        /// <summary>Called by the squad after somebody else saw the hero.</summary>
        public void Warn(float delay)
        {
            if (Mood < GuardMood.Fight && alertIn < 0) alertIn = delay;
        }
        void Engage()
        {
            if (Mood >= GuardMood.Fight || !Alive) return;
            bool first = Squad == null || !Squad.Alert;
            Enter(GuardMood.Fight);
            Suspicion = 1;
            alertIn = -1;
            lostT = 0;
            Awake = true;
            shotT = Kit.R(-.9f, -.4f);
            if (first)
            {
                rig.Do("point", 1.3f, true);
                Sfx.Play("troop_alert", Center, .8f);
                Say(Kit.Pick("Courier! Weapons free!", "It is the wing suit. Take cover!", "Contact! Contact!"));
            }
            Squad?.Raise(this);
            Begin();
        }
        /// <summary>The hero got away: look around the last known place.</summary>
        void Lose()
        {
            Awake = false;
            Suspicion = .4f;
            Enter(GuardMood.Search);
            clue = goal = Squad != null ? Squad.Seen : Game.Hero.transform.position;
            Say(Kit.Pick("Lost them. Search the area.", "Where did they go?"));
        }
        /// <summary>Drop the weapon and give up.</summary>
        public void Yield()
        {
            if (Mood == GuardMood.Surrender || !Alive) return;
            Enter(GuardMood.Surrender);
            Release();
            Finish();
            Say("Enough! I am done here!");
            if (!armed || !gun) return;
            armed = false;
            hands.Remove(piece);
            Debris.Throw(gun.transform, transform.forward*2+Vector3.up*3, 8);
            Game.Report("surrender");
        }
        protected virtual void Say(string line) => Squad?.Say(Call, line);

        // ---- calm behaviour
        protected override void Idle(float dt)
        {
            if (seized || downT > 0) return;
            if (FreePlay.Calm)
            {
                Brake(dt);
                return;
            }
            if (Mood == GuardMood.Surrender)
            {
                Kneel(dt);
                return;
            }
            if (Mood == GuardMood.Fight)
            {
                // The hero is down or gone.
                Lose();
                return;
            }
            if (Duty != null && Mood < GuardMood.Suspicious)
            {
                Duty(dt);   // a mission gives the orders and does the watching until the fight begins
                return;
            }
            Look(dt);
            moodT += dt;
            if (alertIn >= 0 && (alertIn -= dt) < 0 || Suspicion >= 1)
            {
                Engage();
                return;
            }
            if (Kit.Chance(dt*3)) FindFallen();
            if (Suspicion > .42f && Mood < GuardMood.Suspicious) Suspect(Game.Hero.transform.position);
            else if (Eyes && Mood == GuardMood.Suspicious) clue = Game.Hero.transform.position;
            switch (Mood)
            {
                case GuardMood.Suspicious: Suspicious(dt); break;
                case GuardMood.Search: Searching(dt); break;
                default: Rounds(dt); break;
            }
        }
        void Rounds(float dt)
        {
            if (Squad != null && Squad.Place(this, out var at, out var ahead))
            {
                Mood = GuardMood.Patrol;
                Vector3 d = Kit.Flat(at-transform.position);
                if (d.magnitude > .7f) Go(at, Mathf.Clamp(d.magnitude*.6f, .8f, 2)*1.25f/Pace, dt, true);
                else
                {
                    Brake(dt);
                    Face(ahead, 3, dt);
                }
                return;
            }
            Mood = GuardMood.Idle;
            Vector3 home = Kit.Flat(Home-transform.position);
            if (home.magnitude > 1.5f) Go(Home, 1.4f/Pace, dt, true);
            else
            {
                Brake(dt);
                if ((lookT -= dt) < 0)
                {
                    lookT = Kit.R(3, 7);
                    turnYaw = homeYaw+Kit.R(-60, 60);
                }
                Face(Quaternion.Euler(0, turnYaw, 0)*Vector3.forward, 1.6f, dt);
            }
        }
        void Suspicious(float dt)
        {
            Vector3 d = Kit.Flat(clue-transform.position);
            if (moodT < 1.4f || d.magnitude < 1.6f)
            {
                Brake(dt);
                Face(d, 5, dt);
            }
            else Go(clue, 1.9f/Pace, dt, true);
            if (d.magnitude < 2 && moodT > 3 || moodT > 12) Investigate(clue, false);
        }
        void Searching(float dt)
        {
            Vector3 d = Kit.Flat(goal-transform.position);
            if (d.magnitude > 1.4f && moodT < 40)
            {
                if (Go(goal, 2.8f/Pace, dt, true)) goal = transform.position;
            }
            else
            {
                Brake(dt);
                if ((lookT -= dt) > 0) Face(Quaternion.Euler(0, turnYaw, 0)*Vector3.forward, 3, dt);
                else
                {
                    lookT = Kit.R(1.2f, 2.4f);
                    turnYaw = yaw+Kit.R(-110, 110);
                    var o = Random.insideUnitCircle*8;
                    if (Kit.Chance(.55f) && Kit.Ground(clue+new Vector3(o.x, 1, o.y), out var g, 2, 5)) goal = g.point;
                }
            }
            if (moodT < 16) return;
            Suspicion = 0;
            Enter(Squad != null && Squad.Moving ? GuardMood.Patrol : GuardMood.Idle);
            Squad?.Calm();
            Say("Nothing. Back to the route.");
        }
        void Kneel(float dt)
        {
            Brake(dt);
            moodT += dt;
            if (moodT < 9) return;
            // Recalled by the Syndicate.
            Fx.Beam(transform.position, transform.position+Vector3.up*20, .9f, .5f, Fx.White, Fx.Amber);
            Fx.Flare(Center, 2, .3f, Fx.White, Fx.Amber);
            Sfx.Play("teleport", Center, .5f);
            Retire();
        }

        // ---- fighting
        /// <summary>Reset the own fight plan.</summary>
        protected abstract void Begin();
        protected abstract void Combat_(float dt);
        /// <summary>End beams, lines and shields.</summary>
        protected virtual void Finish() { }

        protected sealed override void Think(float dt)
        {
            if (seized || downT > 0) return;
            if (Mood == GuardMood.Surrender)
            {
                Kneel(dt);
                return;
            }
            if (FreePlay.Calm) return;
            if (Mood != GuardMood.Fight) Engage();
            Look(dt);
            moodT += dt;
            shotT += dt;
            lostT = Eyes ? 0 : lostT+dt;
            float quiet = Squad != null ? Time.time-Squad.SeenAt : lostT;
            if (quiet > 11 && lostT > 8)
            {
                Finish();
                Lose();
                return;
            }
            Combat_(dt);
        }

        protected override void Staggered()
        {
            aiming = false;
            Finish();
        }
        public override void Seize()
        {
            base.Seize();
            seized = true;
            V = Vector3.zero;
            yaw = transform.eulerAngles.y;
            rig.Cancel();
            rig.Hold(null);
            rig.Play("taken", .08f);
        }
        public override void Subdue()
        {
            Suspicion = 0;
            base.Subdue();
        }
        public override bool Take(Hit h)
        {
            if (Mood == GuardMood.Surrender) return false;
            bool hit = base.Take(h);
            if (hit && Alive) Squad?.Morale.Hurt(h.Damage/Max);
            return hit;
        }
        protected override void Struck(Hit h, Vector3 l)
        {
            if (!rig || seized) return;
            rig.Jolt(h.Dir, Mathf.Clamp(h.Stagger/70+h.Push*.04f, .08f, 1));
            if (Impacts.React(h.Stagger, h.Push, Weight, Airborne) >= Reaction.Fall)
            {
                Down(1.1f);
                return;
            }
            if (h.Stagger < 10 || Time.time < reelT || downT > 0) return;
            reelT = Time.time+.4f;
            string clip = Mathf.Abs(l.x) > Mathf.Abs(l.z) ? l.x < 0 ? "reel_right" : "reel_left" : l.z < 0 ? "reel_front" : "reel_back";
            rig.Do(clip, 1.1f, h.Stagger < 40);
        }
        /// <summary>Knocked off the feet, gets up after a while.</summary>
        void Down(float seconds)
        {
            float up = AnimBank.Get("getup").Length;
            downT = seconds+up;
            stun = Mathf.Max(stun, downT);
            rig.Cancel();
            rig.Play("knockdown", .06f);
        }

        // ---- going down
        protected override bool Collapse(Hit h)
        {
            Noise -= Heard;
            Finish();
            if (mark) Destroy(mark.gameObject);
            foreach (var c in M.GetComponentsInChildren<Collider>()) Destroy(c);
            if (gun && armed && !seized)
            {
                hands.Remove(piece);
                Debris.Throw(gun.transform, h.Dir*3+Vector3.up*3, 8);
            }
            rig.Event -= OnAnim;      // the figure stays and may finish a step, whoever listened to it is gone
            Fallen.Leave(M, rig, h, seized || downT > 0 && grounded, grounded ? 0 : V.y);
            Sfx.Play("troop_down", Center, .8f);
            return true;
        }

        // ---- getting about
        Vector3 wayP;
        float wayT;
        int blocked;
        /// <summary>Walk to a place, hop over low things in the way. True on arrival or when there is no way through.</summary>
        protected bool Go(Vector3 to, float k, float dt, bool face = false)
        {
            Vector3 d = Kit.Flat(to-transform.position);
            if (d.magnitude < .75f)
            {
                Brake(dt);
                return true;
            }
            Walk(d, k, dt, face);
            if ((wayT += dt) < .35f || !grounded) return false;
            float moved = Kit.Flat(transform.position-wayP).magnitude;
            wayT = 0;
            wayP = transform.position;
            if (moved > .1f*Pace*k)
            {
                blocked = 0;
                return false;
            }
            if (++blocked > 4)
            {
                blocked = 0;
                return true;
            }
            if (blocked > 1) Hop(d.normalized);
            return false;
        }
        void Hop(Vector3 d)
        {
            if (Physics.Raycast(transform.position+Vector3.up*1.5f, d, 1.5f, L.Sight, QueryTriggerInteraction.Ignore)) return;
            V = d*3.6f+Vector3.up*7.4f;
            grounded = false;
            rig.Do("mantle", .9f);
        }
        /// <summary>Is there a straight way to this place, apart from low things?</summary>
        protected bool Reach(Vector3 p)
        {
            Vector3 a = transform.position+Vector3.up*1.45f, d = p+Vector3.up*1.45f-a;
            return !Physics.SphereCast(a, .25f, d.normalized, out _, d.magnitude, L.Sight, QueryTriggerInteraction.Ignore);
        }

        // ---- cover
        static readonly List<Vector3> taken = new List<Vector3>();
        /// <summary>A place where a crouched body is hidden from the hero but a standing one can shoot.</summary>
        protected bool Cover(float reach, float near, float far, out Vector3 best)
        {
            best = default;
            Vector3 h = aim.Center;
            float score = -9e9f;
            taken.Clear();
            if (Squad != null)
                foreach (var m in Squad.Members)
                    if (m != this && m) taken.Add(m.Spot);
            for (int i = 0; i < 16; i++)
            {
                var o = Random.insideUnitCircle.normalized*Kit.R(1.5f, reach);
                if (!Kit.Ground(transform.position+new Vector3(o.x, 1.2f, o.y), out var g, 1, 4) || g.normal.y < .85f) continue;
                Vector3 p = g.point;
                float d = (p-h).magnitude;
                if (d < near || d > far || taken.Exists(t => (t-p).sqrMagnitude < 5)) continue;
                if (Physics.CheckSphere(p+Vector3.up*.9f, .35f, L.Sight, QueryTriggerInteraction.Ignore) || !Reach(p)) continue;
                bool hidden = Physics.Linecast(p+Vector3.up*.7f, h, L.Sight, QueryTriggerInteraction.Ignore);
                bool open = !Physics.Linecast(p+Vector3.up*1.6f, h, L.Sight, QueryTriggerInteraction.Ignore);
                float s = (hidden && open ? 30 : hidden ? 6 : 0)-(p-transform.position).magnitude-Mathf.Abs(d-(near+far)*.45f)*.3f;
                if (s <= score) continue;
                score = s;
                best = p;
            }
            return score > 8;
        }
        /// <summary>The place this one is heading for, so others choose another.</summary>
        public Vector3 Spot { get; protected set; }
        protected bool Hidden => aim == null || Physics.Linecast(transform.position+Vector3.up*.7f, aim.Center, L.Sight, QueryTriggerInteraction.Ignore);

        // ---- animation
        protected virtual void OnAnim(string e)
        {
            if (e != "step_r" && e != "step_l" && e != "soft_r" && e != "soft_l") return;
            if ((Cam.Position-transform.position).sqrMagnitude > 625) return;
            Vector3 foot = (e[5] == 'r' ? rig.FootR : rig.FootL).position;
            Foley.Step(Weight > 1.4f ? Foley.Plates : Foley.Boots, foot, Foley.Below(foot+Vector3.up*.2f), Kit.Flat(V).magnitude, low, .75f);
        }
        /// <summary>Clip for standing still, chosen by the class. Null for the default.</summary>
        protected virtual string Stance() => null;

        protected override void Motion(float dt)
        {
            if ((Cam.Position-transform.position).sqrMagnitude > 14400) return;
            if (downT > 0 && (grounded || downT < 1)) downT -= dt;
            Mark_();
            // The shown body turns with the speed its weight allows, the thinking one may be faster.
            shown = Mathf.Abs(Mathf.DeltaAngle(shown, yaw)) < .01f ? yaw : Rig.Turn(shown, yaw, ref shownV, rig.Gait, dt, 1.2f);
            M.transform.localRotation = Quaternion.Euler(0, Mathf.DeltaAngle(yaw, shown), 0);
            Vector3 l = M.transform.InverseTransformDirection(Kit.Flat(V));
            float speed = l.magnitude;
            bool act = !seized && downT <= 0 && Mood != GuardMood.Surrender && lifted <= 0 && !(Airborne && stun > 0);
            Base(l, speed, act);
            bool up = act && Mood == GuardMood.Fight && stun <= 0;
            // Whoever points at the hero for the others aims afterwards, one hand cannot do both.
            bool aiming = this.aiming && rig.Act?.name != "point";
            bool walks = act && speed > .35f;
            rig.Hold(up && aiming ? AimClip : up && speed > .5f ? Carries : walks && armed && Mood == GuardMood.Patrol && speed < 2.2f ? "patrol" : null, 1, .15f);
            Vector3 to = To;
            rig.Aim = new Vector2(Mathf.DeltaAngle(shown, Mathf.Atan2(to.x, to.z)*Mathf.Rad2Deg), Mathf.Atan2(to.y, Kit.Flat(to).magnitude)*Mathf.Rad2Deg);
            rig.AimWeight = Kit.Damp(rig.AimWeight, up && aiming ? 1 : 0, 10, dt);
            rig.LocalVelocity = l;
            Carry(dt);
            if (gun && armed)
            {
                piece.Want = !Slung;
                hands.At = up && aiming ? Target_() : (Vector3?)null;
            }
            rig.Tick(dt);
        }
        /// <summary>The point the muzzle covers. A bare direction is taken far out.</summary>
        Vector3 Target_()
        {
            Vector3 d = AimAt;
            return gun.transform.position+(d.sqrMagnitude < 9 ? d.normalized*60 : d);
        }
        /// <summary>For things in the other hand, before the pose is set.</summary>
        protected virtual void Carry(float dt) { }
        /// <summary>Direction the weapon points in while aiming.</summary>
        protected virtual Vector3 AimAt => aim != null ? aim.Center-gun.transform.position : transform.forward;
        float shown, shownV;
        void Base(Vector3 l, float speed, bool act)
        {
            if (seized) rig.Play("taken", .08f);
            else if (Mood == GuardMood.Surrender) rig.Play("surrender", .3f);
            else if (lifted > 0 || Airborne && stun > 0) rig.Play("lifted", .15f);
            else if (downT > 0) rig.Play(downT < AnimBank.Get("getup").Length ? "getup" : "knockdown", .1f);
            else if (speed > .35f) rig.Go(l, aiming, low && speed < 3);
            else if (act) rig.Play(Stance() ?? (Mood == GuardMood.Suspicious || Mood == GuardMood.Search ? "wary" : "guard"), .22f);
        }
        /// <summary>A light above the head grows with suspicion.</summary>
        void Mark_()
        {
            bool on = Mood < GuardMood.Fight && Suspicion > .06f || Mood == GuardMood.Fight && moodT < 1.2f;
            if (mark.enabled != on) mark.enabled = on;
            if (!on) return;
            mark.transform.rotation = Cam.View.transform.rotation;
            float s = Mood == GuardMood.Fight ? .75f : .2f+.4f*Suspicion;
            mark.transform.localScale = new Vector3(s*.6f, s, s);
        }

        protected override void Drops()
        {
            if (seized) Game.Report("takedown");
            base.Drops();
        }
    }

    /// <summary>Somebody who went down. Stays for a moment, can be found by others, then is recalled.</summary>
    public sealed class Fallen : MonoBehaviour
    {
        public static readonly List<Fallen> All = new List<Fallen>();
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() => All.Clear();

        public bool Found;
        Rig rig;
        Vector3 v;
        float age;

        public static void Leave(NxModel m, Rig rig, Hit h, bool lying, float fall)
        {
            m.transform.SetParent(null, true);
            var f = m.gameObject.AddComponent<Fallen>();
            f.rig = rig;
            f.v = Kit.Flat(h.Dir)*Mathf.Min(7, h.Push*.5f+1)+Vector3.up*Mathf.Max(fall, 0);
            rig.AimWeight = rig.LeftHandWeight = 0;
            rig.Hold(null);
            if (!lying)
            {
                rig.Cancel();
                rig.Play("knockdown", .08f);
                Vector3 d = Kit.Flat(-h.Dir);
                if (d.sqrMagnitude > .05f) m.transform.rotation = Quaternion.LookRotation(d);
            }
            All.Add(f);
            if (All.Count > 10) All[0].age = 99;
        }
        void OnDestroy() => All.Remove(this);

        void Update()
        {
            float dt = Time.deltaTime;
            age += dt;
            if (age < 4) rig.Tick(dt);
            Slide(dt);
            if (age < 14) return;
            Fx.Emit(Puff.Glow, transform.position+Vector3.up*.3f, Vector3.up, .5f, 16, 1.6f, .3f, 1.2f, Fx.Amber, .7f);
            Fx.Flare(transform.position+Vector3.up*.3f, 1.6f, .3f, Fx.White, Fx.Amber);
            Destroy(gameObject);
        }
        void Slide(float dt)
        {
            if (v.sqrMagnitude < .01f && age > 1.5f) return;
            Vector3 flat = Vector3.MoveTowards(Kit.Flat(v), Vector3.zero, 9*dt);
            v = new Vector3(flat.x, v.y-22*dt, flat.z);
            Vector3 p = transform.position;
            if (flat.sqrMagnitude > .1f && Physics.Raycast(p+Vector3.up*.5f, flat, .7f, L.Sight, QueryTriggerInteraction.Ignore)) v = new Vector3(0, v.y, 0);
            p += v*dt;
            if (v.y < 0 && Kit.Ground(p, out var g, 1-v.y*dt, .3f-v.y*dt))
            {
                p.y = g.point.y;
                v.y = 0;
            }
            if (p.y < World.Water) age = 99;
            transform.position = p;
        }
    }
}
