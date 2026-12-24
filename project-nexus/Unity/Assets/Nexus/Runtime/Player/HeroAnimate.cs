using UnityEngine;

namespace Nexus
{
    /// <summary>What the body shows: which clip plays, where it faces, how it leans. Reads the state of HeroMotor, changes only the facing.</summary>
    public sealed partial class Hero
    {
        void Animate(float dt)
        {
            Vector3 v = Kit.Flat(Velocity); var r = Rig; bool gun = Guns.Drawn, aim = Aiming || Guns.Firing; Vector3 local = Quaternion.Inverse(Quaternion.Euler(0, face, 0))*Velocity; float to = face; if (aim || Blade.Blocking) to = TurnInPlace(aim); else if (climb <= 0 && v.magnitude > .6f && !Blade.Swinging) to = Mathf.Atan2(v.x, v.z)*Mathf.Rad2Deg; else if (Flying && v.magnitude < 3 && Pose == null && !Cam.Orbit) to = Cam.Yaw; if (Blade.Swinging && Blade.Dir.HasValue) to = Blade.Dir.Value;
            float old = face; face = Mathf.LerpAngle(face, to, 1-Mathf.Exp(-(aim ? 18 : Flying ? 6 : 13)*dt)); transform.rotation = Quaternion.Euler(0, face, 0); float turn = Mathf.DeltaAngle(old, face)/Mathf.Max(dt, .001f); r.LocalVelocity = local; Suit.Fold = Flying && Velocity.magnitude > 8 ? 0 : Flying ? .25f : 1;
            if (Flying)
            {
                Vector3 d = Cam.Forward; float sp = Velocity.magnitude; string clip = boosting ? (Velocity.normalized.y < -.75f ? "dive" : "fly_boost") : sp > 9 && !aim ? "fly" : Form == Form.Ascended ? "ascend_idle" : "hover"; if (r.Base != clip) { if ((r.Base == "fly" || r.Base == "fly_boost") && (clip == "hover" || clip == "ascend_idle") && !aim) r.Do("fly_brake", 1, false, .3f); r.Play(clip, .32f); } float climbA = sp > 6 ? Mathf.Asin(Mathf.Clamp(Velocity.normalized.y, -1, 1))*Mathf.Rad2Deg : 0; r.Lean = Bank; r.LeanForward = clip == "dive" ? 0 : -climbA*.8f*Mathf.InverseLerp(6, 24, sp); Suit.Thrust = boosting ? 1 : .35f+sp/60; r.Feet = false;
            }
            else
            {
                Suit.Thrust = !Grounded && Armored && Velocity.y > 2 ? .6f : 0; r.LeanForward = Kit.Damp(r.LeanForward, 0, 10, dt); r.Lean = Kit.Damp(r.Lean, wallN != Vector3.zero ? Vector3.Dot(wallN, transform.right)*-16 : Grounded ? Mathf.Clamp(turn*.045f, -14, 14)*Mathf.InverseLerp(3, 9, Speed) : 0, 9, dt); Bank = Kit.Damp(Bank, 0, 6, dt);
                if (climb > 0 || Hooked) { } else if (slide > 0) r.Play("slide", .1f); else if (Crouched && Grounded) r.Play(Speed > .4f ? "crouch_walk" : "crouch", .18f); else if (Grounded) { if (Pose != null) r.Play(Pose, .2f); else if (emoting) { if (r.Base == "wave" || r.Base == "salute") { if (!AnimBank.Get(r.Base).loop && Time.time%8 < dt) emoting = false; } } else if (Speed > .3f) r.Move(Speed*(aim ? .8f : 1), aim && local.z < -.6f); else r.Play(Armored && !gun ? "idle_hero" : "idle", .22f); } else if (wallN == Vector3.zero && airTime > .32f && !Hooked && r.Base != "fall") r.Play("fall", .25f); r.Feet = Grounded && Speed < 1.5f && climb <= 0 && !emoting && !Busy;
            }
            string hold = Blade.Stance != null ? Blade.Stance : Blade.Swinging || Busy || climb > 0 || Guns.Inspecting ? null : aim ? Guns.AimClip : gun && Grounded && Speed < 7 ? "ready" : null; r.Hold(hold, 1, aim ? .08f : .2f); float yaw = Mathf.DeltaAngle(face, Cam.Yaw); r.Aim = new Vector2(aim ? yaw : Mathf.Clamp(yaw, -50, 50)*.0f, -Cam.Pitch); r.AimWeight = Kit.Damp(r.AimWeight, aim ? 1 : 0, 14, dt); r.LeftHand = Guns.Support; r.LeftHandWeight = Kit.Damp(r.LeftHandWeight, Guns.Support && hold != null && hold != "block" && !Guns.Reloading && !Guns.Inspecting && !Blade.Swinging ? 1 : 0, 12, dt); r.Tick(dt);
        }
    }
}
