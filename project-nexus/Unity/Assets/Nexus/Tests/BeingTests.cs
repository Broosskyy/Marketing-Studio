using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Nexus.Tests
{
    public class BeingTests
    {
        static GearDef Thing(GearType t) => Gears.Sample(t);
        static Being Body(string id, float size = 1) => Being.Of(BeingKinds.All.Find(k => k.Body == id)?.Id ?? "human", null, id, size);

        // ---- bodies and kinds
        [Test] public void EveryBodyHasACoreAndOwnNames()
        {
            foreach (var b in Bodies.All)
            {
                var s = Sockets.Of(b);
                Assert.AreEqual(s.Length, s.Select(x => x.Id).Distinct().Count(), b.Id);
                Assert.IsNotNull(Sockets.Get(b, "core"), b.Id);
                foreach (var x in s) { Assert.IsNotEmpty(x.Ways, b.Id+" "+x.Id); Assert.AreNotEqual(SocketFor.None, x.For); Assert.Less(Math.Abs(x.Y), 1.3f); }
                foreach (SocketFor f in Enum.GetValues(typeof(SocketFor))) Assert.IsNotNull(Sockets.For(b, f), b.Id+" "+f);
            }
            Assert.IsNotNull(Sockets.Of(null)[0]);
            Assert.GreaterOrEqual(Bodies.More.Count(), 6);
        }
        [Test] public void EveryKindIsComplete()
        {
            foreach (var k in BeingKinds.All)
            {
                Assert.IsTrue(Bodies.Has(k.Body), k.Id);
                Assert.AreSame(k, BeingKinds.Get(k.Net));
                foreach (var a in k.Born) Assert.IsNotNull(Abilities.Get(a), k.Id+" "+a);
                if (k.Weak != null) Assert.IsNotNull(Sockets.Get(Bodies.Get(k.Body), k.Weak), k.Id);
                Assert.IsNotEmpty(k.Pools);
            }
            Assert.AreEqual("human", BeingKinds.Get("of a later version").Id);
        }
        [Test] public void NoMatterIsBetterThanAnother()
        {
            foreach (Stuff s in Enum.GetValues(typeof(Stuff)))
            {
                float sum = 0; int n = 0;
                foreach (Element e in Enum.GetValues(typeof(Element))) { float k = Toughness.Of(s, e); Assert.That(k, Is.InRange(.5f, 1.5f)); sum += k; n++; }
                Assert.AreEqual(1, sum/n, .02f, s.ToString());
                Assert.Greater(Toughness.Of(s, Toughness.Weak(s)), 1.1f, s.ToString());
            }
        }

        // ---- gear on every body
        [Test] public void EveryGearFindsAPlaceOnEveryBodyWithAReason()
        {
            var grades = new Dictionary<FitGrade, int>();
            foreach (var b in Bodies.All)
                foreach (float size in new[] { 1f, .2f, 4f })
                    foreach (GearType t in Enum.GetValues(typeof(GearType)))
                    {
                        var being = Body(b.Id, size);
                        var f = Fitting.Try(being, Thing(t));
                        string at = $"{t} on {b.Id} x{size}: {f}";
                        Assert.IsTrue(f.Ok, at);
                        var s = Sockets.Get(being.Plan, f.Socket);
                        Assert.IsNotNull(s, at);
                        Assert.IsTrue(s.Takes(f.Way), at);
                        Assert.Greater(f.Scale, 0, at);
                        if (f.Grade == FitGrade.Made) Assert.AreEqual(FitWhy.AsMade, f.Why, at); else Assert.AreNotEqual(FitWhy.AsMade, f.Why, at);
                        if (f.Way != Carry.Manifest && f.Way != Carry.Absorb) Assert.That(f.Scale, Is.InRange(Fitting.Shrink, Fitting.Grow), at);
                        if (size == 1) grades[f.Grade] = grades.TryGetValue(f.Grade, out int n) ? n+1 : 1;
                    }
            TestContext.WriteLine(string.Join(", ", grades.OrderBy(g => g.Key).Select(g => g.Key+" "+g.Value)));
        }
        [Test] public void TheTableOfAnswers()
        {
            // The table of the document is written by this test, so that it cannot say something else than the code.
            foreach (var t in new[] { GearType.Sword, GearType.Hammer, GearType.Gun, GearType.Helmet, GearType.Cloak, GearType.Exosuit, GearType.Artefact, GearType.Floating })
                TestContext.WriteLine(t+" | "+string.Join(" | ", Bodies.All.Select(b => { var f = Fitting.Try(Body(b.Id), Thing(t)); return $"{b.Id}: {f.Socket} {f.Way} {f.Grade} x{f.Scale:0.00} {f.Why}"; })));
        }
        [Test] public void KnownAnswers()
        {
            Fit F(string body, GearType t, float size = 1) => Fitting.Try(Body(body, size), Thing(t));
            var f = F("juno", GearType.Sword);
            Assert.AreEqual((FitGrade.Made, "grip_r", Carry.Hand), (f.Grade, f.Socket, f.Way));
            // No hand: it floats beside the body.
            f = F("tessel", GearType.Sword);
            Assert.AreEqual((FitGrade.Adapted, Carry.Orbit), (f.Grade, f.Way));
            // A hand of water holds a sword, a face of water swallows the helmet.
            Assert.AreEqual(Carry.Hand, F("rill", GearType.Sword).Way);
            Assert.AreEqual((FitGrade.Absorbed, "crest"), (F("rill", GearType.Helmet).Grade, F("rill", GearType.Helmet).Socket));
            // A machine has rails instead of fists.
            Assert.AreEqual(Carry.Mount, F("gimbal", GearType.Gun).Way);
            // Thumb-sized and thirty metres tall: no workshop bridges that, the thing takes the size it needs.
            f = F("thimble", GearType.Sword);
            Assert.AreEqual((Carry.Manifest, FitWhy.TooLong), (f.Way, f.Why));
            Assert.AreEqual(.3f/1.8f, f.Scale, .001f);
            f = F("tor", GearType.Sword);
            Assert.AreEqual((Carry.Manifest, FitWhy.TooSmall), (f.Way, f.Why));
        }
        [Test] public void OnlyWhatBelongsToSomebodyElseIsRefused()
        {
            var g = Gears.Sample(GearType.Sword); g.Bound = "somebody";
            var b = Body("juno"); b.Id = "nobody";
            var f = Fitting.Try(b, g);
            Assert.IsFalse(f.Ok);
            Assert.AreEqual(FitWhy.Bound, f.Why);
            b.Id = "somebody";
            Assert.IsTrue(Fitting.Try(b, g).Ok);
        }
        [Test] public void AFullPlaceSendsTheNextThingElsewhere()
        {
            var b = Body("juno");
            var first = b.Wear("tideblade"); var second = b.Wear("gavel"); var third = b.Wear("lark");
            Assert.AreEqual("grip_r", first.Socket);
            Assert.AreEqual("grip_l", second.Socket);
            Assert.AreNotEqual("grip_r", third.Socket); Assert.AreNotEqual("grip_l", third.Socket);
            Assert.IsTrue(third.Ok);
            // Layers share a place: suit and cloak do not fight for the back.
            Assert.IsTrue(b.Wear("halcyon").Ok);
            Assert.AreEqual(4, b.Gear.Count);
        }
        [Test] public void AnotherBodyAndBackLosesNothing()
        {
            foreach (var other in Bodies.All.Select(x => x.Id))
            {
                var b = Being.From(new Profile());
                var was = b.Gear.ToArray();
                Assert.Greater(was.Length, 2);
                b.Reshape(other);
                CollectionAssert.AreEquivalent(was.Select(w => w.Item), b.Gear.Select(w => w.Item), other);
                foreach (var w in b.Gear) Assert.IsNotNull(Sockets.Get(b.Plan, w.Socket), other+" "+w.Item);
                b.Reshape("juno");
                CollectionAssert.AreEquivalent(was.Select(w => w.Item), b.Gear.Select(w => w.Item), other);
            }
        }

        // ---- size
        [Test] public void SizeFollowsItsLaws()
        {
            float[] h = { .2f, .3f, .9f, 1.8f, 4, 12, 30, 60 };
            for (int i = 1; i < h.Length; i++)
            {
                Assert.Greater(Sizes.Pace(h[i]), Sizes.Pace(h[i-1]));
                Assert.GreaterOrEqual(Sizes.Time(h[i]), Sizes.Time(h[i-1]));
                Assert.GreaterOrEqual(Sizes.Reach(h[i]), Sizes.Reach(h[i-1]));
                Assert.Greater(Sizes.View(h[i]), Sizes.View(h[i-1]));
            }
            Assert.AreEqual(1, Sizes.Pace(1.8f), .001f); Assert.AreEqual(1, Sizes.Reach(1.8f), .001f); Assert.AreEqual(1, Sizes.Time(1.8f), .001f);
            var g = Bodies.Grown("juno", 10);
            Assert.AreEqual(18, g.Height, .01f); Assert.AreEqual(62000, g.Mass, 1); Assert.AreEqual(WeightClass.Giant, g.Weight);
            Assert.AreSame(g, Bodies.Grown("juno", 10));
            Assert.AreSame(Sockets.Of(BodyPlans.Get("juno")), Sockets.Of(g));
            Assert.AreEqual(Sizes.Most, Bodies.Grown("tor", 50).Height, .01f);
            Assert.AreEqual(Sizes.Least, Bodies.Grown("thimble", .01f).Height, .01f);
        }
        [Test] public void APushKeepsTheOrderAndThrowsNobodyOutOfTheWorld()
        {
            Assert.AreEqual(10, Sizes.Shove(10, 75), .001f);
            Assert.AreEqual(17, Sizes.Shove(10, .6f), .001f);
            Assert.Greater(Sizes.Shove(10, 62), Sizes.Shove(10, 420));
            Assert.AreEqual(0, Sizes.Shove(10, 160000));
        }
        [Test] public void SteppingOnSomebodyIsFair()
        {
            Assert.AreEqual(Meeting.Peers, Sizes.Meet(1.8f, 2.5f));
            Assert.AreEqual(Meeting.Brush, Sizes.Meet(6, 1.8f));
            Assert.AreEqual(Meeting.Terrain, Sizes.Meet(30, 1.8f));
            Assert.AreEqual(Meeting.Terrain, Sizes.Meet(1.8f, .2f));
            Assert.AreEqual(0, Sizes.Trample(30, 1.8f, 9, .2f));      // nobody saw it coming
            Assert.AreEqual(0, Sizes.Trample(30, 1.8f, 1, 1));        // a foot that is put down
            Assert.AreEqual(0, Sizes.Trample(1.8f, 30, 9, 1));        // the small one stamps
            Assert.That(Sizes.Trample(30, 1.8f, 9, 1), Is.InRange(.1f, .34f));
            for (float v = 1; v < 200; v += 7) Assert.LessOrEqual(Sizes.Trample(60, .2f, v, 5), .34f);
        }

        // ---- saves and messages
        [Test] public void ABeingSurvivesItsSave()
        {
            var b = Being.Of("geometric", "Seven Sides", null, 1.25f);
            b.Id = "b1"; b.Origin = "somewhere"; b.Level = 7; b.Xp = 1234; b.Paths.Add("mystic"); b.Paths.Add("technology"); b.Forms.Add("self"); b.Looks["paint"] = "sea and sand";
            b.Wear("lark"); b.Wear("core_ember");
            b.Unknown.Add("dream blue 4");
            string text = b.Pack();
            var c = Being.Unpack(text);
            Assert.AreEqual(text, c.Pack());
            Assert.AreEqual(("Seven Sides", "geometric", "somewhere", 1.25f, 7), (c.Name, c.Kind, c.Origin, c.Size, c.Level));
            Assert.AreEqual("sea and sand", c.Looks["paint"]);
            CollectionAssert.AreEqual(b.Gear, c.Gear);
            CollectionAssert.Contains(c.Unknown, "dream blue 4");
        }
        [Test] public void DamagedTextNeverThrows()
        {
            Assert.IsNull(Being.Unpack(null)); Assert.IsNull(Being.Unpack("")); Assert.IsNull(Being.Unpack("{\"version\":3}"));
            var b = Being.Unpack("being 1\nsize NaN\nsize -3\nlevel x\ngear a\ngear a b 9\npool energy\nkind\n\nlook\nkind nothing_we_know\nbody neither");
            Assert.AreEqual((1f, 1, 0), (b.Size, b.Level, b.Gear.Count));
            Assert.AreEqual("human", b.Is.Id);
            Assert.AreEqual("juno", b.Plan.Id);
            Assert.IsTrue(b.Pack().Contains("kind nothing_we_know"), "what a later version wrote is kept");
            var r = new Random(5); string good = Being.From(new Profile()).Pack();
            for (int i = 0; i < 400; i++) { var s = good.ToCharArray(); for (int k = 0; k < 6; k++) s[r.Next(6, s.Length)] = (char)r.Next(10, 126); var x = Being.Unpack(new string(s)); if (x != null) { _ = x.Plan.Height; x.Pack(); } }
        }
        [Test] public void AnOldSaveIsABeing()
        {
            var p = new Profile();
            var b = Being.From(p);
            Assert.AreEqual(("human", "juno", "meridian"), (b.Kind, b.Body, b.Origin));
            CollectionAssert.Contains(b.Gear.Select(g => g.Item), p.Worn(Slot.Armor));
            Assert.AreEqual("grip_r", b.Gear.Find(g => g.Item == p.Get("weapon1")).Socket);
            Assert.AreEqual("chest", b.Gear.Find(g => g.Item == p.Worn(Slot.Armor)).Socket);
            for (int i = 0; i < PowerBook.Slots; i++) Assert.AreEqual(PowerBook.Slot(p, i), b.Abilities[i]);
            foreach (var a in b.Abilities) Assert.IsNotNull(Abilities.Get(a), a);
            CollectionAssert.Contains(b.Forms, "suit");
        }
        [Test] public void AMessageCarriesTheBody()
        {
            foreach (var k in BeingKinds.All)
            {
                var b = Being.Of(k.Id, null, null, 1.5f); b.Wear("lark"); b.Wear("tideblade"); b.Wear("core_ember");
                var w = new Nexus.Net.BitWriter(256);
                b.Write(w, 2);
                Assert.IsFalse(w.Overflow);
                var c = Being.Read(new Nexus.Net.BitReader().Set(w.Data, 0, w.Length), out byte form);
                Assert.AreEqual((b.Is.Id, b.Body, b.Size, (byte)2), (c.Is.Id, c.Body, c.Size, form));
                CollectionAssert.AreEqual(b.Gear, c.Gear, k.Id);
                if (k.Net == 0) TestContext.WriteLine("body, form and three pieces of gear: "+w.Bits+" bits");
            }
        }
    }
}
