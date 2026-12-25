using System;
using System.Collections;
using System.Diagnostics;
using System.Linq;
using Nexus.Net;
using UnityEngine;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>
    /// The online part of the walkthrough. It presses the real buttons, talks over real UDP sockets and plays against a second network
    /// client. Without more arguments that client runs in this process against a server on a thread of this process. With
    /// -nexus-server address it joins a server that was started separately, where a separate client process waits, see Server/test.py.
    /// </summary>
    public sealed partial class Walkthrough
    {
        /// <summary>Second player: the same network client, steered by the bot brain.</summary>
        sealed class Guest
        {
            public readonly Client Net;
            public string Result;
            readonly Pilot pilot;

            public Guest(int port, string name)
            {
                Net = new Client(new ClientConfig { Port = port, Name = name });
                pilot = new Pilot(Net, 77);
                Net.Input = pilot.Think;
                Net.Connect(NetPlay.I.Now);
            }

            public void Update()
            {
                Net.Update(NetPlay.I.Now);
                foreach (var e in Net.Events) if (e.Type == Down.Result) Result = Table(Net, e.Text);
                Net.Events.Clear();
            }
        }

        /// <summary>Plays with the same information a person gets over the network.</summary>
        sealed class Pilot
        {
            readonly Client net;
            readonly System.Random random;
            readonly Seen[] seen = new Seen[Match.Max];
            Brain brain;
            Arena arena;
            bool alive;

            public Pilot(Client c, int seed)
            {
                net = c;
                random = new System.Random(seed);
            }

            public Cmd Think()
            {
                if (arena != net.Arena)
                {
                    arena = net.Arena;
                    brain = new Brain(arena, new Finder(arena.Nav), random.Next(), .75f);
                }
                if (net.Alive && !alive) brain.Reset(net.Me.Yaw*(2*Mathf.PI/65536));
                alive = net.Alive;
                int n = 0;
                for (int i = 0; i < Match.Max; i++)
                {
                    if (i == net.Room.You || net.Mates[i] == null || !net.Sample(i, out Ent e, out V3 p, out _, out _, out _)) continue;
                    seen[n++] = new Seen { Id = i, Alive = e.Has(Nexus.Net.Look.Alive), Team = net.Mates[i].Team, Pos = p, Height = Tables.Kinds[(int)net.Mates[i].Kind].Height };
                }
                byte team = net.Self?.Team ?? 0;
                V3 goal = default;
                bool zone = net.Mode.Id == "dom" && Match.ZoneFor(arena, net.Board, team, net.Room.You, net.Me.Pos, out goal);
                return brain.Think(net.Me, net.Room.You, team, net.Mode.Teams != 0, Tables.Kinds[0], seen, n, zone, goal);
            }
        }

        static string Table(Client c, string id) => id+" "+c.Board.ScoreA+":"+c.Board.ScoreB+" "+string.Join(" ", c.Mates.Where(m => m != null && m.Kind == Kind.Person).Select(m => m.Slot+":"+m.Kills+"/"+m.Deaths+"/"+m.Score));

        readonly Stopwatch real = Stopwatch.StartNew();
        double paced;
        Guest guest;

        /// <summary>Servers count real seconds, the simulation can be faster than that. This keeps both together.</summary>
        IEnumerator Beat()
        {
            paced = Math.Max(paced+Time.unscaledDeltaTime, real.Elapsed.TotalSeconds-.1);
            int ms = (int)((paced-real.Elapsed.TotalSeconds)*1000);
            if (ms > 1 && Application.isBatchMode) System.Threading.Thread.Sleep(ms);
            guest?.Update();
            yield return null;
        }

        IEnumerator For(Func<bool> done, float seconds)
        {
            double end = real.Elapsed.TotalSeconds+seconds;
            while (!done() && real.Elapsed.TotalSeconds < end) yield return Beat();
        }

        /// <summary>
        /// Everything of a kind from top to bottom of the hierarchy, so the first one of a list on the screen is the first here as well. The engine hands them out in
        /// an order that is another one in every run, and whoever takes the first of those presses now this button and now that one.
        /// </summary>
        static System.Collections.Generic.IEnumerable<T> InOrder<T>() where T : Component => FindObjectsByType<T>(FindObjectsSortMode.None).OrderBy(x => Branch(x.transform), StringComparer.Ordinal);
        static string Branch(Transform t) => (t.parent ? Branch(t.parent) : t.gameObject.scene.name+"/")+(char)(' '+t.GetSiblingIndex());

        static Button Find(string label)
        {
            foreach (var b in InOrder<Button>())
                foreach (var t in b.GetComponentsInChildren<Text>()) if (t.text == Loc.T(label)) return b;
            return null;
        }

        IEnumerator Press(string label, float wait = .4f)
        {
            yield return For(() => Find(label), 3);
            var b = Find(label);
            if (b) b.onClick.Invoke();
            else Check($"the button {label} is there", false);
            yield return For(() => false, wait);
        }

        static string Argument(string name)
        {
            var a = Device.Args;
            int i = Array.IndexOf(a, name);
            return i >= 0 && i+1 < a.Length ? a[i+1] : null;
        }

        IEnumerator Online()
        {
            yield return For(() => false, 2);
            if (Argument("-nexus-loc") == "de") Loc.Use("de");
            string server = Argument("-nexus-server");
            yield return Press("More modes");
            yield return Press("Online");
            Check("the title menu opens the online game", NetPlay.Active && NetPlay.I.Screens.Page == "home");
            yield return Shot("online_home");
            if (server != null) yield return Separate(server);
            else
            {
                yield return Rehearse();
                yield return Hosted();
            }
            yield return Press("Back", 1);
            Check("the title menu is back", !NetPlay.Active && Hud.Screen == "title" && Game.State == Mode.Menu);
            Check("the single player hero is back", Game.Hero && Game.Hero.gameObject.activeSelf);
        }

        // ---- practice: server on a thread, bots, no network
        IEnumerator Rehearse()
        {
            NetPlay.Tune = c =>
            {
                c.LobbySeconds = 1;
                c.CountdownSeconds = 2;
                c.ResultSeconds = 4;
                c.MatchSeconds = 14;
            };
            long credits = Game.Profile.Credits;
            yield return Press("Practice with bots");
            yield return For(() => NetPlay.I.Net?.Line == LineState.Online, 12);
            Check("practice starts its own server", NetPlay.I.Net?.Line == LineState.Online);
            yield return Shot("online_practice_menu");
            var net = NetPlay.I.Net;
            foreach (string mode in new[] { "Domination", "Breakwater" })
            {
                yield return Press(mode);
                yield return Press("Start");
                yield return For(() => net.Room != null, 4);
                Check($"{mode}: a room opens", net.Room != null);
                yield return Shot("online_room_"+net.Mode.Id);
                yield return Press("Start the match");
                yield return Fight_(net, mode, "practice_"+net.Mode.Id, 45);
                Check($"{mode}: practice pays nothing", NetPlay.I.Result?.N == 0 && Game.Profile.Credits == credits);
                yield return Press("Leave the room");
                yield return For(() => net.Room == null, 4);
            }
            yield return Press("Disconnect");
        }

        /// <summary>Plays one match through the Unity client and checks what it shows.</summary>
        IEnumerator Fight_(Client net, string name, string shot, float seconds)
        {
            var play = NetPlay.I;
            yield return For(() => play.InMatch && net.Board.Phase != Phase.Lobby, 12);
            Check($"{name}: the match starts", play.InMatch && play.Set);
            play.Pilot = new Pilot(net, 5).Think;
            yield return For(() => net.Board.Phase == Phase.Live, 8);
            int shown = 0, shots = 0, most = 0;
            float far = 0, apart = 0;
            bool named = false, one = false, two = false;
            Vector3 start = play.Own ? play.Own.transform.position : default;
            var acted = net.Acted;
            net.Acted = (d, c) =>
            {
                if (d.Fired || d.Swung) shots++;
                acted(d, c);
            };
            double begun = real.Elapsed.TotalSeconds;
            while (play.Result == null && real.Elapsed.TotalSeconds-begun < seconds)
            {
                yield return Beat();
                if (!play.InMatch) continue;
                shown = play.Bodies.Count(b => b && b.Alive);
                most = Mathf.Max(most, shown);
                if (play.Own && play.Own.Alive && net.Alive)
                {
                    far = Mathf.Max(far, (play.Own.transform.position-start).magnitude);
                    apart = Mathf.Max(apart, (play.Own.transform.position-ArenaSet.P(net.Me.Pos)).magnitude);
                }
                named |= FindObjectsByType<Text>(FindObjectsSortMode.None).Any(t => t.text.StartsWith("Bot "));
                double t = real.Elapsed.TotalSeconds-begun;
                if (!one && t > 3 && net.Alive)
                {
                    one = true;
                    yield return Shot(shot);
                }
                if (two || t < 7 || !net.Alive) continue;
                two = true;
                Controls.Keep("map", true);
                yield return Beat();
                yield return Beat();
                yield return Shot(shot+"_board");
                Controls.Keep("map", false);
            }
            Check($"{name}: others are visible ({most} bodies)", most >= 2);
            Check($"{name}: computer players are marked", named || net.Mates.All(m => m == null || !m.Bot));
            Check($"{name}: the own body moves ({far:0} m) and shoots ({shots})", far > 4 && shots > 3);
            Check($"{name}: picture and prediction stay together ({apart:0.00} m)", apart < 1.2f);
            Check($"{name}: prediction error is small (mean {net.ErrorSum/Math.Max(1, net.Compared):0.0000} m, max {net.ErrorMax:0.00} m)", net.Compared > 50 && net.ErrorSum/net.Compared < .02);
            Check($"{name}: the match ends with a result", play.Result != null);
            yield return For(() => play.Screens.Page == "result", 3);
            Check($"{name}: the result page opens", play.Screens.Page == "result");
            yield return Shot(shot+"_result");
            play.Pilot = null;
        }

        // ---- a server in this process, and a second client over UDP
        IEnumerator Hosted()
        {
            int port = 20000+new System.Random().Next(20000);
            NetPlay.Tune = c =>
            {
                c.Port = port;
                c.Local = true;
                c.KeyBits = 1024;
                c.CountdownSeconds = 2;
                c.ResultSeconds = 5;
                c.MatchSeconds = 22;
                c.Folder += "_auto_"+port;
            };
            yield return Press("Host on this PC");
            yield return For(() => NetPlay.I.Net?.Line == LineState.Online, 15);
            var net = NetPlay.I.Net;
            Check("this computer hosts a server", net?.Line == LineState.Online && net.Counts);
            yield return Shot("online_menu");
            guest = new Guest(port, "Wren");
            yield return Press("Team Deathmatch");
            yield return Press("Private room");
            yield return For(() => net.Room != null && guest.Net.Line == LineState.Online, 6);
            Check("a private room has a code", net.Room != null && net.Room.Code.Length >= 4);
            guest.Net.Join(net.Room.Code);
            yield return For(() => net.Room.Members.Count == 2, 5);
            Check("a second client joins with the code", net.Room.Members.Count == 2);
            guest.Net.Chat(Channel.Room, "ready");
            yield return For(() => false, .5f);
            yield return Shot("online_room");
            yield return Press("Start the match");
            yield return Fight_(net, "hosted match", "online_match", 60);
            string mine = NetPlay.I.Result != null ? Table(net, NetPlay.I.Result.Value.Text) : "none";
            yield return For(() => guest.Result != null, 3);
            Check($"both clients have the same result ({mine})", mine == guest.Result);
            Check("the server pays both", net.Credits > 500 && guest.Net.Credits > 500);
            yield return Press("Continue");
            yield return For(() => net.Room != null && !net.Room.Playing, 9);
            Check("the room is back in the lobby", net.Room != null && !net.Room.Playing && NetPlay.I.Screens.Page == "room");
            yield return Press("Leave the room");
            yield return Social(net);
            yield return Press("Disconnect", 1);
            guest.Net.Quit(NetPlay.I.Now);
            guest.Net.Dispose();
            guest = null;
        }

        IEnumerator Social(Client net)
        {
            yield return Press("Friends and party");
            net.Friend(FriendOp.Ask, guest.Net.AccountId);
            yield return For(() => guest.Net.Friends.Count > 0, 3);
            guest.Net.Friend(FriendOp.Accept, net.AccountId);
            yield return Press("New party");
            yield return For(() => net.PartyCode != "" && net.Friends.Count > 0, 3);
            Check("friends and party work through the menu", net.PartyCode != "" && net.Friends.Count == 1 && net.Friends[0].Online);
            yield return Shot("online_friends");
            yield return Press("Back");
            yield return Press("Trade");
            yield return Press("Shop");
            yield return Shot("online_shop");
            long before = net.Credits;
            yield return Press("Buy", 1);
            Check($"buying costs online credits ({before} to {net.Credits})", net.Credits < before);
            yield return Press("My items");
            yield return Press("Sell");
            yield return Shot("online_sell");
            yield return Press("Put up for auction", 1);
            yield return Press("Auctions", 1);
            Check("the auction is listed", net.Auctions.Count == 1 && net.Auctions[0].Mine);
            yield return Shot("online_auctions");
            yield return Press("Back");
        }

        // ---- a server and a second client in other processes
        IEnumerator Separate(string address)
        {
            NetPlay.I.Book.name = "Kite";
            var field = InOrder<InputField>().FirstOrDefault(f => f.characterLimit == 80);
            Check("the address can be typed", field);
            if (!field) yield break;
            field.text = address;
            yield return Press("Connect");
            yield return For(() => NetPlay.I.Net?.Line == LineState.Online, 10);
            var net = NetPlay.I.Net;
            Check("the separate server lets this client in", net?.Line == LineState.Online);
            if (net?.Line != LineState.Online) yield break;
            string mode = Argument("-nexus-mode") ?? "tdm";
            yield return Press(ModeDef.All[ModeDef.IndexOf(mode)].Name);
            yield return Press("Quick match");
            yield return For(() => net.Room != null, 10);
            Check("quick match finds a room", net.Room != null);
            yield return For(() => net.Room != null && net.Room.Members.Count >= 2, 10);
            Check("the other person is in the same room", net.Room != null && net.Room.Members.Count >= 2);
            yield return Fight_(net, "separate server", "online_"+mode, 90);
            if (NetPlay.I.Result != null) UnityEngine.Debug.Log("RESULT "+Table(net, NetPlay.I.Result.Value.Text));
            yield return Press("Leave the room");
            yield return For(() => net.Room == null, 4);
            yield return Press("Disconnect", 1);
        }
    }
}
