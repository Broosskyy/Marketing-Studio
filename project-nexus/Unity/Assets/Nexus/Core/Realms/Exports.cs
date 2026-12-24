using System;
using System.Collections.Generic;
using System.Linq;

namespace Nexus
{
    /// <summary>
    /// What a being may carry out of a realm. Whoever makes a world decides what its ground is made of, so matter from there must not become
    /// wealth elsewhere: out goes what was brought in, kind by kind, and a small fixed amount per week. The rest waits in the realm.
    /// Turning cheap matter into dear one in there does not help, because the credit is for the kind that was brought.
    /// </summary>
    [Serializable] public sealed class Exports
    {
        public const double Week = 7*24*3600;
        /// <summary>What was brought in, what waits there, and what of the weekly amount is used, in grams.</summary>
        public string brought = "", waits = "";
        public long used;
        public double since;

        /// <summary>On arrival: everything carried is written down, and what waited here is handed over as far as it fits.</summary>
        public void Enter(Realm r, Stock bag)
        {
            if (r.Export) return;
            var b = new Stock(); foreach (var g in bag.All) b.Add(g.Key, g.Value);
            brought = b.Save();
            var w = Read(waits); foreach (var g in w.All.ToList()) w.Remove(g.Key, bag.Add(g.Key, g.Value));
            waits = w.Save();
        }

        /// <summary>On leaving: takes out of the bag what has to stay. Returns the grams that stay behind.</summary>
        public long Leave(Realm r, Stock bag, double now)
        {
            if (r.Export) return 0;
            Renew(now);
            var b = Read(brought); var w = Read(waits); long free = Math.Max(0, r.Weekly*1000L-used), stay = 0;
            foreach (var g in bag.All.ToList())
            {
                long over = g.Value-b[g.Key]; if (over <= 0) continue;
                long pass = Math.Min(over, free); free -= pass; used += pass; over -= pass;
                bag.Remove(g.Key, over); w.Add(g.Key, over); stay += over;
            }
            brought = ""; waits = w.Save(); return stay;
        }

        /// <summary>A thing made in there leaves only if its matter does: it counts like the grams it consists of. False means it stays.</summary>
        public bool Pass(Realm r, Made t, double now)
        {
            if (r.Export) return true;
            Renew(now);
            var b = Read(brought); long own = Math.Min(b[t.Matter], t.Grams), rest = t.Grams-own;
            if (rest > r.Weekly*1000L-used) return false;
            b.Remove(t.Matter, own); brought = b.Save(); used += rest; return true;
        }

        void Renew(double now) { if (now-since < Week && now >= since) return; since = now; used = 0; }
        static Stock Read(string s) { var k = new Stock(); k.Load(s); return k; }
    }
}
