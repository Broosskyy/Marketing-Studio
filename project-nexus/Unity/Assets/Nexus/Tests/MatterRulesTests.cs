using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;
using Nexus.Net;

namespace Nexus.Tests
{
    public class MatterRulesTests
    {
        static byte M(string id) => Matters.Get(id).Net;
        static MatterWorld World(bool cubes = true, Laws laws = null, MatterRules rules = null, int size = 3)
            => new MatterWorld("test", new MatterGrid(new MatterGridTests.Plain(size, !cubes)), laws ?? new Laws { Shapes = true }, cubes, rules ?? new MatterRules { Pace = 0 });
        static Doer Being(string id = "a", int strength = 200) => new Doer { Id = id, At = new V3(0, 9, 0), Reach = 60, Strength = strength };
        static MatterAsk Ask(MatterDo what, float x, float y, float z, float r = 0, int force = 200, string matter = null, string shape = null, Treat treat = Treat.Heat)
            => new MatterAsk { Do = what, At = new V3(x, y, z), Radius = r, Force = force, Matter = matter == null ? (byte)0 : M(matter), Shape = shape, Treat = treat };
        static long Sum(MatterWorld w, IEnumerable<Doer> all) => w.Held()+all.Sum(d => d.Bag.Total+d.Things.Sum(t => t.Grams));
        /// <summary>Counted cell by cell, not by the running balance.</summary>
        static long Counted(MatterWorld w)
        {
            long n = 0;
            foreach (var c in w.Grid.Chunks) for (int i = 0; i < MatterGrid.Cells; i++) { int x = c.X*16+(i&15), y = c.Y*16+(i >> 8), z = c.Z*16+(i >> 4&15); n += MatterGrid.Mass(c.Id[i], c.Fill[i])-MatterGrid.Mass(w.Grid.Fresh(x, y, z)); }
            return n;
        }

        [Test] public void MatterIsDataAndFitsTogether()
        {
            foreach (var m in Matters.All)
            {
                Assert.AreSame(m, Matters.Get(m.Net)); Assert.AreSame(m, Matters.Get(m.Id));
                foreach (Treat t in Enum.GetValues(typeof(Treat))) if (m.Becomes(t) != null) Assert.IsTrue(Matters.Has(m.Becomes(t)), m.Id+" becomes an unknown "+m.Becomes(t));
                Assert.IsTrue(m.Item == "" || Catalog.Get(m.Item) != null, m.Id+" has no item "+m.Item);
                if (m.Solid) Assert.Greater(m.Weight, 0, m.Id);
            }
            for (int i = 0; i <= (int)Block.Bedrock; i++) Assert.AreEqual(((Block)i).ToString().ToLowerInvariant(), Matters.Get((byte)i).Id, "numbers of the Terraces");
        }

