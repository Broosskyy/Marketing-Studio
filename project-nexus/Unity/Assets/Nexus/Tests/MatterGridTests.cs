using System;
using System.Collections.Generic;
using NUnit.Framework;

namespace Nexus.Tests
{
    /// <summary>The general grid must give the Terraces of version 0.2.4 bit for bit. The numbers were taken from the old code before it was replaced.</summary>
    public class MatterGridTests
    {
        const ulong Seed = 14695981039346656037UL, Prime = 1099511628211UL;
        static ulong H(ulong h, byte[] b) { foreach (byte x in b) h = (h^x)*Prime; return h; }

        [Test] public void TheTerracesAreTheSameAsBefore()
        {
            var w = new VoxelWorld(); ulong c = Seed;
            for (int y = 0; y < VoxelWorld.Y; y++) for (int z = 0; z < VoxelWorld.Z; z++) for (int x = 0; x < VoxelWorld.X; x++) c = (c^(byte)w[x, y, z])*Prime;
            Assert.AreEqual("d97f2ae99b7f376c", c.ToString("x16"), "cells");
            var r = new Random(5);
            for (int i = 0; i < 3000; i++) { int x = r.Next(-1, 65), y = r.Next(-1, 49), z = r.Next(-1, 65); if (r.Next(3) == 0) w.Set(x, y, z, (Block)r.Next(12)); else w.Mine(x, y, z); }
            string s = w.Save(); ulong t = Seed; foreach (char k in s) t = (t^k)*Prime;
            Assert.AreEqual("f5758b93305aaea4 6637 1368 48", $"{t:x16} {s.Length} {w.Edits} {w.Dirty.Count}", "save");
            ulong m = Seed; int v = 0;
            for (int i = 0; i < 48; i++)
            {
                var d = w.Build(i);
                foreach (float f in d.Pos) m = H(m, BitConverter.GetBytes(f)); foreach (float f in d.Nrm) m = H(m, BitConverter.GetBytes(f)); foreach (float f in d.Uv) m = H(m, BitConverter.GetBytes(f));
                foreach (byte b in d.Col) m = (m^b)*Prime; foreach (int q in d.Idx) m = H(m, BitConverter.GetBytes(q));
                v += d.Pos.Count/3;
            }
            Assert.AreEqual("9800c7114e2a7a8f 88624", $"{m:x16} {v}", "mesh");
            ulong u = Seed;
            for (int i = 0; i < 400; i++)
            {
                bool hit = w.Ray((float)r.NextDouble()*64, (float)r.NextDouble()*48, (float)r.NextDouble()*64, (float)r.NextDouble()-.5f, (float)r.NextDouble()-.5f, (float)r.NextDouble()-.5f, 40, out int x, out int y, out int z, out int nx, out int ny, out int nz);
                u = (u^(ulong)(hit ? x*7919+y*104729+z*1299709+nx*3+ny*5+nz*7+99 : 1))*Prime;
            }
            Assert.AreEqual("0bf67bb00e50fbaa", u.ToString("x16"), "ray");
            var again = new VoxelWorld(); Assert.IsTrue(again.Load(s)); Assert.AreEqual(s, again.Save());
        }

        [Test] public void KeysCoverNegativePlaces()
        {
            foreach (var (x, y, z) in new[] { (0, 0, 0), (-1, -1, -1), (1048575, -1048576, 7), (-30000, 12, 99999) })
            {
                MatterGrid.Unkey(MatterGrid.Key(x, y, z), out int a, out int b, out int c);
                Assert.AreEqual((x, y, z), (a, b, c));
            }
        }

        /// <summary>Ground for tests: solid below a height, wavy when smooth.</summary>
        public sealed class Plain : IGround
        {
            readonly int size; readonly bool wavy;
            public Plain(int size = 4, bool wavy = false) { this.size = size; this.wavy = wavy; }
            public string Id => "plain"; public int Version => 1;
            public (int x, int y, int z) Low => (-size, -1, -size); public (int x, int y, int z) High => (size, 3, size);
            public void Fill(int cx, int cy, int cz, byte[] id, byte[] fill)
            {
                for (int y = 0; y < 16; y++) for (int z = 0; z < 16; z++) for (int x = 0; x < 16; x++)
                {
                    int wy = cy*16+y; float top = wavy ? 6+3*(float)Math.Sin((cx*16+x)*.2f)+2*(float)Math.Cos((cz*16+z)*.17f) : 8;
                    int f = (int)Math.Max(0, Math.Min(255, (top-wy)*255)); if (f == 0) continue;
                    int i = MatterGrid.At(x, y, z); id[i] = Matters.Get(wy < -14 ? "bedrock" : wy > top-3 ? "dirt" : "stone").Net; fill[i] = (byte)f;
                }
            }
        }

