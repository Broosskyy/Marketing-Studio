#if !NEXUS_SIM
using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using Nexus.Net;
using Unity.Collections;
using UnityEngine;
using UnityEngine.Rendering;

namespace Nexus
{
    /// <summary>
    /// Shows a MatterWorld: one mesh and one collider per chunk, falling parts, heaps. The rules know nothing of it. Ground, meshes and colliders are
    /// worked out on other threads, the main thread only copies and uploads, a few milliseconds per frame at most.
    /// </summary>
    [DefaultExecutionOrder(30)]
    public sealed class MatterStage : MonoBehaviour
    {
        public static readonly List<MatterStage> All = new List<MatterStage>();
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Forget() => All.Clear();

        public MatterWorld World { get; private set; }
        public Transform Root { get; private set; }
        /// <summary>Which chunks have to be there. Everything when null.</summary>
        public Func<int, int, int, bool> Wanted;
        /// <summary>Everything on the main thread in the frame it is needed, for comparison and for the browser.</summary>
        public bool AtOnce;
        /// <summary>Milliseconds of the main thread per frame.</summary>
        public float Budget = 2;
        public int Waiting { get { int n = make.Count+making.Count+jobs.Count; if (World != null) foreach (long k in World.Grid.Dirty) { MatterGrid.Unkey(k, out int x, out int y, out int z); if ((Wanted == null || Wanted(x, y, z)) && (Wanted == null || Whole(x, y, z))) n++; } return n; } }
        public int Chunks => tiles.Count;
        /// <summary>Sums since the last Clear, for the measurements.</summary>
        public struct Times { public int Chunks, Corners, Triangles; public double Make, Copy, Mesh, Upload, Bake, Assign; public long Bytes; }
        public Times Spent; public void ClearTimes() => Spent = default;

        sealed class Tile { public GameObject Go; public MeshFilter F; public MeshCollider C; public MeshRenderer R; public Mesh M; public bool Busy, Again; }
        sealed class Job
        {
            public long Key; public byte[] Id = new byte[MatterGrid.Padded], Fill = new byte[MatterGrid.Padded]; public MatterMesh Out = new MatterMesh(); public Task Work; public Tile To; public int Step; public double Took;
        }
        readonly Dictionary<long, Tile> tiles = new Dictionary<long, Tile>();
        readonly List<long> dirty = new List<long>(), later = new List<long>();
        readonly Queue<(int x, int y, int z)> make = new Queue<(int, int, int)>();
        readonly List<(Task<MatterGrid.Chunk> t, System.Diagnostics.Stopwatch w)> making = new List<(Task<MatterGrid.Chunk>, System.Diagnostics.Stopwatch)>();
        readonly List<Job> jobs = new List<Job>(); readonly Stack<Job> spare = new Stack<Job>();
        readonly HashSet<long> asked = new HashSet<long>(); Material mat; bool cubes;
        static readonly System.Diagnostics.Stopwatch clock = System.Diagnostics.Stopwatch.StartNew();
        static double Ms => clock.Elapsed.TotalMilliseconds;
        /// <summary>Chunks in work at the same time. Each needs two frames, so this decides how fast a realm appears.</summary>
        public static readonly int Hands = Math.Max(2, Math.Min(8, Environment.ProcessorCount-2));
        /// <summary>The same for baking and for the collider, otherwise the main thread bakes everything a second time.</summary>
        const MeshColliderCookingOptions Cook = MeshColliderCookingOptions.UseFastMidphase | MeshColliderCookingOptions.CookForFasterSimulation;
        static readonly VertexAttributeDescriptor[] layout = { new VertexAttributeDescriptor(VertexAttribute.Position), new VertexAttributeDescriptor(VertexAttribute.Normal), new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4), new VertexAttributeDescriptor(VertexAttribute.TexCoord0, VertexAttributeFormat.Float32, 2) };
        const MeshUpdateFlags Quiet = MeshUpdateFlags.DontValidateIndices | MeshUpdateFlags.DontNotifyMeshUsers | MeshUpdateFlags.DontRecalculateBounds | MeshUpdateFlags.DontResetBoneBounds;

