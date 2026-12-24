using System.Collections.Generic;

namespace Nexus
{
    /// <summary>Measures of a body that weapons need: shoulder pocket, reach, room for holsters. Points are taken from the joint they hang on, in the rest pose.</summary>
    [System.Serializable] public sealed class FitDef
    {
        /// <summary>Where a butt rests, from the chest joint. The surface of clothes or armour is included.</summary>
        public P3 Pocket = new P3(.088f, .200f, .078f);
        /// <summary>Bare heads lean onto the stock, helmets see through their visor.</summary>
        public bool Bare = true; public float Cheek = 34;
        /// <summary>Thickness of the palm from the wrist line, and knuckles from the wrist. The fingers are measured from the joints.</summary>
        public float Palm = .023f, Knuckle = .088f;
        /// <summary>Half thickness of the forearm with everything on it. Keeps gauntlets out of the gun.</summary>
        public float Sleeve = .050f;
        /// <summary>How far the chest stands out in front of the chest joint, in the middle, with everything on it. A gun that is not aimed stays in front of it.</summary>
        public float Front = .122f;
        /// <summary>Surface of the back from the chest joint, of the lower back and belt from the hips, and half width of the thigh.</summary>
        public float Back = .175f, Loin = .100f, Belt = .165f, Thigh = .180f;
        /// <summary>Magazine pouch, from the hips.</summary>
        public P3 Pouch = new P3(-.170f, .015f, .060f);
        /// <summary>A body without hands carries its weapon at a mount: beside the body, from the ground, right side. The left one mirrors it.</summary>
        public bool Hands = true; public P3 Mount = new P3(.480f, 1.150f, .200f);
    }

    /// <summary>The bodies that differ from the default. Measured on the models in the rest pose, see Docs/OverhaulV2/WEAPON_GRIP_AUDIT.md.</summary>
    public static class Fits
    {
        static readonly Dictionary<string, FitDef> all = new Dictionary<string, FitDef>(); static readonly FitDef usual = new FitDef();
        /// <summary>Every measured body, for the matrix and for whoever decides what fits.</summary>
        public static IEnumerable<KeyValuePair<string, FitDef>> All => all;
        /// <summary>Never null. Takes an id or a model path.</summary>
        public static FitDef Of(string body) { if (body == null) return usual; int k = body.LastIndexOf('/'); if (k >= 0) body = body.Substring(k+1); if (body.EndsWith("_lo")) body = body.Substring(0, body.Length-3); return all.TryGetValue(body, out var f) ? f : usual; }
        static void Cloth(string id, float pocket, float back, float loin, float belt, float thigh, float palm = .023f, float knuckle = .088f) => all[id] = new FitDef { Pocket = new P3(.088f, .200f, pocket-.002f), Back = back, Loin = loin, Belt = belt, Thigh = thigh, Palm = palm, Knuckle = knuckle };
        static void Plate(string id, float x, float y, float z, float back, float loin, float belt, float thigh, float palm, float knuckle) => all[id] = new FitDef { Pocket = new P3(x, y, z), Back = back, Loin = loin, Belt = belt, Thigh = thigh, Palm = palm, Knuckle = knuckle, Bare = false, Pouch = new P3(-belt-.01f, .015f, .07f) };
        static Fits()
        {
            Cloth("juno", .080f, .175f, .100f, .165f, .178f); Cloth("base_f1", .081f, .192f, .105f, .175f, .222f); Cloth("base_f2", .086f, .090f, .110f, .175f, .226f); Cloth("base_m1", .101f, .130f, .100f, .130f, .172f, .025f, .100f); Cloth("base_m2", .098f, .112f, .100f, .165f, .218f, .026f, .106f);
            Plate("halcyon", .105f, .180f, .131f, .195f, .105f, .165f, .180f, .025f, .088f); Plate("basalt", .112f, .175f, .176f, .210f, .110f, .190f, .206f, .026f, .088f);
            Plate("trooper_a", .105f, .180f, .147f, .232f, .100f, .172f, .182f, .027f, .106f); Plate("trooper_b", .105f, .180f, .160f, .232f, .100f, .176f, .188f, .027f, .106f); Plate("trooper_c", .105f, .180f, .141f, .232f, .150f, .190f, .225f, .027f, .106f); Plate("cindermail", .105f, .180f, .163f, .320f, .155f, .190f, .245f, .027f, .100f);
            foreach (var (n, z) in new[] { ("base_f1", .122f), ("base_f2", .130f), ("base_m1", .150f), ("base_m2", .153f), ("halcyon", .169f), ("basalt", .192f), ("trooper_a", .188f), ("trooper_b", .204f), ("trooper_c", .178f), ("cindermail", .203f) }) all[n].Front = z;
            all["basalt"].Sleeve = .084f; all["halcyon"].Sleeve = .053f; all["trooper_a"].Sleeve = .058f; all["trooper_b"].Sleeve = .067f; all["trooper_c"].Sleeve = .057f; all["cindermail"].Sleeve = .066f; foreach (var n in new[] { "base_f1", "base_f2", "base_m1", "base_m2" }) all[n].Sleeve = .044f;
        }
    }
}
