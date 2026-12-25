using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Movement: run, sprint, slide, double jump, dash, wall run, ledge climb, hover, flight with boost, dive and hero landing. All numbers come from the body that
    /// is worn (Body.Move), the arithmetic from Locomotion, so the way is the same at every frame rate. What a button does happens in the frame it is pressed in.
    /// </summary>
    public sealed partial class Hero
    {
        CharacterController cc;
        public Vector3 Velocity;
        public bool Grounded { get; private set; }
        public bool Flying { get; private set; }
        /// <summary>Not while knocked out or in a vehicle, whatever the button says.</summary>
        public bool Aiming => aims && !Dead && !Riding;
        public float Bank { get; private set; }
        public float Speed => Kit.Flat(Velocity).magnitude;
        public bool Low => slide > 0 || Crouched;
        public bool Sliding => slide > 0;
        public bool Climbing => climb > 0;
        public bool Boosting => boosting;
        /// <summary>Factor on the gravity of the body, for story parts and test runs.</summary>
        public float Gravity = 1;
        /// <summary>How far a lift or another moving floor has taken the hero in this frame.</summary>
        public Vector3 Carried { get; private set; }

        float face, coyote, slide, dash, wallTime, climb, airTime, boostTime, fallSpeed, dashReady, landLock;
        int jumps, dashes;
        bool boosting, slamming, sonic, aims;
        Press jump, evade, low;
        Vector3 dashDir, wallN, climbFrom, climbTo, groundN = Vector3.up;
        Transform platform;
        Vector3 platformPos;
        Quaternion platformRot;
        string groundTag = "";
        AudioSource wind;
        static readonly Color dust = new Color(.8f, .75f, .67f, .5f);

        Vector3 Wish(out float mag)
        {
            var m = Controls.Move;
            mag = Mathf.Min(1, m.magnitude);
            return Quaternion.Euler(0, Cam.Yaw, 0)*new Vector3(m.x, 0, m.y);
        }

        /// <summary>For test reports: what the movement is busy with.</summary>
        public string Motion => $"at {transform.position} v {Velocity.magnitude:0.0} ground {Grounded} fly {Flying} hook {Hooked} climb {climb:0.00} dash {dash:0.00} slide {slide:0.00} land {landLock:0.00} busy {busy:0.00} crouch {Crouched} swing {Blade.Swinging} {Blade.Clip} block {Blade.Blocking} drawn {Guns.Drawn} firing {Guns.Firing}";

        void Motor(float dt)
        {
            var b = Body.Move;
            Vector3 wish = Wish(out float mag);
            if (Busy && !Flying || landLock > 0) { wish = Vector3.zero; mag = 0; }
            landLock -= dt;
            dashReady -= dt;
            Carried = Vector3.zero;
            aims = (Shaped ? Guise.Def.Far != null && !Guise.Guarding : Guns.CanAim) && Controls.Held("aim") && !Busy && slide <= 0 && climb <= 0;
            // A press waits a moment for its chance: a jump just before the ground, a dash just before the last one has cooled down, a slide just before landing.
            jump.Tick(dt);
            evade.Tick(dt);
            low.Tick(dt);
            if (Controls.Down("jump")) jump.Hit(b.Early);
            if (Controls.Down("down")) low.Hit(b.Early);
            if (Controls.Down("dash")) evade.Hit(Dashable(true) || dashReady > 0 || Busy ? b.EarlyDash : 0);
            if (mag > .1f || Controls.Held("fire")) emoting = false;

            Unstick(dt);
            Platform();
            Fit();
            if (climb > 0) { Climb(dt); return; }
            if (Hooked) { Swing(dt, wish); return; }
            if (Hook(dt)) return;
            if (dash <= 0 && evade.Waits && Dashable(false)) StartDash(wish, mag);
            if (dash > 0)
            {
                // The end of a dash rarely falls on the end of a frame. What is left of the time already belongs to running or flying.
                float part = Mathf.Min(dt, dash);
                Dash(part);
                dt -= part;
                if (dash > 0 || dt < 1e-5f) return;
            }
            if (Shaped && Crawl(dt, wish, mag)) return;
            if (Winged && !Busy && (Controls.Down("fly") || !Grounded && airTime > .15f && Controls.Down("jump") && jumps <= 0 && WallSide == 0 && !Flying))
            {
                if (Flying) Flying = false;
                else TakeOff();
                jump.Drop();
            }
            if (Flying) Fly(dt, mag);
            else if (Grounded) Walk(dt, wish, mag);
            else Air(dt, wish, mag);

            float pace = Velocity.magnitude;
            wind = wind ? wind : Sfx.Loop("wind_loop", transform, 5, true);
            wind.volume = Mathf.MoveTowards(wind.volume, Mathf.InverseLerp(14, 70, pace)*.55f*Sfx.Effects, dt*2);
            wind.pitch = .8f+Mathf.InverseLerp(10, 80, pace)*.6f;
        }

        void Platform()
        {
            if (Grounded && platform)
            {
                Vector3 d = platform.TransformPoint(platformPos)-transform.position;
                if (d.sqrMagnitude > 1e-8f && d.sqrMagnitude < 9)
                {
                    Vector3 was = transform.position;
                    cc.Move(d);
                    Carried = transform.position-was;
                    face += Mathf.DeltaAngle(platformRot.eulerAngles.y, platform.eulerAngles.y);
                }
            }
            platform = null;
        }
        void Sweep(Vector3 delta, bool snap)
        {
            var f = cc.Move(delta);
            bool was = Grounded;
            bool hit = Physics.SphereCast(transform.position+Vector3.up*.6f, .28f, Vector3.down, out var h, snap ? .72f : .42f, L.Solid, QueryTriggerInteraction.Ignore) && h.normal.y > .55f;
            if ((f & CollisionFlags.Above) != 0 && Velocity.y > 0) Velocity.y = 0;
            bool g = hit && Velocity.y <= .5f && h.distance < (was ? .72f : .38f);
            if (g)
            {
                groundN = h.normal;
                var body = h.collider.attachedRigidbody;
                platform = body && body.isKinematic || h.collider.CompareTag("Player") || h.collider.GetComponentInParent<Mover>() ? h.collider.transform : null;
                if (snap && was && h.distance > .34f) cc.Move(Vector3.down*(h.distance-.32f));
                if (platform)
                {
                    platformPos = platform.InverseTransformPoint(transform.position);
                    platformRot = platform.rotation;
                }
                groundTag = World.SurfaceAt(h);
                if (!was) Land(h);
            }
            else if (was)
            {
                coyote = Body.Move.Coyote;
                airTime = 0;
            }
            Grounded = g;
        }

        // ---- on the ground
        void Walk(float dt, Vector3 wish, float mag)
        {
            var b = Body.Move;
            bool sprint = Controls.Held("boost") && mag > .5f && !Aiming;
            Crouch(sprint);
            float top = (sprint ? b.Sprint : b.Run)*Haste;
            if (Crouched) top = b.Crouch;
            if (Aiming || Blade.Blocking) top = b.Aim;
            if (Blade.Swinging) top *= .35f;
            if (Guise != null) top *= Shifting ? stages[stage].Move : Guise.Pace;
            if (slide <= 0 && low.Waits && Speed > 6.5f)
            {
                low.Drop();
                slide = b.SlideTime;
                Velocity = Kit.Flat(Velocity).normalized*Mathf.Max(Speed, b.Slide);
                Sfx.Play("cloth", transform.position);
            }
            if (Mantle(wish, sprint)) return;
            if (jump.Waits && !Busy && !Roof())
            {
                Jump();
                Air(dt, wish, mag);
                return;
            }

            Vector3 v = Kit.Flat(Velocity);
            float dx = 0, dz = 0, left = dt;
            if (slide > 0)
            {
                float part = Mathf.Min(dt, slide);
                Vector3 along = v.normalized, end = along*b.SlideEnd+wish*2;
                Locomotion.Toward(ref v.x, ref v.z, end.x, end.z, b.SlideDrag, part, ref dx, ref dz);
                if (Vector3.Dot(groundN, v) > .5f) v += along*8*part;
                slide -= part;
                left = dt-part;
                if (Kit.Chance(dt*30)) Fx.Emit(Armored ? Puff.Spark : Puff.Dust, transform.position, -v+Vector3.up, .3f, 2, 3, Armored ? .04f : .35f, .5f, Armored ? Fx.Amber : dust);
                if (!Controls.Held("down") && slide < b.SlideTime-.4f) slide = 0;
            }
            if (left > 1e-5f)
            {
                Braking(v, wish, mag, dt);
                Vector3 want = wish*top;               // half a stick is half the pace, the wish carries its length already
                Locomotion.Run(b, ref v.x, ref v.z, want.x, want.z, mag >= .05f, left, out float x, out float z);
                dx += x;
                dz += z;
            }
            Velocity = v;

            // The way follows the ground: as long on a slope as on the flat.
            Vector3 way = new Vector3(dx, 0, dz), up = Vector3.ProjectOnPlane(way, groundN);
            float far = way.magnitude, rise = 0;
            if (up.sqrMagnitude > 1e-10f)
            {
                up = up.normalized*far;
                rise = up.y/dt;
            }
            Sweep(up+Vector3.down*2*dt, true);
            jumps = b.AirJumps;
            dashes = !Rules.Now.AirDash ? 0 : Game.Profile.Has("air_dash") ? 2 : 1;
            if (!Grounded) Velocity = new Vector3(v.x, Mathf.Min(0, rise), v.z);
        }
        void Jump()
        {
            jump.Drop();
            coyote = 0;
            slide = 0;
            Velocity.y = Body.Move.Jump;
            Grounded = false;
            airTime = 0;
            Rig.Play("jump", .06f);
            if (Shaped) { Guise.Moved("jump"); return; }
            Sfx.Play(Armored ? "thruster_boost" : "cloth", transform.position, Armored ? .35f : .5f, Armored ? 1.4f : 1);
            if (Armored) Fx.Emit(Puff.Smoke, transform.position, Vector3.down, .5f, 5, 2.4f, .5f, .6f, new Color(.9f, .88f, .84f, .5f));
        }

        // ---- in the air
        void Air(float dt, Vector3 wish, float mag)
        {
            var b = Body.Move;
            airTime += dt;
            coyote -= dt;
            if (jump.Waits && coyote > 0) Jump();
            else if (jump.Waits && jumps > 0 && airTime > .08f && WallSide == 0) JumpAgain(b, wish, mag);
            if (!slamming && Controls.Down("down") && airTime > .25f && Armored)
            {
                slamming = true;
                low.Drop();
                Rig.Do("air_slam");
                if (Shaped) Guise.Moved("slam"); else Sfx.Play("swing_heavy", Center);
            }
            if (slamming) { Dive(dt, wish); return; }

            float g = 1;
            Vector3 f = Kit.Flat(Velocity);
            bool wall = WallRun(dt, wish, mag, ref f, ref g);
            float top = Mathf.Max(b.AirSpeed, f.magnitude), dx = 0, dz = 0;
            if (wall)
            {
                dx = f.x*dt;
                dz = f.z*dt;
            }
            else Locomotion.Toward(ref f.x, ref f.z, wish.x*top, wish.z*top, mag > .05f ? b.AirPush : b.AirDrag, dt, ref dx, ref dz);
            float pull = b.Gravity*Gravity*g, vy = Velocity.y;
            float dy = Locomotion.Fall(ref vy, pull*(Controls.Held("jump") ? b.Hang : b.Rise), pull*b.Fall, b.FallMost, dt);
            Velocity = new Vector3(f.x, vy, f.z);
            fallSpeed = -vy;
            if (mag > .3f && vy < 6 && Ledge(wish)) return;
            Sweep(new Vector3(dx, dy, dz), false);
        }
        void JumpAgain(MoveDef b, Vector3 wish, float mag)
        {
            jumps--;
            jump.Drop();
            Vector3 f = Kit.Flat(Velocity);
            if (mag > .2f) f = wish*Mathf.Max(f.magnitude, 6);
            Velocity = new Vector3(f.x, b.AirJump, f.z);
            Rig.Do("air_roll", 1.1f);
            if (Shaped) { Guise.Moved("again"); return; }
            Sfx.Play("thruster_boost", transform.position, .5f, 1.2f);
            Fx.Ring(transform.position, Vector3.up, .2f, 1.3f, .35f, Fx.Teal, Fx.Amber);
        }
        void Dive(float dt, Vector3 wish)
        {
            float vx = Velocity.x, vy = Velocity.y, vz = Velocity.z;
            var way = new Vector3(Locomotion.Glide(ref vx, wish.x*6, 7, dt), Locomotion.Glide(ref vy, wish.y*6-62, 7, dt), Locomotion.Glide(ref vz, wish.z*6, 7, dt));
            Velocity = new Vector3(vx, vy, vz);
            if (Kit.Chance(dt*60)) Fx.Emit(Puff.Glow, Center, Vector3.up, .3f, 1, 3, .4f, .4f, Fx.Teal);
            fallSpeed = -vy;
            Sweep(way, false);
        }
        bool WallRun(float dt, Vector3 wish, float mag, ref Vector3 f, ref float g)
        {
            var b = Body.Move;
            if (b.WallTime <= 0) { wallN = Vector3.zero; return false; }
            if (mag < .4f || f.magnitude < 5 || airTime < .15f || wallTime > b.WallTime)
            {
                if (wallTime < b.WallTime || Grounded) wallTime = Mathf.Max(0, wallTime-dt*2);
                wallN = Vector3.zero;
                return false;
            }
            Vector3 right = Vector3.Cross(Vector3.up, f.normalized);
            for (int s = -1; s <= 1; s += 2)
            {
                if (!Physics.Raycast(Center, right*s, out var h, .85f, L.Sight, QueryTriggerInteraction.Ignore) || Mathf.Abs(h.normal.y) >= .25f) continue;
                wallN = h.normal;
                wallTime += dt;
                wallSide = s;
                Vector3 along = Vector3.ProjectOnPlane(f, h.normal).normalized;
                f = along*Mathf.Max(f.magnitude, b.WallRun)-h.normal*1.2f;
                g = .16f;
                if (Velocity.y < 1) Velocity.y = Mathf.MoveTowards(Velocity.y, 1.2f, dt*40);
                Rig.Play(s > 0 ? "wallrun_r" : "wallrun_l", .1f);
                if (jump.Take())
                {
                    Velocity = along*b.WallOn+h.normal*b.WallOut+Vector3.up*b.WallJump;
                    f = Kit.Flat(Velocity);
                    g = 1;
                    wallTime = 0;
                    wallN = Vector3.zero;
                    airTime = 0;                                // away from this wall before the next one counts
                    jumps = b.AirJumps;
                    WallJumps++;
                    Rig.Do("air_roll", 1.3f);
                    Sfx.Play("cloth", Center);
                }
                return true;
            }
            wallN = Vector3.zero;
            return false;
        }

        // ---- ledges
        bool Ledge(Vector3 wish)
        {
            Vector3 p = transform.position, d = wish.normalized;
            if (!Physics.Raycast(p+Vector3.up*.9f, d, out var w, .75f, L.Sight, QueryTriggerInteraction.Ignore) && !Physics.Raycast(p+Vector3.up*.25f, d, out w, .75f, L.Sight, QueryTriggerInteraction.Ignore) || Mathf.Abs(w.normal.y) > .3f) return false;
            Vector3 side = Vector3.Cross(Vector3.up, w.normal).normalized;
            RaycastHit t = default;
            bool room = false;
            // Behind the edge first, then on top of it (thin parapets), then the same a little to each side in case something stands there.
            for (int i = 0; i < 6 && !room; i++)
            {
                Vector3 over = w.point-w.normal*(i%2 == 0 ? .38f : .14f)+side*(i < 2 ? 0 : i < 4 ? .5f : -.5f);
                room = Physics.Raycast(new Vector3(over.x, p.y+2.5f, over.z), Vector3.down, out t, 2.3f, L.Sight, QueryTriggerInteraction.Ignore) && t.normal.y >= .7f && !Physics.CheckCapsule(t.point+Vector3.up*.5f, t.point+Vector3.up*1.5f, .28f, L.Sight, QueryTriggerInteraction.Ignore);
            }
            if (!room) return false;
            bool small = t.point.y-p.y < 1.25f;
            var b = Body.Move;
            Pull(p, t, w.normal, small ? b.Vault : b.Climb, small ? 5 : 3);
            Velocity = Vector3.zero;
            Rig.Play(small ? "mantle" : "ledge_up", .06f);
            return true;
        }
        void Climb(float dt)
        {
            Along();
            climb += dt/climbLen;
            float k = Mathf.Min(1, climb), over = Kit.Ease((k-.45f)/.55f);
            Vector3 p;
            p.x = Mathf.Lerp(climbFrom.x, climbTo.x, over);
            p.y = Mathf.Lerp(climbFrom.y, climbTo.y+.02f, Kit.Ease(k*1.35f));
            p.z = Mathf.Lerp(climbFrom.z, climbTo.z, over);
            cc.enabled = false;
            transform.position = p;
            cc.enabled = true;
            if (k < 1) return;
            climb = 0;
            Grounded = true;
            airTime = 0;
            Velocity = transform.forward*climbOut;
            fallSpeed = 0;
        }

        // ---- dash
        bool Dashable(bool say)
        {
            if (Busy || dashReady > 0) return false;
            if (!Grounded && !Flying && dashes <= 0) return false;
            if (Energy >= Body.Move.DashCost) return true;
            if (say) Hud.Note("Energy low");
            return false;
        }
        void StartDash(Vector3 wish, float mag)
        {
            var b = Body.Move;
            evade.Drop();
            slamming = false;
            dashDir = mag > .2f ? wish.normalized : Flying ? Cam.Forward : Quaternion.Euler(0, face, 0)*Vector3.forward;
            if (Flying && mag > .2f)
            {
                var m = Controls.Move;
                dashDir = (Cam.View.transform.right*m.x+Cam.Forward*m.y).normalized;
            }
            dash = b.DashTime;
            dashReady = b.DashWait;
            if (!Grounded) dashes--;
            Energy -= b.DashCost;
            slide = 0;
            if (Shaped) { Guise.Break(); Guise.Moved("dash"); return; }
            if (Armored)
            {
                Rig.Do("dash", 1.2f*.19f/b.DashTime);
                Sfx.Play("dash", Center, 1, Mathf.Lerp(1, .8f, b.Thud-1));
                Fx.Warp(Center, 2.6f, .3f, .05f);
                Fx.Emit(Puff.Glow, Center, -dashDir, .3f, 8, 5, .4f, .35f, Fx.Teal);
            }
            else
            {
                Rig.Do("roll", 1.25f);
                Sfx.Play("cloth", Center);
            }
        }
        void Dash(float dt)
        {
            var b = Body.Move;
            dash -= dt;
            Velocity = dashDir*b.DashSpeed;
            bool g = Grounded;
            if (g) Velocity.y = Mathf.Min(Velocity.y, 0);
            Sweep(Velocity*dt+(g ? Vector3.down*2*dt : Vector3.zero), g);
            if (Armored && !Shaped) Fx.Emit(Puff.Glow, Center, Vector3.up, 1, 2, .5f, .6f, .3f, Fx.Teal);
            if (dash > 1e-5f) return;
            dash = 0;
            Velocity = dashDir*(Flying ? b.DashFly : Grounded ? b.DashOut : b.DashAir);
            if (!Flying) Velocity.y = Mathf.Max(0, Velocity.y*.3f);
        }

        public void Launch(Vector3 v)
        {
            Velocity = v;
            Grounded = false;
            airTime = .05f;
            coyote = 0;
            jumps = Body.Move.AirJumps;
            slide = dash = 0;
            if (Flying) Flying = false;
            Rig.Play("jump", .06f);
        }
        Vector3 bumpN;
        void OnControllerColliderHit(ControllerColliderHit c) => bumpN = c.normal;

        // ---- flight
        public void TakeOff()
        {
            if (!Winged) return;
            if (!Rules.Now.Flight)
            {
                Hud.Note(Loc.T("Flight is off in this mode"));
                return;
            }
            Flying = true;
            slamming = false;
            slide = 0;
            wallN = Vector3.zero;
            if (Grounded)
            {
                Velocity += Vector3.up*Body.Move.TakeOff;
                Grounded = false;
                Fx.Ring(transform.position, Vector3.up, .4f, 4.5f, .5f, Fx.Amber, Fx.White);
                Fx.Emit(Puff.Dust, transform.position, Vector3.up, .7f, 14, 6, .8f, 1.1f, dust);
            }
            else Velocity *= .7f;
            airTime = 0;
            boostTime = 0;
            if (Shaped) Guise.Moved("takeoff"); else Sfx.Play("thruster_start", Center);
            Game.Report("airborne");
        }
        void Fly(float dt, float mag)
        {
            var b = Body.Move;
            airTime += dt;
            var m = Controls.Move;
            var cam = Cam.View.transform;
            float vert = (Controls.Held("jump") ? 1 : 0)-(Controls.Held("down") ? 1 : 0);
            Vector3 dir = Vector3.ClampMagnitude(cam.right*m.x*b.FlySide+cam.forward*m.y+Vector3.up*vert*b.FlyUp, 1);
            if (landLock > 0 || Busy) dir = Vector3.zero;
            bool idle = dir.sqrMagnitude < .02f, want = Controls.Held("boost") && (m.y > .2f || vert != 0);
            boosting = want && Energy > 1;
            if (boosting)
            {
                if (boostTime == 0)
                {
                    if (Shaped) Guise.Moved("boost"); else Sfx.Play("thruster_boost", Center);
                    Fx.Warp(Center, 4, .4f, .07f);
                    Cam.Punch(-1.2f);
                }
                boostTime += dt;
                if (!Game.Dev) Energy -= (Game.Profile.Has("slipstream") ? 5.6f : 8)*dt;
                if (boostTime > .8f) Game.Report("boosted");
            }
            else
            {
                boostTime = 0;
                sonic = false;
            }
            float top = (Aiming ? b.FlyAim : boosting ? boostTime > b.BoostWait ? b.BoostMost : b.Boost : b.Fly)*FlightFactor;
            if (boosting && boostTime > b.BoostWait && !sonic) Crack();

            Vector3 target = dir*top, old = Velocity;
            float rate = idle ? b.FlyStop : boosting ? b.BoostPush : b.FlyPush, vx = old.x, vy = old.y, vz = old.z;
            var way = new Vector3(Locomotion.Glide(ref vx, target.x, rate, dt), Locomotion.Glide(ref vy, target.y, rate, dt), Locomotion.Glide(ref vz, target.z, rate, dt));
            Velocity = new Vector3(vx, vy, vz);
            if (idle) Velocity.y += Mathf.Sin(Time.time*2)*.4f*dt;
            Vector3 lat = Quaternion.Inverse(Quaternion.Euler(0, face, 0))*((Velocity-old)/Mathf.Max(dt, .001f));
            Bank = Kit.Damp(Bank, Mathf.Clamp(lat.x*b.Bank, -b.BankMost, b.BankMost)*Mathf.InverseLerp(4, 22, Velocity.magnitude), 6, dt);

            Vector3 before = Velocity;
            var f = cc.Move(way);
            fallSpeed = -before.y;
            Grounded = false;
            if (f != CollisionFlags.None && before.magnitude > 9) { if (Bump(f, before)) return; }
            else if (vert < 0 && !boosting && Physics.Raycast(transform.position+Vector3.up*.3f, Vector3.down, .55f, L.Solid, QueryTriggerInteraction.Ignore))
            {
                Flying = false;
                Sweep(Vector3.down*.4f, true);
                Rig.Do("land");
                Sfx.Play("land_soft", transform.position);
            }
            if (Velocity.magnitude > 24 && Kit.Chance(dt*30) && Kit.Ground(transform.position, out var gr, 0, 7)) Fx.Emit(Puff.Dust, gr.point, Vector3.up, .6f, 1, 4, 1.1f, 1, new Color(.8f, .76f, .69f, .45f));
        }
        void Crack()
        {
            sonic = true;
            Sfx.Play("sonic_boom", Center, 1, 1, 30);
            Fx.Warp(Center, 13, .6f, .12f);
            Fx.Ring(Center, Velocity.normalized, .5f, 7, .5f, Fx.White, Fx.Teal*.6f, .16f);
            Cam.Quake(Center, .5f, 30);
            Shatter();
        }
        /// <summary>Flying into something. True if the flight ended on the ground.</summary>
        bool Bump(CollisionFlags f, Vector3 before)
        {
            float v = before.magnitude;
            if ((f & CollisionFlags.Below) != 0 && Kit.Ground(transform.position, out var h, 1, 1.2f))
            {
                Flying = false;
                bool boosted = boosting;
                boosting = false;
                if (before.y < -20 && (boosted || Controls.Held("down")))
                {
                    slamming = true;
                    fallSpeed = -before.y;
                    Grounded = true;
                    Land(h);
                    return true;
                }
                Sweep(Vector3.down*.1f, true);
                Velocity = Kit.Flat(before)*.5f;
                Rig.Do("land", 1.2f);
                return true;
            }
            if (v > 34)
            {
                Cam.Quake(Center, .4f, 20);
                Fx.Impact(Center+before.normalized*.5f, -before.normalized, 0, 0, true);
                Sfx.Play("crash", Center, .5f);
            }
            Vector3 wn = bumpN.sqrMagnitude > .1f ? bumpN : -before.normalized;
            Velocity = Vector3.ProjectOnPlane(before, wn)*(v > 34 ? .6f : .9f)+wn*2;
            bumpN = Vector3.zero;
            return false;
        }
        void Shatter()
        {
            foreach (var t in Combat.Targets.ToArray())
                if (t.Side == 2 && t.Alive && (t.Center-Center).sqrMagnitude < 150) t.Take(new Hit { Damage = 40, Dir = (t.Center-Center).normalized, Kind = Element.Shock, FromHero = true, Push = 8 });
        }

        // ---- landing
        void Land(RaycastHit h)
        {
            var b = Body.Move;
            float v = fallSpeed;
            airTime = 0;
            wallTime = 0;
            bool slam = slamming || v > 30 && Armored && !Controls.Held("jump");
            if (!slam && Recover(h, v)) return;
            slamming = false;
            Flying = false;
            boosting = false;
            fallSpeed = 0;
            if (slam)
            {
                Velocity = Vector3.zero;
                Slam(h, Mathf.InverseLerp(20, 75, v));
                return;
            }
            if (Shaped) Guise.Moved("land", v);
            Velocity = Kit.Flat(Velocity)*(v > b.Hard ? b.Keep : 1);
            if (Shaped) { if (v > b.Hard) Cam.Punch(b.Thud); }
            else if (v > b.Hard)
            {
                Rig.Do("land");
                Sfx.Play(v > 20 || b.Thud > 1.4f ? "land_heavy" : "land_soft", h.point, 1, Mathf.Lerp(1, .85f, b.Thud-1));
                Cam.Punch(b.Thud);
                if (b.Thud > 1.4f)
                {
                    // A heavy body leaves its mark: the ground answers, but nothing is thrown about.
                    Cam.Quake(h.point, .1f*b.Thud, 18);
                    Fx.Ring(h.point, h.normal, .3f, 1.6f*b.Thud, .4f, new Color(.8f, .75f, .67f, .6f), Fx.Amber, .08f);
                }
                if (b.Hurt > 0 && v > b.Hurt) Take(new Hit { Damage = (v-b.Hurt+2)*7, Dir = Vector3.up, Kind = Element.Impact });
            }
            else if (v > 5) Sfx.Play("land_soft", h.point, .4f*b.Thud);
            Fx.Emit(Puff.Dust, h.point, Vector3.up, .8f, Mathf.RoundToInt(4*b.Thud*b.Thud), 2*b.Thud, .4f*b.Thud, .7f, new Color(.8f, .75f, .67f, .4f));
        }
        void Slam(RaycastHit h, float k)
        {
            bool meteor = Game.Profile.Has("meteor");
            float r = (6+6*k)*(meteor ? 1.5f : 1)*Body.Move.Slam;
            Rig.Do("land_hero");
            landLock = .7f;
            Busy_(.55f);
            Invulnerable = Mathf.Max(Invulnerable, .6f);
            Sfx.Play("hammer_slam", h.point, 1, 1, 20);
            Sfx.Play("shockwave", h.point, 1, 1, 25);
            Fx.Ring(h.point, h.normal, .5f, r*1.25f, .7f, Fx.White, Fx.Teal, .18f);
            Fx.Ring(h.point, h.normal, .3f, r*.8f, .5f, Fx.Amber, Fx.Coral, .3f);
            Fx.Warp(h.point+Vector3.up, r*1.6f, .5f, .11f);
            Fx.Scorch(h.point, h.normal, r*.9f, Fx.Teal);
            Fx.Emit(Puff.Dust, h.point, Vector3.up, .8f, 34, 9, 1.8f, 1.7f, new Color(.8f, .75f, .67f, .7f), 1.5f);
            Fx.Emit(Puff.Chip, h.point, Vector3.up, .5f, 34, 11, .16f, 2.2f, Color.white, 1.5f);
            Fx.Emit(Puff.Spark, h.point, Vector3.up, .7f, 40, 14, .07f, .7f, Fx.Teal);
            Fx.Light(h.point+Vector3.up, Fx.Teal, 60, 26, .5f);
            Cam.Quake(h.point, .7f+.3f*k, 50);
            Game.HitStop(.07f);
            Look_();
            Foe.MakeNoise(h.point, 60);
            int n = Combat.Blast(h.point+Vector3.up*.5f, r, (110+140*k)*Power, true, Element.Impact, 20, meteor ? 160 : 90, Guns.Hit);
            Game.Report("slam");
            if (n > 2) Hud.Note($"Shockwave hit {n}");
        }
    }

    /// <summary>Marks moving geometry that carries the player.</summary>
    public class Mover : MonoBehaviour { }
}
