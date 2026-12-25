using System.Collections.Generic;
using System.Linq;

namespace Nexus
{
    /// <summary>Everything that is said in Harrenmark. Halcyon understands half of it and says so.</summary>
    public static partial class HarrenTalks
    {
        static Dictionary<string, Talk> all;
        public static IEnumerable<Talk> All { get { Fill(); return all.Values; } }
        public static Talk Get(string id) { Fill(); return all.TryGetValue(id, out var t) ? t : null; }
        static void Fill()
        {
            if (all != null) return;
            all = new Dictionary<string, Talk>();
            foreach (var t in Way().Concat(People()).Concat(Toll())) all.Add(t.Id, t.Number());
        }

        static Talk[] Way() => new[]
        {
            new Talk("gate")
                .Say("Halcyon", "The third gate. It was dark for eleven years. Now it smells of wheat.")
                .Say("Juno", "You can't smell.")
                .Say("Halcyon", "I can count particles. There are four thousand, and all of them are wheat."),
            new Talk("arrival")
                .Say("Halcyon", "No wires. No radio. Someone down there is ringing a bell by hand.")
                .Say("Juno", "That's a post station. Look at the sign. It's empty.")
                .Say("Halcyon", "The last entry in the book is a promise. The page after it is torn out. I do not think that is a coincidence. I only half know what a promise weighs here.")
                .Say("Juno", "Then let's ask someone. There's a town."),
        };
        static Talk[] People() => new Talk[0];
        static Talk[] Toll() => new Talk[0];
    }
}
