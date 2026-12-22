using System;
using System.Collections.Generic;
using System.Linq;

namespace Nexus.Net
{
    /// <summary>
    /// A group of people around one match after the other: lobby, countdown, match, result, reward, lobby. Fills empty seats with bots
    /// and turns what the match reports into messages.
    /// </summary>
    public sealed class Room : IWatch
    {
        const int Ring = 64;
        static readonly string[] BotNames = { "Alder", "Brindle", "Cobble", "Dorrit", "Ember", "Fennel", "Gimlet", "Hatch", "Inkwell", "Jetty", "Kettle", "Lantern", "Mortar", "Nettle" };
        public readonly string Code;
        public readonly bool Private;
        public int ModeIndex, RulesIndex, ArenaIndex, Seats;
        public bool Bots = true;
        public readonly List<Session> Members = new List<Session>();
        public Match Match { get; private set; }
        public ModeDef Mode => ModeDef.All[ModeIndex];
        public double StartAt { get; private set; } = -1;
        readonly Server server;
        readonly Frame[] frames = new Frame[Ring];
        readonly Frame empty = new Frame();
        Random random = new Random();
        string matchId;
        byte epoch;
        int captured, games;
        bool scoresChanged;

        public bool Playing => Match != null;
        public Session Host => Members.Count > 0 ? Members[0] : null;

        public Room(Server s, string code, bool secret, int mode, int rules, int arena)
        {
            server = s;
            Code = code;
            Private = secret;
            RulesIndex = rules;
            SetMode(mode, arena);
            for (int i = 0; i < Ring; i++) frames[i] = new Frame();
        }

        public void SetMode(int mode, int arena)
        {
            ModeIndex = mode;
            string id = Mode.Arenas[arena >= 0 && arena < Mode.Arenas.Length ? arena : random.Next(Mode.Arenas.Length)];
            ArenaIndex = Arenas.IndexOf(id);
            Seats = Mode.Seats;
        }

        public bool Open => Members.Count < Seats && (!Playing || Match.Board.Phase == Phase.Countdown || Match.Board.Phase == Phase.Live && Match.Board.EndTick-Match.Tick > 60*Tables.Rate && Mode.Teams != 1);

        // ---- members
        public void Enter(Session s)
        {
            Members.Add(s);
            s.Room = this;
            s.Actor = null;
            if (Playing && !Match.Finished) Seat(s);
            else if (!Private && StartAt < 0) StartAt = server.Now+server.Config.LobbySeconds;
            Tell();
            Roster();
            SendScores(s);
        }

        /// <summary>Takes the place of a bot in a running match.</summary>
        void Seat(Session s)
        {
            int team = -1;
            if (Mode.Teams == 2) team = Match.Count(0, true) <= Match.Count(1, true) ? 0 : 1;
            var bot = Match.Slots.FirstOrDefault(a => a != null && a.Bot && a.Kind == Kind.Person && (team < 0 || a.Team == team));
            if (bot != null) Match.Remove(bot);
            s.Actor = Match.Add(s.Account.Name, false, team);
            if (s.Actor == null) return;
            Dress(s);
            s.Actor.RespawnAt = Match.Tick+30;
        }

        static void Dress(Session s)
        {
            s.Actor.Owner = s;
            s.Actor.Paint = s.Account.Paint;
            s.Actor.Armor = s.Account.Armor;
        }

        public void Exit(Session s)
        {
            if (!Members.Remove(s)) return;
            if (s.Actor != null && Match != null)
            {
                int team = s.Actor.Team;
                Match.Remove(s.Actor);
                bool people = Members.Any(m => m.Actor != null);
                if (people && Bots && !Match.Finished && Match.Board.Phase != Phase.Result) Fill(team);
            }
            s.Actor = null;
            s.Room = null;
            if (Members.Count == 0)
            {
                Match = null;
                StartAt = -1;
                return;
            }
            Tell();
            Roster();
        }

        void Fill(int team)
        {
            var b = Match.Add(BotName(), true, Mode.Teams == 2 ? team : -1);
            if (b != null) b.RespawnAt = Match.Tick+60;
        }

        string BotName()
        {
            for (int i = 0; i < 40; i++)
            {
                string n = BotNames[random.Next(BotNames.Length)];
                if (Match.Slots.All(a => a == null || a.Name != n)) return n;
            }
            return "Spare";
        }