        [Test] public void NothingComesFromNothing([Values(true, false)] bool cubes)
        {
            foreach (int seed in new[] { 1, 2, 3, 4, 5, 6 })
            {
                var r = new Random(seed); var laws = new Laws { Shapes = true, Floats = seed == 5 };
                if (seed == 6) { laws.Pull = Pull.Centre; laws.Centre = new V3(0, -8, 0); }
                var w = World(cubes, laws, new MatterRules { Pace = 0, Regrow = seed%2 == 0 ? 20 : 0, HeapStays = 30, Hang = 400 });
                w.Plots.Add(new Plot { Id = "home", Owner = "b", X0 = -6, Y0 = -16, Z0 = -6, X1 = 2, Y1 = 40, Z1 = 2 });
                var all = new[] { Being("a", 60), Being("b"), Being("c", 120) }; all[0].Bag.Room = 9_000_000; w.Find = id => all.FirstOrDefault(d => d.Id == id);
                long start = Sum(w, all); int done = 0; string[] shapes = { "block", "wall", "bridge", "pillar", "stairs", "maul", "blade", "shield", null };
                for (int i = 0; i < 700; i++)
                {
                    var who = all[r.Next(3)]; float x = r.Next(-24, 24)+r.Next(16)/16f, y = r.Next(-6, 14)+r.Next(16)/16f, z = r.Next(-24, 24)+r.Next(16)/16f;
                    switch (r.Next(14))
                    {
                        case 0: w.Tick(r.NextDouble()*6); break;
                        case 1: w.Restore("b", d => d.Who == "a" && d.Id%3 == 0); break;
                        case 2: w.Restore("gm", d => d.Who == "c", new Plot { X0 = -20, Y0 = -10, Z0 = -20, X1 = 5, Y1 = 20, Z1 = 5 }); break;
                        default:
                            var a = new MatterAsk { Do = (MatterDo)r.Next(8), At = new V3(x, y, z), Radius = r.Next(5) == 0 ? 0 : r.Next(8, 64)/16f, Force = r.Next(20, 220), Treat = (Treat)r.Next(3), Shape = shapes[r.Next(shapes.Length)], Turns = (byte)r.Next(4) };
                            if (a.Do == MatterDo.Turn && r.Next(3) == 0) a.Shape = "bag";
                            var dry = w.Try(who, a); long before = Sum(w, all); var real = w.Do(who, a);
                            Assert.AreEqual(dry.No, real.No, $"Try and Do disagree on {a.Do}"); if (real.Ok) done++;
                            Assert.AreEqual(before, Sum(w, all), $"seed {seed} step {i} {a.Do} {a.Shape}");
                            break;
                    }
                    Assert.AreEqual(start, Sum(w, all), $"seed {seed} step {i}");
                    if (all[0].Bag.Total > all[0].Bag.Room) Assert.Fail("bag over its limit");
                }
                Assert.Greater(done, 150, "too few requests did anything");
                Assert.AreEqual(w.Balance, Counted(w), "running balance and counted cells");
                foreach (var d in all) foreach (var g in d.Bag.All) Assert.Greater(g.Value, 0);
            }
        }

        [Test] public void SameRequestsGiveTheSameWorld()
        {
            string Run() { var r = new Random(9); var w = World(false); var d = Being(); for (int i = 0; i < 200; i++) w.Do(d, MatterWire.Rounded(new MatterAsk { Do = (MatterDo)r.Next(4), At = new V3((float)r.NextDouble()*30-15, (float)r.NextDouble()*12, (float)r.NextDouble()*30-15), Radius = (float)r.NextDouble()*4, Force = 150, Shape = "wall" })); return MatterWire.SaveText(w)+d.Bag.Save(); }
            Assert.AreEqual(Run(), Run());
        }

        [Test] public void HardnessDecidesAndForceFallsOff()
        {
            var w = World(); var hand = Being("a", 5); var suit = Being("b", 60);
            Assert.AreEqual(MatterNo.Hard, w.Do(hand, Ask(MatterDo.Break, .5f, 7.5f, .5f)).No);
            Assert.IsTrue(w.Do(suit, Ask(MatterDo.Break, .5f, 7.5f, .5f)).Ok);
            var a = w.Do(suit, Ask(MatterDo.Break, 10, 5, 10, 3, 60)); Assert.IsTrue(a.Ok); Assert.Greater(a.Held, 0, "stone at the edge should resist, the force there is only half");
            Assert.AreEqual(MatterNo.Hard, w.Do(suit, Ask(MatterDo.Break, .5f, -15.5f, .5f)).No, "bedrock");
            Assert.AreEqual(MatterNo.Far, w.Do(suit, Ask(MatterDo.Break, 90, 5, 10)).No);
            Assert.AreEqual(MatterNo.Unknown, w.Do(suit, Ask(MatterDo.Break, float.NaN, 5, 10)).No);
        }

