using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Thimble, thirty centimetres of courage under a dented thimble. Two eyes in the shade below the rim, a felt coat, a sewing needle with a red thread on the back.
    /// Walks with its whole body, rolls when it is hit, and rings itself like a bell.
    /// </summary>
    public sealed class ThimbleFigure : Figure
    {
        Transform body, shell, needle, bootR, bootL, eyes; Vine armR, armL; float K, bob, ring, ringT = 99, tumble; Vector3 tumbleAxis = Vector3.right; Vector3 tilt, tiltV; float blink = 2;
        public override float Grip => 14; public override float Turn => 1100;
        public override void Build()
        {
            // Built one metre tall and put to size at the end, so that the numbers stay readable.
            K = B.Height; body = Kit.Child(T, "body"); body.localScale = Vector3.one*K; var brass = Mine(PilotMats.Of("thimble", "#B98F4C", "brushed", .35f, 1, .66f, "#F2D9A2", 1)); var dark = Mine(PilotMats.Of("felt_dark", "#2B2622", "fabric", .3f, 0, .1f)); var coat = Mine(PilotMats.Of("felt", "#4E6B63", "fabric", .35f, 0, .12f, "#6E8A80", .4f)); var red = Mine(PilotMats.Scarf); var f = new Forge { Shade = new Vector2(.02f, .3f) };
            // Coat, wide at the hem, with a scarf that is wound twice.
            f.Turn(b => new Vector2(Mathf.Lerp(.235f, .125f, Mathf.Pow(b, .7f))+(b < .06f ? -.012f+.2f*b : 0), .10f+.32f*b), 40, 14, (a, b) => .012f*(1-b)*Mathf.Sin(a*Mathf.PI*2*9)); f.Slot = 1; for (int i = 0; i < 2; i++) { int k = i; f.At(new Vector3(0, .385f+.045f*i, .005f), Quaternion.Euler(4-9*i, 0, 3-6*i)).Turn(b => new Vector2(.148f-.01f*k+.036f*Mathf.Cos(b*6.2832f), .026f*Mathf.Sin(b*6.2832f)), 36, 8); }
            f.At(new Vector3(.09f, .36f, .13f), Quaternion.Euler(-14, 20, 8)).Solid(Forge.Column(4, .045f, .055f, -.20f, .02f, .5f), .008f); f.Slot = 2; for (int i = 0; i < 3; i++) f.At(new Vector3(0, .17f+.075f*i, .205f-.026f*i), Quaternion.Euler(78, 0, 0)).Turn(b => new Vector2(.017f*Mathf.Cos(b*1.57f), .009f*Mathf.Sin(b*1.57f)), 12, 4); Part(f, "coat", body, coat, red, brass);
            // Head: only shade and two eyes.
            f.Shade = new Vector2(-1, -1); f.At(new Vector3(0, .53f, 0)).Turn(b => new Vector2(.158f*Mathf.Sin(b*Mathf.PI), -.14f*Mathf.Cos(b*Mathf.PI)), 28, 14); Part(f, "head", body, dark); eyes = Kit.Child(body, "eyes", new Vector3(0, .505f, .143f)); foreach (int s in new[] { -1, 1 }) f.At(new Vector3(.058f*s, 0, -.006f)).Turn(b => new Vector2(.024f*Mathf.Sin(b*Mathf.PI), -.031f*Mathf.Cos(b*Mathf.PI)), 14, 10); Part(f, "eyes", eyes, Mine(PilotMats.Ember));
            // The thimble: rolled rim, a smooth band, rows of dimples up to the dome.
            shell = Kit.Child(body, "shell", new Vector3(0, .56f, 0)); Vector2 P(float b) => b < .06f ? new Vector2(.272f+.013f*Mathf.Sin(b/.06f*Mathf.PI), .0f+.03f*(b/.06f)) : b < .8f ? new Vector2(Mathf.Lerp(.268f, .205f, (b-.06f)/.74f), .03f+.31f*(b-.06f)/.74f) : new Vector2(.205f*Mathf.Cos((b-.8f)/.2f*1.5708f), .34f+.10f*Mathf.Sin((b-.8f)/.2f*1.5708f));
            f.Turn(P, 120, 88, (a, b) => { if (b < .24f || b > .97f) return b > .15f && b < .17f ? -.006f : 0; float row = b*26, shift = ((int)row & 1)*.5f, count = b > .8f ? 14 : 26; float x = Mathf.Repeat(a*count+shift, 1)-.5f, y = Mathf.Repeat(row, 1)-.5f; float d = x*x+y*y; return -.0125f*Mathf.Clamp01(1-d*6.5f); });
            f.Slot = 1; f.Skin((a, b) => { float w = a*6.2832f, r = Mathf.Lerp(.262f, .19f, b); return new Vector3(Mathf.Cos(w)*r, .012f+.31f*b, Mathf.Sin(w)*r); }, 40, 6); var inner = Part(f, "shell", shell, brass, dark); var im = inner.GetComponent<MeshFilter>().sharedMesh; var t = im.GetTriangles(1); System.Array.Reverse(t); im.SetTriangles(t, 1);
            // Needle with its thread.
            needle = Kit.Child(body, "needle", new Vector3(.02f, .50f, -.235f)); needle.localRotation = Quaternion.Euler(0, 0, 38); f.Tube(new[] { new Vector3(0, -.44f, 0), new Vector3(0, 0, 0), new Vector3(0, .38f, 0), new Vector3(0, .44f, 0) }, b => .0025f+.0135f*Mathf.Min(1, b*2.4f), 10, 20); f.Slot = 1; f.At(new Vector3(0, .20f, 0)).Turn(b => new Vector2(.021f+.006f*Mathf.Abs(Mathf.Sin(b*Mathf.PI*7)), -.07f+.14f*b), 16, 36); Part(f, "needle", needle, Mine(PilotMats.Of("steel", "#9DA4A8", null, 1, 1, .82f)), red);
            foreach (int s in new[] { -1, 1 }) { f.Turn(b => new Vector2(b < .5f ? .062f : .062f-.02f*(b-.5f)*2, .0f+.12f*b), 18, 6); f.At(new Vector3(0, .024f, .035f)).Turn(b => new Vector2(.062f*Mathf.Sin(b*Mathf.PI), -.036f*Mathf.Cos(b*Mathf.PI)+.012f), 18, 8); var boot = Part(f, "boot", body, Mine(PilotMats.Of("boot", "#5A3A28", "leather", .3f, 0, .45f, "#8A6344", .6f))); if (s > 0) bootR = boot; else bootL = boot; }
            armR = new Vine(Space, coat, 8, 8); armL = new Vine(Space, coat, 8, 8);
        }
        protected override void Move(float dt)
        {
            float pace = Pace, step = Walked/(B.Height*.62f)*Mathf.PI, s = Mathf.Clamp01(pace); bool cast = Cast.Now != null; ringT += dt; ring = ringT < 1.4f ? Mathf.Sin(ringT*62)*Mathf.Exp(-ringT*3.4f)*13 : 0; tumble = Mathf.MoveTowards(tumble, 0, dt*(B.Alive ? 620 : 0)); Vector3 local = T.InverseTransformDirection(B.V)/Mathf.Max(.1f, B.Plan.Move.Run);
            // Whole body in the walk: it waddles from boot to boot, leans into the run and stretches in a jump.
            float hop = B.Grounded ? Mathf.Abs(Mathf.Sin(step))*.055f*s : 0, squash = B.Grounded ? 1-.05f*s*Mathf.Cos(step*2) : 1+Mathf.Clamp(B.V.y*.02f, -.08f, .1f); if (cast && Cast.Stage == CastStage.Ready) squash *= 1-.14f*Kit.Ease(Cast.Done); body.localPosition = Vector3.up*(hop*K); body.localScale = new Vector3(1/Mathf.Sqrt(squash), squash, 1/Mathf.Sqrt(squash))*K;
            Vector3 lean = new Vector3(local.z*15+(cast ? -16*Lifted : 0), 0, -local.x*10+Mathf.Sin(step)*8*s); Kit.Spring(ref tilt, ref tiltV, lean, 3.2f, .5f, dt); Quaternion q = Quaternion.Euler(tilt); if (B.Climbing) q = Quaternion.Euler(-14, 0, Mathf.Sin(Time_*13)*9);
            if (tumble > 0) { Vector3 mid = Vector3.up*.45f*K; Quaternion r = Quaternion.AngleAxis(tumble, T.InverseTransformDirection(tumbleAxis)); body.localPosition += mid-r*mid; q = r*q; } if (!B.Alive) { q = Quaternion.Euler(Mathf.Min(86, Fallen*320), 0, 0); body.localPosition = Vector3.up*.05f*K; } body.localRotation = q;
            // The shell sits loosely: it lags, looks up with the eyes and trembles when it rings.
            float pitch = Mathf.Clamp(-Mathf.Asin((B.Aim-B.Center).normalized.y)*Mathf.Rad2Deg, -55, 25); shell.localRotation = Kit.Damp(shell.localRotation, Quaternion.Euler(pitch*.30f-tilt.x*.35f-6+(cast ? 20*Lifted : 0), 0, -tilt.z*.5f), 12, dt)*Quaternion.Euler(ring*.16f, 0, ring*.22f); shell.localPosition = new Vector3(0, .56f+.02f*Mathf.Max(0, -B.V.y)*.2f, 0); eyes.localRotation = Quaternion.Euler(pitch*.35f, 0, 0); if ((blink -= dt) < 0) blink = Kit.R(1.4f, 4.2f); eyes.localScale = new Vector3(1, blink < .12f || !B.Alive ? .08f : 1, 1);
            float a = Mathf.Sin(step)*s; bootR.localPosition = new Vector3(.095f, Mathf.Max(0, Mathf.Cos(step))*.10f*s, a*.17f); bootL.localPosition = new Vector3(-.095f, Mathf.Max(0, -Mathf.Cos(step))*.10f*s, -a*.17f); bootR.localRotation = Quaternion.Euler(-a*26, 8, 0); bootL.localRotation = Quaternion.Euler(a*26, -8, 0); if (!B.Grounded && !B.Climbing) { bootR.localPosition = new Vector3(.095f, .05f, -.05f); bootL.localPosition = new Vector3(-.095f, .02f, .04f); }
            // Arms: at rest at the coat, up at the shell to ring it, or hand over hand on a wall.
            for (int i = 0; i < 2; i++)
            {
                int side = i == 0 ? 1 : -1; Vector3 root = new Vector3(.135f*side, .355f, .03f), hand = new Vector3(.255f*side, .175f+.02f*Mathf.Sin(Time_*2+i), .07f-a*.14f*side); if (cast) hand = Vector3.Lerp(hand, new Vector3(.27f*side, .60f, .10f), Lifted); if (B.Climbing) hand = new Vector3(.2f*side, .52f+.14f*Mathf.Sin(Time_*13+i*Mathf.PI), .24f); if (!B.Grounded && !B.Climbing) hand = new Vector3(.32f*side, .46f, .02f);
                Vector3 A = body.TransformPoint(root), D = body.TransformPoint(hand), mid = body.TransformPoint((root+hand)*.5f+new Vector3(.075f*side, -.02f, -.03f)); (i == 0 ? armR : armL).Draw(A, mid, mid, D, .040f*K, .050f*K);
            }
        }
        public override void Read(in Cue c) { if (c.Def.Id == "loud_little" && (c.Kind == CueKind.Act || c.Kind == CueKind.Beat)) ringT = 0; }
        public override void Hit(Vector3 at, Vector3 way, float power) { base.Hit(at, way, power); ringT = Mathf.Min(ringT, .3f); if (power > .25f) { tumbleAxis = Vector3.Cross(Vector3.up, Kit.Flat(way)).normalized; if (tumbleAxis.sqrMagnitude < .1f) tumbleAxis = Vector3.right; tumble = power > .9f ? 720 : 360; } Sfx.Play("coin", at, .5f, .7f, 5); }
        public override Vector3 Place(string s) => s == "head" ? shell.TransformPoint(new Vector3(0, .2f, .2f)) : base.Place(s);
    }
}
