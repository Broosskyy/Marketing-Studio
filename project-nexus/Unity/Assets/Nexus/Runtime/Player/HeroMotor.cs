using UnityEngine;

namespace Nexus
{
    /// <summary>Movement: run, sprint, slide, double jump, dash, wall run, ledge climb, hover, flight with boost, dive and hero landing.</summary>
    public sealed partial class Hero
    {
        CharacterController cc; public Vector3 Velocity; public bool Grounded { get; private set; } public bool Flying { get; private set; } public bool Aiming { get; private set; } public float Bank { get; private set; } public float Speed => Kit.Flat(Velocity).magnitude; public bool Low => slide > 0 || Crouched; public bool Sliding => slide > 0; public float Gravity = 1; public bool Boosting => boosting;
        float face, coyote, buffer, slide, dash, wallTime, climb, airTime, boostTime, fallSpeed, dashReady, landLock; int jumps, dashes; bool boosting, slamming, sonic; Vector3 dashDir, wallN, climbFrom, climbTo, groundN = Vector3.up; Transform platform; Vector3 platformPos; Quaternion platformRot; string groundTag = ""; AudioSource wind;
        Vector3 Wish(out float mag) { var m = Controls.Move; mag = Mathf.Min(1, m.magnitude); return Quaternion.Euler(0, Cam.Yaw, 0)*new Vector3(m.x, 0, m.y); }

        /// <summary>For test reports: what the movement is busy with.</summary>
        public string Motion => $"at {transform.position} v {Velocity.magnitude:0.0} ground {Grounded} fly {Flying} hook {Hooked} climb {climb:0.00} dash {dash:0.00} slide {slide:0.00} land {landLock:0.00} busy {busy:0.00} crouch {Crouched} swing {Blade.Swinging} {Blade.Clip} block {Blade.Blocking} drawn {Guns.Drawn} firing {Guns.Firing}";

        void Motor(float dt)
        {
            Vector3 wish = Wish(out float mag); if (Busy && !Flying || landLock > 0) { wish = Vector3.zero; mag = 0; } landLock -= dt; buffer -= dt; dashReady -= dt; Aiming = Guns.CanAim && Controls.Held("aim") && !Busy && slide <= 0 && climb <= 0; if (Controls.Down("jump")) buffer = .13f; if (mag > .1f || Controls.Held("fire")) emoting = false;
            Unstick(dt);
            Platform(); Fit(); if (climb > 0) { Climb(dt); return; } if (Hooked) { Swing(dt, wish); return; } if (Hook(dt)) return; if (dash > 0) { Dash(dt); return; }
            if (Controls.Down("dash") && Dashable()) { StartDash(wish, mag); return; }
            if (Armored && !Busy && (Controls.Down("fly") || (!Grounded && airTime > .15f && Controls.Down("jump") && jumps <= 0 && WallSide == 0 && !Flying))) { if (Flying) { Flying = false; } else TakeOff(); buffer = 0; }
            if (Flying) Fly(dt, mag); else if (Grounded) Walk(dt, wish, mag); else Air(dt, wish, mag); wind = wind ? wind : Sfx.Loop("wind_loop", transform, 5, true); wind.volume = Mathf.MoveTowards(wind.volume, Mathf.InverseLerp(14, 70, Velocity.magnitude)*.55f*Sfx.Effects, dt*2); wind.pitch = .8f+Mathf.InverseLerp(10, 80, Velocity.magnitude)*.6f;
        }