        [Test] public void RightsAndGuardedPlaces()
        {
            var w = World(); Doer a = Being("a"), b = Being("b"), c = Being("c");
            var home = new Plot { Id = "home", Owner = "a", X0 = 0, Y0 = 0, Z0 = 0, X1 = 9, Y1 = 20, Z1 = 9 }; Assert.IsTrue(w.Plots.Add(home)); home.Friends["c"] = Right.Build | Right.Gather;
            Assert.IsFalse(w.Plots.Add(new Plot { Id = "steal", Owner = "b", X0 = 9, Y0 = 5, Z0 = 9, X1 = 12, Y1 = 8, Z1 = 12 }), "a claim across somebody else's ground");
            Assert.IsTrue(w.Plots.Add(new Plot { Id = "gate", Guarded = true, X0 = 4, Y0 = 6, Z0 = 4, X1 = 5, Y1 = 9, Z1 = 5 }));
            Assert.AreEqual(MatterNo.Forbidden, w.Do(b, Ask(MatterDo.Break, 1.5f, 7.5f, 1.5f)).No); Assert.AreEqual(MatterNo.Forbidden, w.Do(c, Ask(MatterDo.Break, 1.5f, 7.5f, 1.5f)).No);
            Assert.IsTrue(w.Do(a, Ask(MatterDo.Take, 1.5f, 7.5f, 1.5f)).Ok); Assert.AreEqual(MatterNo.Guarded, w.Do(a, Ask(MatterDo.Take, 4.5f, 7.5f, 4.5f)).No, "not even the owner");
            // A ball across the border works only outside.
            var r = w.Do(b, Ask(MatterDo.Break, 0, 7, 5, 2)); Assert.IsTrue(r.Ok); Assert.Greater(r.Held, 0); foreach (var q in r.Broken) Assert.Less(q.X, 0);
            // Digging the ground away beside it does not bring foreign cells down.
            foreach (var f in r.Fallen) foreach (var q in f.Cells) Assert.IsFalse(home.Has(q.X, q.Y, q.Z));
            c.Bag.Add(M("stone"), 9_000_000); Assert.IsTrue(w.Do(c, Ask(MatterDo.Put, 2.5f, 8.5f, 2.5f, matter: "stone")).Ok); b.Bag.Add(M("stone"), 9_000_000); Assert.AreEqual(MatterNo.Forbidden, w.Do(b, Ask(MatterDo.Put, 3.5f, 8.5f, 2.5f, matter: "stone")).No);
        }

        [Test] public void AnotherPlayerCanBeTakenBackCompletely([Values(true, false)] bool cubes)
        {
            var w = World(cubes); Doer good = Being("good"), bad = Being("bad"); w.Find = id => id == "bad" ? bad : null;
            good.Bag.Add(M("brick"), 90_000_000); Assert.IsTrue(w.Do(good, Ask(MatterDo.Put, 3.5f, 17.5f, 3.5f, matter: "brick", shape: "wall")).No == MatterNo.Hanging); Assert.IsTrue(w.Do(good, Ask(MatterDo.Put, 3.5f, cubes ? 8.5f : 9.5f, 3.5f, matter: "brick", shape: "pillar")).Ok);
            string State() { var s = new System.Text.StringBuilder(); foreach (var (x, y, z, l) in w.Grid.Changes()) foreach (var e in l) s.Append(x).Append(' ').Append(y).Append(' ').Append(z).Append(' ').Append(e.Key).Append(':').Append(e.Value).Append(';'); return s.ToString(); }
            string before = State(); long sum = Sum(w, new[] { good, bad }); var r = new Random(3);
            for (int i = 0; i < 60; i++) { w.Do(bad, new MatterAsk { Do = i%3 == 2 ? MatterDo.Put : i%3 == 1 ? MatterDo.Gather : MatterDo.Break, At = new V3(r.Next(-12, 14), r.Next(3, 12), r.Next(-12, 14)), Radius = 3, Force = 200, Shape = "wall" }); if (i == 30) w.Do(bad, Ask(MatterDo.Make, 0, 8, 0, shape: "maul")); }
            Assert.AreNotEqual(before, State());
            var (back, left) = w.Restore("gm", d => d.Who == "bad"); Assert.Greater(back, 100); Assert.AreEqual(0, left); Assert.AreEqual(before, State(), "every cell as before");
            Assert.AreEqual(sum, Sum(w, new[] { good, bad }), "and no gram more or less");
            Assert.AreEqual((0, 0), w.Restore("gm", d => d.Who == "bad"), "a second time does nothing");
            // The restore itself is in the history as well. Choosing it must not bring the damage back.
            Assert.IsTrue(w.Do(Being("late"), Ask(MatterDo.Break, -6, cubes ? 7.5f : 4, -6, 2)).Ok, "the smooth ground lies lower there"); w.Restore("gm", d => d.Who != "good"); Assert.AreEqual(before, State(), "an earlier restore is not undone by a later one");
        }

