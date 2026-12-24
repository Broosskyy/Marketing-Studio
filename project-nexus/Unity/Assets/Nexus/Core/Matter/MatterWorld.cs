using System;
using System.Collections.Generic;
using System.Linq;
using Nexus.Net;

namespace Nexus
{
    /// <summary>Limits of what one request and one being may do. The server's are the ones that count.</summary>
    public sealed class MatterRules
    {
        /// <summary>Metres.</summary>
        public float Widest = 6;
        public int MostCells = 2000;
        /// <summary>Cells a being may change per second, and how many it can save up. 0 turns the limit off.</summary>
        public float Pace = 250, Burst = 1500;
        /// <summary>A part with more cells than this counts as held. Also the most a search for hold may cost.</summary>
        public int Hang = 2500;
        /// <summary>Glass and crystal: cells a crack runs beyond the ball.</summary>
        public int Crack = 40;
        /// <summary>Seconds a heap stays, and after which open ground is as before. 0 means for ever.</summary>
        public float HeapStays = 900, Regrow;
    }

    /// <summary>
    /// The matter of one realm and everybody's rules for it. The same class runs in the game, in tests and on a server. It knows no clock (Tick),
    /// no random numbers and works in whole numbers, so that the same requests give the same world on every computer.
    ///
    /// Matter is never made: Balance (cells) + heaps + bags + things - debts + Gone - Grown stays the same through every request.
    /// </summary>
    public sealed partial class MatterWorld : IMatter
    {
        public readonly MatterGrid Grid;
        public readonly Laws Laws;
        public readonly Plots Plots = new Plots();
        public readonly History History = new History();
        public readonly MatterRules Rules;
        public readonly List<Heap> Heaps = new List<Heap>();
        /// <summary>What beings owe because a place was restored after they had carried its matter away. Paid from whatever they pick up next.</summary>
        public readonly Dictionary<string, Stock> Debts = new Dictionary<string, Stock>();
        /// <summary>Grams in cells more than the generator made, grams that went up in smoke or rotted, grams that grew again.</summary>
        public long Balance { get; private set; }
        public long Gone { get; private set; }
        public long Grown { get; private set; }
        public double Now { get; private set; }
        public string Realm { get; }
        public event Action<MatterAnswer> Done;
        /// <summary>Is somebody or something in that cell? Set by the game or the server.</summary>
        public Func<int, int, int, bool> Blocked;
        /// <summary>Finds a being that is here, to take from its bag when its work is undone. May give null.</summary>
        public Func<string, Doer> Find;
        /// <summary>Only full cells, no slopes.</summary>
        public readonly bool Cubes;
        int heapNext = 1;
        MatterDeed deed;
        readonly Dictionary<string, (float left, double time)> pace = new Dictionary<string, (float, double)>();
        readonly Queue<(double due, int x, int y, int z)> regrow = new Queue<(double, int, int, int)>();

        public MatterWorld(string realm, MatterGrid grid, Laws laws, bool cubes, MatterRules rules = null)
        {
            Realm = realm; Grid = grid; Laws = laws ?? new Laws { Shapes = true }; Cubes = cubes; Rules = rules ?? new MatterRules();
            // A ground that was changed before these rules came to it, such as an older island, is counted once as it stands.
            if (grid.Edits > 0) foreach (var (cx, cy, cz, cells) in grid.Changes()) foreach (var c in cells) Balance += MatterGrid.Mass(c.Value)-MatterGrid.Mass(grid.Fresh(cx*16+(c.Key&15), cy*16+(c.Key >> 8), cz*16+(c.Key >> 4&15)));
        }

        public MatterDef At(V3 p) => Matters.Get(Grid.Id(Floor(p.X), Floor(p.Y), Floor(p.Z)));
        static int Floor(float v) => (int)MathF.Floor(v);
        /// <summary>Everything that belongs to nobody. Together with all bags and things this never changes.</summary>
        public long Held()
        {
            long n = Balance+Gone-Grown;
            foreach (var h in Heaps) n += h.Of.Total;
            foreach (var d in Debts.Values) n -= d.Total;
            return n;
        }

