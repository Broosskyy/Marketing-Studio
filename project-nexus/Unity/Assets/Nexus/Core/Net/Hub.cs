using System;
using System.Collections.Generic;
using System.Security.Cryptography;
using System.Text;

namespace Nexus.Net
{
    public enum Refusal : byte { None, Version, Content, Full, Busy, Closing }

    /// <summary>
    /// Handshake shared by both sides. Hello (padded) and Challenge prove that the client owns its address before the server spends
    /// memory or RSA time on it. Connect carries the session secret, encrypted for the server's long-term key.
    /// </summary>
    public static class Shake
    {
        public const byte Hello = 1, Challenge = 2, Connect = 3, Refuse = 5;
        public const uint Magic = 0x3253584E;
        public const int HelloSize = 600, Salt = 8, Cookie = 16;

        internal static void Start(BitWriter w, byte type)
        {
            w.Reset();
            w.Byte(type);
            w.UInt(Magic, 32);
        }

        internal static bool Check(BitReader r, byte type) => r.Byte() == type && r.UInt(32) == Magic && !r.Bad;

        internal static byte[] Join(byte[] a, byte[] b)
        {
            var c = new byte[a.Length+b.Length];
            Buffer.BlockCopy(a, 0, c, 0, a.Length);
            Buffer.BlockCopy(b, 0, c, a.Length, b.Length);
            return c;
        }
    }

    /// <summary>Server side of all connections on one socket.</summary>
    public sealed class Listener : IDisposable
    {
        public readonly List<Link> Links = new List<Link>();
        public int MaxLinks = 256, MaxPerHost = 16;
        public double Timeout = 6;
        public Action<Link> Joined;
        public Action<Link, string> Left;
        public Action<Link, BitReader> Loose, Reliable;
        /// <summary>Packets that were thrown away, by reason. For the admin console and tests.</summary>
        public long Forged, Malformed, Throttled, Refused, Handshakes;
        public bool Closing;
        readonly Wire wire;
        readonly ServerKey key;
        public string Fingerprint => key.Fingerprint;
        readonly ushort version;
        readonly uint content;
        readonly Dictionary<uint, Link> byId = new Dictionary<uint, Link>();
        readonly Dictionary<string, (Link link, double at)> salts = new Dictionary<string, (Link, double)>();
        readonly Dictionary<string, Bucket> hosts = new Dictionary<string, Bucket>();
        readonly HMACSHA256 cookies = new HMACSHA256(Crypt.Random(32));
        readonly byte[] buffer = new byte[2048];
        readonly BitWriter w = new BitWriter(Wire.Max);
        readonly BitReader r = new BitReader();
        readonly Handler onLoose, onReliable;
        Bucket hellos = new Bucket(500, 1000), secrets = new Bucket(60, 200);
        Link current;
        uint nextId;
        double cleaned;

        public int Port => wire.Port;

        public Listener(Wire wire, ServerKey key, ushort version, uint content)
        {
            this.wire = wire;
            this.key = key;
            this.version = version;
            this.content = content;
            nextId = BitConverter.ToUInt32(Crypt.Random(4), 0);
            onLoose = m => Hand(Loose, m);
            onReliable = m => Hand(Reliable, m);
        }

        /// <summary>A message that breaks the reader or the rules must never stop the server.</summary>
        void Hand(Action<Link, BitReader> to, BitReader m)
        {
            try
            {
                to?.Invoke(current, m);
            }
            catch (Exception e) when (e is IndexOutOfRangeException || e is ArgumentException || e is FormatException || e is OverflowException)
            {
                current.Faults++;
            }
            if (m.Bad) current.Faults++;
            if (current.Faults > 20) current.Close("malformed data");
        }

        public void Receive(double now)
        {
            int n;
            // The limit keeps a flood from holding up the simulation.
            for (int i = 0; i < 4096 && (n = wire.Receive(buffer)) > 0; i++)
            {
                if (buffer[0] == Link.DataType) Data(n, now);
                else if (buffer[0] == Shake.Hello) Greet(n, now);
                else if (buffer[0] == Shake.Connect) Enter(n, now);
                else Malformed++;
            }
            for (int i = Links.Count-1; i >= 0; i--)
            {
                var l = Links[i];
                if (l.Closed == null && now-l.Heard > Timeout) l.Close("timeout");
                if (l.Closed != null) Drop(l, now);
            }
            if (now-cleaned > 5) Clean(now);
        }

