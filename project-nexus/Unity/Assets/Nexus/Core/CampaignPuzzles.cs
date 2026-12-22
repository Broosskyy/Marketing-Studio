using System;
using System.Collections.Generic;
using System.Linq;

namespace Nexus
{
    /// <summary>One cube of the falling-block street. Y is the layer, 0 lies on the road.</summary>
    public sealed class Cube
    {
        public int Id, X, Y, Z, Tint;
        /// <summary>Set by whoever shows the cube.</summary>
        public object View;
    }

    /// <summary>One cell of a falling piece.</summary>
    public struct Cell { public int X, Z; public Cell(int x, int z) { X = x; Z = z; } }

    /// <summary>
    /// Rules of the falling blocks: pieces break into cubes when they land, a cube can be shoved along the road,
    /// a row that is filled from house to house vanishes and everything above it sinks by one layer.
    /// </summary>
    public sealed class BlockField
    {
        public readonly int Width, Length, Height;
        readonly Cube[,,] grid;
        readonly List<Cube> cubes = new List<Cube>();
        int nextId;
        public IReadOnlyList<Cube> Cubes => cubes;

        /// <summary>The pieces of the post: stamp, letter, long letter, corner, tray with a bump, and the cross of a parcel string.</summary>
        public static readonly Cell[][] Shapes =
        {
            new[] { new Cell(0, 0) },
            new[] { new Cell(0, 0), new Cell(1, 0) },
            new[] { new Cell(-1, 0), new Cell(0, 0), new Cell(1, 0) },
            new[] { new Cell(0, 0), new Cell(1, 0), new Cell(0, 1) },
            new[] { new Cell(-1, 0), new Cell(0, 0), new Cell(1, 0), new Cell(-1, 1), new Cell(1, 1) },
            new[] { new Cell(0, 0), new Cell(1, 0), new Cell(-1, 0), new Cell(0, 1), new Cell(0, -1) },
        };

        public BlockField(int width = 8, int length = 13, int height = 4)
        {
            Width = width;
            Length = length;
            Height = height;
            grid = new Cube[width, height, length];
        }

        public bool Inside(int x, int z) => x >= 0 && z >= 0 && x < Width && z < Length;
        public Cube At(int x, int y, int z) => Inside(x, z) && y >= 0 && y < Height ? grid[x, y, z] : null;
        public int Top(int x, int z)
        {
            if (!Inside(x, z)) return Height;
            int y = 0;
            while (y < Height && grid[x, y, z] != null) y++;
            return y;
        }
        public int Filled(int z)
        {
            int n = 0;
            for (int x = 0; x < Width; x++) if (grid[x, 0, z] != null) n++;
            return n;
        }

        public static Cell[] Turn(Cell[] shape, int quarter)
        {
            var o = shape;
            for (int i = 0; i < (quarter & 3); i++) o = o.Select(c => new Cell(c.Z, -c.X)).ToArray();
            return o;
        }

        public bool Fits(Cell[] shape, int x, int z, int limit) => shape.All(c => Inside(x+c.X, z+c.Z) && Top(x+c.X, z+c.Z) < Math.Min(limit, Height));

        /// <summary>Lands a piece. Every cell falls onto its own column.</summary>
        public List<Cube> Drop(Cell[] shape, int x, int z, int tint)
        {
            var l = new List<Cube>();
            foreach (var c in shape)
            {
                int cx = x+c.X, cz = z+c.Z;
                int y = Top(cx, cz);
                if (y >= Height || !Inside(cx, cz)) continue;
                var q = new Cube { Id = ++nextId, X = cx, Y = y, Z = cz, Tint = tint };
                grid[cx, y, cz] = q;
                cubes.Add(q);
                l.Add(q);
            }
            return l;
        }

        /// <summary>
        /// Pushes a cube in one of four directions. It slides until something is in the way, until it drops from an edge, or for the given number of steps.
        /// Cubes that lay on top sink down. Returns how far it went.
        /// </summary>
        public int Shove(Cube c, int dx, int dz, int steps)
        {
            if (Math.Abs(dx)+Math.Abs(dz) != 1) return 0;
            int n = 0;
            while (n < steps)
            {
                int x = c.X+dx, z = c.Z+dz;
                if (!Inside(x, z) || Top(x, z) > c.Y) break;
                Lift(c);
                c.X = x;
                c.Z = z;
                int y = Top(x, z);
                bool fell = y < c.Y;
                c.Y = y;
                grid[x, y, z] = c;
                n++;
                if (fell) break;
            }
            return n;
        }

