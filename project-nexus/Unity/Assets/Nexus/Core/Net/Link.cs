using System;
using System.Collections.Generic;

namespace Nexus.Net
{
    public delegate void Handler(BitReader r);

    /// <summary>Token bucket. Refills with time and says no when it is empty.</summary>
    public struct Bucket
    {
        public double Rate, Burst;
        double tokens, last;

        public Bucket(double rate, double burst)
        {
            Rate = rate;
            Burst = burst;
            tokens = burst;
            last = -1;
        }

        public bool Take(double now, double n = 1)
        {
            if (last >= 0 && now > last) tokens = Math.Min(Burst, tokens+(now-last)*Rate);
            last = now;
            if (tokens < n) return false;
            tokens -= n;
            return true;
        }
    }

    /// <summary>
    /// One encrypted connection over UDP with two channels: messages that may be lost, and messages that arrive complete and in order.
    /// Packet: type, connection id, sequence, encrypted body, tag. Body: reliable ack, packet ack, ack delay, flags, loose part, reliable parts.
    /// </summary>
    public sealed class Link : IDisposable
    {
        public const byte DataType = 4;
        public const int Head = 9, Mtu = 1200, Part = 900, LargestMessage = 48*1024;
        const int Window = 128, Ring = 256;

        sealed class Piece
        {
            public readonly byte[] Data = new byte[Part];
            public int Count, Sends;
            public ushort Seq;
            public bool Last;
            public double At;
        }

        public readonly uint Id;
        public Peer Peer;
        /// <summary>Whatever the owner attaches to this connection.</summary>
        public object Tag;
        public string Closed { get; private set; }
        public double Rtt { get; private set; } = .1;
        public double Heard { get; private set; }
        public long BytesIn, BytesOut, PacketsIn, PacketsOut;
        public int Faults;
        public double Opened;
        internal Bucket Packets = new Bucket(120, 240), Volume = new Bucket(64*1024, 128*1024);
        readonly Crypt crypt;
        readonly BitReader reader = new BitReader();
        readonly double[] sentAt = new double[Ring];
        readonly List<Piece> queue = new List<Piece>();
        readonly Stack<Piece> pool = new Stack<Piece>();
        readonly Piece[] early = new Piece[Ring];
        readonly byte[] packet = new byte[Wire.Max], whole = new byte[LargestMessage+Part];
        uint seqOut, seqIn, seenMask, firstIn, countIn, ackedOut;
        ushort relOut, relIn;
        int wholeCount;
        double seqInAt, sentLast = -99, ackDue = -1;

        public Link(uint id, Crypt c, Peer peer, double now)
        {
            Id = id;
            crypt = c;
            Peer = peer;
            Heard = now;
            Opened = now;
        }

        /// <summary>Share of packets from the other side that never came, 0 to 1.</summary>
        public double LossIn => seqIn <= firstIn ? 0 : Math.Max(0, 1-countIn/(double)(seqIn-firstIn+1));
        public int Pending => queue.Count;

        public void Close(string why)
        {
            if (Closed == null) Closed = why ?? "closed";
        }

        /// <summary>Send a sign of life with the next flush.</summary>
        public void Nudge() => sentLast = -99;

        // ---- sending
        /// <summary>Queue a message that must arrive, in order.</summary>
        public void Reliable(BitWriter w)
        {
            if (Closed != null) return;
            if (w.Overflow || w.Length > LargestMessage || queue.Count > 1024)
            {
                Close("send queue overflow");
                return;
            }
            int at = 0, n = w.Length;
            do
            {
                var p = pool.Count > 0 ? pool.Pop() : new Piece();
                p.Count = Math.Min(Part, n-at);
                Buffer.BlockCopy(w.Data, at, p.Data, 0, p.Count);
                at += p.Count;
                p.Last = at >= n;
                p.Seq = relOut++;
                p.Sends = 0;
                p.At = 0;
                queue.Add(p);
            }
            while (at < n);
        }

        void Put16(int at, int v)
        {
            packet[at] = (byte)v;
            packet[at+1] = (byte)(v >> 8);
        }

        void Put32(int at, uint v)
        {
            Put16(at, (int)(v & 0xFFFF));
            Put16(at+2, (int)(v >> 16));
        }

        int Begin(double now)
        {
            seqOut++;
            packet[0] = DataType;
            Put32(1, Id);
            Put32(5, seqOut);
            int at = Head;
            Put16(at, relIn);
            Put16(at+2, (int)(seqIn & 0xFFFF));
            packet[at+4] = (byte)Math.Min(255, Math.Max(0, (now-seqInAt)*1000));
            sentAt[seqOut%Ring] = now;
            ackDue = -1;
            return at+5;
        }

        void Ship(Wire wire, Shim shim, int total, double now)
        {
            total = crypt.Seal(packet, Head, total, seqOut);
            if (shim != null) shim.Send(packet, total, now);
            else wire.Send(packet, total, Peer);
            BytesOut += total;
            PacketsOut++;
            sentLast = now;
        }

        bool Due(Piece p, double now)
        {
            if (p.Sends == 0) return true;
            double wait = Math.Min(1, Math.Max(.05, Rtt*1.4+.03)*(p.Sends < 3 ? 1 : 2));
            return now-p.At > wait;
        }

