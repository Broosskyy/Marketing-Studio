using System;
using System.Collections.Generic;
using System.Text;
using UnityEngine;

namespace Nexus
{
    [Serializable] public class ClipEvent { public float t; public string name; }
    [Serializable] public class RigClip { public string name; public int frames, offset; public float fps, speed; public bool loop; public ClipEvent[] events; public float Length => (frames-1)/fps; }
    public sealed class Pose { public Vector3 Root; public readonly Quaternion[] Q; public Pose(int n) { Q = new Quaternion[n]; for (int i = 0; i < n; i++) Q[i] = Quaternion.identity; } public void Set(Pose p) { Root = p.Root; Array.Copy(p.Q, Q, Q.Length); } }

    /// <summary>Baked clips of the hero skeleton, written by Art/anim.py.</summary>
    public static class AnimBank
    {
        [Serializable] class Head { public int version, stride; public string[] bones; public RigClip[] clips; }
        static Head head; static float[] data; static readonly Dictionary<string, RigClip> clips = new Dictionary<string, RigClip>(); static readonly Dictionary<string, int> index = new Dictionary<string, int>();
        public static string[] Bones { get { Load(); return head.bones; } }
        public static IEnumerable<string> Names { get { Load(); return clips.Keys; } }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() { head = null; data = null; clips.Clear(); index.Clear(); }
        static void Load()
        {
            if (head != null) return; var f = Resources.Load<TextAsset>("Anims/heroes").bytes; int n = BitConverter.ToInt32(f, 4); head = JsonUtility.FromJson<Head>(Encoding.UTF8.GetString(f, 8, n)); data = new float[(f.Length-8-n)/4]; Buffer.BlockCopy(f, 8+n, data, 0, data.Length*4);
            foreach (var c in head.clips) clips[c.name] = c; for (int i = 0; i < head.bones.Length; i++) index[head.bones[i]] = i;
        }
        public static RigClip Get(string n) { Load(); return n != null && clips.TryGetValue(n, out var c) ? c : null; }
        public static int Bone(string n) { Load(); return index.TryGetValue(n, out int i) ? i : -1; }
        public static void Sample(RigClip c, float time, Pose p)
        {
            float f = c.loop ? Mathf.Repeat(time, c.Length)*c.fps : Mathf.Clamp(time*c.fps, 0, c.frames-1); int a = Mathf.Min((int)f, c.frames-1), b = Mathf.Min(a+1, c.frames-1); float k = f-a; int s = head.stride, i = c.offset+a*s, j = c.offset+b*s;
            p.Root = new Vector3(data[i]+(data[j]-data[i])*k, data[i+1]+(data[j+1]-data[i+1])*k, data[i+2]+(data[j+2]-data[i+2])*k); i += 3; j += 3;
            for (int q = 0; q < p.Q.Length; q++, i += 4, j += 4)
            {
                float x = data[i]+(data[j]-data[i])*k, y = data[i+1]+(data[j+1]-data[i+1])*k, z = data[i+2]+(data[j+2]-data[i+2])*k, w = data[i+3]+(data[j+3]-data[i+3])*k, l = 1/Mathf.Sqrt(x*x+y*y+z*z+w*w); p.Q[q] = new Quaternion(x*l, y*l, z*l, w*l);
            }
        }
        public static void Blend(Pose a, Pose b, float k, Pose o, bool[] mask = null)
        {
            if (mask == null) o.Root = Vector3.Lerp(a.Root, b.Root, k); else o.Root = a.Root;
            for (int i = 0; i < o.Q.Length; i++) o.Q[i] = mask != null && !mask[i] ? a.Q[i] : k <= 0 ? a.Q[i] : k >= 1 ? b.Q[i] : Quaternion.Slerp(a.Q[i], b.Q[i], k);
        }
    }

