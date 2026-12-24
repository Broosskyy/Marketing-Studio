using UnityEngine;

namespace Nexus
{
    /// <summary>The left hand: on the support, and through the steps of a reload with a magazine that really is in the hand.</summary>
    public sealed partial class Grip
    {
        // ---- support
        void Left(Item m, Pos3 pose, float reload, float dt)
        {
            Vector3 up = lean*Vector3.up, side = lean*Vector3.left, fwd = lean*Vector3.forward, hint = side*tuned.ElbowL.x+up*tuned.ElbowL.y+fwd*tuned.ElbowL.z; float radius = m.D.Width*m.Size; Pos3 goal; float r2 = radius;
            Fence(L, m, pose); var rest = Support_(m, pose, dt); if (reload >= 0) goal = Reloading(m, pose, rest, reload, out r2); else { goal = rest; if (m.Since < Stroke && m.D.Cycle == Cycle.Pump) r2 = radius; Home(m); }
            L.Reach(goal, hint, Vector3.zero, Kit.Ease(leftW), dt); /* on its way to the pouch the hand is free, on a contact it only gives a little */ float ease = reload < 0 || reload > Reach_ && m.D.Cycle == Cycle.Pump ? m.D.Support == Support.Rail ? 24 : 16 : reload > Drop && reload < Under ? Mathf.Max(8, 26*Mathf.Clamp01(Mathf.Min(reload-Drop, Under-reload)/.04f)) : 11; /* turning the hand moves the forearm too, so a second time */ for (int i = 0; i < 2 && L.Bend > 27 && ease > 0; i++) { Vector3 f = (L.Hand.position-L.Fore.position).normalized; float t = Mathf.Min(ease, L.Bend-27); ease -= t; var q = Quaternion.RotateTowards(Quaternion.identity, Quaternion.FromToRotation(goal.Q*L.Fd, f), t); Vector3 mid = goal.At(L.Middle(radius, Fit)); goal = new Pos3(mid+q*(goal.P-mid), q*goal.Q); L.Reach(goal, hint, Vector3.zero, Kit.Ease(leftW), 0); }
            LeftGap = L.Miss; L.Close(r2, Kit.Ease(leftW), Fit); if (reload >= 0) Follow(m, reload);
        }

        /// <summary>The comfortable place on the support: tries a few turns of the hand around the guard and slides back as far as the arm needs.</summary>
        Pos3 Support_(Item m, Pos3 pose, float dt)
        {
            var d = m.D; Vector3 s = L.Up.position; float full = L.Length, best = 1e9f; Vector3 a = OnPoint(m, d.From), b = OnPoint(m, d.To); int rolls = d.Support == Support.Rail ? 4 : d.Support == Support.Fore ? 1 : 1, yaws = 4;
            // the choice changes slowly, so looking for it in every fourth frame is enough
            bool look_ = !leftWarm || tick++%4 == 0; if (look_) { bestSlide = d.Rest; bestRoll = 0; bestYaw = 35; } for (int i = 0; look_ && i < rolls; i++) for (int j = 0; j < yaws; j++) for (int k = 0; k < 3; k++)
            {
                float roll = i*20, yaw = d.Support == Support.Rail ? 12+j*18 : 8+j*18, slide = k*.5f; if (d.Support == Support.Wrap && k > 0) break; var c = pose*Contact(m, Vector3.Lerp(a, b, slide), roll, yaw); Vector3 to = c.P-s; float far = to.magnitude; Vector3 f = to/Mathf.Max(.01f, far); float x = Mathf.Min(far/full, 1), over = Mathf.Max(0, far/full-.97f);
                // the forearm points between the line from the shoulder and the elbow hanging down
                Vector3 drop = Vector3.ProjectOnPlane(lean*new Vector3(-.5f, -1, 0), f).normalized; Vector3 fore = (f*x-drop*Mathf.Sqrt(Mathf.Max(0, 1-x*x))).normalized; float bend = Vector3.Angle(fore, c.Q*L.Fd); float cost = Sq(Mathf.Max(0, bend-12)/25)+Sq(over*14)+.25f*Sq(slide-d.Rest)+.06f*Sq(roll/40)+.3f*Sq(L.Bump(c.P, fore)/.02f); if (leftWarm) cost += .05f*Sq((roll-rollAt)/30)+.05f*Sq((yaw-yawAt)/30)+.05f*Sq(slide-slideAt); if (cost < best) { best = cost; bestSlide = slide; bestRoll = roll; bestYaw = yaw; }
            }
            if (!leftWarm) { slideAt = bestSlide; rollAt = bestRoll; yawAt = bestYaw; leftWarm = true; } else { slideAt = Kit.Damp(slideAt, bestSlide, 7, dt); rollAt = Kit.Damp(rollAt, bestRoll, 7, dt); yawAt = Kit.Damp(yawAt, bestYaw, 7, dt); }
            return pose*Contact(m, Vector3.Lerp(a, b, slideAt), rollAt, yawAt);
        }
        float bestSlide, bestRoll, bestYaw; int tick;
        static float Sq(float v) => v*v;
        Vector3 OnPoint(Item m, P3 p) => m.On ? In(m, m.On.TransformPoint(V(p))) : W(m, p);
        Pos3 Contact(Item m, Vector3 at, float roll, float yaw)
        {
            var d = m.D; float wide = d.Width*m.Size;
            if (d.Support == Support.Rail) { float r = roll*Mathf.Deg2Rad; Vector3 pa = new Vector3(Mathf.Sin(r), Mathf.Cos(r), 0), across = Vector3.Cross(pa, Vector3.forward); float y = yaw*Mathf.Deg2Rad; return L.On(at, across*Mathf.Cos(y)+Vector3.forward*Mathf.Sin(y), Vector3.forward*Mathf.Cos(y)-across*Mathf.Sin(y), wide, Fit); }
            Vector3 th = V(d.Support == Support.Wrap ? d.Up : new P3(d.From.x-d.To.x, d.From.y-d.To.y, d.From.z-d.To.z)).normalized; Vector3 fd = Quaternion.AngleAxis(yaw, th)*Vector3.ProjectOnPlane(Vector3.forward, th).normalized; return L.On(at, fd, th, wide, Fit);
        }

