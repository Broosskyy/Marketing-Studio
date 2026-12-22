using System;
using System.Collections.Generic;

namespace Nexus
{
    /// <summary>
    /// "Lamplighter", the playable machine in the arcade hall. A keeper runs through a dark hedge maze and lights every lantern
    /// while shades hunt by different rules. A flare bottle drives them off for a moment. Pure grid logic, drawn elsewhere.
    /// </summary>
    public sealed class Lamplighter
    {
        public const int W = 19, H = 15;
        public enum Tile : byte { Path, Wall, Lamp, Lit, Flare }
        public struct Walker { public int X, Y, Dx, Dy; public float T; public int Kind; public bool Home; public float Wait; public float Px => X+Dx*T; public float Py => Y+Dy*T; }
        public readonly Tile[,] Map = new Tile[W, H];
        public Walker Keeper; public Walker[] Shades = new Walker[0];
        public int Score, Lives = 3, Level = 1, Lamps; public float Flare; public bool Over, Won; public string Sound;   // Sound is consumed by the presenter
        readonly Random rng; int wantX, wantY; float grace, clock; bool Stray => clock%13 > 8.5f;   // shades lose the scent at intervals
        public const int WinLevel = 2;

        public Lamplighter(int seed = 1) { rng = new Random(seed); Build(); }

        void Build()
        {
            // Depth-first maze on odd cells, mirrored, then opened up so that there are loops everywhere.
            for (int x = 0; x < W; x++) for (int y = 0; y < H; y++) Map[x, y] = Tile.Wall;
            var st = new Stack<(int, int)>(); int half = W/2; st.Push((1, 1)); Map[1, 1] = Tile.Lamp; int[] dx = { 2, -2, 0, 0 }, dy = { 0, 0, 2, -2 };
            while (st.Count > 0)
            {
                var (x, y) = st.Peek(); var open = new List<int>(); for (int d = 0; d < 4; d++) { int a = x+dx[d], b = y+dy[d]; if (a > 0 && a <= half && b > 0 && b < H-1 && Map[a, b] == Tile.Wall) open.Add(d); }
                if (open.Count == 0) { st.Pop(); continue; } int k = open[rng.Next(open.Count)]; Map[x+dx[k]/2, y+dy[k]/2] = Tile.Lamp; Map[x+dx[k], y+dy[k]] = Tile.Lamp; st.Push((x+dx[k], y+dy[k]));
            }
            for (int x = 0; x < half; x++) for (int y = 0; y < H; y++) Map[W-1-x, y] = Map[x, y];
            for (int y = 1; y < H-1; y += 4) Map[half, y] = Tile.Lamp;
            for (int x = 1; x < W-1; x++) for (int y = 1; y < H-1; y++)   // remove dead ends
                if (Map[x, y] != Tile.Wall && Exits(x, y) == 1) { var o = new List<int>(); for (int d = 0; d < 4; d++) { int a = x+dx[d]/2, b = y+dy[d]/2; if (a > 0 && a < W-1 && b > 0 && b < H-1 && Map[a, b] == Tile.Wall && Map[x+dx[d], y+dy[d]] != Tile.Wall) o.Add(d); } if (o.Count > 0) { int k = o[rng.Next(o.Count)]; Map[x+dx[k]/2, y+dy[k]/2] = Tile.Lamp; Map[W-1-x-dx[k]/2, y+dy[k]/2] = Tile.Lamp; } }
            Connect();
            foreach (var (x, y) in new[] { (1, 1), (W-2, 1), (1, H-2), (W-2, H-2) }) Map[x, y] = Tile.Flare;
            Lamps = 0; foreach (var t in Map) if (t == Tile.Lamp) Lamps++; Place();
        }
        int Exits(int x, int y) => (Free(x+1, y) ? 1 : 0)+(Free(x-1, y) ? 1 : 0)+(Free(x, y+1) ? 1 : 0)+(Free(x, y-1) ? 1 : 0);
        public bool Free(int x, int y) => x >= 0 && y >= 0 && x < W && y < H && Map[x, y] != Tile.Wall;
        void Connect() { var d = Distances(1, 1); for (int x = 1; x < W-1; x++) for (int y = 1; y < H-1; y++) if (Map[x, y] != Tile.Wall && d[x, y] < 0) Map[x, y] = Tile.Wall; }
        int[,] Distances(int sx, int sy)
        {
            var d = new int[W, H]; for (int x = 0; x < W; x++) for (int y = 0; y < H; y++) d[x, y] = -1; var q = new Queue<(int, int)>(); q.Enqueue((sx, sy)); d[sx, sy] = 0;
            while (q.Count > 0) { var (x, y) = q.Dequeue(); foreach (var (a, b) in new[] { (x+1, y), (x-1, y), (x, y+1), (x, y-1) }) if (Free(a, b) && d[a, b] < 0) { d[a, b] = d[x, y]+1; q.Enqueue((a, b)); } } return d;
        }
        void Place()
        {
            var far = Distances(1, H-2); Keeper = new Walker { X = 1, Y = H-2 }; int n = Math.Min(4, 1+Level*2-(Level > 1 ? 1 : 0)); var cells = new List<(int d, int x, int y)>(); for (int x = 0; x < W; x++) for (int y = 0; y < H; y++) if (far[x, y] > 14) cells.Add((far[x, y], x, y)); cells.Sort((a, b) => b.d.CompareTo(a.d));
            Shades = new Walker[n]; for (int i = 0; i < n; i++) { var c = cells[Math.Min(cells.Count-1, i*cells.Count/(n+1))]; Shades[i] = new Walker { X = c.x, Y = c.y, Kind = i, Wait = 1+i*1.5f }; } grace = 1.2f; Flare = 0; wantX = wantY = 0;
        }
        public void Steer(float x, float y) { if (Math.Abs(x) < .4f && Math.Abs(y) < .4f) return; if (Math.Abs(x) > Math.Abs(y)) { wantX = Math.Sign(x); wantY = 0; } else { wantX = 0; wantY = Math.Sign(y); } }

