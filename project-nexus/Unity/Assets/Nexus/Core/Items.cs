using System;
using System.Collections.Generic;

namespace Nexus
{
    public enum Rarity { Common, Uncommon, Rare, Epic, Legendary, Mythic }
    public enum Slot { None, Weapon, Melee, Armor, Core, Paint, Shiny, Aura, Trail, Impact, Pet, CarPaint, Material, Consumable, Record }

    /// <summary>Static description of one kind of item. Rarity and shiny finish are independent: a finish is its own item.</summary>
    public sealed class ItemDef
    {
        public string Id, Name, Text, Model;
        public Slot Slot;
        public Rarity Rarity;
        public int Price;
        public float A, B, C;              // slot specific numbers, see Catalog
        public bool Stacks => Slot == Slot.Material || Slot == Slot.Consumable;
        public bool Equips => !Stacks && Slot != Slot.Record && Slot != Slot.None;
    }

    public enum FireMode { Auto, Semi, Charge, Projectile }

    /// <summary>Gun numbers. Damage is per pellet, spread in degrees.</summary>
    public sealed class WeaponDef
    {
        public string Id, Model, Sound, Aim = "aim";
        public FireMode Mode;
        public float Damage, Rpm, Reload, Spread, Range, Kick, Speed, Blast, Charge, Zoom = 1.35f, Crit = 1.8f, Pierce;
        public int Mag, Pellets = 1;
        public float Dps => Damage*Pellets*Rpm/60f;
    }

    public static class Catalog
    {
        public static readonly Dictionary<string, ItemDef> Items = new Dictionary<string, ItemDef>();
        public static readonly Dictionary<string, WeaponDef> Weapons = new Dictionary<string, WeaponDef>();
        public static readonly List<ItemDef> All = new List<ItemDef>();

        static void I(string id, string name, Slot slot, Rarity r, int price, string text, string model = null, float a = 0, float b = 0, float c = 0)
        {
            var d = new ItemDef { Id = id, Name = name, Slot = slot, Rarity = r, Price = price, Text = text, Model = model, A = a, B = b, C = c };
            Items.Add(id, d); All.Add(d);
        }
        static void W(WeaponDef w, string name, Rarity r, int price, string text)
        {
            w.Model = w.Model ?? "weapons/"+w.Id; w.Sound = w.Sound ?? "shot_"+w.Id; Weapons.Add(w.Id, w); I(w.Id, name, Slot.Weapon, r, price, text, w.Model);
        }