    /// <summary>Plays clips on the shared skeleton: base layer, held upper body pose, one-shot actions, aim, lean, foot placement and cloth.</summary>
    public sealed class Rig : MonoBehaviour
    {
        public event Action<string> Event;
        public Transform[] T; public float Speed = 1; public Vector2 Aim; public float AimWeight, Lean, LeanForward; public bool Feet; public Vector3 LocalVelocity; public Transform LeftHand; public float LeftHandWeight;
        /// <summary>Only on V2 people, null on V1 models.</summary>
        public Fingers Hands; public Face Face; int fingR = -1, thumbR, fingL, thumbL;
        Vector3[] bind; Vector3 rootBind; Pose basePose, from, upper, action, mix, tmpA, tmpB; bool[] mask;
        string cur; RigClip clip; float time, fade = 1, fadeLen = .2f, phase, moveSpeed; bool moving;
        RigClip up; float upTime, upWeight, upTarget, upFade; RigClip act; float actTime, actWeight, actOut, actSpeed = 1; bool actUpper; public Vector3 Kick, kickV; float footL, footR, drop; readonly Vector3[] scarfV = new Vector3[3], scarfX = new Vector3[3];
        int hips, spine, chest, neck, headB, armR, foreR, handR, armL, foreL, handL, thighR, shinR, footRi, thighL, shinL, footLi, scarf;
        public string Current => act != null ? act.name : cur; public string Base => cur; public bool Acting => act != null; public float ActionTime => act != null ? actTime : -1;
        public Transform Hips => T[hips]; public Transform Chest => T[chest]; public Transform HeadBone => T[headB]; public Transform HandR => T[handR]; public Transform HandL => T[handL]; public Transform FootR => T[footRi]; public Transform FootL => T[footLi]; public Transform ForeR => T[foreR]; public Transform ForeL => T[foreL];

        public static Rig On(NxModel m)
        {
            var r = m.gameObject.AddComponent<Rig>(); r.Bind(m); r.Hands = Fingers.On(m); r.Face = Face.On(m); return r;
        }
        void Bind(NxModel m)
        {
            var names = AnimBank.Bones; int n = names.Length; T = new Transform[n]; bind = new Vector3[n]; for (int i = 0; i < n; i++) { T[i] = m.Bone(names[i]); if (!T[i]) T[i] = Kit.Child(i == 0 ? transform : T[0], names[i]); bind[i] = T[i].localPosition; } rootBind = bind[0];
            basePose = new Pose(n); from = new Pose(n); upper = new Pose(n); action = new Pose(n); mix = new Pose(n); tmpA = new Pose(n); tmpB = new Pose(n); int B(string s) => AnimBank.Bone(s);
            hips = B("hips"); spine = B("spine"); chest = B("chest"); neck = B("neck"); headB = B("head"); armR = B("arm_r"); foreR = B("fore_r"); handR = B("hand_r"); armL = B("arm_l"); foreL = B("fore_l"); handL = B("hand_l"); thighR = B("thigh_r"); shinR = B("shin_r"); footRi = B("foot_r"); thighL = B("thigh_l"); shinL = B("shin_l"); footLi = B("foot_l"); scarf = B("scarf1"); fingR = B("fing_r"); thumbR = B("thumb_r"); fingL = B("fing_l"); thumbL = B("thumb_l");
            mask = new bool[n]; for (int i = 0; i < n; i++) mask[i] = !(i == hips || names[i].StartsWith("thigh") || names[i].StartsWith("shin") || names[i].StartsWith("foot") || names[i].StartsWith("toe") || names[i].StartsWith("scarf")); Play("idle", 0);
        }

        /// <summary>Move another model with the same skeleton onto this one. Rigid nodes named bone__piece are hung on that bone.</summary>
        public void Adopt(NxModel m)
        {
            var root = m.transform; root.SetParent(transform, false); root.localPosition = Vector3.zero; root.localRotation = Quaternion.identity; var names = AnimBank.Bones;
            var model = new Vector3[names.Length]; for (int i = 0; i < names.Length; i++) { var b = m.Bone(names[i]); model[i] = b ? root.InverseTransformPoint(b.position) : Vector3.zero; }
            foreach (var p in m.parts) if (p.renderer is SkinnedMeshRenderer s) { var b = s.bones; for (int i = 0; i < b.Length; i++) { int k = b[i] ? AnimBank.Bone(b[i].name) : 0; b[i] = k >= 0 ? T[k] : Own(b[i].name) ?? T[handOf(b[i].name)]; } s.bones = b; s.rootBone = T[hips]; }
            foreach (var t in m.nodes)
            {
                int k = t.name.IndexOf("__", StringComparison.Ordinal); if (k < 0 || t.parent != root) continue; int bone = AnimBank.Bone(t.name.Substring(0, k)); if (bone < 0) continue; Vector3 p = t.localPosition-model[bone]; var q = t.localRotation; t.SetParent(T[bone], false); t.localPosition = p; t.localRotation = q;
            }
            foreach (var b in m.bones) if (b && b.parent == root) Destroy(b.gameObject); m.bones = T;
        }

        /// <summary>Joint that only V2 people have: fingers, eyes.</summary>
        Transform Own(string n) { var m = GetComponent<NxModel>(); return m ? m.Bone(n) : null; }
        int handOf(string n) => n.EndsWith("_l") ? handL : n.EndsWith("_r") ? handR : 0;