        /// <summary>Sends the loose message, everything reliable that is due, and a sign of life when there was nothing for a while.</summary>
        public void Flush(Wire wire, Shim shim, double now, BitWriter loose = null)
        {
            if (loose != null && (loose.Overflow || loose.Length > Mtu-Head-10-Crypt.Tag)) loose = null;
            int sent = 0;
            while (true)
            {
                int next = Next(now);
                bool quiet = now-sentLast > .5 || ackDue >= 0 && now >= ackDue;
                if (loose == null && next < 0 && !(quiet && sent == 0)) return;
                int at = Begin(now);
                int n = loose?.Length ?? 0;
                Put16(at, n);
                at += 2;
                if (n > 0) Buffer.BlockCopy(loose.Data, 0, packet, at, n);
                at += n;
                loose = null;
                for (int i = Math.Max(0, next); next >= 0 && i < queue.Count && i < Window; i++)
                {
                    var p = queue[i];
                    if (!Due(p, now)) continue;
                    if (at+4+p.Count+Crypt.Tag > Mtu) break;
                    Put16(at, p.Seq);
                    Put16(at+2, p.Count | (p.Last ? 1 << 15 : 0));
                    Buffer.BlockCopy(p.Data, 0, packet, at+4, p.Count);
                    at += 4+p.Count;
                    p.At = now;
                    p.Sends++;
                }
                Ship(wire, shim, at, now);
                if (++sent >= 12) return;
            }
        }

        int Next(double now)
        {
            for (int i = 0; i < queue.Count && i < Window; i++)
                if (Due(queue[i], now)) return i;
            return -1;
        }

        // ---- receiving
        static int Get16(byte[] b, int at) => b[at] | b[at+1] << 8;
        internal static uint Get32(byte[] b, int at) => (uint)(Get16(b, at) | Get16(b, at+2) << 16);

        /// <summary>Checks a packet and hands its messages on. Returns false when it is forged, repeated or too old.</summary>
        public bool Accept(byte[] data, int n, double now, Handler loose, Handler reliable)
        {
            if (Closed != null || n < Head+7+Crypt.Tag) return false;
            uint seq = Get32(data, 5);
            if (seq == 0 || seq+32 <= seqIn) return false;
            if (seq <= seqIn && (seenMask >> (int)(seqIn-seq) & 1) != 0) return false;
            int total = crypt.Open(data, Head, n, seq);
            if (total < 0) return false;
            bool newest = seq > seqIn;
            if (newest)
            {
                uint step = seq-seqIn;
                seenMask = step >= 32 ? 0 : seenMask << (int)step;
                seqIn = seq;
                seqInAt = now;
                if (firstIn == 0) firstIn = seq;
            }
            seenMask |= 1u << (int)(seqIn-seq);
            countIn++;
            Heard = now;
            BytesIn += n;
            PacketsIn++;
            Body(data, total, now, loose, reliable);
            return true;
        }

        void Body(byte[] d, int total, double now, Handler loose, Handler reliable)
        {
            int at = Head;
            Acked((ushort)Get16(d, at));
            Echo((ushort)Get16(d, at+2), d[at+4], now);
            int n = Get16(d, at+5);
            at += 7;
            if (at+n > total)
            {
                Faults++;
                return;
            }
            if (n > 0) loose?.Invoke(reader.Set(d, at, n));
            at += n;
            while (at+4 <= total && Closed == null)
            {
                int seq = Get16(d, at), size = Get16(d, at+2);
                bool last = (size & 1 << 15) != 0;
                size &= 0x7FFF;
                at += 4;
                if (size > Part || at+size > total)
                {
                    Faults++;
                    return;
                }
                Take((ushort)seq, d, at, size, last, reliable);
                if (ackDue < 0) ackDue = now+.03;
                at += size;
            }
        }

        void Echo(ushort low, int delay, double now)
        {
            uint full = (seqOut & 0xFFFF0000) | low;
            if (full > seqOut) full -= 0x10000;
            if (full <= ackedOut || full == 0 || seqOut-full >= Ring) return;
            ackedOut = full;
            double sample = Math.Max(0, now-sentAt[full%Ring]-delay*.001);
            Rtt += (sample-Rtt)*.1;
        }

        void Acked(ushort next)
        {
            int done = 0;
            while (done < queue.Count && (short)(next-queue[done].Seq) > 0) done++;
            for (int i = 0; i < done; i++) pool.Push(queue[i]);
            if (done > 0) queue.RemoveRange(0, done);
        }

        void Take(ushort seq, byte[] d, int at, int size, bool last, Handler reliable)
        {
            int ahead = (short)(seq-relIn);
            if (ahead < 0 || ahead >= Window || early[seq%Ring] != null) return;
            var p = pool.Count > 0 ? pool.Pop() : new Piece();
            Buffer.BlockCopy(d, at, p.Data, 0, size);
            p.Count = size;
            p.Last = last;
            early[seq%Ring] = p;
            while (Closed == null && (p = early[relIn%Ring]) != null)
            {
                early[relIn%Ring] = null;
                relIn++;
                if (wholeCount+p.Count > LargestMessage)
                {
                    Close("message too large");
                    return;
                }
                Buffer.BlockCopy(p.Data, 0, whole, wholeCount, p.Count);
                wholeCount += p.Count;
                bool end = p.Last;
                pool.Push(p);
                if (!end) continue;
                int n = wholeCount;
                wholeCount = 0;
                reliable?.Invoke(reader.Set(whole, 0, n));
            }
        }

        public void Dispose() => crypt.Dispose();
    }
}
