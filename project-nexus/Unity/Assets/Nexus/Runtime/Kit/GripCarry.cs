using UnityEngine;

namespace Nexus
{
    /// <summary>Weapons that are not in the hand ride on thigh, belt and back. Blades, hammer and shield lie in hands that the clip swings.</summary>
    public sealed partial class Grip
    {
        /// <summary>Where a weapon rides, in the world. Follows the bone it hangs on.</summary>
        public Pos3 Place(Item i)
        {
            var d = i.D; Transform b; Vector3 at, along, up; float s = i.Left ? -1 : 1, back = Fit.Back+.030f+i.Layer*.055f; Vector3 mid = W(i, d.Middle);
            switch (i.Place)
            {
                case CarryAt.Thigh: b = rig.ThighR; at = new Vector3(Fit.Thigh+.024f-b_(b).x, -.150f, -.010f); along = new Vector3(-.03f, -1, .10f); up = new Vector3(.06f, .10f, 1); break;
                case CarryAt.Hip: b = rig.Hips; at = new Vector3(Fit.Belt+.040f, -.030f, -.060f); along = new Vector3(0, -.93f, .36f); up = new Vector3(0, .36f, .93f); break;
                case CarryAt.Waist: b = rig.Hips; at = new Vector3(-Fit.Belt-.030f, .000f, -.200f); along = new Vector3(-.16f, -.52f, -.84f); up = new Vector3(0, -.84f, .52f); break;
                case CarryAt.Loin: b = rig.Hips; if (d.Class == HoldClass.Twin) { at = new Vector3(.030f*s, .080f, -Fit.Loin-.030f-(i.Left ? .034f : 0)); along = new Vector3(-.96f*s, -.28f, 0); up = new Vector3(.28f*s, -.96f, 0); } else { at = new Vector3(.02f, .06f, -Fit.Loin-.045f); along = new Vector3(-.95f, .30f, 0); up = new Vector3(.30f, .95f, 0); } break;
                case CarryAt.BackL when d.Class == HoldClass.Hammer: b = rig.Chest; at = new Vector3(-.02f, -.04f, -back-.05f*i.Size); along = new Vector3(-.42f, .90f, 0); up = new Vector3(-.90f, -.42f, 0); break;
                case CarryAt.BackL: b = rig.Chest; at = new Vector3(-.030f, .020f, -back); along = new Vector3(.58f, -.82f, 0); up = new Vector3(.82f, .58f, 0); break;
                default:
                    b = rig.Chest; if (d.Class == HoldClass.Shield) { at = new Vector3(0, .010f, -back-.02f); along = Vector3.back; up = Vector3.up; }
                    else if (d.Class == HoldClass.Hammer) { at = new Vector3(.02f, -.04f, -back-.05f*i.Size); along = new Vector3(.42f, .90f, 0); up = new Vector3(.90f, -.42f, 0); }
                    else { at = new Vector3(.030f, .020f, -back); along = new Vector3(-.58f, -.82f, 0); up = new Vector3(-.82f, .58f, 0); } break;
            }
            var q = b.rotation*Quaternion.LookRotation(along, up); return new Pos3(b.position+b.rotation*at*scale-q*mid, q);
        }
        Vector3 b_(Transform thigh) => thigh.localPosition;

