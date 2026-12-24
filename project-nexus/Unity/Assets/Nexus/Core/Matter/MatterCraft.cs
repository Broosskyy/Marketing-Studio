using System;
using System.Collections.Generic;
using System.Linq;

namespace Nexus
{
    /// <summary>Picking up, building, turning and forging.</summary>
    public sealed partial class MatterWorld
    {
        MatterAnswer Gather(Doer who, in MatterAsk a, bool dry)
        {
            var ans = new MatterAnswer { No = MatterNo.Nothing }; int px = Fix(a.At.X), py = Fix(a.At.Y), pz = Fix(a.At.Z), r = Math.Max(16, Fix(a.Radius));
            long room = who.Bag.Free;
            for (int i = Heaps.Count-1; i >= 0; i--)
            {
                var h = Heaps[i]; long dx = h.X*16+8-px, dy = h.Y*16+8-py, dz = h.Z*16+8-pz;
                if (dx*dx+dy*dy+dz*dz > (long)r*r || h.From > Now) continue;
                // Whoever broke it may always pick it up, everybody else needs the right of the place.
                if (h.By != who.Id) { var no = Plots.Check(who.Id, h.X, h.Y, h.Z, Right.Gather); if (no != MatterNo.None) { ans.Held++; if (!ans.Ok) ans.No = no; continue; } }
                if (room <= 0) { ans.Held++; if (ans.Cells == 0) ans.No = MatterNo.Full; continue; }
                ans.No = MatterNo.None; ans.Cells++;
                foreach (var g in h.Of.All.ToList())
                {
                    long n = Math.Min(room, g.Value); room -= n; ans.Grams += n;
                    if (!dry && n > 0) { h.Of.Remove(g.Key, n); who.Bag.Add(g.Key, n); }
                }
                if (!dry && h.Of.Empty) Heaps.RemoveAt(i);
            }
            return ans;
        }

        /// <summary>Takes from the bag what a being owes.</summary>
        void Pay(Doer who)
        {
            if (!Debts.TryGetValue(who.Id, out var d)) return;
            foreach (var g in d.All.ToList()) { long n = who.Bag.Draw(g.Key, g.Value); d.Remove(g.Key, n); }
            if (d.Empty) Debts.Remove(who.Id);
        }

        // ---------------------------------------------------------------- build
        MatterAnswer Put(Doer who, in MatterAsk a, bool dry)
        {
            var shape = Shapes.Get(a.Shape ?? "block"); byte m = a.Matter != 0 ? a.Matter : who.Bag.Most;
            if (shape == null || shape.Thing || !Matters.Has(m)) return MatterAnswer.Refuse(MatterNo.Unknown);
            if (m == 0) return MatterAnswer.Refuse(MatterNo.Short);
            var def = Matters.Get(m); if (def.Anchor) return MatterAnswer.Refuse(MatterNo.Forbidden);
            int ox = Fix(a.At.X) >> 4, oy = Fix(a.At.Y) >> 4, oz = Fix(a.At.Z) >> 4; bool touch = Laws.Floats || Laws.Pull == Pull.None; long need = 0, back = 0;
            var cells = new List<(int x, int y, int z)>();
            foreach (var c0 in shape.Cells)
            {
                var c = Shapes.Turn(c0, a.Turns); int x = ox+c.x, y = oy+c.y, z = oz+c.z;
                if (!Grid.Inside(x, y, z)) return MatterAnswer.Refuse(MatterNo.Blocked);
                ushort v = Grid.Cell(x, y, z);
                if (v >> 8 >= 128) { touch = true; continue; }                                     // already ground here: the shape grows out of it
                var no = Plots.Check(who.Id, x, y, z, Right.Build);
                if (no != MatterNo.None) return MatterAnswer.Refuse(no);
                if (Blocked != null && Blocked(x, y, z)) return MatterAnswer.Refuse(MatterNo.Blocked);
                foreach (var (dx, dy, dz) in Six) if (Grid.Solid(x+dx, y+dy, z+dz)) touch = true;
                need += MatterGrid.Mass(m, 255)-((byte)v == m ? MatterGrid.Mass(v) : 0);
                if ((byte)v != m) back += MatterGrid.Mass(v);
                cells.Add((x, y, z));
            }
            if (cells.Count == 0) return MatterAnswer.Refuse(MatterNo.Blocked);
            if (!touch) return MatterAnswer.Refuse(MatterNo.Hanging);
            if (who.Bag[m] < need) return MatterAnswer.Refuse(MatterNo.Short);
            if (who.Bag.Room > 0 && who.Bag.Total-need+back > who.Bag.Room) return MatterAnswer.Refuse(MatterNo.Full);
            var ans = new MatterAnswer { Cells = cells.Count, Grams = need };
            if (dry) return ans;
            who.Bag.Remove(m, need);
            foreach (var (x, y, z) in cells)
            {
                ushort v = Grid.Cell(x, y, z);
                if ((byte)v != m && v != 0) who.Bag.Add((byte)v, MatterGrid.Mass(v));               // a thin rest of other ground makes room
                Write(x, y, z, MatterGrid.Pack(m, 255));
            }
            if (def.Loose) foreach (var (x, y, z) in cells) { var f = Fall(x, y, z); if (f != default) Slide(new List<(int, int, int)> { (x+f.x, y+f.y, z+f.z) }); }
            return ans;
        }

