using System;
using System.Collections.Generic;
using System.Text;

namespace Nexus
{
    public enum Block : byte { Air, Grass, Dirt, Stone, Timber, Leaves, Ore, Crystal, Plank, Lamp, Glass, Bedrock }

    /// <summary>The voxel terraces: a finite floating island, mined and built block by block. Edits are stored sparsely.</summary>
    public sealed class VoxelWorld
    {
        public const int S = 16, NX = 4, NY = 3, NZ = 4, X = S*NX, Y = S*NY, Z = S*NZ;
        readonly byte[] cells = new byte[X*Y*Z], fresh; readonly SortedDictionary<int, byte> edits = new SortedDictionary<int, byte>(); public readonly HashSet<int> Dirty = new HashSet<int>();
        static int At(int x, int y, int z) => x+X*(z+Z*y);
        public static bool Inside(int x, int y, int z) => x >= 0 && y >= 0 && z >= 0 && x < X && y < Y && z < Z;
        public Block this[int x, int y, int z] => Inside(x, y, z) ? (Block)cells[At(x, y, z)] : Block.Air;
        public int Edits => edits.Count;

        public VoxelWorld(int seed = 7)
        {
            var r = new Random(seed); float cx = X/2f, cz = Z/2f;
            for (int x = 0; x < X; x++) for (int z = 0; z < Z; z++)
            {
                float d = (float)Math.Sqrt((x-cx)*(x-cx)+(z-cz)*(z-cz))/(X*.5f)+(Noise(x*.13f, z*.13f, seed)-.5f)*.28f; if (d > .97f) continue;
                int top = 22+(int)(Math.Floor(Noise(x*.045f+9, z*.045f, seed)*5)*2.2f+Noise(x*.17f, z*.17f+5, seed)*1.6f), low = 22-(int)(Math.Pow(1-d, .55)*19+Noise(x*.21f, z*.21f, seed+3)*3); low = Math.Max(0, low);
                for (int y = low; y <= top && y < Y; y++) { Block b = y == top ? Block.Grass : y > top-3 ? Block.Dirt : Block.Stone; if (b == Block.Stone) { float o = Noise3(x*.23f, y*.23f, z*.23f, seed); if (o > .72f) b = Block.Ore; else if (o < .235f && y < 17) b = Block.Crystal; } cells[At(x, y, z)] = (byte)b; }
                if (r.NextDouble() < .012 && d < .82f && top < Y-9) Tree(r, x, top+1, z);
            }
            fresh = (byte[])cells.Clone(); AllDirty();
        }
        void Tree(Random r, int x, int y, int z) { int h = 4+r.Next(3); for (int i = 0; i < h; i++) Put(x, y+i, z, Block.Timber, false); for (int a = -2; a <= 2; a++) for (int b = -2; b <= 3; b++) for (int c = -2; c <= 2; c++) if (a*a+b*b*.8f+c*c < 6.3f) Put(x+a, y+h-1+b, z+c, Block.Leaves, false); }
        void Put(int x, int y, int z, Block b, bool over) { if (Inside(x, y, z) && (over || cells[At(x, y, z)] == 0)) cells[At(x, y, z)] = (byte)b; }
        void AllDirty() { for (int i = 0; i < NX*NY*NZ; i++) Dirty.Add(i); }

        public bool Set(int x, int y, int z, Block b)
        {
            if (!Inside(x, y, z)) return false; int i = At(x, y, z); if (cells[i] == (byte)b) return false; cells[i] = (byte)b; if (fresh[i] == (byte)b) edits.Remove(i); else edits[i] = (byte)b;
            for (int a = -1; a <= 1; a++) for (int c = -1; c <= 1; c++) for (int d = -1; d <= 1; d++) if (Inside(x+a, y+c, z+d)) Dirty.Add((x+a)/S+NX*((z+d)/S+NZ*((y+c)/S))); return true;
        }
        /// <summary>Remove a block. Returns the item it yields, or null when nothing can be mined there.</summary>
        public string Mine(int x, int y, int z) { var b = this[x, y, z]; if (b == Block.Air || b == Block.Bedrock) return null; Set(x, y, z, Block.Air); return Yield(b); }
        public static string Yield(Block b) => b == Block.Timber || b == Block.Plank ? "timber" : b == Block.Ore ? "ore" : b == Block.Crystal || b == Block.Lamp ? "crystal" : b == Block.Leaves || b == Block.Glass ? "" : "stone";
        public static string Cost(Block b) => b == Block.Plank ? "timber" : b == Block.Lamp ? "crystal" : "stone";
        public void Reset() { Array.Copy(fresh, cells, cells.Length); edits.Clear(); AllDirty(); }

