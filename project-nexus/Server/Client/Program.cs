using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Threading;

namespace Nexus.Net
{
    /// <summary>
    /// Headless client for tests and load. Every scenario prints one line of JSON at the end, which Server/test.py checks.
    /// </summary>
    static partial class Program
    {
        static readonly Dictionary<string, string> given = new Dictionary<string, string>();
        static readonly Stopwatch watch = Stopwatch.StartNew();
        static double Now => watch.Elapsed.TotalSeconds;

        static string Get(string k, string other) => given.TryGetValue(k, out var v) ? v : other;
        static double Get(string k, double other) => given.TryGetValue(k, out var v) ? double.Parse(v, CultureInfo.InvariantCulture) : other;

        static int Main(string[] args)
        {
            CultureInfo.DefaultThreadCurrentCulture = CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
            for (int i = 0; i+1 < args.Length; i += 2) given[args[i].TrimStart('-')] = args[i+1];
            switch (Get("scenario", "play"))
            {
                case "play": return Play();
                case "load": return Load();
                case "cheat": return Cheat();
                case "eco": return Economy();
                case "crash": return Crash();
                case "verify": return Verify();
                case "social": return Social();
                case "rules": return Rules();
                default: return 2;
            }
        }

        static ClientConfig Config(string name, int seed)
        {
            double lag = Get("lag", 0.0), jitter = Get("jitter", 0.0), loss = Get("loss", 0.0);
            var c = new ClientConfig { Host = Get("host", "127.0.0.1"), Port = (int)Get("port", 27960), Name = name };
            // Half of the round trip in each direction.
            if (lag > 0 || jitter > 0 || loss > 0) c.Shim = new Shim(seed, lag/2000, jitter/2000, loss/100, 0);
            return c;
        }

        static void Pump(double seconds, Func<bool> done, params Player[] all)
        {
            double end = Now+seconds;
            while (Now < end && !done())
            {
                foreach (var p in all) p.Update(Now);
                Thread.Sleep(1);
            }
        }

        static Player Enter(string name, int seed)
        {
            var p = new Player(Config(name, seed), seed);
            p.Net.Connect(Now);
            Pump(10, () => p.Net.Line == Line.Online && p.Net.Name != null || p.Net.Line == Line.Failed, p);
            return p;
        }

        static void Say(string s) => Console.WriteLine(s);

        // ---- matches
        /// <summary>Joins like a person would and plays a number of complete matches.</summary>
        static int Play()
        {
            int matches = (int)Get("matches", 1), mode = ModeDef.IndexOf(Get("mode", "tdm")), rules = Get("rules", "hero") == "tactical" ? 1 : 0;
            double cut = Get("cut", 0.0), limit = Get("limit", 90.0);
            var p = Enter(Get("name", "Tester"), (int)Get("seed", 1));
            var c = p.Net;
            if (c.Line != Line.Online)
            {
                Say(p.Report(1).ToString());
                return 1;
            }
            double start = Now;
            string join = Get("join", "");
            if (join != "") c.Join(join);
            else if (Get("create", "") != "")
            {
                c.Create(mode, rules, -1, Get("bots", "yes") == "yes");
                int people = (int)Get("people", 2);
                Pump(20, () => c.Room != null, p);
                Say("room "+c.Room?.Code);
                Pump(20, () => c.Room.Members.Count >= people, p);
                c.Begin();
            }
            else c.Quick(mode, rules);
            double played = 0, last = Now;
            bool lost = false, began = false;
            Pump(limit, () =>
            {
                if (c.Playing && c.Board.Phase == Phase.Live) played += Now-last;
                last = Now;
                if (c.Playing && !began)
                {
                    began = true;
                    Say($"playing {c.Mode.Id} {c.Arena.Id} as {c.Room.You}");
                }
                if (cut > 0 && !lost && played > cut)
                {
                    lost = true;
                    c.Cut(Now);
                }
                return p.Results.Count >= matches || c.Line == Line.Failed;
            }, p);
            // Stay until the lobby is back, which is the last step of the flow.
            Pump(12, () => c.Room != null && !c.Room.Playing || c.Line != Line.Online, p);
            bool back = c.Room != null && !c.Room.Playing;
            double seconds = Now-start;
            Say(p.Report(seconds).Add("back_in_lobby", back).Add("arena", c.Arena?.Id ?? "").Add("mode", c.Mode?.Id ?? "").Add("seconds", seconds).ToString());
            c.Quit(Now);
            return p.Results.Count >= matches && back ? 0 : 1;
        }