        // ---- reload. All times are parts of the whole, the same for every length. The rounds count at Seat, when the magazine goes in.
        const float Grab = .13f, Pull_ = .24f, Drop = .29f, Fetch = .43f, Under = .555f, Seat = .627f, Reach_ = .73f, Back = .813f, Free = .865f, Stroke = .62f; float lastU = -1; bool dropped;
        Pos3 MagHold(Item m, Vector3 shift)
        {
            var d = m.D; Vector3 mag = In(m, m.Mag.parent.TransformPoint(m.MagHome))+W(m, d.Hold)+shift, th = -V(d.Out).normalized; Vector3 fd = Quaternion.AngleAxis(d.Class == HoldClass.Pistol ? 90 : 48, th)*Vector3.ProjectOnPlane(Vector3.forward, th).normalized; return L.On(mag, fd, th, d.Thick*m.Size, Fit);
        }
        Pos3 Pouch() { var h = rig.Hips; Vector3 p = h.TransformPoint(V(Fit.Pouch)); return L.On(p, h.rotation*new Vector3(.10f, -.95f, .28f).normalized, h.rotation*new Vector3(0, .28f, .95f).normalized, .016f, Fit); }
        /// <summary>Hand at the part that has to be worked, pulled back by some amount.</summary>
        Pos3 Part(Item m, Pos3 pose)
        {
            var d = m.D; if (!m.Moving) return pose*Contact(m, W(m, d.From), 0, 35); Vector3 at = In(m, m.Moving.position)+W(m, d.Handle);
            if (d.Cycle == Cycle.SideBolt) return pose*R.On(at, new Vector3(-.23f, .45f, .86f).normalized, new Vector3(-.41f, .76f, -.51f).normalized, .010f, Fit);
            if (d.Cycle == Cycle.Slide) return pose*L.On(at, new Vector3(.97f, .17f, .17f).normalized, new Vector3(-.06f, .85f, -.52f).normalized, .017f, Fit);
            var turn = Quaternion.AngleAxis(d.Swing, Vector3.up); return pose*L.On(at, turn*new Vector3(.86f, .05f, .34f).normalized, turn*new Vector3(.25f, .35f, -.9f).normalized, .013f, Fit);
        }
        Pos3 Bolt(Item m, Pos3 pose) => Part(m, pose);

        Pos3 Reloading(Item m, Pos3 pose, Pos3 rest, float u, out float radius)
        {
            var d = m.D; radius = d.Width; if (!m.Mag) return rest; Vector3 way = V(d.Out).normalized; Pos3 hold = pose*MagHold(m, Vector3.zero), out_ = pose*MagHold(m, way*.13f), low = pose*MagHold(m, way*.20f+new Vector3(-.05f, 0, .02f)); bool own = d.Cycle == Cycle.Slide || d.Cycle == Cycle.TopCover || d.Cycle == Cycle.Pump;
            float K(float a, float b) => Kit.Ease((u-a)/(b-a)); radius = u < .05f || u > Seat+.05f ? d.Width : d.Thick;
            if (u < Grab) return Arc(rest, hold, K(.015f, Grab), .03f); if (u < Grab+.03f) return hold; if (u < Pull_) return Pos3.Lerp(hold, out_, K(Grab+.03f, Pull_)); if (u < Drop) return Pos3.Lerp(out_, low, K(Pull_, Drop)); if (u < Fetch) return Arc(low, Pouch(), K(Drop, Fetch), .02f); if (u < Fetch+.02f) return Pouch();
            if (u < Under) return Arc(Pouch(), out_, K(Fetch+.02f, Under), .05f); if (u < Seat) return Pos3.Lerp(out_, hold, K(Under, Seat)); if (u < Seat+.02f) return hold;
            if (!own) return Arc(hold, rest, K(Seat+.02f, Reach_+.02f), .03f);
            if (d.Cycle == Cycle.Pump) return u < Reach_ ? Arc(hold, rest, K(Seat+.02f, Reach_), .03f) : rest; radius = d.Cycle == Cycle.Slide ? .017f : .013f;
            if (u < Reach_) return Arc(hold, Part(m, pose), K(Seat+.02f, Reach_), .07f); if (u < Free) return Part(m, pose); radius = d.Width; return Arc(Part(m, pose), rest, K(Free, .985f), .06f);
        }
        /// <summary>From place to place around the weapon, not through it.</summary>
        Pos3 Arc(Pos3 a, Pos3 b, float k, float out_) { var s = Pos3.Lerp(a, b, k); s.P += (-root.right*.8f-root.up*.2f)*(Mathf.Sin(k*Mathf.PI)*out_*scale); return s; }

