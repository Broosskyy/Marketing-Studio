using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Nexus
{
    /// <summary>Materials of the playable beings. The pictures come from Tools/beings/textures.py, the shaders are those of the game, only clear matter has one of its own.</summary>
    public static class BeingMats
    {
        static readonly Dictionary<string, Material> all = new Dictionary<string, Material>();
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() => all.Clear();

        /// <summary>A painted surface. Coat from .5 on is a layer of glaze.</summary>
        public static Material Of(string tex, float smooth = .5f, float metallic = 0, float coat = 0, float bump = 1, string hex = "#FFFFFF")
        {
            string key = tex+hex+coat;
            if (all.TryGetValue(key, out var m) && m) return m;
            ColorUtility.TryParseHtmlString(hex, out var c);
            m = new Material(Kit.Sh(coat >= .5f ? "Armor" : "Surface")) { name = "being_"+tex, enableInstancing = true };
            m.SetColor(Kit.ColorId, c);
            Texture2D T(string k) => Resources.Load<Texture2D>("Textures/being_"+tex+k);
            Texture2D a = T("_A"), n = T("_N"), s = T("_M");
            if (a) m.SetTexture("_MainTex", a); else Kit.Lack("texture being_"+tex);
            if (n) m.SetTexture("_BumpMap", n);
            if (s) m.SetTexture("_MaskMap", s);
            m.SetColor("_WearColor", c);
            m.SetVector(Kit.SurfaceId, new Vector4(metallic, smooth, n ? bump : 0, 1));
            m.SetVector(Kit.DetailId, new Vector4(0, coat, 0, .4f));
            m.SetVector(Kit.ScrollId, new Vector4(0, 0, 1, 0));
            m.SetVector(Kit.StateId, new Vector4(1, 0, 0, 0));
            return all[key] = m;
        }
        /// <summary>Clear matter: what it takes from the light per radius, its own colour and how milky it is.</summary>
        public static Material Gem(string name, Vector3 take, Color body, float milky, Vector4 how)
        {
            if (all.TryGetValue(name, out var m) && m) return m;
            m = new Material(Kit.Sh("Gem")) { name = "being_"+name };
            m.SetVector("_Take", take);
            body.a = milky;
            m.SetColor("_Body", body);
            m.SetVector("_Gem", how);
            m.SetVector(Kit.StateId, new Vector4(1, 0, 0, 0));
            return all[name] = m;
        }
        public static Material Amber => Gem("amber", new Vector3(.10f, .50f, 1.9f), new Color(.80f, .36f, .06f), .10f, new Vector4(.66f, 1, 1, .6f));
        public static Material Clear => Gem("clear", new Vector3(.10f, .055f, .04f), new Color(.75f, .85f, .95f), .015f, new Vector4(.68f, 1, 1, .12f));
        public static Material Gold => PilotMats.Of("being_gold", "#E0A63E", null, 1, 1, .78f, "#FFE0A0", .6f);
        public static Material Silk => PilotMats.Of("being_silk", "#A31C2A", null, 1, 0, .42f);
        public static Material Dark => PilotMats.Of("being_dark", "#1C1109", null, 1, 0, .45f);
    }

    /// <summary>
    /// Shapes turned around an axis with a texture around them, for beads and planets. u runs around, v from one end to the other, exactly like the pictures are painted,
    /// and the tangent follows u, so that relief is lit from the right side.
    /// </summary>
    public static class Turned
    {
        /// <summary>Half the width of the hole a cord goes through, in radii.</summary>
        public const float Bore = .15f;

        /// <summary>Profile for v 0..1: x radius, y height. Dent is added along the way out.</summary>
        public static Mesh Make(string name, Func<float, Vector2> profile, int around = 40, int along = 26, Func<Vector3, float> dent = null, bool bored = true)
        {
            int rows = along+(bored ? 4 : 0), w = around+1, n = (rows+1)*w;
            var v = new Vector3[n]; var u = new Vector2[n]; var c = new Color32[n]; var tan = new Vector4[n];
            for (int j = 0; j <= rows; j++)
            {
                // Two rows at each end go down into the bore and are dark.
                float k = bored ? (j-2)/(float)along : j/(float)along; bool inside = bored && (j < 2 || j > rows-2); float q = Mathf.Clamp01(k);
                for (int i = 0; i < w; i++)
                {
                    float a = i/(float)around*Mathf.PI*2; Vector2 p = profile(q);
                    if (bored && p.x < Bore) p.x = Bore;
                    if (inside) p = new Vector2(Bore, p.y*(j == 0 || j == rows ? .45f : .92f));
                    var at = new Vector3(Mathf.Cos(a)*p.x, p.y, Mathf.Sin(a)*p.x);
                    if (dent != null && !inside) at *= 1+dent(at.normalized)*Mathf.Clamp01((p.x-Bore)*6);
                    int x = j*w+i; v[x] = at; u[x] = new Vector2(i/(float)around, q); tan[x] = new Vector4(-Mathf.Sin(a), 0, Mathf.Cos(a), 1);
                    float ao = inside ? j == 0 || j == rows ? .08f : .35f : bored ? Mathf.Lerp(.6f, 1, Mathf.Clamp01((p.x-Bore)*5)) : 1; c[x] = new Color(ao, 0, .5f, 0);
                }
            }
            var t = new int[rows*around*6]; int z = 0;
            for (int j = 0; j < rows; j++) for (int i = 0; i < around; i++) { int o = j*w+i; t[z++] = o; t[z++] = o+1; t[z++] = o+w; t[z++] = o+1; t[z++] = o+w+1; t[z++] = o+w; }
            var m = new Mesh { name = name, vertices = v, uv = u, colors32 = c, tangents = tan, triangles = t };
            m.RecalculateNormals();
            // The seam is one line in the picture and must be one line in the light.
            var nor = m.normals; float side = 0;
            for (int j = 0; j <= rows; j++) { Vector3 s = (nor[j*w]+nor[j*w+around]).normalized; nor[j*w] = nor[j*w+around] = s; side += Vector3.Dot(nor[j*w+around/4], v[j*w+around/4]); }
            if (side < 0) { for (int i = 0; i < nor.Length; i++) nor[i] = -nor[i]; for (int i = 0; i < t.Length; i += 3) (t[i], t[i+1]) = (t[i+1], t[i]); m.triangles = t; }
            m.normals = nor; m.RecalculateBounds();
            return m;
        }
        public static Vector2 Ball(float v) { float b = v*Mathf.PI; return new Vector2(Mathf.Sin(b), -Mathf.Cos(b)); }
        /// <summary>A profile through given points, corners rounded by the smoothing of the normals.</summary>
        public static Func<float, Vector2> Line(params Vector2[] p) => v =>
        {
            float all = 0; for (int i = 1; i < p.Length; i++) all += (p[i]-p[i-1]).magnitude; float s = v*all;
            for (int i = 1; i < p.Length; i++) { float l = (p[i]-p[i-1]).magnitude; if (s <= l || i == p.Length-1) return Vector2.Lerp(p[i-1], p[i], s/l); s -= l; } return p[p.Length-1];
        };
        /// <summary>Smooth noise on a direction, about -.5 to .5.</summary>
        public static float Rough(Vector3 d, float k, float seed = 0) => (Mathf.PerlinNoise(d.x*k+seed+9, d.y*k+31)+Mathf.PerlinNoise(d.y*k+seed+17, d.z*k+5)+Mathf.PerlinNoise(d.z*k+seed+3, d.x*k+23))/3-.5f;
    }

    /// <summary>A cord through any number of points, drawn anew every frame without asking for memory. Catmull and Rom, so it goes through every bead.</summary>
    public sealed class Cord
    {
        readonly int seg, sides, most; readonly Vector3[] v, n; readonly Mesh mesh; readonly MeshRenderer r; Bounds bounds; public readonly Transform T;
        public Cord(Transform space, Material m, int points, int perPoint = 4, int sides = 6)
        {
            most = points; seg = perPoint; this.sides = sides; int rows = (points-1)*perPoint+1, w = sides+1; v = new Vector3[rows*w]; n = new Vector3[rows*w]; var u = new Vector2[rows*w]; var c = new Color32[rows*w]; var tan = new Vector4[rows*w]; var t = new int[(rows-1)*sides*6]; int z = 0;
            for (int j = 0; j < rows; j++) for (int i = 0; i < w; i++) { int x = j*w+i; u[x] = new Vector2(i/(float)sides, j*.25f); c[x] = new Color(1, .1f, .5f, 0); tan[x] = new Vector4(0, 1, 0, 1); if (j < rows-1 && i < sides) { t[z++] = x; t[z++] = x+w; t[z++] = x+1; t[z++] = x+1; t[z++] = x+w; t[z++] = x+w+1; } }
            T = Kit.Child(space, "cord"); mesh = new Mesh { name = "cord" }; mesh.MarkDynamic(); mesh.vertices = v; mesh.uv = u; mesh.colors32 = c; mesh.tangents = tan; mesh.triangles = t; T.gameObject.AddComponent<MeshFilter>().sharedMesh = mesh; r = T.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = m;
        }
        public Renderer Renderer => r;
        public bool On { set { if (r.enabled != value) r.enabled = value; } }
        /// <summary>World points, radius, and how many of the points are on the cord already. The rest lies in the last one and is not seen.</summary>
        public void Draw(Vector3[] p, int count, float radius)
        {
            count = Mathf.Min(count, most); if (count < 2) { On = false; return; } On = true;
            int rows = (most-1)*seg+1, w = sides+1; Vector3 min = p[0], max = p[0], up = Vector3.up;
            for (int j = 0; j < rows; j++)
            {
                float s = Mathf.Min(j/(float)seg, count-1); int i = Mathf.Min((int)s, count-2); float k = s-i;
                Vector3 b = p[i], d = p[i+1], a = i > 0 ? p[i-1] : 2*b-d, e = i < count-2 ? p[i+2] : 2*d-b;
                Vector3 at = .5f*(2*b+(d-a)*k+(2*a-5*b+4*d-e)*k*k+(3*b-a-3*d+e)*k*k*k), way = .5f*((d-a)+(4*a-10*b+8*d-2*e)*k+(9*b-3*a-9*d+3*e)*k*k);
                if (way.sqrMagnitude < 1e-10f) way = d-b+Vector3.up*1e-4f; way.Normalize(); Vector3 x = Vector3.Cross(up, way); if (x.sqrMagnitude < .02f) x = Vector3.Cross(Vector3.right, way); x.Normalize(); Vector3 y = Vector3.Cross(way, x); up = y; min = Vector3.Min(min, at); max = Vector3.Max(max, at);
                float thick = j >= (count-1)*seg ? 0 : radius;
                for (int q = 0; q < w; q++) { float f = q/(float)sides*Mathf.PI*2+j*.6f; Vector3 o = x*Mathf.Cos(f)+y*Mathf.Sin(f); v[j*w+q] = at+o*thick; n[j*w+q] = o; }
            }
            T.SetPositionAndRotation(Vector3.zero, Quaternion.identity); mesh.SetVertices(v); mesh.SetNormals(n); bounds.SetMinMax(min-Vector3.one*.1f, max+Vector3.one*.1f); mesh.bounds = bounds;
        }
        public void Drop() { if (T) UnityEngine.Object.Destroy(T.gameObject); UnityEngine.Object.Destroy(mesh); }
    }

    /// <summary>A tassel: one swinging line in the middle, threads around it. Hangs, lags behind and spreads when it is swung.</summary>
    public sealed class Tassel
    {
        const int Threads = 26, Steps = 5; readonly Vector3[] v = new Vector3[Threads*(Steps+1)*2], n = new Vector3[Threads*(Steps+1)*2], p = new Vector3[Steps+1], was = new Vector3[Steps+1]; readonly Vector3[] off = new Vector3[Threads]; readonly float[] len = new float[Threads]; readonly Mesh mesh; readonly MeshRenderer r; public readonly Transform T; bool begun;
        public Renderer Renderer => r;
        public Tassel(Transform space, Material m)
        {
            var g = new System.Random(7); var c = new Color32[v.Length]; var t = new int[Threads*Steps*12]; int z = 0;
            for (int i = 0; i < Threads; i++)
            {
                float a = (float)g.NextDouble()*6.283f, q = Mathf.Sqrt((float)g.NextDouble()); off[i] = new Vector3(Mathf.Cos(a)*q, Mathf.Sin(a)*q, 0); len[i] = .86f+.2f*(float)g.NextDouble();
                for (int j = 0; j <= Steps; j++) { int x = (i*(Steps+1)+j)*2; c[x] = c[x+1] = new Color(.55f+.45f*q, 0, (float)g.NextDouble(), 0); if (j < Steps) { t[z++] = x; t[z++] = x+2; t[z++] = x+1; t[z++] = x+1; t[z++] = x+2; t[z++] = x+3; t[z++] = x; t[z++] = x+1; t[z++] = x+2; t[z++] = x+1; t[z++] = x+3; t[z++] = x+2; } }
            }
            T = Kit.Child(space, "tassel"); mesh = new Mesh { name = "tassel" }; mesh.MarkDynamic(); mesh.vertices = v; mesh.colors32 = c; mesh.uv = new Vector2[v.Length]; var tan = new Vector4[v.Length]; for (int i = 0; i < tan.Length; i++) tan[i] = new Vector4(0, 1, 0, 1); mesh.tangents = tan; mesh.triangles = t; T.gameObject.AddComponent<MeshFilter>().sharedMesh = mesh; r = T.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = m;
        }
        public bool On { set { if (r.enabled != value) r.enabled = value; } }
        public void Tick(Vector3 root, Vector3 way, float length, float dt)
        {
            float step = length/Steps; if (!begun || (p[0]-root).sqrMagnitude > 9) { begun = true; for (int j = 0; j <= Steps; j++) p[j] = was[j] = root+Vector3.down*step*j; }
            dt = Mathf.Min(dt, .04f); p[0] = root; for (int j = 1; j <= Steps; j++) { Vector3 v0 = (p[j]-was[j])*.94f; was[j] = p[j]; p[j] += v0+Vector3.down*14*dt*dt+way*(j == 1 ? 6*dt*dt : 0); }
            for (int k = 0; k < 2; k++) for (int j = 1; j <= Steps; j++) { Vector3 d = p[j]-p[j-1]; float m = d.magnitude; if (m > 1e-5f) p[j] = p[j-1]+d*(step/m); }
            Vector3 view = Cam.View ? Cam.Forward : Vector3.forward, min = root, max = root;
            for (int i = 0; i < Threads; i++) for (int j = 0; j <= Steps; j++)
            {
                float s = j/(float)Steps*len[i]*Steps; int q = Mathf.Min((int)s, Steps-1); Vector3 at = Vector3.LerpUnclamped(p[q], p[q+1], s-q), d = (p[q+1]-p[q]).normalized, x = Vector3.Cross(d, Mathf.Abs(d.y) > .9f ? Vector3.right : Vector3.up).normalized, y = Vector3.Cross(d, x); float f = j/(float)Steps; at += (x*off[i].x+y*off[i].y)*length*(.10f+.13f*f);
                Vector3 w = Vector3.Cross(d, view).normalized*length*.012f; int o = (i*(Steps+1)+j)*2; v[o] = at-w; v[o+1] = at+w; Vector3 nn = (x*off[i].x+y*off[i].y-view*.6f).normalized; n[o] = n[o+1] = nn; min = Vector3.Min(min, at); max = Vector3.Max(max, at);
            }
            T.SetPositionAndRotation(Vector3.zero, Quaternion.identity); mesh.SetVertices(v); mesh.SetNormals(n); var b = new Bounds(); b.SetMinMax(min-Vector3.one*.05f, max+Vector3.one*.05f); mesh.bounds = b;
        }
        public void Drop() { if (T) UnityEngine.Object.Destroy(T.gameObject); UnityEngine.Object.Destroy(mesh); }
    }
}
