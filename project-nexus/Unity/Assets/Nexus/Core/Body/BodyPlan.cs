using System.Collections.Generic;

namespace Nexus
{
    /// <summary>
    /// A body as data: who or what moves, not what it wears or can do. Every figure (hero form, enemy, player online, future transformation) points to one of these,
    /// so a new shape is a new entry and not a change of the movement, camera or weapon code. Lives in Core, because a server needs the same numbers.
    /// The parts have their own files, so that movement, camera, weapons and sound can be worked on side by side.
    /// </summary>
    public sealed class BodyPlan
    {
        /// <summary>Fixed for ever, stored in saves and network messages.</summary>
        public string Id;
        public string Name;
        /// <summary>Bone names and clips the body uses. "human" are the 28 joints of heroes.bytes. Other families bring their own bank.</summary>
        public string Skeleton = "human";
        /// <summary>Weight class for steps, landings, hits and ground reactions.</summary>
        public WeightClass Weight = WeightClass.Medium;
        /// <summary>Metres and kilograms. Height and Radius are the capsule.</summary>
        public float Height = 1.8f, Radius = .34f, Mass = 75;

        /// <summary>Speeds and forces: what the simulation does.</summary>
        public MoveDef Move = new MoveDef();
        /// <summary>Steps, posture and weight: what the animation shows.</summary>
        public GaitDef Gait = new GaitDef();
        public CameraDef Camera = new CameraDef();
        /// <summary>Where weapons rest on this body.</summary>
        public FitDef Fit = new FitDef();
        VoiceDef voice;
        /// <summary>Sound of the body, by its id unless an entry brings its own.</summary>
        public VoiceDef Voice { get => voice ??= Voices.Of(Id); set => voice = value; }
    }

    public enum WeightClass { Light, Medium, Heavy, Giant, Floating }

    /// <summary>All bodies. Get never returns null.</summary>
    public static partial class BodyPlans
    {
        static readonly Dictionary<string, BodyPlan> all = new Dictionary<string, BodyPlan>();
        public static IEnumerable<BodyPlan> All => all.Values;
        static BodyPlans() { People(); }

        static BodyPlan Add(BodyPlan b) { all[b.Id] = b; return b; }
        public static BodyPlan Get(string id) => id != null && all.TryGetValue(id, out var b) ? b : all["juno"];
        public static bool Has(string id) => id != null && all.ContainsKey(id);

        /// <summary>The body the hero has in a form: the armour decides, without a suit it is Juno.</summary>
        public static BodyPlan Of(bool armoured, string armour) => armoured ? Get(armour) : all["juno"];
    }
}