        void Lift(Cube c)
        {
            grid[c.X, c.Y, c.Z] = null;
            for (int y = c.Y+1; y < Height; y++)
            {
                var a = grid[c.X, y, c.Z];
                if (a == null) break;
                grid[c.X, y, c.Z] = null;
                a.Y = y-1;
                grid[c.X, y-1, c.Z] = a;
            }
        }

        public void Remove(Cube c)
        {
            if (!cubes.Remove(c)) return;
            Lift(c);
        }

        public List<int> Full()
        {
            var l = new List<int>();
            for (int z = 0; z < Length; z++) if (Filled(z) == Width) l.Add(z);
            return l;
        }

        /// <summary>Takes the bottom layer of a row away and returns its cubes from left to right.</summary>
        public List<Cube> Clear(int z)
        {
            var l = new List<Cube>();
            for (int x = 0; x < Width; x++) if (grid[x, 0, z] != null) l.Add(grid[x, 0, z]);
            foreach (var c in l) Remove(c);
            return l;
        }

        /// <summary>
        /// Way for someone on foot from a cell to any cell of the goal row. They climb one layer at most and jump down two.
        /// Returns the cells after the start, or null when the street is blocked.
        /// </summary>
        public List<Cell> Path(int x, int z, int goal, Func<int, int, bool> avoid = null) => Path(x, z, new Cell(-1, goal), avoid);
        /// <param name="goal">Cell to reach; a negative X accepts the whole row.</param>
        public List<Cell> Path(int x, int z, Cell goal, Func<int, int, bool> avoid = null)
        {
            var from = new Dictionary<int, int>();
            var open = new Queue<int>();
            int Key(int a, int b) => a*1000+b;
            open.Enqueue(Key(x, z));
            from[Key(x, z)] = -1;
            while (open.Count > 0)
            {
                int k = open.Dequeue();
                int cx = k/1000, cz = k%1000;
                if (cz == goal.Z && (goal.X < 0 || cx == goal.X))
                {
                    var l = new List<Cell>();
                    while (from[k] >= 0)
                    {
                        l.Add(new Cell(k/1000, k%1000));
                        k = from[k];
                    }
                    l.Reverse();
                    return l;
                }
                int s = goal.Z < cz ? -1 : 1;
                foreach (var d in new[] { new Cell(0, s), new Cell(1, 0), new Cell(-1, 0), new Cell(0, -s) })
                {
                    int nx = cx+d.X, nz = cz+d.Z;
                    if (!Inside(nx, nz) || from.ContainsKey(Key(nx, nz))) continue;
                    int up = Top(nx, nz)-Top(cx, cz);
                    if (up > 1 || up < -2 || Top(nx, nz) >= Height) continue;
                    if (avoid != null && avoid(nx, nz)) continue;
                    from[Key(nx, nz)] = k;
                    open.Enqueue(Key(nx, nz));
                }
            }
            return null;
        }

        /// <summary>
        /// Chooses where the next piece falls. It never builds towers and likes rows that are half full, so the street always stays solvable.
        /// </summary>
        public bool Choose(Random rng, int from, int to, out Cell[] shape, out Cell at)
        {
            shape = null;
            at = default;
            float best = float.MinValue;
            for (int i = 0; i < 14; i++)
            {
                var s = Turn(Shapes[rng.Next(0, Shapes.Length)], rng.Next(0, 4));
                var c = new Cell(rng.Next(0, Width), rng.Next(from, to));
                if (!Fits(s, c.X, c.Z, 2)) continue;
                float v = (float)rng.NextDouble()*3;
                foreach (var q in s) v += Top(c.X+q.X, c.Z+q.Z) == 0 ? 1+Filled(c.Z+q.Z)*.15f : -2.5f;
                if (v <= best) continue;
                best = v;
                shape = s;
                at = c;
            }
            return shape != null;
        }
    }

