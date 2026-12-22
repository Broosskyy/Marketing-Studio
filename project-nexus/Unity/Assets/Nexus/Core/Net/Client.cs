using System;
using System.Collections.Generic;

namespace Nexus.Net
{
    public enum LineState { Offline, Connecting, Online, Reconnecting, Failed }

    public sealed class ClientConfig
    {
        public string Host = "127.0.0.1", Name = "Courier", AccountId, Secret, KnownKey;
        public int Port = 27960;
        public Shim Shim;
    }

    public sealed class Mate
    {
        public int Slot;
        public string Name, Paint, Armor, Account;
        public bool Bot, Away;
        public byte Team;
        public Kind Kind;
        public int Kills, Deaths, Assists, Score;
    }

    /// <summary>What happened, in the order it arrived. The interface empties the list.</summary>
    public struct Event
    {
        public Down Type;
        public int A, B, N;
        public bool Flag, Flag2;
        public string Text, Arg;
        public V3 At;
        public float R;
    }

    public sealed class RoomInfo
    {
        public string Code;
        public bool Private, Bots, Playing, Host;
        public int Mode, Rules, Arena, Seats, You, Limit;
        public byte Epoch;
        public double StartsAt;
        public readonly List<(string id, string name)> Members = new List<(string, string)>();
    }

    public sealed class Auction
    {
        public string Id, Seller, Asset;
        public bool Mine, Leading;
        public int Count, Bid, Next, Buyout, Seconds;
    }

    public sealed class OfferInfo
    {
        public string Id, Other;
        public bool Mine;
        public readonly List<(string asset, int n)> Give = new List<(string, int)>(), Want = new List<(string, int)>();
    }

    public sealed class FriendInfo
    {
        public string Id, Name;
        public bool Asks, Online;
    }

    /// <summary>
    /// The network half of the game client, without any engine type: connection with reconnect, prediction of the own body, interpolation
    /// of the others, and a copy of everything the server told. The Unity client and the automatic test clients both use it.
    /// </summary>
    public sealed partial class Client : IDisposable
    {
        const int Kept = 64, Memory = 256;
        public readonly ClientConfig Config;
        public LineState Line { get; private set; } = LineState.Offline;
        public string Error { get; private set; }
        public Link Link => dialer?.Link;
        public string Fingerprint { get; private set; }
        // account
        public string AccountId { get; private set; }
        public string Name { get; private set; }
        public string ServerName { get; private set; }
        /// <summary>Set once after a new account was made. Must be stored, the server does not know it.</summary>
        public string NewSecret { get; private set; }
        public bool Counts { get; private set; }
        public long Credits, Xp;
        public int Level = 1, Matches, Wins, Kills, Deaths;
        public string Paint = "paint_courier", Armor = "halcyon";
        public readonly Dictionary<string, int> Items = new Dictionary<string, int>();
        // room
        public RoomInfo Room { get; private set; }
        public bool Queued { get; private set; }
        public readonly Mate[] Mates = new Mate[Match.Max];
        public string PartyCode { get; private set; } = "";
        public readonly List<(string id, string name, bool leader)> Party = new List<(string, string, bool)>();
        public readonly List<FriendInfo> Friends = new List<FriendInfo>();
        public readonly List<Auction> Auctions = new List<Auction>();
        public readonly List<OfferInfo> Offers = new List<OfferInfo>();
        public readonly List<Event> Events = new List<Event>();
        // match
        public Board Board;
        public Pawn Me;
        public bool HasBody { get; private set; }
        public bool Alive { get; private set; }
        public int Health, Shield, RespawnTicks;
        public int ServerTick { get; private set; }
        /// <summary>The moment of the others that is shown, in server ticks.</summary>
        public float RenderTick { get; private set; }
        /// <summary>Difference between shown and computed position after a correction. Fades within a moment.</summary>
        public V3 Smooth;
        /// <summary>Position before the latest tick and how far the next one has come, for screens faster than the tick rate.</summary>
        public V3 Previous;
        public float Fraction { get; private set; }
        /// <summary>Asked once per tick for the input. Sequence and view time are filled in here.</summary>
        public Func<Cmd> Input;
        /// <summary>Told about shots, jumps and so on of the own body, exactly once each.</summary>
        public Action<Deed, Cmd> Acted;
        /// <summary>Only for tests of the server: this many inputs more per tick than allowed.</summary>
        public int Rush;
        // measurements
        public long Corrections, Compared, Snapshots, SnapshotBytes, Broken;
        public double ErrorSum, ErrorMax;
        public readonly List<float> Errors = new List<float>();
        public int Reconnects;
        Dialer dialer;
        string session = "";
        readonly Frame[] frames = new Frame[Kept];
        readonly Frame blank = new Frame();
        readonly Cmd[] sent = new Cmd[Memory];
        readonly Pawn[] after = new Pawn[Memory];
        readonly BitWriter w = new BitWriter(16*1024), loose = new BitWriter(Link.Mtu);
        uint seq, first;
        int newest, ticks;
        double next = -1, offset, jitter, retryAt, lostAt, delay = 6;
        bool timed;
        Frame a, b;
        float mix;