        void Platform()
        {
            if (Grounded && platform) { Vector3 d = platform.TransformPoint(platformPos)-transform.position; if (d.sqrMagnitude > 1e-8f && d.sqrMagnitude < 9) { cc.Move(d); face += Mathf.DeltaAngle(platformRot.eulerAngles.y, platform.eulerAngles.y); } } platform = null;
        }
        void Sweep(Vector3 delta, bool snap)
        {
            var f = cc.Move(delta); bool was = Grounded; bool hit = Physics.SphereCast(transform.position+Vector3.up*.6f, .28f, Vector3.down, out var h, snap ? .72f : .42f, L.Solid, QueryTriggerInteraction.Ignore) && h.normal.y > .55f; if ((f & CollisionFlags.Above) != 0 && Velocity.y > 0) Velocity.y = 0;
            bool g = hit && Velocity.y <= .5f && h.distance < (was ? .72f : .38f); if (g) { groundN = h.normal; platform = h.collider.attachedRigidbody && h.collider.attachedRigidbody.isKinematic || h.collider.CompareTag("Player") ? h.collider.transform : h.collider.GetComponentInParent<Mover>() ? h.collider.transform : null; if (snap && was && h.distance > .34f) cc.Move(Vector3.down*(h.distance-.32f)); if (platform) { platformPos = platform.InverseTransformPoint(transform.position); platformRot = platform.rotation; } groundTag = World.SurfaceAt(h); if (!was) Land(h); } else if (was) { coyote = .13f; airTime = 0; } Grounded = g;
        }

        void Walk(float dt, Vector3 wish, float mag)
        {
            bool sprint = Controls.Held("boost") && mag > .5f && !Aiming; Crouch(dt, sprint); float top = Armored ? (sprint ? 12.5f : 6.6f) : sprint ? 8.6f : 5.2f; top *= Haste; if (Crouched) top = 2.4f; if (Aiming || Blade.Blocking) top = 3.4f; if (Blade.Swinging) top *= .35f; top *= mag;
            if (slide <= 0 && Controls.Down("down") && Speed > 6.5f) { slide = .85f; Velocity = Kit.Flat(Velocity).normalized*Mathf.Max(Speed, Armored ? 16 : 11); Sfx.Play("cloth", transform.position); }
            Vector3 v = Kit.Flat(Velocity); if (slide > 0) { slide -= dt; v = Vector3.MoveTowards(v, v.normalized*5+wish*2, 11*dt); if (Vector3.Dot(groundN, v) > .5f) v += v.normalized*8*dt; if (Kit.Chance(dt*30)) Fx.Emit(Armored ? Puff.Spark : Puff.Dust, transform.position, -v+Vector3.up, .3f, 2, 3, Armored ? .04f : .35f, .5f, Armored ? Fx.Amber : new Color(.8f, .75f, .67f, .5f)); if (!Controls.Held("down") && slide < .45f) slide = 0; } else v = Accelerate(v, wish*top, mag, dt);
            Velocity = v; if (Mantle(wish, sprint)) return; if (buffer > 0 && !Busy) { Jump(); return; } Vector3 along = Vector3.ProjectOnPlane(v, groundN); if (along.sqrMagnitude > .01f) along = along.normalized*v.magnitude; Sweep((along+Vector3.down*2)*dt, true); jumps = 1; dashes = !Rules.Now.AirDash ? 0 : Game.Profile.Has("air_dash") ? 2 : 1; if (!Grounded) Velocity = new Vector3(v.x, Mathf.Min(0, along.y), v.z);
        }
        void Jump() { buffer = 0; coyote = 0; slide = 0; Velocity.y = Armored ? 11.2f : 7.8f; Grounded = false; airTime = 0; Rig.Play("jump", .06f); Sfx.Play(Armored ? "thruster_boost" : "cloth", transform.position, Armored ? .35f : .5f, Armored ? 1.4f : 1); if (Armored) Fx.Emit(Puff.Smoke, transform.position, Vector3.down, .5f, 5, 2.4f, .5f, .6f, new Color(.9f, .88f, .84f, .5f)); }

