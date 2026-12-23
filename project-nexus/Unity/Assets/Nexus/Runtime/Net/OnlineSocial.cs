using System;
using System.Collections.Generic;
using Nexus.Net;
using UnityEngine;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>Pages for friends, party, shop, auctions and trades. Every number comes from the server, every change is made there.</summary>
    public sealed partial class OnlineScreens
    {
        string friendCode = "", partyCode = "", tab = "own", chosen, partner;
        int price = 100;

        void Row(RectTransform list, string text, string more, params (string label, Action act)[] acts)
        {
            var r = Ui.Panel(list, Ui.Ink).Row(62);
            NetHud.Plain(Ui.Text(r.transform, text, 26, Ui.Cream, TextAnchor.MiddleLeft, false, true)).At(0, .5f, 24, 0, 560, 40);
            NetHud.Plain(Ui.Text(r.transform, more, 24, Ui.Muted, TextAnchor.MiddleLeft)).At(0, .5f, 600, 0, 460, 40);
            for (int i = 0; i < acts.Length; i++)
            {
                var a = acts[i].act;
                Ui.Button(r.transform, acts[i].label, a, null, 22, TextAnchor.MiddleCenter).R.At(1, .5f, -8-(acts.Length-1-i)*186, 0, 176, 48);
            }
        }

        RectTransform Rows(float x, float y, float w, float h)
        {
            var l = Ui.List(area, out var sr);
            sr.At(0, 1, x, -y, w, h);
            return l;
        }

        // ---- friends and party
        void FriendsPage()
        {
            Title(Loc.T("Friends and party"), Loc.F("Your friend code is {0}", Net.AccountId));
            Field(friendCode, Loc.T("Friend code"), 16, 0, 160, 420, s => friendCode = s);
            B(Loc.T("Add"), null, 436, 160, 200, () =>
            {
                Net.Friend(FriendOp.Ask, friendCode.Trim());
                Tell(Loc.T("Request sent"));
            });
            var l = Rows(0, 244, 1660, 270);
            if (Net.Friends.Count == 0) Row(l, Loc.T("No friends on this server yet"), "");
            foreach (var f in Net.Friends)
            {
                string id = f.Id;
                if (f.Asks) Row(l, f.Name, Loc.T("wants to be your friend"), (Loc.T("Accept"), () => Net.Friend(FriendOp.Accept, id)), (Loc.T("Decline"), () => Net.Friend(FriendOp.Remove, id)));
                else Row(l, f.Name, Loc.T(f.Online ? "online" : "offline"), (Loc.T("Invite"), () => Net.Friend(FriendOp.Invite, id)), (Loc.T("Remove"), () => Net.Friend(FriendOp.Remove, id)));
            }
            Ui.Text(area, Loc.T("Party"), 40, Ui.Amber, TextAnchor.UpperLeft, true, true, true).At(0, 1, 0, -536, 400, 50);
            if (Net.PartyCode == "")
            {
                B(Loc.T("New party"), "flag", 0, 596, 420, () => Net.Simple(Up.PartyNew));
                Field(partyCode, Loc.T("Party code"), 8, 460, 596, 300, s => partyCode = s.ToUpperInvariant(), _ => Net.JoinParty(partyCode.Trim()));
                B(Loc.T("Join"), null, 776, 596, 184, () => Net.JoinParty(partyCode.Trim()));
            }
            else
            {
                var who = new List<string>();
                foreach (var m in Net.Party) who.Add(m.name+(m.leader ? " ("+Loc.T("leader")+")" : ""));
                T(Loc.F("Code {0}", Net.PartyCode)+"     "+string.Join(", ", who), 30, Ui.Cream, 4, 606, 1200, 40);
                B(Loc.T("Leave the party"), "dash", 1240, 596, 420, () => Net.Simple(Up.PartyLeave));
            }
            B(Loc.T("Back"), "arrow", 0, 700, 420, () => Go("menu"));
        }

        // ---- shop, auctions, trades
        /// <summary>Asks for the lists of the open tab again, after something has changed.</summary>
        void Fresh()
        {
            dirty = true;
            if (page != "market" || Net == null) return;
            if (tab == "auctions") Net.Ask(Want.Auctions);
            if (tab == "trades") Net.Ask(Want.Offers);
        }

        void Tab(string id, string label, float x) => B(Loc.T(label), null, x, 160, 260, () =>
        {
            tab = id;
            chosen = null;
            Fresh();
        }).Mark(tab == id);

        void MarketPage()
        {
            Title(Loc.T("Trade"), Loc.F("{0} credits", Loc.N(Net.Credits))+". "+Loc.T("Online credits are earned in matches and cannot be bought"));
            Tab("own", "My items", 0);
            Tab("shop", "Shop", 272);
            Tab("auctions", "Auctions", 544);
            Tab("trades", "Trades", 816);
            var l = Rows(0, 240, 1660, 440);
            if (tab == "own") Own(l);
            if (tab == "shop") Shop(l);
            if (tab == "auctions") Auctions(l);
            if (tab == "trades") Trades(l);
            B(Loc.T("Back"), "arrow", 0, 700, 420, () => Go("menu"));
            if (chosen != null && tab == "own") Offer_();
        }

        static string Named(string asset, int n) => asset == Bank.Credits ? Loc.F("{0} credits", Loc.N(n)) : (n > 1 ? n+" × " : "")+Loc.T(Catalog.Get(asset)?.Name ?? asset);

        static string Named(List<(string asset, int n)> l)
        {
            var s = new List<string>();
            foreach (var (a, n) in l) s.Add(Named(a, n));
            return s.Count == 0 ? Loc.T("nothing") : string.Join(", ", s);
        }

        void Own(RectTransform l)
        {
            foreach (var d in Catalog.All)
            {
                if (!Net.Items.TryGetValue(d.Id, out int n) || n < 1) continue;
                var it = d;
                var acts = new List<(string, Action)>();
                if (d.Slot == Slot.Paint || d.Slot == Slot.Armor && d.Model != null)
                {
                    bool worn = Net.Paint == d.Id || Net.Armor == d.Id;
                    if (!worn) acts.Add((Loc.T("Wear"), () => Net.Wear(it.Slot == Slot.Paint ? it.Id : Net.Paint, it.Slot == Slot.Armor ? it.Id : Net.Armor)));
                }
                if (Bank.Tradable(d.Id)) acts.Add((Loc.T("Sell"), () =>
                {
                    chosen = it.Id;
                    price = Mathf.Max(10, it.Price/2);
                    dirty = true;
                }));
                Row(l, Named(d.Id, n), Loc.T(d.Rarity.ToString()), acts.ToArray());
            }
        }

        /// <summary>Price, auction or direct offer for the chosen item.</summary>
        void Offer_()
        {
            string id = chosen;
            var p = Ui.Panel(root, Ui.Deep, true).At(.5f, .5f, 0, 0, 1000, 420);
            Ui.Text(p.transform, Named(id, 1), 44, Ui.Cream, TextAnchor.UpperLeft, true, true).At(0, 1, 40, -32, 900, 54);
            T(Loc.F("Price: {0} credits", Loc.N(price)), 34, Ui.Amber, 40, 100, 600, 44, p.transform);
            int[] steps = { -100, -10, 10, 100 };
            for (int i = 0; i < 4; i++)
            {
                int s = steps[i];
                B(s > 0 ? "+"+s : s.ToString(), null, 520+i*112, 90, 104, () =>
                {
                    price = Mathf.Clamp(price+s, 10, (int)Bank.MaxPrice);
                    dirty = true;
                }, p.transform);
            }
            T(Loc.F("Auction for one hour. Fee now {0}, after the sale {1}", Bank.ListingFee(price), Bank.SaleFee(price)), 26, Ui.Muted, 40, 170, 920, 34, p.transform);
            B(Loc.T("Put up for auction"), "coin", 40, 212, 440, () =>
            {
                Net.Sell(id, 1, price, price*2, 3600);
                chosen = null;
                dirty = true;
            }, p.transform);
            B(Partner(out string who), "emote", 520, 212, 440, Next, p.transform);
            B(Loc.T("Offer for this price"), "hand", 520, 286, 440, () =>
            {
                if (who == null) return;
                Net.Propose(who, new List<(string, int)> { (id, 1) }, new List<(string, int)> { (Bank.Credits, price) });
                chosen = null;
                dirty = true;
            }, p.transform);
            B(Loc.T("Cancel"), "dash", 40, 286, 440, () =>
            {
                chosen = null;
                dirty = true;
            }, p.transform);
        }

        string Partner(out string id)
        {
            id = null;
            FriendInfo first = null;
            foreach (var f in Net.Friends)
            {
                if (f.Asks) continue;
                first ??= f;
                if (f.Id == partner) first = f;
            }
            if (first == null) return Loc.T("No friends yet");
            id = first.Id;
            return first.Name;
        }

        void Next()
        {
            Partner(out string now);
            var l = Net.Friends.FindAll(f => !f.Asks);
            if (l.Count > 0) partner = l[(l.FindIndex(f => f.Id == now)+1)%l.Count].Id;
            dirty = true;
        }

        void Shop(RectTransform l)
        {
            foreach (var d in Catalog.All)
            {
                if (!Bank.Tradable(d.Id) || !d.Stacks && Net.Items.ContainsKey(d.Id)) continue;
                var it = d;
                Row(l, Named(d.Id, 1), Loc.F("{0} credits", Loc.N(d.Price)), (Loc.T("Buy"), () => Net.Buy(it.Id, 1)));
            }
        }

        void Auctions(RectTransform l)
        {
            if (Net.Auctions.Count == 0) Row(l, Loc.T("No auctions at the moment"), "");
            foreach (var a in Net.Auctions)
            {
                var x = a;
                string state = Loc.F(a.Bid > 0 ? "Bid {0}, {1} min" : "From {0}, {1} min", a.Bid > 0 ? a.Bid : a.Next, Mathf.CeilToInt(a.Seconds/60f))+(a.Leading ? ", "+Loc.T("you lead") : "");
                string what = Named(a.Asset, a.Count)+"   "+a.Seller;
                if (a.Mine)
                {
                    if (a.Bid > 0) Row(l, what, state);
                    else Row(l, what, state, (Loc.T("Take back"), () => Net.CancelAuction(x.Id)));
                }
                else if (a.Buyout > 0) Row(l, what, state, (Loc.F("Bid {0}", a.Next), () => Net.Bid(x.Id, x.Next)), (Loc.F("Buy {0}", a.Buyout), () => Net.Bid(x.Id, x.Buyout)));
                else Row(l, what, state, (Loc.F("Bid {0}", a.Next), () => Net.Bid(x.Id, x.Next)));
            }
        }

        void Trades(RectTransform l)
        {
            if (Net.Offers.Count == 0) Row(l, Loc.T("No open offers"), "");
            foreach (var o in Net.Offers)
            {
                string id = o.Id;
                if (o.Mine) Row(l, Loc.F("To {0}: {1}", o.Other, Named(o.Give)), Loc.F("for {0}", Named(o.Want)), (Loc.T("Withdraw"), () => Net.WithdrawTrade(id)));
                else Row(l, Loc.F("{0} gives {1}", o.Other, Named(o.Give)), Loc.F("for {0}", Named(o.Want)), (Loc.T("Accept"), () => Net.AcceptTrade(id)), (Loc.T("Decline"), () => Net.WithdrawTrade(id)));
            }
        }
    }
}
