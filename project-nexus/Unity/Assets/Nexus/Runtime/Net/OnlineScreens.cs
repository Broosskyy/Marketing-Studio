using System;
using System.Collections.Generic;
using System.Net.NetworkInformation;
using System.Net.Sockets;
using Nexus.Net;
using UnityEngine;
using Event = Nexus.Net.Event;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>
    /// Menus of the online game: server choice, search and rooms, result, and the overlay during a match. The pages for friends, trade
    /// and auctions are in OnlineSocial.cs. A page is drawn new when something it shows has changed.
    /// </summary>
    public sealed partial class OnlineScreens : MonoBehaviour
    {
        NetPlay play;
        RectTransform root, area;
        string page = "home", drawn = "", note = "", chat = "";
        bool overlay, dirty = true, seen = true;
        int mode = -1, rules;
        float noteUntil;
        Text status, noteT, timer;
        readonly List<InputField> fields = new List<InputField>();
        string address, code = "";

        /// <summary>True while a menu covers the match and takes the input.</summary>
        public bool Open => overlay || Hud.Blocking || !play.InMatch || play.Result != null && !seen;
        public string Page => drawn;
        Client Net => play.Net;
        bool Practice => play.Mode == NetPlay.Kind_.Practice;

        public static OnlineScreens Make(NetPlay p)
        {
            var s = Kit.Child(p.transform, "OnlineScreens").gameObject.AddComponent<OnlineScreens>();
            s.play = p;
            s.address = p.Book.last;
            s.root = Ui.Box(Ui.Canvas(s.transform, "Online", 15).transform, "screens").Fill();
            return s;
        }

        // ---- events and choice of the page
        public void On(Event e)
        {
            switch (e.Type)
            {
                case Down.Note: Tell(NetHud.Patterned(e)); break;
                case Down.Chat: Heard(e.Arg.Substring(e.Arg.IndexOf('|')+1)+": "+e.Text); break;
                case Down.Result: seen = false; dirty = true; break;
                case Down.EcoResult: Tell(e.Flag ? Loc.T("Done") : Loc.T(Capital(e.Text))); Fresh(); break;
                case Down.Welcome:
                case Down.Profile:
                case Down.Room:
                case Down.NoRoom:
                case Down.Roster:
                case Down.Queued:
                case Down.Party:
                case Down.Friends:
                case Down.Auctions:
                case Down.Offers: dirty = true; break;
            }
        }

        static string Capital(string s) => string.IsNullOrEmpty(s) ? "" : char.ToUpperInvariant(s[0])+s.Substring(1);

        void Tell(string text)
        {
            note = text;
            noteUntil = Time.unscaledTime+5;
        }

        void Heard(string text)
        {
            chat += (chat == "" ? "" : "\n")+text;
            var rows = chat.Split('\n');
            if (rows.Length > 7) chat = string.Join("\n", rows, rows.Length-7, 7);
            dirty = true;
        }

        string Wanted()
        {
            if (!NetPlay.Supported) return "none";
            if (play.Problem != null) return "problem";
            if (play.Mode == NetPlay.Kind_.None) return "home";
            if (Net == null || Net.Line == LineState.Connecting || Net.Line == LineState.Offline) return "wait";
            if (play.Result != null && !seen && Net.Board.Phase != Phase.Countdown) return "result";
            if (play.InMatch) return overlay ? "pause" : "";
            if (Net.Room != null && page != "friends") return "room";
            return page == "friends" || page == "market" ? page : "menu";
        }

        void Update()
        {
            if (Controls.Raw("pause") && play.InMatch && !Hud.Blocking) Toggle();
            if (!play.InMatch) overlay = false;
            if (play.Result == null) seen = true;
            string want = Hud.Blocking ? "" : Wanted();
            if (want != drawn || dirty && want != "" && !Typing) Draw(want);
            if (status) status.text = Status();
            if (timer) timer.text = Clock();
            if (noteT && noteT.text != Shown) noteT.text = Shown;
        }

        /// <summary>A page is not drawn new under the hands of somebody who types.</summary>
        bool Typing => fields.Exists(f => f && f.isFocused);
        string Shown => Time.unscaledTime < noteUntil ? note : "";

        public void Toggle()
        {
            overlay = !overlay;
            dirty = true;
            Sfx.Ui(overlay ? "ui_open" : "ui_back", .5f);
        }

        void Go(string p)
        {
            page = p;
            dirty = true;
        }

        void Draw(string want)
        {
            dirty = false;
            drawn = want;
            status = timer = noteT = null;
            fields.Clear();
            Ui.Wipe(root);
            if (want == "") return;
            bool room = play.Set && want != "problem";
            Ui.Flat(root, new Color(.02f, .035f, .055f, room ? .66f : .9f), true).Fill();
            area = Ui.Box(root, "area").Fill(118, 90, 90, 70);
            noteT = NetHud.Plain(Ui.Text(root, "", 28, Ui.Amber, TextAnchor.LowerLeft, false, true, true)).At(0, 0, 122, 40, 1500, 36);
            switch (want)
            {
                case "none": None(); break;
                case "home": Home(); break;
                case "wait": Wait(); break;
                case "problem": Trouble(); break;
                case "menu": Menu(); break;
                case "room": Room(); break;
                case "result": Outcome(); break;
                case "pause": Overlay(); break;
                case "friends": FriendsPage(); break;
                case "market": MarketPage(); break;
            }
        }

        // ---- building blocks
        void Title(string text, string under = "")
        {
            Ui.Text(area, text, 76, Ui.Cream, TextAnchor.UpperLeft, true, true, true).At(0, 1, 0, 0, 1200, 90);
            if (under != "") NetHud.Plain(Ui.Text(area, under, 28, Ui.Muted, TextAnchor.UpperLeft, false, false, true)).At(0, 1, 4, -92, 1300, 36);
        }

        Ui.Btn B(string text, string icon, float x, float y, float w, Action act, Transform p = null)
        {
            var b = Ui.Button(p ? p : area, text, act, icon, 28);
            b.R.At(0, 1, x, -y, w, 60);
            return b;
        }

        Text T(string text, int size, Color c, float x, float y, float w, float h, Transform p = null, TextAnchor a = TextAnchor.UpperLeft) => NetHud.Plain(Ui.Text(p ? p : area, text, size, c, a, false, false, true)).At(0, 1, x, -y, w, h);

        /// <summary>A line to type in. done runs when the text is finished with the enter key or by leaving the field.</summary>
        InputField Field(string value, string hint, int limit, float x, float y, float w, Action<string> done, Action<string> enter = null)
        {
            var bg = Ui.Panel(area, new Color(.02f, .03f, .045f, .9f), true).At(0, 1, x, -y, w, 60);
            Ui.Frame(bg.transform, Ui.Line).Fill();
            var t = NetHud.Plain(Ui.Text(bg.transform, value, 28, Ui.Cream, TextAnchor.MiddleLeft, false, true)).Fill(20, 6, 20, 6);
            var h = Ui.Text(bg.transform, hint, 28, new Color(1, 1, 1, .32f)).Fill(20, 6, 20, 6);
            var f = bg.gameObject.AddComponent<InputField>();
            f.targetGraphic = bg;
            f.textComponent = t;
            f.placeholder = h;
            f.characterLimit = limit;
            f.lineType = InputField.LineType.SingleLine;
            f.caretColor = Ui.Amber;
            f.customCaretColor = true;
            f.selectionColor = new Color(1, .69f, .29f, .35f);
            f.text = value;
            f.onValueChanged.AddListener(s => done(s));
            f.onEndEdit.AddListener(s => done(s));
            if (enter != null) f.onSubmit.AddListener(s => enter(s));
            fields.Add(f);
            return f;
        }

        // ---- pages without a connection
        void None()
        {
            Title(Loc.T("Online"));
            T(Loc.T("The browser version cannot connect. Browsers do not let games open the network connections this mode needs. Please use the version for Windows or Linux."), 32, Ui.Cream, 0, 150, 1100, 160).Wrap();
            B(Loc.T("Back"), "arrow", 0, 340, 420, NetPlay.Close);
        }

        void Home()
        {
            Title(Loc.T("Online"), Loc.T("Matches on a server. Nothing here changes your single player save"));
            T(Loc.T("Your name"), 24, Ui.Muted, 4, 160, 400, 30);
            Field(play.Book.Name, "", 16, 0, 194, 520, s => play.Book.name = s);
            T(Loc.T("Address of the server"), 24, Ui.Muted, 4, 280, 400, 30);
            Field(address, "127.0.0.1", 80, 0, 314, 520, s => address = s, _ => Connect());
            Ui.Select(B(Loc.T("Connect"), "arrow", 0, 388, 520, Connect).R.gameObject);
            B(Loc.T("Host on this PC"), "rift", 0, 492, 520, () => Start_(play.HostHere));
            B(Loc.T("Practice with bots"), "gun", 0, 566, 520, () => Start_(play.Practice));
            B(Loc.T("Back"), "dash", 0, 670, 520, NetPlay.Close);
            if (Application.isMobilePlatform) T(Loc.T("On phones this mode needs a controller for now"), 28, Ui.Amber, 4, 750, 900, 36);
            float x = 700;
            Info(x, 194, "Connect", "Join a server of a friend or a community. There is no official server yet.");
            Info(x, 392, "Host on this PC", "Starts a server in the background. Others in the same network join with your address, you play along.");
            Info(x, 566, "Practice with bots", "Works without a network. Nothing is earned and nothing is kept.");
        }

        void Info(float x, float y, string head, string text)
        {
            Ui.Text(area, Loc.T(head), 34, Ui.Amber, TextAnchor.UpperLeft, true, true, true).At(0, 1, x, -y, 800, 44);
            T(Loc.T(text), 28, Ui.Cream, x, y+46, 860, 110).Wrap();
        }

        void Connect()
        {
            play.Book.last = address.Trim() == "" ? "127.0.0.1" : address.Trim();
            Start_(() => play.Join(play.Book.last));
        }

        void Start_(Action act)
        {
            play.Book.Save();
            page = "menu";
            chat = "";
            act();
        }

        void Wait()
        {
            Title(Loc.T(Practice ? "Preparing practice" : play.Mode == NetPlay.Kind_.Host ? "Starting the server" : "Connecting"), Practice ? "" : play.Mode == NetPlay.Kind_.Join ? play.Book.last : "");
            B(Loc.T("Cancel"), "dash", 0, 200, 420, play.Disconnect);
        }

        /// <summary>Text of a failure. A technical code after a colon stays as it is.</summary>
        static string Reason(string why)
        {
            int k = why.IndexOf(": ", StringComparison.Ordinal);
            return k < 0 ? Loc.T(Capital(why)) : Loc.T(Capital(why.Substring(0, k)))+" ("+why.Substring(k+2)+")";
        }

        void Trouble()
        {
            bool key = play.Problem.Contains("different key");
            Title(Loc.T("Not connected"));
            T(Reason(play.Problem), 32, Ui.Cream, 0, 130, 1200, 90).Wrap();
            float y = 260;
            if (key)
            {
                T(Loc.T("Either the server was set up again, or somebody pretends to be it. Ask its owner before you go on. Going on makes a new guest account there, the old one stays stored."), 28, Ui.Muted, 0, 200, 1150, 130).Wrap();
                y = 360;
                B(Loc.T("Go on with a new account"), "eye", 0, y, 520, () =>
                {
                    play.Book.Renew(play.Book.last);
                    Start_(() => play.Join(play.Book.last));
                });
                y += 74;
            }
            else if (play.Mode == NetPlay.Kind_.Join)
            {
                B(Loc.T("Try again"), "arrow", 0, y, 520, Connect);
                y += 74;
            }
            B(Loc.T("Back"), "dash", 0, y, 520, play.Forget);
        }

        // ---- connected, no room
        string Status() => Net == null ? "" : Practice ? Loc.T("Offline practice, nothing is earned") : Net.ServerName+"   "+Mathf.RoundToInt((float)Net.Ping*1000)+" ms";

        void Menu()
        {
            Title(Loc.T(Practice ? "Practice" : "Online"));
            status = T(Status(), 28, Ui.Muted, 4, 92, 1200, 36);
            T(Loc.T("Mode"), 24, Ui.Muted, 4, 150, 400, 30);
            float y = 184;
            for (int i = Practice ? 0 : -1; i < ModeDef.All.Length; i++)
            {
                int m = i;
                if (Practice && mode < 0) mode = 0;
                B(i < 0 ? Loc.T("Any mode") : Loc.T(ModeDef.All[i].Name), null, 0, y, 420, () =>
                {
                    mode = m;
                    dirty = true;
                }).Mark(mode == i);
                y += 68;
            }
            T(Loc.T(mode < 0 ? "The first room with a free place, in any mode" : ModeDef.All[mode].Text), 28, Ui.Cream, 470, 190, 520, 120).Wrap();
            T(Loc.T("Rules"), 24, Ui.Muted, 470, 318, 400, 30);
            for (int i = 0; i < Tables.Rules.Length; i++)
            {
                int k = i;
                B(Loc.T(Tables.Rules[i].Name), null, 470+i*256, 352, 244, () =>
                {
                    rules = k;
                    dirty = true;
                }).Mark(rules == i);
            }
            T(Loc.T(Tables.Rules[rules].Text), 26, Ui.Muted, 474, 424, 510, 80).Wrap();
            y = 526;
            if (Net.Queued)
            {
                timer = T("", 28, Ui.Amber, 474, y-32, 500, 34);
                Ui.Select(B(Loc.T("Stop the search"), "dash", 470, y, 500, Net.StopSearch).R.gameObject);
            }
            else Ui.Select(B(Loc.T(Practice ? "Start" : "Quick match"), "arrow", 470, y, 500, Find).R.gameObject);
            if (!Practice) Private(y);
            B(Loc.T("Disconnect"), "dash", 0, 700, 420, play.Disconnect);
            Profile_(1060, 184);
        }

        /// <summary>Choose a mode before the first connection, used by the co-op button of the main menu.</summary>
        public void Choose(string id)
        {
            for (int i = 0; i < ModeDef.All.Length; i++) if (ModeDef.All[i].Id == id) mode = i;
        }

        void Find()
        {
            if (Practice) Net.Create(mode, rules, -1, true);
            else Net.Quick(mode, rules);
        }

        void Private(float y)
        {
            B(Loc.T("Private room"), "lock", 470, y+74, 500, () => Net.Create(Mathf.Max(0, mode), rules, -1, true));
            Field(code, Loc.T("Room code"), 8, 470, y+174, 300, s => code = s.ToUpperInvariant(), _ => Net.Join(code.Trim()));
            B(Loc.T("Join"), null, 786, y+174, 184, () => Net.Join(code.Trim()));
        }

        void Profile_(float x, float y)
        {
            var p = Ui.Panel(area, Ui.Ink).At(0, 1, x, -y, 640, 330);
            NetHud.Plain(Ui.Text(p.transform, Net.Name ?? "", 44, Ui.Cream, TextAnchor.UpperLeft, true, true)).At(0, 1, 34, -26, 560, 54);
            if (Practice)
            {
                T(Loc.T("Works without a network. Nothing is earned and nothing is kept."), 28, Ui.Muted, 34, 100, 560, 120, p.transform).Wrap();
                return;
            }
            T(Loc.F("Level {0}", Net.Level), 28, Ui.Amber, 34, 88, 300, 34, p.transform);
            T(Loc.F("{0} credits", Loc.N(Net.Credits)), 28, Ui.Cream, 34, 132, 500, 34, p.transform);
            T(Loc.F("{0} matches, {1} won", Net.Matches, Net.Wins), 28, Ui.Cream, 34, 170, 500, 34, p.transform);
            B(Loc.T("Friends and party"), "emote", 30, 246, 300, () => Go("friends"), p.transform);
            B(Loc.T("Trade"), "bag", 344, 246, 266, () => Go("market"), p.transform);
            y += 360;
            if (play.Mode != NetPlay.Kind_.Host) return;
            T(Loc.T("Others in your network connect to"), 26, Ui.Muted, x+4, y, 640, 32);
            T(Lan(), 32, Ui.Cream, x+4, y+38, 640, 130);
        }

        /// <summary>Addresses of this computer in its local networks.</summary>
        static string Lan()
        {
            var l = new List<string>();
            try
            {
                foreach (var a in NetworkInterface.GetAllNetworkInterfaces())
                {
                    if (a.OperationalStatus != OperationalStatus.Up || a.NetworkInterfaceType == NetworkInterfaceType.Loopback) continue;
                    foreach (var u in a.GetIPProperties().UnicastAddresses) if (u.Address.AddressFamily == AddressFamily.InterNetwork && l.Count < 3) l.Add(u.Address.ToString());
                }
            }
            catch (Exception)
            {
                l.Clear();
            }
            return l.Count > 0 ? string.Join("\n", l) : Loc.T("See the network settings of this computer");
        }

        // ---- room
        string Clock()
        {
            if (Net?.Room == null) return Net != null && Net.Queued ? Loc.T("Searching") : "";
            double s = Net.Room.StartsAt-play.Now;
            return Net.Room.StartsAt < 0 ? Loc.T(Net.Room.Private ? "The host starts the match" : "Waiting for people") : Loc.F("Starts in {0}", Math.Max(0, (int)Math.Ceiling(s)));
        }

        void Room()
        {
            var r = Net.Room;
            Title(Loc.T(ModeDef.All[r.Mode].Name), Loc.T(Tables.Rules[r.Rules].Name)+", "+Loc.T(Arenas.Get(r.Arena).Name)+(Practice ? ", "+Loc.T("Offline practice") : ""));
            timer = Ui.Text(area, "", 40, Ui.Amber, TextAnchor.UpperLeft, true, true, true).At(0, 1, 4, -146, 700, 50);
            float y = 220;
            foreach (var (id, name) in r.Members)
            {
                T(name, 32, id == Net.AccountId ? Ui.Amber : Ui.Cream, 4, y, 500, 40);
                y += 44;
            }
            int free = r.Seats-r.Members.Count;
            if (r.Bots && free > 0) T(Loc.F("{0} places are filled with bots", free), 26, Ui.Muted, 4, y+4, 600, 34);
            y = 600;
            if (r.Private && r.Host) Ui.Select(B(Loc.T("Start the match"), "arrow", 0, y-74, 480, Net.Begin).R.gameObject);
            B(Loc.T("Leave the room"), "dash", 0, y, 480, Net.Leave);
            if (r.Private && !Practice) Shared(r);
            if (r.Private && r.Host) Options(r);
            if (!Practice) Talk(820, 470);
        }

        void Shared(RoomInfo r)
        {
            T(Loc.T("Room code"), 26, Ui.Muted, 824, 150, 400, 32);
            Ui.Text(area, r.Code, 64, Ui.Cream, TextAnchor.UpperLeft, true, true, true).At(0, 1, 820, -180, 600, 76);
        }

        void Options(RoomInfo r)
        {
            void Set(int m, int k, int a, bool b) => Net.Create(m, k, a, b);
            B(Loc.T(ModeDef.All[r.Mode].Name), "flag", 820, 280, 360, () => Set((r.Mode+1)%ModeDef.All.Length, r.Rules, -1, r.Bots));
            B(Loc.T(Tables.Rules[r.Rules].Name), "gear", 1196, 280, 300, () => Set(r.Mode, (r.Rules+1)%Tables.Rules.Length, r.Arena, r.Bots));
            var maps = ModeDef.All[r.Mode].Arenas;
            B(Loc.T(Arenas.Get(r.Arena).Name), "map", 820, 354, 360, () => Set(r.Mode, r.Rules, Arenas.IndexOf(maps[(Array.IndexOf(maps, Arenas.Get(r.Arena).Id)+1)%maps.Length]), r.Bots));
            if (!Practice) B(Loc.T(r.Bots ? "Bots: on" : "Bots: off"), "form", 1196, 354, 300, () => Set(r.Mode, r.Rules, r.Arena, !r.Bots));
        }

        void Talk(float x, float y)
        {
            T(chat, 26, Ui.Cream, x+4, y, 860, 250);
            Field("", Loc.T("Write to the room"), 160, x, y+262, 700, _ => { }, s =>
            {
                if (s.Trim() != "") Net.Chat(Channel.Room, s.Trim());
                dirty = true;
            });
        }

        // ---- result and overlay
        void Outcome()
        {
            var e = play.Result.Value;
            string head = e.Flag ? "Draw" : e.Flag2 ? "Victory" : "Defeat";
            Title(Loc.T(head), Net.Mode != null ? Loc.T(Net.Mode.Name)+", "+Loc.T(Net.Rules.Name) : "");
            var pay = Ui.Text(area, e.R > 0 ? Loc.F("+{0} credits   +{1} experience", Loc.N(e.N), Loc.N(e.B)) : Loc.T(Practice ? "Practice gives no reward" : "No reward for this match"), 34, Ui.Amber, TextAnchor.UpperLeft, true, true, true);
            pay.At(0, 1, 4, -138, 1100, 44);
            var t = Ui.Box(area, "table").At(0, 1, 0, -200, 1100, 600);
            NetHud.Table(t, Net, 1100);
            Ui.Select(B(Loc.T("Continue"), "arrow", 1180, 200, 420, () =>
            {
                seen = true;
                dirty = true;
            }).R.gameObject);
            B(Loc.T("Leave the room"), "dash", 1180, 274, 420, () =>
            {
                seen = true;
                Net.Leave();
            });
        }

        void Overlay()
        {
            Title(Loc.T("Menu"), Loc.T("The match goes on"));
            Ui.Select(B(Loc.T("Back to the match"), "arrow", 0, 170, 420, Toggle).R.gameObject);
            B(Loc.T("Settings"), "gear", 0, 244, 420, () => Hud.Open("settings", null));
            B(Loc.T("Leave the match"), "dash", 0, 318, 420, () =>
            {
                overlay = false;
                Net.Leave();
            });
            var t = Ui.Box(area, "table").At(0, 1, 480, -170, 1200, 700);
            NetHud.Table(t, Net, 1200, Practice ? (Action<Transform, Mate>)null : People);
        }

        /// <summary>Mute and report for one person of the match.</summary>
        void People(Transform row, Mate m)
        {
            var a = Ui.Button(row, Loc.T("Mute"), () => Net.Mute(m.Account, true), null, 20, TextAnchor.MiddleCenter);
            a.R.At(1, .5f, -106, 0, 96, 38, 1, .5f);
            var b = Ui.Button(row, Loc.T("Report"), () => Net.Report(m.Account, "behaviour"), null, 20, TextAnchor.MiddleCenter);
            b.R.At(1, .5f, -4, 0, 96, 38, 1, .5f);
        }
    }
}