        void Data(int n, double now)
        {
            if (n < Link.Head+Crypt.Tag || !byId.TryGetValue(Link.Get32(buffer, 1), out var l))
            {
                Malformed++;
                return;
            }
            if (!l.Packets.Take(now) || !l.Volume.Take(now, n))
            {
                Throttled++;
                return;
            }
            current = l;
            if (!l.Accept(buffer, n, now, onLoose, onReliable))
            {
                Forged++;
                return;
            }
            // Phones change their address when they leave the Wi-Fi. A genuine packet proves the new one.
            if (!wire.From.Same(l.Peer)) l.Peer = wire.From.Keep();
        }

        void Greet(int n, double now)
        {
            if (n < Shake.HelloSize || !hellos.Take(now))
            {
                Throttled++;
                return;
            }
            r.Set(buffer, 0, n);
            if (!Shake.Check(r, Shake.Hello)) return;
            int v = r.UShort();
            uint c = r.UInt(32);
            var salt = new byte[Shake.Salt];
            r.Bytes(salt, salt.Length);
            var why = v != version ? Refusal.Version : c != content ? Refusal.Content : Closing ? Refusal.Closing : Links.Count >= MaxLinks ? Refusal.Full : Refusal.None;
            if (why != Refusal.None)
            {
                Deny(salt, why);
                return;
            }
            uint time = (uint)now;
            Shake.Start(w, Shake.Challenge);
            w.Bytes(salt, 0, salt.Length);
            w.UInt(time, 32);
            w.Bytes(Cookie(salt, time), 0, Shake.Cookie);
            w.UShort(key.Modulus.Length);
            w.Bytes(key.Modulus, 0, key.Modulus.Length);
            w.Byte(key.Exponent.Length);
            w.Bytes(key.Exponent, 0, key.Exponent.Length);
            wire.Send(w.Data, w.Length, wire.From);
        }

        void Deny(byte[] salt, Refusal why)
        {
            Refused++;
            Shake.Start(w, Shake.Refuse);
            w.Bytes(salt, 0, salt.Length);
            w.Byte((int)why);
            w.UShort(version);
            wire.Send(w.Data, w.Length, wire.From);
        }

        byte[] Cookie(byte[] salt, uint time) => cookies.ComputeHash(Encoding.ASCII.GetBytes(wire.From+"|"+Crypt.Hex(salt)+"|"+time));

        void Enter(int n, double now)
        {
            r.Set(buffer, 0, n);
            if (!Shake.Check(r, Shake.Connect)) return;
            var salt = new byte[Shake.Salt];
            var cookie = new byte[Shake.Cookie];
            r.Bytes(salt, salt.Length);
            uint time = r.UInt(32);
            r.Bytes(cookie, cookie.Length);
            int size = r.UShort();
            if (r.Bad || size != key.Modulus.Length || size*8 > r.Left || time > now || now-time > 10 || !Genuine(salt, time, cookie))
            {
                Malformed++;
                return;
            }
            string id = Crypt.Hex(salt);
            if (salts.TryGetValue(id, out var known))
            {
                known.link.Nudge();
                return;
            }
            string host = wire.From.Host;
            if (!Allowed(host, now))
            {
                Deny(salt, Refusal.Busy);
                return;
            }
            if (Links.Count >= MaxLinks)
            {
                Deny(salt, Refusal.Full);
                return;
            }
            var sealedSecret = new byte[size];
            r.Bytes(sealedSecret, size);
            byte[] secret = key.Decrypt(sealedSecret);
            if (secret == null || secret.Length != 32)
            {
                Malformed++;
                return;
            }
            Open(secret, salt, cookie, id, now);
        }

        bool Genuine(byte[] salt, uint time, byte[] cookie)
        {
            byte[] want = Cookie(salt, time);
            int d = 0;
            for (int i = 0; i < Shake.Cookie; i++) d |= want[i]^cookie[i];
            return d == 0;
        }

