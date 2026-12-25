using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>The player character: vital values, forms, damage rules. Movement lives in HeroMotor.cs.</summary>
    [DefaultExecutionOrder(0)]
    public sealed partial class Hero : MonoBehaviour, ITarget
    {
        public float Health = 100, MaxHealth = 100, Shield, MaxShield, Energy = 100, MaxEnergy = 100, Ult; public Form Form { get; private set; } public Suit Suit { get; private set; } public Arsenal Guns { get; private set; } public Blade Blade { get; private set; } public Powers Powers { get; private set; } public Pet Pet { get; private set; } public ITarget Lock; public Rig Rig => Suit.Rig;
        float formTime, regenWait, safeTime, deadTime; public float FormTime => formTime; public bool Dead { get; private set; } public bool Busy => busy > 0; float busy; public float Invulnerable; public Vector3 Safe; public string Pose; public void Turn(float d) { face += d; transform.rotation = Quaternion.Euler(0, face, 0); } bool pending; public event Action<Form> Changed; public float Power => Powers.Heat*core.A*(Form == Form.Overdrive ? 1.45f : Form == Form.Ascended ? 1.9f : 1)*(1+.03f*(Game.Profile.Level-1)); ItemDef core, armorDef;
        public int Side => 0; public bool Alive => this && !Dead && gameObject.activeInHierarchy; public Vector3 Center => transform.position+Vector3.up*1.05f; public float Radius => .55f; public int Surface => 0; public bool Armored => Form != Form.Civilian || Shaped;
        /// <summary>Movement, camera, weapon and sound numbers of the body worn right now.</summary>
        public BodyPlan Body => Shaped ? Guise.Plan : BodyPlans.Of(Armored, armorDef?.Id);

        public static Hero Create(Vector3 pos, float yaw)
        {
            var go = new GameObject("Hero") { layer = L.Hero }; go.transform.SetPositionAndRotation(pos, Quaternion.Euler(0, yaw, 0)); var h = go.AddComponent<Hero>(); h.cc = go.AddComponent<CharacterController>(); h.cc.height = 1.8f; h.cc.radius = .34f; h.cc.center = Vector3.up*.92f; h.cc.stepOffset = .42f; h.cc.slopeLimit = 52; h.cc.skinWidth = .04f; h.cc.minMoveDistance = 0;
            h.Suit = Suit.Create(go.transform); h.Guns = go.AddComponent<Arsenal>(); h.Blade = go.AddComponent<Blade>(); h.Powers = go.AddComponent<Powers>(); h.Guns.Init(h); h.Blade.Init(h); h.Powers.Init(h); h.Rig.Event += h.OnAnim; h.Safe = pos; h.face = yaw; h.Refit(); h.Suit.Wear(false, true); h.Health = h.MaxHealth; h.Energy = h.MaxEnergy; Combat.Targets.Add(h); Game.Profile.Changed += h.Queue; return h;
        }
        void OnDestroy() { Guise?.Drop(); Combat.Targets.Remove(this); if (Game.Profile != null) Game.Profile.Changed -= Queue; }
        void Queue() => pending = true; public void Watch() { Game.Profile.Changed -= Queue; Game.Profile.Changed += Queue; pending = true; Powers.Watch(); }
        string worn = "";
        /// <summary>Apply equipment. Called after every change of the profile, does work only when something visible changed.</summary>
        public void Refit()
        {
            var p = Game.Profile; core = Catalog.Get(p.Worn(Slot.Core)) ?? Catalog.Get("core_ember"); armorDef = Catalog.Get(p.Worn(Slot.Armor)) ?? Catalog.Get("halcyon"); Stats(); string key = string.Join("|", p.Worn(Slot.Armor), p.Worn(Slot.Paint), p.Worn(Slot.Shiny), p.Worn(Slot.Aura), p.Worn(Slot.Trail), p.Get("weapon1"), p.Get("weapon2"), p.Get("weapon3"), p.Worn(Slot.Melee), p.Worn(Slot.Pet)); if (key == worn) return; bool first = worn == ""; worn = key;
            Suit.Dress(p); if (Form != Form.Civilian && !Suit.Busy) Suit.Wear(true, true); Guns.Load(); Blade.Load(); if (Pet) Destroy(Pet.gameObject); Pet = Pet.Create(this, p.Worn(Slot.Pet)); if (!first) { Sfx.Ui("equip"); Fx.Shell(Center, .5f, 1.8f, .4f, Fx.Teal, Fx.Amber); }
        }
        void Stats() { if (Shaped) { ShapeStats(); return; } bool a = Armored; float r = MaxHealth > 0 ? Health/MaxHealth : 1; MaxHealth = a ? 100+(armorDef.A-100)*Rules.Now.Armor : 100; MaxHealth += 4*(Game.Profile.Level-1); Health = MaxHealth*r; MaxShield = a ? (80+(Form == Form.Overdrive ? 60 : 0))*Rules.Now.Armor : 0; Shield = Mathf.Min(Shield, MaxShield); MaxEnergy = a ? armorDef.B : 60; Energy = Mathf.Min(Energy, MaxEnergy); }
        public float Cooldown => core.C; public float FlightFactor => Law.Flight*(Shaped ? 1 : armorDef.C*(Form == Form.Ascended ? 1.35f : Form == Form.Overdrive ? 1.12f : 1));

        // ---- forms
        public bool Change(Form f, bool instant = false)
        {
            if (Guise != null && !Guise.Leaving) Unshape(true);
            if (f == Form || Dead || (Busy && !instant)) return false; if ((f == Form.Overdrive || f == Form.Ascended) && (Form == Form.Civilian || !Rules.Now.Forms)) return false;
            if (f != Form.Civilian && !Rules.Now.Suit) return false;
            if (f == Form.Ascended && !Game.Allow("ascend")) { Hud.Note(Loc.T("Something is missing for this form")); Sfx.Ui("ui_error"); return false; }
            var old = Form; if (f == Form.Ascended && !instant && Ult < .35f && !Game.Dev) { Hud.Note("Ascended form needs 35% ultimate charge"); Sfx.Ui("ui_error"); return false; }
            Form = f; Stats(); if (f == Form.Civilian) { Flying = false; Suit.Wear(false, instant); if (!instant) { Busy_(.9f); Sfx.Play("suit_off", Center); } Suit.Set(0, 0); }
            else if (old == Form.Civilian) { Suit.Wear(true, instant); Shield = MaxShield; Energy = MaxEnergy; if (!instant) { Busy_(2.5f); Rig.Do("suit_on"); Rise("suit_start"); Game.Report("suit"); Invulnerable = 2.6f; } }
            if (f == Form.Overdrive) { formTime = 22; Suit.Set(1, 0); if (!instant) { Busy_(1.5f); Rig.Do("overdrive"); Rise("form_rise_over"); Invulnerable = 1.6f; } } if (f == Form.Ascended) { formTime = Game.Profile.Has("ascendant") ? 29 : 18; Suit.Set(0, 1); if (!instant) { if (!Game.Dev) Ult -= .35f; Busy_(2.1f); Rig.Do("ascend"); Rise("form_rise_sun"); Invulnerable = 2.6f; } } if (f == Form.Suit && old != Form.Civilian) { Suit.Set(0, 0); if (!instant) Sfx.Play("suit_off", Center, .6f, 1.2f); }
            Changed?.Invoke(f); return true;
        }
        void Busy_(float t) => busy = Mathf.Max(busy, t);
        void OnAnim(string e)
        {
            switch (e)
            {
                case "step_r": case "step_l": case "soft_r": case "soft_l": Step(e); break;
                case "core": Fx.Flare(Rig.Chest.position+transform.forward*.2f, 1.4f, .3f, Fx.Amber, Fx.White); break; case "helmet": Sfx.Play("helmet_close", Center, .8f); break;
                case "ignite": Burst(); bool asc = Form == Form.Ascended; Fx.Light(Center, asc ? Fx.Amber : Fx.Teal, 40, 22, .7f); Fx.Wave(Center, asc ? 6 : 3, .6f, asc ? Fx.White : Fx.Teal, Fx.Amber); if (Form != Form.Suit) { Fx.Warp(Center, 9, .6f, .09f); Cam.Quake(Center, .55f, 30); Combat.Blast(Center, 7, 60*Power, true, Element.Shock, 16, 80); if (Kit.Ground(transform.position, out var h, 1, 4)) { Fx.Ring(h.point, h.normal, .5f, 8, .7f, Fx.White, asc ? Fx.Amber : Fx.Coral); Fx.Scorch(h.point, h.normal, 5, Fx.Amber); } Look_(); } break;
                case "slam": break; default: Blade.OnAnim(e); break;
            }
        }
        static void Look_() => Look.Exposure = .9f;

        // ---- damage
        public bool Take(Hit h)
        {
            if (Dead || Invulnerable > 0 || Game.God || Cam.Directing || dash > 0) return false;
            h.Damage *= Rules.Now.Taken*Law.Taken;
            bool front = Vector3.Dot(Kit.Flat(-h.Dir).normalized, transform.forward) > .1f;
            if (Shaped) return TakeShaped(h, front);
            // What answers an attack is written in its sign: a star or an eye can be parried, a ring only softened, a cross or a claw goes through any guard.
            var a = h.Attack;
            if (Blade.Parry && front && (a == null || a.Parry))
            {
                Impact.Suffer(this, h, Blow.Parried, 0, 0);
                Ult = Mathf.Min(1, Ult+.03f);
                if (Game.Profile.Has("riposte")) { Energy = Mathf.Min(MaxEnergy, Energy+30); Combat.Blast(Center+transform.forward, 4, 40*Power, true, Element.Shock, 18, 120); }
                Blade.Parried(h);
                return false;
            }
            float d = h.Damage*(Form == Form.Ascended ? .5f : 1);
            bool held = Blade.Blocking && front, broken = held && a != null && !a.Block;
            if (held && !broken)
            {
                d *= a?.Through ?? .2f;
                Energy -= h.Damage*.25f;
                Rig.Do("block_hit", 1, true);
                broken = Energy <= 0;
            }
            if (broken)
            {
                Energy = Mathf.Max(0, Energy);
                Blade.Break();
            }
            if (Powers.Absorb(h)) return false;
            regenWait = 4;
            float s = Mathf.Min(Shield, d);
            Shield -= s;
            d -= s;
            Health -= d;
            Jar(h, s+d);
            var blow = Impacts.Grade(new BlowFacts { Damage = s+d, Max = MaxHealth+MaxShield, Push = h.Push, Heavy = h.Heavy, Kept = 1, Kill = Health <= 0, Blocked = held, Broken = broken });
            Impact.Suffer(this, h, blow, s, d);
            Suit.Flash(held ? .15f : .45f);
            Rig.Jolt(h.Dir, Mathf.InverseLerp(4, 60, h.Damage));
            // By the share of life, not by the figure: the same blow is a quarter of one body and a scratch on another.
            if (s+d > 0) Look.Hurt = Mathf.Min(1, Look.Hurt+.15f+1.6f*(s+d)/Mathf.Max(1, MaxHealth+MaxShield));
            if (blow != Blow.Blocked && blow != Blow.Broken) Cam.Quake(Center, .12f+h.Damage*.008f, 20);
            Hud.Damaged(h.Dir);
            if (h.Push > 6) { Velocity += (Kit.Flat(h.Dir).normalized+Vector3.up*.4f)*h.Push*.6f; Grounded = false; } if (h.Damage > 18 && !Busy && Grounded && !Blade.Swinging) Rig.Do(Reel(h.Dir), 1.1f, Speed > .4f || Crouched || Aiming);
            if (Health <= 0 && !Law.Catch(this)) Die(); return true;
        }
        void Die()
        {
            Health = 0; if (Guise != null && !Guise.On) Unshape(true); Dead = true; deadTime = 0; Flying = false; Velocity = Vector3.zero; Unhook(); Rig.Cancel(); Rig.Hold(null); Rig.Play("death", .15f); Impact.Down(this); Sfx.Ui("arc_lose", .25f); Game.Slow(.25f, 1.1f); Hud.Banner("KNOCKED OUT", "Motte is dragging you to safety");
        }
        void Revive() { Unshape(true); Dead = false; var p = Game.Profile; int fee = Mathf.Min(p.Credits, 40); p.Spend(fee); Health = MaxHealth; Shield = MaxShield; Energy = MaxEnergy; Teleport(Safe, face); Rig.Cancel(); Rig.Play("idle", 0); Invulnerable = 3; Impact.Back(this); if (fee > 0) Hud.Note($"Recovery fee: {fee} credits"); }
        public void Heal(float v) { Health = Mathf.Min(MaxHealth, Health+v); }
        public void Charge(float dealt) => Ult = Mathf.Min(1, Ult+dealt*.00022f);
        public void Fade(bool f) { if (Guise != null) Guise.Fade(f); if (Shaped) return; Suit.Fade(f); Guns.Fade(f); Blade.Fade(f); }

        void Update()
        {
            float dt = Time.deltaTime*(Powers.Slowing ? 1.9f : 1); if (dt <= 0 || !World.Ready) return; Sound(Time.deltaTime); if (pending) { pending = false; Refit(); } busy = Mathf.Max(0, busy-dt); Invulnerable = Mathf.Max(0, Invulnerable-dt);
            if (Dead) { Lock = null; aims = false; Controls.Release(); deadTime += dt; Rig.Tick(dt); Suit.Tick(dt, this); Guise?.Show(dt); if (deadTime > 3.2f) Revive(); return; }
            if (Form == Form.Overdrive || Form == Form.Ascended) { if (!Game.Dev) formTime -= dt; if (formTime <= 0 && !Busy) Change(Form.Suit); }
            regenWait -= dt; if (regenWait <= 0 && Rules.Now.Regen) { Shield = Mathf.Min(MaxShield, Shield+26*dt); if (!Armored) Health = Mathf.Min(MaxHealth, Health+6*dt); } if (!boosting && !Blade.Blocking && !(Shaped && Guise.Guarding)) Energy = Mathf.Min(MaxEnergy, Energy+(Form == Form.Ascended ? 34 : 17)*core.B*(Game.Profile.Has("i_flow") ? 1.25f : 1)*dt); if (Game.Dev) { Ult = 1; Energy = MaxEnergy; }
            Turning(dt);
            if (Riding) { transform.rotation = seat.rotation; transform.position = seat.position-seat.up*(Rig.Base == "drive" ? .38f : 0); Suit.Fold = 1; Rig.Tick(dt); Suit.Tick(dt, this); return; }
            Commands(); Footfall(dt);
            if (Guise != null) { ShapeAct(dt); if (Guise != null) { Motor(dt); if (Shaped) ShapeShow(dt); else if (Guise != null) { Animate(dt); Suit.Tick(dt, this); Guise.Show(dt); } HookLate(); Rest_(dt); return; } }
            Guns.Tick(dt); Blade.Tick(dt); Powers.Tick(dt); Motor(dt); Animate(dt); Suit.Tick(dt, this); Guns.Late(dt); Blade.Late(dt); HookLate(); Rest_(dt);
        }
        void Rest_(float dt)
        {
            if (Grounded && (safeTime += dt) > 1 && transform.position.y > World.Water+.5f) { safeTime = 0; if (Kit.Ground(transform.position, out _, .5f, 1.5f)) Safe = transform.position; } if (transform.position.y < World.Water-World.Deep || transform.position.y < -80) Splash();
        }
        void Splash() { Fx.Emit(Puff.Smoke, transform.position+Vector3.up*3, Vector3.up, .4f, 20, 7, 1.4f, 1.1f, new Color(.85f, .93f, .95f, .8f)); if (Winged) { Flying = true; Velocity = Vector3.up*16; transform.position = new Vector3(transform.position.x, World.Water+.3f, transform.position.z); Physics.SyncTransforms(); } else { Teleport(Safe, face); Hud.Note("Swimming is not part of the job"); } }

        void Commands()
        {
            if (Controls.Locked) return; SuitKey();
            if (Guise == null) { if (Controls.Down("overdrive")) { if (Form == Form.Suit) { if (Energy >= MaxEnergy*.6f) { Energy *= .4f; Change(Form.Overdrive); } else { Hud.Note("Overdrive needs 60% energy"); Sfx.Ui("ui_error"); } } else if (Form == Form.Overdrive) Change(Form.Suit); else if (Form == Form.Civilian) Hud.Note("Suit up first"); } if (Controls.Down("ascend")) { if (Form == Form.Ascended) Change(Form.Suit); else if (Form == Form.Civilian) Hud.Note("Suit up first"); else Change(Form.Ascended); } }
            if (Controls.Down("lock")) { Lock = Lock != null ? null : Combat.Seek(Cam.Position, Cam.Forward, 90, 28); if (Lock != null) Sfx.Ui("ui_click", .5f); } if (Lock != null && (!Lock.Alive || (Lock.Center-Center).sqrMagnitude > 14400)) Lock = Combat.Seek(Center, transform.forward, 60, 90); if (Controls.Down("heal") && Health < MaxHealth && Game.Profile.Remove("medgel")) { Heal(Catalog.Get("medgel").A); Sfx.Play("heal", Center); Fx.Shell(Center, .5f, 1.6f, .7f, Fx.Lime, Fx.Teal); }
            if (Controls.Down("emote") && Guise == null && Grounded && Speed < .5f) { emote = (emote+1)%Emotes.Length; Rig.Play(Emotes[emote], .25f); emoting = true; Guns.Holster(); }
        }
        public static readonly string[] Emotes = { "wave", "dance", "cheer", "salute" }; int emote = -1; bool emoting; bool Suits() => Game.Allow("suit");
        /// <summary>Moves the body without changing its speed, still blocked by the world.</summary>
        public void Shove(Vector3 d) { if (!Riding && !Dead) cc.Move(d); }
        public void Teleport(Vector3 p, float yaw) { face = yaw; Still(); cc.enabled = false; transform.SetPositionAndRotation(p, Quaternion.Euler(0, yaw, 0)); cc.enabled = true; Velocity = Vector3.zero; Cam.Yaw = yaw; Cam.Pitch = 6; Grounded = false; platform = null; Physics.SyncTransforms(); Cam.Snap(); if (Pet) Pet.Home(); }

        // ---- vehicles
        public bool Riding { get; private set; } Transform seat; public void Sit(Transform s, string pose, bool visible) { Unshape(true); Still(); Lock = null; Controls.Release(); Riding = true; seat = s; cc.enabled = false; Rig.Cancel(); Rig.Hold(null); Rig.AimWeight = 0; Rig.Feet = false; Rig.Lean = Rig.LeanForward = 0; Rig.Play(pose, .1f); Guns.Holster(); Guns.Show(visible); Suit.Fade(!visible); Suit.Stow(true); Suit.Thrust = 0; }
        public void Stand(Vector3 p, float yaw) { Riding = false; Suit.Fade(false); Suit.Stow(false); Guns.Show(true); Teleport(p, yaw); Rig.Play("idle", .1f); }
    }
}
