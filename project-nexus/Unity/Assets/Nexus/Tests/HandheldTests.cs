using NUnit.Framework;

namespace Nexus.Tests
{
    /// <summary>Phones: holding back when it gets hot or memory runs short, frame rates, start options, version code.</summary>
    public class HandheldTests
    {
        [Test] public void HeatActsAtOnceAndRecoversSlowly()
        {
            var g = new HeatGuard();
            Assert.IsFalse(g.Feed(0, .3f, 5));
            Assert.IsTrue(g.Feed(2, .5f, 5));
            Assert.AreEqual(HeatGuard.Step.Hot, g.Now);
            Assert.IsFalse(g.Feed(0, .4f, 5));
            float t = 0;
            while (g.Now == HeatGuard.Step.Hot && t < 200) { g.Feed(0, .4f, 5); t += 5; }
            Assert.AreEqual(HeatGuard.Step.Warm, g.Now, "one step at a time");
            Assert.GreaterOrEqual(t, HeatGuard.Calm-10);
            while (g.Now != HeatGuard.Step.Free && t < 400) { g.Feed(0, .4f, 5); t += 5; }
            Assert.AreEqual(HeatGuard.Step.Free, g.Now);
        }

        [Test] public void AShortCoolMomentDoesNotCount()
        {
            var g = new HeatGuard();
            g.Feed(3, 1.1f, 5);
            for (int i = 0; i < 60; i++) g.Feed(i%4 == 3 ? 3 : 1, -1, 5);
            Assert.AreEqual(HeatGuard.Step.Critical, g.Now);
        }

        [Test] public void UnknownReadingsChangeNothing()
        {
            var g = new HeatGuard();
            for (int i = 0; i < 50; i++) Assert.IsFalse(g.Feed(-1, float.NaN, 5));
            Assert.AreEqual(1, g.Scale);
            Assert.AreEqual(60, g.Cap(60, 60));
            Assert.AreEqual(3, g.MaxLevel(3));
        }

        [Test] public void TheForecastCountsBeforeTheSystemWarns() => Assert.AreEqual(HeatGuard.Step.Hot, HeatGuard.Wanted(0, .95f));

        [Test] public void HeatLowersTheFrameRateToAnEvenShare()
        {
            var g = new HeatGuard();
            Assert.AreEqual(120, g.Cap(120, 120));
            Assert.AreEqual(60, g.Cap(120, 60));
            Assert.AreEqual(90, g.Cap(120, 90));
            Assert.AreEqual(90, g.Cap(0, 90), "no limit means the rate of the display");
            g.Feed(1, -1, 5);
            Assert.AreEqual(60, g.Cap(120, 120));
            g.Feed(2, -1, 5);
            Assert.AreEqual(40, g.Cap(120, 120));
            Assert.AreEqual(45, g.Cap(90, 90));
            Assert.AreEqual(30, g.Cap(60, 60));
            g.Feed(4, -1, 5);
            Assert.AreEqual(30, g.Cap(120, 120));
            Assert.AreEqual(30, g.Cap(30, 60));
        }

        [Test] public void MemoryWarningsTakeTexturesFirstThenLevels()
        {
            var g = new HeatGuard();
            Assert.IsTrue(g.LowMemory());
            Assert.IsFalse(g.LowMemory(), "a second callback for the same event");
            Assert.AreEqual(1, g.Textures);
            g.Feed(0, 0, 10);
            Assert.IsTrue(g.LowMemory());
            Assert.AreEqual(2, g.Textures);
            Assert.AreEqual(2, g.MaxLevel(2));
            g.Feed(0, 0, 10);
            Assert.IsTrue(g.LowMemory());
            Assert.AreEqual(1, g.MaxLevel(2));
            for (int i = 0; i < 9; i++) { g.Feed(0, 0, 10); g.LowMemory(); }
            Assert.AreEqual(0, g.MaxLevel(2));
            Assert.AreEqual(2, g.Textures);
        }

        [Test] public void StartOptionsAreSplitLikeAShellDoes()
        {
            CollectionAssert.AreEqual(new[] { "-nexus-walk", "-nexus-part", "touch", "-nexus-out", "a b/c", "" }, Handheld.Split("  -nexus-walk -nexus-part\ttouch -nexus-out \"a b/c\" \"\" "));
            Assert.AreEqual(0, Handheld.Split(null).Count);
        }

        [Test] public void VersionCodesRiseWithTheVersion()
        {
            Assert.AreEqual(204, Handheld.VersionCode("0.2.4"));
            Assert.AreEqual(300, Handheld.VersionCode("0.3"));
            Assert.AreEqual(301, Handheld.VersionCode("0.3.1-test"));
            Assert.AreEqual(11203, Handheld.VersionCode("1.12.3"));
            Assert.AreEqual(1, Handheld.VersionCode(""));
            Assert.Throws<System.ArgumentException>(() => Handheld.VersionCode("0.100.0"));
        }

        [Test] public void PhonesAreSortedByMemoryAndProcessor()
        {
            Assert.AreEqual(PhoneClass.Weak, Handheld.Class(2800, 8, 2000));
            Assert.AreEqual(PhoneClass.Middle, Handheld.Class(5400, 8, 2400));
            Assert.AreEqual(PhoneClass.Middle, Handheld.Class(7400, 8, 2200));
            Assert.AreEqual(PhoneClass.Strong, Handheld.Class(7400, 8, 2800));
            Assert.AreEqual(PhoneClass.Top, Handheld.Class(11200, 8, 3300));
            Assert.AreEqual(PhoneClass.Strong, Handheld.Class(11200, 8, 0), "an unknown clock does not lift the class");
            for (var c = PhoneClass.Weak; c <= PhoneClass.Top; c++) { Assert.LessOrEqual(Handheld.Level(c), 3); Assert.That(new[] { 30, 60 }, Does.Contain(Handheld.Rate(c))); }
        }
    }
}
