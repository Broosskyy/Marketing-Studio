using System.Linq;
using NUnit.Framework;

namespace Nexus.Tests
{
    /// <summary>Rules of the combat area that need no engine: skill tree, power slots, rule profiles, weapon arithmetic, senses, morale.</summary>
    public class CombatTests
    {
        static Profile Rich()
        {
            var p = new Profile(new SaveData());
            p.Data.points = 200;
            return p;
        }

        [Test] public void TreeIsConsistent()
        {
            Assert.AreEqual(Skills.All.Count, Skills.All.Select(s => s.Id).Distinct().Count());
            foreach (var s in Skills.All)
            {
                if (s.Needs != null)
                {
                    var parent = Skills.Get(s.Needs);
                    Assert.IsNotNull(parent, s.Id);
                    Assert.AreEqual(s.Path, parent.Path, s.Id);
                    Assert.Less(parent.Tier, s.Tier, s.Id);
                }
                if (s.Power != null) Assert.AreEqual(s.Id, PowerBook.Get(s.Power).Skill);
            }
        }

        [Test] public void FirstNineSkillsKeepTheirPlace()
        {
            string[] ids = { "air_dash", "slipstream", "meteor", "steady", "breaker", "salvo", "riposte", "lifeline", "ascendant" };
            CollectionAssert.AreEqual(ids, Skills.All.Take(9).Select(s => s.Id).ToArray());
        }

        [Test] public void EverySkillHasItsOwnPlaceOnTheScreen()
        {
            Assert.AreEqual(27, Skills.All.Count);
            Assert.AreEqual(15, PowerBook.All.Count);
            var places = Skills.All.Select(Skills.Cell).ToList();
            Assert.AreEqual(Skills.All.Count, places.Distinct().Count());
            foreach (var s in Skills.All)
            {
                var (page, column, row) = Skills.Cell(s);
                Assert.That(page, Is.InRange(0, Skills.Pages.Length-1), s.Id);
                Assert.That(column, Is.InRange(0, 2), s.Id);
                Assert.That(row, Is.InRange(0, 2), s.Id);
                if (s.Needs != null) Assert.AreEqual((page, column, row-1), Skills.Cell(Skills.Get(s.Needs)), s.Id);
            }
        }

        [Test] public void LevelsPayForEverySkill()
        {
            var p = new Profile(new SaveData());
            for (int i = 0; i < 5000; i++) p.Learn(500);
            Assert.GreaterOrEqual(p.Data.points, Skills.All.Sum(s => s.Cost));
            foreach (var s in Skills.All.OrderBy(s => s.Tier)) Assert.IsTrue(p.Unlock(s.Id), s.Id);
            Assert.IsTrue(PowerBook.All.All(d => PowerBook.Known(p, d.Id)));
        }

        [Test] public void EveryPathHasFourPowersAndPassives()
        {
            foreach (var path in new[] { SkillPath.Technology, SkillPath.Inner, SkillPath.Mystic })
            {
                Assert.GreaterOrEqual(PowerBook.Of(path).Count(), 4, path.ToString());
                Assert.GreaterOrEqual(Skills.Of(path).Count(s => s.Power == null), 2, path.ToString());
            }
        }

        [Test] public void EveryPowerCanBeLearned()
        {
            foreach (var d in PowerBook.All)
            {
                var p = Rich();
                Assert.IsTrue(d.Skill == null || Skills.Get(d.Skill) != null, d.Id);
                if (d.Skill != null) Learn(p, Skills.Get(d.Skill));
                Assert.IsTrue(PowerBook.Known(p, d.Id), d.Id);
            }
        }
        static void Learn(Profile p, SkillDef s)
        {
            if (s.Needs != null && !p.Has(s.Needs)) Learn(p, Skills.Get(s.Needs));
            Assert.IsTrue(p.Unlock(s.Id), s.Id);
        }

        [Test] public void SkillStatesFollowPrerequisitesAndPoints()
        {
            var p = new Profile(new SaveData());
            var frost = Skills.Get("m_frost");
            var shatter = Skills.Get("m_shatter");
            Assert.AreEqual(SkillState.Costly, Skills.State(p, frost));
            Assert.AreEqual(SkillState.Locked, Skills.State(p, shatter));
            p.Data.points = 1;
            Assert.AreEqual(SkillState.Open, Skills.State(p, frost));
            Assert.IsTrue(p.Unlock("m_frost"));
            Assert.AreEqual(SkillState.Learned, Skills.State(p, frost));
            Assert.AreEqual(SkillState.Costly, Skills.State(p, shatter));
        }

        [Test] public void DefaultSlotsAreTheSuitPowers()
        {
            var p = new Profile(new SaveData());
            CollectionAssert.AreEqual(new[] { "seekers", "sunbeam", "aegis", "well" }, Enumerable.Range(0, 4).Select(i => PowerBook.Slot(p, i)).ToArray());
        }

