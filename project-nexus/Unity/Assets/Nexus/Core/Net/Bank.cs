using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;

namespace Nexus.Net
{
    /// <summary>An online account. Money and items are not here but in the ledger of the Bank.</summary>
    public sealed class Account
    {
        public string Id, Name, Secret;
        public long Created, Seen;
        public int Matches, Wins, Kills, Deaths;
        /// <summary>Seconds since 1970 until which chat is blocked, and whether login is blocked.</summary>
        public long MutedUntil;
        public bool Banned;
        public string Paint = "paint_courier", Armor = "halcyon";
        public readonly HashSet<string> Friends = new HashSet<string>(), Asked = new HashSet<string>(), Blocked = new HashSet<string>();
        /// <summary>Credits from matches today, for the daily cap.</summary>
        public long Day;
        public int Earned;
        /// <summary>Highest request number that was carried out, and the results of the latest ones.</summary>
        public long LastRequest;
        internal readonly Queue<long> RecentOrder = new Queue<long>();
        internal readonly Dictionary<long, string> Recent = new Dictionary<long, string>();
        /// <summary>Name with the end of the id, because names are not unique.</summary>
        public string Tagged => Name+"#"+Id.Substring(Id.Length-4);
    }

    /// <summary>One entry of a transaction: this account gains or loses that many of an asset.</summary>
    public struct Entry
    {
        public string Who, Asset;
        public long N;

        public Entry(string who, string asset, long n)
        {
            Who = who;
            Asset = asset;
            N = n;
        }
    }

    public sealed class Listing
    {
        public string Id, Seller, Asset, Bidder = "";
        public int Count;
        public long Start, Buyout, Bid, End;
        public long Next => Bid == 0 ? Start : Bid+Math.Max(1, Bid/20);
    }

    public sealed class Offer
    {
        public string Id, From, To;
        public List<(string asset, int n)> Give = new List<(string, int)>(), Want = new List<(string, int)>();
        public long Until;
    }

    public struct Outcome
    {
        public bool Ok;
        public string Text;
        /// <summary>True when this request had been carried out before and only the stored result came back.</summary>
        public bool Again;

        public static Outcome Fail(string t) => new Outcome { Text = t };
        public static Outcome Done(string t) => new Outcome { Ok = true, Text = t };
    }

    /// <summary>
    /// Accounts, wallets, items, trades and auctions of the server. A double-entry ledger: every transaction moves assets between
    /// accounts and sums to zero, new money comes from the account $mint and fees go to $fee. One transaction is one journal line and
    /// therefore happens completely or not at all.
    /// </summary>
    public sealed class Bank : IDisposable
    {
        public const string Mint = "$mint", Fee = "$fee", Shop = "$shop", Credits = "credits", Xp = "xp";
        public const int DailyCap = 3000, StartCredits = 500;
        public const long MaxBalance = 5000000, MaxPrice = 250000;
        /// <summary>Every new account has these. They cannot be traded, otherwise new accounts would be a source of money.</summary>
        public static readonly string[] Starters = { "lark", "gravel", "longshore", "helix", "halcyon", "paint_courier" };
        const int Remember = 64;
        readonly Dictionary<string, Account> accounts = new Dictionary<string, Account>();
        readonly Dictionary<string, Dictionary<string, long>> holdings = new Dictionary<string, Dictionary<string, long>>();
        readonly Dictionary<string, Listing> listings = new Dictionary<string, Listing>();
        readonly Dictionary<string, Offer> offers = new Dictionary<string, Offer>();
        readonly HashSet<string> done = new HashSet<string>();
        readonly Queue<string> doneOrder = new Queue<string>();
        readonly string folder;
        readonly Func<long> clock;
        Journal journal;
        int generation;
        public long Transactions { get; private set; }
        public int Damage { get; private set; }
        public int Anomalies { get; private set; }
        public Journal Journal => journal;
        public Action<string> Log;

        public IEnumerable<Account> Accounts => accounts.Values;
        public IEnumerable<Listing> Listings => listings.Values;
        public IEnumerable<Offer> Offers => offers.Values;
        public long Now => clock();

