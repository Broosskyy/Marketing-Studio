using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Everything a body carries: which weapon is in the hands, how it lies there, and where the others ride. One per Rig, for heroes, enemies and players online alike.
    /// Order in a frame, after clips, aim and feet: the weapon is placed from the shoulder, then the right hand goes to its grip, then the left hand to its support or to the
    /// magazine, then the fingers close. Clips that swing the arms themselves (melee, casting) lead the hand instead, and the weapon follows rigidly.
    /// </summary>
    public sealed partial class Grip
    {
        /// <summary>One weapon this body owns.</summary>
        public sealed class Item
        {
            public NxModel M; public GripDef D; public HoldDef H; public bool Left;
            /// <summary>Should it be in the hand? Out follows: 0 on its place, 1 in the hand.</summary>
            public bool Want, Shown = true; public float Out;
            /// <summary>Bolt or slide thrown back by a shot, metres. Set by the owner every frame.</summary>
            public float Slide; public float Since = 9; /// <summary>Where the shot comes out, and scale of the model in the world.</summary>
            public Transform Muzzle, Stock; internal Vector3 StockHome; internal float Size = 1;
            internal Transform On, Mag, Moving; internal Vector3 MagHome, MovingHome; internal Quaternion MagTurn; internal float Pull; internal float Layer; internal CarryAt Place; internal float Speed = 5;
        }
        public readonly List<Item> Items = new List<Item>(); public Item Main;
        /// <summary>World point the muzzle has to cover while aiming. Without it the angles of the rig are used.</summary>
        public Vector3? At; public FitDef Fit;
        /// <summary>Called with the magazine when the old one falls.</summary>
        public System.Action<Transform> Dropped;
        /// <summary>The owner wants everything on the back: while changing the armour, for instance.</summary>
        public bool Stow; /// <summary>The left hand is needed for something else, a shield for instance.</summary>
        public bool OneHand; /// <summary>Which way a shield on the left arm faces, and how much the arm holds it up.</summary>
        public Vector3 Facing; public float Guard; public readonly GripArm R, L; readonly Rig rig; readonly Transform root;
        // smoothed state
        Vector3 pocket; float lead, aim, run, tuck, load, look, lookSide, bare; Vector3 sway, swayV, lastDir; float rise, riseV, push, pushV; Pos3 left; bool leftWarm; Vector3 off; Quaternion turn = Quaternion.identity; bool poseWarm; float leftW, rightW, slideAt = .5f, rollAt, yawAt = 35; float scale = 1;
        /// <summary>For tests and the display in the atelier.</summary>
        public Vector3 Pocket => rig.Chest.TransformPoint(pocket); public float Aim => aim; public float Lead => lead; public bool TwoHanded => leftW > .9f; public float LeftGap { get; private set; } public float Tilt { get; private set; }

        public Grip(Rig r, NxModel m, FitDef fit) { Swapped(); rig = r; root = r.transform; Fit = fit; R = new GripArm(m, r, 1); L = new GripArm(m, r, -1); pocket = V(fit.Pocket); bare = fit.Bare ? 1 : 0; }
        public static Vector3 V(P3 p) => new Vector3(p.x, p.y, p.z);
        /// <summary>A point of the weapon in metres, and a point of the world seen from the weapon.</summary>
        static Vector3 W(Item i, P3 p) => new Vector3(p.x, p.y, p.z)*i.Size; static Vector3 In(Item i, Vector3 world) => Quaternion.Inverse(i.M.transform.rotation)*(world-i.M.transform.position);
        static Vector3 Butt(Item i) => i.Stock ? W(i, i.D.Butt)+(i.Stock.localPosition-i.StockHome)*i.Size : W(i, i.D.Butt);

        // ---- what is carried
        public Item Add(NxModel m, GripDef d, bool left = false)
        {
            var i = new Item { M = m, D = d, H = Grips.Hold(d.Class), Left = left, Mag = m.Node("mag"), On = d.On != null ? m.Node(d.On) : null, Moving = d.Moving != null ? m.Node(d.Moving) : null }; if (i.Mag) { i.MagHome = i.Mag.localPosition; i.MagTurn = i.Mag.localRotation; } if (i.Moving) i.MovingHome = i.Moving.localPosition; i.Muzzle = m.Node("muzzle"); i.Stock = m.Node("stock"); if (i.Stock) i.StockHome = i.Stock.localPosition; Items.Add(i); Places(); return i;
        }
        public Item Find(NxModel m) { foreach (var i in Items) if (i.M == m) return i; return null; }
        public void Remove(Item i) { if (i == null) return; Items.Remove(i); if (Main == i) Main = null; Places(); }
        /// <summary>Two weapons never share a place, and what lies further out on the back gets a layer of its own. A shield covers whatever hangs there and takes nobody's place.</summary>
        void Places()
        {
            int used = 0, back = 0; foreach (var i in Items) { var p = i.D.Carry; if (i.Left) { i.Place = p; continue; } if (i.D.Class == HoldClass.Shield) { i.Place = CarryAt.BackR; continue; } if (p == CarryAt.Hip && Has(CarryAt.Thigh)) p = CarryAt.Loin; for (int k = 0; k < 4 && (used & 1 << (int)p) != 0; k++) p = p == CarryAt.BackR ? CarryAt.BackL : p == CarryAt.BackL ? CarryAt.Loin : p == CarryAt.Loin ? CarryAt.BackR : CarryAt.BackR; used |= 1 << (int)p; i.Place = p; bool b = p == CarryAt.BackR || p == CarryAt.BackL; if (b) i.Layer = back++; else i.Layer = 0; }
        }
        /// <summary>What hangs on the back lies as close as it can: only the things that hang there now take room.</summary>
        void Layers(float dt)
        {
            int deep = 0; foreach (var i in Items) { if (i.Left || i.Place != CarryAt.BackR && i.Place != CarryAt.BackL || i.D.Class == HoldClass.Shield) continue; i.Layer = Kit.Damp(i.Layer, deep, 6, dt); if (i.Out < .5f && i.M && i.M.gameObject.activeSelf) deep++; } foreach (var i in Items) if (i.D.Class == HoldClass.Shield) i.Layer = Kit.Damp(i.Layer, deep, 6, dt);
        }
        bool Has(CarryAt c) { foreach (var i in Items) if (i.D.Carry == c) return true; return false; }

        /// <summary>It is being loaded or looked at.</summary>
        public bool Handled => load > .1f || look > .1f;
        /// <summary>A shot: the weapon runs back into the shoulder and rises.</summary>
        public void Shot(float kick) { pushV -= Mathf.Min(1.5f, .55f+kick*.35f); riseV += Mathf.Min(260, 50+kick*62); if (Main != null) Main.Since = 0; }

        // ---- the frame
        public void Solve(float dt)
        {
            R.Home(); L.Home(); Tidy(); scale = R.Scale = L.Scale = root.lossyScale.x; var m = Main; if (!ReferenceEquals(based, rig.Base)) { based = rig.Base; rests = Grips.Rests(based); far_ = Grips.Stows(based); } bool stows = Stow || far_ && rig.AimWeight < .25f;
            foreach (var i in Items) { bool on = i.Want && !stows; float to = on ? 1 : 0; i.Speed = on ? i.H.Swings && i.D.Class != HoldClass.Pistol ? 13 : rig.AimWeight > .1f || !i.D.Shoulder ? 6.5f : 4 : 3.2f; i.Out = Mathf.MoveTowards(i.Out, to, dt*i.Speed); i.Since += dt; if (i.M) i.Size = i.M.transform.lossyScale.x; }
            pocket = Kit.Damp(pocket, V(Fit.Pocket), 5, dt); bare = Kit.Damp(bare, Fit.Bare ? 1 : 0, 5, dt); Kit.Spring(ref push, ref pushV, 0, 5.5f, .62f, dt); Kit.Spring(ref rise, ref riseV, 0, 4.4f, .55f, dt); push = Mathf.Clamp(push, -.035f, .012f); Layers(dt); Parts();
            if (!Hands) { Mounted(dt); return; }
            if (m == null || !m.M || m.Out <= 0 && !m.Want) { Rest(dt); Carry(null); return; }
            if (m.H.Swings && m.D.Class != HoldClass.Pistol) { Swung(m, dt); Carry(m); return; }
            Held(m, dt); Carry(m);
        }
        void Rest(float dt) { lead = aim = leftW = rightW = side_ = 0; leftWarm = poseWarm = lastPose = false; load = look = 0; R.Forget(); L.Forget(); LeftGap = 0; }

        /// <summary>Guns: from the shoulder (or the eye) outwards.</summary>
        void Held(Item m, float dt)
        {
            var act = rig.Act; string clip = act != null ? act.name : null; bool reloading = clip == "reload", looking = clip != null && clip.StartsWith("inspect"), touch = clip == "fire_mode"; float fast = new Vector2(rig.LocalVelocity.x, rig.LocalVelocity.z).magnitude; if (!ReferenceEquals(acted, clip)) { acted = clip; keeps = Grips.Keeps(clip); points = Grips.Points(clip); } bool tumbles = clip == "roll" || clip == "land_roll" || clip == "air_roll", body = keeps && rests && !(m.H.Swings && fast > 4.5f && !tumbles && rig.AimWeight < .1f && !reloading && !looking && rig.Base != "hover" && rig.Base != "ascend_idle");
            bool rolls = tumbles || clip == "dash" || clip == "jump" || rig.Base == "fall" || rig.Base == "slide" || clip != null && clip.StartsWith("reel"); float want = rig.AimWeight*(reloading || looking || tumbles ? 0 : 1);
            lead = Mathf.MoveTowards(lead, body ? 1 : 0, dt*7); aim = Kit.Damp(aim, want, 20, dt); if (aim > .985f && want > .985f) aim = 1; run = Kit.Damp(run, Mathf.InverseLerp(4.8f, 7, fast)*(rig.Base == "hover" ? 0 : 1), 7, dt); tuck = Kit.Damp(tuck, rolls ? 1 : 0, tumbles ? 26 : 12, dt); lean = Quaternion.Slerp(root.rotation, rig.Chest.rotation, tuck); load = Kit.Damp(load, reloading && rig.ActLeft > .22f ? 1 : touch ? .35f : 0, reloading ? 11 : 9, dt); look = Kit.Damp(look, looking && rig.ActLeft > .35f ? 1 : 0, 7, dt); one = Kit.Damp(one, OneHand ? 1 : 0, 9, dt); if (looking) { float u = rig.ActTime/act.Length; lookSide = Kit.Ease((u-.44f)/.16f); }
            // where it belongs
            Turn(m, dt); Vector3 dir = Direction(m); var body_ = Body(m, dir, dt); var pose = body_;
            var rel = Lies(m, 0, 0); if (lead < 1) { var hand = Pos3.Of(R.Hand)*rel.Inverse; pose = Pos3.Lerp(hand, pose, Kit.Ease(lead)); }
            float o = Kit.Ease(m.Out); if (m.Out < 1) { var from = Place(m); pose = Pos3.Lerp(from, pose, o); pose.P += (root.right*.10f*Mathf.Sign(root.InverseTransformPoint(from.P).x+.02f)+root.forward*.05f)*Mathf.Sin(o*Mathf.PI)*scale; }
            // what does not aim hangs free, so it comes as near as the left arm needs
            float free = Mathf.Max(look, 1-aim*lead); if (free > .01f && leftW > 0 && !reloading) 
            {
                Vector3 c = pose.At(OnPoint(m, m.D.From)), to = L.Up.position-c; float over = to.magnitude-(.585f-.03f*look)*scale, near = Mathf.Min(over, .14f*scale), k = free*Kit.Ease(leftW);
                if (over > 0) pose.P += to.normalized*(near*k);
                // a thick breastplate leaves no room to come nearer: then it turns towards the left hand
                if (over > near && over > 0) { Vector3 g = pose.At(W(m, m.D.Grip)); c += to.normalized*(near*k); var q = Quaternion.RotateTowards(Quaternion.identity, Quaternion.FromToRotation(c-g, L.Up.position-g), Mathf.Min(28, (over-near)*k/Mathf.Max(.1f, (c-g).magnitude)*Mathf.Rad2Deg*1.15f)); pose = new Pos3(g+q*(pose.P-g), q*pose.Q); }
            }
            // aimed it only gives as much as a shoulder pushed forward, and along the barrel, so it still points at the target
            if (m.D.Shoulder) { float away = Off(m, pose)*Kit.Ease(lead)*o; pose.P += rig.Chest.forward*(away*(1-aim*lead))+pose.Q*Vector3.forward*(Mathf.Min(away, .022f*scale)*aim*lead); }
            float worked = Worked(m, reloading); Head(m, pose, dir, aim*lead*o, dt);
            // right hand
            rightW = Mathf.Max(Kit.Ease(lead), 1-o)*Mathf.Clamp01(m.Out*3.5f); var goal = pose*rel; Vector3 up = lean*Vector3.up, side = lean*Vector3.right, fwd = lean*Vector3.forward, hintR = side*tuned.ElbowR.x+up*tuned.ElbowR.y+fwd*tuned.ElbowR.z; Vector3 shrug = up*(tuned.Shrug*aim*(m.D.Shoulder ? 1 : 0)); if (worked > 0) goal = Pos3.Lerp(goal, Bolt(m, pose), Kit.Ease(worked));
            Fence(R, m, pose); R.Reach(goal, hintR, shrug, rightW, dt); Tilt = 0;
            if (R.Bend > 26 && rightW > .5f) { goal = Ease_(goal, m, R, worked > 0 ? 12 : 7.5f, out float t); if (worked <= 0) Tilt = t; R.Reach(goal, hintR, Vector3.zero, rightW, 0); }
            // what does not aim gives way itself, before the wrist has to
            float spare = 1-aim*lead; if (spare > .01f && R.Bend > 29 && worked <= 0 && rightW > .5f)
            {
                var q = Quaternion.RotateTowards(Quaternion.identity, Quaternion.FromToRotation(goal.Q*R.Fd, R.Hand.position-R.Fore.position), Mathf.Min(30, R.Bend-29)*spare); Vector3 mid = goal.At(R.Middle(m.D.Radius*m.Size, Fit));
                pose = new Pos3(mid+q*(pose.P-mid), q*pose.Q); goal = new Pos3(mid+q*(goal.P-mid), q*goal.Q); R.Reach(goal, hintR, Vector3.zero, rightW, 0);
            }
            // turned that way its stock may have come back into the chest
            if (m.D.Shoulder && aim*lead < .99f && worked <= 0 && lead >= 1 && m.Out >= 1)
            {
                Vector3 d = rig.Chest.forward*(Off(m, pose)*(1-aim*lead));
                if (d.sqrMagnitude > 1e-6f) { pose.P += d; goal.P += d; R.Reach(goal, hintR, Vector3.zero, rightW, 0); }
            }
            if (R.Miss > .004f && worked <= 0 && m.Out >= 1 && lead >= 1) { Vector3 d = R.Hand.position-goal.P; pose.P += d; }
            // between a clip that swings the arm and the aim of the body the hand is on its way: what it holds goes with it
            else if (lead < 1 && worked <= 0 && m.Out >= 1) pose = Pos3.Of(R.Hand)*(goal.Inverse*pose);
            Put(m, pose); lastTurn = Quaternion.Inverse(root.rotation)*pose.Q; lastPose = true;
            R.Close(m.D.Radius*m.Size, worked > .3f ? 0 : Mathf.Max(rightW, lead < 1 ? 1 : 0)*Mathf.Clamp01(m.Out*4-2), Fit, Finger(m, pose)); if (worked > .3f) R.Close(.010f, 1, Fit);
            // left hand
            bool second = body && !OneHand && !points && L.Ok && m.D.Support != Support.None && m.Out > .55f; leftW = Mathf.MoveTowards(leftW, second ? 1 : 0, dt*(reloading ? 9 : 7)); if (leftW <= 0) { leftWarm = false; L.Forget(); LeftGap = 0; return; }
            Left(m, pose, reloading ? rig.ActTime/act.Length : -1, dt);
        }
        /// <summary>A thick breastplate or a long gun puts the support out of reach. Then the chest turns further away from the target, as far as the left arm is short, and the head stays.</summary>
        void Turn(Item m, float dt)
        {
            float want = 0; if (m.D.Shoulder && !OneHand && m.D.Support != Support.None && lastPose) { Vector3 c = Pocket+root.rotation*lastTurn*(OnPoint(m, m.D.From)-Butt(m)); want = Mathf.Clamp((Vector3.Distance(c, L.Up.position)-(.572f+.028f*aim*lead)*scale)/(.0040f*scale), 0, 32)*Kit.Ease(lead); }
            side_ = Kit.Damp(side_, want, 8, dt); if (side_ < .05f) return; Vector3 up = lean*Vector3.up; Transform chest = rig.Chest, spine = chest.parent, neck = rig.Neck, head = rig.HeadBone; spine.rotation = Quaternion.AngleAxis(side_*.4f, up)*spine.rotation; chest.rotation = Quaternion.AngleAxis(side_*.6f, up)*chest.rotation; neck.rotation = Quaternion.AngleAxis(-side_*.5f, up)*neck.rotation; head.rotation = Quaternion.AngleAxis(-side_*.5f, up)*head.rotation;
        }
        /// <summary>How far a gun has to go forward so that its rear part lies in front of the chest and not in it.</summary>
        float Off(Item m, Pos3 pose)
        {
            var rear = m.D.Rear; if (rear == null) return 0; var c = rig.Chest; var inv = Quaternion.Inverse(c.rotation); Vector3 out_ = m.Stock ? (m.Stock.localPosition-m.StockHome)*m.Size : Vector3.zero; float most = 0;
            for (int i = 0; i < rear.Length; i++) for (int k = -1; k <= 1; k += 2)
            {
                Vector3 p = inv*(pose.At(new Vector3(rear[i].x*k, rear[i].y, rear[i].z)*m.Size+(i < 6 ? out_ : Vector3.zero))-c.position)/scale; float x = Mathf.Abs(p.x); if (x > .17f || p.y < -.04f || p.y > .28f) continue;
                float d = Fit.FrontAt(x, p.y)+.002f-p.z; if (d > most) most = Mathf.Max(most, d*Mathf.InverseLerp(.17f, .15f, x)*Mathf.InverseLerp(.28f, .25f, p.y)*Mathf.InverseLerp(-.04f, 0, p.y));
            }
            return Mathf.Min(most, .11f)*scale;
        }
        /// <summary>How deep the lower face stands in the rear part of the gun, metres.</summary>
        float Jaw(Item m, Pos3 pose)
        {
            var rear = m.D.Rear; if (rear == null) return 0; var head = Pos3.Of(rig.HeadBone); var inv = pose.Inverse; Vector3 out_ = m.Stock ? (m.Stock.localPosition-m.StockHome)*m.Size : Vector3.zero; float most = 0;
            for (int i = 0; i < jaw.Length; i++) for (int s = -1; s <= 1; s += 2)
            {
                Vector3 p = inv.At(head.At(new Vector3(jaw[i].x*s, jaw[i].y, jaw[i].z)*scale)); if (p.z < rear[0].z*m.Size+out_.z || p.z > rear[8].z*m.Size) continue;
                for (int k = 0; k < 8; k += 2)
                {
                    float a = rear[k].z*m.Size+(k < 6 ? out_.z : 0), b = rear[k+2].z*m.Size+(k < 4 ? out_.z : 0); if (p.z < a || p.z > b) continue; float t = (p.z-a)/Mathf.Max(.001f, b-a), top = Mathf.Lerp(rear[k+1].y, rear[k+3].y, t)*m.Size, low = Mathf.Lerp(rear[k].y, rear[k+2].y, t)*m.Size, wide = Mathf.Lerp(Mathf.Max(rear[k].x, rear[k+1].x), Mathf.Max(rear[k+2].x, rear[k+3].x), t)*m.Size;
                    most = Mathf.Max(most, Mathf.Min(Mathf.Min(top-p.y, p.y-low), wide-Mathf.Abs(p.x))); break;
                }
            }
            return most;
        }
        /// <summary>Lower edge of the face from the head joint: chin, jaw, cheek.</summary>
        static readonly Vector3[] jaw = { new Vector3(.018f, -.060f, .078f), new Vector3(.034f, -.060f, .050f), new Vector3(.048f, -.042f, .030f), new Vector3(.046f, -.040f, .062f), new Vector3(.060f, -.020f, .025f), new Vector3(.055f, -.020f, .060f) };
        float cheek = 1;
        /// <summary>What the clips of the moment allow, looked up only when they change.</summary>
        Quaternion lean = Quaternion.identity; string based = "", acted = ""; bool rests = true, far_, keeps = true, points; float one;
        float side_; Quaternion lastTurn = Quaternion.identity; bool lastPose;
        /// <summary>Turn the hand a little towards the forearm where the wrist would bend too far. The palm stays where it is.</summary>
        Pos3 Ease_(Pos3 goal, Item m, GripArm a, float most, out float tilt)
        {
            Vector3 f = (a.Hand.position-a.Fore.position).normalized, h = goal.Q*a.Fd; tilt = Mathf.Min(most, a.Bend-26); var q = Quaternion.RotateTowards(Quaternion.identity, Quaternion.FromToRotation(h, f), tilt); Vector3 mid = goal.At(a.Middle(m.D.Radius*m.Size, Fit)); return new Pos3(mid+q*(goal.P-mid), q*goal.Q);
        }

        /// <summary>Tells an arm where the gun is. Only long guns are in the way of a forearm.</summary>
        void Fence(GripArm a, Item m, Pos3 pose) { if (m.D.Shoulder) a.Shun(pose, m.D.Rear, m.Size, m.Stock ? m.Stock.localPosition.z-m.StockHome.z : 0, a == R ? .05f : m.D.From.z+.10f, Fit.Sleeve); else a.Free(); }

        /// <summary>The wrist of the right hand in the space of the weapon.</summary>
        Pos3 Lies(Item m, float turnBy, float cantBy)
        {
            var d = m.D; Vector3 th = V(d.Up).normalized, fd = Vector3.ProjectOnPlane(Mathf.Abs(th.z) > .9f ? Vector3.down : Mathf.Abs(th.x) > .9f ? Vector3.down : Vector3.forward, th).normalized; float s = m.Left ? -1 : 1; Vector3 pa = s > 0 ? Vector3.Cross(fd, th) : Vector3.Cross(th, fd);
            var q = Quaternion.AngleAxis(-(d.Turn+turnBy)*s, th); fd = q*fd; pa = q*pa; var c = Quaternion.AngleAxis((d.Cant+cantBy)*s, pa); return (m.Left ? L : R).On(W(m, d.Grip), c*fd, c*th, d.Radius*m.Size, Fit);
        }
        Vector3? Finger(Item m, Pos3 pose)
        {
            Vector3 t = W(m, m.D.Trigger); if (aim < .55f) t = Vector3.Lerp(new Vector3(.024f, t.y+.012f, t.z+.020f), t, Mathf.InverseLerp(.15f, .55f, aim)); else t += new Vector3(.004f, 0, 0); var h = pose*Lies(m, 0, 0); return Quaternion.Inverse(h.Q)*(pose.At(t)-h.P);
        }

        // ---- where the weapon is
        Vector3 Direction(Item m) => At.HasValue ? (At.Value-Pocket).normalized : Quaternion.AngleAxis(rig.Aim.x, root.up)*Quaternion.AngleAxis(-rig.Aim.y, root.right)*root.forward;
        Pos3 Body(Item m, Vector3 dir, float dt)
        {
            var d = m.D; var h = m.H; var chest = rig.Chest; Vector3 p = V(h.Low.At), e = V(h.Low.Turn); if (rig.Base == "crouch" || rig.Base == "crouch_walk" || rig.Base == "slide") e.x -= 16; void Mix(StanceDef s, float k) { p = Vector3.Lerp(p, V(s.At), k); e = Vector3.Lerp(e, V(s.Turn), k); }
            Mix(h.Run, run); if (d.Shoulder) Mix(h.Up, one); Mix(h.Tuck, tuck*(1-one)); Mix(h.Load, load); if (look > .001f) { Mix(h.LookA, look*(1-lookSide)); if (lookSide > 0) Mix(h.LookB, look*lookSide); }
            var q = Quaternion.Euler(e.x, e.y, -e.z); if (!poseWarm) { off = p; turn = q; poseWarm = true; lastDir = dir; } off = Kit.Damp(off, p, 12, dt); turn = Kit.Damp(turn, q, 12, dt);
            // the frame the resting poses are drawn in: mostly the chest, but calmer
            var frame = Quaternion.Slerp(root.rotation, chest.rotation, Mathf.Lerp(.55f, 1, tuck)); var rest = frame*turn; Vector3 hold = d.Shoulder ? Butt(m) : W(m, d.Grip), anchor = d.Shoulder ? chest.TransformPoint(pocket)+chest.rotation*(off*(1-aim))*scale : chest.position+chest.rotation*off*scale;
            // a heavy thing lags a little behind a quick turn, but not while aiming
            Vector3 v = dt > 0 ? (dir-lastDir)/dt : Vector3.zero; lastDir = dir; Kit.Spring(ref sway, ref swayV, Vector3.ClampMagnitude(v*-.012f, .06f), 3, .7f, dt);
            var goal = new Pos3(anchor-rest*hold, rest); if (aim <= .001f) { goal.P += sway*.35f; goal.P += goal.Q*Vector3.forward*push; return goal; }
            Quaternion q1 = rest; Vector3 at = At ?? anchor+dir*60, up = root.up; if (Vector3.Dot(at-anchor, root.forward) < 1.2f) at = anchor+dir*Mathf.Max(1.2f, Vector3.Distance(at, anchor)); Vector3 bore = new Vector3(0, Bore(m), 0); Vector3 base_ = anchor;
            if (!d.Shoulder) { var look_ = Quaternion.LookRotation(dir, up); Vector3 eye = rig.HeadBone.position+look_*new Vector3(.012f, .035f, .070f)*scale; float reach = h.Reach*scale; hold = new Vector3(0, d.Sight.y*m.Size, 0); base_ = eye+look_*Vector3.forward*reach; }
            Quaternion straight = Quaternion.LookRotation(at-base_, up); for (int i = 0; i < 3; i++) { Vector3 o = base_-straight*hold; straight = Quaternion.LookRotation(at-(o+straight*bore), up); }
            float k = Kit.Ease(aim); var full = new Pos3(base_-straight*hold, straight); full.Q = straight*Quaternion.Euler(-rise*k, 0, 0); full.P = base_-full.Q*hold+straight*Vector3.forward*(push*k);
            if (aim >= 1) return full; if (d.Shoulder) { var r = Quaternion.Slerp(q1, full.Q, k); return new Pos3(anchor-r*Butt(m)+r*Vector3.forward*push*k, r); } return Pos3.Lerp(goal, full, k);
        }
        static float Bore(Item m) => m.Muzzle ? In(m, m.Muzzle.position).y : .1f;

        /// <summary>Bring the eye to the sight line: the neck leans over and forward, the face keeps looking at the target.</summary>
        void Head(Item m, Pos3 pose, Vector3 dir, float weight, float dt)
        {
            float w = weight*Mathf.Lerp(.45f, 1, bare); if (w < .01f || !m.D.Shoulder) return; Transform neck = rig.Neck, head = rig.HeadBone; Vector3 line = pose.At(W(m, m.D.Sight)), f = pose.Q*Vector3.forward, eye = head.position+head.rotation*new Vector3(.020f, .035f, .072f)*scale, d = line-eye; d -= f*Vector3.Dot(d, f); Vector3 arm = eye-neck.position; Vector3 ax = Vector3.Cross(arm, d); if (ax.sqrMagnitude < 1e-8f) return;
            float deg = Mathf.Min(Fit.Cheek, d.magnitude/arm.magnitude*Mathf.Rad2Deg)*w; ax.Normalize(); Quaternion n0 = neck.localRotation, h0 = head.localRotation;
            void Lean(float k) { neck.localRotation = n0; head.localRotation = h0; neck.rotation = Quaternion.AngleAxis(deg*k*.62f, ax)*neck.rotation; head.rotation = Quaternion.AngleAxis(deg*k*.38f, ax)*head.rotation; var back = Quaternion.FromToRotation(head.rotation*Vector3.forward, dir); head.rotation = Quaternion.Slerp(Quaternion.identity, back, .75f*w)*head.rotation; }
            // the cheek comes down on the stock, not into it: as far over as the lower face stays free
            float lo = -.6f, hi = 1; Lean(1); if (Jaw(m, pose) > .003f*scale) for (int i = 0; i < 5; i++) { float k = (lo+hi)/2; Lean(k); if (Jaw(m, pose) > .003f*scale) hi = k; else lo = k; } else lo = 1;
            cheek = Kit.Damp(cheek, lo, 14, dt); Lean(cheek);
        }

        void Put(Item m, Pos3 s) { m.M.transform.SetPositionAndRotation(s.P, s.Q); }
    }
}
