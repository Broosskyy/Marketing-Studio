using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Nexus.Net;
using NUnit.Framework;

namespace Nexus.Tests
{
    /// <summary>Rules and storage of the online game without a network. The network itself is tested by Server/test.py.</summary>
    public class NetTests
    {
        static string Folder()
        {
            string f = Path.Combine(Path.GetTempPath(), "nexus-test-"+Guid.NewGuid().ToString("N"));
            Directory.CreateDirectory(f);
            return f;
        }

        sealed class Quiet : IWatch
        {
            public void Killed(Actor v, Actor by, int gun, bool head) { }
            public void Hurt(Actor v, Actor by, float d, bool head) { }
            public void Blast(V3 at, float r) { }
            public void Spawned(Actor a) { }
            public void Ended() { }
            public void Said(string t, string a) { }
        }

        // ---- bytes
        [Test]
        public void BitsComeBackAsWritten()
        {
            var w = new BitWriter(200);
            w.Bool(true);
            w.UInt(1234567, 21);
            w.SInt(-77, 8);
            w.Long(long.MinValue+5);
            w.Float(3.25f);
            w.Text("Grüße");
            w.UInt(uint.MaxValue, 32);
            var r = new BitReader();
            r.Set(w.Data, 0, w.Length);
            Assert.IsTrue(r.Bool());
            Assert.AreEqual(1234567u, r.UInt(21));
            Assert.AreEqual(-77, r.SInt(8));
            Assert.AreEqual(long.MinValue+5, r.Long());
            Assert.AreEqual(3.25f, r.Float());
            Assert.AreEqual("Grüße", r.Text());
            Assert.AreEqual(uint.MaxValue, r.UInt(32));
            Assert.IsFalse(r.Bad);
            r.Long();
            Assert.IsTrue(r.Bad);
        }

        [Test]
        public void SealedPacketsCannotBeChangedOrRead()
        {
            byte[] secret = Crypt.Random(32), salt = Crypt.Random(16);
            var a = new Crypt(secret, salt, false);
            var b = new Crypt(secret, salt, true);
            var other = new Crypt(Crypt.Random(32), salt, true);
            var p = new byte[64];
            for (int i = 0; i < 40; i++) p[i] = (byte)i;
            int n = a.Seal(p, 0, 40, 7);
            var copy = (byte[])p.Clone();
            Assert.IsFalse(other.Open((byte[])p.Clone(), 0, n, 7) >= 0);
            Assert.IsFalse(p.Skip(12).Take(20).SequenceEqual(Enumerable.Range(12, 20).Select(i => (byte)i)));
            for (int i = 0; i < n; i++)
            {
                var broken = (byte[])copy.Clone();
                broken[i] ^= 1;
                Assert.IsFalse(b.Open(broken, 0, n, 7) >= 0, "byte "+i);
            }
            Assert.AreEqual(40, b.Open(copy, 0, n, 7));
            Assert.AreEqual(39, copy[39]);
        }

        // ---- movement
        static Pawn Stand(Arena a, RuleSet r)
        {
            var p = Mover.Make(r, a.Spawns[0].P, 0);
            var c = new Cmd();
            for (int i = 0; i < 120; i++) Step(ref p, c, a, r);
            return p;
        }

        static void Step(ref Pawn p, Cmd c, Arena a, RuleSet r)
        {
            var d = new Deed();
            Mover.Step(ref p, c, a, r, Tables.Kinds[0], ref d);
        }

        [Test]
        public void MovementIsRepeatable()
        {
            for (int k = 0; k < Arenas.Count; k++)
                foreach (var rules in Tables.Rules)
                {
                    var arena = Arenas.Get(k);
                    var random = new Random(7);
                    Pawn a = Stand(arena, rules), b = a;
                    var c = new Cmd();
                    for (int i = 0; i < 6000; i++)
                    {
                        if (i%15 == 0) c = new Cmd { X = (sbyte)random.Next(-127, 128), Z = (sbyte)random.Next(-127, 128), Yaw = (ushort)random.Next(65536), Keys = (Keys)random.Next(256) };
                        Step(ref a, c, arena, rules);
                        // The other side only knows what the network carries.
                        var w = new BitWriter(200);
                        Wiring.Write(w, b);
                        var r = new BitReader();
                        r.Set(w.Data, 0, w.Length);
                        b = Wiring.ReadPawn(r);
                        Step(ref b, c, arena, rules);
                        Assert.AreEqual(a.Pos.X, b.Pos.X);
                        Assert.AreEqual(a.Pos.Y, b.Pos.Y);
                        Assert.AreEqual(a.Pos.Z, b.Pos.Z);
                        Assert.Less(MathF.Abs(a.Pos.X), arena.HalfX+1);
                        Assert.Less(MathF.Abs(a.Pos.Z), arena.HalfZ+1);
                        Assert.Greater(a.Pos.Y, -.1f, "fell through the floor");
                    }
                }
        }

