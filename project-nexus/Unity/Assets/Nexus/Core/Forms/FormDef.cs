using System.Collections.Generic;

namespace Nexus
{
    /// <summary>What kind of change a form is. Decides defaults, limits and where it shows in menus, not how it looks.</summary>
    public enum FormKind
    {
        /// <summary>The person without any form.</summary>
        Self,
        /// <summary>Something is put on or grows around the body: suit, plate armour, stone shell.</summary>
        Armour,
        /// <summary>The body becomes a matter: water, flame, wind, shadow, light.</summary>
        Element,
        /// <summary>The body becomes another being: wolf, crane, golem, tree.</summary>
        Creature,
        /// <summary>A partner joins: companion, spirit, swarm.</summary>
        Union,
        /// <summary>The person enters a machine.</summary>
        Frame,
        /// <summary>A short rise of a form that is already worn, seconds long.</summary>
        Surge,
        /// <summary>The rare height of one form, once per fight.</summary>
        Ultimate,
        /// <summary>Only for getting around. Ends when a fight begins.</summary>
        Travel,
    }

    /// <summary>What happens to worn equipment. The values always count, this is about what is seen and held.</summary>
    public enum GearMode { Full, Adapted, Hidden }

    /// <summary>Everything a form is, as data. A new form is a new entry plus a body, a process and its art.</summary>
    public sealed class FormDef
    {
        /// <summary>Fixed for ever, stored in saves.</summary>
        public string Id;
        /// <summary>Fixed for ever, sent over the network. 0 is the person itself.</summary>
        public byte Net;
        public string Name;
        public FormKind Kind;
        /// <summary>Id in BodyPlans, null keeps the body worn before. "armour" takes the body of the equipped armour.</summary>
        public string Body;
        /// <summary>Id in Shifts: how the change happens.</summary>
        public string Way = "plates";
        /// <summary>Form this one is built on. Surges and ultimates fall back to it when they end, others end in the person.</summary>
        public string Base;
        public GearMode Gear = GearMode.Full;
        /// <summary>Weapons can be drawn. Creatures and elements fight with what they are.</summary>
        public bool Weapons = true;
        /// <summary>Ids of powers that replace the slotted ones, null keeps them.</summary>
        public string[] Powers;

        /// <summary>Seconds, 0 lasts until it is ended.</summary>
        public float Lasts;
        /// <summary>Share of full energy needed to begin and share taken.</summary>
        public float Needs, Takes;
        /// <summary>Seconds after the end before it can begin again.</summary>
        public float Rest;
        public bool OncePerFight, NeedsGround;
        /// <summary>Factors on damage dealt, damage taken and energy use.</summary>
        public float Deals = 1, Suffers = 1, Thirst = 1;

        /// <summary>What this form can do beyond walking.</summary>
        public Can Can = Can.Jump | Can.Climb;

        /// <summary>False while there is only a concept. Such entries never appear in the game.</summary>
        public bool Ready = true;
    }

    /// <summary>Abilities of movement. Every form should lack at least one, or all forms play alike.</summary>
    [System.Flags]
    public enum Can { None, Jump = 1, Fly = 2, Glide = 4, Climb = 8, Swim = 16, WallRun = 32, Grapple = 64, Hover = 128, Dash = 256, Drive = 512, Carry = 1024, Squeeze = 2048 }

    /// <summary>All forms.</summary>
    public static class Forms
    {
        public static readonly List<FormDef> All = new List<FormDef>();
        static readonly Dictionary<string, FormDef> byId = new Dictionary<string, FormDef>();
        static readonly FormDef[] byNet = new FormDef[256];

        static Forms()
        {
            const Can people = Can.Jump | Can.Climb | Can.WallRun | Can.Grapple | Can.Dash | Can.Drive | Can.Carry;
            // The four states the game has had from the start. Their numbers are the ones the rules already used.
            Add(new FormDef { Id = "self", Net = 0, Name = "Civilian", Kind = FormKind.Self, Way = "plates", Can = people });
            Add(new FormDef { Id = "suit", Net = 1, Name = "Suit", Kind = FormKind.Armour, Body = "armour", Base = "self", Can = people | Can.Fly | Can.Hover });
            Add(new FormDef { Id = "overdrive", Net = 2, Name = "Overdrive", Kind = FormKind.Surge, Base = "suit", Way = "flare", Lasts = 22, Needs = .6f, Takes = .6f, Can = people | Can.Fly | Can.Hover });
            Add(new FormDef { Id = "ascended", Net = 3, Name = "Ascended", Kind = FormKind.Ultimate, Base = "suit", Way = "ascend", Lasts = 18, Can = people | Can.Fly | Can.Hover });
            // Beings that can be played, see Roster. They fight with what they are, and every one of them lacks something the others have.
            Add(new FormDef { Id = "beads", Net = 10, Name = "String of Beads", Kind = FormKind.Creature, Body = "beads", Way = "thread", Gear = GearMode.Hidden, Weapons = false, Rest = 1.5f, Can = Can.Jump | Can.Climb | Can.Dash | Can.Squeeze });
            Add(new FormDef { Id = "orbit", Net = 11, Name = "Orbit", Kind = FormKind.Creature, Body = "orbit", Way = "capture", Gear = GearMode.Hidden, Weapons = false, Rest = 1.5f, Can = Can.Jump | Can.Fly | Can.Hover | Can.Dash });
            Add(new FormDef { Id = "oathknight", Net = 12, Name = "Oath Knight", Kind = FormKind.Creature, Body = "oathknight", Way = "oath", Gear = GearMode.Hidden, Weapons = false, Rest = 1.5f, Can = Can.Jump | Can.Dash });
            Add(new FormDef { Id = "ember", Net = 13, Name = "Emberheart", Kind = FormKind.Creature, Body = "ember", Way = "crust", Gear = GearMode.Hidden, Weapons = false, Rest = 1.5f, Can = Can.Jump | Can.Dash });
            Add(new FormDef { Id = "cloud", Net = 14, Name = "Fairweather", Kind = FormKind.Creature, Body = "cloud", Way = "mist", Gear = GearMode.Hidden, Weapons = false, Rest = 1.5f, Can = Can.Jump | Can.Fly | Can.Hover | Can.Dash });
        }

        public static void Add(FormDef f)
        {
            if (byId.ContainsKey(f.Id) || byNet[f.Net] != null) throw new System.ArgumentException("form exists: "+f.Id+" "+f.Net);
            All.Add(f); byId[f.Id] = f; byNet[f.Net] = f;
        }
        public static FormDef Get(string id) => id != null && byId.TryGetValue(id, out var f) ? f : byNet[0];
        public static FormDef Get(byte net) => byNet[net] ?? byNet[0];
        public static bool Has(string id) => id != null && byId.ContainsKey(id);
    }
}
