using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace Nexus
{
    /// <summary>
    /// The one camera of the game. Title, directed shots, showroom orbit and photo flight have their own paths. Everything that is played goes through the rig:
    /// the situation (CameraModes) gives distance, shoulder, height and field of view for the body worn (CameraDef), followers without overshoot lead there,
    /// and a boom that looks a moment ahead keeps the view out of walls, vehicles and large creatures. How the boom is kept free is in CamBoom.cs.
    /// </summary>
    [DefaultExecutionOrder(200)]
    public sealed partial class Cam : MonoBehaviour
    {
        public static Camera View;
        public static Cam I;
        public static float Yaw, Pitch, Roll;
        /// <summary>Seat of a vehicle that is being driven, with its distance and height.</summary>
        public static Transform Ride;
        public static float RideDist = 7, RideHeight = 2.2f;
        /// <summary>Shoulder the camera looks over: 1 right, -1 left.</summary>
        public static float Shoulder = 1;
        public static Vector3 Forward => View ? View.transform.forward : Vector3.forward;
        public static Vector3 Position => View ? View.transform.position : Vector3.zero;
        /// <summary>Name of the situation the camera is in, for tests and tools.</summary>
        public static string Mode => I && I.mode != null ? I.mode.Id : "";
        /// <summary>Length of this picture in seconds. Recorded films advance in fixed steps, everything else in real ones, also while the game runs slowly.</summary>
#if NEXUS_SIM
        public static float Step => Time.unscaledDeltaTime;
#else
        public static float Step => Mathf.Min(.1f, Time.captureDeltaTime > 0 ? Time.captureDeltaTime : Time.unscaledDeltaTime);
#endif

        static float trauma;
        CameraMode mode;
        CameraMode next;
        float nextT, blend = .6f;
        /// <summary>The place looked at, still with a small lag behind the body.</summary>
        Follow px, py, pz;
        /// <summary>What is left of a jump through space, see Glide.</summary>
        Follow ox, oy, oz;
        Follow far, side, up, fov, tilt, lift;
        float kickP, kickV, still;
        bool away = true;

        public static void Create(Transform root)
        {
            var go = new GameObject("Camera");
            go.transform.SetParent(root);
            go.tag = "MainCamera";
            View = go.AddComponent<Camera>();
            I = go.AddComponent<Cam>();
            go.AddComponent<AudioListener>();
            View.nearClipPlane = Application.isMobilePlatform ? .12f : .1f;   // phones have fewer bits of depth
            View.farClipPlane = 2600;
            View.fieldOfView = 68;
            if (!go.TryGetComponent<UniversalAdditionalCameraData>(out var d)) d = go.AddComponent<UniversalAdditionalCameraData>();
            d.renderPostProcessing = true;
            d.antialiasing = Settings.Quality >= 1 ? AntialiasingMode.SubpixelMorphologicalAntiAliasing : AntialiasingMode.FastApproximateAntialiasing;
            d.renderShadows = true;
            Ride = null;
            Orbit = Free = false;
            Shoulder = 1;
            trauma = 0;
            Roll = 0;
            unit = 1;
        }

        // ---- shake and kick
        public static void Quake(Vector3 at, float amount, float range)
        {
            if (!View) return;
            float k = 1-Vector3.Distance(at, View.transform.position)/range;
            if (k <= 0) return;
            trauma = Mathf.Min(1, trauma+amount*k);
            Controls.Rumble(amount*k*.8f, amount*k*.5f, .18f);
        }
        /// <summary>The hero is about to jump through space by so much: the view glides after instead of jumping along.</summary>
        public static void Glide(Vector3 by)
        {
            if (!I) return;
            I.px.X += by.x;
            I.py.X += by.y;
            I.pz.X += by.z;
            I.ox.X -= by.x;
            I.oy.X -= by.y;
            I.oz.X -= by.z;
        }
        public static void Punch(float degrees) { if (I) I.kickV += degrees*22*Settings.Shake*(Access.Still ? .35f : 1); }
        void Shake(float dt)
        {
            trauma = Mathf.MoveTowards(trauma, 0, dt*1.5f);
            float s = trauma*trauma*Settings.Shake*(Access.Still ? .3f : 1);
            if (s < .001f) return;
            float t = Time.unscaledTime*24;
            float N(float o) => Mathf.PerlinNoise(t+o, o*3.1f)*2-1;
            transform.rotation *= Quaternion.Euler(N(1)*4.5f*s, N(7)*4.5f*s, N(13)*6*s);
            Vector3 push = transform.TransformVector(new Vector3(N(21), N(31), 0)*.18f*s*unit);
            // The push must not carry the view into the wall it stands next to.
            float most = push.magnitude;
            if (most > .001f) transform.position += push/most*Way(transform.position, push/most, most, Slim, Walls, null);
        }

        // ---- looking
        public static void Face(Vector3 dir)
        {
            Yaw = Mathf.Atan2(dir.x, dir.z)*Mathf.Rad2Deg;
            Pitch = -Mathf.Asin(Mathf.Clamp(dir.normalized.y, -1, 1))*Mathf.Rad2Deg;
        }
        public static bool OnScreen(Vector3 p, out Vector2 view)
        {
            var v = View.WorldToViewportPoint(p);
            view = v;
            return v.z > 0 && v.x > 0 && v.x < 1 && v.y > 0 && v.y < 1;
        }
        /// <summary>Stand behind the hero at once, without any movement left from before. After a teleport or a cut.</summary>
        public static void Snap()
        {
            if (!I || !Game.Hero || !View) return;
            // Getting out of a vehicle puts the hero beside it: that is a step, not a journey.
            Vector3 at = Game.Hero.transform.position;
            if (I.rode && !Ride && !I.away && (at-I.rode.position).sqrMagnitude < 150)
            {
                I.px.Set(at.x);
                I.py.Set(at.y);
                I.pz.Set(at.z);
                return;
            }
            I.kickP = I.kickV = 0;
            I.yawV.Set(0);
            I.pitchV.Set(0);
            I.lockYaw.Set(0);
            I.lockPitch.Set(0);
            Roll = 0;
            I.oldYaw = Yaw;
            I.oldPitch = Pitch;
            I.mode = I.next = null;
            I.Track(Game.Hero, 0);
        }

        /// <summary>Share of the turning speed that is left while aiming with this magnification, with the player's own settings for aiming and for scopes.</summary>
        public static float Slow(float zoom) => (zoom > 3 ? Settings.ZoomSpeed : zoom > 1 ? Settings.AimSpeed : 1)/zoom;

        /// <summary>Milliseconds the camera took for the last picture.</summary>
        public static double Cost;
        void LateUpdate()
        {
            long began = System.Diagnostics.Stopwatch.GetTimestamp();
            Frame();
            Cost = (System.Diagnostics.Stopwatch.GetTimestamp()-began)*1000.0/System.Diagnostics.Stopwatch.Frequency;
        }
        void Frame()
        {
            float dt = Step;
            var h = Game.Hero;
            if (Title || directing || Orbit || Free)
            {
                // Whoever looked through a scope just now is a whole person in the next shot.
                if (!away && h && !Ride) Through(h, false, false);
                Solid();
                away = true;
                if (Title) return;
                if (directing) Shoot(dt);
                else if (Orbit) Around(dt);
                else Photo(dt);
                return;
            }
            if (!h) return;
            if (away)
            {
                away = false;
                Snap();
            }
            Turn(h, dt);
            Kit.Spring(ref kickP, ref kickV, 0, 4, .7f, dt);
            Track(h, dt);
            Shake(dt);
        }

        Follow lockYaw, lockPitch;
        void Turn(Hero h, float dt)
        {
            var look = Controls.Look;
            bool mine = look.sqrMagnitude > 1e-6f;
            still = mine ? 0 : still+dt;
            float zoom = h.Aiming && !Ride ? h.Guns.Zoom : 1;
            look = Access.Aid(look, transform, dt)*Slow(zoom);
            Yaw += look.x;
            Pitch = Mathf.Clamp(Pitch-look.y, -86, 86);
            if (h.Dead)
            {
                Yaw += 7*dt;                                    // a slow walk around whoever was knocked out
                Pitch = Mathf.Lerp(Pitch, 24, 1-Mathf.Exp(-1.4f*dt));
                return;
            }
            if (Ride) return;
            if (h.Lock != null && h.Lock.Alive && Controls.Look.sqrMagnitude < 4) Keep(h, dt);
            else
            {
                lockYaw.Set(0);
                lockPitch.Set(0);
                Trail(h, dt);
            }
        }
        /// <summary>Hold a locked target in view. The view speeds up and slows down softly, also when the target leaps to the other side.</summary>
        void Keep(Hero h, float dt)
        {
            Vector3 d = h.Lock.Center-new Vector3(px.X, py.X, pz.X);
            if (d.sqrMagnitude < .5f*unit*unit) return;
            float yaw = Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg, pitch = Mathf.Clamp(-Mathf.Asin(d.normalized.y)*Mathf.Rad2Deg+5, -55, 40);
            lockYaw.X = Mathf.DeltaAngle(yaw, Yaw);
            lockPitch.X = Mathf.DeltaAngle(pitch, Pitch);
            float before = lockYaw.X;
            lockYaw.To(0, .38f, dt);
            lockPitch.To(0, .5f, dt);
            // A target right overhead or underfoot changes sides in an instant, the view does not.
            float close = Mathf.InverseLerp(1, 4, Kit.Flat(d).magnitude/unit), most = 280*dt*close;
            float turn = lockYaw.X-before;
            if (Mathf.Abs(turn) > most) { turn = Mathf.Sign(turn)*most; lockYaw.V = Mathf.Clamp(lockYaw.V, -280, 280); }
            Yaw += turn;
            Pitch = pitch+lockPitch.X;
        }
        /// <summary>Option for pad and touch: the view comes round behind a walking hero while nobody steers it.</summary>
        void Trail(Hero h, float dt)
        {
            if (Settings.AutoFollow <= 0 || !(Controls.Pad || Controls.Touch) || still < 1.1f || h.Aiming || h.Flying || h.Climbing || h.Speed < h.Body.Move.Run*.23f) return;
            float off = Mathf.DeltaAngle(Yaw, Mathf.Atan2(h.Velocity.x, h.Velocity.z)*Mathf.Rad2Deg);
            if (Mathf.Abs(off) > 150) return;                 // walking towards the camera is no wish to turn round
            float ease = Mathf.Clamp01((still-1.1f)*1.5f), rate = Settings.AutoFollow > 1 ? 85 : 45;
            Yaw += Mathf.Sin(off*Mathf.Deg2Rad)*rate*ease*Mathf.Clamp01(h.Speed/h.Body.Move.Run)*dt;
            Pitch = Mathf.Lerp(Pitch, 8, 1-Mathf.Exp(-.5f*ease*dt));
        }

        // ---- the situation
        Form form;
        bool changing;
        float foeT;
        int foes;
        ITarget large;
        /// <summary>Enemies that are awake nearby and the largest of them. Looked up four times a second.</summary>
        void Threats(Hero h, float dt)
        {
            if ((foeT -= dt) > 0 && dt > 0) return;
            foeT = .25f;
            foes = 0;
            large = null;
            foreach (var f in Foe.All)
            {
                if (!f || !f.Alive || !f.Awake) continue;
                float d = (f.Center-h.Center).sqrMagnitude;
                if (d > 1600) continue;
                if (d < 484) foes++;
                if (f.Tier >= 3 && (large == null || f.Radius > large.Radius)) large = f;
            }
            if (Mawgrid.Now && Mawgrid.Now.Alive && (Mawgrid.Now.transform.position-h.transform.position).sqrMagnitude < 4900) large = Mawgrid.Now; if (BridgeToll.Now && BridgeToll.Now.Alive) large = BridgeToll.Now;
        }
        CameraMode Choose(Hero h)
        {
            if (h.Dead) return CameraModes.Down;
            if (h.Suit.Busy || h.Shifting || changing) return CameraModes.Change;
            if (h.Aiming)
            {
                var w = h.Guns.Def;
                if (h.Guns.Zoom > 3) return CameraModes.Scope;
                if (w == null || w.Aim == "aim_pistol") return CameraModes.AimLight;
                return w.Mode == FireMode.Projectile || w.Mode == FireMode.Charge ? CameraModes.AimHeavy : CameraModes.Aim;
            }
            if (h.Hooked) return CameraModes.Line;
            if (h.Climbing) return CameraModes.Climb;
            if (h.Flying) return h.Boosting && h.Velocity.sqrMagnitude > h.Body.Move.Fly*h.Body.Move.Fly*1.44f ? CameraModes.Fast : CameraModes.Fly;
            if (h.WallSide != 0) return CameraModes.Wall;
            if (h.Sliding) return CameraModes.Slide;
            if (h.Crouched) return CameraModes.Crouch;
            if (large is BridgeToll t && t.Phase < 3 && t.Doing != BridgeToll.Act.Stuck && h.Grounded) return CameraModes.Deck;
            if (large is Mawgrid || large is BridgeToll) return CameraModes.Giant;
            if (h.Lock != null && h.Lock.Alive) return CameraModes.Lock;
            if (large != null) return CameraModes.Boss;
            if (h.Blade.Swinging) return CameraModes.Melee;
            if (!h.Grounded && h.Velocity.y < -15) return CameraModes.Fall;
            if (foes > 0) return CameraModes.Fight;
            var m = h.Body.Move;
            return h.Speed > (m.Run+m.Sprint)*.5f ? CameraModes.Sprint : CameraModes.Explore;
        }
        static bool Quick(CameraMode m) => m == null || m.Base == CameraBase.Aim || m == CameraModes.Slide || m == CameraModes.Crouch || m == CameraModes.Climb || m == CameraModes.Line;
        /// <summary>A situation has to last a moment before the camera answers it, except for what the player chose with a button.</summary>
        void Situation(Hero h, float dt)
        {
            Threats(h, dt);
            // A change of form is a moment of its own as long as the hero is busy with it.
            if (h.Form != form)
            {
                form = h.Form;
                changing = dt > 0 && h.Busy;
            }
            else changing &= h.Busy;
            var m = Choose(h);
            if (m == mode) { next = m; return; }
            if (m != next) { next = m; nextT = 0; }
            nextT += dt;
            if (mode != null && !Quick(m) && nextT < .16f) return;
            bool aim = m.Base == CameraBase.Aim || mode != null && mode.Base == CameraBase.Aim;
            blend = aim ? Mathf.Min(.3f, m.Enter) : m.Enter;
            mode = m;
        }

        // ---- the rig
        /// <summary>Follow a goal. With a step of 0 it is reached at once.</summary>
        static void Lead(ref Follow f, float goal, float seconds, float dt)
        {
            if (dt <= 0) f.Set(goal);
            else f.To(goal, seconds, dt);
        }
        static readonly float[] distances = { .84f, 1, 1.24f };
        /// <summary>One step of the rig, with a step of 0 everything stands where it belongs at once.</summary>
        void Track(Hero h, float dt)
        {
            if (Ride) { Drive(dt); return; }
            var body = h.Body.Camera;
            Situation(h, dt);
            var m = mode;
            Scale(body.Height/1.52f);
            float speed = h.Velocity.magnitude, boost = Mathf.InverseLerp(h.Body.Move.Fly*.92f, h.Body.Move.BoostMost*.9f, speed), motion = Access.Still ? .2f : 1, zoom = h.Guns.Zoom;
            bool aim = m.Base == CameraBase.Aim, scope = m == CameraModes.Scope;

            float dist = (aim ? body.AimDistance : m.Base == CameraBase.Fly ? body.FlyDistance+boost*body.FlyMore : body.Distance)*m.Distance+m.More+(h.Guise?.Farther ?? 0);
            if (!aim) dist *= distances[Mathf.Clamp(Settings.CamDistance, 0, 2)];
            if (m == CameraModes.Boss && large != null) dist += Mathf.Clamp((large.Radius-.8f)*1.1f, 0, 3);
            // From the view of a giant to the one over the shoulder is a long way: it takes longer instead of getting faster.
            Lead(ref far, dist, Mathf.Max(blend, Mathf.Abs(dist-far.X)*.075f/unit), dt);
            Lead(ref side, (aim ? body.AimSide : body.Side)*m.Side*Side(dt), aim ? .22f : .35f, dt);
            Lead(ref up, body.Height+m.Height*unit, Mathf.Min(blend, .4f), dt);

            float wide = Settings.Fov;
            if (aim) wide = Mathf.Clamp(Settings.Fov/zoom, 9, 90);
            else
            {
                float k = m == CameraModes.Sprint ? Mathf.InverseLerp(h.Body.Move.Run, h.Body.Move.Sprint, h.Speed) : 1;
                wide += (m.Fov*k+(m.Base == CameraBase.Fly ? boost*15 : 0))*motion;
                wide += 8*tight;                                // small rooms get a wider view instead of a camera in the wall
            }
            Lead(ref fov, wide, aim ? .26f : Mathf.Max(.5f, blend), dt);
            Lead(ref tilt, (h.Flying ? -h.Bank*.24f : h.WallSide*m.Roll)*motion, .7f, dt);
            Roll = tilt.X;
            Look.Speed = Kit.Damp(Look.Speed, h.Flying ? boost*motion : 0, 4, dt);

            Vector3 at = Pivot(h, m, dt);
            // What the hero wants and what becomes of it: along a wall these are two things.
            pace = h.Velocity;
            Vector3 foot = h.transform.position;
            went = dt <= 0 || rode != Ride ? pace : (foot-was-h.Carried)/dt;
            was = foot;
            Boom(h, at, dt);
            Open();
            Vector3 head = h.transform.position+Vector3.up*(h.Low ? up.X : body.Height+.06f*unit);
            bool eye = scope && far.X < body.AimDistance*.6f;
            Through(h, eye || Vector3.Distance(transform.position, head) < body.Near*.36f, eye);
            Thin(h, !scope, dt);
        }
        /// <summary>Another size of body: the lens comes as close as the body is small, near plane and dissolving of what is right before it go along.</summary>
        static void Scale(float to)
        {
            if (Mathf.Abs(to-unit) < 1e-4f) return;
            unit = to;
            View.nearClipPlane = (Application.isMobilePlatform ? .12f : .1f)*Mathf.Min(1, unit);
            Shader.SetGlobalFloat("_NxNearBy", Mathf.Min(1, unit));
        }
        /// <summary>
        /// Pressed against the hero by a wall the lens would see nothing but the back of the suit and what hangs on it. Body and gear are drawn in a thin pattern
        /// then: the outline stays, the way ahead can be seen.
        /// </summary>
        void Thin(Hero h, bool on, float dt)
        {
            Vector3 foot = h.transform.position, lens = transform.position;
            float tall = h.Low ? up.X : h.Body.Height;
            Vector3 near = new Vector3(foot.x, Mathf.Clamp(lens.y, foot.y+.2f*tall, foot.y+.95f*tall), foot.z);
            float to = on ? .8f*Mathf.InverseLerp(1.2f, .75f, Vector3.Distance(lens, near)/unit) : 0;
            Thinned = dt <= 0 ? to : Kit.Damp(Thinned, to, 11, dt);
            Shader.SetGlobalFloat("_NxOwn", Thinned < .01f ? 0 : Thinned);
        }
        static void Solid()
        {
            if (Thinned == 0) return;
            Thinned = 0;
            Shader.SetGlobalFloat("_NxOwn", 0);
        }
        /// <summary>Share of the own body that is not drawn, 0 to 0.8.</summary>
        public static float Thinned { get; private set; }
        bool eyed;
        /// <summary>The body is not drawn while the lens is inside the head, the weapon not while the view goes through its scope.</summary>
        void Through(Hero h, bool body, bool gun)
        {
            h.Fade(body);
            if (gun == eyed) return;
            eyed = gun;
            h.Guns.Show(!gun);
        }
        void Open()
        {
            View.fieldOfView = fov.X;
            half = Mathf.Atan(Mathf.Tan(fov.X*.5f*Mathf.Deg2Rad)*View.aspect)*Mathf.Rad2Deg;
        }

        /// <summary>
        /// The place looked at follows the body with a small lag, which takes the edge off steps, stairs and landings. What the ground does to the hero (lifts,
        /// moving plates) is taken over directly, otherwise the picture trembles on them. However fast the body is, the lag stays short.
        /// </summary>
        Vector3 Pivot(Hero h, CameraMode m, float dt)
        {
            Vector3 foot = h.transform.position;
            Vector3 by = h.Carried;
            if (dt <= 0)
            {
                px.Set(foot.x);
                py.Set(foot.y);
                pz.Set(foot.z);
                return foot+Vector3.up*up.X;
            }
            px.X += by.x;
            py.X += by.y;
            pz.X += by.z;
            px.To(foot.x, m.Lag, dt);
            py.To(foot.y, m.Rise, dt);
            pz.To(foot.z, m.Lag, dt);
            Vector3 flat = new Vector3(foot.x-px.X, 0, foot.z-pz.X);
            float l = flat.magnitude, high = foot.y-py.X, most = (h.Flying ? 2.4f : 1.1f)*unit, rise = (h.Flying ? 1.6f : 1)*unit;
            if (l > .001f) flat /= 1+l/most;
            high /= 1+Mathf.Abs(high)/rise;
            return foot-flat+Vector3.up*(up.X-high);
        }

        void Drive(float dt)
        {
            Solid();
            Scale(1);
            Vector3 at = Ride.position;
            var body = Ride.GetComponentInParent<Rigidbody>();
            // Mech and board move without a speed of their physics body, theirs is measured.
            if (dt > 0) went = Vector3.Lerp(rode == Ride ? went : Vector3.zero, rode == Ride ? (at-was)/dt : Vector3.zero, 1-Mathf.Exp(-14*dt));
            was = at;
            if (body && body.linearVelocity.sqrMagnitude > .2f) went = body.linearVelocity;
            pace = went;
            float v = went.magnitude, motion = Access.Still ? .3f : 1;
            if (mode != CameraModes.Ride) { mode = next = CameraModes.Ride; py.Set(at.y); }
            Lead(ref far, RideDist+v*.03f, .8f, dt);
            Lead(ref side, 0, .4f, dt);
            Lead(ref fov, Settings.Fov+Mathf.Min(18, v*.34f)*motion, .9f, dt);
            Lead(ref tilt, 0, .4f, dt);
            Roll = tilt.X;
            Look.Speed = Kit.Damp(Look.Speed, Mathf.InverseLerp(35, 75, v)*motion, 3, dt);
            // The springs of the vehicle stay in the vehicle, jumps and hills go through.
            py.To(at.y, .2f, dt);
            float high = at.y-py.X;
            high /= 1+Mathf.Abs(high)/.7f;
            Boom(null, at+Vector3.up*(RideHeight-high), dt);
            Open();
        }
    }
}