        [Test] public void WorkOfOthersSurvivesARestore()
        {
            var w = World(); Doer a = Being("a"), b = Being("b");
            Assert.IsTrue(w.Do(a, Ask(MatterDo.Take, 5, 7, 5, 2)).Ok); b.Bag.Add(M("plank"), 700_000); Assert.IsTrue(w.Do(b, Ask(MatterDo.Put, 5.5f, 5.5f, 5.5f, matter: "plank")).Ok);
            var (back, left) = w.Restore("gm", d => d.Who == "a"); Assert.AreEqual(1, left); Assert.Greater(back, 10); Assert.AreEqual(M("plank"), w.Grid.Id(5, 5, 5)); Assert.IsTrue(w.Debts["a"].Total > 0 && a.Bag.Total > 0, "Find is not set, so the being is away and owes it");
            long owed = w.Debts["a"].Total; w.Do(a, Ask(MatterDo.Take, -10, 7, -10, 1)); Assert.IsFalse(w.Debts.TryGetValue("a", out var d2) && d2.Total >= owed, "the next matter pays the debt");
        }

        [Test] public void UndoNeedsTheMatter()
        {
            var w = World(); var a = Being("a"); var b = Being("b");
            w.Do(a, Ask(MatterDo.Break, 5, 7, 5, 2)); int was = w.Grid.Edits; Assert.Greater(was, 0);
            Assert.IsTrue(w.Do(a, Ask(MatterDo.Undo, 5, 7, 5)).Ok); Assert.AreEqual(0, w.Grid.Edits); Assert.AreEqual(0, w.Heaps.Count);
            w.Do(a, Ask(MatterDo.Break, 5, 7, 5, 2)); w.Do(b, Ask(MatterDo.Gather, 5, 6, 5, 4)); Assert.Greater(b.Bag.Total, 0);
            Assert.AreEqual(MatterNo.Short, w.Do(a, Ask(MatterDo.Undo, 5, 7, 5)).No, "given away and undone would be a copy");
        }

        [Test] public void PartsWithoutHoldComeDown()
        {
            var w = World(); var a = Being(); a.Bag.Add(M("stone"), 100_000_000);
            Assert.IsTrue(w.Do(a, Ask(MatterDo.Put, 0, 8, 0, matter: "stone", shape: "pillar")).Ok); Assert.IsTrue(w.Do(a, Ask(MatterDo.Put, 0, 14, 0, matter: "stone", shape: "wall")).Ok);
            var r = w.Do(a, Ask(MatterDo.Break, .5f, 9.5f, .5f)); Assert.IsTrue(r.Ok); Assert.AreEqual(1, r.Fallen.Count); Assert.AreEqual(4+7*3+3, r.Fallen[0].Cells.Count, "four of the pillar, the wall and its battlements"); Assert.AreEqual(1, r.Fallen[0].Drop); Assert.AreEqual(.45f, r.Fallen[0].Seconds, .01f);
            Assert.AreEqual(M("stone"), w.Grid.Id(0, 8, 0), "the foot stands"); Assert.AreEqual(0, w.Grid.Id(0, 14, 0));
            var heap = w.Heaps.Find(h => h.Id == r.Fallen[0].Heap); Assert.AreEqual(28*2_600_000L, heap.Of.Total); long bag = a.Bag.Total;
            w.Do(a, Ask(MatterDo.Gather, heap.X, heap.Y, heap.Z, 1)); Assert.IsTrue(w.Heaps.Contains(heap), "still falling"); w.Tick(1); w.Do(a, Ask(MatterDo.Gather, heap.X, heap.Y, heap.Z, 1)); Assert.IsFalse(w.Heaps.Contains(heap)); Assert.Greater(a.Bag.Total, bag);

            var still = World(true, new Laws { Shapes = true, Pull = Pull.None }); var s = Being(); s.Bag.Add(M("stone"), 100_000_000); Assert.IsTrue(still.Do(s, Ask(MatterDo.Put, 0, 20, 0, matter: "stone", shape: "wall")).Ok, "without gravity it stays where it is put");
        }