        public Bank(string folder, Func<long> clock = null)
        {
            this.folder = folder;
            this.clock = clock ?? (() => DateTimeOffset.UtcNow.ToUnixTimeSeconds());
            Directory.CreateDirectory(folder);
            Load();
            Compact();
        }

        // ---- files
        string State(int g) => Path.Combine(folder, $"state-{g:000000}.txt");
        string Log_(int g) => Path.Combine(folder, $"journal-{g:000000}.txt");

        static List<int> Numbers(string folder, string kind)
        {
            var l = new List<int>();
            foreach (var f in Directory.GetFiles(folder, kind+"-*.txt"))
                if (int.TryParse(Path.GetFileNameWithoutExtension(f).Substring(kind.Length+1), out int n)) l.Add(n);
            l.Sort();
            return l;
        }

        void Load()
        {
            var states = Numbers(folder, "state");
            var logs = Numbers(folder, "journal");
            int from = 0;
            for (int i = states.Count-1; i >= 0; i--)
            {
                var l = Journal.ReadWhole(State(states[i]));
                if (l == null) continue;
                foreach (var s in l) Apply(s);
                from = states[i];
                break;
            }
            generation = Math.Max(from, Math.Max(states.LastOrDefault(), logs.LastOrDefault()));
            foreach (int g in logs)
            {
                if (g < from) continue;
                var records = Journal.Read(Log_(g), true, out int lost);
                foreach (var s in records) Apply(s);
                if (lost > 0)
                {
                    Damage += lost;
                    Anomaly("journal", "", $"{lost} records behind a damaged line in {Path.GetFileName(Log_(g))} are lost, a copy is kept");
                }
            }
        }

        /// <summary>Writes the whole state and starts a new journal. Done at start and end, and when the journal grew long.</summary>
        public void Compact()
        {
            journal?.Dispose();
            if (journal?.Error != null) return;
            generation++;
            Journal.WriteWhole(State(generation), Dump());
            journal = new Journal(Log_(generation));
            foreach (int g in Numbers(folder, "state")) if (g < generation-1) File.Delete(State(g));
            foreach (int g in Numbers(folder, "journal")) if (g < generation-1) File.Delete(Log_(g));
        }

        IEnumerable<string> Dump()
        {
            foreach (var a in accounts.Values) yield return Line(a);
            foreach (var a in accounts.Values)
                foreach (long r in a.RecentOrder) yield return string.Join("\t", "R", a.Id, r.ToString(), Clean(a.Recent[r]));
            foreach (var h in holdings) foreach (var e in h.Value) if (e.Value != 0) yield return string.Join("\t", "H", h.Key, e.Key, e.Value.ToString());
            foreach (var l in listings.Values) yield return "L\t"+Text(l);
            foreach (var d in doneOrder) yield return "D\t"+d;
        }

        static string Clean(string s) => (s ?? "").Replace('\t', ' ').Replace('\n', ' ').Replace('\r', ' ');

        static string Line(Account a)
        {
            string J(HashSet<string> h) => string.Join(",", h);
            return string.Join("\t", "A", a.Id, Clean(a.Name), a.Secret, a.Created, a.Seen, a.Matches, a.Wins, a.Kills, a.Deaths, a.MutedUntil, a.Banned ? 1 : 0, a.Paint, a.Armor, J(a.Friends), J(a.Asked), J(a.Blocked), a.Day, a.Earned, a.LastRequest);
        }

        static string Text(Listing l) => string.Join("|", l.Id, l.Seller, l.Asset, l.Count, l.Start, l.Buyout, l.Bid, l.Bidder, l.End);

        static Listing ReadListing(string s)
        {
            var f = s.Split('|');
            return new Listing { Id = f[0], Seller = f[1], Asset = f[2], Count = int.Parse(f[3]), Start = long.Parse(f[4]), Buyout = long.Parse(f[5]), Bid = long.Parse(f[6]), Bidder = f[7], End = long.Parse(f[8]) };
        }