        bool Allowed(string host, double now)
        {
            bool local = host == "127.0.0.1" || host == "::1" || host == "::ffff:127.0.0.1";
            if (!secrets.Take(now)) return false;
            if (local) return true;
            if (!hosts.TryGetValue(host, out var b)) b = new Bucket(1, 12);
            bool ok = b.Take(now);
            hosts[host] = b;
            int same = 0;
            foreach (var l in Links) if (l.Peer.Host == host) same++;
            return ok && same < MaxPerHost;
        }

        void Open(byte[] secret, byte[] salt, byte[] cookie, string id, double now)
        {
            do nextId++;
            while (nextId == 0 || byId.ContainsKey(nextId));
            var l = new Link(nextId, new Crypt(secret, Shake.Join(salt, cookie), true), wire.From.Keep(), now);
            byId[l.Id] = l;
            Links.Add(l);
            salts[id] = (l, now);
            Handshakes++;
            Joined?.Invoke(l);
        }

        void Drop(Link l, double now)
        {
            // Two copies, because nobody repeats a farewell that got lost.
            Farewell(w, l.Closed);
            l.Flush(wire, null, now, w);
            l.Flush(wire, null, now, w);
            Links.Remove(l);
            byId.Remove(l.Id);
            Left?.Invoke(l, l.Closed);
            l.Dispose();
        }

        void Clean(double now)
        {
            cleaned = now;
            var old = new List<string>();
            foreach (var s in salts) if (now-s.Value.at > 20) old.Add(s.Key);
            foreach (var s in old) salts.Remove(s);
            if (hosts.Count > 4096) hosts.Clear();
        }

        internal static void Farewell(BitWriter w, string why)
        {
            w.Reset();
            w.Byte(ByeType);
            w.Text(why);
        }

        /// <summary>First byte of the loose message that ends a connection. No other message may use it.</summary>
        public const byte ByeType = 255;

        /// <summary>Sends what is waiting for one connection, with an optional loose message.</summary>
        public void Flush(Link l, double now, BitWriter loose = null)
        {
            if (l.Closed == null) l.Flush(wire, null, now, loose);
        }

        public void Dispose()
        {
            foreach (var l in Links) l.Dispose();
            Links.Clear();
            cookies.Dispose();
            wire.Dispose();
        }
    }

    public enum DialState { Greeting, Connecting, Open, Failed }

    /// <summary>Client side of one connection.</summary>
    public sealed class Dialer : IDisposable
    {
        public DialState State { get; private set; } = DialState.Greeting;
        public string Error { get; private set; }
        public Refusal Refusal { get; private set; }
        public Link Link { get; private set; }
        /// <summary>Fingerprint of the server key, for comparison with the stored one.</summary>
        public string Fingerprint { get; private set; }
        public Shim Shim;
        public double Timeout = 6, GiveUp = 6;
        readonly Wire wire;
        readonly ushort version;
        readonly uint content;
        readonly string expected;
        readonly byte[] buffer = new byte[2048], salt = Crypt.Random(Shake.Salt);
        readonly BitWriter hello = new BitWriter(Wire.Max);
        readonly BitReader r = new BitReader();
        readonly Handler loose, reliable;
        Crypt crypt;
        double started = -1, sent = -1;

        /// <param name="known">Stored fingerprint of this server, or null on the first visit.</param>
        public Dialer(string host, int port, ushort version, uint content, string known, Handler loose, Handler reliable)
        {
            wire = Wire.Dial(host, port);
            this.version = version;
            this.content = content;
            expected = known;
            this.loose = m => Safe(loose, m);
            this.reliable = m => Safe(reliable, m);
            Shake.Start(hello, Shake.Hello);
            hello.UShort(version);
            hello.UInt(content, 32);
            hello.Bytes(salt, 0, salt.Length);
            while (hello.Length < Shake.HelloSize) hello.Byte(0);
        }

        void Safe(Handler h, BitReader m)
        {
            try
            {
                h(m);
            }
            catch (Exception e) when (e is IndexOutOfRangeException || e is ArgumentException || e is FormatException || e is OverflowException)
            {
                Link?.Close("malformed data from the server");
            }
        }