        // Edits as "index:block" in base 36, comma separated and delta coded.
        public string Save() { var sb = new StringBuilder(); int last = 0; foreach (var e in edits) { if (sb.Length > 0) sb.Append(','); sb.Append(ToBase(e.Key-last)).Append(':').Append((int)e.Value); last = e.Key; } return sb.ToString(); }
        public bool Load(string s)
        {
            Reset(); if (string.IsNullOrEmpty(s)) return true; int at = 0;
            foreach (var part in s.Split(',')) { int k = part.IndexOf(':'); if (k < 1 || !FromBase(part.Substring(0, k), out int d) || !int.TryParse(part.Substring(k+1), out int b) || b < 0 || b > (int)Block.Bedrock) { Reset(); return false; } at += d; if (at < 0 || at >= cells.Length) { Reset(); return false; } cells[at] = (byte)b; edits[at] = (byte)b; }
            return true;
        }
        const string Digits = "0123456789abcdefghijklmnopqrstuvwxyz";
        static string ToBase(int v) { if (v == 0) return "0"; string s = ""; while (v > 0) { s = Digits[v%36]+s; v /= 36; } return s; }
        static bool FromBase(string s, out int v) { v = 0; if (s.Length > 6) return false; foreach (char c in s) { int d = Digits.IndexOf(c); if (d < 0) return false; v = v*36+d; } return true; }

        /// <summary>Grid walk (Amanatides and Woo). Returns true with the block that was hit and the face normal.</summary>
        public bool Ray(float ox, float oy, float oz, float dx, float dy, float dz, float max, out int x, out int y, out int z, out int nx, out int ny, out int nz)
        {
            x = (int)Math.Floor(ox); y = (int)Math.Floor(oy); z = (int)Math.Floor(oz); nx = ny = nz = 0; int sx = Math.Sign(dx), sy = Math.Sign(dy), sz = Math.Sign(dz);
            float ix = sx == 0 ? float.MaxValue : Math.Abs(1/dx), iy = sy == 0 ? float.MaxValue : Math.Abs(1/dy), iz = sz == 0 ? float.MaxValue : Math.Abs(1/dz);
            float tx = sx == 0 ? float.MaxValue : (sx > 0 ? x+1-ox : ox-x)*ix, ty = sy == 0 ? float.MaxValue : (sy > 0 ? y+1-oy : oy-y)*iy, tz = sz == 0 ? float.MaxValue : (sz > 0 ? z+1-oz : oz-z)*iz, t = 0;
            while (t <= max) { if (this[x, y, z] != Block.Air) return true; if (tx < ty && tx < tz) { x += sx; t = tx; tx += ix; nx = -sx; ny = nz = 0; } else if (ty < tz) { y += sy; t = ty; ty += iy; ny = -sy; nx = nz = 0; } else { z += sz; t = tz; tz += iz; nz = -sz; nx = ny = 0; } } return false;
        }

        public sealed class MeshData { public readonly List<float> Pos = new List<float>(), Nrm = new List<float>(), Uv = new List<float>(); public readonly List<byte> Col = new List<byte>(); public readonly List<int> Idx = new List<int>(); }
        static readonly int[][] Dir = { new[] { 1, 0, 0 }, new[] { -1, 0, 0 }, new[] { 0, 1, 0 }, new[] { 0, -1, 0 }, new[] { 0, 0, 1 }, new[] { 0, 0, -1 } };

