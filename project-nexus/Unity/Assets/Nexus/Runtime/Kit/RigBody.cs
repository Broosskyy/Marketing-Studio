using UnityEngine;

namespace Nexus
{
    /// <summary>What is added to the clips every frame: lean, aim through the spine, recoil, feet on the ground, cloth.</summary>
    public sealed partial class Rig
    {
        void Procedural(float dt)
        {
            Vector3 right = transform.right, upv = transform.up; Kit.Spring(ref Kick, ref kickV, Vector3.zero, 4.2f, .62f, dt);
            if (Mathf.Abs(Lean) > .1f || Mathf.Abs(LeanForward) > .1f) T[hips].rotation = Quaternion.AngleAxis(-Lean, transform.forward)*Quaternion.AngleAxis(LeanForward, right)*T[hips].rotation;
            float p = Mathf.Clamp(Aim.y, -70, 70)*AimWeight, y = Mathf.Clamp(Aim.x, -80, 80)*AimWeight; if (AimWeight > .01f) { var q = Quaternion.AngleAxis(y*.5f, upv)*Quaternion.AngleAxis(-p*.5f, right); T[spine].rotation = q*T[spine].rotation; T[chest].rotation = q*T[chest].rotation; }
            if (Kick.sqrMagnitude > 1e-6f) { T[chest].rotation = Quaternion.AngleAxis(Kick.z*9, right)*Quaternion.AngleAxis(Kick.x*8, upv)*T[chest].rotation; T[handR].position += transform.TransformVector(new Vector3(0, Kick.y*.02f, Kick.z*.03f)); }
            if (Feet) PlaceFeet(dt); else { drop = Kit.Damp(drop, 0, 12, dt); footL = footR = 0; }
            Hands_(dt);
            if (scarf >= 0 && T[scarf].childCount >= 0 && scarf+2 < T.Length) Cloth(dt);
        }
        void PlaceFeet(float dt)
        {
            Vector3 fr = T[footRi].position, fl = T[footLi].position; float baseY = transform.position.y; float a = Offset(fr, baseY), b = Offset(fl, baseY); footR = Kit.Damp(footR, a, 14, dt); footL = Kit.Damp(footL, b, 14, dt); drop = Kit.Damp(drop, Mathf.Min(0, Mathf.Min(a, b)), 12, dt);
            T[hips].position += Vector3.up*drop; TwoBone(T[thighR], T[shinR], T[footRi], fr+Vector3.up*footR, transform.forward); TwoBone(T[thighL], T[shinL], T[footLi], fl+Vector3.up*footL, transform.forward);
        }
        static float Offset(Vector3 foot, float baseY) => Physics.Raycast(new Vector3(foot.x, baseY+.55f, foot.z), Vector3.down, out var h, 1.05f, L.Solid, QueryTriggerInteraction.Ignore) ? Mathf.Clamp(h.point.y-baseY, -.45f, .45f) : 0;

        void Cloth(float dt)
        {
            for (int i = 0; i < 3; i++)
            {
                var t = T[scarf+i]; Vector3 flow = Vector3.down*2.4f-LocalWorld()*.35f+new Vector3(Mathf.Sin(Time.time*2.1f+i), 0, Mathf.Cos(Time.time*1.7f+i))*.35f; Vector3 rest = i < 2 ? T[scarf+i+1].localPosition : T[scarf+2].localPosition; if (rest.sqrMagnitude < 1e-6f) continue;
                Vector3 want = Vector3.ClampMagnitude(flow, 6).normalized; Kit.Spring(ref scarfX[i], ref scarfV[i], want, 2.4f-i*.4f, .45f, dt); if (scarfX[i].sqrMagnitude < .01f) continue; Vector3 d = scarfX[i].normalized; float behind = Vector3.Dot(d, transform.forward); if (behind > -.12f) d = (d-transform.forward*(behind+.12f)).normalized;
                Vector3 now = t.parent.rotation*rest; t.rotation = Quaternion.FromToRotation(now, d)*t.parent.rotation;
            }
        }
        Vector3 LocalWorld() => transform.TransformDirection(LocalVelocity);
    }
}
