using System;
using System.Collections.Generic;

namespace Nexus.Net
{
    /// <summary>Messages of the client: requests to the server and what comes back.</summary>
    public sealed partial class Client
    {
        long request;
        /// <summary>Requests without an answer yet. After a reconnect they are sent again under the same number, so nothing happens twice.</summary>
        readonly SortedDictionary<long, byte[]> open = new SortedDictionary<long, byte[]>();
        public int OpenRequests => open.Count;

        BitWriter Say(Up type)
        {
            w.Reset();
            w.Byte((int)type);
            return w;
        }

        void Go()
        {
            if (Line == LineState.Online && Link != null) Link.Reliable(w);
        }

        // ---- requests
        public void Quick(int mode, int rules)
        {
            Say(Up.Queue);
            w.Byte(mode < 0 ? 255 : mode);
            w.Byte(rules);
            Go();
        }

        public void Simple(Up type)
        {
            Say(type);
            Go();
        }

        public void StopSearch() => Simple(Up.Unqueue);
        public void Leave() => Simple(Up.Leave);
        public void Begin() => Simple(Up.Begin);

        /// <summary>Opens a private room, or changes the settings of the one this person hosts.</summary>
        public void Create(int mode, int rules, int arena, bool bots)
        {
            Say(Up.Create);
            w.Byte(mode);
            w.Byte(rules);
            w.Byte(arena < 0 ? 255 : arena);
            w.Bool(bots);
            Go();
        }

        void Text(Up type, params string[] s)
        {
            Say(type);
            foreach (var x in s) w.Text(x);
            Go();
        }

        public void Join(string code) => Text(Up.Join, code);
        public void JoinParty(string code) => Text(Up.PartyJoin, code);
        public void Rename(string name) => Text(Up.Rename, name);
        public void Wear(string paint, string armor) => Text(Up.Look, paint, armor);
        public void Report(string account, string reason) => Text(Up.Report, account, reason);

        public void Chat(Channel c, string text, string to = "")
        {
            Say(Up.Chat);
            w.Byte((int)c);
            w.Text(to);
            w.Text(text);
            Go();
        }

        public void Mute(string account, bool on)
        {
            Say(Up.Mute);
            w.Text(account);
            w.Bool(on);
            Go();
        }

        public void Friend(FriendOp op, string id = "")
        {
            Say(Up.Friend);
            w.Byte((int)op);
            w.Text(id);
            Go();
        }

        public void Ask(Want what)
        {
            Say(Up.Ask);
            w.Byte((int)what);
            Go();
        }

        // ---- economy
        long Eco(EcoOp op)
        {
            Say(Up.Eco);
            w.Long(++request);
            w.Byte((int)op);
            return request;
        }

        long Order()
        {
            var copy = new byte[w.Length];
            Buffer.BlockCopy(w.Data, 0, copy, 0, copy.Length);
            open[request] = copy;
            Go();
            return request;
        }

        void Again()
        {
            foreach (var o in open.Values)
            {
                w.Reset();
                w.Bytes(o, 0, o.Length);
                Go();
            }
        }

        public long Buy(string item, int n)
        {
            Eco(EcoOp.Buy);
            w.Text(item);
            w.UShort(n);
            return Order();
        }

        public long Sell(string item, int n, int start, int buyout, int seconds)
        {
            Eco(EcoOp.List);
            w.Text(item);
            w.UShort(n);
            w.Int(start);
            w.Int(buyout);
            w.Int(seconds);
            return Order();
        }

        public long Bid(string auction, int amount)
        {
            Eco(EcoOp.Bid);
            w.Text(auction);
            w.Int(amount);
            return Order();
        }

        long One(EcoOp op, string id)
        {
            Eco(op);
            w.Text(id);
            return Order();
        }

        public long CancelAuction(string auction) => One(EcoOp.Cancel, auction);
        public long AcceptTrade(string offer) => One(EcoOp.Accept, offer);
        public long WithdrawTrade(string offer) => One(EcoOp.Withdraw, offer);

        public long Propose(string account, List<(string asset, int n)> give, List<(string asset, int n)> want)
        {
            Eco(EcoOp.Propose);
            w.Text(account);
            foreach (var side in new[] { give, want })
            {
                w.Byte(side.Count);
                foreach (var x in side)
                {
                    w.Text(x.asset);
                    w.Int(x.n);
                }
            }
            return Order();
        }

