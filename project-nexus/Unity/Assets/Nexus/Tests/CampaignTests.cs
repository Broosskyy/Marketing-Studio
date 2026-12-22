using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Nexus.Tests
{
    public class CampaignTests
    {
        static Mission Sample() => new Mission
        {
            Id = "x", Credits = 100, Xp = 10, Extras = new[] { new Bonus { Id = "neat", Credits = 50 } },
            Steps = new[]
            {
                new MissionStep { Id = "a", Check = true, Goals = new[] { new Objective("a1", "", "ev.a") } },
                new MissionStep { Id = "b", Check = true, Goals = new[] { new Objective("b1", "", "ev.b", null, 3), new Objective("b2", "", "ev.c"), new Objective("b3", "", "ev.d", null, 1, true) } },
                new MissionStep { Id = "c", If = c => c.Chose("x.q", "yes"), Goals = new[] { new Objective("c1", "", "ev.e") } },
                new MissionStep { Id = "d", Goals = new[] { new Objective("d1", "", "ev.f") } },
            },
        };

        [Test] public void ParallelAndOptionalObjectives()
        {
            var c = new Campaign(new Profile());
            var r = new MissionRun(Sample(), c);
            r.Begin();
            Assert.IsFalse(r.Report("ev.b"));
            Assert.IsTrue(r.Report("ev.a"));
            Assert.AreEqual("b", r.Step.Id);
            r.Report("ev.b", 2);
            r.Report("ev.c");
            Assert.AreEqual("b", r.Step.Id);
            r.Report("ev.b", 5);
            Assert.AreEqual("d", r.Step.Id, "the optional objective does not hold the mission up and the conditional step is skipped");
            Assert.AreEqual(3, r.Count("b1"));
            bool done = false;
            r.Completed += () => done = true;
            r.Report("ev.f");
            Assert.IsTrue(done && r.Finished && r.Step == null);
        }

        [Test] public void ConditionalStepFollowsChoice()
        {
            var c = new Campaign(new Profile());
            c.Choose("x.q", "yes");
            var r = new MissionRun(Sample(), c);
            r.Begin("b");
            r.Report("ev.b", 3);
            r.Report("ev.c");
            Assert.AreEqual("c", r.Step.Id);
        }

        [Test] public void RetryGoesBackToCheckpoint()
        {
            var r = new MissionRun(Sample(), new Campaign(new Profile()));
            r.Begin();
            r.Report("ev.a");
            r.Report("ev.b", 2);
            r.Save();
            r.Report("ev.c");
            r.Extra("neat", false);
            r.Fail("lost");
            Assert.IsTrue(r.Failed);
            Assert.IsFalse(r.Report("ev.b"), "nothing counts after a failure");
            r.Retry();
            Assert.IsFalse(r.Failed);
            Assert.AreEqual("b", r.Step.Id);
            Assert.AreEqual(2, r.Count("b1"));
            Assert.AreEqual(0, r.Count("b2"));
            Assert.AreEqual(BonusState.Open, r.Extra("neat"));
            Assert.AreEqual(1, r.Retries);
        }

        [Test] public void FinishPaysOnceAndLessOnRepeat()
        {
            var p = new Profile();
            var c = new Campaign(p);
            var m = Sample();
            int before = p.Credits;
            c.Start(m, false);
            Assert.IsTrue(c.Running("x"));
            var a = c.Finish(new MissionRun(m, c), Challenge.Of(1), 60);
            Assert.AreEqual(150, a.Credits);
            Assert.AreEqual(before+150, p.Credits);
            Assert.IsTrue(c.Done("x") && c.Deed("x.neat") && !c.Running("x"));
            c.Start(m, false);
            Assert.IsTrue(c.Replaying);
            Assert.IsFalse(c.Deed("x.neat"));
            var b = c.Finish(new MissionRun(m, c), Challenge.Of(1), 50);
            Assert.IsFalse(b.First);
            Assert.AreEqual(37, b.Credits);
            Assert.AreEqual(50, c.Best("x"));
        }

        [Test] public void AbandonedRepeatKeepsOldStory()
        {
            var c = new Campaign(new Profile());
            var m = CampaignScript.Get("ch2");
            c.Start(m, false);
            c.Choose("ch2.fate", "free");
            c.Finish(new MissionRun(m, c), Challenge.Of(1), 10);
            c.Start(m, false);
            Assert.IsNull(c.Choice("ch2.fate"));
            c.Choose("ch2.fate", "watch");
            c.Abandon();
            Assert.AreEqual("free", c.Choice("ch2.fate"));
            Assert.IsTrue(c.Done("ch2"));
        }

        [Test] public void ChaptersUnlockInOrder()
        {
            var c = new Campaign(new Profile());
            Assert.AreEqual(6, CampaignScript.Chapters.Length);
            Assert.AreEqual("ch1", c.Next.Id);
            foreach (var m in CampaignScript.Chapters)
            {
                Assert.AreEqual(MissionState.Open, c.State(m));
                foreach (var later in CampaignScript.Chapters.Skip(m.Chapter)) Assert.AreEqual(MissionState.Locked, c.State(later));
                c.Start(m, false);
                c.Finish(new MissionRun(m, c), Challenge.Of(1), 1);
            }
            Assert.IsNull(c.Next);
        }

        [Test] public void OldSavesKeepWhatTheyHad()
        {
            var old = new SaveData { version = 3, campaign = null };
            old.flags.Add("opening_done");
            var p = new Profile(old);
            var c = new Campaign(p);
            Assert.IsTrue(c.Done("ch1"));
            Assert.IsTrue(p.Flag(Campaign.Ascend), "the energy form stays");
            Assert.AreEqual("ch2", c.Next.Id);
            var fresh = new Profile();
            Assert.IsFalse(fresh.Flag(Campaign.Ascend));
            var broken = new SaveData { campaign = new CampaignSave { done = null, choices = null, log = null, resume = null } };
            Assert.DoesNotThrow(() => new Campaign(new Profile(broken)).Log(null));
        }

        [Test] public void NewSaveOpeningDoneLaterDoesNotUnlockTheForm()
        {
            var p = new Profile();
            p.Raise("opening_done");
            var again = new Profile(p.Data);
            Assert.IsFalse(again.Flag(Campaign.Ascend));
        }

        [Test] public void RelationsComeFromChoices()
        {
            var c = new Campaign(new Profile());
            Assert.AreEqual(0, c.Relation("rook"));
            c.Choose("ch2.fate", "watch");
            Assert.AreEqual(2, c.Relation("rook"));
            Assert.IsTrue(c.Friend("rook") && !c.Friend("teo"));
            c.Choose("ch2.fate", "free");
            Assert.AreEqual(-1, c.Relation("rook"));
            Assert.AreEqual(2, c.Relation("teo"));
        }

        [Test] public void EffectsAndQuestionsExist()
        {
            foreach (var e in CampaignScript.Effects)
            {
                if (e.Option == null) continue;
                var q = CampaignTalks.Question(e.Id);
                Assert.IsNotNull(q, e.Id);
                Assert.IsNotNull(q.Get(e.Option), e.Id+" "+e.Option);
            }
        }

        [Test] public void ScriptIsSound()
        {
            var ids = new HashSet<string>();
            foreach (var m in CampaignScript.All)
            {
                Assert.IsTrue(ids.Add(m.Id));
                Assert.IsTrue(m.Needs == null || CampaignScript.Get(m.Needs) != null);
                Assert.IsTrue(m.Steps.Length > 0 && m.Steps[0].Check, m.Id+" starts with a checkpoint");
                Assert.AreEqual(m.Steps.Length, m.Steps.Select(s => s.Id).Distinct().Count());
                foreach (var s in m.Steps) Assert.IsTrue(s.Goals.Any(g => !g.Optional), m.Id+"/"+s.Id);
                foreach (var i in m.Items) Assert.IsNotNull(Catalog.Get(i), i);
            }
        }

        [Test] public void EveryTalkRunsToItsEndOnEveryAnswer()
        {
            foreach (var t in CampaignTalks.All)
                for (int pick = 0; pick < 3; pick++)
                {
                    var c = new Campaign(new Profile());
                    var r = new TalkRunner(t, c);
                    int n = 0;
                    for (var l = r.Next(); l != null; l = r.Next())
                    {
                        Assert.Less(n++, 60, t.Id);
                        if (l.Ask == null)
                        {
                            Assert.IsFalse(string.IsNullOrEmpty(l.Text), t.Id);
                            continue;
                        }
                        Assert.IsTrue(l.Ask.Options.Length == 2 || l.Ask.Options.Length == 3, l.Ask.Id);
                        Assert.IsNotNull(l.Ask.Get(l.Ask.Default), l.Ask.Id);
                        var o = l.Ask.Options[Math.Min(pick, l.Ask.Options.Length-1)];
                        r.Answer(l.Ask, o.Id);
                        Assert.AreEqual(o.Id, c.Choice(l.Ask.Id));
                    }
                }
            var voices = CampaignTalks.All.SelectMany(t => t.Every()).Select(l => l.Voice).ToList();
            Assert.AreEqual(voices.Count, voices.Distinct().Count(), "every line has its own voice file name");
        }

        [Test] public void LinesFollowWhatHappened()
        {
            var c = new Campaign(new Profile());
            c.Choose("ch2.fate", "free");
            string All(string id)
            {
                var r = new TalkRunner(CampaignTalks.Get(id), c);
                var s = "";
                for (var l = r.Next(); l != null; l = r.Next()) if (l.Ask != null) r.Answer(l.Ask, l.Ask.Default); else s += l.Who+": "+l.Text+"\n";
                return s;
            }
            string a = All("ch3_gate");
            c.Choose("ch2.fate", "watch");
            string b = All("ch3_gate");
            Assert.IsTrue(a.Contains("Teo:") && !a.Contains("Rook:"));
            Assert.IsTrue(b.Contains("Rook:") && !b.Contains("Teo:"));
        }

        [Test] public void LogShowsRunningMissionFirst()
        {
            var c = new Campaign(new Profile());
            c.Start(CampaignScript.Get("ch1"), false);
            c.Finish(new MissionRun(CampaignScript.Get("ch1"), c), Challenge.Of(1), 1);
            var m = CampaignScript.Get("ch2");
            c.Start(m, false);
            var r = new MissionRun(m, c);
            r.Left += s => c.Note(m, s);
            r.Begin();
            r.Report("ch2.brief");
            var log = c.Log(r);
            Assert.AreEqual("ch2", log[0].Mission.Id);
            Assert.AreEqual(MissionState.Running, log[0].State);
            Assert.AreEqual(1, log[0].History.Count);
            Assert.AreEqual(2, log[0].Open.Count);
        }

        [Test] public void DifficultyGrows()
        {
            for (int i = 1; i < 4; i++)
            {
                Assert.Greater(Challenge.Of(i).EnemyDamage, Challenge.Of(i-1).EnemyDamage);
                Assert.Greater(Challenge.Of(i).Detection, Challenge.Of(i-1).Detection);
                Assert.Less(Challenge.Of(i).Leash, Challenge.Of(i-1).Leash);
            }
            Assert.AreSame(Challenge.Of(3), Challenge.Of(9));
        }

        [Test] public void FoldIsTheFourthDifficulty()
        {
            Assert.AreEqual(4, Challenge.All.Length);
            Assert.AreEqual("Fold", Challenge.Of(3).Name);
            Assert.AreEqual(2, Challenge.Of(3).EnemyDamage);
        }

        [Test] public void ReadingTimeGrowsWithLength()
        {
            Assert.Less(Reading.Seconds("Yes."), Reading.Seconds("Closed for eleven years. Its electricity bill disagrees."));
            Assert.LessOrEqual(Reading.Seconds(new string('x', 999)), 8);
        }

        // ---- puzzles
        [Test] public void BlocksLandStackAndSlide()
        {
            var f = new BlockField(4, 6);
            var a = f.Drop(BlockField.Shapes[0], 1, 1, 0)[0];
            var b = f.Drop(BlockField.Shapes[0], 1, 1, 0)[0];
            Assert.AreEqual(1, b.Y);
            Assert.AreEqual(2, f.Shove(a, 0, 1, 2));
            Assert.AreEqual(3, a.Z);
            Assert.AreEqual(0, b.Y, "what lay on top sinks down");
            Assert.AreEqual(1, f.Shove(b, 0, 1, 9), "slides until it touches the next cube");
            Assert.AreEqual(0, f.Shove(b, 0, 1, 9));
            Assert.AreEqual(1, f.Shove(b, -1, 0, 9), "stops at the wall");
        }

        [Test] public void FullRowVanishesAndTheRestSinks()
        {
            var f = new BlockField(4, 6);
            for (int x = 0; x < 4; x++) f.Drop(BlockField.Shapes[0], x, 2, 0);
            var top = f.Drop(BlockField.Shapes[0], 0, 2, 0)[0];
            Assert.AreEqual(2, f.Full().Single());
            Assert.AreEqual(4, f.Clear(2).Count);
            Assert.AreEqual(0, top.Y);
            Assert.AreEqual(1, f.Cubes.Count);
            Assert.AreEqual(0, f.Full().Count);
        }

        [Test] public void PathClimbsOneButNotTwo()
        {
            var f = new BlockField(3, 5);
            for (int x = 0; x < 3; x++) f.Drop(BlockField.Shapes[0], x, 2, 0);
            Assert.AreEqual(4, f.Path(1, 0, 4).Count);
            for (int x = 0; x < 3; x++) f.Drop(BlockField.Shapes[0], x, 2, 0);
            Assert.IsNull(f.Path(1, 0, 4));
            f.Remove(f.At(2, 1, 2));
            Assert.IsNotNull(f.Path(1, 0, 4));
        }

        /// <summary>Plays the street with simple shoves for a few hundred pieces and many seeds: rows keep coming and it never locks up.</summary>
        [Test] public void StreetStaysSolvable()
        {
            for (int seed = 1; seed <= 12; seed++)
            {
                var rng = new Random(seed);
                var f = new BlockField();
                int rows = 0, keep = -1, last = 0;
                for (int i = 0; i < 160; i++)
                {
                    Assert.Less(i-last, 40, "the street never gets stuck, seed "+seed);
                    if (i-last > 12 && BlockHelp.Gap(f, (x, z) => false) is Cell gap) f.Drop(BlockField.Shapes[0], gap.X, gap.Z, 0);
                    else if (f.Cubes.Count < 46 && f.Choose(rng, 1, 12, out var s, out var at)) f.Drop(s, at.X, at.Z, 0);
                    for (int k = 0; k < 2; k++)
                    {
                        var m = BlockHelp.Move(f, keep);
                        keep = m.Row;
                        if (m.Cube != null) Assert.AreEqual(1, f.Shove(m.Cube, m.Dx, m.Dz, 1), "the advice is possible");
                    }
                    foreach (int z in f.Full())
                    {
                        f.Clear(z);
                        rows++;
                        last = i;
                    }
                }
                Assert.Greater(rows, 8, "seed "+seed);
            }
        }

        [Test] public void WaterNeedsAllThreeValves()
        {
            var w = new WaterWorks();
            Assert.AreEqual(0, w.Lift(0));
            w.Turn(WaterWorks.Main);
            Assert.IsTrue(w.Shared);
            Assert.AreEqual(1, w.Lift(0), "the open right shaft takes half");
            w.Turn(WaterWorks.Right);
            Assert.AreEqual(2, w.Lift(0));
            Assert.AreEqual(0, w.Lift(1));
            w.Turn(WaterWorks.Reservoir);
            w.Turn(WaterWorks.Right);
            Assert.AreEqual(2, w.Lift(1));
            Assert.AreEqual(2, w.Lift(0));
        }

        [Test] public void LightGoesWhereMirrorsFace()
        {
            // 0 sees 1, 1 sees 2, 2 sees 3, only 3 sees the lens
            var p = new LightPath(4, (a, b) => b == a+1 || a == 3 && b == LightPath.Lens);
            Assert.AreEqual(4, p.Solution());
            for (int m = 0; m < 4; m++)
                for (int i = 0; i < 4 && p.Target(m) != (m < 3 ? m+1 : LightPath.Lens); i++) p.Turn(m);
            Assert.AreEqual(4, p.Trace(out bool lit, out _).Count);
            Assert.IsTrue(lit);
            p.Turn(1);
            p.Trace(out lit, out int blocked);
            Assert.IsFalse(lit);
            Assert.AreNotEqual(-1, blocked);
        }

        [Test] public void ChaseIsFair()
        {
            for (int level = 0; level < 4; level++) Chase(level);
        }

        static void Chase(int level)
        {
            const float top = 62;
            var c = Challenge.Of(level);
            var p = new ChasePace(c, top);
            for (int gap = 0; gap < 400; gap += 10)
                for (int bend = 0; bend < 90; bend += 5) Assert.LessOrEqual(p.Speed(gap, bend, 1), top*.92f+.001f);
            float van = 60, me = 0;
            for (int i = 0; i < 90*30 && van-me > 8; i++)
            {
                int bend = i/150%4 == 3 ? 40 : 0;
                van += p.Speed(van-me, bend, 1)/30;
                me += top*(bend > 0 ? .55f : .86f)/30;
                Assert.IsFalse(p.Tick(van-me, 1/30f));
            }
            Assert.LessOrEqual(van-me, 8, "a decent driver catches up");
            var q = new ChasePace(c, top);
            float gap2 = 40, t = 0;
            while (!q.Tick(gap2, .1f) && t < 60)
            {
                gap2 += q.Speed(gap2, 0, 1)*.1f;
                t += .1f;
            }
            Assert.Less(t, 20, "standing still loses the van");
        }

        [Test] public void GuardsSeeInFrontAndHearClose()
        {
            Assert.Less(Suspicion.Rate(10, 120, true, 1, 1), 0);
            Assert.Greater(Suspicion.Rate(10, 10, true, 1, 1), Suspicion.Rate(20, 10, true, 1, 1));
            Assert.Greater(Suspicion.Rate(2, 180, false, 1, 1), 1);
            Assert.Less(Suspicion.Rate(2, 180, false, 0, 1), 0, "sneaking up from behind works");
            Assert.Greater(Suspicion.Rate(15, 10, true, 1, Challenge.Of(3).Detection), Suspicion.Rate(15, 10, true, 1, Challenge.Of(0).Detection));
        }
    }
}
