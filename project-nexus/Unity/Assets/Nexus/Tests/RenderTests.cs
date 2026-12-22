using System;
using System.Collections.Generic;
using NUnit.Framework;

namespace Nexus.Tests
{
    /// <summary>Automatic quality: reaches the target, does not swing, ignores hitches.</summary>
    public class FrameGovernorTests
    {
        /// <summary>A made-up machine: cost falls with the picture area and with the level.</summary>
        static List<int> Run(FrameGovernor g, Func<int, float> levelMs, float seconds, Func<float, float> extra = null)
        {
            var levels = new List<int> { g.Level };
            var rng = new Random(3);
            for (float t = 0; t < seconds;)
            {
                float ms = levelMs(g.Level)*(.35f+.65f*g.Scale*g.Scale)*(1+(float)rng.NextDouble()*.06f)+(extra == null ? 0 : extra(t));
                g.Feed(ms, ms/1000);
                t += ms/1000;
                if (g.Level != levels[levels.Count-1]) levels.Add(g.Level);
            }
            return levels;
        }

        [Test] public void ASlowMachineEndsNearTheTarget()
        {
            var g = new FrameGovernor(5, 0, 6);
            Run(g, l => 6+l*9f, 120);
            Assert.LessOrEqual(g.Typical, g.TargetMs*1.12f);
            Assert.Less(g.Level, 5);
        }

        [Test] public void ItDoesNotSwingBetweenLevels()
        {
            var g = new FrameGovernor(3, 0, 6);
            var seen = Run(g, l => l <= 2 ? 8 : 34, 170);
            Assert.LessOrEqual(seen.Count, 2, string.Join(" ", seen));
        }

        [Test] public void AFastMachineClimbsToItsLimit()
        {
            var g = new FrameGovernor(2, 0, 4);
            Run(g, l => 3+l, 160);
            Assert.AreEqual(4, g.Level);
            Assert.AreEqual(1, g.Scale, .001f);
        }

        [Test] public void AComfortableLevelIsLeftAlone()
        {
            var g = new FrameGovernor(3, 0, 6);
            var seen = Run(g, l => 14.5f, 120);
            Assert.AreEqual(1, seen.Count);
            Assert.AreEqual(1, g.Scale, .001f);
        }

        [Test] public void HitchesAreIgnored()
        {
            var g = new FrameGovernor(3, 0, 6);
            for (int i = 0; i < 6000; i++) g.Feed(i%200 == 0 ? 900 : 14, .016f);
            Assert.AreEqual(3, g.Level);
            Assert.AreEqual(1, g.Scale, .001f);
        }

        [Test] public void TheLowestLevelIsNeverLeftDownward()
        {
            var g = new FrameGovernor(1, 1, 6);
            Run(g, l => 90, 60);
            Assert.AreEqual(1, g.Level);
            Assert.AreEqual(g.MinScale, g.Scale, .001f);
        }
    }

    /// <summary>Sparks that bounce without physics, and the particle budget.</summary>
    public class BounceTests
    {
        [Test] public void AFallTakesTheKnownTime() => Assert.AreEqual(1, Bounce.Lands(4.905f, 0, 9.81f), .001f);

        [Test] public void AThrowLandsWhereTheParabolaMeetsTheFloor()
        {
            float t = Bounce.Lands(2, 6, 12);
            Assert.AreEqual(0, 2+6*t-6*t*t, .001f);
            Assert.Greater(t, .5f);
        }

        [Test] public void WithoutGravityOnlyDownwardFlightsLand()
        {
            Assert.IsTrue(float.IsInfinity(Bounce.Lands(1, 2, 0)));
            Assert.AreEqual(.5f, Bounce.Lands(1, -2, 0), .001f);
        }

        [Test] public void EveryBounceIsLowerThanTheLast()
        {
            float up = 8, last = 8;
            for (int i = 0; i < 5; i++)
            {
                up = Bounce.Up(up, 10, Bounce.Lands(0, up, 10), .4f);
                Assert.Less(up, last);
                last = up;
            }
        }

        [Test] public void TheBudgetFadesInsteadOfCutting()
        {
            Assert.AreEqual(1, Bounce.Share(100, 1000));
            Assert.AreEqual(0, Bounce.Share(1000, 1000));
            Assert.Greater(Bounce.Share(700, 1000), Bounce.Share(900, 1000));
            Assert.Greater(Bounce.Share(999, 1000), .2f);
        }
    }

    /// <summary>Numbers of the performance panel.</summary>
    public class FrameStatsTests
    {
        [Test] public void PercentilesComeFromTheLastFramesOnly()
        {
            var s = new FrameStats(100);
            for (int i = 0; i < 300; i++) s.Add(500);
            for (int i = 1; i <= 100; i++) s.Add(i);
            Assert.AreEqual(100, s.Count);
            Assert.AreEqual(95, s.Percentile(.95f));
            Assert.AreEqual(50.5f, s.Average, .01f);
        }

        [Test] public void AnEmptyListGivesZero()
        {
            var s = new FrameStats();
            Assert.AreEqual(0, s.Percentile(.95f));
            Assert.AreEqual(0, s.Average);
        }
    }
}
