using UnityEngine;

namespace Nexus
{
    /// <summary>Place and turn together.</summary>
    public struct Pos3
    {
        public Vector3 P; public Quaternion Q; public Pos3(Vector3 p, Quaternion q) { P = p; Q = q; }
        public Vector3 At(Vector3 local) => P+Q*local;
        public static Pos3 operator *(Pos3 a, Pos3 b) => new Pos3(a.P+a.Q*b.P, a.Q*b.Q);
        public Pos3 Inverse { get { var q = Quaternion.Inverse(Q); return new Pos3(q*-P, q); } }
        public static Pos3 Lerp(Pos3 a, Pos3 b, float k) => k <= 0 ? a : k >= 1 ? b : new Pos3(Vector3.Lerp(a.P, b.P, k), Quaternion.Slerp(a.Q, b.Q, k));
        public static Pos3 Of(Transform t) => new Pos3(t.position, t.rotation);
    }

    /// <summary>
    /// One arm of the shared skeleton that puts its palm on a given place: shoulder girdle, elbow, roll of the forearm, wrist and the closing of every finger around a round bar.
    /// The elbow goes where the wrist bends least. Allocates nothing after creation.
    /// </summary>
    public sealed class GripArm
    {
        /// <summary>Fingers, thumb side and palm of the right hand in the rest pose.</summary>
        static readonly Vector3 FdR = new Vector3(.597f, -.796f, .103f).normalized, ThR = (Vector3.forward-FdR*FdR.z).normalized;
        public readonly Vector3 Fd, Th, Pa; public readonly Transform Hand, Fore, Up; public readonly float Side;
        /// <summary>Of the last frame: bend of the wrist in degrees and how far the hand stayed away from its goal in metres.</summary>
        public float Bend { get; private set; } public float Miss { get; private set; } public float Weight { get; private set; }
        readonly Transform clav; readonly Vector3 u0, f0, n0; readonly Quaternion upInv, foreInv, handInv; readonly float l1, l2, lc, ta, tb, tc; float swivel; bool warm;
        readonly Transform[] fa = new Transform[5], fb = new Transform[5]; readonly Quaternion[] ra = new Quaternion[5], rb = new Quaternion[5]; readonly Vector2[] knuckle = new Vector2[4], bone = new Vector2[4]; readonly float[] tip = new float[4]; readonly Vector3 curl; readonly bool fingers; readonly Transform mitt; Vector3 thumbA, thumbB;

        public GripArm(NxModel m, Rig rig, float side)
        {
            Side = side; string s = side > 0 ? "_r" : "_l"; Fd = new Vector3(FdR.x*side, FdR.y, FdR.z); Th = new Vector3(ThR.x*side, ThR.y, ThR.z); Pa = side > 0 ? Vector3.Cross(Fd, Th) : Vector3.Cross(Th, Fd); handInv = Quaternion.Inverse(Quaternion.LookRotation(Fd, Th));
            clav = rig.Joint("clav"+s); Up = rig.Joint("arm"+s); Fore = rig.Joint("fore"+s); Hand = rig.Joint("hand"+s); mitt = rig.Joint("fing"+s);
            Ok = clav && Up && Fore && Hand; if (!Ok) return;
            u0 = Fore.localPosition.normalized; f0 = Hand.localPosition.normalized; n0 = Vector3.Cross(u0, f0).normalized; l1 = Fore.localPosition.magnitude; l2 = Hand.localPosition.magnitude; lc = Up.localPosition.magnitude; upInv = Quaternion.Inverse(Quaternion.LookRotation(u0, n0)); foreInv = Quaternion.Inverse(Quaternion.LookRotation(f0, n0));
            home = Hand.localPosition; ta = Vector3.Dot(Th, f0); tb = Vector3.Dot(Th, n0); tc = Vector3.Dot(Th, Vector3.Cross(f0, n0)); curl = Vector3.Cross(Fd, Pa);
            for (int i = 0; i < 5; i++) { string n = i < 4 ? "f"+(i+1) : "th"; fa[i] = m.Bone(n+"a"+s); fb[i] = m.Bone(n+"b"+s); if (fa[i]) ra[i] = fa[i].localRotation; if (fb[i]) rb[i] = fb[i].localRotation; }
            fingers = fa[0] && fb[0]; if (!fingers) return;
            for (int i = 0; i < 4; i++) { if (!fa[i] || !fb[i]) { fingers = false; return; } knuckle[i] = Flat(fa[i].localPosition); bone[i] = Flat(fb[i].localPosition); tip[i] = bone[i].magnitude*(i == 3 ? 1.55f : 1.45f); }
            thumbA = fb[4] ? fb[4].localPosition : Th*.03f; thumbB = (Fd*.72f+Pa*.54f+Th*.43f).normalized;
        }
        /// <summary>Bodies may lack this arm.</summary>
        public readonly bool Ok;
        readonly Vector3 home;
        /// <summary>The hand back to the end of the forearm. Clips only turn joints: whatever pushes the hand away (a recoil did, six millimetres with every shot) would add up for ever.</summary>
        public void Home() { if (Ok) Hand.localPosition = home; }
        /// <summary>Millimetres between the hand and the end of the forearm, and degrees the wrist is wrung around the forearm. Both show as torn or pinched skin.</summary>
        public float Torn => Ok ? Vector3.Distance(Hand.localPosition, home)*Scale*1000 : 0;
        public float Twist { get { if (!Ok) return 0; var q = Hand.localRotation; return Mathf.Abs(Mathf.DeltaAngle(0, 2*Mathf.Atan2(q.x*f0.x+q.y*f0.y+q.z*f0.z, q.w)*Mathf.Rad2Deg)); } }
        Vector2 Flat(Vector3 v) => new Vector2(Vector3.Dot(v, Fd), Vector3.Dot(v, Pa));

