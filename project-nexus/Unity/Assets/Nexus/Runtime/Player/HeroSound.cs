using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// What the hero sounds like. Steps come from the foot events of the clips; everything else is read from the state of the movement once per frame,
    /// so that no sound can start without its motion and none can stay behind: every loop here has one place that sets its loudness, also when the hero is
    /// beaten, sits in a car or hangs on the line.
    /// </summary>
    public sealed partial class Hero
    {
        AudioSource skim, reel, cable;
        string skimName;
        bool wasGround = true, wasHook, wasClimb, wasDrawn, wasAim, wasLow, wasBoost, wasDash, broke;
        int wasForm, wasAmmo, wasWall;
        string wasGun;
        float fell, pumpT = -1, rustleT, wasYaw, brakeT, wasShield, stepT = -9, pullT = -1;
        char stepFoot;
        public VoiceDef Voice => Body.Voice;

        /// <summary>
        /// The movement code asks for general sounds ("cloth", "land_soft"); which one it is depends on the body that wears them. Called by Sfx for
        /// sounds at the hero's place, returns the name to play.
        /// </summary>
        public string Speaks(string name, ref float vol, ref float pitch)
        {
            var v = Voice;
            switch (name)
            {
                case "cloth": vol *= v.RustleVolume/.3f; return v.Rustle ?? name;
                case "land_soft": pitch *= v.LandPitch; return v.Land ?? name;
                case "land_heavy": pitch *= v.LandPitch; return v.LandHeavy ?? name;
                case "dash": pitch *= v.DashPitch; return v.Dash ?? name;
                case "casing":
                    if (dropping) return name;
                    // It leaves the gun now and is heard when it reaches the ground.
                    for (int i = 0; i < shells.Length; i++) if (shells[i] <= 0) { shells[i] = Kit.R(.34f, .46f); break; }
                    return null;
                case "weapon_swap": return wasDrawn ? name : "draw_gun";
                default: return name;
            }
        }

        readonly float[] shells = new float[6];
        bool dropping;
        void Shells(float dt)
        {
            for (int i = 0; i < shells.Length; i++)
            {
                if (shells[i] <= 0 || (shells[i] -= dt) > 0 || Flying) continue;
                var f = Foley.Below(transform.position+Vector3.up*.2f);
                bool soft = f == Floor.Grass || f == Floor.Soil || f == Floor.Sand || f == Floor.Snow || f == Floor.Water || f == Floor.Cloth;
                dropping = true;
                if (!soft) Sfx.Play("casing", transform.position+transform.right*.8f, f == Floor.Metal || f == Floor.Grate ? .3f : .22f, f == Floor.Wood ? .85f : 1, 3, .05f);
                dropping = false;
            }
        }

        // ---- changes of form: the rise starts with the motion, the burst comes with the event of the clip and cuts the rise off
        AudioSource rise;
        AudioClip rising;
        void Rise(string name)
        {
            rise = Sfx.Play(name, Center, 1, 1, 9);
            rising = rise ? rise.clip : null;
        }
        void Burst()
        {
            if (rise && rise.clip == rising && rise.isPlaying && Form != Form.Suit) rise.Stop();
            rise = null;
            Sfx.Play(Form == Form.Overdrive ? "form_burst_over" : Form == Form.Ascended ? "form_burst_sun" : "suit_ignite", Center, 1, 1, 10);
        }

        /// <summary>A foot touches down. Two blended clips may both report the same foot; that is one step.</summary>
        void Step(string foot)
        {
            float t = Time.time;
            char side = foot[5];      // step_r, soft_l: running and sneaking feet are the same feet
            if (t < stepT) stepT = -9;
            if (t-stepT < (side == stepFoot ? .16f : .06f)) return;
            stepT = t;
            stepFoot = side;
            Vector3 p = side == 'r' ? Rig.FootR.position : Rig.FootL.position;
            Floor f;
            if (Grounded) f = Foley.Below(p+Vector3.up*.2f);
            else if (WallSide != 0) f = Physics.Raycast(Center, -wallN, out var w, 1.4f, L.Sight, QueryTriggerInteraction.Ignore) ? Foley.On(w) : Floor.Stone;
            else return;
            Steps++;
            Foley.Step(Voice, p, f, Mathf.Max(Speed, WallSide != 0 ? 7 : 0), Crouched);
            if (Speed > 6.5f && (Steps & 1) == 0) Sfx.Play("cloth", Center, .22f, 1, 3, .1f);
            if (f == Floor.Water) Fx.Emit(Puff.Smoke, p, Vector3.up, .5f, 2, 1.8f, .16f, .4f, new Color(.85f, .93f, .95f, .5f));
            else if (Look.Wet > .4f) Fx.Emit(Puff.Spark, p, Vector3.up, .5f, 3, 1.4f, .02f, .25f, new Color(.7f, .8f, .9f));
            if (Speed > 8) Fx.Emit(Puff.Dust, p, -transform.forward+Vector3.up, .4f, 1, 1, .3f, .7f, new Color(.8f, .75f, .67f, .4f));
        }
        /// <summary>Steps heard so far, for tests.</summary>
        public int Steps { get; private set; }

        /// <summary>A loop follows its target loudness and is stopped when it is silent, so that it takes no voice.</summary>
        void Drive(AudioSource s, float want, float dt, float rate = 6)
        {
            if (!s) return;
            s.volume = Mathf.MoveTowards(s.volume, want*Sfx.Effects, dt*rate);
            if (s.volume <= .001f) { if (s.isPlaying) s.Pause(); }
            else if (!s.isPlaying) s.UnPause();
        }

        /// <summary>Runs before anything else in Update, also for a hero who is beaten or sits somewhere.</summary>
        void Sound(float dt)
        {
            var v = Voice;
            bool able = !Dead && !Riding;
            Shells(dt);
            // ---- wind: Motor sets it only on the way to its end, all other states are here
            if (wind && (!able || climb > 0 || Hooked || dash > 0))
                wind.volume = Mathf.MoveTowards(wind.volume, able && climb <= 0 ? Mathf.InverseLerp(14, 70, Velocity.magnitude)*.55f*Sfx.Effects : 0, dt*2);

            // ---- slide
            bool slides = able && slide > 0 && Grounded;
            if (slides && (!skim || skimName != v.Slide))
            {
                if (skim) Destroy(skim.gameObject);
                skim = Sfx.Loop(skimName = v.Slide, transform, 4);
            }
            Drive(skim, slides ? Mathf.InverseLerp(2, 14, Speed)*.7f*Sfx.Gain(v.Slide) : 0, dt, 9);

            // ---- grapple
            bool hook = able && Hooked;
            if (hook && !wasHook) cable = cable ? cable : Sfx.Loop("grapple_loop", transform, 4);
            if (hook && hookT > .11f && hookT-dt <= .11f) Sfx.Play("grapple_hit", HookPoint, .8f, 1, 9);
            Drive(cable, hook && hookT > .11f ? .5f : 0, dt, 9);
            if (cable) cable.pitch = .8f+Mathf.InverseLerp(5, 34, Velocity.magnitude)*.5f;
            wasHook = hook;
            if (!able) { wasGround = true; fell = 0; wasClimb = wasDrawn = wasAim = wasBoost = false; pumpT = pullT = -1; wasShield = Shield; return; }

            // ---- landing: the floor answers under the sound of the body
            if (!Grounded) fell = Flying || Hooked ? 0 : Mathf.Max(fell, -Velocity.y);
            else if (!wasGround)
            {
                if (fell > 2.5f)
                {
                    float k = Footing.Fall(v, fell);
                    var f = Foley.Below(transform.position+Vector3.up*.2f);
                    Sfx.Play(Footing.Sound(f), transform.position, Mathf.Lerp(.35f, 1, k), v.GroundPitch*Mathf.Lerp(1, .85f, k), 4, .02f);
                    if (fell < 5 && v.Step != null) Sfx.Play(v.Step, transform.position, .4f, v.StepPitch, 3, .02f);
                    if (k > .5f && v.Effort != null) Sfx.Play(v.Effort, Center, .6f, .92f, 3);
                    stepT = Time.time;      // the feet are down, the landing clip needs no step of its own
                }
                fell = 0;
            }

            // ---- climbing
            bool climbs = climb > 0;
            if (climbs && !wasClimb) { Sfx.Play("climb_grab", Rig.HandR.position, .8f, 1, 3); pullT = .12f; }
            if (pullT >= 0 && (pullT -= dt) < 0 && climbs) { Sfx.Play("climb_pull", Center, .7f, v.GroundPitch, 3); if (v.Effort != null) Sfx.Play(v.Effort, Center, .7f, 1, 3); }
            if (!climbs && wasClimb) Foley.Step(v, transform.position, Foley.Below(transform.position+Vector3.up*.2f), 4, false);
            wasClimb = climbs;

            // ---- wall
            if (WallSide != 0 && wasWall == 0) Foley.Step(v, transform.position, Floor.Stone, 7, false);
            wasWall = WallSide;

            // ---- flight: letting go of the boost at speed pushes against the air
            brakeT -= dt;
            if (Flying && wasBoost && !boosting && Velocity.magnitude > 30 && brakeT <= 0) { brakeT = .8f; Sfx.Play("flight_brake", Center, .7f, v.DashPitch, 5); }
            wasBoost = Flying && boosting;

            // ---- body: crouching, raising the weapon, turning on the spot
            rustleT -= dt;
            float turn = Mathf.Abs(Mathf.DeltaAngle(wasYaw, face))/Mathf.Max(dt, .001f);
            bool low = Low;
            if (rustleT <= 0 && (low != wasLow || Aiming != wasAim || turn > 420 && Speed < 3 && Grounded))
            {
                rustleT = .28f;
                Sfx.Play("cloth", Center, .6f, 1, 3);
                if (v.Servo != null && !Flying) Sfx.Play(v.Servo, Center, .3f, v.ServoPitch*(low ? .85f : 1.1f), 3, .25f);
            }
            wasLow = low;
            wasAim = Aiming;
            wasYaw = face;

            // ---- weapon in the hand
            bool drawn = Guns.Drawn;
            if (!drawn && wasDrawn) Sfx.Play("stow_gun", Center, .6f, 1, 3);
            string gun = Guns.ItemId;
            if (drawn && wasDrawn && gun == wasGun && Guns.Ammo < wasAmmo && Guns.Def != null && Gunplay.Class(Guns.Def) == GunClass.Shotgun) pumpT = .24f;
            if (pumpT >= 0 && (pumpT -= dt) < 0 && drawn && !Guns.Reloading) Sfx.Play("pump_rack", Center, .8f, 1, 3);
            wasDrawn = drawn;
            wasGun = gun;
            wasAmmo = Guns.Ammo;

            // ---- shield: gone and back
            if (Armored && MaxShield > 0 && wasForm == (int)Form)
            {
                if (Shield <= 0 && wasShield > 0) { broke = true; Sfx.Play("shield_break", Center, .9f); Fx.Shards(Center+transform.forward*.4f, Vector3.up, .7f); }
                else if (broke && Shield >= MaxShield*.98f) { broke = false; Sfx.Play("shield_back", Center, .7f); Fx.Cells(Center+transform.forward*.45f, transform.forward, 1.1f); }
            }
            if (!Armored) broke = false;
            wasShield = Shield;
            wasForm = (int)Form;
            wasGround = Grounded;
        }
    }
}
