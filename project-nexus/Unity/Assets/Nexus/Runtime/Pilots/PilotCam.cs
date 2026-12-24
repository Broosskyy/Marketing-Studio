using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Camera for bodies between 0.2 and 60 metres. Everything that is a fixed number in Cam is a share of the body here: height of the pivot, boom, radius of the probe,
    /// near plane, speed of the follow. It runs after Cam, which is parked in its orbit mode meanwhile.
    /// </summary>
    [DefaultExecutionOrder(260)]
    public sealed class PilotCam : MonoBehaviour
    {
        PilotBody b; Vector3 pivot; float dist, near, shake, fov = 56; float oldNear; bool oldOrbit; readonly RaycastHit[] hits = new RaycastHit[12];
        /// <summary>A fixed view for pictures: place and target in the space of the field, null for the player's view.</summary>
        public Vector3? At, To; public float Fov = 34; public static bool Film; public float Zoom = 1;
        /// <summary>Share of the wanted distance that was free.</summary>
        public float Blocked { get; private set; } public float Near => near;
        public void Begin() { oldNear = Cam.View.nearClipPlane; oldOrbit = Cam.Orbit; Cam.Orbit = true; near = oldNear; }
        public void End() { Cam.View.nearClipPlane = oldNear; Cam.Orbit = oldOrbit; }
        public void Take(PilotBody x)
        {
            b = x; if (!x) return; Cam.Yaw = x.Yaw; Cam.Pitch = 12; pivot = Pivot; dist = x.Plan.Camera.Distance;
        }
        Vector3 Pivot => b.transform.position+Vector3.up*b.Plan.Camera.Height*(b.Low ? .4f : 1);
        public void Shake(Vector3 at, float amount, float range) { float k = 1-Vector3.Distance(at, Cam.Position)/range; if (k > 0) shake = Mathf.Min(1, shake+amount*k); }

        void LateUpdate()
        {
            float dt = Film ? Time.deltaTime : Time.unscaledDeltaTime; var v = Cam.View; if (!v) return; var t = v.transform; Sun(); shake = Mathf.MoveTowards(shake, 0, dt*1.6f);
            if (At.HasValue)
            {
                Vector3 p = transform.position+At.Value, q = transform.position+(To ?? Vector3.up); t.position = p; t.rotation = Quaternion.LookRotation(q-p); v.fieldOfView = Fov; near = Mathf.Clamp((q-p).magnitude*.03f, .01f, .5f); v.nearClipPlane = near;
            }
            else
            {
                if (!b) return; var l = Controls.Look; Cam.Yaw += l.x; Cam.Pitch = Mathf.Clamp(Cam.Pitch-l.y, -60, 80); var c = b.Plan.Camera; Vector3 want = Pivot;
                // A giant's camera follows slowly, a tiny one must not lag a body length behind.
                float rate = 18/Mathf.Clamp(Sizes.Time(b.Height), .8f, 1.7f); pivot = (pivot-want).magnitude > b.Height*3+2 ? want : Kit.Damp(pivot, want, rate, dt); var r = Quaternion.Euler(Cam.Pitch, Cam.Yaw, 0); float probe = Mathf.Min(.3f, b.Height*.11f);
                Vector3 side = r*Vector3.right*c.Side, from = pivot; if (Cast(from, probe, side.normalized, side.magnitude, out float s)) side = side.normalized*s; from += side; Vector3 back = r*Vector3.back; float full = c.Distance*Zoom, free = Cast(from, probe, back, full, out float d) ? d : full;
                Blocked = free/full; dist = free < dist ? free : Mathf.MoveTowards(dist, free, full*2.5f*dt); t.position = from+back*dist; t.rotation = r; fov = Kit.Damp(fov, 56+(b.Run ? 5 : 0), 5, dt); v.fieldOfView = fov;
                near = Mathf.Min(Sizes.Near(b.Height), dist*.3f); v.nearClipPlane = Mathf.Max(.008f, near);
            }
            float k = shake*shake*Settings.Shake; if (k > .001f) { float time = Time.unscaledTime*22; float N(float o) => Mathf.PerlinNoise(time+o, o*3.1f)*2-1; t.rotation *= Quaternion.Euler(N(1)*3.5f*k, N(7)*3.5f*k, N(13)*3*k); }
        }
        /// <summary>The sky sets the sun anew every frame, an eclipse of the pilots is laid on top of it here.</summary>
        void Sun() { var s = PilotField.I ? PilotField.I.Shows : null; var sun = RenderSettings.sun; if (s == null || !sun) return; if (s.Dim < 1) sun.intensity *= s.Dim; if (s.Astray > .1f) sun.transform.rotation = Quaternion.AngleAxis(s.Astray, Vector3.up)*sun.transform.rotation; }
        /// <summary>The own limbs never stop the camera, those of others do.</summary>
        bool Cast(Vector3 from, float r, Vector3 dir, float far, out float d)
        {
            d = far; if (far < .001f) return false; int n = Physics.SphereCastNonAlloc(from, r, dir, hits, far, L.Sight, QueryTriggerInteraction.Ignore); bool any = false;
            for (int i = 0; i < n; i++) { if (hits[i].distance <= 0 || hits[i].distance >= d || hits[i].collider.transform.IsChildOf(b.transform)) continue; d = hits[i].distance; any = true; }
            if (any) d = Mathf.Max(b.Height*.25f, d-r*.3f); return any;
        }
    }
}
