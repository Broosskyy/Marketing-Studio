using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Real cloth for capes and tabards: a sheet of points held by its upper edge, pulled by weight, pushed by the air it moves through and kept off the body by a few
    /// capsules. Two sides with their own colours, and a sign that is laid onto the outside. Everything is allocated once.
    /// </summary>
    public sealed class Drapery
    {
        public struct Bone { public Transform A, B; public Vector3 At, To; public float R; internal Vector3 P, Q; }

        readonly int w, h, n; readonly Vector3[] p, q, top; readonly float[] restU; readonly float restV; readonly Bone[] bones; readonly Mesh mesh; readonly Transform form;
        readonly Vector3[] v, no; readonly Vector4[] tan; readonly Vector2[][] marks; readonly int markAt; readonly float markW, side, stiff; float wind, over; bool begun;
        public readonly MeshRenderer Skin; /** Strength of the wind, and a push from below for a moment (landing, a burst of light). */ public float Gale = 1, Lift; /** A steady pull to one side, stronger towards the hem. */ public Vector3 Aside; /** 1 = flat cloth, less keeps the folds it was gathered into. */ public float Fold = 1;

        /// <param name="side">1 when the outside looks along the cross product of across and down, else -1.</param>
        /// <param name="signs">Lines of the sign in sheet coordinates, 0..1 across and down.</param>
        public Drapery(Transform parent, string name, int across, int down, float widthTop, float widthHem, float length, float side, Bone[] bones, Material outside, Material inside, Material sign = null, Vector2[][] signs = null, float signWidth = .02f, float stiff = .55f)
        {
            w = across; h = down; n = w*h; this.bones = bones; this.side = side; this.stiff = stiff; p = new Vector3[n]; q = new Vector3[n]; top = new Vector3[w]; restU = new float[h]; restV = length/(h-1);
            for (int y = 0; y < h; y++) restU[y] = Mathf.Lerp(widthTop, widthHem, Mathf.Pow((float)y/(h-1), .85f))/(w-1);
            marks = signs ?? new Vector2[0][]; markAt = n*2; markW = signWidth; int more = 0, quads = 0; foreach (var m in marks) { more += m.Length*2; quads += m.Length-1; }
            v = new Vector3[n*2+more]; no = new Vector3[v.Length]; tan = new Vector4[v.Length]; var uv = new Vector2[v.Length]; var c = new Color32[v.Length];
            for (int i = 0; i < n; i++) { uv[i] = uv[n+i] = new Vector2(i%w/(w-1f), 1-i/w/(h-1f)); c[i] = c[n+i] = new Color32(235, 0, 128, 0); } for (int i = n*2; i < v.Length; i++) c[i] = new Color32(255, 0, 128, 0);
            var a = new int[(w-1)*(h-1)*6]; var b = new int[a.Length]; int k = 0; for (int y = 0; y < h-1; y++) for (int x = 0; x < w-1; x++) { int i = y*w+x; int[] f = { i, i+1, i+w, i+1, i+w+1, i+w }; for (int j = 0; j < 6; j += 3) { bool turn = side < 0; a[k] = f[j]; a[k+1] = f[j+(turn ? 2 : 1)]; a[k+2] = f[j+(turn ? 1 : 2)]; b[k] = n+f[j]; b[k+1] = n+f[j+(turn ? 1 : 2)]; b[k+2] = n+f[j+(turn ? 2 : 1)]; k += 3; } }
            var s = new int[quads*12]; k = 0; int at = markAt; foreach (var m in marks) { for (int i = 0; i < m.Length-1; i++) { int z = at+i*2; foreach (int j in new[] { z, z+1, z+2, z+1, z+3, z+2, z, z+2, z+1, z+1, z+2, z+3 }) s[k++] = j; } at += m.Length*2; }
            mesh = new Mesh { name = name }; mesh.MarkDynamic(); mesh.vertices = v; mesh.uv = uv; mesh.colors32 = c; mesh.subMeshCount = sign ? 3 : 2; mesh.SetTriangles(a, 0, false); mesh.SetTriangles(b, 1, false); if (sign) mesh.SetTriangles(s, 2, false); mesh.bounds = new Bounds(Vector3.zero, Vector3.one*4);
            form = Kit.Child(parent, name); form.gameObject.AddComponent<MeshFilter>().sharedMesh = mesh; Skin = form.gameObject.AddComponent<MeshRenderer>(); Skin.sharedMaterials = sign ? new[] { outside, inside, sign } : new[] { outside, inside };
        }
        public void Clear() => begun = false;
        public void Drop() { if (mesh) Object.Destroy(mesh); }

        /// <param name="held">World places the upper edge hangs from, spread evenly along it.</param>
        /// <param name="down">Way the sheet hangs when it begins.</param>
        public void Tick(float dt, Vector3[] held, float floor, Vector3 down)
        {
            int m = held.Length-1; for (int x = 0; x < w; x++) { float u = x*(float)m/(w-1); int i = Mathf.Min((int)u, m-1); top[x] = Vector3.Lerp(held[i], held[i+1], u-i); }
            if (!begun || (top[w/2]-p[w/2]).sqrMagnitude > 4)
            {
                // The first time and after a jump through space: hang the sheet where it belongs instead of dragging it there.
                Vector3 across = (top[w-1]-top[0]).normalized; begun = true; for (int i = 0; i < n; i++) { int x = i%w, y = i/w; p[i] = q[i] = top[x]+down*restV*y+across*(x-(w-1)*.5f)*(restU[y]-restU[0])*.8f; }
            }
            for (int i = 0; i < bones.Length; i++) { bones[i].P = bones[i].A.TransformPoint(bones[i].At); bones[i].Q = bones[i].B.TransformPoint(bones[i].To); }
            wind += dt; over = Mathf.Min(over+Mathf.Min(dt, .05f), .05f); const float step = 1/90f; int runs = 0; Vector3 a0 = top[0];
            while (over >= step && runs < 4) { over -= step; runs++; Step(step, floor); } if (runs == 0) for (int x = 0; x < w; x++) p[x] = top[x]; Lift = Mathf.MoveTowards(Lift, 0, dt*2.2f); Draw();
        }
        void Step(float dt, float floor)
        {
            for (int x = 0; x < w; x++) { q[x] = p[x] = top[x]; }
            float t = wind; Vector3 gust = new Vector3(Mathf.PerlinNoise(t*.7f, 1)-.5f, (Mathf.PerlinNoise(t*.9f, 5)-.5f)*.4f, Mathf.PerlinNoise(t*.6f, 9)-.5f)*3.4f*Gale;
            for (int y = 1; y < h; y++) for (int x = 0; x < w; x++)
            {
                int i = y*w+x; Vector3 vel = (p[i]-q[i])/dt; Vector3 across = p[y*w+Mathf.Min(x+1, w-1)]-p[y*w+Mathf.Max(x-1, 0)], down = p[Mathf.Min(y+1, h-1)*w+x]-p[(y-1)*w+x]; Vector3 f = Vector3.Cross(across, down).normalized;
                // Air pushes on the face of the cloth, not on its edge: that is what makes it billow and flap.
                Vector3 air = gust*(.6f+.8f*Mathf.PerlinNoise(x*.35f+t*1.6f, y*.3f-t*2.1f))-vel; Vector3 push = f*Vector3.Dot(air, f)*5.2f+air*.55f; push = Vector3.ClampMagnitude(push, 95); push.y -= 13-Lift*15*y/h; push += Aside*((float)y/h);
                q[i] = p[i]; p[i] += Vector3.ClampMagnitude(vel*dt+push*dt*dt, .32f);
            }
            for (int k = 0; k < 5; k++)
            {
                for (int y = 0; y < h; y++) for (int x = 0; x < w; x++)
                {
                    int i = y*w+x; if (y < h-1) Pull(i, i+w, restV, 1, y == 0); if (y > 0 && x < w-1) Pull(i, i+1, restU[y], .9f, false); if (y > 0 && y < h-1) { float d = Mathf.Sqrt(restU[y]*restU[y]+restV*restV); if (x < w-1) Pull(i, i+w+1, d, stiff*.5f, false); if (x > 0) Pull(i, i+w-1, d, stiff*.5f, false); }
                    if (y < h-2) Pull(i, i+2*w, restV*2, stiff*.35f, y == 0); if (y > 0 && x < w-2) Pull(i, i+2, restU[y]*2*Fold, stiff*(Fold < 1 ? .5f : .25f), false);
                }
                if (k%2 == 0) Keep(floor);
            }
        }
        void Pull(int a, int b, float rest, float k, bool pinned)
        {
            Vector3 d = p[b]-p[a]; float m = d.magnitude; if (m < 1e-5f) return; d *= (m-rest)/m*k; if (pinned) p[b] -= d; else { p[a] += d*.5f; p[b] -= d*.5f; }
        }
        void Keep(float floor)
        {
            for (int i = w; i < n; i++)
            {
                for (int j = 0; j < bones.Length; j++)
                {
                    Vector3 a = bones[j].P, d = bones[j].Q-a; float s = Mathf.Clamp01(Vector3.Dot(p[i]-a, d)/Mathf.Max(d.sqrMagnitude, 1e-5f)); Vector3 o = p[i]-a-d*s; float m = o.sqrMagnitude, r = bones[j].R; if (m >= r*r || m < 1e-8f) continue; m = Mathf.Sqrt(m); p[i] += o*((r-m)/m); q[i] = Vector3.Lerp(q[i], p[i], .25f);
                }
                if (p[i].y < floor) { p[i].y = floor; q[i] = Vector3.Lerp(q[i], p[i], .5f); }
            }
        }
        void Draw()
        {
            Vector3 o = top[w/2]; form.SetPositionAndRotation(o, Quaternion.identity);
            for (int y = 0; y < h; y++) for (int x = 0; x < w; x++)
            {
                int i = y*w+x; Vector3 across = p[y*w+Mathf.Min(x+1, w-1)]-p[y*w+Mathf.Max(x-1, 0)], down = p[Mathf.Min(y+1, h-1)*w+x]-p[Mathf.Max(y-1, 0)*w+x]; Vector3 f = Vector3.Cross(across, down).normalized*side; Vector3 g = across.normalized; Vector4 z = new Vector4(g.x, g.y, g.z, side);
                v[i] = p[i]-o+f*.004f; v[n+i] = p[i]-o-f*.004f; no[i] = f; no[n+i] = -f; tan[i] = z; z.w = -side; tan[n+i] = z;
            }
            int k = markAt; foreach (var m in marks) for (int i = 0; i < m.Length; i++)
            {
                Vector2 way = (m[Mathf.Min(i+1, m.Length-1)]-m[Mathf.Max(i-1, 0)]); Vector3 c = On(m[i], out Vector3 f), e = On(m[i]+way.normalized*.02f, out _)-c; Vector3 s = Vector3.Cross(f, e).normalized*markW; v[k] = c+s+f*.011f-o; v[k+1] = c-s+f*.011f-o; no[k] = no[k+1] = f; tan[k] = tan[k+1] = new Vector4(1, 0, 0, 1); k += 2;
            }
            mesh.vertices = v; mesh.normals = no; mesh.tangents = tan;
        }
        Vector3 On(Vector2 u, out Vector3 normal)
        {
            float x = Mathf.Clamp01(u.x)*(w-1), y = Mathf.Clamp01(u.y)*(h-1); int i = Mathf.Min((int)x, w-2), j = Mathf.Min((int)y, h-2); x -= i; y -= j; int k = j*w+i; normal = Vector3.Slerp(no[k], no[k+w+1], (x+y)*.5f); return Vector3.Lerp(Vector3.Lerp(p[k], p[k+1], x), Vector3.Lerp(p[k+w], p[k+w+1], x), y);
        }
    }

    /// <summary>The path of a blade as one band of light. It is rounded between the pictures, so a fast cut is an arc and no polygon.</summary>
    public sealed class Ribbon
    {
        const int Keep = 9, Fine = 5, Rows = (Keep-1)*Fine+1; readonly Vector3[] a = new Vector3[Keep], b = new Vector3[Keep], v = new Vector3[Rows*2], no = new Vector3[Rows*2]; readonly Vector2[] uv = new Vector2[Rows*2]; readonly float[] age = new float[Keep]; readonly Mesh mesh; readonly Transform form; readonly MeshRenderer skin; float life; bool on;
        public Ribbon(Transform parent, Material m)
        {
            mesh = new Mesh { name = "ribbon" }; mesh.MarkDynamic(); mesh.vertices = v; mesh.normals = no; mesh.uv = uv; var t = new int[(Rows-1)*6]; for (int i = 0; i < Rows-1; i++) { int k = i*6, x = i*2; t[k] = x; t[k+1] = x+1; t[k+2] = x+2; t[k+3] = x+1; t[k+4] = x+3; t[k+5] = x+2; }
            mesh.triangles = t; mesh.bounds = new Bounds(Vector3.zero, Vector3.one*12); form = Kit.Child(parent, "ribbon"); form.gameObject.AddComponent<MeshFilter>().sharedMesh = mesh; skin = form.gameObject.AddComponent<MeshRenderer>(); skin.sharedMaterial = m; skin.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; skin.enabled = false;
        }
        /// <param name="cut">True while the blade cuts. Afterwards the band fades behind it.</param>
        public void Tick(Vector3 hilt, Vector3 tip, bool cut, float dt)
        {
            if (cut && !on) for (int i = 0; i < Keep; i++) { a[i] = hilt; b[i] = tip; age[i] = 0; } on = cut; life = cut ? 1 : Mathf.MoveTowards(life, 0, dt*6); if (skin.enabled != life > 0) skin.enabled = life > 0; if (life <= 0) return;
            for (int i = Keep-1; i > 0; i--) { a[i] = a[i-1]; b[i] = b[i-1]; age[i] = age[i-1]+dt; } a[0] = hilt; b[0] = tip; age[0] = 0; form.position = hilt; form.rotation = Quaternion.identity;
            for (int r = 0; r < Rows; r++)
            {
                int i = Mathf.Min(r/Fine, Keep-2); float t = (r-i*Fine)/(float)Fine; int x = Mathf.Max(i-1, 0), y = i+1, z = Mathf.Min(i+2, Keep-1); Vector3 g = Round(b[x], b[i], b[y], b[z], t), h = Round(a[x], a[i], a[y], a[z], t); float u = Mathf.Lerp(age[i], age[y], t)*5+(1-life);
                v[r*2] = Vector3.Lerp(h, g, .30f)-hilt; v[r*2+1] = g-hilt; no[r*2] = no[r*2+1] = Vector3.up; uv[r*2] = new Vector2(u, 0); uv[r*2+1] = new Vector2(u, 1);
            }
            mesh.vertices = v; mesh.uv = uv;
        }
        static Vector3 Round(Vector3 a, Vector3 b, Vector3 c, Vector3 d, float t) => .5f*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t*t*t);
        public void Drop() { if (mesh) Object.Destroy(mesh); }
    }
}