        [Test] public void SandSlidesAndGlassCracks()
        {
            var w = World(); var a = Being(); a.Bag.Add(M("sand"), 20_000_000); a.Bag.Add(M("glass"), 100_000_000);
            Assert.IsTrue(w.Do(a, Ask(MatterDo.Put, 0, 8, 0, matter: "sand", shape: "pillar")).Ok); w.Do(a, Ask(MatterDo.Take, .5f, 8.5f, .5f)); for (int y = 8; y < 13; y++) Assert.AreEqual(M("sand"), w.Grid.Id(0, y, 0)); Assert.AreEqual(0, w.Grid.Id(0, 13, 0));
            Assert.IsTrue(w.Do(a, Ask(MatterDo.Put, 10, 8, 10, matter: "glass", shape: "wall")).Ok); var r = w.Do(a, Ask(MatterDo.Break, 10.5f, 9.5f, 10.5f, 0, 10)); Assert.AreEqual(24, r.Cells, "one blow breaks the whole pane");
        }

        [Test] public void HeatColdAndPressure()
        {
            var w = World(); var a = Being(); a.Bag.Add(M("timber"), 7_000_000);
            Assert.IsTrue(w.Do(a, Ask(MatterDo.Put, 0, 8, 0, matter: "timber", shape: "pillar")).Ok); long sum = Sum(w, new[] { a });
            Assert.IsTrue(w.Do(a, Ask(MatterDo.Turn, .5f, 10.5f, .5f, 1, 60)).Ok); Assert.AreEqual(M("charcoal"), w.Grid.Id(0, 10, 0)); Assert.Greater(w.Gone, 0); Assert.AreEqual(sum, Sum(w, new[] { a }));
            w.Do(a, Ask(MatterDo.Turn, 10.5f, 4.5f, 10.5f, 2)); Assert.AreEqual(M("lava"), w.Grid.Id(10, 4, 10)); Assert.IsTrue(w.Do(a, Ask(MatterDo.Turn, 10.5f, 4.5f, 10.5f, 2, treat: Treat.Cool)).Ok); Assert.AreEqual(M("basalt"), w.Grid.Id(10, 4, 10));
            a.Bag.Add(M("ore"), 1_000_000); Assert.IsTrue(w.Do(a, Ask(MatterDo.Turn, 0, 8, 0, matter: "ore", shape: "bag")).Ok); Assert.AreEqual(600_000, a.Bag["metal"]);
        }

        [Test] public void ThingsFromAnyMatter()
        {
            var w = World(); var a = Being(); foreach (string m in new[] { "leaves", "timber", "stone", "metal", "gem", "ice" }) a.Bag.Add(M(m), 5_000_000);
            Made T(string m, string s) { var r = w.Do(a, Ask(MatterDo.Make, 0, 8, 0, matter: m, shape: s)); Assert.IsTrue(r.Ok, m+" "+r.No); return r.Made; }
            Made wood = T("timber", "maul"), iron = T("metal", "maul"), gem = T("gem", "blade"), ice = T("ice", "blade");
            Assert.Greater(iron.Damage, wood.Damage*2); Assert.Less(iron.Speed, wood.Speed); Assert.Greater(gem.Force, ice.Force); TestContext.WriteLine($"maul: timber {wood.Kilos:0.0} kg {wood.Damage:0} damage, metal {iron.Kilos:0} kg {iron.Damage:0} damage {iron.Speed:0.00}/s");
            long bag = a.Bag["metal"]; Assert.IsTrue(w.Do(a, Ask(MatterDo.Unmake, 0, 8, 0, matter: "metal", shape: "maul")).Ok); Assert.AreEqual(bag+iron.Grams, a.Bag["metal"]); Assert.AreEqual(5_000_000, a.Bag["metal"]);
            Assert.AreEqual(gem.Save(), Made.Load(gem.Save()).Save()); Assert.IsNull(Made.Load("maul:nothing:5")); Assert.IsNull(Made.Load("x"));
        }