        // ---------------------------------------------------------------- the one door
        public MatterAnswer Try(Doer who, in MatterAsk a) => Work(who, a, true);

        public MatterAnswer Do(Doer who, in MatterAsk a)
        {
            deed = new MatterDeed { Id = History.Next, Time = Now, Who = who.Id, What = a.Do };
            var r = Work(who, a, false);
            r.Do = a.Do; r.At = a.At; r.Radius = a.Radius; r.Who = who.Id;
            if (r.Ok)
            {
                if (a.Seq != 0) who.Seq = a.Seq;
                if (deed.Cells.Count > 0) { r.Deed = deed.Id; History.Next++; History.Add(deed); }
                Spend(who.Id, r.Cells);
                Pay(who);
                Done?.Invoke(r);
            }
            deed = null;
            return r;
        }

        MatterAnswer Work(Doer who, in MatterAsk a, bool dry)
        {
            if (!Laws.Shapes) return MatterAnswer.Refuse(MatterNo.Law);
            if (a.Seq != 0 && a.Seq <= who.Seq) return MatterAnswer.Refuse(MatterNo.Repeated);
            if (!Fine(a.At) || float.IsNaN(a.Radius) || a.Radius < 0 || a.Radius > Rules.Widest || a.Force < 0) return MatterAnswer.Refuse(MatterNo.Unknown);
            float far = who.Reach+a.Radius;
            if ((a.At-who.At).Sqr > far*far) return MatterAnswer.Refuse(MatterNo.Far);
            if (!Quick(who.Id)) return MatterAnswer.Refuse(MatterNo.Fast);
            switch (a.Do)
            {
                case MatterDo.Break: return Break(who, a, false, dry);
                case MatterDo.Take: return Break(who, a, true, dry);
                case MatterDo.Gather: return Gather(who, a, dry);
                case MatterDo.Put: return Put(who, a, dry);
                case MatterDo.Turn: return a.Shape == "bag" ? TurnBag(who, a, dry) : Turn(who, a, dry);
                case MatterDo.Make: return Make(who, a, dry);
                case MatterDo.Unmake: return Unmake(who, a, dry);
                case MatterDo.Undo: return UndoOwn(who, dry);
                default: return MatterAnswer.Refuse(MatterNo.Unknown);
            }
        }
        static bool Fine(V3 p) => MathF.Abs(p.X) < 1e6f && MathF.Abs(p.Y) < 1e6f && MathF.Abs(p.Z) < 1e6f;   // false for NaN as well

        bool Quick(string who)
        {
            if (Rules.Pace <= 0) return true;
            if (!pace.TryGetValue(who, out var p)) p = (Rules.Burst, Now);
            p.left = Math.Min(Rules.Burst, p.left+(float)(Now-p.time)*Rules.Pace); p.time = Now;
            pace[who] = p;
            return p.left > 0;
        }
        void Spend(string who, int cells) { if (Rules.Pace > 0 && pace.TryGetValue(who, out var p)) { p.left -= cells; pace[who] = p; } }

        /// <summary>The only place where a cell changes: amount, history and regrowth go with it.</summary>
        void Write(int x, int y, int z, ushort now)
        {
            ushort old = Grid.Cell(x, y, z);
            if (old == now || !Grid.Set(x, y, z, (byte)now, now >> 8)) return;
            Balance += MatterGrid.Mass(now)-MatterGrid.Mass(old);
            deed?.Cells.Add(new Change { X = x, Y = y, Z = z, Before = old, After = now });
            if (Rules.Regrow > 0) { due[MatterGrid.Key(x, y, z)] = Now+Rules.Regrow; regrow.Enqueue((Now+Rules.Regrow, x, y, z)); }
        }

        // ---------------------------------------------------------------- the ball
        /// <summary>Sixteenths of a metre, the only numbers the ball is worked out with.</summary>
        static int Fix(float v) => (int)MathF.Floor(v*16+.5f);
        static int Root(long v) { if (v <= 0) return 0; long r = (long)Math.Sqrt(v); while (r*r > v) r--; while ((r+1)*(r+1) <= v) r++; return (int)r; }

