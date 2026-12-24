using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Nexus
{
    /// <summary>
    /// Makes meshes for bodies that are described by a rule instead of a file: bevelled solids, turned shapes, tubes and blades. Vertex colours are those of all
    /// Nexus models (R occlusion, G edge wear, B random, A mask), so the shaders of the game treat them like everything else. Only used while something is built.
    /// </summary>
    public sealed class Forge
    {
        readonly List<Vector3> v = new List<Vector3>(), n = new List<Vector3>();
        readonly List<Vector4> t = new List<Vector4>();
        readonly List<Vector2> u = new List<Vector2>();
        readonly List<Color32> c = new List<Color32>();
        readonly List<List<int>> slots = new List<List<int>> { new List<int>() };
        /// <summary>Where the next shape goes, which material it gets and its random number.</summary>
        public Matrix4x4 M = Matrix4x4.identity;
        public int Slot;
        public float Random = .5f;
        /// <summary>Occlusion by height in the space of the finished mesh: dark at x, open at y.</summary>
        public Vector2 Shade = new Vector2(-1e6f, -1e6f);
        public int Vertices => v.Count;

        public Forge At(Vector3 p, Quaternion q = default, float s = 1) { M = Matrix4x4.TRS(p, q.x == 0 && q.y == 0 && q.z == 0 && q.w == 0 ? Quaternion.identity : q, Vector3.one*s); return this; }

        int V(Vector3 p, Vector3 normal, float ao, float wear, Vector2? uv = null)
        {
            p = M.MultiplyPoint3x4(p); normal = M.MultiplyVector(normal).normalized;
            Vector3 a = new Vector3(Mathf.Abs(normal.x), Mathf.Abs(normal.y), Mathf.Abs(normal.z));
            // Textures lie on the shape like a box, one unit is a metre.
            Vector2 box = a.y >= a.x && a.y >= a.z ? new Vector2(p.x, p.z) : a.x >= a.z ? new Vector2(p.z, p.y) : new Vector2(p.x, p.y);
            Vector3 along = a.y >= a.x && a.y >= a.z ? Vector3.right : a.x >= a.z ? Vector3.forward : Vector3.right;
            if (Shade.y > Shade.x) ao *= Mathf.Lerp(.45f, 1, Mathf.InverseLerp(Shade.x, Shade.y, p.y));
            v.Add(p); n.Add(normal); t.Add(new Vector4(along.x, along.y, along.z, 1)); u.Add(uv ?? box);
            c.Add(new Color(Mathf.Clamp01(ao), Mathf.Clamp01(wear), Random, 0));
            return v.Count-1;
        }
        /// <summary>Whichever way round the corners were given, the front looks along the normals.</summary>
        void T(int a, int b, int d)
        {
            Vector3 f = Vector3.Cross(v[b]-v[a], v[d]-v[a]);
            if (f.sqrMagnitude < 1e-14f) return;
            while (slots.Count <= Slot) slots.Add(new List<int>());
            var l = slots[Slot];
            if (Vector3.Dot(f, n[a]+n[b]+n[d]) >= 0) { l.Add(a); l.Add(b); l.Add(d); } else { l.Add(a); l.Add(d); l.Add(b); }
        }

        // ---- solids
        /// <summary>A convex body given by its flat faces. Edges are cut off by the bevel and shaded round, that is where wear and highlights sit.</summary>
        public Forge Solid(List<List<Vector3>> faces, float bevel)
        {
            // Corners that belong together get one number.
            var corners = new List<Vector3>();
            int Id(Vector3 p) { for (int i = 0; i < corners.Count; i++) if ((corners[i]-p).sqrMagnitude < 1e-8f) return i; corners.Add(p); return corners.Count-1; }
            Vector3 middle = Vector3.zero; int count = 0;
            foreach (var f in faces) foreach (var p in f) { middle += p; count++; }
            middle /= Mathf.Max(1, count);
            var edges = new Dictionary<(int, int), (Vector3 a, Vector3 b, Vector3 normal)>();
            var around = new Dictionary<int, List<(Vector3 p, Vector3 normal)>>();
            foreach (var f in faces)
            {
                if (f.Count < 3) continue;
                Vector3 normal = Vector3.zero, centre = Vector3.zero;
                for (int i = 0; i < f.Count; i++) { centre += f[i]; normal += Vector3.Cross(f[(i+1)%f.Count]-f[i], f[(i+2)%f.Count]-f[i]); }
                centre /= f.Count; normal.Normalize();
                if (Vector3.Dot(normal, centre-middle) < 0) normal = -normal;
                var inner = new Vector3[f.Count];
                for (int i = 0; i < f.Count; i++)
                {
                    Vector3 p = f[i], a = (f[(i+f.Count-1)%f.Count]-p).normalized, b = (f[(i+1)%f.Count]-p).normalized;
                    float sin = Vector3.Cross(a, b).magnitude, reach = Mathf.Min((f[(i+f.Count-1)%f.Count]-p).magnitude, (f[(i+1)%f.Count]-p).magnitude)*.42f;
                    inner[i] = p+Vector3.ClampMagnitude((a+b)*(bevel/Mathf.Max(.2f, sin)), reach);
                }
                int mid = V(centre, normal, 1, 0), first = -1, last = -1;
                for (int i = 0; i < f.Count; i++) { int k = V(inner[i], normal, .96f, .12f); if (i == 0) first = k; else T(mid, last, k); last = k; }
                T(mid, last, first);
                for (int i = 0; i < f.Count; i++)
                {
                    int ia = Id(f[i]), ib = Id(f[(i+1)%f.Count]);
                    Vector3 pa = inner[i], pb = inner[(i+1)%f.Count];
                    if (!around.TryGetValue(ia, out var l)) around[ia] = l = new List<(Vector3, Vector3)>();
                    l.Add((pa, normal));
                    var key = ia < ib ? (ia, ib) : (ib, ia);
                    if (ia > ib) (pa, pb) = (pb, pa);
                    if (!edges.TryGetValue(key, out var o)) { edges[key] = (pa, pb, normal); continue; }
                    int q0 = V(o.a, o.normal, .95f, 1), q1 = V(o.b, o.normal, .95f, 1), q2 = V(pb, normal, .95f, 1), q3 = V(pa, normal, .95f, 1);
                    T(q0, q1, q2); T(q0, q2, q3);
                }
            }
            foreach (var kv in around)
            {
                var l = kv.Value;
                if (l.Count < 3) continue;
                Vector3 axis = Vector3.zero, at = Vector3.zero;
                foreach (var x in l) { axis += x.normal; at += x.p; }
                axis.Normalize(); at /= l.Count;
                Vector3 right = Vector3.Cross(axis, Mathf.Abs(axis.y) < .9f ? Vector3.up : Vector3.right).normalized, up = Vector3.Cross(axis, right);
                l.Sort((a, b) => Mathf.Atan2(Vector3.Dot(a.p-at, up), Vector3.Dot(a.p-at, right)).CompareTo(Mathf.Atan2(Vector3.Dot(b.p-at, up), Vector3.Dot(b.p-at, right))));
                int first = V(l[0].p, l[0].normal, .95f, 1), last = V(l[1].p, l[1].normal, .95f, 1);
                for (int i = 2; i < l.Count; i++) { int k = V(l[i].p, l[i].normal, .95f, 1); T(first, last, k); last = k; }
            }
            return this;
        }

        public static List<List<Vector3>> Block(Vector3 half)
        {
            Vector3 P(int x, int y, int z) => new Vector3(x*half.x, y*half.y, z*half.z);
            return new List<List<Vector3>>
            {
                new List<Vector3> { P(-1, 1, -1), P(-1, 1, 1), P(1, 1, 1), P(1, 1, -1) }, new List<Vector3> { P(-1, -1, -1), P(1, -1, -1), P(1, -1, 1), P(-1, -1, 1) },
                new List<Vector3> { P(-1, -1, 1), P(1, -1, 1), P(1, 1, 1), P(-1, 1, 1) }, new List<Vector3> { P(-1, -1, -1), P(-1, 1, -1), P(1, 1, -1), P(1, -1, -1) },
                new List<Vector3> { P(1, -1, -1), P(1, 1, -1), P(1, 1, 1), P(1, -1, 1) }, new List<Vector3> { P(-1, -1, -1), P(-1, -1, 1), P(-1, 1, 1), P(-1, 1, -1) },
            };
        }
        /// <summary>A column with n sides that can taper. Along y from y0 to y1.</summary>
        public static List<List<Vector3>> Column(int sides, float r0, float r1, float y0, float y1, float turn = 0)
        {
            var low = new List<Vector3>(); var high = new List<Vector3>(); var f = new List<List<Vector3>>();
            for (int i = 0; i < sides; i++) { float a = (i+turn)*Mathf.PI*2/sides; low.Add(new Vector3(Mathf.Cos(a)*r0, y0, Mathf.Sin(a)*r0)); high.Add(new Vector3(Mathf.Cos(a)*r1, y1, Mathf.Sin(a)*r1)); }
            for (int i = 0; i < sides; i++) { int k = (i+1)%sides; var q = new List<Vector3> { low[i], low[k], high[k], high[i] }; if (r1 < 1e-4f) q = new List<Vector3> { low[i], low[k], high[i] }; if (r0 < 1e-4f) q = new List<Vector3> { low[i], high[k], high[i] }; f.Add(q); }
            if (r0 >= 1e-4f) f.Add(low); if (r1 >= 1e-4f) f.Add(high);
            return f;
        }
        /// <summary>Cuts everything off that lies beyond a plane. A few cuts turn a block into a stone or a gem.</summary>
        public static List<List<Vector3>> Cut(List<List<Vector3>> body, Vector3 normal, float d)
        {
            normal.Normalize();
            var o = new List<List<Vector3>>(); var rim = new List<Vector3>();
            foreach (var f in body)
            {
                var g = new List<Vector3>();
                for (int i = 0; i < f.Count; i++)
                {
                    Vector3 a = f[i], b = f[(i+1)%f.Count];
                    float da = Vector3.Dot(a, normal)-d, db = Vector3.Dot(b, normal)-d;
                    if (da <= 0) g.Add(a);
                    if (da < 0 && db > 0 || da > 0 && db < 0) { var x = Vector3.Lerp(a, b, da/(da-db)); g.Add(x); rim.Add(x); } else if (da == 0) rim.Add(a);
                }
                for (int i = g.Count-1; i >= 0 && g.Count > 0; i--) if ((g[i]-g[(i+1)%g.Count]).sqrMagnitude < 1e-7f && g.Count > 1) g.RemoveAt(i);
                if (g.Count > 2) o.Add(g);
            }
            for (int i = rim.Count-1; i > 0; i--) for (int k = 0; k < i; k++) if ((rim[i]-rim[k]).sqrMagnitude < 1e-7f) { rim.RemoveAt(i); break; }
            if (rim.Count < 3) return o;
            Vector3 mid = Vector3.zero; foreach (var p in rim) mid += p; mid /= rim.Count;
            Vector3 right = Vector3.Cross(normal, Mathf.Abs(normal.y) < .9f ? Vector3.up : Vector3.right).normalized, up = Vector3.Cross(normal, right);
            rim.Sort((a, b) => Mathf.Atan2(Vector3.Dot(a-mid, up), Vector3.Dot(a-mid, right)).CompareTo(Mathf.Atan2(Vector3.Dot(b-mid, up), Vector3.Dot(b-mid, right))));
            o.Add(rim);
            return o;
        }
        public static List<List<Vector3>> Stone(System.Random r, Vector3 half, int cuts = 14, float rough = .22f)
        {
            float R() => (float)r.NextDouble();
            var b = Block(half);
            for (int i = 0; i < cuts; i++)
            {
                var d = new Vector3(R()*2-1, R()*2-1, R()*2-1).normalized;
                float reach = Mathf.Sqrt(d.x*d.x*half.x*half.x+d.y*d.y*half.y*half.y+d.z*d.z*half.z*half.z);
                b = Cut(b, d, reach*(1.02f+(1-rough)*.16f-R()*rough));
            }
            return b;
        }

        // ---- skins
        /// <summary>A curved surface over u (around) and v (along), smooth. Closed joins the ends of u.</summary>
        public Forge Skin(Func<float, float, Vector3> f, int nu, int nv, Func<float, float, float> ao = null, bool both = false, bool texture = false, Vector3? inside = null)
        {
            const float e = .002f;
            for (int side = 0; side < (both ? 2 : 1); side++)
            {
                int o = v.Count;
                for (int j = 0; j <= nv; j++) for (int i = 0; i <= nu; i++)
                {
                    float a = i/(float)nu, b = j/(float)nv;
                    Vector3 p = f(a, b), du = f(a+e, b)-f(a-e, b), dv = f(a, Mathf.Min(1, b+e))-f(a, Mathf.Max(0, b-e));
                    // At a pole one direction vanishes: a little further in it exists.
                    if (du.sqrMagnitude < 1e-12f) { float q = b < .5f ? b+.02f : b-.02f; du = f(a+e, q)-f(a-e, q); }
                    Vector3 normal = Vector3.Cross(dv, du).normalized;
                    if (inside.HasValue && Vector3.Dot(normal, p-inside.Value) < 0) normal = -normal;
                    if (side == 1) normal = -normal;
                    V(p, normal, ao?.Invoke(a, b) ?? 1, 0, texture ? new Vector2(a, b) : (Vector2?)null);
                }
                for (int j = 0; j < nv; j++) for (int i = 0; i < nu; i++) { int k = o+j*(nu+1)+i; T(k, k+nu+1, k+nu+2); T(k, k+nu+2, k+1); }
            }
            return this;
        }
        /// <summary>Turned on a lathe around y. The profile gives radius and height for 0..1.</summary>
        public Forge Turn(Func<float, Vector2> profile, int around, int along, Func<float, float, float> dent = null) => Skin((a, b) =>
        {
            var p = profile(b); float r = p.x+(dent?.Invoke(a, b) ?? 0), w = a*Mathf.PI*2;
            return new Vector3(Mathf.Cos(w)*r, p.y, Mathf.Sin(w)*r);
        }, around, along);
        /// <summary>A tube along a line of points with a radius for 0..1.</summary>
        public Forge Tube(Vector3[] path, Func<float, float> radius, int around = 8, int along = 16, Func<float, float, float> dent = null)
        {
            Vector3 P(float s)
            {
                // Catmull and Rom: the line goes through every point.
                s = Mathf.Clamp01(s)*(path.Length-1); int i = Mathf.Min(path.Length-2, (int)s); float k = s-i;
                Vector3 a = path[Mathf.Max(0, i-1)], b = path[i], d = path[i+1], g = path[Mathf.Min(path.Length-1, i+2)];
                return .5f*(2*b+(d-a)*k+(2*a-5*b+4*d-g)*k*k+(3*b-a-3*d+g)*k*k*k);
            }
            Vector3 up = Mathf.Abs((path[path.Length-1]-path[0]).normalized.y) > .8f ? Vector3.right : Vector3.up;
            return Skin((a, b) =>
            {
                Vector3 p = P(b), d = (P(Mathf.Min(1, b+.01f))-P(Mathf.Max(0, b-.01f))).normalized, x = Vector3.Cross(up, d).normalized, y = Vector3.Cross(d, x);
                float w = a*Mathf.PI*2, r = radius(b)+(dent?.Invoke(a, b) ?? 0);
                return p+(x*Mathf.Cos(w)+y*Mathf.Sin(w))*r;
            }, around, along);
        }
        /// <summary>A leaf of grass: starts at a point, leans over and ends in a tip.</summary>
        public Forge Blade(Vector3 root, Vector3 dir, Vector3 bend, float length, float width, int along = 5)
        {
            Vector3 side = Vector3.Cross(dir, bend.sqrMagnitude > 1e-6f ? bend : Vector3.up).normalized;
            Vector3 P(float a, float b) => root+dir*(length*b)+bend*(length*b*b)+side*((a-.5f)*width*(1-b*b)*Mathf.Min(1, .55f+b*2))+Vector3.Cross(side, dir)*(Mathf.Abs(a-.5f)*width*.35f*(1-b));
            return Skin(P, 2, along, (a, b) => .35f+.65f*b, true);
        }

        public Mesh Build(string name, bool dynamic = false)
        {
            var m = new Mesh { name = name, indexFormat = v.Count > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16 };
            if (dynamic) m.MarkDynamic();
            m.SetVertices(v); m.SetNormals(n); m.SetTangents(t); m.SetUVs(0, u); m.SetColors(c);
            m.subMeshCount = slots.Count;
            for (int i = 0; i < slots.Count; i++) m.SetTriangles(slots[i], i);
            m.RecalculateBounds();
            return m;
        }
        /// <summary>The same as an object with its materials.</summary>
        public Transform Make(string name, Transform parent, params Material[] mats)
        {
            var o = Kit.Child(parent, name);
            o.gameObject.AddComponent<MeshFilter>().sharedMesh = Build(name);
            var r = o.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterials = mats;
            return o;
        }
        public void Clear() { v.Clear(); n.Clear(); t.Clear(); u.Clear(); c.Clear(); slots.Clear(); slots.Add(new List<int>()); M = Matrix4x4.identity; Slot = 0; }
    }
}
