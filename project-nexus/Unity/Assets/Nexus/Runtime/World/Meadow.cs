using System;
using System.IO;
using System.IO.Compression;
using UnityEngine;
using UnityEngine.Rendering;

namespace Nexus
{
    /// <summary>Resources/Data/meadow.json: how the plants of a place look. The kinds stand in the order 0 meadow, 1 wheat, 2 flowers, 3 reed, 4 lawn.</summary>
    [Serializable]
    public sealed class MeadowTable
    {
        [Serializable]
        public sealed class Kind
        {
            public string name = "";
            /// <summary>Metres, share by which heights differ, width at the foot, how far wind bends it.</summary>
            public float height = .4f, spread = .5f, width = .011f, bend = 1;
            /// <summary>1 = an ear like corn at the top, share of flowers, density, shine in the sun.</summary>
            public float ear, flowers, density = 1, shine = .2f, dryShare;
            public string root = "#4A6A2C", tip = "#8DA650", dry = "#B9A565";
        }
        [Serializable]
        public sealed class Place
        {
            public string id = "";
            public string[] bloom = new string[0];
            public Kind[] kinds = new Kind[0];
        }
        public Place[] places = new Place[0];
    }

    /// <summary>
    /// Grass, flowers, wheat and reed around the camera. The shader grows every blade out of the number of its cell, the processor only chooses the cells: about 0.1 ms per frame, nothing allocated.
    ///
    ///   Meadow.Create(root, area, (x, z) => (height, kind, amount));   one field in world coordinates, asked once. Kind 255 or amount 0 = nothing grows there
    ///   Meadow.Gust(position, 9, 1);                                   a wave of air that runs outward, for landings, blasts and abilities
    ///
    /// A field draws while its root is active and the camera is close enough. Budgets: QualityProfile.Grass and GrassFar.
    /// </summary>
    [DefaultExecutionOrder(900)]
    public sealed class Meadow : MonoBehaviour
    {
        public const int Grass = 0, Wheat = 1, Flowers = 2, Reed = 3, Lawn = 4, None = 255;
        const int Kinds = 5, Most = 255;
        /// <summary>Blades on 16 square metres at density 1 and the distance up to which all of them stand. NexusGrass.hlsl thins them out by the same curve.</summary>
        const float Blades = 2100, Near = 8, First = 14, Second = 40;

        /// <summary>Everything the shader has to know about one field.</summary>
        sealed class Land
        {
            public Bounds Area;
            public float Low, Range;
            public Texture2D Heights, Cover;
            /// <summary>Patches of 4 m: is there anything, and per 16 m the lowest and highest ground.</summary>
            public int X, Z, W, D;
            public bool[] Any;
            public Vector2[] Span;
        }

        Land land;
        string place;
        Material material;
        MaterialPropertyBlock block;
        readonly Mesh[] meshes = new Mesh[3];
        readonly Vector4[][] cells = { new Vector4[Most], new Vector4[Most], new Vector4[Most] };
        readonly int[] count = new int[3];
#if !NEXUS_SIM
        readonly Plane[] planes = new Plane[6];
#endif
        QualityProfile built;
        float far;
        Vector3 eye;

        /// <summary>Cells and blades sent to the graphics card in the last frame, for the tests.</summary>
        public static int Cells { get; private set; }
        public static int Sent { get; private set; }
        /// <summary>Triangles of the closest patch and how far the blades reach on the current level, for the tests.</summary>
        public static int Built { get; private set; }
        public static float Reach { get; private set; }

        // ---------------------------------------------------------------- setup
        /// <summary>One field. The function gets world x and z and returns the height of the ground, the kind and how much grows, 0 to 1. It is asked about a million times, once.</summary>
        public static Meadow Create(Transform root, Bounds area, Func<float, float, (float height, int kind, float amount)> ground, string place = null)
        {
#if NEXUS_SIM
            return null;
#else
            int w = Mathf.Clamp(Mathf.CeilToInt(area.size.x), 64, 1024), d = Mathf.Clamp(Mathf.CeilToInt(area.size.z), 64, 1024);
            var h = new float[w*d];
            var cover = new byte[w*d*2];
            for (int z = 0; z < d; z++)
                for (int x = 0; x < w; x++)
                {
                    // Texel centres, so that the picture of the card and the function agree.
                    var g = ground(area.min.x+(x+.5f)/w*area.size.x, area.min.z+(z+.5f)/d*area.size.z);
                    int i = x+z*w;
                    h[i] = g.height;
                    if (g.kind < 0 || g.kind >= Kinds) { cover[i*2+1] = None; continue; }
                    cover[i*2] = (byte)(Mathf.Clamp01(g.amount)*255);
                    cover[i*2+1] = (byte)g.kind;
                }
            return Make(root, Build(area, h, w, d, cover, w, d), place ?? Climate.Id);
#endif
        }

