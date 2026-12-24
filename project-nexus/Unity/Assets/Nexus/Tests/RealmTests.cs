using System;
using System.Linq;
using NUnit.Framework;
using Nexus.Net;

namespace Nexus.Tests
{
    public class RealmTests
    {
        [Test] public void BookIsWhole()
        {
            foreach (var r in RealmBook.All) { Assert.AreSame(r, RealmBook.Get(r.Id)); Assert.AreSame(r, RealmBook.Get(r.Net)); Assert.IsTrue(r.Ground == null || Grounds.Get(r.Ground) != null, r.Id); Assert.IsTrue(r.Ground == null || r.Laws.Shapes); }
            foreach (var p in RealmBook.Passages) { Assert.IsTrue(RealmBook.Has(p.From) && RealmBook.Has(p.To), p.Id); Assert.IsTrue(RealmBook.Passages.Any(q => q.From == p.To), "no way out of "+p.To); }
            Assert.AreSame(RealmBook.Meridian, RealmBook.Get("no such realm")); Assert.AreEqual(1, RealmBook.Meridian.Laws.Power("anything")); Assert.AreEqual(1.15f, RealmBook.Pebble.Laws.Power("matter"));
        }

        [Test] public void LawsDecideWhereAndHowFastThingsFall()
        {
            var even = new Laws(); Assert.AreEqual(-1, even.DownAt(new V3(5, 5, 5)).Y); Assert.AreEqual(1.01f, even.FallTime(5), .01f);
            var ball = RealmBook.Pebble.Laws; var d = ball.DownAt(new V3(30, 0, 0)); Assert.AreEqual(-1, d.X, 1e-5f); Assert.AreEqual(1, ball.DownAt(new V3(0, -30, 0)).Y, 1e-5f);
            Assert.AreEqual(0, new Laws { Pull = Pull.None }.FallTime(5)); Assert.AreEqual(new Laws().FallTime(5)/2, new Laws { Time = 2 }.FallTime(5), 1e-4f, "time runs twice as fast");
        }

        static Gatehouse House() => new Gatehouse(Enumerable.Range(0, 32).Select(i => (byte)i).ToArray());
        static Traveller Being(string id = "a") { var t = new Traveller { Id = id, At = new V3(-28, .12f, 68), Age = 100 }; t.State = () => id+" level 7, suit, task 3 open, health 61, rest 12.5"; return t; }

        [Test] public void ACrossingChangesThePlaceAndNothingElse()
        {
            var h = House(); var t = Being(); h.Enter(t); string state = t.State(); string[] way = { "terraces_in", "pebble_in", "pebble_home", "pebble_direct", "pebble_out", "terraces_out" }; long now = 1000;
            foreach (string w in way) { var p = RealmBook.Way(w); t.At = p.At; Assert.AreEqual(CrossNo.None, h.Leave(t, w, now, out var k), w); Assert.AreEqual(p.From, t.Realm, "nothing happens before the arrival"); Assert.AreEqual(CrossNo.None, h.Arrive(t, k, now+2), w); Assert.AreEqual(p.To, t.Realm); Assert.AreEqual(p.Exit.X, t.At.X); now += 10; }
            Assert.AreEqual("meridian", t.Realm); Assert.AreEqual(state, t.State()); Assert.AreEqual(100, t.Age); Assert.AreEqual(1, h.Count("meridian")); Assert.AreEqual(0, h.Count("pebble/a"));
        }