        /// <summary>Calls back for every cell the ball touches: distance of the centre in sixteenths, from low to high.</summary>
        void Ball(in MatterAsk a, Action<int, int, int, int> cell)
        {
            int px = Fix(a.At.X), py = Fix(a.At.Y), pz = Fix(a.At.Z), r = Fix(a.Radius);
            if (r == 0) { cell(px >> 4, py >> 4, pz >> 4, 0); return; }
            int m = r+(Cubes ? 0 : 8);
            for (int y = py-m >> 4; y <= py+m >> 4; y++) for (int z = pz-m >> 4; z <= pz+m >> 4; z++) for (int x = px-m >> 4; x <= px+m >> 4; x++)
            {
                long dx = x*16+8-px, dy = y*16+8-py, dz = z*16+8-pz; int d = Root(dx*dx+dy*dy+dz*dz);
                if (d <= m) cell(x, y, z, d);
            }
        }
        /// <summary>Force falls to half at the edge.</summary>
        static int Felt(int force, int d, int r) => r <= 0 ? force : (int)(force*(2L*r*r-Math.Min((long)r*r, (long)d*d))/(2L*r*r));
        int Hard(MatterDef m) => m.Hardness == 0 ? int.MaxValue : m.Hardness*Laws.Hardness/100;

        // ---------------------------------------------------------------- break and take
        MatterAnswer Break(Doer who, in MatterAsk a, bool take, bool dry)
        {
            var ans = new MatterAnswer(); int force = Math.Min(a.Force, who.Strength), r = Fix(a.Radius); var why = MatterNo.Nothing;
            var plan = new List<(int x, int y, int z, ushort now)>(); var gone = new HashSet<(int, int, int)>(); long room = take ? who.Bag.Free : long.MaxValue;
            void Plan(int x, int y, int z, int d, int f)
            {
                ushort v = Grid.Cell(x, y, z);
                if (v == 0 || gone.Contains((x, y, z))) return;
                int left = Cubes || r == 0 ? 0 : Math.Max(0, Math.Min(255, (d-r)*255/16+128)), fill = v >> 8;
                if (left >= fill) return;
                var no = Hard(Matters.Get((byte)v)) > f ? MatterNo.Hard : Plots.Check(who.Id, x, y, z, Right.Break);
                ushort now = left == 0 ? (ushort)0 : MatterGrid.Pack((byte)v, left); long g = MatterGrid.Mass(v)-MatterGrid.Mass(now);
                if (no == MatterNo.None && g > room) no = MatterNo.Full;
                if (no == MatterNo.None && plan.Count >= Rules.MostCells) no = MatterNo.Unknown;
                if (no != MatterNo.None) { ans.Held++; why = no; return; }
                room -= g; plan.Add((x, y, z, now)); gone.Add((x, y, z));
            }
            Ball(a, (x, y, z, d) => Plan(x, y, z, d, Felt(force, d, r)));
            // Glass and crystal crack beyond the ball, through their own kind only.
            for (int i = 0, extra = 0; i < plan.Count && extra < Rules.Crack; i++)
            {
                var p = plan[i]; byte m = Grid.Id(p.x, p.y, p.z);
                if (Matters.Get(m).Breaks != BreakWay.Shatter) continue;
                foreach (var (dx, dy, dz) in Six)
                {
                    if (Grid.Id(p.x+dx, p.y+dy, p.z+dz) != m || gone.Contains((p.x+dx, p.y+dy, p.z+dz))) continue;
                    int n = plan.Count; Plan(p.x+dx, p.y+dy, p.z+dz, 0, force);
                    if (plan.Count > n && ++extra >= Rules.Crack) break;
                }
            }
            ans.Cells = plan.Count;
            if (plan.Count == 0) { ans.No = why; return ans; }
            var got = new Stock();
            foreach (var p in plan)
            {
                ushort v = Grid.Cell(p.x, p.y, p.z); long g = MatterGrid.Mass(v)-MatterGrid.Mass(p.now);
                got.Add((byte)v, g);
                ans.Broken.Add(new MatterCell { X = p.x, Y = p.y, Z = p.z, Matter = (byte)v, Fill = (byte)((v >> 8)-(p.now >> 8)) });
                if (!dry) Write(p.x, p.y, p.z, p.now);
            }
            ans.Grams = got.Total;
            if (dry) return ans;
            if (take) foreach (var g in got.All) who.Bag.Add(g.Key, g.Value);
            else
            {
                int hx = Fix(a.At.X) >> 4, hy = Fix(a.At.Y) >> 4, hz = Fix(a.At.Z) >> 4;
                if (Grid.Solid(hx, hy, hz)) { var f = plan[plan.Count/2]; hx = f.x; hy = f.y; hz = f.z; }
                Pile(who.Id, got, hx, hy, hz);
            }
            Loosen(who.Id, plan.Select(p => (p.x, p.y, p.z)), ans);
            return ans;
        }

