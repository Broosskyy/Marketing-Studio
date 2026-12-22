using System;
using System.Collections.Generic;
using System.Linq;

namespace Nexus.Net
{
    /// <summary>Scenarios around money, items and people.</summary>
    static partial class Program
    {
        static int bad;

        static void Check(bool ok, string what)
        {
            if (!ok) bad++;
            Say((ok ? "ok    " : "WRONG ")+what);
        }

        static Player[] crowd;

        static void Wait(double seconds) => Pump(seconds, () => false, crowd);
        static bool Until(Func<bool> f, double seconds = 5)
        {
            Pump(seconds, f, crowd);
            return f();
        }

        static Event Answer(Player p, long request)
        {
            Until(() => p.Answers.Any(a => a.N == (int)request));
            var e = p.Answers.FirstOrDefault(a => a.N == (int)request);
            Wait(.15);
            return e;
        }

        static int Have(Player p, string item) => p.Net.Items.TryGetValue(item, out int n) ? n : 0;
        static List<(string, int)> Goods(params (string, int)[] l) => l.ToList();

        /// <summary>test.py passes this line on to the console of the server.</summary>
        static void Fund(Player p, int credits)
        {
            long before = p.Net.Credits;
            Say($"grant {p.Net.AccountId} credits {credits}");
            Until(() =>
            {
                if ((int)(Now*4)%2 == 0 && watch.ElapsedMilliseconds%250 < 2) p.Net.Ask(Want.Profile);
                return p.Net.Credits >= before+credits;
            }, 8);
        }

        static int Economy()
        {
            crowd = new[] { Enter("Ann", 1), Enter("Bob", 2), Enter("Cid", 3) };
            Player a = crowd[0], b = crowd[1], c = crowd[2];
            Until(() => crowd.All(p => p.Net.Credits == 500));
            Check(crowd.All(p => p.Net.Credits == 500), "guests start with 500 credits");
            foreach (var p in crowd) Fund(p, 5000);
            Check(crowd.All(p => p.Net.Credits == 5500), "administrator granted 5000 each");
            string item = Catalog.All.First(d => Bank.Tradable(d.Id) && !d.Stacks && d.Price > 200 && d.Price < 2000).Id;
            int price = Catalog.Get(item).Price;
            Shop(a, item, price);
            Trades(a, b, c, item);
            Auctioning(a, b, c);
            foreach (var p in crowd) p.Net.Quit(Now);
            Say(new Json().Add("wrong", bad).ToString());
            return bad == 0 ? 0 : 1;
        }

        static void Shop(Player a, string item, int price)
        {
            long before = a.Net.Credits, r = a.Net.Buy(item, 1);
            Check(Answer(a, r).Flag && Have(a, item) == 1 && a.Net.Credits == before-price, $"bought {item} for {price}");
            // The same request again, as after a lost answer.
            var w = new BitWriter(200);
            w.Byte((int)Up.Eco);
            w.Long(r);
            w.Byte((int)EcoOp.Buy);
            w.Text(item);
            w.UShort(1);
            a.Answers.Clear();
            a.Net.Raw(w.Data.Take(w.Length).ToArray());
            var e = Answer(a, r);
            Check(e.Flag && e.Flag2 && Have(a, item) == 1 && a.Net.Credits == before-price, "repeated purchase is answered but not charged again");
            w.Reset();
            w.Byte((int)Up.Eco);
            w.Long(-5);
            w.Byte((int)EcoOp.Buy);
            w.Text(item);
            w.UShort(1);
            a.Answers.Clear();
            a.Net.Raw(w.Data.Take(w.Length).ToArray());
            Check(!Answer(a, -5).Flag, "bad request number is refused");
            Check(!Answer(a, a.Net.Buy("nothing", 1)).Flag, "unknown item is refused");
            Check(!Answer(a, a.Net.Buy(Catalog.All.First(d => d.Stacks && Bank.Tradable(d.Id)).Id, 60000)).Flag, "absurd count is refused");
            Check(!Answer(a, a.Net.Sell("lark", 1, 10, 0, 60)).Flag, "starter weapon cannot be sold");
        }

        static OfferInfo Offered(Player p) => p.Net.Offers.LastOrDefault(o => !o.Mine);