        /// <summary>The lawns and the wild land of Meridian from Data/meridian_ground.bytes, see Tools/sky/ground.py.</summary>
        public static Meadow Meridian(Transform root)
        {
#if NEXUS_SIM
            return null;
#else
            var t = Resources.Load<TextAsset>("Data/meridian_ground");
            if (!t) { Kit.Lack("Data/meridian_ground"); return null; }
            var b = t.bytes;
            int n = BitConverter.ToInt32(b, 4), m = BitConverter.ToInt32(b, 8);
            float x0 = BitConverter.ToSingle(b, 12), z0 = BitConverter.ToSingle(b, 16), size = BitConverter.ToSingle(b, 20), low = BitConverter.ToSingle(b, 24), high = BitConverter.ToSingle(b, 28);
            var raw = new byte[n*n*2+m*m];
            using (var s = new DeflateStream(new MemoryStream(b, 32, b.Length-32), CompressionMode.Decompress))
                for (int at = 0, got; at < raw.Length && (got = s.Read(raw, at, raw.Length-at)) > 0; at += got) { }
            Resources.UnloadAsset(t);
            var h = new float[n*n];
            for (int i = 0; i < h.Length; i++) h[i] = low+(high-low)*(raw[i*2]|raw[i*2+1] << 8)/65535f;
            var cover = new byte[m*m*2];
            int wild = Mathf.RoundToInt((238-z0)/size*m);
            for (int i = 0; i < m*m; i++)
            {
                cover[i*2] = raw[n*n*2+i];
                cover[i*2+1] = i/m < wild ? (byte)Lawn : (byte)Grass;   // mown between the houses, high outside
            }
            var area = new Bounds(new Vector3(x0+size/2, (low+high)/2, z0+size/2), new Vector3(size, high-low, size));
            return Make(root, Build(area, h, n, n, cover, m, m), "meridian");
#endif
        }

#if !NEXUS_SIM
        static Meadow Make(Transform root, Land land, string place)
        {
            var me = Kit.Child(root, "Meadow").gameObject.AddComponent<Meadow>();
            me.land = land;
            me.place = place;
            me.block = new MaterialPropertyBlock();
            me.material = new Material(Kit.Sh("Meadow")) { name = "meadow" };
            me.Fill();
            Air.Need();
            return me;
        }