        /// <summary>Carries out one record. The same code runs live and when the journal is read after a crash.</summary>
        void Apply(string s)
        {
            var f = s.Split('\t');
            switch (f[0])
            {
                case "A":
                    ReadAccount(f);
                    break;
                case "R":
                    Note(accounts[f[1]], long.Parse(f[2]), f[3]);
                    break;
                case "H":
                    Wallet(f[1])[f[2]] = long.Parse(f[3]);
                    break;
                case "L":
                    var l = ReadListing(f[1]);
                    listings[l.Id] = l;
                    break;
                case "D":
                    Mark(f[1]);
                    break;
                case "T":
                    ApplyTransaction(f);
                    break;
            }
        }

        void ReadAccount(string[] f)
        {
            if (!accounts.TryGetValue(f[1], out var a)) accounts[f[1]] = a = new Account { Id = f[1] };
            a.Name = f[2];
            a.Secret = f[3];
            a.Created = long.Parse(f[4]);
            a.Seen = long.Parse(f[5]);
            a.Matches = int.Parse(f[6]);
            a.Wins = int.Parse(f[7]);
            a.Kills = int.Parse(f[8]);
            a.Deaths = int.Parse(f[9]);
            a.MutedUntil = long.Parse(f[10]);
            a.Banned = f[11] == "1";
            a.Paint = f[12];
            a.Armor = f[13];
            Fill(a.Friends, f[14]);
            Fill(a.Asked, f[15]);
            Fill(a.Blocked, f[16]);
            a.Day = long.Parse(f[17]);
            a.Earned = int.Parse(f[18]);
            a.LastRequest = Math.Max(a.LastRequest, long.Parse(f[19]));
        }

        static void Fill(HashSet<string> h, string s)
        {
            h.Clear();
            foreach (var x in s.Split(new[] { ',' }, StringSplitOptions.RemoveEmptyEntries)) h.Add(x);
        }

        // ---- ledger
        Dictionary<string, long> Wallet(string who)
        {
            if (!holdings.TryGetValue(who, out var w)) holdings[who] = w = new Dictionary<string, long>();
            return w;
        }

        public long Balance(string who, string asset) => holdings.TryGetValue(who, out var w) && w.TryGetValue(asset, out long n) ? n : 0;
        public IEnumerable<KeyValuePair<string, long>> Holdings(string who) => holdings.TryGetValue(who, out var w) ? w : Enumerable.Empty<KeyValuePair<string, long>>();

        static void Note(Account a, long request, string result)
        {
            if (a.Recent.ContainsKey(request)) return;
            a.Recent[request] = result;
            a.RecentOrder.Enqueue(request);
            a.LastRequest = Math.Max(a.LastRequest, request);
            while (a.RecentOrder.Count > Remember) a.Recent.Remove(a.RecentOrder.Dequeue());
        }

        void Mark(string id)
        {
            if (!done.Add(id)) return;
            doneOrder.Enqueue(id);
            while (doneOrder.Count > 20000) done.Remove(doneOrder.Dequeue());
        }

        /// <summary>
        /// T, id, time, kind, entries, change of a listing, requesting account, request number, result.
        /// </summary>
        void ApplyTransaction(string[] f)
        {
            Mark(f[1]);
            Transactions++;
            foreach (var e in f[4].Split(new[] { ';' }, StringSplitOptions.RemoveEmptyEntries))
            {
                var p = e.Split(',');
                var w = Wallet(p[0]);
                w.TryGetValue(p[1], out long have);
                long now = have+long.Parse(p[2]);
                if (now == 0) w.Remove(p[1]);
                else w[p[1]] = now;
                if (f[3] == "match" && p[1] == Credits && accounts.TryGetValue(p[0], out var who)) Daily(who, long.Parse(f[2]), (int)long.Parse(p[2]));
            }
            if (f[5].StartsWith("+"))
            {
                var l = ReadListing(f[5].Substring(1));
                listings[l.Id] = l;
            }
            else if (f[5].StartsWith("-")) listings.Remove(f[5].Substring(1));
            if (f[6] != "" && accounts.TryGetValue(f[6], out var a)) Note(a, long.Parse(f[7]), f[8]);
        }

