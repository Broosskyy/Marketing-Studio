using UnityEngine;

namespace Nexus
{
    /// <summary>What the body shows: which clip plays, where it faces, how it leans. Reads the state of HeroMotor, changes only the facing.</summary>
    public sealed partial class Hero
    {
        /// <summary>Speed of the turn, and what is left between the shown heading and `face` after something has set `face` in one go (climbing, grapple, blink).</summary>
        float faceV, faceWas, swivel, swivelV;
        /// <summary>Fall speed of the last frame in the air, smoothed flight speed, its change along the body.</summary>
        float airVy, soar, surge;
        Vector3 localWas;
        bool stood = true, flew, braking, stepRound, dodging;
        RaycastHit below;

        void Animate(float dt)
        {
            var r = Rig;
            r.Wear(Body.Gait);
            Vector3 v = Kit.Flat(Velocity);
            bool gun = Guns.Drawn, aim = Aiming || Guns.Firing;

            // ---- heading: the body turns with the speed its weight allows, never in one frame
            float jump = Mathf.DeltaAngle(faceWas, face);
            if (Mathf.Abs(jump) > 12) swivel = Mathf.Clamp(Mathf.DeltaAngle(0, swivel-jump), -170, 170);
            float to = Heading(v, aim), stoodAt = face+swivel;
            face = Rig.Turn(face, to, ref faceV, r.Gait, dt, Flying ? .55f : aim || Blade.Swinging ? 1.35f : 1);
            faceWas = face;
            swivel = Mathf.Abs(swivel) < .1f ? 0 : Rig.Turn(swivel, 0, ref swivelV, r.Gait, dt, 1.2f);
            // Both turns together: each keeps to the weight of the body, their sum went over 720 degrees per second.
            float turned = Mathf.DeltaAngle(stoodAt, face+swivel), most = 680*dt;
            if (Mathf.Abs(turned) > most) swivel -= turned-Mathf.Sign(turned)*most;
            transform.rotation = Quaternion.Euler(0, face+swivel, 0);
            Vector3 local = Quaternion.Inverse(transform.rotation)*Velocity;
            r.LocalVelocity = local;
            Suit.Fold = Flying && Velocity.magnitude > 8 ? 0 : Flying ? .25f : 1;
            r.Close = true;
            r.Feet = Grounded && !Flying && climb <= 0 && !Showroom.Inside;
            bool near = !Grounded && Velocity.y < -1.5f && Physics.Raycast(transform.position+Vector3.up*.3f, Vector3.down, out below, .3f-Velocity.y*.20f, L.Solid, QueryTriggerInteraction.Ignore);
            r.Floor = near ? below.point.y : float.NegativeInfinity;

            if (Flying) Soar(r, local, aim, dt);
            else
            {
                Suit.Thrust = !Grounded && Armored && Velocity.y > 2 ? .6f : 0;
                r.LeanForward = Kit.Damp(r.LeanForward, 0, 10, dt);
                r.Lean = Kit.Damp(r.Lean, wallN != Vector3.zero ? Vector3.Dot(wallN, transform.right)*-16 : 0, 9, dt);
                Bank = Kit.Damp(Bank, 0, 6, dt);
                soar = 0;
                braking = false;
                if (Grounded && !stood) r.Impact(-airVy);
                if (climb > 0 || Hooked) { }
                else if (slide > 0) r.Play("slide", .14f);
                else if (Grounded) Ground(r, local, aim);
                else if (wallN == Vector3.zero) Airborne(r, near);
            }
            Dodge(r);
            stood = Grounded || climb > 0;
            flew = Flying;
            if (!Grounded) airVy = Velocity.y;
            localWas = local;

            // ---- upper body
            string hold = Blade.Stance != null ? Blade.Stance : Blade.Swinging || Busy || climb > 0 || Guns.Inspecting ? null : aim ? Guns.AimClip : gun && Grounded && Speed < 7 ? "ready" : null;
            r.Hold(hold, 1, aim ? .08f : hold == null ? .34f : .2f);
            float yaw = Mathf.DeltaAngle(face+swivel, Cam.Yaw);
            r.Aim = new Vector2(aim ? yaw : 0, -Cam.Pitch);
            r.AimWeight = Kit.Damp(r.AimWeight, aim ? 1 : 0, 14, dt);
            // Eyes and head go first: into a turn, and while standing after the view.
            bool idle = Grounded && Speed < .3f && !aim && !Blade.Swinging && !emoting && Pose == null && !Busy;
            r.Look = aim || Cam.Orbit ? 0 : idle ? Mathf.Abs(yaw) < 110 ? Mathf.Clamp(yaw, -62, 62)*.6f : 0 : Mathf.DeltaAngle(face+swivel, to)*.8f;
            // The hand lets go softly: it keeps its last hold until it has left it.
            if (Guns.Support) r.LeftHand = Guns.Support;
            else if (r.LeftHandWeight < .03f) r.LeftHand = null;
            r.LeftHandWeight = Kit.Damp(r.LeftHandWeight, Guns.Support && hold != null && hold != "block" && !Guns.Reloading && !Guns.Inspecting && !Blade.Swinging ? 1 : 0, 12, dt);
            r.Tick(dt);
        }

