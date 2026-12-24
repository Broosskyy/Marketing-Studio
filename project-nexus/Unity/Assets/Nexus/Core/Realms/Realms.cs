using System.Collections.Generic;
using Nexus.Net;

namespace Nexus
{
    /// <summary>All realms and passages. The names are working titles.</summary>
    public static class RealmBook
    {
        static readonly Dictionary<string, Realm> ids = new Dictionary<string, Realm>();
        static readonly Realm[] net = new Realm[256];
        static readonly Dictionary<string, Passage> ways = new Dictionary<string, Passage>();
        public static readonly List<Realm> All = new List<Realm>();
        public static IEnumerable<Passage> Passages => ways.Values;

        /// <summary>The present city with everything around it. Whoever is in an unknown realm is here.</summary>
        public static readonly Realm Meridian = Add(new Realm { Id = "meridian", Net = 0, Name = "Meridian", Export = true, Entry = new V3(0, .2f, 45), Size = 2600 });
        /// <summary>The block terraces: everybody has their own.</summary>
        public static readonly Realm Terraces = Add(new Realm { Id = "terraces", Net = 1, Name = "Terraces", Share = Share.Own, Ground = "terraces", Entry = new V3(0, 40, 0), Size = 64, Laws = new Laws { Shapes = true } });
        /// <summary>A stone in the void, two hundred steps around. One falls towards its middle, slowly, and its day takes minutes.</summary>
        public static readonly Realm Pebble = Add(new Realm
        {
            Id = "pebble", Net = 2, Name = "The Pebble", Share = Share.Group, Ground = "pebble", Entry = new V3(0, 40, 0), Size = 220,
            Laws = new Laws { Shapes = true, Pull = Pull.Centre, Gravity = .22f, Time = 4, Hardness = 70 }.With("matter", 1.15f).With("flame", .85f)
        });
        /// <summary>Test ground for breaking and building: ruins, a gap without a bridge, usual gravity.</summary>
        public static readonly Realm Yard = Add(new Realm { Id = "yard", Net = 3, Name = "Proving Ground", Share = Share.Group, Ground = "yard", Entry = new V3(0, 1, -12), Size = 90, Laws = new Laws { Shapes = true } });

        public static Realm Add(Realm r) { ids.Add(r.Id, r); if (net[r.Net] != null) throw new System.ArgumentException("realm number "+r.Net+" exists already"); net[r.Net] = r; All.Add(r); return r; }
        public static Realm Get(string id) => id != null && ids.TryGetValue(id, out var r) ? r : Meridian;
        public static Realm Get(byte n) => net[n] ?? Meridian;
        public static bool Has(string id) => id != null && ids.ContainsKey(id);
        public static Passage Way(string id) => id != null && ways.TryGetValue(id, out var p) ? p : null;
        public static Passage Add(Passage p) { ways.Add(p.Id, p); return p; }

        static RealmBook()
        {
            Add(new Passage { Id = "terraces_in", From = "meridian", To = "terraces", At = new V3(-28, .12f, 68.5f), Exit = new V3(0, 40, 0) });
            Add(new Passage { Id = "terraces_out", From = "terraces", To = "meridian", At = new V3(0, 40, 0), Reach = 60, Exit = new V3(-28, .2f, 65), ExitYaw = 180 });
            Add(new Passage { Id = "pebble_in", From = "terraces", To = "pebble", At = new V3(0, 40, 0), Reach = 60, Exit = new V3(0, 40, 0) });
            Add(new Passage { Id = "pebble_out", From = "pebble", To = "terraces", At = new V3(0, 40, 0), Reach = 6, Exit = new V3(0, 40, 0) });
            Add(new Passage { Id = "pebble_home", From = "pebble", To = "meridian", At = new V3(0, 40, 0), Reach = 6, Exit = new V3(28, .2f, 60), ExitYaw = 180 });
            Add(new Passage { Id = "yard_in", From = "meridian", To = "yard", At = new V3(20, .12f, 60), Exit = new V3(0, .1f, -12) });
            Add(new Passage { Id = "yard_home", From = "yard", To = "meridian", At = new V3(0, 0, -15), Reach = 4, Exit = new V3(20, .2f, 56), ExitYaw = 180 });
            Add(new Passage { Id = "pebble_direct", From = "meridian", To = "pebble", At = new V3(28, .12f, 60), Exit = new V3(0, 40, 0) });
        }
    }
}
