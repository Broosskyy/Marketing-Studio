using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Ground of the pilots: columns of stone, side by side like cooled lava. Every column has one height, so matter can be taken from it and given back, and the
    /// total stays the same. It stands in for the matter of a realm (Core/Matter on the branch p1/matter) and answers in the same words.
    /// Pieces of twelve metres are meshes of their own, so that a hole only rebuilds one to four of them.
    /// </summary>
    public sealed class HexGround : MonoBehaviour
    {
        public const float Pitch = .9f, Radius = 46;
        const float Row = Pitch*.8660254f, Out = Pitch*.57735f, Area = Pitch*Row, Weight = 2600, Chunk = 12, Deep = -6;
        const int N = 60;   // columns to each side of the middle
        readonly float[] height = new float[(2*N+1)*(2*N+1)], first = new float[(2*N+1)*(2*N+1)];
        sealed class Tile { public readonly List<int> Cells = new List<int>(); public MeshFilter F; public MeshCollider C; public bool Dirty; }
        readonly Dictionary<(int, int), Tile> tiles = new Dictionary<(int, int), Tile>();
        readonly List<Tile> dirty = new List<Tile>();
        Material[] mats;
        /// <summary>Milliseconds of the last rebuild and how many pieces it touched, for the measurement.</summary>
        public float LastMs { get; private set; }
        public int LastTiles { get; private set; }

        static int At(int q, int r) => (r+N)*(2*N+1)+q+N;
        static Vector2 Place(int q, int r) => new Vector2((q+((r & 1) != 0 ? .5f : 0))*Pitch, r*Row);
        static float Hash(int a, int b) { unchecked { uint h = (uint)(a*374761393+b*668265263); h = (h^h >> 13)*1274126177; return ((h^h >> 16) & 0xffff)/65535f; } }

        public static HexGround Create(Transform parent)
        {
            var g = Kit.Child(parent, "ground").gameObject.AddComponent<HexGround>();
            g.mats = new[] { Kit.Mat("slate"), Kit.Mat("limestone_dark"), Kit.Mat("rock_moss") };
            for (int r = -N; r <= N; r++) for (int q = -N; q <= N; q++)
            {
                var p = Place(q, r); float d = p.magnitude; int i = At(q, r);
                if (d > Radius) { g.height[i] = float.NaN; continue; }
                g.height[i] = g.first[i] = Shape(p, d, q, r);
                var key = (Mathf.FloorToInt(p.x/Chunk), Mathf.FloorToInt(p.y/Chunk));
                if (!g.tiles.TryGetValue(key, out var t))
                {
                    var o = Kit.Child(g.transform, "piece_"+key.Item1+"_"+key.Item2).gameObject;
                    g.tiles[key] = t = new Tile { F = o.AddComponent<MeshFilter>(), C = o.AddComponent<MeshCollider>() };
                    o.AddComponent<MeshRenderer>().sharedMaterials = g.mats;
                }
                t.Cells.Add(i);
            }
            foreach (var t in g.tiles.Values) g.Build(t);
            return g;
        }
        /// <summary>Flat in the middle, a stair of columns towards the rim, open to the north and to the south so that the horizon stays in the picture.</summary>
        static float Shape(Vector2 p, float d, int q, int r)
        {
            float h = Mathf.Floor(Hash(q, r)*4)*.018f, gate = Mathf.Abs(Mathf.Atan2(p.x, Mathf.Abs(p.y)))*Mathf.Rad2Deg;
            float rim = Mathf.InverseLerp(29, 46, d), open = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(24, 52, gate));
            if (rim > 0) h += Mathf.Floor(Mathf.Pow(rim, 1.6f)*open*(9+6*Mathf.PerlinNoise(p.x*.09f+7, p.y*.09f+3))/.55f)*.55f+Hash(r, q)*.5f*rim*open;
            return h;
        }
        int Paint(int i)
        {
            int q = i%(2*N+1)-N, r = i/(2*N+1)-N; float d = Place(q, r).magnitude;
            // Two pale circles as a measure: ten and twenty metres from the middle.
            if (Mathf.Abs(d-10) < .47f || Mathf.Abs(d-20) < .47f) return 1;
            return d > 27 && Hash(q*3, r*5) > .74f ? 2 : 0;
        }

        // ---- meshes
        static readonly Vector3[] rim = new Vector3[6];
        static readonly (int dq0, int dq1, int dr)[] near = { (0, 1, 1), (-1, 0, 1), (-1, -1, 0), (-1, 0, -1), (0, 1, -1), (1, 1, 0) };
        readonly List<Vector3> v = new List<Vector3>(), n = new List<Vector3>(); readonly List<Vector4> t = new List<Vector4>(); readonly List<Vector2> u = new List<Vector2>(); readonly List<Color32> c = new List<Color32>();
        readonly List<int>[] idx = { new List<int>(), new List<int>(), new List<int>() };
        int P(Vector3 p, Vector3 normal, Vector2 uv, float ao, float wear, float rnd)
        {
            v.Add(p); n.Add(normal); t.Add(Mathf.Abs(normal.y) > .5f ? new Vector4(1, 0, 0, 1) : new Vector4(-normal.z, 0, normal.x, 1)); u.Add(uv); c.Add(new Color(ao, wear, rnd, 0)); return v.Count-1;
        }
        void Build(Tile tile)
        {
            v.Clear(); n.Clear(); t.Clear(); u.Clear(); c.Clear(); foreach (var l in idx) l.Clear();
            const float bevel = .035f;
            foreach (int i in tile.Cells)
            {
                int q = i%(2*N+1)-N, r = i/(2*N+1)-N; float h = height[i], rnd = Hash(q+91, r-17); var at = Place(q, r); var l = idx[Paint(i)];
                bool dug = h < first[i]-.02f;
                float shade = dug ? .72f : .82f+.18f*Hash(q-5, r+44);
                for (int k = 0; k < 6; k++) { float a = (30+60*k)*Mathf.Deg2Rad; rim[k] = new Vector3(at.x+Mathf.Cos(a)*Out, h, at.y+Mathf.Sin(a)*Out); }
                Vector3 mid = new Vector3(at.x, h, at.y);
                int o = v.Count;
                for (int k = 0; k < 6; k++) { Vector3 p = Vector3.Lerp(rim[k], mid, bevel/Out*1.15f); P(p, Vector3.up, new Vector2(p.x, p.z), shade, 0, rnd); }
                for (int k = 1; k < 5; k++) { l.Add(o); l.Add(o+k+1); l.Add(o+k); }
                for (int k = 0; k < 6; k++)
                {
                    int e = (k+1)%6; Vector3 a = rim[k], b = rim[e], side = new Vector3((a.x+b.x)*.5f-at.x, 0, (a.z+b.z)*.5f-at.y).normalized, down = Vector3.down*bevel, slope = (Vector3.up+side).normalized;
                    Vector3 ia = v[o+k], ib = v[o+e];
                    int x = P(ia, Vector3.up, new Vector2(ia.x, ia.z), shade, .9f, rnd), y = P(ib, Vector3.up, new Vector2(ib.x, ib.z), shade, .9f, rnd), z = P(b+down, slope, new Vector2(b.x, b.z), shade*.8f, .9f, rnd), w = P(a+down, slope, new Vector2(a.x, a.z), shade*.8f, .9f, rnd);
                    l.Add(x); l.Add(y); l.Add(z); l.Add(x); l.Add(z); l.Add(w);
                    // The wall reaches down to the neighbour, or to the bottom at the rim of the world.
                    float other = Neighbour(q, r, k), low = float.IsNaN(other) ? Deep : other-bevel;
                    if (low >= h-bevel-.001f) continue;
                    float s = side.x*a.z-side.z*a.x, g = side.x*b.z-side.z*b.x, tall = h-bevel-low;
                    x = P(a+down, side, new Vector2(s, h), shade*.85f, .3f, rnd); y = P(b+down, side, new Vector2(g, h), shade*.85f, .3f, rnd); z = P(new Vector3(b.x, low, b.z), side, new Vector2(g, low), Mathf.Lerp(.7f, .35f, tall*2), 0, rnd); w = P(new Vector3(a.x, low, a.z), side, new Vector2(s, low), Mathf.Lerp(.7f, .35f, tall*2), 0, rnd);
                    l.Add(x); l.Add(y); l.Add(z); l.Add(x); l.Add(z); l.Add(w);
                }
            }
            var m = tile.F.sharedMesh; if (!m) { m = new Mesh { name = "hex" }; tile.F.sharedMesh = m; } else m.Clear();
            m.SetVertices(v); m.SetNormals(n); m.SetTangents(t); m.SetUVs(0, u); m.SetColors(c); m.subMeshCount = 3; for (int k = 0; k < 3; k++) m.SetTriangles(idx[k], k); m.RecalculateBounds();
            tile.C.sharedMesh = null; tile.C.sharedMesh = m; tile.Dirty = false;
        }
        float Neighbour(int q, int r, int k)
        {
            var (even, odd, dr) = near[k]; int a = q+((r & 1) != 0 ? odd : even), b = r+dr;
            return Mathf.Abs(a) > N || Mathf.Abs(b) > N ? float.NaN : height[At(a, b)];
        }

        // ---- matter
        readonly List<(int cell, float before)> history = new List<(int, float)>(); readonly List<int> marks = new List<int>();
        public int Deeds => marks.Count;
        readonly List<int> work = new List<int>();
        void Near(Vector3 p, float r)
        {
            work.Clear(); p -= transform.position; int cq = Mathf.RoundToInt(p.x/Pitch), cr = Mathf.RoundToInt(p.z/Row), w = Mathf.CeilToInt(r/Row)+1;
            for (int b = cr-w; b <= cr+w; b++) for (int a = cq-w; a <= cq+w; a++)
                if (Mathf.Abs(a) <= N && Mathf.Abs(b) <= N && !float.IsNaN(height[At(a, b)]) && (Place(a, b)-new Vector2(p.x, p.z)).magnitude < r) work.Add(At(a, b));
        }
        void Set(int i, float h)
        {
            if (Mathf.Abs(h-height[i]) < .001f) return;
            history.Add((i, height[i])); height[i] = h; Mark(i);
        }
        void Mark(int i)
        {
            int q = i%(2*N+1)-N, r = i/(2*N+1)-N; var p = Place(q, r);
            // Neighbours in the next piece have to draw their walls anew.
            for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++)
                if (tiles.TryGetValue((Mathf.FloorToInt((p.x+x*Pitch)/Chunk), Mathf.FloorToInt((p.y+y*Pitch)/Chunk)), out var t) && !t.Dirty) { t.Dirty = true; dirty.Add(t); }
        }
        void Refresh()
        {
            if (dirty.Count == 0) return;
            float began = Time.realtimeSinceStartup;
            foreach (var t in dirty) Build(t);
            LastTiles = dirty.Count; LastMs = (Time.realtimeSinceStartup-began)*1000; dirty.Clear();
        }
        /// <summary>Digs a bowl and returns the grams that came out.</summary>
        public long Take(Vector3 p, float r, int force, out int cells)
        {
            Near(p, r); double sum = 0; marks.Add(history.Count); cells = 0;
            foreach (int i in work)
            {
                float d = (Place(i%(2*N+1)-N, i/(2*N+1)-N)-new Vector2(p.x-transform.position.x, p.z-transform.position.z)).magnitude/r, deep = Mathf.Sqrt(Mathf.Max(0, 1-d*d))*r*Mathf.Min(1, force/60f)*.55f;
                float to = Mathf.Max(Deep+1, height[i]-deep); if (height[i]-to < .001f) continue; sum += height[i]-to; cells++; Set(i, to);
            }
            Refresh(); return (long)(sum*Area*Weight*1000);
        }
        /// <summary>Heaps up exactly what is given.</summary>
        public long Put(Vector3 p, float r, long grams, out int cells)
        {
            Near(p, r); cells = 0; if (work.Count == 0 || grams <= 0) return 0; marks.Add(history.Count);
            float whole = 0; var c = new Vector2(p.x-transform.position.x, p.z-transform.position.z);
            float Share(int i) { float d = (Place(i%(2*N+1)-N, i/(2*N+1)-N)-c).magnitude/r; return Mathf.Sqrt(Mathf.Max(.02f, 1-d*d))*(.7f+.6f*Hash(i, 5)); }
            foreach (int i in work) whole += Share(i);
            double metres = grams/1000.0/Weight/Area;
            foreach (int i in work) { Set(i, height[i]+(float)(metres*Share(i)/whole)); cells++; }
            Refresh(); return grams;
        }
        /// <summary>The way back: takes back the last change, or all of them.</summary>
        public void Undo(bool all = false)
        {
            while (marks.Count > 0)
            {
                int from = marks[marks.Count-1]; marks.RemoveAt(marks.Count-1);
                for (int i = history.Count-1; i >= from; i--) { height[history[i].cell] = history[i].before; Mark(history[i].cell); }
                history.RemoveRange(from, history.Count-from); if (!all) break;
            }
            Refresh();
        }
        /// <summary>Kilograms above the bottom, to show that nothing gets lost.</summary>
        public double Mass { get { double s = 0; foreach (float h in height) if (!float.IsNaN(h)) s += h-Deep; return s*Area*Weight; } }
        public float Height(Vector3 p)
        {
            p -= transform.position; int r = Mathf.RoundToInt(p.z/Row); float best = 9e9f, h = 0;
            for (int b = r-1; b <= r+1; b++) { int q = Mathf.RoundToInt(p.x/Pitch-((b & 1) != 0 ? .5f : 0)); for (int a = q-1; a <= q+1; a++) if (Mathf.Abs(a) <= N && Mathf.Abs(b) <= N) { float d = (Place(a, b)-new Vector2(p.x, p.z)).sqrMagnitude; if (d < best && !float.IsNaN(height[At(a, b)])) { best = d; h = height[At(a, b)]; } } }
            return h+transform.position.y;
        }
    }
}
