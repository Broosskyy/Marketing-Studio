using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>The ground of Harrenmark as numbers (height, what grows, how much), the stand-in country without finished models, and the drawn map.</summary>
    public sealed partial class Harren
    {
        const int Grid = 1024;
        const float X0 = -640, Z0 = -200, Span = 1280;
        float[] height; byte[] grows, amount;
        /// <summary>Is there a finished table of the ground?</summary>
        public bool Surveyed => height != null;

        bool mown; float lineX, lineZ;
        /// <summary>Height, kind of growth (0 meadow, 1 wheat, 2 flowers, 3 reed, 255 nothing) and amount at a point in the metres of the country.</summary>
        public (float height, int kind, float amount) Ground(float x, float z)
        {
            if (height == null) return (HarrenPlan.Height(x, z), HarrenPlan.Distance(HarrenPlan.Way, x, z) < 3 ? 255 : 0, .6f);
            float fx = Mathf.Clamp((x-X0)/Span*(Grid-1), 0, Grid-1.001f), fz = Mathf.Clamp((z-Z0)/Span*(Grid-1), 0, Grid-1.001f);
            int ix = (int)fx, iz = (int)fz, i = iz*Grid+ix, n = Mathf.RoundToInt(fz)*Grid+Mathf.RoundToInt(fx);
            fx -= ix; fz -= iz;
            float h = Mathf.Lerp(Mathf.Lerp(height[i], height[i+1], fx), Mathf.Lerp(height[i+Grid], height[i+Grid+1], fx), fz);
            // The field of the line is mown: whoever fights there is seen down to the boots.
            if (!mown) { mown = true; Vector3 at = Has("line_field") ? At("line_field")-Origin : new Vector3(HarrenPlan.LineX, 0, HarrenPlan.LineZ); lineX = at.x; lineZ = at.z; } float lx = x-lineX, lz = z-lineZ, far = lx*lx+lz*lz; const float R = HarrenPlan.LineR;
            if (far < R*R && grows[n] != 255) return (h, 0, far < (R-6)*(R-6) ? .16f : .4f);
            return (h, grows[n], amount[n]/255f);
        }

        /// <summary>Reads the table of the ground beside the game and gives it to the meadow.</summary>
        IEnumerator Fields()
        {
            var ask = Resources.LoadAsync<TextAsset>("Data/harren_ground");
            while (!ask.isDone) yield return null;
            if (ask.asset is TextAsset t)
            {
                byte[] b = t.bytes; int n = Grid*Grid;
                if (b.Length >= n*6)
                {
                    var task = System.Threading.Tasks.Task.Run(() =>
                    {
                        var h = new float[n]; Buffer.BlockCopy(b, 0, h, 0, n*4);
                        var g = new byte[n]; Buffer.BlockCopy(b, n*4, g, 0, n);
                        var a = new byte[n]; Buffer.BlockCopy(b, n*5, a, 0, n);
                        return (h, g, a);
                    });
                    while (!task.IsCompleted) yield return null;
                    (height, grows, amount) = task.Result;
                    yield return null;
                    // The grass asks in the metres of the scene.
                    Meadow.Create(root, new Bounds(Origin+new Vector3(0, 20, 440), new Vector3(Span, 240, Span)), (x, z) => { var g = Ground(x-Origin.x, z-Origin.z); return (g.height+Origin.y, g.kind, g.kind == 255 ? 0 : g.amount); }, "harrenmark");
                }
                else Debug.LogError("Nexus: Data/harren_ground is too short");
            }
        }

        // ---------------------------------------------------------------- without finished models
        /// <summary>The country as its formula says, with a river and a simple bridge. Only there until the finished ground is.</summary>
        IEnumerator Plain()
        {
            const int Cells = 8, Side = 40; const float Size = Span/Cells;
            for (int cz = 0; cz < Cells; cz++) for (int cx = 0; cx < Cells; cx++)
            {
                var v = new Vector3[(Side+1)*(Side+1)]; var n = new Vector3[v.Length]; var uv = new Vector2[v.Length]; var c = new Color32[v.Length]; var tri = new int[Side*Side*6]; int k = 0;
                for (int j = 0; j <= Side; j++) for (int i = 0; i <= Side; i++)
                {
                    float x = X0+(cx+i/(float)Side)*Size, z = Z0+(cz+j/(float)Side)*Size; int a = j*(Side+1)+i;
                    v[a] = new Vector3(x, HarrenPlan.Height(x, z), z); n[a] = new Vector3(HarrenPlan.Height(x-1, z)-HarrenPlan.Height(x+1, z), 2, HarrenPlan.Height(x, z-1)-HarrenPlan.Height(x, z+1)).normalized; uv[a] = new Vector2(x, z); c[a] = new Color32(255, 0, 128, 0);
                    if (i < Side && j < Side) { tri[k++] = a; tri[k++] = a+Side+1; tri[k++] = a+Side+2; tri[k++] = a; tri[k++] = a+Side+2; tri[k++] = a+1; }
                }
                var m = new Mesh { name = "terrain", vertices = v, normals = n, uv = uv, colors32 = c, triangles = tri }; m.RecalculateTangents(); m.RecalculateBounds();
                var o = Kit.Child(root, "terrain_plain").gameObject; o.AddComponent<MeshFilter>().sharedMesh = m; o.AddComponent<MeshRenderer>().sharedMaterial = Kit.Mat("meadow"); o.AddComponent<MeshCollider>().sharedMesh = m;
                yield return null;
            }
            var w = GameObject.CreatePrimitive(PrimitiveType.Quad); Destroy(w.GetComponent<Collider>()); w.name = "river"; w.transform.SetParent(root, false); w.transform.localPosition = new Vector3(0, 0, 300); w.transform.localRotation = Quaternion.Euler(90, 0, 0); w.transform.localScale = Vector3.one*1500; w.GetComponent<MeshRenderer>().sharedMaterial = Kit.Mat("water");
            var f = new Forge(); Vector3 p0 = World.At("hm_bridge_a")-Origin, p1 = World.At("hm_bridge_b")-Origin; var turn = Quaternion.LookRotation(Kit.Flat(p1-p0));
            for (int i = 0; i < 12; i++) { float s = (i+.5f)/12; Vector3 p = Vector3.Lerp(p0, p1, s)+Vector3.up*(Mathf.Sin(s*Mathf.PI)*1.6f-.4f); f.Random = i*.37f%1; f.At(p, turn).Solid(Forge.Block(new Vector3(2.6f, .5f, 1.75f)), .06f); foreach (int e in new[] { -1, 1 }) f.At(p+turn*Vector3.right*2.4f*e+Vector3.up*.9f, turn).Solid(Forge.Block(new Vector3(.25f, .5f, 1.72f)), .05f); }
            for (int k = 0; k < 3; k++) { var ring = new System.Collections.Generic.List<float>(); for (int i = 0; i < 24; i++) { float turned = i*Mathf.PI/12, x = 48+Mathf.Sin(turned)*(14+9*k), z = 332+Mathf.Cos(turned)*(12+8*k); ring.Add(x); ring.Add(HarrenPlan.Height(x, z)); ring.Add(z); } Add("walk_plain_"+k, "walk", true, 1.5f, ring.ToArray()); }
            var b = f.Make("bridge_plain", root, Kit.Mat("limestone")); b.gameObject.AddComponent<MeshCollider>();
        }

        // ---------------------------------------------------------------- the map
        Texture2D drawn;
        /// <summary>Middle and half width of the drawn map in the scene.</summary>
        public static Vector2 MapC => new Vector2(Origin.x+30, Origin.z+300);
        public const float MapR = 520;
        /// <summary>The country as somebody would draw it with ink and three colours. Made once, when the map is opened for the first time.</summary>
        public Texture2D Map()
        {
            if (drawn) return drawn;
            const int N = 512; var px = new Color32[N*N]; var h = new float[N*N];
            Color paper = new Color(.86f, .79f, .64f), ink = new Color(.30f, .22f, .15f), water = new Color(.50f, .63f, .64f), wheat = new Color(.86f, .69f, .38f), wood = new Color(.55f, .60f, .42f), road = new Color(.97f, .92f, .80f);
            Vector2 At(int i, int j) => new Vector2(30+(i/(N-1f)*2-1)*MapR, 300+(j/(N-1f)*2-1)*MapR);
            for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) { var q = At(i, j); h[j*N+i] = Ground(q.x, q.y).height; }
            var roads = new List<World.PathDef>(); foreach (var p in World.Paths(HarrenPlan.Prefix+"road")) roads.Add(p);
            var near = new float[N*N]; for (int i = 0; i < near.Length; i++) near[i] = 99;
            void Draw(Vector3[] line, bool closed) { for (int k = 0; k+1 < line.Length; k++) { Vector3 a = line[k]-Origin, b = line[k+1]-Origin; int n = Mathf.CeilToInt(Kit.Flat(b-a).magnitude); for (int s = 0; s <= n; s++) { Vector3 p = Vector3.Lerp(a, b, s/(float)Mathf.Max(1, n)); int ci = Mathf.RoundToInt(((p.x-30)/MapR+1)*.5f*(N-1)), cj = Mathf.RoundToInt(((p.z-300)/MapR+1)*.5f*(N-1)); for (int y = -3; y <= 3; y++) for (int x = -3; x <= 3; x++) { int u = ci+x, w = cj+y; if (u < 0 || w < 0 || u >= N || w >= N) continue; float d = Mathf.Sqrt(x*x+y*y); if (d < near[w*N+u]) near[w*N+u] = d; } } } }
            foreach (var r in roads) Draw(r.P, r.closed);
            if (roads.Count == 0) foreach (var line in new[] { HarrenPlan.Way, HarrenPlan.Up }) { var l = new Vector3[line.Length/2]; for (int k = 0; k < l.Length; k++) l[k] = Out(line[k*2], 0, line[k*2+1]); Draw(l, false); }
            for (int j = 0; j < N; j++) for (int i = 0; i < N; i++)
            {
                var q = At(i, j); int a = j*N+i; var g = Ground(q.x, q.y); float y = h[a], dx = h[j*N+Mathf.Min(N-1, i+1)]-h[j*N+Mathf.Max(0, i-1)], dz = h[Mathf.Min(N-1, j+1)*N+i]-h[Mathf.Max(0, j-1)*N+i];
                float grain = Mathf.PerlinNoise(i*.11f, j*.11f)*.05f+Mathf.PerlinNoise(i*.5f+9, j*.5f)*.03f; Color c = paper*(.95f+grain);
                if (y < .15f) { c = Color.Lerp(water, paper, .15f)*(.96f+grain); if (y > -.9f) c = Color.Lerp(c, ink, .55f); else if (Mathf.Sin(q.y*.55f+Mathf.Sin(q.x*.12f)*2) > .93f) c = Color.Lerp(c, ink, .18f); }
                else
                {
                    if (g.kind == 1) c = Color.Lerp(c, wheat, .6f); else if (g.kind == 0 && g.amount > .5f) c = Color.Lerp(c, wood, .18f); else if (g.kind == 3) c = Color.Lerp(c, wood, .45f);
                    // Hills as hatching: strokes on the side away from the light, closer where it is steeper.
                    float slope = Mathf.Sqrt(dx*dx+dz*dz)/(4*MapR/N), side = Mathf.Clamp01((dx*.7f-dz*.7f)/(Mathf.Abs(dx)+Mathf.Abs(dz)+.001f)*.5f+.5f);
                    float stroke = Mathf.Sin((q.x-q.y)*1.1f+Mathf.PerlinNoise(i*.06f, j*.06f)*5); if (slope > .16f && stroke > 1-slope*1.1f*side) c = Color.Lerp(c, ink, Mathf.Clamp01(slope*.9f)*.7f); c = Color.Lerp(c, ink, Mathf.Clamp01(slope-.25f)*.25f*side);
                    float line = Mathf.Abs(Mathf.Repeat(y, 10)-5); if (line > 4.75f) c = Color.Lerp(c, ink, .10f);
                }
                float d = near[a]; if (d < 1.6f) c = Color.Lerp(road, c, Mathf.Clamp01(d-.8f)); else if (d < 2.6f) c = Color.Lerp(c, ink, .6f*(1-Mathf.Abs(d-2.1f)*2));
                float edge = Mathf.Min(Mathf.Min(i, N-1-i), Mathf.Min(j, N-1-j))+Mathf.PerlinNoise(i*.05f, j*.05f)*16; c = Color.Lerp(ink*.8f, c, Mathf.Clamp01(edge/22)); c.a = 1; px[a] = c;
            }
            drawn = new Texture2D(N, N, TextureFormat.RGBA32, false) { name = "harren_map", wrapMode = TextureWrapMode.Clamp }; drawn.SetPixels32(px); drawn.Apply(false, true);
            return drawn;
        }
    }
}