        static void Daily(Account a, long time, int n)
        {
            if (a.Day != time/86400)
            {
                a.Day = time/86400;
                a.Earned = 0;
            }
            a.Earned += n;
        }

        /// <summary>Checks and carries out a transaction. Nothing changes when any part of it is impossible.</summary>
        Outcome Commit(string id, string kind, List<Entry> entries, string listing, Account asker, long request, string result, Action<Outcome> safe)
        {
            if (journal.Error != null) return Outcome.Fail("storage failure, nothing was changed");
            if (done.Contains(id)) return Outcome.Fail("already done");
            var sum = new Dictionary<string, long>();
            var after = new Dictionary<(string, string), long>();
            foreach (var e in entries)
            {
                sum.TryGetValue(e.Asset, out long s);
                sum[e.Asset] = s+e.N;
                var k = (e.Who, e.Asset);
                if (!after.TryGetValue(k, out long have)) have = Balance(e.Who, e.Asset);
                after[k] = have+e.N;
            }
            foreach (long v in sum.Values) if (v != 0) throw new InvalidOperationException("transaction does not balance");
            foreach (var a in after)
            {
                bool source = a.Key.Item1 == Mint || a.Key.Item1 == Shop;
                if (a.Value < 0 && !source) return Outcome.Fail(a.Key.Item2 == Credits ? "not enough credits" : "item is missing");
                if (a.Value > MaxBalance && a.Key.Item1[0] != '$')
                {
                    Anomaly("cap", a.Key.Item1, $"{kind} would raise {a.Key.Item2} to {a.Value}");
                    return Outcome.Fail("balance limit reached");
                }
            }
            string line = string.Join("\t", "T", id, Now, kind, string.Join(";", entries.Select(e => $"{e.Who},{e.Asset},{e.N}")), listing ?? "", asker?.Id ?? "", request, Clean(result));
            Apply(line);
            var o = Outcome.Done(result);
            journal.Append(line, () => safe?.Invoke(o));
            if (journal.Lines > 200000) Compact();
            return o;
        }

        static List<Entry> Move(List<Entry> l, string from, string to, string asset, long n)
        {
            if (n == 0) return l;
            l.Add(new Entry(from, asset, -n));
            l.Add(new Entry(to, asset, n));
            return l;
        }

        /// <summary>Whether a request with this number may run. A repeated one gets its old result, an outdated one is refused.</summary>
        bool Fresh(Account a, long request, out Outcome o)
        {
            o = default;
            if (a.Recent.TryGetValue(request, out var r))
            {
                o = new Outcome { Ok = true, Text = r, Again = true };
                return false;
            }
            if (request > a.LastRequest) return true;
            Anomaly("replay", a.Id, $"request {request} is older than {a.LastRequest}");
            o = Outcome.Fail("outdated request");
            return false;
        }

        /// <summary>Runs an operation. "safe" is called when the result may be told, which is after it reached the disk.</summary>
        void Run(Account a, long request, Action<Outcome> safe, Func<Outcome> work)
        {
            if (!Fresh(a, request, out var o))
            {
                safe(o);
                return;
            }
            o = work();
            if (!o.Ok) safe(o);
        }

        /// <summary>Every asset must add up to zero over all accounts, and no person may be in debt.</summary>
        public string Audit()
        {
            var sum = new Dictionary<string, long>();
            foreach (var h in holdings)
                foreach (var e in h.Value)
                {
                    sum.TryGetValue(e.Key, out long s);
                    sum[e.Key] = s+e.Value;
                    if (e.Value < 0 && h.Key != Mint && h.Key != Shop) return $"{h.Key} has {e.Value} {e.Key}";
                }
            foreach (var s in sum) if (s.Value != 0) return $"{s.Key} is off by {s.Value}";
            foreach (var h in holdings) if (h.Key.StartsWith("$esc:") && h.Value.Any(e => e.Value != 0) && !listings.ContainsKey(h.Key.Substring(5))) return "escrow without a listing: "+h.Key;
            return null;
        }

        public void Anomaly(string kind, string who, string text)
        {
            Anomalies++;
            string l = string.Join("\t", DateTime.UtcNow.ToString("s", CultureInfo.InvariantCulture), kind, who, Clean(text));
            Log?.Invoke("anomaly "+l);
            Write("anomalies.log", l);
        }

