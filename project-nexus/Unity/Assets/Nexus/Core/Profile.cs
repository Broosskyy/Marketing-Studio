using System;
using System.Collections.Generic;
using System.Linq;

namespace Nexus
{
    [Serializable] public class Stack { public string id; public int n; }
    [Serializable] public class Pair { public string k; public string v; }
    [Serializable] public class Num { public string k; public float v; }

    /// <summary>Everything that is written to disk. Plain fields so that any JSON serialiser can handle it.</summary>
    [Serializable]
    public class SaveData
    {
        public const int Current = 3;
        public int version = Current;
        public int credits = 250, xp, points;
        public List<Stack> items = new List<Stack>();
        public List<Pair> equipped = new List<Pair>();
        public List<string> skills = new List<string>();
        public List<string> flags = new List<string>();
        public List<Num> records = new List<Num>();
        public List<Num> supply = new List<Num>();
        public string voxels = "";
/// <summary>The character made in the editor. Used in place of Juno when custom is set.</summary>
        public bool custom;
        public PersonLook person = new PersonLook();
        public CampaignSave campaign = new CampaignSave();
        public float playtime;
        public double saved;
    }

    public enum Buy { Ok, NoCredits, Unknown, Owned, NotSold }

    /// <summary>Inventory, wallet, equipment, level and records of the player. No engine types, fully covered by tests.</summary>
    public sealed class Profile
    {
        public readonly SaveData Data;
        public readonly Market Market;
        public event Action Changed;
        public event Action<ItemDef, int> Gained;
        public event Action<int> LevelUp;

        public Profile(SaveData data = null)
        {
            bool fresh = data == null; Data = Migrate(data ?? new SaveData()); Market = new Market(Data);
            if (fresh) Starter();
        }

        void Starter()
        {
            foreach (var id in new[] { "vesper", "lark", "gravel", "tideblade", "halcyon", "core_ember", "paint_courier", "trail_amber", "impact_spark", "motte", "car_coral" }) Add(id, 1, true);
            Add("medgel", 2, true);
            foreach (var id in new[] { "lark", "tideblade", "halcyon", "core_ember", "paint_courier", "trail_amber", "impact_spark", "motte", "car_coral" }) Equip(id);
            Set("weapon2", "vesper"); Set("weapon3", "gravel");
        }

        static SaveData Migrate(SaveData d)
        {
            Campaign.Migrate(d);
            d.items = d.items ?? new List<Stack>(); d.equipped = d.equipped ?? new List<Pair>(); d.skills = d.skills ?? new List<string>(); d.flags = d.flags ?? new List<string>();
            d.records = d.records ?? new List<Num>(); d.supply = d.supply ?? new List<Num>(); d.voxels = d.voxels ?? ""; d.person = (d.person ?? new PersonLook()).Clean();
            d.items.RemoveAll(s => s == null || s.n <= 0 || Catalog.Get(s.id) == null); d.credits = Math.Max(0, d.credits); d.xp = Math.Max(0, d.xp);
            Campaign.Migrate(d);
            d.version = SaveData.Current; return d;
        }

        // ---- wallet and stacks
        public int Credits => Data.credits;
        public int Count(string id) { var s = Data.items.Find(x => x.id == id); return s?.n ?? 0; }
        public bool Owns(string id) => Count(id) > 0;
        public void Earn(int credits) { if (credits <= 0) return; Data.credits = (int)Math.Min(int.MaxValue, (long)Data.credits+credits); Changed?.Invoke(); }
        public bool Spend(int credits) { if (credits < 0 || Data.credits < credits) return false; Data.credits -= credits; Changed?.Invoke(); return true; }

