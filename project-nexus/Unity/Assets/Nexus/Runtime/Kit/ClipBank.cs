using System;
using System.Collections.Generic;
using System.Text;
using UnityEngine;

namespace Nexus
{
    [Serializable] public class ClipEvent { public float t; public string name; }
    [Serializable]
    public class RigClip
    {
        public string name;
        public int frames, offset;
        public float fps, speed;
        public bool loop;
        public ClipEvent[] events;
        /// <summary>The feet stand in this clip: they are kept where they are and step when they have to.</summary>
        public bool plant;
        /// <summary>Only on step cycles: path of the foot (see Art/anim_gait.py), share of the cycle on the ground, share of the way that lies ahead of the hip, half distance of the feet, degrees turned out.</summary>
        public float[] foot;
        public float duty, lead, wide, toe;
        public float Length => (frames-1)/fps;
        [NonSerialized] internal Pose mean;
    }
    public sealed class Pose
    {
        public Vector3 Root;
        public readonly Quaternion[] Q;
        public void Rest() { Root = Vector3.zero; for (int i = 0; i < Q.Length; i++) Q[i] = Quaternion.identity; }
        public Pose(int n) { Q = new Quaternion[n]; for (int i = 0; i < n; i++) Q[i] = Quaternion.identity; }
        public void Set(Pose p) { Root = p.Root; Array.Copy(p.Q, Q, Q.Length); }
    }

    /// <summary>
    /// Baked clips of one skeleton family. "human" are the 28 joints of heroes.bytes, written by Art/anim.py. Another family brings its own file Resources/Anims/(family).bytes
    /// with its own bones, everything that plays clips only asks for names. A body without a file has a bank without clips (Bare).
    /// </summary>
    public sealed class ClipBank
    {
        [Serializable] class Head { public int version, stride; public float leg; public string[] bones; public RigClip[] clips; }
        static readonly Dictionary<string, ClipBank> all = new Dictionary<string, ClipBank>();
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() => all.Clear();

        readonly Head head;
        readonly float[] data;
        readonly Dictionary<string, RigClip> clips = new Dictionary<string, RigClip>();
        readonly Dictionary<(string, string), RigClip> own = new Dictionary<(string, string), RigClip>();
        readonly Dictionary<string, int> index = new Dictionary<string, int>();

        public string[] Bones => head.bones;
        public IEnumerable<string> Names => clips.Keys;

        /// <summary>Length of the leg the clips were drawn for, 0 if the family does not say.</summary>
        public float Leg => head.leg;
        public bool Empty => clips.Count == 0;

        /// <summary>Null when a family has brought no clips. Nobody gets the clips of people by accident.</summary>
        public static ClipBank Of(string family)
        {
            if (all.TryGetValue(family, out var b)) return b;
            byte[] f = family == "human" ? Walkthrough.Swap("-nexus-anims") ?? Resources.Load<TextAsset>("Anims/heroes").bytes : Resources.Load<TextAsset>("Anims/"+family)?.bytes;
            return all[family] = f == null ? null : new ClipBank(f);
        }
        /// <summary>Only the joints a model has, at least its trunk, and no clips. The figure then lives from its rest pose, from what its owner draws (Rig.Draw), its weight, its lean and its steps.</summary>
        public static ClipBank Bare(NxModel m)
        {
            var n = new List<string>();
            foreach (var b in m.bones)
                if (b && !n.Contains(b.name))
                    // The joint everything hangs on comes first: it is the trunk.
                    if (System.Array.IndexOf(m.bones, b.parent) < 0 && !(n.Count > 0 && n[0] == "hips")) n.Insert(0, b.name); else n.Add(b.name);
            if (n.Count == 0) n.Add("hips");
            return new ClipBank(new Head { bones = n.ToArray(), clips = new RigClip[0], stride = 3+4*n.Count }, new float[0]);
        }
        ClipBank(Head h, float[] d)
        {
            head = h;
            data = d;
            for (int i = 0; i < h.bones.Length; i++) index[h.bones[i]] = i;
        }
        ClipBank(byte[] f)
        {
            int n = BitConverter.ToInt32(f, 4);
            head = JsonUtility.FromJson<Head>(Encoding.UTF8.GetString(f, 8, n));
            data = new float[(f.Length-8-n)/4];
            Buffer.BlockCopy(f, 8+n, data, 0, data.Length*4);
            foreach (var c in head.clips) clips[c.name] = c;
            for (int i = 0; i < head.bones.Length; i++) index[head.bones[i]] = i;
        }

