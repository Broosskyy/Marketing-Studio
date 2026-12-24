using System.Collections.Generic;
using V3 = Nexus.Net.V3;

namespace Nexus
{
    /// <summary>Damage as the rules hand it over, with the matter of the target already counted in.</summary>
    public struct Harm
    {
        public float Amount;
        public Element Kind;
        public V3 At, Way;
        /// <summary>Who did it, 0 nobody.</summary>
        public int By;
        public AbilityDef Ability;
    }

    /// <summary>
    /// Whoever casts and whoever is hit: player, enemy, companion or a body at the other end of the line are the same thing for an ability.
    /// Whoever implements this only says where it is and does what it is told. Every decision is made by the rules.
    /// </summary>
    public interface IActor
    {
        /// <summary>Number that all machines agree on. Decides the order when nothing else does.</summary>
        int Key { get; }
        int Side { get; }
        bool Alive { get; }
        V3 Feet { get; }
        V3 Centre { get; }
        /// <summary>Direction of the view.</summary>
        V3 View { get; }
        float Height { get; }
        float Radius { get; }
        float Mass { get; }
        bool Grounded { get; }
        Stuff Stuff { get; }
        Can Can { get; }
        /// <summary>Factor on damage and healing it gives.</summary>
        float Power { get; }
        /// <summary>Share of damage its gear keeps off, 0..1.</summary>
        float Armour { get; }
        /// <summary>Strength of the state Open it is in, 0..1.</summary>
        float Open { get; }
        IReadOnlyList<BodySocket> Sockets { get; }

        float Pool(string id);
        void Pay(string id, float amount);
        /// <summary>Returns what really got through.</summary>
        float Hurt(in Harm h);
        void Mend(float amount);
        void Guard(float amount, float seconds);
        /// <summary>Change of speed in m/s, the mass has been taken into account.</summary>
        void Shove(V3 change);
        void Weigh(float share, float seconds);
        void Ail(Ailment a, float strength, float seconds);
        void Place(V3 feet);
    }

    // The next two have the shape of MatterAsk and MatterAnswer in Core/Matter/IMatter.cs, with the same order in the lists. That file is on the branch p1/matter.
    // Once both are together, whoever implements ICastWorld copies the fields across or these two go away.
    public enum MatterWork : byte { Break, Take, Gather, Put, Turn, Make, Unmake, Undo }

    public struct MatterCall
    {
        public MatterWork Do;
        public V3 At;
        public float Radius;
        public int Force;
        public byte Matter, Treat, Turns;
        public string Shape;
    }
    public struct MatterReply
    {
        /// <summary>0 when it was carried out, otherwise the number of the reason in MatterNo.</summary>
        public byte No;
        public int Cells, Held;
        public long Grams;
        /// <summary>Entry in the history of the realm, for the way back.</summary>
        public long Deed;
    }

    /// <summary>What the rules have to ask the world. On a server it is the arena, in the game the physics, in a test a list.</summary>
    public interface ICastWorld
    {
        IReadOnlyList<IActor> Actors { get; }
        bool Sight(V3 from, V3 to);
        /// <summary>Ground below a place, or the place itself when there is none.</summary>
        V3 Floor(V3 p);
        bool Room(V3 feet, float radius, float height);
        /// <summary>Strength of a family of abilities in this realm, 1 where the realm says nothing.</summary>
        float Law(string family);
        /// <summary>The bag, the rights and the way back belong to the matter of the realm. An ability only asks.</summary>
        MatterReply Matter(IActor by, in MatterCall c);
        void Spawn(string what, V3 p, V3 way, float radius, float amount, float seconds, IActor by);
    }
}