        public bool Add(string id, int n = 1, bool silent = false)
        {
            var d = Catalog.Get(id); if (d == null || n <= 0) return false;
            var s = Data.items.Find(x => x.id == id);
            if (s == null) Data.items.Add(new Stack { id = id, n = d.Stacks ? n : 1 }); else if (d.Stacks) s.n += n; else { Earn(Math.Max(5, d.Price/5)); return false; }   // duplicates turn into credits
            if (!silent) Gained?.Invoke(d, n); Changed?.Invoke(); return true;
        }
        public bool Remove(string id, int n = 1)
        {
            var s = Data.items.Find(x => x.id == id); if (s == null || n <= 0 || s.n < n) return false;
            s.n -= n; if (s.n == 0) { Data.items.Remove(s); foreach (var e in Data.equipped.Where(e => e.v == id).ToList()) Data.equipped.Remove(e); }
            Changed?.Invoke(); return true;
        }

        // ---- shop
        public Buy Purchase(string id)
        {
            var d = Catalog.Get(id); if (d == null) return Buy.Unknown; if (d.Price <= 0 || d.Slot == Slot.Record || id == "maw_heart") return Buy.NotSold; if (!d.Stacks && Owns(id)) return Buy.Owned;
            int price = Market.Ask(d); if (!Spend(price)) return Buy.NoCredits;
            Market.Bought(d); Add(id); return Buy.Ok;
        }
        public int Sell(string id, int n = 1)
        {
            var d = Catalog.Get(id); if (d == null || n <= 0 || Count(id) < n || d.Price <= 0) return 0; if (!d.Stacks && Data.equipped.Any(e => e.v == id)) return 0;
            int sum = 0; for (int i = 0; i < n; i++) { sum += Market.Bid(d); Market.Sold(d); }
            Remove(id, n); Earn(sum); return sum;
        }

        // ---- equipment: keys are slot names, guns use weapon1..3
        public string Get(string key) => Data.equipped.Find(e => e.k == key)?.v;
        void Set(string key, string id) { var e = Data.equipped.Find(x => x.k == key); if (id == null) { if (e != null) Data.equipped.Remove(e); } else if (e == null) Data.equipped.Add(new Pair { k = key, v = id }); else e.v = id; }
        public static string Key(Slot s) => s == Slot.Weapon ? "weapon1" : s.ToString().ToLowerInvariant();
        public string Worn(Slot s) => Get(Key(s));
        public bool Equip(string id, int gunSlot = 1)
        {
            var d = Catalog.Get(id); if (d == null || !d.Equips || !Owns(id)) return false;
            if (d.Slot == Slot.Weapon)
            {
                gunSlot = Math.Max(1, Math.Min(3, gunSlot)); string key = "weapon"+gunSlot, old = Get(key);
                for (int i = 1; i <= 3; i++) if (Get("weapon"+i) == id && i != gunSlot) Set("weapon"+i, old);
                Set(key, id);
            }
            else Set(Key(d.Slot), id);
            Changed?.Invoke(); return true;
        }
        /// <summary>Wear something without owning it. Only used on preview copies in the showroom.</summary>
        public void Force(Slot s, string id) { Set(Key(s), id); Changed?.Invoke(); }
        public void Unequip(Slot s) { if (s == Slot.Shiny || s == Slot.Aura || s == Slot.Pet) { Set(Key(s), null); Changed?.Invoke(); } }

        // ---- level: each level needs 120 more xp than the last
        public static int XpFor(int level) => 60*level*(level-1)+240*(level-1);
        public int Level { get { int l = 1; while (l < 50 && Data.xp >= XpFor(l+1)) l++; return l; } }
        public float LevelProgress { get { int l = Level; return l >= 50 ? 1 : (Data.xp-XpFor(l))/(float)(XpFor(l+1)-XpFor(l)); } }
        public void Learn(int xp) { if (xp <= 0) return; int a = Level; Data.xp += xp; int b = Level; if (b > a) { Data.points += b-a; Earn(100*(b-a)); LevelUp?.Invoke(b); } Changed?.Invoke(); }

