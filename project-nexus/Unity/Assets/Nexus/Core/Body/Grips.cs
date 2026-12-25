using System;
using System.Collections.Generic;

namespace Nexus
{
    /// <summary>A point or direction in metres without the engine: x right, y up, z forward.</summary>
    [Serializable] public struct P3 { public float x, y, z; public P3(float x, float y, float z) { this.x = x; this.y = y; this.z = z; } }

    /// <summary>How a kind of weapon is held. The last ones have no weapon yet, their poses are ready for it.</summary>
    public enum HoldClass { Pistol, Smg, Rifle, Shotgun, Precision, Launcher, Blade, Twin, Hammer, Shield, Bow, Crossbow, Staff, Wand, Orb, Book, GreatBlade, GreatAxe, Spear, Dagger }
    /// <summary>What the second hand does: nothing, under a handguard, on an upright grip, around the firing hand, further along the same handle.</summary>
    public enum Support { None, Rail, Fore, Wrap, Handle }
    /// <summary>What has to be worked after a new magazine, and by which hand.</summary>
    public enum Cycle { None, Slide, SideBolt, TopCover, Pump }
    /// <summary>Where a weapon rides while it is not in the hand.</summary>
    public enum CarryAt { None, Thigh, Hip, BackR, BackL, Waist, Loin }

    /// <summary>Attachment points of one weapon model in its own space (z along the barrel or blade, y up, origin at the grip).
    /// They are written here and not read from the model, because the nodes of several models lie beside the visible part.</summary>
    [Serializable] public sealed class GripDef
    {
        public string Id; public HoldClass Class;
        /// <summary>Middle of the main grip, the direction of its thumb side, its radius, and how far the hand is turned around it and tipped along it (degrees).</summary>
        public P3 Grip = new P3(0, .006f, -.011f), Up = new P3(0, .965f, .262f); public float Radius = .018f, Turn = 14, Cant = 10, /* the left hand on a cover it opens, turned around the vertical */ Swing = 0; public P3 Trigger = new P3(0, .033f, .046f);
        /// <summary>Second hand: line it may slide on, radius, and the node that carries the line (the pump moves).</summary>
        public Support Support; public P3 From, To; public float Width = .023f, Rest = .5f; public string On;
        /// <summary>The part of the butt that sits in the shoulder pocket, a little below its middle. Shoulder is false for weapons held free in front of the body.</summary>
        public bool Shoulder = true; public P3 Butt, Sight;
        /// <summary>Outline of the part behind the grip, measured from the model: five cuts from the butt forward, each with its lower and its upper edge (x is half the width there).</summary>
        public P3[] Rear;
        /// <summary>Magazine: where the palm holds it (from its node), its radius, and the way out of the well.</summary>
        public P3 Hold = new P3(0, -.06f, .01f), Out = new P3(0, -1, .1f); public float Thick = .017f;
        public Cycle Cycle; public string Moving; public P3 Handle, Travel;
        public CarryAt Carry = CarryAt.BackR; public P3 Middle;
        /// <summary>Visible striking part of a melee weapon: from, to, and its thickness.</summary>
        public P3 EdgeA, EdgeB; public float Edge;
        /// <summary>What the weapon asks of whoever carries it: hands it is held with, a shoulder for the butt. A mount needs neither, only Middle and the end that acts.</summary>
        public int HandsWanted => Class == HoldClass.Twin || Support == Support.Handle && Grips.Heavy(Class) || Support == Support.Rail || Support == Support.Fore ? 2 : 1; public bool Strikes => EdgeB.z > 0;
    }

    /// <summary>A resting pose of a weapon in front of the chest. Offset of the butt from the shoulder pocket, or of the grip from the chest for weapons without a stock; angles: down, right, tilt (positive: top to the right, magazine well to the left hand).</summary>
    [Serializable] public sealed class StanceDef { public P3 At, Turn; public StanceDef() { } public StanceDef(P3 at, P3 turn) { At = at; Turn = turn; } }

    [Serializable] public sealed class HoldDef
    {
        public HoldClass Class; public string Aim = "aim", Ready = "ready"; public StanceDef Low, Run, Tuck, Load, LookA, LookB;
        /// <summary>In one hand, muzzle up beside the shoulder: behind a shield, or while the left hand is busy.</summary>
        public StanceDef Up = new StanceDef(new P3(.070f, -.360f, .100f), new P3(-72, -4, 0));
        /// <summary>Weapons without a stock: distance of the grip from the eye while aiming.</summary>
        public float Reach = .42f; /// <summary>The weapon swings with the arm while running.</summary>
        public bool Swings;
    }