        [Test] public void TheServerChecksEveryCrossing()
        {
            var h = House(); var t = Being(); h.Enter(t);
            Assert.AreEqual(CrossNo.Unknown, h.Leave(t, "nowhere", 0, out _)); Assert.AreEqual(CrossNo.Elsewhere, h.Leave(t, "pebble_out", 0, out _));
            t.At = new V3(0, 0, 0); Assert.AreEqual(CrossNo.Far, h.Leave(t, "terraces_in", 0, out _)); t.At = new V3(float.NaN, 0, 0); Assert.AreEqual(CrossNo.Far, h.Leave(t, "terraces_in", 0, out _)); t.At = new V3(-28, 0, 68);
            t.LastHit = 98; Assert.AreEqual(CrossNo.Fighting, h.Leave(t, "terraces_in", 0, out _)); t.LastHit = 0;
            Assert.AreEqual(CrossNo.None, h.Leave(t, "terraces_in", 0, out var k)); Assert.AreEqual(CrossNo.Busy, h.Leave(t, "terraces_in", 1, out _), "one crossing at a time");
            // A ticket is good once, for one being, for a minute, and nobody can write one.
            var other = Being("b"); Assert.AreEqual(CrossNo.Forged, h.Arrive(other, k, 2)); var fake = new Ticket { Number = 99, Until = 500, Who = "a", Passage = "pebble_direct", Room = "pebble/a", Digest = k.Digest, Sign = k.Sign }; Assert.AreEqual(CrossNo.Forged, h.Arrive(t, fake, 2)); Assert.AreEqual(CrossNo.Forged, h.Arrive(t, null, 2));
            Assert.AreEqual(CrossNo.None, h.Arrive(t, k, 2)); Assert.AreEqual(CrossNo.Used, h.Arrive(t, k, 3)); Assert.AreEqual("terraces", t.Realm);
            t.At = new V3(0, 40, 0); Assert.AreEqual(CrossNo.None, h.Leave(t, "terraces_out", 10, out k)); Assert.AreEqual(CrossNo.Late, h.Arrive(t, k, 100)); Assert.AreEqual("terraces", t.Realm, "it stays where it was"); Assert.AreEqual(CrossNo.None, h.Leave(t, "terraces_out", 101, out k), "and may try again");
            // Whoever changes what it carries between leaving and arriving does not get through.
            string s = "gold 5"; t.State = () => s; h.Cancel(t, k); Assert.AreEqual(CrossNo.None, h.Leave(t, "terraces_out", 102, out k)); s = "gold 500"; Assert.AreEqual(CrossNo.Changed, h.Arrive(t, k, 103));
            // It is still on this side with what it has now, so the gate may look again at once. The old ticket stays worthless.
            var stale = k; Assert.AreEqual("terraces", t.Realm); Assert.AreEqual(CrossNo.None, h.Leave(t, "terraces_out", 103, out k)); Assert.AreEqual(CrossNo.None, h.Arrive(t, k, 103)); Assert.AreEqual("meridian", t.Realm); Assert.AreNotEqual(CrossNo.None, h.Arrive(t, stale, 104));
        }

        [Test] public void RoomsHaveALimitAndKeepPlacesForThoseOnTheWay()
        {
            var h = House(); h.Capacity = 2; Ticket k = null; int no = 0;
            for (int i = 0; i < 4; i++) { var t = new Traveller { Id = "p"+i, Realm = "terraces", At = new V3(0, 40, 0), Age = 50 }; h.Enter(t); var r = h.Leave(t, "terraces_out", 5, out var q); if (r == CrossNo.Full) no++; else { Assert.AreEqual(CrossNo.None, r); k = q; if (i == 0) h.Arrive(t, q, 6); } }
            Assert.AreEqual(2, no, "one is there, one is on the way, two wait"); Assert.IsNotNull(k); Assert.AreEqual("pebble/g1", Gatehouse.RoomOf(RealmBook.Pebble, "a", "g1")); Assert.AreEqual("terraces/a", Gatehouse.RoomOf(RealmBook.Terraces, "a", "g1"));
            RealmBook.Meridian.Tallest = 10; try { var g = new Traveller { Id = "giant", Realm = "terraces", At = new V3(0, 40, 0), Height = 40, Age = 50 }; Assert.AreEqual(CrossNo.TooTall, House().Leave(g, "terraces_out", 0, out _)); } finally { RealmBook.Meridian.Tallest = 0; }
        }

        [Test] public void NoLawDecidesAFight()
        {
            foreach (var r in RealmBook.All) foreach (var p in r.Laws.Powers) { Assert.GreaterOrEqual(p.Value, .85f); Assert.LessOrEqual(p.Value, 1.15f); }
            var l = new Laws().With("a", 50).With("b", 0).With("c", 1.1f); Assert.AreEqual((1.15f, .85f, 1.1f), (l.Power("a"), l.Power("b"), l.Power("c")));
        }

