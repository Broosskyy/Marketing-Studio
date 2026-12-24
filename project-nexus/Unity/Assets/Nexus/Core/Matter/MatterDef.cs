using System;
using System.Collections.Generic;

namespace Nexus
{
    /// <summary>How a matter gives way. The rules use it for how far a break runs, the picture for the shape of the pieces.</summary>
    public enum BreakWay : byte { Crumble, Splinter, Shatter, Slab, Flow }

    /// <summary>What can be done to a matter to turn it into another one.</summary>
    public enum Treat : byte { Heat, Cool, Press }

    /// <summary>
    /// One kind of matter as data. A new matter is a new entry, no code asks for a name. Amounts are grams and whole numbers everywhere,
    /// so that nothing appears or vanishes by rounding.
    /// </summary>
    public sealed class MatterDef
    {
        /// <summary>Fixed for ever, stored in saves and network messages. 0 is air, 1 to 11 are the blocks of the Terraces.</summary>
        public byte Net;
        public string Id, Name;
        /// <summary>Force a blow needs, compared with MatterAsk.Force: 5 a hand, 30 a tool, 60 a suit, 120 a heavy power. 0 cannot be broken at all.</summary>
        public int Hardness;
        /// <summary>Kilograms of a full cubic metre.</summary>
        public int Weight;
        public BreakWay Breaks;
        /// <summary>Id of what it becomes, null when nothing happens.</summary>
        public string Heated, Cooled, Pressed;
        /// <summary>Force the treatment needs.</summary>
        public int HeatAt = 30, CoolAt = 30, PressAt = 60;
        /// <summary>Percent that goes up in smoke or steam when it is heated. Booked as gone, never lost silently.</summary>
        public int Smoke;
        /// <summary>Does not hold itself up, like sand and water.</summary>
        public bool Loose;
        /// <summary>Holds everything else up and stays where it is.</summary>
        public bool Anchor;
        /// <summary>Worked matter keeps its edges on smooth ground as well: a wall stays a wall and does not look like melted wax.</summary>
        public bool Sharp;
        /// <summary>Item of the catalogue that stands for one full block, "" when there is none.</summary>
        public string Item = "";
        /// <summary>Base colour as painted (sRGB), and of the upper side where that differs.</summary>
        public float R = .5f, G = .5f, B = .5f, TopR = -1, TopG, TopB;
        /// <summary>Colour on smooth ground where that is to look like the ground of the city. Blocks keep their own, brighter one.</summary>
        public float WildR = -1, WildG, WildB;
        /// <summary>Grain on smooth ground: -1 grass on its upper side, 0 earth, 1 rock. Only with Sharp: 2 masonry, 3 even, 4 metal, 5 timber.</summary>
        public sbyte Grain = 1;
        /// <summary>Glow 0..255.</summary>
        public byte Glow;

        public bool Solid => Net != 0;
        public string Becomes(Treat t) => t == Treat.Heat ? Heated : t == Treat.Cool ? Cooled : Pressed;
        public int Needs(Treat t) => t == Treat.Heat ? HeatAt : t == Treat.Cool ? CoolAt : PressAt;
    }

    /// <summary>All kinds of matter. Get never returns null, unknown numbers are air.</summary>
    public static class Matters
    {
        static readonly MatterDef[] net = new MatterDef[256];
        static readonly Dictionary<string, MatterDef> ids = new Dictionary<string, MatterDef>();
        public static readonly List<MatterDef> All = new List<MatterDef>();
        public static readonly MatterDef Air = Add(new MatterDef { Net = 0, Id = "air", Name = "Air" });

        public static MatterDef Get(byte n) => net[n] ?? Air;
        public static MatterDef Get(string id) => id != null && ids.TryGetValue(id, out var m) ? m : Air;
        public static bool Has(string id) => id != null && ids.ContainsKey(id);
        public static bool Has(byte n) => net[n] != null;

        public static MatterDef Add(MatterDef m)
        {
            if (net[m.Net] != null || ids.ContainsKey(m.Id)) throw new ArgumentException("matter "+m.Id+" or number "+m.Net+" exists already");
            net[m.Net] = m; ids[m.Id] = m; All.Add(m); return m;
        }

