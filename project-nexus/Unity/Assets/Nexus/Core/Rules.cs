using System;
using System.Collections.Generic;

namespace Nexus
{
    /// <summary>What a mode allows and how hard things hit. Modes pick a profile, gameplay code only reads the numbers.</summary>
    public sealed class RuleProfile
    {
        public string Id, Name, Text;
        public bool Flight = true, Suit = true, Forms = true, Ultimate = true, SlowTime = true, Grapple = true, AirDash = true, Regen = true;
        /// <summary>How many of the four power slots work.</summary>
        public int PowerSlots = 4;
        public float Dealt = 1, Taken = 1, HeadShot = 1, PowerWait = 1, Armor = 1, Stealth = 1;
    }

    /// <summary>The rule profiles. Now is never null and falls back to Superhero.</summary>
    public static class Rules
    {
        public static readonly RuleProfile Story = new RuleProfile
        {
            Id = "story", Name = "Story", Text = "Forgiving fights, all powers.",
            Dealt = 1.25f, Taken = .65f, PowerWait = .85f, Stealth = .8f,
        };
        public static readonly RuleProfile Superhero = new RuleProfile
        {
            Id = "superhero", Name = "Superhero", Text = "Flight, suits and every power.",
        };
        public static readonly RuleProfile Tactical = new RuleProfile
        {
            Id = "tactical", Name = "Tactical", Text = "No flight, one power, and every shot counts.",
            Flight = false, Forms = false, Ultimate = false, SlowTime = false, AirDash = false, Regen = false,
            PowerSlots = 1, Dealt = 2.6f, Taken = 2.4f, HeadShot = 1.6f, PowerWait = 1.5f, Armor = .35f, Stealth = 1.25f,
        };
        public static readonly IReadOnlyList<RuleProfile> All = new[] { Story, Superhero, Tactical };

        static RuleProfile now = Superhero;
        public static RuleProfile Now => now;
        public static event Action<RuleProfile> Changed;

        public static RuleProfile Get(string id)
        {
            foreach (var r in All) if (r.Id == id) return r;
            return Superhero;
        }
        public static void Use(RuleProfile rules)
        {
            rules = rules ?? Superhero;
            if (now == rules) return;
            now = rules;
            Changed?.Invoke(now);
        }
        public static void Use(string id) => Use(Get(id));
    }
}