        // ---------------------------------------------------------------- heat, cool, press
        /// <summary>What an amount becomes and how much of it goes up in smoke.</summary>
        static (byte into, long rest, long smoke) Change(MatterDef m, Treat t, long grams)
        {
            var to = Matters.Get(m.Becomes(t)); long smoke = t == Treat.Heat ? grams*m.Smoke/100 : 0;
            return (to.Net, grams-smoke, smoke);
        }

        MatterAnswer Turn(Doer who, in MatterAsk a, bool dry)
        {
            var ans = new MatterAnswer(); var why = MatterNo.Nothing; int force = Math.Min(a.Force, who.Strength), r = Fix(a.Radius); var t = a.Treat;
            var kinds = new SortedDictionary<byte, List<(int x, int y, int z)>>();
            Ball(a, (x, y, z, d) =>
            {
                ushort v = Grid.Cell(x, y, z); if (v == 0) return;
                var m = Matters.Get((byte)v); if (m.Becomes(t) == null || d > Math.Max(r, 0)) return;
                var no = m.Needs(t) > Felt(force, d, r) ? MatterNo.Hard : Plots.Check(who.Id, x, y, z, Right.Turn);
                if (no == MatterNo.None && ans.Cells >= Rules.MostCells) no = MatterNo.Unknown;
                if (no != MatterNo.None) { ans.Held++; why = no; return; }
                if (!kinds.TryGetValue(m.Net, out var l)) kinds[m.Net] = l = new List<(int, int, int)>();
                l.Add((x, y, z)); ans.Cells++; ans.Grams += MatterGrid.Mass(v);
                ans.Broken.Add(new MatterCell { X = x, Y = y, Z = z, Matter = (byte)v, Fill = (byte)(v >> 8) });
            });
            if (ans.Cells == 0) { ans.No = why; return ans; }
            if (dry) return ans;
            var over = new Stock(); var empty = new List<(int x, int y, int z)>();
            foreach (var k in kinds)
            {
                long all = 0; foreach (var c in k.Value) all += MatterGrid.Mass(Grid.Cell(c.x, c.y, c.z));
                var (into, rest, smoke) = Change(Matters.Get(k.Key), t, all); Gone += smoke; long full = MatterGrid.Mass(into, 255);
                foreach (var c in k.Value.OrderBy(c => Height(c.x, c.y, c.z)).ThenBy(c => c.y).ThenBy(c => c.z).ThenBy(c => c.x))
                {
                    // Lowest cells first. What does not fill a cell any more goes into the bag.
                    int fill = rest >= full ? 255 : Cubes ? 0 : (int)(rest*255/full);
                    while (fill > 0 && MatterGrid.Mass(into, fill) > rest) fill--;
                    ushort now = fill == 0 ? (ushort)0 : MatterGrid.Pack(into, fill);
                    rest -= MatterGrid.Mass(now); Write(c.x, c.y, c.z, now);
                    if (now == 0) empty.Add(c);
                }
                over.Add(into, rest);
            }
            foreach (var g in over.All.ToList()) over.Remove(g.Key, who.Bag.Add(g.Key, g.Value));
            if (!over.Empty) Pile(who.Id, over, Fix(a.At.X) >> 4, Fix(a.At.Y) >> 4, Fix(a.At.Z) >> 4);
            if (empty.Count > 0) Loosen(who.Id, empty, ans);
            return ans;
        }
        /// <summary>Order from below to above, whatever below means here.</summary>
        long Height(int x, int y, int z)
        {
            if (Laws.Pull != Pull.Centre) return -(long)MathF.Round((x*Laws.Down.X+y*Laws.Down.Y+z*Laws.Down.Z)*16);
            long dx = x*16+8-Fix(Laws.Centre.X), dy = y*16+8-Fix(Laws.Centre.Y), dz = z*16+8-Fix(Laws.Centre.Z);
            return dx*dx+dy*dy+dz*dz;
        }

