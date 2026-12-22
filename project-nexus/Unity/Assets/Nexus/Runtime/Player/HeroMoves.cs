using UnityEngine;

namespace Nexus
{
    /// <summary>Movement that came with V2: grapple line, mantling, crouch, recovery roll, turning in place, acceleration curves, footstep noise.</summary>
    public sealed partial class Hero
    {
        /// <summary>Speed factor from powers such as Kindle.</summary>
        public float Haste => Powers.Haste;
        public bool Crouched { get; private set; }
        /// <summary>-1 while the wall is on the left, 1 on the right, 0 without a wall run.</summary>
        public int WallSide => wallN == Vector3.zero || Grounded ? 0 : wallSide;
        public int WallJumps { get; private set; }
        public int Climbs { get; private set; }
        public int Rolls { get; private set; }
        public int Hooks { get; private set; }

        int wallSide;
        float climbLen = .42f, climbOut = 3, skidT, turnT;
        bool turning;

        /// <summary>Jump without a button, for combos.</summary>
        public void Leap(float up)
        {
            slide = 0;
            Velocity = new Vector3(Velocity.x*.3f, up, Velocity.z*.3f);
            Grounded = false;
            airTime = .1f;
            coyote = 0;
        }
        /// <summary>Instant step through space, already checked for walls.</summary>
        public void Blink(Vector3 by)
        {
            Unhook();
            slide = dash = 0;
            Velocity = Vector3.zero;
            cc.enabled = false;
            transform.position += by;
            cc.enabled = true;
            if (Kit.Flat(by).sqrMagnitude > .1f) face = Mathf.Atan2(by.x, by.z)*Mathf.Rad2Deg;
            Physics.SyncTransforms();
        }
        /// <summary>Block other actions for a moment.</summary>
        public void Occupy(float seconds) => Busy_(seconds);

        // ---- ground
        /// <summary>Quick off the mark, softer near top speed, hard braking against the direction of travel.</summary>
        Vector3 Accelerate(Vector3 v, Vector3 want, float mag, float dt)
        {
            float speed = v.magnitude;
            skidT -= dt;
            if (mag < .05f)
            {
                if (speed > 9.5f && skidT <= 0 && !Aiming) Skid();
                return Vector3.MoveTowards(v, Vector3.zero, Mathf.Lerp(26, 44, Mathf.InverseLerp(12, 3, speed))*dt);
            }
            bool against = speed > 3 && Vector3.Dot(v, want) < 0;
            if (against && speed > 9.5f && skidT <= 0) Skid();
            float rate = against ? 70 : Mathf.Lerp(58, 24, Mathf.InverseLerp(0, Mathf.Max(6, want.magnitude), speed));
            // Steering keeps the pace: turn the velocity first, then change its length.
            if (!against && speed > 2) v = Vector3.RotateTowards(v, want, Mathf.Lerp(11, 5.5f, Mathf.InverseLerp(4, 13, speed))*dt, 0);
            return Vector3.MoveTowards(v, want, rate*dt);
        }
        void Skid()
        {
            skidT = .7f;
            Rig.Do("skid", 1.15f);
            Sfx.Play("cloth", transform.position, .5f, .8f);
            Fx.Emit(Armored ? Puff.Spark : Puff.Dust, transform.position+transform.forward*.3f, transform.forward+Vector3.up*.4f, .3f, 8, 3.4f, Armored ? .04f : .35f, .5f, Armored ? Fx.Amber : new Color(.8f, .75f, .67f, .5f));
        }

        void Crouch(float dt, bool sprint)
        {
            bool want = Controls.Held("down") && !sprint && slide <= 0 && !Busy;
            if (Crouched && !want && Physics.SphereCast(transform.position+Vector3.up*.9f, .28f, Vector3.up, out _, .75f, L.Solid, QueryTriggerInteraction.Ignore)) want = true;
            Crouched = want && Speed < 6.4f;
        }
        /// <summary>The capsule is lower while crouching or sliding, so the hero fits under things.</summary>
        void Fit()
        {
            if (!Grounded) Crouched = false;
            float h = Low ? 1.2f : 1.8f;
            if (Mathf.Abs(cc.height-h) < .01f) return;
            cc.height = h;
            cc.center = Vector3.up*(h*.5f+.02f);
        }

