using System.Linq;
using NUnit.Framework;

namespace Nexus.Tests
{
    public class OathTests
    {
        static OathBook Sworn(string id) { var b = new OathBook(); Assert.IsTrue(b.Swear(id)); return b; }
        static OathNews Run(OathBook b, float seconds, Conduct d) { var last = OathNews.None; for (float t = 0; t < seconds; t += .05f) { var n = b.Tick(.05f, d); if (n != OathNews.None) last = n; if (n == OathNews.Broken) break; } return last; }
        /// <summary>A moment in which nothing goes against the word.</summary>
        static Conduct Good(string id) => new Conduct { Grounded = id != "aloft", Armored = id != "bare" };
        static Conduct Bad(string id) => new Conduct { Grounded = true, Armored = true, Fight = true, Swing = true, Reach = 20, Retreat = 5, Behind = 60 };

        [Test] public void ThereAreSixAndAllAreComplete()
        {
            Assert.GreaterOrEqual(OathBook.All.Length, 6);
            Assert.AreEqual(OathBook.All.Length, OathBook.All.Select(o => o.Id).Distinct().Count());
            foreach (var o in OathBook.All) foreach (var s in new[] { o.Name, o.Vow, o.Gives, o.Rule }) Assert.IsNotEmpty(s, o.Id);
        }
        [Test] public void EveryOathGivesSomethingAndTakesNothing()
        {
            foreach (var o in OathBook.All)
            {
                var g = o.Gift; Assert.GreaterOrEqual(g.Shot, 1); Assert.GreaterOrEqual(g.Blade, 1); Assert.LessOrEqual(g.Guard, 1); Assert.GreaterOrEqual(g.Speed, 1); Assert.GreaterOrEqual(g.Flight, 1);
                Assert.Greater(g.Shot*g.Blade*g.Speed*g.Flight/g.Guard+g.Heal, 1.3f, o.Id);
            }
            var none = new OathBook().Gift; Assert.AreEqual(1, none.Shot); Assert.AreEqual(1, none.Guard); Assert.AreEqual(0, none.Heal);
        }
        [Test] public void AWordThatIsKeptGrowsAndIsCounted()
        {
            foreach (var o in OathBook.All)
            {
                var b = Sworn(o.Id); Assert.AreEqual(OathBook.Young, b.Strength, .001f); for (int i = 0; i < o.Foes; i++) b.Foe();
                Assert.AreEqual(OathNews.Kept, Run(b, o.Keep+1, Good(o.Id)), o.Id); Assert.IsTrue(b.Kept); Assert.AreEqual(1, b.Way); Assert.AreEqual(1, b.Strength, .001f);
            }
        }
        [Test] public void EveryWordCanBeBrokenButNotByAccident()
        {
            foreach (var o in OathBook.All)
            {
                var b = Sworn(o.Id); Run(b, 1, Good(o.Id));
                Assert.AreNotEqual(OathNews.Broken, b.Tick(.05f, Bad(o.Id)), o.Id+" breaks at the first moment");
                Assert.AreEqual(OathNews.Broken, Run(b, 12, Bad(o.Id)), o.Id); Assert.IsNull(b.Now); Assert.AreEqual(1, b.Gift.Blade);
            }
        }
        [Test] public void StrainIsShownBeforeItBreaksAndFades()
        {
            var b = Sworn("sheathed"); Assert.AreEqual(OathNews.Strained, b.Tick(.05f, new Conduct { Swing = true })); Assert.Greater(b.Strain, .5f);
            Run(b, 4, new Conduct()); Assert.AreEqual(0, b.Strain); Assert.AreEqual("sheathed", b.Now.Id);
        }
        [Test] public void WordsAboutAirAndSteelBeginWhenTheyBecomeTrue()
        {
            var b = Sworn("aloft"); Run(b, 10, new Conduct { Grounded = true }); Assert.AreEqual("aloft", b.Now?.Id); Assert.AreEqual(0, b.Held);
            b.Tick(.05f, new Conduct()); Assert.AreEqual(OathNews.Broken, Run(b, 3, new Conduct { Grounded = true }));
        }
        [Test] public void OneCanStepBackWhenNobodyFights()
        {
            var b = Sworn("forward"); Run(b, 10, new Conduct { Retreat = 6 }); Assert.AreEqual("forward", b.Now?.Id);
        }
        [Test] public void FoesHaveToFallWhereTheOathSaysSo()
        {
            var b = Sworn("near"); Assert.AreEqual(OathNews.None, Run(b, 200, new Conduct())); Assert.IsFalse(b.Kept); Assert.Less(b.Way, 1);
            for (int i = 0; i < 3; i++) b.Foe(); Assert.AreEqual(OathNews.Kept, b.Tick(.05f, new Conduct()));
        }
        [Test] public void AWordGivenBackIsNoDebt()
        {
            var b = Sworn("bare"); b.Release(); Assert.IsNull(b.Now); Assert.AreEqual(OathNews.None, b.Tick(1, new Conduct { Armored = true })); Assert.IsFalse(b.Swear("nonsense"));
        }
        [Test] public void EveryPlaceOfHarrenmarkIsThere()
        {
            var names = HarrenPlan.Anchors.Select(a => a.Name).ToList(); Assert.AreEqual(names.Count, names.Distinct().Count());
            foreach (var p in HarrenPlan.Places) Assert.Contains(p.Anchor, names);
            foreach (var t in HarrenTalks.All) { Assert.IsNotEmpty(t.Lines, t.Id); foreach (var l in t.Every()) if (l.Ask != null) Assert.That(l.Ask.Options.Length, Is.InRange(2, 3), t.Id); }
        }
        [Test] public void TheRiverIsDeepAndTheTownIsDry()
        {
            for (int i = 2; i+3 < HarrenPlan.River.Length; i += 2) Assert.Less(HarrenPlan.Height(HarrenPlan.River[i], HarrenPlan.River[i+1]), -2);
            Assert.Greater(HarrenPlan.Height(48, 332), 3); Assert.Greater(HarrenPlan.Height(0, 0), 30);
        }
    }
}
