using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.IO;
using System.Linq;

namespace Nexus.Net
{
    /// <summary>One logged-in person. Outlives its connection for a while, so that a lost line can come back.</summary>
    public sealed class Session
    {
        public Link Link;
        public Account Account;
        public string Token;
        public Room Room;
        public Actor Actor;
        public Party Party;
        public double GoneSince = -1;
        public int Ack;
        internal Bucket Chat = new Bucket(.6, 5), Asks = new Bucket(6, 20), Eco = new Bucket(4, 12);
        internal readonly Queue<string> Said = new Queue<string>();
        internal bool Flagged;
        internal int QueueMode = -1, QueueRules;
        internal double QueuedAt;
        public bool Online => Link != null;
    }

    /// <summary>People who play together. The leader queues for all.</summary>
    public sealed class Party
    {
        public string Code;
        public readonly List<Session> Members = new List<Session>();
        public Session Leader => Members[0];
    }

    /// <summary>
    /// The dedicated server: connections, sessions, rooms, chat and economy. Has no thread of its own, whoever owns it calls Update.
    /// The rest of this class is in ServerPlay.cs, ServerSocial.cs and ServerEconomy.cs.
    /// </summary>
    public sealed partial class Server : IDisposable
    {
        public const double TickTime = 1.0/Tables.Rate;
        public readonly ServerConfig Config;
        public readonly Listener Net;
        public readonly Bank Bank;
        public readonly List<Room> Rooms = new List<Room>();
        public readonly Dictionary<string, Session> Sessions = new Dictionary<string, Session>();
        public Action<string> Log = s => { };
        public int Port => Net.Port;
        public int Ticks { get; private set; }
        public double Now { get; private set; }
        /// <summary>Duration of the latest ticks in milliseconds, a ring.</summary>
        public readonly double[] Durations = new double[4096];
        public long Late;
        readonly Dictionary<string, Session> tokens = new Dictionary<string, Session>();
        readonly Dictionary<string, Party> parties = new Dictionary<string, Party>();
        readonly ConcurrentQueue<Action> work = new ConcurrentQueue<Action>();
        readonly BitWriter w = new BitWriter(Link.LargestMessage);
        readonly BitWriter loose = new BitWriter(Link.Mtu);
        readonly System.Diagnostics.Stopwatch watch = new System.Diagnostics.Stopwatch();
        readonly string boot = Crypt.Code(6);
        double next = -1, second;

        public Server(ServerConfig c)
        {
            Config = c;
            Directory.CreateDirectory(c.Folder);
            var key = ServerKey.Load(Path.Combine(c.Folder, "server.key"), c.KeyBits);
            Net = new Listener(Wire.Listen(c.Port, c.Local), key, Tables.Version, Tables.Content) { MaxLinks = c.MaxPeople, MaxPerHost = c.MaxPerHost };
            Net.Loose = OnLoose;
            Net.Reliable = OnReliable;
            Net.Left = OnLeft;
            // Built now, so that the first match does not wait for it.
            for (int i = 0; i < Arenas.Count; i++) Arenas.Get(i);
            Bank = new Bank(Path.Combine(c.Folder, "ledger"));
            Bank.Log = s => Log(s);
        }

        // ---- time
        /// <summary>Runs all ticks that are due. Returns the seconds until the next one.</summary>
        public double Update(double now)
        {
            if (next < 0) next = now;
            int n = 0;
            while (now >= next)
            {
                if (++n > 10)
                {
                    // The computer was asleep or far too slow. Catching up would only make it worse.
                    Late += (long)((now-next)/TickTime);
                    next = now+TickTime;
                    break;
                }
                Step(now);
                next += TickTime;
            }
            return next-now;
        }

        void Step(double now)
        {
            watch.Restart();
            Now = now;
            Net.Receive(now);
            while (work.TryDequeue(out var a)) a();
            for (int i = Rooms.Count-1; i >= 0; i--) Rooms[i].Step(now);
            Ticks++;
            Bank.Journal.Pump();
            if (now-second >= 1)
            {
                second = now;
                Second(now);
            }
            if (Ticks%2 == 0) Send(now);
            Durations[Ticks%Durations.Length] = watch.Elapsed.TotalMilliseconds;
        }

        void Send(double now)
        {
            for (int i = 0; i < Net.Links.Count; i++)
            {
                var l = Net.Links[i];
                var s = l.Tag as Session;
                bool snap = s?.Room != null && s.Room.Snapshot(s, loose);
                Net.Flush(l, now, snap ? loose : null);
            }
        }

        void Second(double now)
        {
            Bank.Tick();
            Matchmake(now);
            foreach (var s in Sessions.Values.Where(s => s.GoneSince >= 0 && now-s.GoneSince > Config.GraceSeconds).ToList()) End(s);
            foreach (var l in Net.Links) if (l.Tag == null && now-l.Opened > 5) l.Close("no login");
            for (int i = Rooms.Count-1; i >= 0; i--) if (Rooms[i].Members.Count == 0) Rooms.RemoveAt(i);
        }

