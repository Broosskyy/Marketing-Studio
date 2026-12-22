using System;
using System.Collections.Generic;
using System.Net;
using System.Net.Sockets;

namespace Nexus.Net
{
    /// <summary>Where a packet came from. Reused between packets, call Keep to store one.</summary>
    public sealed class Peer
    {
#if NET8_0_OR_GREATER
        internal SocketAddress Raw;
#endif
        internal IPEndPoint End;

        public Peer Keep()
        {
            var p = new Peer { End = End };
#if NET8_0_OR_GREATER
            if (Raw != null)
            {
                p.Raw = new SocketAddress(Raw.Family, Raw.Size);
                for (int i = 0; i < Raw.Size; i++) p.Raw[i] = Raw[i];
            }
#endif
            return p;
        }

        public bool Same(Peer o)
        {
#if NET8_0_OR_GREATER
            if (Raw != null && o.Raw != null) return Raw.Equals(o.Raw);
#endif
            return End != null && End.Equals(o.End);
        }

        IPEndPoint Full
        {
            get
            {
#if NET8_0_OR_GREATER
                if (Raw != null) return (IPEndPoint)new IPEndPoint(Raw.Family == AddressFamily.InterNetworkV6 ? IPAddress.IPv6Any : IPAddress.Any, 0).Create(Raw);
#endif
                return End;
            }
        }

        /// <summary>The address without the port, for limits per address.</summary>
        public string Host => Full.Address.ToString();
        public override string ToString() => Full.ToString();
    }

    /// <summary>A non-blocking UDP socket.</summary>
    public sealed class Wire : IDisposable
    {
        public const int Max = 1400;
        readonly Socket socket;
        readonly bool dialed;
        EndPoint any;
        public readonly Peer From = new Peer();
        public int Port => ((IPEndPoint)socket.LocalEndPoint).Port;

        Wire(Socket s, bool one)
        {
            socket = s;
            dialed = one;
            s.Blocking = false;
            s.ReceiveBufferSize = one ? 1 << 18 : 1 << 22;
            s.SendBufferSize = one ? 1 << 18 : 1 << 22;
            any = new IPEndPoint(s.AddressFamily == AddressFamily.InterNetworkV6 ? IPAddress.IPv6Any : IPAddress.Any, 0);
#if NET8_0_OR_GREATER
            From.Raw = new SocketAddress(s.AddressFamily);
#endif
            Quiet(s);
        }

        /// <summary>Windows reports a closed remote port as an error on the next receive. That is of no use for a server.</summary>
        static void Quiet(Socket s)
        {
            if (Environment.OSVersion.Platform != PlatformID.Win32NT) return;
            try
            {
                s.IOControl(-1744830452, new byte[] { 0, 0, 0, 0 }, null);
            }
            catch (Exception)
            {
                // Not available here. Receive ignores the error as well.
            }
        }

        /// <summary>Opens a server socket for IPv6 and IPv4, or IPv4 alone where IPv6 is missing.</summary>
        public static Wire Listen(int port, bool local = false)
        {
            if (Socket.OSSupportsIPv6 && !local)
            {
                Socket six = null;
                try
                {
                    six = new Socket(AddressFamily.InterNetworkV6, SocketType.Dgram, ProtocolType.Udp) { DualMode = true };
                    six.Bind(new IPEndPoint(IPAddress.IPv6Any, port));
                    return new Wire(six, false);
                }
                catch (SocketException e) when (e.SocketErrorCode != SocketError.AddressAlreadyInUse)
                {
                    six?.Dispose();
                }
                catch (SocketException)
                {
                    six?.Dispose();
                    throw;
                }
            }
            var s = new Socket(AddressFamily.InterNetwork, SocketType.Dgram, ProtocolType.Udp);
            try
            {
                s.Bind(new IPEndPoint(local ? IPAddress.Loopback : IPAddress.Any, port));
            }
            catch (SocketException)
            {
                s.Dispose();
                throw;
            }
            return new Wire(s, false);
        }

        /// <summary>Opens a client socket that only talks to one address.</summary>
        public static Wire Dial(string host, int port)
        {
            if (!IPAddress.TryParse(host, out var ip)) ip = Pick(Dns.GetHostAddresses(host));
            if (ip == null) throw new SocketException((int)SocketError.HostNotFound);
            var s = new Socket(ip.AddressFamily, SocketType.Dgram, ProtocolType.Udp);
            try
            {
                s.Connect(new IPEndPoint(ip, port));
            }
            catch (SocketException)
            {
                s.Dispose();
                throw;
            }
            return new Wire(s, true);
        }