        [Test]
        public void HeroJumpsHigherAndRunsFasterThanTactical()
        {
            float Rise(RuleSet r)
            {
                var a = Arenas.Get(0);
                var p = Stand(a, r);
                float y = p.Pos.Y, top = y;
                for (int i = 0; i < 90; i++)
                {
                    Step(ref p, new Cmd { Keys = i < 5 || i > 20 && i < 25 ? Keys.Jump : Keys.None }, a, r);
                    top = MathF.Max(top, p.Pos.Y);
                }
                return top-y;
            }
            float hero = Rise(Tables.Rules[0]), plain = Rise(Tables.Rules[1]);
            Assert.Greater(hero, 2.2f);
            Assert.Less(plain, 1.6f);
            Assert.Greater(plain, .8f);
        }

        // ---- matches
        [Test]
        public void EveryModeEndsByItsRules()
        {
            foreach (var mode in ModeDef.All)
                for (int seed = 1; seed <= 3; seed++)
                {
                    var m = new Match(mode, Tables.Rules[seed%2], Arenas.Get(Arenas.IndexOf(mode.Arenas[seed%mode.Arenas.Length])), seed, new Quiet());
                    while (m.Count(-1) < mode.Seats) m.Add("Bot", true);
                    m.Begin(60);
                    Assert.AreEqual(Phase.Countdown, m.Board.Phase);
                    int most = (mode.Seconds+90)*Tables.Rate;
                    while (!m.Finished && m.Tick < most) m.Step();
                    Assert.IsTrue(m.Finished, mode.Id);
                    Assert.IsTrue(m.Draw != m.Winner >= 0 || mode.Teams == 1, mode.Id);
                }
        }

        [Test]
        public void EmptyMatchGoesToOvertimeAndEndsAsDraw()
        {
            var m = new Match(ModeDef.All[0], Tables.Rules[0], Arenas.Get(0), 1, new Quiet()) { Seconds = 5 };
            m.Add("A", false, 0);
            m.Add("B", false, 1);
            m.Begin(10);
            bool overtime = false;
            while (!m.Finished)
            {
                m.Step();
                overtime |= m.Board.Phase == Phase.Overtime;
            }
            Assert.IsTrue(overtime);
            Assert.IsTrue(m.Draw);
            Assert.IsFalse(m.Won(m.Slots[0]));
        }

        [Test]
        public void MoreInputsThanTimeGiveNoAdvantage()
        {
            float Way(int perTick)
            {
                var m = new Match(ModeDef.All[0], Tables.Rules[0], Arenas.Get(0), 1, new Quiet());
                var a = m.Add("A", false, 0);
                m.Begin(1);
                m.Step();
                m.Step();
                uint seq = 0;
                float way = 0;
                for (int i = 0; i < 600; i++)
                {
                    for (int k = 0; k < perTick; k++)
                    {
                        var c = new Cmd { Seq = ++seq, Z = 127, Keys = Keys.Sprint };
                        c.Look(seq*.07f, 0);
                        m.Push(a, c);
                    }
                    V3 before = a.Body.Pos;
                    m.Step();
                    way += (a.Body.Pos-before).Length;
                }
                return way;
            }
            float normal = Way(1);
            Assert.Greater(normal, 40);
            Assert.Less(Way(4), normal*1.06f);
        }

        [Test]
        public void SnapshotsSurviveTheJourney()
        {
            var m = new Match(ModeDef.All[2], Tables.Rules[0], Arenas.Get(1), 3, new Quiet());
            while (m.Count(-1) < 10) m.Add("Bot", true);
            m.Begin(30);
            var old = new Frame();
            var far = new Frame();
            int bits = 0;
            for (int i = 0; i < 1200; i++)
            {
                m.Step();
                var now = new Frame();
                now.Capture(m);
                var w = new BitWriter(1200);
                now.Write(w, old);
                bits += w.Bits;
                var r = new BitReader();
                r.Set(w.Data, 0, w.Length);
                far.Read(r, old);
                Assert.IsFalse(r.Bad);
                for (int k = 0; k < Match.Max; k++)
                {
                    Assert.AreEqual(now.Ents[k].On, far.Ents[k].On);
                    Assert.AreEqual(now.Ents[k].X, far.Ents[k].X);
                    Assert.AreEqual(now.Ents[k].Flags, far.Ents[k].Flags);
                    Assert.AreEqual(now.Ents[k].Health, far.Ents[k].Health);
                    Assert.AreEqual(now.Ents[k].Shots, far.Ents[k].Shots);
                }
                Assert.IsTrue(now.Board.Same(far.Board));
                old = now;
            }
            Assert.Less(bits/1200/8, 120, "bytes per snapshot of ten bodies");
        }

        [Test]
        public void SpawnsAndZonesCanBeReached()
        {
            for (int k = 0; k < Arenas.Count; k++)
            {
                var a = Arenas.Get(k);
                var f = new Finder(a.Nav);
                var path = new int[256];
                foreach (var s in a.Spawns)
                {
                    int start = a.Nav.Nearest(s.P);
                    Assert.Greater(f.Find(start, a.Nav.Nearest(new V3(0, 0, 0)), path), 0, $"{a.Id}: no way from {s.P} to the middle");
                    foreach (var z in a.Zones) Assert.Greater(f.Find(start, a.Nav.Nearest(z.P), path), 0, $"{a.Id}: no way from {s.P} to zone {z.Name}");
                }
            }
        }

