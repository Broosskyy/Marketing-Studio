using System.Collections.Generic;
using Nexus.Net;
using UnityEngine;
using Event = Nexus.Net.Event;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>
    /// Interface during an online match: score, clock, zones, health, ammunition, names over heads, who defeated whom, scoreboard and
    /// the state of the connection. Texts are only built again when their number changes.
    /// </summary>
    public sealed class NetHud : MonoBehaviour
    {
        sealed class Tag
        {
            public RectTransform Root;
            public Text Name;
            public Image Bar;
            public Mate Of;
        }

        sealed class Number
        {
            public Text T;
            int last = int.MinValue;
            public void Set(int v, string before = "", string after = "")
            {
                if (v == last) return;
                last = v;
                T.text = before+v+after;
            }
        }

        NetPlay play;
        Canvas canvas;
        RectTransform root, cross, zoneRow, board, feed;
        Image hit, health, shield, hurt;
        Text clock, middle, sub, mode, gun, line, left, right, dashes;
        readonly Number healthN = new Number(), ammo = new Number(), leftN = new Number(), rightN = new Number(), ping = new Number();
        readonly Image[] marks = new Image[4], zones = new Image[3];
        readonly Tag[] tags = new Tag[Match.Max];
        readonly List<(GameObject o, float until)> lines = new List<(GameObject, float)>();
        float hitUntil, hurtUntil, sayUntil, boardNext;
        int second = -1, shownGun = -1, count = -1;
        RoomInfo shownRoom;
        string killerName, said = "";

        public static NetHud Make(NetPlay p)
        {
            var h = Kit.Child(p.transform, "NetHud").gameObject.AddComponent<NetHud>();
            h.play = p;
            h.Build();
            return h;
        }

        /// <summary>User text never runs as rich text.</summary>
        public static Text Plain(Text t)
        {
            t.supportRichText = false;
            return t;
        }

        static Image Bar(Transform p, Color c, float x, float y, float w, float h, out Image fill)
        {
            var b = Ui.Flat(p, new Color(.03f, .045f, .065f, .62f)).At(0, 0, x, y, w, h);
            fill = Ui.Flat(b.transform, c).Fill(1.5f, 1.5f, 1.5f, 1.5f);
            fill.R().pivot = new Vector2(0, .5f);
            return b;
        }

        static void Scale(Image i, float k)
        {
            var s = i.transform.localScale;
            s.x = Mathf.Clamp01(k);
            i.transform.localScale = s;
        }

        void Build()
        {
            canvas = Ui.Canvas(transform, "NetPlay", 12);
            root = Ui.Box(canvas.transform, "match").Fill();
            DamageNumbers.Make(Ui.Box(root, "numbers").Fill());
            var dark = new Color(.02f, .03f, .045f, .5f);
            Ui.Img(root, Ui.Soft, dark).At(0, 0, 250, 96, 860, 300, .5f, .5f);
            Ui.Img(root, Ui.Soft, dark).At(1, 0, -190, 96, 760, 320, .5f, .5f);
            Ui.Img(root, Ui.Soft, dark).At(.5f, 1, 0, -60, 1000, 260, .5f, .5f);
            hurt = Ui.Img(root, Ui.Arc, Ui.Coral).At(.5f, .5f, 0, 0, 300, 300);
            hurt.type = Image.Type.Filled;
            hurt.fillMethod = Image.FillMethod.Radial360;
            hurt.fillOrigin = 2;
            hurt.fillAmount = .14f;
            Cross();
            Score();
            Vitals();
            middle = Ui.Text(root, "", 96, Ui.Cream, TextAnchor.MiddleCenter, true, true, true).At(.5f, .5f, 0, 210, 1400, 110);
            sub = Plain(Ui.Text(root, "", 34, Ui.Cream, TextAnchor.MiddleCenter, false, true, true).At(.5f, .5f, 0, 138, 1400, 44));
            feed = Ui.Box(root, "feed").At(1, 1, -58, -110, 620, 300);
            line = Ui.Text(canvas.transform, "", 28, Ui.Amber, TextAnchor.UpperLeft, false, true, true).At(0, 1, 58, -44, 700, 36);
            ping.T = Ui.Text(root, "", 22, Ui.Muted, TextAnchor.UpperLeft, false, false, true).At(0, 1, 58, -84, 400, 28);
            Hud.Between(canvas, (RectTransform)root.Find("vitals"), (RectTransform)root.Find("gun"), line, ping.T);
            board = Ui.Box(canvas.transform, "board").At(.5f, .5f, 0, 0, 1240, 760);
            board.gameObject.SetActive(false);
            root.gameObject.SetActive(false);
        }

        void Cross()
        {
            cross = Ui.Box(root, "cross").At(.5f, .5f, 0, 0, 10, 10);
            for (int i = 0; i < 4; i++)
            {
                marks[i] = Ui.Flat(cross, new Color(1, .97f, .9f, .92f)).At(.5f, .5f, 0, 0, i < 2 ? 11 : 2.4f, i < 2 ? 2.4f : 11);
                marks[i].gameObject.AddComponent<Outline>().effectColor = new Color(0, 0, 0, .35f);
            }
            Ui.Img(cross, Ui.Disc, new Color(1, .97f, .9f, .9f)).At(.5f, .5f, 0, 0, 5, 5);
            hit = Ui.Glyph(cross, "form", Ui.Cream).At(.5f, .5f, 0, 0, 52, 52);
            hit.gameObject.SetActive(false);
        }

        void Score()
        {
            clock = Ui.Text(root, "", 50, Ui.Cream, TextAnchor.UpperCenter, true, true, true).At(.5f, 1, 0, -34, 200, 60);
            left = Ui.Text(root, "", 66, Ui.Teal, TextAnchor.UpperRight, true, true, true).At(.5f, 1, -120, -24, 220, 76, 1, 1);
            right = Ui.Text(root, "", 66, Ui.Coral, TextAnchor.UpperLeft, true, true, true).At(.5f, 1, 120, -24, 220, 76, 0, 1);
            leftN.T = left;
            rightN.T = right;
            mode = Ui.Text(root, "", 24, Ui.Muted, TextAnchor.UpperCenter, false, true, true).At(.5f, 1, 0, -96, 900, 30);
            zoneRow = Ui.Box(root, "zones").At(.5f, 1, 0, -134, 240, 60);
            for (int i = 0; i < 3; i++)
            {
                var b = Ui.Img(zoneRow, Ui.Disc, new Color(.045f, .065f, .09f, .8f)).At(.5f, .5f, (i-1)*76, 0, 56, 56, .5f, .5f);
                zones[i] = Ui.Img(b.transform, Ui.Arc, Ui.Cream).Fill();
                zones[i].type = Image.Type.Filled;
                zones[i].fillMethod = Image.FillMethod.Radial360;
                zones[i].fillOrigin = 2;
                Ui.Text(b.transform, ((char)('A'+i)).ToString(), 28, Ui.Cream, TextAnchor.MiddleCenter, true, true).Fill();
            }
        }

        void Vitals()
        {
            var v = Ui.Box(root, "vitals").At(0, 0, 58, 52, 430, 110);
            Bar(v, Ui.Teal, 96, 48, 322, 8, out shield);
            Bar(v, Ui.Cream, 96, 24, 322, 18, out health);
            healthN.T = Ui.Text(v, "", 46, Ui.Cream, TextAnchor.LowerLeft, true, true, true).At(0, 0, 0, 14, 90, 56);
            dashes = Ui.Text(v, "", 24, Ui.Teal, TextAnchor.LowerLeft, false, true, true).At(0, 0, 96, 62, 322, 28);
            var g = Ui.Box(root, "gun").At(1, 0, -58, 48, 420, 120);
            ammo.T = Ui.Text(g, "", 76, Ui.Cream, TextAnchor.LowerRight, true, true, true).At(1, 0, 0, 24, 260, 80);
            gun = Ui.Text(g, "", 26, Ui.Amber, TextAnchor.LowerRight, false, true, true).At(1, 0, 0, 0, 400, 30);
        }

        // ---- events
        public void On(Event e)
        {
            var n = play.Net;
            switch (e.Type)
            {
                case Down.Hit:
                    hitUntil = Time.unscaledTime+.16f;
                    hit.color = e.Flag2 ? Ui.Coral : e.Flag ? Ui.Amber : Ui.Cream;
                    break;
                case Down.Hurt:
                    Turn(e.A);
                    break;
                case Down.Kill:
                    Kill(e);
                    break;
                case Down.Say:
                    Say(Loc.F(Mine(e.Text), e.Arg));
                    break;
                case Down.Note:
                    Feed(Patterned(e), Ui.Amber);
                    break;
                case Down.Chat:
                    Feed(e.Arg.Substring(e.Arg.IndexOf('|')+1)+": "+e.Text, Ui.Cream);
                    break;
                case Down.Room:
                    killerName = null;
                    break;
            }
            if (n?.Room == null) board.gameObject.SetActive(false);
        }

        /// <summary>Text of a message with up to three parts, which the server separates by a line.</summary>
        public static string Patterned(Event e) => Loc.F(e.Text, ((e.Arg ?? "")+"||").Split('|'));

        /// <summary>Messages name the teams, the interface shows friend and foe.</summary>
        string Mine(string text)
        {
            int own = play.Net.Self?.Team ?? 0;
            if (text.StartsWith("Team Teal took")) return own == 0 ? "Your team took zone {0}" : "The opponents took zone {0}";
            if (text.StartsWith("Team Coral took")) return own == 1 ? "Your team took zone {0}" : "The opponents took zone {0}";
            return text;
        }

        void Say(string text)
        {
            said = text;
            sayUntil = Time.unscaledTime+2.6f;
        }

        void Turn(int from)
        {
            hurtUntil = Time.unscaledTime+.9f;
            var b = from < Match.Max ? play.Bodies[from] : null;
            if (!b || !Cam.View) return;
            Vector3 d = Cam.View.transform.InverseTransformDirection(b.Center-Cam.Position);
            hurt.transform.localRotation = Quaternion.Euler(0, 0, -Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg+25);
        }

        void Kill(Event e)
        {
            var n = play.Net;
            Mate v = e.A < Match.Max ? n.Mates[e.A] : null, by = e.B < Match.Max ? n.Mates[e.B] : null;
            if (v == null) return;
            string with = e.N == Tables.Blade ? Loc.T("Blade") : e.N < Tables.Guns.Length ? Catalog.Get(Tables.Guns[e.N].Id).Name : "";
            Feed((by != null && by != v ? Label(by)+"  ›  " : "")+Label(v)+(with != "" ? "   "+with : "")+(e.Flag ? "  +" : ""), by == n.Self ? Ui.Amber : v == n.Self ? Ui.Coral : Ui.Cream);
            if (v == n.Self) killerName = by != null && by != v ? Label(by) : null;
        }

        /// <summary>Name of somebody. Computer players are always marked.</summary>
        public static string Label(Mate m) => m.Kind != Kind.Person ? Loc.T(Tables.Kinds[(int)m.Kind].Name) : m.Bot ? Loc.F("Bot {0}", m.Name) : m.Name;

        void Feed(string text, Color c)
        {
            if (lines.Count >= 6) Drop();
            var t = Plain(Ui.Text(feed, text, 24, c, TextAnchor.UpperRight, false, true, true)).At(1, 1, 0, -lines.Count*32, 620, 30);
            lines.Add((t.gameObject, Time.unscaledTime+6));
        }

        void Drop()
        {
            Destroy(lines[0].o);
            lines.RemoveAt(0);
            for (int i = 0; i < lines.Count; i++) lines[i].o.GetComponent<Text>().At(1, 1, 0, -i*32, 620, 30);
        }

        // ---- every frame
        public void Tick(float dt)
        {
            var n = play.Net;
            bool on = play.InMatch && play.Screens.Page == "";
            if (root.gameObject.activeSelf != on) root.gameObject.SetActive(on);
            Connection(n);
            while (lines.Count > 0 && Time.unscaledTime > lines[0].until) Drop();
            bool list = on && !play.Screens.Open && (Controls.Held("map") || n.Board.Phase == Phase.Result);
            Board_(list);
            if (!on) return;
            Head(n);
            Body(n);
            Reticle(n);
            for (int i = 0; i < Match.Max; i++) Name(i);
        }

        void Connection(Client n)
        {
            string s = n.Line == LineState.Reconnecting ? "Connection lost. Trying to return" : play.Mode == NetPlay.Kind_.Practice && play.Screens.Page == "" ? "Offline practice" : "";
            if (line.text != Loc.T(s)) line.text = Loc.T(s);
            ping.Set(Mathf.RoundToInt((float)n.Ping*1000), "", " ms");
        }

        void Head(Client n)
        {
            int s = Mathf.CeilToInt(n.SecondsLeft);
            if (s != second)
            {
                second = s;
                clock.text = (s/60)+":"+(s%60).ToString("00");
                if (n.Board.Phase == Phase.Countdown) Sfx.Ui(s > 0 ? "race_tick" : "race_go", .7f);
            }
            clock.color = n.Board.Phase == Phase.Overtime || n.Board.Phase == Phase.Live && s <= 30 ? Ui.Amber : Ui.Cream;
            if (n.Room != shownRoom)
            {
                shownRoom = n.Room;
                mode.text = Loc.T(n.Mode.Name)+", "+Loc.T(n.Rules.Name)+(n.Mode.Teams == 1 ? "" : ", "+Loc.F("to {0}", n.Room.Limit));
                zoneRow.gameObject.SetActive(n.Mode.Id == "dom");
            }
            if (n.Mode.Teams == 2)
            {
                bool first = (n.Self?.Team ?? 0) == 0;
                leftN.Set(first ? n.Board.ScoreA : n.Board.ScoreB);
                rightN.Set(first ? n.Board.ScoreB : n.Board.ScoreA);
            }
            else if (n.Mode.Teams == 1)
            {
                leftN.Set(n.Board.Wave, "", "/"+n.Room.Limit);
                rightN.Set(n.Board.Foes);
            }
            else Alone(n);
            for (int i = 0; i < 3 && n.Mode.Id == "dom"; i++)
            {
                int o = n.Board.Owner(i);
                zones[i].color = o < 0 ? Ui.Cream : n.Self != null && o == n.Self.Team ? Ui.Teal : Ui.Coral;
                float k = n.Board.Progress(i);
                zones[i].fillAmount = k > 0 ? k : 1;
            }
        }

        void Alone(Client n)
        {
            int best = 0;
            foreach (var m in n.Mates) if (m != null && m != n.Self && m.Score > best) best = m.Score;
            leftN.Set(n.Self?.Score ?? 0);
            rightN.Set(best);
        }

        void Body(Client n)
        {
            var r = n.Rules;
            int h = n.Alive ? n.Health : 0;
            healthN.Set(h);
            Scale(health, h/r.Health);
            health.color = h < r.Health*.3f ? Ui.Coral : Ui.Cream;
            shield.transform.parent.gameObject.SetActive(r.Shield > 0);
            if (r.Shield > 0) Scale(shield, n.Shield/r.Shield);
            if (count != n.Me.Dashes)
            {
                count = n.Me.Dashes;
                dashes.text = r.Dashes > 0 ? Loc.F("Dash ×{0}", count) : "";
            }
            int g = n.Me.Gun;
            if (shownGun != g)
            {
                shownGun = g;
                gun.text = g == Tables.Blade ? Loc.T("Blade") : g < Tables.Guns.Length ? Catalog.Get(Tables.Guns[g].Id).Name : "";
            }
            ammo.T.gameObject.SetActive(g != Tables.Blade);
            ammo.Set(n.Me.Rounds);
            Centre(n);
        }

        void Centre(Client n)
        {
            string big = "", small = Time.unscaledTime < sayUntil ? said : "";
            if (n.Board.Phase == Phase.Countdown) big = second > 0 ? second.ToString() : "";
            else if (n.Board.Phase != Phase.Result && !n.Alive)
            {
                big = Loc.T("Defeated");
                if (n.RespawnTicks > 0) small = (killerName != null ? killerName+"   " : "")+Loc.F("Back in {0}", Mathf.CeilToInt(n.RespawnTicks/(float)Tables.Rate));
                else if (n.Mode.Teams == 1) small = Loc.T("You return with the next wave");
            }
            else if (n.Board.Phase == Phase.Overtime && small == "") small = Loc.T("Overtime");
            if (middle.text != big) middle.text = big;
            if (sub.text != small) sub.text = small;
        }

        void Reticle(Client n)
        {
            bool show = n.Alive && n.Board.Phase != Phase.Result;
            if (cross.gameObject.activeSelf != show) cross.gameObject.SetActive(show);
            float gap = 11;
            if (n.Me.Gun < Tables.Guns.Length) gap += Tables.Guns[n.Me.Gun].Spread*(play.Aiming ? 110 : 260);
            if (!n.Me.Grounded) gap += 9;
            for (int i = 0; i < 4; i++)
            {
                float s = i%2 == 0 ? -1 : 1;
                var p = i < 2 ? new Vector2(s*gap, 0) : new Vector2(0, s*gap);
                marks[i].R().anchoredPosition = p;
                bool foe = play.Target && play.Target.Mate.Team != (n.Self?.Team ?? 99) || play.Target && n.Mode.Teams == 0;
                marks[i].color = foe ? Ui.Coral : new Color(1, .97f, .9f, .92f);
            }
            hit.gameObject.SetActive(Time.unscaledTime < hitUntil);
            float k = Mathf.Clamp01(hurtUntil-Time.unscaledTime);
            hurt.gameObject.SetActive(k > 0);
            hurt.color = new Color(1, .42f, .28f, k*.8f);
        }

        // ---- names over heads
        void Name(int i)
        {
            var b = play.Bodies[i];
            var n = play.Net;
            bool friend = b && n.Self != null && n.Mode.Teams != 0 && b.Mate.Team == n.Self.Team && b.Mate.Kind == Kind.Person;
            bool show = b && b != play.Own && b.Alive && (friend || play.Target == b) && Cam.View;
            Vector3 p = default;
            if (show)
            {
                p = Cam.View.WorldToViewportPoint(b.Top);
                show = p.z > .5f && p.x > -.05f && p.x < 1.05f && p.y > -.05f && p.y < 1.05f;
            }
            if (!show)
            {
                if (tags[i] != null) tags[i].Root.gameObject.SetActive(false);
                return;
            }
            var t = tags[i] ??= Make();
            t.Root.gameObject.SetActive(true);
            t.Root.anchorMin = t.Root.anchorMax = new Vector2(p.x, p.y);
            if (t.Of != b.Mate)
            {
                t.Of = b.Mate;
                t.Name.text = Label(b.Mate);
            }
            t.Name.color = friend ? Ui.Teal : Ui.Coral;
            if (!n.Sample(i, out Ent e, out _, out _, out _, out _)) return;
            Scale(t.Bar, e.Health/100f);
            t.Bar.color = t.Name.color;
        }

        Tag Make()
        {
            var t = new Tag { Root = Ui.Box(root, "name").At(0, 0, 0, 0, 200, 40, .5f, 0) };
            t.Name = Plain(Ui.Text(t.Root, "", 22, Ui.Cream, TextAnchor.LowerCenter, false, true, true)).At(.5f, 0, 0, 8, 300, 28);
            Bar(t.Root, Ui.Teal, 50, 0, 100, 6, out t.Bar);
            t.Root.SetAsFirstSibling();
            return t;
        }

        // ---- scoreboard
        void Board_(bool on)
        {
            if (board.gameObject.activeSelf != on)
            {
                board.gameObject.SetActive(on);
                boardNext = 0;
            }
            if (!on || Time.unscaledTime < boardNext) return;
            boardNext = Time.unscaledTime+.5f;
            Ui.Wipe(board);
            Table(board, play.Net, 1240);
        }

        /// <summary>Everybody with their numbers, by team or by score. Also used by the result screen.</summary>
        public static float Table(Transform p, Client n, float width, System.Action<Transform, Mate> more = null)
        {
            var all = new List<Mate>();
            foreach (var m in n.Mates) if (m != null && m.Kind == Kind.Person) all.Add(m);
            bool teams = n.Mode != null && n.Mode.Teams == 2;
            int own = n.Self?.Team ?? 0;
            all.Sort((a, b) => teams && a.Team != b.Team ? (a.Team == own ? -1 : 1) : a.Score != b.Score ? b.Score-a.Score : a.Deaths-b.Deaths);
            Ui.Panel(p, Ui.Deep).At(.5f, 1, 0, 0, width, 70+all.Count*50+(teams ? 14 : 0));
            string[] heads = { "Score", "Beaten", "Assists", "Losses" };
            for (int i = 0; i < 4; i++) Ui.Text(p, Loc.T(heads[i]), 22, Ui.Muted, TextAnchor.MiddleRight, false, true).At(.5f, 1, width*.5f-360+i*110-(more != null ? 200 : 0), -14, 130, 34, 1, 1);
            float y = 56;
            Mate before = null;
            foreach (var m in all)
            {
                if (teams && before != null && before.Team != m.Team) y += 14;
                before = m;
                Color c = m == n.Self ? Ui.Amber : teams && m.Team == own ? Ui.Teal : teams ? Ui.Coral : Ui.Cream;
                var row = Ui.Flat(p, m == n.Self ? new Color(1, .69f, .29f, .12f) : new Color(1, 1, 1, .04f)).At(.5f, 1, 0, -y, width-36, 46);
                Plain(Ui.Text(row.transform, Label(m)+(m.Away ? "  ("+Loc.T("away")+")" : ""), 26, c, TextAnchor.MiddleLeft, false, true)).At(0, .5f, 20, 0, 460, 40);
                int[] v = { m.Score, m.Kills, m.Assists, m.Deaths };
                for (int i = 0; i < 4; i++) Ui.Text(row.transform, v[i].ToString(), 26, Ui.Cream, TextAnchor.MiddleRight, false, true).At(1, .5f, -342+i*110-(more != null ? 200 : 0), 0, 100, 40, 1, .5f);
                if (more != null && m != n.Self && !m.Bot) more(row.transform, m);
                y += 50;
            }
            return y+20;
        }
    }
}