        /// <summary>The magazine goes where the hand goes.</summary>
        void Follow(Item m, float u)
        {
            if (!m.Mag) return; away = m; if (u < lastU) dropped = false; lastU = u; var home = m.Mag.parent; bool hand = u > Grab+.03f && u < Drop || u > Fetch && u < Seat; bool on = u < Drop || u > Fetch;
            if (hand) { var w = Pos3.Of(m.M.transform); var rel = MagHold(m, Vector3.zero).Inverse*new Pos3(In(m, home.TransformPoint(m.MagHome)), Quaternion.Inverse(w.Q)*home.rotation*m.MagTurn); var s = Pos3.Of(L.Hand)*rel; m.Mag.SetPositionAndRotation(s.P, s.Q); } else { m.Mag.localPosition = m.MagHome; m.Mag.localRotation = m.MagTurn; }
            if (!on && !dropped) { dropped = true; Dropped?.Invoke(m.Mag); } if (m.Mag.gameObject.activeSelf != on) m.Mag.gameObject.SetActive(on);
        }
        /// <summary>The weapon whose magazine is on its way. A reload can be cut off by a change of weapons, a climb or a fall, and then nobody else would put it back.</summary>
        Item away;
        void Tidy() { if (away == null || away == Main && away.Out > .55f && rig.Act != null && rig.Act.name == "reload") return; if (away.M) Home(away); away = null; }
        void Home(Item m) { lastU = -1; dropped = false; if (!m.Mag) return; m.Mag.localPosition = m.MagHome; m.Mag.localRotation = m.MagTurn; if (!m.Mag.gameObject.activeSelf) m.Mag.gameObject.SetActive(true); }

        // ---- moving parts
        /// <summary>Slides, bolts, covers and pumps: thrown by the shot, pulled by the hand.</summary>
        void Parts()
        {
            foreach (var i in Items)
            {
                if (!i.Moving) continue; float pull = 0; if (i == Main && rig.Act != null && rig.Act.name == "reload") { float u = rig.ActTime/rig.Act.Length; pull = u < Reach_ ? 0 : u < Back ? Kit.Ease((u-Reach_)/(Back-Reach_)) : 1-Kit.Ease((u-Back)/(i.D.Cycle == Cycle.Pump ? .09f : .045f)); }
                else if (i.Since < Stroke) { if (i.D.Cycle == Cycle.Pump) pull = Hump(i.Since, .14f, .28f, .46f); else if (i.D.Class == HoldClass.Precision) pull = Hump(i.Since, .22f, .36f, .50f); }
                i.Pull = pull; i.Moving.localPosition = i.MovingHome+V(i.D.Travel)*pull+Vector3.forward*(i.D.Cycle == Cycle.Pump ? 0 : i.Slide);
            }
        }
        static float Hump(float t, float a, float b, float c) => t < a || t > c ? 0 : t < b ? Kit.Ease((t-a)/(b-a)) : 1-Kit.Ease((t-b)/(c-b));
        /// <summary>How far the right hand has left the grip to work a bolt: after a new magazine, and after every shot of a bolt action.</summary>
        float Worked(Item m, bool reloading)
        {
            if (m.D.Cycle != Cycle.SideBolt || !m.Moving) return 0; if (reloading) { float u = rig.ActTime/rig.Act.Length; return u < Seat+.01f || u > .97f ? 0 : u < Reach_ ? (u-Seat-.01f)/(Reach_-Seat-.01f) : u < Free ? 1 : 1-(u-Free)/(.97f-Free); }
            if (m.D.Class != HoldClass.Precision || m.Since > Stroke || tuck > .5f) return 0; float t = m.Since; return t < .08f ? 0 : t < .22f ? (t-.08f)/.14f : t < .50f ? 1 : 1-(t-.50f)/(Stroke-.50f);
        }
    }
}
