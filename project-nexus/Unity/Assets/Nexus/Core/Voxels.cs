using System;
using System.Collections.Generic;
using System.Text;

namespace Nexus
{
    public enum Block : byte { Air, Grass, Dirt, Stone, Timber, Leaves, Ore, Crystal, Plank, Lamp, Glass, Bedrock }

    /// <summary>The untouched island: made as a whole, because its trees follow one row of random numbers.</summary>
    public sealed class TerraceGround : IGround
    {
        const int X = VoxelWorld.X, Y = VoxelWorld.Y, Z = VoxelWorld.Z; readonly byte[] cells = new byte[X*Y*Z];
        public string Id => "terraces"; public int Version => 1; public (int x, int y, int z) Low => (0, 0, 0); public (int x, int y, int z) High => (VoxelWorld.NX, VoxelWorld.NY, VoxelWorld.NZ);
        static int At(int x, int y, int z) => x+X*(z+Z*y);
        public void Fill(int cx, int cy, int cz, byte[] id, byte[] fill) { for (int y = 0; y < 16; y++) for (int z = 0; z < 16; z++) for (int x = 0; x < 16; x++) { byte b = cells[At(cx*16+x, cy*16+y, cz*16+z)]; if (b == 0) continue; int i = MatterGrid.At(x, y, z); id[i] = b; fill[i] = 255; } }

        public TerraceGround(int seed = 7)
        {
            var r = new Random(seed); float cx = X/2f, cz = Z/2f;
            for (int x = 0; x < X; x++) for (int z = 0; z < Z; z++)
            {
                float d = (float)Math.Sqrt((x-cx)*(x-cx)+(z-cz)*(z-cz))/(X*.5f)+(Noise(x*.13f, z*.13f, seed)-.5f)*.28f; if (d > .97f) continue;
                int top = 22+(int)(Math.Floor(Noise(x*.045f+9, z*.045f, seed)*5)*2.2f+Noise(x*.17f, z*.17f+5, seed)*1.6f), low = 22-(int)(Math.Pow(1-d, .55)*19+Noise(x*.21f, z*.21f, seed+3)*3); low = Math.Max(0, low);
                for (int y = low; y <= top && y < Y; y++) { Block b = y == top ? Block.Grass : y > top-3 ? Block.Dirt : Block.Stone; if (b == Block.Stone) { float o = Noise3(x*.23f, y*.23f, z*.23f, seed); if (o > .72f) b = Block.Ore; else if (o < .235f && y < 17) b = Block.Crystal; } cells[At(x, y, z)] = (byte)b; }
                if (r.NextDouble() < .012 && d < .82f && top < Y-9) Tree(r, x, top+1, z);
            }
        }
        void Tree(Random r, int x, int y, int z) { int h = 4+r.Next(3); for (int i = 0; i < h; i++) Put(x, y+i, z, Block.Timber, false); for (int a = -2; a <= 2; a++) for (int b = -2; b <= 3; b++) for (int c = -2; c <= 2; c++) if (a*a+b*b*.8f+c*c < 6.3f) Put(x+a, y+h-1+b, z+c, Block.Leaves, false); }
        void Put(int x, int y, int z, Block b, bool over) { if (VoxelWorld.Inside(x, y, z) && (over || cells[At(x, y, z)] == 0)) cells[At(x, y, z)] = (byte)b; }
        static float Lerp(float a, float b, float t) => a+(b-a)*t*t*(3-2*t);
        static float Noise(float x, float y, int s) { int i = (int)Math.Floor(x), j = (int)Math.Floor(y); float u = x-i, v = y-j; int k(int a, int b) => (i+a)*374761+(j+b)*668265+s*9781; return Lerp(Lerp(MatterMesh.Hash(k(0, 0)), MatterMesh.Hash(k(1, 0)), u), Lerp(MatterMesh.Hash(k(0, 1)), MatterMesh.Hash(k(1, 1)), u), v); }
        static float Noise3(float x, float y, float z, int s) { int j = (int)Math.Floor(y); float v = y-j; return Lerp(Noise(x, z, s+j*131), Noise(x, z, s+(j+1)*131), v); }
    }

    /// <summary>The voxel terraces: a finite floating island, mined and built block by block. A MatterGrid with the item rules and the save text of the Terraces.</summary>
    public sealed class VoxelWorld
    {
        public const int S = 16, NX = 4, NY = 3, NZ = 4, X = S*NX, Y = S*NY, Z = S*NZ;
        public readonly MatterGrid Grid; public readonly HashSet<int> Dirty = new HashSet<int>();
        static int At(int x, int y, int z) => x+X*(z+Z*y);
        public static bool Inside(int x, int y, int z) => x >= 0 && y >= 0 && z >= 0 && x < X && y < Y && z < Z;
        public Block this[int x, int y, int z] => (Block)Grid.Id(x, y, z);
        public int Edits => Grid.Edits;

