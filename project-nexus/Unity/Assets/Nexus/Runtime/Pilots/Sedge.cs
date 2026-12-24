using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Sedge, a marsh warden of twisted reeds. Walks on four roots that each look for their own place on the ground, carries a cloak of grass and a branch with five
    /// lanterns over the shoulder. The lanterns are what it works with: they leave the branch, swear, and come home.
    /// </summary>
    public sealed class SedgeFigure : Figure
    {
        const int Legs = 4; readonly Vine[] leg = new Vine[Legs], arm = new Vine[2], finger = new Vine[8]; readonly Vector3[] foot = new Vector3[Legs], from = new Vector3[Legs], to = new Vector3[Legs]; readonly float[] step = new float[Legs]; float K, planted; Transform trunk, head, branch; Vector3 lean, leanV;
        public readonly Transform[] Lamps = new Transform[5]; readonly Light[] light = new Light[5]; readonly Vector3[] tip = new Vector3[5], swing = new Vector3[5], swingV = new Vector3[5]; public readonly bool[] Away = new bool[5]; public readonly float[] Bright = { 1, 1, 1, 1, 1 }; int moving = -1; float hands;
        public override float Grip => 4.5f; public override float Turn => 260;

        public override void Build()
        {
            K = B.Height/2.5f; var r = new System.Random(5); float R(float a, float b) => a+(b-a)*(float)r.NextDouble(); var reed = Mine(PilotMats.Reed); var root = Mine(PilotMats.Root); var grass = Mine(PilotMats.Grass); var straw = Mine(PilotMats.Straw); var dark = PilotMats.Dark; var f = new Forge();
            trunk = Kit.Child(Space, "trunk"); trunk.localScale = Vector3.one*K;
            // Trunk: reeds that turn around each other, bound twice.
            for (int i = 0; i < 13; i++)
            {
                float a = i*2.39996f, q = i < 8 ? .15f : .08f, w = 1.5f; f.Random = R(0, 1); f.Slot = i%3 == 0 ? 1 : 0; Vector3 P(float t, float rad) => new Vector3(Mathf.Cos(a+w*t)*rad*(1.05f-.22f*Mathf.Sin(t*Mathf.PI)+.28f*Mathf.Max(0, t-.6f)), -.18f+1.0f*t, Mathf.Sin(a+w*t)*rad*.86f+.10f*t*t);
                f.Tube(new[] { P(0, q*.8f), P(.25f, q), P(.5f, q*.9f), P(.75f, q*1.15f), P(1, q*1.4f) }, t => .066f*(1-.35f*Mathf.Abs(t-.45f)), 8, 14);
            }
            f.Slot = 2; foreach (float y in new[] { .12f, .17f, .50f }) f.At(new Vector3(0, y, .02f), Quaternion.Euler(6, y*300, 5)).Turn(b => new Vector2(.205f+.014f*Mathf.Cos(b*6.283f), .014f*Mathf.Sin(b*6.283f)), 30, 6);
            Part(f, "trunk", trunk, reed, root, Mine(PilotMats.Of("cord", "#C7B48C", "fabric", .1f, 0, .1f)));
            // Cloak: three rows of blades from the shoulders, longer at the back.
            for (int row = 0; row < 4; row++) for (int i = 0; i < 46; i++)
            {
                float a = Mathf.Lerp(-Mathf.PI*.80f, Mathf.PI*.80f, (i+R(.1f, .9f))/46)-Mathf.PI*.5f, back = Mathf.Max(0, -Mathf.Sin(a)), rad = .20f+.055f*row; var o = new Vector3(Mathf.Cos(a)*rad*1.25f, .84f-.09f*row+R(-.03f, .03f), Mathf.Sin(a)*rad+.04f); f.Random = R(0, 1); f.Slot = R(0, 1) < .3f ? 1 : 0;
                f.Blade(o, new Vector3(Mathf.Cos(a)*.85f, .22f, Mathf.Sin(a)*.85f).normalized, new Vector3(Mathf.Cos(a)*.1f, -1.25f, Mathf.Sin(a)*.12f), R(.34f, .52f)+.30f*back, R(.028f, .046f), 6);
            }
            Part(f, "cloak", trunk, grass, straw);
            // Head: a seed pod of overlapping scales with a gap, in the gap it is dark and far behind there is a light.
            head = Kit.Child(trunk, "head", new Vector3(0, .93f, .17f)); f.Turn(b => new Vector2(.105f*Mathf.Sin(b*Mathf.PI), .02f+.27f*b), 18, 12); Part(f, "shade", head, dark);
            for (int i = 0; i < 9; i++)
            {
                float a0 = i*40+20; if (i == 0) continue; float a = (a0-20+90)*Mathf.Deg2Rad; int k = i; f.Random = R(0, 1); f.Slot = i%4 == 1 ? 1 : 0; float lift = (i&1)*.014f, tall = .40f+(i == 4 || i == 5 ? .13f : 0);
                f.Skin((x, y) => { float w = (x-.5f)*.98f*Mathf.Pow(Mathf.Max(0, Mathf.Sin(Mathf.PI*Mathf.Clamp01(.16f+y*.84f))), .7f), rr = .148f*Mathf.Pow(Mathf.Sin(Mathf.PI*Mathf.Clamp01(.13f+y*.78f)), .75f)+lift+.012f*Mathf.Cos((x-.5f)*3); return new Vector3(Mathf.Cos(a+w)*rr, -.02f+tall*y, Mathf.Sin(a+w)*rr*1.06f-.09f*y*y); }, 6, 10, (x, y) => .55f+.45f*Mathf.Sin(x*Mathf.PI), true, false);
            }
            Part(f, "pod", head, reed, straw); f.At(new Vector3(0, .165f, .065f)).Turn(b => new Vector2(.013f*Mathf.Sin(b*Mathf.PI), -.045f*Mathf.Cos(b*Mathf.PI)), 10, 10); Part(f, "gaze", head, Mine(PilotMats.Ember));
            // Branch with places for five lanterns.
            branch = Kit.Child(trunk, "branch", new Vector3(-.10f, .45f, -.20f)); var bow = new[] { new Vector3(0, -.35f, .02f), new Vector3(-.03f, .25f, -.12f), new Vector3(.02f, .82f, -.10f), new Vector3(.22f, 1.16f, .18f), new Vector3(.52f, 1.22f, .52f) }; f.Tube(bow, b => .046f*(1-.72f*b), 9, 26, (a, b) => .006f*Mathf.Sin(a*19+b*40));
            Vector3[] ends = { new Vector3(-.36f, .92f, -.36f), new Vector3(-.30f, 1.20f, .10f), new Vector3(.02f, 1.36f, .32f), new Vector3(.42f, 1.10f, .06f), new Vector3(.60f, 1.17f, .60f) }, roots = { new Vector3(-.02f, .45f, -.13f), new Vector3(0, .72f, -.11f), new Vector3(.11f, 1.02f, .02f), new Vector3(.22f, 1.16f, .18f), new Vector3(.45f, 1.21f, .45f) };
            for (int i = 0; i < 5; i++) { f.Tube(new[] { roots[i], Vector3.Lerp(roots[i], ends[i], .5f)+Vector3.up*.05f, ends[i] }, b => .017f*(1-.6f*b), 6, 8); tip[i] = ends[i]; for (int k = 0; k < 3; k++) { f.Slot = 1; f.Blade(Vector3.Lerp(roots[i], ends[i], .4f+.2f*k), new Vector3(R(-1, 1), R(.1f, 1), R(-1, 1)).normalized, Vector3.down*.5f, R(.09f, .16f), .035f, 4); f.Slot = 0; } } Part(f, "branch", branch, root, grass);
            for (int i = 0; i < 5; i++) { Lamps[i] = Kit.Child(Space, "lamp"); RillFigure.LanternMesh(f, Lamps[i], 1.05f*K); var l = light[i] = Kit.Child(Lamps[i], "light").gameObject.AddComponent<Light>(); l.type = LightType.Point; l.color = Kit.Hex("#FFC27A"); l.range = 2.6f*K; l.intensity = .55f; l.shadows = LightShadows.None; }
            for (int i = 0; i < Legs; i++) leg[i] = new Vine(Space, root, 16, 15, 3, 7, R(0, 1)); for (int i = 0; i < 2; i++) arm[i] = new Vine(Space, reed, 14, 12, 3, 8, R(0, 1)); for (int i = 0; i < 8; i++) finger[i] = new Vine(Space, root, 6, 6); Snap();
        }
        Vector3 Home(int i, float ahead) { float a = (45+90*i)*Mathf.Deg2Rad; Vector3 p = T.position+T.rotation*new Vector3(Mathf.Sin(a)*.52f, 0, Mathf.Cos(a)*.56f)*K+Kit.Flat(B.V)*ahead; p.y = Down(p); return p; }
        float Down(Vector3 p) => Physics.Raycast(p+Vector3.up*1.1f*K, Vector3.down, out var h, 2.4f*K, L.Solid, QueryTriggerInteraction.Ignore) ? h.point.y : T.position.y-.1f*K;
        public override void Snap() { for (int i = 0; i < Legs; i++) { foot[i] = from[i] = to[i] = Home(i, 0); step[i] = 1; } trunk.position = T.position+Vector3.up*1.12f*K; trunk.rotation = T.rotation; for (int i = 0; i < 5; i++) if (!Away[i]) Lamps[i].position = branch.TransformPoint(tip[i])+Vector3.down*.2f*K; }

        protected override void Move(float dt)
        {
            float s = Speed; Vector3 local = T.InverseTransformDirection(Kit.Flat(B.V)); float t = Time_, down = B.Alive ? 0 : Kit.Ease(Fallen/1.1f), kneel = Casting("rootrise") ? Lifted : 0;
            // Legs: the one that is furthest from its place steps first, never two neighbours at once.
            float span = Mathf.Lerp(.26f, .56f, Mathf.Clamp01(Pace))*K, time = Mathf.Lerp(.30f, .17f, Mathf.Clamp01(Pace)); float worst = span; int next = -1; int up = 0; for (int i = 0; i < Legs; i++) if (step[i] < 1) up++;
            for (int i = 0; i < Legs; i++) { if (step[i] < 1 || step[(i+1)%4] < .55f || step[(i+3)%4] < .55f) continue; float d = (Home(i, time*.9f)-foot[i]).magnitude; if (d > worst) { worst = d; next = i; } } if (next >= 0 && up < 2 && B.Grounded && B.Alive) { step[next] = 0; from[next] = foot[next]; }
            float high = 0; for (int i = 0; i < Legs; i++)
            {
                if (step[i] < 1) { step[i] = Mathf.Min(1, step[i]+dt/time); to[i] = Home(i, time*(1-step[i])+.10f); float k = Kit.Ease(step[i]); foot[i] = Vector3.Lerp(from[i], to[i], k)+Vector3.up*Mathf.Sin(k*Mathf.PI)*.20f*K; if (step[i] >= 1) { foot[i] = to[i]; Sfx.Play("step_grass", foot[i], .35f+.3f*Mathf.Clamp01(Pace), .75f, 6); if (Pace > .6f) Fx.Emit(Puff.Dust, foot[i], Vector3.up, .6f, 2, 1, .16f*K, .6f, new Color(.55f, .5f, .4f, .35f)); } }
                else if (!B.Grounded) foot[i] = Kit.Damp(foot[i], T.position+(foot[i]-T.position)*.7f+Vector3.down*.05f, 6, dt); high += foot[i].y/4;
            }
            float height = Mathf.Lerp(1.12f+.018f*Mathf.Sin(t*1.5f)-.05f*Mathf.Clamp01(Pace), .72f, kneel)*K; if (down > 0) height = Mathf.Lerp(height, .22f*K, down); Vector3 pelvis = new Vector3(T.position.x, Mathf.Lerp(T.position.y, high, B.Grounded ? .6f : 0)+height, T.position.z)+Knock*.12f; trunk.position = Kit.Damp(trunk.position, pelvis, 16, dt)+B.V*dt*.6f;
            Kit.Spring(ref lean, ref leanV, new Vector3(local.z/K*2.3f+(kneel*26)-Lifted*(kneel > 0 ? 0 : 7), 0, -local.x/K*2.2f)+T.InverseTransformDirection(new Vector3(Knock.z, 0, -Knock.x))*14, 1.6f, .55f, dt); trunk.rotation = T.rotation*Quaternion.Euler(lean.x+down*78, Mathf.Sin(t*.9f)*2.5f, lean.z+down*12); head.localRotation = Kit.Damp(head.localRotation, Quaternion.Euler(Mathf.Clamp(-Mathf.Asin((B.Aim-head.position).normalized.y)*Mathf.Rad2Deg, -40, 30)*.6f-lean.x*.7f, Mathf.Sin(t*.7f)*7*(1-Mathf.Clamp01(Pace)), Mathf.Sin(t*.5f)*4), 7, dt);
            Vector3 hip = trunk.position+trunk.up*-.06f*K; for (int i = 0; i < Legs; i++) { float a = (45+90*i)*Mathf.Deg2Rad; Vector3 outw = T.rotation*new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a)), h = hip+outw*.10f*K, knee = Vector3.Lerp(h, foot[i], .36f)+outw*.30f*K+Vector3.up*.20f*K; leg[i].Draw(h, knee, Vector3.Lerp(foot[i], h, .16f)+outw*.03f*K, foot[i]+Vector3.down*.02f, .092f*K, .042f*K); }
            Arms(t, s, kneel, down); Lamp(dt);
        }
        void Arms(float t, float s, float kneel, float down)
        {
            bool oath = Casting("lantern_oath"), throws = Cast.Now != null && !oath && kneel == 0; float l = Lifted;
            for (int i = 0; i < 2; i++)
            {
                int side = i == 0 ? 1 : -1; Vector3 sh = trunk.TransformPoint(new Vector3(.25f*side, .76f, .08f)), hand = new Vector3(.46f*side, .02f+.03f*Mathf.Sin(t*1.3f+i), .22f+.10f*Mathf.Sin(Walked/K*1.9f+i*Mathf.PI)*Mathf.Clamp01(Pace)); float curl = .5f;
                if (oath) { hand = Vector3.Lerp(hand, new Vector3(.72f*side, 1.12f, .18f), l); curl = Mathf.Lerp(.5f, .05f, l); } if (kneel > 0) { Vector3 g = trunk.InverseTransformPoint(new Vector3(0, T.position.y+.05f*K, 0)+Kit.Flat(T.position+T.rotation*new Vector3(.36f*side, 0, .55f)*K)); hand = Vector3.Lerp(hand, g, kneel); curl = .15f; }
                if (throws) { float k = Cast.Stage == CastStage.Ready ? -.25f*l : .55f*l; hand = Vector3.Lerp(hand, i == 0 ? new Vector3(.24f, .84f, .55f+k) : new Vector3(-.42f, .46f, .30f), l); curl = Cast.Stage == CastStage.Ready ? .8f : .05f; }
                Vector3 h = trunk.TransformPoint(hand), e = Joint(sh, ref h, .46f*K, .50f*K, trunk.TransformDirection(new Vector3(side*.8f, -.6f, -.7f))); if (down > 0) { h.y = Mathf.Max(h.y, T.position.y+.05f); } arm[i].Draw(sh, Vector3.Lerp(sh, e, 1.05f), Vector3.Lerp(h, e, .75f), h, .056f*K, .034f*K);
                Vector3 dir = (h-e).normalized, x = Vector3.Cross(dir, trunk.up).normalized, y = Vector3.Cross(x, dir); if (kneel > .5f) dir = Vector3.down*.4f+trunk.forward*.6f; for (int k = 0; k < 4; k++) { float a = (k-1.5f)*.5f; Vector3 d = (dir+x*a*.8f+(k == 0 ? y*.5f : Vector3.zero)).normalized, bend = (y*-side*0+Vector3.down*curl*.5f+dir).normalized; finger[i*4+k].Draw(h, h+d*.07f*K, h+(d*.13f+bend*.02f)*K, h+(d*.15f+bend*.07f)*K, .017f*K, .005f*K); }
            }
        }
        void Lamp(float dt)
        {
            for (int i = 0; i < 5; i++)
            {
                light[i].intensity = Bright[i]*.8f; if (Away[i]) continue; Vector3 hook = branch.TransformPoint(tip[i]), want = hook+Vector3.down*.20f*K, p = Lamps[i].position; if ((p-hook).sqrMagnitude > 4*K*K) { p = Vector3.MoveTowards(p, want, dt*14*K); Lamps[i].position = p; continue; }
                swingV[i] += (Vector3.down*9.8f-swingV[i]*1.3f)*dt; p += swingV[i]*dt; Vector3 d = p-hook; float len = .17f*K; if (d.magnitude > .001f) { Vector3 q = hook+d.normalized*len; if ((q-p).magnitude > len) q = Vector3.MoveTowards(p, q, 12*dt); swingV[i] = Vector3.ClampMagnitude(swingV[i]+(q-p)/Mathf.Max(dt, .004f)*.9f, 6); p = q; } Lamps[i].position = p; Lamps[i].rotation = Quaternion.FromToRotation(Vector3.up, (hook-p).normalized)*Quaternion.Euler(0, B.Yaw+i*50, 0);
            }
        }
        /// <summary>Where a lantern hangs when it is at home.</summary>
        public Vector3 Hook(int i) => branch.TransformPoint(tip[i])+Vector3.down*.17f*K;
        public override void Hit(Vector3 at, Vector3 way, float power) { base.Hit(at, way, power); for (int i = 0; i < 5; i++) swingV[i] += way*3*power; Fx.Emit(Puff.Chip, at, -way+Vector3.up*.5f, .7f, 4+(int)(6*power), 3, .05f, .8f, new Color(.62f, .58f, .34f)); Sfx.Play("cloth", at, .6f, .8f, 8); }
        public override Vector3 Place(string s) => s == "head" ? head.position+trunk.up*.2f*K : s == "grip_r" ? trunk.TransformPoint(new Vector3(.24f, .84f, .7f)) : s == "legs" ? T.position : trunk.position+trunk.up*.4f*K;
    }
}
