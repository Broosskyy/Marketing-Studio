#if !NEXUS_SIM
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// The third way to break something: a thing that was cut into convex pieces beforehand (Voronoi cells of a box). Whole it is one mesh and one
    /// collider. A blow loosens pieces near it, whatever no longer hangs on the ground follows, and all of them are bodies of the physics from then on.
    /// Only for the comparison of techniques, the matter in it is not booked.
    /// </summary>
    public sealed class MatterFracture : MonoBehaviour
    {
        sealed class Piece { public Mesh M; public Vector3 At; public readonly HashSet<int> Next = new HashSet<int>(); public bool Foot, Loose; public GameObject Go; public Rigidbody Body; public float Volume; }
        readonly List<Piece> pieces = new List<Piece>(); GameObject whole; Material mat; MatterDef matter;
        public int Count => pieces.Count; public int Loose => pieces.Count(p => p.Loose); public double CutMs { get; private set; }
        public int Awake_ => pieces.Count(p => p.Body && !p.Body.IsSleeping());

        public static MatterFracture Create(Transform parent, Vector3 at, Vector3 size, int count, int seed, string kind)
        {
            var f = Kit.Child(parent, "fracture").gameObject.AddComponent<MatterFracture>(); f.transform.position = at; f.matter = Matters.Get(kind); f.mat = new Material(Kit.Sh("Matter")) { name = "fracture" }; var w = System.Diagnostics.Stopwatch.StartNew(); f.Cut(size, count, seed); f.CutMs = w.Elapsed.TotalMilliseconds; f.Whole(); return f;
        }
        void OnDestroy() { foreach (var p in pieces) if (p.M) Destroy(p.M); if (whole) Destroy(whole.GetComponent<MeshFilter>().sharedMesh); if (mat) Destroy(mat); }

        // ---- cutting, done once. In a finished game this would happen in the editor
        void Cut(Vector3 size, int count, int seed)
        {
            var r = new System.Random(seed); var s = new List<Vector3>(); for (int i = 0; i < count; i++) s.Add(new Vector3((float)r.NextDouble()*size.x-size.x/2, (float)r.NextDouble()*size.y, (float)r.NextDouble()*size.z-size.z/2));
            for (int i = 0; i < count; i++)
            {
                var faces = Box(size); var from = new List<int> { -1, -2, -3, -4, -5, -6 };
                foreach (int j in Enumerable.Range(0, count).Where(j => j != i).OrderBy(j => (s[j]-s[i]).sqrMagnitude).Take(40)) Clip(faces, from, (s[j]-s[i]).normalized, (s[i]+s[j])/2, j);
                if (faces.Count < 4) continue; var p = new Piece { At = Vector3.zero }; int n = 0; foreach (var f in faces) foreach (var v in f) { p.At += v; n++; } p.At /= n; foreach (int j in from) if (j >= 0) p.Next.Add(j); p.Foot = faces.Any(f => f.All(v => v.y < .001f)); p.M = Build(faces, p.At, r, out p.Volume); index[i] = pieces.Count; pieces.Add(p);
            }
            foreach (var p in pieces) { var l = p.Next.Where(index.ContainsKey).Select(j => index[j]).ToList(); p.Next.Clear(); p.Next.UnionWith(l); }
        }
        readonly Dictionary<int, int> index = new Dictionary<int, int>();
        static List<List<Vector3>> Box(Vector3 s)
        {
            float x = s.x/2, y = s.y, z = s.z/2; Vector3 a = new Vector3(-x, 0, -z), b = new Vector3(x, 0, -z), c = new Vector3(x, 0, z), d = new Vector3(-x, 0, z), u = Vector3.up*y;
            return new List<List<Vector3>> { new List<Vector3> { a, b, c, d }, new List<Vector3> { a+u, d+u, c+u, b+u }, new List<Vector3> { a, a+u, b+u, b }, new List<Vector3> { b, b+u, c+u, c }, new List<Vector3> { c, c+u, d+u, d }, new List<Vector3> { d, d+u, a+u, a } };
        }
        static void Clip(List<List<Vector3>> faces, List<int> from, Vector3 n, Vector3 at, int id)
        {
            var cut = new List<Vector3>(); bool any = false; foreach (var f in faces) foreach (var v in f) if (Vector3.Dot(v-at, n) > 1e-5f) any = true; if (!any) return;
            for (int i = faces.Count-1; i >= 0; i--)
            {
                var f = faces[i]; var o = new List<Vector3>(); for (int k = 0; k < f.Count; k++) { Vector3 a = f[k], b = f[(k+1)%f.Count]; float da = Vector3.Dot(a-at, n), db = Vector3.Dot(b-at, n); if (da <= 0) o.Add(a); if (da < 0 && db > 0 || da > 0 && db < 0) { var p = a+(b-a)*(da/(da-db)); o.Add(p); cut.Add(p); } else if (Mathf.Abs(da) < 1e-6f) cut.Add(a); }
                if (o.Count < 3) { faces.RemoveAt(i); from.RemoveAt(i); } else faces[i] = o;
            }
            if (cut.Count < 3) return; var m = Vector3.zero; foreach (var p in cut) m += p; m /= cut.Count; var x = Vector3.Cross(n, Mathf.Abs(n.y) < .9f ? Vector3.up : Vector3.right).normalized; var y = Vector3.Cross(n, x); var cap = cut.OrderBy(p => Mathf.Atan2(Vector3.Dot(p-m, y), Vector3.Dot(p-m, x))).ToList(); for (int i = cap.Count-1; i > 0; i--) if ((cap[i]-cap[i-1]).sqrMagnitude < 1e-8f) cap.RemoveAt(i); if (cap.Count >= 3) { faces.Add(cap); from.Add(id); }
        }
        Mesh Build(List<List<Vector3>> faces, Vector3 at, System.Random r, out float volume)
        {
            var v = new List<Vector3>(); var n = new List<Vector3>(); var c = new List<Color32>(); var uv = new List<Vector2>(); var ix = new List<int>(); float k = .86f+.18f*(float)r.NextDouble(); var col = new Color32((byte)Mathf.Min(255, matter.R*255*k), (byte)Mathf.Min(255, matter.G*255*k), (byte)Mathf.Min(255, matter.B*255*k), matter.Glow); volume = 0;
            foreach (var f in faces) { var mid = Vector3.zero; foreach (var p in f) mid += p; mid /= f.Count; var nn = Vector3.Cross(f[1]-f[0], f[2]-f[0]).normalized; bool turn = Vector3.Dot(nn, mid-at) < 0; if (turn) nn = -nn; int o = v.Count; foreach (var p in f) { v.Add(p-at); n.Add(nn); c.Add(col); uv.Add(Vector2.one*.5f); } for (int i = 1; i+1 < f.Count; i++) { ix.Add(o); ix.Add(turn ? o+i+1 : o+i); ix.Add(turn ? o+i : o+i+1); volume += Mathf.Abs(Vector3.Dot(f[0]-at, Vector3.Cross(f[i]-at, f[i+1]-at)))/6; } }
            var m = new Mesh { name = "piece" }; m.SetVertices(v); m.SetNormals(n); m.SetColors(c); m.SetUVs(0, uv); m.SetTriangles(ix, 0); m.RecalculateBounds(); return m;
        }

        // ---- breaking
        void Whole() { var m = new Mesh { name = "whole", indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 }; m.CombineMeshes(pieces.Select(p => new CombineInstance { mesh = p.M, transform = Matrix4x4.Translate(p.At) }).ToArray()); whole = new GameObject("whole"); whole.transform.SetParent(transform, false); whole.AddComponent<MeshFilter>().sharedMesh = m; whole.AddComponent<MeshRenderer>().sharedMaterial = mat; whole.AddComponent<MeshCollider>().sharedMesh = m; }
        /// <summary>Returns the pieces that come loose.</summary>
        public int Hit(Vector3 world, float radius, float push)
        {
            Vector3 p = transform.InverseTransformPoint(world); var now = new List<int>(); for (int i = 0; i < pieces.Count; i++) if (!pieces[i].Loose && (pieces[i].At-p).magnitude < radius) { pieces[i].Loose = true; now.Add(i); }
            if (now.Count == 0) return 0; if (whole.activeSelf) { whole.SetActive(false); foreach (var q in pieces) Make(q); }
            var held = new HashSet<int>(); var open = new Stack<int>(); for (int i = 0; i < pieces.Count; i++) if (pieces[i].Foot && !pieces[i].Loose && held.Add(i)) open.Push(i); while (open.Count > 0) foreach (int j in pieces[open.Pop()].Next) if (!pieces[j].Loose && held.Add(j)) open.Push(j);
            for (int i = 0; i < pieces.Count; i++) if (!pieces[i].Loose && !held.Contains(i)) { pieces[i].Loose = true; now.Add(i); }
            foreach (int i in now) { var q = pieces[i]; var c = q.Go.GetComponent<MeshCollider>(); q.Body = q.Go.AddComponent<Rigidbody>(); q.Body.mass = Mathf.Clamp(q.Volume*matter.Weight, 1, 4000); Vector3 d = q.Go.transform.position-world; if (d.magnitude < radius*1.3f) q.Body.linearVelocity = (d.normalized+Vector3.up*.4f)*push; q.Go.layer = L.Debris; c.enabled = true; }
            return now.Count;
        }
        void Make(Piece q) { if (q.Go) return; q.Go = new GameObject("piece"); q.Go.transform.SetParent(transform, false); q.Go.transform.localPosition = q.At; q.Go.AddComponent<MeshFilter>().sharedMesh = q.M; q.Go.AddComponent<MeshRenderer>().sharedMaterial = mat; var c = q.Go.AddComponent<MeshCollider>(); c.convex = true; c.sharedMesh = q.M; }
        public void Restore() { foreach (var p in pieces) { p.Loose = false; if (p.Go) Destroy(p.Go); p.Go = null; p.Body = null; } whole.SetActive(true); }
        /// <summary>Bytes a server has to send: one bit per piece for what is loose, and for loose ones where they came to rest (6 bytes place, 4 bytes turn).</summary>
        public (int now, int rest) Bytes => ((pieces.Count+7)/8, Loose*10);
        public (long mesh, int corners, int triangles) Weight() { long b = 0; int c = 0, t = 0; foreach (var p in pieces) { int v = p.M.vertexCount, i = (int)p.M.GetIndexCount(0); b += v*48L+i*2L; c += v; t += i/3; } return (b*2, c, t); }
    }
}
#endif