        public Arena Arena => Room == null ? null : Arenas.Get(Room.Arena);
        public ModeDef Mode => Room == null ? null : ModeDef.All[Room.Mode];
        public RuleSet Rules => Tables.Rules[Room?.Rules ?? 0];
        public Mate Self => Room != null && Room.You < Match.Max ? Mates[Room.You] : null;
        public bool Playing => Room != null && Room.Playing && HasBody;
        public double Ping => Link?.Rtt ?? 0;
        public float SecondsLeft => Math.Max(0, (Board.EndTick-ServerTick)/(float)Tables.Rate);
        public double Jitter => jitter/Tables.Rate;
        public double Delay => delay/Tables.Rate;

        public Client(ClientConfig c)
        {
            Config = c;
            Fingerprint = c.KnownKey;
            for (int i = 0; i < Kept; i++) frames[i] = new Frame();
        }

        // ---- connection
        public void Connect(double now)
        {
            Line = LineState.Connecting;
            Error = null;
            Dial(now);
        }

        void Dial(double now)
        {
            dialer?.Dispose();
            dialer = null;
            try
            {
                dialer = new Dialer(Config.Host, Config.Port, Tables.Version, Tables.Content, Fingerprint, OnLoose, OnReliable) { Shim = Config.Shim };
            }
            catch (System.Net.Sockets.SocketException e)
            {
                Fail("cannot reach the server: "+e.SocketErrorCode, now);
            }
        }

        void Fail(string why, double now)
        {
            if (Line == LineState.Online || Line == LineState.Reconnecting)
            {
                bool final = why == "left" || why == "logged in somewhere else" || why == "account deleted" || why.StartsWith("removed") || why == "account is blocked" || why == "malformed data" || why == "session is over" || why == "server is closing";
                if (Line == LineState.Online) lostAt = now;
                if (!final && (session != "" || Config.Secret != null) && now-lostAt < 40)
                {
                    Line = LineState.Reconnecting;
                    retryAt = now+.5;
                    HasBody = false;
                    return;
                }
            }
            Error = why;
            Line = LineState.Failed;
            HasBody = false;
        }

        /// <summary>Drop the connection without a word, as a broken line would. For tests.</summary>
        public void Cut(double now)
        {
            dialer?.Dispose();
            dialer = null;
            Fail("line cut", now);
        }

        public void Quit(double now)
        {
            dialer?.Quit(now);
            Line = LineState.Offline;
            HasBody = false;
        }

        void Login()
        {
            w.Reset();
            w.Byte((int)Up.Login);
            LoginBy by = session != "" ? LoginBy.Session : Config.Secret != null ? LoginBy.Secret : LoginBy.New;
            w.Byte((int)by);
            w.Text(by == LoginBy.New ? Config.Name : by == LoginBy.Secret ? Config.AccountId : "");
            w.Text(by == LoginBy.New ? "" : by == LoginBy.Secret ? Config.Secret : session);
            Link.Reliable(w);
        }

