using System;
using System.Collections.Generic;

namespace Nexus
{
    /// <summary>One step of the story or an activity. Advances by named events.</summary>
    public sealed class Step { public string Id, Title, Hint, Event, Anchor; public int Need = 1; public int Credits, Xp; }

    /// <summary>Linear quest that listens to events such as "kill", "landing" or "suit".</summary>
    public sealed class Quest
    {
        public readonly string Id; public readonly IReadOnlyList<Step> Steps; public int Index { get; private set; } public int Count { get; private set; }
        public event Action<Step> Entered, Finished; public event Action Completed;
        public Quest(string id, params Step[] steps) { Id = id; Steps = steps; }
        public Step Now => Index < Steps.Count ? Steps[Index] : null; public bool Done => Index >= Steps.Count;
        public void Begin(int at = 0) { Index = Math.Max(0, at); Count = 0; if (Now != null) Entered?.Invoke(Now); }
        public bool Report(string ev, int n = 1)
        {
            var s = Now; if (s == null || s.Event != ev || n <= 0) return false; Count += n; if (Count < s.Need) return false;
            Finished?.Invoke(s); Index++; Count = 0; if (Now != null) Entered?.Invoke(Now); else Completed?.Invoke(); return true;
        }
    }

    public static class StoryQuests
    {
        /// <summary>The opening of the game, matching the first five minutes in the design.</summary>
        public static Quest Opening() => new Quest("opening",
            new Step { Id = "deck", Title = "Last delivery", Hint = "Walk to the edge of the launch deck", Event = "edge", Anchor = "start_roof" },
            new Step { Id = "suit", Title = "Suit up", Hint = "Activate HALCYON", Event = "suit", Xp = 40 },
            new Step { Id = "jump", Title = "Leave the deck", Hint = "Jump off the Spindle", Event = "airborne" },
            new Step { Id = "fly", Title = "Kitesail", Hint = "Hold flight and boost through the city", Event = "boosted", Xp = 60 },
            new Step { Id = "rift", Title = "The sky opens", Hint = "Fly to the disturbance above the plaza", Event = "rift", Anchor = "plaza_center" },
            new Step { Id = "swarm", Title = "Clear the avenue", Hint = "Defeat the invading creatures", Event = "kill", Need = 10, Credits = 150, Xp = 120 },
            new Step { Id = "slam", Title = "Come down hard", Hint = "Dive and slam into the ground", Event = "slam", Xp = 60 },
            new Step { Id = "maw", Title = "Mawgrid", Hint = "Break the pylons on its back, then its core", Event = "boss", Credits = 900, Xp = 600, Anchor = "boss_spawn" },
            new Step { Id = "loot", Title = "What it left behind", Hint = "Open the chest on the plaza", Event = "chest", Credits = 100, Anchor = "plaza_center" },
            new Step { Id = "upgrade", Title = "Spend it well", Hint = "Buy, craft or equip an upgrade", Event = "upgrade", Xp = 80, Anchor = "workbench" });
    }
}
