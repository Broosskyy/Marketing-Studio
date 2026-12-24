#if !NEXUS_SIM
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;

namespace Nexus
{
    /// <summary>
    /// How deep the weapon in hand stands in the figure as it is drawn. The models of the game cannot be read by scripts, so the points come back from the buffers of the graphics card.
    /// A measurement that finds nothing proves nothing: Sees() pushes the weapon into the chest first and wants that to be found.
    /// </summary>
    public sealed partial class Walkthrough
    {
        readonly Dictionary<Vector3Int, List<(Vector3 p, int of)>> skin = new Dictionary<Vector3Int, List<(Vector3, int)>>();
        readonly List<string> skins = new List<string>();
        readonly List<(Vector3[] p, int[] t)> hulls = new List<(Vector3[], int[])>();
        readonly Dictionary<Mesh, int[]> faces = new Dictionary<Mesh, int[]>();
        readonly Dictionary<Vector3Int, (Vector3 p, Vector3 next, int of, string part)> maybe = new Dictionary<Vector3Int, (Vector3, Vector3, int, string)>();
        readonly Dictionary<Mesh, (Vector3[] p, Vector3[] n)> shapes = new Dictionary<Mesh, (Vector3[], Vector3[])>();
        const float Cell = .04f;
        int skinPoints, gunPoints;
        /// <summary>How far the drawn right eye is from where the head bone has it: proof that skin and bones are compared in one space.</summary>
        float eyeOff;

        /// <summary>Points and directions of a model, read once.</summary>
        (Vector3[] p, Vector3[] n) Shape(Mesh m)
        {
            if (shapes.TryGetValue(m, out var s)) return s;
            if (m.isReadable) s = (m.vertices, m.normals);
            else s = (Pull(m, VertexAttribute.Position), Pull(m, VertexAttribute.Normal));
            return shapes[m] = s;
        }
        static Vector3[] Pull(Mesh m, VertexAttribute a)
        {
            if (!m.HasVertexAttribute(a)) return new Vector3[0];
            using (var b = m.GetVertexBuffer(m.GetVertexAttributeStream(a))) return Pull(b, m.GetVertexAttributeOffset(a), m.GetVertexAttributeFormat(a));
        }
        static Vector3[] Pull(GraphicsBuffer b, int at, VertexAttributeFormat f)
        {
            var raw = new byte[b.count*b.stride];
            b.GetData(raw);
            var r = new Vector3[b.count];
            for (int i = 0; i < r.Length; i++)
            {
                int o = i*b.stride+at;
                for (int k = 0; k < 3; k++)
                    r[i][k] = f == VertexAttributeFormat.Float32 ? System.BitConverter.ToSingle(raw, o+k*4)
                        : f == VertexAttributeFormat.Float16 ? Mathf.HalfToFloat(System.BitConverter.ToUInt16(raw, o+k*2))
                        : f == VertexAttributeFormat.SNorm16 ? System.BitConverter.ToInt16(raw, o+k*2)/32767f
                        : f == VertexAttributeFormat.SNorm8 ? (sbyte)raw[o+k]/127f : 0;
            }
            return r;
        }

        /// <summary>Corners of the triangles, read once.</summary>
        int[] Faces(Mesh m)
        {
            if (faces.TryGetValue(m, out var t)) return t;
            if (m.isReadable) return faces[m] = m.triangles;
            var r = new List<int>();
            using (var b = m.GetIndexBuffer())
            {
                var raw = new byte[b.count*b.stride];
                b.GetData(raw);
                for (int i = 0; i < m.subMeshCount; i++)
                {
                    var s = m.GetSubMesh(i);
                    if (s.topology != MeshTopology.Triangles) continue;
                    for (int k = s.indexStart; k < s.indexStart+s.indexCount; k++) r.Add(s.baseVertex+(b.stride == 2 ? System.BitConverter.ToUInt16(raw, k*2) : System.BitConverter.ToInt32(raw, k*4)));
                }
            }
            if (!Sound_(r, m.vertexCount)) Check($"the triangles of {m.name} can be read", false);
            return faces[m] = r.ToArray();
        }
        /// <summary>A buffer that was not really copied comes back full of zeros.</summary>
        static bool Sound_(List<int> r, int corners) { int most = 0; foreach (int i in r) { if (i < 0 || i >= corners) return false; if (i > most) most = i; } return most > corners/2; }