        public void Update(double now)
        {
            if (Line == LineState.Offline || Line == LineState.Failed) return;
            if (Line == LineState.Reconnecting && dialer == null)
            {
                if (now < retryAt) return;
                Dial(now);
                if (dialer == null) return;
            }
            clock = now;
            bool open = dialer.State == DialState.Open;
            dialer.Update(now);
            if (dialer.State == DialState.Failed)
            {
                string why = dialer.Error;
                dialer.Dispose();
                dialer = null;
                Fail(why, now);
                return;
            }
            if (!open && dialer.State == DialState.Open)
            {
                Fingerprint = dialer.Fingerprint;
                Login();
                timed = false;
            }
            Reveal();
            View(now);
            Tick(now);
        }

        double clock, viewed;

        // ---- fixed ticks
        void Tick(double now)
        {
            if (next < 0 || now-next > .5) next = now;
            bool any = false;
            while (now >= next)
            {
                next += Server.TickTime;
                ticks++;
                for (int i = 0; i <= Rush; i++) Predict();
                if (ticks%2 == 0)
                {
                    dialer.Flush(now, Pack());
                    any = true;
                }
            }
            if (!any) dialer.Flush(now);
            Fraction = (float)Math.Max(0, Math.Min(1, 1-(next-now)/Server.TickTime));
        }

        void Predict()
        {
            if (!Playing || Input == null) return;
            var c = Input();
            c.Seq = ++seq;
            c.View = (int)(RenderTick*16);
            if (Board.Phase == Phase.Countdown || Board.Phase == Phase.Result)
            {
                c.X = c.Z = 0;
                c.Keys = Keys.None;
            }
            sent[seq%Memory] = c;
            Previous = Me.Pos;
            if (Alive)
            {
                var d = new Deed();
                Mover.Step(ref Me, c, Arena, Rules, Tables.Kinds[0], ref d);
                Acted?.Invoke(d, c);
            }
            after[seq%Memory] = Me;
        }

        BitWriter Pack()
        {
            if (!Playing || seq < first) return null;
            int n = (int)Math.Min(Math.Min(8, 6+Rush*4), seq-first+1);
            loose.Reset();
            loose.Byte((int)Up.Input);
            loose.Byte(Room.Epoch);
            loose.Int(newest);
            loose.UInt((uint)n, 4);
            for (int i = 0; i < n; i++) Wiring.Write(loose, sent[(seq-(uint)i)%Memory], i > 0 ? sent[(seq-(uint)i+1)%Memory] : default, i == 0);
            return loose;
        }

        // ---- snapshots
        void OnLoose(BitReader r)
        {
            int type = r.Byte();
            if (type == Listener.ByeType)
            {
                Link?.Close(r.Text());
                return;
            }
            if (type != (int)Down.Snap || Room == null) return;
            int size = r.Left/8+1;
            byte epoch = (byte)r.Byte();
            int tick = r.Int(), back = r.Byte();
            if (epoch != Room.Epoch || tick <= newest-Kept || tick <= 0) return;
            var old = blank;
            if (back > 0)
            {
                old = frames[(tick/2-back+Kept)%Kept];
                if (old.Tick != tick-back*2)
                {
                    Broken++;
                    return;
                }
            }
            bool body = r.Bool();
            uint done = 0;
            int health = 0, shield = 0, wait = 0;
            Pawn state = default;
            if (body)
            {
                done = r.UInt(32);
                health = (int)r.UInt(10);
                shield = (int)r.UInt(10);
                wait = (int)r.UInt(10);
                state = Wiring.ReadPawn(r);
            }
            var f = tick > newest ? frames[tick/2%Kept] : spare;
            f.Read(r, old);
            if (r.Bad) return;
            f.Tick = tick;
            Snapshots++;
            SnapshotBytes += size;
            if (tick <= newest) return;
            newest = tick;
            ServerTick = tick;
            Board = f.Board;
            Time(tick);
            HasBody = body;
            if (!body) return;
            Health = health;
            Shield = shield;
            RespawnTicks = wait;
            Reconcile(state, done, f.Ents[Room.You].Has(Look.Alive));
        }

        readonly Frame spare = new Frame();

