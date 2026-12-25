using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Wolf of the Rootwood, grown rather than born: roots for muscles, moss for a mane. Hunts in a pack that shares one mind. Two run round the prey and keep
    /// its eyes busy, one leaps, one goes into the ground and comes up under its feet. When the one with the antlers falls, the others remember that they are trees.
    /// </summary>
    public sealed class RootWolf : Foe
    {
        enum Act { Circle, Crouch, Leap, Skid, Dig, Under, Rise, Howl, Leave }
        static bool nextOld; static Pack nextPack;
        /// <summary>What the pack knows together.</summary>
        public sealed class Pack { public readonly List<RootWolf> All = new List<RootWolf>(); public float Digs; public RootWolf Old; public bool Broken; }

        /// <summary>A pack around a place; the first is the old one.</summary>
        public static Pack Run(Vector3 at, int n, System.Action<Foe> each = null)
        {
            var pack = new Pack();
            for (int i = 0; i < n; i++)
            {
                Vector3 p = at+Quaternion.Euler(0, i*137, 0)*Vector3.forward*(i == 0 ? 0 : 3+i*.7f); if (!Kit.Ground(p, out var g, 4, 12)) continue;
                nextOld = i == 0; nextPack = pack; var w = Spawn<RootWolf>(g.point, i*137); pack.All.Add(w); if (i == 0) pack.Old = w; each?.Invoke(w);
            }
            return pack;
        }

        public bool Old { get; private set; }
        Pack pack; Act act; float t, side = 1, warn; bool bit; Vector3 spot, home; Transform body, neck, head, jaw, shell; readonly Transform[] thigh = new Transform[4], shin = new Transform[4], tail = new Transform[3]; static readonly string[] Legs = { "fl", "fr", "rl", "rr" };
        static Material Bark => PilotMats.Of("hm_wolfbark", "#5A4530", "bark", .45f, 0, .24f, "#93734C", .6f); static Material Moss => PilotMats.Of("hm_wolfmoss", "#5E7434", null, 1, 0, .1f, null, 0, 0, "foliage", null, 1, .5f); static Material Eye => PilotMats.Of("hm_wolfeye", "#D8FF9A", null, 1, 0, .3f, null, 0, 0, "surface", "#B8FF5A", 5); static Material Bone => PilotMats.Of("hm_wolfbone", "#CDBE9C", "limestone", .3f, 0, .3f, "#EDE3C8", .4f);

        protected override void Setup()
        {
            Old = nextOld; pack = nextPack ?? new Pack(); Name = Old ? "Old Rootwolf" : "Rootwolf"; Pixel = false; Max = Old ? 480 : 135; Size = Old ? .72f : .55f; Height = Old ? 1.4f : 1.05f; Pace = Old ? 10.5f : 11.5f; Weight = Old ? 2 : 1; Tier = Old ? 3 : 1; Sense = 42;
            M = Kit.Spawn("creatures/brass_hound", transform); Harren.Bare(M); body = M.Node("body"); home = body.localPosition; neck = M.Node("neck"); head = M.Node("head"); jaw = M.Node("jaw");
            for (int i = 0; i < 4; i++) { thigh[i] = M.Node("thigh_"+Legs[i]); shin[i] = M.Node("shin_"+Legs[i]); } for (int i = 0; i < 3; i++) tail[i] = M.Node("tail_"+(i+1));
            Grow(); if (Old) M.transform.localScale = Vector3.one*1.32f; side = Kit.Chance(.5f) ? 1 : -1; t = Kit.R(0, 1.2f);
        }
        // ---------------------------------------------------------------- how it is grown
        void Grow()
        {
            var own = new List<NxModel.Part>(); var f = new Forge(); var r = new System.Random(GetInstanceID()); float R(float a, float b) => a+(float)r.NextDouble()*(b-a);
            void Put(Transform on, string name) { var o = Garb.Fit(f.Make(name, on, Bark, Moss, Eye, Bone)); f.Clear(); var m = o.GetComponent<MeshRenderer>(); var s = new string[m.sharedMaterials.Length]; for (int i = 0; i < s.Length; i++) s[i] = "dark"; own.Add(new NxModel.Part { renderer = m, slots = s }); }
            // Strands that wind around a common line, thick in the middle.
            void Strands(Vector3 a, Vector3 b, float thick, float wide, int n, float turns, Vector3 bow = default)
            {
                Vector3 d = (b-a).normalized, x = Vector3.Cross(d, Mathf.Abs(d.y) > .8f ? Vector3.forward : Vector3.up).normalized, y = Vector3.Cross(d, x);
                for (int k = 0; k < n; k++) { float w0 = k*Mathf.PI*2/n+R(-.3f, .3f); var p = new Vector3[6]; for (int i = 0; i < 6; i++) { float s = i/5f, w = w0+s*turns*Mathf.PI*2, q = wide*(.45f+.75f*Mathf.Sin(Mathf.PI*Mathf.Clamp01(s*.86f+.07f)))*R(.88f, 1.1f); p[i] = Vector3.Lerp(a, b, s)+bow*Mathf.Sin(s*Mathf.PI)+(x*Mathf.Cos(w)+y*Mathf.Sin(w))*q; } Garb.Pipe(f, p, s => thick*(.55f+.6f*Mathf.Sin(Mathf.PI*Mathf.Clamp01(s*.9f+.05f))), 7, 12); }
            }
            Strands(new Vector3(0, .03f, -.42f), new Vector3(0, .05f, .44f), .052f, .115f, 8, .55f, new Vector3(0, -.02f, 0)); f.Slot = 0; f.Skin((a, b) => { float w = a*Mathf.PI*2, k = Mathf.Sin(Mathf.PI*Mathf.Clamp01(b*.94f+.03f)); return new Vector3(Mathf.Sin(w)*.12f*k, .03f+Mathf.Cos(w)*.13f*k, Mathf.Lerp(-.44f, .47f, b)); }, 14, 10, inside: new Vector3(0, .03f, 0));
            f.Slot = 1; for (int i = 0; i < 70; i++) { float z = R(-.36f, .46f), w = R(-1.1f, 1.1f); f.Blade(new Vector3(Mathf.Sin(w)*.13f, .05f+Mathf.Cos(w)*.13f, z), new Vector3(Mathf.Sin(w)*.6f, 1, -.7f).normalized, new Vector3(0, -.5f, -.6f), R(.07f, .17f)*(z > .2f ? 1.35f : 1), .026f, 3); } Put(body, "trunk");
            f.Slot = 0; Strands(new Vector3(0, -.02f, -.06f), new Vector3(0, .17f, .15f), .040f, .055f, 5, .5f); f.Slot = 1; for (int i = 0; i < 40; i++) { float s = R(0, 1), w = R(-1.9f, 1.9f); f.Blade(new Vector3(Mathf.Sin(w)*.08f, .02f+.15f*s+Mathf.Cos(w)*.05f, -.04f+.18f*s), new Vector3(Mathf.Sin(w), .7f, -.6f).normalized, new Vector3(0, -.6f, -.5f), R(.09f, .19f), .028f, 3); } Put(neck, "mane");
            // Head: a long skull of wood, ears like split bark, eyes like light through leaves.
            f.Slot = 0; f.Skin((a, b) => { float w = a*Mathf.PI*2, z = Mathf.Lerp(-.10f, .30f, b), k = b < .35f ? Mathf.Lerp(.35f, 1, Mathf.Sin(b/.35f*Mathf.PI*.5f)) : Mathf.Lerp(1, .40f, Mathf.Pow((b-.35f)/.65f, .8f)); if (b > .97f) k *= .4f; return new Vector3(Mathf.Sin(w)*.092f*k, .055f+Mathf.Cos(w)*.082f*k-.035f*b, z); }, 14, 14, inside: new Vector3(0, .04f, .08f));
            foreach (int s in new[] { -1, 1 }) { f.Slot = 0; f.At(new Vector3(.055f*s, .125f, -.03f), Quaternion.Euler(-18, 0, -16*s)).Solid(Forge.Column(4, .036f, .004f, 0, .15f), .004f); f.At(new Vector3(.048f*s, .105f, .095f), Quaternion.Euler(12, 0, -20*s)).Solid(Forge.Block(new Vector3(.036f, .011f, .04f)), .005f); f.Slot = 2; f.At(new Vector3(.056f*s, .078f, .115f)).Skin((a, b) => { float w = a*Mathf.PI*2, v = (b-.5f)*Mathf.PI; return new Vector3(Mathf.Sin(w)*Mathf.Cos(v)*.018f, Mathf.Sin(v)*.013f, Mathf.Cos(w)*Mathf.Cos(v)*.022f); }, 8, 6, inside: Vector3.zero); }
            f.Slot = 3; for (int i = 0; i < 3; i++) foreach (int s in new[] { -1, 1 }) f.At(new Vector3(.036f*s*(1-.12f*i), .004f, .27f-.045f*i), Quaternion.Euler(180, 0, 0)).Solid(Forge.Column(4, .009f, .001f, 0, .05f-.01f*i), .001f);
            if (Old) { f.Slot = 3; f.M = Matrix4x4.identity; foreach (int s in new[] { -1, 1 }) { Vector3 a = new Vector3(.05f*s, .12f, -.02f), b = new Vector3(.17f*s, .28f, -.10f), c = new Vector3(.24f*s, .47f, -.06f), e = new Vector3(.20f*s, .62f, .04f); Garb.Pipe(f, new[] { a, b, c, e }, k => Mathf.Lerp(.026f, .006f, k), 7, 14); Garb.Pipe(f, new[] { b, new Vector3(.20f*s, .33f, .05f), new Vector3(.19f*s, .40f, .14f) }, k => Mathf.Lerp(.017f, .004f, k), 6, 8); Garb.Pipe(f, new[] { c, new Vector3(.33f*s, .52f, -.06f), new Vector3(.38f*s, .62f, -.02f) }, k => Mathf.Lerp(.014f, .004f, k), 6, 8); } }
            Put(head, "skull"); f.Slot = 0; f.Skin((a, b) => { float w = a*Mathf.PI*2, k = Mathf.Lerp(.9f, .5f, b); return new Vector3(Mathf.Sin(w)*.055f*k, -.02f+Mathf.Cos(w)*.020f, Mathf.Lerp(-.03f, .21f, b)); }, 10, 5, null, true); f.Slot = 3; for (int i = 0; i < 3; i++) foreach (int s in new[] { -1, 1 }) f.At(new Vector3(.032f*s, -.008f, .19f-.045f*i)).Solid(Forge.Column(4, .008f, .001f, 0, .04f), .001f); Put(jaw, "jaw");
            for (int i = 0; i < 4; i++)
            {
                bool front = i < 2; float s = i%2 == 0 ? -1 : 1; f.M = Matrix4x4.identity; f.Slot = 0; Strands(new Vector3(0, .05f, 0), front ? new Vector3(.02f*s, -.33f, -.05f) : new Vector3(.03f*s, -.30f, .12f), front ? .030f : .036f, front ? .040f : .052f, 5, .6f); f.Slot = 1; for (int k = 0; k < 8; k++) f.Blade(new Vector3(.05f*s, R(-.16f, .02f), R(-.05f, .04f)), new Vector3(s, -.3f, -.4f).normalized, Vector3.down*.7f, R(.06f, .12f), .024f, 3); Put(thigh[i], "thigh");
                Vector3 foot = front ? new Vector3(0, -.40f, .05f) : new Vector3(0, -.44f, -.12f); f.M = Matrix4x4.identity; f.Slot = 0; Strands(Vector3.zero, foot, .019f, .020f, 4, .8f, front ? Vector3.zero : new Vector3(0, 0, -.04f)); for (int k = -1; k <= 1; k++) Garb.Pipe(f, new[] { foot, foot+new Vector3(.028f*k, -.012f, .05f), foot+new Vector3(.045f*k, -.032f, .115f) }, q => Mathf.Lerp(.020f, .006f, q), 6, 6); Put(shin[i], "shin");
            }
            for (int i = 0; i < 3; i++) { int q = i; f.M = Matrix4x4.identity; f.Slot = 0; Garb.Pipe(f, new[] { Vector3.zero, new Vector3(0, .015f, -.07f), new Vector3(0, .03f, i == 2 ? -.3f : -.15f) }, k => (.030f-.007f*q)*(1-.35f*k), 7, 8); f.Slot = 1; for (int k = 0; k < 10; k++) f.Blade(new Vector3(0, .02f, -R(0, i == 2 ? .28f : .13f)), new Vector3(R(-.8f, .8f), R(-.2f, .8f), -.8f).normalized, Vector3.down*.5f, R(.07f, .15f), .024f, 3); Put(tail[i], "tail"); }
            M.parts = own.ToArray(); shell = body;
        }

        // ---------------------------------------------------------------- how it hunts
        void Enter(Act a) { act = a; t = 0; }
        protected override void Think(float dt)
        {
            t += dt; pack.Digs -= dt/Mathf.Max(1, pack.All.Count);
            switch (act)
            {
                case Act.Circle: Circle(dt); break;
                case Act.Crouch: Brake(dt); Face(To, 9, dt); if (t < warn) break; Telegraph.Strike(this, "wolf.bite"); { Vector3 d = To; float time = Mathf.Clamp(d.magnitude/19, .3f, .62f); V = Kit.Flat(d)/time+Vector3.up*(13*time+Mathf.Max(0, d.y)/time*.7f); } grounded = false; bit = false; Enter(Act.Leap); Sfx.Play("rustle_heavy", Center, .7f, 1.1f); break;
                case Act.Leap: if (!bit && Far < 1.65f) { bit = true; Strike(Center, "wolf.bite"); Sfx.Play("boss_bite", Center, .55f, 1.5f); V = new Vector3(V.x*.3f, V.y, V.z*.3f); } if (grounded && t > .15f) Enter(Act.Skid); break;
                case Act.Skid: Brake(dt*.5f); if (t > (bit ? .45f : .9f)) Rest(); break;
                case Act.Dig: Brake(dt); if (Kit.Chance(dt*30)) Fx.Emit(Puff.Chip, transform.position, Vector3.up, .7f, 2, 5, .08f, .8f, new Color(.30f, .22f, .14f, 1)); if (t > .75f) { Enter(Act.Under); warn = Telegraph.Begin(this, "wolf.root"); spot = Foot(aim.Center); Telegraph.Mark(this, "wolf.root", spot, -1, warn, false, true); } break;
                case Act.Under: Brake(dt); if (t < warn-.42f) { spot = Foot(aim.Center); Telegraph.Shift(this, "wolf.root", spot); } if (Kit.Chance(dt*22)) Fx.Emit(Puff.Dust, spot+Random.insideUnitSphere*.8f, Vector3.up, .5f, 1, 1.6f, .6f, .7f, new Color(.42f, .34f, .24f, .6f)); if (t >= warn) Erupt(); break;
                case Act.Rise: if (grounded && t > .3f) Rest(); break;
                case Act.Howl: Brake(dt); Face(To, 4, dt); if (t > 1.5f) Rest(); break;
                default: Walk(-To, 1, dt); if (t > 3 || Far > 45) { Fx.Emit(Puff.Chip, Center, Vector3.up, 1, 20, 2.4f, .16f, 1.6f, new Color(.45f, .56f, .25f, 1), .5f); Retire(); } break;
            }
        }
        static Vector3 Foot(Vector3 p) => Kit.Ground(p, out var g, 1, 12) ? g.point : p;
        void Circle(float dt)
        {
            if (Kit.Chance(dt*.3f)) side = -side; float far = Far; Vector3 to = Kit.Flat(To).normalized, round = Quaternion.Euler(0, 90*side, 0)*to; Walk((round+to*Mathf.Clamp((far-8)*.25f, -1, 1.6f))*4, far > 20 ? 1 : .6f, dt);
            if (t < 1.2f || !grounded) return;
            if (Old && !howled && far < 26) { howled = true; Enter(Act.Howl); Sfx.Play("hound_growl", Center, 1, .55f, 20); Sfx.Play("horn", Center, .35f, 1.5f, 24); Fx.Ring(transform.position, Vector3.up, 1, 12, .9f, new Color(.7f, 1, .4f, 1), new Color(.3f, .6f, .2f, 1), .1f); return; }
            // Somebody in the air is safe from everything but patience.
            if (To.y > 5) return;
            if (pack.Digs <= 0 && far > 4 && far < 22 && Game.Hero.Grounded && Kit.Chance(dt*(Old ? 1.2f : .5f)) && Token(3.4f)) { pack.Digs = 5; Enter(Act.Dig); Sfx.Play("hound_growl", Center, .6f, .8f); return; }
            if (far < 12 && far > 2.4f && Sees && Token(2.4f)) { Enter(Act.Crouch); warn = Telegraph.Begin(this, "wolf.bite", head); Sfx.Play("hound_growl", Center, .7f, Old ? .8f : 1.25f); }
        }
        bool howled;
        void Erupt()
        {
            Telegraph.Strike(this, "wolf.root"); transform.position = spot; V = Vector3.up*9+transform.forward*2; grounded = false; Enter(Act.Rise); Physics.SyncTransforms();
            Fx.Emit(Puff.Chip, spot, Vector3.up, .5f, 26, 9, .12f, 1.3f, new Color(.30f, .22f, .14f, 1)); Fx.Emit(Puff.Dust, spot, Vector3.up, .8f, 14, 5, 1.1f, 1.1f, new Color(.42f, .34f, .24f, .7f)); Fx.Scorch(spot, Vector3.up, 2.6f, Color.black, 8); Cam.Quake(spot, .3f, 16); Sfx.Play("hammer_slam", spot, .7f, 1.3f, 10); if (Game.Hero.Center.y < spot.y+3) Strike(spot+Vector3.up*.6f, "wolf.root");
        }
        void Rest() { Enter(Act.Circle); t = Kit.R(-.8f, .3f); Release(); }
        protected override void Staggered() { if (act != Act.Under) Enter(Act.Skid); }
        public override bool Take(Hit h) => act != Act.Under && base.Take(h);
        public override Vector3 Center => base.Center+Vector3.down*(act == Act.Under ? 3 : 0);
        /// <summary>Whoever is left when the old one falls goes home.</summary>
        void Go() { if (act == Act.Leave || dead) return; Telegraph.Cancel(this); Release(); if (act == Act.Under) transform.position = Foot(transform.position); Enter(Act.Leave); Awake = true; }
        protected override void Fall(Hit h)
        {
            base.Fall(h); if (!dead) return; pack.All.Remove(this);
            if (pack.Old == this && pack.All.Count > 0) { pack.Broken = true; foreach (var w in pack.All.ToArray()) if (w) w.Go(); Hud.Note("The pack goes back to being a forest"); }
        }
        protected override bool Collapse(Hit h)
        {
            // It comes apart into what it was made of.
            Fx.Emit(Puff.Chip, Center, Vector3.up, 1, Old ? 60 : 30, 6, .1f, 1.6f, new Color(.36f, .27f, .17f, 1), .5f); Fx.Emit(Puff.Chip, Center, Vector3.up, 1, Old ? 50 : 24, 3, .15f, 2.4f, new Color(.45f, .56f, .25f, 1), .6f); Fx.Emit(Puff.Glow, Center, Vector3.up, .8f, 12, 2, .16f, 1.6f, new Color(.6f, 1, .35f, 1), .3f); Sfx.Play("rustle_heavy", Center, 1, .8f); Sfx.Play("crate_break", Center, .5f, 1.3f); return true;
        }
        protected override void Alert() => Sfx.Play("hound_growl", Center, .6f, 1.1f, 9, .2f);
        protected override void Arrive() => Fx.Emit(Puff.Dust, transform.position, Vector3.up, .7f, 6, 2, .7f, 1, new Color(.42f, .34f, .24f, .5f));

        // ---------------------------------------------------------------- how it moves
        float sunk;
        protected override void Motion(float dt)
        {
            if ((Cam.Position-transform.position).sqrMagnitude > 14400) return;
            sunk = Mathf.MoveTowards(sunk, act == Act.Dig || act == Act.Under ? 1 : 0, dt*(act == Act.Dig ? 1.5f : 9)); float speed = Kit.Flat(V).magnitude, k = Mathf.Clamp01(speed/3), run = Mathf.InverseLerp(5, 9, speed), ph = age*(4+speed*.95f); bool low = act == Act.Crouch, air = act == Act.Leap || act == Act.Rise, limp = stun > 0, howl = act == Act.Howl;
            body.localPosition = Kit.Damp(body.localPosition, home+Vector3.up*(Mathf.Sin(ph*(run > .5f ? 1 : 2))*.05f*k-(low ? .2f : limp ? .14f : 0)-1.7f*sunk), sunk > 0 ? 30 : 14, dt); Turn(body, act == Act.Dig ? 42 : air ? -Mathf.Clamp(V.y*3, -46, 30) : low ? 9 : Mathf.Sin(ph)*7*run, 0, 0, dt);
            for (int i = 0; i < 4; i++)
            {
                bool front = i < 2; float trot = i == 0 || i == 3 ? 0 : Mathf.PI, gallop = front ? i == 0 ? 0 : .5f : Mathf.PI+(i == 2 ? 0 : .5f), p = ph+Mathf.Lerp(trot, gallop, run), amp = Mathf.Lerp(20, 38, run)*k, lift = Mathf.Max(0, Mathf.Cos(p));
                float dig = act == Act.Dig && front ? Mathf.Sin(age*26+i*2)*34 : 0, up = (air ? front ? -52 : 46 : low ? front ? -34 : -30 : limp ? front ? -12 : -8 : -Mathf.Sin(p)*amp)+dig, down = air ? front ? 40 : -34 : low ? front ? 62 : 52 : limp ? 20 : lift*Mathf.Lerp(34, 58, run)*k; Turn(thigh[i], up, 0, 0, dt); Turn(shin[i], front ? down : down*.8f, 0, 0, dt);
            }
            float pitch = aim != null && Awake ? Mathf.Clamp(-Mathf.Atan2(To.y, Kit.Flat(To).magnitude)*Mathf.Rad2Deg*.5f, -30, 25) : 6;
            Turn(neck, howl ? -34 : (low ? 22 : limp ? 34 : air ? -8 : Mathf.Sin(ph)*4*k)+pitch*.5f, limp || howl ? 0 : Mathf.Sin(age*.9f)*7*(1-k), 0, dt); Turn(head, howl ? -38 : (limp ? 14 : low ? -16 : 0)+pitch*.5f, Mathf.Sin(age*1.3f+1)*6*(1-k), stun > 0 ? Mathf.Sin(age*30)*6 : 0, dt); Turn(jaw, howl ? 20 : air ? 30 : low ? 14 : 3+Mathf.Sin(age*7)*3, 0, 0, dt);
            for (int i = 0; i < 3; i++) Turn(tail[i], (limp ? -16 : air ? 10 : low ? -12 : 4)+Mathf.Sin(age*3-i*.7f)*5, Mathf.Sin(age*(2+speed*.5f)-i*.8f)*(9+5*k), 0, dt);
        }
        static void Turn(Transform a, float x, float y, float z, float dt) { if (a) a.localRotation = Kit.Damp(a.localRotation, Quaternion.Euler(x, y, z), 18, dt); }
    }
}
