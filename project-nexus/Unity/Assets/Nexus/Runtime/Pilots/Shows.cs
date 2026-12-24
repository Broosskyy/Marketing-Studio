using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Picture and sound of the abilities. A show reads the cues of one cast and draws them. It cannot change the fight: without it the same numbers come out.
    /// Each has the same six moments: it announces itself, begins, beats, ends, leaves something behind and clears up.
    /// </summary>
    public sealed class Shows
    {
        public readonly PilotField F; readonly List<Show> live = new List<Show>(); public Transform Root;
        /// <summary>Share of sunlight left and how far the shadows are turned, see the eclipse. PilotCam lays it on the sun after the sky has set it.</summary>
        public float Dim = 1, Astray;
        static readonly Dictionary<string, Func<Show>> made = new Dictionary<string, Func<Show>>
        {
            { "lantern_oath", () => new LanternShow() }, { "rootrise", () => new RootShow() }, { "stitchline", () => new StitchShow() }, { "closing_figure", () => new FigureShow() }, { "small_eclipse", () => new EclipseShow() }, { "borrowed_ground", () => new GroundShow() },
            { "undertow", () => new WaveShow() }, { "thousand_errands", () => new ErrandShow() }, { "loud_little", () => new BellShow() }, { "strike", () => new StrikeShow() },
        };
        public Shows(PilotField f) { F = f; Root = Kit.Child(f.transform, "shows"); }
        public int Live => live.Count;
        public void Read(in Cue c)
        {
            if (c.Kind == CueKind.Ready)
            {
                var s = made.TryGetValue(c.Def.Id, out var x) ? x() : new PlainShow(); s.F = F; s.By = c.By as PilotBody; s.Def = c.Def; s.W = Sizes.Width(c.By.Height); s.Root = Kit.Child(Root, c.Def.Id); s.At = PilotField.U(c.At); s.Way = PilotField.U(c.Way); s.Prey = c.To as PilotBody; live.Add(s); s.Begin();
            }
            // The newest show of this caster and ability. A field goes on after its caster has long begun something else.
            for (int i = live.Count-1; i >= 0; i--) if (ReferenceEquals(live[i].By, c.By) && live[i].Def == c.Def) { live[i].Hear(c); break; }
        }
        public void Tick(float dt)
        {
            Dim = Mathf.MoveTowards(Dim, 1, dt*1.4f); Astray = Mathf.MoveTowards(Astray, 0, dt*17);
            for (int i = live.Count-1; i >= 0; i--) if (!live[i].Tick_(dt)) { live[i].Clear(); live.RemoveAt(i); }
        }
        /// <summary>Somebody left the field: what they cast is gone, and nothing looks for them any more.</summary>
        public void Forget(PilotBody b) { for (int i = live.Count-1; i >= 0; i--) { if (ReferenceEquals(live[i].Prey, b)) live[i].Prey = null; if (ReferenceEquals(live[i].By, b)) { live[i].Clear(); live.RemoveAt(i); } } }
        public void Clear() { foreach (var s in live) s.Clear(); live.Clear(); Dim = 1; Astray = 0; }
    }

    public abstract class Show
    {
        public PilotField F; public PilotBody By, Prey; public AbilityDef Def; public Transform Root; public Vector3 At, Way; public float W = 1;
        protected float T, StageT, Done; protected CastStage Stage = CastStage.Ready; protected bool Gone; float length = .01f; protected float Leave = 1.5f; readonly List<Vine> vines = new List<Vine>();
        public virtual void Begin() { } protected virtual void Act(in Cue c) { } protected virtual void Beat(in Cue c) { } protected virtual void End(in Cue c) { } protected virtual void Hit(in Cue c) { } protected virtual void Other(in Cue c) { } protected virtual void Tick(float dt) { }
        /// <summary>The cast ended before it acted: everything goes home at once.</summary>
        protected virtual void Broken() { }
        /// <summary>A field keeps its show alive until it is over.</summary>
        protected virtual bool Waits => false;
        public void Hear(in Cue c)
        {
            switch (c.Kind)
            {
                case CueKind.Ready: length = Def.Ready*Sizes.Time(c.By.Height); break;
                case CueKind.Act: Go(CastStage.Act, Def.Act); At = PilotField.U(c.At); Way = PilotField.U(c.Way); Act(c); break;
                case CueKind.Beat: Beat(c); break;
                case CueKind.End: Go(CastStage.After, Mathf.Max(.05f, Def.After*Sizes.Time(c.By.Height))); End(c); break;
                case CueKind.Broken: if (Stage != CastStage.After) { Broken(); Gone = true; Go(CastStage.After, .1f); Leave = Mathf.Min(Leave, .3f); } break;
                case CueKind.Idle: break;
                case CueKind.Hit: Hit(c); break;
                default: Other(c); break;
            }
        }
        void Go(CastStage s, float l) { Stage = s; StageT = 0; length = Mathf.Max(.01f, l); }
        public bool Tick_(float dt) { T += dt; StageT += dt; Done = Mathf.Clamp01(StageT/length); Tick(dt); return Waits || Stage != CastStage.After || StageT < Leave; }
        public virtual void Clear() { foreach (var v in vines) v.Drop(); vines.Clear(); if (Root) UnityEngine.Object.Destroy(Root.gameObject); }

        // ---- helpers
        protected Vine Line(Material m, int along = 12, int around = 7, float strands = 0, float twist = 0) { var v = new Vine(Root, m, along, around, strands, twist, UnityEngine.Random.value); v.On = false; vines.Add(v); return v; }
        protected Vector3 Floor(Vector3 p) { p.y = F.Ground.Height(p); return p; }
        protected Transform Make(Forge f, string n, params Material[] m) { var t = f.Make(n, Root, m); f.Clear(); return t; }
        protected static float Over(float a, float b, float v) => Mathf.Clamp01(Mathf.InverseLerp(a, b, v));
        protected static readonly Color Dust = new Color(.68f, .64f, .57f, .42f);
        protected static float R(float a, float b) => UnityEngine.Random.Range(a, b);
        /// <summary>A push along the ground: a ring and dust. Fx.Shock also draws a dome, and that shape belongs to shields.</summary>
        internal static void Wave(Vector3 p, float radius, float life, Color c)
        {
            p.y += .05f; Fx.Ring(p, Vector3.up, radius*.1f, radius, life, c, c*.5f, .16f); Fx.Ring(p, Vector3.up, radius*.05f, radius*.7f, life*1.3f, c*.6f, c*.3f, .4f); int n = Profiles.Now.Tier > 1 ? 14 : 7;
            for (int k = 0; k < n; k++) { Vector3 d = Quaternion.Euler(0, k*360f/n+R(-8, 8), 0)*Vector3.forward; Fx.Emit(Puff.Dust, p+d*radius*.25f, d+Vector3.up*.12f, .08f, 1, radius*1.3f, radius*.28f, 1.1f, new Color(.78f, .73f, .65f, .45f)); }
        }
        /// <summary>Pieces of stone with weight, that bounce, lie for a while and go.</summary>
        protected void Shards(Vector3 p, int n, float size, float speed, Material m, float life = 6)
        {
            for (int i = 0; i < n; i++)
            {
                var o = new GameObject("shard").transform; o.position = p+UnityEngine.Random.insideUnitSphere*size*2; o.rotation = UnityEngine.Random.rotation; o.localScale = Vector3.one*size*R(.5f, 1.2f); o.gameObject.AddComponent<MeshFilter>().sharedMesh = ShardMesh(i%4); o.gameObject.AddComponent<MeshRenderer>().sharedMaterial = m;
                Vector3 d = UnityEngine.Random.insideUnitSphere; d.y = Mathf.Abs(d.y)+.5f; Debris.Throw(o, d.normalized*speed*R(.5f, 1.1f), life*R(.7f, 1.2f), 30*size);
            }
        }
        static readonly Mesh[] shards = new Mesh[4];
        protected static Mesh ShardMesh(int i) { if (shards[i]) return shards[i]; var f = new Forge(); if (i < 2) f.Solid(Forge.Column(6, .5f, .5f, -.5f-.3f*i, .5f, .5f), .05f); else f.Solid(Forge.Stone(new System.Random(i), Vector3.one*.5f, 9), .04f); return shards[i] = f.Build("shard"); }
    }

    /// <summary>Whatever has no show of its own still has to be readable.</summary>
    public sealed class PlainShow : Show
    {
        public override void Begin() => Fx.Ring(By.transform.position, Vector3.up, .4f*W, 1.4f*W, .4f, Fx.Amber*.6f, Fx.Amber*.3f);
        Vector3 last;
        protected override void Act(in Cue c) { last = By.Figure.Out; Sfx.Play(Def.Aim == Targeting.Self ? "shield_up" : "shockwave", By.Center, .7f, 1.1f, 12); if (Def.Aim == Targeting.Around) Wave(Floor(By.transform.position), Def.Radius*W, .45f, Fx.Amber*.7f); if (By.Shield > 0) Fx.Shell(By.Center, By.Height*.7f, By.Height*.62f, .8f, Fx.Teal*.4f, Fx.Teal*.2f); }
        protected override void Hit(in Cue c) { Vector3 p = PilotField.U(c.At); if (c.Part.Spread == Spread.Chain) { if (c.Index == 0) last = By.Figure.Out; Fx.Lightning(last, p, .08f*W, Fx.White, Fx.Teal); last = p; Sfx.Play("emp", p, .5f, 1.2f, 12); } else Fx.Hit(p, -PilotField.U(c.Way), Ground.Stone, Mathf.Clamp(c.Amount/25, .4f, 2)); }
    }

    /// <summary>A blow. A giant moves the ground with it, a small being only dust.</summary>
    public sealed class StrikeShow : Show
    {
        public override void Begin() { Leave = .4f; Sfx.Play("swing_heavy", By.Figure.Out, .7f, 1.25f/Mathf.Max(.7f, Sizes.Time(By.Height)), 8); }
        protected override void Act(in Cue c) { if (By.Height < 5) return; Vector3 p = Floor(By.transform.position+Kit.Flat(Way).normalized*(By.Radius+2.2f*W)); Wave(p, 2.6f*W, .5f, Dust*1.4f); By.Quake(.5f); Shards(p+Vector3.up*.2f, 7, .16f*W, 5*Mathf.Sqrt(W), PilotMats.Basalt); Sfx.Play("hammer_slam", p, .9f, .8f, 16); }
        protected override void Hit(in Cue c) { Vector3 p = PilotField.U(c.At); Fx.Emit(Puff.Dust, p, -PilotField.U(c.Way), .6f, 3, 2, .3f*W, .5f, Dust); Sfx.Play("block", p, .6f, .8f, 8); Sfx.Play("swing", p, .5f, .8f, 8); By.Field.Eye.Shake(p, .15f, 14); }
    }

    /// <summary>Magic: five lamps leave their branch, stand in a ring, are joined by lines and swear. What stays is the ring, cut into the stone.</summary>
    public sealed class LanternShow : Show
    {
        readonly Transform[] lamp = new Transform[5]; readonly Vector3[] from = new Vector3[5]; readonly bool[] lit = new bool[5]; readonly Vine[] star = new Vine[5], round = new Vine[5]; SedgeFigure own; float R0, turn; Vector3 mid; Light warm; Transform cut; Material cutM; static readonly float[] tone = { .75f, .84f, 1, 1.12f, 1.26f }; bool home;
        public override void Begin()
        {
            Leave = 6; mid = By.transform.position; R0 = Def.Radius*W; own = By.Figure as SedgeFigure; turn = By.Yaw; var f = new Forge();
            for (int i = 0; i < 5; i++) { if (own != null) { lamp[i] = own.Lamps[i]; own.Away[i] = true; } else { lamp[i] = Kit.Child(Root, "lamp"); lamp[i].position = By.Figure.Out; RillFigure.LanternMesh(f, lamp[i], 1.05f*W); } from[i] = lamp[i].position; star[i] = Line(PilotMats.Ember, 12, 5); round[i] = Line(PilotMats.Ember, 14, 5); }
            warm = Kit.Child(Root, "warm").gameObject.AddComponent<Light>(); warm.type = LightType.Point; warm.color = Kit.Hex("#FFB867"); warm.range = R0*1.9f; warm.intensity = 0; warm.shadows = LightShadows.None; Sfx.Play("cloth", mid, .7f, .7f, 8);
        }
        /// <summary>The inner edge of a leaf between two lanterns: it leaves both towards the middle and turns before it gets there.</summary>
        void Vein(Vector3 a, Vector3 n, out Vector3 va, out Vector3 vn) { Vector3 m = mid; m.y = 0; Vector3 fa = m-a, fn = m-n; fa.y = fn.y = 0; va = a+fa*.92f; vn = n+fn*.92f; }
        Vector3 Post(int i, float r) { float a = (turn+i*72)*Mathf.Deg2Rad; return Floor(mid+new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a))*r); }
        protected override void Tick(float dt)
        {
            if (home) { After(dt); return; } if (Stage == CastStage.Act) turn += dt*(16+44*Done*Done);
            for (int i = 0; i < 5; i++)
            {
                float k = Stage == CastStage.Ready ? Kit.Ease(Over(i*.10f, .52f+i*.12f, Done)) : 1; Vector3 post = Post(i, R0)+Vector3.up*(.95f+.10f*Mathf.Sin(T*3+i))*Mathf.Sqrt(W), arc = Vector3.Lerp(from[i], post, k)+Vector3.up*Mathf.Sin(k*Mathf.PI)*1.3f*W+Vector3.Cross(Vector3.up, (post-from[i]).normalized)*Mathf.Sin(k*Mathf.PI)*1.1f*W; lamp[i].position = arc; lamp[i].rotation = Quaternion.Euler(Mathf.Sin(T*4+i)*7, turn*2+i*40, Mathf.Cos(T*3.4f+i)*7);
                if (k > .985f && !lit[i]) { lit[i] = true; if (own != null) own.Bright[i] = 4; Sfx.Play("checkpoint", post, .55f, tone[i], 14); Fx.Ring(Post(i, R0), Vector3.up, .1f, 1.1f*W, .5f, Fx.Amber*.8f, Fx.Amber*.3f, .12f); Fx.Emit(Puff.Glow, post, Vector3.up, .8f, 7, 1.6f, .05f*W, .7f, Fx.Amber*.8f); }
            }
            float draw = Stage == CastStage.Act ? Kit.Ease(StageT/.55f) : 0, pulse = 1+.35f*Mathf.Sin(T*11); warm.transform.position = mid+Vector3.up*1.6f*W; warm.intensity = (Stage == CastStage.Ready ? Done*1.2f : 2.2f+.5f*pulse)*W;
            for (int i = 0; i < 5; i++)
            {
                Vector3 a = Post(i, R0)+Vector3.up*.10f, n = Post(i+1, R0)+Vector3.up*.10f; Vein(a, n, out var va, out var vn); star[i].Draw(a, va, vn, n, .016f*W*pulse, .016f*W*pulse, draw); Vector3 m = Post(0, 0); Vector3 o = ((a+n)*.5f-m); o.y = 0; Vector3 bow = o*.27f; round[i].Draw(a, Vector3.Lerp(a, n, .3f)+bow, Vector3.Lerp(a, n, .7f)+bow, n, .022f*W, .022f*W, draw);
            }
            if (Stage == CastStage.Act && Kit.Chance(dt*36)) { float a = R(0, 6.28f), r = Mathf.Sqrt(R(0, 1))*R0; Fx.Emit(Puff.Glow, Floor(mid+new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a))*r)+Vector3.up*.1f, Vector3.up, .1f, 1, 1.1f*W, .045f*W, 1.3f, Fx.Amber*.7f); }
        }
        protected override void Act(in Cue c) { Sfx.Play("shield_up", mid, .8f, .8f, 16); foreach (var b in F.Bodies_) if (b.Side == By.Side && b.Alive && (b.transform.position-mid).magnitude < R0+b.Radius) Fx.Shell(b.Center, b.Height*.75f, b.Height*.62f, .55f, Fx.Amber*.28f, Fx.Amber*.14f); }
        protected override void Other(in Cue c)
        {
            if (c.Kind != CueKind.Healed) return; Vector3 to = PilotField.U(c.At); int near = 0; for (int i = 1; i < 5; i++) if ((lamp[i].position-to).sqrMagnitude < (lamp[near].position-to).sqrMagnitude) near = i; Fx.Beam(lamp[near].position, to, .05f*W, .34f, Fx.Amber*.7f, Fx.Amber*.25f);
            // Healing sinks and settles, it does not burst.
            Fx.Emit(Puff.Glow, to+Vector3.up*c.To.Height*.65f, Vector3.down, .35f, 5, .9f*W, .045f*W, .9f, Kit.Hex("#FFE0A0", 1.1f), c.To.Radius); Sfx.Play("heal", to, .22f, 1.2f, 10, .3f);
        }
        protected override void Hit(in Cue c) => Fx.Emit(Puff.Glow, PilotField.U(c.At), PilotField.U(c.Way), .4f, 9, 6, .06f*W, .5f, Fx.Amber);
        protected override void End(in Cue c)
        {
            home = true; float r = 7*W; Fx.Ring(Floor(mid)+Vector3.up*.1f, Vector3.up, R0*.8f, r*1.05f, .42f, Fx.Amber*1.5f, Fx.Amber*.5f, .10f); Wave(Floor(mid), r, .5f, Dust*1.6f); Fx.Light(mid+Vector3.up*W, Kit.Hex("#FFC27A"), 26*W, r*2.4f, .35f); F.Eye.Shake(mid, .5f, r*4); Sfx.Play("shockwave", mid, .95f, .95f, 22); Sfx.Play("swing_heavy", mid, .7f, .7f, 14);
            // The oath is cut into the stone and cools down.
            var f = new Forge(); int n = 0; for (int k = 0; k < 40; k++) { float a = k*9*Mathf.Deg2Rad; Vector3 p = Floor(mid+new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a))*R0); f.At(p-F.transform.position+Vector3.up*.012f, Quaternion.Euler(0, -k*9, 0)).Solid(Forge.Block(new Vector3(.028f, .012f, R0*.082f)), .004f); n++; }
            for (int i = 0; i < 5; i++)
            {
                Vector3 a = Post(i, R0), b = Post(i+1, R0); Vein(a, b, out var va, out var vb); Vector3 On(float s) { float o = 1-s; return o*o*o*a+3*o*o*s*va+3*o*s*s*vb+s*s*s*b; } const int parts = 18;
                for (int k = 0; k < parts; k++) { Vector3 p = On(k/(float)parts), q = On((k+1f)/parts); f.At(Floor((p+q)*.5f)-F.transform.position+Vector3.up*.012f, Quaternion.LookRotation(Kit.Flat(q-p))).Solid(Forge.Block(new Vector3(.020f, .010f, (q-p).magnitude*.46f)), .004f); }
            }
            cutM = new Material(PilotMats.Ember); cut = Make(f, "cut", cutM); cut.position = F.transform.position; warm.intensity = 0; if (own != null) for (int i = 0; i < 5; i++) own.Bright[i] = .05f;
        }
        void After(float dt)
        {
            float k = 1-Over(0, 3.2f, StageT); if (cutM) cutM.SetColor(Kit.EmissionId, Kit.Hex("#FF8E3C")*(k*k*4.5f)); if (cut) cut.position = F.transform.position+Vector3.down*.03f*Over(4.4f, 6, StageT); for (int i = 0; i < 5; i++) { star[i].On = round[i].On = false; }
            if (StageT < 1.1f) { for (int i = 0; i < 5; i++) { lamp[i].position += Vector3.down*dt*.25f; lamp[i].rotation *= Quaternion.Euler(dt*20, dt*60, 0); if (Kit.Chance(dt*7)) Fx.Emit(Puff.Smoke, lamp[i].position+Vector3.up*.1f, Vector3.up, .2f, 1, .5f, .16f*W, 1.1f, new Color(.6f, .58f, .54f, .22f)); } return; }
            if (own != null) for (int i = 0; i < 5; i++) { own.Away[i] = false; own.Bright[i] = Mathf.MoveTowards(own.Bright[i], 1, dt*.7f); } else for (int i = 0; i < 5; i++) lamp[i].gameObject.SetActive(false);
        }
        protected override void Broken() { home = true; if (own != null) for (int i = 0; i < 5; i++) { own.Away[i] = false; own.Bright[i] = 1; } }
        public override void Clear() { if (own != null) for (int i = 0; i < 5; i++) { own.Away[i] = false; own.Bright[i] = 1; } if (cutM) UnityEngine.Object.Destroy(cutM); base.Clear(); }
    }

    /// <summary>Growth: a root runs under the stone to the aim, nine come up, hold and throw. Young shoots stay in the cracks.</summary>
    public sealed class RootShow : Show
    {
        readonly Vine[] root = new Vine[9]; readonly Vector3[] a = new Vector3[9], tip = new Vector3[9]; readonly float[] late = new float[9]; Vine run; Vector3 start; Transform shoots; float tight, whip, reach, ground; Vector3 held; float heldR = .5f, heldH = 1;
        public override void Begin()
        {
            Leave = 9; start = Floor(By.transform.position); run = Line(PilotMats.Root, 26, 12, 3, 9); for (int i = 0; i < 9; i++) root[i] = Line(PilotMats.Root, 18, 15, 3, 8); reach = Def.Radius*W; Sfx.Play("block_break", start, .7f, .55f, 12); Fx.Emit(Puff.Dust, start, Vector3.up, .8f, 6, 1.4f, .4f*W, .9f, Dust);
        }
        protected override void Act(in Cue c)
        {
            At = Floor(At); var t = Nearest(); held = t ? t.transform.position : At; heldR = t ? t.Radius : .5f; heldH = t ? Mathf.Min(t.Height, 3.4f*W) : 1.4f*W; for (int i = 0; i < 9; i++) { float w = i*40+R(-9, 9), r = (i%3 == 0 ? .9f : .5f)*reach; a[i] = Floor(At+Quaternion.Euler(0, w, 0)*Vector3.forward*Mathf.Max(r, heldR*1.4f)); late[i] = i%3*.07f+R(0, .05f); }
            Wave(At, reach*.8f, .4f, Dust*1.3f); Shards(At+Vector3.up*.2f, 9, .15f*W, 4.5f*Mathf.Sqrt(W), PilotMats.Basalt); F.Eye.Shake(At, .4f, 30); Sfx.Play("crate_break", At, .9f, .6f, 16); Sfx.Play("boom_small", At, .5f, .6f, 16);
        }
        PilotBody Nearest() { PilotBody b = null; float m = reach+2; foreach (var x in F.Bodies_) if (x.Side != By.Side && x.Alive) { float d = Kit.Flat(x.transform.position-At).magnitude-x.Radius; if (d < m) { m = d; b = x; } } return b; }
        protected override void Beat(in Cue c) { tight = 1; Fx.Emit(Puff.Chip, held+Vector3.up*heldH*.5f, Vector3.up, .9f, 5, 2.6f, .05f*W, .7f, new Color(.45f, .36f, .24f), heldR); Sfx.Play("cloth", held, .9f, .5f, 12); }
        protected override void Hit(in Cue c) { if (c.Index == 0) Sfx.Play("servo", PilotField.U(c.At), .3f, .5f, 8); }
        protected override void End(in Cue c)
        {
            whip = 1; Fx.Emit(Puff.Dust, At, Vector3.up, .3f, 9, 4*Mathf.Sqrt(W), .5f*W, 1, Dust, reach*.4f); Sfx.Play("swing_heavy", At, 1, .6f, 16); Sfx.Play("crate_break", At, .7f, .8f, 16); var f = new Forge();
            for (int i = 0; i < 26; i++) { Vector3 p = Floor(At+Quaternion.Euler(0, R(0, 360), 0)*Vector3.forward*Mathf.Sqrt(R(0, 1))*reach); f.At(p-At); int n = UnityEngine.Random.Range(3, 7); for (int k = 0; k < n; k++) { Vector3 d = new Vector3(R(-.5f, .5f), 1, R(-.5f, .5f)).normalized; f.Random = R(0, 1); f.Blade(Vector3.zero, d, new Vector3(d.x, -.25f, d.z), R(.14f, .34f)*Mathf.Sqrt(W), .032f, 4); } } shoots = Make(f, "shoots", PilotMats.Grass); shoots.position = At; shoots.localScale = new Vector3(1, .01f, 1);
        }
        protected override void Tick(float dt)
        {
            tight = Mathf.MoveTowards(tight, 0, dt*4); whip = Mathf.MoveTowards(whip, 0, dt*1.7f); Vector3 goal = Floor(Stage == CastStage.Ready && By.Foe ? By.Foe.transform.position : At); if (Stage == CastStage.Ready) At = goal; float sink = Stage == CastStage.After ? Kit.Ease(Over(.5f, 2.3f, StageT)) : 0;
            // The running root breaks the surface like the back of a fish.
            float far = Stage == CastStage.Ready ? Kit.Ease(Done) : 1; Vector3 low = Vector3.down*(.10f+sink*.5f)*W, side = Vector3.Cross(Vector3.up, (At-start).normalized)*1.1f*W; run.Draw(start+low, Floor(Vector3.Lerp(start, At, .33f))+side+Vector3.up*.10f*W+low, Floor(Vector3.Lerp(start, At, .67f))-side+Vector3.up*.10f*W+low, At+low, .11f*W, .19f*W, far); if (Stage == CastStage.Ready && Kit.Chance(dt*40)) { Vector3 h = Floor(Vector3.Lerp(start, At, far)); Fx.Emit(Puff.Dust, h, Vector3.up, .7f, 2, 1.6f, .28f*W, .7f, Dust, .3f); Fx.Emit(Puff.Chip, h, Vector3.up, .5f, 2, 3, .05f*W, .7f, new Color(.42f, .44f, .46f)); }
            if (Stage == CastStage.Ready) return; if (Prey == null) { var t = Nearest(); if (t && t.Alive) held = t.transform.position; }
            for (int i = 0; i < 9; i++)
            {
                float grow = Stage == CastStage.Act ? Kit.OutBack(Over(late[i], late[i]+.22f, StageT)) : 1; Vector3 outw = Kit.Flat(a[i]-held).normalized, turn = Vector3.Cross(Vector3.up, outw)*(i%2 == 0 ? 1 : -1); float close = heldR*(1.15f-.16f*tight), h = heldH*(.55f+.13f*(i%4)); bool guard = i%3 == 0;
                Vector3 want = guard ? held+outw*(heldR+.4f*W)+Vector3.up*(heldH*1.05f+.4f*W) : held+(-outw*.5f+turn*.85f).normalized*close+Vector3.up*h; if (whip > 0) want += (Vector3.up*1.7f+outw*.8f)*W*Mathf.Sin(whip*Mathf.PI); tip[i] = tip[i].sqrMagnitude < 1 ? want : Kit.Damp(tip[i], want, 16, dt); Vector3 b = a[i]+Vector3.up*(guard ? .9f*heldH : .5f*heldH)+outw*.35f*W, c = guard ? tip[i]+outw*.3f*W+Vector3.up*.3f*W : held+(outw*.6f+turn*.9f).normalized*close*1.5f+Vector3.up*(h+.1f); Vector3 down = Vector3.down*sink*(heldH+1.2f*W);
                root[i].Draw(a[i]+Vector3.down*.25f*W, b+down*.6f, c+down, tip[i]+down, (guard ? .17f : .12f)*W*(1+.12f*tight), .022f*W, Mathf.Clamp(grow, 0, 1), .05f*W, T*2+i); if (sink >= 1) root[i].On = false;
            }
            if (shoots) shoots.localScale = new Vector3(1, Kit.OutBack(Over(.35f, 1.5f, StageT))*(1-Kit.Ease(Over(7.6f, 9, StageT)))+.001f, 1); if (sink >= 1) run.On = false;
        }
    }

    /// <summary>Technology: a needle flies from one to the next and pulls a live thread behind it, then the thread is drawn tight. Cut ends and spent needles stay.</summary>
    public sealed class StitchShow : Show
    {
        readonly List<PilotBody> row = new List<PilotBody>(); readonly List<float> offs = new List<float>(); readonly Vine[] thread = new Vine[6]; readonly List<Transform> needles = new List<Transform>(); Transform needle; Material live; float bright, tight, cutT = -1; const float Hop = .055f; int passed = -1; AudioSource hum; static Mesh pin;
        public override void Begin()
        {
            Leave = 6; live = new Material(PilotMats.Heart); live.SetColor(Kit.EmissionId, Kit.Hex("#9BE8FF")*2); for (int i = 0; i < 6; i++) thread[i] = Line(live, 16, 5); if (!pin) { var f = new Forge(); f.Tube(new[] { new Vector3(0, 0, -.28f), new Vector3(0, 0, .1f), new Vector3(0, 0, .28f) }, b => .003f+.02f*Mathf.Sin(b*Mathf.PI*.93f), 8, 12); pin = f.Build("pin"); } needle = Pin(); needle.gameObject.SetActive(false); Sfx.Play("reload_in", By.Figure.Out, .8f, 1.3f, 8); Sfx.Play("charge_arclight", By.Figure.Out, .5f, 1.5f, 10);
        }
        Transform Pin() { var t = Kit.Child(Root, "needle"); t.gameObject.AddComponent<MeshFilter>().sharedMesh = pin; t.gameObject.AddComponent<MeshRenderer>().sharedMaterial = PilotMats.Of("steel", "#9DA4A8", null, 1, 1, .82f); t.localScale = Vector3.one*W*1.2f; return t; }
        protected override void Hit(in Cue c) { if (c.Part.When == When.Start && c.To is PilotBody b && !row.Contains(b)) { row.Add(b); offs.Add(R(-.18f, .18f)); } }
        protected override void Act(in Cue c) { needle.gameObject.SetActive(true); bright = 1; Sfx.Play("shot_helix", By.Figure.Out, .8f, 1.3f, 14); Fx.Flare(By.Figure.Out, .7f*W, .12f, Kit.Hex("#9BE8FF", 2), Kit.Hex("#5FB8E8", 1)); }
        protected override void Beat(in Cue c) { bright = 1; for (int i = 0; i < row.Count && i < 3; i++) Fx.Emit(Puff.Spark, Knot(i+1), Vector3.up, .9f, 3, 5, .03f*W, .3f, Kit.Hex("#BFF0FF", 2)); Sfx.Play("emp", row.Count > 0 && row[0] ? row[0].Center : At, .28f, 1.8f+.1f*c.Index, 10); }
        protected override void End(in Cue c)
        {
            tight = 1; bright = 2; for (int i = 1; i <= row.Count; i++) { Vector3 p = Knot(i); Fx.Lightning(p, Knot(i-1), .05f*W, Kit.Hex("#E6FBFF", 2), Kit.Hex("#6CC8F0", 1.4f), .16f, 1); Fx.Emit(Puff.Spark, p, Vector3.up, .9f, 9, 8, .04f*W, .45f, Kit.Hex("#BFF0FF", 2)); } Sfx.Play("chain", At, .9f, 1.3f, 16); Sfx.Play("emp", At, .8f, 1, 16); F.Eye.Shake(At, .25f, 24);
        }
        Vector3 Knot(int i) { if (i == 0) return By ? By.Figure.Out : At; var b = row[Mathf.Min(row.Count, i)-1]; return b ? b.Center+Vector3.up*b.Height*offs[Mathf.Min(row.Count, i)-1] : At; }
        protected override void Tick(float dt)
        {
            bright = Kit.Damp(bright, .35f, 5, dt); live.SetColor(Kit.EmissionId, Kit.Hex("#7FD8FF")*(1+5*bright)); if (Stage == CastStage.Ready) { if (Kit.Chance(dt*22)) Fx.Emit(Puff.Spark, By.Figure.Out, Way, .9f, 1, 3, .025f*W, .2f, Kit.Hex("#BFF0FF", 2)); needle.position = By.Figure.Out; return; }
            float k = Stage == CastStage.Act ? StageT/Hop : 99; int at = Mathf.Min(row.Count, Mathf.FloorToInt(k)); if (at > passed) { for (int i = Mathf.Max(1, passed+1); i <= at; i++) { Vector3 p = Knot(i), d = (p-Knot(i-1)).normalized; Fx.Flare(p, .5f*W, .1f, Kit.Hex("#D8F6FF", 2), Kit.Hex("#6CC8F0", 1)); Fx.Emit(Puff.Spark, p, d, .35f, 8, 9, .035f*W, .35f, Kit.Hex("#BFF0FF", 2)); Sfx.Play("blade_hit", p, .55f, 1.3f+.12f*i, 10, .01f); } passed = at; }
            bool cut = Stage == CastStage.After && StageT > .22f; if (cut && cutT < 0) { cutT = T; needle.gameObject.SetActive(false); for (int i = 1; i <= row.Count; i++) Leftover(Knot(i)); }
            for (int i = 0; i < 6; i++)
            {
                if (i >= row.Count || i > at || cut) { thread[i].On = false; continue; } Vector3 a = Knot(i), b = Knot(i+1); float g = i < at ? 1 : k-at; Vector3 mid = (a+b)*.5f; float sag = (a-b).magnitude*.10f*(1-tight), shake = .06f*bright*(1-tight); Vector3 s = Vector3.down*sag+UnityEngine.Random.insideUnitSphere*shake; thread[i].Draw(a, Vector3.Lerp(a, mid, .7f)+s, Vector3.Lerp(b, mid, .7f)+s, b, .011f*W*(1+bright*.8f), .011f*W*(1+bright*.8f), g);
                if (i == at) { needle.position = Vector3.Lerp(a, b, g); if ((b-a).sqrMagnitude > .01f) needle.rotation = Quaternion.LookRotation(b-a); }
            }
            if (at >= row.Count && row.Count > 0 && !cut) { var d = Knot(row.Count)-Knot(row.Count-1); needle.position = Knot(row.Count)+d.normalized*.3f*W; if (d.sqrMagnitude > .01f) needle.rotation = Quaternion.LookRotation(d); }
            for (int i = 0; i < needles.Count; i++) if (needles[i]) needles[i].localScale = Vector3.one*W*1.1f*(1-Over(4.8f, 6, StageT));
        }
        void Leftover(Vector3 p)
        {
            Vector3 g = Floor(p+Kit.Flat(UnityEngine.Random.insideUnitSphere)*1.1f*W); var t = Pin(); t.position = g+Vector3.up*.16f*W; t.rotation = Quaternion.LookRotation(Vector3.down+UnityEngine.Random.insideUnitSphere*.35f); needles.Add(t); for (int k = 0; k < 7; k++) Fx.Emit(Puff.Spark, p+UnityEngine.Random.insideUnitSphere*.3f, Vector3.down, .6f, 1, 1.4f, .035f*W, 1.1f, Kit.Hex("#8FDFFF", 1.6f));
        }
        public override void Clear() { if (live) UnityEngine.Object.Destroy(live); base.Clear(); }
    }

    /// <summary>Geometry: the pieces are those of the caster, see TesselFigure. This adds the drawing before, the cuts at every change and the closing itself.</summary>
    public sealed class FigureShow : Show
    {
        readonly Vine[] plan = new Vine[12]; Transform scar; Material scarM; Material chalk;
        public override void Begin() { Leave = 6; chalk = new Material(PilotMats.Heart); chalk.SetColor(Kit.EmissionId, Kit.Hex("#E9E2D0")*.9f); for (int i = 0; i < 12; i++) plan[i] = Line(chalk, 2, 4); Sfx.Play("platform_pad", By.transform.position, .8f, .6f, 10); }
        Vector3 Mid => Prey ? Prey.Center : At;
        protected override void Tick(float dt)
        {
            float r = Def.Radius*W*.577f; bool on = Stage == CastStage.Ready || Stage == CastStage.Act && StageT < .3f; float thin = Stage == CastStage.Act ? 1-StageT/.3f : 1; for (int i = 0; i < 12; i++) { if (!on) { plan[i].On = false; continue; } int ax = i/4, k = i%4; Vector3 a = Vector3.zero; a[ax] = -1; a[(ax+1)%3] = (k & 1) == 0 ? -1 : 1; a[(ax+2)%3] = (k & 2) == 0 ? -1 : 1; Vector3 b = a; b[ax] = 1; Vector3 p = Mid+a*r, q = Mid+b*r; plan[i].Draw(p, Vector3.Lerp(p, q, .33f), Vector3.Lerp(p, q, .67f), q, .008f*W*thin, .008f*W*thin, Stage == CastStage.Ready ? Over(i*.055f, i*.055f+.4f, Done) : 1); }
            if (scarM) scarM.SetColor(Kit.EmissionId, Kit.Hex("#8FE6D2")*(3.5f*Mathf.Pow(1-Over(0, 2.6f, StageT), 2))); if (scar) scar.position = Floor(At)+Vector3.down*.03f*Over(4.4f, 6, StageT);
        }
        protected override void Beat(in Cue c)
        {
            // Every new order cuts once through the middle: straight, thin and very short.
            Vector3 m = Mid; float r = Def.Radius*W*.9f; for (int i = 0; i < 3; i++) { Vector3 d = Quaternion.Euler(c.Index*31+i*120, i*60+c.Index*47, 0)*Vector3.forward; Fx.Beam(m-d*r, m+d*r, .022f*W, .16f, Kit.Hex("#F4EEDF", 2.4f), Kit.Hex("#8FE6D2", 1)); } Fx.Emit(Puff.Chip, m, Vector3.up, 1, 6, 4, .05f*W, .7f, new Color(.8f, .76f, .68f), .3f); Sfx.Play("blade_hit", m, .6f, .9f+.2f*c.Index, 12);
        }
        protected override void End(in Cue c)
        {
            At = Mid; Fx.Warp(At, 5*W, .35f, .10f); Fx.Light(At, Kit.Hex("#CFF5E8"), 22*W, 12*W, .22f); for (int i = 0; i < 10; i++) { Vector3 d = Quaternion.Euler(i*36, i*73, 0)*Vector3.forward; Fx.Beam(At+d*.2f*W, At+d*R(2.4f, 3.6f)*W, .026f*W, .20f, Kit.Hex("#FFF9EC", 2.6f), Kit.Hex("#8FE6D2", 1.2f)); } Fx.Emit(Puff.Chip, At, Vector3.up, 1, 22, 9*Mathf.Sqrt(W), .07f*W, 1, new Color(.82f, .78f, .70f), .3f); Wave(Floor(At), 2.8f*W, .4f, Dust*1.5f); F.Eye.Shake(At, .45f, 30); Sfx.Play("glass_break", At, .9f, .75f, 16); Sfx.Play("hammer_slam", At, .9f, 1.1f, 18);
            // The shadow of the solid stays in the stone: a triangle and its three heights.
            var f = new Forge(); float r = 2.0f*W; for (int i = 0; i < 6; i++) { bool side = i < 3; Vector3 p = Quaternion.Euler(0, i*120, 0)*Vector3.forward*r, q = side ? Quaternion.Euler(0, i*120+120, 0)*Vector3.forward*r : -p*.5f; int parts = 7; for (int k = 0; k < parts; k++) { Vector3 s = Floor(At+Vector3.Lerp(p, q, (k+.5f)/parts))-Floor(At); f.At(s+Vector3.up*.012f, Quaternion.LookRotation(q-p)).Solid(Forge.Block(new Vector3(side ? .026f : .012f, .012f, (q-p).magnitude/parts*.49f)), .004f); } } scarM = new Material(PilotMats.Dark); scar = Make(f, "scar", scarM); scar.position = Floor(At);
        }
        public override void Clear() { if (scarM) UnityEngine.Object.Destroy(scarM); if (chalk) UnityEngine.Object.Destroy(chalk); base.Clear(); }
    }

    /// <summary>
    /// Cosmos: a disc stands in the light, the picture bends around it, stones forget their weight. When the light comes back it comes back all at once, and for some
    /// seconds the shadows still point somewhere else.
    /// </summary>
    public sealed class EclipseShow : Show
    {
        const int N = 46; readonly Transform[] stone = new Transform[N]; readonly Vector3[] p = new Vector3[N], v = new Vector3[N]; readonly float[] s = new float[N]; Transform disc, crown; Material crownM; Vector3 centre; bool field, burst, waits = true; float open, burstT, lens; AudioSource hum; float size;
        protected override bool Waits => waits && !Gone;
        public override void Begin()
        {
            Leave = 5; size = 1.05f*W; if (By.Foe) At = Floor(By.Foe.transform.position); else At = Floor(At); centre = At+Vector3.up*(3.6f*W+.6f); disc = Kit.Child(Root, "disc"); disc.gameObject.AddComponent<MeshFilter>().sharedMesh = Fx.Sphere; var m = PilotMats.Of("void", "#020204", null, 1, 0, 0); disc.gameObject.AddComponent<MeshRenderer>().sharedMaterial = m; disc.localScale = Vector3.zero; disc.position = centre;
            var c = Fx.Surface(Root, Fx.Quad, 4, Kit.Hex("#FFF1D8", 3.2f), Kit.Hex("#FFB867", 1.1f), new Vector4(.10f, 0, 0, 0)); crown = c.transform; crownM = c.sharedMaterial; crown.position = centre; crown.localScale = Vector3.zero;
            for (int i = 0; i < N; i++) { var t = stone[i] = Kit.Child(Root, "stone"); t.gameObject.AddComponent<MeshFilter>().sharedMesh = ShardMesh(i%4); t.gameObject.AddComponent<MeshRenderer>().sharedMaterial = i%5 == 0 ? PilotMats.Chalk : PilotMats.Basalt; s[i] = R(.08f, .26f)*W; p[i] = Floor(At+Quaternion.Euler(0, R(0, 360), 0)*Vector3.forward*Mathf.Sqrt(R(.02f, 1))*Def.Radius*W)+Vector3.up*s[i]*.2f; t.position = p[i]; t.rotation = UnityEngine.Random.rotation; t.localScale = Vector3.zero; }
            hum = Sfx.Loop("gravity_well", Root, 18); hum.transform.position = centre; Sfx.Play("gravity_well", At, .8f, .7f, 20);
        }
        protected override void Act(in Cue c) { At = Floor(At); Vector3 d = At+Vector3.up*(3.6f*W+.6f)-centre; centre += d; for (int i = 0; i < N; i++) p[i] += d; }
        protected override void Other(in Cue c)
        {
            if (c.Kind == CueKind.FieldOn) field = true;
            if (c.Kind != CueKind.FieldOff) return; field = false; burst = true; waits = false; StageT = 0; float r = 7*W; Fx.Light(centre, Kit.Hex("#FFF2DC"), 60*W, r*4, .5f); Fx.Flare(centre, 7*W, .22f, Kit.Hex("#FFF6E6", 3), Kit.Hex("#FFC98A", 1.2f)); Fx.Ring(centre, Vector3.up, 1, r*1.5f, .5f, Kit.Hex("#FFF1D8", 2.6f), Kit.Hex("#FFB867", .8f), .05f); Fx.Beam(centre+Vector3.up*26*W, At, .5f*W, .3f, Kit.Hex("#FFF6E6", 2.6f), Kit.Hex("#FFC98A", 1)); Wave(At, r, .6f, Dust*1.8f); F.Shows.Astray = 62; F.Eye.Shake(At, .8f, 60); Sfx.Play("boom_big", centre, .9f, .85f, 26); Sfx.Play("sonic_boom", centre, .8f, .8f, 26);
            for (int i = 0; i < N; i++) v[i] = (p[i]-centre).normalized*R(7, 15)*Mathf.Sqrt(W)+Vector3.up*R(1, 5);
        }
        protected override void Tick(float dt)
        {
            float want = burst ? 0 : Stage == CastStage.Ready ? .22f*Done : 1; open = Kit.Damp(open, want, burst ? 30 : 6, dt); disc.position = centre; disc.localScale = Vector3.one*size*2*open; crown.position = centre; crown.rotation = Quaternion.LookRotation(centre-Cam.Position); crown.localScale = Vector3.one*size*2.9f*open*(1+.03f*Mathf.Sin(T*17)); if (!burst) { F.Shows.Dim = Mathf.Min(F.Shows.Dim, Mathf.Lerp(1, .22f, open)); if (hum) hum.volume = .5f*open*Sfx.Effects; } else if (hum) hum.volume = 0;
            if (field && (lens -= dt) < 0) { lens = .5f; Fx.Lens(centre, size*6.5f, .62f, .8f); }
            for (int i = 0; i < N; i++)
            {
                float rise = Stage == CastStage.Ready ? Over(.2f, 1, Done) : 1; stone[i].localScale = Vector3.one*s[i]*(burst ? 1-Over(3.6f, 5, StageT) : Mathf.Min(1, rise*3));
                if (burst) { v[i].y -= 14*dt; p[i] += v[i]*dt; float g = F.Ground.Height(p[i])+s[i]*.35f; if (p[i].y < g) { p[i].y = g; v[i] = new Vector3(v[i].x*.55f, Mathf.Abs(v[i].y)*.32f, v[i].z*.55f); if (v[i].magnitude < .6f) v[i] = Vector3.zero; } }
                else
                {
                    // First they tremble, then they fall upwards in a slow whirl that grows narrower.
                    if (Stage == CastStage.Ready) { stone[i].position = p[i]+UnityEngine.Random.insideUnitSphere*.03f*W*Done; continue; } Vector3 d = p[i]-centre, flat = Kit.Flat(d); Vector3 orbit = Vector3.Cross(Vector3.up, flat.normalized)*(2.2f+2.4f/(1+flat.magnitude))*Mathf.Sqrt(W); float lift = Mathf.Clamp((centre.y-p[i].y)*.9f, -2, 2.4f)*(.4f+(i%7)*.12f); Vector3 goal = orbit-flat.normalized*(flat.magnitude > size*1.7f ? .8f : -1)+Vector3.up*lift; v[i] = Kit.Damp(v[i], goal, 1.6f, dt); p[i] += v[i]*dt;
                }
                stone[i].position = p[i]; stone[i].Rotate(v[i]*dt*38, Space.World);
            }
        }
        public override void Clear() { if (crownM) UnityEngine.Object.Destroy(crownM); base.Clear(); }
    }

    /// <summary>Creation and destruction: a piece of the ground is lifted out, thrown, and lies where it lands. Hole and heap weigh the same.</summary>
    public sealed class GroundShow : Show
    {
        Transform ball; Vector3 from, last; float kg, size = 1; bool thrown, crumbled;
        public override void Begin() { Leave = 1.6f; from = By.transform.position; Sfx.Play("crate_break", from, .6f, .5f, 16); }
        protected override void Other(in Cue c)
        {
            if (c.Kind != CueKind.Matter) return; if (c.Part.Do == Do.Take) { kg = c.Amount; if (kg <= 0) return; from = Floor(PilotField.U(c.At)); size = Mathf.Clamp(Mathf.Pow(kg/2600f*.75f/Mathf.PI, 1/3f)*1.12f, .15f, 4); var f = new Forge(); var r = new System.Random(4); float pitch = Mathf.Clamp(size*.42f, .12f, .9f); int n = Mathf.CeilToInt(size/pitch)+1; for (int b = -n; b <= n; b++) for (int a = -n; a <= n; a++) { float x = (a+((b & 1) != 0 ? .5f : 0))*pitch, z = b*pitch*.866f, d = x*x+z*z; if (d > size*size) continue; float h = Mathf.Sqrt(size*size-d); f.Random = (float)r.NextDouble(); f.Slot = f.Random < .25f ? 1 : 0; f.At(new Vector3(x, 0, z)).Solid(Forge.Column(6, pitch*.56f, pitch*.56f, -h*(.8f+.3f*(float)r.NextDouble()), h*(.8f+.3f*(float)r.NextDouble()), .5f), pitch*.05f); } ball = Make(f, "piece", PilotMats.Basalt, PilotMats.Of("tor_pale", "#8E8573", "limestone", 4, 0, .3f, "#B8AE98", .5f)); ball.position = last = from; Wave(from, size*2.6f, .5f, Dust*1.6f); Shards(from+Vector3.up*.3f, 8, .14f*W, 4, PilotMats.Basalt, 4); F.Eye.Shake(from, .5f, 40); Sfx.Play("boom_small", from, .9f, .55f, 20); Sfx.Play("block_break", from, 1, .5f, 18); }
        }
        protected override void Tick(float dt)
        {
            if (Stage == CastStage.Ready) { if (Kit.Chance(dt*26*Done)) { Vector3 p = Floor(from+Kit.Flat(UnityEngine.Random.insideUnitSphere)*2.2f*W); Fx.Emit(Puff.Dust, p, Vector3.up, .5f, 1, 1.4f, .4f*W, .8f, Dust); Fx.Emit(Puff.Chip, p, Vector3.up, .4f, 1, 3, .05f*W, .6f, new Color(.42f, .44f, .46f)); } return; }
            if (!ball) return; if (Stage == CastStage.Act)
            {
                Vector3 over = By.Figure is TorFigure t ? t.Between+Vector3.up*size*.7f : By.transform.position+Vector3.up*(By.Height+size*1.15f+.25f); float up = Kit.OutBack(Over(0, .36f, Done)), go = Over(.42f, 1, Done); Vector3 at = Vector3.Lerp(from, over, up); if (go > 0) { if (!thrown) { thrown = true; Sfx.Play("swing_heavy", over, 1, .55f, 20); } float g = go; Vector3 a = over, b = At+Vector3.up*size*.4f; at = Vector3.Lerp(a, b, g)+Vector3.up*(4*g*(1-g)*Mathf.Max(1, (b-a).magnitude*.14f)); } Vector3 move = at-last; last = at; ball.position = at; if (move.sqrMagnitude > 1e-6f) ball.Rotate(Vector3.Cross(Vector3.up, move)*(thrown ? 55 : 18)/Mathf.Max(.4f, size), Space.World); if (Kit.Chance(dt*30)) { Fx.Emit(Puff.Chip, at+UnityEngine.Random.insideUnitSphere*size*.8f, Vector3.down, .4f, 2, 1.5f, .06f*W, .8f, new Color(.42f, .44f, .46f)); if (thrown) Fx.Emit(Puff.Dust, at, -move.normalized, .5f, 1, 1, size*.6f, .7f, Dust); }
            }
        }
        protected override void End(in Cue c)
        {
            if (!ball) return; ball.gameObject.SetActive(false); Vector3 p = Floor(At); Wave(p, 3.4f*W, .55f, Dust*1.9f); Shards(p+Vector3.up*size*.5f, 16, Mathf.Clamp(size*.22f, .08f, .5f), 6*Mathf.Sqrt(W), PilotMats.Basalt, 7); Fx.Smoke(p+Vector3.up*.4f, 1.3f*W, new Color(.62f, .59f, .53f, .34f), 7, 2.2f); F.Eye.Shake(p, .8f, 60); Sfx.Play("boom_big", p, .8f, .7f, 26); Sfx.Play("block_break", p, 1, .45f, 22); Sfx.Play("hammer_slam", p, .8f, .7f, 22);
        }
    }

    /// <summary>Water: the wave itself is the body of the caster. This adds spray, foam and what stays wet.</summary>
    public sealed class WaveShow : Show
    {
        Vector3 from; readonly List<(Transform t, float s, float born)> wet = new List<(Transform, float, float)>(); float next; static Mesh lens;
        public override void Begin() { Leave = 6; from = By.transform.position; Sfx.Play("land_soft", from, .8f, .6f, 8); }
        protected override void Tick(float dt)
        {
            if (Stage == CastStage.Act && (next -= dt) < 0)
            {
                next = .035f; Vector3 p = Floor(Vector3.Lerp(from, At, Kit.Ease(Done))), d = Kit.Flat(At-from).normalized, x = Vector3.Cross(Vector3.up, d); for (int i = -2; i <= 2; i++) Fx.Emit(Puff.Glow, p+x*i*.42f*W+Vector3.up*(.75f-.12f*Mathf.Abs(i))*W, d+Vector3.up*.7f, .35f, 1, 4, .07f*W, .5f, new Color(.72f, .86f, .85f, .6f)); Fx.Emit(Puff.Dust, p+Vector3.up*.3f, d, .5f, 1, 2, .5f*W, .5f, new Color(.75f, .85f, .85f, .22f));
                if (!lens) { var f = new Forge(); f.Turn(b => new Vector2(.5f*Mathf.Cos(b*1.5708f), .035f*Mathf.Sin(b*1.5708f)), 24, 5, (a, b) => .07f*Mathf.Sin(a*6.283f*3)*(1-b)); lens = f.Build("puddle"); } var t = Kit.Child(Root, "wet"); t.gameObject.AddComponent<MeshFilter>().sharedMesh = lens; t.gameObject.AddComponent<MeshRenderer>().sharedMaterial = PilotMats.Of("puddle", "#1F3A3E", null, 1, 0, .95f); t.position = p+x*R(-.7f, .7f)*W; t.rotation = Quaternion.Euler(0, R(0, 360), 0); wet.Add((t, R(.7f, 1.6f)*W, T));
            }
            foreach (var (t, s, b) in wet) t.localScale = new Vector3(s, 1, s)*Kit.OutBack(Mathf.Min(1, (T-b)*4))*(1-Over(3.5f, 6, T-b)*.98f);
        }
        protected override void Act(in Cue c) { At = Floor(At); Sfx.Play("shockwave", from, .7f, .7f, 14); Sfx.Play("dash", from, .9f, .6f, 12); }
        protected override void Hit(in Cue c) { Vector3 p = PilotField.U(c.At); Fx.Emit(Puff.Glow, p, PilotField.U(c.Way)+Vector3.up, .5f, 7, 5, .07f*W, .5f, new Color(.72f, .86f, .85f, .6f)); Sfx.Play("land_soft", p, .7f, .8f, 8); }
        protected override void End(in Cue c) { Wave(At, 2.2f*W, .45f, new Color(.7f, .82f, .82f)); Fx.Emit(Puff.Glow, At+Vector3.up*.4f, Vector3.up, .55f, 16, 5.5f, .08f*W, .8f, new Color(.72f, .86f, .85f, .6f), .6f); Sfx.Play("land_heavy", At, .7f, .8f, 12); }
    }

    /// <summary>Many: the letters fly by themselves, see MurmurFigure. This adds what they bring back and what gets lost on the way.</summary>
    public sealed class ErrandShow : Show
    {
        readonly List<(Transform t, Vector3 v)> lost = new List<(Transform, Vector3)>(); static Mesh leaf;
        public override void Begin() { Leave = 6; Sfx.Play("cloth", By.Center, 1, 1.5f, 10); }
        protected override void Act(in Cue c) { Sfx.Play("dash", By.Center, .8f, 1.4f, 12); }
        protected override void Beat(in Cue c) => Sfx.Play("cloth", By.Center, .6f, 1.6f+.05f*c.Index, 12);
        protected override void Hit(in Cue c)
        {
            Vector3 p = PilotField.U(c.At); Fx.Beam(p, By.Center, .02f*W, .22f, Kit.Hex("#FFE9C4", 1.2f), Kit.Hex("#5B8EA6", .6f)); if (lost.Count > 26 || !Kit.Chance(.6f)) return; if (!leaf) { var f = new Forge(); f.Skin((a, b) => new Vector3((a-.5f)*.12f, .012f*Mathf.Abs(a-.5f)*4, (b-.5f)*.16f), 2, 1, null, true); leaf = f.Build("leaf"); }
            var t = Kit.Child(Root, "letter"); t.gameObject.AddComponent<MeshFilter>().sharedMesh = leaf; t.gameObject.AddComponent<MeshRenderer>().sharedMaterial = lost.Count%4 == 0 ? PilotMats.PaperBlue : PilotMats.Paper; t.position = p; t.rotation = UnityEngine.Random.rotation; t.localScale = Vector3.one*W; lost.Add((t, UnityEngine.Random.insideUnitSphere*2+Vector3.up*2));
        }
        protected override void Tick(float dt)
        {
            for (int i = 0; i < lost.Count; i++) { var (t, v) = lost[i]; float g = F.Ground.Height(t.position)+.015f; if (t.position.y > g) { v = Kit.Damp(v, new Vector3(Mathf.Sin(T*4+i), -1.2f, Mathf.Cos(T*3+i)), 2.2f, dt); t.position += v*dt; t.Rotate(new Vector3(90, 60, 30)*dt); lost[i] = (t, v); } else { t.position = new Vector3(t.position.x, g, t.position.z); t.rotation = Quaternion.Slerp(t.rotation, Quaternion.Euler(0, t.eulerAngles.y, 0), dt*8); } t.localScale = Vector3.one*W*(1-Over(4.6f, 6, StageT)*(Stage == CastStage.After ? 1 : 0)); }
        }
    }

    /// <summary>Small and loud: nothing is seen of the sound itself, only what it does to dust, stone and picture.</summary>
    public sealed class BellShow : Show
    {
        readonly List<float> rings = new List<float>(); Vector3 from, dir; float dust;
        public override void Begin() { Leave = 1.8f; Sfx.Play("servo", By.Center, .5f, 2, 5); }
        protected override void Act(in Cue c) { from = By.Figure.Out; dir = Kit.Flat(Way).normalized; if (dir.sqrMagnitude < .1f) dir = By.transform.forward; Ring_(0); }
        protected override void Beat(in Cue c) => Ring_(c.Index);
        void Ring_(int k) { rings.Add(T); Sfx.Play("parry", from, .85f, .62f+.05f*k, 12, .01f); Sfx.Play("checkpoint", from, .5f, .5f, 14, .01f); Fx.Warp(from+dir*.3f, 1.3f*W+.4f, .24f, .035f); F.Eye.Shake(from, .18f, 16); }
        protected override void Tick(float dt)
        {
            float range = Def.Radius*W*1.05f; dust -= dt; bool puff = dust < 0; if (puff) dust = .016f;
            foreach (float b in rings)
            {
                float age = T-b, r = age*19; if (r > range || !puff) continue; float k = 1-r/range; for (int i = -4; i <= 4; i++) { Vector3 d = Quaternion.Euler(0, i*8.5f+R(-3, 3), 0)*dir, p = Floor(from+d*r); if (Mathf.Abs(p.y-from.y) > 3) continue; Fx.Emit(Puff.Dust, p+Vector3.up*.05f, d+Vector3.up*.9f, .15f, 1, 1.5f, (.10f+.22f*(1-k))*(W+.3f), .5f, new Color(.74f, .70f, .62f, .30f+.3f*k)); }
                if (Kit.Chance(.35f)) Fx.Warp(from+dir*r+Vector3.up*.3f, .8f+r*.5f, .16f, .05f*k);
            }
        }
        protected override void Hit(in Cue c) { if (c.Index < 4) Fx.Emit(Puff.Dust, PilotField.U(c.At), dir, .5f, 2, 2, .3f, .5f, Dust); }
    }
}