        /// <summary>Everything that is not led by the hands this frame.</summary>
        void Carry(Item main)
        {
            foreach (var i in Items)
            {
                if (!i.M || i == main) continue; if (i.Left && i.D.Class == HoldClass.Shield) { Guarded(i); continue; } var s = Place(i); if (i.Out > 0) { var arm = i.Left ? L : R; bool with = i.Left && main != null && i.Want; if (with || main == null) { var hand = Pos3.Of(arm.Hand)*Lies(i, 0, 0).Inverse; if (i.D.Class == HoldClass.Shield) hand = Strapped(); s = Pos3.Lerp(s, hand, Kit.Ease(i.Out)); arm.Close(i.D.Radius*i.Size, Mathf.Clamp01(i.Out*4-2), Fit); } else { float o = Kit.Ease(i.Out); var from = Pos3.Of(R.Hand)*Lies(i, 0, 0).Inverse; s = Pos3.Lerp(s, from, o); } }
                Put(i, s);
            }
        }
        /// <summary>A shield on the left arm: held up between the body and the enemy, or hanging on the arm.</summary>
        void Guarded(Item i)
        {
            if (Guard > .01f)
            {
                Vector3 n = Facing.sqrMagnitude > .1f ? Facing.normalized : root.forward, r = Vector3.Cross(root.up, n).normalized, u = Vector3.Cross(n, r), fd = (r*.80f+u*.52f+n*.05f).normalized; var q = Quaternion.LookRotation(fd, u-fd*Vector3.Dot(u, fd));
                // palm to the body, back of the hand to the shield
                Vector3 th = Vector3.Cross(fd, -n); var goal = L.On(rig.Chest.position+(n*.40f-r*.10f+u*.02f)*scale, fd, th, .012f, Fit); L.Reach(goal, -r*.8f-u*.6f, Vector3.zero, Kit.Ease(Guard), 0);
            }
            Vector3 f = (L.Hand.position-L.Fore.position).normalized, side = L.Fore.rotation*-L.Pa; if (Facing.sqrMagnitude > .1f) side = Vector3.Slerp(side, Facing.normalized, Kit.Ease(Guard)); Vector3 face = Vector3.ProjectOnPlane(side, f).normalized; if (Guard > .5f && Facing.sqrMagnitude > .1f) face = Vector3.Slerp(face, Facing.normalized, .8f*Kit.Ease(Guard));
            Put(i, new Pos3(L.Hand.position+f*(.030f*scale), Quaternion.LookRotation(face, -f))); L.Close(.012f, 1, Fit);
        }
        /// <summary>A shield is strapped along the forearm, its face to the outside.</summary>
        Pos3 Strapped()
        {
            Vector3 f = (R.Hand.position-R.Fore.position).normalized, face = Vector3.ProjectOnPlane(R.Fore.rotation*-R.Pa, f).normalized; return new Pos3(R.Hand.position+f*(.040f*scale), Quaternion.LookRotation(face, -f));
        }

