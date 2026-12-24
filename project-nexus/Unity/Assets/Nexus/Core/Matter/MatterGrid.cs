using System;
using System.Collections.Generic;

namespace Nexus
{
    /// <summary>Makes the untouched ground of a realm, one chunk at a time and always the same. Id and Version stand in every save: a generator that changes its result needs a new version.</summary>
    public interface IGround
    {
        string Id { get; }
        int Version { get; }
        /// <summary>Limits in chunks, the upper ones excluded.</summary>
        (int x, int y, int z) Low { get; }
        (int x, int y, int z) High { get; }
        /// <summary>id and fill are MatterGrid.Cells long and zero. Index x+16*(z+16*y).</summary>
        void Fill(int cx, int cy, int cz, byte[] id, byte[] fill);
    }

    /// <summary>
    /// Matter in chunks of 16 metres. A cell is one cubic metre: a kind of matter and how full it is (0..255). Blocks are cells that are always full,
    /// smooth ground uses every step, everything else (saves, network, amounts) is the same for both. Chunks are made when they are first asked for;
    /// only what differs from the generator is kept.
    /// </summary>
    public sealed class MatterGrid
    {
        public const int S = 16, Cells = S*S*S, Pad = S+2, Padded = Pad*Pad*Pad;

        public sealed class Chunk
        {
            public readonly int X, Y, Z;
            public readonly byte[] Id = new byte[Cells], Fill = new byte[Cells];
            /// <summary>Counts every change, so that a receiver notices a missing delta.</summary>
            public ushort Version;
            /// <summary>What the generator made where something was changed.</summary>
            internal readonly Dictionary<int, ushort> Was = new Dictionary<int, ushort>();
            public Chunk(int x, int y, int z) { X = x; Y = y; Z = z; }
        }

        public readonly IGround Ground;
        readonly Dictionary<long, Chunk> live = new Dictionary<long, Chunk>();
        readonly Dictionary<long, Dictionary<int, ushort>> edits = new Dictionary<long, Dictionary<int, ushort>>();
        readonly (int x, int y, int z) low, high;
        Chunk last;
        /// <summary>Chunks whose picture is out of date, neighbours of a changed border included.</summary>
        public readonly HashSet<long> Dirty = new HashSet<long>();
        public int Live => live.Count;
        public IEnumerable<Chunk> Chunks => live.Values;
        /// <summary>Changed cells, loaded or not.</summary>
        public int Edits { get; private set; }

        public MatterGrid(IGround g) { Ground = g; low = g.Low; high = g.High; }

        // ---- addresses
        public static long Key(int cx, int cy, int cz) => ((long)(cx & 0x1FFFFF) << 42) | ((long)(cy & 0x1FFFFF) << 21) | (long)(cz & 0x1FFFFF);
        public static void Unkey(long k, out int cx, out int cy, out int cz) { cx = (int)(k << 1 >> 43); cy = (int)(k << 22 >> 43); cz = (int)(k << 43 >> 43); }
        public static int At(int x, int y, int z) => (x&15)+S*((z&15)+S*(y&15));
        public static ushort Pack(byte id, int fill) => (ushort)(id | fill << 8);
        /// <summary>Grams of a cell. Defined by this rounding, so amounts taken in steps add up exactly.</summary>
        public static long Mass(byte id, int fill) => Matters.Get(id).Weight*1000L*fill/255;
        public static long Mass(ushort v) => Mass((byte)v, v >> 8);

        public bool InChunk(int cx, int cy, int cz) => cx >= low.x && cy >= low.y && cz >= low.z && cx < high.x && cy < high.y && cz < high.z;
        public bool Inside(int x, int y, int z) => InChunk(x >> 4, y >> 4, z >> 4);

        // ---- chunks
        /// <summary>The chunk, made now if it is not there yet. Null outside the limits.</summary>
        public Chunk Get(int cx, int cy, int cz)
        {
            var l = last;
            if (l != null && l.X == cx && l.Y == cy && l.Z == cz) return l;
            if (!InChunk(cx, cy, cz)) return null;
            long k = Key(cx, cy, cz);
            if (live.TryGetValue(k, out var c)) return last = c;
            c = new Chunk(cx, cy, cz);
            Ground.Fill(cx, cy, cz, c.Id, c.Fill);
            Adopt(c);
            return last = c;
        }
        public bool Has(int cx, int cy, int cz) => live.ContainsKey(Key(cx, cy, cz));

