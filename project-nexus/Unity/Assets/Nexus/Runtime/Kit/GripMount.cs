using System;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Carrying without hands. A body that has none, or that says so in its FitDef, keeps the weapon at a mount beside itself: it hovers there, looks where it aims,
    /// and strikes by itself. The same data serve both ways, so every weapon works on every body. What a mount needs from a weapon: Middle, Muzzle or Edge, nothing else.
    /// </summary>
    public sealed partial class Grip
    {
        /// <summary>True when arms and fingers hold the weapon, false when a mount does.</summary>
        public bool Hands => Fit.Hands && R.Ok;
        float beat;

        void Mounted(float dt)
        {
            lead = leftW = rightW = 0; leftWarm = poseWarm = lastPose = false; LeftGap = Tilt = 0; beat += dt;
            aim = Kit.Damp(aim, Main != null ? rig.AimWeight : 0, 20, dt);
            if (aim > .985f && rig.AimWeight > .985f) aim = 1;
            foreach (var i in Items)
            {
                if (!i.M) continue;
                var s = Place(i);
                if (i.Out > 0) s = Pos3.Lerp(s, Hover(i), Kit.Ease(i.Out));
                Put(i, s);
            }
        }
        Pos3 Hover(Item i)
        {
            float side = i.Left ? -1 : 1;
            Vector3 up = root.up, fwd = root.forward, p = root.position+root.rotation*new Vector3(Fit.Mount.x*side, Fit.Mount.y, Fit.Mount.z)*scale+up*(Mathf.Sin(beat*1.7f+side)*.012f*scale);
            Vector3 middle = W(i, i.D.Middle);
            if (i.D.Class == HoldClass.Shield) return new Pos3(p, Quaternion.LookRotation(Facing.sqrMagnitude > .1f ? Facing.normalized : fwd, up));
            if (Swing(out float u))
            {
                // the blade runs once around the front, from the outside to the other side, with the blow in the middle
                float yaw = Mathf.Lerp(110, -110, Kit.Ease((u-.08f)/.62f))*side;
                Vector3 to = Quaternion.AngleAxis(yaw, up)*fwd;
                return new Pos3(root.position+up*(Fit.Mount.y*scale)+to*(Fit.Mount.x*.8f*scale), Quaternion.LookRotation(to, Vector3.Cross(up, to)*side));
            }
            var rest = Quaternion.LookRotation(i.H.Swings && i.D.Class != HoldClass.Pistol ? up*.9f+fwd*.25f : fwd-up*.22f, i.H.Swings && i.D.Class != HoldClass.Pistol ? fwd : up);
            var full = rest;
            if (aim > 0 && i.D.EdgeB.z <= 0)
            {
                Vector3 at = At ?? p+Direction(i)*60, bore = new Vector3(0, Bore(i), 0);
                for (int k = 0; k < 3; k++) { Vector3 o = p-full*middle; full = Quaternion.LookRotation(at-(o+full*bore), up); }
            }
            var q = Quaternion.Slerp(rest, full, Kit.Ease(aim))*Quaternion.Euler(-rise, 0, 0);
            return new Pos3(p-q*middle+q*Vector3.forward*push, q);
        }
        /// <summary>Is a blow running, and how far is it?</summary>
        bool Swing(out float u)
        {
            u = 0;
            var act = rig.Act;
            if (act == null || !Blow(act.name)) return false;
            u = rig.ActTime/act.Length;
            return true;
        }
        static bool Blow(string n) => n.StartsWith("melee_", StringComparison.Ordinal) || n.StartsWith("heavy_", StringComparison.Ordinal) || n.StartsWith("air_", StringComparison.Ordinal) && n != "air_roll" || n.StartsWith("fin_", StringComparison.Ordinal) || n == "counter" || n == "launch_up";
    }
}
