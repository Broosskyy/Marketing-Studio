using System;
using System.Collections.Generic;
using System.Text;
using Nexus.Net;

namespace Nexus
{
    /// <summary>
    /// Saves and network messages of matter. A save holds only what differs from the ground, as runs of equal cells, with a version, the name and
    /// version of the ground and a checksum. A message is either the request itself, which every receiver carries out alike, or the changed cells.
    /// </summary>
    public static class MatterWire
    {
        public const int Version = 1;
        static readonly uint[] crc = Table();
        static uint[] Table() { var t = new uint[256]; for (uint i = 0; i < 256; i++) { uint c = i; for (int k = 0; k < 8; k++) c = (c&1) != 0 ? 0xEDB88320^c >> 1 : c >> 1; t[i] = c; } return t; }
        public static uint Crc(byte[] b, int n) { uint c = 0xFFFFFFFF; for (int i = 0; i < n; i++) c = crc[(c^b[i])&255]^c >> 8; return c^0xFFFFFFFF; }

        // ---- small numbers in few bytes
        sealed class Pen
        {
            public readonly List<byte> To = new List<byte>();
            public void U(ulong v) { while (v >= 128) { To.Add((byte)(v|128)); v >>= 7; } To.Add((byte)v); }
            public void S(long v) => U((ulong)(v << 1^v >> 63));
            public void T(string s) { var b = Encoding.UTF8.GetBytes(s ?? ""); U((ulong)b.Length); To.AddRange(b); }
            public void D(double v) => S((long)Math.Round(Math.Min(v, 1e15)*1000));
            public void Of(Stock s) { int n = 0; foreach (var _ in s.All) n++; U((ulong)n); foreach (var g in s.All) { To.Add(g.Key); U((ulong)g.Value); } }
        }
        sealed class Eye
        {
            readonly byte[] b; int at; readonly int end; public bool Bad;
            public Eye(byte[] b, int end) { this.b = b; this.end = end; }
            public bool Over => at >= end;
            public byte B() { if (at >= end) { Bad = true; return 0; } return b[at++]; }
            public ulong U() { ulong v = 0; for (int s = 0; s < 64; s += 7) { byte x = B(); v |= (ulong)(x&127) << s; if (x < 128) return v; } Bad = true; return 0; }
            public long S() { ulong v = U(); return (long)(v >> 1)^-(long)(v&1); }
            public int I(int max) { ulong v = U(); if (v > (ulong)max) { Bad = true; return 0; } return (int)v; }
            public string T() { int n = I(4096); if (at+n > end) { Bad = true; return ""; } at += n; return Encoding.UTF8.GetString(b, at-n, n); }
            public double D() => S()/1000.0;
            public void Of(Stock s) { int n = I(255); for (int i = 0; i < n && !Bad; i++) { byte m = B(); ulong g = U(); if (m == 0 || !Matters.Has(m) || g == 0 || g > 1UL << 50) Bad = true; else s.Add(m, (long)g); } }
        }

        /// <summary>Changed cells of a chunk as runs: distance, length when longer than one, kind, fill where the ground is smooth.</summary>
        static void Runs(Pen p, List<KeyValuePair<int, ushort>> cells, bool cubes)
        {
            var runs = new List<(int at, int n, ushort v)>();
            foreach (var c in cells) { int k = runs.Count-1; if (k >= 0 && runs[k].at+runs[k].n == c.Key && runs[k].v == c.Value) runs[k] = (runs[k].at, runs[k].n+1, c.Value); else runs.Add((c.Key, 1, c.Value)); }
            p.U((ulong)runs.Count); int last = 0;
            foreach (var r in runs)
            {
                p.U((ulong)(r.at-last) << 1|(r.n > 1 ? 1UL : 0)); if (r.n > 1) p.U((ulong)r.n);
                p.To.Add((byte)r.v); if (!cubes && (byte)r.v != 0) p.To.Add((byte)(r.v >> 8));
                last = r.at+r.n;
            }
        }
        static List<KeyValuePair<int, ushort>> Runs(Eye e, bool cubes)
        {
            var l = new List<KeyValuePair<int, ushort>>(); int n = e.I(MatterGrid.Cells), at = 0;
            for (int i = 0; i < n && !e.Bad; i++)
            {
                ulong head = e.U(); int len = (head&1) != 0 ? e.I(MatterGrid.Cells) : 1; if (head >> 1 > MatterGrid.Cells) { e.Bad = true; break; }
                at += (int)(head >> 1); byte id = e.B(); int fill = id == 0 ? 0 : cubes ? 255 : e.B();
                if (at+len > MatterGrid.Cells || !Matters.Has(id) || id != 0 && fill == 0) { e.Bad = true; break; }
                for (int k = 0; k < len; k++) l.Add(new KeyValuePair<int, ushort>(at+k, MatterGrid.Pack(id, fill)));
                at += len;
            }
            return l;
        }

