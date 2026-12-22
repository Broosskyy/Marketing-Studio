using System;
using System.Linq;
using System.Net.Sockets;

namespace Nexus.Net
{
    /// <summary>A modified client tries to gain an advantage. A second, honest one watches.</summary>
    static partial class Program
    {
        static Player cheater, honest;

        /// <summary>Path length and number of shots of the cheater within some seconds, as the honest client sees them.</summary>
        static void Observe(double seconds, out double metres, out int shots)
        {
            double way = 0;
            int count = 0, last = -1;
            V3 before = default;
            bool have = false;
            int you = cheater.Net.Room.You;
            Pump(seconds, () =>
            {
                if (!honest.Net.Sample(you, out Ent e, out V3 p, out _, out _, out _) || !e.Has(Look.Alive))
                {
                    have = false;
                    last = -1;
                    return false;
                }
                if (have) way += (p-before).Length;
                if (last >= 0) count += (e.Shots-last)&15;
                last = e.Shots;
                before = p;
                have = true;
                return false;
            }, crowd);
            metres = way;
            shots = count;
        }

        static int Cheat()
        {
            cheater = Enter("Mallory", 1);
            honest = Enter("Trent", 2);
            crowd = new[] { cheater, honest };
            var x = cheater.Net;
            var y = honest.Net;
            cheater.Idle = honest.Idle = true;
            x.Create(0, 0, -1, false);
            Until(() => x.Room != null);
            y.Join(x.Room.Code);
            Until(() => x.Room.Members.Count == 2);
            x.Begin();
            Until(() => x.Playing && x.Board.Phase == Phase.Live && y.Playing, 15);
            Wait(1);
            Speed();
            Rate();
            Memory();
            Garbage();
            Protocol();
            Say(new Json().Add("wrong", bad).ToString());
            foreach (var p in crowd) p.Net.Quit(Now);
            return bad == 0 ? 0 : 1;
        }

        static float turn;

        static void Speed()
        {
            // Run in a circle of about two metres.
            cheater.Twist = c =>
            {
                turn += .07f;
                c.Look(turn, 0);
                c.Z = 127;
                c.Keys = Keys.Sprint;
                return c;
            };
            Wait(.5);
            Observe(5, out double normal, out _);
            cheater.Net.Rush = 3;
            Wait(1);
            Observe(5, out double fast, out _);
            cheater.Net.Rush = 0;
            Check(normal > 20 && fast < normal*1.06, $"four times as many inputs: {fast:0.0} m instead of {normal:0.0} m in 5 s");
            Wait(1.5);
        }

        static void Rate()
        {
            cheater.Twist = c =>
            {
                c.Look(0, .3f);
                c.Keys = Keys.Fire;
                return c;
            };
            Wait(.3);
            Observe(5, out _, out int normal);
            cheater.Net.Rush = 3;
            Wait(1);
            Observe(5, out _, out int fast);
            cheater.Net.Rush = 0;
            Check(normal > 10 && fast <= normal*1.15+2, $"fire rate with four times as many inputs: {fast} shots instead of {normal} in 5 s");
            Wait(1.5);
        }

        static void Memory()
        {
            // Values in the memory of the client are changed: full magazines, no waiting time.
            cheater.Twist = c =>
            {
                c.Look(0, .3f);
                c.Keys = Keys.Fire;
                cheater.Net.Me.Ammo = 0xFFFFFFFF;
                cheater.Net.Me.Cool = 0;
                cheater.Net.Me.Reload = 0;
                return c;
            };
            int own = cheater.Shots;
            Observe(4, out _, out int seen);
            own = cheater.Shots-own;
            Check(own > seen*2, $"forged magazine and cooldown: the client believes in {own} shots, the server allowed {seen}");
            // Teleport in the own memory.
            cheater.Twist = null;
            Wait(.3);
            V3 real = cheater.Net.Me.Pos;
            for (int i = 0; i < 30; i++)
            {
                cheater.Net.Me.Pos = real+new V3(12, 3, 0);
                Wait(.03);
            }
            Wait(.5);
            honest.Net.Sample(cheater.Net.Room.You, out _, out V3 shown, out _, out _, out _);
            Check((shown-real).Length < 1.5f && (cheater.Net.Me.Pos-real).Length < 1.5f, $"forged position: body stays within {(shown-real).Length:0.00} m");
        }

        static void Garbage()
        {
            var r = new Random(3);
            using (var u = new UdpClient())
            {
                u.Connect("127.0.0.1", (int)Get("port", 27960));
                for (int i = 0; i < 20000; i++)
                {
                    var b = new byte[r.Next(0, 1300)];
                    r.NextBytes(b);
                    // Every known packet type, so that the parsers behind the first check are reached as well.
                    if (b.Length > 0 && i%4 != 0) b[0] = (byte)(1+i%5);
                    u.Send(b, b.Length);
                    if (i%200 != 0) continue;
                    foreach (var p in crowd) p.Update(Now);
                    System.Threading.Thread.Sleep(1);
                }
            }
            Wait(1);
            Check(honest.Net.Line == LineState.Online && honest.Net.Playing, "20000 random packets: server and match go on");
            var d = new Dialer("127.0.0.1", (int)Get("port", 27960), Tables.Version+1, Tables.Content, null, q => { }, q => { });
            Pump(3, () =>
            {
                d.Update(Now);
                d.Flush(Now);
                return d.State == DialState.Failed;
            }, crowd);
            Check(d.State == DialState.Failed && d.Refusal != Refusal.None, "other protocol version is refused: "+d.Error);
            d.Dispose();
            var k = new Dialer("127.0.0.1", (int)Get("port", 27960), Tables.Version, Tables.Content, new string('0', 32), q => { }, q => { });
            Pump(3, () =>
            {
                k.Update(Now);
                k.Flush(Now);
                return k.State == DialState.Failed;
            }, crowd);
            Check(k.State == DialState.Failed, "server with another key than before is not trusted: "+k.Error);
            k.Dispose();
        }

        static void Protocol()
        {
            var r = new Random(4);
            // Genuine connection, senseless contents.
            var z = Enter("Fuzz", 9);
            crowd = new[] { honest, cheater, z };
            for (int i = 0; i < 400 && z.Net.Line == LineState.Online; i++)
            {
                var b = new byte[r.Next(1, 200)];
                r.NextBytes(b);
                b[0] = (byte)r.Next(0, 40);
                if (b[0] == (byte)Up.Forget) b[0] = 99;
                z.Net.Raw(b);
                if (i%10 == 0) Wait(.02);
            }
            Until(() => z.Net.Line != LineState.Online, 3);
            Check(z.Net.Line != LineState.Online, "senseless messages end the connection: "+z.Net.Error);
            Check(honest.Net.Line == LineState.Online && honest.Net.Playing, "the others keep playing");
            z.Net.Dispose();
            crowd = new[] { honest, cheater };
        }
    }
}