        /// <summary>Vault something knee to chest high while running into it or jumping at it.</summary>
        bool Mantle(Vector3 wish, bool sprint)
        {
            if (Busy || Aiming || slide > 0 || wish.sqrMagnitude < .3f || !(sprint || buffer > 0)) return false;
            Vector3 p = transform.position, d = wish.normalized;
            float look = .55f+Speed*.05f;
            if (!Physics.Raycast(p+Vector3.up*.55f, d, out var w, look, L.Sight, QueryTriggerInteraction.Ignore) || Mathf.Abs(w.normal.y) > .3f) return false;
            Vector3 over = w.point-w.normal*.4f;
            if (!Physics.Raycast(new Vector3(over.x, p.y+1.7f, over.z), Vector3.down, out var top, 1.25f, L.Sight, QueryTriggerInteraction.Ignore) || top.normal.y < .7f) return false;
            if (Physics.CheckCapsule(top.point+Vector3.up*.5f, top.point+Vector3.up*1.5f, .28f, L.Sight, QueryTriggerInteraction.Ignore)) return false;
            climb = .001f;
            climbLen = .30f;
            climbOut = Mathf.Clamp(Speed, 4, 9);
            climbFrom = p;
            climbTo = top.point;
            Hold(top);
            face = Mathf.Atan2(-w.normal.x, -w.normal.z)*Mathf.Rad2Deg;
            buffer = 0;
            Climbs++;
            Rig.Play("mantle", .05f);
            Sfx.Play("cloth", Center);
            return true;
        }

        // ---- climbing onto things that move
        Transform held;
        Vector3 heldAt;
        void Hold(RaycastHit h)
        {
            held = h.collider.transform;
            heldAt = held.InverseTransformPoint(climbTo);
        }
        /// <summary>The ledge may be on a lift: move the whole climb along with it.</summary>
        void Carried()
        {
            if (!held) return;
            Vector3 d = held.TransformPoint(heldAt)-climbTo;
            climbTo += d;
            climbFrom += d;
        }
        float stuckT;
        Vector3 stuckAt;
        /// <summary>Falling without getting anywhere means the body is inside something. Set it on top.</summary>
        void Unstick(float dt)
        {
            Vector3 p = transform.position;
            bool stuck = !Grounded && !Flying && climb <= 0 && Velocity.y < -8 && Mathf.Abs(p.y-stuckAt.y) < .5f*dt;
            stuckT = stuck ? stuckT+dt : 0;
            stuckAt = p;
            if (stuckT < .3f) return;
            stuckT = 0;
            Velocity = Vector3.zero;
            if (!Kit.Ground(p, out var h, 2.4f, .5f)) return;
            cc.enabled = false;
            transform.position = h.point+Vector3.up*.05f;
            cc.enabled = true;
        }

        /// <summary>A hard landing while running turns into a roll that keeps the speed and takes most of the damage out of the fall.</summary>
        bool Recover(RaycastHit h, float v)
        {
            if (v < 14 || Speed < 3.5f || v > 60 || Controls.Move.sqrMagnitude < .2f) return false;
            Rolls++;
            Vector3 d = Kit.Flat(Velocity).normalized;
            Velocity = d*Mathf.Max(Speed, Armored ? 10 : 7.5f);
            Rig.Do("land_roll", 1.15f);
            Sfx.Play(v > 20 ? "land_heavy" : "land_soft", h.point, .7f, 1.1f);
            Cam.Punch(.7f);
            Fx.Emit(Puff.Dust, h.point, Vector3.up, .8f, 6, 2.4f, .4f, .7f, new Color(.8f, .75f, .67f, .5f));
            if (!Armored && v > 26) Take(new Hit { Damage = (v-26)*2.5f, Dir = Vector3.up, Kind = Element.Impact });
            return true;
        }

        /// <summary>While standing and aiming the feet stay put until the body is twisted too far, then they step round.</summary>
        float TurnInPlace(bool aim)
        {
            float d = Mathf.DeltaAngle(face, Cam.Yaw);
            bool still = aim && Grounded && Speed < .4f && !Blade.Swinging && !Blade.Blocking;
            if (!still)
            {
                turning = false;
                return Cam.Yaw;
            }
            if (!turning && Mathf.Abs(d) > 48)
            {
                turning = true;
                if (!Rig.Acting) Rig.Do(d > 0 ? "turn_r" : "turn_l", 1.3f);
            }
            if (turning && Mathf.Abs(d) < 5) turning = false;
            return turning ? Cam.Yaw : face;
        }

