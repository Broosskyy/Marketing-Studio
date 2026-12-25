using System;
using System.Linq;

namespace Nexus
{
    /// <summary>The main thread of Harrenmark as a table. What counts is the number of steps that are done; it lies in the save as hm_step.</summary>
    public static class HarrenThread
    {
        public sealed class Step
        {
            /// <summary>Anchor or person the marker points at. Event is what finishes the step.</summary>
            public string Id, Title, Hint, Anchor, Who, Event;
            public int Need = 1, Credits, Xp;
        }
        public static readonly Step[] Steps =
        {
            new Step { Id = "letter", Title = "The last letter", Hint = "Look around in the old post station", Anchor = "post_station", Event = "letter", Credits = 40, Xp = 40 },
            new Step { Id = "edda", Title = "Eleven years late", Hint = "Bring the letter to Edda Korn at the market of Eichfurt", Who = "Edda", Event = "talk_edda", Credits = 120, Xp = 80 },
            new Step { Id = "captain", Title = "A very small guard", Hint = "Ask Captain Stahl at the castle gate about the bridge", Who = "Ruprecht", Event = "talk_ruprecht", Credits = 80, Xp = 60 },
            new Step { Id = "oath", Title = "A word with weight", Hint = "Give your word at an oath stone", Anchor = "oath_stone_1", Event = "sworn", Credits = 80, Xp = 80 },
            new Step { Id = "mill", Title = "Iron at the door", Hint = "Help Wendel at the mill against the empty suits", Anchor = "mill", Event = "mill", Credits = 220, Xp = 160 },
            new Step { Id = "stone", Title = "What the king promised", Hint = "Read the king's stone in the castle court", Who = "Ruprecht", Anchor = "castle_yard", Event = "talk_stone", Credits = 120, Xp = 80 },
            new Step { Id = "bridge", Title = "The Bridge Toll", Hint = "Step onto the King's Bridge", Anchor = "bridge_mid", Event = "bridge", Credits = 900, Xp = 600 },
            new Step { Id = "home", Title = "Trying counts", Hint = "Tell Edda how it ended", Who = "Edda", Event = "talk_home", Credits = 300, Xp = 200 },
        };
        public static Step At(int done) => done >= 0 && done < Steps.Length ? Steps[done] : null;
        public static int Index(string id) => Array.FindIndex(Steps, s => s.Id == id);
        /// <summary>What a person has to say for the thread at this step, or null.</summary>
        public static string Talk(int done, string who)
        {
            var s = At(done);
            if (s == null || s.Who != who) return null;
            switch (s.Id) { case "edda": return "toll_edda"; case "captain": return "toll_ruprecht"; case "stone": return "toll_stone"; case "home": return "toll_end"; default: return null; }
        }
        /// <summary>Is the bridge at peace again?</summary>
        public static bool Over(int done) => done > Index("bridge");
        public static bool Whole(int done) => done >= Steps.Length;
    }
}