        public bool Has(string skill) => Data.skills.Contains(skill);
        public bool Unlock(string skill)
        {
            var s = Skills.Get(skill); if (s == null || Has(skill) || Data.points < s.Cost || (s.Needs != null && !Has(s.Needs))) return false;
            Data.points -= s.Cost; Data.skills.Add(skill); Changed?.Invoke(); return true;
        }

        // ---- flags and records
        public bool Flag(string f) => Data.flags.Contains(f);
        public bool Raise(string f) { if (Flag(f)) return false; Data.flags.Add(f); Changed?.Invoke(); return true; }
        public float Record(string k) => Data.records.Find(r => r.k == k)?.v ?? 0;
        /// <summary>Store a result if it beats the old one. Returns true for a new record.</summary>
        public bool Beat(string k, float v, bool lowerWins)
        {
            var r = Data.records.Find(x => x.k == k); if (r == null) { Data.records.Add(new Num { k = k, v = v }); return true; }
            if (lowerWins ? v >= r.v : v <= r.v) return false; r.v = v; return true;
        }
    }

    /// <summary>Prices react to what the player sells and buys, and drift back to normal.</summary>
    public sealed class Market
    {
        readonly SaveData data; public Market(SaveData d) { data = d; }
        Num Entry(string id) { var n = data.supply.Find(x => x.k == id); if (n == null) data.supply.Add(n = new Num { k = id }); return n; }
        public float Supply(string id) => data.supply.Find(x => x.k == id)?.v ?? 0;
        float Factor(ItemDef d) => (float)Math.Exp(-Supply(d.Id)*(d.Stacks ? .02 : .12));
        public int Ask(ItemDef d) => Math.Max(1, (int)Math.Round(d.Price*Clamp(Factor(d), .6f, 1.8f)));
        public int Bid(ItemDef d) => Math.Max(1, (int)Math.Floor(d.Price*(d.Stacks ? .7f : .45f)*Clamp(Factor(d), .35f, 1.3f)));   // always below the lowest asking price ratio
        public void Sold(ItemDef d) => Entry(d.Id).v = Math.Min(60, Entry(d.Id).v+1);
        public void Bought(ItemDef d) => Entry(d.Id).v = Math.Max(-25, Entry(d.Id).v-1);
        public void Tick(float minutes) { float k = (float)Math.Exp(-minutes*.12f); foreach (var n in data.supply) n.v *= k; data.supply.RemoveAll(n => Math.Abs(n.v) < .05f); }
        static float Clamp(float v, float a, float b) => v < a ? a : v > b ? b : v;
    }

    public sealed class SkillDef { public string Id, Name, Text, Needs; public int Cost = 1; }
    public static class Skills
    {
        public static readonly List<SkillDef> All = new List<SkillDef>
        {
            new SkillDef { Id = "air_dash", Name = "Second Wind", Text = "Dash twice before touching the ground." },
            new SkillDef { Id = "slipstream", Name = "Slipstream", Text = "Boosting costs 30% less energy.", Needs = "air_dash" },
            new SkillDef { Id = "meteor", Name = "Meteor", Text = "Landing shockwaves reach 50% further and stun.", Needs = "slipstream", Cost = 2 },
            new SkillDef { Id = "steady", Name = "Steady Hands", Text = "35% less recoil and spread." },
            new SkillDef { Id = "breaker", Name = "Breaker Rounds", Text = "Critical hits deal 25% more damage.", Needs = "steady" },
            new SkillDef { Id = "salvo", Name = "Full Salvo", Text = "Seeker missiles fire six more warheads.", Needs = "breaker", Cost = 2 },
            new SkillDef { Id = "riposte", Name = "Riposte", Text = "A perfect parry restores energy and staggers." },
            new SkillDef { Id = "lifeline", Name = "Lifeline", Text = "Melee hits restore health.", Needs = "riposte" },
            new SkillDef { Id = "ascendant", Name = "Ascendant", Text = "The Ascended form lasts 60% longer.", Needs = "lifeline", Cost = 2 },
        };
        public static SkillDef Get(string id) => All.Find(s => s.Id == id);
    }