        // ---- saves
        public static byte[] Save(MatterWorld w)
        {
            var p = new Pen(); p.To.AddRange(new[] { (byte)'N', (byte)'X', (byte)'M', (byte)Version });
            p.T(w.Grid.Ground.Id); p.U((ulong)w.Grid.Ground.Version); p.To.Add(w.Cubes ? (byte)1 : (byte)0);
            p.D(w.Now); p.S(w.Balance); p.S(w.Gone); p.S(w.Grown);
            int n = 0; foreach (var _ in w.Grid.Changes()) n++;
            p.U((ulong)n); foreach (var (cx, cy, cz, cells) in w.Grid.Changes()) { p.S(cx); p.S(cy); p.S(cz); Runs(p, cells, w.Cubes); }
            p.U((ulong)w.Heaps.Count); foreach (var h in w.Heaps) { p.S(h.X); p.S(h.Y); p.S(h.Z); p.T(h.By); p.D(h.From-w.Now); p.D(h.Until-w.Now); p.Of(h.Of); }
            p.U((ulong)w.Debts.Count); foreach (var d in w.Debts) { p.T(d.Key); p.Of(d.Value); }
            var own = new List<Plot>(); foreach (var q in w.Plots.All) if (!q.Guarded) own.Add(q);            // guarded places belong to the realm, not to the save
            p.U((ulong)own.Count);
            foreach (var q in own) { p.T(q.Id); p.T(q.Owner); p.S(q.X0); p.S(q.Y0); p.S(q.Z0); p.U((ulong)(q.X1-q.X0)); p.U((ulong)(q.Y1-q.Y0)); p.U((ulong)(q.Z1-q.Z0)); p.To.Add((byte)q.Others); p.U((ulong)q.Friends.Count); foreach (var f in q.Friends) { p.T(f.Key); p.To.Add((byte)f.Value); } }
            var b = p.To.ToArray(); uint c = Crc(b, b.Length); Array.Resize(ref b, b.Length+4);
            for (int i = 0; i < 4; i++) b[b.Length-4+i] = (byte)(c >> i*8);
            return b;
        }

        /// <summary>Null when it worked, otherwise what is wrong. A save that cannot be read changes nothing.</summary>
        public static string Load(MatterWorld w, byte[] b)
        {
            if (b == null || b.Length < 12 || b[0] != 'N' || b[1] != 'X' || b[2] != 'M') return "not a matter save";
            if (b[3] > Version) return "made by a newer version";
            uint c = 0; for (int i = 0; i < 4; i++) c |= (uint)b[b.Length-4+i] << i*8;
            if (Crc(b, b.Length-4) != c) return "damaged";
            var e = new Eye(b, b.Length-4); for (int i = 0; i < 4; i++) e.B();
            string ground = e.T(); int gv = e.I(1 << 20); bool cubes = e.B() == 1;
            if (ground != w.Grid.Ground.Id || cubes != w.Cubes) return "belongs to other ground: "+ground;
            if (gv != w.Grid.Ground.Version) return "ground has version "+w.Grid.Ground.Version+", the save has "+gv;
            double now = e.D(); long bal = e.S(), gone = e.S(), grown = e.S();
            var chunks = new List<(int, int, int, List<KeyValuePair<int, ushort>>)>(); int n = e.I(1 << 20);
            for (int i = 0; i < n && !e.Bad; i++) { int x = (int)e.S(), y = (int)e.S(), z = (int)e.S(); if (!w.Grid.InChunk(x, y, z)) e.Bad = true; chunks.Add((x, y, z, Runs(e, cubes))); }
            var heaps = new List<Heap>(); n = e.I(1 << 20);
            for (int i = 0; i < n && !e.Bad; i++) { var h = new Heap { X = (int)e.S(), Y = (int)e.S(), Z = (int)e.S(), By = e.T(), From = now+e.D(), Until = now+e.D() }; e.Of(h.Of); heaps.Add(h); }
            var debts = new Dictionary<string, Stock>(); n = e.I(1 << 20);
            for (int i = 0; i < n && !e.Bad; i++) { string who = e.T(); var s = new Stock(); e.Of(s); debts[who] = s; }
            var plots = new List<Plot>(); n = e.I(1 << 16);
            for (int i = 0; i < n && !e.Bad; i++)
            {
                var q = new Plot { Id = e.T(), Owner = e.T(), X0 = (int)e.S(), Y0 = (int)e.S(), Z0 = (int)e.S() }; q.X1 = q.X0+e.I(1 << 20); q.Y1 = q.Y0+e.I(1 << 20); q.Z1 = q.Z0+e.I(1 << 20);
                q.Others = (Right)e.B(); int f = e.I(1000); for (int k = 0; k < f && !e.Bad; k++) { string id = e.T(); q.Friends[id] = (Right)e.B(); } plots.Add(q);
            }
            if (e.Bad || !e.Over) return "does not add up";
            w.Take(now, bal, gone, grown, chunks, heaps, debts, plots);
            return null;
        }
        public static string SaveText(MatterWorld w) => Convert.ToBase64String(Save(w));
        public static string LoadText(MatterWorld w, string s)
        {
            if (string.IsNullOrEmpty(s)) return null;
            try { return Load(w, Convert.FromBase64String(s)); } catch (FormatException) { return "not base 64"; }
        }

