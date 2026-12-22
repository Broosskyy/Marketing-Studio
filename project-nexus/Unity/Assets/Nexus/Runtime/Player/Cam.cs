using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace Nexus
{
    /// <summary>One camera with modes for on foot, flight, vehicles, showroom orbit, free photo flight and directed shots.</summary>
    [DefaultExecutionOrder(200)]
    public sealed class Cam : MonoBehaviour
    {
        public static Camera View; public static Cam I; public static float Yaw, Pitch, Roll; static float trauma; float fov = 68, dist = 3.6f, side = .5f, blockDist = 99; Vector3 pivot, pivotV; float kickP, kickV; public static Transform Ride; public static float RideDist = 7, RideHeight = 2.2f;
        public struct Shot { public Vector3 A, B, LookA, LookB; public float Time, FovA, FovB; public Transform Follow; } readonly Queue<Shot> shots = new Queue<Shot>(); Shot shot; float shotT; bool directing; Action after; public static bool Directing => I && I.directing;
        public static bool Orbit, Title; public static Vector3 OrbitAt; public static float OrbitDist = 4, OrbitYaw, OrbitPitch = 8; public static bool Free; public static Vector3 Forward => View ? View.transform.forward : Vector3.forward; public static Vector3 Position => View ? View.transform.position : Vector3.zero;

        public static void Create(Transform root)
        {
            var go = new GameObject("Camera"); go.transform.SetParent(root); go.tag = "MainCamera"; View = go.AddComponent<Camera>(); I = go.AddComponent<Cam>(); go.AddComponent<AudioListener>(); View.nearClipPlane = .12f; View.farClipPlane = 2600; View.fieldOfView = 68; if (!go.TryGetComponent<UniversalAdditionalCameraData>(out var d)) d = go.AddComponent<UniversalAdditionalCameraData>(); d.renderPostProcessing = true; d.antialiasing = Settings.Quality >= 1 ? AntialiasingMode.SubpixelMorphologicalAntiAliasing : AntialiasingMode.FastApproximateAntialiasing; d.renderShadows = true; Ride = null; Orbit = Free = false; Shoulder = 1; trauma = 0; Roll = 0;
        }
        public static void Quake(Vector3 at, float amount, float range) { if (!View) return; float k = 1-Vector3.Distance(at, View.transform.position)/range; if (k > 0) { trauma = Mathf.Min(1, trauma+amount*k); Controls.Rumble(amount*k*.8f, amount*k*.5f, .18f); } }
        /// <summary>Shoulder the camera looks over: 1 right, -1 left.</summary>
        public static float Shoulder = 1; public static void Punch(float degrees) { if (I) I.kickV += degrees*22; }
        public static void Face(Vector3 dir) { Yaw = Mathf.Atan2(dir.x, dir.z)*Mathf.Rad2Deg; Pitch = -Mathf.Asin(Mathf.Clamp(dir.normalized.y, -1, 1))*Mathf.Rad2Deg; }
        public static void Snap() { if (!I || !Game.Hero) return; I.pivot = Game.Hero.transform.position+Vector3.up*1.5f; I.pivotV = Vector3.zero; I.blockDist = 99; I.Follow(0); }

        /// <summary>Run directed shots, then hand back. Input stays locked while they play.</summary>
        public static void Direct(Action done, params Shot[] list) { I.shots.Clear(); foreach (var s in list) I.shots.Enqueue(s); I.after = done; I.directing = true; I.Next(); Controls.Locked = true; }
        void Next() { if (shots.Count > 0) { shot = shots.Dequeue(); shotT = 0; return; } directing = false; Controls.Locked = Game.Paused; Snap(); var a = after; after = null; a?.Invoke(); }
        public static void Skip() { if (Directing) { I.shots.Clear(); I.Next(); } }

        void LateUpdate()
        {
            float dt = Time.unscaledDeltaTime; if (Title) return; if (directing) { shotT += Mathf.Min(dt, .05f); float k = Kit.Ease(shotT/shot.Time); Vector3 o = shot.Follow ? shot.Follow.position : Vector3.zero; transform.position = o+Vector3.Lerp(shot.A, shot.B, k); transform.rotation = Quaternion.LookRotation(o+Vector3.Lerp(shot.LookA, shot.LookB, k)-transform.position); View.fieldOfView = Mathf.Lerp(shot.FovA > 0 ? shot.FovA : 50, shot.FovB > 0 ? shot.FovB : shot.FovA > 0 ? shot.FovA : 50, k); Shake(dt); if (shotT >= shot.Time) Next(); return; }
            var l = Controls.Look; if (Orbit) { OrbitYaw += l.x; OrbitPitch = Mathf.Clamp(OrbitPitch-l.y, -25, 70); transform.rotation = Quaternion.Euler(OrbitPitch, OrbitYaw, 0); Vector3 back = -transform.forward; float room = OrbitDist, near = OrbitDist*.45f;
                if (Physics.SphereCast(OrbitAt+back*near, .35f, back, out var pillar, OrbitDist-near, L.Sight, QueryTriggerInteraction.Ignore)) room = near+pillar.distance;   // stay in front of columns and walls
                transform.position = Kit.Damp(transform.position, OrbitAt+back*room, 14, dt); View.fieldOfView = Kit.Damp(View.fieldOfView, 34, 8, dt); return; }
            if (Free) { Yaw += l.x; Pitch = Mathf.Clamp(Pitch-l.y, -89, 89); transform.rotation = Quaternion.Euler(Pitch, Yaw, 0); var m = Controls.Move; float s = (Controls.Held("boost") ? 40 : 10)*dt; transform.position += (transform.right*m.x+transform.forward*m.y+Vector3.up*((Controls.Held("jump") ? 1 : 0)-(Controls.Held("down") ? 1 : 0)))*s; return; }
            var h = Game.Hero; float zoom = h && h.Aiming ? h.Guns.Zoom : 1; l = Access.Aid(l, transform, dt); Yaw += l.x/zoom; Pitch = Mathf.Clamp(Pitch-l.y/zoom, -86, 86); Kit.Spring(ref kickP, ref kickV, 0, 4, .7f, dt); if (h) Follow(dt); Shake(dt);
        }

        void Follow(float dt)
        {
            var h = Game.Hero; if (Ride) { Vector3 at = Ride.position+Vector3.up*RideHeight; pivot = at; var body = Ride.GetComponentInParent<Rigidbody>(); float v = body ? body.linearVelocity.magnitude : 0; dist = Kit.Damp(dist, RideDist+v*.03f, 4, dt); fov = Kit.Damp(fov, Settings.Fov+Mathf.Min(22, v*.4f), 4, dt); Look.Speed = Kit.Damp(Look.Speed, Mathf.InverseLerp(35, 75, v), 3, dt); Place(0, dt); return; }
            if (h.Lock != null && h.Lock.Alive && Controls.Look.sqrMagnitude < 4) { var d = h.Lock.Center-pivot; Yaw = Mathf.LerpAngle(Yaw, Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg, 1-Mathf.Exp(-6*dt)); Pitch = Mathf.LerpAngle(Pitch, -Mathf.Asin(d.normalized.y)*Mathf.Rad2Deg+4, 1-Mathf.Exp(-5*dt)); }
            Vector3 want = h.transform.position+Vector3.up*(h.Flying ? 1.15f : h.Sliding ? 1.0f : h.Crouched ? 1.12f : 1.52f); float lag = h.Flying ? 11 : 20; pivot = dt == 0 ? want : Kit.Damp(pivot, want, lag, dt); if ((pivot-want).sqrMagnitude > 16) pivot = want-(want-pivot).normalized*4;
            float sp = h.Velocity.magnitude, boost = Mathf.InverseLerp(20, 70, sp); bool aim = h.Aiming; float scoped = h.Guns.Zoom; bool giant = !aim && Mawgrid.Now && (Mawgrid.Now.transform.position-h.transform.position).sqrMagnitude < 3600; float far = giant ? 4.4f : 0; if (giant) side = Kit.Damp(side, .9f, 9, dt); dist = Kit.Damp(dist, far+(aim ? (scoped > 3 ? .3f : 1.75f) : h.Flying ? 4.3f+boost*2.2f : h.Form == Form.Civilian ? 3.1f : 3.7f), aim ? 14 : 6, dt); side = Kit.Damp(side, (aim ? (scoped > 3 ? .1f : .55f) : h.Flying ? .25f : .48f)*Shoulder, 9, dt); fov = Kit.Damp(fov, aim ? Mathf.Clamp(Settings.Fov/scoped, 9, 90) : Settings.Fov+(h.Flying ? 6+boost*24 : Mathf.InverseLerp(8, 13, sp)*7+(h.Hooked || h.Sliding ? 5 : 0)), aim ? 16 : 5, dt); Look.Speed = Kit.Damp(Look.Speed, h.Flying ? boost : 0, 4, dt); Roll = Kit.Damp(Roll, h.Flying ? -h.Bank*.28f : h.WallSide*5.5f, 5, dt); Place(side, dt);
        }
        void Place(float shoulder, float dt)
        {
            var q = Quaternion.Euler(Pitch-kickP, Yaw, 0); Vector3 from = pivot, off = q*new Vector3(shoulder, .12f, 0); if (Physics.SphereCast(from, .16f, off.normalized, out var a, off.magnitude, L.Sight, QueryTriggerInteraction.Ignore)) off = off.normalized*Mathf.Max(0, a.distance-.02f); Vector3 s = from+off, back = q*Vector3.back; float want = dist; if (Physics.SphereCast(s, .2f, back, out var b, dist, L.Sight, QueryTriggerInteraction.Ignore)) want = Mathf.Max(.35f, b.distance); blockDist = want < blockDist ? want : dt == 0 ? want : Kit.Damp(blockDist, want, 7, dt);
            transform.position = s+back*blockDist; transform.rotation = q*Quaternion.Euler(0, 0, Roll); View.fieldOfView = fov; if (Game.Hero) Game.Hero.Fade(!Ride && Vector3.Distance(transform.position, Game.Hero.transform.position+Vector3.up*1.4f) < .75f);
        }
        void Shake(float dt)
        {
            trauma = Mathf.MoveTowards(trauma, 0, dt*1.5f); float s = trauma*trauma*Settings.Shake; if (s < .001f) return; float t = Time.unscaledTime*24; float N(float o) => Mathf.PerlinNoise(t+o, o*3.1f)*2-1; transform.rotation *= Quaternion.Euler(N(1)*4.5f*s, N(7)*4.5f*s, N(13)*6*s); transform.position += transform.TransformVector(new Vector3(N(21), N(31), 0)*.18f*s);
        }
        public static bool OnScreen(Vector3 p, out Vector2 view) { var v = View.WorldToViewportPoint(p); view = v; return v.z > 0 && v.x > 0 && v.x < 1 && v.y > 0 && v.y < 1; }
    }
}