    /// <summary>One useful shove: which cube, in which direction, and the row it helps.</summary>
    public struct Advice
    {
        public Cube Cube;
        public int Dx, Dz, Row;
    }

    /// <summary>Finds a useful shove. The street uses it to highlight a cube after a while, the tests and the walkthrough play with it.</summary>
    public static class BlockHelp
    {
        /// <param name="keep">Row that was advised before. It stays the goal unless another one is much better, so that the advice does not go back and forth.</param>
        public static Advice Move(BlockField f, int keep = -1)
        {
            var best = new Advice { Row = -1 };
            float score = float.MinValue;
            for (int z = 0; z < f.Length; z++)
            {
                int n = f.Filled(z);
                if (n == 0 || n == f.Width) continue;
                float row = n*2+(z == keep ? 5 : 0);
                for (int x = 0; x < f.Width; x++)
                {
                    if (f.Top(x, z) > 0) continue;
                    foreach (int d in new[] { 1, -1 })
                    {
                        Along(x, z, d, n, row);
                        Across(x, z, d, row);
                    }
                }
            }
            return best;

            void Take(Cube c, int dx, int dz, int z, float v)
            {
                if (v <= score) return;
                score = v;
                best = new Advice { Cube = c, Dx = dx, Dz = dz, Row = z };
            }
            // A cube from a neighbouring row. The upper cube of a pile costs nothing, a lower one leaves its own row open.
            void Along(int x, int z, int d, int n, float row)
            {
                for (int far = 1; far < f.Length; far++)
                {
                    int from = z-d*far;
                    if (!f.Inside(x, from)) return;
                    int top = f.Top(x, from);
                    if (top == 0) continue;
                    int left = f.Filled(from);
                    Take(f.At(x, top-1, from), 0, d, z, row-far-(top > 1 ? 0 : left >= n && from != keep ? left*2 : left*.4f));
                    return;
                }
            }
            // The upper cube of a pile in the same row slides over its neighbours and drops into the gap.
            void Across(int x, int z, int d, float row)
            {
                for (int far = 1; far < f.Width; far++)
                {
                    int from = x-d*far;
                    int top = f.Inside(from, z) ? f.Top(from, z) : 0;
                    if (top == 0) return;
                    if (top == 1) continue;
                    Take(f.At(from, top-1, z), d, 0, z, row+1-far*.5f);
                    return;
                }
            }
        }

        /// <summary>The gap in the fullest row, for a single cube from above when nothing has moved for a while.</summary>
        public static Cell? Gap(BlockField f, Func<int, int, bool> taken)
        {
            Cell? best = null;
            int most = 0;
            for (int z = 0; z < f.Length; z++)
            {
                int n = f.Filled(z);
                if (n <= most || n == f.Width) continue;
                for (int x = 0; x < f.Width; x++)
                {
                    if (f.Top(x, z) > 0 || taken(x, z)) continue;
                    most = n;
                    best = new Cell(x, z);
                    break;
                }
            }
            return best;
        }
    }

    /// <summary>
    /// The water of the cistern. Two rafts float in shafts. The main valve and the reservoir each bring two units of pressure, a raft needs two to
    /// reach the high ledge. While the right shaft is open both rafts share what there is. The reservoir valve sits on the high ledge of the left shaft.
    /// </summary>
    public sealed class WaterWorks
    {
        public const int Main = 0, Right = 1, Reservoir = 2;
        /// <summary>Somebody left the right shaft open.</summary>
        readonly bool[] open = { false, true, false };
        public bool Open(int valve) => open[valve];
        public void Turn(int valve) => open[valve] = !open[valve];
        int Supply => (open[Main] ? 2 : 0)+(open[Reservoir] ? 2 : 0);
        /// <summary>Pressure under a raft: 0 at the walkway, 1 half way, 2 at the high ledge. Raft 0 is left, 1 is right.</summary>
        public int Lift(int raft)
        {
            if (raft == 1 && !open[Right]) return 0;
            return Math.Min(2, open[Right] ? Supply/2 : Supply);
        }
        /// <summary>Both rafts hang half way because they share the pressure.</summary>
        public bool Shared => open[Right] && Supply == 2;
    }

