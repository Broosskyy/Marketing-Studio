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
            if (head != null) return; var f = Walkthrough.Swap("-nexus-anims") ?? Resources.Load<TextAsset>("Anims/heroes").bytes; int n = BitConverter.ToInt32(f, 4); head = JsonUtility.FromJson<Head>(Encoding.UTF8.GetString(f, 8, n)); data = new float[(f.Length-8-n)/4]; Buffer.BlockCopy(f, 8+n, data, 0, data.Length*4);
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
    public sealed partial class Rig : MonoBehaviour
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
        public void Hold(string name, float weight = 1, float blend = .15f) { if (name == null) { upTarget = 0; upFade = blend; return; } var c = AnimBank.Get(name); if (c == null) return; if (up != c) { up = c; upTime = 0; } upTarget = weight; upFade = blend; }
        public void Do(string name, float speed = 1, bool upperOnly = false, float blendOut = .16f) { var c = AnimBank.Get(name); if (c == null) return; if (act != null && actWeight > .2f) { from.Set(basePose); } act = c; actTime = 0; actSpeed = speed; actUpper = upperOnly; actOut = blendOut; if (actWeight <= 0) actWeight = .01f; }
        public void Stop() { if (act != null) actTime = Mathf.Max(actTime, act.Length-actOut); }
        public void Cancel() { act = null; actWeight = 0; }
        public void Recoil(float amount) => kickV += new Vector3(Kit.R(-.4f, .4f), .8f, -2.2f)*amount;

        void Fire(RigClip c, float a, float b) { if (c?.events == null || Event == null) return; foreach (var e in c.events) if (a < e.t && b >= e.t || c.loop && b > c.Length && b-c.Length >= e.t && a < c.Length) Event(e.name); }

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
    }
}