        static void Trades(Player a, Player b, Player c, string item)
        {
            long ca = a.Net.Credits, cb = b.Net.Credits;
            Check(!Answer(b, b.Net.Propose(a.Net.AccountId, Goods((item, 1)), Goods())).Flag, "cannot offer what one does not own");
            Check(Answer(a, a.Net.Propose(b.Net.AccountId, Goods((item, 1)), Goods(("credits", 200)))).Flag, "offer made");
            Until(() => Offered(b) != null);
            string id = Offered(b)?.Id;
            long r = b.Net.AcceptTrade(id);
            Check(Answer(b, r).Flag, "offer accepted");
            Until(() => a.Net.Credits != ca);
            Check(Have(a, item) == 0 && Have(b, item) == 1 && a.Net.Credits == ca+190 && b.Net.Credits == cb-200, "item and credits changed hands, 5 percent fee");
            Check(!Answer(b, b.Net.AcceptTrade(id)).Flag, "the same offer cannot be accepted twice");
            var w = new BitWriter(200);
            w.Byte((int)Up.Eco);
            w.Long(r);
            w.Byte((int)EcoOp.Accept);
            w.Text(id ?? "");
            b.Answers.Clear();
            for (int i = 0; i < 5; i++) b.Net.Raw(w.Data.Take(w.Length).ToArray());
            var e = Answer(b, r);
            Check(e.Flag && e.Flag2 && b.Net.Credits == cb-200 && Have(b, item) == 1, "replayed trade changes nothing");
            // One item promised to two people.
            Wait(2);
            a.Net.Offers.Clear();
            Answer(b, b.Net.Propose(a.Net.AccountId, Goods((item, 1)), Goods(("credits", 100))));
            Answer(b, b.Net.Propose(c.Net.AccountId, Goods((item, 1)), Goods(("credits", 100))));
            Until(() => Offered(a) != null && Offered(c) != null);
            long ra = a.Net.AcceptTrade(Offered(a)?.Id), rc = c.Net.AcceptTrade(Offered(c)?.Id);
            bool wa = Answer(a, ra).Flag, wc = Answer(c, rc).Flag;
            Check(wa != wc && Have(a, item)+Have(b, item)+Have(c, item) == 1, "an item promised twice goes to exactly one");
        }

        static void Auctioning(Player a, Player b, Player c)
        {
            Wait(2);
            string item = Catalog.All.First(d => d.Stacks && Bank.Tradable(d.Id) && d.Price < 300).Id;
            Answer(a, a.Net.Buy(item, 10));
            Check(Have(a, item) == 10, "bought ten "+item);
            long ca = a.Net.Credits, cb = b.Net.Credits, cc = c.Net.Credits;
            string id = Answer(a, a.Net.Sell(item, 4, 100, 400, 6)).Text;
            Check(Have(a, item) == 6 && a.Net.Credits == ca-5, "listed four, fee paid, goods in escrow");
            Check(!Answer(a, a.Net.Bid(id, 150)).Flag, "no bid on the own auction");
            Check(!Answer(b, b.Net.Bid(id, 50)).Flag, "too low bid is refused");
            Check(Answer(b, b.Net.Bid(id, 100)).Flag && b.Net.Credits == cb-100, "first bid is held in escrow");
            Check(Answer(c, c.Net.Bid(id, 200)).Flag && c.Net.Credits == cc-200, "second bid");
            Until(() => b.Net.Credits == cb);
            Check(b.Net.Credits == cb, "outbid person has the credits back");
            Check(!Answer(a, a.Net.CancelAuction(id)).Flag, "no cancelling after a bid");
            Until(() => { c.Net.Ask(Want.Profile); Wait(.5); return Have(c, item) == 4; }, 16);
            a.Net.Ask(Want.Profile);
            Wait(.5);
            Check(Have(c, item) == 4 && a.Net.Credits == ca-5+184, "auction ended: goods to the bidder, price minus 8 percent to the seller");
            string id2 = Answer(a, a.Net.Sell(item, 1, 100, 400, 60)).Text;
            Answer(b, b.Net.Bid(id2, 5000));
            Check(Have(b, item) == 1 && b.Net.Credits == cb-400, "buyout pays the buyout price, not the bid");
            string id3 = Answer(a, a.Net.Sell(item, 2, 100, 0, 60)).Text;
            Check(Answer(a, a.Net.CancelAuction(id3)).Flag && Have(a, item) == 5, "cancelled auction returns the goods");
            Check(!Answer(b, b.Net.Bid(id3, 200)).Flag, "no bid on a cancelled auction");
        }