        static readonly (int x, int y, int z)[] Six = { (0, -1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0) };
        /// <summary>One cell in the direction things fall at a place. Zero without gravity.</summary>
        (int x, int y, int z) Fall(int x, int y, int z)
        {
            var d = Laws.DownAt(new V3(x+.5f, y+.5f, z+.5f)); float ax = MathF.Abs(d.X), ay = MathF.Abs(d.Y), az = MathF.Abs(d.Z);
            if (d.Sqr < .01f) return default;
            return ay >= ax && ay >= az ? (0, Math.Sign(d.Y), 0) : ax >= az ? (Math.Sign(d.X), 0, 0) : (0, 0, Math.Sign(d.Z));
        }

        /// <summary>Straight on in the direction of falling until something carries.</summary>
        void Sink(ref int x, ref int y, ref int z)
        {
            var f = Fall(x, y, z);
            if (f != default) for (int i = 0; i < 64 && Grid.Inside(x+f.x, y+f.y, z+f.z) && !Grid.Solid(x+f.x, y+f.y, z+f.z); i++) { x += f.x; y += f.y; z += f.z; }
        }

        Heap Pile(string by, Stock of, int x, int y, int z, float wait = 0)
        {
            Sink(ref x, ref y, ref z);
            var h = new Heap { Id = heapNext++, X = x, Y = y, Z = z, By = by, From = Now+wait, Until = Rules.HeapStays > 0 ? Now+wait+Rules.HeapStays : double.MaxValue };
            foreach (var g in of.All) h.Of.Add(g.Key, g.Value);
            Heaps.Add(h); return h;
        }

        // ---------------------------------------------------------------- hold
        /// <summary>After cells are gone: loose matter above slides down, parts without hold come down in one piece and lie there as heaps.</summary>
        void Loosen(string by, IEnumerable<(int x, int y, int z)> empty, MatterAnswer ans)
        {
            var from = empty.ToList();
            Slide(from);
            if (Laws.Floats || Laws.Pull == Pull.None) return;
            Hold(by, from, ans);
            // Heaps that lost the ground below them follow it down.
            foreach (var h in Heaps) if (Grid.Has(h.X >> 4, h.Y >> 4, h.Z >> 4)) Sink(ref h.X, ref h.Y, ref h.Z);
        }
        void Hold(string by, List<(int x, int y, int z)> from, MatterAnswer ans)
        {
            var held = new HashSet<(int, int, int)>(); var stack = new Stack<(int x, int y, int z)>(); var seen = new HashSet<(int x, int y, int z)>();
            foreach (var e in from) foreach (var (dx, dy, dz) in Six)
            {
                var s = (x: e.x+dx, y: e.y+dy, z: e.z+dz);
                if (!Grid.Solid(s.x, s.y, s.z) || held.Contains(s)) continue;
                seen.Clear(); stack.Clear(); stack.Push(s); seen.Add(s); bool hold = false; var down = Fall(s.x, s.y, s.z);
                while (stack.Count > 0 && !hold)
                {
                    var c = stack.Pop();
                    if (seen.Count > Rules.Hang || held.Contains(c) || Matters.Get(Grid.Id(c.x, c.y, c.z)).Anchor || !Grid.Inside(c.x+down.x, c.y+down.y, c.z+down.z)) { hold = true; break; }
                    void Go(int x, int y, int z) { if (Grid.Solid(x, y, z) && seen.Add((x, y, z))) stack.Push((x, y, z)); }
                    foreach (var (ax, ay, az) in Six) if ((ax, ay, az) != down) Go(c.x+ax, c.y+ay, c.z+az);
                    Go(c.x+down.x, c.y+down.y, c.z+down.z);               // last in, first out: the way to the ground is tried first
                }
                if (hold) { held.UnionWith(seen); continue; }
                Drop(by, seen, down, ans);
            }
        }