        [Test] public void SmoothGroundIsClosedAndFacesOutwards()
        {
            var g = new MatterGrid(new Plain(2, true)); var id = new byte[MatterGrid.Padded]; var fill = new byte[MatterGrid.Padded];
            for (int x = 0; x < 9; x++) for (int y = 0; y < 9; y++) for (int z = 0; z < 9; z++) if ((x-4)*(x-4)+(y-4)*(y-4)+(z-4)*(z-4) < 15) g.Set(x-4, y-1, z-4, 0);   // a hole across eight chunks
            var edges = new Dictionary<(long, long), int>(); var m = new MatterMesh(); int tris = 0;
            long Key(MatterCorner c) => ((long)Math.Round(c.X*512)+(1 << 19) << 40) | ((long)Math.Round(c.Y*512)+(1 << 19) << 20) | ((long)Math.Round(c.Z*512)+(1 << 19));
            for (int cx = -2; cx < 2; cx++) for (int cy = -1; cy < 3; cy++) for (int cz = -2; cz < 2; cz++)
            {
                g.Padding(cx, cy, cz, id, fill); m.Smooth(id, fill, cx*16, cy*16, cz*16);
                for (int i = 0; i < m.Indices; i += 3)
                {
                    var a = m.Corners[m.Index[i]]; var b = m.Corners[m.Index[i+1]]; var c = m.Corners[m.Index[i+2]]; tris++;
                    float ux = b.X-a.X, uy = b.Y-a.Y, uz = b.Z-a.Z, vx = c.X-a.X, vy = c.Y-a.Y, vz = c.Z-a.Z, nx = uy*vz-uz*vy, ny = uz*vx-ux*vz, nz = ux*vy-uy*vx, l = (float)Math.Sqrt(nx*nx+ny*ny+nz*nz);
                    if (l > .02f) Assert.Greater((nx*(a.NX+b.NX+c.NX)+ny*(a.NY+b.NY+c.NY)+nz*(a.NZ+b.NZ+c.NZ))/l, -.6f, "face turned inwards");
                    foreach (var (p, q) in new[] { (a, b), (b, c), (c, a) }) { var k = (Key(p), Key(q)); if (k.Item1 == k.Item2) continue; if (edges.TryGetValue((k.Item2, k.Item1), out int n) && n > 0) edges[(k.Item2, k.Item1)] = n-1; else { edges.TryGetValue(k, out int e); edges[k] = e+1; } }
                }
            }
            int open = 0; float rim = 31.4f;
            foreach (var e in edges) if (e.Value > 0) { float x = ((e.Key.Item1 >> 40)-(1 << 19))/512f, z = ((e.Key.Item1&0xFFFFF)-(1 << 19))/512f; if (Math.Abs(x) < rim && Math.Abs(z) < rim) open++; }
            Assert.Greater(tris, 3000); Assert.AreEqual(0, open, "edges without a neighbour inside the world");
        }

        [Test] public void WorkedMatterKeepsItsEdgesOnSmoothGround()
        {
            byte brick = Matters.Get("brick").Net, stone = Matters.Get("stone").Net; var id = new byte[MatterGrid.Padded]; var fill = new byte[MatterGrid.Padded]; var m = new MatterMesh();
            float Farthest(byte what)
            {
                var g = new MatterGrid(new Plain()); for (int x = 3; x < 9; x++) for (int y = 9; y < 14; y++) g.Set(x, y, 5, what); g.Padding(0, 0, 0, id, fill); m.Smooth(id, fill, 0, 0, 0);
                float d = 99; for (int i = 0; i < m.Count; i++) { var c = m.Corners[i]; if (c.Y > 10) d = Math.Min(d, Math.Abs(c.X-9)+Math.Abs(c.Y-14)+Math.Abs(c.Z-6)); } return d;
            }
            Assert.Less(Farthest(brick), .001f, "the corner of a brick wall is a corner"); for (int i = 0; i < m.Count; i++) if (m.Corners[i].Y > 10 && m.Corners[i].V != 0) Assert.AreEqual(2, m.Corners[i].V, "masonry");
            Assert.Greater(Farthest(stone), .2f, "the corner of a natural rock is round");
        }

        [Test] public void ChangesSurviveUnloading()
        {
            var g = new MatterGrid(new Plain()); g.Set(3, 7, 3, 0); g.Set(3, 8, 3, 19); g.Set(-5, 8, -5, 15, 100); Assert.AreEqual(3, g.Edits);
            g.Drop(0, 0, 0); g.Drop(-1, 0, -1); Assert.IsFalse(g.Has(0, 0, 0));
            Assert.AreEqual(0, g.Id(3, 7, 3)); Assert.AreEqual(19, g.Id(3, 8, 3)); Assert.AreEqual(MatterGrid.Pack(15, 100), g.Cell(-5, 8, -5));
            Assert.AreEqual(Matters.Get("dirt").Net, (byte)g.Fresh(3, 7, 3)); g.Set(3, 7, 3, Matters.Get("dirt").Net); g.Set(3, 8, 3, 0); g.Set(-5, 8, -5, 0); Assert.AreEqual(0, g.Edits);
        }
    }
}