        static IPAddress Pick(IPAddress[] list)
        {
            foreach (var a in list) if (a.AddressFamily == AddressFamily.InterNetwork) return a;
            return list.Length > 0 ? list[0] : null;
        }

        /// <summary>One packet, or 0 when nothing is waiting. Errors count as nothing.</summary>
        public int Receive(byte[] buffer)
        {
            // Empty datagrams are legal and must not look like the end of the queue.
            for (int tries = 0; tries < 256; tries++)
            {
                try
                {
                    if (!socket.Poll(0, SelectMode.SelectRead)) return 0;
                    int n;
                    if (dialed)
                    {
                        n = socket.Receive(buffer, 0, buffer.Length, SocketFlags.None);
                        if (n > 0) return n;
                        continue;
                    }
#if NET8_0_OR_GREATER
                    n = socket.ReceiveFrom(new Span<byte>(buffer), SocketFlags.None, From.Raw);
#else
                    n = socket.ReceiveFrom(buffer, 0, buffer.Length, SocketFlags.None, ref any);
                    From.End = (IPEndPoint)any;
#endif
                    if (n > 0) return n;
                }
                catch (SocketException e)
                {
                    if (e.SocketErrorCode == SocketError.WouldBlock) return 0;
                }
                catch (ObjectDisposedException)
                {
                    return 0;
                }
            }
            return 0;
        }

        public void Send(byte[] buffer, int count, Peer to)
        {
            try
            {
                if (dialed) socket.Send(buffer, 0, count, SocketFlags.None);
#if NET8_0_OR_GREATER
                else if (to.Raw != null) socket.SendTo(new ReadOnlySpan<byte>(buffer, 0, count), SocketFlags.None, to.Raw);
#endif
                else socket.SendTo(buffer, 0, count, SocketFlags.None, to.End);
            }
            catch (SocketException)
            {
                // A full buffer or an unreachable peer is the same as a lost packet.
            }
            catch (ObjectDisposedException)
            {
            }
        }

        public void Dispose() => socket.Dispose();
    }

    /// <summary>Simulated bad line for tests: delay, jitter, loss and doubled packets, applied inside the process in both directions.</summary>
    public sealed class Shim
    {
        public double Delay, Jitter, Loss, Double;
        readonly Random random;
        readonly List<(double at, byte[] data, int n)> outgoing = new List<(double, byte[], int)>(), incoming = new List<(double, byte[], int)>();
        readonly Stack<byte[]> pool = new Stack<byte[]>();

        public Shim(int seed, double delay, double jitter, double loss, double twice = 0)
        {
            random = new Random(seed);
            Delay = delay;
            Jitter = jitter;
            Loss = loss;
            Double = twice;
        }

        void Queue(List<(double, byte[], int)> list, byte[] data, int n, double now)
        {
            if (random.NextDouble() < Loss) return;
            int copies = random.NextDouble() < Double ? 2 : 1;
            for (int i = 0; i < copies; i++)
            {
                var b = pool.Count > 0 ? pool.Pop() : new byte[Wire.Max];
                Buffer.BlockCopy(data, 0, b, 0, n);
                list.Add((now+Delay+random.NextDouble()*Jitter, b, n));
            }
        }

        public void Send(byte[] data, int n, double now) => Queue(outgoing, data, n, now);

        /// <summary>Moves everything that is due. Call it every update.</summary>
        public void Pump(Wire wire, byte[] scratch, double now)
        {
            int n;
            while ((n = wire.Receive(scratch)) > 0) Queue(incoming, scratch, n, now);
            for (int i = 0; i < outgoing.Count; i++)
            {
                if (outgoing[i].at > now) continue;
                wire.Send(outgoing[i].data, outgoing[i].n, null);
                pool.Push(outgoing[i].data);
                outgoing.RemoveAt(i--);
            }
        }

        public int Receive(byte[] into, double now)
        {
            int best = -1;
            for (int i = 0; i < incoming.Count; i++)
                if (incoming[i].at <= now && (best < 0 || incoming[i].at < incoming[best].at)) best = i;
            if (best < 0) return 0;
            var p = incoming[best];
            incoming.RemoveAt(best);
            Buffer.BlockCopy(p.data, 0, into, 0, p.n);
            pool.Push(p.data);
            return p.n;
        }
    }
}