        /// <summary>Wrist pose that lays the palm on a bar: middle of the bar, where the fingers point, where the thumb side points, radius.</summary>
        public Pos3 On(Vector3 middle, Vector3 fingersTo, Vector3 thumbTo, float radius, FitDef fit)
        {
            var q = Quaternion.LookRotation(fingersTo, thumbTo)*handInv; return new Pos3(middle-q*Middle(radius, fit), q);
        }
        /// <summary>Middle of the bar the palm lies on, seen from the wrist.</summary>
        public Vector3 Middle(float radius, FitDef fit) => Fd*((fit.Knuckle-.022f)*Scale)+Pa*(fit.Palm*Scale+radius);
        /// <summary>Size of the body, set once a frame.</summary>
        public float Scale = 1;
        public void Forget() { warm = false; Weight = Miss = 0; if (!Ok) return; Bend = Vector3.Angle(Hand.position-Fore.position, Hand.rotation*Fd); Miss = 0; }

        /// <summary>The body of a gun in its own space: its measured rear part, and in front of the grip a box that ends at a given place. The arm keeps its thickness away from it where the elbow has a choice.</summary>
        public void Shun(Pos3 of, P3[] rear, float size, float back, float end, float sleeve) { shuns = rear != null; box = of.Inverse; this.rear = rear; this.size = size; this.back = back; this.end = end; thick = sleeve*Scale; }
        public void Free() => shuns = false;
        bool shuns; Pos3 box; P3[] rear; float size, back, end, thick;
        /// <summary>How deep a forearm that ends at the wrist w and comes along f would stand in that box, in metres.</summary>
        public float Bump(Vector3 w, Vector3 f) => shuns ? Mathf.Max(In(w-f*(.09f*Scale)), In(w-f*(.16f*Scale))) : 0;
        /// <summary>The same for the upper arm that starts at the shoulder s and goes along u. Its upper half may touch, that is where the stock sits.</summary>
        float Upper(Vector3 s, Vector3 u) { if (!shuns) return 0; /* a cuff may be twice as thick as the arm above the elbow */ float by = Mathf.Min(1.15f, .066f*Scale/thick); u *= l1*Scale; return Mathf.Max(In(s+u*.55f, by), Mathf.Max(In(s+u*.75f, by), In(s+u*.95f, by))); }
        float In(Vector3 p, float by = 1)
        {
            p = box.At(p)/size; float z = Mathf.Clamp(p.z, rear[0].z+back, end), low = .035f, high = .130f, wide = .025f;
            for (int k = 0; k < 8; k += 2)
            {
                float a = rear[k].z+(k < 6 ? back : 0), b = rear[k+2].z+(k < 4 ? back : 0); if (z > b) continue; float t = Mathf.Clamp01((z-a)/Mathf.Max(.001f, b-a)); high = Mathf.Lerp(rear[k+1].y, rear[k+3].y, t); low = k == 6 ? rear[6].y : Mathf.Lerp(rear[k].y, rear[k+2].y, t); wide = Mathf.Lerp(Mathf.Max(rear[k].x, rear[k+1].x), Mathf.Max(rear[k+2].x, rear[k+3].x), t); break;
            }
            float x = Mathf.Max(0, Mathf.Abs(p.x)-wide), y = Mathf.Max(0, Mathf.Max(low-p.y, p.y-high)); z = p.z-z; return Mathf.Max(0, thick*by-Mathf.Sqrt(x*x+y*y+z*z)*size);
        }