        // ---- flow
        public void Start()
        {
            if (Playing || Members.Count == 0) return;
            StartAt = -1;
            games++;
            epoch++;
            matchId = server.MatchId(Code, games);
            random = new Random(BitConverter.ToInt32(Crypt.Random(4), 0));
            Match = new Match(Mode, Tables.Rules[RulesIndex], Arenas.Get(ArenaIndex), random.Next(), this);
            if (server.Config.MatchSeconds > 0) Match.Seconds = server.Config.MatchSeconds;
            if (server.Config.Limit > 0) Match.Limit = server.Config.Limit;
            foreach (var f in frames) f.Clear();
            captured = 0;
            // Parties first and largest first, so that friends end up in the same team.
            foreach (var g in Members.GroupBy(m => (object)m.Party ?? m).OrderByDescending(g => g.Count()))
            {
                int team = Match.Count(0) <= Match.Count(1) ? 0 : 1;
                foreach (var s in g)
                {
                    int t = Mode.Teams == 2 && Match.Count(team) >= (Seats+1)/2 ? 1-team : team;
                    s.Actor = Match.Add(s.Account.Name, false, Mode.Teams == 2 ? t : -1);
                    s.Ack = 0;
                    Dress(s);
                }
            }
            if (Bots) while (Match.Count(-1) < Seats && Match.Add(BotName(), true) != null) { }
            Match.Begin((int)(server.Config.CountdownSeconds*Tables.Rate));
            Tell();
            Roster();
            foreach (var s in Members) SendScores(s);
            server.Log($"match {matchId} {Mode.Id} {Match.Rules.Id} {Match.Arena.Id} people {Members.Count}");
        }

        public void Step(double now)
        {
            if (!Playing)
            {
                if (Members.Count > 0 && StartAt >= 0 && (now >= StartAt || Members.Count >= Seats && StartAt-now > 2)) Start();
                return;
            }
            if (!Members.Any(m => m.Online) && !Match.Finished) Match.Abort();
            Match.Step();
            if (Match.Tick%2 == 0)
            {
                captured = Match.Tick;
                frames[captured/2%Ring].Capture(Match);
            }
            if (scoresChanged && Match.Tick%12 == 0)
            {
                scoresChanged = false;
                foreach (var s in Members) SendScores(s);
            }
            if (Match.Finished && Match.Tick >= Match.Board.EndTick) Close(now);
        }

        void Close(double now)
        {
            Match = null;
            epoch++;
            foreach (var s in Members.ToArray())
            {
                s.Actor = null;
                if (!s.Online) server.LeaveRoom(s);
            }
            if (!Private && Members.Count > 0) StartAt = now+server.Config.LobbySeconds;
            Tell();
        }

        // ---- input and snapshots
        internal void Input(Session s, int frameEpoch, int ack, in Cmd c)
        {
            if (frameEpoch != epoch || Match == null || s.Actor == null) return;
            if (ack > s.Ack && ack <= captured) s.Ack = ack;
            Match.Push(s.Actor, c);
        }

        internal bool Snapshot(Session s, BitWriter w)
        {
            if (Match == null || captured == 0 || !s.Online) return false;
            var now = frames[captured/2%Ring];
            var old = s.Ack > 0 && captured-s.Ack < Ring*2-4 && frames[s.Ack/2%Ring].Tick == s.Ack ? frames[s.Ack/2%Ring] : empty;
            w.Reset();
            w.Byte((int)Down.Snap);
            w.Byte(epoch);
            w.Int(now.Tick);
            w.Byte(old == empty ? 0 : (now.Tick-old.Tick)/2);
            var a = s.Actor;
            w.Bool(a != null);
            if (a != null)
            {
                w.UInt(a.LastSeq, 32);
                w.UInt((uint)Math.Max(0, Math.Min(1023, (int)MathF.Ceiling(a.Health))), 10);
                w.UInt((uint)Math.Max(0, Math.Min(1023, (int)a.Shield)), 10);
                w.UInt((uint)Math.Min(1023, Math.Max(0, a.RespawnAt-Match.Tick)), 10);
                Wiring.Write(w, a.Body);
            }
            now.Write(w, old);
            return true;
        }

        /// <summary>Everything a person needs who comes back in the middle.</summary>
        internal void Welcome(Session s)
        {
            if (s.Actor != null) Match.Resume(s.Actor, 0);
            Tell();
            Roster();
            SendScores(s);
        }

        // ---- messages
        public void Tell()
        {
            foreach (var s in Members) Tell(s);
        }

        void Tell(Session s)
        {
            var m = server.Msg(Down.Room);
            m.Text(Code);
            m.Bool(Private);
            m.Byte(ModeIndex);
            m.Byte(RulesIndex);
            m.Byte(ArenaIndex);
            m.Byte(Seats);
            m.Bool(Bots);
            m.Bool(Playing);
            m.Byte(epoch);
            m.Byte(s.Actor?.Id ?? 255);
            m.Bool(Host == s);
            m.UShort(StartAt < 0 ? 0 : (int)Math.Max(1, (StartAt-server.Now)*10));
            m.UShort(Match?.Limit ?? (server.Config.Limit > 0 ? server.Config.Limit : Mode.Limit));
            m.Byte(Members.Count);
            foreach (var p in Members)
            {
                m.Text(p.Account.Id);
                m.Text(p.Account.Name);
            }
            server.Send(s, m);
        }

