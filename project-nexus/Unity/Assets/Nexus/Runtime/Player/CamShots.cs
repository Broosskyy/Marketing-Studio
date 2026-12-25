using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>What the camera does when it does not follow anybody: directed shots, the orbit of showroom and character pages, photo flight.</summary>
    public sealed partial class Cam
    {
        // ---- directed shots
        public struct Shot
        {
            public Vector3 A, B, LookA, LookB;
            public float Time, FovA, FovB;
            public Transform Follow;
        }
        readonly Queue<Shot> shots = new Queue<Shot>();
        Shot shot;
        float shotT;
        bool directing;
        Action after;
        public static bool Directing => I && I.directing;

        /// <summary>Run directed shots, then hand back. Input stays locked while they play.</summary>
        public static void Direct(Action done, params Shot[] list)
        {
            I.shots.Clear();
            foreach (var s in list) I.shots.Enqueue(s);
            I.after = done;
            I.directing = true;
            I.Next();
            Controls.Locked = true;
        }
        void Next()
        {
            if (shots.Count > 0)
            {
                shot = shots.Dequeue();
                shotT = 0;
                return;
            }
            directing = away = false;
            Controls.Locked = Game.Paused;
            Snap();
            var a = after;
            after = null;
            a?.Invoke();
        }
        public static void Skip()
        {
            if (!Directing) return;
            I.shots.Clear();
            I.Next();
        }
        void Shoot(float dt)
        {
            shotT += Mathf.Min(dt, .05f);
            float k = Kit.Ease(shotT/shot.Time), a = shot.FovA > 0 ? shot.FovA : 50, b = shot.FovB > 0 ? shot.FovB : a;
            Vector3 o = shot.Follow ? shot.Follow.position : Vector3.zero, at = o+Vector3.Lerp(shot.LookA, shot.LookB, k);
            transform.position = o+Vector3.Lerp(shot.A, shot.B, k);
            transform.rotation = Quaternion.LookRotation(at-transform.position);
            View.fieldOfView = Mathf.Lerp(a, b, k);
            Shake(dt);
            if (shotT >= shot.Time) Next();
        }

        // ---- around a figure
        public static bool Orbit, Title;
        public static Vector3 OrbitAt;
        public static float OrbitDist = 4, OrbitYaw, OrbitPitch = 8;
        void Around(float dt)
        {
            var l = Controls.Look;
            OrbitYaw += l.x;
            OrbitPitch = Mathf.Clamp(OrbitPitch-l.y, -25, 70);
            transform.rotation = Quaternion.Euler(OrbitPitch, OrbitYaw, 0);
            Vector3 back = -transform.forward;
            float free = OrbitDist, near = OrbitDist*.45f;
            // Stay in front of columns and walls.
            if (Physics.SphereCast(OrbitAt+back*near, .35f, back, out var pillar, OrbitDist-near, L.Sight, QueryTriggerInteraction.Ignore)) free = near+pillar.distance;
            transform.position = Kit.Damp(transform.position, OrbitAt+back*free, 14, dt);
            View.fieldOfView = Kit.Damp(View.fieldOfView, 34, 8, dt);
        }

        // ---- photo flight
        /// <summary>The camera flies on its own. The place it started from is kept as centre, so that nobody leaves the loaded surroundings.</summary>
        public static bool Free;
        const float Leash = 40;
        /// <summary>Opening of the free camera in degrees.</summary>
        public static float Lens = 60;
        Follow flyX, flyY, flyZ;
        /// <summary>Start the free camera where the view is now.</summary>
        public static void Release()
        {
            if (!View || !Game.Hero) return;
            Free = true;
            Lens = Settings.Fov;
            Roll = 0;
            I.flyX.Set(0);
            I.flyY.Set(0);
            I.flyZ.Set(0);
            Game.Hero.Fade(false);
            Solid();
        }
        /// <summary>One step of the free camera. Refused when it would end too close to a wall. Whoever starts close to one gets away from it.</summary>
        static bool Move(ref Vector3 p, Vector3 d)
        {
            float l = d.magnitude;
            if (l < 1e-6f) return true;
            Vector3 to = p+d/l*Way(p, d/l, l, Ball, Walls, null);
            if (Touches(to, Ball*(Touches(p, Ball*.9f, Walls, null) ? .4f : .9f), Walls, null)) return false;
            p = to;
            return true;
        }
        void Photo(float dt)
        {
            Controls.Pilot(out var l, out var m, out float up, out bool fast, out bool lens);
            if (Controls.Raw("scroll_up")) Lens = Mathf.Max(15, Lens-5);
            if (Controls.Raw("scroll_down")) Lens = Mathf.Min(95, Lens+5);
            float open = lens ? Mathf.Min(Lens, 28) : Lens;
            fov.To(open, .25f, dt);
            View.fieldOfView = fov.X;
            l *= Mathf.Min(1, fov.X/60);
            Yaw += l.x;
            Pitch = Mathf.Clamp(Pitch-l.y, -89, 89);
            transform.rotation = Quaternion.Euler(Pitch, Yaw, 0);
            Vector3 want = Vector3.ClampMagnitude(transform.right*m.x+transform.forward*m.y+Vector3.up*up, 1)*(fast ? 18 : 5);
            Vector3 d = new Vector3(flyX.To(want.x, .3f, dt), flyY.To(want.y, .3f, dt), flyZ.To(want.z, .3f, dt))*dt;
            float far = d.magnitude;
            if (far < 1e-5f) return;
            // Past a wall it slides along: the part of the way that leads into it is left out.
            Vector3 p = transform.position;
            if (!Move(ref p, d))
            {
                Move(ref p, new Vector3(d.x, 0, 0));
                Move(ref p, new Vector3(0, d.y, 0));
                Move(ref p, new Vector3(0, 0, d.z));
            }
            if (Game.Hero) p = Game.Hero.Center+Vector3.ClampMagnitude(p-Game.Hero.Center, Leash);
            transform.position = p;
        }
    }
}