        void Drop(string by, HashSet<(int x, int y, int z)> part, (int x, int y, int z) f, MatterAnswer ans)
        {
            // Rights hold for falling as well: a part that stands on foreign ground stays until its owner comes.
            foreach (var c in part) if (Plots.Check(by, c.x, c.y, c.z, Right.Break) != MatterNo.None) return;
            int deep = 0; bool free = true;
            while (free && deep < 200)
            {
                foreach (var c in part)
                {
                    var n = (x: c.x+f.x*(deep+1), y: c.y+f.y*(deep+1), z: c.z+f.z*(deep+1));
                    if (!Grid.Inside(n.x, n.y, n.z) || Grid.Solid(n.x, n.y, n.z) && !part.Contains(n)) { free = false; break; }
                }
                if (free) deep++;
            }
            var l = new LoosePart { Drop = deep, Seconds = Laws.FallTime(deep) }; var of = new Stock(); long mx = 0, my = 0, mz = 0;
            foreach (var c in part.OrderBy(c => c.y).ThenBy(c => c.z).ThenBy(c => c.x))
            {
                ushort v = Grid.Cell(c.x, c.y, c.z);
                l.Cells.Add(new MatterCell { X = c.x, Y = c.y, Z = c.z, Matter = (byte)v, Fill = (byte)(v >> 8) });
                of.Add((byte)v, MatterGrid.Mass(v)); mx += c.x; my += c.y; mz += c.z;
                Write(c.x, c.y, c.z, 0);
            }
            int n2 = part.Count;
            l.Heap = Pile(by, of, (int)Math.Floor(mx/(double)n2)+f.x*deep, (int)Math.Floor(my/(double)n2)+f.y*deep, (int)Math.Floor(mz/(double)n2)+f.z*deep, l.Seconds).Id;
            ans.Fallen.Add(l); ans.Cells += n2; ans.Grams += of.Total;
        }

        /// <summary>Sand and other loose matter above an empty cell comes straight down.</summary>
        void Slide(List<(int x, int y, int z)> empty)
        {
            int budget = 4000;
            for (int i = 0; i < empty.Count && budget > 0; i++)
            {
                var (x, y, z) = empty[i]; var f = Fall(x, y, z);
                if (f == default || Grid.Cell(x, y, z) != 0) continue;
                int ux = x-f.x, uy = y-f.y, uz = z-f.z;
                while (budget-- > 0)
                {
                    ushort v = Grid.Cell(ux, uy, uz);
                    if (v == 0 || !Matters.Get((byte)v).Loose) break;
                    int tx = ux, ty = uy, tz = uz;
                    while (Grid.Inside(tx+f.x, ty+f.y, tz+f.z) && Grid.Cell(tx+f.x, ty+f.y, tz+f.z) == 0) { tx += f.x; ty += f.y; tz += f.z; }
                    if ((tx, ty, tz) == (ux, uy, uz)) break;
                    Write(ux, uy, uz, 0); Write(tx, ty, tz, v);
                    ux -= f.x; uy -= f.y; uz -= f.z;
                }
            }
        }
    }
}