        // ---- layers
        public void Play(string name, float blend = .18f, float at = 0) { if (cur == name && !moving) return; var c = AnimBank.Get(name); if (c == null) return; from.Set(basePose); cur = name; clip = c; time = at; fade = blend <= 0 ? 1 : 0; fadeLen = Mathf.Max(.01f, blend); moving = false; }
        /// <summary>Walk, run and sprint share one phase, so feet stay in step while the speed changes.</summary>
        public void Move(float speed, bool backwards = false, float blend = .16f) { string n = backwards ? "back" : "move"; if (cur != n) { from.Set(basePose); cur = n; clip = null; fade = 0; fadeLen = blend; moving = true; } moveSpeed = speed; }
        public void Hold(string name, float weight = 1, float blend = .15f) { if (name == null) { upTarget = 0; upFade = blend; return; } var c = AnimBank.Get(name); if (c == null) return; if (up != c) { up = c; upTime = 0; } upTarget = weight; upFade = blend; }
        public void Do(string name, float speed = 1, bool upperOnly = false, float blendOut = .16f) { var c = AnimBank.Get(name); if (c == null) return; if (act != null && actWeight > .2f) { from.Set(basePose); } act = c; actTime = 0; actSpeed = speed; actUpper = upperOnly; actOut = blendOut; if (actWeight <= 0) actWeight = .01f; }
        public void Stop() { if (act != null) actTime = Mathf.Max(actTime, act.Length-actOut); }
        public void Cancel() { act = null; actWeight = 0; }
        public void Recoil(float amount) => kickV += new Vector3(Kit.R(-.4f, .4f), .8f, -2.2f)*amount;

        void Fire(RigClip c, float a, float b) { if (c?.events == null || Event == null) return; foreach (var e in c.events) if (a < e.t && b >= e.t || c.loop && b > c.Length && b-c.Length >= e.t && a < c.Length) Event(e.name); }

        void SampleBase(float dt)
        {
            if (moving)
            {
                bool back = cur == "back"; float s = Mathf.Max(.2f, moveSpeed); RigClip a, b; float k; if (back) { a = b = AnimBank.Get("run_back"); k = 0; } else if (s < 1.45f) { a = b = AnimBank.Get("walk"); k = 0; } else if (s < 5.6f) { a = AnimBank.Get("walk"); b = AnimBank.Get("run"); k = Mathf.InverseLerp(1.45f, 5.6f, s); } else { a = AnimBank.Get("run"); b = AnimBank.Get("sprint"); k = Mathf.InverseLerp(5.6f, 9.6f, s); }
                float len = Mathf.Lerp(a.Length, b.Length, k), native = Mathf.Lerp(a.speed, b.speed, k), rate = Mathf.Clamp(s/native, .35f, 1.7f)/len, old = phase; phase += dt*rate; foreach (var e in a.events) { float t = e.t/a.Length; if (old < t && phase >= t) Event?.Invoke(e.name); } if (phase >= 1) phase -= 1;
                AnimBank.Sample(a, phase*a.Length, tmpA); if (k > 0) { AnimBank.Sample(b, phase*b.Length, tmpB); AnimBank.Blend(tmpA, tmpB, k, mix); } else mix.Set(tmpA);
                if (s < .9f) { AnimBank.Sample(AnimBank.Get("idle"), Time.time, tmpB); AnimBank.Blend(tmpB, mix, s/.9f, tmpA); mix.Set(tmpA); }
            }
            else { float o = time; time += dt; Fire(clip, o, time); if (clip.loop && time > clip.Length) time -= clip.Length; AnimBank.Sample(clip, time, mix); }
            if (fade < 1) { fade = Mathf.Min(1, fade+dt/fadeLen); AnimBank.Blend(from, mix, Kit.Ease(fade), basePose); } else basePose.Set(mix);
        }

        public void Tick(float dt)
        {
            dt *= Speed; SampleBase(dt); mix.Set(basePose);
            upWeight = Mathf.MoveTowards(upWeight, upTarget, dt/Mathf.Max(.01f, upFade)); if (up != null && upWeight > 0) { upTime += dt; AnimBank.Sample(up, upTime, upper); AnimBank.Blend(mix, upper, Kit.Ease(upWeight), tmpA, mask); mix.Set(tmpA); }
            if (act != null)
            {
                float o = actTime; actTime += dt*actSpeed; var c = act; float len = act.Length; actWeight = actTime > len-actOut ? Mathf.Clamp01((len-actTime)/actOut) : Mathf.MoveTowards(actWeight, 1, dt/.07f); AnimBank.Sample(act, actTime, action); AnimBank.Blend(mix, action, Kit.Ease(actWeight), tmpA, actUpper ? mask : null); mix.Set(tmpA); if (actTime >= len) { act = null; actWeight = 0; } Fire(c, o, actTime);
            }
            for (int i = 0; i < T.Length; i++) T[i].localRotation = mix.Q[i];
            if (Hands != null && fingR >= 0) Hands.Tick(mix.Q[fingR], mix.Q[thumbR], mix.Q[fingL], mix.Q[thumbL]);
            T[hips].localPosition = rootBind+mix.Root; Procedural(dt);
        }