        // ---- ledger
        static Outcome Ask(Bank b, Action<Action<Outcome>> f)
        {
            Outcome o = default;
            bool told = false;
            f(x =>
            {
                o = x;
                told = true;
            });
            for (int i = 0; i < 2000 && !told; i++)
            {
                b.Journal.Pump();
                System.Threading.Thread.Sleep(1);
            }
            Assert.IsTrue(told, "no answer");
            return o;
        }

        [Test]
        public void LedgerSurvivesACrashAndRepeatedRequests()
        {
            string f = Folder();
            var bank = new Bank(f);
            var a = bank.Create("Anna", out string secret);
            Assert.IsTrue(Ask(bank, s => bank.Buy(a, 1, "alloy", 3, s)).Ok);
            long left = bank.Balance(a.Id, Bank.Credits);
            // No orderly end: the files are copied while the first bank still runs, and the last line is torn.
            string g = Folder();
            foreach (var x in Directory.GetFiles(f)) File.Copy(x, Path.Combine(g, Path.GetFileName(x)));
            string last = Directory.GetFiles(g, "journal-*").OrderBy(x => x).Last();
            File.AppendAllText(last, Journal.Seal("T\thalf\t1").Substring(0, 9));
            using (var again = new Bank(g))
            {
                Assert.AreEqual(0, again.Damage);
                Assert.IsNull(again.Audit());
                var b = again.Login(a.Id, secret);
                Assert.IsNotNull(b);
                Assert.IsNull(again.Login(a.Id, Crypt.Hex(Crypt.Random(32))));
                Assert.AreEqual(left, again.Balance(b.Id, Bank.Credits));
                var o = Ask(again, s => again.Buy(b, 1, "alloy", 3, s));
                Assert.IsTrue(o.Ok && o.Again);
                Assert.AreEqual(3, again.Balance(b.Id, "alloy"));
                Assert.IsTrue(Ask(again, s => again.Buy(b, 2, "alloy", 1, s)).Ok);
                Assert.AreEqual(4, again.Balance(b.Id, "alloy"));
            }
            bank.Dispose();
        }

        [Test]
        public void MatchRewardIsPaidOnceAndHasADailyLimit()
        {
            long time = 86400*1000;
            using (var bank = new Bank(Folder(), () => time))
            {
                var a = bank.Create("Anna", out _);
                Assert.AreEqual(100, bank.Reward("m1", a, 100, 50));
                Assert.AreEqual(0, bank.Reward("m1", a, 100, 50));
                Assert.AreEqual(Bank.StartCredits+100, bank.Balance(a.Id, Bank.Credits));
                for (int i = 0; i < 60; i++) bank.Reward("x"+i, a, 100, 0);
                Assert.AreEqual(Bank.StartCredits+Bank.DailyCap, bank.Balance(a.Id, Bank.Credits));
                time += 86400;
                Assert.AreEqual(100, bank.Reward("tomorrow", a, 100, 0));
                Assert.IsNull(bank.Audit());
            }
        }

        [Test]
        public void RandomEconomyStaysBalanced()
        {
            long time = 1000000;
            var random = new Random(11);
            using (var bank = new Bank(Folder(), () => time))
            {
                var all = Enumerable.Range(0, 8).Select(i => bank.Create("P"+i, out _)).ToArray();
                foreach (var a in all) bank.Grant(a.Id, Bank.Credits, 20000);
                var things = Catalog.All.Where(d => Bank.Tradable(d.Id) && d.Price < 1500).Select(d => d.Id).ToArray();
                long request = 0;
                for (int i = 0; i < 4000; i++)
                {
                    var a = all[random.Next(8)];
                    var b = all[random.Next(8)];
                    string item = things[random.Next(things.Length)];
                    request++;
                    int what = random.Next(6);
                    if (what == 0) bank.Buy(a, request, item, random.Next(0, 4), o => { });
                    else if (what == 1) bank.List(a, request, item, random.Next(1, 3), random.Next(1, 500), random.Next(2) == 0 ? 0 : 600, 60, o => { });
                    else if (what == 2 && bank.Listings.Any()) bank.Bid(a, request, bank.Listings.ElementAt(random.Next(bank.Listings.Count())).Id, random.Next(1, 900), o => { });
                    else if (what == 3 && bank.Listings.Any()) bank.Cancel(a, request, bank.Listings.ElementAt(random.Next(bank.Listings.Count())).Id, o => { });
                    else if (what == 4) bank.Propose(a, b, new List<(string, int)> { (item, 1) }, new List<(string, int)> { ("credits", random.Next(1, 400)) }, out _);
                    else if (what == 5 && bank.Offers.Any()) bank.Accept(b, request, bank.Offers.First().Id, o => { });
                    time += random.Next(4);
                    if (i%10 == 0) bank.Tick();
                    if (i%100 == 0) Assert.IsNull(bank.Audit());
                }
                Assert.IsNull(bank.Audit());
                Assert.Greater(bank.Transactions, 300);
            }
        }
    }
}
