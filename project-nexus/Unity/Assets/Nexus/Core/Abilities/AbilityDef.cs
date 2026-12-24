using System;

namespace Nexus
{
    /// <summary>How an ability is aimed.</summary>
    public enum Targeting : byte
    {
        /// <summary>The caster itself.</summary>
        Self,
        /// <summary>One body, which has to be alive, in reach and in sight.</summary>
        One,
        /// <summary>A place on the ground.</summary>
        Point,
        /// <summary>A direction from the caster.</summary>
        Way,
        /// <summary>Everything around the caster.</summary>
        Around,
    }

    /// <summary>
    /// The complete list of what an ability can do to the world. It is short on purpose: a server, a bot and a tooltip have to understand every ability there will ever be.
    /// New abilities are new mixtures, a new word here is a decision about the rules.
    /// </summary>
    public enum Do : byte
    {
        Damage, Heal,
        /// <summary>Soaks up damage for a while.</summary>
        Guard,
        /// <summary>Away from the middle of the part, or towards it.</summary>
        Push, Pull,
        /// <summary>Upwards, against gravity.</summary>
        Lift,
        /// <summary>Changes the weight of a body for a while. 0 floats, 1 is usual, negative falls upwards.</summary>
        Gravity,
        /// <summary>Puts a body somewhere else at once, Radius short of the place. There has to be room.</summary>
        Shift,
        /// <summary>A state that wears off, see Ailment.</summary>
        Ail,
        /// <summary>A place that goes on working: its own parts run every beat.</summary>
        Field,
        /// <summary>Something that acts by itself for a while: helper, wall, copy.</summary>
        Spawn,
        /// <summary>Matter: let it fall as heaps, take it into the bag, build it from the bag, heat, cool or press it in place. Amount is the force. The world decides what is allowed.</summary>
        Break, Take, Give, Turn,
    }

    /// <summary>The four states everybody can learn: slowed, bound, burning, open. Each has one meaning for every body, how it looks is up to the body.</summary>
    public enum Ailment : byte
    {
        /// <summary>Amount is the share of speed that is missing. Below zero it is faster instead.</summary>
        Slow,
        /// <summary>Bound: up to 1 it stays where it is but can act, from Full on it can do nothing at all.</summary>
        Hold,
        /// <summary>Loses Amount health each second.</summary>
        Burn,
        /// <summary>Takes more damage, Amount 1 is the most, see Damage.OpenMost.</summary>
        Open,
    }

    /// <summary>When a part works.</summary>
    public enum When : byte { Start, Beat, End }
    /// <summary>Where its middle is. Begin is where the caster stood when it began.</summary>
    public enum Where : byte { Aim, Caster, Begin }
    /// <summary>Whom it reaches.</summary>
    public enum Whom : byte { Foes, Friends, Self, Everybody }
    /// <summary>The space it fills. Chain jumps from one target to the next within Radius.</summary>
    public enum Spread : byte { Ball, Cone, Line, Chain }

    /// <summary>Limits of the states.</summary>
    public static class Ailments
    {
        /// <summary>Strength of Hold from which a body cannot act either.</summary>
        public const float Full = 2;
    }

    /// <summary>One effect. Lengths are those of a person and grow with the caster.</summary>
    public sealed class AbilityPart
    {
        public Do Do;
        public When When = When.Start;
        public Where Where = Where.Aim;
        public Whom Whom = Whom.Foes;
        public Spread Spread = Spread.Ball;
        /// <summary>Damage, healing, shield, change of speed in m/s, factor of gravity, strength of a state, force on matter.</summary>
        public float Amount;
        public float Radius = 1, Seconds;
        /// <summary>Degrees of a cone, share of the effect that is left at the rim of a ball.</summary>
        public float Angle = 60, Rim = 1;
        /// <summary>Most targets, 0 for all.</summary>
        public int Count;
        public Element? Kind;
        public Ailment Ail;
        /// <summary>What is spawned, or the shape matter is given.</summary>
        public string What;
        /// <summary>Kind of matter, 0 for whatever there is.</summary>
        public byte Matter;
        /// <summary>Turn: 0 heat, 1 cool, 2 press.</summary>
        public byte Treat;
        /// <summary>Works in proportion to the matter in hand: half with nothing, in full with AbilityDef.Load.</summary>
        public bool Weighs;
        /// <summary>Beats of a field.</summary>
        public float Every = .25f;
        public AbilityPart[] Parts;
    }

    /// <summary>What a body has to have. Everything here is asked of the body, nothing of the species.</summary>
    public sealed class AbilityNeed
    {
        /// <summary>Place the ability leaves the body from. Without such a place it comes from the core, unless Strict.</summary>
        public SocketFor From = SocketFor.Emit;
        public bool Strict;
        public Can Can;
        public bool Ground, Air;
    }

    /// <summary>Families of abilities. A realm can make one stronger or weaker, see Laws.Power. The words go into saves of realms and stay.</summary>
    public static class AbilityFamily
    {
        public const string Melee = "melee", Ranged = "ranged", Magic = "magic", Elemental = "elemental", Healing = "healing", Summoning = "summoning", Protection = "protection", Super = "super", Technology = "technology",
            Mind = "telekinesis", Teleport = "teleport", Gravity = "gravity", Time = "time", Space = "space", Matter = "matter", Shape = "shape", Organic = "organic", Mechanic = "mechanic", Dimension = "dimension",
            Creation = "creation", Destruction = "destruction", Transformation = "transformation", Movement = "movement", Support = "support";
        public static readonly string[] All =
        {
            Melee, Ranged, Magic, Elemental, Healing, Summoning, Protection, Super, Technology, Mind, Teleport, Gravity, Time, Space, Matter, Shape, Organic, Mechanic, Dimension, Creation, Destruction, Transformation, Movement, Support,
        };
    }

    /// <summary>An ability as data. Everything a rule has to know is here, what it looks and sounds like is a Show and lives with the picture.</summary>
    public sealed class AbilityDef
    {
        /// <summary>Fixed for ever, stored in saves.</summary>
        public string Id;
        /// <summary>Fixed for ever, sent over the network.</summary>
        public byte Net;
        public string Name, Text, Family = AbilityFamily.Super;
        public Element Kind = Element.Energy;
        /// <summary>Entry in PowerBook this describes, null for a new one.</summary>
        public string Old;

        /// <summary>Seconds. Ready warns, Act works, After is the price for it: the moment in which the caster is open.</summary>
        public float Ready = .3f, Act = .3f, After = .3f;
        /// <summary>Seconds between beats while it acts, 0 for none.</summary>
        public float Every;
        /// <summary>Goes on as long as the key is held, Act is then the longest time.</summary>
        public bool Held;
        /// <summary>Share of the usual speed the caster keeps.</summary>
        public float Moving = .4f;
        /// <summary>A hard hit during Ready ends it. The cost is given back.</summary>
        public bool Breakable = true;

        public Targeting Aim = Targeting.Point;
        public float Range = 18, Radius = 3;
        public AbilityNeed Need = new AbilityNeed();

        /// <summary>Pool it is paid from.</summary>
        public string Pool = "energy";
        public float Cost, Upkeep;
        public float Rest = 6;
        /// <summary>Kilograms of matter that make its parts with Weighs work in full.</summary>
        public float Load = 1000;

        public AbilityPart[] Parts = Array.Empty<AbilityPart>();
    }
}