        MatterAnswer TurnBag(Doer who, in MatterAsk a, bool dry)
        {
            var m = Matters.Get(a.Matter != 0 ? a.Matter : who.Bag.Most); long n = who.Bag[m.Net];
            if (n == 0) return MatterAnswer.Refuse(MatterNo.Short);
            if (m.Becomes(a.Treat) == null) return MatterAnswer.Refuse(MatterNo.Nothing);
            if (m.Needs(a.Treat) > Math.Min(a.Force, who.Strength)) return MatterAnswer.Refuse(MatterNo.Hard);
            if (dry) return new MatterAnswer { Grams = n };
            var (into, rest, smoke) = Change(m, a.Treat, n);
            who.Bag.Remove(m.Net, n); who.Bag.Add(into, rest); Gone += smoke;
            return new MatterAnswer { Grams = n };
        }

        // ---------------------------------------------------------------- things
        MatterAnswer Make(Doer who, in MatterAsk a, bool dry)
        {
            var s = Shapes.Get(a.Shape); var m = Matters.Get(a.Matter != 0 ? a.Matter : who.Bag.Most);
            if (s == null || !s.Thing) return MatterAnswer.Refuse(MatterNo.Unknown);
            if (m.Loose || m.Anchor) return MatterAnswer.Refuse(MatterNo.Nothing);
            long need = s.Grams(m.Net); if (!m.Solid || who.Bag[m.Net] < need) return MatterAnswer.Refuse(MatterNo.Short);
            var made = new Made { Shape = s.Id, Matter = m.Net, Grams = need };
            if (!dry) { who.Bag.Remove(m.Net, need); who.Things.Add(made); }
            return new MatterAnswer { Grams = need, Made = made };
        }

        MatterAnswer Unmake(Doer who, in MatterAsk a, bool dry)
        {
            string id = a.Shape; byte m = a.Matter; var t = who.Things.Find(q => q.Shape == id && (m == 0 || q.Matter == m));
            if (t == null) return MatterAnswer.Refuse(MatterNo.Nothing);
            if (who.Bag.Free < t.Grams) return MatterAnswer.Refuse(MatterNo.Full);
            if (!dry) { who.Things.Remove(t); who.Bag.Add(t.Matter, t.Grams); }
            return new MatterAnswer { Grams = t.Grams, Made = t };
        }

        // ---------------------------------------------------------------- back
        /// <summary>
        /// A being takes its own last change back. It has to give the matter for it: what lies there, what is in the bag. Nothing is owed here,
        /// otherwise a second account could break, give away and undo.
        /// </summary>
        MatterAnswer UndoOwn(Doer who, bool dry)
        {
            MatterDeed last = null;
            foreach (var d in History.Backwards) if (d.Who == who.Id && !d.Undone && d.What != MatterDo.Undo) { last = d; break; }
            if (last == null) return MatterAnswer.Refuse(MatterNo.Nothing);
            var cells = Fitting(last, null); if (cells.Count == 0) return MatterAnswer.Refuse(MatterNo.Nothing);
            var (got, need) = Sum(cells); long room = who.Bag.Free;
            foreach (var c in cells)
            {
                if ((Plots.At(c.X, c.Y, c.Z)?.Guarded ?? false) || Plots.Check(who.Id, c.X, c.Y, c.Z, Right.Build) != MatterNo.None) return MatterAnswer.Refuse(MatterNo.Forbidden);
                if (Blocked != null && c.Before >> 8 >= 128 && Blocked(c.X, c.Y, c.Z)) return MatterAnswer.Refuse(MatterNo.Blocked);
            }
            foreach (var g in need.All)
            {
                long have = who.Bag[g.Key]; foreach (var h in Heaps) if (h.By == who.Id) have += h.Of[g.Key];
                if (have < g.Value) return MatterAnswer.Refuse(MatterNo.Short);
            }
            if (got.Total > room) return MatterAnswer.Refuse(MatterNo.Full);
            var ans = new MatterAnswer { Cells = cells.Count, Grams = got.Total+need.Total };
            if (dry) return ans;
            foreach (var c in cells) Write(c.X, c.Y, c.Z, c.Before);
            foreach (var g in need.All) Charge(who.Id, who, g.Key, g.Value);
            foreach (var g in got.All) who.Bag.Add(g.Key, g.Value);
            last.Undone = true;
            Loosen(who.Id, cells.Where(c => c.Before == 0).Select(c => (c.X, c.Y, c.Z)).ToList(), ans);
            return ans;
        }

