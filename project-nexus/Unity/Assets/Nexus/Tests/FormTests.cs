using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Nexus.Tests
{
    public class FormTests
    {
        static readonly Around Fine = new Around { Energy = 1, Ground = true };
        static FormDef stone, wolf;

        [OneTimeSetUp] public void Samples()
        {
            // Forms that exist only here, so the rules can be tried without promising content.
            stone = Forms.Has("test_stone") ? Forms.Get("test_stone") : Make(new FormDef { Id = "test_stone", Net = 250, Name = "Stone", Kind = FormKind.Armour, Way = "shell", Rest = 20, NeedsGround = true, Suffers = .5f, Can = Can.Carry });
            wolf = Forms.Has("test_wolf") ? Forms.Get("test_wolf") : Make(new FormDef { Id = "test_wolf", Net = 251, Name = "Wolf", Kind = FormKind.Travel, Way = "leap", Weapons = false, Gear = GearMode.Hidden });
        }
        static FormDef Make(FormDef f) { Forms.Add(f); return f; }
        static List<string> Run(Changer c, float seconds, float step = 1/60f, bool fighting = false)
        {
            var l = new List<string>();
            for (float t = 0; t < seconds; t += step) { c.Tick(step, fighting); l.AddRange(c.Marks); c.Marks.Clear(); }
            return l;
        }

        [Test] public void EveryFormHasAWayAndAFallback()
        {
            foreach (var f in Forms.All)
            {
                Assert.IsTrue(Shifts.Has(f.Way), f.Id+" "+f.Way);
                if (f.Base != null) Assert.IsTrue(Forms.Has(f.Base), f.Id);
                if (f.Body != null && f.Body != "armour") Assert.IsTrue(BodyPlans.Has(f.Body), f.Id);
                Assert.AreSame(f, Forms.Get(f.Net));
            }
            Assert.AreEqual(Forms.All.Count, Forms.All.Select(f => f.Net).Distinct().Count());
        }

        [Test] public void EveryWaySwitchesOnceAndEndsOnce()
        {
            foreach (var w in Shifts.All)
            {
                foreach (var s in new[] { w.In, w.Out })
                {
                    Assert.AreEqual(1, s.Count(x => x.Switch), w.Id);
                    foreach (var x in s) { Assert.Greater(x.Length, .05f, w.Id); foreach (var m in x.Marks) Assert.LessOrEqual(m.at, x.Length, w.Id+" "+m.name); }
                    // After the switch nothing may throw the change back.
                    int k = Array.FindIndex(s, x => x.Switch);
                    Assert.IsFalse(s.Skip(k).Any(x => x.Breaks), w.Id);
                }
                Assert.Less(w.InLength, 3.2f, w.Id+" takes too long");
            }
        }

        [Test] public void ThereAndBackWithEveryMarkOnce()
        {
            foreach (float step in new[] { 1/240f, 1/60f, .1f, 5f })
            {
                var c = new Changer(); Assert.AreEqual(Refusal.None, c.Begin(Forms.Get("suit"), Fine));
                Assert.AreEqual("self", c.Shown.Id);
                var marks = c.Marks.ToList(); c.Marks.Clear(); marks.AddRange(Run(c, 4, step));
                CollectionAssert.AreEqual(new[] { "call", "switch", "lock", "lock", "done", "end" }, marks, "step "+step);
                Assert.AreEqual("suit", c.Now.Id); Assert.IsFalse(c.Busy);
                Assert.IsTrue(c.End()); marks = Run(c, 3, step);
                Assert.AreEqual(1, marks.Count(m => m == "switch")); Assert.AreEqual(1, marks.Count(m => m == "end"));
                Assert.AreEqual("self", c.Now.Id);
            }
        }

        [Test] public void SurgeNeedsItsBaseAndFallsBackToIt()
        {
            var c = new Changer();
            Assert.AreEqual(Refusal.WrongBase, c.Begin(Forms.Get("overdrive"), Fine));
            c.Set(Forms.Get("suit"));
            Assert.AreEqual(Refusal.Energy, c.Begin(Forms.Get("overdrive"), new Around { Energy = .5f, Ground = true }));
            Assert.AreEqual(Refusal.None, c.Begin(Forms.Get("overdrive"), Fine));
            Run(c, 2); Assert.AreEqual("overdrive", c.Now.Id);
            Run(c, 20); Assert.AreEqual("overdrive", c.Now.Id);
            Run(c, 2); Assert.AreEqual("suit", c.Now.Id);
        }

        [Test] public void OnlyAnEarlyHeavyHitThrowsBack()
        {
            var c = new Changer(); c.Begin(stone, Fine); Run(c, .2f);
            Assert.IsTrue(c.Shock()); Assert.AreEqual("self", c.Now.Id); Assert.IsFalse(c.Busy);
            Assert.AreEqual(Refusal.Resting, c.Begin(stone, Fine));
            Run(c, 8); Assert.AreEqual(Refusal.None, c.Begin(stone, Fine));
            Run(c, .9f); Assert.IsFalse(c.Shock()); Run(c, 3); Assert.AreEqual("test_stone", c.Now.Id);
        }

        [Test] public void GroundRoomRestAndFight()
        {
            var c = new Changer();
            Assert.AreEqual(Refusal.Ground, c.Check(stone, new Around { Energy = 1 }));
            c.Set(stone); c.End(); Run(c, 2);
            Assert.AreEqual("self", c.Now.Id); Assert.Greater(c.Resting("test_stone"), 15);
            Assert.AreEqual(Refusal.Fight, c.Check(wolf, new Around { Energy = 1, Ground = true, Fighting = true }));
            Assert.AreEqual(Refusal.None, c.Begin(wolf, Fine)); Run(c, 2); Assert.AreEqual("test_wolf", c.Now.Id);
            Run(c, 2, 1/60f, true); Assert.AreEqual("self", c.Now.Id, "a travelling form ends when the fight begins");
        }

        [Test] public void DamageRulesFollowTheVisibleBody()
        {
            var c = new Changer(); Assert.AreEqual(1, c.Suffers);
            c.Begin(stone, Fine); Run(c, 5); Assert.AreEqual(.5f, c.Suffers, 1e-4f);
        }

        [Test] public void FourBytesShowOthersTheSameChange()
        {
            var a = new Changer(); a.Begin(stone, Fine);
            for (int i = 0; i < 200; i++)
            {
                a.Tick(1/60f); var b = new Changer(); b.Unpack(a.Pack());
                Assert.AreEqual(a.Now.Id, b.Now.Id); Assert.AreEqual(a.Next?.Id, b.Next?.Id); Assert.AreEqual(a.Stage, b.Stage);
                Assert.AreEqual(a.Switched, b.Switched); Assert.AreEqual(a.Progress, b.Progress, .02f);
            }
        }
    }
}
