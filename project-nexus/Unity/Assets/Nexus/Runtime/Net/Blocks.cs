using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Collects boxes with bevelled edges, wedges and flat strips and turns them into one mesh per material. Vertices carry what the
    /// Surface shader expects: UV in metres, occlusion in red, edge wear in green, a random tone in blue.
    /// </summary>
    public sealed class Blocks
    {
        sealed class Sub
        {
            public readonly List<Vector3> P = new List<Vector3>(), N = new List<Vector3>();
            public readonly List<Vector4> T = new List<Vector4>();
            public readonly List<Vector2> U = new List<Vector2>();
            public readonly List<Color32> C = new List<Color32>();
            public readonly List<int> I = new List<int>();
        }

        readonly Dictionary<string, Sub> subs = new Dictionary<string, Sub>();
        Sub sub;
        byte tone;
        float low, high;
        int count;

        void Use(string material)
        {
            if (!subs.TryGetValue(material, out sub)) subs[material] = sub = new Sub();
            tone = (byte)(count++*83%256);
        }

        int Vertex(Vector3 p, Vector3 n, Vector3 u, Vector3 v, float wear)
        {
            sub.P.Add(p);
            sub.N.Add(n);
            sub.T.Add(new Vector4(u.x, u.y, u.z, 1));
            sub.U.Add(new Vector2(Vector3.Dot(p, u), Vector3.Dot(p, v)));
            // Darker near the foot, where dirt collects and light is missing.
            float ao = Mathf.Lerp(.55f, 1, Mathf.Clamp01((p.y-low)/Mathf.Max(.01f, high)));
            sub.C.Add(new Color32((byte)(ao*255), (byte)(wear*255), tone, 0));
            return sub.P.Count-1;
        }

        static void Axes(Vector3 n, out Vector3 u, out Vector3 v)
        {
            u = Mathf.Abs(n.y) > .8f ? Vector3.right : Vector3.Cross(Vector3.up, n).normalized;
            v = Vector3.Cross(n, u).normalized;
        }

        void Triangle(int a, int b, int c, Vector3 n)
        {
            var p = sub.P;
            bool good = Vector3.Dot(Vector3.Cross(p[b]-p[a], p[c]-p[a]), n) > 0;
            sub.I.Add(a);
            sub.I.Add(good ? b : c);
            sub.I.Add(good ? c : b);
        }

        void Face(Vector3 n, float wear, Vector3 a, Vector3 b, Vector3 c, Vector3 d)
        {
            Axes(n, out var u, out var v);
            int i = Vertex(a, n, u, v, wear);
            Vertex(b, n, u, v, wear);
            Vertex(c, n, u, v, wear);
            Vertex(d, n, u, v, wear);
            Triangle(i, i+1, i+2, n);
            Triangle(i, i+2, i+3, n);
        }

        static Vector3 On(int k, float a, float b, float c)
        {
            var r = Vector3.zero;
            r[k] = a;
            r[(k+1)%3] = b;
            r[(k+2)%3] = c;
            return r;
        }

        /// <summary>A box with bevelled edges between two corners.</summary>
        public Blocks Box(string material, Vector3 min, Vector3 max, float bevel = .04f)
        {
            Use(material);
            low = min.y;
            high = Mathf.Min(1.4f, max.y-min.y);
            Vector3 m = (min+max)*.5f, h = (max-min)*.5f;
            float e = Mathf.Min(bevel, Mathf.Min(h.x, Mathf.Min(h.y, h.z))*.45f);
            for (int k = 0; k < 3; k++)
            {
                float a = h[k], b = h[(k+1)%3], c = h[(k+2)%3];
                for (int s = -1; s <= 1; s += 2)
                {
                    Face(On(k, s, 0, 0), 0, m+On(k, s*a, e-b, e-c), m+On(k, s*a, b-e, e-c), m+On(k, s*a, b-e, c-e), m+On(k, s*a, e-b, c-e));
                    // The edges that run along axis k.
                    for (int t = -1; t <= 1; t += 2)
                        Face(On(k, 0, s, t).normalized, 1, m+On(k, e-a, s*b, t*(c-e)), m+On(k, a-e, s*b, t*(c-e)), m+On(k, a-e, s*(b-e), t*c), m+On(k, e-a, s*(b-e), t*c));
                }
            }
            for (int i = 0; i < 8; i++) Corner(m, h, e, (i & 1)*2-1, (i & 2)-1, (i & 4)/2-1);
            return this;
        }

        void Corner(Vector3 m, Vector3 h, float e, int x, int y, int z)
        {
            var n = new Vector3(x, y, z).normalized;
            Axes(n, out var u, out var v);
            int i = Vertex(m+new Vector3(x*h.x, y*(h.y-e), z*(h.z-e)), n, u, v, 1);
            Vertex(m+new Vector3(x*(h.x-e), y*h.y, z*(h.z-e)), n, u, v, 1);
            Vertex(m+new Vector3(x*(h.x-e), y*(h.y-e), z*h.z), n, u, v, 1);
            Triangle(i, i+1, i+2, n);
        }

        /// <summary>A flat four-sided plate, seen from the side the normal points to.</summary>
        public Blocks Plate(string material, Vector3 n, Vector3 a, Vector3 b, Vector3 c, Vector3 d, float wear = 0)
        {
            Use(material);
            low = a.y-10;
            high = 1;
            Face(n, wear, a, b, c, d);
            return this;
        }

        /// <summary>A wedge that rises along dir over the footprint of the box.</summary>
        public Blocks Wedge(string top, string side, Vector3 min, Vector3 max, Vector3 dir)
        {
            Vector3 across = Vector3.Cross(Vector3.up, dir), m = (min+max)*.5f, h = (max-min)*.5f;
            float along = Mathf.Abs(Vector3.Dot(h, dir)), wide = Mathf.Abs(Vector3.Dot(h, across));
            Vector3 foot = new Vector3(m.x, min.y, m.z), up = Vector3.up*(max.y-min.y);
            Vector3 a = foot-dir*along-across*wide, b = foot-dir*along+across*wide, c = foot+dir*along+across*wide, d = foot+dir*along-across*wide;
            Use(top);
            low = min.y-1;
            high = 1;
            Face(Vector3.Cross(c+up-a, b-a).normalized is var n && n.y > 0 ? n : -n, 0, a, b, c+up, d+up);
            Use(side);
            low = min.y;
            Face(dir, 0, c, d, d+up, c+up);
            foreach (int s in new[] { -1, 1 })
            {
                Axes(across*s, out var u, out var v);
                int i = Vertex(s < 0 ? a : b, across*s, u, v, .2f);
                Vertex(s < 0 ? d : c, across*s, u, v, .2f);
                Vertex((s < 0 ? d : c)+up, across*s, u, v, .4f);
                Triangle(i, i+1, i+2, across*s);
            }
            return this;
        }

        /// <summary>A flat ring on the ground.</summary>
        public Blocks Ring(string material, Vector3 at, float inner, float outer, int parts = 48)
        {
            Use(material);
            low = at.y-10;
            high = 1;
            for (int i = 0; i < parts; i++)
            {
                float a = i*Mathf.PI*2/parts, b = (i+1)*Mathf.PI*2/parts;
                var p = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a));
                var q = new Vector3(Mathf.Cos(b), 0, Mathf.Sin(b));
                Face(Vector3.up, 0, at+p*inner, at+p*outer, at+q*outer, at+q*inner);
            }
            return this;
        }

        /// <summary>Makes the objects. They have no colliders, the arena data already describes every solid.</summary>
        public void Build(Transform parent)
        {
            foreach (var s in subs)
            {
                var t = Kit.Child(parent, "blocks_"+s.Key);
                var mesh = new Mesh { name = "blocks_"+s.Key };
                if (s.Value.P.Count > 65000) mesh.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
                mesh.vertices = s.Value.P.ToArray();
                mesh.normals = s.Value.N.ToArray();
                mesh.tangents = s.Value.T.ToArray();
                mesh.uv = s.Value.U.ToArray();
                mesh.colors32 = s.Value.C.ToArray();
                mesh.triangles = s.Value.I.ToArray();
                mesh.RecalculateBounds();
                t.gameObject.AddComponent<MeshFilter>().sharedMesh = mesh;
                t.gameObject.AddComponent<MeshRenderer>().sharedMaterial = Kit.Mat(s.Key);
            }
        }
    }
}