        void Air(float dt, Vector3 wish, float mag)
        {
            airTime += dt; coyote -= dt; float g = 24*Gravity*(Velocity.y > 0 && Controls.Held("jump") ? .72f : 1.12f); if (buffer > 0) { if (coyote > 0) { Jump(); return; } if (jumps > 0 && airTime > .08f && WallSide == 0) { jumps--; buffer = 0; Velocity.y = Armored ? 10.5f : 7.2f; Vector3 v2 = Kit.Flat(Velocity); if (mag > .2f) v2 = wish*Mathf.Max(v2.magnitude, 6); Velocity = new Vector3(v2.x, Velocity.y, v2.z); Rig.Do("air_roll", 1.1f); Sfx.Play("thruster_boost", transform.position, .5f, 1.2f); Fx.Ring(transform.position, Vector3.up, .2f, 1.3f, .35f, Fx.Teal, Fx.Amber); } }
            if (!slamming && Controls.Down("down") && airTime > .25f && Armored) { slamming = true; Rig.Do("air_slam"); Sfx.Play("swing_heavy", Center); } if (slamming) { Velocity = Vector3.Lerp(Velocity, Vector3.down*62+wish*6, 1-Mathf.Exp(-7*dt)); if (Kit.Chance(dt*60)) Fx.Emit(Puff.Glow, Center, Vector3.up, .3f, 1, 3, .4f, .4f, Fx.Teal); Sweep(Velocity*dt, false); fallSpeed = -Velocity.y; return; }
            Vector3 f = Kit.Flat(Velocity); float top = Mathf.Max(Armored ? 9 : 5.5f, f.magnitude); f = Vector3.MoveTowards(f, wish*top, (mag > .05f ? 20 : 3)*dt); if (WallRun(dt, wish, mag, ref f, ref g)) { } Velocity = new Vector3(f.x, Mathf.Max(Velocity.y-g*dt, -58), f.z); fallSpeed = -Velocity.y; if (mag > .3f && Velocity.y < 6 && Ledge(wish)) return; Sweep(Velocity*dt, false);
        }
        bool WallRun(float dt, Vector3 wish, float mag, ref Vector3 f, ref float g)
        {
            if (mag < .4f || f.magnitude < 5 || airTime < .15f || wallTime > 1.5f) { if (wallTime < 1.5f || Grounded) wallTime = Mathf.Max(0, wallTime-dt*2); wallN = Vector3.zero; return false; } Vector3 right = Vector3.Cross(Vector3.up, f.normalized); for (int s = -1; s <= 1; s += 2) if (Physics.Raycast(Center, right*s, out var h, .85f, L.Sight, QueryTriggerInteraction.Ignore) && Mathf.Abs(h.normal.y) < .25f)
                { wallN = h.normal; wallTime += dt; Vector3 along = Vector3.ProjectOnPlane(f, h.normal).normalized; f = along*Mathf.Max(f.magnitude, Armored ? 12 : 8)-h.normal*1.2f; g *= .16f; if (Velocity.y < 1) Velocity.y = Mathf.MoveTowards(Velocity.y, 1.2f, dt*40); if (buffer > 0) { buffer = 0; Velocity = along*9+h.normal*8+Vector3.up*(Armored ? 11 : 8); f = Kit.Flat(Velocity); wallTime = 0; jumps = 1; WallJumps++; Rig.Do("air_roll", 1.3f); Sfx.Play("cloth", Center); } wallSide = s; Rig.Play(s > 0 ? "wallrun_r" : "wallrun_l", .1f); return true; } wallN = Vector3.zero; return false;
        }
        bool Ledge(Vector3 wish)
        {
            Vector3 p = transform.position, d = wish.normalized; if (!Physics.Raycast(p+Vector3.up*.9f, d, out var w, .75f, L.Sight, QueryTriggerInteraction.Ignore) && !Physics.Raycast(p+Vector3.up*.25f, d, out w, .75f, L.Sight, QueryTriggerInteraction.Ignore) || Mathf.Abs(w.normal.y) > .3f) return false; Vector3 side = Vector3.Cross(Vector3.up, w.normal).normalized; RaycastHit t = default; bool room = false;
            // Behind the edge first, then on top of it (thin parapets), then the same a little to each side in case something stands there.
            for (int i = 0; i < 6 && !room; i++)
            {
                Vector3 over = w.point-w.normal*(i%2 == 0 ? .38f : .14f)+side*(i < 2 ? 0 : i < 4 ? .5f : -.5f);
                room = Physics.Raycast(new Vector3(over.x, p.y+2.5f, over.z), Vector3.down, out t, 2.3f, L.Sight, QueryTriggerInteraction.Ignore) && t.normal.y >= .7f && !Physics.CheckCapsule(t.point+Vector3.up*.5f, t.point+Vector3.up*1.5f, .28f, L.Sight, QueryTriggerInteraction.Ignore);
            }
            if (!room) return false;
            climb = .001f; climbFrom = p; climbTo = t.point; Hold(t); face = Mathf.Atan2(-w.normal.x, -w.normal.z)*Mathf.Rad2Deg; Velocity = Vector3.zero; bool low = t.point.y-p.y < 1.25f; climbLen = low ? .30f : .44f; climbOut = low ? 5 : 3; Rig.Play(low ? "mantle" : "ledge_up", .06f); Climbs++; Sfx.Play("cloth", Center); return true;
        }
        void Climb(float dt) { Carried(); climb += dt/climbLen; float k = Mathf.Min(1, climb); Vector3 p = climbFrom; p.y = Mathf.Lerp(climbFrom.y, climbTo.y+.02f, Kit.Ease(k*1.35f)); p.x = Mathf.Lerp(climbFrom.x, climbTo.x, Kit.Ease((k-.45f)/.55f)); p.z = Mathf.Lerp(climbFrom.z, climbTo.z, Kit.Ease((k-.45f)/.55f)); cc.enabled = false; transform.position = p; cc.enabled = true; if (k >= 1) { climb = 0; Grounded = true; airTime = 0; Velocity = transform.forward*climbOut; fallSpeed = 0; } }

