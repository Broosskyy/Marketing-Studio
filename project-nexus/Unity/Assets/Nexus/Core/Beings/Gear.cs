using System;
using System.Collections.Generic;
using System.Linq;

namespace Nexus
{
    /// <summary>Every sort of equipment. The numbers stay.</summary>
    public enum GearType : byte
    {
        // worn
        Helmet, Hat, Breastplate, Clothing, Shoulders, Gloves, Bracers, Greaves, Shoes, Belt, Cloak, Jewellery, Artefact, Magical, Upgrade, Bodymod, Exosuit, Organic, Cosmic,
        // wielded
        Sword, Axe, Hammer, Spear, Bow, Crossbow, Staff, Shield, Gun, EnergyGun, Mechanical, OrganicWeapon, Summoned, Floating, Dimensional, Integrated, Novel,
    }

    /// <summary>Things on different layers can share a place: a shirt, a breastplate over it, a cloak over that, a brooch.</summary>
    public enum Layer : byte { Inner, Shell, Over, Charm, Held }

    /// <summary>What all things of a sort have in common.</summary>
    public sealed class GearSort
    {
        public GearType Type;
        public string Name;
        /// <summary>Places it was made for. The first flag that a body has wins, the core is the last resort.</summary>
        public SocketFor For;
        public Layer Layer;
        /// <summary>Ways it can be carried, best first.</summary>
        public Carry[] Ways;
        /// <summary>Metres and kilograms at the size of a person.</summary>
        public float Length, Mass;
        /// <summary>Built around the whole body: as long as the body is, and it carries itself.</summary>
        public bool Frame;
        public bool Weapon => Type >= GearType.Sword;
    }

    /// <summary>One item as equipment. Only what fitting needs: name, price, rarity and values stay in the Catalog.</summary>
    public sealed class GearDef
    {
        public string Id;
        public GearSort Sort;
        public float Length, Mass;
        /// <summary>Only one being may wear it, by id. The only reason for a plain no.</summary>
        public string Bound;
        /// <summary>It was made for one body and is never changed in size.</summary>
        public bool Rigid;
        public Carry[] Ways => Sort.Ways;
    }

    public static class Gears
    {
        public static readonly GearSort[] Sorts;
        static readonly Dictionary<string, GearDef> known = new Dictionary<string, GearDef>();

