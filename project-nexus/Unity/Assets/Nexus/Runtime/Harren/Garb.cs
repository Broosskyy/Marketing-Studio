using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Clothes and armour of Harrenmark, made while the game runs and hung on the bones of the people that exist already. Shapes are drawn in the space of the
    /// standing figure (feet at 0, arms a little away from the body), so one cut fits everybody. Has to be put on before the figure moves for the first time.
    /// </summary>
    public static class Garb
    {
        // ---- cloth of the country: dyed wool, linen, felt
        static Material Wool(string name, string hex) => PilotMats.Of("hm_wool_"+name, hex, "fabric", .28f, 0, .12f);
        public static Material Cloth(int i)
        {
            switch (Mathf.Abs(i)%8)
            {
                case 0: return Wool("madder", "#8C3A2E"); case 1: return Wool("woad", "#35506E"); case 2: return Wool("weld", "#B08A3C"); case 3: return Wool("moss", "#4F5E3C");
                case 4: return Wool("walnut", "#5B4231"); case 5: return Wool("plum", "#5E3A52"); case 6: return Wool("ash", "#6F6B64"); default: return Wool("linen", "#CFC2A4");
            }
        }
        public static Material Leather => PilotMats.Of("hm_leather", "#5A3B26", "leather", .5f, 0, .34f, "#8A6444", .5f);
        public static Material Felt => PilotMats.Of("hm_felt", "#4A4038", "fabric", .2f, 0, .08f);
        public static Material Straw => PilotMats.Of("hm_straw", "#C2A25A", "weave", .2f, 0, .16f);
        public static Material Iron => PilotMats.Of("hm_iron", "#7C8287", "brushed", .45f, 1, .56f, "#C3C8CA", 1);
        public static Material Brass => PilotMats.Of("hm_brass", "#B58A3E", "brushed", .4f, 1, .6f, "#EBCB86", 1);
        /// <summary>Old steel of the king's guard: dark, with bright edges.</summary>
        public static Material Old => PilotMats.Of("hm_oldsteel", "#4B5258", "brushed", .5f, 1, .5f, "#B9C0C2", 1);
        public static Material Lining => PilotMats.Of("hm_lining", "#1A1613", null, 1, 0, .1f);

        /// <summary>Hang a finished shape on a bone. The shape is given in the space of the standing figure.</summary>
        public static Transform Hang(NxModel m, string bone, string name, Forge f, params Material[] mats)
        {
            var b = m.Bone(bone);
            if (!b) { f.Clear(); return null; }
            var t = f.Make(name, b, mats); f.Clear(); Fit(t);
            t.localPosition = -m.transform.InverseTransformPoint(b.position);
            t.gameObject.layer = b.gameObject.layer;
            return t;
        }
        /// <summary>One material per part of the mesh: with more of them Unity draws the last part again on top.</summary>
        public static Transform Fit(Transform t)
        {
            var r = t.GetComponent<MeshRenderer>(); int n = t.GetComponent<MeshFilter>().sharedMesh.subMeshCount; var m = r.sharedMaterials;
            if (m.Length > n) { System.Array.Resize(ref m, n); r.sharedMaterials = m; }
            return t;
        }
        /// <summary>A pipe along a line of points that is seen from outside.</summary>
        public static void Pipe(Forge f, Vector3[] path, System.Func<float, float> radius, int around, int along, System.Func<float, float, float> dent = null)
        {
            Vector3 P(float s) { s = Mathf.Clamp01(s)*(path.Length-1); int i = Mathf.Min(path.Length-2, (int)s); float k = s-i; Vector3 a = path[Mathf.Max(0, i-1)], b = path[i], d = path[i+1], g = path[Mathf.Min(path.Length-1, i+2)]; return .5f*(2*b+(d-a)*k+(2*a-5*b+4*d-g)*k*k+(3*b-a-3*d+g)*k*k*k); }
            Vector3 up = Mathf.Abs((path[path.Length-1]-path[0]).normalized.y) > .75f ? Vector3.forward : Vector3.up;
            f.Skin((a, b) => { Vector3 d = (P(Mathf.Min(1, b+.01f))-P(Mathf.Max(0, b-.01f))).normalized, x = Vector3.Cross(up, d).normalized, y = Vector3.Cross(d, x); float w = -a*Mathf.PI*2, q = radius(b)+(dent?.Invoke(a, b) ?? 0); return P(b)+(x*Mathf.Cos(w)+y*Mathf.Sin(w))*q; }, around, along, null, true);
        }
        static Vector3 Rim(float a, float rx, float rz, float y, float z = 0) { float w = a*Mathf.PI*2; return new Vector3(Mathf.Sin(w)*rx, y, Mathf.Cos(w)*rz+z); }

        // ---- cloth
        /// <summary>A cape from the shoulders. Length 1 ends at the ankles.</summary>
        public static void Cape(NxModel m, Material cloth, float length = .8f)
        {
            var f = new Forge(); float low = Mathf.Lerp(1.05f, .12f, length);
            f.Skin((a, b) =>
            {
                // From shoulder to shoulder around the back, falling into folds that grow towards the hem.
                float w = Mathf.Lerp(-1.95f, 1.95f, a), k = Mathf.Pow(b, .8f), fold = Mathf.Sin(a*31)*.022f*k+Mathf.Sin(a*13+1)*.018f*k, rx = Mathf.Lerp(.20f, .30f, k)+fold, rz = Mathf.Lerp(.115f, .27f, k)+fold;
                float y = Mathf.Lerp(1.475f-.035f*Mathf.Abs(Mathf.Sin(w)), low+.02f*Mathf.Sin(a*31), b);
                return new Vector3(Mathf.Sin(w)*rx, y, -Mathf.Cos(w)*rz-.02f);
            }, 34, 14, (a, b) => .55f+.45f*b, true);
            f.Slot = 1; foreach (int s in new[] { -1, 1 }) f.At(new Vector3(.085f*s, 1.445f, .105f), Quaternion.Euler(90, 0, 0)).Turn(b => new Vector2(.024f*Mathf.Cos(b*Mathf.PI*.5f), .012f*b), 10, 4);
            f.At(new Vector3(0, 1.44f, .115f)).Solid(Forge.Block(new Vector3(.075f, .006f, .006f)), .002f);
            var t = Hang(m, "chest", "cape", f, cloth, Brass); if (t) Sway.On(t, new Vector3(0, 1.45f, -.06f), 26, 1);
        }
        /// <summary>A gown or a long skirt from the belt down.</summary>
        public static void Robe(NxModel m, Material cloth, float length = .85f, bool sleeves = true)
        {
            var f = new Forge(); float low = Mathf.Lerp(.95f, .06f, length);
            f.Skin((a, b) => { float k = Mathf.Pow(b, .7f), fold = (Mathf.Sin(a*56.5f)*.016f+Mathf.Sin(a*25.1f)*.014f)*k; return Rim(a, Mathf.Lerp(.196f, .36f, k)+fold, Mathf.Lerp(.168f, .40f, Mathf.Pow(b, .55f))+fold, Mathf.Lerp(1.045f, low, b), .006f); }, 44, 12, (a, b) => .8f, true);
            var t = Hang(m, "hips", "robe", f, cloth); if (t) Sway.On(t, new Vector3(0, 1.02f, 0), 9, .5f);
            f.Skin((a, b) => { float w = a*Mathf.PI*2, chest = Mathf.Sin(Mathf.Clamp01(b*1.05f)*Mathf.PI); return Rim(a, Mathf.Lerp(.196f, .125f, Mathf.Pow(b, 6))+.040f*chest, Mathf.Lerp(.166f, .095f, Mathf.Pow(b, 4))+.022f*chest+(Mathf.Cos(w) > 0 ? .012f*chest : 0), Mathf.Lerp(1.02f, 1.505f, b), .008f); }, 26, 9, null, true);
            Hang(m, "chest", "bodice", f, cloth);
            if (!sleeves) return;
            foreach (int s in new[] { -1, 1 })
            {
                string side = s > 0 ? "_r" : "_l"; Vector3 A = new Vector3(.168f*s, 1.438f, -.012f), B = new Vector3(.336f*s, 1.214f, -.022f), C = new Vector3(.47f*s, 1.035f, 0);
                Pipe(f, new[] { A+(A-B)*.12f, Vector3.Lerp(A, B, .5f), B+(B-A)*.05f }, k => Mathf.Lerp(.098f, .076f, k), 14, 6); Hang(m, "arm"+side, "sleeve", f, cloth);
                Pipe(f, new[] { B+(B-C)*.12f, Vector3.Lerp(B, C, .5f), C }, k => Mathf.Lerp(.074f, .098f, k*k), 14, 8, (a, k) => .006f*Mathf.Sin(a*25)); Hang(m, "fore"+side, "cuff", f, cloth);
            }
        }
        /// <summary>Two panels of cloth, front and back, with a band of colour. The guard wears it over everything.</summary>
        public static void Tabard(NxModel m, Material cloth, Material band)
        {
            var f = new Forge();
            foreach (int s in new[] { 1, -1 })
            {
                int q = s; f.Slot = 0; f.Skin((a, b) => { float x = (a-.5f)*Mathf.Lerp(.27f, .33f, b), y = Mathf.Lerp(1.45f, 1.0f, b), belly = Mathf.Sin(Mathf.Clamp01(b*.9f+.12f)*Mathf.PI); return new Vector3(x, y, q*(.122f+.074f*belly-.12f*Mathf.Abs(x))+.004f); }, 10, 8, null, true);
                f.Slot = 1; f.Skin((a, b) => { float x = (a-.5f)*.085f, y = Mathf.Lerp(1.41f, 1.05f, b), belly = Mathf.Sin(Mathf.Clamp01((1.45f-y)/.45f*.9f+.12f)*Mathf.PI); return new Vector3(x, y, q*(.130f+.074f*belly)+.004f); }, 3, 7, null, true);
            }
            Hang(m, "chest", "tabard", f, cloth, band);
            foreach (int s in new[] { 1, -1 }) { int q = s; f.Skin((a, b) => { float x = (a-.5f)*Mathf.Lerp(.31f, .40f, b); return new Vector3(x, Mathf.Lerp(1.02f, .58f, b), q*Mathf.Lerp(.190f, .285f, b)+.012f*Mathf.Sin(a*19)*b+.004f); }, 12, 6, null, true); }
            var t = Hang(m, "hips", "tabard_low", f, cloth); if (t) Sway.On(t, new Vector3(0, 1.0f, 0), 12, .7f);
            Belt(m);
        }
        public static void Apron(NxModel m, Material cloth)
        {
            var f = new Forge(); f.Skin((a, b) => { float x = (a-.5f)*Mathf.Lerp(.32f, .42f, b), w = x/.24f; return new Vector3(x, Mathf.Lerp(1.05f, .45f, b), Mathf.Lerp(.198f, .315f, b)-.050f*w*w+.008f*Mathf.Sin(a*17)*b); }, 12, 7, null, true);
            var t = Hang(m, "hips", "apron", f, cloth); if (t) Sway.On(t, new Vector3(0, 1.03f, .1f), 10, .6f);
            f.Skin((a, b) => { float x = (a-.5f)*.24f; return new Vector3(x, Mathf.Lerp(1.36f, 1.03f, b), .176f+.026f*Mathf.Sin(b*2.6f)-.9f*x*x); }, 8, 5, null, true); Hang(m, "chest", "bib", f, cloth); Belt(m);
        }
        public static void Belt(NxModel m, bool pouch = true)
        {
            var f = new Forge(); f.Skin((a, b) => Rim(a, .212f, .188f, Mathf.Lerp(1.045f, .995f, b), .008f), 26, 1, null, true); f.Slot = 1; f.At(new Vector3(0, 1.02f, .200f)).Solid(Forge.Block(new Vector3(.026f, .028f, .008f)), .005f);
            f.Slot = 0; if (pouch) { f.At(new Vector3(.196f, .955f, .075f), Quaternion.Euler(0, 62, 0)).Solid(Forge.Block(new Vector3(.055f, .055f, .028f)), .018f); f.At(new Vector3(.201f, .985f, .082f), Quaternion.Euler(12, 62, 0)).Solid(Forge.Block(new Vector3(.058f, .022f, .032f)), .010f); }
            Hang(m, "hips", "belt", f, Leather, Brass);
        }
        /// <summary>The bag of a courier: a strap over the shoulder and leather at the hip.</summary>
        public static void Bag(NxModel m)
        {
            var f = new Forge(); f.Skin((a, b) => { float w = a*Mathf.PI*2; Vector3 p = new Vector3(Mathf.Sin(w)*.20f, 1.24f+Mathf.Sin(w)*-.22f, Mathf.Cos(w)*.165f-.01f); return p+new Vector3(.7f, .7f, 0)*(b-.5f)*.05f; }, 30, 1, null, true); Hang(m, "chest", "strap", f, Leather);
            f.At(new Vector3(-.225f, .92f, .02f), Quaternion.Euler(0, 90, 4)).Solid(Forge.Block(new Vector3(.15f, .12f, .05f)), .02f); f.At(new Vector3(-.255f, .97f, .02f), Quaternion.Euler(0, 90, 10)).Solid(Forge.Block(new Vector3(.155f, .075f, .03f)), .014f); f.Slot = 1; f.At(new Vector3(-.29f, .925f, .02f)).Solid(Forge.Block(new Vector3(.006f, .02f, .022f)), .004f); Hang(m, "hips", "bag", f, Leather, Brass);
        }
        /// <summary>Hood with a collar over the shoulders. It hides the hair of the figure.</summary>
        public static void Hood(NxModel m, Material cloth, bool up = true)
        {
            Shave(m, up); var f = new Forge();
            if (up)
            {
                f.Skin((a, b) =>
                {
                    // Around the face from ear to ear, over the head and down the neck.
                    float w = Mathf.Lerp(-2.25f, 2.25f, a), up_ = Mathf.Lerp(-.36f, 1, b), r = Mathf.Sqrt(Mathf.Max(0, 1-up_*up_)); float tip = Mathf.Max(0, up_)*.05f;
                    return new Vector3(Mathf.Sin(w)*r*.128f*(up_ < 0 ? 1+up_*.25f : 1), 1.638f+up_*.150f, -Mathf.Cos(w)*r*.158f-.004f-tip);
                }, 26, 12, (a, b) => .75f, true);
                Hang(m, "head", "hood", f, cloth, Lining);
            }
            else { f.Skin((a, b) => { float w = a*Mathf.PI*2, back = Mathf.Max(0, -Mathf.Cos(w)); return Rim(a, Mathf.Lerp(.085f, .125f, Mathf.Sin(b*Mathf.PI))+.02f*back, Mathf.Lerp(.085f, .115f, Mathf.Sin(b*Mathf.PI))+.045f*back, 1.47f+.075f*b-.05f*back*b, -.02f); }, 22, 6, null, true); Hang(m, "neck", "hood_down", f, cloth); }
            f.Skin((a, b) => { float w = a*Mathf.PI*2, side = Mathf.Abs(Mathf.Sin(w)), jag = b > .9f ? .018f*Mathf.Sin(a*88) : 0; return Rim(a, Mathf.Lerp(.086f, .285f, Mathf.Pow(b, .8f)), Mathf.Lerp(.090f, .192f, Mathf.Pow(b, .75f)), Mathf.Lerp(1.535f, 1.345f, b)+side*.055f*b+jag, .002f); }, 40, 7, null, true);
            Hang(m, "chest", "collar", f, cloth);
        }
        static void Shave(NxModel m, bool all) { if (all) foreach (var n in m.nodes) if (n && n.name.StartsWith("hair")) n.gameObject.SetActive(false); }
        /// <summary>0 broad felt hat, 1 straw hat, 2 flat cap, 3 pointed hat of a scholar.</summary>
        public static void Hat(NxModel m, int kind, Material band = null)
        {
            var f = new Forge(); Vector3 c = new Vector3(0, kind == 2 ? 1.675f : 1.672f, -.006f); float brim = kind == 0 ? .235f : kind == 1 ? .27f : kind == 3 ? .22f : .135f;
            f.At(c, Quaternion.Euler(-5, 0, 0)).Skin((a, b) =>
            {
                float w = a*Mathf.PI*2;
                if (kind == 2) { float r2 = b < .3f ? Mathf.Lerp(.108f, .160f, b/.3f) : .160f*Mathf.Cos((b-.3f)/.7f*Mathf.PI*.5f); return new Vector3(Mathf.Sin(w)*r2, (b < .3f ? b*.20f : .060f+.050f*Mathf.Sin((b-.3f)/.7f*Mathf.PI*.5f)), Mathf.Cos(w)*r2*1.1f-.015f*b); }
                float crown = kind == 3 ? .30f : .105f;
                if (b < .42f) { float k = b/.42f, r = Mathf.Lerp(brim, .104f, k); return new Vector3(Mathf.Sin(w)*r, (1-k)*(kind == 1 ? -.012f : -.03f+.028f*Mathf.Sin(w*2+1)), Mathf.Cos(w)*r*1.1f); }
                float q = (b-.42f)/.58f, rr = kind == 3 ? .104f*(1-q)+.004f : q < .55f ? Mathf.Lerp(.104f, .092f, q/.55f) : .092f*Mathf.Cos((q-.55f)/.45f*Mathf.PI*.5f);
                float yy = kind == 3 ? crown*q : q < .55f ? crown*q/.55f*.85f : crown*(.85f+.15f*Mathf.Sin((q-.55f)/.45f*Mathf.PI*.5f)); return new Vector3(Mathf.Sin(w)*rr+(kind == 3 ? .02f*q*q : 0), yy, Mathf.Cos(w)*rr*1.1f-(kind == 3 ? .07f*q*q : 0));
            }, 28, 18, null, true);
            if (kind != 2) { f.Slot = 1; f.At(c, Quaternion.Euler(-5, 0, 0)).Skin((a, b) => { float w = a*Mathf.PI*2; return new Vector3(Mathf.Sin(w)*.1065f, .004f+.026f*b, Mathf.Cos(w)*.1165f); }, 24, 1, null, true); }
            Hang(m, "head", "hat", f, kind == 1 ? Straw : kind == 2 ? band ?? Felt : Felt, band ?? Leather);
        }
        /// <summary>Iron hat of the town guard.</summary>
        public static void Kettle(NxModel m)
        {
            Shave(m, true); var f = new Forge(); f.At(new Vector3(0, 1.655f, -.004f)).Skin((a, b) => { float w = a*Mathf.PI*2; if (b < .35f) { float k = b/.35f, r = Mathf.Lerp(.205f, .118f, k); return new Vector3(Mathf.Sin(w)*r, Mathf.Lerp(-.030f, .012f, k), Mathf.Cos(w)*r*1.12f); } float q = (b-.35f)/.65f*Mathf.PI*.5f; return new Vector3(Mathf.Sin(w)*.118f*Mathf.Cos(q), .012f+.125f*Mathf.Sin(q), Mathf.Cos(w)*.132f*Mathf.Cos(q)); }, 28, 14, null, true);
            Hang(m, "head", "kettle", f, Iron);
        }

        // ---- armour
        /// <summary>One piece of a suit of armour with the bone that carries it.</summary>
        public sealed class Piece { public Transform T; public Transform Bone; public Vector3 P; public Quaternion Q; public Renderer R; }
        /// <summary>
        /// A complete suit with nobody inside: helmet, breast and back, shoulders, arms, hands, skirt, legs and shoes. Through the slit and the gaps one sees that it is hollow
        /// and that something glows. Returned piece by piece, so that it can fall apart and put itself together again.
        /// </summary>
        public static List<Piece> Armour(NxModel m, Material steel, Material trim, Material glow, bool crest)
        {
            var l = new List<Piece>(); var f = new Forge(); Material[] mats = { steel, trim, Lining, glow };
            void Add(string bone, string name)
            {
                var b = m.Bone(bone); if (!b) { f.Clear(); return; }
                var t = Hang(m, bone, name, f, mats); l.Add(new Piece { T = t, Bone = b, P = t.localPosition, Q = t.localRotation, R = t.GetComponent<Renderer>() });
            }
            // Helmet: a tall shell with a slit, the light sits inside.
            f.At(new Vector3(0, 1.655f, .004f)).Skin((a, b) => { float w = a*Mathf.PI*2, front = Mathf.Max(0, Mathf.Cos(w)), y = Mathf.Lerp(-.155f, .165f, b), r = b < .62f ? Mathf.Lerp(.112f, .128f, b/.62f) : .128f*Mathf.Sqrt(Mathf.Max(0, 1-Mathf.Pow((b-.62f)/.38f, 2.2f))); return new Vector3(Mathf.Sin(w)*r, y, Mathf.Cos(w)*r*1.14f+front*front*front*.030f*(b < .7f ? 1 : 0)); }, 30, 14, null, true);
            f.Slot = 3; f.At(new Vector3(0, 1.672f, .163f)).Solid(Forge.Block(new Vector3(.072f, .009f, .012f)), .003f); f.At(new Vector3(0, 1.622f, .172f)).Solid(Forge.Block(new Vector3(.006f, .034f, .008f)), .002f);
            f.Slot = 1; f.At(new Vector3(0, 1.735f, 0)).Skin((a, b) => { float w = a*Mathf.PI*2; return new Vector3(Mathf.Sin(w)*.131f, .018f*b, Mathf.Cos(w)*.150f); }, 26, 1, null, true); if (crest) f.At(new Vector3(0, 1.83f, -.02f)).Skin((a, b) => new Vector3((a-.5f)*.02f, .075f*Mathf.Sin(b*Mathf.PI)+.012f, Mathf.Lerp(.12f, -.17f, b)), 2, 12, null, true);
            f.Slot = 0; Add("head", "helmet");
            // Breast and back with a ridge, open at the neck and the arms.
            f.Slot = 0; f.M = Matrix4x4.identity; f.Skin((a, b) => { float w = a*Mathf.PI*2, front = Mathf.Max(0, Mathf.Cos(w)), belly = Mathf.Sin(Mathf.Clamp01(b)*Mathf.PI); return Rim(a, Mathf.Lerp(.172f, .135f, Mathf.Pow(b, 3))+.045f*belly, Mathf.Lerp(.138f, .10f, Mathf.Pow(b, 3))+.052f*belly+front*front*front*front*.034f*belly, Mathf.Lerp(1.075f, 1.47f, b), -.01f); }, 34, 11, null, true);
            f.Slot = 1; f.Skin((a, b) => Rim(a, .140f, .106f, Mathf.Lerp(1.455f, 1.485f, b), -.01f), 26, 1, null, true); f.Slot = 3; f.Skin((a, b) => Rim(a, .118f, .088f, Mathf.Lerp(1.462f, 1.476f, b), -.01f), 22, 1, null, true); Add("chest", "breast");
            f.Slot = 0; for (int k = 0; k < 3; k++) { int q = k; f.Skin((a, b) => Rim(a, .186f+.022f*q+.016f*b, .152f+.022f*q+.018f*b, 1.08f-.072f*q-.092f*b), 30, 2, null, true); } Add("hips", "skirt");
            foreach (int s in new[] { 1, -1 })
            {
                string e = s > 0 ? "_r" : "_l"; Vector3 A = new Vector3(.168f*s, 1.438f, -.012f), B = new Vector3(.336f*s, 1.214f, -.022f), C = new Vector3(.486f*s, 1.014f, .004f), H = new Vector3(.545f*s, .93f, .018f);
                f.Slot = 0; f.M = Matrix4x4.identity; for (int k = 0; k < 3; k++) { Vector3 o = A+new Vector3(.012f*s, .030f, 0)+(B-A)*.17f*k; float r = .098f-.010f*k; f.At(o, Quaternion.LookRotation(Vector3.forward, (A-B).normalized)).Skin((a, b) => { float w = a*Mathf.PI*2, v = b*1.35f; return new Vector3(Mathf.Sin(w)*Mathf.Sin(v+.12f)*r, Mathf.Cos(v)*r*.72f, Mathf.Cos(w)*Mathf.Sin(v+.12f)*r*1.1f); }, 20, 5, null, true); }
                f.M = Matrix4x4.identity; Pipe(f, new[] { Vector3.Lerp(A, B, .25f), Vector3.Lerp(A, B, .6f), Vector3.Lerp(A, B, .92f) }, k => .058f-.004f*k, 14, 5); Add("arm"+e, "shoulder");
                f.Slot = 1; f.At(B).Skin((a, b) => { float w = a*Mathf.PI*2, v = (b-.5f)*2.4f; return new Vector3(Mathf.Sin(w)*Mathf.Cos(v)*.062f, Mathf.Sin(v)*.062f, Mathf.Cos(w)*Mathf.Cos(v)*.066f-.008f); }, 14, 7, inside: Vector3.zero); f.Slot = 0; f.M = Matrix4x4.identity; Pipe(f, new[] { Vector3.Lerp(B, C, .14f), Vector3.Lerp(B, C, .5f), Vector3.Lerp(B, C, .98f) }, k => Mathf.Lerp(.057f, .066f, k*k), 14, 6); Add("fore"+e, "bracer");
                f.Slot = 0; f.At(Vector3.Lerp(C, H, .5f), Quaternion.LookRotation(Vector3.forward, (C-H).normalized)).Solid(Forge.Block(new Vector3(.036f, .066f, .050f)), .018f); f.At(H+(H-C)*.35f, Quaternion.LookRotation(Vector3.forward, (C-H).normalized)).Solid(Forge.Block(new Vector3(.030f, .038f, .044f)), .014f); Add("hand"+e, "gauntlet");
                Vector3 T = new Vector3(.092f*s, .945f, 0), K = new Vector3(.104f*s, .515f, .012f), F = new Vector3(.11f*s, .085f, -.022f);
                f.M = Matrix4x4.identity; Pipe(f, new[] { Vector3.Lerp(T, K, .12f), Vector3.Lerp(T, K, .5f), Vector3.Lerp(T, K, .94f) }, k => Mathf.Lerp(.096f, .070f, k), 16, 6); Add("thigh"+e, "cuisse");
                f.Slot = 1; f.At(K+Vector3.forward*.018f).Skin((a, b) => { float w = a*Mathf.PI*2, v = (b-.5f)*2.5f; return new Vector3(Mathf.Sin(w)*Mathf.Cos(v)*.074f, Mathf.Sin(v)*.074f, Mathf.Cos(w)*Mathf.Cos(v)*.078f); }, 14, 7, inside: Vector3.zero); f.Slot = 0; f.M = Matrix4x4.identity; Pipe(f, new[] { Vector3.Lerp(K, F, .1f), Vector3.Lerp(K, F, .4f)+Vector3.back*.008f, Vector3.Lerp(K, F, 1.0f) }, k => k < .4f ? Mathf.Lerp(.066f, .074f, k/.4f) : Mathf.Lerp(.074f, .056f, (k-.4f)/.6f), 16, 8); Add("shin"+e, "greave");
                for (int k = 0; k < 3; k++) f.At(new Vector3(.114f*s, .052f-.008f*k, -.03f+.075f*k), Quaternion.Euler(8*k, 3*s, 0)).Solid(Forge.Block(new Vector3(.050f-.003f*k, .046f-.008f*k, .052f)), .016f); Add("foot"+e, "shoe");
            }
            return l;
        }
        /// <summary>A sword, a pole axe, a mace, a round shield, a kite shield: made for the right hand, blade up along y, grip at 0.</summary>
        public static Transform Arm(string kind, Transform hand, bool old)
        {
            var f = new Forge(); Material steel = old ? Old : Iron, wood = PilotMats.Of("hm_wood", "#6A4A30", "wood", .6f, 0, .22f, "#94704B", .5f), paint = PilotMats.Of(old ? "hm_shield_old" : "hm_shield", old ? "#4A2A26" : "#7C3128", "wood", .5f, 0, .3f, "#A98A5C", .8f);
            switch (kind)
            {
                case "sword": f.Slot = 1; f.Solid(Forge.Column(8, .014f, .016f, -.09f, .09f), .003f); f.Slot = 2; f.At(new Vector3(0, .105f, 0)).Solid(Forge.Block(new Vector3(.115f, .014f, .016f)), .006f); f.At(new Vector3(0, -.115f, 0)).Solid(Forge.Block(Vector3.one*.026f), .012f); f.Slot = 0; f.M = Matrix4x4.identity; f.Skin((a, b) => { float w = a*Mathf.PI*2, r = b < .86f ? Mathf.Lerp(.030f, .022f, b/.86f) : .022f*(1-(b-.86f)/.14f); return new Vector3(Mathf.Sin(w)*r, .115f+.86f*b, Mathf.Cos(w)*.0055f*(b < .9f ? 1 : .5f)); }, 8, 14, null, true); break;
                case "axe": f.Slot = 1; f.Solid(Forge.Column(8, .019f, .017f, -.55f, .95f), .004f); f.Slot = 0; f.Skin((a, b) => { float x = Mathf.Lerp(.015f, .24f, a), y = .80f+(b-.5f)*Mathf.Lerp(.09f, .34f, a*a); return new Vector3(x-.03f*Mathf.Pow((b-.5f)*2, 2)*a, y, .013f*(1-a)); }, 8, 8, null, true); f.Skin((a, b) => { float x = Mathf.Lerp(.015f, .24f, a), y = .80f+(b-.5f)*Mathf.Lerp(.09f, .34f, a*a); return new Vector3(x-.03f*Mathf.Pow((b-.5f)*2, 2)*a, y, -.013f*(1-a)); }, 8, 8, null, true); f.At(new Vector3(0, 1.05f, 0)).Solid(Forge.Column(4, .017f, .001f, -.1f, .16f), .001f); f.At(new Vector3(-.07f, .8f, 0), Quaternion.Euler(0, 0, 90)).Solid(Forge.Column(4, .026f, .004f, -.03f, .1f), .002f); break;
                case "club": f.Slot = 1; Pipe(f, new[] { new Vector3(0, -.12f, 0), new Vector3(.012f, .25f, 0), new Vector3(-.008f, .62f, 0) }, b => Mathf.Lerp(.017f, .05f, b*b)*(b > .97f ? .6f : 1), 10, 10, (a, b) => .004f*Mathf.Sin(a*19+b*21)); f.Slot = 0; for (int i = 0; i < 7; i++) f.At(new Vector3(-.004f, .42f+.028f*i, 0), Quaternion.Euler(0, i*137, 0)*Quaternion.Euler(90, 0, 0)).Solid(Forge.Column(4, .008f, .001f, .03f, .075f), .001f); break;
                default:
                    bool kite = kind == "kite"; float H(float w) => kite ? (Mathf.Cos(w) < 0 ? Mathf.Lerp(.27f, .60f, Mathf.Pow(-Mathf.Cos(w), 2)) : .30f) : .29f;
                    f.Slot = 3; f.Skin((a, b) => { float w = a*Mathf.PI*2, r = H(w)*b; return new Vector3(Mathf.Sin(w)*Mathf.Min(r, kite ? .27f : 9)*(kite && Mathf.Cos(w) < 0 ? 1-.15f*b : 1), Mathf.Cos(w)*r, .055f*(1-b*b)); }, 30, 7, null, true); f.Slot = 0; f.Skin((a, b) => { float w = a*Mathf.PI*2, r = H(w)*Mathf.Lerp(.93f, 1.02f, b); return new Vector3(Mathf.Sin(w)*Mathf.Min(r, kite ? .275f : 9)*(kite && Mathf.Cos(w) < 0 ? .85f : 1), Mathf.Cos(w)*r, .014f); }, 30, 1, null, true);
                    f.At(new Vector3(0, 0, .05f), Quaternion.Euler(90, 0, 0)).Turn(b => new Vector2(.055f*Mathf.Cos(b*1.55f), .035f*Mathf.Sin(b*1.55f)), 14, 5); break;
            }
            return f.Make(kind, hand, steel, kind == "sword" ? Leather : wood, Brass, paint);
        }
    }

    /// <summary>Cloth that hangs from one line: lags behind when its wearer walks and moves a little in the wind. One small rotation, no simulation.</summary>
    public sealed class Sway : MonoBehaviour
    {
        Vector3 pivot, last, v, rest; float most, loose, ph; Quaternion q = Quaternion.identity;
        public static void On(Transform t, Vector3 pivot, float most, float loose) { var s = t.gameObject.AddComponent<Sway>(); s.pivot = pivot; s.most = most; s.loose = loose; s.rest = t.localPosition; s.last = t.position; s.ph = Kit.R(0, 9); }
        void LateUpdate()
        {
            float dt = Time.deltaTime; if (dt <= 0) return; Vector3 now = transform.parent.position, to = (now-last)/dt; last = now; if (to.sqrMagnitude > 900) to = Vector3.zero;
            if ((now-Cam.Position).sqrMagnitude > 2500) return;
            v = Kit.Damp(v, to, 5, dt); var root = transform.parent; Vector3 l = root.InverseTransformDirection(v); float t = Time.time+ph;
            float back = Mathf.Clamp(l.z*7, -most*.3f, most)+loose*(1.6f+1.8f*Mathf.Sin(t*1.7f)+.8f*Mathf.Sin(t*4.1f)*Mathf.Clamp01(v.magnitude)), side = Mathf.Clamp(-l.x*4, -most*.5f, most*.5f)+loose*1.2f*Mathf.Sin(t*1.1f);
            // Cloth hangs from the earth, not from a bent back.
            var level = Quaternion.Inverse(root.rotation)*Quaternion.LookRotation(Kit.Flat(root.forward).sqrMagnitude > .01f ? Kit.Flat(root.forward) : Vector3.forward);
            q = Kit.Damp(q, Quaternion.Slerp(Quaternion.identity, level, .7f)*Quaternion.Euler(back, 0, side), 9, dt);
            transform.localRotation = q; transform.localPosition = rest+pivot-q*pivot;
        }
    }
}