    public static class Grips
    {
        static readonly Dictionary<string, GripDef> all = new Dictionary<string, GripDef>(); static readonly Dictionary<HoldClass, HoldDef> holds = new Dictionary<HoldClass, HoldDef>();
        public static IEnumerable<GripDef> All => all.Values; public static GripDef Get(string id) => id != null && all.TryGetValue(id, out var g) ? g : null;
        /// <summary>By model path, for enemies that name a model and not an item.</summary>
        public static GripDef Of(string model) => Get(model == null ? null : model.Substring(model.LastIndexOf('/')+1));
        public static HoldDef Hold(HoldClass c) => holds.TryGetValue(c, out var h) ? h : holds[HoldClass.Rifle];
        static P3 V(float x, float y, float z) => new P3(x, y, z); static StanceDef St(float x, float y, float z, float down, float right, float tilt) => new StanceDef(V(x, y, z), V(down, right, tilt));
        static void Add(GripDef g) => all[g.Id] = g; static void Add(HoldDef h) => holds[h.Class] = h;

        static Grips()
        {
            // ---- guns. The hand of every gun lies on the same moulded grip, so only the rest differs.
            Add(new GripDef { Id = "vesper", Class = HoldClass.Pistol, Turn = 18, Shoulder = false, Support = Support.Wrap, From = V(-.010f, -.010f, .010f), To = V(-.010f, -.010f, .010f), Width = .034f, Sight = V(0, .111f, -.044f), Hold = V(0, -.008f, 0), Out = V(0, -.96f, -.27f), Cycle = Cycle.Slide, Moving = "slide", Handle = V(0, .018f, -.030f), Travel = V(0, 0, -.045f), Carry = CarryAt.Thigh, Middle = V(0, .03f, .05f) });
            Add(new GripDef { Id = "lark", Class = HoldClass.Rifle, Support = Support.Rail, From = V(0, .088f, .205f), To = V(0, .086f, .335f), Width = .024f, Butt = V(0, .042f, -.326f), Sight = V(0, .166f, -.028f), Hold = V(0, -.072f, .016f), Out = V(0, -.98f, .17f), Cycle = Cycle.SideBolt, Moving = "bolt", Handle = V(.034f, 0, 0), Travel = V(0, 0, -.055f), Middle = V(0, .09f, .08f), Rear = new[] { V(.017f, .006f, -.319f), V(.017f, .149f, -.319f), V(.010f, .024f, -.250f), V(.018f, .135f, -.250f), V(.010f, .048f, -.182f), V(.019f, .109f, -.182f), V(.026f, .065f, -.113f), V(.017f, .121f, -.113f), V(.015f, -.072f, -.045f), V(.022f, .150f, -.045f) } });
            Add(new GripDef { Id = "sirocco", Class = HoldClass.Smg, Turn = 20, Support = Support.Fore, From = V(0, .046f, .168f), To = V(0, .010f, .182f), Width = .014f, Butt = V(0, .052f, -.276f), Sight = V(0, .142f, -.046f), Hold = V(0, -.092f, -.004f), Out = V(0, -1, -.03f), Cycle = Cycle.SideBolt, Moving = "bolt", Handle = V(.032f, 0, 0), Travel = V(0, 0, -.045f), Carry = CarryAt.Hip, Middle = V(0, .06f, .03f), Rear = new[] { V(.015f, .031f, -.274f), V(.015f, .114f, -.274f), V(.004f, .044f, -.216f), V(.004f, .111f, -.216f), V(.007f, .096f, -.159f), V(.007f, .112f, -.159f), V(.018f, .065f, -.102f), V(.018f, .111f, -.102f), V(.015f, -.070f, -.045f), V(.007f, .148f, -.045f) } });
            Add(new GripDef { Id = "gravel", Class = HoldClass.Shotgun, Turn = 17, Support = Support.Rail, On = "pump", From = V(0, .003f, -.050f), To = V(0, .003f, .050f), Width = .025f, Butt = V(0, .032f, -.363f), Sight = V(0, .164f, -.006f), Hold = V(0, 0, .010f), Thick = .033f, Out = V(0, -1, 0), Cycle = Cycle.Pump, Moving = "pump", Travel = V(0, 0, -.070f), Middle = V(0, .09f, .10f), Rear = new[] { V(.020f, -.007f, -.350f), V(.020f, .132f, -.350f), V(.020f, .032f, -.273f), V(.022f, .131f, -.273f), V(.022f, .061f, -.197f), V(.022f, .079f, -.197f), V(.020f, .065f, -.121f), V(.020f, .122f, -.121f), V(.016f, -.072f, -.045f), V(.031f, .146f, -.045f) } });
            Add(new GripDef { Id = "longshore", Class = HoldClass.Precision, Support = Support.Rail, From = V(0, .078f, .185f), To = V(0, .082f, .300f), Width = .023f, Butt = V(0, .046f, -.343f), Sight = V(0, .160f, -.030f), Hold = V(0, -.045f, .008f), Out = V(0, -.99f, .12f), Cycle = Cycle.SideBolt, Moving = "bolt", Handle = V(.046f, -.036f, -.022f), Travel = V(0, 0, -.060f), Middle = V(0, .09f, .16f), Rear = new[] { V(.017f, -.005f, -.339f), V(.017f, .144f, -.339f), V(.018f, .020f, -.265f), V(.001f, .140f, -.265f), V(.018f, .053f, -.192f), V(.017f, .143f, -.192f), V(.018f, .060f, -.118f), V(.017f, .118f, -.118f), V(.015f, -.074f, -.045f), V(.019f, .180f, -.045f) } });
            Add(new GripDef { Id = "helix", Class = HoldClass.Launcher, Turn = 20, Swing = 15, Support = Support.Fore, From = V(0, .080f, .218f), To = V(0, .060f, .212f), Width = .014f, Butt = V(0, .072f, -.236f), Sight = V(0, .200f, .090f), Hold = V(0, -.022f, .008f), Thick = .024f, Out = V(0, -1, .05f), Cycle = Cycle.TopCover, Moving = "bolt", Handle = V(0, .010f, 0), Travel = V(0, 0, -.050f), Carry = CarryAt.BackL, Middle = V(0, .11f, .12f), Rear = new[] { V(.024f, .040f, -.234f), V(.024f, .163f, -.234f), V(.044f, .069f, -.186f), V(.033f, .161f, -.186f), V(.047f, .059f, -.139f), V(.007f, .205f, -.139f), V(.039f, .057f, -.092f), V(.041f, .144f, -.092f), V(.016f, -.074f, -.045f), V(.014f, .186f, -.045f) } });
            Add(new GripDef { Id = "arclight", Class = HoldClass.Launcher, Support = Support.Rail, From = V(0, .075f, .245f), To = V(0, .072f, .360f), Width = .022f, Butt = V(0, .052f, -.326f), Sight = V(0, .216f, .040f), Hold = V(0, -.045f, .010f), Out = V(0, -1, .05f), Cycle = Cycle.TopCover, Moving = "bolt", Handle = V(0, .004f, 0), Travel = V(0, 0, -.050f), Carry = CarryAt.BackL, Middle = V(0, .10f, .16f), Rear = new[] { V(.020f, .003f, -.322f), V(.020f, .150f, -.322f), V(.020f, .045f, -.253f), V(.020f, .070f, -.253f), V(.034f, .055f, -.183f), V(.020f, .139f, -.183f), V(.031f, .045f, -.114f), V(.033f, .122f, -.114f), V(.016f, -.074f, -.045f), V(.013f, .175f, -.045f) } });
            Add(new GripDef { Id = "triad", Class = HoldClass.Rifle, Turn = 18, Support = Support.Fore, From = V(0, .058f, .176f), To = V(0, .034f, .188f), Width = .015f, Butt = V(0, .048f, -.338f), Sight = V(0, .171f, -.060f), Hold = V(0, -.066f, .012f), Out = V(0, -.98f, .15f), Cycle = Cycle.TopCover, Moving = "bolt", Handle = V(0, .010f, 0), Travel = V(0, 0, -.045f), Middle = V(0, .08f, .08f), Rear = new[] { V(.018f, .009f, -.335f), V(.018f, .147f, -.335f), V(.018f, .056f, -.262f), V(.018f, .066f, -.262f), V(.018f, .083f, -.190f), V(.018f, .119f, -.190f), V(.019f, .077f, -.117f), V(.022f, .126f, -.117f), V(.015f, -.074f, -.045f), V(.010f, .150f, -.045f) } });
            // ---- melee. z of the weapon follows the thumb side of the fist.
            Add(new GripDef { Id = "tideblade", Class = HoldClass.Blade, Shoulder = false, Grip = V(0, 0, -.026f), Up = V(0, 0, 1), Radius = .015f, Turn = 0, Cant = 22, Support = Support.Handle, From = V(0, 0, -.120f), To = V(0, 0, -.105f), Width = .015f, Carry = CarryAt.Waist, Middle = V(0, 0, .30f), EdgeA = V(0, .02f, .10f), EdgeB = V(0, .062f, 1.035f), Edge = .04f });
            Add(new GripDef { Id = "twinfangs", Class = HoldClass.Twin, Shoulder = false, Grip = V(0, 0, -.018f), Up = V(0, 0, 1), Radius = .016f, Turn = 0, Cant = 14, Carry = CarryAt.Loin, Middle = V(0, 0, .10f), EdgeA = V(0, .01f, .07f), EdgeB = V(0, .080f, .345f), Edge = .05f });
            Add(new GripDef { Id = "gavel", Class = HoldClass.Hammer, Shoulder = false, Grip = V(0, 0, .130f), Up = V(0, 0, 1), Radius = .018f, Turn = 180, Cant = 14, Support = Support.Handle, From = V(0, 0, -.145f), To = V(0, 0, .020f), Width = .018f, Carry = CarryAt.BackR, Middle = V(0, 0, .30f), EdgeA = V(0, -.10f, .80f), EdgeB = V(0, .20f, .80f), Edge = .14f });
            Add(new GripDef { Id = "tollgavel", Class = HoldClass.Hammer, Shoulder = false, Grip = V(0, 0, .130f), Up = V(0, 0, 1), Radius = .018f, Turn = 180, Cant = 14, Support = Support.Handle, From = V(0, 0, -.145f), To = V(0, 0, .020f), Width = .018f, Carry = CarryAt.BackR, Middle = V(0, 0, .30f), EdgeA = V(0, -.10f, .80f), EdgeB = V(0, .20f, .80f), Edge = .14f });
            Add(new GripDef { Id = "bulwark", Class = HoldClass.Shield, Shoulder = false, Grip = V(0, 0, 0), Up = V(-1, 0, 0), Radius = .010f, Turn = 0, Cant = 0, Carry = CarryAt.BackR, Middle = V(0, 0, .02f), EdgeA = V(-.40f, 0, .07f), EdgeB = V(.40f, 0, .07f), Edge = .40f });
            var evo = all["lark"]; Add(new GripDef { Id = "lark_evo", Class = evo.Class, Support = evo.Support, From = evo.From, To = evo.To, Width = evo.Width, Butt = evo.Butt, Sight = evo.Sight, Hold = evo.Hold, Out = evo.Out, Cycle = evo.Cycle, Moving = evo.Moving, Handle = evo.Handle, Travel = evo.Travel, Middle = evo.Middle, Rear = evo.Rear });

            // ---- how each kind rests in front of the body
            // at rest the butt stands a finger's width off the shoulder, or its lower corner sinks into the jacket
            var low = St(.0f, -.030f, .025f, 34, -20, 0); var run = St(-.020f, -.060f, .045f, 26, -50, -8); var tuck = St(-.02f, -.050f, .015f, 8, -52, -10); /* the butt lies in front of the breastbone and the barrel points a little outwards, so that the right arm passes beside the stock on its way to the bolt */ var load = St(-.070f, -.050f, .060f, -12, 12, 26); var a = St(-.04f, -.05f, .12f, -6, -30, -20); var b = St(-.06f, -.03f, .045f, -24, -10, 34);
            Add(new HoldDef { Class = HoldClass.Rifle, Low = low, Run = run, Tuck = tuck, Load = load, LookA = a, LookB = St(-.06f, -.03f, .045f, -24, -10, 29) });
            Add(new HoldDef { Class = HoldClass.Smg, Low = low, /* its magazine hangs where the left knee comes up */ Run = St(-.010f, -.045f, .040f, 12, -56, -8), Tuck = tuck, Load = load, LookA = a, LookB = b });
            Add(new HoldDef { Class = HoldClass.Shotgun, Low = low, Run = run, Tuck = St(-.02f, -.050f, .015f, 8, -58, -10), /* the left hand has to reach the pump */ Load = St(-.025f, -.015f, .045f, -12, -10, 26), LookA = a, LookB = St(-.06f, -.06f, .045f, -24, -6, 34) });
            Add(new HoldDef { Class = HoldClass.Precision, Low = St(0, -.03f, .025f, 30, -24, 0), Run = St(-.01f, -.06f, .040f, 14, -60, -8), Tuck = tuck, Load = load, LookA = a, LookB = b });
            Add(new HoldDef { Class = HoldClass.Launcher, Low = St(0, -.05f, .030f, 26, -22, 0), Run = St(-.01f, -.08f, .03f, 14, -56, -8), Tuck = tuck, Load = load, LookA = a, LookB = b });
            Add(new HoldDef { Class = HoldClass.Crossbow, Low = low, Run = run, Tuck = tuck, Load = load, LookA = a, LookB = b });
            Add(new HoldDef { Class = HoldClass.Pistol, Aim = "aim_pistol", Ready = "ready", Swings = true, Low = St(.045f, -.055f, .300f, 38, -10, 0), Run = St(.06f, -.02f, .24f, -20, -14, 0), Tuck = St(.05f, .02f, .22f, -30, -18, 0), Load = St(.055f, .030f, .330f, -22, -16, 22), LookA = St(.05f, .07f, .30f, -14, -66, -12), LookB = St(.05f, .06f, .29f, -20, 52, 18) });
            foreach (var c in new[] { HoldClass.Blade, HoldClass.Twin, HoldClass.Hammer, HoldClass.Shield, HoldClass.Bow, HoldClass.Staff, HoldClass.Wand, HoldClass.Orb, HoldClass.Book, HoldClass.GreatBlade, HoldClass.GreatAxe, HoldClass.Spear, HoldClass.Dagger })
                Add(new HoldDef { Class = c, Aim = Heavy(c) ? "heavy_ready" : "melee_ready", Ready = Heavy(c) ? "heavy_ready" : "melee_ready", Swings = true, Low = St(.18f, -.25f, .20f, -30, -20, 0), Run = St(.2f, -.25f, .1f, -10, -10, 0), Tuck = St(.15f, -.2f, .2f, -40, -30, 0), Load = St(.1f, -.1f, .3f, 0, 0, 0), LookA = St(.1f, 0, .3f, -40, -40, 0), LookB = St(.1f, 0, .3f, -40, 40, 0) });
        }

