using System;
using System.Collections.Generic;
using System.Linq;

namespace Nexus
{
    /// <summary>Branches of the skill tree. The first three are the original courier branches, the other three hold the powers.</summary>
    public enum SkillPath { Sky, Arms, Resolve, Technology, Inner, Mystic }

    /// <summary>One node of the skill tree. Power is set when the node unlocks an active ability.</summary>
    public sealed class SkillDef
    {
        public string Id, Name, Text, Needs, Power, Icon;
        public int Cost = 1, Tier;
        public SkillPath Path;
    }

    /// <summary>The skill tree as data: prerequisites, costs and texts.</summary>
    public static class Skills
    {
        public static readonly List<SkillDef> All = new List<SkillDef>
        {
            new SkillDef { Id = "air_dash", Name = "Second Wind", Text = "Dash twice before touching the ground.", Path = SkillPath.Sky, Icon = "dash" },
            new SkillDef { Id = "slipstream", Name = "Slipstream", Text = "Boosting costs 30% less energy.", Needs = "air_dash", Path = SkillPath.Sky, Tier = 1, Icon = "wing" },
            new SkillDef { Id = "meteor", Name = "Meteor", Text = "Landing shockwaves reach 50% further and stun.", Needs = "slipstream", Cost = 2, Path = SkillPath.Sky, Tier = 2, Icon = "down" },
            new SkillDef { Id = "steady", Name = "Steady Hands", Text = "35% less recoil and spread.", Path = SkillPath.Arms, Icon = "gun" },
            new SkillDef { Id = "breaker", Name = "Breaker Rounds", Text = "Critical hits deal 25% more damage.", Needs = "steady", Path = SkillPath.Arms, Tier = 1, Icon = "impact" },
            new SkillDef { Id = "salvo", Name = "Full Salvo", Text = "Seeker missiles fire six more warheads.", Needs = "breaker", Cost = 2, Path = SkillPath.Arms, Tier = 2, Icon = "missile" },
            new SkillDef { Id = "riposte", Name = "Riposte", Text = "A perfect parry restores energy and staggers.", Path = SkillPath.Resolve, Icon = "sword" },
            new SkillDef { Id = "lifeline", Name = "Lifeline", Text = "Melee hits restore health.", Needs = "riposte", Path = SkillPath.Resolve, Tier = 1, Icon = "heal" },
            new SkillDef { Id = "ascendant", Name = "Ascendant", Text = "The Ascended form lasts 60% longer.", Needs = "lifeline", Cost = 2, Path = SkillPath.Resolve, Tier = 2, Icon = "ult" },

            new SkillDef { Id = "t_drone", Name = "Wasp", Text = "Unlocks a drone that follows you and fires at whatever you hit.", Path = SkillPath.Technology, Power = "drone", Icon = "pet" },
            new SkillDef { Id = "t_nano", Name = "Nano Shell", Text = "Unlocks a shell of plates that soaks up damage and mends you.", Path = SkillPath.Technology, Power = "nano", Icon = "armor" },
            new SkillDef { Id = "t_line", Name = "Long Line", Text = "The grapple reaches 60% further and pulls harder.", Path = SkillPath.Technology, Icon = "goal" },
            new SkillDef { Id = "t_turret", Name = "Sentry", Text = "Unlocks a sentry gun you can set down.", Needs = "t_drone", Path = SkillPath.Technology, Tier = 1, Power = "turret", Icon = "gun" },
            new SkillDef { Id = "t_overload", Name = "Overload", Text = "Shock damage breaks guards and stuns machines twice as long.", Needs = "t_nano", Path = SkillPath.Technology, Tier = 1, Icon = "shield" },
            new SkillDef { Id = "t_swarm", Name = "Workshop", Text = "Drone and sentry last 50% longer and fire faster.", Needs = "t_turret", Cost = 2, Path = SkillPath.Technology, Tier = 2, Icon = "wrench" },

            new SkillDef { Id = "i_blink", Name = "Blink Strike", Text = "Unlocks a flash step that ends in a cut.", Path = SkillPath.Inner, Power = "blink", Icon = "dash" },
            new SkillDef { Id = "i_volley", Name = "Ember Volley", Text = "Unlocks a stream of energy bolts from both hands.", Path = SkillPath.Inner, Power = "volley", Icon = "impact" },
            new SkillDef { Id = "i_flow", Name = "Steady Breath", Text = "Energy returns 25% faster.", Path = SkillPath.Inner, Icon = "core" },
            new SkillDef { Id = "i_afterimage", Name = "Afterimage", Text = "Blink Strike can be used twice in a row and leaves a burst behind.", Needs = "i_blink", Path = SkillPath.Inner, Tier = 1, Icon = "aura" },
            new SkillDef { Id = "i_corona", Name = "Corona", Text = "Unlocks a burst that throws everything around you back.", Needs = "i_volley", Path = SkillPath.Inner, Tier = 1, Power = "corona", Icon = "ult" },
            new SkillDef { Id = "i_kindle", Name = "Kindle", Text = "Unlocks a state of heat: faster, stronger, paid for with health.", Needs = "i_corona", Cost = 2, Path = SkillPath.Inner, Tier = 2, Power = "kindle", Icon = "core" },

            new SkillDef { Id = "m_frost", Name = "Rime", Text = "Unlocks a fan of frost. Frozen enemies shatter under heavy hits.", Path = SkillPath.Mystic, Power = "frost", Icon = "shiny" },
            new SkillDef { Id = "m_storm", Name = "Storm Chain", Text = "Unlocks lightning that jumps from enemy to enemy.", Path = SkillPath.Mystic, Power = "storm", Icon = "form" },
            new SkillDef { Id = "m_rise", Name = "Updraft", Text = "Unlocks a gravity turn that lifts enemies and drops them hard.", Path = SkillPath.Mystic, Power = "rise", Icon = "well" },
            new SkillDef { Id = "m_shatter", Name = "Splinters", Text = "Shattered enemies throw ice at their neighbours.", Needs = "m_frost", Path = SkillPath.Mystic, Tier = 1, Icon = "impact" },
            new SkillDef { Id = "m_conduct", Name = "Conductor", Text = "Lightning jumps three more times, further through chilled enemies.", Needs = "m_storm", Path = SkillPath.Mystic, Tier = 1, Icon = "aura" },
            new SkillDef { Id = "m_bubble", Name = "Slow Hour", Text = "Unlocks a bubble in which time almost stands still.", Needs = "m_rise", Cost = 2, Path = SkillPath.Mystic, Tier = 1, Power = "bubble", Icon = "slow" },
        };