        public void Roster()
        {
            if (Match == null) return;
            foreach (var s in Members)
            {
                var m = server.Msg(Down.Roster);
                m.Byte(Match.Slots.Count(a => a != null));
                foreach (var a in Match.Slots)
                {
                    if (a == null) continue;
                    m.Byte(a.Id);
                    m.Text(a.Name);
                    m.Bool(a.Bot);
                    m.Bool(a.Away);
                    m.Byte(a.Team);
                    m.Byte((int)a.Kind);
                    m.Text(a.Paint);
                    m.Text(a.Armor);
                    m.Text((a.Owner as Session)?.Account.Id ?? "");
                }
                server.Send(s, m);
            }
        }

        void SendScores(Session s)
        {
            if (Match == null) return;
            var m = server.Msg(Down.Scores);
            foreach (var a in Match.Slots)
            {
                if (a == null || a.Kind != Kind.Person) continue;
                m.Bool(true);
                m.Byte(a.Id);
                m.UShort(a.Kills);
                m.UShort(a.Deaths);
                m.UShort(a.Assists);
                m.UShort(a.Score);
            }
            m.Bool(false);
            server.Send(s, m);
        }

        // ---- reports of the match
        void IWatch.Spawned(Actor a)
        {
            if (a.Kind != Kind.Person) Roster();
        }

        void IWatch.Said(string text, string arg)
        {
            foreach (var s in Members)
            {
                var m = server.Msg(Down.Say);
                m.Text(text);
                m.Text(arg ?? "");
                server.Send(s, m);
            }
        }

        void IWatch.Hurt(Actor v, Actor by, float damage, bool head)
        {
            if (by?.Owner is Session a && a != v.Owner)
            {
                var m = server.Msg(Down.Hit);
                m.Byte(v.Id);
                m.UShort((int)MathF.Ceiling(damage));
                m.Bool(head);
                m.Bool(v.Health <= 0);
                server.Send(a, m);
            }
            if (!(v.Owner is Session b)) return;
            var h = server.Msg(Down.Hurt);
            h.Byte(by?.Id ?? 255);
            h.UShort((int)MathF.Ceiling(damage));
            server.Send(b, h);
        }

        void IWatch.Killed(Actor v, Actor by, int gun, bool head)
        {
            scoresChanged = true;
            foreach (var s in Members)
            {
                var m = server.Msg(Down.Kill);
                m.Byte(v.Id);
                m.Byte(by?.Id ?? 255);
                m.UInt((uint)(gun < 0 ? 14 : gun), 4);
                m.Bool(head);
                server.Send(s, m);
            }
        }

        void IWatch.Blast(V3 at, float radius)
        {
            foreach (var s in Members)
            {
                var m = server.Msg(Down.Blast);
                m.Float(at.X);
                m.Float(at.Y);
                m.Float(at.Z);
                m.Float(radius);
                server.Send(s, m);
            }
        }

        void IWatch.Ended()
        {
            Match.Board.EndTick = Match.Tick+(int)(server.Config.ResultSeconds*Tables.Rate);
            var pay = new Dictionary<Session, (int credits, int xp)>();
            foreach (var s in Members) if (s.Actor != null) pay[s] = Reward(s);
            foreach (var s in Members)
            {
                SendScores(s);
                var m = server.Msg(Down.Result);
                m.SInt(Match.Winner, 8);
                m.Bool(Match.Draw);
                m.Bool(s.Actor != null && Match.Won(s.Actor));
                pay.TryGetValue(s, out var p);
                m.UShort(p.credits);
                m.UShort(p.xp);
                m.Bool(server.Config.Rewards);
                m.Text(matchId);
                server.Send(s, m);
                server.Profile(s);
            }
            server.Log($"match {matchId} ended, winner {Match.Winner}{(Match.Draw ? " draw" : "")}, score {Match.Board.ScoreA}:{Match.Board.ScoreB}, shots {Match.ShotsFired} hits {Match.ShotsHit}, result {string.Join(" ", Match.Slots.Where(a => a != null && a.Kind == Kind.Person).Select(a => $"{a.Id}:{a.Kills}/{a.Deaths}/{a.Score}"))}");
        }

        (int, int) Reward(Session s)
        {
            var a = s.Actor;
            s.Account.Matches++;
            s.Account.Kills += a.Kills;
            s.Account.Deaths += a.Deaths;
            bool won = Match.Won(a);
            if (won) s.Account.Wins++;
            if (!server.Config.Rewards) return (0, 0);
            server.Bank.Save(s.Account);
            // Standing around earns nothing.
            int least = Math.Min(30, Match.Seconds/2)*Tables.Rate;
            if (a.Present < least || a.Busy*4 < a.Present) return (0, 0);
            int minutes = Math.Min(15, a.Present/(60*Tables.Rate)+1);
            int credits = minutes*15+Math.Min(100, a.Kills*4)+(won ? 60 : Match.Draw ? 25 : 0), xp = minutes*40+Math.Min(400, a.Kills*15+a.Assists*8)+(won ? 150 : 40);
            return (server.Bank.Reward(matchId, s.Account, credits, xp), xp);
        }
    }
}