        public RigClip Get(string n) => n != null && clips.TryGetValue(n, out var c) ? c : null;
        /// <summary>The version of a clip for a set such as "_heavy", or the common one.</summary>
        public RigClip Get(string n, string set)
        {
            if (string.IsNullOrEmpty(set) || n == null) return Get(n);
            if (own.TryGetValue((n, set), out var c)) return c;
            return own[(n, set)] = Get(n+set) ?? Get(n);
        }
        public int Bone(string n) => index.TryGetValue(n, out int i) ? i : -1;

        /// <summary>Two neighbouring pictures of the clip and how far the time is between them.</summary>
        void At(RigClip c, float time, out int i, out int j, out float k)
        {
            float f = c.loop ? Mathf.Repeat(time, c.Length)*c.fps : Mathf.Clamp(time*c.fps, 0, c.frames-1);
            int a = Mathf.Min((int)f, c.frames-1), b = Mathf.Min(a+1, c.frames-1);
            k = f-a;
            i = c.offset+a*head.stride;
            j = c.offset+b*head.stride;
        }
        public void Sample(RigClip c, float time, Pose p)
        {
            float sum = 0;
            Add(c, time, p, ref sum, 1);
            Norm(p, sum);
        }
        /// <summary>Adds a clip to a weighted mixture. Start with sum 0, end with Norm.</summary>
        public void Add(RigClip c, float time, Pose p, ref float sum, float w)
        {
            if (c == null || w <= 0) return;
            At(c, time, out int i, out int j, out float k);
            float a = (1-k)*w, b = k*w;
            bool first = sum <= 0;
            var r = new Vector3(data[i]*a+data[j]*b, data[i+1]*a+data[j+1]*b, data[i+2]*a+data[j+2]*b);
            p.Root = first ? r : p.Root+r;
            sum += w;
            i += 3;
            j += 3;
            var q = p.Q;
            for (int n = 0; n < q.Length; n++, i += 4, j += 4)
            {
                float x = data[i]*a+data[j]*b, y = data[i+1]*a+data[j+1]*b, z = data[i+2]*a+data[j+2]*b, u = data[i+3]*a+data[j+3]*b;
                if (first) { q[n] = new Quaternion(x, y, z, u); continue; }
                var o = q[n];
                float s = o.x*x+o.y*y+o.z*z+o.w*u < 0 ? -1 : 1;
                q[n] = new Quaternion(o.x+x*s, o.y+y*s, o.z+z*s, o.w+u*s);
            }
        }
        public static void Norm(Pose p, float sum)
        {
            if (sum <= 0) { p.Rest(); return; }
            p.Root /= sum;
            var q = p.Q;
            for (int n = 0; n < q.Length; n++)
            {
                var o = q[n];
                float l = 1/Mathf.Sqrt(o.x*o.x+o.y*o.y+o.z*o.z+o.w*o.w);
                q[n] = new Quaternion(o.x*l, o.y*l, o.z*l, o.w*l);
            }
        }
        /// <summary>Average pose of a cycle. Swinging can be made larger or smaller around it.</summary>
        public Pose Mean(RigClip c)
        {
            if (c.mean != null) return c.mean;
            var p = new Pose(Bones.Length);
            float sum = 0;
            int n = Mathf.Max(1, c.frames-1);
            for (int i = 0; i < n; i++) Add(c, i/c.fps, p, ref sum, 1);
            Norm(p, sum);
            return c.mean = p;
        }
    }

    /// <summary>Clips of the common human skeleton, for everybody who only needs a length or a name.</summary>
    public static class AnimBank
    {
        static ClipBank Human => ClipBank.Of("human");
        public static string[] Bones => Human.Bones;
        public static IEnumerable<string> Names => Human.Names;
        public static RigClip Get(string n) => Human.Get(n);
        public static int Bone(string n) => Human.Bone(n);
        public static void Sample(RigClip c, float time, Pose p) => Human.Sample(c, time, p);
        public static void Blend(Pose a, Pose b, float k, Pose o, bool[] mask = null)
        {
            if (mask == null) o.Root = Vector3.Lerp(a.Root, b.Root, k); else o.Root = a.Root;
            for (int i = 0; i < o.Q.Length; i++) o.Q[i] = mask != null && !mask[i] ? a.Q[i] : k <= 0 ? a.Q[i] : k >= 1 ? b.Q[i] : Quaternion.Slerp(a.Q[i], b.Q[i], k);
        }
    }
}
