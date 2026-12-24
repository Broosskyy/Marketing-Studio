using System;
using System.Linq;
using NUnit.Framework;

namespace Nexus.Tests
{
    /// <summary>The arithmetic of steps: no sliding by construction, plausible steps per minute, differences between the families.</summary>
    public class StrideTests
    {
        static readonly GaitDef person = Gaits.Get("human");

        [Test] public void AFootOnTheGroundCoversExactlyTheWayOfTheBody()
        {
            foreach (var g in Gaits.All)
                for (float v = .3f; v < 15; v += .37f)
                    foreach (float side in new[] { 0, .5f, 1 })
                    {
                        var p = Stride.Of(g, v, Stride.Leg, side);
                        Assert.AreEqual(v*p.Cycle*p.Duty, p.Travel, 1e-4f, $"{g.Id} at {v}");
                        Assert.That(p.Duty, Is.InRange(.1f, .75f), $"{g.Id} at {v}");
                    }
        }
        [Test] public void StepsPerMinuteFollowPeople()
        {
            float At(float v) => Stride.StepsPerMinute(Stride.Of(person, v, Stride.Leg));
            Assert.That(At(1.4f), Is.InRange(105f, 120f));
            Assert.That(At(3.4f), Is.InRange(150f, 172f));
            Assert.That(At(5.2f), Is.InRange(170f, 190f));
            Assert.That(At(8.6f), Is.InRange(200f, 230f));
        }
        [Test] public void MoreSpeedNeverMeansFewerSteps()
        {
            float last = 0;
            for (float v = .2f; v < 18; v += .1f)
            {
                float s = Stride.StepsPerMinute(Stride.Of(person, v, Stride.Leg));
                Assert.GreaterOrEqual(s, last-.01f, $"at {v}");
                last = s;
            }
        }
        [Test] public void LongLegsTakeFewerSteps()
        {
            var small = Stride.Of(person, 1.4f, .5f);
            var tall = Stride.Of(person, 1.4f, 2.2f);
            Assert.Less(Stride.StepsPerMinute(tall), Stride.StepsPerMinute(small)*.65f);
        }
        [Test] public void AFootNeverHasToReachFurtherThanTheLeg()
        {
            foreach (var g in Gaits.All)
                for (float v = .3f; v < 18; v += .5f)
                {
                    var p = Stride.Of(g, v, Stride.Leg);
                    // Below a seventh of the cycle a contact is not shortened any more, that is beyond every speed in the game.
                    if (p.Duty > .1401f) Assert.LessOrEqual(p.Travel, Stride.Leg*g.Reach+.001f, $"{g.Id} at {v}");
                }
        }
        [Test] public void HipsTurnWithTheWayAndNeverJump()
        {
            Assert.AreEqual(0, Stride.Hips(0));
            Assert.AreEqual(0, Stride.Hips(180), .01f);
            for (int a = -180; a < 180; a++)
            {
                Assert.AreEqual(Stride.Hips(a), -Stride.Hips(-a), .01f, "the same on both sides");
                Assert.Less(Math.Abs(Stride.Hips(a+1)-Stride.Hips(a)), 3, $"at {a}");
            }
        }
        [Test] public void TheThreeBodiesMoveDifferently()
        {
            GaitDef j = BodyPlans.Get("juno").Gait, h = BodyPlans.Get("halcyon").Gait, b = BodyPlans.Get("basalt").Gait;
            Assert.AreEqual(3, new[] { j.Set, h.Set, b.Set }.Distinct().Count(), "own clips");
            Assert.AreEqual(3, new[] { j.Idle, h.Idle, b.Idle }.Distinct().Count(), "own way of standing");
            Assert.Less(Stride.StepsPerMinute(Stride.Of(b, 5.2f, Stride.Leg)), Stride.StepsPerMinute(Stride.Of(j, 5.2f, Stride.Leg))*.85f);
            Assert.Less(b.Turn, h.Turn);
            Assert.Greater(b.Landing, j.Landing);
        }
        [Test] public void NobodyTurnsFasterThan720DegreesPerSecond()
        {
            foreach (var g in Gaits.All) Assert.Less(g.Turn, 720, g.Id);
        }
        [Test] public void AnUnknownWayOfMovingIsAPerson() => Assert.AreSame(person, Gaits.Get("no such thing"));
        [Test] public void PeopleDifferButStayThemselves()
        {
            var a = person.Vary(7);
            Assert.AreEqual(a.Cadence, person.Vary(7).Cadence);
            Assert.AreNotEqual(a.Cadence, person.Vary(8).Cadence);
            Assert.AreEqual(1, person.Cadence, "the common numbers are not touched");
            for (int i = 0; i < 200; i++) Assert.That(person.Vary(i).Cadence, Is.InRange(.9f, 1.1f));
        }
    }
}