        /// <summary>Only for tests of the server: send any bytes over the genuine connection.</summary>
        public void Raw(byte[] message)
        {
            w.Reset();
            w.Bytes(message, 0, message.Length);
            Go();
        }

        // ---- answers
        Event? result;
        double resultAt;
        /// <summary>The result travels apart from the snapshots and may overtake the last one. It waits until the final score is here.</summary>
        void Hold(Event e)
        {
            result = e;
            resultAt = clock;
            Reveal();
        }
        void Reveal()
        {
            if (result == null || Board.Phase != Phase.Result && clock-resultAt < 1) return;
            var e = result.Value;
            result = null;
            Add(e);
        }
        void Add(Event e)
        {
            if (Events.Count < 500) Events.Add(e);
        }

        void OnReliable(BitReader r)
        {
            var type = (Down)r.Byte();
            switch (type)
            {
                case Down.Welcome: Welcome(r); break;
                case Down.Denied: Denied(r.Text()); break;
                case Down.Profile: ReadProfile(r); break;
                case Down.Room: ReadRoom(r); break;
                case Down.NoRoom: NoRoom(); break;
                case Down.Queued: Queued = r.Bool(); break;
                case Down.Roster: ReadRoster(r); break;
                case Down.Scores: ReadScores(r); break;
                case Down.Kill: Add(new Event { Type = type, A = r.Byte(), B = r.Byte(), N = (int)r.UInt(4), Flag = r.Bool() }); break;
                case Down.Hit: Add(new Event { Type = type, A = r.Byte(), N = r.UShort(), Flag = r.Bool(), Flag2 = r.Bool() }); break;
                case Down.Hurt: Add(new Event { Type = type, A = r.Byte(), N = r.UShort() }); break;
                case Down.Blast: Add(new Event { Type = type, At = new V3(r.Float(), r.Float(), r.Float()), R = r.Float() }); break;
                case Down.Say:
                case Down.Note: Add(new Event { Type = type, Text = r.Text(), Arg = r.Text() }); break;
                case Down.Result: Hold(new Event { Type = type, A = r.SInt(8), Flag = r.Bool(), Flag2 = r.Bool(), N = r.UShort(), B = r.UShort(), R = r.Bool() ? 1 : 0, Text = r.Text() }); break;
                case Down.Party: ReadParty(r); break;
                case Down.Chat: Add(new Event { Type = type, A = r.Byte(), Arg = r.Text()+"|"+r.Text(), Text = r.Text() }); break;
                case Down.Friends: ReadFriends(r); break;
                case Down.EcoResult: Settle(r); break;
                case Down.Auctions: ReadAuctions(r); break;
                case Down.Offers: ReadOffers(r); break;
            }
        }

        void Welcome(BitReader r)
        {
            AccountId = r.Text();
            Name = r.Text();
            string secret = r.Text();
            session = r.Text();
            ServerName = r.Text();
            long last = r.Long();
            Counts = r.Bool();
            if (secret != "")
            {
                NewSecret = secret;
                Config.Secret = secret;
                Config.AccountId = AccountId;
            }
            if (Line == LineState.Reconnecting) Reconnects++;
            Line = LineState.Online;
            request = Math.Max(request, last);
            Restart();
            Again();
            Add(new Event { Type = Down.Welcome });
        }

        void Denied(string why)
        {
            // The session ended on the server, for example because it was restarted. The account still exists.
            if (session != "" && Config.Secret != null && why == "session is over")
            {
                session = "";
                Room = null;
                Link.Close("again");
                return;
            }
            Error = why;
            Link.Close(why);
        }

        void ReadProfile(BitReader r)
        {
            Name = r.Text();
            Credits = r.Long();
            Xp = r.Long();
            Level = r.UShort();
            Matches = r.Int();
            Wins = r.Int();
            Kills = r.Int();
            Deaths = r.Int();
            Paint = r.Text();
            Armor = r.Text();
            Items.Clear();
            int n = r.UShort();
            for (int i = 0; i < n && !r.Bad; i++) Items[r.Text()] = r.Int();
            Add(new Event { Type = Down.Profile });
        }

