using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Juno as another being. The change runs through the stages of Shifts, the body switches in the middle of it, and there is always a way back: the same key, a hard
    /// hit before the switch, a talk, a scene, a seat or a defeat. The form underneath (person or suit) is kept and is there again afterwards.
    /// </summary>
    public sealed partial class Hero
    {
        /// <summary>The shape that is worn, put on or taken off right now. Null for Juno and her suits.</summary>
        public Guise Guise { get; private set; }
        public bool Shaped => Guise != null && Guise.On;
        public bool Shifting => shift != null;
        public bool Dashing => dash > 0;
        /// <summary>Can leave the ground for good.</summary>
        public bool Winged => Shaped ? Guise.Flies : Form != Form.Civilian;
        /// <summary>What the four round slots of the HUD show. Empty slots are null.</summary>
        public Powers.Skill SlotAt(int i) => Shaped ? i < Guise.Skills.Length ? Guise.Skills[i] : null : Powers.Skills[i];

        ShiftWay shift; ShiftStage[] stages; int stage, mark; float stageT, shiftDone, shiftAll, shiftRest, quick; string nextShape;

        /// <summary>Begin to become somebody else. False when it cannot be, with the reason on the screen.</summary>
        public bool Become(string id, bool instant = false)
        {
            if (Guise != null && Guise.Id == id && !Guise.Leaving) return false;
            string why = Beings.Why(id); if (why == null && !instant && (Busy || Hooked || climb > 0 || Powers.Channeling)) why = "One moment"; if (why == null && !instant && shiftRest > 0) why = "The last change is still settling";
            if (why != null) { Hud.Note(Loc.T(why)); Sfx.Ui("ui_error", .5f); return false; }
            if (Guise != null) { nextShape = id; if (instant) { Unshape(true); nextShape = null; } else { Unshape(); return true; } }
            if (Form == Form.Overdrive || Form == Form.Ascended) Change(Form.Suit, true);
            Guise = Guise.For(this, id); if (Guise == null) return false;
            emoting = false; Guns.Holster(); Blade.Rest(); Powers.Rest(0); Guise.K = 0; Begin(Shifts.Get(Guise.Def.Form.Way), false);
            if (instant) { Switch(true); Settled(); } else Game.Report("being");
            return true;
        }
        /// <summary>Back to Juno. At once when somebody talks to her or a scene begins.</summary>
        public void Unshape(bool instant = false)
        {
            if (Guise == null) return; Guise.Break();
            if (instant || !Guise.On) { bool on = Guise.On; if (on) Switch(false); if (!instant || on && !Showroom.Inside) Puff_(); Settled(); return; }
            if (Guise.Leaving) return; Flying = false; Begin(Shifts.Get(Guise.Def.Form.Way), true);
        }
        /// <summary>Off the ground at once, as part of a blow.</summary>
        public void Leap(Vector3 v) { Velocity = v; Grounded = false; airTime = .05f; }
        void ShapeStats() { float r = MaxHealth > 0 ? Health/MaxHealth : 1; MaxHealth = Guise.Def.Health+4*(Game.Profile.Level-1); Health = MaxHealth*r; MaxShield = Guise.Def.Shield*Rules.Now.Armor; Shield = Mathf.Min(Shield, MaxShield); MaxEnergy = armorDef.B; Energy = Mathf.Min(Energy, MaxEnergy); }
        void Puff_() { var c = Kit.Hex(Guise.Def.Tint, 2); Fx.Shell(Center, .4f, 1.9f, .35f, c, Fx.White); Fx.Emit(Puff.Glow, Center, Vector3.up, 1, 14, 3, .25f, .5f, c, .4f); Sfx.Play("bead_snap", Center, .6f); }
        void Begin(ShiftWay w, bool leaving)
        {
            shift = w; stages = leaving ? w.Out : w.In; stage = mark = 0; stageT = shiftDone = 0; shiftAll = leaving ? w.OutLength : w.InLength; Guise.Leaving = leaving; Guise.K = 0;
            quick = Fighting() ? 1.35f : 1;            // never longer than 1.2 seconds with enemies around
            Enter();
        }
        static bool Fighting() { var h = Game.Hero; if (h) foreach (var f in Foe.All) if (f && f.Alive && f.Awake && (f.Center-h.Center).sqrMagnitude < 484) return true; return false; }
        void Enter() { mark = 0; stageT = 0; if (stages[stage].Switch) Switch(!Guise.Leaving); }
        void Switch(bool on)
        {
            if (Guise.On == on) return; float share = MaxShield > 0 ? Shield/MaxShield : .5f; Guise.On = on;
            if (on && !Guise.Flies) Flying = false; slamming = false; crawl = 0; aims = false; slide = 0; wallN = Vector3.zero;
            Suit.Melt = 0; Suit.Fade(on); Guns.Fade(on); Blade.Fade(on); if (!on) { Rig.Cancel(); Rig.Play(Grounded ? Body.Gait.Idle : "air_top", 0); }
            Stats(); Shield = MaxShield*share; Changed?.Invoke(Form);
        }
        /// <summary>The change is over, one way or the other.</summary>
        void Settled()
        {
            shift = null; Suit.Melt = 0; if (Guise == null) return; if (Guise.On && !Guise.Leaving) { Guise.K = 1; return; }
            var g = Guise; if (g.On) Switch(false); Guise = null; g.Drop(); shiftRest = Mathf.Max(shiftRest, .5f); if (Suit) { Suit.Fade(false); Guns.Fade(false); Blade.Fade(false); }
            if (nextShape != null) { string n = nextShape; nextShape = null; shiftRest = 0; if (!Dead) Become(n); }
        }
        /// <summary>Once per frame, before the controls are read.</summary>
        void Turning(float dt)
        {
            shiftRest -= dt; if (Guise == null) return;
            if (Beings.Away || Riding) { nextShape = null; Unshape(true); return; }
            if (shift == null) return;
            var s = stages[stage]; stageT += dt*quick;
            while (mark < s.Marks.Length && s.Marks[mark].at <= stageT) Guise.Mark(s.Marks[mark++].name);
            Guise.K = Mathf.Clamp01((shiftDone+Mathf.Min(stageT, s.Length))/shiftAll);
            if (!Guise.On) Suit.Melt = Guise.Leaving ? 1-Kit.Ease(stageT/s.Length) : Kit.Ease(Guise.K*3.2f);
            if (stageT < s.Length) return; shiftDone += s.Length; if (++stage < stages.Length) Enter(); else Settled();
        }
        /// <summary>A hard hit throws the change back as long as the body has not switched.</summary>
        void Jar(in Hit h, float d) { if (shift == null || Guise.Leaving || Guise.On || !stages[stage].Breaks || !h.Heavy && d < (MaxHealth+MaxShield)*.16f) return; Unshape(); shiftRest = 1.5f; Hud.Note(Loc.T("The change was broken off")); }

        // ---- the key: a tap is the suit or the way back, holding opens the wheel
        float keyT = -1;
        void SuitKey()
        {
            if (!Beings.Any) { if (Controls.Down("suit")) Tap(); keyT = -1; return; }
            if (Controls.Down("beings")) { FormWheel.Open("beings"); keyT = -1; return; }
            if (Controls.Down("suit")) keyT = 0; if (keyT < 0) return;
            if (Controls.Held("suit")) { keyT += Time.unscaledDeltaTime; if (keyT > .24f) { keyT = -1; FormWheel.Open("suit"); } } else { keyT = -1; Tap(); }
        }
        void Tap()
        {
            if (Guise != null) { nextShape = null; Unshape(); return; }
            if (Form == Form.Civilian) { if (Suits()) Change(Form.Suit); } else if (Form == Form.Suit && Grounded) Change(Form.Civilian); else Change(Form.Suit);
        }

        // ---- the parts of a frame that differ
        void ShapeAct(float dt) { Powers.Rest(dt); Guns.Follow(); if (Guise != null && Guise.On) { if (shift == null) Guise.Fight(dt); } }
        void ShapeShow(float dt)
        {
            Vector3 v = Kit.Flat(Velocity); float to = crawl > 0 ? Mathf.Atan2(-crawlN.x, -crawlN.z)*Mathf.Rad2Deg : Guise.Facing ?? (Aiming || Guise.Guarding ? Cam.Yaw : climb <= 0 && v.magnitude > .6f ? Mathf.Atan2(v.x, v.z)*Mathf.Rad2Deg : Flying ? Cam.Yaw : face);
            face = Rig.Turn(face, to, ref faceV, Guise.Plan.Gait, dt, Guise.Facing.HasValue || Aiming ? 2 : 1.3f); faceWas = face; swivel = 0; transform.rotation = Quaternion.Euler(0, face, 0);
            if (Flying) Bank = Kit.Damp(Bank, 0, 1, dt); else Bank = 0; stood = Grounded || climb > 0; flew = Flying; if (!Grounded) airVy = Velocity.y;
            Suit.Thrust = 0; if (shiftAll > 0) Suit.Tick(dt, this); Guise.Show(dt);
        }
        bool TakeShaped(Hit h, bool front)
        {
            var g = Guise; var a = h.Attack; if (shift != null) h.Damage *= stages[stage].Suffers;
            if (g.Parrying && front && (a == null || a.Parry)) { Impact.Suffer(this, h, Blow.Parried, 0, 0); Ult = Mathf.Min(1, Ult+.03f); g.Parried(h); return false; }
            float share = g.Through(h, front); bool held = g.Guarding && share < 1, broken = false; if (held) { Energy -= h.Damage*.25f; if (Energy <= 0) { Energy = 0; broken = true; g.Break(); } }
            float d = h.Damage*(broken ? 1 : share); regenWait = 4; float s = Mathf.Min(Shield, d); Shield -= s; d -= s; Health -= d;
            var blow = Impacts.Grade(new BlowFacts { Damage = s+d, Max = MaxHealth+MaxShield, Push = h.Push, Heavy = h.Heavy, Kept = 1, Kill = Health <= 0, Blocked = held, Broken = broken });
            Impact.Suffer(this, h, blow, s, d); if (s+d > 0) Look.Hurt = Mathf.Min(1, Look.Hurt+.15f+1.6f*(s+d)/Mathf.Max(1, MaxHealth+MaxShield)); if (blow != Blow.Blocked && blow != Blow.Broken) Cam.Quake(Center, .12f+h.Damage*.008f, 20); Hud.Damaged(h.Dir);
            if (h.Push > 6 && !held) { Velocity += (Kit.Flat(h.Dir).normalized+Vector3.up*.4f)*h.Push*.6f; Grounded = false; crawl = 0; } g.Struck(h, (s+d)/Mathf.Max(1, MaxHealth+MaxShield)); if (h.Heavy && !held) g.Break();
            if (Health <= 0) { g.Down(); Die(); } return true;
        }

        // ---- up the wall
        float crawl, crawlPush; Vector3 crawlN = Vector3.forward; RaycastHit crawlOn; public bool Crawling => crawl > 0; public Vector3 CrawlNormal => crawlN; public RaycastHit CrawlOn => crawlOn;
        bool Feel(Vector3 d, float far) => Physics.SphereCast(Center-d*.1f, .2f, d, out crawlOn, far, L.Sight, QueryTriggerInteraction.Ignore) && Mathf.Abs(crawlOn.normal.y) < .4f && crawlOn.distance > 0;
        /// <summary>Bodies without hands go up anything they can wind around or lean on: walls, posts, masts. True when that was the movement of this frame.</summary>
        bool Crawl(float dt, Vector3 wish, float mag)
        {
            if (!Guise.Climbs || Busy || Flying) { crawl = 0; return false; }
            if (crawl <= 0)
            {
                bool wall = mag > .35f && !Aiming && Guise.Now == null && !slamming && Feel(wish.normalized, .72f) && Vector3.Dot(wish.normalized, -crawlOn.normal) > .45f; crawlPush = wall ? crawlPush+dt : 0;
                if (!wall || Grounded && crawlPush < .13f) return false; crawl = 0; crawlN = Kit.Flat(crawlOn.normal).normalized; Velocity = Vector3.up*Mathf.Clamp(Velocity.y, 0, 7); Grounded = false; slide = 0; Guise.Moved("climb");
            }
            crawl += dt; airTime = .2f; fallSpeed = 0; jumps = Body.Move.AirJumps;
            if (Guise.Now != null || evade.Waits && Dashable(false)) { crawl = 0; return false; }
            if (jump.Take()) { crawl = 0; Velocity = crawlN*7.5f+Vector3.up*8.5f; airTime = .05f; crawlPush = -.3f; Guise.Moved("jump"); return false; }
            Vector3 old = crawlN; if (!Feel(-crawlN, 1)) { crawl = 0; crawlPush = -.2f; Velocity = Velocity.y > 1 ? Vector3.up*6.5f-old*3.5f : Vector3.zero; return false; }
            crawlN = Vector3.Slerp(crawlN, Kit.Flat(crawlOn.normal).normalized, 1-Mathf.Exp(-14*dt)); Vector3 side = Vector3.Cross(Vector3.up, crawlN);
            float into = -Vector3.Dot(wish, crawlN), across = Vector3.Dot(wish, side), up = Controls.Held("down") ? -1 : into > .15f ? into : into < -.5f ? into : 0;
            if (up > 0 && Ledge(-crawlN)) { crawl = 0; return true; }
            float sp = Guise.ClimbSpeed*(Controls.Held("boost") ? 1.45f : 1); Vector3 want = Vector3.up*up*sp+side*across*sp*.7f; Velocity = Kit.Damp(Velocity, want, 12, dt);
            var f = cc.Move(Velocity*dt-crawlN*Mathf.Clamp(crawlOn.distance-.24f, -.1f, .1f)); Grounded = false; if ((f & CollisionFlags.Below) != 0 && up < 0) { crawl = 0; crawlPush = -.4f; Sweep(Vector3.down*.1f, true); }
            return true;
        }
    }

    public sealed partial class Arsenal { /// <summary>Where the view points, for bodies that carry no weapon.</summary>
        public void Follow() { if (G != null) Target_(); } }
    public sealed partial class Blade
    {
        /// <summary>Put away at once, whatever it was doing.</summary>
        public void Rest() { swing = 0; Blocking = false; Dir = null; queued = false; victim = null; if (show > 0) Show(false); }
    }
    public sealed partial class Powers
    {
        /// <summary>Somebody else stands here now: what is held ends, what stands in the world goes on, and the waiting times run.</summary>
        public void Rest(float dt)
        {
            foreach (var s in known.Values) s.Left = Mathf.Max(0, s.Left-dt); if (slow > 0) EndSlow(); if (dt > 0) { TickTech(dt); if (beam < 0 && volley < 0) TickInner(dt); }
        }
    }
    public abstract partial class Foe
    {
        /// <summary>Held by something that is wound around it. Large ones only slow down.</summary>
        public bool Bind(float seconds) { if (dead) return false; if (Resist > .8f || Weight > 6) { stagger += 10; return false; } V = new Vector3(0, Mathf.Min(V.y, 0), 0); Halt(seconds); return true; }
        /// <summary>Carried by a force from outside: toward a speed, and unable to act for a moment. The heavy ones feel little of it.</summary>
        public void Steer(Vector3 speed, float share, float still) { if (dead) return; float k = Mathf.Clamp01(share)*(1-Resist)/Mathf.Max(1, Weight*.35f); V = Vector3.Lerp(V, speed, k); grounded = false; stagger = Mathf.Max(stagger, 20); if (Resist < .8f) Halt(still); }
    }
}