        bool Dashable() { if (Busy || dashReady > 0) return false; if (!Grounded && !Flying && dashes <= 0) return false; if (Armored && Energy < 10) { Hud.Note("Energy low"); return false; } return true; }
        void StartDash(Vector3 wish, float mag)
        {
            slamming = false; dashDir = mag > .2f ? wish.normalized : Flying ? Cam.Forward : Quaternion.Euler(0, face, 0)*Vector3.forward; if (Flying && mag > .2f) { var m = Controls.Move; dashDir = (Cam.View.transform.right*m.x+Cam.Forward*m.y).normalized; } dash = Armored ? .19f : .3f; dashReady = Armored ? .32f : .7f; if (!Grounded) dashes--; if (Armored) Energy -= 10; slide = 0;
            if (Armored) { Rig.Do("dash", 1.2f); Sfx.Play("dash", Center); Fx.Warp(Center, 2.6f, .3f, .05f); Fx.Emit(Puff.Glow, Center, -dashDir, .3f, 8, 5, .4f, .35f, Fx.Teal); } else { Rig.Do("roll", 1.25f); Sfx.Play("cloth", Center); }
        }
        void Dash(float dt) { dash -= dt; Velocity = dashDir*(Armored ? 46 : 11); if (Grounded) Velocity.y = Mathf.Min(Velocity.y, 0); var g = Grounded; Sweep(Velocity*dt+(g ? Vector3.down*2*dt : Vector3.zero), g); if (Armored) Fx.Emit(Puff.Glow, Center, Vector3.up, 1, 2, .5f, .6f, .3f, Fx.Teal); if (dash <= 0) { Velocity = dashDir*(Flying ? 26 : Grounded ? 9 : 14); if (!Flying) Velocity.y = Mathf.Max(0, Velocity.y*.3f); } }