        void Reconcile(in Pawn state, uint done, bool alive)
        {
            bool was = Alive;
            Alive = alive;
            if (seq < done)
            {
                // First snapshot after a start or a reconnect: count on from what the server knows.
                seq = done;
                first = done+1;
            }
            if (first == 0) first = 1;
            bool known = alive && was && done >= first && seq-done < Memory-1;
            if (known)
            {
                float e = (after[done%Memory].Pos-state.Pos).Length;
                Compared++;
                ErrorSum += e;
                ErrorMax = Math.Max(ErrorMax, e);
                if (Errors.Count < 40000) Errors.Add(e);
                if (e > .02f) Corrections++;
            }
            V3 before = Me.Pos;
            Me = state;
            if (alive && seq-done < Memory-1)
                for (uint s = done+1; s <= seq; s++)
                {
                    var d = new Deed();
                    Mover.Step(ref Me, sent[s%Memory], Arena, Rules, Tables.Kinds[0], ref d);
                    after[s%Memory] = Me;
                }
            V3 jump = before-Me.Pos;
            if (known && jump.Sqr < 9) Smooth = Smooth+jump;
            else Smooth = default;
            Previous = known ? Previous-jump : Me.Pos;
        }

        void Time(int tick)
        {
            double sample = tick-clock*Tables.Rate;
            if (!timed)
            {
                timed = true;
                offset = sample;
                jitter = 1;
                RenderTick = 0;
                return;
            }
            double d = sample-offset;
            // A steady shift is followed slowly, a real jump at once.
            offset += Math.Abs(d) > 30 ? d : d*.04;
            jitter += (Math.Abs(d)-jitter)*.05;
            double want = Math.Min(16, 5+jitter*2.5);
            delay += (want-delay)*.02;
        }

        // ---- the others
        void View(double now)
        {
            if (!timed) return;
            RenderTick = Math.Max(RenderTick, (float)(now*Tables.Rate+offset-delay));
            Smooth = Smooth*(float)Math.Exp(-9*Math.Min(.1, Math.Max(0, now-viewed)));
            viewed = now;
            a = b = null;
            for (int t = newest; t > newest-Kept*2+4 && t > 0; t -= 2)
            {
                var f = frames[t/2%Kept];
                if (f.Tick != t) continue;
                if (t > RenderTick)
                {
                    b = f;
                    continue;
                }
                a = f;
                break;
            }
            a = a ?? b;
            b = b ?? a;
            mix = a == null || b.Tick == a.Tick ? 0 : (RenderTick-a.Tick)/(b.Tick-a.Tick);
        }

        /// <summary>Another body at the shown moment.</summary>
        public bool Sample(int slot, out Ent e, out V3 pos, out V3 velocity, out float yaw, out float pitch)
        {
            e = default;
            pos = velocity = default;
            yaw = pitch = 0;
            if (a == null) return false;
            ref Ent p = ref a.Ents[slot];
            ref Ent q = ref b.Ents[slot];
            e = mix > .5f && q.On ? q : p;
            if (!e.On) return false;
            pos = e.Pos;
            yaw = e.YawR;
            pitch = e.PitchR;
            if (!p.On || !q.On || a == b) return true;
            V3 d = q.Pos-p.Pos;
            if (d.Sqr > 16) return true;
            pos = p.Pos+d*mix;
            velocity = d*(Tables.Rate/(float)(b.Tick-a.Tick));
            float turn = q.YawR-p.YawR;
            if (turn > MathF.PI) turn -= 2*MathF.PI;
            if (turn < -MathF.PI) turn += 2*MathF.PI;
            yaw = p.YawR+turn*mix;
            pitch = p.PitchR+(q.PitchR-p.PitchR)*mix;
            return true;
        }

        void Restart()
        {
            foreach (var f in frames) f.Clear();
            newest = 0;
            seq = 0;
            first = 0;
            timed = false;
            HasBody = false;
            Alive = false;
            Smooth = default;
            Board = default;
            result = null;
            RenderTick = 0;
            a = b = null;
        }

        public void Dispose()
        {
            dialer?.Dispose();
            dialer = null;
        }
    }
}