        static Gears()
        {
            const SocketFor use = SocketFor.Wield;
            Carry[] worn = { Carry.Mount, Carry.Orbit, Carry.Manifest, Carry.Absorb }, cloth = { Carry.Mount, Carry.Manifest, Carry.Orbit, Carry.Absorb }, inner = { Carry.Absorb, Carry.Mount, Carry.Orbit, Carry.Manifest };
            Carry[] held = { Carry.Hand, Carry.Mount, Carry.Orbit, Carry.Manifest, Carry.Absorb }, spirit = { Carry.Manifest, Carry.Orbit, Carry.Hand, Carry.Absorb }, free = { Carry.Orbit, Carry.Manifest, Carry.Hand, Carry.Mount, Carry.Absorb };
            var l = new List<GearSort>();
            void S(GearType t, string name, SocketFor f, Layer layer, Carry[] ways, float length, float mass) => l.Add(new GearSort { Type = t, Name = name, For = f, Layer = layer, Ways = ways, Length = length, Mass = mass });
            S(GearType.Helmet, "Helmet", SocketFor.Crown, Layer.Shell, worn, .3f, 2);
            S(GearType.Hat, "Headwear", SocketFor.Crown, Layer.Over, cloth, .3f, .3f);
            S(GearType.Breastplate, "Breastplate", SocketFor.Trunk, Layer.Shell, worn, .55f, 9);
            S(GearType.Clothing, "Clothing", SocketFor.Trunk, Layer.Inner, cloth, .7f, 1);
            S(GearType.Shoulders, "Shoulder guards", SocketFor.Trunk | SocketFor.Arm, Layer.Over, worn, .35f, 3);
            S(GearType.Gloves, "Gloves", SocketFor.Arm, Layer.Shell, worn, .22f, .6f);
            S(GearType.Bracers, "Bracers", SocketFor.Arm, Layer.Over, worn, .26f, 1.2f);
            S(GearType.Greaves, "Greaves", SocketFor.Leg, Layer.Shell, worn, .45f, 3);
            S(GearType.Shoes, "Shoes", SocketFor.Leg, Layer.Inner, worn, .3f, 1);
            S(GearType.Belt, "Belt", SocketFor.Store | SocketFor.Trunk, Layer.Shell, cloth, .35f, .8f);
            S(GearType.Cloak, "Cloak", SocketFor.Drape, Layer.Over, cloth, 1.3f, 1.5f);
            S(GearType.Jewellery, "Jewellery", SocketFor.Crown | SocketFor.Arm | SocketFor.Core, Layer.Charm, worn, .08f, .1f);
            S(GearType.Artefact, "Artefact", SocketFor.Core, Layer.Charm, inner, .2f, 1);
            S(GearType.Magical, "Magical object", SocketFor.Core | SocketFor.Store, Layer.Charm, spirit, .3f, .5f);
            S(GearType.Upgrade, "Technical upgrade", SocketFor.Trunk | SocketFor.Arm | SocketFor.Core, Layer.Charm, worn, .2f, 1.5f);
            S(GearType.Bodymod, "Body modification", SocketFor.Core, Layer.Inner, inner, .3f, 2);
            S(GearType.Exosuit, "Exosuit", SocketFor.Trunk, Layer.Shell, worn, 1.8f, 78);
            S(GearType.Organic, "Living gear", SocketFor.Trunk | SocketFor.Drape, Layer.Over, inner, .6f, 3);
            S(GearType.Cosmic, "Cosmic gear", SocketFor.Core | SocketFor.Drape, Layer.Charm, spirit, .5f, .1f);
            S(GearType.Sword, "Sword", use, Layer.Held, held, 1.15f, 1.6f);
            S(GearType.Axe, "Axe", use, Layer.Held, held, .95f, 2.4f);
            S(GearType.Hammer, "Hammer", use, Layer.Held, held, 1.3f, 9);
            S(GearType.Spear, "Spear", use, Layer.Held, held, 2.1f, 2.6f);
            S(GearType.Bow, "Bow", use, Layer.Held, held, 1.4f, 1.1f);
            S(GearType.Crossbow, "Crossbow", use, Layer.Held, held, .85f, 3.6f);
            S(GearType.Staff, "Staff", use, Layer.Held, held, 1.7f, 1.6f);
            S(GearType.Shield, "Shield", use | SocketFor.Arm, Layer.Held, held, .9f, 6);
            S(GearType.Gun, "Firearm", use, Layer.Held, held, .85f, 3.8f);
            S(GearType.EnergyGun, "Energy weapon", use, Layer.Held, held, .95f, 4.6f);
            S(GearType.Mechanical, "Mechanical weapon", use, Layer.Held, new[] { Carry.Mount, Carry.Hand, Carry.Orbit, Carry.Manifest, Carry.Absorb }, 1.1f, 11);
            S(GearType.OrganicWeapon, "Living weapon", use | SocketFor.Arm, Layer.Held, new[] { Carry.Hand, Carry.Mount, Carry.Absorb, Carry.Orbit, Carry.Manifest }, 1.1f, 3);
            S(GearType.Summoned, "Summoned weapon", use | SocketFor.Emit, Layer.Held, spirit, 1.2f, 0);
            S(GearType.Floating, "Floating weapon", use | SocketFor.Store, Layer.Held, free, .8f, 1.5f);
            S(GearType.Dimensional, "Dimension weapon", use | SocketFor.Emit, Layer.Held, spirit, 1.0f, 0);
            S(GearType.Integrated, "Built-in weapon", use | SocketFor.Arm | SocketFor.Core, Layer.Held, new[] { Carry.Mount, Carry.Absorb, Carry.Manifest, Carry.Orbit }, .4f, 2);
            S(GearType.Novel, "Unheard-of weapon", use, Layer.Held, free, 1, 2);
            Sorts = l.ToArray();
            Sorts[(int)GearType.Exosuit].Frame = true;

            // What the shop has today. Lengths are those of the models, masses are what such a thing weighs.
            void K(string id, GearType t, float length, float mass) => known[id] = Make(id, t, length, mass);
            K("vesper", GearType.Gun, .27f, 1.1f); K("sirocco", GearType.Gun, .45f, 2.4f); K("lark", GearType.Gun, .82f, 3.7f); K("lark_evo", GearType.EnergyGun, .95f, 4.1f); K("gravel", GearType.Gun, .95f, 4.2f);
            K("longshore", GearType.Gun, 1.35f, 7.5f); K("helix", GearType.EnergyGun, .95f, 8.5f); K("arclight", GearType.EnergyGun, 1.3f, 9.8f); K("triad", GearType.EnergyGun, .95f, 5.2f);
            K("tideblade", GearType.Sword, 1.1f, 1.4f); K("twinfangs", GearType.Sword, .6f, 1.1f); K("gavel", GearType.Hammer, 1.35f, 11); K("tollgavel", GearType.Hammer, 1.35f, 14); K("bulwark", GearType.Shield, .8f, 5); K("halcyon", GearType.Exosuit, 1.8f, 78); K("basalt", GearType.Exosuit, 1.85f, 248);
        }
        static GearDef Make(string id, GearType t, float length = 0, float mass = -1)
        {
            var s = Sorts[(int)t];
            return new GearDef { Id = id, Sort = s, Length = length > 0 ? length : s.Length, Mass = mass >= 0 ? mass : s.Mass };
        }
        public static void Add(GearDef g) => known[g.Id] = g;
        /// <summary>A thing of a sort without an item, for tests and for the fitting table.</summary>
        public static GearDef Sample(GearType t) => Make("sample_"+t.ToString().ToLowerInvariant(), t);

        /// <summary>How an item is worn. Items without an entry follow from their slot in the Catalog, unknown ones count as a magical object: never null.</summary>
        public static GearDef Of(string item)
        {
            if (item != null && known.TryGetValue(item, out var g)) return g;
            var d = Catalog.Get(item);
            var t = d == null ? GearType.Magical : d.Slot switch
            {
                Slot.Weapon => GearType.Gun, Slot.Melee => GearType.Sword, Slot.Armor => GearType.Exosuit, Slot.Core => GearType.Artefact, _ => GearType.Magical,
            };
            return known[item ?? ""] = Make(item ?? "", t);
        }

        // Place in the Catalog, for messages. The list only ever grows at the end.
        public static ushort Index(string item) { int i = Catalog.All.FindIndex(d => d.Id == item); return (ushort)(i < 0 ? 65535 : i); }
        public static string At(int i) => i >= 0 && i < Catalog.All.Count ? Catalog.All[i].Id : null;
    }
}