        public void Launch(Vector3 v) { Velocity = v; Grounded = false; airTime = .05f; coyote = 0; jumps = 1; slide = dash = 0; if (Flying) Flying = false; Rig.Play("jump", .06f); }
        Vector3 bumpN; void OnControllerColliderHit(ControllerColliderHit c) => bumpN = c.normal;
        public void TakeOff() { if (!Armored) return; if (!Rules.Now.Flight) { Hud.Note(Loc.T("Flight is off in this mode")); return; } Flying = true; slamming = false; slide = 0; wallN = Vector3.zero; if (Grounded) { Velocity += Vector3.up*13; Grounded = false; Fx.Ring(transform.position, Vector3.up, .4f, 4.5f, .5f, Fx.Amber, Fx.White); Fx.Emit(Puff.Dust, transform.position, Vector3.up, .7f, 14, 6, .8f, 1.1f, new Color(.8f, .75f, .67f, .5f)); } else Velocity *= .7f; airTime = 0; boostTime = 0; Sfx.Play("thruster_start", Center); Game.Report("airborne"); }
        void Fly(float dt, float mag)
        {
            airTime += dt; var m = Controls.Move; var cam = Cam.View.transform; float vert = (Controls.Held("jump") ? 1 : 0)-(Controls.Held("down") ? 1 : 0); Vector3 dir = cam.right*m.x*.85f+cam.forward*m.y+Vector3.up*vert*.8f; dir = Vector3.ClampMagnitude(dir, 1); if (landLock > 0 || Busy) dir = Vector3.zero;
            bool want = Controls.Held("boost") && (m.y > .2f || vert != 0); float cost = Game.Profile.Has("slipstream") ? 5.6f : 8; boosting = want && Energy > 1; if (boosting) { if (boostTime == 0) { Sfx.Play("thruster_boost", Center); Fx.Warp(Center, 4, .4f, .07f); Cam.Punch(-1.2f); } boostTime += dt; if (!Game.Dev) Energy -= cost*dt; if (boostTime > .8f) Game.Report("boosted"); } else { boostTime = 0; sonic = false; }
            float top = (Aiming ? 9 : boosting ? (boostTime > 1.5f ? 78 : 50) : 21)*FlightFactor; if (boosting && boostTime > 1.5f && !sonic) { sonic = true; Sfx.Play("sonic_boom", Center, 1, 1, 30); Fx.Warp(Center, 13, .6f, .12f); Fx.Ring(Center, Velocity.normalized, .5f, 7, .5f, Fx.White, Fx.Teal*.6f, .16f); Cam.Quake(Center, .5f, 30); Shatter(); }
            Vector3 target = dir*top; float acc = dir.sqrMagnitude < .02f ? 2.6f : boosting ? 2.1f : 3.2f; Vector3 old = Velocity; Velocity = Kit.Damp(Velocity, target, acc, dt); if (dir.sqrMagnitude < .02f) Velocity.y += Mathf.Sin(Time.time*2)*.4f*dt; Vector3 lat = Quaternion.Inverse(Quaternion.Euler(0, face, 0))*((Velocity-old)/Mathf.Max(dt, .001f)); Bank = Kit.Damp(Bank, Mathf.Clamp(lat.x*1.7f, -62, 62)*Mathf.InverseLerp(4, 22, Velocity.magnitude), 6, dt);
            Vector3 before = Velocity; var f = cc.Move(Velocity*dt); fallSpeed = -before.y; Grounded = false; if (f != CollisionFlags.None && before.magnitude > 9) { if ((f & CollisionFlags.Below) != 0 && Kit.Ground(transform.position, out var h, 1, 1.2f)) { Flying = false; bool boosted = boosting; boosting = false; if (before.y < -20 && (boosted || Controls.Held("down"))) { slamming = true; fallSpeed = -before.y; Grounded = true; Land(h); return; } Sweep(Vector3.down*.1f, true); Velocity = Kit.Flat(before)*.5f; Rig.Do("land", 1.2f); return; } if (before.magnitude > 34) { Cam.Quake(Center, .4f, 20); Fx.Impact(Center+before.normalized*.5f, -before.normalized, 0, 0, true); Sfx.Play("crash", Center, .5f); } Vector3 wn = bumpN.sqrMagnitude > .1f ? bumpN : -before.normalized; Velocity = Vector3.ProjectOnPlane(before, wn)*(before.magnitude > 34 ? .6f : .9f)+wn*2; bumpN = Vector3.zero; }
            else if (vert < 0 && !boosting && Physics.Raycast(transform.position+Vector3.up*.3f, Vector3.down, .55f, L.Solid, QueryTriggerInteraction.Ignore)) { Flying = false; Sweep(Vector3.down*.4f, true); Rig.Do("land"); Sfx.Play("land_soft", transform.position); }
            if (Kit.Ground(transform.position, out var gr, 0, 7) && Velocity.magnitude > 24 && Kit.Chance(dt*30)) Fx.Emit(Puff.Dust, gr.point, Vector3.up, .6f, 1, 4, 1.1f, 1, new Color(.8f, .76f, .69f, .45f));
        }
        void Shatter() { foreach (var t in Combat.Targets.ToArray()) if (t.Side == 2 && t.Alive && (t.Center-Center).sqrMagnitude < 150) t.Take(new Hit { Damage = 40, Dir = (t.Center-Center).normalized, Kind = Element.Shock, FromHero = true, Push = 8 }); }