        /// <summary>Visible faces of one chunk with corner occlusion. Colour: rgb block tint times occlusion, alpha glow.</summary>
        public MeshData Build(int chunk)
        {
            var m = new MeshData(); int cx = chunk%NX*S, cz = chunk/NX%NZ*S, cy = chunk/(NX*NZ)*S;
            for (int y = cy; y < cy+S; y++) for (int z = cz; z < cz+S; z++) for (int x = cx; x < cx+S; x++)
            {
                var b = this[x, y, z]; if (b == Block.Air) continue;
                for (int f = 0; f < 6; f++)
                {
                    var n = Dir[f]; if (Solid(x+n[0], y+n[1], z+n[2])) continue; int ax = f/2, u = (ax+1)%3, v = (ax+2)%3; int o = m.Pos.Count/3; Tint(b, f, x, y, z, out float r, out float g, out float bl, out byte glow); Span<int> ao = stackalloc int[4];
                    for (int k = 0; k < 4; k++)
                    {
                        int du = k == 1 || k == 2 ? 1 : 0, dv = k >= 2 ? 1 : 0; if (n[ax] < 0) (du, dv) = (dv, du); Span<int> p = stackalloc int[3]; p[0] = x; p[1] = y; p[2] = z; if (n[ax] > 0) p[ax]++; p[u] += du; p[v] += dv;
                        Span<int> a = stackalloc int[3]; a[0] = x+n[0]; a[1] = y+n[1]; a[2] = z+n[2]; Span<int> c = stackalloc int[3]; a.CopyTo(c); int su = du*2-1, sv = dv*2-1; a[u] += su; bool s1 = Solid(a[0], a[1], a[2]); a[v] += sv; bool co = Solid(a[0], a[1], a[2]); c[v] += sv; bool s2 = Solid(c[0], c[1], c[2]);
                        ao[k] = s1 && s2 ? 0 : 3-(s1 ? 1 : 0)-(s2 ? 1 : 0)-(co ? 1 : 0); float q = .46f+.18f*ao[k];
                        m.Pos.Add(p[0]); m.Pos.Add(p[1]); m.Pos.Add(p[2]); m.Nrm.Add(n[0]); m.Nrm.Add(n[1]); m.Nrm.Add(n[2]); m.Uv.Add(du); m.Uv.Add(dv); m.Col.Add(B(r*q)); m.Col.Add(B(g*q)); m.Col.Add(B(bl*q)); m.Col.Add(glow);
                    }
                    if (ao[0]+ao[2] > ao[1]+ao[3]) { Tri(m, o, 0, 1, 2); Tri(m, o, 0, 2, 3); } else { Tri(m, o, 1, 2, 3); Tri(m, o, 1, 3, 0); }
                }
            }
            return m;
        }
        static void Tri(MeshData m, int o, int a, int b, int c) { m.Idx.Add(o+a); m.Idx.Add(o+b); m.Idx.Add(o+c); }
        static byte B(float v) => (byte)Math.Max(0, Math.Min(255, v*255));
        bool Solid(int x, int y, int z) => this[x, y, z] != Block.Air;
        static void Tint(Block b, int f, int x, int y, int z, out float r, out float g, out float bl, out byte glow)
        {
            glow = 0; float j = .92f+.08f*Hash(x*31+y*57+z*113);
            switch (b) { case Block.Grass: if (f == 2) { r = .42f; g = .74f; bl = .30f; } else { r = .55f; g = .46f; bl = .28f; } break; case Block.Dirt: r = .55f; g = .38f; bl = .26f; break; case Block.Stone: r = .66f; g = .64f; bl = .68f; break; case Block.Timber: r = .52f; g = .34f; bl = .22f; break; case Block.Leaves: r = .92f; g = .55f; bl = .40f; break; case Block.Ore: r = .30f; g = .66f; bl = .56f; glow = 40; break; case Block.Crystal: r = .55f; g = .55f; bl = 1; glow = 200; break; case Block.Plank: r = .86f; g = .64f; bl = .40f; break; case Block.Lamp: r = 1; g = .82f; bl = .45f; glow = 255; break; case Block.Glass: r = .75f; g = .95f; bl = .95f; break; default: r = g = bl = .2f; break; }
            r *= j; g *= j; bl *= j;
        }
        static float Hash(int n) { unchecked { n = (n << 13)^n; return ((n*(n*n*15731+789221)+1376312589)&0x7fffffff)/2147483647f; } }
        static float Lerp(float a, float b, float t) => a+(b-a)*t*t*(3-2*t);
        static float Noise(float x, float y, int s) { int i = (int)Math.Floor(x), j = (int)Math.Floor(y); float u = x-i, v = y-j; int k(int a, int b) => (i+a)*374761+(j+b)*668265+s*9781; return Lerp(Lerp(Hash(k(0, 0)), Hash(k(1, 0)), u), Lerp(Hash(k(0, 1)), Hash(k(1, 1)), u), v); }
        static float Noise3(float x, float y, float z, int s) { int j = (int)Math.Floor(y); float v = y-j; return Lerp(Noise(x, z, s+j*131), Noise(x, z, s+(j+1)*131), v); }
    }
}