        /// <summary>Run something between two ticks. The only call that is allowed from other threads.</summary>
        public void Post(Action a) => work.Enqueue(a);

        // ---- messages
        internal BitWriter Msg(Down type)
        {
            w.Reset();
            w.Byte((int)type);
            return w;
        }

        internal void Send(Session s, BitWriter m)
        {
            if (s?.Link != null) s.Link.Reliable(m);
        }

        internal void Note(Session s, string text, string arg = "")
        {
            var m = Msg(Down.Note);
            m.Text(text);
            m.Text(arg);
            Send(s, m);
        }

        void OnLoose(Link l, BitReader r)
        {
            int type = r.Byte();
            if (type == Listener.ByeType) l.Close("left");
            else if (type == (int)Up.Input && l.Tag is Session s) Input(s, r);
            else Strange(l, type);
        }

        void Strange(Link l, int type)
        {
            l.Faults += 4;
            if (l.Tag is Session s && !s.Flagged)
            {
                s.Flagged = true;
                Bank.Anomaly("unknown message", s.Account.Id, "type "+type);
            }
        }

        void OnReliable(Link l, BitReader r)
        {
            var type = (Up)r.Byte();
            if (type == Up.Login)
            {
                Login(l, r);
                return;
            }
            if (!(l.Tag is Session s)) return;
            switch (type)
            {
                case Up.Look: SetLook(s, r); break;
                case Up.Rename: Rename(s, r); break;
                case Up.Queue: Enqueue(s, r); break;
                case Up.Unqueue: Dequeue(s); break;
                case Up.Create: Create(s, r); break;
                case Up.Join: Join(s, r); break;
                case Up.Leave: LeaveRoom(s); break;
                case Up.Ready: break;
                case Up.Begin: Begin(s); break;
                case Up.PartyNew: PartyNew(s); break;
                case Up.PartyJoin: PartyJoin(s, r.Text()); break;
                case Up.PartyLeave: PartyLeave(s); break;
                case Up.Chat: Chat(s, r); break;
                case Up.Mute: Mute(s, r); break;
                case Up.Report: Report(s, r); break;
                case Up.Friend: Friend(s, r); break;
                case Up.Eco: Economy(s, r); break;
                case Up.Ask: Ask(s, r); break;
                case Up.Forget: Forget(s); break;
                default: Strange(l, (int)type); break;
            }
        }

        // ---- login
        void Login(Link l, BitReader r)
        {
            if (l.Tag != null) return;
            var by = (LoginBy)r.Byte();
            string a = r.Text(), b = r.Text();
            if (r.Bad) return;
            string secret = "";
            Account who;
            if (by == LoginBy.Session)
            {
                if (tokens.TryGetValue(b, out var old))
                {
                    Attach(old, l, "");
                    return;
                }
                Deny(l, "session is over");
                return;
            }
            if (by == LoginBy.New) who = Bank.Create(a, out secret);
            else who = Bank.Login(a, b);
            if (who == null || who.Banned)
            {
                Deny(l, who == null ? "unknown account" : "account is blocked");
                return;
            }
            if (!Sessions.TryGetValue(who.Id, out var s))
            {
                s = new Session { Account = who, Token = Crypt.Hex(Crypt.Random(16)) };
                Sessions[who.Id] = s;
                tokens[s.Token] = s;
            }
            Attach(s, l, secret);
        }

        void Deny(Link l, string why)
        {
            var m = Msg(Down.Denied);
            m.Text(why);
            l.Reliable(m);
            l.Faults += 5;
        }

        void Attach(Session s, Link l, string secret)
        {
            if (s.Link != null && s.Link != l)
            {
                s.Link.Tag = null;
                s.Link.Close("logged in somewhere else");
            }
            s.Link = l;
            l.Tag = s;
            s.GoneSince = -1;
            s.Ack = 0;
            var m = Msg(Down.Welcome);
            m.Text(s.Account.Id);
            m.Text(s.Account.Name);
            m.Text(secret);
            m.Text(s.Token);
            m.Text(Config.Name);
            m.Long(s.Account.LastRequest);
            m.Bool(Config.Rewards);
            Send(s, m);
            Profile(s);
            if (s.Party != null) Tell(s.Party);
            s.Room?.Welcome(s);
            Log($"{s.Account.Tagged} is here");
        }

        void OnLeft(Link l, string why)
        {
            if (!(l.Tag is Session s) || s.Link != l) return;
            s.Link = null;
            s.GoneSince = Now;
            if (s.Actor != null) s.Actor.Away = true;
            Log($"{s.Account.Tagged} is gone ({why})");
            if (why == "left") End(s);
            else if (s.Room != null) s.Room.Roster();
        }

        /// <summary>The person does not come back.</summary>
        void End(Session s)
        {
            Dequeue(s);
            LeaveRoom(s);
            PartyLeave(s);
            Sessions.Remove(s.Account.Id);
            tokens.Remove(s.Token);
            Bank.Save(s.Account);
        }

