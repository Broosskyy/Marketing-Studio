using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Separately breakable piece of the boss.</summary>
    public sealed class BossPart : MonoBehaviour, ITarget
    {
        public Mawgrid Boss; public float Health, Max, R = 1; public string Kind; bool dead; public int Side => 1; public bool Alive => this && !dead && Boss && Boss.Open(this); public Vector3 Center => transform.position; public float Radius => R; public int Surface => 1; public float Ratio => Mathf.Clamp01(Health/Max);
        public static BossPart On(Mawgrid b, Transform t, string kind, float hp, float r) { var p = t.gameObject.AddComponent<BossPart>(); p.Boss = b; p.Kind = kind; p.Health = p.Max = hp; p.R = r; var o = Kit.Child(t, "weak").gameObject; o.layer = L.Foe; o.AddComponent<SphereCollider>().radius = r; Combat.Targets.Add(p); return p; }
        void OnDestroy() => Combat.Targets.Remove(this); float burst, burstT; /// <summary>One burst never takes more than 40 % of a part, so the ultimate alone does not skip a phase.</summary>
        public bool Take(Hit h) { if (!Alive) return false; if (Time.time > burstT) { burst = Max*.4f; burstT = Time.time+1.2f; } float full = h.Damage; h.Damage = Mathf.Min(h.Damage, burst); if (h.Damage < full*.98f) h.Kept = Mathf.Max(.1f, h.Damage/full); burst -= h.Damage; if (Kind == "core" && Boss.Exposed) h.Crit = true; Health -= h.Damage; Impact.Land(this, h, h.Damage*(Kind == "core" ? Boss.CoreShare : 1), Kind == "core" ? Boss.Max : Max, 9, Health <= 0); if (h.Damage <= 0) return true; Boss.Hurt(this, h); if (Health <= 0 && !dead) { dead = true; Boss.Broken(this); } return true; }
    }

    /// <summary>
    /// The labyrinth eater. Phase 1: break four pylons on its back. Phase 2: it builds a maze around itself and eats lamps to heal, the core is open
    /// after every missed bite. Phase 3: it grows wings and fights above the plaza. Ends in a collapse that gives the city back.
    /// </summary>
    public sealed class Mawgrid : MonoBehaviour, ITarget
    {
        public static Mawgrid Now; public int Phase { get; private set; } public float Health, Max = 7200; public string Title => "MAWGRID"; public string Sub => Loc.T(Phase == 1 ? "Destroy the pylons on its back" : Phase == 2 ? (open > 0 ? "The core is open" : "Bait a bite, then strike the core") : Phase == 3 ? "Take it out of the sky" : ""); public Action Fallen; NxModel m, ground, air; readonly List<BossPart> nodes = new List<BossPart>(); BossPart core; Vector3 home, v; float yaw, age, t, wait = 2, open, flash, gait, hurtNext, sinceStep, roar; int state, last = -1, count; bool dead; Transform body, neck, jawT, jawB, jawL, jawR, lure, coreT; readonly Transform[] leg = new Transform[6], shin = new Transform[6], tail = new Transform[3], wing = new Transform[4]; float bodyY, pitch, jaw, neckPitch, neckYaw; Vector3 aim, from; readonly List<MazeWall> maze = new List<MazeWall>(); readonly List<Lamp> lamps = new List<Lamp>(); MeshRenderer beamA, beamB; AudioSource beamSound; float shots, warn = 1; /// <summary>The core lies open and takes more.</summary>
        public bool Exposed => open > 0; public float CoreShare => open > 0 ? 1.5f : 1;
        public int Side => 1; public bool Alive => this && !dead; public Vector3 Center => neck ? neck.TransformPoint(new Vector3(0, -.5f, 1)) : transform.position+Vector3.up*6; public float Radius => 4.5f; public int Surface => 1; Hero H => Game.Hero; public bool Open(BossPart p) => !dead && (p.Kind == "node" ? Phase == 1 : Phase >= 2 && (open > 0 || Phase == 3)); public IReadOnlyList<BossPart> Nodes => nodes; public float NodeRatio { get { float s = 0; foreach (var n in nodes) s += Mathf.Max(0, n.Health)/n.Max; return s/4; } }

        public static Mawgrid Spawn(Vector3 at, float yaw)
        {
            var go = new GameObject("Mawgrid") { layer = L.Foe }; go.transform.position = at+Vector3.up*70; var b = go.AddComponent<Mawgrid>(); b.home = at; b.yaw = yaw; go.transform.rotation = Quaternion.Euler(0, yaw, 0); b.Health = b.Max *= 1+.06f*(Game.Profile.Level-1); b.ground = b.Load("creatures/mawgrid"); b.air = b.Load("creatures/mawgrid_air"); b.air.gameObject.SetActive(false); b.Use(b.ground); for (int i = 1; i <= 4; i++) b.nodes.Add(BossPart.On(b, b.ground.Node("back_node_"+i), "node", 520, 1.3f)); b.core = BossPart.On(b, b.coreT, "core", 9e9f, 1.5f);
            b.beamA = Fx.Surface(go.transform, Fx.Cross, 5, Fx.White*2, Fx.Magenta*1.5f, new Vector4(5, 0, 0, 0), .1f); b.beamB = Fx.Surface(go.transform, Fx.Cross, 13, Fx.White, Fx.Cyan, Vector4.one, .1f); b.beamA.enabled = b.beamB.enabled = false; b.beamSound = Sfx.Loop("beam_loop", go.transform, 20); Combat.Targets.Add(b); Now = b; b.state = 100; return b;
        }
        readonly List<(Transform t, Vector3 h)> hulls = new List<(Transform, Vector3)>();
        void PushOut()
        {
            if (Cam.Directing) return; foreach (var (t, h) in hulls)
            {
                if (!t) continue; Vector3 l = t.InverseTransformPoint(H.Center), e = h+Vector3.one*.75f; float x = e.x-Mathf.Abs(l.x), y = e.y-Mathf.Abs(l.y), z = e.z-Mathf.Abs(l.z); if (x <= 0 || y <= 0 || z <= 0) continue;
                Vector3 d = x < y && x < z ? Vector3.right*(l.x < 0 ? -x : x) : y < z ? Vector3.up*(l.y < 0 ? -y : y) : Vector3.forward*(l.z < 0 ? -z : z); d = t.TransformVector(d); if (d.y < 0 && !H.Flying) d = Kit.Flat(l.sqrMagnitude > .01f ? t.TransformVector(l) : transform.forward).normalized*2; H.Shove(Vector3.ClampMagnitude(d, 1.6f));
            }
        }
        NxModel Load(string p) { var x = Kit.Spawn(p, transform); x.Own(); x.Layer(L.Foe); return x; }
        void Use(NxModel x)
        {
            m = x; body = x.Node("body"); neck = x.Node("neck"); jawT = x.Node("jaw_top"); jawB = x.Node("jaw_bottom"); jawL = x.Node("jaw_l"); jawR = x.Node("jaw_r"); lure = x.Node("lure"); coreT = x.Node("core"); string[] n = { "fl", "fr", "ml", "mr", "rl", "rr" }; for (int i = 0; i < 6; i++) { leg[i] = x.Node("leg_"+n[i]); shin[i] = x.Node("shin_"+n[i]); } for (int i = 0; i < 3; i++) tail[i] = x.Node("tail_"+(i+1)); wing[0] = x.Node("wing_l1"); wing[1] = x.Node("wing_l2"); wing[2] = x.Node("wing_r1"); wing[3] = x.Node("wing_r2"); bodyY = body ? body.localPosition.y : 0;
            // Rough collision hull: body, neck and legs. It stops shots and pushes the player out. The camera may enter it: the shader opens the view to the hero.
            hulls.Clear();
            void Box(Transform t, Vector3 c, Vector3 s) { if (!t) return; var o = Kit.Child(t, "hull", c).gameObject; o.layer = L.Foe; o.AddComponent<BoxCollider>().size = s; hulls.Add((o.transform, s*.5f)); } Box(body, new Vector3(0, 6, -1.5f), new Vector3(9, 6.5f, 12)); Box(neck, new Vector3(0, 0, .8f), new Vector3(8, 7, 4)); for (int i = 0; i < 6; i++) Box(shin[i], new Vector3(0, -2.4f, 0), new Vector3(1.8f, 5, 1.8f));
            // Jaws only push. Shots pass between them to reach the core.
            void Soft(Transform t, Vector3 c, Vector3 z) { if (t) hulls.Add((Kit.Child(t, "soft", c), z*.5f)); } Soft(jawB, new Vector3(0, -.9f, 2), new Vector3(4.6f, 5.6f, 5.2f)); Soft(jawT, new Vector3(0, -.2f, 2.6f), new Vector3(5, 3, 6.4f)); Soft(jawL, new Vector3(.8f, 0, 2.3f), new Vector3(2.4f, 4.6f, 5.8f)); Soft(jawR, new Vector3(-.8f, 0, 2.3f), new Vector3(2.4f, 4.6f, 5.8f));
        }
        void OnDestroy() { Combat.Targets.Remove(this); if (Now == this) Now = null; Clear(); }
        void Clear() { foreach (var w in maze) if (w) w.Sink(); maze.Clear(); foreach (var l in lamps) if (l) Destroy(l.gameObject); lamps.Clear(); }

        // ---- damage
        public bool Take(Hit h)
        {
            if (dead || state >= 100) return false; flash = Mathf.Max(flash, .25f); bool plated = Phase == 1; if (h.Part && h.Part.GetComponentInParent<BossPart>() is BossPart bp && bp.Alive) return bp.Take(h); if (plated) { if (hurtNext < Time.time && h.FromHero) { hurtNext = Time.time+.25f; h.Kept = .01f; Impact.Land(this, h, 0, Max, 9, false); } return false; } h.Guard(Phase == 3 ? .7f : .35f); h.Crit = false; Impact.Land(this, h, h.Damage, Max, 9, Phase == 3 && Health <= h.Damage); Damage(h.Damage, h); return true;
        }
        public void Hurt(BossPart p, Hit h) { flash = Mathf.Max(flash, .5f); if (p.Kind == "core") { p.Health = 9e8f; Damage(h.Damage*(open > 0 ? 1.5f : 1), h); } }
        void Damage(float d, Hit h)
        {
            Health -= d; float floor = Phase == 1 ? Max*.70f : Phase == 2 ? Max*.40f : 0; if (Phase == 2 && Health <= floor) { Health = floor; Ascend(); } else if (Phase == 3 && Health <= 0) Die(); 
        }
        public void Broken(BossPart p)
        {
            Fx.Explode(p.Center, 6, Boom.Pixel); Fx.Explode(p.Center+Vector3.up, 4, Boom.Plasma); Cam.Quake(p.Center, .6f, 60); Game.HitStop(.08f); Sfx.Play("boss_hurt", Center, 1, 1, 30); Debris.Throw(Instantiate(p.gameObject, p.transform.position, p.transform.rotation).transform, Vector3.up*13+UnityEngine.Random.insideUnitSphere*5, 6); p.gameObject.SetActive(false); int k = 0; foreach (var n in nodes) if (n.Health > 0) k++; for (int i = 0; i < 2; i++) { int id = (3-k)*2+i+1; var pl = m.Node("plate_"+id); if (pl) { Debris.Throw(Instantiate(pl.gameObject, pl.position, pl.rotation).transform, (pl.position-transform.position).normalized*9+Vector3.up*8, 7); pl.gameObject.SetActive(false); } } Health = Mathf.Max(Max*.70f, Health-Max*.075f); Hud.Note(k > 0 ? $"Pylon destroyed, {k} left" : "The armour is failing"); if (k == 0) Second(); else { state = 9; t = 0; } Pickup.Drop("heart", 45, p.Center); Pickup.Drop("prism", 1, p.Center);
        }

        // ---- phase changes
        void Second() { Phase = 2; state = 101; t = 0; Sfx.Play("boss_roar", Center, 1, .9f, 45); Hud.Banner("THE MAZE RISES", "Bait a bite, then strike the open core"); Sfx.Intensity(1); BuildMaze(); }
        void Ascend() { Phase = 3; open = 0; state = 102; t = 0; Clear(); EndBeam(); Sfx.Play("boss_roar", Center, 1, 1.1f, 50); Hud.Banner("MAWGRID UNFOLDS", "Take off and finish it above the plaza"); Fx.Explode(Center, 12, Boom.Pixel); Fx.Shell(Center, 3, 24, 1, Fx.White, Fx.Magenta); Fx.Warp(Center, 45, .8f, .12f); Cam.Quake(Center, .9f, 90); Game.Slow(.35f, 1.2f); var tr = ground.transform; ground.gameObject.SetActive(false); air.gameObject.SetActive(true); Use(air); core = BossPart.On(this, coreT, "core", 9e9f, 1.8f); }
        void Die()
        {
            if (dead) return; dead = true; Health = 0; state = 103; t = 0; EndBeam(); foreach (var f in Foe.All.ToArray()) f.Take(new Hit { Damage = 9999, Dir = Vector3.up, Point = f.Center }); Sfx.Play("boss_death", Center, 1, 1, 70); Game.Slow(.22f, 1.6f); Hud.Banner("", ""); from = transform.position; Cam.Direct(null, new Cam.Shot { A = Center+Quaternion.Euler(0, yaw+35, 0)*new Vector3(0, 3, 27), B = Center+Quaternion.Euler(0, yaw-20, 0)*new Vector3(0, 9, 24), LookA = Center, LookB = Center+Vector3.down*2, Time = 4.6f, FovA = 48, FovB = 62 });
        }

        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0) return; age += dt; t += dt; flash = Kit.Damp(flash, 0, 11, dt); open = Mathf.Max(0, open-dt); m.State(new Vector4(2, flash, open > 0 ? .7f : Phase == 3 ? .35f : 0, 0), Fx.Magenta); if (!H) return; aim = H.Center; Shader.SetGlobalVector("_NxPeek", Cam.Directing ? Vector4.zero : new Vector4(aim.x, aim.y, aim.z, 1)); if (state >= 100) Cinematic(dt); else if (Phase == 3) Sky(dt); else Ground(dt); Body(dt); if (state < 100) PushOut();
        }
        void Cinematic(float dt)
        {
            if (state == 100) { float k = Mathf.Clamp01(t/1.15f); transform.position = home+Vector3.up*70*(1-k*k); if (k >= 1 && Phase == 0) { Phase = 1; Fx.Ring(home, Vector3.up, 1, 34, 1, Fx.White, Fx.Magenta, .12f); Fx.Emit(Puff.Dust, home, Vector3.up, .9f, 60, 16, 3.4f, 2.4f, new Color(.82f, .76f, .68f, .8f), 6); Fx.Emit(Puff.Pixel, home, Vector3.up, .8f, 80, 18, .5f, 2, Color.white, 6); Fx.Scorch(home, Vector3.up, 24, Fx.Magenta, 40); Fx.Warp(home+Vector3.up*4, 50, .8f, .13f); Cam.Quake(home, 1, 140); Sfx.Play("shockwave", home, 1, 1, 60); } if (t > 2.1f && roar == 0) { roar = 1; Sfx.Play("boss_roar", Center, 1, 1, 60); Cam.Quake(home, .6f, 120); Fx.Warp(Center, 30, .7f, .10f); } jaw = Kit.Damp(jaw, t > 2 && t < 4 ? 1 : 0, 8, dt); neckPitch = Kit.Damp(neckPitch, t > 2 && t < 4 ? -16 : 0, 6, dt); if (t > 4.4f) { state = 0; t = 0; wait = 1.2f; } }
            else if (state == 101) { jaw = Kit.Damp(jaw, 1, 8, dt); if (t > 2.6f) { state = 0; t = 0; wait = .8f; } }
            else if (state == 102) { Vector3 up = home+Vector3.up*34; transform.position = Kit.Damp(transform.position, up, 1.4f, dt); jaw = Kit.Damp(jaw, 1, 5, dt); if (t > 3.2f) { state = 0; t = 0; wait = 1; } }
            else if (state == 103)
            {
                transform.position = from+Vector3.down*Mathf.Min(12, t*t*2)+UnityEngine.Random.insideUnitSphere*.15f; jaw = 1; if (Kit.Chance(dt*22)) { Vector3 p = Center+UnityEngine.Random.insideUnitSphere*7; Fx.Explode(p, Kit.R(2, 5), Kit.Pick(Boom.Pixel, Boom.Plasma, Boom.Fire), Kit.Chance(.5f)); } flash = Mathf.PingPong(t*8, 1); m.transform.localScale = Vector3.one*(1-Mathf.Clamp01((t-2.3f)/.6f)*.92f);
                if (t > 2.95f) { Vector3 c = transform.position+Vector3.up*4; Look.Exposure = 2; Fx.Explode(c, 16, Boom.Pixel); Fx.Explode(c, 10, Boom.Gold); Fx.Shell(c, 2, 60, 1.4f, Fx.White*2, Fx.Teal); Fx.Warp(c, 80, 1, .16f); Fx.Emit(Puff.Pixel, c, Vector3.up, 1, 260, 34, .55f, 3.4f, Color.white, 4); Fx.Light(c, Fx.White, 200, 120, 1.3f); Cam.Quake(c, 1, 160); Sfx.Play("ultimate_blast", c, 1, 1, 90); var ev = Fallen; Destroy(gameObject); ev?.Invoke(); }
            }
        }

        // ---- ground fight: 1 charge, 2 bite, 3 stomp, 4 beam, 5 spit, 6 tail; 9 flinch
        void Ground(float dt)
        {
            Vector3 d = Kit.Flat(aim-transform.position); float dist = d.magnitude; void Turn(float rate) { if (d.sqrMagnitude > 1) yaw = Mathf.MoveTowardsAngle(yaw, Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg, rate*dt); } Vector3 fwd = Quaternion.Euler(0, yaw, 0)*Vector3.forward; if (Phase == 2) Lamps(dt);
            switch (state)
            {
                case 0: Turn(52); neckPitch = Kit.Damp(neckPitch, 0, 4, dt); jaw = Kit.Damp(jaw, .12f, 6, dt); v = Vector3.MoveTowards(v, dist > 15 && open <= 0 ? fwd*6.5f : Vector3.zero, 10*dt); if (open > 0) { wait = Mathf.Max(wait, open); break; } if (t > wait) { Choose(dist); } break;
                case 1: if (t < warn) { if (t < warn-.2f) Turn(110); Telegraph.Aim(this, fwd); v = Vector3.MoveTowards(v, -fwd*3, 12*dt); neckPitch = Kit.Damp(neckPitch, 18, 5, dt); } else if (t < warn+1.6f) { if (count < 0) { count = 0; Telegraph.Strike(this, "mawgrid.charge"); } v = Vector3.MoveTowards(v, fwd*34, 80*dt); Bump("mawgrid.charge"); if (Kit.Chance(dt*30)) Fx.Emit(Puff.Dust, transform.position, -fwd+Vector3.up, .5f, 2, 8, 2, 1.2f, new Color(.8f, .75f, .67f, .6f), 4); if (Wall(fwd, 9)) { v = Vector3.zero; Cam.Quake(Center, .8f, 80); Sfx.Play("crash", Center, 1, .7f, 30); Expose(4.5f); } } else { v = Vector3.MoveTowards(v, Vector3.zero, 40*dt); if (t > warn+2.4f) Rest(1.4f); } break;
                case 2: if (t < warn-.15f) { Turn(80); Telegraph.Shift(this, "mawgrid.bite", transform.position+fwd*12); jaw = Kit.Damp(jaw, 1, 6, dt); neckPitch = Kit.Damp(neckPitch, -14, 5, dt); if (H && dist < 26) { Vector3 pull = (coreT.position-H.Center).normalized; H.Velocity += pull*22*dt; Fx.Emit(Puff.Pixel, coreT.position+fwd*12+UnityEngine.Random.insideUnitSphere*5, -fwd, .1f, 2, 16, .2f, .7f, Color.white); } } else if (t < warn+.2f) { neckPitch = Kit.Damp(neckPitch, 24, 20, dt); v = fwd*22; if (t > warn && jaw > .5f) { jaw = 0; Telegraph.Strike(this, "mawgrid.bite"); Sfx.Play("boss_bite", Center, 1, .6f, 30); Cam.Quake(Center, .5f, 50); Hero_(coreT.position+fwd*4, "mawgrid.bite"); Vector3 g = transform.position+fwd*11; Fx.Emit(Puff.Chip, g, Vector3.up, .6f, 40, 12, .3f, 2, Color.white, 3); } } else { v = Vector3.MoveTowards(v, Vector3.zero, 60*dt); if (t > warn+.75f) { Expose(Phase == 2 ? 5.5f : 1.5f); Rest(1); } } break;
                case 3: v = Vector3.MoveTowards(v, Vector3.zero, 30*dt); if (t < warn) pitch = Kit.Damp(pitch, -13, 6, dt); else { pitch = Kit.Damp(pitch, count == 1 && Phase == 2 && t < warn+.8f ? -11 : 0, 18, dt); if (count == 0) { count = 1; Telegraph.Strike(this, "mawgrid.stomp"); Stomp(transform.position+fwd*5); if (Phase == 2) Telegraph.Mark(this, "mawgrid.stomp", transform.position, -1, 1); } if (count == 1 && t > warn+1 && Phase == 2) { count = 2; Telegraph.Strike(this, "mawgrid.stomp"); Stomp(transform.position); } if (t > warn+(Phase == 2 ? 1.6f : 1.3f)) Rest(1.3f); } break;
                case 4: Turn(24); v = Vector3.MoveTowards(v, Vector3.zero, 20*dt); Beam(dt, 3.3f, 1.5f); break;
                case 5: Turn(60); v = Vector3.zero; jaw = Kit.Damp(jaw, t < 1.9f ? .8f : 0, 6, dt); if (t > .7f && count < (Phase == 2 ? 6 : 4) && t > .7f+count*.2f) { count++; Vector3 p = coreT.position+fwd*3; Fx.Explode(p, 1.6f, Boom.Pixel, false); Sfx.Play("px_spawn", p); var s = Foe.All.Count < 12 ? Foe.Spawn<Skitter>(p, yaw) : null; if (s) { s.Awake = true; s.Pull(fwd*13+Vector3.up*8+transform.right*Kit.R(-6, 6)); } } if (t > 2.6f) Rest(2); break;
                case 6: v = Vector3.zero; if (t < warn) { yaw -= 34*dt; if (Kit.Chance(dt*14)) Fx.Emit(Puff.Dust, transform.position-fwd*11, Vector3.up, .7f, 1, 4, 1.2f, .8f, new Color(.8f, .75f, .67f, .5f), 2); } if (t > warn && t < warn+.5f) { if (count < 0) { count = 0; Telegraph.Strike(this, "mawgrid.tail"); Sfx.Play("swing_heavy", Center, 1, .55f, 30); } yaw += 720*dt; if (count == 0 && dist < 17 && H.Center.y < transform.position.y+7) { count = 1; Hero_(H.Center, "mawgrid.tail"); } Fx.Emit(Puff.Dust, transform.position-Quaternion.Euler(0, yaw, 0)*Vector3.forward*11, Vector3.up, .7f, 2, 6, 1.8f, 1, new Color(.8f, .75f, .67f, .6f)); } if (t > warn+1.15f) Rest(1); break;
                case 9: v = Vector3.zero; pitch = Kit.Damp(pitch, t < .5f ? 9 : 0, 7, dt); if (t > 1.6f) Rest(.6f); break;
            }
            Vector3 np = transform.position+v*dt; Vector3 off = Kit.Flat(np-home); if (off.magnitude > 48) np = home+off.normalized*48; if (Kit.Ground(np, out var h, 8, 20)) np.y = Mathf.Lerp(transform.position.y, h.point.y, dt*5); transform.position = np; transform.rotation = Quaternion.Euler(0, yaw, 0);
        }
        void Choose(float dist) { t = 0; count = 0; int n; for (int i = 0; ; i++) { float r = UnityEngine.Random.value; bool high = H.Center.y > transform.position.y+9; n = high ? (r < .6f ? 4 : 5) : dist < 13 ? (r < .4f ? 3 : r < .75f ? 6 : 2) : dist < 28 ? (r < .5f ? 2 : r < .72f ? 5 : 4) : r < .55f ? 1 : r < .85f ? 4 : 5; if (Phase == 2 && !high && r < .35f && dist < 26) n = 2; if (n != last || i > 4) break; } last = n; state = n; Announce(n); }
        /// <summary>The same signs as everybody else: a lane for the charge, rings for what comes down, a cross for what no guard stops.</summary>
        void Announce(int n)
        {
            Vector3 fwd = Quaternion.Euler(0, yaw, 0)*Vector3.forward, p = transform.position;
            switch (n)
            {
                case 1:
                    warn = Telegraph.Begin(this, "mawgrid.charge", neck);
                    Telegraph.Lane(this, "mawgrid.charge", fwd, 44, 9, warn);
                    count = -1;
                    break;
                case 2:
                    warn = Telegraph.Begin(this, "mawgrid.bite", neck);
                    Telegraph.Mark(this, "mawgrid.bite", p+fwd*12, -1, warn, false, true);
                    break;
                case 3:
                    warn = Telegraph.Begin(this, "mawgrid.stomp", neck);
                    Telegraph.Mark(this, "mawgrid.stomp", p+fwd*5, -1, warn, false, true);
                    break;
                case 6:
                    warn = Telegraph.Begin(this, "mawgrid.tail", neck);
                    Telegraph.Mark(this, "mawgrid.tail", p, -1, warn, false, true);
                    count = -1;
                    break;
            }
            if (n == 1 || n == 2) Sfx.Play("boss_roar", Center, 1, 1, 40);
            else if (n == 3 || n == 6) Sfx.Play("servo", Center, .8f, .45f, 24);
        }
        void Rest(float w) { state = 0; t = 0; wait = w*(Phase == 2 ? .8f : 1); count = 0; EndBeam(); } void Expose(float s) { open = Mathf.Max(open, s); jaw = 1; state = 0; t = 0; wait = s; if (Phase >= 2) { Sfx.Play("portal_open", Center, 1, 1, 30); Hud.Note("Core exposed"); } }
        bool Wall(Vector3 d, float r) => Physics.SphereCast(transform.position+Vector3.up*4, 2, d, out _, r, L.Sight, QueryTriggerInteraction.Ignore) || Kit.Flat(transform.position+d*3-home).magnitude > 47; void Hero_(Vector3 p, string id) { var a = Attacks.Get(id); if ((H.Center-p).magnitude < a.Radius) H.Take(new Hit { Damage = a.Damage*Settings.EnemyDamage, Dir = (H.Center-transform.position).normalized, Push = a.Push, Kind = a.Element, Point = H.Center, From = this, Attack = a, Via = Source.Melee }); } void Bump(string id) { if (count == 0 && Kit.Flat(H.Center-transform.position).magnitude < Attacks.Get(id).Radius && H.Center.y < transform.position.y+9) { count = 1; Hero_(H.Center, id); } }
        void Stomp(Vector3 p) { Fx.Ring(p, Vector3.up, 1, 26, 1.05f, Fx.White, Fx.Magenta, .10f); Fx.Emit(Puff.Pixel, p, Vector3.up, .7f, 60, 14, .4f, 1.6f, Color.white, 4); Fx.Emit(Puff.Dust, p, Vector3.up, .8f, 30, 10, 2.6f, 1.6f, new Color(.8f, .75f, .67f, .7f), 4); Fx.Scorch(p, Vector3.up, 12, Fx.Magenta); Cam.Quake(p, .85f, 90); Sfx.Play("boss_step", p, 1, .7f, 45); StartCoroutine(Wave(p)); }
        System.Collections.IEnumerator Wave(Vector3 p) { bool hit = false; for (float r = 2, a = 0; a < 1; a += Time.deltaTime) { r = Mathf.Lerp(2, 25, a); if (!hit) { float d = Kit.Flat(H.Center-p).magnitude; if (Mathf.Abs(d-r) < 1.8f && H.transform.position.y < p.y+1.3f) { hit = true; var a_ = Attacks.Get("mawgrid.stomp"); H.Take(new Hit { Damage = a_.Damage*Settings.EnemyDamage, Dir = Kit.Flat(H.Center-p).normalized, Point = H.Center, Push = a_.Push, Kind = Element.Impact, From = this, Attack = a_ }); } } yield return null; } }
        void Beam(float dt, float hold, float chase)
        {
            Transform mz = m.Node("beam"); Vector3 a = mz ? mz.position : Center, want = aim-a; if (count == 0) { shots = 0; from = want+Vector3.Cross(want, Vector3.up).normalized*want.magnitude*.7f; count = 1; warn = Telegraph.Begin(this, "mawgrid.beam", mz); Sfx.Play("beam_start", a, 1, .7f, 40); } float end = warn+hold; if (count == 1 && t >= warn) { count = 2; Telegraph.Strike(this, "mawgrid.beam"); } if (t < warn) { Fx.Flare(a, 1+t*4, .06f, Fx.White, Fx.Magenta); Fx.Emit(Puff.Pixel, a+UnityEngine.Random.onUnitSphere*4, a-transform.position, .8f, 1, 3, .2f, .5f, Color.white); return; } if (t > end) { EndBeam(); if (t > end+.7f) { Rest(1.6f); } return; }
            from = Vector3.RotateTowards(from, want, chase*.28f*dt, 60*dt); Vector3 dir = from.normalized, b = a+dir*120; if (Physics.SphereCast(a, .5f, dir, out var h, 120, L.Sight, QueryTriggerInteraction.Ignore)) { b = h.point; if (Kit.Chance(dt*25)) { Fx.Explode(b, 2, Boom.Pixel, false); Fx.Scorch(b, h.normal, 3, Fx.Magenta, 8); } } beamA.enabled = beamB.enabled = true; beamSound.volume = .9f*Sfx.Effects; foreach (var r in new[] { beamA, beamB }) { r.transform.position = a; r.transform.rotation = Quaternion.LookRotation(b-a); float w = 1.9f+.2f*Mathf.Sin(age*50); r.transform.localScale = new Vector3(w, w, (b-a).magnitude)/transform.lossyScale.x; } shots -= dt; Vector3 p = H.Center-a; float al = Mathf.Clamp(Vector3.Dot(p, dir), 0, (b-a).magnitude); if (shots <= 0 && (p-dir*al).magnitude < 1.7f) { shots = .28f; var d_ = Attacks.Get("mawgrid.beam"); H.Take(new Hit { Damage = d_.Damage*Settings.EnemyDamage, Dir = dir, Point = H.Center, Kind = Element.Energy, Push = d_.Push, From = this, Attack = d_ }); } Cam.Quake(b, .08f, 30);
        }
        void EndBeam() { beamA.enabled = beamB.enabled = false; beamSound.volume = 0; }

        // ---- maze
        void BuildMaze()
        {
            Vector3 c = home; var rnd = new System.Random(11); for (int ring = 0; ring < 2; ring++) { float r = 20+ring*13; int n = 10+ring*6, gapA = rnd.Next(n); for (int i = 0; i < n; i++) { if (i == gapA || i == (gapA+n/3)%n || i == (gapA+2*n/3)%n) continue; float a = (i+.5f)/n*360; Vector3 p = c+Quaternion.Euler(0, a, 0)*Vector3.forward*r; if (!Kit.Ground(p, out var g, 6, 12) || g.point.y > c.y+1.2f) continue; maze.Add(MazeWall.Make(g.point, a, 2*Mathf.PI*r/n*.92f, 3.6f, ring*.5f+i*.05f)); } }
            for (int i = 0; i < 6; i++) { Vector3 p = c+Quaternion.Euler(0, i*60+20, 0)*Vector3.forward*(i%2 == 0 ? 27 : 37); if (Kit.Ground(p, out var g, 6, 12)) lamps.Add(Lamp.Make(g.point+Vector3.up*1.6f)); }
        }
        float eat; void Lamps(float dt) { lamps.RemoveAll(l => !l); eat += dt; if (lamps.Count > 0 && eat > 11 && open <= 0) { eat = 0; var l = lamps[0]; Fx.Beam(l.transform.position, coreT.position, .8f, .5f, Fx.White, Fx.Amber); Health = Mathf.Min(Max*.70f, Health+Max*.035f); Hud.Note("Mawgrid swallowed a lamp and healed. Destroy the lamps first"); Sfx.Play("boss_bite", Center); Destroy(l.gameObject); } }

        // ---- air fight: 1 beam, 2 cube rain, 3 dive, 4 volley, 5 kites
        void Sky(float dt)
        {
            Vector3 d = aim-transform.position; float want = Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg; float rate = state == 3 ? 90 : 55; yaw = Mathf.MoveTowardsAngle(yaw, want, rate*dt); neckPitch = Kit.Damp(neckPitch, Mathf.Clamp(-Mathf.Atan2(d.y-5, Kit.Flat(d).magnitude)*Mathf.Rad2Deg*.6f, -30, 40), 3, dt); Vector3 orbit = home+Quaternion.Euler(0, age*9, 0)*Vector3.forward*24+Vector3.up*(30+Mathf.Sin(age*.6f)*6); if (state != 3) v = Kit.Damp(v, Vector3.ClampMagnitude((orbit-transform.position)*.8f, 13), 1.4f, dt); jaw = Kit.Damp(jaw, state == 0 ? .15f : .9f, 5, dt);
            switch (state)
            {
                case 0: if (t > wait) { t = 0; count = 0; int n; do n = UnityEngine.Random.Range(1, 6); while (n == last); last = n; state = n; warn = 1; if (n == 3) { from = aim; warn = Telegraph.Begin(this, "mawgrid.dive", neck); Telegraph.Mark(this, "mawgrid.dive", aim, -1, warn+.5f, false, true); count = -1; Sfx.Play("boss_roar", Center, .8f, 1.2f, 50); } if (n == 4) { warn = Telegraph.Begin(this, "mawgrid.volley", coreT); count = -1; } } break;
                case 1: Beam(dt, 3.6f, 2.1f); break;
                case 2: if (t > count*.16f && count < 18) { count++; Vector3 p = aim+H.Velocity*.8f+new Vector3(Kit.R(-16, 16), 0, Kit.R(-16, 16)); Vector3 s = new Vector3(p.x, aim.y+45, p.z); var a = Attacks.Get("mawgrid.rain"); var b = Bolt.Shoot(s, Vector3.down*a.Speed, a.Damage*Settings.EnemyDamage, false, Fx.Magenta, Fx.Violet, .9f, "creatures/loot_voxel"); b.Blast = a.Radius; b.Style = Boom.Pixel; b.Radius = .5f; b.Attack = a; b.Done = (o, hit) => Telegraph.Strike(this, "mawgrid.rain", o.transform.position); if (Kit.Ground(s, out var g, 0, 90)) Telegraph.Mark(this, "mawgrid.rain", g.point, -1, (s.y-g.point.y)/a.Speed, count%3 == 1); } if (t > 4) Rest(1.2f); break;
                case 3: if (t < warn) { from = aim+H.Velocity*.5f; Telegraph.Shift(this, "mawgrid.dive", from); v = Kit.Damp(v, -d.normalized*8, 4, dt); } else if (t < 2.5f) { if (count < 0) { count = 0; Telegraph.Strike(this, "mawgrid.dive"); } v = Kit.Damp(v, (from-transform.position-Vector3.up*4).normalized*46, 5, dt); if (count == 0 && (H.Center-Center).magnitude < 9) { count = 1; Hero_(H.Center, "mawgrid.dive"); Sfx.Play("boss_bite", Center, 1, .6f, 30); } if (Kit.Ground(transform.position, out var g2, 2, 5)) { v = Vector3.up*10; Stomp(g2.point); t = 2.5f; } } else { v = Kit.Damp(v, Vector3.up*9, 2, dt); open = Mathf.Max(open, .1f); if (t > 4.4f) Rest(.8f); } break;
                case 4: if (t > warn+Mathf.Max(0, count)*.09f && count < 26) { if (count < 0) { count = 0; Telegraph.Strike(this, "mawgrid.volley"); } count++; var w = Attacks.Get("mawgrid.volley"); Vector3 a = coreT.position+coreT.forward*2, dir = aim+H.Velocity*((aim-a).magnitude/w.Speed)*.8f-a; dir = Quaternion.Euler(Mathf.Sin(count*.9f)*7, Mathf.Cos(count*.7f)*11, 0)*dir; var b = Bolt.Shoot(a, dir.normalized*w.Speed, w.Damage*Settings.EnemyDamage, false, Fx.Coral, Fx.Magenta, .34f); b.Life = 5; b.Attack = w; Sfx.Play("enemy_shot", a, .8f, .7f, 25, .04f); } if (t > 3.6f) Rest(1); break;
                case 5: if (t > .6f && count < 3 && t > .6f+count*.35f) { count++; if (Foe.All.Count < 8) { var k = Foe.Spawn<Kite>(coreT.position+transform.right*(count-2)*5, yaw); k.Awake = true; } } if (t > 2.4f) Rest(2.2f); break;
            }
            transform.position += v*dt; transform.rotation = Quaternion.Euler(0, yaw, 0);
        }

        // ---- procedural body, stepped like old animation frames
        void Body(float dt)
        {
            float s = Phase == 3 || state >= 102 ? 0 : v.magnitude, turn = Mathf.DeltaAngle(yawOld, yaw)/dt; yawOld = yaw; gait += dt*(s*.42f+Mathf.Abs(turn)*.03f); float amp = Mathf.Clamp01((s+Mathf.Abs(turn)*.06f)/3); float step = Mathf.Floor(age*18)/18; bool sky = Phase == 3; float bob = sky ? Mathf.Sin(age*2.6f)*.8f : Mathf.Abs(Mathf.Sin(gait*Mathf.PI))*.5f*amp+Mathf.Sin(age*1.5f)*.12f; if (open > 0 && !sky) bob -= 1.3f; if (body) { body.localPosition = Vector3.up*(bodyY+bob); body.localRotation = Quaternion.Euler(pitch+(sky ? Mathf.Clamp(transform.InverseTransformDirection(v).z*.7f, -16, 24) : 0), 0, sky ? Mathf.Clamp(-transform.InverseTransformDirection(v).x*1.2f, -22, 22) : Mathf.Sin(gait*Mathf.PI)*2.5f*amp); }
            float before = sinceStep; sinceStep = gait%1; if (sinceStep < before && amp > .3f && !sky) { Cam.Quake(transform.position, .18f, 45); Sfx.Play("boss_step", transform.position, .55f, 1.1f, 25); Fx.Emit(Puff.Dust, transform.position+transform.right*Kit.R(-6, 6), Vector3.up, .8f, 5, 4, 1.4f, 1, new Color(.8f, .75f, .67f, .5f), 2); }
            for (int i = 0; i < 6; i++) { if (!leg[i]) continue; int side = i%2 == 0 ? -1 : 1; float ph = gait*Mathf.PI*2+(i == 0 || i == 3 || i == 4 ? 0 : Mathf.PI), sw = Mathf.Sin(ph)*20*amp, up = Mathf.Max(0, Mathf.Cos(ph))*18*amp; leg[i].localRotation = sky ? Quaternion.Euler(12+Mathf.Sin(age*2+i)*8, 0, side*(16+Mathf.Sin(age*1.7f+i)*6)) : Quaternion.Euler(0, sw*side*-1, side*(up+(open > 0 ? 9 : 0))); if (shin[i]) shin[i].localRotation = sky ? Quaternion.Euler(20+Mathf.Sin(age*2.3f+i)*10, 0, 0) : Quaternion.Euler(0, 0, side*(-up*.8f-(open > 0 ? 9 : 0))); }
            float j = open > 0 && Phase == 2 ? 1 : jaw, chat = open > 0 ? Mathf.Sin(age*14)*3 : 0; if (jawT) jawT.localRotation = Quaternion.Euler(-34*j+chat, 0, 0); if (jawB) jawB.localRotation = Quaternion.Euler(34*j-chat, 0, 0); if (jawL) jawL.localRotation = Quaternion.Euler(0, -36*j, 0); if (jawR) jawR.localRotation = Quaternion.Euler(0, 36*j, 0); neckYaw = Kit.Damp(neckYaw, Mathf.Clamp(Mathf.DeltaAngle(yaw, Mathf.Atan2((aim-transform.position).x, (aim-transform.position).z)*Mathf.Rad2Deg), -38, 38)*(state == 1 ? 0 : .8f), 3, dt); if (neck) neck.localRotation = Quaternion.Euler(neckPitch+(open > 0 && !sky ? 14 : 0), neckYaw, Mathf.Sin(step*1.1f)*2); if (lure) lure.localRotation = Quaternion.Euler(Mathf.Sin(age*1.9f)*6+(state == 4 ? 14 : 0), Mathf.Sin(age*1.3f)*12, 0); if (coreT) coreT.localRotation = Quaternion.Euler(0, 0, step*90); for (int i = 0; i < 3; i++) if (tail[i]) tail[i].localRotation = Quaternion.Euler(Mathf.Sin(age*1.2f-i*.7f)*7+(state == 6 ? 14 : 0), Mathf.Sin(age*1.7f-i*.8f)*13-turn*.05f+(state == 6 && Phase < 3 && t < warn ? 30*Kit.Ease(t/warn) : 0), 0);
            float f = Mathf.Sin(age*(state == 3 ? 3 : 5.2f)); if (wing[0]) { wing[0].localRotation = Quaternion.Euler(0, 0, f*24-6); wing[1].localRotation = Quaternion.Euler(0, 0, Mathf.Sin(age*5.2f-.9f)*22); wing[2].localRotation = Quaternion.Euler(0, 0, -f*24+6); wing[3].localRotation = Quaternion.Euler(0, 0, -Mathf.Sin(age*5.2f-.9f)*22); if (f > .98f && Kit.Chance(.5f)) { Fx.Emit(Puff.Dust, transform.position, Vector3.down, .4f, 2, 12, 3, 1, new Color(.8f, .78f, .74f, .3f), 9); Sfx.Play("swing_heavy", Center, .9f, 1, 30, .4f); } }
        }
        float yawOld;
    }

    /// <summary>Wall of the maze: rises in steps, blocks shots, can be blown apart.</summary>
    public sealed class MazeWall : MonoBehaviour, ITarget
    {
        float hp = 240, age, delay, high; bool down; Vector3 at; public int Side => 2; public bool Alive => this && hp > 0 && !down; public Vector3 Center => transform.position+Vector3.up*high*.5f; public float Radius => 1.6f; public int Surface => 1; static Mesh cube; static Material mat;
        public static MazeWall Make(Vector3 p, float yaw, float width, float height, float delay)
        {
            if (!cube) { var t = GameObject.CreatePrimitive(PrimitiveType.Cube); cube = t.GetComponent<MeshFilter>().sharedMesh; Destroy(t); } if (!mat) { mat = Kit.Mat("px_black"); } var go = new GameObject("maze") { layer = L.World }; var w = go.AddComponent<MazeWall>(); w.at = p; w.high = height; w.delay = delay; go.transform.SetPositionAndRotation(p+Vector3.down*(height+.3f), Quaternion.Euler(0, yaw, 0)); var bc = go.AddComponent<BoxCollider>(); bc.center = Vector3.up*height*.5f; bc.size = new Vector3(width, height, 1.4f); int n = Mathf.Max(2, Mathf.RoundToInt(width/1.4f)); for (int i = 0; i < n; i++) for (int j = 0; j < 3; j++) { var c = Kit.Child(go.transform, "c", new Vector3((i+.5f)/n*width-width*.5f, (j+.5f)*height/3, 0)); c.gameObject.AddComponent<MeshFilter>().sharedMesh = cube; c.gameObject.AddComponent<MeshRenderer>().sharedMaterial = j == 2 ? Kit.Mat("px_cyan") : (i+j)%4 == 0 ? Kit.Mat("px_violet") : mat; c.localScale = new Vector3(width/n*.96f, height/3*.96f, 1.4f*(j == 2 ? .8f : 1)); } Combat.Targets.Add(w); return w;
        }
        void OnDestroy() => Combat.Targets.Remove(this); public void Sink() { down = true; age = 0; at = transform.position; }
        void Update() { age += Time.deltaTime; if (down) { transform.position = at+Vector3.down*age*6; if (age > 1) Destroy(gameObject); return; } float k = Mathf.Clamp01((age-delay)*1.3f); if (k <= 0) return; if (transform.position.y < at.y-.01f) { float s = Mathf.Floor(k*6)/6; float y = at.y-(high+.3f)*(1-s); if (y > transform.position.y+.01f) { Sfx.Play("block_place", at, .5f, 1, 14, .05f); Fx.Emit(Puff.Pixel, at, Vector3.up, .7f, 5, 5, .2f, .8f, Color.white, 1); } transform.position = new Vector3(at.x, y, at.z); } }
        public bool Take(Hit h) { if (!Alive) return false; hp -= h.Damage; Sfx.Play("block_break", h.Point, .4f, 1, 5, .06f); if (hp <= 0) { Fx.Explode(Center, 3, Boom.Pixel); for (int i = transform.childCount-1; i >= 0; i -= 2) { var c = transform.GetChild(i); Debris.Throw(c, h.Dir*7+Vector3.up*Kit.R(2, 6), 4); } Destroy(gameObject); } return true; }
    }

    /// <summary>Light that Mawgrid eats to heal.</summary>
    public sealed class Lamp : MonoBehaviour, ITarget
    {
        float hp = 60, age; public int Side => 1; public bool Alive => this && hp > 0; public Vector3 Center => transform.position; public float Radius => .7f; public int Surface => 1; Transform g;
        public static Lamp Make(Vector3 p) { var go = new GameObject("lamp") { layer = L.Foe }; go.transform.position = p; var l = go.AddComponent<Lamp>(); go.AddComponent<SphereCollider>().radius = .7f; var m = Kit.Spawn("creatures/loot_voxel", go.transform); m.transform.localScale = Vector3.one*3; m.Layer(L.Foe); foreach (var c in m.GetComponentsInChildren<Collider>()) Destroy(c); l.g = Fx.Surface(go.transform, Fx.Quad, 0, Fx.Amber, Fx.White*.4f, Vector4.zero, .2f).transform; l.g.localScale = Vector3.one*4; Combat.Targets.Add(l); return l; }
        void OnDestroy() => Combat.Targets.Remove(this); void Update() { age += Time.deltaTime; transform.GetChild(0).localRotation = Quaternion.Euler(20, age*70, 0); g.rotation = Cam.View.transform.rotation; g.localScale = Vector3.one*(4+Mathf.Sin(age*4)*.6f); }
        public bool Take(Hit h) { hp -= h.Damage; if (hp <= 0) { Fx.Explode(Center, 2.4f, Boom.Gold); Pickup.Drop("heart", 20, Center); Destroy(gameObject); } return true; }
    }
}
