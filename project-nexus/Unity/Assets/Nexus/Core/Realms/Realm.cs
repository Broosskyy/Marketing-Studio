using System.Collections.Generic;
using Nexus.Net;

namespace Nexus
{
    /// <summary>Where things fall to.</summary>
    public enum Pull : byte
    {
        /// <summary>One direction everywhere, Laws.Down.</summary>
        Even,
        /// <summary>Towards Laws.Centre, a small round world.</summary>
        Centre,
        /// <summary>Nowhere.</summary>
        None
    }

    /// <summary>
    /// The rules a realm changes. Defaults are the present city, so an empty entry changes nothing. Beings, abilities and matter read the law,
    /// they never ask in which realm they are.
    /// </summary>
    public sealed class Laws
    {
        // ---- gravity
        public Pull Pull = Pull.Even;
        /// <summary>1 is the city. Multiplies MoveDef.Gravity and the fall of matter.</summary>
        public float Gravity = 1;
        /// <summary>Unit vector in the realm.</summary>
        public V3 Down = new V3(0, -1, 0), Centre;

        // ---- time
        /// <summary>How fast the realm itself runs: day, growth, machines, falling matter. A being keeps its own time, so rests and effects do not get shorter by travelling.</summary>
        public float Time = 1;

        // ---- matter
        /// <summary>Matter can be broken and built at all.</summary>
        public bool Shapes;
        /// <summary>Parts without hold stay in the air.</summary>
        public bool Floats;
        /// <summary>Percent of the usual hardness.</summary>
        public int Hardness = 100;

        // ---- scale
        /// <summary>How large a being from the city is here: 1 as usual, .2 a hand high. Multiplies the body, never the metre.</summary>
        public float Scale = 1;

        // ---- abilities
        readonly Dictionary<string, float> power = new Dictionary<string, float>();
        /// <summary>A realm may colour abilities but not decide a fight: nothing is weaker or stronger than this.</summary>
        public const float Weakest = .85f, Strongest = 1.15f;
        /// <summary>Strength of an ability family here, 1 when the realm says nothing. Families are named by Core/Abilities.</summary>
        public float Power(string family) => family != null && power.TryGetValue(family, out float v) ? v : 1;
        public Laws With(string family, float strength) { power[family] = System.Math.Max(Weakest, System.Math.Min(Strongest, strength)); return this; }
        public IEnumerable<KeyValuePair<string, float>> Powers => power;

        /// <summary>Direction things fall at a place, zero length without gravity.</summary>
        public V3 DownAt(V3 p) => Pull == Pull.None ? default : Pull == Pull.Even ? Down.Unit : (Centre-p).Unit;
        /// <summary>Seconds for a fall over some metres, in the time of the being that watches.</summary>
        public float FallTime(float metres)
        {
            float g = 9.81f*Gravity*Time*Time;
            return Pull == Pull.None || g <= .001f ? 0 : System.MathF.Sqrt(2*metres/g);
        }
    }

    /// <summary>Who is in it with whom.</summary>
    public enum Share : byte { Everyone, Group, Own }

    /// <summary>A world with its own laws.</summary>
    public sealed class Realm
    {
        /// <summary>Fixed for ever, stored in saves and network messages.</summary>
        public string Id;
        public byte Net;
        public string Name;
        public Laws Laws = new Laws();
        public Share Share = Share.Everyone;
        /// <summary>Place a being comes to when nothing else is known, metres in the realm.</summary>
        public V3 Entry;
        public float EntryYaw;
        /// <summary>Radius around the origin that belongs to the realm. Outside it the realm brings a being back.</summary>
        public float Size = 1000;
        /// <summary>Largest height of a being in metres that still finds room, 0 without a limit.</summary>
        public float Tallest;
        /// <summary>Id of the ground generator, null where the matter is fixed.</summary>
        public string Ground;
        /// <summary>
        /// Ground nature made and everybody shares: what one digs there belongs to one everywhere. False for own, made and changed worlds, whose
        /// owner decides what lies in them. There only so much leaves as was brought in, and a little more, see Exports.
        /// </summary>
        public bool Export;
        /// <summary>Kilograms of the realm's own matter a being may take out per week, all kinds together.</summary>
        public int Weekly = 5000;
    }

    /// <summary>A way between two realms. Going back is a passage of its own, so one-way and changing ways are the same thing.</summary>
    public sealed class Passage
    {
        public string Id, From, To;
        /// <summary>Where it begins and ends, metres in the realm on each side.</summary>
        public V3 At, Exit;
        public float ExitYaw, Reach = 3;
        /// <summary>Flag of the profile that opens it, null when it is always open.</summary>
        public string Needs;
        /// <summary>Seconds after a hit during which it stays shut, so that nobody leaves a fight that way.</summary>
        public float Calm = 5;
    }
}