    /// <summary>
    /// Light that is passed from mirror to mirror. Every mirror can face a fixed list of places; the light goes where it faces,
    /// as long as nothing stands in between.
    /// </summary>
    public sealed class LightPath
    {
        public const int Lens = -2;
        /// <summary>For every mirror the places it can face: numbers of other mirrors, or <see cref="Lens"/>.</summary>
        public readonly int[][] Choices;
        public readonly int[] Facing;
        readonly Func<int, int, bool> free;
        /// <param name="clear">Whether light can travel between two places. The source is -1.</param>
        public LightPath(int mirrors, Func<int, int, bool> clear)
        {
            free = clear;
            Facing = new int[mirrors];
            Choices = new int[mirrors][];
            for (int i = 0; i < mirrors; i++) Choices[i] = Enumerable.Range(0, mirrors).Where(k => k != i).Concat(new[] { Lens }).ToArray();
        }
        public void Turn(int mirror) => Facing[mirror] = (Facing[mirror]+1)%Choices[mirror].Length;
        public int Target(int mirror) => Choices[mirror][Facing[mirror]];

        /// <summary>Mirrors the light touches, in order, starting with the first. Blocked is the place it wanted to reach but could not.</summary>
        public List<int> Trace(out bool lit, out int blocked)
        {
            var l = new List<int>();
            lit = false;
            blocked = -1;
            int at = 0;
            while (true)
            {
                l.Add(at);
                int to = Target(at);
                if (!free(at, to))
                {
                    blocked = to;
                    return l;
                }
                if (to == Lens)
                {
                    lit = true;
                    return l;
                }
                if (l.Contains(to)) return l;
                at = to;
            }
        }

        /// <summary>Shortest number of mirrors that leads to the lens, or 0 when it cannot be reached.</summary>
        public int Solution()
        {
            var seen = new Dictionary<int, int> { [0] = 1 };
            var q = new Queue<int>();
            q.Enqueue(0);
            while (q.Count > 0)
            {
                int a = q.Dequeue();
                if (free(a, Lens)) return seen[a];
                foreach (int b in Choices[a])
                {
                    if (b == Lens || seen.ContainsKey(b) || !free(a, b)) continue;
                    seen[b] = seen[a]+1;
                    q.Enqueue(b);
                }
            }
            return 0;
        }
    }

    /// <summary>How the van drives: it keeps the chase tight, but never drives faster than the player's car could.</summary>
    public sealed class ChasePace
    {
        readonly Challenge level;
        readonly float top;
        public float Lost { get; private set; }
        public const float LostAfter = 5;
        public ChasePace(Challenge c, float playerTop)
        {
            level = c;
            top = playerTop;
        }
        /// <param name="gap">Metres between the player and the van.</param>
        /// <param name="bend">Degrees the road turns just ahead.</param>
        /// <param name="health">1 to 0: a battered van gets slower.</param>
        public float Speed(float gap, float bend, float health)
        {
            float road = bend < 6 ? .7f : bend > 60 ? .24f : .7f-(bend-6)/54*.46f;
            float k = gap < 14 ? 1 : gap > 90 ? .62f : 1-(gap-14)/76*.38f;
            return Math.Min(.92f, road*k*level.Chase*(.86f+.14f*health))*top;
        }
        /// <summary>Counts how long the van has been out of reach. True once the chase is lost.</summary>
        public bool Tick(float gap, float dt)
        {
            Lost = gap > level.Leash ? Lost+dt : Math.Max(0, Lost-dt*2);
            return Lost >= LostAfter;
        }
    }

    /// <summary>What a guard notices.</summary>
    public static class Suspicion
    {
        public const float Range = 24, Cone = 58, Near = 3.2f;
        /// <summary>How fast the meter fills per second. 1 is full.</summary>
        /// <param name="angle">Between where the guard looks and where Juno is.</param>
        /// <param name="noise">0 standing still, 1 running, 2 flying.</param>
        public static float Rate(float distance, float angle, bool sees, float noise, float detection)
        {
            if (distance < Near && noise > .6f) return 2.2f*detection;
            if (!sees || distance > Range || angle > Cone) return noise > 1.5f && distance < 20 ? .35f*detection : -.35f;
            float k = 1-distance/Range;
            return (.25f+1.5f*k*k)*(.7f+.3f*Math.Min(2, noise))*detection;
        }
    }
}