        void Land(RaycastHit h)
        {
            float v = fallSpeed; airTime = 0; wallTime = 0; bool slam = slamming || v > 30 && Armored && !Controls.Held("jump"); if (!slam && Recover(h, v)) return; slamming = false; Flying = false; boosting = false; Velocity = Kit.Flat(Velocity)*(slam ? 0 : 1); fallSpeed = 0; if (slam) { Slam(h, Mathf.InverseLerp(20, 75, v)); return; }
            if (v > 13) { Rig.Do("land"); Sfx.Play(v > 20 ? "land_heavy" : "land_soft", h.point); Cam.Punch(1); if (v > 24 && !Armored) Take(new Hit { Damage = (v-22)*7, Dir = Vector3.up, Kind = Element.Impact }); } else if (v > 5) Sfx.Play("land_soft", h.point, .4f); Fx.Emit(Puff.Dust, h.point, Vector3.up, .8f, 4, 2, .4f, .7f, new Color(.8f, .75f, .67f, .4f));
        }
        void Slam(RaycastHit h, float k)
        {
            bool meteor = Game.Profile.Has("meteor"); float r = (6+6*k)*(meteor ? 1.5f : 1); Rig.Do("land_hero"); landLock = .7f; Busy_(.55f); Invulnerable = Mathf.Max(Invulnerable, .6f); Sfx.Play("hammer_slam", h.point, 1, 1, 20); Sfx.Play("shockwave", h.point, 1, 1, 25); Fx.Ring(h.point, h.normal, .5f, r*1.25f, .7f, Fx.White, Fx.Teal, .18f); Fx.Ring(h.point, h.normal, .3f, r*.8f, .5f, Fx.Amber, Fx.Coral, .3f); Fx.Warp(h.point+Vector3.up, r*1.6f, .5f, .11f); Fx.Scorch(h.point, h.normal, r*.9f, Fx.Teal);
            Fx.Emit(Puff.Dust, h.point, Vector3.up, .8f, 34, 9, 1.8f, 1.7f, new Color(.8f, .75f, .67f, .7f), 1.5f); Fx.Emit(Puff.Chip, h.point, Vector3.up, .5f, 34, 11, .16f, 2.2f, Color.white, 1.5f); Fx.Emit(Puff.Spark, h.point, Vector3.up, .7f, 40, 14, .07f, .7f, Fx.Teal); Fx.Light(h.point+Vector3.up, Fx.Teal, 60, 26, .5f); Cam.Quake(h.point, .7f+.3f*k, 50); Game.HitStop(.07f); Look_();
            Foe.MakeNoise(h.point, 60); int n = Combat.Blast(h.point+Vector3.up*.5f, r, (110+140*k)*Power, true, Element.Impact, 20, meteor ? 160 : 90, Guns.Hit); Game.Report("slam"); if (n > 2) Hud.Note($"Shockwave hit {n}");
        }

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
            string hold = Blade.Blocking ? "block" : Blade.Swinging || Busy || climb > 0 || Guns.Inspecting ? null : aim ? Guns.AimClip : gun && Grounded && Speed < 7 ? "ready" : null; r.Hold(hold, 1, aim ? .08f : .2f); float yaw = Mathf.DeltaAngle(face, Cam.Yaw); r.Aim = new Vector2(aim ? yaw : Mathf.Clamp(yaw, -50, 50)*.0f, -Cam.Pitch); r.AimWeight = Kit.Damp(r.AimWeight, aim ? 1 : 0, 14, dt); r.LeftHand = Guns.Support; r.LeftHandWeight = Kit.Damp(r.LeftHandWeight, Guns.Support && hold != null && hold != "block" && !Guns.Reloading && !Guns.Inspecting && !Blade.Swinging ? 1 : 0, 12, dt); r.Tick(dt);
        }
    }

    /// <summary>Marks moving geometry that carries the player.</summary>
    public class Mover : MonoBehaviour { }
}
