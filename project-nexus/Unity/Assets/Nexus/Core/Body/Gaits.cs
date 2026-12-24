using System.Collections.Generic;

namespace Nexus
{
    /// <summary>
    /// Ways of moving for the character families. A BodyPlan picks one, a new transformation can start from any of them. Each has its own clips (Art/anim_gait.py) and its own weight.
    /// </summary>
    public static class Gaits
    {
        static readonly Dictionary<string, GaitDef> all = new Dictionary<string, GaitDef>();
        public static IEnumerable<GaitDef> All => all.Values;
        /// <summary>Never null: an unknown name moves like a person.</summary>
        public static GaitDef Get(string id) => id != null && all.TryGetValue(id, out var g) ? g : all["human"];
        static void Add(GaitDef g) => all[g.Id] = g;

        static Gaits()
        {
            Add(new GaitDef());
            // Juno: quick feet, turns on the ball of the foot, hardly any lag.
            Add(new GaitDef { Id = "light", Set = "_light", Idle = "idle_light", Cadence = 1.04f, Contact = .95f, Width = .9f, Settle = .21f, Turn = 470, Eager = 15, Lean = 12, Bank = 15, Spring = 3.3f, Damp = .6f, Lag = .8f, Landing = .85f });
            // HALCYON: long steps, soft springs, stands and flies like a dancer.
            Add(new GaitDef { Id = "grace", Set = "_grace", Idle = "idle_grace", Cadence = .95f, Contact = .73f, Reach = 1.16f, Width = .8f, Settle = .27f, Turn = 490, Eager = 12, Lean = 13, Bank = 18, Spring = 2.3f, Damp = .5f, Lag = 1, Landing = 1, Tip = 1.1f, Glide = 4.5f });
            // BASALT: 310 kilograms. Every change of direction has to be paid for.
            Add(new GaitDef { Id = "heavy", Set = "_heavy", Idle = "idle_heavy", Cadence = .862f, Contact = 1.16f, Reach = 1.42f, Width = 1.6f, Settle = .36f, Turn = 400, Eager = 8, Lean = 15, Bank = 9, Spring = 1.9f, Damp = .72f, Lag = 1.5f, Landing = 1.55f, Tip = .72f, Glide = 2.8f });
            Add(new GaitDef { Id = "fighter", Set = "_fighter", Idle = "idle_fighter", Cadence = .94f, Contact = 1.05f, Width = 1.3f, Settle = .3f, Turn = 480, Eager = 10, Lean = 12, Bank = 10, Spring = 2.2f, Damp = .68f, Lag = 1.2f, Landing = 1.25f });
            Add(new GaitDef { Id = "acrobat", Set = "_acrobat", Idle = "idle_acrobat", Cadence = 1.07f, Contact = .92f, Reach = 1.18f, Width = .7f, Settle = .18f, Turn = 600, Eager = 18, Lean = 14, Bank = 20, Spring = 3.4f, Damp = .5f, Lag = .7f, Landing = 1.3f });
            Add(new GaitDef { Id = "swift", Set = "_swift", Idle = "idle_light", Cadence = 1.18f, Contact = .9f, Width = .6f, Settle = .15f, Turn = 620, Eager = 20, Lean = 18, Bank = 24, Spring = 4, Damp = .7f, Lag = .5f, Landing = .8f });
            Add(new GaitDef { Id = "flyer", Set = "_grace", Idle = "idle_grace", Cadence = .97f, Contact = .84f, Width = .75f, Settle = .27f, Turn = 540, Eager = 12, Lean = 13, Bank = 20, Spring = 2.1f, Damp = .46f, Landing = .8f, Tip = 1.2f, Glide = 5.5f });
            Add(new GaitDef { Id = "robot", Set = "_robot", Idle = "idle_robot", Cadence = .95f, Width = 1.2f, Settle = .24f, Turn = 420, Eager = 22, Lean = 5, Bank = 4, Spring = 4.5f, Damp = .95f, Lag = .3f, Landing = .7f, Tip = .7f });
            Add(new GaitDef { Id = "mage", Set = "_mage", Idle = "idle_mage", Cadence = .94f, Reach = 1.02f, Settle = .3f, Turn = 460, Eager = 9, Lean = 7, Bank = 7, Spring = 2.2f, Damp = .8f, Landing = .9f });
            Add(new GaitDef { Id = "knight", Set = "_knight", Idle = "idle_knight", Cadence = .9f, Contact = 1.07f, Width = 1.3f, Settle = .32f, Turn = 430, Eager = 9, Lean = 11, Bank = 8, Spring = 2.1f, Damp = .75f, Lag = 1.3f, Landing = 1.35f });
            Add(new GaitDef { Id = "golem", Set = "_golem", Idle = "idle_golem", Cadence = .68f, Contact = 1.15f, Reach = 1.3f, Width = 2, Settle = .5f, Turn = 190, Eager = 4.5f, Lean = 12, Bank = 6, Spring = 1.4f, Damp = .8f, Lag = 2, Landing = 1.9f, Tip = .5f, Glide = 1.8f });
            Add(new GaitDef { Id = "mystic", Set = "_mystic", Idle = "idle_mystic", Cadence = .88f, Contact = .9f, Reach = 1.18f, Width = .7f, Settle = .4f, Turn = 420, Eager = 8, Lean = 9, Bank = 14, Spring = 1.6f, Damp = .5f, Lag = 1.2f, Landing = .6f, Glide = 3.4f });
            Add(new GaitDef { Id = "float", Set = "_mystic", Idle = "float_idle", Turn = 380, Eager = 7, Lean = 20, Bank = 18, Spring = 1.1f, Damp = .45f, Lag = 2, Landing = .4f, Float = .22f, Glide = 3 });
        }
    }
}
