using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Tessel, a cube that stands on its corner: one heart, six faces, twelve edges, eight corners, never more and never less. Everything it does is a new order of the
    /// same 27 pieces. It rolls over its own corners, becomes a wheel when it hurries, opens like a flower for a gesture and lends its edges to a cage.
    /// </summary>
    public sealed class TesselFigure : Figure
    {
        const int N = 27; const float S = .43f, Edge = .56f;
        readonly Transform[] t = new Transform[N]; readonly Vector3[] p = new Vector3[N], v = new Vector3[N], home = new Vector3[N], away = new Vector3[N], away_ = new Vector3[N]; readonly Quaternion[] q = new Quaternion[N], homeQ = new Quaternion[N]; readonly float[] len = new float[N];
        static readonly Quaternion Stand = Quaternion.FromToRotation(Vector3.one, Vector3.up); Quaternion roll = Stand; float wheel, wheelTurn, open, K; Vector3 axis = Vector3.right; Transform core; float centre;
        // ---- the cage of Closing Figure
        bool caged; PilotBody prey; Vector3 cageAt; float cageR, cageShut, cageTurn; int solid; Light glow;
        public override float Grip => 5; public override float Turn => 300;

        public override void Build()
        {
            K = B.Height/2.1f; var chalk = Mine(PilotMats.Chalk); var dark = Mine(PilotMats.Basalt); var brass = Mine(PilotMats.Brass); var f = new Forge(); int n = 0; core = Kit.Child(T, "order");
            // Heart: a small solid of twenty sides, held by a ring of brass.
            f.Solid(Forge.Stone(new System.Random(3), Vector3.one*.17f, 18, .02f), .012f); f.Slot = 1; f.Turn(b => new Vector2(.215f+.018f*Mathf.Cos(b*Mathf.PI*2), .018f*Mathf.Sin(b*Mathf.PI*2)), 40, 8); Set(n++, Part(f, "heart", Space, Mine(PilotMats.Heart), brass), Vector3.zero, Quaternion.identity);
            foreach (var d in new[] { Vector3.right, Vector3.left, Vector3.up, Vector3.down, Vector3.forward, Vector3.back })
            {
                // Face: a plate with a sunken field and a turned boss in the middle, all along its own y.
                f.Random = n*.13f%1; f.Solid(Forge.Column(4, .385f, .36f, -.045f, .045f, .5f), .016f); f.Slot = 1; f.At(Vector3.up*.05f, Quaternion.Euler(0, 0, 0)).Solid(Forge.Column(4, .21f, .17f, -.02f, .025f, .5f), .01f); f.Slot = 2; f.At(Vector3.up*.07f).Turn(b => new Vector2(.075f*Mathf.Cos(b*Mathf.PI*.5f), .03f*Mathf.Sin(b*Mathf.PI*.5f)), 20, 6);
                Set(n++, Part(f, "face", Space, chalk, dark, brass), d*S, Quaternion.FromToRotation(Vector3.up, d));
            }
            for (int a = 0; a < 3; a++) for (int k = 0; k < 4; k++)
            {
                // Edge: a slim beam with brass shoes, along its own y.
                Vector3 along = Vector3.zero, o = Vector3.zero; along[a] = 1; o[(a+1)%3] = (k & 1) == 0 ? -1 : 1; o[(a+2)%3] = (k & 2) == 0 ? -1 : 1; f.Random = n*.17f%1; f.Solid(Forge.Column(4, .078f, .078f, -Edge*.42f, Edge*.42f), .014f); f.Slot = 1; foreach (int e in new[] { -1, 1 }) f.At(Vector3.up*e*Edge*.45f).Solid(Forge.Column(4, .088f, .088f, -.03f, .03f), .01f);
                Set(n++, Part(f, "edge", Space, dark, brass), o*S, Quaternion.LookRotation(o.normalized, along));
            }
            for (int k = 0; k < 8; k++) { var d = new Vector3((k & 1) == 0 ? -1 : 1, (k & 2) == 0 ? -1 : 1, (k & 4) == 0 ? -1 : 1); f.Random = k*.11f; var b = Forge.Block(Vector3.one*.098f); f.Solid(Forge.Cut(b, d, .13f), .013f); Set(n++, Part(f, "corner", Space, chalk), d*S, Quaternion.identity); }
            glow = Kit.Child(t[0], "light").gameObject.AddComponent<Light>(); glow.type = LightType.Point; glow.color = Kit.Hex("#8FE6D2"); glow.range = 2.4f*K; glow.intensity = 1.4f; glow.shadows = LightShadows.None; centre = .95f*K; Snap();
        }
        void Set(int i, Transform x, Vector3 at, Quaternion r) { t[i] = x; home[i] = at; homeQ[i] = r; x.localScale = Vector3.one*K; len[i] = 1; }
        public override void Snap() { for (int i = 0; i < N; i++) { p[i] = T.position+Vector3.up*centre+roll*home[i]*K; v[i] = Vector3.zero; q[i] = roll*homeQ[i]; } }

        protected override void Move(float dt)
        {
            Vector3 flat = Kit.Flat(B.V); float s = flat.magnitude; bool hurry = B.Run && Pace > 1.15f && B.Grounded && Cast.Now == null; wheel = Mathf.MoveTowards(wheel, hurry ? 1 : 0, dt*3.2f); open = Kit.Damp(open, Cast.Now != null && !caged ? Lifted : B.Grounded ? 0 : .35f, 9, dt);
            if (s > .2f) { axis = Vector3.Cross(Vector3.up, flat/s); roll = Quaternion.AngleAxis(s*dt/(.62f*K)*Mathf.Rad2Deg, axis)*roll; wheelTurn += s*dt/(.92f*K)*Mathf.Rad2Deg; }
            // At rest it finds the nearest corner to stand on and turns slowly on it.
            else { Vector3 down = Vector3.down, best = Vector3.zero; float m = -9; for (int k = 0; k < 8; k++) { Vector3 c = roll*home[19+k].normalized; if (Vector3.Dot(c, down) > m) { m = Vector3.Dot(c, down); best = c; } } roll = Quaternion.Slerp(Quaternion.identity, Quaternion.FromToRotation(best, down), 1-Mathf.Exp(-4*dt))*Quaternion.AngleAxis(9*dt, Vector3.up)*roll; }
            // The middle is as high as the lowest corner needs, so the cube really touches the ground while it rolls.
            float low = 0; for (int k = 0; k < 8; k++) low = Mathf.Max(low, -(roll*home[19+k]).y); float high = Mathf.Lerp((low+.12f)*K+(s < .2f ? .13f*K*(1+.35f*Mathf.Sin(Time_*1.7f)) : 0), 1.0f*K, Mathf.Max(wheel, open)); if (!B.Alive) high = .3f*K; centre = Kit.Damp(centre, high, 18, dt);
            Vector3 mid = T.position+Vector3.up*centre+Knock*.25f; Quaternion look = Quaternion.LookRotation(Vector3.ProjectOnPlane(B.Aim-mid, Vector3.up).sqrMagnitude > .1f ? B.Aim-mid : T.forward), run = Quaternion.LookRotation(flat.sqrMagnitude > .04f ? flat : T.forward);
            if (caged) Cage(dt); glow.intensity = 1.2f+1.4f*Lifted+Flash;
            for (int i = 0; i < N; i++)
            {
                if (caged && i >= 7) continue; Vector3 to = roll*home[i]; Quaternion face = roll*homeQ[i]; float breathe = 1+.025f*Mathf.Sin(Time_*2+i*.3f); to *= breathe;
                if (caged) { to *= .52f; }
                if (wheel > 0) { Wheel(i, out var w, out var r); float k = Kit.Ease(wheel); to = Vector3.Lerp(to, run*w, k); face = Quaternion.Slerp(face, run*r, k); }
                if (open > 0) { Flower(i, out var w, out var r); float k = Kit.Ease(open); to = Vector3.Lerp(to, look*w, k); face = Quaternion.Slerp(face, look*r, k); }
                // Whatever a hit has knocked out of the order finds its place again by itself.
                Kit.Spring(ref away[i], ref away_[i], Vector3.zero, 1.5f, .5f, dt); Vector3 goal = mid+(to+away[i])*K;
                if (!B.Alive) { v[i] += Vector3.down*14*dt; p[i] += v[i]*dt; float g = B.Field.Ground.Height(p[i])+.09f*K; if (p[i].y < g) { p[i].y = g; v[i] *= .4f; v[i].y = Mathf.Abs(v[i].y)*.5f; } q[i] = Quaternion.AngleAxis(v[i].magnitude*60*dt, axis+Vector3.one*.1f*i)*q[i]; }
                else { p[i] = i == 0 ? goal : Kit.Damp(p[i], goal, 26-wheel*4, dt)+B.V*dt*.72f; q[i] = Kit.Damp(q[i], face, 24, dt); }
                t[i].SetPositionAndRotation(p[i], q[i]); if (len[i] != 1 && !caged) { len[i] = Mathf.MoveTowards(len[i], 1, dt*5); t[i].localScale = new Vector3(1, len[i], 1)*K; }
            }
        }
        /// <summary>Edges are the tread, corners the spokes, faces the hub.</summary>
        void Wheel(int i, out Vector3 at, out Quaternion r)
        {
            if (i == 0) { at = Vector3.zero; r = Quaternion.Euler(0, 0, 90); return; }
            if (i < 7) { float a = ((i-1)%3*120+wheelTurn)*Mathf.Deg2Rad, x = i < 4 ? .2f : -.2f; at = new Vector3(x, Mathf.Cos(a)*.27f, Mathf.Sin(a)*.27f); r = Quaternion.Euler(0, 0, x > 0 ? -90 : 90); return; }
            if (i < 19) { float d = (i-7)*30+wheelTurn, a = d*Mathf.Deg2Rad; at = new Vector3(0, Mathf.Cos(a)*.92f, Mathf.Sin(a)*.92f); r = Quaternion.Euler(d, 0, 0)*Quaternion.Euler(0, 0, 90); return; }
            { float d = (i-19)*45+wheelTurn, a = d*Mathf.Deg2Rad; at = new Vector3((i & 1) == 0 ? .1f : -.1f, Mathf.Cos(a)*.62f, Mathf.Sin(a)*.62f); r = Quaternion.Euler(d, 0, 0); }
        }
        /// <summary>Opened towards the aim: faces as petals, edges as a crown behind them, corners in front of the heart.</summary>
        void Flower(int i, out Vector3 at, out Quaternion r)
        {
            float spin = Time_*70; if (i == 0) { at = Vector3.forward*.1f; r = Quaternion.Euler(90, 0, 0); return; }
            if (i < 7) { float d = (i-1)*60+spin*.4f; var z = Quaternion.Euler(0, 0, d); at = z*new Vector3(0, .62f, .04f); r = z*Quaternion.Euler(62, 0, 0); return; }
            if (i < 19) { float d = (i-7)*30-spin*.7f; var z = Quaternion.Euler(0, 0, d); at = z*new Vector3(0, .96f, -.2f); r = z*Quaternion.Euler(-24, 0, 0); return; }
            { float d = (i-19)*45+spin; var z = Quaternion.Euler(0, 0, d); at = z*new Vector3(0, .27f, .42f); r = z*Quaternion.Euler(0, 0, 45); }
        }

        // ---- Closing Figure
        public override void Read(in Cue c)
        {
            if (c.Def.Id != "closing_figure") return;
            if (c.Kind == CueKind.Act) { caged = true; prey = c.To as PilotBody; cageR = c.Radius; cageShut = 0; solid = 0; cageTurn = 0; }
            else if (c.Kind == CueKind.Beat) { solid = Mathf.Min(2, solid+1); Sfx.Play("platform_pad", cageAt, .7f, .8f+.18f*solid, 10); }
            else if (c.Kind == CueKind.End) cageShut = 1;
            else if (c.Kind == CueKind.Idle || c.Kind == CueKind.Broken) caged = false;
        }
        static readonly Vector3[] cube = Corners(), octa = { Vector3.up, Vector3.down, Vector3.right, Vector3.left, Vector3.forward, Vector3.back }, tetra = { new Vector3(1, 1, 1), new Vector3(-1, -1, 1), new Vector3(-1, 1, -1), new Vector3(1, -1, -1) };
        static readonly int[,] octaE = { { 0, 2 }, { 0, 3 }, { 0, 4 }, { 0, 5 }, { 1, 2 }, { 1, 3 }, { 1, 4 }, { 1, 5 }, { 2, 4 }, { 4, 3 }, { 3, 5 }, { 5, 2 } }, tetraE = { { 0, 1 }, { 0, 2 }, { 0, 3 }, { 1, 2 }, { 1, 3 }, { 2, 3 } };
        static Vector3[] Corners() { var c = new Vector3[8]; for (int k = 0; k < 8; k++) c[k] = new Vector3((k & 1) == 0 ? -1 : 1, (k & 2) == 0 ? -1 : 1, (k & 4) == 0 ? -1 : 1); return c; }
        void Cage(float dt)
        {
            if (prey && prey.Alive) cageAt = prey.Center; if (cageShut > 0) cageShut += dt; float shut = cageShut > 0 ? Mathf.Clamp01((cageShut-1)/.13f) : 0, back = Cast.Stage == CastStage.After ? Kit.Ease(Mathf.InverseLerp(.45f, 1, Cast.Done)) : 0;
            float r = Mathf.Lerp(cageR*(1.02f-.1f*solid), cageR*.1f, shut*shut); cageTurn += dt*(30+solid*60+shut*300); Quaternion w = Quaternion.Euler(cageTurn*.35f, cageTurn, 0);
            for (int i = 7; i < N; i++)
            {
                Vector3 a, b; int e = i-7;
                if (i < 19)
                {
                    if (solid == 0) { int ax = e/4, k = e%4; a = b = Vector3.zero; a[ax] = -1; b[ax] = 1; a[(ax+1)%3] = b[(ax+1)%3] = (k & 1) == 0 ? -1 : 1; a[(ax+2)%3] = b[(ax+2)%3] = (k & 2) == 0 ? -1 : 1; a *= .5774f; b *= .5774f; }
                    else if (solid == 1) { a = octa[octaE[e, 0]]; b = octa[octaE[e, 1]]; }
                    else { a = tetra[tetraE[e%6, 0]]*.5774f*1.2f; b = tetra[tetraE[e%6, 1]]*.5774f*1.2f; if (e >= 6) { a = -a; b = -b; } }
                    a = cageAt+w*a*r; b = cageAt+w*b*r; Vector3 d = b-a; float want = d.magnitude/(Edge*K)*.93f; len[i] = Kit.Damp(len[i], Mathf.Max(.2f, want), 16, dt);
                    Go(i, (a+b)*.5f, Quaternion.LookRotation(Vector3.Cross(d, w*Vector3.one).normalized, d.normalized), back, dt);
                }
                else { int k = i-19; a = solid == 0 ? cube[k]*.5774f : solid == 1 ? octa[k%6] : (k < 4 ? tetra[k] : -tetra[k-4])*.69f; len[i] = 1; Go(i, cageAt+w*a*r, w, back, dt); }
            }
        }
        void Go(int i, Vector3 at, Quaternion r, float back, float dt)
        {
            if (back > 0) { at = Vector3.Lerp(at, T.position+Vector3.up*centre+roll*home[i]*K, back); r = Quaternion.Slerp(r, roll*homeQ[i], back); len[i] = Mathf.Lerp(len[i], 1, back); }
            // Pieces leave one after the other, that is what makes it readable.
            float rate = Mathf.Lerp(6, 20, Mathf.Clamp01(Cast.T*3-(i%12)*.05f)); p[i] = Kit.Damp(p[i], at, Cast.Stage == CastStage.Act ? rate : 34, dt); q[i] = Kit.Damp(q[i], r, 18, dt); t[i].SetPositionAndRotation(p[i], q[i]); t[i].localScale = new Vector3(1, len[i], 1)*K;
        }
        public Vector3 CageAt => cageAt;

        public override void Hit(Vector3 at, Vector3 way, float power)
        {
            base.Hit(at, way, power); Vector3 mid = T.position+Vector3.up*centre; for (int i = 1; i < N; i++) { Vector3 d = p[i]-mid; float near = Mathf.Clamp01(1.2f-(p[i]-at).magnitude/(1.1f*K)); away_[i] += (way*3+d.normalized*3.5f+Random.insideUnitSphere*2)*near*Mathf.Min(1.6f, power+.3f)*2.2f; }
        }
        public override void Fall(Vector3 way) { base.Fall(way); caged = false; for (int i = 0; i < N; i++) { v[i] = way*2+Random.insideUnitSphere*3+Vector3.up*2; } }
        public override void Leap() { for (int i = 1; i < N; i++) away_[i] += Vector3.down*2.5f; }
        public override void Land(float speed) { for (int i = 1; i < N; i++) away_[i] += (roll*home[i]).normalized*Mathf.Min(6, speed*.5f); }
        public override Vector3 Place(string socket) => socket == "core" ? t[0].position : base.Place(socket);
    }
}
