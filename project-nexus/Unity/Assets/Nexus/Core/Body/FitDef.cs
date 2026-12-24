using System;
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
        /// <summary>The front of the trunk with everything on it, measured from the model: how far it stands out in front of the chest joint. Rows upwards every five centimetres from the joint, in each four values from the middle to the side.</summary>
        public float[] Front = juno;
        /// <summary>The same at any place, metres from the chest joint.</summary>
        public float FrontAt(float x, float y)
        {
            x = Math.Min(2.999f, Math.Abs(x)/.05f); y = Math.Max(0, Math.Min(4.999f, y/.05f)); int i = (int)x, k = (int)y; x -= i; y -= k; i += k*4;
            return (Front[i]*(1-x)+Front[i+1]*x)*(1-y)+(Front[i+4]*(1-x)+Front[i+5]*x)*y;
        }
        static readonly float[] juno = { .135f, .128f, .096f, 0, .128f, .124f, .117f, .017f, .122f, .121f, .114f, .057f, .121f, .117f, .096f, .067f, .121f, .115f, .086f, .067f, .116f, .114f, .081f, .051f };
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
            Plate("halcyon", .105f, .180f, .137f, .195f, .105f, .165f, .180f, .025f, .088f); Plate("basalt", .112f, .175f, .180f, .210f, .110f, .190f, .206f, .026f, .088f);
            Plate("trooper_a", .105f, .180f, .147f, .232f, .100f, .172f, .182f, .027f, .106f); Plate("trooper_b", .105f, .180f, .160f, .232f, .100f, .176f, .188f, .027f, .106f); Plate("trooper_c", .105f, .180f, .141f, .232f, .150f, .190f, .225f, .027f, .106f); Plate("cindermail", .105f, .180f, .163f, .320f, .155f, .190f, .245f, .027f, .100f);
            all["base_f1"].Front = new[] { .138f, .130f, .097f, 0, .131f, .126f, .103f, -.003f, .123f, .124f, .101f, .056f, .118f, .111f, .094f, .065f, .092f, .093f, .081f, .065f, .071f, .068f, .057f, .050f };
            all["base_f2"].Front = new[] { .142f, .136f, .105f, 0, .135f, .132f, .112f, .043f, .130f, .129f, .115f, .066f, .114f, .112f, .096f, .068f, .099f, .099f, .086f, .070f, .078f, .072f, .064f, .054f };
            all["base_m1"].Front = new[] { .165f, .153f, .131f, .056f, .161f, .159f, .138f, .065f, .150f, .153f, .131f, .083f, .142f, .137f, .111f, .081f, .111f, .108f, .097f, .081f, .094f, .083f, .063f, .062f };
            all["base_m2"].Front = new[] { .161f, .156f, .132f, .056f, .157f, .155f, .139f, .058f, .154f, .152f, .147f, .087f, .146f, .137f, .116f, .087f, .120f, .113f, .095f, .079f, .095f, .081f, .060f, .061f };
            all["halcyon"].Front = new[] { .162f, .159f, .134f, 0, .167f, .158f, .142f, .094f, .169f, .164f, .162f, .125f, .169f, .157f, .151f, .117f, .156f, .144f, .127f, .090f, .106f, .093f, .057f, .040f };
            all["basalt"].Front = new[] { .179f, .174f, .151f, .050f, .190f, .182f, .175f, .153f, .190f, .188f, .183f, .168f, .190f, .186f, .181f, .161f, .191f, .176f, .171f, .149f, .118f, .116f, .124f, .095f };
            all["trooper_a"].Front = new[] { .176f, .173f, .154f, .055f, .196f, .178f, .165f, .114f, .195f, .185f, .178f, .134f, .180f, .180f, .168f, .130f, .163f, .159f, .144f, .104f, .086f, .104f, .101f, .051f };
            all["trooper_b"].Front = new[] { .193f, .188f, .159f, .055f, .212f, .194f, .180f, .121f, .211f, .200f, .192f, .161f, .196f, .194f, .180f, .141f, .174f, .173f, .157f, .115f, .088f, .118f, .115f, .057f };
            all["trooper_c"].Front = new[] { .169f, .166f, .134f, 0, .183f, .164f, .148f, .098f, .183f, .170f, .165f, .126f, .172f, .171f, .157f, .118f, .158f, .153f, .137f, .104f, .072f, .107f, .099f, .052f };
            all["cindermail"].Front = new[] { .193f, .187f, .166f, .055f, .207f, .207f, .190f, .123f, .207f, .208f, .197f, .155f, .195f, .195f, .184f, .145f, .174f, .174f, .157f, .113f, .089f, .107f, .116f, .056f };
            // no butt sits in the cloth: at least at the surface
            foreach (var n in new[] { "juno", "base_f1", "base_f2", "base_m1", "base_m2" }) { var p = all[n].Pocket; p.z = Math.Max(p.z, all[n].FrontAt(p.x, p.y)+.002f); all[n].Pocket = p; }
            all["basalt"].Sleeve = .084f; all["halcyon"].Sleeve = .053f; all["trooper_a"].Sleeve = .058f; all["trooper_b"].Sleeve = .067f; all["trooper_c"].Sleeve = .057f; all["cindermail"].Sleeve = .066f; foreach (var n in new[] { "base_f1", "base_f2", "base_m1", "base_m2" }) all[n].Sleeve = .044f;
        }
    }
}
