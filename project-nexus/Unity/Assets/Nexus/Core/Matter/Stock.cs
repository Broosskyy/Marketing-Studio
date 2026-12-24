using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;

namespace Nexus
{
    /// <summary>Amounts of matter in grams: a bag, a heap, a debt. Whoever takes from one stock gives to another, see MatterWorld.</summary>
    public sealed class Stock
    {
        readonly SortedDictionary<byte, long> grams = new SortedDictionary<byte, long>();
        /// <summary>Largest weight in grams, 0 means no limit.</summary>
        public long Room;
        public long Total { get; private set; }
        public long this[byte m] => grams.TryGetValue(m, out long n) ? n : 0;
        public long this[string id] => this[Matters.Get(id).Net];
        public IEnumerable<KeyValuePair<byte, long>> All => grams;
        public bool Empty => Total == 0;
        public long Free => Room <= 0 ? long.MaxValue : Math.Max(0, Room-Total);

        /// <summary>Adds what fits and returns how much that was.</summary>
        public long Add(byte m, long n)
        {
            if (n <= 0 || m == 0) return 0;
            n = Math.Min(n, Free);
            if (n <= 0) return 0;
            grams[m] = checked(this[m]+n);
            Total += n;
            return n;
        }

        /// <summary>All of it or nothing.</summary>
        public bool Remove(byte m, long n)
        {
            long have = this[m];
            if (n < 0 || have < n) return false;
            if (have == n) grams.Remove(m); else grams[m] = have-n;
            Total -= n;
            return true;
        }

        /// <summary>As much as there is, up to n.</summary>
        public long Draw(byte m, long n) { n = Math.Max(0, Math.Min(n, this[m])); Remove(m, n); return n; }
        public void Clear() { grams.Clear(); Total = 0; }

        /// <summary>The matter there is most of, 0 when empty.</summary>
        public byte Most { get { byte b = 0; long n = 0; foreach (var g in grams) if (g.Value > n) { b = g.Key; n = g.Value; } return b; } }

        /// <summary>"stone:2600000,metal:40000". Ids and not numbers, so that a save can be read by people.</summary>
        public string Save()
        {
            var s = new StringBuilder();
            foreach (var g in grams) { if (s.Length > 0) s.Append(','); s.Append(Matters.Get(g.Key).Id).Append(':').Append(g.Value.ToString(CultureInfo.InvariantCulture)); }
            return s.ToString();
        }
        /// <summary>False and empty when the text is damaged.</summary>
        public bool Load(string text)
        {
            Clear();
            if (string.IsNullOrEmpty(text)) return true;
            foreach (var p in text.Split(','))
            {
                int k = p.IndexOf(':');
                if (k < 1 || !Matters.Has(p.Substring(0, k)) || !long.TryParse(p.Substring(k+1), NumberStyles.None, CultureInfo.InvariantCulture, out long n) || n <= 0 || n > 1L << 50) { Clear(); return false; }
                byte m = Matters.Get(p.Substring(0, k)).Net;
                if (m == 0) { Clear(); return false; }
                grams[m] = this[m]+n; Total += n;
            }
            return true;
        }
    }

    /// <summary>A thing that was made from matter. Its numbers follow from shape and matter, so any matter gives a thing of its own.</summary>
    public sealed class Made
    {
        /// <summary>A name of Shapes.</summary>
        public string Shape;
        public byte Matter;
        public long Grams;
        public MatterDef Def => Matters.Get(Matter);
        public float Kilos => Grams/1000f;
        /// <summary>What it adds to the force of a being that works with it: hard matter bites, heavy matter pushes.</summary>
        public int Force => (int)Math.Min(150, Def.Hardness*.9f+Math.Sqrt(Kilos)*2.5f);
        /// <summary>Damage of a blow and blows per second. Heavy is strong and slow.</summary>
        public float Damage => 12+(float)Math.Sqrt(Kilos)*9+Def.Hardness*.35f;
        public float Speed => Math.Max(.45f, 1.7f/(1+Kilos/60));
        public string Save() => Shape+":"+Def.Id+":"+Grams.ToString(CultureInfo.InvariantCulture);
        public static Made Load(string s)
        {
            var f = (s ?? "").Split(':');
            return f.Length == 3 && Matters.Get(f[1]).Solid && long.TryParse(f[2], NumberStyles.None, CultureInfo.InvariantCulture, out long g) && g > 0 ? new Made { Shape = f[0], Matter = Matters.Get(f[1]).Net, Grams = g } : null;
        }
    }
}