        // ---- load
        /// <summary>Many clients in one process, each with its own socket.</summary>
        static int Load()
        {
            int count = (int)Get("count", 16);
            double seconds = Get("seconds", 30.0);
            string[] modes = Get("mode", "tdm").Split(',');
            var all = Enumerable.Range(0, count).Select(i => new Player(Config("Load"+i, 100+i), 100+i)).ToArray();
            for (int i = 0; i < count; i++)
            {
                all[i].Net.Connect(Now);
                Pump(.02, () => false, all.Take(i+1).ToArray());
            }
            Pump(10, () => all.All(p => p.Net.Line == Line.Online), all);
            int online = all.Count(p => p.Net.Line == Line.Online);
            for (int i = 0; i < count; i++) all[i].Net.Quick(ModeDef.IndexOf(modes[i%modes.Length]), 0);
            Pump(20, () => all.All(p => p.Net.Playing && p.Net.Board.Phase == Phase.Live), all);
            Say("measuring");
            long down = all.Sum(p => p.Net.Link?.BytesIn ?? 0), up = all.Sum(p => p.Net.Link?.BytesOut ?? 0);
            var worst = all.Select(p => p.Net.Link?.BytesIn ?? 0).ToArray();
            double t = Now;
            Pump(seconds, () => false, all);
            double s = Now-t;
            int still = all.Count(p => p.Net.Line == Line.Online && p.Net.Playing);
            double each(long bytes) => bytes*8/1000.0/s/count;
            double max = all.Select((p, i) => ((p.Net.Link?.BytesIn ?? 0)-worst[i])*8/1000.0/s).Max();
            var errors = all.SelectMany(p => p.Net.Errors).ToList();
            Say(new Json().Add("count", count).Add("online", online).Add("playing", still).Add("seconds", s).Add("kbit_down_mean", each(all.Sum(p => p.Net.Link?.BytesIn ?? 0)-down)).Add("kbit_down_max", max).Add("kbit_up_mean", each(all.Sum(p => p.Net.Link?.BytesOut ?? 0)-up)).Add("error_p99", Player.Percentile(errors, .99)).Add("error_max", errors.Count > 0 ? errors.Max() : 0).ToString());
            foreach (var p in all) p.Net.Quit(Now);
            return still == count ? 0 : 1;
        }

        // ---- rules without a network, faster than real time
        sealed class Silent : IWatch
        {
            public int Kills;
            public void Killed(Actor v, Actor by, int gun, bool head) => Kills++;
            public void Hurt(Actor v, Actor by, float d, bool head) { }
            public void Blast(V3 at, float r) { }
            public void Spawned(Actor a) { }
            public void Ended() { }
            public void Said(string t, string a) { }
        }

        static int Rules()
        {
            bool good = true;
            foreach (var mode in ModeDef.All)
                foreach (var rules in Tables.Rules)
                    foreach (var id in mode.Arenas)
                    {
                        var watch = new Silent();
                        var m = new Match(mode, rules, Arenas.Get(Arenas.IndexOf(id)), (int)Get("seed", 1), watch);
                        while (m.Count(-1) < mode.Seats) m.Add("Bot", true);
                        m.Begin(60);
                        var t = Stopwatch.StartNew();
                        long before = GC.GetAllocatedBytesForCurrentThread();
                        while (!m.Finished && m.Tick < 100000) m.Step();
                        long made = GC.GetAllocatedBytesForCurrentThread()-before;
                        good &= m.Finished && watch.Kills > 0;
                        Say($"{mode.Id} {rules.Id} {id}: {m.Tick/60} s, winner {m.Winner}{(m.Draw ? " draw" : "")}, {m.Board.ScoreA}:{m.Board.ScoreB}, wave {m.Board.Wave}, kills {watch.Kills}, shots {m.ShotsFired}, hits {m.ShotsHit}, {t.Elapsed.TotalMilliseconds*1000/m.Tick:0.0} us per tick, {made/(double)m.Tick:0.0} bytes per tick");
                    }
            return good ? 0 : 1;
        }
    }
}