        void Procedural(float dt)
        {
            Vector3 right = transform.right, upv = transform.up; Kit.Spring(ref Kick, ref kickV, Vector3.zero, 4.2f, .62f, dt);
            if (Mathf.Abs(Lean) > .1f || Mathf.Abs(LeanForward) > .1f) T[hips].rotation = Quaternion.AngleAxis(-Lean, transform.forward)*Quaternion.AngleAxis(LeanForward, right)*T[hips].rotation;
            float p = Mathf.Clamp(Aim.y, -70, 70)*AimWeight, y = Mathf.Clamp(Aim.x, -80, 80)*AimWeight; if (AimWeight > .01f) { var q = Quaternion.AngleAxis(y*.5f, upv)*Quaternion.AngleAxis(-p*.5f, right); T[spine].rotation = q*T[spine].rotation; T[chest].rotation = q*T[chest].rotation; }
            if (Kick.sqrMagnitude > 1e-6f) { T[chest].rotation = Quaternion.AngleAxis(Kick.z*9, right)*Quaternion.AngleAxis(Kick.x*8, upv)*T[chest].rotation; T[handR].position += transform.TransformVector(new Vector3(0, Kick.y*.02f, Kick.z*.03f)); }
            if (Feet) PlaceFeet(dt); else { drop = Kit.Damp(drop, 0, 12, dt); footL = footR = 0; }
            if (LeftHand && LeftHandWeight > .01f) { TwoBone(T[armL], T[foreL], T[handL], Vector3.Lerp(T[handL].position, LeftHand.position, LeftHandWeight), -transform.right*.7f-upv); }
            if (scarf >= 0 && T[scarf].childCount >= 0 && scarf+2 < T.Length) Cloth(dt);
        }
        void PlaceFeet(float dt)
        {
            Vector3 fr = T[footRi].position, fl = T[footLi].position; float baseY = transform.position.y; float a = Offset(fr, baseY), b = Offset(fl, baseY); footR = Kit.Damp(footR, a, 14, dt); footL = Kit.Damp(footL, b, 14, dt); drop = Kit.Damp(drop, Mathf.Min(0, Mathf.Min(a, b)), 12, dt);
            T[hips].position += Vector3.up*drop; TwoBone(T[thighR], T[shinR], T[footRi], fr+Vector3.up*footR, transform.forward); TwoBone(T[thighL], T[shinL], T[footLi], fl+Vector3.up*footL, transform.forward);
        }
        static float Offset(Vector3 foot, float baseY) => Physics.Raycast(new Vector3(foot.x, baseY+.55f, foot.z), Vector3.down, out var h, 1.05f, L.Solid, QueryTriggerInteraction.Ignore) ? Mathf.Clamp(h.point.y-baseY, -.45f, .45f) : 0;

        /// <summary>Analytic two bone solver that keeps the bend direction near the hint.</summary>
        public static void TwoBone(Transform a, Transform b, Transform c, Vector3 target, Vector3 hint)
        {
            var keep = c.rotation; Vector3 pa = a.position, pb = b.position, pc = c.position; float l1 = Vector3.Distance(pa, pb), l2 = Vector3.Distance(pb, pc), d = Mathf.Clamp(Vector3.Distance(pa, target), Mathf.Abs(l1-l2)+.01f, (l1+l2)*.999f); Vector3 dir = (target-pa).normalized; if (dir == Vector3.zero) return;
            Vector3 bend = Vector3.ProjectOnPlane(pb-pa, dir); if (bend.sqrMagnitude < .0004f) bend = Vector3.ProjectOnPlane(hint, dir); bend.Normalize(); float x = (l1*l1+d*d-l2*l2)/(2*d), h = Mathf.Sqrt(Mathf.Max(0, l1*l1-x*x)); Vector3 e = pa+dir*x+bend*h, t = pa+dir*d;
            a.rotation = Quaternion.FromToRotation(pb-pa, e-pa)*a.rotation; b.rotation = Quaternion.FromToRotation(c.position-b.position, t-b.position)*b.rotation; c.rotation = keep;
        }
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
