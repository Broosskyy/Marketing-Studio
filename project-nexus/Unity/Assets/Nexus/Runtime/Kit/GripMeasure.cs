using System.Collections.Generic;
using System.Text;
using UnityEngine;

namespace Nexus
{
    /// <summary>What the tests and the atelier want to know about a hold: measured on the bones and the weapon as they stand now, not on what the solver wanted.</summary>
    public sealed partial class Grip
    {
        public struct Reading
        {
            public bool Held, Aiming, Two; public string Step;
            /// <summary>Degrees: weapon against the firm fist, both wrists, muzzle against the target. Millimetres: palms from their bars, butt from the pocket, eye from the sight line.</summary>
            public float Tilt, WristR, WristL, Muzzle, PalmR, PalmL, Butt, Eye;
            /// <summary>Millimetres a hand has left its forearm, degrees a wrist is wrung, the worse one of both arms.</summary>
            public float Torn, Twist;
        }
        public Reading Read(Vector3? target)
        {
            var r = new Reading { Step = "" }; var m = Main; if (m == null || !m.M || m.Out < 1) return r; r.Held = true; r.Aiming = aim > .95f; var w = Pos3.Of(m.M.transform); if (!Hands) { r.Step = "mount"; if (target.HasValue && m.Muzzle) r.Muzzle = Vector3.Angle(w.Q*Vector3.forward, target.Value-m.Muzzle.position); return r; } var rel = Lies(m, 0, 0); var hand = Pos3.Of(R.Hand); float u = rig.Act != null && rig.Act.name == "reload" ? rig.ActTime/rig.Act.Length : -1; bool worked = Worked(m, u >= 0) > .02f;
            r.Torn = Mathf.Max(R.Torn, L.Torn); r.Twist = Mathf.Max(R.Twist, L.Twist);
            r.WristR = Vector3.Angle(R.Hand.position-R.Fore.position, R.Hand.rotation*R.Fd); r.WristL = Vector3.Angle(L.Hand.position-L.Fore.position, L.Hand.rotation*L.Fd);
            if (m.D.Class == HoldClass.Shield) { r.PalmR = Vector3.Distance(hand.P, w.P)*1000-30*scale; return r; }
            if (!worked) { r.Tilt = Quaternion.Angle(hand.Q, w.Q*rel.Q); r.PalmR = Vector3.Distance(hand.At(R.Middle(m.D.Radius*m.Size, Fit)), w.At(W(m, m.D.Grip)))*1000; } else r.Step = "bolt";
            if (m.D.Shoulder) r.Butt = Vector3.Distance(w.At(Butt(m)), Pocket)*1000;
            if (target.HasValue && m.Muzzle) { Vector3 o = m.Muzzle.position; r.Muzzle = Vector3.Angle(w.Q*Vector3.forward, target.Value-o); }
            { Vector3 eye = rig.HeadBone.position+rig.HeadBone.rotation*new Vector3(.020f, .035f, .072f)*scale, s = w.At(W(m, m.D.Sight)), f = w.Q*Vector3.forward; r.Eye = Vector3.ProjectOnPlane(eye-s, f).magnitude*1000; }
            if (leftW < .98f) return r; Vector3 to = Vector3.zero; float wide = m.D.Width*m.Size; r.Two = true;
            if (u >= 0 && m.Mag) { bool own = m.D.Cycle == Cycle.Slide || m.D.Cycle == Cycle.TopCover; if (u >= Grab && u < Drop || u >= Fetch+.02f && u < Seat+.02f) { r.Step = "magazine"; wide = m.D.Thick*m.Size; to = m.Mag.TransformPoint(V(m.D.Hold)); } else if (own && u >= Reach_ && u < Free) { r.Step = "part"; wide = m.D.Cycle == Cycle.Slide ? .017f : .013f; to = m.Moving.TransformPoint(V(m.D.Handle)); } else if (u < .97f && !(m.D.Cycle == Cycle.Pump && u > Reach_)) { r.Two = false; r.Step = "moving"; return r; } }
            Vector3 palm = L.Hand.position+L.Hand.rotation*L.Middle(wide, Fit); if (r.Step == "magazine" || r.Step == "part") { r.PalmL = Vector3.Distance(palm, to)*1000; return r; }
            Vector3 a = w.At(OnPoint(m, m.D.From)), b = w.At(OnPoint(m, m.D.To)), d = b-a; float k = d.sqrMagnitude > 1e-8f ? Mathf.Clamp01(Vector3.Dot(palm-a, d)/d.sqrMagnitude) : 0; r.PalmL = Vector3.Distance(palm, a+d*k)*1000; return r;
        }
        /// <summary>A magazine that is neither in its weapon nor in a hand: name of the weapon, or nothing.</summary>
        public string Loose()
        {
            foreach (var i in Items) if (i.M && i.Mag && i != away && (!i.Mag.gameObject.activeSelf || (i.Mag.localPosition-i.MagHome).sqrMagnitude > 1e-6f)) return i.D.Id;
            return "";
        }
        /// <summary>Whether everything on the back lies flat on it: degrees between the plane of the back and the weapon, the worst one and its name.</summary>
        public float Askew(out string which)
        {
            which = ""; float worst = 0; Vector3 n = -rig.Chest.forward;
            foreach (var i in Items)
            {
                if (!i.M || i.Out > 0 || i.Left || i.Place != CarryAt.BackR && i.Place != CarryAt.BackL) continue;
                float to = Vector3.Angle(i.M.transform.forward, n), off = i.D.Class == HoldClass.Shield ? to : Mathf.Abs(90-to); if (off > worst) { worst = off; which = i.D.Id; }
            }
            return worst;
        }
        static GripTune tuned; /// <summary>Test runs may bring their own numbers, one per line: grip|fit|hold|tune, name, json. Anything not named keeps its value.</summary>
        static void Swapped()
        {
            if (tuned != null) return; tuned = GripTune.Now;
#if !NEXUS_SIM
            var b = Walkthrough.Swap("-nexus-grips"); if (b == null) return;
            foreach (var l in Encoding.UTF8.GetString(b).Split('\n')) { var p = l.Trim().Split(new[] { ' ' }, 3); if (p.Length < 3 || p[0].StartsWith("#")) continue; object o = p[0] == "grip" ? Grips.Get(p[1]) : p[0] == "fit" ? Fits.Of(p[1]) : p[0] == "hold" ? Grips.Hold((HoldClass)System.Enum.Parse(typeof(HoldClass), p[1])) : (object)GripTune.Now; if (o != null) JsonUtility.FromJsonOverwrite(p[2], o); }
#endif
        }
    }

    /// <summary>Numbers of the solver itself that are the same for every body and weapon.</summary>
    [System.Serializable] public sealed class GripTune
    {
        public static GripTune Now = new GripTune();
        /// <summary>Where the elbows would like to be: out, down, back.</summary>
        public Vector3 ElbowR = new Vector3(.62f, -.80f, -.30f), ElbowL = new Vector3(.55f, -.85f, -.10f); public float Shrug = .012f, Thumb = 0;
    }
}
