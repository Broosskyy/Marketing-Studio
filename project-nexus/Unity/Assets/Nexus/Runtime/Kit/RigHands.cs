using UnityEngine;

namespace Nexus
{
    /// <summary>Hands on weapons and the two bone solver behind all limbs.</summary>
    public sealed partial class Rig
    {
        void Hands_(float dt)
        {
            if (LeftHand && LeftHandWeight > .01f) { TwoBone(T[armL], T[foreL], T[handL], Vector3.Lerp(T[handL].position, LeftHand.position, LeftHandWeight), -transform.right*.7f-transform.up); }
        }

        /// <summary>Analytic two bone solver that keeps the bend direction near the hint.</summary>
        public static void TwoBone(Transform a, Transform b, Transform c, Vector3 target, Vector3 hint)
        {
            var keep = c.rotation; Vector3 pa = a.position, pb = b.position, pc = c.position; float l1 = Vector3.Distance(pa, pb), l2 = Vector3.Distance(pb, pc), d = Mathf.Clamp(Vector3.Distance(pa, target), Mathf.Abs(l1-l2)+.01f, (l1+l2)*.999f); Vector3 dir = (target-pa).normalized; if (dir == Vector3.zero) return;
            Vector3 bend = Vector3.ProjectOnPlane(pb-pa, dir); if (bend.sqrMagnitude < .0004f) bend = Vector3.ProjectOnPlane(hint, dir); bend.Normalize(); float x = (l1*l1+d*d-l2*l2)/(2*d), h = Mathf.Sqrt(Mathf.Max(0, l1*l1-x*x)); Vector3 e = pa+dir*x+bend*h, t = pa+dir*d;
            a.rotation = Quaternion.FromToRotation(pb-pa, e-pa)*a.rotation; b.rotation = Quaternion.FromToRotation(c.position-b.position, t-b.position)*b.rotation; c.rotation = keep;
        }
    }
}