        /// <summary>Upper arm and forearm stretched out, in metres.</summary>
        public float Length => (l1+l2)*Scale;
        /// <summary>How far the wrist would have to bend for a pose, in degrees, with the elbow where it helps most. Moves nothing.</summary>
        public float Strain(Pos3 goal, Vector3 hint)
        {
            float a1 = l1*Scale, a2 = l2*Scale; Vector3 s = Up.position, to = goal.P-s; float far = to.magnitude, d = Mathf.Clamp(far, Mathf.Abs(a1-a2)+.02f, (a1+a2)*.998f); Vector3 dir = far > .001f ? to/far : Vector3.down, a = Vector3.ProjectOnPlane(hint, dir).normalized, b = Vector3.Cross(dir, a), fd = goal.Q*Fd;
            float x = (a1*a1+d*d-a2*a2)/(2*d), h = Mathf.Sqrt(Mathf.Max(0, a1*a1-x*x)), best = 180; Vector3 rest = dir*(d-x); for (int i = -4; i <= 4; i++) { float r = i*.42f; best = Mathf.Min(best, Vector3.Angle(rest-(a*Mathf.Cos(r)+b*Mathf.Sin(r))*h, fd)+Mathf.Abs(i)*2); }
            return best;
        }
        /// <summary>Bring the wrist to a pose. Hint is where the elbow would like to be, out the direction away from the body, weight blends with the clip.</summary>
        public void Reach(Pos3 goal, Vector3 hint, Vector3 shrug, float weight, float dt)
        {
            Weight = weight; if (!Ok || weight <= .002f) { Forget(); return; } float scale = Scale; Quaternion kc = clav.localRotation, ku = Up.localRotation, kf = Fore.localRotation, kh = Hand.localRotation; float a1 = l1*scale, a2 = l2*scale, full = a1+a2;
            Vector3 s = Up.position, to = goal.P-s; float far = to.magnitude, need = Mathf.Clamp(far-full*.90f, 0, lc*scale*.45f); if (need > 0 || shrug != Vector3.zero) { Vector3 c = clav.position; clav.rotation = Quaternion.FromToRotation(s-c, s+to/Mathf.Max(far, .01f)*need+shrug*scale-c)*clav.rotation; s = Up.position; to = goal.P-s; far = to.magnitude; }
            float d = Mathf.Clamp(far, Mathf.Abs(a1-a2)+.02f, full*.998f); Vector3 dir = far > .001f ? to/far : Vector3.down; float x = (a1*a1+d*d-a2*a2)/(2*d), h = Mathf.Sqrt(Mathf.Max(0, a1*a1-x*x)); Vector3 a = Vector3.ProjectOnPlane(hint, dir); if (a.sqrMagnitude < 1e-5f) a = Vector3.ProjectOnPlane(Vector3.down+hint*.1f+new Vector3(.01f, 0, .02f), dir); a.Normalize(); Vector3 b = Vector3.Cross(dir, a), w = s+dir*d, mid = s+dir*x, fd = goal.Q*Fd, th = goal.Q*Th;
            float Cost(float t)
            {
                float r = t*Mathf.Deg2Rad; Vector3 e = mid+(a*Mathf.Cos(r)+b*Mathf.Sin(r))*h; Vector3 u = (e-s)/a1, f = (w-e)/a2, n = Vector3.Cross(u, f).normalized, c = Vector3.Cross(f, n); float bend = Mathf.Acos(Mathf.Clamp(Vector3.Dot(f, fd), -1, 1))*Mathf.Rad2Deg; Vector3 t0 = f*ta+n*tb+c*tc; float roll = Vector3.SignedAngle(Vector3.ProjectOnPlane(t0, f), Vector3.ProjectOnPlane(th, f), f);
                return Sq(Mathf.Max(0, bend-6)/28)+Sq(Mathf.Max(0, bend-28)/14)+/* a broken wrist is worse than a pressed sleeve */ Sq(Mathf.Max(0, bend-38.5f)/4)+.45f*Sq(roll/75)+Sq(Mathf.Max(0, Mathf.Abs(roll)-105)/22)+.30f*Sq(t/60)+Sq(Bump(w, f)/.02f)+Sq(Upper(s, u)/.02f);
            }
            /* a second reach in the same frame keeps the elbow where the first one put it */ float best = 1e9f, pick = swivel; if (!warm || dt > 0) for (int i = -7; i <= 7; i++) { float t = i*14, cost = Cost(t); if (warm) cost += .12f*Sq((t-swivel)/30); if (cost < best) { best = cost; pick = t; } }
            // the worse the elbow lies, the sooner it moves
            swivel = warm ? Kit.Damp(swivel, pick, dt > 0 ? 14+26*Mathf.Clamp01(Cost(swivel)-best) : 14, dt) : pick; warm = true;
            {
                float r = swivel*Mathf.Deg2Rad; Vector3 e = mid+(a*Mathf.Cos(r)+b*Mathf.Sin(r))*h, u = (e-s)/a1, f = (w-e)/a2, n = Vector3.Cross(u, f).normalized; Up.rotation = Quaternion.LookRotation(u, n)*upInv; var q = Quaternion.LookRotation(f, n)*foreInv; var rel = Quaternion.Inverse(q)*goal.Q; float roll = 2*Mathf.Atan2(rel.x*f0.x+rel.y*f0.y+rel.z*f0.z, rel.w)*Mathf.Rad2Deg; roll = Mathf.DeltaAngle(0, roll);
                Fore.rotation = q*Quaternion.AngleAxis(roll*.55f, f0); Hand.rotation = goal.Q;
            }
            if (weight < 1) { clav.localRotation = Quaternion.Slerp(kc, clav.localRotation, weight); Up.localRotation = Quaternion.Slerp(ku, Up.localRotation, weight); Fore.localRotation = Quaternion.Slerp(kf, Fore.localRotation, weight); Hand.localRotation = Quaternion.Slerp(kh, Hand.localRotation, weight); }
            Miss = Vector3.Distance(Hand.position, goal.P); Bend = Vector3.Angle(Hand.position-Fore.position, Hand.rotation*Fd);
        }
        static float Sq(float v) => v*v;