        internal void Profile(Session s)
        {
            var a = s.Account;
            var m = Msg(Down.Profile);
            m.Text(a.Name);
            m.Long(Bank.Balance(a.Id, Bank.Credits));
            m.Long(Bank.Balance(a.Id, Bank.Xp));
            m.UShort(Bank.Level(a));
            m.Int(a.Matches);
            m.Int(a.Wins);
            m.Int(a.Kills);
            m.Int(a.Deaths);
            m.Text(a.Paint);
            m.Text(a.Armor);
            var items = Bank.Holdings(a.Id).Where(e => Catalog.Get(e.Key) != null).ToList();
            m.UShort(items.Count);
            foreach (var e in items)
            {
                m.Text(e.Key);
                m.Int((int)e.Value);
            }
            Send(s, m);
        }

        // ---- admin
        /// <summary>One line from the console. Must run on the server's thread.</summary>
        public string Admin(string line)
        {
            var f = (line ?? "").Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries);
            if (f.Length == 0) return "";
            Account who = f.Length > 1 ? Bank.Find(f[1]) : null;
            switch (f[0])
            {
                case "status": return Status();
                case "audit": return Bank.Audit() ?? "ledger is balanced";
                case "people": return string.Join("\n", Sessions.Values.Select(s => $"{s.Account.Id} {s.Account.Tagged} {(s.Online ? "online" : "away")} {s.Room?.Code}"));
                case "grant": return f.Length == 4 && int.TryParse(f[3], out int n) ? Bank.Grant(f[1], f[2], n).Text : "grant <account> <item|credits> <count>";
                case "kick":
                    if (who == null || !Sessions.TryGetValue(who.Id, out var k)) return "not here";
                    k.Link?.Close("removed by the administrator");
                    return "removed";
                case "mute":
                    if (who == null) return "unknown account";
                    who.MutedUntil = Bank.Now+(f.Length > 2 && int.TryParse(f[2], out int min) ? min : 60)*60;
                    Bank.Save(who);
                    return "muted";
                case "ban":
                case "unban":
                    if (who == null) return "unknown account";
                    who.Banned = f[0] == "ban";
                    Bank.Save(who);
                    if (who.Banned && Sessions.TryGetValue(who.Id, out var b)) b.Link?.Close("account is blocked");
                    return who.Banned ? "blocked" : "allowed again";
                default: return "status | people | audit | grant | kick | mute | ban | unban | quit";
            }
        }

        public string Status()
        {
            var d = Durations.Where(x => x > 0).OrderBy(x => x).ToArray();
            double P(double q) => d.Length == 0 ? 0 : d[Math.Min(d.Length-1, (int)(d.Length*q))];
            long up = Net.Links.Sum(l => l.BytesIn), down = Net.Links.Sum(l => l.BytesOut);
            var c = System.Globalization.CultureInfo.InvariantCulture;
            return string.Format(c, "people {0} rooms {1} ticks {2} late {3} tick ms p50 {4:0.000} p95 {5:0.000} p99 {6:0.000} max {7:0.000} bytes in {8} out {9} forged {10} malformed {11} throttled {12} refused {13} anomalies {14} transactions {15} sync ms max {16:0.0} memory MB {17}",
                Sessions.Values.Count(s => s.Online), Rooms.Count, Ticks, Late, P(.5), P(.95), P(.99), d.LastOrDefault(), up, down, Net.Forged, Net.Malformed, Net.Throttled, Net.Refused, Bank.Anomalies, Bank.Transactions, Bank.Journal.Slowest, GC.GetTotalMemory(false)/1048576);
        }

        public void Dispose()
        {
            foreach (var l in Net.Links) l.Close("server is closing");
            Net.Closing = true;
            Net.Receive(Now);
            foreach (var s in Sessions.Values) Bank.Save(s.Account);
            Bank.Dispose();
            Net.Dispose();
        }
    }

    /// <summary>Runs a server on its own thread, for playing on one computer or in the local network.</summary>
    public sealed class ServerThread : IDisposable
    {
        public Server Server { get; private set; }
        public string Error { get; private set; }
        public bool Ready { get; private set; }
        readonly System.Threading.Thread thread;
        volatile bool stop;

        public ServerThread(ServerConfig c, Action<string> log = null)
        {
            thread = new System.Threading.Thread(() => Work(c, log)) { IsBackground = true, Name = "nexus server" };
            thread.Start();
        }

        void Work(ServerConfig c, Action<string> log)
        {
            try
            {
                Server = new Server(c);
                if (log != null) Server.Log = log;
                Ready = true;
                var clock = System.Diagnostics.Stopwatch.StartNew();
                while (!stop)
                {
                    double wait = Server.Update(clock.Elapsed.TotalSeconds);
                    if (wait > .001) System.Threading.Thread.Sleep(Math.Max(1, (int)(wait*1000)));
                }
            }
            catch (Exception e)
            {
                Error = e.Message;
                log?.Invoke("server stopped: "+e);
            }
            finally
            {
                Ready = false;
                Server?.Dispose();
            }
        }

        public void Dispose()
        {
            stop = true;
            thread.Join(5000);
        }
    }
}