        // ---- requests: 1/16 m, about 17 bytes
        public static void Write(BitWriter w, in MatterAsk a)
        {
            w.UInt((uint)a.Do, 4); w.SInt(Six(a.At.X), 25); w.SInt(Six(a.At.Y), 25); w.SInt(Six(a.At.Z), 25); w.UInt((uint)Math.Min(255, Six(a.Radius)), 8); w.UInt((uint)Math.Min(1023, a.Force), 10);
            w.Byte(a.Matter); w.UInt((uint)a.Treat, 2); w.UInt(a.Turns, 2); w.UInt(a.Seq, 20); w.Bool(a.Shape != null); if (a.Shape != null) w.Text(a.Shape);
        }
        public static MatterAsk Read(BitReader r)
        {
            var a = new MatterAsk { Do = (MatterDo)r.UInt(4), At = new V3(r.SInt(25)/16f, r.SInt(25)/16f, r.SInt(25)/16f), Radius = r.UInt(8)/16f, Force = (int)r.UInt(10), Matter = (byte)r.Byte(), Treat = (Treat)r.UInt(2), Turns = (byte)r.UInt(2), Seq = r.UInt(20) };
            if (r.Bool()) a.Shape = r.Text();
            return a;
        }
        /// <summary>What the other side will understand, so that client and server work with the same numbers.</summary>
        public static MatterAsk Rounded(MatterAsk a) { a.At = new V3(Six(a.At.X)/16f, Six(a.At.Y)/16f, Six(a.At.Z)/16f); a.Radius = Math.Min(255, Six(a.Radius))/16f; a.Force = Math.Min(1023, a.Force); return a; }
        static int Six(float v) => (int)MathF.Floor(v*16+.5f);

        // ---- changed cells
        /// <summary>The last state of every cell a deed touched, chunk by chunk.</summary>
        public static byte[] Delta(MatterDeed d, bool cubes)
        {
            var by = new SortedDictionary<long, SortedDictionary<int, ushort>>();
            foreach (var c in d.Cells) { long k = MatterGrid.Key(c.X >> 4, c.Y >> 4, c.Z >> 4); if (!by.TryGetValue(k, out var l)) by[k] = l = new SortedDictionary<int, ushort>(); l[MatterGrid.At(c.X, c.Y, c.Z)] = c.After; }
            var p = new Pen(); p.U((ulong)by.Count);
            foreach (var q in by) { MatterGrid.Unkey(q.Key, out int x, out int y, out int z); p.S(x); p.S(y); p.S(z); Runs(p, new List<KeyValuePair<int, ushort>>(q.Value), cubes); }
            return p.To.ToArray();
        }
        /// <summary>For a client that only shows: writes the cells without rules. False when the message is damaged.</summary>
        public static bool Apply(MatterGrid g, byte[] b, bool cubes)
        {
            var e = new Eye(b, b.Length); int n = e.I(4096); var all = new List<(int x, int y, int z, List<KeyValuePair<int, ushort>> l)>();
            for (int i = 0; i < n && !e.Bad; i++) { int x = (int)e.S(), y = (int)e.S(), z = (int)e.S(); if (!g.InChunk(x, y, z)) return false; all.Add((x, y, z, Runs(e, cubes))); }
            if (e.Bad || !e.Over) return false;
            foreach (var c in all) foreach (var k in c.l) g.Set(c.x*16+(k.Key&15), c.y*16+(k.Key >> 8), c.z*16+(k.Key >> 4&15), (byte)k.Value, k.Value >> 8);
            return true;
        }
    }

    public sealed partial class MatterWorld
    {
        internal void Take(double now, long bal, long gone, long grown, List<(int x, int y, int z, List<KeyValuePair<int, ushort>> l)> chunks, List<Heap> heaps, Dictionary<string, Stock> debts, List<Plot> plots)
        {
            Grid.Reset(); foreach (var c in chunks) Grid.Lay(c.x, c.y, c.z, c.l);
            Now = now; Balance = bal; Gone = gone; Grown = grown; Heaps.Clear(); foreach (var h in heaps) { h.Id = heapNext++; Heaps.Add(h); }
            Debts.Clear(); foreach (var d in debts) Debts[d.Key] = d.Value;
            foreach (var p in new List<Plot>(Plots.All)) if (!p.Guarded) Plots.Remove(p);
            foreach (var p in plots) Plots.Add(p);
            History.Clear(); regrow.Clear(); due.Clear(); pace.Clear();
            if (Rules.Regrow > 0) foreach (var c in chunks) foreach (var e in c.l) { int x = c.x*16+(e.Key&15), y = c.y*16+(e.Key >> 8), z = c.z*16+(e.Key >> 4&15); due[MatterGrid.Key(x, y, z)] = Now+Rules.Regrow; regrow.Enqueue((Now+Rules.Regrow, x, y, z)); }
        }

        /// <summary>Everything as the generator made it, for a private place or a test. Bags are not touched.</summary>
        public void Reset() { Grid.Reset(); Balance = Gone = Grown = 0; Heaps.Clear(); Debts.Clear(); History.Clear(); regrow.Clear(); due.Clear(); pace.Clear(); }
    }
}
