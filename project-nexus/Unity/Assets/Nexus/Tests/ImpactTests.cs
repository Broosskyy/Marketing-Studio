using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Nexus.Tests
{
    /// <summary>Data and rules behind combat feedback, signs of attacks, families of effects, steps and the mixer. No engine needed.</summary>
    public class ImpactTests
    {
        static BlowFacts Plain(float damage, float stagger = 10, float max = 200) => new BlowFacts { Damage = damage, Max = max, Stagger = stagger, Kept = 1 };

        // ---- strength classes
        [Test] public void EveryStrengthClassIsDescribedOnce()
        {
            foreach (Blow b in Enum.GetValues(typeof(Blow))) Assert.AreEqual(b, Impacts.Of(b).Blow);
        }
        [Test] public void StrengthGrowsWithForce()
        {
            Assert.AreEqual(Blow.Light, Impacts.Grade(Plain(12)));
            Assert.AreEqual(Blow.Medium, Impacts.Grade(Plain(30, 38)));
            Assert.AreEqual(Blow.Heavy, Impacts.Grade(Plain(60, 90)));
            Assert.Less(Impacts.Of(Blow.Light).Shake, Impacts.Of(Blow.Medium).Shake);
            Assert.Less(Impacts.Of(Blow.Medium).Shake, Impacts.Of(Blow.Heavy).Shake);
            Assert.Less(Impacts.Of(Blow.Light).Number, Impacts.Of(Blow.Heavy).Number);
        }
        [Test] public void ProtectionIsNamedForWhatItWas()
        {
            var f = Plain(5);
            f.Kept = .25f;
            Assert.AreEqual(Blow.Armour, Impacts.Grade(f));
            f.Shielded = true;
            Assert.AreEqual(Blow.Shield, Impacts.Grade(f));
            f.Kept = 0;
            Assert.AreEqual(Blow.Immune, Impacts.Grade(f));
            f.Broken = true;
            Assert.AreEqual(Blow.Broken, Impacts.Grade(f));
        }
        [Test] public void TheEndOfALifeWinsOverTheGoodSpot()
        {
            var f = Plain(50);
            f.Crit = true;
            Assert.AreEqual(Blow.Critical, Impacts.Grade(f));
            f.Kill = true;
            Assert.AreEqual(Blow.Kill, Impacts.Grade(f));
        }

        // ---- the pause
        [Test] public void OnlyNearMeleeAndHeavyBlowsHoldThePicture()
        {
            foreach (Blow b in Enum.GetValues(typeof(Blow)))
            {
                Assert.AreEqual(0, Impacts.Stop(b, Source.Gun, 1, false), b+" by gun");
                Assert.AreEqual(0, Impacts.Stop(b, Source.Melee, 1, true), b+" online");
                Assert.AreEqual(0, Impacts.Stop(b, Source.Melee, Impacts.Reach, false), b+" far away");
                Assert.LessOrEqual(Impacts.Stop(b, Source.Melee, 0, false), .12f, b+" too long");
            }
            Assert.AreEqual(0, Impacts.Stop(Blow.Light, Source.Melee, 1, false));
            Assert.Greater(Impacts.Stop(Blow.Heavy, Source.Melee, 1, false), Impacts.Stop(Blow.Medium, Source.Melee, 1, false));
            Assert.AreEqual(0, Impacts.Stop(Blow.Medium, Source.Blast, 1, false));
            Assert.Greater(Impacts.Stop(Blow.Heavy, Source.Blast, 1, false), 0);
        }

        // ---- reactions
        [Test] public void TheSameBlowThrowsALightBodyAndOnlyShakesAHeavyOne()
        {
            var light = Impacts.React(90, 13, Impacts.Heft(WeightClass.Light));
            var heavy = Impacts.React(90, 13, Impacts.Heft(WeightClass.Giant));
            Assert.GreaterOrEqual((int)light, (int)Reaction.Launch-1);
            Assert.LessOrEqual((int)heavy, (int)Reaction.Stagger);
            Assert.Greater(Impacts.Jolt(38, 5, 1), Impacts.Jolt(38, 5, 4.5f));
            Assert.Greater(Impacts.Jolt(1, 0, 9), 0, "a hit is never without an answer");
        }
        [Test] public void MoreForceNeverMeansLessReaction()
        {
            for (float w = .7f; w < 10; w += .9f)
            {
                int was = 0;
                for (float f = 0; f < 200; f += 5)
                {
                    int now = (int)Impacts.React(f, f*.12f, w);
                    // Launch is stronger than a fall although it stands before it in the list
                    int rank = now == (int)Reaction.Launch ? 6 : now;
                    Assert.GreaterOrEqual(rank, was, $"weight {w} force {f}");
                    was = rank;
                }
            }
        }

        // ---- figures
        [Test] public void FastHitsJoinAndSlowOnesDoNot()
        {
            Assert.IsTrue(Tally.Joins(.09f, .5f, Blow.Light, Blow.Light));
            Assert.IsFalse(Tally.Joins(.5f, .5f, Blow.Light, Blow.Light));
            Assert.IsFalse(Tally.Joins(.09f, Tally.Most+.1f, Blow.Light, Blow.Light), "a figure must end at some time");
            Assert.IsFalse(Tally.Joins(.05f, .1f, Blow.Kill, Blow.Light));
            Assert.AreEqual(Blow.Critical, Tally.Merge(Blow.Light, Blow.Critical));
            Assert.AreEqual(Blow.Critical, Tally.Merge(Blow.Critical, Blow.Light));
            Assert.Greater(Tally.Size(Blow.Heavy, 100, 1), Tally.Size(Blow.Light, 10, 1));
            Assert.LessOrEqual(Tally.Size(Blow.Critical, 9999, 1), 60, "no figure may cover an enemy");
        }

        // ---- attacks
        [Test] public void EveryAttackWarnsLongEnough()
        {
            Assert.Greater(Attacks.All.Count(), 35);
            foreach (var a in Attacks.All) Assert.GreaterOrEqual(a.Warn+.0001f, Attacks.Least(a), $"{a.Id} ({a.Kind}) warns {a.Warn}, fair is {Attacks.Least(a):0.00}");
        }
        [Test] public void NoDifficultyTakesTheWarningAway()
        {
            foreach (var a in Attacks.All)
                for (int d = 0; d < 4; d++)
                {
                    Assert.GreaterOrEqual(Attacks.Wait(a, d, true), a.Warn);
                    Assert.Greater(Attacks.Wait(a, d, false), Attacks.Wait(a, d, true), "from outside the picture it takes longer");
                }
        }
        [Test] public void AnswersFollowTheSign()
        {
            foreach (var a in Attacks.All)
            {
                bool never = a.Kind == Threat.Heavy || a.Kind == Threat.Grab;
                Assert.AreEqual(!never, a.Block, a.Id);
                if (never) Assert.IsFalse(a.Parry, a.Id);
            }
        }
        [Test] public void ACrowdDoesNotStrikeAtOnce()
        {
            for (int d = 0; d < 4; d++)
            {
                Assert.LessOrEqual(Attacks.Slots(d, 1), 6);
                Assert.Less(Attacks.Slots(d, .1f), Attacks.Slots(d, 1)+1);
                Assert.GreaterOrEqual(Attacks.Slots(d, .1f), 2);
            }
            Assert.Greater(Attacks.Price(false), Attacks.Price(true));
        }

        // ---- families
        [Test] public void EveryKindOfDamageHasAFamily()
        {
            foreach (Element e in Enum.GetValues(typeof(Element)))
            {
                var d = Families.Of(e);
                Assert.IsNotNull(Families.Of(d.Family).Sound, e.ToString());
            }
        }
        [Test] public void FamiliesDifferInMovementNotOnlyInColour()
        {
            var all = Families.All.ToList();
            Assert.AreEqual(Enum.GetValues(typeof(Family)).Length, all.Count);
            Assert.AreEqual(all.Count, all.Select(f => f.Motion).Distinct().Count());
            Assert.AreEqual(all.Count, all.Select(f => f.Sound).Distinct().Count());
            foreach (var f in all) Assert.LessOrEqual(f.Shine, 2.2f, f.Family+" outshines the scene");
        }
        [Test] public void EffectsShrinkInFrontOfTheLens()
        {
            Assert.AreEqual(1, Families.Near(20, 2, false));
            Assert.Less(Families.Near(1.5f, 2, false), .6f);
            Assert.Less(Families.Near(20, 2, true), Families.Near(20, 2, false));
        }

        // ---- steps
        [Test] public void EveryFloorHasItsOwnSound()
        {
            var floors = Enum.GetValues(typeof(Floor)).Cast<Floor>().ToList();
            Assert.AreEqual(floors.Count, floors.Select(Footing.Sound).Distinct().Count());
        }
        [Test] public void HeavierBodiesStepLouderAndLower()
        {
            var j = Footing.Step(BodyPlans.Get("juno").Voice, Floor.Stone, 5, false);
            var h = Footing.Step(BodyPlans.Get("halcyon").Voice, Floor.Stone, 5, false);
            var b = Footing.Step(BodyPlans.Get("basalt").Voice, Floor.Stone, 5, false);
            Assert.Less(j.BodyVolume, h.BodyVolume);
            Assert.Less(h.BodyVolume, b.BodyVolume);
            Assert.Greater(j.GroundPitch, b.GroundPitch);
            Assert.AreEqual(3, new[] { j.Body, h.Body, b.Body }.Distinct().Count(), "every body has its own layer");
        }
        [Test] public void SneakingIsQuieterThanWalkingAndRunningIsLouder()
        {
            var v = BodyPlans.Get("juno").Voice;
            float sneak = Footing.Step(v, Floor.Stone, 2, true).GroundVolume, walk = Footing.Step(v, Floor.Stone, 3, false).GroundVolume, run = Footing.Step(v, Floor.Stone, 7, false).GroundVolume;
            Assert.Less(sneak, walk*.6f);
            Assert.Greater(run, walk*1.15f);
        }
        [Test] public void NamesTellTheFloor()
        {
            void Is(string name, Floor f) { Assert.IsTrue(Footing.Guess(name, out var got), name); Assert.AreEqual(f, got, name); }
            Is("bld_catwalk_03", Floor.Grate);
            Is("GlassRoof", Floor.Glass);
            Is("crate_wood", Floor.Wood);
            Is("Terrain", Floor.Grass);
            Assert.IsFalse(Footing.Guess("office_tower", out _), "ice is not in office");
            Assert.IsFalse(Footing.Guess("", out _));
        }
        [Test] public void AHeavyBodyNeedsAHigherFallToLandHard()
        {
            var j = BodyPlans.Get("juno").Voice;
            Assert.AreEqual(0, Footing.Fall(j, 2));
            Assert.Greater(Footing.Fall(j, 14), Footing.Fall(j, 7));
            Assert.AreEqual(1, Footing.Fall(j, 60));
        }

        // ---- mixer
        static Mix.Voice V(Bus b, int name, float loud, float left = 1) => new Mix.Voice { Busy = true, Bus = b, Name = name, Loud = loud, Left = left };
        [Test] public void AWarningAlwaysFindsAVoice()
        {
            var v = new Mix.Voice[12];
            for (int i = 0; i < v.Length; i++) v[i] = V(i < 6 ? Bus.Body : Bus.Weapon, i, 1);
            int at = Mix.Choose(v, Bus.Warn, 99, .3f);
            Assert.GreaterOrEqual(at, 0);
            Assert.AreEqual(Bus.Body, v[at].Bus, "the least important sound gives way");
        }
        [Test] public void AStepNeverTakesTheVoiceOfAWarning()
        {
            var v = new Mix.Voice[4];
            for (int i = 0; i < v.Length; i++) v[i] = V(Bus.Warn, i, .1f);
            Assert.AreEqual(-1, Mix.Choose(v, Bus.Step, 99, 1));
        }
        [Test] public void OneSoundCannotFillAllVoices()
        {
            var v = new Mix.Voice[36];
            int played = 0;
            for (int i = 0; i < 36; i++)
            {
                int at = Mix.Choose(v, Bus.Weapon, 7, .5f);
                if (at < 0) continue;
                if (!v[at].Busy) played++;
                v[at] = V(Bus.Weapon, 7, .5f);
            }
            Assert.AreEqual(Mix.Of(Bus.Weapon).Same, played);
        }
        [Test] public void NoVariantComesTwiceInARow()
        {
            for (int n = 2; n < 7; n++)
            {
                var s = new Shuffle(n, n*13);
                var count = new int[n];
                int last = -1;
                for (int i = 0; i < 600; i++)
                {
                    int k = s.Next();
                    Assert.AreNotEqual(last, k, $"{n} variants, draw {i}");
                    count[k]++;
                    last = k;
                }
                Assert.LessOrEqual(count.Max()-count.Min(), 1, "all variants equally often");
            }
        }
        [Test] public void ClassesFollowTheNames()
        {
            Assert.AreEqual(Bus.Warn, Mix.Class("warn_area"));
            Assert.AreEqual(Bus.Step, Mix.Class("step_snow"));
            Assert.AreEqual(Bus.Hero, Mix.Class("block"));
            Assert.AreEqual(Bus.World, Mix.Class("block_place"));
            Assert.AreEqual(Bus.Ui, Mix.Class("hit_confirm"));
            Assert.AreEqual(Bus.Impact, Mix.Class("hit_metal"));
        }
        [Test] public void WallsTakeTheHighsFirst()
        {
            Mix.Behind(0, out float v0, out float c0);
            Mix.Behind(1, out float v1, out float c1);
            Mix.Behind(2, out float v2, out float c2);
            Assert.AreEqual(1, v0);
            Assert.Greater(v1, v2);
            Assert.Greater(c0, c1);
            Assert.Greater(c1, c2);
        }

        // ---- attacks that are added later
        [Test] public void AddedAttacksCannotBeUnfair()
        {
            var a = Attacks.Add(new AttackDef { Id = "test.crush", Kind = Threat.Heavy, Warn = .1f, Damage = 30, Radius = 3 });
            Assert.AreSame(a, Attacks.Get("test.crush"));
            Assert.GreaterOrEqual(a.Warn, Attacks.Least(a));
            Assert.Throws<ArgumentException>(() => Attacks.Add(new AttackDef()));
        }

        // ---- the sum of all sounds
        [Test] public void TheMixNeverPassesTheCeiling()
        {
            var l = new Limiter(48000);
            for (int block = 0; block < 60; block++)
            {
                var d = new float[1024];
                float loud = block is > 20 and < 30 ? 2.4f : block == 40 ? 6 : .3f;
                for (int i = 0; i < d.Length; i++) d[i] = loud*(float)Math.Sin((block*512+i/2)*.11);
                l.Run(d, 2);
                foreach (float x in d) Assert.LessOrEqual(Math.Abs(x), Limiter.Ceiling+1e-4f);
            }
            Assert.Less(l.Deepest, .2f);
        }
        [Test] public void QuietSoundsPassUnchanged()
        {
            var l = new Limiter(48000);
            var d = new float[1024];
            for (int i = 0; i < d.Length; i++) d[i] = .8f*(float)Math.Sin(i*.07);
            var was = (float[])d.Clone();
            l.Run(d, 2);
            CollectionAssert.AreEqual(was, d);
            Assert.AreEqual(1, l.Deepest);
        }

        // ---- recoil
        [Test] public void WeaponClassesKickDifferently()
        {
            var seen = new HashSet<GunClass>();
            foreach (var w in Catalog.Weapons)
            {
                seen.Add(Gunplay.Class(w.Value));
                Gunplay.Recoil(w.Key, 3, out float x, out float y);
                Assert.Greater(y, 0, w.Key);
                Assert.Less(Math.Abs(x), 1.5f, w.Key);
            }
            Assert.GreaterOrEqual(seen.Count, 6);
            Assert.Greater(Gunplay.Feel(Catalog.Gun("gravel")).Back, Gunplay.Feel(Catalog.Gun("lark")).Back);
        }
        [Test] public void EveryShotStaysASmallNudgeOfTheCamera()
        {
            foreach (var w in Catalog.Weapons.Values)
            {
                var r = Gunplay.Feel(w);
                Assert.LessOrEqual(r.Shake, .25f, w.Id);
                Assert.LessOrEqual(r.Buzz, .2f, w.Id);
            }
        }
    }
}
