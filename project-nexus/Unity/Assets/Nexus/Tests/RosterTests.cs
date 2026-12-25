using System.Linq;
using NUnit.Framework;

namespace Nexus.Tests
{
    /// <summary>Playable beings: complete, balanced against each other, found once and kept in the save.</summary>
    public class RosterTests
    {
        [Test] public void EveryBeingIsComplete()
        {
            Assert.IsNotEmpty(Roster.All);
            foreach (var b in Roster.All)
            {
                Assert.IsTrue(Forms.Has(b.Id), b.Id); Assert.AreEqual(b.Id, b.Form.Body, b.Id); Assert.IsTrue(Bodies.Has(b.Id), b.Id); Assert.IsTrue(b.Form.Ready, b.Id);
                Assert.IsFalse(b.Form.Weapons, b.Id);
                foreach (string s in new[] { b.Name, b.Title, b.Text, b.Hint, b.Moves }) Assert.IsNotEmpty(s, b.Id);
                Assert.AreEqual(3, b.Skills.Length, b.Id); Assert.GreaterOrEqual(b.Chain.Length, 3, b.Id); Assert.IsNotNull(b.Ultimate, b.Id);
                foreach (var a in b.Skills.Append(b.Ultimate)) { Assert.IsNotEmpty(a.Name, a.Id); Assert.IsNotEmpty(a.Text, a.Id); Assert.IsNotEmpty(a.Icon, a.Id); }
            }
        }
        [Test] public void EveryBlowLandsInsideItsLength()
        {
            foreach (var b in Roster.All) foreach (var a in b.Chain.Concat(b.Skills).Concat(new[] { b.Ultimate, b.Far, b.Near }).Where(a => a != null))
            {
                Assert.Greater(a.Hit, .05f, a.Id); if (!a.Stays) Assert.Less(a.Hit+(a.Beats-1)*(a.Beats > 1 && a.Reach < 20 ? a.Every : 0), a.Length+.001f, a.Id); Assert.Greater(a.Reach, 0, a.Id);
            }
        }
        /// <summary>HALCYON's rifle does about 190 a second when every shot hits. A being hits several at once and must stay below that against one.</summary>
        [Test] public void NobodyIsTheOnlyChoice()
        {
            foreach (var b in Roster.All) { Assert.Greater(b.Steady, 60, b.Id); Assert.Less(b.Steady, 150, b.Id); Assert.Less(b.Burst, 210, b.Id); Assert.Greater(b.Ultimate.Whole, 300, b.Id); Assert.Less(b.Ultimate.Whole, 800, b.Id); Assert.That(b.Health+b.Shield, Is.InRange(150, 330), b.Id); }
        }
        [Test] public void TheLastBlowIsTheStrongest() { foreach (var b in Roster.All) Assert.AreEqual(b.Chain.Max(c => c.Damage), b.Chain.Last().Damage, b.Id); }
        [Test] public void FoundOnceAndKept()
        {
            var p = new Profile(new SaveData()); foreach (var b in Roster.All) { Assert.IsFalse(Roster.Owned(p, b.Id)); Assert.IsTrue(Roster.Unlock(p, b.Id)); Assert.IsFalse(Roster.Unlock(p, b.Id), "only once"); Assert.IsTrue(Roster.Owned(p, b.Id)); }
            Assert.AreEqual(Roster.All.Count, Roster.Count(p)); Assert.IsFalse(Roster.Unlock(p, "nobody")); var again = new Profile(p.Data); Assert.AreEqual(Roster.All.Count, Roster.Count(again));
        }
        [Test] public void TheWayInIsShortAndCanBeStopped()
        {
            foreach (var b in Roster.All)
            {
                Assert.IsTrue(Shifts.Has(b.Form.Way), b.Id); var w = Shifts.Get(b.Form.Way); Assert.That(w.InLength, Is.InRange(1, 2), b.Id); Assert.Less(w.InLength/1.35f, 1.5f, b.Id+" with enemies around"); Assert.Less(w.OutLength, 1, b.Id); Assert.IsTrue(w.In[0].Breaks, b.Id);
            }
        }
        /// <summary>Whoever changes back must fit where the being stood.</summary>
        [Test] public void NobodyIsLargerThanJuno() { foreach (var b in Roster.All) { Assert.LessOrEqual(b.Body.Radius, .341f, b.Id); Assert.LessOrEqual(b.Body.Height, 1.81f, b.Id); } }
    }
}