        [Test] public void AMadeWorldPrintsNoWealth()
        {
            var r = new Realm { Id = "own", Weekly = 5000 }; var c = new Exports(); var bag = new Stock(); byte gem = Matters.Get("gem").Net, wood = Matters.Get("timber").Net; bag.Add(wood, 9_000_000); double now = 1000;
            c.Enter(r, bag); bag.Remove(wood, 4_000_000); bag.Add(gem, 80_000_000);                              // a world full of gems
            Assert.AreEqual(75_000_000, c.Leave(r, bag, now)); Assert.AreEqual(5_000_000, bag[gem], "a little per week"); Assert.AreEqual(5_000_000, bag[wood], "one's own comes along");
            for (int i = 0; i < 5; i++) { c.Enter(r, bag); Assert.AreEqual(80_000_000, bag[gem], "the rest waited"); c.Leave(r, bag, now+i); Assert.AreEqual(5_000_000, bag[gem], "coming and going adds nothing"); }
            var maul = new Made { Shape = "maul", Matter = gem, Grams = 400_000 }; Assert.IsFalse(c.Pass(r, maul, now)); Assert.IsTrue(c.Pass(r, maul, now+Exports.Week)); Assert.IsFalse(c.Pass(r, new Made { Shape = "maul", Matter = gem, Grams = 4_700_000 }, now+Exports.Week));
            var open = new Stock(); open.Add(gem, 7); Assert.AreEqual(0, new Exports().Leave(new Realm { Export = true }, open, 0)); Assert.AreEqual(7, open[gem]);
            foreach (var q in RealmBook.All) if (q.Share == Share.Own) Assert.IsFalse(q.Export, q.Id+" is somebody's own and open");
        }

        /// <summary>A finding, not a wish: the arena sends places as 16 bit in steps of 1/128 m. A city of two kilometres needs places relative to a sector.</summary>
        [Test] public void ArenaMessagesReachOnly256Metres()
        {
            float Sent(float x) => Ent.Of(new Actor { Kind = Kind.Person, Health = 100, Body = new Pawn { Pos = new V3(x, 0, 0) } }, 0, new RuleSet()).Pos.X;
            Assert.AreEqual(255, Sent(255), .01f); Assert.AreEqual(256, Sent(300), .01f); Assert.AreEqual(256, Sent(1000), .01f);
            var p = new Place(1000, 0, -700); var c = new Place(1003.25, 0, -690); Assert.AreEqual(3.25f, Sent((c-p).X), .01f, "relative to a sector the same 16 bits are enough anywhere");
        }

        [Test] public void SavedStatesAreRepaired()
        {
            var s = new RealmSave { realm = "gone", x = 5, things = null }; s.visits.Add(new RealmVisit { realm = "also gone" }); s.Visit("pebble").seconds = 9; s.Tidy(); Assert.AreEqual("", s.realm); Assert.AreEqual(1, s.visits.Count); Assert.IsNotNull(s.things);
            s = new RealmSave { realm = "pebble", y = float.NaN }; Assert.IsFalse(s.Tidy().Any); Assert.IsTrue(new RealmSave { realm = "pebble", y = 30 }.Tidy().Any);
        }

        [Test] public void PlacesStayExactFarAway()
        {
            var a = new Place(9.46e15, -4.2e12, 17); var b = a; float walked = 0;                                       // a light year from the middle
            for (int i = 0; i < 100000; i++) { b += new V3(.01f, 0, -.003f); walked += .01f; }
            // Between 512 and 1024 a float has steps of 1/16384 m. Equal steps are all rounded the same way, so the errors add up to half of that per step at most.
            const float most = 100000*.5f/16384; var d = b-a; Assert.AreEqual(1000, d.X, most); Assert.AreEqual(-300, d.Z, most); var c = b+d*-1; Assert.AreEqual(0, (c-a).Sqr, 1e-6f);
            float plain = 1e6f, sum = 0; for (int i = 0; i < 1000; i++) { float n = plain+.01f; sum += n-plain; plain = n; } Assert.Greater(MathF.Abs(sum-10), 1, "a plain float loses the step at a thousand kilometres");
            Assert.AreEqual(new Place(-.5, 0, 0).SX, -1); Assert.AreEqual(1023.5f, new Place(-.5, 0, 0).X);
        }

