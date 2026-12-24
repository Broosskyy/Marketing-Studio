using System;
using System.Collections.Generic;

namespace Nexus
{
    /// <summary>A form of existence as data. It gives a being its matter, its answer to a hit and what it can do from birth. It never decides which gear or path is open.</summary>
    public sealed class BeingKind
    {
        /// <summary>Fixed for ever, stored in saves.</summary>
        public string Id;
        /// <summary>Fixed for ever, sent over the network.</summary>
        public byte Net;
        public string Name;
        public Stuff Stuff;
        public Manner Manner;
        /// <summary>The usual body, a being may have another one.</summary>
        public string Body;
        public Can Can = Can.Jump;
        /// <summary>Socket that counts as the good spot when aimed at, null when every place is alike. A hit there counts as HitZone.Weak or, on a crown, as HitZone.Head.</summary>
        public string Weak;
        /// <summary>What it lives on. The first one pays for abilities that do not name another.</summary>
        public string[] Pools = { "energy" };
        /// <summary>Abilities it has without learning.</summary>
        public string[] Born = Array.Empty<string>();
    }

    /// <summary>All kinds. New ones are entries, code never asks for one by name.</summary>
    public static class BeingKinds
    {
        public static readonly List<BeingKind> All = new List<BeingKind>();
        static readonly Dictionary<string, BeingKind> byId = new Dictionary<string, BeingKind>();
        static readonly BeingKind[] byNet = new BeingKind[256];

        static BeingKinds()
        {
            const Can people = Can.Jump | Can.Climb | Can.WallRun | Can.Grapple | Can.Dash | Can.Drive | Can.Carry;
            Add(new BeingKind { Id = "human", Net = 0, Name = "Human", Stuff = Stuff.Flesh, Manner = Manner.Buckle, Body = "juno", Weak = "head", Can = people });
            Add(new BeingKind { Id = "construct", Net = 1, Name = "Construct", Stuff = Stuff.Metal, Manner = Manner.Rock, Body = "gimbal", Weak = "visor", Can = Can.Jump | Can.Dash | Can.Grapple | Can.Carry, Born = new[] { "stitchline" } });
            Add(new BeingKind { Id = "geometric", Net = 2, Name = "Geometric", Stuff = Stuff.Crystal, Manner = Manner.Rearrange, Body = "tessel", Weak = "core", Can = Can.Jump | Can.Hover | Can.Glide | Can.Dash, Born = new[] { "closing_figure" } });
            Add(new BeingKind { Id = "swarm", Net = 3, Name = "Swarm", Stuff = Stuff.Swarm, Manner = Manner.Scatter, Body = "murmur", Can = Can.Fly | Can.Hover | Can.Squeeze | Can.Climb, Born = new[] { "thousand_errands" } });
            Add(new BeingKind { Id = "liquid", Net = 4, Name = "Liquid", Stuff = Stuff.Liquid, Manner = Manner.Ripple, Body = "rill", Can = Can.Jump | Can.Swim | Can.Squeeze | Can.Climb, Born = new[] { "undertow" } });
            Add(new BeingKind { Id = "energy", Net = 5, Name = "Energy", Stuff = Stuff.Energy, Manner = Manner.Dim, Body = "tessel", Can = Can.Fly | Can.Hover | Can.Dash, Born = new[] { "small_eclipse" } });
            Add(new BeingKind { Id = "giant", Net = 6, Name = "Giant", Stuff = Stuff.Stone, Manner = Manner.Rock, Body = "tor", Weak = "head", Can = Can.Carry, Born = new[] { "borrowed_ground" } });
            Add(new BeingKind { Id = "plant", Net = 7, Name = "Grown", Stuff = Stuff.Plant, Manner = Manner.Rock, Body = "sedge", Weak = "core", Can = Can.Jump | Can.Climb | Can.Carry, Born = new[] { "rootrise", "lantern_oath" } });
            // Small is a size and not a kind: a thumb-sized construct is a construct. This one is here because its answer to a hit is its own.
            Add(new BeingKind { Id = "smallfolk", Net = 8, Name = "Smallfolk", Stuff = Stuff.Metal, Manner = Manner.Tumble, Body = "thimble", Weak = "head", Can = people | Can.Squeeze, Born = new[] { "loud_little" } });
        }
        public static void Add(BeingKind k)
        {
            if (byId.ContainsKey(k.Id) || byNet[k.Net] != null) throw new ArgumentException("kind exists: "+k.Id+" "+k.Net);
            All.Add(k); byId[k.Id] = k; byNet[k.Net] = k;
        }
        public static BeingKind Get(string id) => id != null && byId.TryGetValue(id, out var k) ? k : byNet[0];
        public static BeingKind Get(byte net) => byNet[net] ?? byNet[0];
        public static bool Has(string id) => id != null && byId.ContainsKey(id);
    }

    /// <summary>
    /// The world a being comes from. It opens something and never closes anything. Only the city is entered here: which worlds there are is a question of the story
    /// and is decided by its owner.
    /// </summary>
    public sealed class Origin
    {
        public string Id, Name;
        /// <summary>Abilities that can be learned at home without a teacher.</summary>
        public string[] Opens = Array.Empty<string>();

        public static readonly List<Origin> All = new List<Origin> { new Origin { Id = "meridian", Name = "Meridian" } };
        /// <summary>An unknown origin stays what the save says: the world may be in a later version.</summary>
        public static Origin Get(string id) => All.Find(o => o.Id == id) ?? new Origin { Id = id ?? "meridian", Name = id ?? "Meridian" };
    }
}