        /// <summary>Clip for a blow from this direction.</summary>
        string Reel(Vector3 dir)
        {
            Vector3 l = Quaternion.Inverse(transform.rotation)*dir;
            if (Mathf.Abs(l.x) > Mathf.Abs(l.z)) return l.x < 0 ? "reel_right" : "reel_left";
            return l.z < 0 ? "reel_front" : "reel_back";
        }

        float stepNoise;
        void Footfall(float dt)
        {
            if (Controls.Down("shoulder")) Cam.Shoulder = -Cam.Shoulder;
            if ((stepNoise -= dt) > 0) return;
            stepNoise = .4f;
            float r = Grounded ? Senses.Steps(Speed, Low, Armored) : Flying ? 12 : 0;
            if (r > 0) Foe.MakeNoise(transform.position, r);
        }

        // ---- grapple line
        const float Reach = 34;
        Transform hookOn;
        Vector3 hookLocal, hookN;
        Foe hookFoe;
        float hookT = -1, hookWait, hookStuck;
        MeshRenderer line;
        bool hookPulls;

        public bool Hooked => hookT >= 0;
        public float HookReach => Reach*(Game.Profile.Has("t_line") ? 1.6f : 1);
        Vector3 HookPoint => hookFoe && hookFoe.Alive ? hookFoe.Center : hookOn ? hookOn.TransformPoint(hookLocal) : hookLocal;

        /// <summary>Shoot the line. Light enemies are pulled in, everything else pulls the hero.</summary>
        bool Hook(float dt)
        {
            hookWait -= dt;
            if (!Controls.Down("grapple") || Busy || hookWait > 0 || !Rules.Now.Grapple || Dead) return false;
            if (Energy < 6)
            {
                Hud.Note(Loc.T("Energy low"));
                return false;
            }
            if (!Target(out var at, out var on, out var foe))
            {
                hookWait = .3f;
                Sfx.Ui("ui_error", .5f);
                return false;
            }
            Energy -= 6;
            Hooks++;
            hookT = 0;
            hookStuck = 0;
            hookFoe = foe;
            hookOn = on;
            hookLocal = on ? on.InverseTransformPoint(at) : at;
            hookPulls = foe && foe.Weight < 2.2f;
            slide = dash = 0;
            slamming = false;
            Flying = boosting = false;
            Rig.Do("grapple_fire", 1.5f, true);
            Sfx.Play("servo", Center, .8f, 1.5f);
            Sfx.Play("shot_vesper", Center, .35f, 1.6f);
            face = Mathf.Atan2(at.x-Center.x, at.z-Center.z)*Mathf.Rad2Deg;
            return false;
        }

        bool Target(out Vector3 at, out Transform on, out Foe foe)
        {
            on = null;
            at = default;
            foe = Combat.Seek(Center, Cam.Forward, HookReach, 5) as Foe;
            if (foe)
            {
                at = foe.Center;
                return true;
            }
            Vector3 o = Cam.Position, d = Cam.Forward;
            o += d*Mathf.Max(0, Vector3.Dot(Center-o, d)+.4f);
            if (!Physics.SphereCast(o, .3f, d, out var h, HookReach, L.Solid, QueryTriggerInteraction.Ignore)) return false;
            if ((h.point-Center).magnitude < 4) return false;
            at = h.point;
            hookN = h.normal;
            // Aim for the edge of a roof if it is close above the point that was hit.
            if (Mathf.Abs(h.normal.y) < .4f && Physics.Raycast(h.point-h.normal*.5f+Vector3.up*4, Vector3.down, out var top, 4, L.Solid, QueryTriggerInteraction.Ignore) && top.normal.y > .7f)
                at = new Vector3(h.point.x, top.point.y+.1f, h.point.z);
            var body = h.collider.attachedRigidbody;
            if (body || h.collider.GetComponentInParent<Mover>()) on = h.collider.transform;
            return true;
        }

