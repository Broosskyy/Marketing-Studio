using System;
using System.Collections.Generic;
using System.Linq;

namespace Nexus.Net
{
    /// <summary>A real network client that is steered by the bot brain instead of a person.</summary>
    sealed class Player
    {
        public readonly Client Net;
        public readonly List<string> Results = new List<string>();
        public readonly List<string> Notes = new List<string>();
        public readonly List<Event> Answers = new List<Event>();
        public readonly List<string> Talk = new List<string>();
        public int Payout, Shots, Hits;
        /// <summary>Replaces the brain, for tests.</summary>
        public Func<Cmd, Cmd> Twist;
        public bool Idle;
        readonly Seen[] seen = new Seen[Match.Max];
        readonly Random random;
        Brain brain;
        Arena arena;
        bool alive;

        public Player(ClientConfig c, int seed)
        {
            random = new Random(seed);
            Net = new Client(c) { Input = Think };
            Net.Acted = (d, i) =>
            {
                if (d.Fired) Shots++;
            };
        }

        Cmd Think()
        {
            var c = Idle ? new Cmd { Slot = Net.Me.Slot, Yaw = Net.Me.Yaw } : Play();
            return Twist == null ? c : Twist(c);
        }

        Cmd Play()
        {
            if (arena != Net.Arena || brain == null)
            {
                arena = Net.Arena;
                brain = new Brain(arena, new Finder(arena.Nav), random.Next(), .6f);
            }
            if (Net.Alive && !alive) brain.Reset(Net.Me.Yaw*(2*MathF.PI/65536));
            alive = Net.Alive;
            int n = 0;
            for (int i = 0; i < Match.Max; i++)
            {
                if (i == Net.Room.You || Net.Mates[i] == null || !Net.Sample(i, out Ent e, out V3 p, out _, out _, out _)) continue;
                seen[n++] = new Seen { Id = i, Alive = e.Has(Look.Alive), Team = Net.Mates[i].Team, Pos = p, Height = Tables.Kinds[(int)Net.Mates[i].Kind].Height };
            }
            byte team = Net.Self?.Team ?? 0;
            V3 goal = default;
            bool zone = Net.Mode.Id == "dom" && Match.ZoneFor(arena, Net.Board, team, Net.Room.You, Net.Me.Pos, out goal);
            return brain.Think(Net.Me, Net.Room.You, team, Net.Mode.Teams != 0, Tables.Kinds[0], seen, n, zone, goal);
        }

        public void Update(double now)
        {
            Net.Update(now);
            foreach (var e in Net.Events)
            {
                if (e.Type == Down.Result) Result(e);
                else if (e.Type == Down.EcoResult) Answers.Add(e);
                else if (e.Type == Down.Hit) Hits++;
                else if (e.Type == Down.Chat) Talk.Add(e.Text);
                else if (e.Type == Down.Note) Notes.Add(string.Format(e.Text, e.Arg));
            }
            Net.Events.Clear();
        }

        void Result(Event e)
        {
            Payout += e.N;
            string table = string.Join(" ", Net.Mates.Where(m => m != null && m.Kind == Kind.Person).Select(m => $"{m.Slot}:{m.Kills}/{m.Deaths}/{m.Score}"));
            Results.Add($"{e.Text}|{e.A}|{(e.Flag ? "draw" : "decided")}|{Net.Board.ScoreA}:{Net.Board.ScoreB}|{table}");
        }

        public static double Percentile(List<float> l, double q)
        {
            if (l.Count == 0) return 0;
            var s = l.OrderBy(x => x).ToArray();
            return s[Math.Min(s.Length-1, (int)(s.Length*q))];
        }

        public Json Report(double seconds)
        {
            var c = Net;
            var j = new Json().Add("line", c.Line.ToString()).Add("error", c.Error ?? "").Add("account", c.AccountId ?? "").Add("results", Results).Add("notes", Notes).Add("payout", Payout).Add("credits", c.Credits);
            j.Add("snapshots", c.Snapshots).Add("broken", c.Broken).Add("compared", c.Compared).Add("corrections", c.Corrections).Add("reconnects", c.Reconnects).Add("shots", Shots).Add("hits", Hits);
            j.Add("error_mean", c.Compared > 0 ? c.ErrorSum/c.Compared : 0).Add("error_p95", Percentile(c.Errors, .95)).Add("error_p99", Percentile(c.Errors, .99)).Add("error_max", c.ErrorMax);
            if (c.Link != null)
                j.Add("rtt_ms", c.Link.Rtt*1000).Add("loss", c.Link.LossIn).Add("kbit_in", c.Link.BytesIn*8/1000.0/seconds).Add("kbit_out", c.Link.BytesOut*8/1000.0/seconds).Add("delay_ms", c.Delay*1000).Add("snap_bytes", c.Snapshots > 0 ? c.SnapshotBytes/(double)c.Snapshots : 0);
            return j;
        }
    }
}
