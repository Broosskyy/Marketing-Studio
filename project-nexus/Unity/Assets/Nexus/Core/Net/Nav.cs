using System;
using System.Collections.Generic;

namespace Nexus.Net
{
    /// <summary>Walkable points of an arena on a two metre grid with walk, drop and jump links. Built once from the solids, read-only afterwards.</summary>
    public sealed class Nav
    {
        public const float Cell = 2;
        const float R = .45f, H = 1.8f, JumpUp = 2.1f, DropDown = 7;
        public readonly V3[] Points;
        public readonly int[][] Links;
        /// <summary>Links that need a jump, same order as Links.</summary>
        public readonly bool[][] Jumps;
        readonly Dictionary<int, List<int>> cells = new Dictionary<int, List<int>>();
        readonly Arena a;
        readonly int nx, nz;

        public Nav(Arena arena)
        {
            a = arena;
            nx = (int)(a.HalfX*2/Cell);
            nz = (int)(a.HalfZ*2/Cell);
            var pts = new List<V3>();
            for (int z = 0; z < nz; z++)
                for (int x = 0; x < nx; x++) Column(x, z, pts);
            Points = pts.ToArray();
            Links = new int[Points.Length][];
            Jumps = new bool[Points.Length][];
            for (int z = 0; z < nz; z++)
                for (int x = 0; x < nx; x++)
                    if (cells.TryGetValue(z*nx+x, out var c))
                        foreach (int i in c) Connect(i, x, z);
        }

        void Column(int x, int z, List<V3> pts)
        {
            float px = (x+.5f)*Cell-a.HalfX, pz = (z+.5f)*Cell-a.HalfZ, limit = 60;
            var l = new List<int>();
            for (int k = 0; k < 6; k++)
            {
                float y = a.Floor(px, pz, .05f, limit);
                if (y < -100) break;
                limit = y-.6f;
                // The wider footprint may stand on a neighbour that is a little higher.
                float stand = a.Floor(px, pz, R, y+Arena.Step);
                if (!a.Free(px, stand, pz, R, H)) continue;
                l.Add(pts.Count);
                pts.Add(new V3(px, stand, pz));
            }
            if (l.Count > 0) cells[z*nx+x] = l;
        }

        void Connect(int i, int x, int z)
        {
            var to = new List<int>();
            var jump = new List<bool>();
            for (int dz = -1; dz <= 1; dz++)
                for (int dx = -1; dx <= 1; dx++)
                {
                    if (dx == 0 && dz == 0 || x+dx < 0 || z+dz < 0 || x+dx >= nx || z+dz >= nz) continue;
                    if (!cells.TryGetValue((z+dz)*nx+x+dx, out var c)) continue;
                    foreach (int j in c)
                    {
                        int kind = Way(Points[i], Points[j]);
                        if (kind < 0) continue;
                        to.Add(j);
                        jump.Add(kind == 1);
                    }
                }
            Links[i] = to.ToArray();
            Jumps[i] = jump.ToArray();
        }

        /// <summary>0 walk or drop, 1 jump, -1 no way.</summary>
        int Way(V3 p, V3 q)
        {
            float up = q.Y-p.Y;
            if (up > JumpUp || up < -DropDown) return -1;
            float y = p.Y;
            bool jump = false;
            const int n = 5;
            for (int k = 1; k <= n; k++)
            {
                float t = k/(float)n, x = p.X+(q.X-p.X)*t, z = p.Z+(q.Z-p.Z)*t;
                float f = a.Floor(x, z, R, y+Arena.Step), high = a.Floor(x, z, R, y+JumpUp);
                if (high > f+.01f && !a.Free(x, f, z, R, H))
                {
                    jump = true;
                    f = high;
                }
                if (f < y-DropDown || !a.Free(x, f, z, R, H)) return -1;
                // While dropping the body still passes at the old height.
                if (f < y-Arena.Step && !a.Free(x, y, z, R, H)) return -1;
                if (jump && a.Ceiling(x, y, z, R) < f+H) return -1;
                y = f;
            }
            if (MathF.Abs(y-q.Y) > Arena.Step) return -1;
            return jump ? 1 : 0;
        }

        public int Nearest(V3 p)
        {
            int cx = (int)((p.X+a.HalfX)/Cell), cz = (int)((p.Z+a.HalfZ)/Cell), best = -1;
            float score = 1e9f;
            for (int ring = 0; ring < 4 && best < 0; ring++)
                for (int z = cz-ring; z <= cz+ring; z++)
                    for (int x = cx-ring; x <= cx+ring; x++)
                    {
                        if (x < 0 || z < 0 || x >= nx || z >= nz || !cells.TryGetValue(z*nx+x, out var c)) continue;
                        foreach (int i in c)
                        {
                            V3 d = Points[i]-p;
                            float s = d.X*d.X+d.Z*d.Z+d.Y*d.Y*6;
                            if (s >= score) continue;
                            score = s;
                            best = i;
                        }
                    }
            return best;
        }
    }

    /// <summary>A* over a Nav. Holds its own working memory, so every thread or match needs its own.</summary>
    public sealed class Finder
    {
        public readonly Nav Nav;
        readonly float[] cost, guess;
        readonly int[] from, stamp, heap, back;
        int run, count;

        public Finder(Nav nav)
        {
            Nav = nav;
            int n = nav.Points.Length;
            cost = new float[n];
            guess = new float[n];
            from = new int[n];
            stamp = new int[n];
            heap = new int[n*9+16];
            back = new int[n+1];
        }

        /// <summary>Fills the path from start to goal, both included. Returns the number of points, 0 when there is no way.</summary>
        public int Find(int start, int goal, int[] path)
        {
            if (start < 0 || goal < 0) return 0;
            run++;
            count = 0;
            cost[start] = 0;
            from[start] = -1;
            stamp[start] = run;
            guess[start] = 0;
            Push(start);
            while (count > 0)
            {
                int i = Pop();
                if (i == goal) return Trace(goal, path);
                var links = Nav.Links[i];
                for (int k = 0; k < links.Length; k++)
                {
                    int j = links[k];
                    V3 d = Nav.Points[j]-Nav.Points[i];
                    float c = cost[i]+d.Length+(Nav.Jumps[i][k] ? 2.5f : 0);
                    if (stamp[j] == run && c >= cost[j]-.001f) continue;
                    stamp[j] = run;
                    cost[j] = c;
                    from[j] = i;
                    guess[j] = c+(Nav.Points[goal]-Nav.Points[j]).Length;
                    Push(j);
                }
            }
            return 0;
        }

        int Trace(int goal, int[] path)
        {
            int n = 0;
            for (int i = goal; i >= 0 && n < back.Length; i = from[i]) back[n++] = i;
            int m = Math.Min(n, path.Length);
            for (int k = 0; k < m; k++) path[k] = back[n-1-k];
            return m;
        }

        void Push(int v)
        {
            if (count >= heap.Length) return;
            int i = count++;
            while (i > 0)
            {
                int p = (i-1)/2;
                if (guess[heap[p]] <= guess[v]) break;
                heap[i] = heap[p];
                i = p;
            }
            heap[i] = v;
        }

        int Pop()
        {
            int top = heap[0], v = heap[--count], i = 0;
            while (true)
            {
                int c = i*2+1;
                if (c >= count) break;
                if (c+1 < count && guess[heap[c+1]] < guess[heap[c]]) c++;
                if (guess[heap[c]] >= guess[v]) break;
                heap[i] = heap[c];
                i = c;
            }
            if (count > 0) heap[i] = v;
            return top;
        }
    }
}
