using System;
using System.Collections.Generic;

namespace Nexus
{
    /// <summary>How the surface of the old and new body is handled during a stage. The display has one routine for each.</summary>
    public enum Reveal
    {
        None,
        /// <summary>Parts travel from a source to their place and lock.</summary>
        Plates,
        /// <summary>Grows over the body from a point: stone, bark, ice, scales.</summary>
        Grow,
        /// <summary>The outline melts and stands up again: water, sand, shadow.</summary>
        Melt,
        /// <summary>Folds along edges: paper, metal sheets, cloth.</summary>
        Fold,
        /// <summary>Breaks into many small bodies that gather again: birds, leaves, embers.</summary>
        Swarm,
        /// <summary>Proportions change under the skin: animals, giants.</summary>
        Stretch,
        /// <summary>Light or fire runs over the surface and burns the old one away.</summary>
        Burn,
        /// <summary>The person steps into something that closes around them.</summary>
        Enter,
        /// <summary>No surface change, only glow and posture.</summary>
        Glow,
    }

    /// <summary>One part of a change. Times in seconds.</summary>
    public sealed class ShiftStage
    {
        public string Name;
        public float Length;
        public Reveal Reveal;
        /// <summary>Clip of the skeleton family, null keeps the movement going.</summary>
        public string Clip;
        /// <summary>Movement speed during the stage, 1 is free. 0 roots the body.</summary>
        public float Move = 1;
        /// <summary>Damage taken during the stage.</summary>
        public float Suffers = 1;
        /// <summary>A heavy hit throws the change back.</summary>
        public bool Breaks;
        /// <summary>The body, its size and its abilities switch at the start of this stage.</summary>
        public bool Switch;
        /// <summary>Marks for sound, effects and camera: time within the stage and name.</summary>
        public (float at, string name)[] Marks = Array.Empty<(float, string)>();
    }

    /// <summary>The way a change happens, there and back.</summary>
    public sealed class ShiftWay
    {
        public string Id;
        public ShiftStage[] In, Out;
        public float InLength => Sum(In);
        public float OutLength => Sum(Out);
        static float Sum(ShiftStage[] s) { float t = 0; foreach (var x in s) t += x.Length; return t; }
    }

    /// <summary>All ways. The first three describe what the game already shows, the rest are ready for forms that are still to be chosen.</summary>
    public static class Shifts
    {
        static readonly Dictionary<string, ShiftWay> all = new Dictionary<string, ShiftWay>();
        public static IEnumerable<ShiftWay> All => all.Values;
        public static ShiftWay Get(string id) => id != null && all.TryGetValue(id, out var w) ? w : all["plates"];
        public static bool Has(string id) => id != null && all.ContainsKey(id);
        static void Add(string id, ShiftStage[] i, ShiftStage[] o) => all[id] = new ShiftWay { Id = id, In = i, Out = o };
        static ShiftStage S(string name, float length, Reveal r, string clip = null, float move = 1, bool sw = false, bool breaks = false, float suffers = 1, params (float, string)[] marks)
            => new ShiftStage { Name = name, Length = length, Reveal = r, Clip = clip, Move = move, Switch = sw, Breaks = breaks, Suffers = suffers, Marks = marks };