        // ---- the surface of the figure in a grid of cells, so that a ray only meets the triangles on its way
        const int Side = 32;
        const float Box = .05f, Far_ = .45f;
        readonly int[] first = new int[Side*Side*Side];
        readonly List<int> after = new List<int>(), whose = new List<int>();
        readonly List<Vector3> soup = new List<Vector3>();
        Vector3 corner;
        static readonly Vector3[] ways = Ways();
        static readonly float[] order = new float[ways.Length];
        static readonly int[] turn = new int[ways.Length];
        /// <summary>42 directions, evenly spread: the corners of an icosahedron and the middles of its edges.</summary>
        static Vector3[] Ways()
        {
            float g = (1+Mathf.Sqrt(5))/2;
            var r = new List<Vector3>();
            for (int i = 0; i < 4; i++) { float a = (i & 1) == 0 ? 1 : -1, c = (i & 2) == 0 ? g : -g; r.Add(new Vector3(0, a, c).normalized); r.Add(new Vector3(a, c, 0).normalized); r.Add(new Vector3(c, 0, a).normalized); }
            for (int i = 0; i < 12; i++) for (int k = 0; k < i; k++) if (Vector3.Dot(r[i], r[k]) > .4f) r.Add((r[i]+r[k]).normalized);
            return r.ToArray();
        }
        /// <summary>Sorts all triangles of the figure into the cells they touch. Those at the hands are left out.</summary>
        void Fill(Rig rig)
        {
            System.Array.Clear(first, 0, first.Length);
            after.Clear();
            whose.Clear();
            soup.Clear();
            corner = rig.Chest.position-Vector3.one*(Side*Box/2);
            Vector3 ha = rig.HandR.position, hb = rig.HandL.position;
            bool At_(Vector3 p) => (p-ha).sqrMagnitude < .0225f || (p-hb).sqrMagnitude < .0225f;
            foreach (var (p, t) in hulls)
                for (int i = 0; i+2 < t.Length; i += 3)
                {
                    Vector3 a = p[t[i]], b = p[t[i+1]], c = p[t[i+2]];
                    if (At_(a) || At_(b) || At_(c)) continue;
                    Vector3 lo = (Vector3.Min(a, Vector3.Min(b, c))-corner)/Box, hi = (Vector3.Max(a, Vector3.Max(b, c))-corner)/Box;
                    int x0 = Mathf.Max(0, (int)lo.x), y0 = Mathf.Max(0, (int)lo.y), z0 = Mathf.Max(0, (int)lo.z), x1 = Mathf.Min(Side-1, (int)hi.x), y1 = Mathf.Min(Side-1, (int)hi.y), z1 = Mathf.Min(Side-1, (int)hi.z);
                    if (hi.x < 0 || hi.y < 0 || hi.z < 0 || x0 > x1 || y0 > y1 || z0 > z1) continue;
                    int me = soup.Count;
                    soup.Add(a); soup.Add(b-a); soup.Add(c-a);
                    for (int x = x0; x <= x1; x++) for (int y = y0; y <= y1; y++) for (int z = z0; z <= z1; z++)
                    {
                        int cell_ = (x*Side+y)*Side+z;
                        whose.Add(me);
                        after.Add(first[cell_]);
                        first[cell_] = whose.Count;
                    }
                }
        }
        /// <summary>How far a point has to go in this direction until nothing of the figure is in front of it any more. 0: the way is free.</summary>
        float Last(Vector3 o, Vector3 d)
        {
            Vector3 q = (o-corner)/Box;
            int x = Mathf.FloorToInt(q.x), y = Mathf.FloorToInt(q.y), z = Mathf.FloorToInt(q.z), sx = d.x < 0 ? -1 : 1, sy = d.y < 0 ? -1 : 1, sz = d.z < 0 ? -1 : 1;
            float dx = Box/Mathf.Max(1e-6f, Mathf.Abs(d.x)), dy = Box/Mathf.Max(1e-6f, Mathf.Abs(d.y)), dz = Box/Mathf.Max(1e-6f, Mathf.Abs(d.z));
            float tx = (sx > 0 ? x+1-q.x : q.x-x)*dx, ty = (sy > 0 ? y+1-q.y : q.y-y)*dy, tz = (sz > 0 ? z+1-q.z : q.z-z)*dz, at = 0, most = 0;
            while (at < Far_ && x >= 0 && y >= 0 && z >= 0 && x < Side && y < Side && z < Side)
            {
                for (int i = first[(x*Side+y)*Side+z]; i > 0; i = after[i-1])
                {
                    int k = whose[i-1];
                    Vector3 e1 = soup[k+1], e2 = soup[k+2], h = Vector3.Cross(d, e2), s = o-soup[k];
                    float a = Vector3.Dot(e1, h);
                    if (a > -1e-12f && a < 1e-12f) continue;
                    float u = Vector3.Dot(s, h)/a;
                    if (u < 0 || u > 1) continue;
                    Vector3 c = Vector3.Cross(s, e1);
                    float v = Vector3.Dot(d, c)/a;
                    if (v < 0 || u+v > 1) continue;
                    float t = Vector3.Dot(e2, c)/a;
                    if (t > most && t < Far_) most = t;
                }
                if (tx < ty && tx < tz) { at = tx; tx += dx; x += sx; } else if (ty < tz) { at = ty; ty += dy; y += sy; } else { at = tz; tz += dz; z += sz; }
            }
            return most;
        }
        /// <summary>
        /// Depth of a point: the third shortest way out. Clothes and armour are shells with a hollow inside, so neither the direction of the nearest corner nor counting surfaces tells what is inside,
        /// but nobody can leave a body without crossing something. One or two free ways may lead through a collar or a seam.
        /// </summary>
        float Out(Vector3 o, Vector3 away)
        {
            for (int i = 0; i < ways.Length; i++) { order[i] = -Vector3.Dot(ways[i], away); turn[i] = i; }
            System.Array.Sort(order, turn);
            float a = 9, b = 9, c = 9;
            for (int i = 0; i < turn.Length; i++)
            {
                float w = Last(o, ways[turn[i]]);
                if (w < a) { c = b; b = a; a = w; } else if (w < b) { c = b; b = w; } else if (w < c) c = w;
                if (c <= 0) return 0;
            }
            return c;
        }