        /// <summary>Puts a chunk in that a worker thread has filled by Ground.Fill. Changes are laid over it here.</summary>
        public void Adopt(Chunk c)
        {
            long k = Key(c.X, c.Y, c.Z);
            if (edits.TryGetValue(k, out var d)) foreach (var e in d) { c.Was[e.Key] = Pack(c.Id[e.Key], c.Fill[e.Key]); c.Id[e.Key] = (byte)e.Value; c.Fill[e.Key] = (byte)(e.Value >> 8); }
            live[k] = c;
            Dirty.Add(k);
        }

        /// <summary>Forgets the cells of a chunk but not its changes.</summary>
        public void Drop(int cx, int cy, int cz) { long k = Key(cx, cy, cz); live.Remove(k); Dirty.Remove(k); last = null; }

        // ---- cells
        public ushort Cell(int x, int y, int z) { var c = Get(x >> 4, y >> 4, z >> 4); if (c == null) return 0; int i = At(x, y, z); return Pack(c.Id[i], c.Fill[i]); }
        public byte Id(int x, int y, int z) { var c = Get(x >> 4, y >> 4, z >> 4); return c == null ? (byte)0 : c.Id[At(x, y, z)]; }
        /// <summary>At least half full: carries, blocks and holds.</summary>
        public bool Solid(int x, int y, int z) { var c = Get(x >> 4, y >> 4, z >> 4); return c != null && c.Fill[At(x, y, z)] >= 128; }

        /// <summary>Writes a cell without asking anybody. Rights, amounts and history are the business of MatterWorld.</summary>
        public bool Set(int x, int y, int z, byte id, int fill = 255)
        {
            if (id == 0 || fill <= 0) { id = 0; fill = 0; }
            int cx = x >> 4, cy = y >> 4, cz = z >> 4;
            var c = Get(cx, cy, cz);
            if (c == null) return false;
            int i = At(x, y, z);
            if (c.Id[i] == id && c.Fill[i] == fill) return false;
            ushort now = Pack(id, fill), old = Pack(c.Id[i], c.Fill[i]);
            long k = Key(cx, cy, cz);
            if (!c.Was.TryGetValue(i, out ushort first)) c.Was[i] = first = old;
            if (first == now)
            {
                c.Was.Remove(i);
                if (edits.TryGetValue(k, out var d) && d.Remove(i)) { Edits--; if (d.Count == 0) edits.Remove(k); }
            }
            else
            {
                if (!edits.TryGetValue(k, out var d)) edits[k] = d = new Dictionary<int, ushort>();
                if (!d.ContainsKey(i)) Edits++;
                d[i] = now;
            }
            c.Id[i] = id; c.Fill[i] = (byte)fill; c.Version++;
            // Corner shading looks one cell around the corner, so diagonal neighbours count as well.
            int ax = (x-1) >> 4, bx = (x+1) >> 4, ay = (y-1) >> 4, by = (y+1) >> 4, az = (z-1) >> 4, bz = (z+1) >> 4;
            for (int qy = ay; qy <= by; qy++) for (int qz = az; qz <= bz; qz++) for (int qx = ax; qx <= bx; qx++) if (InChunk(qx, qy, qz)) Dirty.Add(Key(qx, qy, qz));
            return true;
        }

        /// <summary>What the generator made at a place.</summary>
        public ushort Fresh(int x, int y, int z) { var c = Get(x >> 4, y >> 4, z >> 4); if (c == null) return 0; int i = At(x, y, z); return c.Was.TryGetValue(i, out ushort v) ? v : Pack(c.Id[i], c.Fill[i]); }

        /// <summary>Back to what the generator made, everywhere.</summary>
        public void Reset()
        {
            foreach (var k in new List<long>(edits.Keys))
            {
                Unkey(k, out int cx, out int cy, out int cz);
                if (!live.TryGetValue(k, out var c)) continue;
                foreach (var w in c.Was) { c.Id[w.Key] = (byte)w.Value; c.Fill[w.Key] = (byte)(w.Value >> 8); }
                c.Was.Clear(); c.Version++;
                for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) for (int d = -1; d <= 1; d++) if (InChunk(cx+a, cy+b, cz+d)) Dirty.Add(Key(cx+a, cy+b, cz+d));
            }
            edits.Clear(); Edits = 0;
        }