        [Test] public void APlanetIsMovedAndNotLost()
        {
            var g = new Globe(24, 5); var (r0, w0) = g.Total(); for (int i = 0; i < 300; i++) g.Step(); var (r1, w1) = g.Total(); Assert.AreEqual(r0, r1); Assert.AreEqual(w0, w1, "water only moves");
            long life = g.Life.Sum(v => (long)v); Assert.Greater(life, 0, "something grows"); int at = g.At(.3f, .4f, .8f), low = g.Rock[at]; int n = g.Strike(.3f, .4f, .8f, .4f, 3000); Assert.Greater(n, 50); Assert.Less(g.Rock[at], low-2000); Assert.AreEqual(r0, g.Total().rock, "the rock lies on the rim"); Assert.Less(g.Life.Sum(v => (long)v), life);
            byte[] b = g.Save(); var h = new Globe(24, 1); Assert.IsTrue(h.Load(b)); CollectionAssert.AreEqual(g.Rock, h.Rock); CollectionAssert.AreEqual(g.Water, h.Water); CollectionAssert.AreEqual(g.Life, h.Life); Assert.IsFalse(h.Load(new byte[] { 1, 2, 3 }));
            for (int i = 0; i < g.Count; i++) { g.Direction(i, out float x, out float y, out float z); Assert.AreEqual(i, g.At(x, y, z)); }
        }

        [Test] public void GroundsAreAlwaysTheSame()
        {
            foreach (string id in new[] { "pebble", "yard", "yard_blocks", "terraces" })
            {
                IGround a = Grounds.Get(id), b = Grounds.Get(id); int solid = 0, anchors = 0;
                for (int y = a.Low.y; y < a.High.y; y++) for (int z = a.Low.z; z < a.High.z; z++) for (int x = a.Low.x; x < a.High.x; x++)
                {
                    byte[] i1 = new byte[4096], f1 = new byte[4096], i2 = new byte[4096], f2 = new byte[4096]; a.Fill(x, y, z, i1, f1); b.Fill(x, y, z, i2, f2); CollectionAssert.AreEqual(i1, i2); CollectionAssert.AreEqual(f1, f2);
                    for (int i = 0; i < 4096; i++) { Assert.IsTrue(i1[i] == 0 == (f1[i] == 0), "a kind without fill"); if (f1[i] > 127) solid++; if (Matters.Get(i1[i]).Anchor) anchors++; }
                }
                Assert.Greater(solid, 5000, id); if (id != "terraces") Assert.Greater(anchors, 100, id+" has nothing that holds it"); TestContext.WriteLine($"{id}: {solid} full cells");
            }
        }

        [Test] public void OnABallEveryoneFallsToTheMiddle()
        {
            var w = new MatterWorld("pebble", new MatterGrid(Grounds.Get("pebble")), RealmBook.Pebble.Laws, false, new MatterRules { Pace = 0 }); var a = new Doer { Id = "a", At = new V3(0, -34, 0), Reach = 20, Strength = 200 }; a.Bag.Add(Matters.Get("ice").Net, 90_000_000);
            int y = -46; while (!w.Grid.Solid(0, y, 0)) y++; Assert.IsTrue(w.Do(a, new MatterAsk { Do = MatterDo.Break, At = new V3(.5f, y-.5f, .5f), Radius = 2, Force = 200 }).Ok, "the blow"); foreach (var h in w.Heaps) { Assert.Greater(h.Y, y-1, "up is down there"); Assert.IsTrue(w.Grid.Solid(h.X, h.Y+1, h.Z), $"the heap at {h.X} {h.Y} {h.Z} hangs in the air"); }
        }
    }
}
