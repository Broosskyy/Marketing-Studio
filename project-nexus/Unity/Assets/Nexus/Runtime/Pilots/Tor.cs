using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Tor, a hill that has stood up: columns of the same stone as the ground, moss on the shoulders, and somebody lives up there. At thirty metres it is weather and
    /// ground for a person: the limbs are colliders one can stand on, climb and ride. The same body at a fifth of the size is an opponent of six metres.
    /// Drawn thirty metres tall and put to size at the end.
    /// </summary>
    public sealed class TorFigure : Figure
    {
        float K; Transform hips, chest, head; readonly Transform[] thigh = new Transform[2], shin = new Transform[2], foot = new Transform[2], arm = new Transform[2], fore = new Transform[2]; readonly Vector3[] at = new Vector3[2], from = new Vector3[2], to = new Vector3[2], hand = new Vector3[2], was = new Vector3[2]; readonly float[] step = { 1, 1 }, yaw = new float[2], yawFrom = new float[2], shadow = new float[2]; Vector3 body, lean, leanV; float slam; Light slit; public int Stamps;
        const float Thigh = 7.2f, Shin = 7.0f, Arm = 8.2f, Fore = 7.6f;
        public override float Grip => .9f; public override float Turn => 95;

        public override void Build()
        {
            K = B.Height/30; var stone = Mine(PilotMats.Of("tor", "#6B6E70", "slate", 4, 0, .3f, "#99A09F", .5f)); var pale = Mine(PilotMats.Of("tor_pale", "#8E8573", "limestone", 4, 0, .3f, "#B8AE98", .5f)); var moss = Mine(PilotMats.Of("tor_moss", "#59683A", "rock", 3, 0, .15f, "#78874C", .3f)); var grass = Mine(PilotMats.Grass); var r = new System.Random(8); float R(float a, float b) => a+(b-a)*(float)r.NextDouble(); var f = new Forge(); bool big = B.Height > 12; float pitch = big ? 1.15f : 1.7f;
            // A limb is a bundle of columns along y that end at different heights, so every end is a small stair.
            void Bundle(float r0, float r1, float y0, float y1, float ragged, float flat = 1, bool cap = false)
            {
                float row = pitch*.866f; int n = Mathf.CeilToInt(Mathf.Max(r0, r1)/row)+1; var o = f.M; Vector3 fw = o.MultiplyVector(Vector3.forward); float size = fw.magnitude; var turn = Quaternion.LookRotation(fw, o.MultiplyVector(Vector3.up));
                for (int b = -n; b <= n; b++) for (int a = -n; a <= n; a++)
                {
                    float x = (a+((b & 1) != 0 ? .5f : 0))*pitch, z = b*row*flat, d = Mathf.Sqrt(x*x+z*z/(flat*flat)), most = Mathf.Max(r0, r1); if (d > most) continue; float lo = y0, hi = y1; if (d > r0) lo = Mathf.Lerp(y0, y1, (d-r0)/Mathf.Max(.01f, r1-r0)*.9f); if (d > r1) hi = Mathf.Lerp(y1, y0, (d-r1)/Mathf.Max(.01f, r0-r1)*.9f); float rim = d/most; lo += R(0, ragged)*rim; hi -= R(0, ragged)*(.3f+rim); if (hi-lo < .4f) continue;
                    // Whatever is completely inside is never seen.
                    if (rim < .5f && most > pitch*2.4f && !cap) { hi -= .2f; lo += .2f; } f.Random = R(0, 1); f.Slot = R(0, 1) < .22f ? 1 : 0; f.M = Matrix4x4.TRS(o.MultiplyPoint3x4(new Vector3(x, 0, z)), turn, new Vector3(size, size, size*flat)); f.Solid(Forge.Column(6, pitch*.565f, pitch*.565f, lo, hi, .5f), pitch*.045f);
                    if (cap && R(0, 1) < .74f) { f.Slot = 2; f.Solid(Forge.Column(6, pitch*.60f, pitch*.50f, hi-.25f, hi+R(.12f, .3f), .5f), pitch*.07f); }
                }
                f.M = o; f.Slot = 0;
            }
            hips = Kit.Child(Space, "hips"); chest = Kit.Child(Space, "chest"); head = Kit.Child(Space, "head");
            Bundle(3.4f, 4.4f, -1.8f, 2.0f, .9f, .8f); Limb("pelvis", hips, stone, pale, moss, grass); Collide(hips, new Vector3(0, .1f, 0), new Vector3(8, 3.8f, 6.4f), B);
            Bundle(4.3f, 6.6f, 0, 9.2f, 1.7f, .74f, true); foreach (int s in new[] { -1, 1 }) { f.At(new Vector3(7.0f*s, 6.3f, 0)); Bundle(1.8f, 3.1f, -2.4f, 2.6f, 1.1f, .95f, true); } f.M = Matrix4x4.identity;
            // Grass and three small trees on the back, so that thirty metres can be read as thirty metres.
            f.Slot = 3; for (int i = 0; i < (big ? 420 : 110); i++) { float a = R(0, 6.283f), d = Mathf.Sqrt(R(0, 1)); bool sh = i%3 == 0; var o = sh ? new Vector3((i%2 == 0 ? 7 : -7)+Mathf.Cos(a)*d*2.6f, 8.0f, Mathf.Sin(a)*d*2.4f) : new Vector3(Mathf.Cos(a)*d*5.6f, 8.3f, Mathf.Sin(a)*d*4); f.Random = R(0, 1); f.Blade(o, new Vector3(R(-.3f, .3f), 1, R(-.3f, .3f)).normalized, new Vector3(R(-.5f, .5f), -.4f, R(-.5f, .5f)), R(.6f, 1.5f), R(.07f, .13f), 4); }
            foreach (var p in new[] { new Vector3(-3.6f, 8.3f, -2.4f), new Vector3(-2.2f, 8.4f, -3.0f), new Vector3(3.9f, 8.2f, -2.2f) }) { f.Slot = 1; float tall = R(2.2f, 3.4f); f.Tube(new[] { p, p+new Vector3(.1f, tall*.5f, 0), p+new Vector3(0, tall, .1f) }, b => .13f*(1-b)+.02f, 6, 8); f.Slot = 3; for (int k = 0; k < 90; k++) { float w = R(0, 1), a = R(0, 6.283f); f.Random = R(0, 1); f.Blade(p+Vector3.up*(tall*(.25f+.8f*w)), new Vector3(Mathf.Cos(a), .35f, Mathf.Sin(a)).normalized, Vector3.down*.5f, (1.05f-w*.8f)*R(.7f, 1), .16f, 3); } } Limb("chest", chest, stone, pale, moss, grass);
            // The shoulders and the chest are ground: flat boxes a little under the highest columns.
            // At full size one stands on the stones themselves, the boxes only close what is open between them.
            float sink = big ? 1 : 0; Collide(chest, new Vector3(0, 4.2f-sink*.5f, 0), new Vector3(10.6f, 8-sink, 7.2f), B); foreach (int s in new[] { -1, 1 }) { var c = chest.gameObject.AddComponent<BoxCollider>(); c.center = new Vector3(7*s, 6.3f-sink*.5f, 0); c.size = new Vector3(4.8f, 3.8f-sink, 4.8f); Physics.IgnoreCollision(B.C, c); }
            if (big)
            {
                // Stone, pale stone and moss, no grass.
                var seen = chest.Find("chest").GetComponent<MeshFilter>().sharedMesh; var tri = new System.Collections.Generic.List<int>(); for (int i = 0; i < Mathf.Min(3, seen.subMeshCount); i++) tri.AddRange(seen.GetTriangles(i)); var hard = new Mesh { name = "tor_hard", indexFormat = seen.indexFormat }; hard.vertices = seen.vertices; hard.triangles = tri.ToArray(); hard.RecalculateBounds();
                var mc = chest.gameObject.AddComponent<MeshCollider>(); mc.sharedMesh = hard; Physics.IgnoreCollision(B.C, mc);
            }
            // Somebody lives on the right shoulder: a hut with a lit window.
            var hut = Kit.Child(chest, "hut", new Vector3(5.7f, 8.35f, .2f)); hut.localRotation = Quaternion.Euler(0, -24, 0); f.At(new Vector3(0, .75f, 0)).Solid(Forge.Block(new Vector3(.95f, .85f, .8f)), .04f); f.Slot = 1; foreach (int s in new[] { -1, 1 }) f.At(new Vector3(.52f*s, 1.98f, 0), Quaternion.Euler(0, 0, -44*s)).Solid(Forge.Block(new Vector3(.80f, .06f, 1.0f)), .02f); f.At(new Vector3(.5f, 2.2f, -.4f)).Solid(Forge.Block(new Vector3(.13f, .5f, .13f)), .02f); f.Slot = 2; f.At(new Vector3(-.3f, .85f, .79f)).Solid(Forge.Block(new Vector3(.2f, .24f, .03f)), .01f); f.Slot = 1; f.At(new Vector3(.38f, .55f, .79f)).Solid(Forge.Block(new Vector3(.26f, .55f, .03f)), .01f); Part(f, "hut", hut, Kit.Mat("wood_light"), Kit.Mat("terracotta"), PilotMats.Ember);
            // Head: a cap stone over a slit, behind the slit there is light.
            Bundle(1.9f, 2.3f, -.9f, .55f, .5f, .95f); f.At(new Vector3(0, 1.55f, .1f), Quaternion.Euler(-4, 0, 0)); Bundle(2.7f, 2.2f, 0, 2.1f, .8f, .95f, true); f.M = Matrix4x4.identity; f.Slot = 0; foreach (int s in new[] { -1, 1 }) f.At(new Vector3(1.25f*s, 1.05f, -.35f)).Solid(Forge.Column(6, .75f, .75f, -.6f, .7f), .05f); Limb("head", head, stone, pale, moss); var ember = Mine(PilotMats.Of("tor_eye", "#3A2A16", null, 1, 0, .4f, null, 0, 0, "surface", "#FFB765", 4)); f.At(new Vector3(0, 1.0f, -.2f)).Solid(Forge.Block(new Vector3(1.1f, .30f, .9f)), .1f); Part(f, "slit", head, ember); Collide(head, new Vector3(0, 1.3f, 0), new Vector3(4.4f, 4, 4.4f), B); slit = Kit.Child(head, "light", new Vector3(0, .9f, 2.2f)).gameObject.AddComponent<Light>(); slit.type = LightType.Point; slit.color = Kit.Hex("#FFC27A"); slit.range = 9*K; slit.intensity = 1.5f*K; slit.shadows = LightShadows.None;
            for (int i = 0; i < 2; i++)
            {
                thigh[i] = Kit.Child(Space, "thigh"); f.M = Matrix4x4.identity; Bundle(1.7f, 2.3f, -.6f, Thigh+.4f, .8f); Limb("thigh", thigh[i], stone, pale, moss); Collide(thigh[i], new Vector3(0, Thigh*.5f, 0), new Vector3(3.6f, Thigh, 3.6f), B); shin[i] = Kit.Child(Space, "shin"); Bundle(2.3f, 1.6f, -.5f, Shin+.3f, .9f); Limb("shin", shin[i], stone, pale, moss); Collide(shin[i], new Vector3(0, Shin*.5f, 0), new Vector3(3.6f, Shin, 3.6f), B);
                foot[i] = Kit.Child(Space, "foot"); f.At(new Vector3(0, 0, .8f)); Bundle(3.3f, 2.3f, 0, 2.3f, .7f, 1.12f); f.M = Matrix4x4.identity; Limb("foot", foot[i], stone, pale, moss); Collide(foot[i], new Vector3(0, .9f, .8f), new Vector3(5.6f, 1.8f, 6.4f), B); arm[i] = Kit.Child(Space, "arm"); Bundle(1.5f, 1.9f, -.6f, Arm+.4f, .8f); Limb("arm", arm[i], stone, pale, moss); Collide(arm[i], new Vector3(0, Arm*.5f, 0), new Vector3(3, Arm, 3), B);
                fore[i] = Kit.Child(Space, "fore"); Bundle(2.5f, 1.6f, -2.2f, Fore+.3f, 1.2f, .9f); f.Slot = 1; for (int k = 0; k < 4; k++) f.At(new Vector3((k-1.5f)*1.05f, -2.0f, .5f), Quaternion.Euler(8, 0, 0)).Solid(Forge.Column(6, .42f, .60f, -1.5f, .8f), .05f); f.At(new Vector3(i == 0 ? -2 : 2, -.9f, .8f), Quaternion.Euler(14, 0, i == 0 ? -24 : 24)).Solid(Forge.Column(6, .42f, .60f, -1.5f, .8f), .05f); f.M = Matrix4x4.identity; Limb("fore", fore[i], stone, pale, moss); Collide(fore[i], new Vector3(0, Fore*.5f-1.2f, 0), new Vector3(3.8f, Fore+2.4f, 3.6f), B);
            }
            foreach (var t in new[] { hips, chest, head, thigh[0], thigh[1], shin[0], shin[1], foot[0], foot[1], arm[0], arm[1], fore[0], fore[1] }) t.localScale = Vector3.one*K; Snap();
            void Limb(string n, Transform p, params Material[] m) { Part(f, n, p, m); }
        }
        Vector3 Home(int i, float ahead) { Vector3 p = T.position+T.rotation*new Vector3(i == 0 ? 3.9f : -3.9f, 0, 0)*K+Kit.Flat(B.V)*ahead; p.y = B.Field.Ground.Height(p); return p; }
        public override void Snap() { for (int i = 0; i < 2; i++) { at[i] = from[i] = to[i] = Home(i, 0); yaw[i] = B.Yaw; step[i] = 1; hand[i] = T.position+T.rotation*new Vector3(i == 0 ? 9 : -9, 9, 1)*K; } body = T.position+Vector3.up*15*K; Pose(.0001f); }
        protected override void Move(float dt)
        {
            dt = Mathf.Min(dt, .05f); float s = Speed, stride = Mathf.Sqrt(B.Height/1.8f); bool walks = B.Alive && B.Grounded;
            // One foot at a time, a step takes about a second at thirty metres. The next one starts when the place is too far away or the body has turned.
            float time = Mathf.Lerp(.36f, .27f, Mathf.Clamp01(Pace-1))*Mathf.Pow(stride, .62f), want = Mathf.Max(1.6f*K, s*time*.55f);
            if (walks && step[0] >= 1 && step[1] >= 1) { int i = (Home(0, time*.5f)-at[0]).sqrMagnitude > (Home(1, time*.5f)-at[1]).sqrMagnitude ? 0 : 1; if ((Home(i, time*.5f)-at[i]).magnitude > want || Mathf.Abs(Mathf.DeltaAngle(yaw[i], B.Yaw)) > 24) { step[i] = 0; from[i] = at[i]; yawFrom[i] = yaw[i]; shadow[i] = 0; } }
            for (int i = 0; i < 2; i++)
            {
                if (step[i] >= 1) continue; step[i] = Mathf.Min(1, step[i]+dt/time); shadow[i] += dt; to[i] = Home(i, time*(1-step[i])+time*.35f); float k = step[i], go = Kit.Ease(Mathf.InverseLerp(.08f, .86f, k)), high = (k < .55f ? Mathf.Sin(k/.55f*Mathf.PI*.5f) : 1-Mathf.Pow((k-.55f)/.45f, 2.2f))*2.6f*K; at[i] = Vector3.Lerp(from[i], to[i], go)+Vector3.up*high; yaw[i] = Mathf.LerpAngle(yawFrom[i], B.Yaw, go);
                if (step[i] >= 1) { at[i] = to[i]; Down(i, 2.6f*K*2.2f/.45f/time); }   // Speed of the curve above where it ends. Read from the last frame it was anything from nothing to the full speed, and the same step cost 0 or 136 of 400 health.
            }
            Pose(dt); Physics.SyncTransforms();
        }
        /// <summary>The foot is down: first the ground answers, then the sound.</summary>
        void Down(int i, float falling)
        {
            Stamps++; Vector3 p = at[i]+Vector3.up*.05f; B.Quake(.36f); B.Stamp(p, 3.1f*K, Mathf.Min(falling, 14), shadow[i]); Show.Wave(p, 7*K, .7f, new Color(.7f, .66f, .58f)); for (int k = 0; k < 10; k++) { float a = k*.628f; Vector3 d = new Vector3(Mathf.Cos(a), .25f, Mathf.Sin(a)); Fx.Emit(Puff.Dust, p+Kit.Flat(d)*3.2f*K, d, .3f, 2, 3.4f*Mathf.Sqrt(K*3), 1.5f*K+.2f, 1.2f, new Color(.60f, .57f, .52f, .4f)); }
            Sfx.Play("boss_step", p, Mathf.Lerp(.5f, 1.2f, K), Mathf.Lerp(1.2f, .72f, K), 18+30*K); lean += new Vector3(1.6f, 0, i == 0 ? -1.2f : 1.2f);
        }
        void Pose(float dt)
        {
            float t = Time_, dead = B.Alive ? 0 : Kit.Ease(Fallen/(1.5f*Mathf.Sqrt(K*3))); float mid = (at[0].y+at[1].y)*.5f, crouch = Reach_(out var kind)*(kind == 2 ? 4.2f : kind == 1 ? 1.4f : 0); Vector3 want = (at[0]+at[1])*.5f; want.y = Mathf.Min(at[0].y, at[1].y)*.7f+mid*.3f+(15.3f+.18f*Mathf.Sin(t*.8f)-crouch-.35f*Mathf.Clamp01(Pace))*K; want = Vector3.Lerp(want, new Vector3(T.position.x, want.y, T.position.z), .55f); if (dead > 0) want.y = Mathf.Lerp(want.y, T.position.y+4.0f*K, dead); body = Kit.Damp(body, want, 7/Mathf.Sqrt(K*3+.4f), dt);
            Vector3 local = T.InverseTransformDirection(B.V)/Mathf.Max(.1f, B.Plan.Move.Run); Kit.Spring(ref lean, ref leanV, new Vector3(5*local.z+crouch*7.5f, 0, -3*local.x)+T.InverseTransformDirection(new Vector3(Knock.z, 0, -Knock.x))*4/Mathf.Sqrt(B.Height), 1.1f/Mathf.Sqrt(K*2+.4f), .5f, dt); Quaternion turn = Quaternion.Euler(0, B.Yaw, 0), hipTurn = Quaternion.Euler(0, Mathf.LerpAngle(yaw[0], yaw[1], .5f), 0); hips.SetPositionAndRotation(body, hipTurn*Quaternion.Euler(lean.x*.3f, 0, (at[0].y-at[1].y)/K*1.1f));
            Quaternion up = turn*Quaternion.Euler(lean.x+dead*64, 2.2f*Mathf.Sin(t*.5f), lean.z); chest.SetPositionAndRotation(hips.TransformPoint(new Vector3(0, 1.7f, 0)), up); Vector3 look = B.Aim-(chest.TransformPoint(new Vector3(0, 10.4f, 1.2f))); Quaternion face = Quaternion.LookRotation(look.sqrMagnitude > .01f ? look : T.forward), stay = Quaternion.RotateTowards(up, face, 46); head.SetPositionAndRotation(chest.TransformPoint(new Vector3(0, 10.0f, 1.3f)), Kit.Damp(head.rotation, dead > 0 ? up : stay, 3, dt)); slit.intensity = (1.2f+2*Lifted)*K*(1-dead);
            for (int i = 0; i < 2; i++)
            {
                int side = i == 0 ? 1 : -1; foot[i].SetPositionAndRotation(at[i], Quaternion.Euler(step[i] < 1 ? Mathf.Sin(step[i]*Mathf.PI)*(step[i] < .5f ? 16 : -9) : 0, yaw[i], 0)); Vector3 hip = hips.TransformPoint(new Vector3(3.0f*side, -.4f, 0)), ankle = at[i]+Vector3.up*1.9f*K, knee = Joint(hip, ref ankle, Thigh*K, Shin*K, Quaternion.Euler(0, yaw[i], 0)*new Vector3(side*.22f, 0, 1)); Bone(thigh[i], knee, hip, T.forward); Bone(shin[i], ankle, knee, T.forward); Hands(i, side, dt, dead);
            }
        }
        /// <summary>How far a gesture is and which: 1 a blow, 2 into the ground, 3 above the head.</summary>
        float Reach_(out int kind)
        {
            kind = 0; if (Cast.Now == null) return 0; if (Cast.Now.Id == "borrowed_ground") { kind = Cast.Stage == CastStage.Ready ? 2 : 3; return Cast.Stage == CastStage.Ready ? Smooth(0, .75f, Cast.Done) : Cast.Stage == CastStage.Act ? 1 : 1-Cast.Done; } kind = 1; return Lifted;
        }
        void Hands(int i, int side, float dt, float dead)
        {
            float t = Time_, k = Reach_(out int kind); Vector3 sh = chest.TransformPoint(new Vector3(7.5f*side, 6.0f, .2f)), swing = new Vector3(0, 0, Mathf.Sin((step[0] < 1 ? step[0] : 1)*Mathf.PI)*(i == 0 ? -2.6f : 2.6f)+Mathf.Sin((step[1] < 1 ? step[1] : 1)*Mathf.PI)*(i == 0 ? 2.6f : -2.6f)), want = sh+T.rotation*(new Vector3(1.9f*side, -14.6f+.2f*Mathf.Sin(t*.7f+i), 1.6f)+swing)*K; float rate = 5;
            if (kind == 1 && i == 0) { Vector3 aim = Vector3.ClampMagnitude(B.Aim-sh, 14.5f*K); if (Cast.Stage == CastStage.Ready) want = Vector3.Lerp(want, sh+T.rotation*new Vector3(3.5f, 9.5f, -3.5f)*K, k); else want = Vector3.Lerp(want, sh+aim, k); rate = Cast.Stage == CastStage.Ready ? 6 : 22; }
            else if (kind == 2) { Vector3 g = T.position+T.rotation*new Vector3(2.6f*side, 0, 7.5f)*K; g.y = B.Field.Ground.Height(g)+1.0f*K; want = Vector3.Lerp(want, g, k); rate = 9; }
            else if (kind == 3) { float up = Cast.Stage == CastStage.Act ? Kit.Ease(Mathf.InverseLerp(0, .28f, Cast.Done)) : 1, thrown = Cast.Stage == CastStage.Act ? Smooth(.28f, .45f, Cast.Done) : 1; Vector3 over = chest.TransformPoint(new Vector3(3.4f*side, 17.5f, 1)), ahead = sh+Vector3.ClampMagnitude(B.Aim-sh, 14*K)+T.right*side*K; want = Vector3.Lerp(want, Vector3.Lerp(over, ahead, thrown), k*Mathf.Max(.3f, up)); rate = 14; }
            if (dead > 0) want = Vector3.Lerp(want, T.position+T.rotation*new Vector3(8.5f*side, 1.4f, 6)*K, dead); hand[i] = Kit.Damp(hand[i], want, rate/Mathf.Pow(K*3+.4f, .3f), dt)+B.V*dt*.7f; Vector3 h = hand[i], e = Joint(sh, ref h, Arm*K, Fore*K, T.rotation*new Vector3(side*.8f, -.2f, -1)); Bone(arm[i], e, sh, T.forward); Bone(fore[i], h, e, T.forward);
        }
        void Bone(Transform b, Vector3 low, Vector3 high, Vector3 front) { Vector3 y = (high-low).normalized, z = Vector3.ProjectOnPlane(front, y); b.SetPositionAndRotation(low, Quaternion.LookRotation(z.sqrMagnitude > 1e-4f ? z : Vector3.ProjectOnPlane(Vector3.up, y), y)); }
        /// <summary>Between the raised hands: there the borrowed ground hangs before it is thrown.</summary>
        public Vector3 Between => (hand[0]+hand[1])*.5f;
        public override void Hit(Vector3 at_, Vector3 way, float power) { Flash = .35f; knockV += way*power*2.2f*Mathf.Sqrt(K*5); Fx.Emit(Puff.Chip, at_, -way+Vector3.up*.4f, .7f, 5+(int)(8*power), 4, .10f, 1, new Color(.45f, .46f, .47f)); Fx.Emit(Puff.Dust, at_, -way, .6f, 3, 1.4f, .5f, .8f, new Color(.6f, .58f, .54f, .4f)); Sfx.Play("block_break", at_, .5f, .8f, 12); }
        public override void Fall(Vector3 way) { base.Fall(way); Sfx.Play("boss_death", T.position, .8f, 1.1f, 30); }
        public override Vector3 Place(string s) => s == "head" ? head.position+head.forward*2*K : s == "grip_r" ? hand[0] : s == "grip_l" ? hand[1] : s == "chest" || s == "core" ? chest.TransformPoint(new Vector3(0, 4, 2)) : base.Place(s);
        /// <summary>True while the right foot is on its way up, and where it will come down. For the bot.</summary>
        public bool Swings(out Vector3 lands) { lands = to[0]; return step[0] > 0 && step[0] < .4f; }
        /// <summary>Places to stand on, for the bot.</summary>
        public Vector3 Shoulder => chest.TransformPoint(new Vector3(-6.2f, 8.6f, 0)); public Transform Chest => chest; public Transform FootR => foot[0]; public Vector3 Heel(int i) => at[i];
    }
}