        public void Write(string file, string line)
        {
            try
            {
                File.AppendAllText(Path.Combine(folder, file), line+"\n");
            }
            catch (IOException e)
            {
                Log?.Invoke("cannot write "+file+": "+e.Message);
            }
        }

        // ---- accounts
        public static string CleanName(string s)
        {
            var b = new StringBuilder();
            foreach (char c in s ?? "") if ((char.IsLetterOrDigit(c) || c == '_' || c == '-' || c == ' ' && b.Length > 0) && b.Length < 16) b.Append(c);
            string n = b.ToString().Trim();
            return n.Length >= 3 ? n : "Courier";
        }

        /// <summary>Makes a guest account. The secret is returned once and only its hash is stored.</summary>
        public Account Create(string name, out string secret, Action safe = null)
        {
            byte[] key = Crypt.Random(32);
            secret = Crypt.Hex(key);
            var a = new Account { Id = "P"+Crypt.Code(10), Name = CleanName(name), Secret = Crypt.Hex(Crypt.Hash(key)), Created = Now, Seen = Now };
            accounts[a.Id] = a;
            Save(a);
            var l = Move(new List<Entry>(), Mint, a.Id, Credits, StartCredits);
            foreach (var i in Starters) Move(l, Mint, a.Id, i, 1);
            Commit("start:"+a.Id, "start", l, null, null, 0, "", o => safe?.Invoke());
            return a;
        }

        public void Save(Account a, Action safe = null) => journal.Append(Line(a), safe);
        public Account Find(string id) => id != null && accounts.TryGetValue(id, out var a) ? a : null;

        public Account Login(string id, string secret)
        {
            var a = Find(id);
            byte[] key = Crypt.FromHex(secret);
            if (a == null || key == null || !Crypt.Same(Crypt.Hash(key), Crypt.FromHex(a.Secret))) return null;
            a.Seen = Now;
            return a;
        }

        public int Level(Account a)
        {
            long x = Balance(a.Id, Xp);
            int l = 1;
            while (l < 100 && x >= 250L*l*(l+1)/2) l++;
            return l;
        }

        // ---- money and goods
        /// <summary>Reward of a match. The id of the match makes a second payout impossible.</summary>
        public int Reward(string match, Account a, int credits, int xp)
        {
            long day = Now/86400;
            int earned = a.Day == day ? a.Earned : 0;
            int pay = Math.Max(0, Math.Min(credits, DailyCap-earned));
            var l = Move(new List<Entry>(), Mint, a.Id, Credits, pay);
            Move(l, Mint, a.Id, Xp, xp);
            if (l.Count == 0) return 0;
            return Commit("match:"+match+":"+a.Id, "match", l, null, null, 0, "", null).Ok ? pay : 0;
        }

        /// <summary>For the admin console and tests.</summary>
        public Outcome Grant(string who, string asset, int n)
        {
            if (Find(who) == null || n <= 0 || n > 100000 || asset != Credits && asset != Xp && Catalog.Get(asset) == null) return Outcome.Fail("not possible");
            Anomaly("grant", who, $"admin gave {n} {asset}");
            return Commit("grant:"+Crypt.Code(12), "grant", Move(new List<Entry>(), Mint, who, asset, n), null, null, 0, "granted", null);
        }

        public static bool Tradable(string asset)
        {
            var d = Catalog.Get(asset);
            return d != null && d.Price > 0 && d.Slot != Slot.Record && Array.IndexOf(Starters, asset) < 0;
        }

        static long Worth(string asset, long n) => asset == Credits ? n : (Catalog.Get(asset)?.Price ?? 0)*n;

        public void Buy(Account a, long request, string item, int n, Action<Outcome> safe) => Run(a, request, safe, () =>
        {
            if (!Tradable(item) || n < 1 || n > 99) return Outcome.Fail("not for sale");
            var d = Catalog.Get(item);
            if (!d.Stacks && (n > 1 || Balance(a.Id, item) > 0)) return Outcome.Fail("already owned");
            var l = Move(new List<Entry>(), a.Id, Shop, Credits, (long)d.Price*n);
            Move(l, Shop, a.Id, item, n);
            return Commit($"buy:{a.Id}:{request}", "buy", l, null, a, request, $"bought {n} {item}", safe);
        });