        // ---- the server is killed in the middle of trades
        /// <summary>
        /// Pairs trade without a pause. Both sides count what the server confirmed. After several kill -9 the balances of the
        /// restarted server must be exactly those counts: nothing confirmed is lost, nothing happened twice.
        /// </summary>
        static int Crash()
        {
            int pairs = (int)Get("pairs", 4);
            crowd = Enumerable.Range(0, pairs*2).Select(i => Enter("Trader"+i, i+1)).ToArray();
            const string good = "alloy";
            Until(() => crowd.All(p => p.Net.Credits == 500));
            for (int i = 0; i < pairs; i++) Answer(crowd[i*2], crowd[i*2].Net.Buy(good, 5));
            long[] credits = crowd.Select(p => p.Net.Credits).ToArray();
            int[] goods = crowd.Select(p => Have(p, good)).ToArray();
            long[] asked = new long[pairs], accepted = new long[pairs];
            int[] seller = new int[pairs];
            string[] used = new string[pairs];
            double[] since = new double[pairs];
            int done = 0, failed = 0, again = 0;
            Say("trading");
            double end = Now+Get("seconds", 30.0);
            // One round of a pair: the side that has the goods offers one, the other accepts.
            void Turn(int i, bool more)
            {
                Player s = crowd[i*2+seller[i]], b = crowd[i*2+1-seller[i]];
                if (accepted[i] != 0)
                {
                    int k = b.Answers.FindIndex(x => x.N == (int)accepted[i]);
                    if (k < 0) return;
                    if (b.Answers[k].Flag2) again++;
                    if (b.Answers[k].Flag)
                    {
                        done++;
                        int si = i*2+seller[i], bi = i*2+1-seller[i];
                        credits[si] += 19;
                        credits[bi] -= 20;
                        goods[si]--;
                        goods[bi]++;
                        seller[i] ^= 1;
                    }
                    else failed++;
                    b.Answers.Clear();
                    s.Answers.Clear();
                    accepted[i] = asked[i] = 0;
                    return;
                }
                if (asked[i] == 0)
                {
                    if (!more || s.Net.Line != LineState.Online || b.Net.Line != LineState.Online || Now < since[i]) return;
                    since[i] = Now+.3;
                    asked[i] = s.Net.Propose(b.Net.AccountId, Goods((good, 1)), Goods(("credits", 20)));
                    return;
                }
                int q = s.Answers.FindIndex(x => x.N == (int)asked[i]);
                if (q < 0) return;
                var o = s.Answers[q].Flag ? b.Net.Offers.LastOrDefault(x => !x.Mine && x.Id != used[i]) : null;
                if (o == null)
                {
                    if (s.Answers[q].Flag && Now < since[i]+3) return;
                    asked[i] = 0;
                    since[i] = Now+.3;
                    s.Answers.Clear();
                    return;
                }
                used[i] = o.Id;
                accepted[i] = b.Net.AcceptTrade(o.Id);
            }
            while (Now < end)
            {
                foreach (var p in crowd) p.Update(Now);
                for (int i = 0; i < pairs; i++) Turn(i, true);
                System.Threading.Thread.Sleep(1);
            }
            // Every question that is still open gets its answer, if necessary from the restarted server.
            Until(() =>
            {
                for (int i = 0; i < pairs; i++) Turn(i, false);
                return crowd.All(p => p.Net.Line == LineState.Online && p.Net.OpenRequests == 0) && accepted.All(x => x == 0);
            }, 25);
            foreach (var p in crowd) p.Net.Ask(Want.Profile);
            Wait(1);
            int wrong = 0;
            for (int i = 0; i < crowd.Length; i++)
            {
                if (crowd[i].Net.Credits == credits[i] && Have(crowd[i], good) == goods[i]) continue;
                wrong++;
                Say($"WRONG trader {i} {crowd[i].Net.Line} {crowd[i].Net.Error}: {crowd[i].Net.Credits} credits instead of {credits[i]}, {Have(crowd[i], good)} goods instead of {goods[i]}");
            }
            Say(new Json().Add("wrong", wrong).Add("trades", done).Add("failed", failed).Add("again", again).Add("reconnects", crowd.Sum(p => p.Net.Reconnects)).Add("unanswered", crowd.Sum(p => p.Net.OpenRequests)).ToString());
            foreach (var p in crowd) p.Net.Quit(Now);
            return wrong == 0 && done > 0 ? 0 : 1;
        }