        // ---- for saves
        /// <summary>Changed cells per chunk, chunks and cells in ascending order, so that equal worlds give equal files.</summary>
        public IEnumerable<(int cx, int cy, int cz, List<KeyValuePair<int, ushort>> cells)> Changes()
        {
            var keys = new List<long>(edits.Keys); keys.Sort();
            foreach (long k in keys)
            {
                Unkey(k, out int cx, out int cy, out int cz);
                var l = new List<KeyValuePair<int, ushort>>(edits[k]); l.Sort((a, b) => a.Key.CompareTo(b.Key));
                yield return (cx, cy, cz, l);
            }
        }

        /// <summary>Changed cells out of a save. The chunk itself is made when somebody looks at it.</summary>
        public void Lay(int cx, int cy, int cz, List<KeyValuePair<int, ushort>> cells)
        {
            long k = Key(cx, cy, cz); if (cells.Count == 0 || !InChunk(cx, cy, cz)) return;
            if (edits.TryGetValue(k, out var old)) Edits -= old.Count;
            var d = new Dictionary<int, ushort>(cells.Count); foreach (var c in cells) d[c.Key] = c.Value;
            edits[k] = d; Edits += d.Count;
            bool shown = live.ContainsKey(k); Drop(cx, cy, cz);
            if (!shown) return;
            Get(cx, cy, cz);
            for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) for (int e = -1; e <= 1; e++) if (InChunk(cx+a, cy+b, cz+e)) Dirty.Add(Key(cx+a, cy+b, cz+e));
        }

        /// <summary>Copy of a chunk with one cell of its neighbours all around, for the mesh code. Safe to hand to another thread.</summary>
        public void Padding(int cx, int cy, int cz, byte[] id, byte[] fill)
        {
            for (int oy = -1; oy <= 1; oy++) for (int oz = -1; oz <= 1; oz++) for (int ox = -1; ox <= 1; ox++)
            {
                var c = Get(cx+ox, cy+oy, cz+oz);
                int x0 = ox < 0 ? 15 : 0, x1 = ox > 0 ? 0 : 15, y0 = oy < 0 ? 15 : 0, y1 = oy > 0 ? 0 : 15, z0 = oz < 0 ? 15 : 0, z1 = oz > 0 ? 0 : 15, n = x1-x0+1;
                for (int y = y0; y <= y1; y++) for (int z = z0; z <= z1; z++)
                {
                    int from = x0+S*(z+S*y), to = x0+ox*S+1+Pad*(z+oz*S+1+Pad*(y+oy*S+1));
                    if (c == null) { Array.Clear(id, to, n); if (fill != null) Array.Clear(fill, to, n); }
                    else if (n > 1) { Buffer.BlockCopy(c.Id, from, id, to, n); if (fill != null) Buffer.BlockCopy(c.Fill, from, fill, to, n); }
                    else { id[to] = c.Id[from]; if (fill != null) fill[to] = c.Fill[from]; }
                }
            }
        }

        /// <summary>Grid walk (Amanatides and Woo). Returns true with the cell that was hit and the face normal.</summary>
        public bool Ray(float ox, float oy, float oz, float dx, float dy, float dz, float max, out int x, out int y, out int z, out int nx, out int ny, out int nz)
        {
            x = (int)Math.Floor(ox); y = (int)Math.Floor(oy); z = (int)Math.Floor(oz); nx = ny = nz = 0; int sx = Math.Sign(dx), sy = Math.Sign(dy), sz = Math.Sign(dz);
            float ix = sx == 0 ? float.MaxValue : Math.Abs(1/dx), iy = sy == 0 ? float.MaxValue : Math.Abs(1/dy), iz = sz == 0 ? float.MaxValue : Math.Abs(1/dz);
            float tx = sx == 0 ? float.MaxValue : (sx > 0 ? x+1-ox : ox-x)*ix, ty = sy == 0 ? float.MaxValue : (sy > 0 ? y+1-oy : oy-y)*iy, tz = sz == 0 ? float.MaxValue : (sz > 0 ? z+1-oz : oz-z)*iz, t = 0;
            while (t <= max) { if (Solid(x, y, z)) return true; if (tx < ty && tx < tz) { x += sx; t = tx; tx += ix; nx = -sx; ny = nz = 0; } else if (ty < tz) { y += sy; t = ty; ty += iy; ny = -sy; nx = nz = 0; } else { z += sz; t = tz; tz += iz; nz = -sz; nx = ny = 0; } }
            return false;
        }
    }
}
