using System;
using System.Collections.Generic;

namespace Nexus
{
    /// <summary>What somebody may do with the matter of a place.</summary>
    [Flags] public enum Right : byte { None = 0, Break = 1, Build = 2, Turn = 4, Gather = 8, Restore = 16, Give = 32, Work = Break | Build | Turn | Gather, All = 63 }

    /// <summary>A box of cells with an owner. Both corners belong to it.</summary>
    public sealed class Plot
    {
        /// <summary>Fixed for ever within its realm.</summary>
        public string Id = "", Owner = "";
        public int X0, Y0, Z0, X1, Y1, Z1;
        /// <summary>Rights of everybody else.</summary>
        public Right Others;
        /// <summary>Nobody changes anything here, not even the owner: gates, places of arrival, story places.</summary>
        public bool Guarded;
        public readonly Dictionary<string, Right> Friends = new Dictionary<string, Right>();
        public bool Has(int x, int y, int z) => x >= X0 && y >= Y0 && z >= Z0 && x <= X1 && y <= Y1 && z <= Z1;
        public long Volume => (long)(X1-X0+1)*(Y1-Y0+1)*(Z1-Z0+1);
        public Right Of(string who) => Guarded ? Right.None : who == Owner && who != "" ? Right.All : Friends.TryGetValue(who, out var r) ? r : Others;
    }

    /// <summary>All plots of a realm. The smallest one at a place decides, so a guarded gate can stand on private ground.</summary>
    public sealed class Plots
    {
        /// <summary>Rights where no plot is.</summary>
        public Right Open = Right.Work;
        readonly List<Plot> all = new List<Plot>();
        readonly Dictionary<long, List<Plot>> near = new Dictionary<long, List<Plot>>();
        public IReadOnlyList<Plot> All => all;
        public Plot Find(string id) => all.Find(p => p.Id == id);

        /// <summary>False when the box is turned around, too large, the id is taken, or it would cut into the plot of somebody else.</summary>
        public bool Add(Plot p)
        {
            if (p.X1 < p.X0 || p.Y1 < p.Y0 || p.Z1 < p.Z0 || p.Volume > 1 << 24 || string.IsNullOrEmpty(p.Id) || Find(p.Id) != null) return false;
            foreach (var o in all) if (!p.Guarded && !o.Guarded && o.Owner != p.Owner && o.X0 <= p.X1 && p.X0 <= o.X1 && o.Y0 <= p.Y1 && p.Y0 <= o.Y1 && o.Z0 <= p.Z1 && p.Z0 <= o.Z1) return false;
            all.Add(p);
            for (int y = p.Y0 >> 4; y <= p.Y1 >> 4; y++) for (int z = p.Z0 >> 4; z <= p.Z1 >> 4; z++) for (int x = p.X0 >> 4; x <= p.X1 >> 4; x++)
            {
                long k = MatterGrid.Key(x, y, z);
                if (!near.TryGetValue(k, out var l)) near[k] = l = new List<Plot>();
                l.Add(p); l.Sort((a, b) => a.Volume.CompareTo(b.Volume));
            }
            return true;
        }
        public void Remove(Plot p) { all.Remove(p); foreach (var l in near.Values) l.Remove(p); }

        public Plot At(int x, int y, int z)
        {
            if (near.Count == 0 || !near.TryGetValue(MatterGrid.Key(x >> 4, y >> 4, z >> 4), out var l)) return null;
            foreach (var p in l) if (p.Has(x, y, z)) return p;
            return null;
        }
        public MatterNo Check(string who, int x, int y, int z, Right need)
        {
            var p = At(x, y, z);
            if (p == null) return (Open & need) == need ? MatterNo.None : MatterNo.Forbidden;
            if (p.Guarded) return MatterNo.Guarded;
            return (p.Of(who) & need) == need ? MatterNo.None : MatterNo.Forbidden;
        }
    }
}