        static Matters()
        {
            // The blocks of the Terraces, numbers as in the old enum Block. Their colours are the ones that were in the mesh code.
            Add(new MatterDef { Net = 1, Id = "grass", Grain = -1, WildR = .54f, WildG = .42f, WildB = .30f, Name = "Turf", Hardness = 8, Weight = 1400, Heated = "dirt", Pressed = "slate", Item = "stone", R = .55f, G = .46f, B = .28f, TopR = .42f, TopG = .74f, TopB = .30f });
            Add(new MatterDef { Net = 2, Id = "dirt", Grain = 0, WildR = .54f, WildG = .42f, WildB = .30f, Name = "Earth", Hardness = 8, Weight = 1400, Heated = "brick", Pressed = "slate", Item = "stone", R = .55f, G = .38f, B = .26f });
            Add(new MatterDef { Net = 3, Id = "stone", WildR = .56f, WildG = .52f, WildB = .48f, Name = "Stone", Hardness = 40, Weight = 2600, Breaks = BreakWay.Slab, Heated = "lava", HeatAt = 90, Item = "stone", R = .66f, G = .64f, B = .68f });
            Add(new MatterDef { Net = 4, Id = "timber", Grain = 0, Name = "Timber", Hardness = 20, Weight = 700, Breaks = BreakWay.Splinter, Heated = "charcoal", Smoke = 50, Pressed = "plank", PressAt = 20, Item = "timber", R = .52f, G = .34f, B = .22f });
            Add(new MatterDef { Net = 5, Id = "leaves", Grain = -1, Name = "Leaves", Hardness = 2, Weight = 100, Heated = "ash", HeatAt = 10, Smoke = 40, R = .92f, G = .55f, B = .40f });
            Add(new MatterDef { Net = 6, Id = "ore", WildR = .42f, WildG = .47f, WildB = .40f, Name = "Copper ore", Hardness = 50, Weight = 3200, Breaks = BreakWay.Slab, Heated = "metal", HeatAt = 60, Smoke = 40, Item = "ore", R = .30f, G = .66f, B = .56f, Glow = 40 });
            Add(new MatterDef { Net = 7, Id = "crystal", Name = "Crystal", Hardness = 60, Weight = 2600, Breaks = BreakWay.Shatter, Item = "crystal", R = .55f, G = .55f, B = 1, Glow = 200 });
            Add(new MatterDef { Net = 8, Id = "plank", Grain = 5, Sharp = true, Name = "Planks", Hardness = 20, Weight = 700, Breaks = BreakWay.Splinter, Heated = "charcoal", Smoke = 50, Item = "timber", R = .86f, G = .64f, B = .40f });
            Add(new MatterDef { Net = 9, Id = "lamp", Grain = 3, Sharp = true, Name = "Lamp stone", Hardness = 20, Weight = 2600, Breaks = BreakWay.Shatter, Item = "crystal", R = 1, G = .82f, B = .45f, Glow = 255 });
            Add(new MatterDef { Net = 10, Id = "glass", Grain = 3, Sharp = true, Name = "Glass", Hardness = 4, Weight = 2600, Breaks = BreakWay.Shatter, R = .75f, G = .95f, B = .95f });
            Add(new MatterDef { Net = 11, Id = "bedrock", Name = "Bedrock", Hardness = 0, Weight = 3000, Anchor = true, R = .2f, G = .2f, B = .2f });

            // Since the multiverse. Water and ice weigh the same here, otherwise freezing would leave gaps.
            Add(new MatterDef { Net = 12, Id = "sand", Grain = 0, WildR = .85f, WildG = .76f, WildB = .59f, Name = "Sand", Hardness = 3, Weight = 1600, Loose = true, Heated = "glass", HeatAt = 60, Pressed = "stone", R = .88f, G = .76f, B = .54f });
            Add(new MatterDef { Net = 13, Id = "lava", Name = "Lava", Hardness = 3, Weight = 2600, Breaks = BreakWay.Flow, Loose = true, Cooled = "basalt", CoolAt = 20, R = 1, G = .42f, B = .12f, Glow = 230 });
            Add(new MatterDef { Net = 14, Id = "basalt", Name = "Basalt rock", Hardness = 55, Weight = 2600, Breaks = BreakWay.Slab, Heated = "lava", HeatAt = 90, R = .27f, G = .26f, B = .30f });
            Add(new MatterDef { Net = 15, Id = "water", Name = "Water", Hardness = 1, Weight = 1000, Breaks = BreakWay.Flow, Loose = true, Cooled = "ice", CoolAt = 15, R = .30f, G = .62f, B = .74f });
            Add(new MatterDef { Net = 16, Id = "ice", Name = "Ice", Hardness = 12, Weight = 1000, Breaks = BreakWay.Shatter, Heated = "water", HeatAt = 10, R = .74f, G = .90f, B = .98f });
            Add(new MatterDef { Net = 17, Id = "ash", Grain = 0, Name = "Ash", Hardness = 1, Weight = 600, Loose = true, Pressed = "brick", R = .50f, G = .49f, B = .50f });
            Add(new MatterDef { Net = 18, Id = "charcoal", Name = "Charcoal", Hardness = 6, Weight = 350, Breaks = BreakWay.Splinter, Heated = "ash", HeatAt = 50, Smoke = 80, Pressed = "gem", PressAt = 200, R = .15f, G = .14f, B = .15f });
            Add(new MatterDef { Net = 19, Id = "metal", Grain = 4, Sharp = true, Name = "Copper", Hardness = 80, Weight = 7800, Breaks = BreakWay.Slab, R = .84f, G = .50f, B = .34f });
            Add(new MatterDef { Net = 20, Id = "brick", Grain = 2, WildR = .66f, WildG = .36f, WildB = .27f, Sharp = true, Name = "Brick", Hardness = 35, Weight = 1400, Breaks = BreakWay.Slab, R = .76f, G = .38f, B = .28f });
            Add(new MatterDef { Net = 21, Id = "slate", Name = "Slate", Hardness = 45, Weight = 2700, Breaks = BreakWay.Splinter, Heated = "lava", HeatAt = 90, R = .36f, G = .42f, B = .48f });
            Add(new MatterDef { Net = 22, Id = "gem", Grain = 3, Sharp = true, Name = "Pressed gem", Hardness = 110, Weight = 3500, Breaks = BreakWay.Shatter, R = .82f, G = .96f, B = .92f, Glow = 90 });
            Add(new MatterDef { Net = 23, Id = "mycel", Grain = -1, Name = "Living wood", Hardness = 15, Weight = 500, Breaks = BreakWay.Splinter, Heated = "ash", HeatAt = 25, Smoke = 60, R = .80f, G = .62f, B = .78f, TopR = .95f, TopG = .70f, TopB = .55f });
            Add(new MatterDef { Net = 24, Id = "lumen", Name = "Standing light", Hardness = 25, Weight = 5, Breaks = BreakWay.Shatter, R = .60f, G = 1, B = .88f, Glow = 255 });
        }
    }
}