        void ReadRoom(BitReader r)
        {
            var x = new RoomInfo
            {
                Code = r.Text(), Private = r.Bool(), Mode = r.Byte(), Rules = r.Byte(), Arena = r.Byte(), Seats = r.Byte(), Bots = r.Bool(), Playing = r.Bool(),
                Epoch = (byte)r.Byte(), You = r.Byte(), Host = r.Bool(),
            };
            int wait = r.UShort();
            x.StartsAt = wait == 0 ? -1 : clock+wait*.1;
            x.Limit = r.UShort();
            int n = r.Byte();
            for (int i = 0; i < n && !r.Bad; i++) x.Members.Add((r.Text(), r.Text()));
            if (r.Bad || x.Mode >= ModeDef.All.Length || x.Rules >= Tables.Rules.Length || x.Arena >= Arenas.Count) return;
            bool other = Room == null || Room.Epoch != x.Epoch || Room.Code != x.Code;
            Room = x;
            Queued = false;
            if (other) Restart();
            Add(new Event { Type = Down.Room, Flag = other });
        }

        void NoRoom()
        {
            Room = null;
            Restart();
            Array.Clear(Mates, 0, Mates.Length);
            Add(new Event { Type = Down.NoRoom });
        }

        void ReadRoster(BitReader r)
        {
            var old = (Mate[])Mates.Clone();
            Array.Clear(Mates, 0, Mates.Length);
            int n = r.Byte();
            for (int i = 0; i < n && !r.Bad; i++)
            {
                int slot = r.Byte();
                var m = new Mate { Slot = slot, Name = r.Text(), Bot = r.Bool(), Away = r.Bool(), Team = (byte)r.Byte(), Kind = (Kind)r.Byte(), Paint = r.Text(), Armor = r.Text(), Account = r.Text() };
                if (slot >= Mates.Length) return;
                var o = old[slot];
                if (o != null && o.Name == m.Name && o.Bot == m.Bot)
                {
                    m.Kills = o.Kills;
                    m.Deaths = o.Deaths;
                    m.Assists = o.Assists;
                    m.Score = o.Score;
                }
                Mates[slot] = m;
            }
            Add(new Event { Type = Down.Roster });
        }

        void ReadScores(BitReader r)
        {
            while (r.Bool() && !r.Bad)
            {
                int slot = r.Byte(), k = r.UShort(), d = r.UShort(), s = r.UShort(), p = r.UShort();
                var m = slot < Mates.Length ? Mates[slot] : null;
                if (m == null) continue;
                m.Kills = k;
                m.Deaths = d;
                m.Assists = s;
                m.Score = p;
            }
            Add(new Event { Type = Down.Scores });
        }

        void ReadParty(BitReader r)
        {
            PartyCode = r.Text();
            Party.Clear();
            int n = r.Byte();
            for (int i = 0; i < n && !r.Bad; i++) Party.Add((r.Text(), r.Text(), r.Bool()));
            Add(new Event { Type = Down.Party });
        }

        void ReadFriends(BitReader r)
        {
            Friends.Clear();
            while (r.Bool() && !r.Bad) Friends.Add(new FriendInfo { Id = r.Text(), Name = r.Text(), Asks = r.Bool(), Online = r.Bool() });
            Add(new Event { Type = Down.Friends });
        }

        void Settle(BitReader r)
        {
            long id = r.Long();
            bool ok = r.Bool(), again = r.Bool();
            open.Remove(id);
            Add(new Event { Type = Down.EcoResult, N = (int)id, Flag = ok, Flag2 = again, Text = r.Text() });
        }

        void ReadAuctions(BitReader r)
        {
            Auctions.Clear();
            int n = r.UShort();
            for (int i = 0; i < n && !r.Bad; i++)
                Auctions.Add(new Auction { Id = r.Text(), Seller = r.Text(), Mine = r.Bool(), Leading = r.Bool(), Asset = r.Text(), Count = r.UShort(), Bid = r.Int(), Next = r.Int(), Buyout = r.Int(), Seconds = r.Int() });
            Add(new Event { Type = Down.Auctions });
        }

        void ReadOffers(BitReader r)
        {
            Offers.Clear();
            while (r.Bool() && !r.Bad)
            {
                var o = new OfferInfo { Id = r.Text(), Mine = r.Bool(), Other = r.Text() };
                foreach (var side in new[] { o.Give, o.Want })
                {
                    int n = r.Byte();
                    for (int i = 0; i < n && !r.Bad; i++) side.Add((r.Text(), r.Int()));
                }
                Offers.Add(o);
            }
            Add(new Event { Type = Down.Offers });
        }
    }
}
