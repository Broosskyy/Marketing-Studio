using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.Runtime.InteropServices;
using System.Threading;

namespace Nexus.Net
{
    /// <summary>The dedicated server as a console program. See README.md.</summary>
    static class Program
    {
        const string Help = @"Project Nexus dedicated server
  --port 27960        UDP port
  --data <folder>     accounts, ledger and server key (default ./data)
  --name <text>       name shown to players
  --max 128           people at most
  --max-per-host 16   connections per IP address
  --local             only reachable from this computer
For tests only, makes matches shorter than the modes intend:
  --time <seconds> --score <limit> --lobby <s> --countdown <s> --result <s> --grace <s> --fast-key
Type 'help' while it runs for the commands of the administrator.";

        [DllImport("winmm.dll")]
        static extern uint timeBeginPeriod(uint ms);

        static volatile bool stop;
        static readonly ManualResetEventSlim closed = new ManualResetEventSlim();

        static int Main(string[] args)
        {
            CultureInfo.DefaultThreadCurrentCulture = CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
            var c = Read(args);
            if (c == null)
            {
                Console.WriteLine(Help);
                return 2;
            }
            Close(c.Folder);
            Server server;
            try
            {
                server = new Server(c);
            }
            catch (System.Net.Sockets.SocketException e)
            {
                Console.Error.WriteLine($"cannot open UDP port {c.Port}: {e.SocketErrorCode}");
                return 1;
            }
            server.Log = Say;
            Say($"listening on UDP {server.Port}, protocol {Tables.Version}, content {Tables.Content:x8}, key {server.Net.Fingerprint}");
            if (server.Bank.Damage > 0) Say($"WARNING: {server.Bank.Damage} ledger records were damaged, see anomalies.log");
            string audit = server.Bank.Audit();
            Say(audit == null ? "ledger is balanced" : "WARNING: ledger: "+audit);
            if (RuntimeInformation.IsOSPlatform(OSPlatform.Windows)) timeBeginPeriod(1);
            Console.CancelKeyPress += (s, e) =>
            {
                e.Cancel = true;
                stop = true;
            };
            AppDomain.CurrentDomain.ProcessExit += (s, e) =>
            {
                stop = true;
                closed.Wait(5000);
            };
            new Thread(() => Listen(server)) { IsBackground = true }.Start();
            Run(server);
            server.Dispose();
            Say("closed");
            closed.Set();
            return 0;
        }

        /// <summary>The folder holds the secret key of the server, so nobody else on the machine may read it.</summary>
        static void Close(string folder)
        {
            System.IO.Directory.CreateDirectory(folder);
#if NET8_0_OR_GREATER
            if (OperatingSystem.IsLinux() || OperatingSystem.IsMacOS())
                System.IO.File.SetUnixFileMode(folder, System.IO.UnixFileMode.UserRead | System.IO.UnixFileMode.UserWrite | System.IO.UnixFileMode.UserExecute);
#endif
        }

        static void Run(Server server)
        {
            var clock = Stopwatch.StartNew();
            while (!stop)
            {
                double wait = server.Update(clock.Elapsed.TotalSeconds);
                if (wait > .001) Thread.Sleep(Math.Max(1, (int)(wait*1000)));
            }
        }

        static void Listen(Server server)
        {
            string line;
            while ((line = Console.ReadLine()) != null)
            {
                string l = line.Trim();
                if (l == "quit")
                {
                    stop = true;
                    return;
                }
                server.Post(() => Console.WriteLine("> "+server.Admin(l)));
            }
        }

        static void Say(string s) => Console.WriteLine(DateTime.UtcNow.ToString("HH:mm:ss.fff ")+s);

        static ServerConfig Read(string[] args)
        {
            var c = new ServerConfig();
            var given = new Dictionary<string, string>();
            for (int i = 0; i < args.Length; i++)
            {
                if (args[i] == "--local") c.Local = true;
                else if (args[i] == "--fast-key") c.KeyBits = 1024;
                else if (args[i].StartsWith("--") && i+1 < args.Length) given[args[i]] = args[++i];
                else return null;
            }
            foreach (var g in given)
            {
                bool number = double.TryParse(g.Value, NumberStyles.Float, CultureInfo.InvariantCulture, out double n);
                if (g.Key == "--data") c.Folder = g.Value;
                else if (g.Key == "--name") c.Name = g.Value;
                else if (!number || !Number(c, g.Key, n)) return null;
            }
            return c;
        }

        static bool Number(ServerConfig c, string key, double n)
        {
            switch (key)
            {
                case "--port": c.Port = (int)n; return true;
                case "--max": c.MaxPeople = (int)n; return true;
                case "--max-per-host": c.MaxPerHost = (int)n; return true;
                case "--time": c.MatchSeconds = (int)n; return true;
                case "--score": c.Limit = (int)n; return true;
                case "--lobby": c.LobbySeconds = n; return true;
                case "--countdown": c.CountdownSeconds = n; return true;
                case "--result": c.ResultSeconds = n; return true;
                case "--grace": c.GraceSeconds = n; return true;
                default: return false;
            }
        }
    }
}
