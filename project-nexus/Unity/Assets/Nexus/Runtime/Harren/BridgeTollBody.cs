using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// The body of The Bridge Toll: a sixth arch that was never built, with a bell where the heart would be, lamps for eyes and a bridge lamp on the shoulder.
    /// Made of the same stones as the bridge. Two arms of two bones each, solved every frame; everything else hangs on five joints.
    /// </summary>
    public sealed partial class BridgeToll
    {
        /// <summary>What the pose is made of. The fight sets the goals, the body follows with the weight of nine hundred tons.</summary>
        sealed class Arm { public Transform Upper, Fore, Hand; public Vector3 Shoulder, Now, V, Goal; public Quaternion Q = Quaternion.identity, GoalQ = Quaternion.identity; public float Haste = 1; public TollHand Part; }
        /// <summary>Everything is built in the metres of a small one and then stands at this scale: its head is twice as high as the ridge of the highest house.</summary>
        const float S = 1.9f, Upper = 6.4f, Fore = 6.2f;
        readonly Arm[] arms = { new Arm(), new Arm() };
        Transform torso, head, bell, lampA, lampB; Material[] mine; Material bright, seam; float bellA, bellV; Vector3 lean, leanV; Vector3 nod;
        static Material Big => Kit.Mat("harren_stone_dark"); static Material Trim => Kit.Mat("harren_trim"); static Material Deck => Kit.Mat("harren_cobble"); static Material Iron => Kit.Mat("harren_iron");
        static Material Moss => PilotMats.Of("hm_tollmoss", "#66803A", null, 1, 0, .1f, null, 0, 0, "foliage", null, 1, .4f);
        public static Material Glow => PilotMats.Of("hm_tollglow", "#FFC46A", null, 1, 0, .2f, null, 0, 0, "surface", "#FFA83E", 6);
        /// <summary>What shines between its stones. Colour and strength follow the fight.</summary>
        static Material Seam => molten ? molten : molten = new Material(Kit.Sh("Molten")) { name = "hm_tollseam" }; static Material molten;
        static Material BellMat => PilotMats.Of("hm_bell", "#A9803C", "brushed", .8f, 1, .62f, "#E9CB88", 1);

        static void Rock(Forge f, System.Random r, Vector3 c, Vector3 half, Quaternion q = default) => f.At(c, q.x == 0 && q.y == 0 && q.z == 0 && q.w == 0 ? Quaternion.Euler(r.Next(-7, 8), r.Next(-9, 10), r.Next(-7, 8)) : q).Solid(Forge.Stone(r, half, 9, .13f), .05f);
        static void Grass(Forge f, System.Random r, Vector3 c, float wide, int n) { int was = f.Slot; f.Slot = 3; f.M = Matrix4x4.identity; for (int i = 0; i < n; i++) { float a = (float)r.NextDouble()*6.28f, d = Mathf.Sqrt((float)r.NextDouble())*wide; f.Blade(c+new Vector3(Mathf.Cos(a)*d, 0, Mathf.Sin(a)*d), new Vector3(Mathf.Cos(a)*.3f, 1, Mathf.Sin(a)*.3f).normalized, Vector3.down*.4f, .25f+.35f*(float)r.NextDouble(), .07f, 3); } f.Slot = was; }

        void Build()
        {
            var r = new System.Random(112); var f = new Forge(); Material[] mats = { Big, Trim, Deck, Moss, Glow, Iron, BellMat, Seam }; var made = new List<Renderer>(); float R(float a, float b) => a+(float)r.NextDouble()*(b-a);
            Transform Put(string name, Transform on, Vector3 at) { var t = Garb.Fit(f.Make(name, on, mats)); f.Clear(); t.localPosition = at; t.gameObject.layer = L.Foe; made.Add(t.GetComponent<Renderer>()); return t; }
            // ---- trunk: a pier below, above it an arch of cut stones as a rib cage, open in front
            for (int k = 0; k < 4; k++) for (int i = 0; i < 6; i++) { float a = i*Mathf.PI/3+k*.5f, w = Mathf.Lerp(1.9f, 1.5f, k/3f); f.Slot = k == 0 ? 0 : i%3 == 0 ? 1 : 0; Rock(f, r, new Vector3(Mathf.Sin(a)*w, -3.2f+1.35f*k, Mathf.Cos(a)*w*.8f), new Vector3(.86f, .60f, .86f)); }
            for (int i = 0; i < 11; i++) { float a = Mathf.Lerp(-18, 198, i/10f)*Mathf.Deg2Rad; f.Slot = 1; var q = Quaternion.Euler(0, 0, a*Mathf.Rad2Deg-90); f.At(new Vector3(Mathf.Cos(a)*2.75f, 3.15f+Mathf.Sin(a)*2.75f, 1.35f), q).Solid(Forge.Block(new Vector3(.40f, .74f+(i == 5 ? .25f : 0), .95f+(i == 5 ? .2f : 0))), .06f); f.At(new Vector3(Mathf.Cos(a)*2.85f, 3.15f+Mathf.Sin(a)*2.85f, -.45f), q).Solid(Forge.Block(new Vector3(.41f, .72f, .9f)), .06f); }
            for (int y = 0; y < 5; y++) for (int x = -2; x <= 2; x++) { f.Slot = (x+y)%4 == 0 ? 1 : 0; Rock(f, r, new Vector3(x*1.22f+(y%2)*.4f-.2f, .6f+y*1.18f, -1.75f+.12f*x*x), new Vector3(.54f, .50f, .50f)); }
            foreach (int s in new[] { -1, 1 }) { for (int y = 0; y < 5; y++) { f.Slot = y%2; Rock(f, r, new Vector3(s*(3.45f+.28f*Mathf.Sin(y*.8f)), .5f+y*1.3f, -.35f), new Vector3(.82f, .56f, 1.2f)); } }
            // Shoulders carry a piece of roadway each, with its parapet and its grass.
            foreach (int s in new[] { -1, 1 }) { for (int i = 0; i < 7; i++) { f.Slot = i%3 == 0 ? 1 : 0; Rock(f, r, new Vector3(s*R(3.1f, 5.4f), R(5.6f, 7), R(-1.4f, 1.4f)), new Vector3(R(.7f, 1.1f), R(.55f, .8f), R(.7f, 1.05f))); } f.Slot = 2; f.At(new Vector3(s*4.1f, 7.65f, -.1f), Quaternion.Euler(-6, 6*s, -9*s)).Solid(Forge.Block(new Vector3(1.75f, .20f, 1.7f)), .06f); f.Slot = 1; for (int i = 0; i < 4; i++) f.At(new Vector3(s*5.75f, 7.85f, -1.35f+.9f*i), Quaternion.Euler(R(-4, 4), R(-6, 6), -9*s+R(-5, 5))).Solid(Forge.Block(new Vector3(.22f, .55f, .41f)), .05f); Grass(f, r, new Vector3(s*4.1f, 7.85f, -.2f), 1.5f, 90); }
            // Collar behind the head, crown stones of the arch.
            for (int i = 0; i < 6; i++) { f.Slot = 0; Rock(f, r, new Vector3((i-2.5f)*1.0f, 6.6f+.25f*(i%2), -1.05f), new Vector3(.64f, .7f, .75f)); }
            // The heat inside: a softer body a hand's breadth under the stones, seen through every joint.
            f.M = Matrix4x4.identity; f.Slot = 7; Garb.Pipe(f, new[] { new Vector3(0, -4, 0), new Vector3(0, -1, 0), new Vector3(0, .8f, -.2f) }, k => 1.75f, 18, 10); f.Skin((a, b) => new Vector3((a-.5f)*6.6f, .1f+b*6.4f, -1.62f+.12f*4*(a-.5f)*(a-.5f)*4), 12, 10, null, true); foreach (int s in new[] { -1, 1 }) { f.At(new Vector3(3.45f*s, 3.1f, -.35f)).Solid(Forge.Block(new Vector3(.62f, 3.2f, .95f)), .2f); f.At(new Vector3(4.2f*s, 6.3f, 0)).Skin(Harren.Round(1.75f), 18, 12, inside: Vector3.zero); }
            f.M = Matrix4x4.identity; var rib = new Vector3[13]; for (int i = 0; i < 13; i++) { float a = Mathf.Lerp(-20, 200, i/12f)*Mathf.Deg2Rad; rib[i] = new Vector3(Mathf.Cos(a)*2.78f, 3.15f+Mathf.Sin(a)*2.78f, .5f); } Garb.Pipe(f, rib, k => .58f, 10, 30); f.At(new Vector3(0, 3.6f, -.75f)).Skin(Harren.Round(1.15f), 20, 14, inside: Vector3.zero); f.M = Matrix4x4.identity;
            f.Slot = 5; Garb.Pipe(f, new[] { new Vector3(-1.4f, 5.4f, .7f), new Vector3(0, 5.3f, .7f), new Vector3(1.4f, 5.4f, .7f) }, k => .11f, 8, 6); torso = Put("torso", transform, new Vector3(0, 3, 0));
            // ---- bridge lamp on the left shoulder, still burning
            f.M = Matrix4x4.identity; f.Slot = 5; Garb.Pipe(f, new[] { Vector3.zero, new Vector3(.08f, 1.5f, 0), new Vector3(.0f, 3, .1f) }, k => .10f-.03f*k, 8, 8); f.At(new Vector3(0, 3.1f, .1f)).Solid(Forge.Column(6, .34f, .30f, -.06f, .02f), .02f); f.At(new Vector3(0, 3.75f, .1f)).Solid(Forge.Column(6, .40f, .05f, 0, .32f), .02f); f.Slot = 4; f.At(new Vector3(0, 3.42f, .1f)).Solid(Forge.Column(6, .22f, .27f, -.28f, .30f), .03f); lampA = Put("lamp", torso, new Vector3(-4.4f, 7.7f, -.4f));
            // ---- bell: hangs in the arch, swings when the body moves
            f.Slot = 6; f.Skin((a, b) => { float w = a*Mathf.PI*2, q = b < .12f ? Mathf.Lerp(1.28f, 1.12f, b/.12f) : b < .8f ? Mathf.Lerp(1.12f, .60f, Mathf.Pow((b-.12f)/.68f, .62f)) : Mathf.Lerp(.60f, .05f, Mathf.Pow((b-.8f)/.2f, 2)); return new Vector3(Mathf.Sin(w)*q, -2.35f+2.2f*b, Mathf.Cos(w)*q); }, 32, 18, null, true); f.Slot = 4; f.At(new Vector3(0, -2.2f, 0)).Skin((a, b) => { float w = a*Mathf.PI*2, u = (b-.5f)*Mathf.PI; return new Vector3(Mathf.Sin(w)*Mathf.Cos(u), Mathf.Sin(u), Mathf.Cos(w)*Mathf.Cos(u))*.42f; }, 16, 10, inside: Vector3.zero); f.M = Matrix4x4.identity; f.Slot = 5; Garb.Pipe(f, new[] { new Vector3(0, .2f, 0), new Vector3(0, -2.1f, 0) }, k => .07f, 7, 3); bell = Put("bell", torso, new Vector3(0, 5.2f, .7f));
            // ---- head: a keystone with a brow, two lamps deep under it
            f.Slot = 1; f.At(Vector3.zero).Solid(Forge.Cut(Forge.Cut(Forge.Block(new Vector3(1.35f, 1.45f, 1.15f)), new Vector3(1, -.42f, 0).normalized, 1.32f), new Vector3(-1, -.42f, 0).normalized, 1.32f), .10f); f.Slot = 0; Rock(f, r, new Vector3(0, .62f, 1.02f), new Vector3(1.32f, .34f, .42f), Quaternion.Euler(14, 0, 0)); Rock(f, r, new Vector3(-.62f, -.72f, .98f), new Vector3(.50f, .42f, .40f)); Rock(f, r, new Vector3(.62f, -.72f, .98f), new Vector3(.50f, .42f, .40f)); Rock(f, r, new Vector3(0, -.12f, 1.12f), new Vector3(.24f, .46f, .3f));
            f.Slot = 2; f.At(new Vector3(0, 1.55f, -.05f), Quaternion.Euler(-4, 0, 3)).Solid(Forge.Block(new Vector3(1.55f, .18f, 1.35f)), .07f); f.Slot = 4; foreach (int s in new[] { -1, 1 }) f.At(new Vector3(.52f*s, .13f, 1.12f)).Skin((a, b) => { float w = a*Mathf.PI*2, u = (b-.5f)*Mathf.PI; return new Vector3(Mathf.Sin(w)*Mathf.Cos(u)*.25f, Mathf.Sin(u)*.16f, Mathf.Cos(w)*Mathf.Cos(u)*.16f); }, 14, 9, inside: Vector3.zero); Grass(f, r, new Vector3(0, 1.72f, -.1f), 1.3f, 120);
            // A birch that grew there because nobody stopped it.
            f.M = Matrix4x4.identity; f.Slot = 1; Garb.Pipe(f, new[] { new Vector3(.6f, 1.6f, -.4f), new Vector3(.72f, 2.4f, -.45f), new Vector3(.58f, 3.3f, -.3f) }, k => .075f-.045f*k, 7, 8); f.Slot = 3; for (int i = 0; i < 130; i++) { Vector3 d = new Vector3(R(-1, 1), R(-.8f, 1), R(-1, 1)); if (d.sqrMagnitude > 1) continue; f.Blade(new Vector3(.6f, 3.2f, -.3f)+d*.8f, (d+Vector3.up*.4f).normalized, Vector3.down*.6f, .26f, .13f, 2); } head = Put("head", torso, new Vector3(0, 8.45f, .65f));
            // ---- arms
            for (int k = 0; k < 2; k++)
            {
                float s = k == 0 ? -1 : 1; var a = arms[k]; a.Shoulder = new Vector3(5.1f*s, 6, .1f);
                for (int i = 0; i < 6; i++) { f.Slot = i%3 == 1 ? 1 : 0; float z = .5f+i*(Upper-1)/5, w = Mathf.Lerp(1.12f, .84f, i/5f); Rock(f, r, new Vector3(R(-.1f, .1f), R(-.1f, .1f), z), new Vector3(w*1.08f, w*1.02f, .43f), Quaternion.Euler(R(-9, 9), R(-9, 9), r.Next(0, 90))); } f.M = Matrix4x4.identity; f.Slot = 7; Garb.Pipe(f, new[] { Vector3.zero, new Vector3(0, 0, Upper*.5f), new Vector3(0, 0, Upper) }, k => .84f, 14, 10); f.Slot = 4; f.At(new Vector3(0, 0, Upper)).Skin((x, b) => { float w = x*Mathf.PI*2, u = (b-.5f)*Mathf.PI; return new Vector3(Mathf.Sin(w)*Mathf.Cos(u), Mathf.Sin(u), Mathf.Cos(w)*Mathf.Cos(u))*.52f; }, 14, 9, inside: Vector3.zero); Grass(f, r, new Vector3(0, .85f, 1.8f), .8f, 40); a.Upper = Put("upper", transform, Vector3.zero);
                for (int i = 0; i < 6; i++) { f.Slot = i%2; float z = .55f+i*(Fore-1.2f)/5, w = Mathf.Lerp(.82f, 1.16f, i/5f); Rock(f, r, new Vector3(R(-.08f, .08f), R(-.08f, .08f), z), new Vector3(w*1.16f, w*1.08f, .40f), Quaternion.Euler(R(-8, 8), R(-8, 8), r.Next(0, 90))); } f.M = Matrix4x4.identity; f.Slot = 7; Garb.Pipe(f, new[] { Vector3.zero, new Vector3(0, 0, Fore*.5f), new Vector3(0, 0, Fore) }, k => .80f+.14f*k, 14, 10); f.Slot = 1; f.At(new Vector3(0, 0, Fore-.7f)).Solid(Forge.Column(10, 1.28f, 1.28f, -.01f, .01f), .004f); a.Fore = Put("fore", transform, Vector3.zero);
                // Hand: y is up over the back of it, z along the fingers. Knuckles of cut stone.
                f.Slot = 1; f.At(new Vector3(0, .05f, .2f)).Solid(Forge.Stone(r, new Vector3(1.5f, .95f, 1.35f), 10, .1f), .08f); for (int i = 0; i < 4; i++) { float x = (i-1.5f)*.76f; f.Slot = 0; f.At(new Vector3(x, .12f, 1.75f), Quaternion.Euler(14, 0, 0)).Solid(Forge.Block(new Vector3(.34f, .40f, .62f)), .09f); f.At(new Vector3(x, -.36f, 2.35f), Quaternion.Euler(58, 0, 0)).Solid(Forge.Block(new Vector3(.32f, .36f, .56f)), .09f); } f.Slot = 7; f.At(new Vector3(0, .02f, 1.28f)).Solid(Forge.Block(new Vector3(1.38f, .34f, .5f)), .1f); f.Slot = 0; f.At(new Vector3(-1.62f*s, -.25f, .75f), Quaternion.Euler(20, 34*s, 0)).Solid(Forge.Block(new Vector3(.38f, .42f, .86f)), .10f);
                f.Slot = 4; f.At(new Vector3(0, .1f, -1.05f)).Skin((x, b) => { float w = x*Mathf.PI*2, u = (b-.5f)*Mathf.PI; return new Vector3(Mathf.Sin(w)*Mathf.Cos(u), Mathf.Sin(u), Mathf.Cos(w)*Mathf.Cos(u))*.66f; }, 16, 10, inside: Vector3.zero); a.Hand = Put("hand", transform, Vector3.zero);
            }
            // One set of materials for all of it, so that hits and exposed joints can light up.
            var copy = new Dictionary<Material, Material>(); foreach (var m in made) { var l = m.sharedMaterials; for (int i = 0; i < l.Length; i++) { if (!copy.TryGetValue(l[i], out var c)) { copy[l[i]] = c = new Material(l[i]); if (l[i] == Glow) bright = c; if (l[i] == Seam) seam = c; } l[i] = c; } m.sharedMaterials = l; } mine = new Material[copy.Count]; copy.Values.CopyTo(mine, 0);
            // Rough hulls: they stop shots and keep people out.
            transform.localScale = Vector3.one*S; var rb = gameObject.AddComponent<Rigidbody>(); rb.isKinematic = true; rb.interpolation = RigidbodyInterpolation.None;
            void Hull(Transform on, Vector3 c, Vector3 s) { var o = Kit.Child(on, "hull", c).gameObject; o.layer = L.Foe; o.AddComponent<BoxCollider>().size = s; }
            Hull(torso, new Vector3(0, 2.2f, -.9f), new Vector3(7.4f, 8.5f, 2.6f)); Hull(torso, new Vector3(-4.2f, 6.3f, 0), new Vector3(3.4f, 2.8f, 3.2f)); Hull(torso, new Vector3(4.2f, 6.3f, 0), new Vector3(3.4f, 2.8f, 3.2f)); Hull(head, new Vector3(0, .2f, 0), new Vector3(2.8f, 3.2f, 2.6f)); foreach (var a in arms) { Hull(a.Upper, new Vector3(0, 0, Upper*.5f), new Vector3(1.7f, 1.7f, Upper)); Hull(a.Fore, new Vector3(0, 0, Fore*.45f), new Vector3(1.9f, 1.9f, Fore*.9f)); }
        }

        /// <summary>Puts every joint where it belongs: the trunk leans, the bell swings, the arms reach for their goals.</summary>
        void Pose(float dt)
        {
            Kit.Spring(ref lean, ref leanV, leanTo, .55f, .8f, dt); torso.localRotation = Quaternion.Euler(lean); float breath = Mathf.Sin(age*.9f); torso.localPosition = new Vector3(0, 3+.12f*breath, 0);
            Vector3 look = aimAt-head.position; Vector3 l = torso.InverseTransformDirection(look); nod = Kit.Damp(nod, new Vector3(Mathf.Clamp(-Mathf.Atan2(l.y, new Vector2(l.x, l.z).magnitude)*Mathf.Rad2Deg, -30, 48), Mathf.Clamp(Mathf.Atan2(l.x, l.z)*Mathf.Rad2Deg, -62, 62), droop), 2.2f, dt); head.localRotation = Quaternion.Euler(nod);
            bellV += (-bellA*22-bellV*.55f-(leanV.x*.5f+leanV.z*.4f))*dt; bellA += bellV*dt; bell.localRotation = Quaternion.Euler(bellA*.35f, 0, bellA);
            foreach (var a in arms)
            {
                Kit.Spring(ref a.Now, ref a.V, a.Goal, .75f*a.Haste, .78f, dt); a.Q = Kit.Damp(a.Q, a.GoalQ, 3.2f*a.Haste, dt);
                Vector3 s = torso.TransformPoint(a.Shoulder), wrist = a.Now-a.Q*Vector3.forward*1.2f*S, d = wrist-s; const float U = Upper*S, F = Fore*S; float m = d.magnitude, reach = Mathf.Min(m, U+F-.05f); if (m < .1f) continue; Vector3 n = d/m; float x = (reach*reach+U*U-F*F)/(2*reach), h = Mathf.Sqrt(Mathf.Max(0, U*U-x*x));
                Vector3 hint = transform.right*(a == arms[0] ? -1 : 1)*.8f+Vector3.up*.55f-transform.forward*.35f, side = Vector3.ProjectOnPlane(hint, n).normalized, elbow = s+n*x+side*h, end = s+n*reach;
                a.Upper.SetPositionAndRotation(s, Quaternion.LookRotation(elbow-s, side)); a.Fore.SetPositionAndRotation(elbow, Quaternion.LookRotation(end-elbow, side)); a.Hand.SetPositionAndRotation(end+a.Q*Vector3.forward*1.2f*S, a.Q);
            }
        }
        /// <summary>Sound and light of the bell in the chest.</summary>
        void Ring(float power, float pitch = 1) { bellV += 34*power*(bellV >= 0 ? 1 : -1); Sfx.Play("hm_bell", bell.position, Mathf.Clamp01(.5f+.5f*power), .55f*pitch, 60, 0); Fx.Light(bell.position+transform.forward*3, Fx.Amber, 40*power, 26, .7f); }
        void Light(float hit, float open) { foreach (var m in mine) if (m != bright && m != seam && m.HasProperty(Kit.StateId)) m.SetVector(Kit.StateId, new Vector4(1, hit, 0, 0)); bright.SetColor(Kit.EmissionId, emission*(.45f+.35f*Mathf.Sin(age*1.7f)*.4f+open*(1.5f+.6f*Mathf.Sin(age*9)))); }
        /// <summary>Amber while it knocks, the blue of the river while it searches, white gold when the bell speaks. Red stays with the warnings.</summary>
        static readonly Color[] heat = { new Color(1, .50f, .13f), new Color(1, .50f, .13f), new Color(.30f, .62f, 1), new Color(1, .68f, .36f) }, deep = { new Color(.62f, .20f, .05f), new Color(.62f, .20f, .05f), new Color(.08f, .24f, .70f), new Color(1.1f, .52f, .14f) };
        Color hot = heat[0], dim = deep[0]; float beatT, surge;
        void Heat(float dt)
        {
            hot = Color.Lerp(hot, heat[Mathf.Clamp(Phase, 0, 3)], 1-Mathf.Exp(-1.6f*dt)); dim = Color.Lerp(dim, deep[Mathf.Clamp(Phase, 0, 3)], 1-Mathf.Exp(-1.6f*dt)); beatT += dt*(Phase == 3 ? 1.9f : Phase == 2 ? 1.1f : .8f); surge = Kit.Damp(surge, Open > 0 ? 1 : Doing == Act.Kneel || Doing == Act.Paid ? -.55f : 0, 3, dt);
            // Two short strokes and a pause, like a heart that is a bell.
            float b = beatT%1, pulse = Mathf.Exp(-b*7)+.6f*Mathf.Exp(-Mathf.Abs(b-.24f)*14); seam.SetColor(Kit.EmissionId, hot.linear*((Phase == 3 ? 3.6f : 2.9f)*(1+.5f*surge)+1.5f*pulse+2*flash)); seam.SetColor(Kit.ColorId, dim*(1+.25f*pulse+.3f*surge)); if (halo) { halo.position = bell.position+transform.forward*2.2f+Vector3.down*2; halo.rotation = Cam.View.transform.rotation; halo.localScale = Vector3.one*(7.5f+2.2f*pulse+3*Mathf.Max(0, surge)); }
        }
        Transform halo; Color emission;
        void OnDestroy() { if (mine != null) foreach (var m in mine) Destroy(m); Combat.Targets.Remove(this); if (Now == this) Now = null; if (Waiting == this) Waiting = null; if (halo) Destroy(halo.gameObject); if (hum) Destroy(hum.gameObject); foreach (var s in slabs) if (s) Destroy(s.gameObject); }
    }

    /// <summary>A hand of the golem. Can only be hurt while it is stuck in the deck.</summary>
    public sealed class TollHand : MonoBehaviour, ITarget
    {
        public BridgeToll Boss; public float Open; public int Side => 1; public bool Alive => this && Boss && Boss.Alive && Open > 0; public Vector3 Center => transform.position+transform.up*.4f; public float Radius => 3.1f; public int Surface => 2;
        public bool Take(Hit h) { if (!Alive) { if (h.FromHero) { h.Kept = .1f; Fx.Impact(h.Point, h.Normal, 2, 0, false); } return false; } Boss.Hurt(h, 1.5f, h.Point); return true; }
        void OnDestroy() => Combat.Targets.Remove(this);
    }
    /// <summary>The bell in the chest: the heart, as far as a bridge has one.</summary>
    public sealed class TollBell : MonoBehaviour, ITarget
    {
        public BridgeToll Boss; public int Side => 1; public bool Alive => this && Boss && Boss.Alive && Boss.Open > 0; public Vector3 Center => transform.TransformPoint(new Vector3(0, -1.2f, 0)); public float Radius => 2.6f; public int Surface => 2;
        public bool Take(Hit h) { if (!Alive) return false; Boss.Hurt(h, 1.7f, h.Point); Boss.Struck(); return true; }
        void OnDestroy() => Combat.Targets.Remove(this);
    }
    /// <summary>Something that announces an attack without being a target itself.</summary>
    public sealed class TollSign : MonoBehaviour { }
}
