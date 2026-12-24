using System;
using System.Collections.Generic;
using Nexus.Net;

namespace Nexus
{
    /// <summary>
    /// What a being can do with matter. Break lets it fall as heaps, Take puts it into the bag at once, Gather picks heaps up, Put builds a shape
    /// from the bag, Turn heats, cools or presses in place, Make and Unmake turn matter of the bag into a thing and back, Undo restores.
    /// </summary>
    public enum MatterDo : byte { Break, Take, Gather, Put, Turn, Make, Unmake, Undo }

    /// <summary>Why a request was refused. None means it was carried out, at least in part (see MatterAnswer.Held).</summary>
    public enum MatterNo : byte { None, Nothing, Far, Hard, Forbidden, Guarded, Full, Short, Blocked, Hanging, Fast, Unknown, Repeated, Law }

    /// <summary>
    /// One request, small enough to be sent as it is. An ability fills in Do, At, Radius and Force, everything else has a sensible zero.
    /// The place is rounded to 1/16 m before anything is worked out, so that every computer gets the same cells.
    /// </summary>
    public struct MatterAsk
    {
        public MatterDo Do;
        /// <summary>Metres in the realm, not in the picture.</summary>
        public V3 At;
        /// <summary>Of the ball that is worked, up to MatterRules.Widest. 0 means the one cell.</summary>
        public float Radius;
        /// <summary>Compared with MatterDef.Hardness, falls off towards the edge of the ball.</summary>
        public int Force;
        /// <summary>Put, Make: of what. 0 takes whatever the bag has most of.</summary>
        public byte Matter;
        public Treat Treat;
        /// <summary>Put, Make: a name of Shapes, null means one cell.</summary>
        public string Shape;
        /// <summary>Put: quarter turns around the upright axis, 0 looks along +z.</summary>
        public byte Turns;
        /// <summary>Counts up per being. A number that was carried out before is refused, so a repeated packet does nothing.</summary>
        public uint Seq;
    }

    /// <summary>What happened. The lists belong to the answer and are only filled when something changed.</summary>
    public sealed class MatterAnswer
    {
        public MatterNo No;
        public bool Ok => No == MatterNo.None;
        public MatterDo Do;
        public V3 At;
        public float Radius;
        public string Who;
        /// <summary>Changed cells, and cells that stayed because of hardness, rights or a full bag.</summary>
        public int Cells, Held;
        /// <summary>Moved matter in grams.</summary>
        public long Grams;
        /// <summary>Number of the entry in the history, for Undo. 0 when nothing changed.</summary>
        public long Deed;
        /// <summary>What was there before, for the picture: pieces that fly, dust in the right colour.</summary>
        public readonly List<MatterCell> Broken = new List<MatterCell>();
        /// <summary>Pieces that lost their hold and came down in one part each.</summary>
        public readonly List<LoosePart> Fallen = new List<LoosePart>();
        public Made Made;
        public static MatterAnswer Refuse(MatterNo why) => new MatterAnswer { No = why };
    }

    public struct MatterCell
    {
        public int X, Y, Z;
        public byte Matter, Fill;
    }

    /// <summary>A part that broke loose: its cells, how deep it falls and how long that takes under the gravity of the realm.</summary>
    public sealed class LoosePart
    {
        public readonly List<MatterCell> Cells = new List<MatterCell>();
        public int Drop;
        public float Seconds;
        /// <summary>The heap it becomes.</summary>
        public int Heap;
    }

    /// <summary>Whoever works matter: a player, a creature, a machine. Filled by the game or, online, by the server, never by the client.</summary>
    public sealed class Doer
    {
        /// <summary>Account or name, stands in the history. "" is nature.</summary>
        public string Id = "";
        public V3 At;
        /// <summary>Metres from At within which it may work.</summary>
        public float Reach = 8;
        /// <summary>Upper limit for MatterAsk.Force, from body, gear and the realm's law for the family of the ability.</summary>
        public int Strength = 30;
        public Stock Bag = new Stock();
        public readonly List<Made> Things = new List<Made>();
        /// <summary>Highest request number that was carried out.</summary>
        public uint Seq;
    }

    /// <summary>
    /// The matter of one realm. Abilities know nothing else of it: ask At, call Do, show the answer.
    /// In the game MatterStage.At(Vector3) gives the field around a place, or null where matter is fixed. On a server the same class decides.
    ///
    ///   var a = field.Do(doer, new MatterAsk { Do = MatterDo.Break, At = p, Radius = 2.5f, Force = 60 });
    ///   if (!a.Ok) show(a.No); else foreach (var c in a.Broken) dust(c);
    /// </summary>
    public interface IMatter
    {
        /// <summary>Id of the realm.</summary>
        string Realm { get; }
        MatterDef At(V3 p);
        /// <summary>The answer Do would give right now, without doing it. For markers and hints.</summary>
        MatterAnswer Try(Doer who, in MatterAsk a);
        MatterAnswer Do(Doer who, in MatterAsk a);
        /// <summary>After every change, whoever caused it.</summary>
        event Action<MatterAnswer> Done;
    }
}