        [Test] public void RepeatedAndHastyRequestsDoNothing()
        {
            var w = World(rules: new MatterRules { Pace = 50, Burst = 100 }); var a = Being(); var q = Ask(MatterDo.Take, 5, 7, 5, 2); q.Seq = 7;
            Assert.IsTrue(w.Do(a, q).Ok); long bag = a.Bag.Total; Assert.AreEqual(MatterNo.Repeated, w.Do(a, q).No); Assert.AreEqual(bag, a.Bag.Total);
            int ok = 0; for (int i = 0; i < 50; i++) if (w.Do(a, Ask(MatterDo.Take, -40+i, 6, 20, 2)).Ok) ok++; Assert.Less(ok, 12, "a client that sends too much is slowed down"); w.Tick(5); Assert.IsTrue(w.Do(a, Ask(MatterDo.Take, 20, 6, -20, 2)).Ok);
        }

        [Test] public void OpenGroundGrowsBackAndHomesStay()
        {
            var w = World(rules: new MatterRules { Pace = 0, Regrow = 60 }); var a = Being(); w.Plots.Add(new Plot { Id = "h", Owner = "a", X0 = 10, Y0 = 0, Z0 = 10, X1 = 20, Y1 = 20, Z1 = 20 });
            w.Do(a, Ask(MatterDo.Take, 0, 7, 0, 2)); w.Do(a, Ask(MatterDo.Take, 15, 7, 15, 2)); int both = w.Grid.Edits; w.Tick(30); Assert.AreEqual(both, w.Grid.Edits); w.Do(a, Ask(MatterDo.Take, 0, 5, 0, 1)); w.Tick(31); int mid = w.Grid.Edits; w.Tick(60);
            Assert.Less(mid, both+8); Assert.Greater(w.Grid.Edits, 0, "the home is as it was left"); Assert.AreEqual(M("dirt"), w.Grid.Id(0, 7, 0)); Assert.AreEqual(0, w.Grid.Id(15, 7, 15)); Assert.AreEqual(w.Balance, Counted(w));
        }

        [Test] public void SavesComeBackAndDamageIsNoticed([Values(true, false)] bool cubes)
        {
            var w = World(cubes); var a = Being(); var r = new Random(4); w.Plots.Add(new Plot { Id = "h", Owner = "a", X0 = 10, Y0 = 0, Z0 = 10, X1 = 20, Y1 = 20, Z1 = 20, Others = Right.Gather }); w.Plots.All[0].Friends["c"] = Right.Work;
            for (int i = 0; i < 80; i++) w.Do(a, new MatterAsk { Do = (MatterDo)r.Next(5), At = new V3(r.Next(-20, 20), r.Next(0, 12), r.Next(-20, 20)), Radius = 2.5f, Force = 200, Shape = "wall" });
            w.Restore("gm", d => d.Id%4 == 0); w.Tick(3.5);
            byte[] b = MatterWire.Save(w); var v = World(cubes); Assert.IsNull(MatterWire.Load(v, b)); CollectionAssert.AreEqual(b, MatterWire.Save(v)); Assert.AreEqual(w.Held(), v.Held()); Assert.AreEqual(Right.Work, v.Plots.At(12, 5, 12).Of("c"));
            for (int y = -16; y < 48; y++) for (int z = -48; z < 48; z++) for (int x = -48; x < 48; x++) if (w.Grid.Cell(x, y, z) != v.Grid.Cell(x, y, z)) Assert.Fail($"cell {x} {y} {z}");
            Assert.AreEqual(v.Balance, Counted(v), "the running balance came back with the cells");
            TestContext.WriteLine($"{(cubes ? "cubes" : "smooth")}: {w.Grid.Edits} changed cells, {b.Length} bytes, {b.Length/(float)w.Grid.Edits:0.00} per cell");
            string keep = MatterWire.SaveText(v);
            for (int i = 0; i < 200; i++) { var bad = (byte[])b.Clone(); bad[r.Next(bad.Length)] ^= (byte)(1 << r.Next(8)); Assert.IsNotNull(MatterWire.Load(v, bad)); }
            Assert.IsNotNull(MatterWire.Load(v, b.Take(b.Length/2).ToArray())); Assert.IsNotNull(MatterWire.LoadText(v, "%%%")); Assert.AreEqual(keep, MatterWire.SaveText(v), "a damaged save changes nothing"); Assert.IsNotNull(MatterWire.Load(World(!cubes), b), "other ground");
        }