        /// <summary>The dash of a suit goes where the stick points while the body may look somewhere else: then it is thrown sideways or backwards. The roll of a person always goes ahead (see Heading).</summary>
        void Dodge(Rig r)
        {
            bool now = dash > 0;
            if (now && !dodging && Armored)
            {
                Vector3 d = Quaternion.Inverse(transform.rotation)*dashDir;
                float a = Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg;
                if (Mathf.Abs(a) > 45) r.Do(Mathf.Abs(a) > 135 ? "dash_b" : a > 0 ? "dash_r" : "dash_l", 1.2f);
            }
            dodging = now;
        }

        float Heading(Vector3 v, bool aim)
        {
            if (dash > 0 && !Armored) return Mathf.Atan2(dashDir.x, dashDir.z)*Mathf.Rad2Deg;
            if (dash > 0) return face;
            if (Blade.Swinging && Blade.Dir.HasValue) return Blade.Dir.Value;
            if (aim || Blade.Blocking) return Round(aim);
            stepRound = false;
            if (climb <= 0 && v.magnitude > .6f && !Blade.Swinging) return Mathf.Atan2(v.x, v.z)*Mathf.Rad2Deg;
            if (Flying && v.magnitude < 3 && Pose == null && !Cam.Orbit) return Cam.Yaw;
            return face;
        }
        /// <summary>While standing and aiming the feet stay put until the body is twisted too far, then they step round (see Stand in RigFeet.cs).</summary>
        float Round(bool aim)
        {
            if (!aim || !Grounded || Speed > .4f || Blade.Swinging || Blade.Blocking) { stepRound = false; return Cam.Yaw; }
            float d = Mathf.Abs(Mathf.DeltaAngle(face, Cam.Yaw));
            if (d > 48) stepRound = true;
            else if (d < 5) stepRound = false;
            return stepRound ? Cam.Yaw : face;
        }

        void Ground(Rig r, Vector3 local, bool aim)
        {
            if (Crouched)
            {
                if (Speed > .4f) r.Go(local, aim, true);
                else r.Play("crouch", .25f);
            }
            else if (Pose != null) r.Play(Pose, .2f);
            else if (emoting)
            {
                if ((r.Base == "wave" || r.Base == "salute") && !AnimBank.Get(r.Base).loop && Time.time%8 < Time.deltaTime) emoting = false;
            }
            else if (Speed > .3f) r.Go(local, aim || Blade.Blocking);
            else r.Play(r.Gait.Idle, .3f);
        }

        /// <summary>Rising, turning point, falling, reaching for the ground: by the vertical speed, not by a clock.</summary>
        void Airborne(Rig r, bool near)
        {
            if (Hooked || airTime < .14f && r.Base == "jump") return;
            float vy = Velocity.y;
            if (near) r.Play("air_reach", .16f);
            else if (vy > 2.6f) r.Play(Speed > 4.5f ? "air_leap" : "air_up", .2f);
            else if (vy > -4) { if (r.Base != "air_leap" || vy < -1) r.Play("air_top", .28f); }
            else r.Play(vy < -19 ? "fall" : "air_down", .3f);
        }

        /// <summary>Flight is one movement from hovering to boost: the pose follows the smoothed speed, the body tips into the way and against a stop.</summary>
        void Soar(Rig r, Vector3 local, bool aim, float dt)
        {
            var g = r.Gait;
            float sp = Velocity.magnitude;
            if (!flew)
            {
                soar = Mathf.Min(sp, 6);
                localWas = local;
                if (airVy <= 0 && stood) r.Do("takeoff", 1, false, .3f);
            }
            soar = Kit.Damp(soar, aim ? Mathf.Min(sp, 5) : sp, g.Glide, dt);
            surge = Kit.Damp(surge, Mathf.Clamp((local.z-localWas.z)/Mathf.Max(dt, .001f), -60, 60), 7, dt);
            string still = Form == Form.Ascended ? "ascend_idle" : "hover";
            bool dive = boosting && Velocity.normalized.y < -.75f;
            if (dive) r.Play("dive", .4f);
            else if (soar < 20.5f) r.Between(still, "fly", Kit.Ease(Mathf.InverseLerp(5, 17, soar)), .35f);
            else r.Between("fly", "fly_boost", Kit.Ease(Mathf.InverseLerp(23, 44, soar)), .35f);
            if (soar > 13 && surge < -22 && !aim && !braking) { braking = true; r.Do("fly_brake", 1, false, .4f); }
            if (soar < 5 || surge > 0) braking = false;
            float slow = 1-Mathf.InverseLerp(5, 17, soar), climbA = sp > 6 ? Mathf.Asin(Mathf.Clamp(Velocity.normalized.y, -1, 1))*Mathf.Rad2Deg : 0;
            float pitch = dive ? 0 : -climbA*.8f*Mathf.InverseLerp(6, 24, sp)+Mathf.Clamp(local.z*1.7f, -16, 20)*slow*g.Tip+Mathf.Clamp(surge*.42f, -20, 12)*g.Tip;
            r.LeanForward = Kit.Damp(r.LeanForward, pitch, g.Glide*1.6f, dt);
            r.Lean = Kit.Damp(r.Lean, Bank*g.Tip+Mathf.Clamp(local.x*1.6f, -18, 18)*slow, g.Glide*1.8f, dt);
            Suit.Thrust = boosting ? 1 : .35f+sp/60;
        }
    }
}