        void Swing(float dt, Vector3 wish)
        {
            hookT += dt;
            if (hookT < .11f)
            {
                Sweep(Velocity*dt*.6f, false);
                return;
            }
            if (hookPulls)
            {
                HaulIn(dt);
                return;
            }
            Rig.Play("grapple_pull", .1f);
            Vector3 d = HookPoint-Center;
            float m = d.magnitude, top = (Armored ? 34 : 25)*(Game.Profile.Has("t_line") ? 1.25f : 1);
            Vector3 want = d/Mathf.Max(m, .1f)*top+wish*5;
            Velocity = Vector3.MoveTowards(Velocity, want, 95*dt);
            Vector3 before = transform.position;
            Sweep(Velocity*dt, false);
            Grounded = false;
            fallSpeed = 0;
            hookStuck = (transform.position-before).magnitude < Velocity.magnitude*dt*.3f ? hookStuck+dt : 0;
            bool jump = Controls.Down("jump"), foe = hookFoe && hookFoe.Alive;
            if (m > (foe ? hookFoe.Radius+1.6f : 1.7f) && !jump && hookStuck < .18f && hookT < 3) return;
            if (foe && m < hookFoe.Radius+3) Kick();
            else Let(jump);
        }
        /// <summary>Leave the line with momentum: over the edge at the end, higher with a jump.</summary>
        void Let(bool jump)
        {
            Vector3 f = Kit.Flat(HookPoint-Center);
            Unhook();
            Vector3 flat = Kit.Flat(Velocity)*.55f;
            if (flat.magnitude < 5 && f.sqrMagnitude > .1f) flat = f.normalized*5;
            Velocity = flat+Vector3.up*(jump ? 13 : 9);
            airTime = .1f;
            jumps = 1;
            dashes = Mathf.Max(dashes, 1);
            Rig.Do("air_roll", 1.15f);
        }
        void Kick()
        {
            var f = hookFoe;
            Vector3 d = (f.Center-Center).normalized;
            Unhook();
            Rig.Do("guard_kick", 1.3f);
            f.Take(new Hit { Damage = 45*Power, Stagger = 70, Push = 10, Heavy = true, GuardBreak = true, Kind = Element.Impact, FromHero = true, Dir = d, Normal = -d, Point = f.Center-d*f.Radius });
            Guns.Hit(f, false);
            Cam.Quake(Center, .3f, 14);
            Sfx.Play("hammer_slam", f.Center, .6f, 1.3f);
            Velocity = -d*4+Vector3.up*9;
            airTime = .1f;
            jumps = 1;
        }
        /// <summary>Reel a light enemy in, off its feet.</summary>
        void HaulIn(float dt)
        {
            if (!hookFoe || !hookFoe.Alive || hookT > 1.4f)
            {
                Unhook();
                return;
            }
            Vector3 d = Center+transform.forward*1.4f-hookFoe.Center;
            hookFoe.Hang();
            hookFoe.Pull(d.normalized*130*dt);
            Sweep((Grounded ? Vector3.down*2 : Velocity)*dt, Grounded);
            if (!Grounded) Velocity.y -= 12*dt;
            if (d.magnitude > 1.8f) return;
            hookFoe.Take(new Hit { Damage = 12*Power, Stagger = 90, Kind = Element.Impact, FromHero = true, Dir = -d.normalized, Point = hookFoe.Center });
            Unhook();
        }
        void Unhook()
        {
            if (hookT < 0) return;
            hookT = -1;
            hookWait = .5f;
            hookFoe = null;
            hookOn = null;
            if (line) line.enabled = false;
        }

        /// <summary>Draw the line after the hand has been animated.</summary>
        void HookLate()
        {
            if (hookT < 0) return;
            if (!line)
            {
                line = Fx.Surface(transform, Fx.Cross, 5, Fx.White, Fx.Teal, new Vector4(4, 0, 0, 0), .02f);
                line.name = "grapple line";
            }
            line.enabled = true;
            Vector3 a = Rig.HandL.position, b = HookPoint;
            b = Vector3.Lerp(a, b, Mathf.Clamp01(hookT/.1f));
            Vector3 d = b-a;
            if (d.sqrMagnitude < .01f) return;
            line.transform.position = a;
            line.transform.rotation = Quaternion.LookRotation(d);
            line.transform.localScale = new Vector3(.07f, .07f, d.magnitude);
        }
    }
}