        /// <summary>Changes of a deed that can still be taken back: nobody has worked on the cell since. Newest first.</summary>
        List<Change> Fitting(MatterDeed d, Plot within)
        {
            var l = new List<Change>(); var now = new Dictionary<(int, int, int), ushort>();
            for (int i = d.Cells.Count-1; i >= 0; i--)
            {
                var c = d.Cells[i]; var k = (c.X, c.Y, c.Z);
                if (within != null && !within.Has(c.X, c.Y, c.Z)) continue;
                if (!now.TryGetValue(k, out ushort v)) v = Grid.Cell(c.X, c.Y, c.Z);
                if (v != c.After) continue;
                now[k] = c.Before; l.Add(c);
            }
            return l;
        }
        static (Stock got, Stock need) Sum(List<Change> cells)
        {
            var net = new SortedDictionary<byte, long>(); Stock got = new Stock(), need = new Stock();
            foreach (var c in cells) { net.TryGetValue((byte)c.After, out long n); net[(byte)c.After] = n+MatterGrid.Mass(c.After); net.TryGetValue((byte)c.Before, out n); net[(byte)c.Before] = n-MatterGrid.Mass(c.Before); }
            foreach (var g in net) if (g.Value > 0) got.Add(g.Key, g.Value); else need.Add(g.Key, -g.Value);
            return (got, need);
        }
        /// <summary>Collects matter for something that is put back: from the heaps of the one who broke it, from its bag, and the rest it owes.</summary>
        void Charge(string by, Doer who, byte m, long n)
        {
            for (int i = Heaps.Count-1; i >= 0 && n > 0; i--)
            {
                if (Heaps[i].By != by) continue;
                n -= Heaps[i].Of.Draw(m, n);
                if (Heaps[i].Of.Empty) Heaps.RemoveAt(i);
            }
            if (n > 0 && who != null) n -= who.Bag.Draw(m, n);
            if (n <= 0) return;
            if (!Debts.TryGetValue(by, out var d)) Debts[by] = d = new Stock();
            d.Add(m, n);
        }

        /// <summary>
        /// Puts a place back, for owners and for the people who run the game: every change that fits the choice, newest first. Cells somebody has
        /// worked on since are left alone. The matter is taken from whoever carried it away; what they no longer have, they owe.
        /// Returns restored and skipped cells.
        /// </summary>
        public (int back, int left) Restore(string by, Func<MatterDeed, bool> choose, Plot within = null)
        {
            int back = 0, left = 0; var all = History.Backwards.Where(d => !d.Undone && d.What != MatterDo.Undo && choose(d)).ToList();   // taking back an earlier restore would bring the damage back
            deed = new MatterDeed { Id = History.Next, Time = Now, Who = by, What = MatterDo.Undo };
            foreach (var d in all)
            {
                var cells = Fitting(d, within); int of = within == null ? d.Cells.Count : d.Cells.Count(c => within.Has(c.X, c.Y, c.Z));
                left += of-cells.Count; back += cells.Count;
                if (cells.Count == 0) continue;
                var (got, need) = Sum(cells); var who = Find?.Invoke(d.Who);
                foreach (var c in cells) Write(c.X, c.Y, c.Z, c.Before);
                foreach (var g in need.All) Charge(d.Who, who, g.Key, g.Value);
                foreach (var g in got.All.ToList()) if (who != null) got.Remove(g.Key, who.Bag.Add(g.Key, g.Value));
                if (!got.Empty) Pile(d.Who, got, cells[0].X, cells[0].Y, cells[0].Z);
                if (cells.Count == d.Cells.Count) d.Undone = true;
            }
            if (deed.Cells.Count > 0) { History.Next++; History.Add(deed); Done?.Invoke(new MatterAnswer { Do = MatterDo.Undo, Who = by, Cells = back, Held = left, Deed = deed.Id }); }
            deed = null;
            return (back, left);
        }

        // ---------------------------------------------------------------- time
        readonly Dictionary<long, double> due = new Dictionary<long, double>();
        /// <summary>Time of the realm. Old heaps rot, open ground grows back unless somebody owns it or stands there.</summary>
        public int Tick(double seconds)
        {
            Now += seconds; int grown = 0;
            for (int i = Heaps.Count-1; i >= 0; i--) if (Heaps[i].Until <= Now) { Gone += Heaps[i].Of.Total; Heaps.RemoveAt(i); }
            while (regrow.Count > 0 && regrow.Peek().due <= Now && grown < 500)
            {
                var (t, x, y, z) = regrow.Dequeue(); long k = MatterGrid.Key(x, y, z);
                if (!due.TryGetValue(k, out double last) || last > t) continue;                      // changed again later, a younger entry follows
                if (Plots.At(x, y, z) != null) { due.Remove(k); continue; }
                ushort was = Grid.Fresh(x, y, z), now = Grid.Cell(x, y, z);
                if (was == now) { due.Remove(k); continue; }
                if (Blocked != null && was >> 8 >= 128 && Blocked(x, y, z)) { due[k] = t+30; regrow.Enqueue((t+30, x, y, z)); break; }
                long d = MatterGrid.Mass(was)-MatterGrid.Mass(now);
                if (!Grid.Set(x, y, z, (byte)was, was >> 8)) continue;
                Balance += d; if (d > 0) Grown += d; else Gone -= d;
                due.Remove(k); grown++;
            }
            return grown;
        }
    }
}