        public void Tick(float dt)
        {
            if (Over) return; dt = Math.Min(dt, .1f); if (grace > 0) { grace -= dt; return; } clock += dt; Flare = Math.Max(0, Flare-dt); Move(ref Keeper, dt*(5.6f+.2f*Level), true);
            for (int i = 0; i < Shades.Length; i++)
            {
                ref var s = ref Shades[i]; if (s.Wait > 0) { s.Wait -= dt; continue; } Move(ref s, dt*(Flare > 0 ? 2.6f : 3.0f+.4f*Level), false);
                float dx = s.Px-Keeper.Px, dy = s.Py-Keeper.Py; if (dx*dx+dy*dy > .45f) continue;
                if (Flare > 0) { Score += 200; Sound = "arc_hit"; s = new Walker { X = W/2-(W/2+1)%2, Y = 1, Kind = s.Kind, Wait = 4 }; while (!Free(s.X, s.Y)) { s.X--; if (s.X < 1) { s.X = W-2; s.Y++; } } }
                else { Lives--; Sound = "arc_lose"; if (Lives <= 0) { Over = true; Won = false; } else Place(); return; }
            }
        }
        void Move(ref Walker w, float step, bool keeper)
        {
            while (step > 0)
            {
                if (w.T == 0)
                {
                    if (keeper) { if ((wantX != 0 || wantY != 0) && Free(w.X+wantX, w.Y+wantY)) { w.Dx = wantX; w.Dy = wantY; } if (!Free(w.X+w.Dx, w.Y+w.Dy) || (w.Dx == 0 && w.Dy == 0)) { w.Dx = w.Dy = 0; return; } }
                    else Think(ref w);
                    if (w.Dx == 0 && w.Dy == 0) return;
                }
                else if (keeper && (wantX == -w.Dx && wantY == -w.Dy) && (wantX != 0 || wantY != 0)) { w.X += w.Dx; w.Y += w.Dy; w.Dx = -w.Dx; w.Dy = -w.Dy; w.T = 1-w.T; }   // turn around at once
                float s = Math.Min(step, 1-w.T); w.T += s; step -= s; if (w.T >= .9999f) { w.X += w.Dx; w.Y += w.Dy; w.T = 0; if (keeper) Eat(w.X, w.Y); if (Over) return; }
            }
        }
        void Eat(int x, int y)
        {
            if (Map[x, y] == Tile.Lamp) { Map[x, y] = Tile.Lit; Lamps--; Score += 10; Sound = "arc_eat"; }
            else if (Map[x, y] == Tile.Flare) { Map[x, y] = Tile.Path; Flare = 6; Score += 50; Sound = "arc_blip"; }
            if (Lamps > 0) return; if (Level >= WinLevel) { Over = Won = true; Score += 1000; Sound = "arc_win"; } else { Level++; Score += 500; Sound = "arc_level"; Build(); }
        }
        void Think(ref Walker s)
        {
            int tx = Keeper.X, ty = Keeper.Y;
            if (Flare > 0) { tx = 2*s.X-tx; ty = 2*s.Y-ty; }
            else if (Stray) { tx = s.Kind%2 == 0 ? 1 : W-2; ty = s.Kind < 2 ? 1 : H-2; }
            else if (s.Kind == 1) { tx += Keeper.Dx*4; ty += Keeper.Dy*4; }                    // cuts the keeper off
            else if (s.Kind == 2 && Math.Abs(s.X-tx)+Math.Abs(s.Y-ty) < 5) { tx = 1; ty = 1; }  // loses its nerve up close
            else if (s.Kind == 3) { tx = rng.Next(W); ty = rng.Next(H); }
            int best = int.MaxValue, bx = 0, by = 0; foreach (var (a, b) in new[] { (1, 0), (-1, 0), (0, 1), (0, -1) }) { if (!Free(s.X+a, s.Y+b) || (a == -s.Dx && b == -s.Dy && Exits(s.X, s.Y) > 1)) continue; int q = (s.X+a-tx)*(s.X+a-tx)+(s.Y+b-ty)*(s.Y+b-ty); if (q < best) { best = q; bx = a; by = b; } }
            s.Dx = bx; s.Dy = by;
        }
    }
}
