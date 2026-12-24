using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Gimbal, an eye that never tilts. Three rings in each other keep it level, a single wheel carries it, three arms run on a rail around the outer ring.
    /// Everything that turns has a bearing, everything that carries is thick. When it is hit the rings swing and the arms lock again with a click.
    /// </summary>
    public sealed class GimbalFigure : Figure
    {
        float K; Transform frame, wheel, eye, iris; readonly Transform[] ring = new Transform[3], cart = new Transform[3], upper = new Transform[3], fore = new Transform[3], tool = new Transform[3]; readonly float[] at = { 62, -62, 180 }, atV = new float[3]; Vector3 tilt, tiltV, swing, swingV; float spin, lag, kick; Vector3 lastV; readonly float[] pull = new float[3];
        const float U = .34f, F = .36f, Mid = 1.24f, Wheel = .40f;
        public override float Grip => 2.6f; public override float Turn => 420;

        public override void Build()
        {
            K = B.Height/1.9f; var paint = Mine(PilotMats.Enamel); var brass = Mine(PilotMats.Brass); var iron = Mine(PilotMats.Iron); var dark = Mine(PilotMats.Dark); var rubber = Kit.Mat("tire"); var f = new Forge();
            frame = Kit.Child(T, "frame"); frame.localScale = Vector3.one*K;
            // Wheel: tyre with cleats, spokes, hub.
            wheel = Kit.Child(frame, "wheel", new Vector3(0, Wheel, 0)); Quaternion side = Quaternion.Euler(0, 0, 90); f.At(Vector3.zero, side).Turn(b => { float a = b*6.2832f; return new Vector2(Wheel-.075f+.07f*Mathf.Cos(a)*(Mathf.Abs(Mathf.Sin(a)) > .75f ? .9f : 1), .085f*Mathf.Sin(a)); }, 56, 18); for (int i = 0; i < 22; i++) f.At(Quaternion.Euler(i*360f/22, 0, 0)*new Vector3(0, Wheel-.006f, 0), Quaternion.Euler(i*360f/22, i%2 == 0 ? 14 : -14, 0)).Solid(Forge.Block(new Vector3(.062f, .012f, .022f)), .005f);
            f.Slot = 1; f.At(Vector3.zero, side).Turn(b => { float a = b*6.2832f; return new Vector2(Wheel-.155f+.022f*Mathf.Cos(a), .055f*Mathf.Sin(a)); }, 44, 10); for (int i = 0; i < 6; i++) f.At(Quaternion.Euler(i*60, 0, 0)*new Vector3(0, .14f, 0), Quaternion.Euler(i*60, 0, 0)).Solid(Forge.Column(4, .030f, .022f, -.09f, .10f, .5f), .006f); f.Slot = 2; f.At(Vector3.zero, side).Turn(b => new Vector2(b < .1f || b > .9f ? .075f*Mathf.Min(b, 1-b)*10 : .075f, -.10f+.20f*b), 24, 12); Part(f, "wheel", wheel, rubber, iron, brass);
            // Fork: two plates that carry, a crown and the bearing of the outer ring.
            foreach (int s in new[] { -1, 1 }) { f.At(new Vector3(.135f*s, Wheel+.13f, 0), Quaternion.Euler(0, 0, 0)).Solid(Forge.Cut(Forge.Cut(Forge.Block(new Vector3(.022f, .24f, .075f)), new Vector3(0, -1, 1.2f), .20f), new Vector3(0, -1, -1.2f), .20f), .010f); f.Slot = 1; f.At(new Vector3(.16f*s, Wheel, 0), side).Turn(b => new Vector2(b > .9f ? .045f*(1-b)*10 : .045f, s*(-.02f+.045f*b)), 18, 8); f.Slot = 0; }
            f.At(new Vector3(0, Wheel+.35f, 0)).Solid(Forge.Column(8, .15f, .11f, -.045f, .055f, .5f), .014f); f.Slot = 2; f.At(new Vector3(0, Wheel+.14f, -.13f), Quaternion.Euler(16, 0, 0)).Solid(Forge.Column(6, .042f, .042f, -.14f, .16f), .008f); f.Slot = 1; for (int i = 0; i < 6; i++) f.At(new Vector3(0, Wheel+.07f+.035f*i, -.115f-.010f*i), Quaternion.Euler(16, 0, 0)).Turn(b => new Vector2(.050f+.009f*Mathf.Cos(b*6.283f), .009f*Mathf.Sin(b*6.283f)), 20, 6); Part(f, "fork", frame, paint, brass, iron);
            // Three rings. The outer one is the rail.
            float[] rad = { .47f, .365f, .275f }; for (int i = 0; i < 3; i++)
            {
                ring[i] = Kit.Child(i == 0 ? frame : ring[i-1], "ring_"+i, i == 0 ? new Vector3(0, Mid, 0) : Vector3.zero); float R0 = rad[i], w = i == 0 ? .050f : .036f, h = i == 0 ? .062f : .042f; Quaternion q = i == 0 ? Quaternion.Euler(90, 0, 0) : i == 1 ? Quaternion.Euler(90, 0, 0) : Quaternion.Euler(0, 0, 0);
                f.At(Vector3.zero, q).Turn(b => Box(b, R0, w*.5f, h*.5f), 72, 24); f.Slot = 1; if (i == 0) foreach (int s in new[] { -1, 1 }) f.At(Vector3.zero, q).Turn(b => new Vector2(R0+.027f+.007f*Mathf.Cos(b*6.283f), s*.022f+.007f*Mathf.Sin(b*6.283f)), 72, 6);
                // Bearings sit where the next ring turns.
                if (i < 2) foreach (int s in new[] { -1, 1 }) f.At((i == 0 ? Vector3.up : Vector3.right)*s*(R0-.05f), i == 0 ? Quaternion.identity : side).Turn(b => new Vector2(b < .08f || b > .92f ? .032f*Mathf.Min(b, 1-b)*12 : .032f, -.045f+.09f*b), 16, 10); Part(f, "ring", ring[i], i == 1 ? iron : paint, brass);
            }
            eye = Kit.Child(frame, "eye", new Vector3(0, Mid, 0)); f.Turn(b => new Vector2(.185f*Mathf.Sin(b*Mathf.PI), -.185f*Mathf.Cos(b*Mathf.PI)), 36, 22); f.Slot = 1; f.At(new Vector3(0, 0, .135f), Quaternion.Euler(90, 0, 0)).Turn(b => Box(b, .112f, .022f, .030f), 36, 16); f.Slot = 2; for (int i = 0; i < 8; i++) { float a = i*45*Mathf.Deg2Rad; f.At(new Vector3(Mathf.Cos(a)*.112f, Mathf.Sin(a)*.112f, .168f), Quaternion.Euler(90, 0, 0)).Turn(b => new Vector2(.009f*Mathf.Cos(b*1.57f), .007f*Mathf.Sin(b*1.57f)), 8, 4); } Part(f, "ball", eye, Mine(PilotMats.Of("shell", "#D8D2C4", "paint", .5f, .05f, .62f, "#8A8F92", 1, .5f, "armor")), brass, iron);
            iris = Kit.Child(eye, "iris", new Vector3(0, 0, .158f)); f.At(Vector3.zero, Quaternion.Euler(90, 0, 0)).Turn(b => new Vector2(.098f*Mathf.Cos(b*1.5708f), .040f*Mathf.Sin(b*1.5708f)), 28, 10); Part(f, "lens", iris, Kit.Mat("black_gloss")); f.At(new Vector3(0, 0, .034f), Quaternion.Euler(90, 0, 0)).Turn(b => Box(b, .034f, .006f, .003f), 24, 8); Part(f, "pupil", iris, Mine(PilotMats.Of("pupil", "#1E2A2E", null, 1, 0, .6f, null, 0, 0, "surface", "#9BE8FF", 6)));
            for (int i = 0; i < 3; i++)
            {
                cart[i] = Kit.Child(ring[0], "cart"); f.Solid(Forge.Block(new Vector3(.055f, .030f, .058f)), .009f); f.Slot = 1; foreach (int s in new[] { -1, 1 }) foreach (int z in new[] { -1, 1 }) f.At(new Vector3(.040f*s, -.022f, .050f*z), Quaternion.Euler(90, 0, 0)).Turn(b => new Vector2(b < .1f || b > .9f ? .018f*Mathf.Min(b, 1-b)*10 : .018f, -.011f+.022f*b), 14, 6); f.At(new Vector3(0, .034f, 0)).Turn(b => new Vector2(.036f*Mathf.Cos(b*1.57f), .030f*Mathf.Sin(b*1.57f)), 18, 6); Part(f, "cart", cart[i], paint, brass);
                upper[i] = Kit.Child(Space, "upper"); Link(f, U, .036f, .028f); Part(f, "upper", upper[i], paint, brass, iron); fore[i] = Kit.Child(Space, "fore"); Link(f, F, .030f, .020f); Part(f, "fore", fore[i], paint, brass, iron);
                // Tool: a needle with a coil around it, the coil is what draws the line tight.
                tool[i] = Kit.Child(Space, "tool"); f.Slot = 1; f.Turn(b => new Vector2(b < .1f ? .034f*b*10 : .034f, -.01f+.07f*b), 18, 8); f.Slot = 0; for (int k = 0; k < 5; k++) f.At(new Vector3(0, .075f+.016f*k, 0)).Turn(b => new Vector2(.026f-.002f*k+.007f*Mathf.Cos(b*6.283f), .007f*Mathf.Sin(b*6.283f)), 18, 6); f.Slot = 2; f.Tube(new[] { new Vector3(0, .05f, 0), new Vector3(0, .18f, 0), new Vector3(0, .30f, 0) }, b => .013f*(1-b)+.0012f, 8, 10); Part(f, "tool", tool[i], brass, dark, Mine(PilotMats.Of("steel", "#9DA4A8", null, 1, 1, .82f)));
            }
        }
        /// <summary>Cross-section of a flat ring with round edges.</summary>
        static Vector2 Box(float b, float r, float w, float h)
        {
            float a = b*6.2832f, c = Mathf.Cos(a), s = Mathf.Sin(a); return new Vector2(r+w*Mathf.Sign(c)*Mathf.Pow(Mathf.Abs(c), .35f), h*Mathf.Sign(s)*Mathf.Pow(Mathf.Abs(s), .35f));
        }
        static void Link(Forge f, float l, float r0, float r1)
        {
            f.Solid(Forge.Column(6, r0, r1, .03f, l-.03f), .008f); f.Slot = 1; foreach (float y in new[] { 0f, l }) f.At(new Vector3(0, y, 0), Quaternion.Euler(0, 0, 90)).Turn(b => new Vector2(b < .1f || b > .9f ? .038f*Mathf.Min(b, 1-b)*10 : .038f, -.036f+.072f*b), 18, 10); f.Slot = 2; f.At(new Vector3(0, 0, -.034f)).Solid(Forge.Column(6, .011f, .011f, .05f, l-.06f), .003f); f.Slot = 0;
        }
        protected override void Move(float dt)
        {
            dt = Mathf.Min(dt, .05f); Vector3 v = Kit.Flat(B.V), local = T.InverseTransformDirection(v), acc = (v-lastV)/Mathf.Max(dt, .001f); lastV = Vector3.Lerp(lastV, v, 1-Mathf.Exp(-8*dt)); Vector3 al = T.InverseTransformDirection(acc); spin += local.z*dt/(Wheel*K)*Mathf.Rad2Deg; float t = Time_, dead = B.Alive ? 0 : Kit.Ease(Fallen/.9f);
            // A single wheel balances: it leans into the speed-up and against the brake, and sways a little at rest.
            Kit.Spring(ref tilt, ref tiltV, new Vector3(Mathf.Clamp(al.z*1.1f+local.z*1.6f, -20, 20)+1.4f*Mathf.Sin(t*1.9f), 0, Mathf.Clamp(-al.x*1.4f-local.x*2, -22, 22)), 1.9f, .34f, dt); kick = Mathf.MoveTowards(kick, 0, dt*4); frame.localRotation = Quaternion.Euler(tilt.x+dead*72, 0, tilt.z+dead*20); frame.localPosition = Vector3.up*(dead*.04f*K)+T.InverseTransformDirection(Knock)*.05f; wheel.localRotation = Quaternion.Euler(spin, 0, 0);
            // The rings keep what is inside level and always arrive a little late.
            Kit.Spring(ref swing, ref swingV, new Vector3(-tilt.x*1.2f, Mathf.DeltaAngle(0, B.Yaw-lag)*.6f, -tilt.z*1.2f), 1.5f, .22f, dt); lag = Mathf.LerpAngle(lag, B.Yaw, 1-Mathf.Exp(-5*dt)); float busy = Lifted; ring[0].localRotation = Quaternion.Euler(0, swing.y*.25f, swing.z*.4f); ring[1].localRotation = Quaternion.Euler(0, 24*Mathf.Sin(t*.8f)+swing.y+busy*t*300, 0); ring[2].localRotation = Quaternion.Euler(16*Mathf.Sin(t*1.1f)+swing.x*2-busy*t*420, 0, 0);
            Vector3 look = B.Aim-eye.position; if (look.sqrMagnitude > .01f && B.Alive) eye.rotation = Kit.Damp(eye.rotation, Quaternion.LookRotation(look), 9, dt); iris.localScale = Vector3.one*Mathf.Lerp(1, .8f, busy);
            bool stitch = Casting("stitchline"), strike = Casting("strike"); Vector3 centre = ring[0].position;
            for (int i = 0; i < 3; i++)
            {
                pull[i] = Mathf.MoveTowards(pull[i], 0, dt*3.4f); float want = i == 0 ? 62 : i == 1 ? -62 : 172+14*Mathf.Sin(t*.6f); if (stitch || Cast.Now != null && !strike) want = i == 2 ? 0 : want*.72f; Kit.Spring(ref at[i], ref atV[i], want, 2.2f, .55f, dt);
                // Angle on the rail: 0 is on top, the plane of the outer ring looks forward.
                Quaternion q = Quaternion.Euler(0, 0, -at[i]); cart[i].localPosition = q*Vector3.up*.51f; cart[i].localRotation = q; Vector3 root = cart[i].TransformPoint(new Vector3(0, .045f, 0)), outw = cart[i].up, target;
                Vector3 rest = centre+(T.rotation*new Vector3(Mathf.Sin(at[i]*Mathf.Deg2Rad)*.72f, Mathf.Cos(at[i]*Mathf.Deg2Rad)*.60f-.10f, .34f+.05f*Mathf.Sin(t*1.4f+i*2)))*K; target = rest; Vector3 to = (B.Aim-root).normalized;
                if (Cast.Now != null && B.Alive) { Vector3 aim = root+to*(.52f-.30f*pull[i])*K+outw*.06f*K; float k = Lifted*(strike && i != 0 ? .3f : 1); if (strike && i == 0) aim = root+to*(Cast.Stage == CastStage.Ready ? .20f : .66f)*K; target = Vector3.Lerp(rest, aim, k); }
                if (dead > 0) target = Vector3.Lerp(target, new Vector3(root.x, T.position.y+.05f, root.z)+T.right*(i-1)*.3f*K, dead); Vector3 elbow = Joint(root, ref target, U*K, F*K, outw*.9f+(i == 2 ? -T.forward : Vector3.up)*.4f);
                Put(upper[i], root, elbow, outw); Put(fore[i], elbow, target, outw); Vector3 d = Vector3.Slerp((target-elbow).normalized, to, Mathf.Max(.35f, Lifted)*(1-dead)); tool[i].position = target; tool[i].rotation = Quaternion.FromToRotation(Vector3.up, d); tool[i].localScale = Vector3.one*K;
            }
        }
        void Put(Transform t, Vector3 a, Vector3 b, Vector3 hint) { Vector3 y = (b-a).normalized, z = Vector3.ProjectOnPlane(-hint, y); t.position = a; t.rotation = Quaternion.LookRotation(z.sqrMagnitude > 1e-5f ? z.normalized : T.forward, y); t.localScale = Vector3.one*K; }
        public override void Read(in Cue c) { if (c.Kind == CueKind.Act) for (int i = 0; i < 3; i++) pull[i] = 1; else if (c.Kind == CueKind.End && c.Def.Id == "stitchline") for (int i = 0; i < 3; i++) pull[i] = 1.4f; }
        public override void Hit(Vector3 at_, Vector3 way, float power) { base.Hit(at_, way, power); swingV += new Vector3(way.z, way.x, way.y)*260*power; for (int i = 0; i < 3; i++) atV[i] += Random.Range(-1f, 1f)*320*power; Fx.Emit(Puff.Spark, at_, -way, .5f, 5+(int)(8*power), 7, .04f, .3f, Fx.Amber); if (power > .3f) Sfx.Play("servo", at_, .6f, .8f, 8); }
        public override void Land(float s) { tiltV += new Vector3(s*22, 0, s*10); }
        public override Vector3 Place(string s) => s == "rail_r" ? tool[0].TransformPoint(Vector3.up*.3f) : s == "rail_l" ? tool[1].TransformPoint(Vector3.up*.3f) : s == "rail_top" ? tool[2].TransformPoint(Vector3.up*.3f) : s == "visor" ? iris.position : eye.position;
    }
}
