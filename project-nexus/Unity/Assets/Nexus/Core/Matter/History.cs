using System;
using System.Collections.Generic;

namespace Nexus
{
    public struct Change { public int X, Y, Z; public ushort Before, After; }

    /// <summary>One request and all cells it changed, in the order they were changed.</summary>
    public sealed class MatterDeed
    {
        public long Id;
        public double Time;
        public string Who;
        public MatterDo What;
        public readonly List<Change> Cells = new List<Change>();
        /// <summary>Taken back already.</summary>
        public bool Undone;
    }

    /// <summary>Who changed what and when, as far back as the limit of cells allows. The oldest entries go first.</summary>
    public sealed class History
    {
        readonly LinkedList<MatterDeed> all = new LinkedList<MatterDeed>();
        public int Limit = 200000;
        public int Cells { get; private set; }
        public int Count => all.Count;
        public long Next { get; internal set; } = 1;
        /// <summary>Newest first.</summary>
        public IEnumerable<MatterDeed> Backwards { get { for (var n = all.Last; n != null; n = n.Previous) yield return n.Value; } }
        public MatterDeed Last => all.Last?.Value;
        internal void Add(MatterDeed d)
        {
            all.AddLast(d); Cells += d.Cells.Count;
            while (Cells > Limit && all.Count > 1) { Cells -= all.First.Value.Cells.Count; all.RemoveFirst(); }
        }
        public void Clear() { all.Clear(); Cells = 0; }
    }

    /// <summary>Broken matter on the ground, waiting for somebody to pick it up.</summary>
    public sealed class Heap
    {
        public int Id;
        public int X, Y, Z;
        /// <summary>Who broke it. It pays first when the place is restored.</summary>
        public string By = "";
        public readonly Stock Of = new Stock();
        /// <summary>Realm time from which it lies still and until which it stays.</summary>
        public double From, Until;
    }
}