        public static SkillDef Get(string id) => All.Find(s => s.Id == id);
        public static IEnumerable<SkillDef> Of(SkillPath path) => All.Where(s => s.Path == path);
        /// <summary>Pages of the skill screen: the three courier branches side by side, then one page for each path of powers.</summary>
        public static readonly string[] Pages = { "Courier", "Technology", "Inner Energy", "Mystic" };
        /// <summary>Place of a node on the skill screen. A node stands below the one it needs.</summary>
        public static (int page, int column, int row) Cell(SkillDef s)
        {
            if (s.Path <= SkillPath.Resolve) return (0, (int)s.Path, s.Tier);
            var root = s;
            while (root.Needs != null) root = Get(root.Needs);
            return ((int)s.Path-(int)SkillPath.Resolve, Of(s.Path).Where(x => x.Needs == null).ToList().IndexOf(root), s.Tier);
        }
        public static string Title(SkillPath p) => p == SkillPath.Inner ? "Inner Energy" : p.ToString();

        /// <summary>Learned, open to learn, too expensive, or locked behind another node.</summary>
        public static SkillState State(Profile p, SkillDef s)
        {
            if (p.Has(s.Id)) return SkillState.Learned;
            if (s.Needs != null && !p.Has(s.Needs)) return SkillState.Locked;
            return p.Data.points >= s.Cost ? SkillState.Open : SkillState.Costly;
        }
    }

    public enum SkillState { Learned, Open, Costly, Locked }

    /// <summary>How the button of a power behaves.</summary>
    public enum CastMode { Tap, Hold }

    /// <summary>Static description of an active ability. Damage is before the hero's power factor.</summary>
    public sealed class PowerDef
    {
        public string Id, Name, Text, Icon, Skill;
        public SkillPath Path;
        public Element Kind = Element.Energy;
        public CastMode Mode;
        public float Cost, Wait, Damage;
        /// <summary>The ability is built into the exosuit and cannot be used without it.</summary>
        public bool Suit;
    }

    /// <summary>All active abilities and the four freely assignable slots.</summary>
    public static class PowerBook
    {
        public const int Slots = 4;
        static readonly string[] first = { "seekers", "sunbeam", "aegis", "well" };