        // ---- trade between two people
        public Outcome Propose(Account from, Account to, List<(string asset, int n)> give, List<(string asset, int n)> want, out Offer offer)
        {
            offer = null;
            if (to == null || from == to) return Outcome.Fail("nobody to trade with");
            if (to.Blocked.Contains(from.Id)) return Outcome.Fail("not available");
            if (give.Count+want.Count == 0 || give.Count > 6 || want.Count > 6) return Outcome.Fail("empty offer");
            foreach (var x in give.Concat(want))
                if (x.n < 1 || x.n > MaxPrice || x.asset != Credits && !Tradable(x.asset)) return Outcome.Fail("cannot be traded");
            foreach (var x in give) if (Balance(from.Id, x.asset) < x.n) return Outcome.Fail(x.asset == Credits ? "not enough credits" : "item is missing");
            if (offers.Values.Count(o => o.From == from.Id) >= 5) return Outcome.Fail("too many open offers");
            offer = new Offer { Id = Crypt.Code(12), From = from.Id, To = to.Id, Give = give, Want = want, Until = Now+120 };
            offers[offer.Id] = offer;
            return Outcome.Done("offered");
        }

        public Offer FindOffer(string id) => id != null && offers.TryGetValue(id, out var o) ? o : null;

        public bool Withdraw(Account a, string id)
        {
            var o = FindOffer(id);
            return o != null && (o.From == a.Id || o.To == a.Id) && offers.Remove(id);
        }

        /// <summary>Five percent of traded credits leave the game, rounded up.</summary>
        public static long TradeFee(long credits) => (credits+19)/20;

        void Hand(List<Entry> l, string from, string to, List<(string asset, int n)> what)
        {
            foreach (var x in what)
            {
                long fee = x.asset == Credits ? TradeFee(x.n) : 0;
                Move(l, from, to, x.asset, x.n-fee);
                Move(l, from, Fee, x.asset, fee);
            }
        }

        public void Accept(Account a, long request, string id, Action<Outcome> safe) => Run(a, request, safe, () =>
        {
            var o = FindOffer(id);
            if (o == null || o.To != a.Id || o.Until < Now) return Outcome.Fail("the offer is gone");
            var l = new List<Entry>();
            Hand(l, o.From, o.To, o.Give);
            Hand(l, o.To, o.From, o.Want);
            var r = Commit("trade:"+o.Id, "trade", l, null, a, request, "traded", safe);
            if (!r.Ok) return r;
            offers.Remove(id);
            long x = o.Give.Sum(g => Worth(g.asset, g.n)), y = o.Want.Sum(g => Worth(g.asset, g.n));
            if (Math.Max(x, y) > 2000 && Math.Max(x, y) > 20*Math.Max(1, Math.Min(x, y))) Anomaly("one-sided trade", a.Id, $"{o.From} gave {x}, got {y}");
            return r;
        });

        // ---- auction house
        static string Escrow(string id) => "$esc:"+id;
        public static long ListingFee(long start) => Math.Max(5, start/50);
        public static long SaleFee(long price) => (price*8+99)/100;

        public void List(Account a, long request, string item, int n, long start, long buyout, int seconds, Action<Outcome> safe) => Run(a, request, safe, () =>
        {
            if (!Tradable(item) || n < 1 || n > 99) return Outcome.Fail("cannot be traded");
            if (start < 1 || start > MaxPrice || buyout != 0 && (buyout < start || buyout > MaxPrice) || seconds < 5 || seconds > 48*3600) return Outcome.Fail("price or time is not allowed");
            if (listings.Values.Count(x => x.Seller == a.Id) >= 20) return Outcome.Fail("too many listings");
            var l = new Listing { Id = Crypt.Code(10), Seller = a.Id, Asset = item, Count = n, Start = start, Buyout = buyout, End = Now+seconds };
            var e = Move(new List<Entry>(), a.Id, Escrow(l.Id), item, n);
            Move(e, a.Id, Fee, Credits, ListingFee(start));
            return Commit("list:"+l.Id, "list", e, "+"+Text(l), a, request, l.Id, safe);
        });

