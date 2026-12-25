using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Nexus.Tests
{
    public class ProfileTests
    {
        [Test] public void NewProfileHasWorkingLoadout() { var p = new Profile(); foreach (var k in new[] { "weapon1", "weapon2", "weapon3", "melee", "armor", "core", "paint", "trail", "impact", "pet", "carpaint" }) { Assert.IsNotNull(p.Get(k), k); Assert.IsTrue(p.Owns(p.Get(k)), k); } Assert.AreEqual(3, new[] { p.Get("weapon1"), p.Get("weapon2"), p.Get("weapon3") }.Distinct().Count()); }
        [Test] public void EveryItemIsConsistent()
        {
            foreach (var d in Catalog.All) { Assert.IsNotEmpty(d.Name); Assert.IsNotEmpty(d.Text); if (d.Slot == Slot.Weapon) { var w = Catalog.Gun(d.Id); Assert.IsNotNull(w, d.Id); Assert.Greater(w.Mag, 0); Assert.Greater(w.Damage, 0); Assert.Greater(w.Rpm, 0); if (w.Mode == FireMode.Projectile) Assert.Greater(w.Speed, 0); } }
            foreach (var r in Crafting.All) { Assert.IsNotNull(Catalog.Get(r.Out), r.Id); foreach (var i in r.In) { Assert.IsNotNull(Catalog.Get(i.id), r.Id); Assert.IsTrue(Catalog.Get(i.id).Stacks); } }
            Assert.AreEqual(Crafting.All.Count, Crafting.All.Select(r => r.Id).Distinct().Count());
        }
        [Test] public void WalletNeverGoesNegative() { var p = new Profile(new SaveData { credits = 10 }); Assert.IsFalse(p.Spend(11)); Assert.IsFalse(p.Spend(-5)); Assert.AreEqual(10, p.Credits); p.Earn(-50); Assert.AreEqual(10, p.Credits); p.Data.credits = int.MaxValue; p.Earn(100); Assert.AreEqual(int.MaxValue, p.Credits); }
        [Test] public void SwappingGunsKeepsThemUnique() { var p = new Profile(); string a = p.Get("weapon1"), b = p.Get("weapon2"); Assert.IsTrue(p.Equip(b, 1)); Assert.AreEqual(b, p.Get("weapon1")); Assert.AreEqual(a, p.Get("weapon2")); }
        [Test] public void CannotEquipWhatIsNotOwned() { var p = new Profile(); Assert.IsFalse(p.Equip("arclight")); Assert.IsFalse(p.Equip("alloy")); Assert.IsFalse(p.Equip("nonsense")); }
        [Test] public void WornGearCannotBeSold() { var p = new Profile(); int c = p.Credits; Assert.AreEqual(0, p.Sell("lark")); Assert.AreEqual(c, p.Credits); Assert.IsTrue(p.Owns("lark")); }
        [Test] public void DuplicateGearTurnsIntoCredits() { var p = new Profile(); p.Add("helix"); int c = p.Credits; Assert.IsFalse(p.Add("helix")); Assert.Greater(p.Credits, c); Assert.AreEqual(1, p.Count("helix")); }
        [Test] public void LevelsRiseAndGrantPoints() { var p = new Profile(); int seen = 0; p.LevelUp += l => seen = l; p.Learn(Profile.XpFor(4)); Assert.AreEqual(4, p.Level); Assert.AreEqual(4, seen); Assert.AreEqual(3, p.Data.points); for (int l = 2; l < 50; l++) Assert.Greater(Profile.XpFor(l+1), Profile.XpFor(l)); }
        [Test] public void SkillsNeedTheirParent() { var p = new Profile(); p.Data.points = 9; Assert.IsFalse(p.Unlock("slipstream")); Assert.IsTrue(p.Unlock("air_dash")); Assert.IsTrue(p.Unlock("slipstream")); Assert.IsFalse(p.Unlock("slipstream")); Assert.AreEqual(7, p.Data.points); }
        [Test] public void DamagedSaveIsRepaired() { var d = new SaveData { credits = -9, items = null, equipped = null, records = null }; var p = new Profile(d); Assert.AreEqual(0, p.Credits); Assert.AreEqual(0, p.Count("lark")); d.items.Add(new Stack { id = "ghost", n = 3 }); Assert.AreEqual(0, new Profile(d).Data.items.Count); }
        [Test] public void RecordsKeepTheBest() { var p = new Profile(); Assert.IsTrue(p.Beat("race", 80, true)); Assert.IsFalse(p.Beat("race", 81, true)); Assert.IsTrue(p.Beat("race", 79, true)); Assert.IsTrue(p.Beat("score", 10, false)); Assert.IsFalse(p.Beat("score", 9, false)); }
    }

    public class KeyNameTests
    {
        [Test] public void NamedKeysFollowTheLanguageOfTheGame()
        {
            string was = Loc.Language;
            Loc.Use("en");
            Assert.AreEqual("Space", KeyNames.Of("<Keyboard>/space", "Leer"));
            Assert.AreEqual("Ctrl", KeyNames.Of("<Keyboard>/leftCtrl", "Strg"));
            Loc.Use(was);
        }
        [Test] public void LettersKeepTheNameOnTheKeyboard() { Assert.AreEqual("Z", KeyNames.Of("<Keyboard>/y", "Z")); Assert.AreEqual("K", KeyNames.Of("<Keyboard>/k", "K")); }
    }

#if UNITY_5_3_OR_NEWER   // reads the tables of the project, the simulation has none
    public class GermanTests
    {
        [OneTimeSetUp] public void ReadTheTables() { foreach (var file in UnityEngine.Resources.LoadAll<UnityEngine.TextAsset>("Data/loc")) Loc.Add(UnityEngine.JsonUtility.FromJson<LocTable>(file.text)); Assert.Greater(Loc.Count, 1000); }
        [Test] public void MaterialsAndConsumablesHaveAGermanName()
        {
            string was = Loc.Language;
            Loc.Use("de");
            foreach (var d in Catalog.All) if (d.Stacks) Assert.IsTrue(Loc.Has(d.Name), d.Name);
            Loc.Use(was);
        }
        [Test] public void EveryHintOfTheFirstBossHasAGermanLine()
        {
            string was = Loc.Language;
            Loc.Use("de");
            foreach (var s in new[] { "Destroy the pylons on its back", "Core exposed", "The armour is failing", "Bait a bite, then strike the core", "Take it out of the sky" }) Assert.AreNotEqual(s, Loc.T(s));
            Loc.Use(was);
        }
    }
#endif

    public class EconomyTests
    {
        [Test] public void FloodingTheMarketLowersThePrice() { var p = new Profile(); p.Add("prism", 40); var d = Catalog.Get("prism"); int first = p.Market.Bid(d); p.Sell("prism", 30); Assert.Less(p.Market.Bid(d), first); for (int i = 0; i < 60; i++) p.Market.Tick(1); Assert.AreEqual(first, p.Market.Bid(d)); }
        [Test] public void NoMoneyFromTradingInCircles()
        {
            foreach (var d in Catalog.All.Where(x => x.Price > 0 && x.Slot != Slot.Record && x.Id != "maw_heart"))
            {
                var p = new Profile(new SaveData { credits = 100000000 }); for (int k = 0; k < 30; k++) { p.Purchase(d.Id); if (k%3 == 2) p.Sell(d.Id, p.Count(d.Id)); } p.Sell(d.Id, p.Count(d.Id)); Assert.LessOrEqual(p.Credits, 100000000, d.Id);
                if (!d.Stacks) continue; p = new Profile(new SaveData { credits = 100000000 }); for (int k = 0; k < 25; k++) p.Purchase(d.Id); p.Sell(d.Id, 25); Assert.LessOrEqual(p.Credits, 100000000, d.Id+" in bulk");
            }
        }
        [Test] public void CraftingConsumesExactlyTheRecipe() { var p = new Profile(); var r = Crafting.All.Find(x => x.Id == "lark_evo"); Assert.IsFalse(Crafting.Make(p, r)); foreach (var i in r.In) p.Add(i.id, i.n+1); p.Earn(r.Credits); int c = p.Credits; Assert.IsTrue(Crafting.Make(p, r)); foreach (var i in r.In) Assert.AreEqual(1, p.Count(i.id)); Assert.AreEqual(c-r.Credits, p.Credits); Assert.IsTrue(p.Owns("lark_evo")); Assert.IsFalse(Crafting.Can(p, r)); }
        [Test] public void NoRecipePrintsMoney() { foreach (var r in Crafting.All) { var o = Catalog.Get(r.Out); if (!o.Stacks || r.Station == "terrace") continue; double cost = r.Credits+r.In.Sum(i => (double)Catalog.Get(i.id).Price*i.n*.6), gain = o.Price*.7*1.3*r.N; Assert.Less(gain, cost*2.2, r.Id); } }
        [Test] public void LootImprovesWithTier() { var r = new Random(5); double Avg(int t) => Enumerable.Range(0, 3000).Average(_ => (double)(int)Catalog.Get(Loot.Gear(r, t)).Rarity); Assert.Greater(Avg(4), Avg(0)+.15); foreach (var d in Loot.Roll(r, 3, true)) Assert.Greater(d.N, 0); }
    }

    public class QuestTests
    {
        [Test] public void OpeningRunsFromStartToEnd()
        {
            var q = StoryQuests.Opening(); int entered = 0; bool done = false; q.Entered += _ => entered++; q.Completed += () => done = true; q.Begin(); Assert.IsFalse(q.Report("boss"));
            foreach (var s in q.Steps.ToList()) { Assert.AreEqual(s, q.Now); if (s.Need > 1) { Assert.IsFalse(q.Report(s.Event, s.Need-1)); Assert.IsTrue(q.Report(s.Event)); } else Assert.IsTrue(q.Report(s.Event)); }
            Assert.IsTrue(done); Assert.AreEqual(q.Steps.Count, entered); Assert.IsFalse(q.Report("edge"));
        }
    }

    public class LamplighterTests
    {
        [Test] public void MazesAreOpenAndConnected()
        {
            for (int seed = 0; seed < 200; seed++)
            {
                var g = new Lamplighter(seed); Assert.Greater(g.Lamps, 50, "seed "+seed); var seen = new HashSet<(int, int)> { (g.Keeper.X, g.Keeper.Y) }; var q = new Queue<(int x, int y)>(seen.Select(s => (s.Item1, s.Item2)));
                while (q.Count > 0) { var c = q.Dequeue(); foreach (var n in new[] { (c.x+1, c.y), (c.x-1, c.y), (c.x, c.y+1), (c.x, c.y-1) }) if (g.Free(n.Item1, n.Item2) && seen.Add(n)) q.Enqueue(n); }
                for (int x = 0; x < Lamplighter.W; x++) for (int y = 0; y < Lamplighter.H; y++) if (g.Free(x, y)) Assert.IsTrue(seen.Contains((x, y)), $"seed {seed} cell {x},{y} unreachable");
                foreach (var s in g.Shades) Assert.IsTrue(g.Free(s.X, s.Y));
            }
        }
        /// <summary>A simple bot that runs for the closest lamp while avoiding shades must be able to win, and standing still must lose.</summary>
        [Test] public void CanBeWonAndLost()
        {
            string log = ""; int wins = 0; for (int seed = 1; seed <= 12; seed++) { var g = new Lamplighter(seed); for (int i = 0; i < 60*400 && !g.Over; i++) { Pilot(g); g.Tick(1/60f); } if (g.Won) wins++; log += $" [{seed}: level {g.Level} lamps {g.Lamps} lives {g.Lives} over {g.Over} at {g.Keeper.X},{g.Keeper.Y}]"; }
            Assert.Greater(wins, 2, "bot wins"+log); int losses = 0; for (int seed = 1; seed <= 6; seed++) { var g = new Lamplighter(seed); for (int i = 0; i < 60*200 && !g.Over; i++) g.Tick(1/60f); if (g.Over && !g.Won) losses++; } Assert.Greater(losses, 4, "idle losses");
        }
        static void Pilot(Lamplighter g)
        {
            int W = Lamplighter.W, H = Lamplighter.H; var danger = new int[W, H]; for (int x = 0; x < W; x++) for (int y = 0; y < H; y++) danger[x, y] = 99; if (g.Flare < .8f) foreach (var s in g.Shades) Flood(g, danger, s.X, s.Y);
            int sx = g.Keeper.X+(g.Keeper.T > 0 ? g.Keeper.Dx : 0), sy = g.Keeper.Y+(g.Keeper.T > 0 ? g.Keeper.Dy : 0); var d = new int[W, H]; for (int x = 0; x < W; x++) for (int y = 0; y < H; y++) d[x, y] = -1; var from = new Dictionary<(int, int), (int, int)>(); var q = new Queue<(int x, int y)>(); q.Enqueue((sx, sy)); d[sx, sy] = 0; (int x, int y)? goal = null, safe = null; int best = -1;
            while (q.Count > 0) { var c = q.Dequeue(); if (d[c.x, c.y] > 0) { if (goal == null && (g.Map[c.x, c.y] == Lamplighter.Tile.Lamp || g.Map[c.x, c.y] == Lamplighter.Tile.Flare)) goal = c; int m = danger[c.x, c.y]-d[c.x, c.y]; if (m > best) { best = m; safe = c; } } foreach (var n in new[] { (x: c.x+1, y: c.y), (x: c.x-1, y: c.y), (x: c.x, y: c.y+1), (x: c.x, y: c.y-1) }) if (g.Free(n.x, n.y) && d[n.x, n.y] < 0 && danger[n.x, n.y]*1.4f > d[c.x, c.y]+2.4f) { d[n.x, n.y] = d[c.x, c.y]+1; from[n] = c; q.Enqueue(n); } }
            var t = goal ?? safe; if (t == null) return; var p = t.Value; while (from.TryGetValue(p, out var b) && b != (sx, sy)) p = b; g.Steer(p.x-sx, p.y-sy);
        }
        static void Flood(Lamplighter g, int[,] m, int sx, int sy) { var q = new Queue<(int x, int y)>(); if (m[sx, sy] > 0) { m[sx, sy] = 0; q.Enqueue((sx, sy)); } while (q.Count > 0) { var c = q.Dequeue(); foreach (var n in new[] { (x: c.x+1, y: c.y), (x: c.x-1, y: c.y), (x: c.x, y: c.y+1), (x: c.x, y: c.y-1) }) if (g.Free(n.x, n.y) && m[n.x, n.y] > m[c.x, c.y]+1) { m[n.x, n.y] = m[c.x, c.y]+1; q.Enqueue(n); } } }
    }

    public class VoxelTests
    {
        [Test] public void MiningPlacingSavingAndReset()
        {
            var w = new VoxelWorld(); int x = VoxelWorld.X/2, z = VoxelWorld.Z/2, y = VoxelWorld.Y-1; while (w[x, y, z] == Block.Air) y--; var b = w[x, y, z]; Assert.AreEqual(VoxelWorld.Yield(b), w.Mine(x, y, z)); Assert.IsNull(w.Mine(x, y, z)); Assert.IsTrue(w.Set(x, y+3, z, Block.Lamp)); Assert.IsFalse(w.Set(-1, 0, 0, Block.Lamp));
            string s = w.Save(); var c = new VoxelWorld(); Assert.IsTrue(c.Load(s)); Assert.AreEqual(Block.Air, c[x, y, z]); Assert.AreEqual(Block.Lamp, c[x, y+3, z]); Assert.AreEqual(s, c.Save()); c.Reset(); Assert.AreEqual(b, c[x, y, z]); Assert.AreEqual("", c.Save()); Assert.IsFalse(c.Load("zz:99")); Assert.AreEqual(0, c.Edits); Assert.IsFalse(c.Load("rubbish"));
        }
        [Test] public void AllResourcesExist() { var w = new VoxelWorld(); var n = new Dictionary<Block, int>(); for (int x = 0; x < VoxelWorld.X; x++) for (int y = 0; y < VoxelWorld.Y; y++) for (int z = 0; z < VoxelWorld.Z; z++) { n.TryGetValue(w[x, y, z], out int c); n[w[x, y, z]] = c+1; } foreach (var b in new[] { Block.Grass, Block.Stone, Block.Timber, Block.Ore, Block.Crystal, Block.Leaves }) Assert.Greater(n.TryGetValue(b, out int v) ? v : 0, 30, b.ToString()); }
        [Test] public void FacesPointOutwards()
        {
            var w = new VoxelWorld(); int faces = 0; for (int c = 0; c < VoxelWorld.NX*VoxelWorld.NY*VoxelWorld.NZ; c++) { var m = w.Build(c); faces += m.Idx.Count/6; for (int i = 0; i < m.Idx.Count; i += 3) { float[] P(int k) => new[] { m.Pos[m.Idx[i+k]*3], m.Pos[m.Idx[i+k]*3+1], m.Pos[m.Idx[i+k]*3+2] }; var a = P(0); var b = P(1); var d = P(2); float ux = b[0]-a[0], uy = b[1]-a[1], uz = b[2]-a[2], vx = d[0]-a[0], vy = d[1]-a[1], vz = d[2]-a[2]; int o = m.Idx[i]*3; float dot = (uy*vz-uz*vy)*m.Nrm[o]+(uz*vx-ux*vz)*m.Nrm[o+1]+(ux*vy-uy*vx)*m.Nrm[o+2]; if (dot < .5f) Assert.Fail("face turned inwards, chunk "+c); } } Assert.Greater(faces, 3000);
        }
        [Test] public void RayFindsTheGround() { var w = new VoxelWorld(); Assert.IsTrue(w.Ray(32.5f, 47, 32.5f, 0, -1, 0, 60, out int x, out int y, out int z, out _, out int ny, out _)); Assert.AreEqual(32, x); Assert.AreEqual(32, z); Assert.AreEqual(1, ny); Assert.AreNotEqual(Block.Air, w[x, y, z]); Assert.AreEqual(Block.Air, w[x, y+1, z]); }
    }

    public class RaceTests
    {
        [Test] public void GatesOnlyCountInOrder()
        {
            var r = new RaceClock(4, 2); r.Start(); Assert.IsFalse(r.Cross(2)); Assert.IsFalse(r.Cross(0)); for (int l = 0; l < 2; l++) foreach (int g in new[] { 1, 2, 3, 0 }) { r.Tick(1.5f); Assert.IsTrue(r.Cross(g)); } Assert.IsTrue(r.Done); Assert.AreEqual(12f, r.Time, .001f); Assert.AreEqual(6f, r.Best, .001f); Assert.IsFalse(r.Cross(1));
            Assert.AreEqual("1:05.25", RaceClock.Format(65.25f)); Assert.AreEqual(3, RaceClock.Medal(50, 60)); Assert.AreEqual(0, RaceClock.Medal(100, 60)); Assert.Throws<ArgumentException>(() => new RaceClock(1, 1));
        }
    }
}
