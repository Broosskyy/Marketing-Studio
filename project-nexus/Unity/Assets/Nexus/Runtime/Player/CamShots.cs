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
        void Photo(float dt)
        {
            var l = Controls.Look;
            Yaw += l.x;
            Pitch = Mathf.Clamp(Pitch-l.y, -89, 89);
            transform.rotation = Quaternion.Euler(Pitch, Yaw, 0);
            var m = Controls.Move;
            float up = (Controls.Held("jump") ? 1 : 0)-(Controls.Held("down") ? 1 : 0), pace = Controls.Held("boost") ? 24 : 6;
            Vector3 d = Vector3.ClampMagnitude(transform.right*m.x+transform.forward*m.y+Vector3.up*up, 1)*pace*dt;
            float far = d.magnitude;
            if (far < 1e-5f) return;
            Vector3 p = transform.position+d/far*Way(transform.position, d/far, far, Ball, Walls, null);
            if (Game.Hero) p = Game.Hero.Center+Vector3.ClampMagnitude(p-Game.Hero.Center, Leash);
            transform.position = p;
        }
    }
}