        public static MatterStage Create(string name, Transform parent, Vector3 at, MatterWorld w)
        {
            var s = Kit.Child(parent, name).gameObject.AddComponent<MatterStage>(); s.World = w; s.cubes = w.Cubes; s.Root = s.transform; s.Root.position = at;
            // One moving body for all colliders: a realm that turns under the hero is then one actor for the physics and not hundreds.
            var b = s.gameObject.AddComponent<Rigidbody>(); b.isKinematic = true; b.useGravity = false; b.interpolation = RigidbodyInterpolation.None;
            s.mat = Dress(w.Cubes);
            #if UNITY_WEBGL && !UNITY_EDITOR
            s.AtOnce = true;
            #endif
            foreach (var c in w.Grid.Chunks) w.Grid.Dirty.Add(MatterGrid.Key(c.X, c.Y, c.Z));                 // a grid that was in use before may have been asked for its news already
            w.Blocked = s.Stands; w.Done += s.Show; All.Add(s); return s;
        }
        /// <summary>The material of blocks or of smooth ground, that one with the ground textures of the city.</summary>
        public static Material Dress(bool blocks)
        {
            var m = new Material(Kit.Sh(blocks ? "Voxel" : "Matter")) { name = "matter", enableInstancing = true }; if (blocks) return m;
            foreach (var (to, from) in new[] { ("_Grass", "grass"), ("_Earth", "dirt"), ("_Rock", "rock"), ("_Brick", "brick"), ("_Wood", "wood") }) { m.SetTexture(to+"A", Kit.Tex(from+"_A")); m.SetTexture(to+"N", Kit.Tex(from+"_N")); } return m;
        }
        /// <summary>Colour of single lumps: blocks as painted, broken natural ground as on smooth ground.</summary>
        static Color32 Paint(MatterDef d, bool blocks, float shade) { bool wild = !blocks && d.WildR >= 0; byte B(float c) => (byte)Mathf.Clamp(c*255*shade, 0, 255); return new Color32(B(wild ? d.WildR : d.R), B(wild ? d.WildG : d.G), B(wild ? d.WildB : d.B), d.Glow > 60 ? d.Glow : (byte)0); }

        // Debris in the colour of the matter. The chips of Fx have one fixed material.
        ParticleSystem crumbs; static Mesh crumb;
        void Crumbs(Vector3 at, Vector3 dir, byte m, int n, float speed, float size, float wide)
        {
            if (!crumbs)
            {
                if (!crumb) { var box = GameObject.CreatePrimitive(PrimitiveType.Cube); crumb = Instantiate(box.GetComponent<MeshFilter>().sharedMesh); DestroyImmediate(box); crumb.name = "crumb"; var uv = new Vector2[crumb.vertexCount]; for (int i = 0; i < uv.Length; i++) uv[i] = new Vector2(0, 1); crumb.SetUVs(0, uv); }
                var g = Kit.Child(transform.parent, "crumbs").gameObject; g.SetActive(false); crumbs = g.AddComponent<ParticleSystem>(); var a = crumbs.main; a.playOnAwake = false; a.loop = true; a.maxParticles = 500; a.simulationSpace = ParticleSystemSimulationSpace.World; a.startRotation3D = true; a.gravityModifier = 1.2f*World.Laws.Gravity; a.startSpeed = 0;
                var e = crumbs.emission; e.enabled = false; var o = crumbs.shape; o.enabled = false; var z = crumbs.sizeOverLifetime; z.enabled = true; z.size = new ParticleSystem.MinMaxCurve(1, new AnimationCurve(new Keyframe(0, 1), new Keyframe(.75f, .9f), new Keyframe(1, 0))); var t = crumbs.rotationOverLifetime; t.enabled = true; t.separateAxes = true; t.x = new ParticleSystem.MinMaxCurve(-5, 5); t.y = new ParticleSystem.MinMaxCurve(-5, 5); t.z = new ParticleSystem.MinMaxCurve(-5, 5);
                var r = g.GetComponent<ParticleSystemRenderer>(); r.renderMode = ParticleSystemRenderMode.Mesh; r.mesh = crumb; r.alignment = ParticleSystemRenderSpace.World; r.enableGPUInstancing = false; r.applyActiveColorSpace = false; r.lightProbeUsage = LightProbeUsage.BlendProbes; r.sharedMaterial = mat;   // the shader makes colours linear itself
                r.shadowCastingMode = ShadowCastingMode.On; g.SetActive(true); crumbs.Play();
            }
            var d = Matters.Get(m); for (int i = 0; i < n; i++) crumbs.Emit(new ParticleSystem.EmitParams { position = at+UnityEngine.Random.insideUnitSphere*wide, velocity = (dir.normalized+UnityEngine.Random.insideUnitSphere*.8f)*speed*Kit.R(.4f, 1), startSize = size*Kit.R(.35f, 1), startLifetime = Kit.R(.8f, 1.7f), rotation3D = UnityEngine.Random.rotation.eulerAngles, startColor = Paint(d, cubes, Kit.R(.7f, 1.05f)) }, 1);
        }
        void OnDestroy() { All.Remove(this); if (crumbs) Destroy(crumbs.gameObject); foreach (var j in jobs) try { j.Work?.Wait(); } catch (AggregateException e) { Debug.LogException(e); } foreach (var t in tiles.Values) if (t.M) Destroy(t.M); foreach (var p in piles.Values) if (p) Destroy(p.gameObject); if (mat) Destroy(mat); if (World != null) World.Done -= Show; }