        /// <summary>Which body stands there, told by what is drawn and not by what was asked for.</summary>
        static string Dressed(Rig rig)
        {
            if (Game.Hero && rig == Game.Hero.Rig && !Game.Hero.Alive) return "nobody alive";
            foreach (var r in rig.GetComponentsInChildren<Renderer>())
            {
                if (!r.enabled) continue;
                if (r.name == "jacket") return "juno";
                if (r.name.EndsWith("visor_bar")) return "basalt";
                if (r.name.EndsWith("helmet_mask")) return "halcyon";
            }
            return "nobody known";
        }
        readonly List<string> misfits = new List<string>();
        /// <summary>Notes a measurement on the wrong body.</summary>
        void Known(Rig rig, string body, string at) { string is_ = Dressed(rig); if (is_ != body) misfits.Add($"{body} {at}: {is_}"); }
        void AllKnown() { Check("the body under test was always the wanted one"+(misfits.Count > 0 ? $"   {misfits.Count} times not: "+string.Join(" | ", misfits.Take(12)) : ""), misfits.Count == 0); misfits.Clear(); }

        static Vector3Int CellOf(Vector3 p) => new Vector3Int(Mathf.FloorToInt(p.x/Cell), Mathf.FloorToInt(p.y/Cell), Mathf.FloorToInt(p.z/Cell));
        /// <summary>The surface of the figure as it stands. Both hands are left out, they are meant to touch.</summary>
        void Skin(Rig rig)
        {
            skin.Clear();
            skins.Clear();
            hulls.Clear();
            skinPoints = 0;
            Vector3 a = rig.HandR.position, b = rig.HandL.position;
            foreach (var r in rig.GetComponentsInChildren<Renderer>())
            {
                // the flames of the nozzles are called after their width and are not part of the body
                if (!r.enabled || r.name.Length == 0 || char.IsDigit(r.name[0]) || r.GetComponentInParent<NxModel>() is NxModel own && Weapon_(rig, own) || r.name.Contains("lod") || r.name.StartsWith("layer") || /* hair gives way */ r.name == "hair") continue;
                Vector3[] p, n;
                Matrix4x4 m;
                Mesh from;
                if (r is SkinnedMeshRenderer s)
                {
                    if (!s.sharedMesh) continue;
                    using (var v = s.GetVertexBuffer())
                    {
                        if (v == null) continue;
                        // what the skinning wrote: place, direction, tangent, in the space the renderer draws them in
                        p = Pull(v, 0, VertexAttributeFormat.Float32);
                        n = Pull(v, 12, VertexAttributeFormat.Float32);
                    }
                    // what comes out of the skinning lies in the space of the root bone, not in that of the renderer: with the other one the skin hung a metre below the figure and nothing could touch it
                    m = s.rootBone ? s.rootBone.localToWorldMatrix : s.localToWorldMatrix;
                    from = s.sharedMesh;
                    if (r.name == "eye_r") { Vector3 mid = default; foreach (var q in p) mid += q/p.Length; eyeOff = Vector3.Distance(m.MultiplyPoint3x4(mid), rig.HeadBone.TransformPoint(new Vector3(.031f, .035f, .072f)))*1000; }
                }
                else if (r is MeshRenderer && r.GetComponent<MeshFilter>() is MeshFilter f && f.sharedMesh) { (p, n) = Shape(f.sharedMesh); m = r.transform.localToWorldMatrix; from = f.sharedMesh; }
                else continue;
                if (n.Length != p.Length) continue;
                skins.Add($"{(r.GetComponentInParent<NxModel>() is NxModel of ? of.name : "")}/{r.name}");
                int was = skinPoints;
                var hull = new Vector3[p.Length];
                hulls.Add((hull, Faces(from)));
                for (int i = 0; i < p.Length; i++)
                {
                    Vector3 w = hull[i] = m.MultiplyPoint3x4(p[i]);
                    if ((w-a).sqrMagnitude < .0225f || (w-b).sqrMagnitude < .0225f) continue;
                    var k = CellOf(w);
                    if (!skin.TryGetValue(k, out var l)) skin[k] = l = new List<(Vector3, int)>();
                    l.Add((w, skins.Count-1));
                    skinPoints++;
                }
                skins[skins.Count-1] += $" ({skinPoints-was})";
            }
        }
        /// <summary>Points of the weapon in hand against that surface, in millimetres. Below zero: could not be measured, because the figure is not drawn.</summary>
        void Deep(Rig rig, out float deep, out string where)
        {
            deep = 0;
            where = "";
            gunPoints = 0;
            var main = rig.Grip.Main;
            if (main == null || !main.M) return;
            // the view through a scope switches the gun off: what is not there would be measured as nowhere in the body
            if (!main.M.gameObject.activeInHierarchy && Game.Hero && rig == Game.Hero.Rig) Game.Hero.Guns.Show(true);
            if (!main.M.gameObject.activeInHierarchy) { deep = -1; return; }
            Skin(rig);
            if (skinPoints < 1000) { deep = -1; return; }
            maybe.Clear();
            foreach (var r in main.M.GetComponentsInChildren<MeshRenderer>())
            {
                var f = r.GetComponent<MeshFilter>();
                if (!r.enabled || !f || !f.sharedMesh || r.name.Contains("lod")) continue;
                var v = Shape(f.sharedMesh).p;
                var m = r.transform.localToWorldMatrix;
                for (int i = 0; i < v.Length; i += 2)
                {
                    Vector3 p = m.MultiplyPoint3x4(v[i]);
                    var k = CellOf(p);
                    float best = Cell*Cell*1.5f;
                    int of = -1;
                    Vector3 next = default;
                    gunPoints++;
                    for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++)
                        if (skin.TryGetValue(k+new Vector3Int(x, y, z), out var l)) foreach (var q in l) { float e = (p-q.p).sqrMagnitude; if (e < best) { best = e; of = q.of; next = q.p; } }
                    if (of < 0) continue;
                    var at = new Vector3Int(Mathf.FloorToInt(p.x*80), Mathf.FloorToInt(p.y*80), Mathf.FloorToInt(p.z*80));
                    if (!maybe.ContainsKey(at)) maybe[at] = (p, next, of, r.name);
                }
            }
            if (maybe.Count == 0) return;
            Fill(rig);
            foreach (var c in maybe.Values)
            {
                float d = Out(c.p, c.p-c.next)*1000;
                if (d <= deep) continue;
                deep = d;
                Vector3 o = rig.Chest.InverseTransformPoint(c.p);
                where = $"{c.part} in {skins[c.of]} at {o.x*100:0} {o.y*100:0} {o.z*100:0}, {Limb(rig, c.p)}";
            }
        }
        /// <summary>The part of the body a point is nearest to.</summary>
        static string Limb(Rig rig, Vector3 p)
        {
            string name = "chest";
            float best = 9;
            void Try(string n, string a, string b)
            {
                Transform s = rig.Joint(a), e = rig.Joint(b);
                if (!s || !e) return;
                Vector3 v = e.position-s.position;
                float t = Mathf.Clamp01(Vector3.Dot(p-s.position, v)/v.sqrMagnitude), d = Vector3.Distance(p, s.position+v*t);
                if (d < best) { best = d; name = $"{n} {t*100:0}% {d*1000:0} mm"; }
            }
            Try("upper arm r", "arm_r", "fore_r");
            Try("forearm r", "fore_r", "hand_r");
            Try("upper arm l", "arm_l", "fore_l");
            Try("forearm l", "fore_l", "hand_l");
            Try("neck", "neck", "head");
            if (best > .075f) name = $"trunk, nearest {name}";
            return name;
        }
        /// <summary>The drawn skin is one frame older than the bones. Hold the figure still until it has caught up, also where a scope hides it.</summary>
        IEnumerator Still()
        {
            Freeze(true);
            yield return new WaitForEndOfFrame();
        }
        void Shown(ScriptableRenderContext c, Camera cam) { if (Game.Hero) Game.Hero.Fade(false); }
        /// <summary>The proof that the measurement sees at all.</summary>
        void Sees(Rig rig, string body)
        {
            var m = rig.Grip.Main;
            if (m == null || !m.M) { Check($"depth on {body}: no weapon in hand", false); return; }
            var t = m.M.transform;
            Vector3 p = t.position;
            t.position = rig.Chest.position+(p-t.TransformPoint(new Vector3(m.D.Middle.x, m.D.Middle.y, m.D.Middle.z)));
            eyeOff = 0;
            Deep(rig, out float deep, out _);
            t.position = p;
            Debug.Log($"[deep] {body}: {string.Join(", ", skins)}");
            Check($"depth on {body} is really measured: {skinPoints} points of the figure, {gunPoints} of the weapon, pushed into the chest it reads {N(deep)} mm{(eyeOff > 0 ? $", the drawn eye is {N(eyeOff)} mm from the bone's" : "")}", deep > 25 && skinPoints > 1000 && gunPoints > 100 && eyeOff < 30);
        }
    }
}
#endif