        static Land Build(Bounds area, float[] h, int w, int d, byte[] cover, int cw, int cd)
        {
            float low = float.MaxValue, high = float.MinValue;
            foreach (float y in h) { low = Mathf.Min(low, y); high = Mathf.Max(high, y); }
            var l = new Land { Area = area, Low = low, Range = Mathf.Max(.01f, high-low) };
            // Sixteen bits keep two millimetres on a hundred metres. Where the card cannot filter them, half floats are close enough.
            bool fine = SystemInfo.SupportsTextureFormat(TextureFormat.R16);
            l.Heights = new Texture2D(w, d, fine ? TextureFormat.R16 : TextureFormat.RHalf, false, true) { name = "meadow heights", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            var px = new ushort[w*d];
            for (int i = 0; i < px.Length; i++) { float v = (h[i]-low)/l.Range; px[i] = fine ? (ushort)(v*65535) : Mathf.FloatToHalf(v); }
            l.Heights.SetPixelData(px, 0);
            l.Heights.Apply(false, true);
            l.Cover = new Texture2D(cw, cd, TextureFormat.RG16, false, true) { name = "meadow cover", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            l.Cover.SetPixelData(cover, 0);
            l.Cover.Apply(false, true);
            // Patches lie on whole multiples of 16 m of the world, so the numbers of the cells fit the shader.
            l.X = Mathf.FloorToInt(area.min.x/16);
            l.Z = Mathf.FloorToInt(area.min.z/16);
            l.W = Mathf.CeilToInt(area.max.x/16)-l.X;
            l.D = Mathf.CeilToInt(area.max.z/16)-l.Z;
            l.Any = new bool[l.W*l.D*16];
            l.Span = new Vector2[l.W*l.D];
            for (int i = 0; i < l.Span.Length; i++) l.Span[i] = new Vector2(float.MaxValue, float.MinValue);
            float sx = area.size.x/cw, sz = area.size.z/cd;
            for (int z = 0; z < cd; z++)
                for (int x = 0; x < cw; x++)
                {
                    int i = x+z*cw;
                    if (cover[i*2] < 4 || cover[i*2+1] >= Kinds) continue;
                    float px4 = (area.min.x+(x+.5f)*sx)/4-l.X*4, pz4 = (area.min.z+(z+.5f)*sz)/4-l.Z*4, y = h[Mathf.Min(w-1, x*w/cw)+Mathf.Min(d-1, z*d/cd)*w];
                    int a = (int)px4, b = (int)pz4, c = a/4+b/4*l.W;
                    l.Any[a+b*l.W*4] = true;
                    l.Span[c] = new Vector2(Mathf.Min(l.Span[c].x, y), Mathf.Max(l.Span[c].y, y));
                }
            return l;
        }

        static readonly int cellsId = Shader.PropertyToID("_Cells"), grassId = Shader.PropertyToID("_Grass");
        /// <summary>Everything that does not change from frame to frame.</summary>
        void Fill()
        {
            var t = Resources.Load<TextAsset>("Data/meadow");
            if (!t) Kit.Lack("Data/meadow");
            var all = (t ? JsonUtility.FromJson<MeadowTable>(t.text) : new MeadowTable()).places;
            var p = Array.Find(all, x => x.id == place) ?? (all.Length > 0 ? all[0] : new MeadowTable.Place());
            Vector4[] a = new Vector4[Kinds], b = new Vector4[Kinds], root = new Vector4[Kinds], tip = new Vector4[Kinds], dry = new Vector4[Kinds], bloom = new Vector4[Kinds];
            for (int i = 0; i < Kinds; i++)
            {
                var k = i < p.kinds.Length ? p.kinds[i] : new MeadowTable.Kind();
                a[i] = new Vector4(k.height, k.spread, k.width, k.bend);
                b[i] = new Vector4(k.ear, k.flowers, k.density, k.shine);
                root[i] = Kit.Hex(k.root);
                tip[i] = Kit.Hex(k.tip);
                dry[i] = Kit.Hex(k.dry);
                dry[i].w = k.dryShare;
                bloom[i] = i < p.bloom.Length ? Kit.Hex(p.bloom[i]) : Color.white;
            }
            var l = land;
            block.SetTexture("_Heights", l.Heights);
            block.SetTexture("_Cover", l.Cover);
            block.SetVector("_Area", new Vector4(l.Area.min.x, l.Area.min.z, 1/l.Area.size.x, 1/l.Area.size.z));
            block.SetVector("_Land", new Vector4(l.Low, l.Range, l.Cover.width/l.Area.size.x, l.Cover.height/l.Area.size.z));
            block.SetVectorArray("_KindA", a);
            block.SetVectorArray("_KindB", b);
            block.SetVectorArray("_KindRoot", root);
            block.SetVectorArray("_KindTip", tip);
            block.SetVectorArray("_KindDry", dry);
            bloomNear = bloom;
            bloomFar = Array.ConvertAll(bloom, c => new Vector4(c.x, c.y, c.z, 1));
        }
        Vector4[] bloomNear, bloomFar;
        static readonly int bloomId = Shader.PropertyToID("_Bloom");

        static float Standing(float full, float distance) => full*Mathf.Pow(Mathf.Min(1, Near/Mathf.Max(distance, .1f)), 1.5f);

        void Budget()
        {
            var p = built = Profiles.Now;
            far = p.GrassFar;
            for (int i = 0; i < 3; i++) if (meshes[i]) Destroy(meshes[i]);
            Built = 0;
            Reach = far;
            if (p.Grass <= 0) return;
            float full = Blades*p.Grass;
            // The densest kind has a little more than density 1.
            meshes[0] = Patch(Mathf.CeilToInt(full*1.15f), 1, new[] { 0, .4f, .72f }, 6);
            meshes[1] = Patch(Mathf.CeilToInt(Standing(full*1.15f, First)), 2, new[] { 0, .72f }, 4);
            meshes[2] = Patch(Mathf.CeilToInt(Standing(full*1.15f, Second)), 4, new[] { 0f }, 0);
            Built = (int)(meshes[0].GetIndexCount(0)/3);
            block.SetVector(grassId, new Vector4(full, far, Mathf.Pow(1/Mathf.Min(1.2f, p.Grass), .5f), Near));
        }

        /// <summary>side x side patches of 4 m. Every blade is a strip through the given heights with one tip, every fifth can carry a flower with the given number of petals.</summary>
        static Mesh Patch(int blades, int side, float[] rows, int petals)
        {
            int per = rows.Length*2+1, flowers = petals > 0 ? (blades+4)/5 : 0, verts = (blades*per+flowers*(petals+1))*side*side, tris = (blades*(rows.Length*2-1)+flowers*petals)*side*side;
            var at = new Vector3[verts];
            var part = new Vector2[verts];
            var index = new int[tris*3];
            int v = 0, t = 0;
            for (int s = 0; s < side*side; s++)
            {
                int sub = s%side+s/side*4;
                for (int k = 0; k < blades; k++)
                {
                    int o = v;
                    foreach (float y in rows)
                    {
                        part[v] = part[v+1] = new Vector2(0, sub);
                        at[v++] = new Vector3(-1, y, k);
                        at[v++] = new Vector3(1, y, k);
                    }
                    part[v] = new Vector2(0, sub);
                    at[v++] = new Vector3(0, 1, k);
                    for (int r = 0; r+1 < rows.Length; r++)
                    {
                        int q = o+r*2;
                        index[t++] = q; index[t++] = q+2; index[t++] = q+1;
                        index[t++] = q+1; index[t++] = q+2; index[t++] = q+3;
                    }
                    index[t++] = v-3; index[t++] = v-1; index[t++] = v-2;
                    if (petals == 0 || k%5 != 0) continue;
                    o = v;
                    part[v] = new Vector2(1, sub);
                    at[v++] = new Vector3(0, 0, k);
                    for (int r = 0; r < petals; r++)
                    {
                        part[v] = new Vector2(1, sub);
                        at[v++] = new Vector3(r/(float)petals, 1, k);
                        index[t++] = o; index[t++] = o+1+r; index[t++] = o+1+(r+1)%petals;
                    }
                }
            }
            var m = new Mesh { name = "grass "+side, indexFormat = verts > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16 };
            m.SetVertices(at);
            m.SetUVs(0, part);
            m.SetIndices(index, MeshTopology.Triangles, 0, false);
            m.bounds = new Bounds(Vector3.zero, Vector3.one*64);
            m.UploadMeshData(true);
            return m;
        }

        void OnDestroy()
        {
            foreach (var m in meshes) if (m) Destroy(m);
            if (land == null) return;
            Destroy(land.Heights);
            Destroy(land.Cover);
            Destroy(material);
        }

        // ---------------------------------------------------------------- every frame
        void LateUpdate()
        {
            var view = Cam.View;
            if (!view || land == null) return;
            if (built != Profiles.Now) Budget();
            eye = view.transform.position;
            if (Climate.Old || Look.Studio || Look.Buried || built.Grass <= 0) { Cells = Sent = 0; return; }
            if (land.Area.SqrDistance(eye) > far*far) return;
            Cells = Sent = 0;
            GeometryUtility.CalculateFrustumPlanes(view, planes);
            int x0 = Mathf.Max(land.X, Mathf.FloorToInt((eye.x-far)/16)), x1 = Mathf.Min(land.X+land.W-1, Mathf.FloorToInt((eye.x+far)/16));
            int z0 = Mathf.Max(land.Z, Mathf.FloorToInt((eye.z-far)/16)), z1 = Mathf.Min(land.Z+land.D-1, Mathf.FloorToInt((eye.z+far)/16));
            for (int z = z0; z <= z1; z++)
                for (int x = x0; x <= x1; x++)
                {
                    var span = land.Span[x-land.X+(z-land.Z)*land.W];
                    if (span.y < span.x) continue;
                    Visit(x*4, z*4, 4, span);
                }
            for (int i = 0; i < 3; i++) Flush(i);
        }

        /// <summary>A square of 16, 8 or 4 m: drawn as it is, split up, or left out.</summary>
        void Visit(int x, int z, int size, Vector2 span)
        {
            var box = new Bounds();
            box.SetMinMax(new Vector3(x*4-.6f, span.x-.3f, z*4-.6f), new Vector3((x+size)*4+.6f, span.y+2.4f, (z+size)*4+.6f));
            float d = Mathf.Sqrt(box.SqrDistance(eye));
            if (d > far || !Filled(x, z, size) || !Seen(box)) return;
            int level = size == 4 ? 2 : size == 2 ? 1 : 0;
            if (level > 0 && d < (level == 2 ? Second : First))
            {
                int half = size/2;
                Visit(x, z, half, span);
                Visit(x+half, z, half, span);
                Visit(x, z+half, half, span);
                Visit(x+half, z+half, half, span);
                return;
            }
            cells[level][count[level]++] = new Vector4(x, z, 0, 0);
            if (count[level] == Most) Flush(level);
        }

        bool Filled(int x, int z, int size)
        {
            int w = land.W*4, a = x-land.X*4, b = z-land.Z*4;
            for (int j = b; j < b+size; j++)
                for (int i = a; i < a+size; i++)
                    if (land.Any[i+j*w]) return true;
            return false;
        }

        bool Seen(in Bounds b)
        {
            Vector3 c = b.center, e = b.extents;
            for (int i = 0; i < 6; i++)
            {
                var n = planes[i].normal;
                if (n.x*c.x+n.y*c.y+n.z*c.z+planes[i].distance < -(Mathf.Abs(n.x)*e.x+Mathf.Abs(n.y)*e.y+Mathf.Abs(n.z)*e.z)) return false;
            }
            return true;
        }

        void Flush(int level)
        {
            int n = count[level];
            count[level] = 0;
            if (n == 0) return;
            block.SetVectorArray(cellsId, cells[level]);
            block.SetVectorArray(bloomId, level == 2 ? bloomFar : bloomNear);
            var rp = new RenderParams(material) { matProps = block, worldBounds = new Bounds(eye, Vector3.one*(far*2+20)), layer = 1, shadowCastingMode = ShadowCastingMode.Off, receiveShadows = true };
            Graphics.RenderMeshPrimitives(rp, meshes[level], 0, n);
            Cells += n;
            Sent += n*(int)(meshes[level].GetIndexCount(0)/3);
        }
#else
        void LateUpdate() { Cells = Sent = 0; }
#endif

        /// <summary>A wave of air from a point on or above the ground. Radius in metres, power 1 lays the grass flat for a moment.</summary>
        public static void Gust(Vector3 pos, float radius, float power) => Air.Wave(pos, radius, power);

        /// <summary>What moves the blades besides the wind: gusts and the prints of everybody who walks through. One for all fields.</summary>
        sealed class Air : MonoBehaviour
        {
            const int Side = 128, Waves = 6;
            const float Texel = .4f, Reach = 24;
            struct Ring { public Vector3 P; public float Radius, Power, Age; }

            static Air me;
            readonly Ring[] rings = new Ring[Waves];
            readonly Vector4[] shown = new Vector4[Waves];
            readonly byte[] px = new byte[Side*Side*4];
            Texture2D print;
            int cx = int.MinValue, cz, next;
            float clock, wash, fall;
            bool stood = true;

            public static void Need()
            {
                if (!me) me = new GameObject("Meadow air").AddComponent<Air>();
            }
            public static void Wave(Vector3 pos, float radius, float power)
            {
                if (!me) return;
                me.rings[me.next = (me.next+1)%Waves] = new Ring { P = pos, Radius = radius, Power = Mathf.Min(power, 1.6f) };
            }

#if !NEXUS_SIM
            static readonly int gustsId = Shader.PropertyToID("_NxGusts"), atId = Shader.PropertyToID("_NxTrampleAt");
            void Awake()
            {
                print = new Texture2D(Side, Side, TextureFormat.RGBA32, false, true) { name = "trampled", wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Bilinear };
                for (int i = 0; i < px.Length; i++) px[i] = i%4 == 2 ? (byte)0 : (byte)128;
                print.SetPixelData(px, 0);
                print.Apply(false);
                Shader.SetGlobalTexture("_NxTrample", print);
                Shader.SetGlobalVector(atId, Vector4.zero);
            }
            void OnDestroy() { if (print) Destroy(print); }

            void Update()
            {
                float dt = Time.deltaTime;
                var h = Game.Hero;
                if (h) Hero(h, dt);
                for (int i = 0; i < Waves; i++)
                {
                    var r = rings[i];
                    float life = .35f+r.Radius*.05f, k = r.Power > 0 ? r.Age/life : 1;
                    rings[i].Age += dt;
                    if (k >= 1) { rings[i].Power = 0; shown[i] = Vector4.zero; continue; }
                    shown[i] = new Vector4(r.P.x, r.P.z, r.Radius*(1-(1-k)*(1-k)), r.Power*(1-k)*(1-k*.4f));
                }
                Shader.SetGlobalVectorArray(gustsId, shown);
                // Prints change ten times a second, nobody sees more between blades that move anyway.
                if (!h || (clock += dt) < .1f) return;
                Prints(h, clock);
                clock = 0;
            }

            /// <summary>Landing, flying low and running fast stir the grass.</summary>
            void Hero(Hero h, float dt)
            {
                Vector3 p = h.transform.position;
                if (h.Grounded && !stood && fall < -5) Wave(p, Mathf.Clamp(-fall*.45f, 3, 14), Mathf.Clamp(-fall*.05f, .3f, 1.3f));
                stood = h.Grounded;
                fall = h.Velocity.y;
                if (h.Grounded || (wash -= dt) > 0) return;
                wash = .22f;
                float speed = h.Velocity.magnitude;
                if (speed < 9 && !h.Flying || !Kit.Ground(p, out var g, .2f, 9)) return;
                float low = 1-(p.y-g.point.y)/9;
                Wave(g.point, 3.5f+speed*.12f, Mathf.Clamp01(.25f+speed*.022f)*low);
            }

            void Prints(Hero h, float dt)
            {
                Vector3 p = h.transform.position;
                int nx = Mathf.FloorToInt(p.x/Texel), nz = Mathf.FloorToInt(p.z/Texel);
                if (cx == int.MinValue || Mathf.Abs(nx-cx) >= Side || Mathf.Abs(nz-cz) >= Side) { for (int i = 2; i < px.Length; i += 4) px[i] = 0; }
                else
                {
                    // The map wraps around. What comes into it on one side still holds the prints of the other side.
                    for (int x = Mathf.Min(cx, nx); x < Mathf.Max(cx, nx); x++) { int c = (x+Side/2) & Side-1; for (int z = 0; z < Side; z++) px[(c+z*Side)*4+2] = 0; }
                    for (int z = Mathf.Min(cz, nz); z < Mathf.Max(cz, nz); z++) { int r = ((z+Side/2) & Side-1)*Side; for (int x = 0; x < Side; x++) px[(r+x)*4+2] = 0; }
                }
                cx = nx;
                cz = nz;
                int less = Mathf.Max(1, Mathf.RoundToInt(dt*32));   // a print is gone after eight seconds
                for (int i = 2; i < px.Length; i += 4) if (px[i] > 0) px[i] = (byte)Mathf.Max(0, px[i]-less);
                if (h.Grounded) Stamp(p, h.Velocity, .5f, p);
                foreach (var f in Foe.All) if (f && f.Alive) Stamp(f.transform.position, f.transform.forward, Mathf.Clamp(f.Radius, .4f, 3), p);
                print.SetPixelData(px, 0);
                print.Apply(false);
                Shader.SetGlobalVector(atId, new Vector4(p.x, p.z, 1/(Side*Texel), Reach));
            }

            void Stamp(Vector3 at, Vector3 way, float radius, Vector3 centre)
            {
                if (Kit.Flat(at-centre).sqrMagnitude > Reach*Reach || !Kit.Ground(at, out var g, .5f, 1.2f)) return;
                way = Kit.Flat(way);
                way = way.sqrMagnitude > .2f ? way.normalized : Vector3.zero;
                int r = Mathf.CeilToInt((radius+.3f)/Texel), x0 = Mathf.RoundToInt(at.x/Texel), z0 = Mathf.RoundToInt(at.z/Texel);
                for (int z = z0-r; z <= z0+r; z++)
                    for (int x = x0-r; x <= x0+r; x++)
                    {
                        float dx = (x+.5f)*Texel-at.x, dz = (z+.5f)*Texel-at.z, d = Mathf.Sqrt(dx*dx+dz*dz), k = Mathf.Clamp01((radius+.3f-d)/.4f);
                        int i = ((x & Side-1)+(z & Side-1)*Side)*4;
                        if (k*255 <= px[i+2]) continue;
                        float sx = Mathf.Clamp(way.x*.8f+dx/Mathf.Max(d, .1f)*.5f, -1, 1), sz = Mathf.Clamp(way.z*.8f+dz/Mathf.Max(d, .1f)*.5f, -1, 1);
                        px[i] = (byte)(sx*127+128);
                        px[i+1] = (byte)(sz*127+128);
                        px[i+2] = (byte)(k*255);
                    }
            }
#endif
        }
    }
}