        [Test] public void TheTerracesCanBeWorkedByTheSameRules()
        {
            var t = new VoxelWorld(); t.Set(30, 30, 30, Block.Plank); string old = t.Save(); var again = new VoxelWorld(); Assert.IsTrue(again.Load(old));
            var w = new MatterWorld("terraces", again.Grid, new Laws { Shapes = true }, true); Assert.AreEqual(1, w.Grid.Edits, "what was built there before stays"); Assert.AreNotEqual(0, w.Balance); Assert.AreEqual(Counted(w), w.Balance); int top = 47; while (again[32, top, 32] == Block.Air) top--;
            var a = new Doer { Id = "a", At = new V3(32, top, 32), Reach = 10, Strength = 60 }; var r = w.Do(a, Ask(MatterDo.Take, 32, top, 32, 2)); Assert.IsTrue(r.Ok); Assert.IsTrue(new VoxelWorld().Load(again.Save())); w.Restore("gm", d => true); Assert.AreEqual(old, again.Save());
        }

        [Test] public void MessagesArriveAsSent()
        {
            var w = World(false); var a = Being(); var mirror = World(false); var twin = World(false); var b = Being(); var r = new Random(2); var pen = new BitWriter(200); long ask = 0, delta = 0, cells = 0; int n = 0;
            for (int i = 0; i < 60; i++)
            {
                var q = MatterWire.Rounded(new MatterAsk { Do = (MatterDo)r.Next(4), At = new V3((float)r.NextDouble()*40-20, (float)r.NextDouble()*10, (float)r.NextDouble()*40-20), Radius = 2.5f, Force = 200, Shape = r.Next(3) == 0 ? "wall" : null, Seq = (uint)i+1 });
                pen.Reset(); MatterWire.Write(pen, q); var back = MatterWire.Read(new BitReader().Set(pen.Data, 0, pen.Length));
                Assert.AreEqual((q.Do, q.At.X, q.At.Y, q.At.Z, q.Radius, q.Force, q.Shape, q.Seq), (back.Do, back.At.X, back.At.Y, back.At.Z, back.Radius, back.Force, back.Shape, back.Seq));
                var ans = w.Do(a, q); twin.Do(b, back); if (!ans.Ok || ans.Deed == 0) continue;
                byte[] d = MatterWire.Delta(w.History.Last, false); Assert.IsTrue(MatterWire.Apply(mirror.Grid, d, false)); ask += pen.Length; delta += d.Length; cells += w.History.Last.Cells.Count; n++;
                Assert.IsFalse(MatterWire.Apply(new MatterGrid(new MatterGridTests.Plain()), d.Take(d.Length-1).ToArray(), false));
            }
            for (int y = -16; y < 48; y++) for (int z = -48; z < 48; z++) for (int x = -48; x < 48; x++) { ushort v = w.Grid.Cell(x, y, z); if (v != mirror.Grid.Cell(x, y, z) || v != twin.Grid.Cell(x, y, z)) Assert.Fail($"cell {x} {y} {z}"); }
            Assert.Greater(n, 20); TestContext.WriteLine($"{n} changes with {cells/n} cells each: request {ask/n} bytes, changed cells {delta/n} bytes");
        }
    }
}
