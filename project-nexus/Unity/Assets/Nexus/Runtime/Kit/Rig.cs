using System;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Moves a figure. Once per frame, in this order: base clip or steps, held upper body pose, one-shot action, soft change between them (this file and RigGait.cs),
    /// then weight, lean, aim and gaze (RigBody.cs), the feet (RigFeet.cs) and at last the hands (RigHands.cs).
    /// </summary>
    public sealed partial class Rig : MonoBehaviour
    {
        public event Action<string> Event;
        public Transform[] T;
        public float Speed = 1;
        public Vector2 Aim;
        /// <summary>Lean and LeanForward are extra tilts from outside, in degrees: banking in flight, wall run. What a body does by itself on the ground is added here.</summary>
        public float AimWeight, Lean, LeanForward;
        /// <summary>Off for figures on a turntable: their feet are not held.</summary>
        public bool Feet = true;
        public Vector3 LocalVelocity;
        public Transform LeftHand;
        public float LeftHandWeight;
        /// <summary>Only on V2 people, null on V1 models.</summary>
        public Fingers Hands;
        public Face Face;
        int fingR = -1, thumbR, fingL, thumbL;

        public ClipBank Bank { get; private set; }
        /// <summary>How this body moves. Never null.</summary>
        public GaitDef Gait { get; private set; } = Gaits.Get("human");

        Vector3 rootBind;
        Pose basePose, upper, action, mix;
        /// <summary>1 for joints an upper body clip takes over.</summary>
        bool[] mask;
        string cur;
        RigClip clip;
        float time, phase;
        bool moving;
        RigClip up;
        float upTime, upWeight, upTarget, upFade;
        RigClip act;
        float actTime, actWeight, actOut, actSpeed = 1, actLegs = 1;
        bool actUpper;
        public Vector3 Kick, kickV;
        readonly Vector3[] scarfV = new Vector3[3], scarfX = new Vector3[3];
        int hips, spine, chest, neck, headB, armR, foreR, handR, armL, foreL, handL, footRi, footLi, thighR, scarf;

        public string Current => act != null ? act.name : cur;
        public string Base => cur;
        public bool Acting => act != null;
        public float ActionTime => act != null ? actTime : -1;
        public Transform Hips => T[hips];
        public Transform Chest => T[chest];
        public Transform HeadBone => T[headB];
        public Transform HandR => T[handR];
        public Transform HandL => T[handL];
        public Transform FootR => T[footRi];
        public Transform FootL => T[footLi];
        public Transform ForeR => T[foreR];
        public Transform ForeL => T[foreL];

        public static Rig On(NxModel m, GaitDef gait = null, string family = "human")
        {
            var r = m.gameObject.AddComponent<Rig>();
            r.Bank = ClipBank.Of(family);
            if (gait != null) r.Gait = gait;
            // The turntable of the showroom turns the figure, not its feet. A test bench that wants real steps switches them on.
            r.Feet = !m.GetComponentInParent<Showroom>();
            r.Bind(m);
            r.Hands = Fingers.On(m);
            r.Face = Face.On(m);
            return r;
        }
        /// <summary>Change the way of moving, for example with a transformation.</summary>
        public void Wear(GaitDef g)
        {
            if (g == null || g == Gait) return;
            Gait = g;
            if (clip != null && Bank.Get(cur, g.Set) is RigClip c && c != clip) { clip = c; Soften(.4f); }
            else if (moving) Soften(.4f);
        }

        void Bind(NxModel m)
        {
            var names = Bank.Bones;
            int n = names.Length;
            T = new Transform[n];
            for (int i = 0; i < n; i++)
            {
                T[i] = m.Bone(names[i]);
                if (!T[i]) T[i] = Kit.Child(i == 0 ? transform : T[0], names[i]);
            }
            rootBind = T[0].localPosition;
            basePose = new Pose(n);
            upper = new Pose(n);
            action = new Pose(n);
            mix = new Pose(n);
            last = new Pose(n);
            before = new Pose(n);
            off = new Vector3[n];
            offV = new Vector3[n];
            // Roles by name. A skeleton without a role (a beast without arms) gets the hips there, so nothing breaks.
            int B(string s) => Bank.Bone(s);
            int Role(string s) => Mathf.Max(0, B(s));
            hips = Role("hips");
            spine = Role("spine");
            chest = Role("chest");
            neck = Role("neck");
            headB = Role("head");
            armR = Role("arm_r");
            foreR = Role("fore_r");
            handR = Role("hand_r");
            armL = Role("arm_l");
            foreL = Role("fore_l");
            handL = Role("hand_l");
            footRi = Role("foot_r");
            footLi = Role("foot_l");
            thighR = Role("thigh_r");
            scarf = B("scarf1");
            fingR = B("fing_r");
            thumbR = B("thumb_r");
            fingL = B("fing_l");
            thumbL = B("thumb_l");
            mask = new bool[n];
            for (int i = 0; i < n; i++) mask[i] = !(i == hips || names[i].StartsWith("thigh") || names[i].StartsWith("shin") || names[i].StartsWith("foot") || names[i].StartsWith("toe") || names[i].StartsWith("scarf"));
            BindLegs();
            Play("idle", 0);
        }

        /// <summary>Move another model with the same skeleton onto this one. Rigid nodes named bone__piece are hung on that bone.</summary>
        public void Adopt(NxModel m)
        {
            var root = m.transform; root.SetParent(transform, false); root.localPosition = Vector3.zero; root.localRotation = Quaternion.identity; var names = Bank.Bones;
            var model = new Vector3[names.Length]; for (int i = 0; i < names.Length; i++) { var b = m.Bone(names[i]); model[i] = b ? root.InverseTransformPoint(b.position) : Vector3.zero; }
            foreach (var p in m.parts) if (p.renderer is SkinnedMeshRenderer s) { var b = s.bones; for (int i = 0; i < b.Length; i++) { int k = b[i] ? Bank.Bone(b[i].name) : 0; b[i] = k >= 0 ? T[k] : Own(b[i].name) ?? T[handOf(b[i].name)]; } s.bones = b; s.rootBone = T[hips]; }
            foreach (var t in m.nodes)
            {
                int k = t.name.IndexOf("__", StringComparison.Ordinal); if (k < 0 || t.parent != root) continue; int bone = Bank.Bone(t.name.Substring(0, k)); if (bone < 0) continue; Vector3 p = t.localPosition-model[bone]; var q = t.localRotation; t.SetParent(T[bone], false); t.localPosition = p; t.localRotation = q;
            }
            foreach (var b in m.bones) if (b && b.parent == root) Destroy(b.gameObject); m.bones = T;
        }

        /// <summary>Joint that only V2 people have: fingers, eyes.</summary>
        Transform Own(string n) { var m = GetComponent<NxModel>(); return m ? m.Bone(n) : null; }
        int handOf(string n) => n.EndsWith("_l") ? handL : n.EndsWith("_r") ? handR : 0;

        // ---------------------------------------------------------------- layers
        /// <summary>Base clip of the whole body. A family with its own version of the clip shows that one.</summary>
        public void Play(string name, float blend = .18f, float at = 0)
        {
            if (cur == name && !moving && other == null) return;
            var c = Bank.Get(name, Gait.Set);
            if (c == null) return;
            cur = name;
            clip = c;
            other = null;
            time = at;
            moving = false;
            Soften(blend);
        }
        /// <summary>Upper body pose that stays until it is replaced. Null lets go.</summary>
        public void Hold(string name, float weight = 1, float blend = .15f)
        {
            if (name == null) { upTarget = 0; upFade = blend; return; }
            var c = Bank.Get(name, Gait.Set);
            if (c == null) return;
            if (up != c)
            {
                if (up != null && upWeight > .05f) Soften(blend);
                up = c;
                upTime = 0;
            }
            upTarget = weight;
            upFade = blend;
        }
        /// <summary>One-shot action over everything else.</summary>
        public void Do(string name, float speed = 1, bool upperOnly = false, float blendOut = .16f)
        {
            var c = Bank.Get(name, Gait.Set);
            if (c == null) return;
            act = c;
            actTime = 0;
            actSpeed = speed;
            actUpper = upperOnly;
            actOut = blendOut;
            actWeight = 1;
            actLegs = upperOnly || moving && c.plant ? 0 : 1;
            Soften(.12f);
        }
        public void Stop() { if (act != null) actTime = Mathf.Max(actTime, act.Length-actOut); }
        public void Cancel() { if (act != null) Soften(.12f); act = null; actWeight = 0; }
        public void Recoil(float amount) => kickV += new Vector3(Kit.R(-.4f, .4f), .8f, -2.2f)*amount;

        void Fire(RigClip c, float a, float b) { if (c?.events == null || Event == null) return; foreach (var e in c.events) if (a < e.t && b >= e.t || c.loop && b > c.Length && b-c.Length >= e.t && a < c.Length) Event(e.name); }

        public void Tick(float dt)
        {
            dt *= Speed;
            if (dt <= 0) return;
            Watch(dt);
            SampleBase(dt);
            Layers(dt);
            Smooth(dt);
            for (int i = 0; i < T.Length; i++) T[i].localRotation = mix.Q[i];
            if (Hands != null && fingR >= 0) Hands.Tick(mix.Q[fingR], mix.Q[thumbR], mix.Q[fingL], mix.Q[thumbL]);
            T[hips].localPosition = rootBind+mix.Root*size;
            Procedural(dt);
        }

        /// <summary>
        /// Upper body pose and action go over the steps. The trunk is mixed in the space of the figure and not joint by joint: a chest that aims ahead stays ahead,
        /// whatever the hips do below it.
        /// </summary>
        void Layers(float dt)
        {
            mix.Set(basePose);
            var m = mix.Q;
            Quaternion h = m[hips], s = h*m[spine], c = s*m[chest];
            upWeight = Mathf.MoveTowards(upWeight, upTarget, dt/Mathf.Max(.01f, upFade));
            if (up != null && upWeight > 0)
            {
                upTime += dt;
                Bank.Sample(up, upTime, upper);
                float w = Kit.Ease(upWeight), body = w*(steady || !moving ? .94f : .55f);
                Quaternion us = upper.Q[hips]*upper.Q[spine], uc = us*upper.Q[chest];
                for (int i = 0; i < m.Length; i++) if (mask[i]) m[i] = w >= 1 ? upper.Q[i] : Quaternion.Slerp(m[i], upper.Q[i], w);
                s = Quaternion.Slerp(s, us, body);
                c = Quaternion.Slerp(c, uc, body);
            }
            if (act != null)
            {
                float o = actTime, len = act.Length;
                actTime += dt*actSpeed;
                actWeight = actTime > len-actOut ? Mathf.Clamp01((len-actTime)/actOut) : 1;
                Bank.Sample(act, actTime, action);
                // While the figure travels, the legs go on walking under an action that would stand.
                actLegs = Mathf.MoveTowards(actLegs, actUpper || moving && act.plant && go.sqrMagnitude > 1 ? 0 : 1, dt*6);
                float w = Kit.Ease(actWeight), low = w*Kit.Ease(actLegs);
                Quaternion ah = action.Q[hips], us = ah*action.Q[spine], uc = us*action.Q[chest];
                for (int i = 0; i < m.Length; i++) { float k = mask[i] ? w : low; if (k > 0) m[i] = k >= 1 ? action.Q[i] : Quaternion.Slerp(m[i], action.Q[i], k); }
                mix.Root = Vector3.Lerp(mix.Root, action.Root, low);
                h = m[hips];
                float body = actUpper ? w*.8f : w;
                s = Quaternion.Slerp(s, us, body);
                c = Quaternion.Slerp(c, uc, body);
                var was = act;
                if (actTime >= len) { act = null; actWeight = 0; }
                Fire(was, o, actTime);
            }
            // Hips that turn towards the way take only a part of the trunk with them.
            if (Mathf.Abs(hipTurn) > .05f)
            {
                float free = steady || upWeight > .5f || act != null ? 0 : .55f;
                h = Quaternion.AngleAxis(hipTurn, Vector3.up)*h;
                s = Quaternion.AngleAxis(hipTurn*Mathf.Lerp(.5f, .8f, free), Vector3.up)*s;
                c = Quaternion.AngleAxis(hipTurn*free, Vector3.up)*c;
            }
            if (Gait.Stoop != 0)
            {
                s *= Quaternion.AngleAxis(Gait.Stoop*.5f, Vector3.right);
                c *= Quaternion.AngleAxis(Gait.Stoop, Vector3.right);
                m[neck] = Quaternion.AngleAxis(-Gait.Stoop*.8f, Vector3.right)*m[neck];
            }
            m[hips] = h;
            m[spine] = Quaternion.Inverse(h)*s;
            m[chest] = Quaternion.Inverse(s)*c;
        }

        // ---------------------------------------------------------------- soft changes
        // A change of clip never fades from a frozen picture. The new clip counts from its first moment, and the distance to the pose shown before, together with
        // its speed, dies away like a damped spring. So a movement keeps its swing through any change, and changes can follow each other at any time.
        Pose last, before;
        Vector3[] off, offV;
        Vector3 offRoot, offRootV;
        float softRate = 25, softLeft, wantSoft = -1, lastDt;
        bool shown;

        void Soften(float seconds) => wantSoft = wantSoft < 0 ? seconds : Mathf.Min(wantSoft, seconds);

        static Vector3 Log(Quaternion q)
        {
            if (q.w < 0) q = new Quaternion(-q.x, -q.y, -q.z, -q.w);
            float s = Mathf.Sqrt(q.x*q.x+q.y*q.y+q.z*q.z);
            return s < 1e-6f ? Vector3.zero : new Vector3(q.x, q.y, q.z)*(2*Mathf.Atan2(s, q.w)/s);
        }
        static Quaternion Exp(Vector3 v)
        {
            float a = v.magnitude;
            if (a < 1e-6f) return Quaternion.identity;
            float s = Mathf.Sin(a*.5f)/a;
            return new Quaternion(v.x*s, v.y*s, v.z*s, Mathf.Cos(a*.5f));
        }

        void Smooth(float dt)
        {
            if (!shown) wantSoft = -1;
            if (wantSoft == 0) { softLeft = 0; wantSoft = -1; }
            if (wantSoft > 0)
            {
                softRate = 4.6f/Mathf.Clamp(wantSoft, .05f, .8f);
                softLeft = wantSoft*2.2f;
                wantSoft = -1;
                float r = 1/Mathf.Max(.004f, lastDt);
                for (int i = 0; i < off.Length; i++)
                {
                    off[i] = Log(last.Q[i]*Quaternion.Inverse(mix.Q[i]));
                    offV[i] = Vector3.ClampMagnitude(Log(last.Q[i]*Quaternion.Inverse(before.Q[i]))*r, 9);
                }
                offRoot = last.Root-mix.Root;
                offRootV = Vector3.ClampMagnitude((last.Root-before.Root)*r, 2.5f);
            }
            if (softLeft > 0)
            {
                softLeft -= dt;
                float y = softRate, e = Mathf.Exp(-y*dt);
                for (int i = 0; i < off.Length; i++)
                {
                    Vector3 x = off[i], j = offV[i]+x*y;
                    off[i] = e*(x+j*dt);
                    offV[i] = e*(offV[i]-j*(y*dt));
                    mix.Q[i] = Exp(off[i])*mix.Q[i];
                }
                Vector3 n = offRootV+offRoot*y;
                offRoot = e*(offRoot+n*dt);
                offRootV = e*(offRootV-n*(y*dt));
                mix.Root += offRoot;
            }
            var t = before;
            before = last;
            last = t;
            last.Set(mix);
            lastDt = dt;
            shown = true;
        }
    }
}