        static Catalog()
        {
            // Guns
            W(new WeaponDef { Id = "vesper", Mode = FireMode.Semi, Damage = 34, Rpm = 330, Mag = 14, Reload = 1.1f, Spread = .5f, Range = 90, Kick = .7f, Aim = "aim_pistol" }, "Vesper", Rarity.Common, 180, "Courier sidearm. Quick to draw, honest at close range.");
            W(new WeaponDef { Id = "lark", Mode = FireMode.Auto, Damage = 21, Rpm = 640, Mag = 34, Reload = 1.5f, Spread = 1.0f, Range = 160, Kick = .45f }, "Lark", Rarity.Uncommon, 640, "Ceramic-cased assault rifle. Balanced at every distance.");
            W(new WeaponDef { Id = "lark_evo", Mode = FireMode.Auto, Damage = 26, Rpm = 720, Mag = 44, Reload = 1.35f, Spread = .75f, Range = 190, Kick = .4f, Sound = "shot_lark" }, "Lark Aurelia", Rarity.Epic, 3200, "The Lark after its evolution: twin cells, wider rails, cooler barrel.");
            W(new WeaponDef { Id = "sirocco", Mode = FireMode.Auto, Damage = 13, Rpm = 980, Mag = 42, Reload = 1.3f, Spread = 2.0f, Range = 70, Kick = .3f, Aim = "aim_pistol" }, "Sirocco", Rarity.Uncommon, 720, "Compact submachine gun. Best while sliding past somebody.");
            W(new WeaponDef { Id = "gravel", Mode = FireMode.Semi, Damage = 15, Pellets = 10, Rpm = 78, Mag = 7, Reload = 1.9f, Spread = 4.6f, Range = 38, Kick = 2.2f }, "Gravel", Rarity.Rare, 980, "Pump shotgun. Ends conversations.");
            W(new WeaponDef { Id = "longshore", Mode = FireMode.Semi, Damage = 165, Rpm = 48, Mag = 5, Reload = 2.1f, Spread = .06f, Range = 600, Kick = 2.0f, Zoom = 5f, Crit = 2.6f, Pierce = 1 }, "Longshore", Rarity.Rare, 1450, "Harbour-watch precision rifle with a ship's optic.");
            W(new WeaponDef { Id = "helix", Mode = FireMode.Projectile, Damage = 92, Rpm = 96, Mag = 8, Reload = 2.0f, Spread = .4f, Range = 220, Kick = 1.3f, Speed = 62, Blast = 4.6f }, "Helix", Rarity.Epic, 2400, "Coil-spun plasma launcher.");
            W(new WeaponDef { Id = "arclight", Mode = FireMode.Charge, Damage = 340, Rpm = 60, Mag = 4, Reload = 2.4f, Spread = 0, Range = 800, Kick = 3.2f, Charge = .75f, Zoom = 2.6f, Pierce = 6 }, "Arclight", Rarity.Legendary, 5200, "Railgun. Hold to charge, then draw a line through everything.");
            W(new WeaponDef { Id = "triad", Mode = FireMode.Auto, Damage = 24, Rpm = 600, Mag = 36, Reload = 1.6f, Spread = .9f, Range = 170, Kick = .45f }, "Triad", Rarity.Legendary, 6800, "Transforms on demand: rifle, precision, cannon.");
            Weapons.Add("triad_precision", new WeaponDef { Id = "triad_precision", Model = "weapons/triad", Sound = "shot_triad", Mode = FireMode.Semi, Damage = 128, Rpm = 90, Mag = 9, Reload = 1.8f, Spread = .05f, Range = 600, Kick = 1.7f, Zoom = 4f, Crit = 2.4f, Pierce = 1 });
            Weapons.Add("triad_cannon", new WeaponDef { Id = "triad_cannon", Model = "weapons/triad", Sound = "shot_helix", Mode = FireMode.Projectile, Damage = 120, Rpm = 70, Mag = 5, Reload = 2.1f, Spread = .3f, Range = 240, Kick = 2.4f, Speed = 74, Blast = 5.5f });

            // Melee: A damage, B reach, C speed
            I("tideblade", "Tideblade", Slot.Melee, Rarity.Rare, 900, "Energy sword with a solid spine. Fast three-hit chain.", "weapons/tideblade", 62, 3.2f, 1.1f);
            I("twinfangs", "Twin Fangs", Slot.Melee, Rarity.Epic, 1900, "A pair of short blades. Every third hit chains lightning.", "weapons/twinfangs", 44, 2.6f, 1.45f);
            I("gavel", "Gavel", Slot.Melee, Rarity.Epic, 2100, "Rocket hammer. Slow, and nothing stays standing.", "weapons/gavel", 135, 3.6f, .72f);
            I("tollgavel", "Toll Bell", Slot.Melee, Rarity.Legendary, 0, "The small bell of the King's Bridge on a long handle. The last blow of a chain rings, and everybody nearby hears it.", "weapons/gavel", 142, 3.7f, .70f);
            I("bulwark", "Bulwark", Slot.Melee, Rarity.Legendary, 3900, "Throwing shield. Blocks from the front, returns to the hand.", "weapons/bulwark", 74, 3f, 1f);

            // Exosuits: A health, B energy, C flight speed factor
            I("halcyon", "Halcyon", Slot.Armor, Rarity.Rare, 0, "Kitesail exosuit. Built for the sky.", "heroes/halcyon", 220, 130, 1.0f);
            I("basalt", "Basalt", Slot.Armor, Rarity.Epic, 4200, "Heavy exosuit. Slower in the air, much harder to move.", "heroes/basalt", 380, 110, .78f);

            // Cores: A damage factor, B energy regeneration factor, C ability cooldown factor
            I("core_ember", "Ember Core", Slot.Core, Rarity.Common, 0, "Standard courier reactor.", null, 1, 1, 1);
            I("core_tidal", "Tidal Core", Slot.Core, Rarity.Rare, 1100, "Refills quickly. +35% energy regeneration.", null, 1.05f, 1.35f, .95f);
            I("core_prism", "Prism Core", Slot.Core, Rarity.Epic, 2800, "Focuses every discharge. +22% damage.", null, 1.22f, 1.1f, .9f);
            I("core_fold", "Fold Core", Slot.Core, Rarity.Mythic, 9000, "Grown around a splinter of the Fold. Powers recharge 30% faster.", null, 1.3f, 1.3f, .7f);

            // Paints: look only. A is the index in Looks
            I("paint_courier", "Courier Cream", Slot.Paint, Rarity.Common, 0, "Cream, coral and brass.", null, 0);
            I("paint_midnight", "Midnight Post", Slot.Paint, Rarity.Uncommon, 300, "Ink blue with silver trim.", null, 1);
            I("paint_verdigris", "Verdigris", Slot.Paint, Rarity.Rare, 650, "Copper left out in the harbour rain.", null, 2);
            I("paint_magma", "Kilnfire", Slot.Paint, Rarity.Epic, 1400, "Charcoal ceramic over burning seams.", null, 3);
            I("paint_opal", "Opaline", Slot.Paint, Rarity.Legendary, 2600, "Milk-white glass with rose light underneath.", null, 4);
            I("paint_arcade", "Insert Coin", Slot.Paint, Rarity.Legendary, 3000, "Taken from the other side. Magenta and cyan.", null, 5);

            // Shiny finishes: own families, not a rarity step. A is the shader family
            I("shiny_mercury", "Shiny: Mercury", Slot.Shiny, Rarity.Epic, 3000, "Liquid metal flows through every line.", null, 1);
            I("shiny_veins", "Shiny: Living Veins", Slot.Shiny, Rarity.Epic, 3000, "Light pulses along grown patterns.", null, 2);
            I("shiny_galaxy", "Shiny: Deep Sky", Slot.Shiny, Rarity.Legendary, 5200, "The plates become windows onto stars.", null, 3);
            I("shiny_holo", "Shiny: Hologram", Slot.Shiny, Rarity.Epic, 3400, "Shifting foil with scan light.", null, 4);
            I("shiny_plasma", "Shiny: Plasma", Slot.Shiny, Rarity.Legendary, 5200, "Standing arcs under glass.", null, 5);
            I("shiny_pixel", "Shiny: Pixel Storm", Slot.Shiny, Rarity.Mythic, 8000, "The other reality has not let go completely.", null, 6);
            I("shiny_glass", "Shiny: Stained Glass", Slot.Shiny, Rarity.Legendary, 5600, "Coloured panes in dark leads, lit from within.", null, 7);
            I("shiny_ink", "Shiny: Living Ink", Slot.Shiny, Rarity.Mythic, 8000, "Black strokes drift, gather and dry with a gold rim.", null, 8);

            // Auras, trails, impacts: A is the index of the effect
            I("aura_ember", "Ember Aura", Slot.Aura, Rarity.Rare, 800, "Sparks rise around the wearer.", null, 1);
            I("aura_tide", "Tide Aura", Slot.Aura, Rarity.Rare, 800, "Slow rings of sea light.", null, 2);
            I("aura_storm", "Storm Aura", Slot.Aura, Rarity.Legendary, 2900, "Small lightning, large ego.", null, 3);
            I("aura_pixel", "Glitch Aura", Slot.Aura, Rarity.Epic, 1700, "Loose voxels orbit and flicker.", null, 4);
            I("trail_amber", "Amber Trail", Slot.Trail, Rarity.Common, 0, "Warm thruster light.", null, 0);
            I("trail_aurora", "Aurora Trail", Slot.Trail, Rarity.Rare, 700, "Green and violet ribbons.", null, 1);
            I("trail_comet", "Comet Trail", Slot.Trail, Rarity.Epic, 1500, "A long white-hot tail.", null, 2);
            I("trail_pixel", "Pixel Trail", Slot.Trail, Rarity.Epic, 1500, "Leaves cubes in the sky.", null, 3);
            I("impact_spark", "Spark Impacts", Slot.Impact, Rarity.Common, 0, "Clean sparks.", null, 0);
            I("impact_bloom", "Bloom Impacts", Slot.Impact, Rarity.Rare, 700, "Hits open like flowers.", null, 1);
            I("impact_pixel", "Pixel Impacts", Slot.Impact, Rarity.Epic, 1300, "Targets shed cubes.", null, 2);

            // Companions: A damage per shot, B heal per pulse
            I("motte", "Motte", Slot.Pet, Rarity.Rare, 0, "Brass moth. Fetches loot and stings.", "creatures/motte", 9, 2);
            I("motte_pixel", "Motte (8-Bit)", Slot.Pet, Rarity.Epic, 1800, "The same moth, seen from the other side.", "creatures/motte_pixel", 11, 3);

            I("car_coral", "Kestrel: Coral", Slot.CarPaint, Rarity.Common, 0, "Factory coral.", "vehicles/kestrel", 0);
            I("car_ink", "Kestrel: Ink", Slot.CarPaint, Rarity.Uncommon, 450, "Deep harbour blue.", "vehicles/kestrel", 1);
            I("car_rally", "Kestrel Rally", Slot.CarPaint, Rarity.Epic, 2200, "Wide arches, roof lamps, no manners.", "vehicles/kestrel_rally", 2);
            I("car_galaxy", "Kestrel: Deep Sky", Slot.CarPaint, Rarity.Legendary, 5000, "Shiny body with stars inside.", "vehicles/kestrel", 3);

            // Materials and consumables. A of a consumable is its strength
            I("alloy", "Ceramic Alloy", Slot.Material, Rarity.Common, 12, "Armour fragments.", "creatures/loot_alloy");
            I("prism", "Prism Shard", Slot.Material, Rarity.Rare, 55, "Holds a charge for years.", "creatures/loot_prism");
            I("voxel", "Loose Voxel", Slot.Material, Rarity.Uncommon, 26, "A cube that ignores half of physics.", "creatures/loot_voxel");
            I("stone", "Terrace Stone", Slot.Material, Rarity.Common, 4, "Dug from the voxel terraces.");
            I("timber", "Terrace Timber", Slot.Material, Rarity.Common, 5, "Square trees, square planks.");
            I("ore", "Copper Ore", Slot.Material, Rarity.Uncommon, 14, "Green on the outside, promising inside.");
            I("crystal", "Terrace Crystal", Slot.Material, Rarity.Rare, 48, "Grows where the Fold is thin.");
            I("maw_heart", "Labyrinth Heart", Slot.Material, Rarity.Mythic, 1200, "Still looking for the exit.");
            I("medgel", "Med Gel", Slot.Consumable, Rarity.Common, 35, "Restores 90 health.", null, 90);
            I("cell", "Overcharge Cell", Slot.Consumable, Rarity.Uncommon, 80, "Fills energy and 25% ultimate.", null, .25f);

            I("trophy_race", "Meridian Loop Cup", Slot.Record, Rarity.Epic, 0, "Won on the ring road.");
            I("trophy_parkour", "Kite Line Medal", Slot.Record, Rarity.Rare, 0, "Finished without touching the water.");
            I("trophy_arcade", "Lamplighter Token", Slot.Record, Rarity.Rare, 0, "Beat the machine in the arcade hall.");
            I("trophy_maw", "Mawgrid Jaw", Slot.Record, Rarity.Legendary, 0, "Hangs over the garage door now.");
            I("trophy_post", "Postmaster's Stamp", Slot.Record, Rarity.Legendary, 0, "Return to sender. Date: smudged.");
        }

        public static ItemDef Get(string id) => id != null && Items.TryGetValue(id, out var d) ? d : null;
        public static WeaponDef Gun(string id) => id != null && Weapons.TryGetValue(id, out var d) ? d : null;
    }
}