        void Fail(string why)
        {
            State = DialState.Failed;
            Error = Error ?? why;
        }

        void Send(BitWriter w, double now)
        {
            if (Shim != null) Shim.Send(w.Data, w.Length, now);
            else wire.Send(w.Data, w.Length, null);
        }

        public void Update(double now)
        {
            if (State == DialState.Failed) return;
            if (started < 0) started = now;
            Shim?.Pump(wire, buffer, now);
            int n;
            for (int i = 0; i < 512 && (n = Shim != null ? Shim.Receive(buffer, now) : wire.Receive(buffer)) > 0; i++) Take(n, now);
            if (State == DialState.Open)
            {
                if (now-Link.Heard > Timeout) Link.Close("timeout");
                if (Link.Closed != null) Fail(Link.Closed);
                return;
            }
            if (State == DialState.Failed) return;
            if (now-started > GiveUp) Fail("no answer");
            else if (now-sent > .25)
            {
                sent = now;
                Send(hello, now);
            }
        }

        void Take(int n, double now)
        {
            if (buffer[0] == Link.DataType)
            {
                if (State == DialState.Connecting)
                {
                    var l = new Link(Link.Get32(buffer, 1), crypt, null, now);
                    Link = l;
                    if (l.Accept(buffer, n, now, loose, reliable)) State = DialState.Open;
                    else Link = null;
                }
                else if (State == DialState.Open) Link.Accept(buffer, n, now, loose, reliable);
                return;
            }
            r.Set(buffer, 0, n);
            if (buffer[0] == Shake.Challenge && State == DialState.Greeting) Answer(now);
            else if (buffer[0] == Shake.Refuse && State != DialState.Open) Refused();
        }

        bool Mine()
        {
            var s = new byte[Shake.Salt];
            r.Bytes(s, s.Length);
            return !r.Bad && Crypt.Same(s, salt);
        }

        void Refused()
        {
            if (!Shake.Check(r, Shake.Refuse) || !Mine()) return;
            Refusal = (Refusal)r.Byte();
            Fail(Refusal == Refusal.Version || Refusal == Refusal.Content ? "different game version" : Refusal == Refusal.Full ? "server is full" : Refusal == Refusal.Closing ? "server is closing" : "too many attempts");
        }

        void Answer(double now)
        {
            if (!Shake.Check(r, Shake.Challenge) || !Mine()) return;
            uint time = r.UInt(32);
            var cookie = new byte[Shake.Cookie];
            r.Bytes(cookie, cookie.Length);
            int size = r.UShort();
            if (r.Bad || size > 512 || size < 64) return;
            var mod = new byte[size];
            r.Bytes(mod, size);
            int es = r.Byte();
            if (r.Bad || es > 8 || es < 1) return;
            var exp = new byte[es];
            r.Bytes(exp, es);
            Fingerprint = ServerKey.Print(mod);
            if (expected != null && expected != Fingerprint)
            {
                Fail("the server has a different key than last time");
                return;
            }
            byte[] secret = Crypt.Random(32), locked = ServerKey.Encrypt(mod, exp, secret);
            crypt = new Crypt(secret, Shake.Join(salt, cookie), false);
            Shake.Start(hello, Shake.Connect);
            hello.Bytes(salt, 0, salt.Length);
            hello.UInt(time, 32);
            hello.Bytes(cookie, 0, cookie.Length);
            hello.UShort(size);
            hello.Bytes(locked, 0, locked.Length);
            State = DialState.Connecting;
            sent = now;
            Send(hello, now);
        }

        /// <summary>Tell the server goodbye, so that it need not wait for the timeout.</summary>
        public void Quit(double now)
        {
            if (State != DialState.Open) return;
            Listener.Farewell(hello, "left");
            for (int i = 0; i < 3; i++) Flush(now, hello);
            Shim?.Pump(wire, buffer, now+99);
            Fail("left");
        }

        public void Flush(double now, BitWriter message = null)
        {
            if (State == DialState.Open && Link.Closed == null) Link.Flush(wire, Shim, now, message);
        }

        public void Dispose()
        {
            if (Link != null) Link.Dispose();
            else crypt?.Dispose();
            wire.Dispose();
        }
    }
}