        /// <summary>Swung with both hands: these have their own set of strikes, heavy_&lt;name&gt;.</summary>
        public static bool Heavy(HoldClass c) => c == HoldClass.Hammer || c == HoldClass.GreatBlade || c == HoldClass.GreatAxe;

        static bool Any(string s, string[] starts) { foreach (var p in starts) if (s.StartsWith(p, StringComparison.Ordinal)) return true; return false; }
        static readonly string[] busy = { "climb", "ledge", "mantle", "wallrun", "board", "dance", "wave", "salute", "cheer", "talk", "sit", "drive", "surrender", "taken", "takedown", "lifted", "knockdown", "getup", "death", "throw", "boss_", "cast", "ultimate", "grapple", "burst", "volley", "deploy", "melee", "heavy_", "block", "swim" };
        static readonly string[] moves = { "hit", "reel", "roll", "land", "dash", "turn", "skid", "jump", "takeoff", "inspect", "air_roll" };
        /// <summary>Base clips: standing, walking, falling and hovering leave the arms to the weapon, whatever they are called. Only the named ones need the hands themselves.</summary>
        public static bool Rests(string clip) => clip == null || !Any(clip, busy) && !Stows(clip);
        /// <summary>One-shot clips that only need the left hand. The right one keeps the weapon.</summary>
        public static bool Points(string clip) => clip == "point" || clip == "shield_bash";
        /// <summary>One-shot clips that move the whole body while both hands stay on the weapon. An unknown clip leads the arms itself.</summary>
        public static bool Keeps(string clip)
        {
            if (clip != null && Any(clip, moves)) return true;
            switch (clip)
            {
                case null: case "aim": case "aim_pistol": case "ready": case "reload": case "fire_kick": case "fire_mode": case "fly_brake": case "suit_on": case "overdrive": return true;
                default: return Points(clip);
            }
        }
        static readonly string[] strikes = { "heavy_", "melee_", "fin_", "air_", "launch_up", "boss_stamp", "boss_sweep", "boss_lunge" };
        /// <summary>Clips in which the second hand is on the handle. In all others the arms belong to the body, and a hand looking for the handle would reach around the back.</summary>
        public static bool Both(string clip, bool heavy) => clip != null && (clip == "block" || clip == "block_hit" || clip == "fin_tide" || clip == "counter" || heavy && clip != "air_roll" && Any(clip, strikes));
        /// <summary>Clips so stretched out that a weapon belongs on the back.</summary>
        public static bool Stows(string clip) => clip != null && (clip.StartsWith("fly", StringComparison.Ordinal) && clip != "fly_brake" || clip == "dive" || clip == "climb" || clip == "ledge_up" || clip == "mantle");
    }
}