        /// <summary>Melee: the clip swings the right arm, the weapon is firm in the fist, and the second hand holds on where the weapon wants two.</summary>
        void Swung(Item m, float dt)
        {
            R.Free(); L.Free(); lead = aim = 0; leftWarm = poseWarm = false; load = look = 0; string clip = rig.Act != null ? rig.Act.name : rig.UpName; Slack(m, clip, dt); var rel = Lies(m, 0, 0); float o = Kit.Ease(m.Out); var pose = m.D.Class == HoldClass.Shield ? Strapped() : Pos3.Of(R.Hand)*rel.Inverse; bool shield = m.D.Class == HoldClass.Shield;
            bool two = m.D.Support == Support.Handle && m.Out > .5f && Grips.Both(clip, Grips.Heavy(m.D.Class)); leftW = Mathf.MoveTowards(leftW, two ? 1 : 0, dt*9); rightW = 0; R.Forget();
            if (o < 1) { pose = Pos3.Lerp(Place(m), pose, o); }
            else if (leftW > .001f)
            {
                Vector3 hint = -root.right*.7f-root.up*.6f-root.forward*.1f; var hold = Handle(m, pose, dt); L.Reach(hold, hint, Vector3.zero, Kit.Ease(leftW), dt);
                // too far for the left arm: the weapon comes nearer, and the right hand with it. Grows with the hand, so that nothing jumps
                for (int i = 0; i < 3; i++)
                {
                    Vector3 to = L.Up.position-hold.P; float over = Mathf.Min(.35f*scale, to.magnitude-L.Length*.997f)*Kit.Ease(leftW); if (over < .002f) break;
                    pose.P += to.normalized*over; R.Reach(pose*rel, root.right*.7f-root.up*.6f-root.forward*.2f, Vector3.zero, 1, i == 0 ? dt : 0); pose = Pos3.Of(R.Hand)*rel.Inverse; hold = pose*handle; L.Reach(hold, hint, Vector3.zero, Kit.Ease(leftW), 0);
                }
                // a round handle may lie across the palm: the fist turns on it before the wrist has to break
                if (L.Bend > 27)
                {
                    var q = Quaternion.RotateTowards(Quaternion.identity, Quaternion.FromToRotation(hold.Q*L.Fd, L.Hand.position-L.Fore.position), Mathf.Min(20, L.Bend-27)); Vector3 mid = hold.At(L.Middle(m.D.Width*m.Size, Fit));
                    L.Reach(new Pos3(mid+q*(hold.P-mid), q*hold.Q), hint, Vector3.zero, Kit.Ease(leftW), 0);
                }
                LeftGap = L.Miss; L.Close(m.D.Width*m.Size, Kit.Ease(leftW), Fit);
            }
            if (leftW <= .001f) { L.Forget(); LeftGap = 0; } Put(m, pose); R.Close(shield ? .012f : m.D.Radius*m.Size, Mathf.Clamp01(m.Out*4-2), Fit);
        }
        /// <summary>At rest the wrist gives way to the weight and the tip sinks: a level blade in front of a hanging arm looks like a tin soldier.</summary>
        void Slack(Item m, string clip, float dt)
        {
            bool light = m.D.Class == HoldClass.Blade || m.D.Class == HoldClass.Twin; float fast = new Vector2(rig.LocalVelocity.x, rig.LocalVelocity.z).magnitude;
            slack = Kit.Damp(slack, light && clip == null && rests ? 1-Mathf.InverseLerp(1.5f, 4, fast) : 0, clip == null ? 5 : 16, dt); if (slack < .01f) return;
            Sink(R); if (m.D.Class == HoldClass.Twin && L.Ok) Sink(L);
        }
        float slack;
        void Sink(GripArm a) { var q = a.Hand.rotation; a.Hand.rotation = Quaternion.AngleAxis(24*slack, Vector3.Cross(q*a.Th, q*a.Fd))*q; }
        /// <summary>The left hand takes the handle at the place and with the turn that is nearest to where the clip already has it.</summary>
        Pos3 Handle(Item m, Pos3 pose, float dt)
        {
            var d = m.D; float wide = d.Width*m.Size; Vector3 a = W(m, d.From), b = W(m, d.To), axis = Vector3.forward, now = Quaternion.Inverse(pose.Q)*(L.Hand.position+L.Hand.rotation*L.Middle(wide, Fit)-pose.P), s = L.Up.position, hint = -root.right*.7f-root.up*.6f-root.forward*.1f; float right = W(m, d.Grip).z, best = 1e9f; Pos3 pick = default; float full = L.Length, at = heldAt; Vector3 fdNow = Quaternion.Inverse(pose.Q)*(L.Hand.rotation*L.Fd);
            for (int i = 0; i < 7; i++)
            {
                float z = Mathf.Lerp(a.z, b.z, i/6f); if (Mathf.Abs(z-right) < .092f*scale) continue; for (int j = 0; j < 8; j++)
                {
                    Vector3 fd = Quaternion.AngleAxis(j*45, axis)*Vector3.up; var c = L.On(new Vector3(0, 0, z), fd, axis, wide, Fit); var w = pose*c; Vector3 to = w.P-s; float far = to.magnitude; float bend = L.Strain(w, hint); float cost = Sq(Mathf.Max(0, far/full-.96f)*12)+Sq(Mathf.Max(0, bend-25)/40)+.35f*Sq((z-now.z)/.2f)+.25f*Sq(Vector3.Angle(fd, fdNow)/90); if (handleWarm) cost += .1f*Sq((z-heldAt)/.1f)+.04f*Sq(Quaternion.Angle(c.Q, handle.Q)/45); if (cost < best) { best = cost; pick = c; at = z; }
                }
            }
            // from one place to the next the palm slides along the handle and turns around it, never straight through the air
            if (!handleWarm || leftW < .1f) { handle = pick; heldAt = at; } else { heldAt = Kit.Damp(heldAt, at, 18, dt); handle.Q = Kit.Damp(handle.Q, pick.Q, 18, dt); handle.P = new Vector3(0, 0, heldAt)-handle.Q*L.Middle(wide, Fit); } handleWarm = true; return pose*handle;
        }
        Pos3 handle; float heldAt; bool handleWarm;

        /// <summary>The visible edge of a melee weapon now, in the world. False while it is not in the hand.</summary>
        public bool Edge(Item i, out Vector3 a, out Vector3 b)
        {
            a = b = default; if (i == null || !i.M || i.Out < .8f) return false; var t = i.M.transform; a = t.TransformPoint(V(i.D.EdgeA)); b = t.TransformPoint(V(i.D.EdgeB)); return true;
        }
    }
}