        // ---- people
        static int Social()
        {
            crowd = new[] { Enter("Ann", 1), Enter("Bob", 2), Enter("Cid", 3) };
            Player a = crowd[0], b = crowd[1], c = crowd[2];
            Client x = a.Net, y = b.Net, z = c.Net;
            x.Simple(Up.PartyNew);
            Until(() => x.PartyCode != "");
            y.JoinParty(x.PartyCode.ToLowerInvariant());
            Check(Until(() => x.Party.Count == 2 && y.Party.Count == 2), "party by code");
            z.JoinParty("QQQQQ");
            Check(Until(() => c.Notes.Count > 0) && z.PartyCode == "", "wrong party code is refused");
            y.Quick(0, 0);
            Check(Until(() => b.Notes.Count > 0) && y.Room == null, "only the leader starts the search");
            x.Quick(0, 0);
            Check(Until(() => x.Room != null && y.Room != null) && x.Room.Code == y.Room.Code, "party comes into one room");
            z.Quick(0, 0);
            Check(Until(() => z.Room != null) && z.Room.Code == x.Room.Code, "matchmaking fills the same public room");
            Check(Until(() => x.Playing && y.Playing && x.Self != null && y.Self != null, 15) && x.Self.Team == y.Self.Team, "party is in one team");
            Check(x.Mates.Count(m => m != null && m.Bot) == 7 && x.Mates.Count(m => m != null && !m.Bot) == 3, "seven bots fill the empty seats and are marked as bots");
            x.Friend(FriendOp.Ask, z.AccountId);
            Check(Until(() => z.Friends.Any(f => f.Asks && f.Id == x.AccountId)), "friend request arrives");
            z.Friend(FriendOp.Accept, x.AccountId);
            Check(Until(() => x.Friends.Any(f => !f.Asks && f.Online && f.Id == z.AccountId)), "friend accepted and shown online");
            x.Chat(Channel.Room, "hello \u0007there");
            Check(Until(() => b.Talk.Contains("hello there") && c.Talk.Contains("hello there")), "chat reaches the room without control characters");
            x.Chat(Channel.Party, "secret");
            Wait(.5);
            Check(b.Talk.Contains("secret") && !c.Talk.Contains("secret"), "party chat stays in the party");
            z.Mute(x.AccountId, true);
            Wait(.3);
            x.Chat(Channel.Room, "again");
            Wait(.5);
            Check(b.Talk.Contains("again") && !c.Talk.Contains("again"), "muted person is not heard");
            for (int i = 0; i < 20; i++) y.Chat(Channel.Room, "spam"+i);
            Wait(1);
            Check(a.Talk.Count(t => t.StartsWith("spam")) <= 6, "chat flood is stopped");
            int notes = c.Notes.Count;
            z.Report(y.AccountId, "spam");
            Check(Until(() => c.Notes.Count > notes), "report is confirmed");
            z.Leave();
            Check(Until(() => z.Room == null), "leaving the match");
            z.Create(1, 1, -1, false);
            Check(Until(() => z.Room != null && z.Room.Private && z.Room.Code != x.Room.Code), "private room");
            y.Join(z.Room.Code);
            Check(Until(() => y.Room.Code == z.Room.Code && z.Room.Members.Count == 2), "joined by code");
            y.Begin();
            Wait(.5);
            Check(!z.Room.Playing, "only the host starts");
            z.Begin();
            Check(Until(() => z.Playing && y.Playing) && z.Mates.Count(m => m != null) == 2, "private match without bots");
            foreach (var p in crowd) p.Net.Quit(Now);
            Say(new Json().Add("wrong", bad).ToString());
            return bad == 0 ? 0 : 1;
        }
    }
}
