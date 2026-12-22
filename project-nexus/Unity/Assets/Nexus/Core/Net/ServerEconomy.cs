using System;
using System.Collections.Generic;
using System.Linq;

namespace Nexus.Net
{
    /// <summary>Shop, trades and auctions. The answer goes out only after the transaction reached the disk.</summary>
    public sealed partial class Server
    {
        void Economy(Session s, BitReader r)
        {
            long request = r.Long();
            var op = (EcoOp)r.Byte();
            if (!Config.Rewards)
            {
                Answer(s, request, Outcome.Fail("not available in practice"));
                return;
            }
            if (!s.Eco.Take(Now))
            {
                Answer(s, request, Outcome.Fail("too fast, wait a moment"));
                return;
            }
            // Only an account that keeps sending one number after the other can be answered twice.
            if (request <= 0 || request > s.Account.LastRequest+100000)
            {
                Answer(s, request, Outcome.Fail("bad request number"));
                return;
            }
            var a = s.Account;
            Action<Outcome> safe = o =>
            {
                Answer(s, request, o);
                if (o.Ok) Profile(s);
            };
            switch (op)
            {
                case EcoOp.Buy:
                    string item = r.Text();
                    int n = r.UShort();
                    if (!r.Bad) Bank.Buy(a, request, item, n, safe);
                    break;
                case EcoOp.List:
                    string what = r.Text();
                    int count = r.UShort(), start = r.Int(), buyout = r.Int(), seconds = r.Int();
                    if (!r.Bad) Bank.List(a, request, what, count, start, buyout, seconds, safe);
                    break;
                case EcoOp.Bid:
                    string id = r.Text();
                    int amount = r.Int();
                    if (!r.Bad) Bid(s, a, request, id, amount, safe);
                    break;
                case EcoOp.Cancel:
                    string gone = r.Text();
                    if (!r.Bad) Bank.Cancel(a, request, gone, safe);
                    break;
                case EcoOp.Propose:
                    Propose(s, request, r);
                    break;
                case EcoOp.Accept:
                    Accept(s, a, request, r.Text(), safe);
                    break;
                case EcoOp.Withdraw:
                    Answer(s, request, Bank.Withdraw(a, r.Text()) ? Outcome.Done("withdrawn") : Outcome.Fail("the offer is gone"));
                    break;
                default:
                    Strange(s.Link, (int)Up.Eco);
                    break;
            }
        }

        void Answer(Session s, long request, Outcome o)
        {
            var m = Msg(Down.EcoResult);
            m.Long(request);
            m.Bool(o.Ok);
            m.Bool(o.Again);
            m.Text(o.Text);
            Send(s, m);
        }

        void Refresh(string id)
        {
            if (id != null && Sessions.TryGetValue(id, out var s)) Profile(s);
        }

        void Bid(Session s, Account a, long request, string id, int amount, Action<Outcome> safe)
        {
            var l = Bank.Listings.FirstOrDefault(x => x.Id == id);
            string seller = l?.Seller, before = l?.Bidder;
            Bank.Bid(a, request, id, amount, o =>
            {
                safe(o);
                if (!o.Ok || o.Again) return;
                Refresh(seller);
                Refresh(before);
            });
        }

        static List<(string, int)> Goods(BitReader r)
        {
            var l = new List<(string, int)>();
            int n = r.Byte();
            for (int i = 0; i < n && !r.Bad && i < 12; i++) l.Add((r.Text(), r.Int()));
            return l;
        }

        void Propose(Session s, long request, BitReader r)
        {
            string to = r.Text();
            var give = Goods(r);
            var want = Goods(r);
            if (r.Bad) return;
            Sessions.TryGetValue(to, out var other);
            var o = Bank.Propose(s.Account, other?.Account, give, want, out var offer);
            Answer(s, request, o);
            if (!o.Ok) return;
            Offers(s);
            Offers(other);
            Note(other, "{0} offers you a trade", s.Account.Name);
        }

        void Accept(Session s, Account a, long request, string id, Action<Outcome> safe)
        {
            string from = Bank.FindOffer(id)?.From;
            Bank.Accept(a, request, id, o =>
            {
                safe(o);
                if (!o.Ok || o.Again || from == null) return;
                Refresh(from);
                if (!Sessions.TryGetValue(from, out var x)) return;
                Note(x, "{0} accepted your trade", a.Name);
                Offers(x);
            });
        }

        void Ask(Session s, BitReader r)
        {
            var what = (Want)r.Byte();
            if (r.Bad || !Allowed(s)) return;
            if (what == Want.Profile) Profile(s);
            else if (what == Want.Offers) Offers(s);
            else Auctions(s);
        }

        void Auctions(Session s)
        {
            var m = Msg(Down.Auctions);
            var l = Bank.Listings.OrderBy(x => x.End).Take(200).ToList();
            m.UShort(l.Count);
            foreach (var x in l)
            {
                m.Text(x.Id);
                m.Text(Bank.Find(x.Seller)?.Name ?? "?");
                m.Bool(x.Seller == s.Account.Id);
                m.Bool(x.Bidder == s.Account.Id);
                m.Text(x.Asset);
                m.UShort(x.Count);
                m.Int((int)x.Bid);
                m.Int((int)x.Next);
                m.Int((int)x.Buyout);
                m.Int((int)(x.End-Bank.Now));
            }
            Send(s, m);
        }

        void Offers(Session s)
        {
            var m = Msg(Down.Offers);
            foreach (var o in Bank.Offers.Where(o => o.From == s.Account.Id || o.To == s.Account.Id).Take(30))
            {
                m.Bool(true);
                m.Text(o.Id);
                m.Bool(o.From == s.Account.Id);
                m.Text(Bank.Find(o.From == s.Account.Id ? o.To : o.From)?.Name ?? "?");
                foreach (var side in new[] { o.Give, o.Want })
                {
                    m.Byte(side.Count);
                    foreach (var x in side)
                    {
                        m.Text(x.asset);
                        m.Int(x.n);
                    }
                }
            }
            m.Bool(false);
            Send(s, m);
        }
    }
}