        public void Bid(Account a, long request, string id, long amount, Action<Outcome> safe) => Run(a, request, safe, () =>
        {
            if (!listings.TryGetValue(id ?? "", out var l) || l.End <= Now) return Outcome.Fail("the auction is over");
            if (l.Seller == a.Id) return Outcome.Fail("own auction");
            if (l.Buyout > 0 && amount >= l.Buyout) return Settle(l, a, l.Buyout, request, safe);
            if (amount < l.Next || amount > MaxPrice) return Outcome.Fail("the bid is too low");
            var e = new List<Entry>();
            if (l.Bid > 0) Move(e, Escrow(l.Id), l.Bidder, Credits, l.Bid);
            Move(e, a.Id, Escrow(l.Id), Credits, amount);
            var n = ReadListing(Text(l));
            n.Bid = amount;
            n.Bidder = a.Id;
            // A bid in the last seconds gives the others time to answer.
            n.End = Math.Max(l.End, Now+10);
            return Commit($"bid:{l.Id}:{a.Id}:{request}", "bid", e, "+"+Text(n), a, request, "bid placed", safe);
        });

        Outcome Settle(Listing l, Account buyer, long price, long request, Action<Outcome> safe)
        {
            var e = new List<Entry>();
            if (l.Bid > 0) Move(e, Escrow(l.Id), l.Bidder, Credits, l.Bid);
            long fee = SaleFee(price);
            Move(e, buyer.Id, l.Seller, Credits, price-fee);
            Move(e, buyer.Id, Fee, Credits, fee);
            Move(e, Escrow(l.Id), buyer.Id, l.Asset, l.Count);
            return Commit("sold:"+l.Id, "sold", e, "-"+l.Id, safe == null ? null : buyer, request, "bought", safe);
        }

        public void Cancel(Account a, long request, string id, Action<Outcome> safe) => Run(a, request, safe, () =>
        {
            if (!listings.TryGetValue(id ?? "", out var l) || l.Seller != a.Id) return Outcome.Fail("the auction is over");
            if (l.Bid > 0) return Outcome.Fail("somebody already bid");
            return Commit("cancel:"+l.Id, "cancel", Move(new List<Entry>(), Escrow(l.Id), a.Id, l.Asset, l.Count), "-"+l.Id, a, request, "cancelled", safe);
        });

        readonly List<Listing> due = new List<Listing>();

        /// <summary>Ends auctions and forgets old offers. Call it about once a second.</summary>
        public void Tick()
        {
            due.Clear();
            foreach (var l in listings.Values) if (l.End <= Now) due.Add(l);
            foreach (var l in due)
            {
                if (l.Bid > 0) Settle(l, accounts[l.Bidder], l.Bid, 0, null);
                else Commit("back:"+l.Id, "back", Move(new List<Entry>(), Escrow(l.Id), l.Seller, l.Asset, l.Count), "-"+l.Id, null, 0, "", null);
            }
            if (offers.Count > 0) foreach (var o in offers.Values.Where(o => o.Until < Now).ToList()) offers.Remove(o.Id);
        }

        /// <summary>Removes a person's data on request. The ledger keeps the anonymous id, because other people's trades refer to it.</summary>
        public void Forget(Account a)
        {
            foreach (var o in accounts.Values)
                if (o.Friends.Remove(a.Id) | o.Asked.Remove(a.Id) | o.Blocked.Remove(a.Id)) Save(o);
            a.Name = "deleted";
            a.Secret = Crypt.Hex(Crypt.Hash(Crypt.Random(32)));
            a.Friends.Clear();
            a.Asked.Clear();
            a.Blocked.Clear();
            a.Banned = true;
            Save(a);
        }

        public void Dispose()
        {
            if (journal.Error == null) Compact();
            journal.Dispose();
        }
    }
}