        static Shifts()
        {
            Add("plates",
                new[] { S("call", .25f, Reveal.None, marks: (0f, "call")), S("travel", 1.7f, Reveal.Plates, sw: true, marks: new[] { (.2f, "lock"), (1.1f, "lock") }), S("seal", .5f, Reveal.Plates, marks: (.4f, "done")) },
                new[] { S("open", .3f, Reveal.Plates, marks: (0f, "open")), S("travel", 1f, Reveal.Plates), S("rest", .2f, Reveal.None, sw: true, marks: (0f, "done")) });
            Add("flare",
                new[] { S("flare", .55f, Reveal.Glow, marks: (0f, "flare")), S("hold", .15f, Reveal.Glow, sw: true, marks: (0f, "done")) },
                new[] { S("fade", .5f, Reveal.Glow, sw: true, marks: (0f, "fade")) });
            Add("ascend",
                new[] { S("gather", .8f, Reveal.Glow, suffers: .3f, marks: (0f, "gather")), S("rise", .9f, Reveal.Burn, suffers: 0, sw: true, marks: (.6f, "burst")), S("settle", .4f, Reveal.Glow, marks: (.1f, "done")) },
                new[] { S("fade", .9f, Reveal.Glow, sw: true, marks: (0f, "fade")) });

            // Stone closes from the feet up: slow, rooted, hard to stop once the legs are shut.
            Add("shell",
                new[] { S("kneel", .5f, Reveal.None, "deploy", .2f, breaks: true, marks: (.35f, "touch")), S("climb", 1.3f, Reveal.Grow, null, 0, suffers: .6f, marks: new[] { (0f, "crack"), (.6f, "crack") }), S("stand", .7f, Reveal.Grow, null, 0, true, suffers: .3f, marks: new[] { (.3f, "stamp"), (.6f, "done") }) },
                new[] { S("crumble", .9f, Reveal.Grow, sw: true, marks: new[] { (0f, "crack"), (.5f, "fall") }) });
            // The body loses its outline and pours into the new one. Can be done in motion.
            Add("pour",
                new[] { S("loosen", .35f, Reveal.Melt, move: .8f, breaks: true, marks: (0f, "loosen")), S("pool", .45f, Reveal.Melt, move: 1.2f, sw: true, suffers: .5f, marks: (.1f, "drop")), S("stand", .5f, Reveal.Melt, move: .8f, marks: (.35f, "done")) },
                new[] { S("sink", .4f, Reveal.Melt), S("stand", .45f, Reveal.Melt, sw: true, marks: (.3f, "done")) });
            Add("fold",
                new[] { S("crease", .4f, Reveal.Fold, move: .6f, breaks: true, marks: (0f, "crease")), S("turn", .6f, Reveal.Fold, move: .4f, sw: true, marks: new[] { (.1f, "crease"), (.35f, "snap") }), S("open", .4f, Reveal.Fold, marks: (.25f, "done")) },
                new[] { S("close", .6f, Reveal.Fold, marks: (0f, "crease")), S("open", .3f, Reveal.Fold, sw: true, marks: (.2f, "done")) });
            Add("swarm",
                new[] { S("burst", .3f, Reveal.Swarm, marks: (0f, "burst")), S("drift", .8f, Reveal.Swarm, move: 1.6f, sw: true, suffers: .3f), S("gather", .5f, Reveal.Swarm, marks: (.4f, "done")) },
                new[] { S("burst", .2f, Reveal.Swarm, marks: (0f, "burst")), S("gather", .6f, Reveal.Swarm, sw: true, marks: (.5f, "done")) });
            // Animals: a leap, the change happens in the air, landing on other feet.
            Add("leap",
                new[] { S("crouch", .3f, Reveal.None, "launch_up", .5f, breaks: true, marks: (0f, "breath")), S("change", .55f, Reveal.Stretch, sw: true, marks: (.1f, "call")), S("land", .35f, Reveal.None, marks: (.05f, "done")) },
                new[] { S("leap", .3f, Reveal.Stretch), S("land", .4f, Reveal.Stretch, sw: true, marks: (.1f, "done")) });
            // Old and new body stand face to face for a moment, then one is gone.
            Add("shadow",
                new[] { S("split", .5f, Reveal.Melt, move: .5f, breaks: true, marks: (0f, "whisper")), S("trade", .25f, Reveal.Burn, move: 0, sw: true, suffers: 0, marks: (.1f, "trade")), S("wake", .3f, Reveal.None, marks: (.1f, "done")) },
                new[] { S("trade", .5f, Reveal.Burn, sw: true, marks: (.1f, "trade")) });
            Add("enter",
                new[] { S("call", .8f, Reveal.None, marks: (0f, "call")), S("climb", 1f, Reveal.Enter, move: 0, suffers: .5f, marks: (.5f, "hatch")), S("power", .8f, Reveal.Glow, move: 0, sw: true, suffers: .5f, marks: new[] { (0f, "power"), (.6f, "done") }) },
                new[] { S("open", .5f, Reveal.Enter, move: 0, marks: (0f, "hatch")), S("leave", .5f, Reveal.Enter, sw: true, marks: (.3f, "done")) });
            // Playable beings. The way in is a second and a half of spectacle outside a fight and shorter in one, see Hero.Haste of the change in HeroShape.cs.
            // Beads: the body becomes a row of loose beads, a red cord finds one after the other and lifts them.
            Add("thread",
                new[] { S("loosen", .40f, Reveal.Swarm, move: .5f, breaks: true, marks: (0f, "loosen")), S("string", .85f, Reveal.Swarm, move: .5f, sw: true, suffers: .5f, marks: new[] { (.05f, "bead"), (.25f, "bead"), (.45f, "bead"), (.65f, "bead") }), S("rise", .35f, Reveal.Stretch, marks: (.2f, "done")) },
                new[] { S("tear", .30f, Reveal.Swarm, marks: (0f, "tear")), S("gather", .40f, Reveal.Glow, sw: true, marks: (.3f, "done")) });
            // Star system: she lets five balls lie on the ground, the first one becomes light, glass closes around it and the others are caught.
            Add("capture",
                new[] { S("scatter", .35f, Reveal.Glow, move: .5f, breaks: true, marks: (0f, "scatter")), S("kindle", .45f, Reveal.Glow, move: .4f, sw: true, suffers: .5f, marks: (.05f, "kindle")), S("catch", .85f, Reveal.Swarm, move: .7f, suffers: .7f, marks: new[] { (.05f, "catch"), (.2f, "catch"), (.35f, "catch"), (.5f, "catch"), (.65f, "catch"), (.75f, "done") }) },
                new[] { S("release", .30f, Reveal.Swarm, marks: (0f, "release")), S("fade", .45f, Reveal.Glow, sw: true, marks: (.35f, "done")) });
            // Oath: light gathers around her while a circle of signs draws itself on the ground, it bursts and she kneels in mail, plate after plate closes as she rises,
            // shield and sword come last and the wave runs out over the ground.
            Add("mist",
                new[] { S("gather", .40f, Reveal.None, move: .3f, breaks: true, marks: (0f, "gather")), S("billow", .70f, Reveal.Swarm, move: .2f, sw: true, suffers: .5f, marks: new[] { (0f, "burst"), (.80f, "eyes") }), S("float", .45f, Reveal.Swarm, move: .6f, suffers: .7f, marks: (.35f, "done")) },
                new[] { S("open", .30f, Reveal.Swarm, marks: (0f, "open")), S("fade", .40f, Reveal.Glow, sw: true, marks: (.2f, "done")) });
            Add("crust",
                new[] { S("gather", .45f, Reveal.None, move: .2f, breaks: true, marks: (0f, "gather")), S("stones", .95f, Reveal.Plates, move: 0, sw: true, suffers: .5f, marks: new[] { (0f, "burst"), (.18f, "stone"), (.34f, "stone"), (.50f, "stone"), (.66f, "pipes") }), S("rise", .55f, Reveal.Plates, move: .4f, suffers: .7f, marks: new[] { (.02f, "eyes"), (.40f, "done") }) },
                new[] { S("open", .40f, Reveal.Plates, marks: (0f, "open")), S("rest", .35f, Reveal.Glow, sw: true, marks: (.2f, "done")) });
            Add("oath",
                new[] { S("gather", .40f, Reveal.None, move: .2f, breaks: true, marks: (0f, "gather")), S("plates", .85f, Reveal.Plates, move: 0, sw: true, suffers: .5f, marks: new[] { (0f, "burst"), (.16f, "lock"), (.32f, "lock"), (.48f, "lock"), (.62f, "lock"), (.76f, "seal") }), S("arms", .55f, Reveal.Plates, move: .5f, suffers: .7f, marks: new[] { (.04f, "shield"), (.18f, "sword"), (.38f, "done") }) },
                new[] { S("open", .40f, Reveal.Plates, marks: (0f, "open")), S("rest", .35f, Reveal.Glow, sw: true, marks: (.2f, "done")) });
        }
    }
}