        public VoxelWorld(int seed = 7) { Grid = new MatterGrid(new TerraceGround(seed)); for (int i = 0; i < NX*NY*NZ; i++) Grid.Get(i%NX, i/(NX*NZ), i/NX%NZ); Collect(); }
        void Collect() { foreach (long k in Grid.Dirty) { MatterGrid.Unkey(k, out int cx, out int cy, out int cz); Dirty.Add(cx+NX*(cz+NZ*cy)); } Grid.Dirty.Clear(); }

        public bool Set(int x, int y, int z, Block b) { if (!Grid.Set(x, y, z, (byte)b)) return false; Collect(); return true; }
        /// <summary>Remove a block. Returns the item it yields, or null when nothing can be mined there.</summary>
        public string Mine(int x, int y, int z) { var b = this[x, y, z]; if (b == Block.Air || b == Block.Bedrock) return null; Set(x, y, z, Block.Air); return Yield(b); }
        public static string Yield(Block b) => b == Block.Timber || b == Block.Plank ? "timber" : b == Block.Ore ? "ore" : b == Block.Crystal || b == Block.Lamp ? "crystal" : b == Block.Leaves || b == Block.Glass ? "" : "stone";
        public static string Cost(Block b) => b == Block.Plank ? "timber" : b == Block.Lamp ? "crystal" : "stone";
        public void Reset() { Grid.Reset(); Collect(); for (int i = 0; i < NX*NY*NZ; i++) Dirty.Add(i); }

        // Edits as "index:block" in base 36, comma separated and delta coded.
        public string Save()
        {
            var l = new List<KeyValuePair<int, int>>(); foreach (var (cx, cy, cz, cells) in Grid.Changes()) foreach (var e in cells) l.Add(new KeyValuePair<int, int>(At(cx*S+(e.Key&15), cy*S+(e.Key >> 8), cz*S+(e.Key >> 4&15)), e.Value&255)); l.Sort((a, b) => a.Key.CompareTo(b.Key));
            var sb = new StringBuilder(); int last = 0; foreach (var e in l) { if (sb.Length > 0) sb.Append(','); sb.Append(ToBase(e.Key-last)).Append(':').Append(e.Value); last = e.Key; } return sb.ToString();
        }
        public bool Load(string s)
        {
            Reset(); if (string.IsNullOrEmpty(s)) return true; int at = 0;
            foreach (var part in s.Split(',')) { int k = part.IndexOf(':'); if (k < 1 || !FromBase(part.Substring(0, k), out int d) || !int.TryParse(part.Substring(k+1), out int b) || b < 0 || b > (int)Block.Bedrock) { Reset(); return false; } at += d; if (at < 0 || at >= X*Y*Z) { Reset(); return false; } Set(at%X, at/(X*Z), at/X%Z, (Block)b); }
            return true;
        }
        const string Digits = "0123456789abcdefghijklmnopqrstuvwxyz";
        static string ToBase(int v) { if (v == 0) return "0"; string s = ""; while (v > 0) { s = Digits[v%36]+s; v /= 36; } return s; }
        static bool FromBase(string s, out int v) { v = 0; if (s.Length > 6) return false; foreach (char c in s) { int d = Digits.IndexOf(c); if (d < 0) return false; v = v*36+d; } return true; }

        /// <summary>Grid walk. Returns true with the block that was hit and the face normal.</summary>
        public bool Ray(float ox, float oy, float oz, float dx, float dy, float dz, float max, out int x, out int y, out int z, out int nx, out int ny, out int nz) => Grid.Ray(ox, oy, oz, dx, dy, dz, max, out x, out y, out z, out nx, out ny, out nz);

        public sealed class MeshData { public readonly List<float> Pos = new List<float>(), Nrm = new List<float>(), Uv = new List<float>(); public readonly List<byte> Col = new List<byte>(); public readonly List<int> Idx = new List<int>(); }
        readonly byte[] pad = new byte[MatterGrid.Padded]; readonly MatterMesh mesh = new MatterMesh();
        /// <summary>Visible faces of one chunk with corner occlusion. The result is used again by the next call.</summary>
        public MatterMesh Draw(int chunk) { int cx = chunk%NX, cz = chunk/NX%NZ, cy = chunk/(NX*NZ); Grid.Padding(cx, cy, cz, pad, null); mesh.Blocks(pad, cx*S, cy*S, cz*S); return mesh; }
        /// <summary>The same as lists. Colour: rgb block tint times occlusion, alpha glow.</summary>
        public MeshData Build(int chunk)
        {
            var d = new MeshData(); var m = Draw(chunk);
            for (int i = 0; i < m.Count; i++) { var c = m.Corners[i]; d.Pos.Add(c.X); d.Pos.Add(c.Y); d.Pos.Add(c.Z); d.Nrm.Add(c.NX); d.Nrm.Add(c.NY); d.Nrm.Add(c.NZ); d.Uv.Add(c.U); d.Uv.Add(c.V); d.Col.Add(c.R); d.Col.Add(c.G); d.Col.Add(c.B); d.Col.Add(c.Glow); }
            for (int i = 0; i < m.Indices; i++) d.Idx.Add(m.Index[i]);
            return d;
        }
    }
}