        // ---- fingers
        /// <summary>Close the hand around the bar it lies on. Point is where the index finger goes instead, in the space of the hand, for a trigger or along the frame.</summary>
        public void Close(float radius, float weight, FitDef fit, Vector3? point = null)
        {
            if (weight <= .002f) return; radius /= Scale; if (point.HasValue) point = point.Value/Scale; var c = new Vector2(fit.Knuckle-.022f, fit.Palm+radius);
            if (!fingers) { if (mitt) mitt.localRotation = Quaternion.Slerp(mitt.localRotation, Quaternion.AngleAxis(Mathf.Lerp(88, 55, Mathf.InverseLerp(.012f, .035f, radius)), curl), weight); return; }
            for (int i = 0; i < 4; i++)
            {
                float a, b; if (i == 0 && point.HasValue) { var p = Flat(point.Value); Bends(i, p, 0, 0, out a, out b); } else Bends(i, c, radius+.0085f, radius+.0075f, out a, out b);
                fa[i].localRotation = Quaternion.Slerp(fa[i].localRotation, Quaternion.AngleAxis(a, curl)*ra[i], weight); fb[i].localRotation = Quaternion.Slerp(fb[i].localRotation, Quaternion.AngleAxis(b, curl)*rb[i], weight);
            }
            if (!fa[4] || !fb[4]) return; float wide = Mathf.InverseLerp(.017f, .027f, radius); Vector3 root = fa[4].localPosition, j = Fd*(c.x-radius-.011f)+Pa*(c.y-.014f)+Th*.032f, end = Vector3.Lerp(Fd*(c.x-radius*.2f)+Pa*(c.y+radius+.009f)+Th*.040f, Fd*(c.x-radius-.004f)+Pa*(c.y+radius*.7f)+Th*.070f, wide);
            var q = Quaternion.FromToRotation(ra[4]*thumbA, j-root); Vector3 k = root+q*(ra[4]*thumbA); fa[4].localRotation = Quaternion.Slerp(fa[4].localRotation, q*ra[4], weight); var g = Quaternion.FromToRotation(thumbB, end-k); fb[4].localRotation = Quaternion.Slerp(fb[4].localRotation, Quaternion.Inverse(q*ra[4])*g*rb[4], weight);
        }
        /// <summary>Angles of the two joints of a finger so that the second joint lies at distance r1 and the tip at distance r2 from a middle. With both zero the tip touches the point itself.</summary>
        void Bends(int i, Vector2 c, float r1, float r2, out float a, out float b)
        {
            Vector2 d = c-knuckle[i]; float len = bone[i].magnitude, t = tip[i], far = Mathf.Max(.001f, d.magnitude), own = Mathf.Atan2(bone[i].y, bone[i].x), to = Mathf.Atan2(d.y, d.x); if (r1 <= 0) { far = Mathf.Clamp(far, Mathf.Abs(len-t)+.002f, (len+t)*.995f); r1 = t; }
            float one = to-Mathf.Acos(Mathf.Clamp((far*far+len*len-r1*r1)/(2*far*len), -1, 1)); a = Mathf.Clamp((one-own)*Mathf.Rad2Deg, -12, 95); one = own+a*Mathf.Deg2Rad; Vector2 j = knuckle[i]+new Vector2(Mathf.Cos(one), Mathf.Sin(one))*len; d = c-j; far = Mathf.Max(.001f, d.magnitude); to = Mathf.Atan2(d.y, d.x);
            float two = r2 <= 0 ? to : to-Mathf.Acos(Mathf.Clamp((far*far+t*t-r2*r2)/(2*far*t), -1, 1)); b = Mathf.Clamp(Mathf.DeltaAngle(one*Mathf.Rad2Deg, two*Mathf.Rad2Deg), -5, 112);
        }
    }
}