    public sealed class Recipe { public string Id, Out; public int N = 1, Credits; public (string id, int n)[] In; public string Station = "bench"; }
    public static class Crafting
    {
        static Recipe R(string outId, int credits, string station, params (string, int)[] input) => new Recipe { Id = outId, Out = outId, Credits = credits, Station = station, In = input };
        public static readonly List<Recipe> All = new List<Recipe>
        {
            R("medgel", 0, "bench", ("alloy", 3)), R("cell", 0, "bench", ("prism", 1), ("alloy", 2)),
            R("sirocco", 120, "bench", ("alloy", 18)), R("lark_evo", 600, "bench", ("alloy", 30), ("prism", 10), ("voxel", 12)),
            R("helix", 500, "bench", ("alloy", 24), ("prism", 14)), R("core_tidal", 250, "bench", ("prism", 8), ("ore", 6)), R("core_prism", 600, "bench", ("prism", 18), ("crystal", 4)),
            R("core_fold", 1500, "bench", ("maw_heart", 1), ("crystal", 8)), R("paint_verdigris", 100, "bench", ("ore", 8)), R("paint_arcade", 400, "bench", ("voxel", 30)), R("trail_pixel", 200, "bench", ("voxel", 18)),
            R("motte_pixel", 300, "bench", ("voxel", 24), ("prism", 3)), R("shiny_pixel", 1000, "bench", ("maw_heart", 1), ("voxel", 40)),
            new Recipe { Id = "voxel_medgel", Out = "medgel", N = 2, Station = "terrace", In = new[] { ("timber", 4), ("stone", 6) } },
            new Recipe { Id = "voxel_aura", Out = "aura_pixel", Station = "terrace", In = new[] { ("crystal", 5), ("ore", 6), ("timber", 8) } },
        };
        public static bool Can(Profile p, Recipe r) => p.Credits >= r.Credits && r.In.All(i => p.Count(i.id) >= i.n) && (Catalog.Get(r.Out).Stacks || !p.Owns(r.Out));
        public static bool Make(Profile p, Recipe r) { if (!Can(p, r)) return false; foreach (var i in r.In) p.Remove(i.id, i.n); p.Spend(r.Credits); p.Add(r.Out, r.N); return true; }
    }

    /// <summary>Loot rolls. Deterministic for a given generator, so results can be tested and later moved to a server.</summary>
    public static class Loot
    {
        public struct Drop { public string Id; public int N; }
        public static List<Drop> Roll(Random r, int tier, bool anomaly)
        {
            var l = new List<Drop> { new Drop { Id = "credits", N = 8+r.Next(8)+tier*(10+r.Next(8)) } };
            if (r.NextDouble() < .55+.1*tier) l.Add(new Drop { Id = anomaly ? "voxel" : "alloy", N = 1+r.Next(1+tier) });
            if (r.NextDouble() < .10+.12*tier) l.Add(new Drop { Id = "prism", N = 1 });
            if (r.NextDouble() < .10) l.Add(new Drop { Id = "heart", N = 1 });
            if (tier >= 2 && r.NextDouble() < .05*tier) l.Add(new Drop { Id = Gear(r, tier), N = 1 });
            return l;
        }
        public static string Gear(Random r, int tier)
        {
            var pool = Catalog.All.Where(d => d.Equips && d.Price > 0).ToList(); double total = pool.Sum(d => Weight(d.Rarity, tier)), t = r.NextDouble()*total;
            foreach (var d in pool) { t -= Weight(d.Rarity, tier); if (t <= 0) return d.Id; } return pool[0].Id;
        }
        public static double Weight(Rarity r, int tier) => Math.Pow(.38, (int)r)*(1+tier*(int)r*.35);
    }
}