        public static readonly List<PowerDef> All = new List<PowerDef>
        {
            new PowerDef { Id = "seekers", Name = "Seekers", Text = "A swarm of guided missiles.", Icon = "missile", Path = SkillPath.Technology, Kind = Element.Blast, Cost = 28, Wait = 7, Damage = 38, Suit = true },
            new PowerDef { Id = "aegis", Name = "Aegis / EMP", Text = "A dome that stores what hits it. Press again to let it go.", Icon = "shield", Path = SkillPath.Technology, Kind = Element.Shock, Cost = 30, Wait = 11, Damage = 70, Suit = true },
            new PowerDef { Id = "drone", Name = "Wasp", Text = "A drone that follows you and fires.", Icon = "pet", Path = SkillPath.Technology, Skill = "t_drone", Kind = Element.Kinetic, Cost = 24, Wait = 18, Damage = 11 },
            new PowerDef { Id = "nano", Name = "Nano Shell", Text = "Plates that soak up 140 damage and mend you.", Icon = "armor", Path = SkillPath.Technology, Skill = "t_nano", Kind = Element.Impact, Cost = 26, Wait = 16, Damage = 0 },
            new PowerDef { Id = "turret", Name = "Sentry", Text = "Sets down a gun that holds a position.", Icon = "gun", Path = SkillPath.Technology, Skill = "t_turret", Kind = Element.Kinetic, Cost = 34, Wait = 20, Damage = 16 },

            new PowerDef { Id = "sunbeam", Name = "Sunbeam", Text = "Hold: a beam that grows the longer it burns. Pushes back other beams.", Icon = "beam", Path = SkillPath.Inner, Mode = CastMode.Hold, Cost = 6, Wait = 1.2f, Damage = 17 },
            new PowerDef { Id = "blink", Name = "Blink Strike", Text = "Step through space to an enemy and cut.", Icon = "dash", Path = SkillPath.Inner, Skill = "i_blink", Kind = Element.Blade, Cost = 18, Wait = 5, Damage = 95 },
            new PowerDef { Id = "volley", Name = "Ember Volley", Text = "Hold: a stream of energy bolts from both hands.", Icon = "impact", Path = SkillPath.Inner, Skill = "i_volley", Mode = CastMode.Hold, Cost = 6, Wait = 2.5f, Damage = 24 },
            new PowerDef { Id = "corona", Name = "Corona", Text = "A burst that throws everything back and turns shots around.", Icon = "ult", Path = SkillPath.Inner, Skill = "i_corona", Cost = 30, Wait = 10, Damage = 120 },
            new PowerDef { Id = "kindle", Name = "Kindle", Text = "Nine seconds of heat: more damage, more speed, a little pain.", Icon = "core", Path = SkillPath.Inner, Skill = "i_kindle", Cost = 20, Wait = 22, Damage = 0 },

            new PowerDef { Id = "well", Name = "Gravity Well", Text = "Pulls enemies together, then collapses.", Icon = "well", Path = SkillPath.Mystic, Kind = Element.Gravity, Cost = 38, Wait = 15, Damage = 190 },
            new PowerDef { Id = "frost", Name = "Rime", Text = "A fan of frost. Two hits freeze, a heavy hit shatters.", Icon = "shiny", Path = SkillPath.Mystic, Skill = "m_frost", Kind = Element.Frost, Cost = 18, Wait = 5, Damage = 34 },
            new PowerDef { Id = "storm", Name = "Storm Chain", Text = "Lightning that jumps from enemy to enemy.", Icon = "form", Path = SkillPath.Mystic, Skill = "m_storm", Kind = Element.Shock, Cost = 22, Wait = 6, Damage = 80 },
            new PowerDef { Id = "rise", Name = "Updraft", Text = "Lifts enemies into the air and drops them.", Icon = "down", Path = SkillPath.Mystic, Skill = "m_rise", Kind = Element.Gravity, Cost = 26, Wait = 11, Damage = 70 },
            new PowerDef { Id = "bubble", Name = "Slow Hour", Text = "A bubble in which enemies and shots crawl.", Icon = "slow", Path = SkillPath.Mystic, Skill = "m_bubble", Kind = Element.Time, Cost = 36, Wait = 18, Damage = 0 },
        };

        public static PowerDef Get(string id) => All.Find(p => p.Id == id);
        public static IEnumerable<PowerDef> Of(SkillPath path) => All.Where(p => p.Path == path);
        public static bool Known(Profile p, string id)
        {
            var d = Get(id);
            return d != null && (d.Skill == null || p.Has(d.Skill));
        }

        /// <summary>Id of the power in slot 0 to 3. Falls back to the original suit loadout.</summary>
        public static string Slot(Profile p, int slot)
        {
            if (slot < 0 || slot >= Slots) return null;
            var l = p.Data.powers;
            return slot < l.Count && Known(p, l[slot]) ? l[slot] : Spare(p, slot);
        }
        static string Spare(Profile p, int slot)
        {
            var l = p.Data.powers;
            if (l.Count == 0) return first[slot];
            for (int i = 0; i < Slots; i++)
            {
                string id = first[(slot+i)%Slots];
                if (!l.Contains(id)) return id;
            }
            return first[slot];
        }

        /// <summary>Put a known power into a slot. If it already sits elsewhere the two slots trade places.</summary>
        public static bool Assign(Profile p, int slot, string id)
        {
            if (slot < 0 || slot >= Slots || !Known(p, id)) return false;
            var now = new List<string>();
            for (int i = 0; i < Slots; i++) now.Add(Slot(p, i));
            int other = now.IndexOf(id);
            if (other >= 0) now[other] = now[slot];
            now[slot] = id;
            p.Data.powers.Clear();
            p.Data.powers.AddRange(now);
            p.Touch();
            return true;
        }
    }
}