        // ---- places
        public V3 In(Vector3 p) { var q = Root.InverseTransformPoint(p); return new V3(q.x, q.y, q.z); }
        public Vector3 Out(V3 p) => Root.TransformPoint(new Vector3(p.X, p.Y, p.Z));
        public Vector3 Out(float x, float y, float z) => Root.TransformPoint(new Vector3(x, y, z));
        /// <summary>The matter around a place in the picture, null where the ground is fixed.</summary>
        public static MatterStage At(Vector3 p)
        {
            foreach (var s in All) { if (!s.isActiveAndEnabled) continue; var q = s.Root.InverseTransformPoint(p); if (s.World.Grid.Inside(Mathf.FloorToInt(q.x), Mathf.FloorToInt(q.y), Mathf.FloorToInt(q.z))) return s; }
            return null;
        }
        bool Stands(int x, int y, int z) => Root && Physics.CheckBox(Out(x+.5f, y+.5f, z+.5f), Vector3.one*.42f, Root.rotation, 1 << L.Hero | 1 << L.Foe | 1 << L.Vehicle, QueryTriggerInteraction.Ignore);

        // ---- chunks
        /// <summary>Asks for all chunks that touch a ball, the nearest first.</summary>
        public void Load(V3 c, float r)
        {
            var g = World.Grid; var l = new List<(float d, int x, int y, int z)>(); int R = Mathf.CeilToInt(r/16)+1, bx = Mathf.FloorToInt(c.X/16), by = Mathf.FloorToInt(c.Y/16), bz = Mathf.FloorToInt(c.Z/16);
            for (int y = by-R; y <= by+R; y++) for (int z = bz-R; z <= bz+R; z++) for (int x = bx-R; x <= bx+R; x++)
            {
                if (!g.InChunk(x, y, z) || g.Has(x, y, z) || asked.Contains(MatterGrid.Key(x, y, z)) || Wanted != null && !Wanted(x, y, z)) continue;
                float dx = x*16+8-c.X, dy = y*16+8-c.Y, dz = z*16+8-c.Z, d = dx*dx+dy*dy+dz*dz; if (d < (r+14)*(r+14)) l.Add((d, x, y, z));
            }
            l.Sort((a, b) => a.d.CompareTo(b.d)); foreach (var q in l) { make.Enqueue((q.x, q.y, q.z)); asked.Add(MatterGrid.Key(q.x, q.y, q.z)); }
        }
        /// <summary>All neighbours are known, so the border can be drawn once and for good.</summary>
        bool Whole(int x, int y, int z) { var g = World.Grid; for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) for (int c = -1; c <= 1; c++) if (!g.Has(x+a, y+b, z+c) && g.InChunk(x+a, y+b, z+c)) return false; return true; }
        void Round(int x, int y, int z) { var g = World.Grid; for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) for (int c = -1; c <= 1; c++) if (!g.Has(x+a, y+b, z+c) && g.InChunk(x+a, y+b, z+c) && asked.Add(MatterGrid.Key(x+a, y+b, z+c))) make.Enqueue((x+a, y+b, z+c)); }
        /// <summary>Is everything around a place there, with colliders?</summary>
        public bool Ready(V3 c, float r)
        {
            // Only what is near counts. The rest of a small realm goes on being made after the arrival.
            foreach (long k in World.Grid.Dirty) { MatterGrid.Unkey(k, out int x, out int y, out int z); if (Near(x, y, z, c, r)) return false; }
            foreach (var j in jobs) { MatterGrid.Unkey(j.Key, out int x, out int y, out int z); if (Near(x, y, z, c, r)) return false; }
            int R = Mathf.CeilToInt(r/16)+1, bx = Mathf.FloorToInt(c.X/16), by = Mathf.FloorToInt(c.Y/16), bz = Mathf.FloorToInt(c.Z/16);
            for (int y = by-R; y <= by+R; y++) for (int z = bz-R; z <= bz+R; z++) for (int x = bx-R; x <= bx+R; x++) if (Near(x, y, z, c, r) && World.Grid.InChunk(x, y, z) && !World.Grid.Has(x, y, z)) return false;
            return true;
        }
        static bool Near(int x, int y, int z, V3 c, float r) { float dx = x*16+8-c.X, dy = y*16+8-c.Y, dz = z*16+8-c.Z; return dx*dx+dy*dy+dz*dz < (r+14)*(r+14); }

        /// <summary>Works everything off now, whatever it costs.</summary>
        public void Finish() { bool was = AtOnce; float b = Budget; AtOnce = true; Budget = 1e9f; while (making.Count > 0) { foreach (var q in making) q.t.Wait(); Made_(1e9); } foreach (var j in jobs) j.Work?.Wait(); for (int i = 0; i < 4; i++) { foreach (var j in jobs) j.Work?.Wait(); Collect(1e9); } Work(); AtOnce = was; Budget = b; }

        void Update() { if (World == null) return; Work(); Parts(); if (Time.frameCount%6 == 0) Heaps(); }

        void Work()
        {
            double end = Ms+Budget; Made_(end); Collect(end);
            while (make.Count > 0 && (AtOnce ? Ms < end : making.Count < Hands))
            {
                var (x, y, z) = make.Dequeue(); asked.Remove(MatterGrid.Key(x, y, z)); if (World.Grid.Has(x, y, z) || Wanted != null && !Wanted(x, y, z)) continue; var g = World.Grid.Ground;
                if (AtOnce) { double t = Ms; World.Grid.Get(x, y, z); Spent.Make += Ms-t; continue; }
                var w = System.Diagnostics.Stopwatch.StartNew(); making.Add((Task.Run(() => { var c = new MatterGrid.Chunk(x, y, z); w.Restart(); g.Fill(x, y, z, c.Id, c.Fill); w.Stop(); return c; }), w));
            }
            // A chunk is drawn once all its neighbours are known, otherwise its border would be drawn twice. Without a limit the missing ones are asked for
            // behind all others, so a small realm comes in as a whole and the main thread never makes ground itself.
            var d = World.Grid.Dirty; if (d.Count == 0) return;
            dirty.Clear(); dirty.AddRange(d);
            foreach (long k in dirty)
            {
                MatterGrid.Unkey(k, out int x, out int y, out int z); if (Wanted != null && !Wanted(x, y, z)) continue; if (!Whole(x, y, z)) { if (Wanted == null) Round(x, y, z); if (!AtOnce || Wanted != null) continue; }
                if (tiles.TryGetValue(k, out var tile) && tile.Busy) continue;                         // comes again when the running one is done
                if (!AtOnce && jobs.Count >= Hands || Ms > end) break;
                d.Remove(k); var j = spare.Count > 0 ? spare.Pop() : new Job(); j.Key = k; double t = Ms; World.Grid.Padding(x, y, z, j.Id, j.Fill); Spent.Copy += Ms-t;
                if (Same(j.Id) && (cubes || j.Id[0] == 0 || Array.TrueForAll(j.Fill, f => f >= 128))) { spare.Push(j); if (tile != null) Hide(tile); continue; }           // all air or all rock
                if (tile == null) tiles[k] = tile = new Tile(); tile.Busy = true; j.To = tile; j.Step = 0;
                if (AtOnce) { Draw(j); Upload(j); double q = Ms; if (j.Out.Indices > 0) Physics.BakeMesh(tile.M.GetInstanceID(), false, Cook); Spent.Bake += Ms-q; Assign(j); }
                else { j.Work = Task.Run(() => Draw(j)); jobs.Add(j); }
            }
            dirty.Clear();
        }
        static bool Same(byte[] id) { byte a = id[0]; if (a != 0) { foreach (byte b in id) if (b == 0) return false; return true; } foreach (byte b in id) if (b != 0) return false; return true; }

        void Made_(double end) { for (int i = 0; i < making.Count && Ms < end; i++) { if (!making[i].t.IsCompleted) continue; var c = making[i].t.Result; Spent.Make += making[i].w.Elapsed.TotalMilliseconds; if (!World.Grid.Has(c.X, c.Y, c.Z)) World.Grid.Adopt(c); making.RemoveAt(i--); } }
        void Draw(Job j) { double t = Ms; MatterGrid.Unkey(j.Key, out int x, out int y, out int z); if (cubes) j.Out.Blocks(j.Id, x*16, y*16, z*16, true); else j.Out.Smooth(j.Id, j.Fill, x*16, y*16, z*16, true); j.Took = Ms-t; if (AtOnce) { Spent.Mesh += j.Took; j.Took = 0; } }

        void Collect(double end)
        {
            for (int i = 0; i < jobs.Count; i++)
            {
                var j = jobs[i]; if (!j.Work.IsCompleted) continue; if (j.Work.IsFaulted) Debug.LogException(j.Work.Exception); if (Ms > end) return;
                if (j.Step == 0) { Spent.Mesh += j.Took; Upload(j); if (j.Out.Indices == 0) { Assign(j); jobs.RemoveAt(i--); continue; } j.Step = 1; int id = j.To.M.GetInstanceID(); j.Work = Task.Run(() => { double t = Ms; Physics.BakeMesh(id, false, Cook); j.Took = Ms-t; }); }
                else { Spent.Bake += j.Took; Assign(j); jobs.RemoveAt(i--); }
            }
        }

        void Upload(Job j)
        {
            double t = Ms; var o = j.Out; var tile = j.To; Spent.Chunks++; Spent.Corners += o.Count; Spent.Triangles += o.Indices/3;
            if (o.Indices > 0)
            {
                if (!tile.M) { tile.M = new Mesh { name = "chunk", indexFormat = IndexFormat.UInt32 }; tile.M.MarkDynamic(); }
                var m = tile.M; m.SetVertexBufferParams(o.Count, layout); m.SetVertexBufferData(o.Corners, 0, 0, o.Count, 0, Quiet); m.SetIndexBufferParams(o.Indices, IndexFormat.UInt32); m.SetIndexBufferData(o.Index, 0, 0, o.Indices, Quiet); m.subMeshCount = 1; m.SetSubMesh(0, new SubMeshDescriptor(0, o.Indices), Quiet); m.bounds = new Bounds(Vector3.one*8, Vector3.one*18);
                if (!tile.Go)
                {
                    MatterGrid.Unkey(j.Key, out int x, out int y, out int z); tile.Go = new GameObject("chunk") { layer = L.World }; var tr = tile.Go.transform; tr.SetParent(Root, false); tr.localPosition = new Vector3(x*16, y*16, z*16);
                    tile.F = tile.Go.AddComponent<MeshFilter>(); tile.R = tile.Go.AddComponent<MeshRenderer>(); tile.R.sharedMaterial = mat; tile.C = tile.Go.AddComponent<MeshCollider>(); tile.C.cookingOptions = Cook;
                }
                tile.F.sharedMesh = m; tile.R.enabled = true;
            }
            Spent.Upload += Ms-t;
        }
        void Assign(Job j)
        {
            double t = Ms; var tile = j.To; if (j.Out.Indices == 0) Hide(tile); else { tile.C.sharedMesh = null; tile.C.sharedMesh = tile.M; tile.C.enabled = true; } Spent.Assign += Ms-t; tile.Busy = false; j.To = null; spare.Push(j);
        }
        static void Hide(Tile t) { if (!t.Go) return; t.R.enabled = false; t.C.sharedMesh = null; t.C.enabled = false; }
        /// <summary>Bytes of all meshes on the graphics card, and the same again for the physics as a rough guide.</summary>
        public (long mesh, int corners, int triangles, int shown) Weight() { long b = 0; int c = 0, t = 0, n = 0; foreach (var q in tiles.Values) if (q.M && q.R.enabled) { int v = q.M.vertexCount, i = (int)q.M.GetIndexCount(0); b += v*36L+i*4L; c += v; t += i/3; n++; } return (b, c, t, n); }

        /// <summary>Lets go of chunks that are no longer wanted. Their changes stay in the grid.</summary>
        public int Trim(int most = 8)
        {
            if (Wanted == null) return 0; int n = 0; later.Clear(); foreach (var c in World.Grid.Chunks) if (!Wanted(c.X, c.Y, c.Z)) { bool edge = false; for (int a = -1; a <= 1 && !edge; a++) for (int b = -1; b <= 1 && !edge; b++) for (int d = -1; d <= 1; d++) if (Wanted(c.X+a, c.Y+b, c.Z+d)) { edge = true; break; } if (!edge) later.Add(MatterGrid.Key(c.X, c.Y, c.Z)); }
            foreach (long k in later) { if (n >= most) break; if (tiles.TryGetValue(k, out var t)) { if (t.Busy) continue; if (t.M) Destroy(t.M); if (t.Go) Destroy(t.Go); tiles.Remove(k); } MatterGrid.Unkey(k, out int x, out int y, out int z); World.Grid.Drop(x, y, z); n++; }
            return n;
        }

        // ---------------------------------------------------------------- what is seen of a change
        static Color Tint(byte m, float glow = 0) { var d = Matters.Get(m); var c = new Color(d.R, d.G, d.B)*(1.15f+d.Glow/255f*glow); c.a = 1; return c; }
        sealed class Part { public Transform T; public Vector3 From, Down; public float G, Fall, Age, Size; public Quaternion Tilt; public byte M; }
        readonly List<Part> parts = new List<Part>(); readonly Dictionary<int, Transform> piles = new Dictionary<int, Transform>(); readonly HashSet<int> seen = new HashSet<int>(); readonly List<int> old = new List<int>();

        void Show(MatterAnswer a)
        {
            if (!isActiveAndEnabled) return;
            int n = a.Broken.Count; Vector3 at = Out(a.At);
            if (n > 0 && a.Do != MatterDo.Turn)
            {
                int step = Mathf.Max(1, n/12);
                for (int i = 0; i < n; i += step) { var c = a.Broken[i]; Vector3 p = Out(c.X+.5f, c.Y+.5f, c.Z+.5f), d = (p-at).normalized+Up(p); var w = Matters.Get(c.Matter).Breaks; if (w == BreakWay.Flow) Fx.Emit(Puff.Glow, p, d, .7f, 5, 6, .22f, 1.4f, Tint(c.Matter, 2), .4f); else Crumbs(p, d, c.Matter, w == BreakWay.Shatter ? 9 : 5, 6, w == BreakWay.Splinter ? .14f : .26f, .4f); if (i%(step*2) == 0) Fx.Emit(Puff.Dust, p, d, .8f, 3, 2.4f, 1.1f, 1.3f, new Color(.74f, .68f, .6f, .45f), .5f); }
                Cam.Quake(at, Mathf.Min(.5f, .06f+n*.004f), 30);
            }
            else if (n > 0) for (int i = 0; i < n; i += Mathf.Max(1, n/10)) { var c = a.Broken[i]; Fx.Emit(Puff.Glow, Out(c.X+.5f, c.Y+.5f, c.Z+.5f), Up(at), .6f, 4, 1.6f, .3f, .9f, Tint(World.Grid.Id(c.X, c.Y, c.Z), 3), .5f); }
            foreach (var f in a.Fallen) Drop(f);
        }
        Vector3 Up(Vector3 p) { var d = World.Laws.DownAt(In(p)); return d.Sqr < .1f ? Vector3.up : -Root.TransformDirection(new Vector3(d.X, d.Y, d.Z)); }

        /// <summary>A mesh of loose cells around their middle.</summary>
        Transform Lump(List<MatterCell> cells, out Vector3 mid)
        {
            int x0 = int.MaxValue, y0 = x0, z0 = x0, x1 = int.MinValue, y1 = x1, z1 = x1; foreach (var c in cells) { x0 = Math.Min(x0, c.X); y0 = Math.Min(y0, c.Y); z0 = Math.Min(z0, c.Z); x1 = Math.Max(x1, c.X); y1 = Math.Max(y1, c.Y); z1 = Math.Max(z1, c.Z); }
            mid = new Vector3((x0+x1+1)*.5f, (y0+y1+1)*.5f, (z0+z1+1)*.5f); var t = Kit.Child(Root, "part"); t.localPosition = mid; var g = new MatterGrid(new Nothing(x0, y0, z0, x1, y1, z1)); foreach (var c in cells) g.Set(c.X, c.Y, c.Z, c.Matter, cubes ? 255 : c.Fill);
            var j = spare.Count > 0 ? spare.Pop() : new Job();
            foreach (long k in new List<long>(g.Dirty)) { MatterGrid.Unkey(k, out int x, out int y, out int z); g.Padding(x, y, z, j.Id, j.Fill); if (cubes) j.Out.Blocks(j.Id, x*16, y*16, z*16, true); else j.Out.Smooth(j.Id, j.Fill, x*16, y*16, z*16, true); if (j.Out.Indices == 0) continue; var o = j.Out; var m = new Mesh { name = "part", indexFormat = IndexFormat.UInt32 }; m.SetVertexBufferParams(o.Count, layout); m.SetVertexBufferData(o.Corners, 0, 0, o.Count); m.SetIndexBufferParams(o.Indices, IndexFormat.UInt32); m.SetIndexBufferData(o.Index, 0, 0, o.Indices); m.SetSubMesh(0, new SubMeshDescriptor(0, o.Indices)); m.RecalculateBounds(); var q = Kit.Child(t, "piece", new Vector3(x*16, y*16, z*16)-mid); q.gameObject.AddComponent<MeshFilter>().sharedMesh = m; q.gameObject.AddComponent<MeshRenderer>().sharedMaterial = mat; }
            spare.Push(j); return t;
        }
        sealed class Nothing : IGround { readonly (int, int, int) a, b; public Nothing(int x0, int y0, int z0, int x1, int y1, int z1) { a = ((x0-1) >> 4, (y0-1) >> 4, (z0-1) >> 4); b = (((x1+1) >> 4)+1, ((y1+1) >> 4)+1, ((z1+1) >> 4)+1); } public string Id => "nothing"; public int Version => 1; public (int x, int y, int z) Low => a; public (int x, int y, int z) High => b; public void Fill(int cx, int cy, int cz, byte[] id, byte[] fill) { } }

        void Drop(LoosePart f)
        {
            var t = Lump(f.Cells, out var mid); var d = World.Laws.DownAt(new V3(mid.x, mid.y, mid.z)); var down = new Vector3(d.X, d.Y, d.Z); var r = new System.Random(f.Heap);
            parts.Add(new Part { T = t, From = mid, Down = down, Fall = f.Drop+.3f, G = f.Seconds > 0 ? 2*f.Drop/(f.Seconds*f.Seconds) : 9.81f*World.Laws.Gravity, Size = Mathf.Pow(f.Cells.Count, .33f), Tilt = Quaternion.Euler(r.Next(-14, 14), r.Next(-8, 8), r.Next(-14, 14)), M = f.Cells[0].Matter }); Sfx.Play("boom_big", t.position, .4f, .7f);
        }
        void Parts()
        {
            for (int i = parts.Count-1; i >= 0; i--)
            {
                var p = parts[i]; p.Age += Time.deltaTime; float way = .5f*p.G*p.Age*p.Age; p.T.localPosition = p.From+p.Down*Mathf.Min(way, p.Fall); p.T.localRotation = Quaternion.Slerp(Quaternion.identity, p.Tilt, way/Mathf.Max(1, p.Fall)); if (way < p.Fall) continue;
                Vector3 at = p.T.position, up = Up(at); Crumbs(at, up, p.M, 40, 6+p.Size, .42f, p.Size*.5f); Fx.Emit(Puff.Dust, at, up, 1, 22, 4+p.Size, 1.8f, 2, new Color(.74f, .68f, .6f, .5f), p.Size*.6f); Sfx.Play("land_heavy", at, .9f, .8f); Cam.Quake(at, Mathf.Min(.7f, .15f+p.Size*.08f), 45);
                foreach (var f in p.T.GetComponentsInChildren<MeshFilter>()) Destroy(f.sharedMesh); Destroy(p.T.gameObject); parts.RemoveAt(i);
            }
        }

        // ---- heaps
        static readonly Dictionary<(byte, int, bool), Mesh> pileMesh = new Dictionary<(byte, int, bool), Mesh>();
        void Heaps()
        {
            seen.Clear();
            foreach (var h in World.Heaps)
            {
                if (h.From > World.Now) continue; seen.Add(h.Id); var mid = new V3(h.X+.5f, h.Y+.5f, h.Z+.5f); var d = World.Laws.DownAt(mid); var up = d.Sqr < .1f ? Vector3.up : -new Vector3(d.X, d.Y, d.Z); var lies = new Vector3(mid.X, mid.Y, mid.Z)-up*.45f;
                if (piles.TryGetValue(h.Id, out var t) && t) { if (t.localPosition != lies) t.localPosition = lies; continue; } int size = Mathf.Clamp((int)Math.Log(1+h.Of.Total/400000.0, 2), 0, 6);
                t = Kit.Child(Root, "heap", lies); t.localRotation = Quaternion.FromToRotation(Vector3.up, up)*Quaternion.Euler(0, h.Id*77, 0); t.gameObject.AddComponent<MeshFilter>().sharedMesh = PileOf(h.Of.Most, size, cubes); var r = t.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = mat; piles[h.Id] = t;
            }
            old.Clear(); foreach (var p in piles) if (!seen.Contains(p.Key)) old.Add(p.Key); foreach (int k in old) { if (piles[k]) Destroy(piles[k].gameObject); piles.Remove(k); }
        }
        /// <summary>Some rough lumps in the colour of the matter, more of them the larger the heap is.</summary>
        static Mesh PileOf(byte m, int size, bool blocks)
        {
            if (pileMesh.TryGetValue((m, size, blocks), out var done) && done) return done; var r = new System.Random(m*31+size); var v = new List<Vector3>(); var n = new List<Vector3>(); var c = new List<Color32>(); var uv = new List<Vector2>(); var ix = new List<int>(); var def = Matters.Get(m); float F(float a, float b) => a+(float)r.NextDouble()*(b-a);
            int count = 4+size*3; float wide = .25f+size*.17f;
            for (int k = 0; k < count; k++)
            {
                float e = F(.16f, .34f)*(1-.4f*k/count), a = F(0, 6.28f), q = Mathf.Sqrt(F(0, 1))*wide*(1-.7f*k/count); var at = new Vector3(Mathf.Cos(a)*q, .08f+.5f*wide*k/count, Mathf.Sin(a)*q); var rot = Quaternion.Euler(F(0, 360), F(0, 360), F(0, 360)); var s = new Vector3(e*F(.7f, 1.4f), e*F(.6f, 1.1f), e); var col = Paint(def, blocks, F(.75f, 1.05f));
                for (int f = 0; f < 6; f++) { var nn = Vector3.zero; nn[f >> 1] = (f&1) == 0 ? 1 : -1; var u = Vector3.zero; u[((f >> 1)+1)%3] = 1; var w = Vector3.Cross(nn, u); int o = v.Count; for (int i = 0; i < 4; i++) { var p = nn+u*(i == 1 || i == 2 ? 1 : -1)+w*(i >= 2 ? 1 : -1); v.Add(at+rot*Vector3.Scale(p, s)); n.Add(rot*nn); c.Add(col); uv.Add(blocks ? Vector2.one*.5f : new Vector2(0, 1)); } ix.AddRange(new[] { o, o+1, o+2, o, o+2, o+3 }); }
            }
            var mesh = new Mesh { name = "heap" }; mesh.SetVertices(v); mesh.SetNormals(n); mesh.SetColors(c); mesh.SetUVs(0, uv); mesh.SetTriangles(ix, 0); mesh.RecalculateBounds(); return pileMesh[(m, size, blocks)] = mesh;
        }

        // ---- things in the hand
        /// <summary>A forged thing as a mesh, sixteen cells to the metre, grip in the origin.</summary>
        public static Mesh ThingMesh(Made t)
        {
            var g = new MatterGrid(new Nothing(-16, -16, -16, 16, 40, 16)); foreach (var c in Shapes.Get(t.Shape).Cells) g.Set(c.x, c.y, c.z, t.Matter); var id = new byte[MatterGrid.Padded]; var o = new MatterMesh(); var all = new List<CombineInstance>();
            foreach (long k in new List<long>(g.Dirty)) { MatterGrid.Unkey(k, out int x, out int y, out int z); g.Padding(x, y, z, id, null); o.Blocks(id, x*16, y*16, z*16); if (o.Indices == 0) continue; var m = new Mesh(); m.SetVertexBufferParams(o.Count, layout); m.SetVertexBufferData(o.Corners, 0, 0, o.Count); m.SetIndexBufferParams(o.Indices, IndexFormat.UInt32); m.SetIndexBufferData(o.Index, 0, 0, o.Indices); m.SetSubMesh(0, new SubMeshDescriptor(0, o.Indices)); all.Add(new CombineInstance { mesh = m, transform = Matrix4x4.Scale(Vector3.one/16)*Matrix4x4.Translate(new Vector3(-.5f, -.5f, -.5f)) }); }
            var r = new Mesh { name = t.Shape }; r.CombineMeshes(all.ToArray()); r.RecalculateBounds(); foreach (var a in all) Destroy(a.mesh); return r;
        }
    }
}
#endif
