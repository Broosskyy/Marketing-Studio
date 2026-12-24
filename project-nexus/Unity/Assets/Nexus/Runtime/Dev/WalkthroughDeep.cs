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
        readonly Dictionary<Vector3Int, List<(Vector3 p, Vector3 n, int of)>> skin = new Dictionary<Vector3Int, List<(Vector3, Vector3, int)>>();
        readonly List<string> skins = new List<string>();
        readonly List<(Vector3[] p, int[] t)> hulls = new List<(Vector3[], int[])>();
        readonly Dictionary<Mesh, int[]> faces = new Dictionary<Mesh, int[]>();
        readonly Dictionary<Vector3Int, (float far, Vector3 p, int of, string part)> maybe = new Dictionary<Vector3Int, (float, Vector3, int, string)>();
        readonly Dictionary<Mesh, (Vector3[] p, Vector3[] n)> shapes = new Dictionary<Mesh, (Vector3[], Vector3[])>();
        const float Cell = .04f;
        int skinPoints, gunPoints;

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
            for (int way = 0; way < 3 && !Sound_(r, m.vertexCount); way++)
            {
                r.Clear();
                if (way == 1) m.indexBufferTarget |= GraphicsBuffer.Target.Raw;
                using var b = m.GetIndexBuffer();
                var raw = new byte[b.count*b.stride];
                if (way < 2) b.GetData(raw);
                else { var q = AsyncGPUReadback.Request(b); q.WaitForCompletion(); if (!q.hasError) raw = q.GetData<byte>().ToArray(); }
                for (int i = 0; i < m.subMeshCount; i++)
                {
                    var s = m.GetSubMesh(i);
                    if (s.topology != MeshTopology.Triangles) continue;
                    for (int k = s.indexStart; k < s.indexStart+s.indexCount; k++) r.Add(s.baseVertex+(b.stride == 2 ? System.BitConverter.ToUInt16(raw, k*2) : System.BitConverter.ToInt32(raw, k*4)));
                }
            }
            if (faces.Count < 6 || !Sound_(r, m.vertexCount)) Debug.Log($"[deep] {m.name}: {m.vertexCount} corners, {m.subMeshCount} parts, first {m.GetSubMesh(0).indexStart}+{m.GetSubMesh(0).indexCount}, {r.Count} read, {(Sound_(r, m.vertexCount) ? "sound" : "not usable")}: {string.Join(" ", r.Take(12))}");
            return faces[m] = r.ToArray();
        }
        /// <summary>A buffer that was not really copied comes back full of zeros.</summary>
        static bool Sound_(List<int> r, int corners) { int most = 0; foreach (int i in r) { if (i < 0 || i >= corners) return false; if (i > most) most = i; } return most > corners/2; }
        /// <summary>How often the surface goes around a point: 1 inside, 0 outside, whatever the direction of a single corner says.</summary>
        static float Around(Vector3 o, Vector3[] p, int[] t)
        {
            double sum = 0;
            for (int i = 0; i+2 < t.Length; i += 3)
            {
                Vector3 a = p[t[i]]-o, b = p[t[i+1]]-o, c = p[t[i+2]]-o;
                float x = a.magnitude, y = b.magnitude, z = c.magnitude;
                sum += System.Math.Atan2(Vector3.Dot(a, Vector3.Cross(b, c)), x*y*z+Vector3.Dot(a, b)*z+Vector3.Dot(b, c)*x+Vector3.Dot(c, a)*y);
            }
            return Mathf.Abs((float)(sum/(2*System.Math.PI)));
        }
        /// <summary>Way out to the nearest triangle.</summary>
        static float Out(Vector3 o, Vector3[] p, int[] t)
        {
            float best = 1;
            for (int i = 0; i+2 < t.Length; i += 3)
            {
                Vector3 a = p[t[i]], b = p[t[i+1]], c = p[t[i+2]];
                if ((a-o).sqrMagnitude > .04f) continue;
                Vector3 n = Vector3.Cross(b-a, c-a);
                float d = Mathf.Min(Line_(o, a, b), Mathf.Min(Line_(o, b, c), Line_(o, c, a)));
                if (n.sqrMagnitude > 1e-14f)
                {
                    n.Normalize();
                    Vector3 q = o-n*Vector3.Dot(o-a, n);
                    if (Vector3.Dot(Vector3.Cross(b-a, q-a), n) >= 0 && Vector3.Dot(Vector3.Cross(c-b, q-b), n) >= 0 && Vector3.Dot(Vector3.Cross(a-c, q-c), n) >= 0) d = Mathf.Min(d, (o-q).magnitude);
                }
                if (d < best) best = d;
            }
            return best;
        }
        static float Line_(Vector3 o, Vector3 a, Vector3 b) { Vector3 e = b-a; float l = e.sqrMagnitude; return (o-a-e*(l > 1e-12f ? Mathf.Clamp01(Vector3.Dot(o-a, e)/l) : 0)).magnitude; }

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
                if (!r.enabled || r.name.Length == 0 || char.IsDigit(r.name[0]) || r.GetComponentInParent<NxModel>() is NxModel own && Weapon_(rig, own) || r.name.Contains("lod") || r.name.StartsWith("layer")) continue;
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
                    m = s.localToWorldMatrix;
                    from = s.sharedMesh;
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
                    if (!skin.TryGetValue(k, out var l)) skin[k] = l = new List<(Vector3, Vector3, int)>();
                    l.Add((w, m.MultiplyVector(n[i]).normalized, skins.Count-1));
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
            if (main == null || !main.M || !main.M.gameObject.activeInHierarchy) return;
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
                    float best = Cell*Cell*1.5f, side = 0;
                    // one corner carries several directions where an edge is hard: outside as soon as one of them says so
                    int of = 0;
                    gunPoints++;
                    for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++)
                        if (skin.TryGetValue(k+new Vector3Int(x, y, z), out var l)) foreach (var q in l) { Vector3 d = p-q.p; float e = d.sqrMagnitude; if (e > best+1e-9f) continue; float o = Vector3.Dot(d, q.n); side = e < best-1e-9f ? o : Mathf.Max(side, o); if (e < best) best = e; of = q.of; }
                    if (side >= 0) continue;
                    var at = new Vector3Int(Mathf.FloorToInt(p.x*100), Mathf.FloorToInt(p.y*100), Mathf.FloorToInt(p.z*100));
                    if (!maybe.TryGetValue(at, out var had) || had.far < best) maybe[at] = (best, p, of, r.name);
                }
            }
            // the corners only point at suspects. Whether a point is inside is told by the whole surface, how deep by its nearest triangle
            var l_ = new List<(float far, Vector3 p, int of, string part)>(maybe.Values);
            l_.Sort((x, y) => y.far.CompareTo(x.far));
            foreach (var c in l_)
            {
                if (Mathf.Sqrt(c.far)*1000 <= deep) break;
                var h = hulls[c.of];
                if (Around(c.p, h.p, h.t) < .5f) continue;
                float d = Out(c.p, h.p, h.t)*1000;
                if (d <= deep) continue;
                deep = d;
                Vector3 o = rig.Chest.InverseTransformPoint(c.p);
                where = $"{c.part} in {skins[c.of]} at {o.x*100:0} {o.y*100:0} {o.z*100:0}";
            }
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
            Deep(rig, out float deep, out _);
            t.position = p;
            Debug.Log($"[deep] {body}: {string.Join(", ", skins)}");
            Check($"depth on {body} is really measured: {skinPoints} points of the figure, {gunPoints} of the weapon, pushed into the chest it reads {N(deep)} mm", deep > 25 && skinPoints > 1000 && gunPoints > 100);
        }
    }
}
#endif