        [Test] public void SlotsSwapAndRefuseUnknownPowers()
        {
            var p = Rich();
            Assert.IsFalse(PowerBook.Assign(p, 0, "frost"));
            p.Unlock("m_frost");
            Assert.IsTrue(PowerBook.Assign(p, 0, "frost"));
            Assert.AreEqual("frost", PowerBook.Slot(p, 0));
            Assert.IsTrue(PowerBook.Assign(p, 3, "frost"));
            Assert.AreEqual("frost", PowerBook.Slot(p, 3));
            Assert.AreEqual("well", PowerBook.Slot(p, 0));
            Assert.IsFalse(PowerBook.Assign(p, 4, "frost"));
            Assert.AreEqual(4, Enumerable.Range(0, 4).Select(i => PowerBook.Slot(p, i)).Distinct().Count());
        }

        [Test] public void DamagedSlotListFallsBack()
        {
            var p = new Profile(new SaveData());
            p.Data.powers.AddRange(new[] { "nonsense", "well" });
            var ids = Enumerable.Range(0, 4).Select(i => PowerBook.Slot(p, i)).ToArray();
            Assert.AreEqual("well", ids[1]);
            Assert.IsTrue(ids.All(i => PowerBook.Known(p, i)));
        }

        [Test] public void RuleProfiles()
        {
            Rules.Use("tactical");
            Assert.IsFalse(Rules.Now.Flight);
            Assert.Less(Rules.Now.PowerSlots, 4);
            Rules.Use("no such profile");
            Assert.AreSame(Rules.Superhero, Rules.Now);
            Assert.Greater(Rules.Story.Dealt, Rules.Superhero.Dealt);
            Assert.Less(Rules.Story.Taken, Rules.Superhero.Taken);
        }

        [Test] public void DamageFallsWithDistance()
        {
            foreach (var item in Catalog.All.Where(i => i.Slot == Slot.Weapon))
            {
                var d = Catalog.Gun(item.Id);
                float last = Gunplay.Falloff(d, 0);
                Assert.AreEqual(1, last, .001f, item.Id);
                for (float m = 0; m <= d.Range; m += d.Range/20)
                {
                    float f = Gunplay.Falloff(d, m);
                    Assert.LessOrEqual(f, last+.0001f, item.Id);
                    Assert.Greater(f, .2f, item.Id);
                    last = f;
                }
            }
        }

        [Test] public void HeadIsWorthMoreThanLimb()
        {
            var d = Catalog.Gun("lark");
            Assert.Greater(Gunplay.ZoneFactor(d, HitZone.Head, Rules.Superhero), Gunplay.ZoneFactor(d, HitZone.Body, Rules.Superhero));
            Assert.Less(Gunplay.ZoneFactor(d, HitZone.Limb, Rules.Superhero), 1);
            Assert.Greater(Gunplay.ZoneFactor(d, HitZone.Head, Rules.Tactical), Gunplay.ZoneFactor(d, HitZone.Head, Rules.Superhero));
        }

        [Test] public void RecoilPatternRepeatsAndStaysSmall()
        {
            for (int shot = 0; shot < 60; shot++)
            {
                Gunplay.Recoil("lark", shot, out float x, out float y);
                Gunplay.Recoil("lark", shot, out float x2, out float y2);
                Assert.AreEqual(x, x2);
                Assert.AreEqual(y, y2);
                Assert.Less(System.Math.Abs(x), 1);
                Assert.Greater(y, 0);
            }
        }

        [Test] public void AimingIsTighter()
        {
            var d = Catalog.Gun("lark");
            Assert.Less(Gunplay.Spread(d, 0, true, false, false, false), Gunplay.Spread(d, 0, false, false, false, false)*.3f);
            Assert.Greater(Gunplay.Spread(d, 2, true, true, true, false), Gunplay.Spread(d, 0, true, false, false, false));
        }

        [Test] public void SneakingWorks()
        {
            Assert.AreEqual(0, Senses.Sight(10, 120, 30, false, true));
            Assert.AreEqual(0, Senses.Sight(25, 0, 30, true, false));
            Assert.Greater(Senses.Sight(25, 0, 30, false, false), 0);
            Assert.Greater(Senses.Sight(5, 0, 30, false, true), Senses.Sight(20, 0, 30, false, true));
            Assert.AreEqual(0, Senses.Steps(2, false, false));
            Assert.AreEqual(0, Senses.Steps(6, true, true));
            Assert.Greater(Senses.Steps(9, false, false), Senses.Steps(4, false, false));
            Assert.IsTrue(Senses.Hears(10, 13, false));
            Assert.IsFalse(Senses.Hears(10, 13, true));
        }

        [Test] public void SquadBreaksAfterLosses()
        {
            var m = new Morale();
            m.Lost(false, 3);
            Assert.IsFalse(m.Broken);
            m.Lost(true, 2);
            Assert.IsFalse(m.Broken);
            m.Lost(false, 1);
            Assert.IsTrue(m.Broken);
        }
    }
}
