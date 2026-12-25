using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Shared behaviour of all enemies: health, stagger, steering around obstacles, falling, death and loot. Subclasses add attacks and motion.</summary>
    public abstract partial class Foe : MonoBehaviour, ITarget
    {
        public static readonly List<Foe> All = new List<Foe>(); [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() { All.Clear(); attackers = 0; Alerted = null; Noise = null; }
        public string Name; public float Health, Max = 100, Weight = 1, Pace = 5, Size = .6f, Height = 1, Sense = 60; public int Tier = 1; public bool Pixel = true, Flier; public NxModel M; protected Vector3 V; protected float flash, stagger, think, age, stun, yaw; protected bool grounded, dead; protected ITarget aim; public Vector3 Home; public float Leash = 70; public event Action<Foe> Died; protected AudioSource voice; static int attackers; int token; float tokenT; Vector3 avoid; float avoidT;
        public virtual int Side => 1; public bool Alive => this && !dead; public virtual Vector3 Center => transform.position+Vector3.up*Height*.5f; public float Radius => Size; public int Surface => Pixel ? 1 : 2; public float Ratio => Mathf.Clamp01(Health/Max); public float LastHit = -99;

        public static T Spawn<T>(Vector3 p, float yaw = 0) where T : Foe
        {
            var go = new GameObject(typeof(T).Name) { layer = L.Foe }; go.transform.position = p; var f = go.AddComponent<T>(); f.yaw = yaw; f.Home = p; f.Setup(); f.Health = f.Max *= 1+.07f*(Game.Profile.Level-1); f.M.Own(); f.M.Layer(L.Foe); var c = go.AddComponent<CapsuleCollider>(); c.radius = f.Size*.85f; c.height = Mathf.Max(f.Height, c.radius*2); c.center = Vector3.up*f.Height*.5f; go.transform.rotation = Quaternion.Euler(0, yaw, 0); Combat.Targets.Add(f); All.Add(f); f.Arrive(); return f;
        }
        protected abstract void Setup(); protected abstract void Think(float dt); protected virtual void Motion(float dt) { }
        protected void Weak(Transform t, float r, Vector3 c = default) { if (!t) return; var o = Kit.Child(t, "weak", c).gameObject; o.layer = L.Foe; var s = o.AddComponent<SphereCollider>(); s.radius = r; }
        protected virtual void Arrive()
        {
            if (Pixel) { Fx.Explode(Center, Height*.9f, Boom.Pixel, false); Fx.Beam(transform.position, transform.position+Vector3.up*22, Size*1.6f, .5f, Fx.White, Fx.Magenta); Sfx.Play("px_spawn", Center, .8f); foreach (var p in M.parts) if (p.renderer) p.renderer.transform.localScale = Vector3.one; build = 0; } else build = 1;
        }
        float build = 1;
        void OnDestroy() { Release(); Combat.Targets.Remove(this); All.Remove(this); }

        /// <summary>Places taken by attackers right now, for tests.</summary>
        public static int Attackers => attackers;
        /// <summary>Ask for a place among those who may attack at once. Who stands outside the picture needs two, so nobody is overrun from behind.</summary>
        protected bool Token(float hold = 1.6f)
        {
            if (token > 0) return true;
            var h = Game.Hero;
            int price = Attacks.Price(!Cam.View || Cam.OnScreen(Center, out _));
            if (attackers+price > Attacks.Slots(Settings.Difficulty, h ? h.Health/Mathf.Max(1, h.MaxHealth) : 1)) return false;
            token = price;
            attackers += price;
            tokenT = hold;
            return true;
        }
        protected void Release()
        {
            if (token <= 0) return;
            attackers = Mathf.Max(0, attackers-token);
            token = 0;
        }
        protected Vector3 To => aim != null ? aim.Center-Center : Vector3.forward; protected float Far => To.magnitude; protected bool Sees => aim != null && !Physics.Linecast(Center, aim.Center, L.Sight, QueryTriggerInteraction.Ignore);

        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0 || dead) return; dt = Statuses(dt); age += dt; flash = Kit.Damp(flash, 0, 11, dt); if (build < 1) { build = Mathf.Min(1, build+dt*2.2f); float s = Mathf.Floor(build*8)/8; M.transform.localScale = new Vector3(1+(1-s)*.6f, Mathf.Max(.12f, s), 1+(1-s)*.6f)*Bulk; } M.State(new Vector4(1, Mathf.Max(flash, frozen > 0 ? .9f : 0), 0, stun > 0 ? .6f : 0), Glow);
            if (token > 0 && (tokenT -= dt) < 0) Release(); var h = Game.Hero; aim = Rival?.Invoke() ?? (h && h.Alive ? h : null); bool near = !Watchful && h && (h.transform.position-transform.position).sqrMagnitude < Sense*Sense; if (!Awake && near && (Sees || (h.transform.position-transform.position).sqrMagnitude < 200)) { Awake = true; Alert(); foreach (var f in All) if (f != this && !f.Awake && !f.Watchful && (f.transform.position-transform.position).sqrMagnitude < 700) f.Awake = true; }
            if (frozen > 0) { } else if (stun > 0) { stun -= dt; if (!Pixel && Kit.Chance(dt*10)) Fx.Beam(Center, Center+UnityEngine.Random.insideUnitSphere*Size*1.5f, .08f, .08f, Fx.White, Fx.Cyan, true); } else if (build >= 1) { if (Awake && aim != null) Think(dt); else Idle(dt); } stagger = Mathf.MoveTowards(stagger, 0, dt*14); Move(dt); if (frozen <= 0) Motion(dt); Flinch(dt); EliteTick(dt); if (transform.position.y < World.Water-2) { Health = 0; Fall(new Hit { Dir = Vector3.up }); }
        }
        protected virtual void Alert() => Sfx.Play(Pixel ? "px_chirp" : "bot_alert", Center, .6f, 1, 7, .2f); float wanderT; Vector3 wander;
        /// <summary>Somebody else to fight than the hero, null for the hero. Only for battles with more than two sides of one.</summary>
        public Func<ITarget> Rival;
        /// <summary>Whom this one is after.</summary>
        public ITarget Against => aim;
        /// <summary>Replaces the idle wandering, for guards on a route.</summary>
        public Action<float> Duty;
        public void Go(Vector3 target, float k, float dt) => Walk(target-transform.position, k, dt);
        public void Gaze(Vector3 dir, float dt) { Brake(dt); Face(dir, 5, dt); }
        protected virtual void Idle(float dt) { if (Duty != null) { Duty(dt); return; } wanderT -= dt; if (wanderT <= 0) { wanderT = Kit.R(2, 5); var r = UnityEngine.Random.insideUnitCircle*6; wander = Kit.Chance(.4f) ? transform.position : Home+new Vector3(r.x, 0, r.y); } Walk(wander-transform.position, .35f, dt); }

        /// <summary>Accelerate towards a direction, bending around walls and other enemies.</summary>
        protected void Walk(Vector3 d, float k, float dt, bool face = true)
        {
            d = Flier ? d : Kit.Flat(d); if (d.magnitude < .6f) { Brake(dt); return; } d.Normalize(); avoidT -= dt; if (avoidT <= 0) { avoidT = Kit.R(.12f, .2f); avoid = Vector3.zero; Vector3 o = transform.position+Vector3.up*Mathf.Min(1, Height*.6f); if (Physics.SphereCast(o, Size*.6f, d, out var h, 2.5f+V.magnitude*.4f, L.Sight, QueryTriggerInteraction.Ignore) && h.normal.y < .5f) { Vector3 best = Vector3.zero; float score = -9; for (int i = 1; i <= 4; i++) for (int s = -1; s <= 1; s += 2) { var q = Quaternion.Euler(0, s*i*32, 0)*d; bool clear = !Physics.SphereCast(o, Size*.6f, q, out var g, 4, L.Sight, QueryTriggerInteraction.Ignore); float w = (clear ? 3 : g.distance*.4f)-i*.35f; if (w > score) { score = w; best = q; } } avoid = best*2.2f; if (Flier) avoid += Vector3.up; } foreach (var f in All) if (f != this) { var x = transform.position-f.transform.position; float m = x.magnitude, r = Size+f.Size+.5f; if (m < r && m > .01f) avoid += x/m*(1-m/r)*1.6f; } }
            Vector3 want = (d+avoid).normalized*Pace*k; if (Flier) V = Kit.Damp(V, want, 3, dt); else { var f2 = Vector3.MoveTowards(Kit.Flat(V), want, (grounded ? 30 : 6)*dt); V = new Vector3(f2.x, V.y, f2.z); } if (face) Face(want, 7, dt);
        }
        protected void Brake(float dt) { if (Flier) V = Kit.Damp(V, Vector3.zero, 3, dt); else { var f = Vector3.MoveTowards(Kit.Flat(V), Vector3.zero, 26*dt); V = new Vector3(f.x, V.y, f.z); } }
        protected void Face(Vector3 d, float rate, float dt) { d = Kit.Flat(d); if (d.sqrMagnitude < .01f) return; yaw = Mathf.LerpAngle(yaw, Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg, 1-Mathf.Exp(-rate*dt)); transform.rotation = Quaternion.Euler(0, yaw, 0); }
        void Move(float dt)
        {
            if (lifted > 0) Rise(dt); else if (!Flier) V.y -= (juggle > 0 ? 11 : 26)*dt; else if (stun > 0) V.y -= 10*dt; Vector3 p = transform.position, step = V*dt; RaycastHit h;
            // What is left after one wall can lead into the next: without the second look a hard throw into a corner ends inside the building, where no ray sees a floor.
            for (int k = 0; k < 3; k++) { float len = step.magnitude; if (len < .0005f || !Physics.SphereCast(p+Vector3.up*(Size+.25f), Size*.7f, step/len, out h, len+.05f, L.Sight, QueryTriggerInteraction.Ignore) || h.normal.y >= .6f) break; V = k < 2 ? Vector3.ProjectOnPlane(V, h.normal) : new Vector3(0, Mathf.Min(0, V.y), 0); step = V*dt; } p += step;
            if (Flier) { if (Kit.Ground(p, out var g, 3, 1.4f) && p.y < g.point.y+1.4f) { p.y = Mathf.Lerp(p.y, g.point.y+1.4f, dt*6); if (V.y < 0) V.y = 0; } }
            else { bool was = grounded; /* the ray starts above the old position, or a long frame puts it below the ground and the enemy falls out of the world */ bool land = Kit.Ground(p, out h, 1.1f+Mathf.Max(0, -step.y), was ? .5f : .05f+Mathf.Max(0, -step.y)); grounded = V.y <= .1f && land; if (grounded) { if (!was && V.y < -9) { Touch(-V.y); Dropped(-V.y); } p.y = h.point.y; V.y = Mathf.Min(0, V.y); if (V.y < -1) V.y = -1; } } transform.position = p;
        }
        protected virtual void Touch(float speed) { Fx.Emit(Puff.Dust, transform.position, Vector3.up, .8f, 5, 2.5f, .5f, .7f, new Color(.8f, .75f, .67f, .5f)); }
        public void Pull(Vector3 dv) { V += dv; grounded = false; stagger = Mathf.Max(stagger, 20); }

        public virtual bool Take(Hit h)
        {
            if (dead || build < .4f) return false;
            h = React(h);
            Awake = true;
            LastHit = Time.time;
            if (stun > 0) h.Damage *= 1.25f;
            Health -= h.Damage;
            stagger += h.Stagger/Weight;
            if (h.Kind == Element.Shock && !Pixel) Halt((h.FromHero && Game.Profile.Has("t_overload") ? 4.4f : 2.2f)/Weight);
            if (h.Push > 0)
            {
                V += h.Dir*h.Push/Mathf.Max(.5f, Weight);
                if (h.Push/Weight > 9) { V.y = Mathf.Max(V.y, 5); grounded = false; }
            }
            if (stagger > 60 && !Steady)
            {
                // The blow that takes the balance is shown as a heavy one, also when many light ones came before it.
                stagger = 0;
                h.Heavy = true;
                stun = Mathf.Max(stun, .8f/Weight);
                Release();
                Telegraph.Cancel(this);
                Staggered();
            }
            Thrown(h);
            // The light of a hit sits where it landed; the whole body only answers faintly, or a fast weapon turns the enemy into a white shape.
            flash = Mathf.Max(flash, Impacts.Of(Impact.Land(this, h, h.Damage, Max, Weight, Health <= 0)).Glow);
            if (Health <= 0) Fall(h);
            return true;
        }
        protected virtual void Staggered() { }
        protected virtual void Fall(Hit h)
        {
            if (dead) return; dead = true; Release(); Telegraph.Cancel(this); if (voice) Destroy(voice.gameObject); Game.Kill(this, h); Died?.Invoke(this); EliteEnd(); if (Collapse(h)) { Drops(); if (!Stays) Destroy(gameObject); return; } if (Pixel) { Fx.Explode(Center, Height*1.3f, Boom.Pixel, false); Fx.Emit(Puff.Pixel, Center, h.Dir+Vector3.up*.4f, .7f, 26, 9, .24f, 1.6f, Color.white, Size); Sfx.Play("px_death", Center); } else { Fx.Explode(Center, Height*.9f, Boom.Fire); }
            M.State(new Vector4(1, 0, 0, 0)); int n = 0; foreach (var node in M.nodes) { if (!node || n >= (Settings.Quality < 2 ? 3 : 7) || node == M.transform || node.name.Contains("_lod")) continue; var r = node.GetComponent<MeshRenderer>(); if (!r || !r.enabled || node.childCount > 3 && Kit.Chance(.5f)) continue; var c = Instantiate(node.gameObject, node.position, node.rotation).transform; c.localScale = node.lossyScale; for (int i = c.childCount-1; i >= 0; i--) { var part = c.GetChild(i).gameObject; part.SetActive(false); Destroy(part); } Debris.Throw(c, h.Dir*Mathf.Min(14, 4+h.Push*.6f)+Vector3.up*Kit.R(2, 6)+UnityEngine.Random.insideUnitSphere*3, Kit.R(4, 8)); n++; } Drops(); Destroy(gameObject);
        }
        protected virtual void Drops() { foreach (var d in Loot.Roll(Game.Rng, Mathf.Min(3, Tier+(Kind != Elite.None ? 1 : 0)), Pixel)) Pickup.Drop(d.Id, d.N, Center); }
        /// <summary>One shot of an attack from the table. Damage and speed come from there.</summary>
        protected Bolt Fire(string id, Transform muzzle, Vector3 dir, float size, Color a, Color b, string sound, float vol = .7f)
        {
            var d = Attacks.Get(id);
            Vector3 p = muzzle ? muzzle.position : Center;
            var o = Bolt.Shoot(p, dir.normalized*d.Speed, d.Damage*Settings.EnemyDamage, false, a, b, size);
            o.Life = 4;
            o.Attack = d;
            Fx.Flare(p, size*2.4f, .08f, a, b);
            Sfx.Play(sound, p, vol, Kit.R(.95f, 1.06f), 8, .05f);
            return o;
        }
        protected Vector3 Lead(Vector3 from, float speed) { if (aim == null) return transform.forward; Vector3 v = Game.Hero.Velocity; Vector3 d = aim.Center-from; float t = d.magnitude/speed; return aim.Center+v*t*.75f-from; }
        /// <summary>One blow of an attack from the table, around a place. True when it reached the hero.</summary>
        protected bool Strike(Vector3 at, string id, float r = -1)
        {
            var h = Game.Hero;
            var d = Attacks.Get(id);
            if (r < 0) r = d.Radius;
            if (!h || !h.Alive || (h.Center-at).magnitude >= r+h.Radius) return false;
            h.Take(new Hit { Damage = d.Damage*Settings.EnemyDamage, Dir = (h.Center-Center).normalized, Point = h.Center, Kind = Element.Impact, Push = d.Push, From = this, Attack = d, Via = Source.Melee });
            return true;
        }
    }

    /// <summary>Small hopping pixel crab. Comes in groups, jumps at the throat.</summary>
    public sealed class Skitter : Foe
    {
        float wind = -1, rest, warn; Transform body, jaw; readonly Transform[] legs = new Transform[6]; bool leap;
        protected override void Setup() { Name = "Skitter"; Max = 70; Size = .55f; Height = 1; Pace = 8.5f; Weight = .8f; M = Kit.Spawn("creatures/px_skitter", transform); body = M.Node("body"); jaw = M.Node("jaw"); for (int i = 0; i < 6; i++) legs[i] = M.Node("leg_"+(i+1)); Weak(M.Node("mouth"), .24f); rest = Kit.R(.2f, 1.2f); }
        protected override void Think(float dt)
        {
            if (leap) { if (!grounded) { if (Far < 1.6f) { Strike(Center, "skitter.leap"); leap = false; Sfx.Play("boss_bite", Center, .7f); } return; } leap = false; rest = Kit.R(.8f, 1.6f); Release(); }
            if (wind >= 0) { Brake(dt); Face(To, 10, dt); wind += dt; if (wind > warn) { wind = -1; leap = true; Telegraph.Strike(this, "skitter.leap"); Vector3 d = To; float t = Mathf.Clamp(d.magnitude/15, .3f, .75f); V = Kit.Flat(d)/t+Vector3.up*(13*t+Mathf.Max(0, d.y)/t*.8f); grounded = false; Sfx.Play("px_chirp", Center, .6f); } return; }
            rest -= dt; if (Far < 9.5f && To.y < 6 && rest <= 0 && grounded && Token()) { wind = 0; warn = Telegraph.Begin(this, "skitter.leap", M.Node("mouth")); return; } if (Far < 4 && rest > 0) Walk(-To+transform.right*3, .7f, dt); else Walk(To+Quaternion.Euler(0, 90, 0)*To*Mathf.Sin(age*.8f+Home.x)*.6f, 1, dt);
        }
        protected override void Staggered() { wind = -1; leap = false; }
        protected override void Motion(float dt) { float s = Kit.Flat(V).magnitude, f = Mathf.Floor(age*12)/12*(5+s*1.8f); if (body) { float hop = grounded ? Mathf.Abs(Mathf.Sin(f))*.12f*Mathf.Clamp01(s/4) : 0; body.localPosition = new Vector3(0, hop-(wind >= 0 ? .22f : 0), 0); body.localRotation = Quaternion.Euler(leap ? -18 : wind >= 0 ? 14 : 0, 0, stun > 0 ? Mathf.Sin(age*40)*7 : 0); } if (jaw) jaw.localRotation = Quaternion.Euler(wind >= 0 ? wind*70 : leap ? 38 : 6+Mathf.Sin(age*5)*5, 0, 0); for (int i = 0; i < 6; i++) if (legs[i]) { float side = i%2 == 0 ? -1 : 1, ph = f+(i/2)*1.9f+(side > 0 ? Mathf.PI : 0); legs[i].localRotation = leap ? Quaternion.Euler(-30, 0, side*-28) : Quaternion.Euler(0, Mathf.Sin(ph)*26*Mathf.Clamp01(s/3), side*Mathf.Max(0, Mathf.Cos(ph))*22*Mathf.Clamp01(s/3)); } }
    }

    /// <summary>Knight on two legs. Lowers the lance, marks the line, then runs it down.</summary>
    public sealed class Lancer : Foe
    {
        int state; float t, warn; Vector3 line; Transform pelvis, torso, head, armR, armL, legL, legR, shinL, shinR; bool struck;
        protected override void Setup() { Name = "Lancer"; Max = 170; Size = .8f; Height = 2.4f; Pace = 5.5f; Weight = 1.7f; Tier = 2; M = Kit.Spawn("creatures/px_lancer", transform); pelvis = M.Node("pelvis"); torso = M.Node("torso"); head = M.Node("head"); armR = M.Node("arm_r"); armL = M.Node("arm_l"); legL = M.Node("leg_l"); legR = M.Node("leg_r"); shinL = M.Node("shin_l"); shinR = M.Node("shin_r"); Weak(head, .42f, Vector3.up*.3f); t = Kit.R(-1, .5f); }
        protected override void Think(float dt)
        {
            t += dt; switch (state)
            {
                case 0: Vector3 side = Quaternion.Euler(0, 70, 0)*To; if (Far > 20) Walk(To, 1, dt); else if (Far < 7) Walk(-To, .8f, dt, false); else Walk(side, .5f, dt, false); Face(To, 5, dt); if (t > 1.6f && Far < 24 && Mathf.Abs(To.y) < 5 && Sees && Token(3)) { state = 1; t = 0; line = Kit.Flat(To).normalized; warn = Telegraph.Begin(this, "lancer.charge"); Telegraph.Lane(this, "lancer.charge", line, 21, 2.6f, warn); Sfx.Play("px_chirp", Center, .6f); } break;
                case 1: Brake(dt); if (t < warn-.25f) { line = Kit.Flat(To).normalized; Face(line, 9, dt); Telegraph.Aim(this, line); } if (t > warn) { state = 2; t = 0; struck = false; Telegraph.Strike(this, "lancer.charge"); Sfx.Play("swing_heavy", Center, .7f, 1.1f); } break;
                case 2: V = new Vector3(line.x*25, V.y, line.z*25); Fx.Emit(Puff.Pixel, transform.position+Vector3.up*.3f, -line, .4f, 1, 4, .16f, .7f, Color.white); if (!struck) { var h = Game.Hero; Vector3 d = h.Center-(Center+line*1.4f); if (d.magnitude < 1.9f) { struck = true; Strike(h.Center, "lancer.charge"); } } bool wall = Physics.Raycast(Center, line, 1.8f, L.Sight); if (t > .85f || wall) { if (wall) { stun = 1.6f; Cam.Quake(Center, .3f, 25); Sfx.Play("crash", Center, .6f); Fx.Impact(Center+line*1.8f, -line, 1, 0, true); } state = 3; t = 0; Release(); } break;
                case 3: Brake(dt); if (t > .9f) { state = 0; t = Kit.R(-1.2f, .2f); } break;
            }
        }
        protected override void Staggered() { state = 3; t = 0; }
        protected override void Motion(float dt)
        {
            float s = Kit.Flat(V).magnitude, k = Mathf.Clamp01(s/4), ph = Mathf.Floor(age*14)/14*(4+s*.7f); void R(Transform a, float x, float y = 0, float z = 0) { if (a) a.localRotation = Kit.Damp(a.localRotation, Quaternion.Euler(x, y, z), 16, dt); } if (pelvis) pelvis.localPosition = new Vector3(0, 1+Mathf.Abs(Mathf.Sin(ph))*.08f*k-(state == 1 ? .22f : 0), 0);
            R(legL, Mathf.Sin(ph)*38*k-(state == 1 ? 25 : 0)); R(legR, -Mathf.Sin(ph)*38*k+(state == 1 ? 22 : 0)); R(shinL, Mathf.Max(0, -Mathf.Cos(ph))*30*k); R(shinR, Mathf.Max(0, Mathf.Cos(ph))*30*k); R(torso, state == 2 ? 24 : state == 1 ? 12 : stun > 0 ? 22 : 3, state == 1 ? -14 : 0, stun > 0 ? Mathf.Sin(age*30)*6 : 0); R(armR, state == 0 ? -52+Mathf.Sin(age*2)*4 : state == 1 ? 8 : state == 2 ? -4 : 20); R(armL, state == 2 ? 40 : -Mathf.Sin(ph)*24*k, 0, -8); R(head, stun > 0 ? 24 : 0, Mathf.Sin(age*1.3f)*10);
        }
    }

    /// <summary>Manta-like flier. Strafes in formation, fires fans of cubes, sometimes dives.</summary>
    public sealed class Kite : Foe
    {
        float t, ph, dive = -1; int volley; Transform body, wl, wr, tail; Vector3 slot;
        public override Vector3 Center => transform.position;
        protected override void Setup() { Name = "Kite"; Flier = true; Max = 80; Size = 1; Height = 1; Pace = 17; Weight = .7f; Sense = 110; M = Kit.Spawn("creatures/px_kite", transform); body = M.Node("body"); wl = M.Node("wing_l"); wr = M.Node("wing_r"); tail = M.Node("tail"); ph = Kit.R(0, 9); t = Kit.R(-1, 1); Weak(body, .34f, Vector3.forward*.7f); }
        protected override void Think(float dt)
        {
            t += dt;
            if (dive >= 0) { Dive(dt); return; }
            Vector3 h = aim.Center;
            float a = ph+age*.55f;
            slot = h+new Vector3(Mathf.Cos(a)*15, 6+Mathf.Sin(age*.9f+ph)*3, Mathf.Sin(a)*15);
            if (Game.Hero.Flying && Game.Hero.Velocity.magnitude > 20) slot += Game.Hero.Velocity*.8f;
            Vector3 d = slot-transform.position;
            Walk(d, Mathf.Clamp(d.magnitude/8, .25f, 2.4f), dt, false);
            Face(To, 6, dt);
            if (volley > 0) Volley();
            else if (t > 2.2f && Far < 45 && Sees && Token(2))
            {
                volley = 3;
                t = -Telegraph.Begin(this, "kite.volley", M.Node("muzzle"));
            }
        }
        void Volley()
        {
            if (t < 0) return;
            if (volley == 3) Telegraph.Strike(this, "kite.volley");
            volley--;
            t = -.25f;
            Vector3 dir = Lead(M.At("muzzle"), Attacks.Get("kite.volley").Speed);
            for (int i = -1; i <= 1; i++) Fire("kite.volley", M.Node("muzzle"), Quaternion.Euler(0, i*5, 0)*dir, .22f, Fx.Magenta, Fx.Coral, "enemy_shot", .5f);
            if (volley > 0) return;
            t = Kit.R(-1.6f, 0);
            Release();
            if (!Kit.Chance(.3f) || !Token(3.4f)) return;
            dive = Telegraph.Begin(this, "kite.dive");
            t = 0;
            Sfx.Play("px_chirp", Center, .6f);
        }
        /// <summary>Stands still in the air and folds its wings first, then comes down.</summary>
        void Dive(float dt)
        {
            if (t < dive)
            {
                Brake(dt);
                Face(To, 9, dt);
                return;
            }
            if (t-dt < dive) Telegraph.Strike(this, "kite.dive");
            Walk(To, 2.1f, dt);
            bool there = Far < 2.2f;
            if (!there && t < dive+2.4f) return;
            if (there)
            {
                Strike(Center, "kite.dive");
                V = V.normalized*12+Vector3.up*8;
            }
            dive = -1;
            t = 0;
            Release();
        }
        protected override void Staggered() { dive = -1; volley = 0; t = 0; }
        protected override void Motion(float dt) { bool dive = this.dive >= 0; float f = Mathf.Sin(Mathf.Floor(age*16)/16*(dive ? 3 : 8)+ph)*(dive ? 6 : 26); if (wl) wl.localRotation = Quaternion.Euler(0, 0, -f+(dive ? 24 : 0)); if (wr) wr.localRotation = Quaternion.Euler(0, 0, f-(dive ? 24 : 0)); if (tail) tail.localRotation = Quaternion.Euler(Mathf.Sin(age*4+ph)*14, Mathf.Sin(age*2.6f)*18, 0); var lv = transform.InverseTransformDirection(V); if (body) body.localRotation = Kit.Damp(body.localRotation, Quaternion.Euler(Mathf.Clamp(-lv.y*3, -50, 60)+Mathf.Clamp(lv.z, -9, 14), 0, Mathf.Clamp(-lv.x*3, -48, 48)), 6, dt); }
    }

    /// <summary>Big block with a shield arm: walk behind it or break the guard. Ground slam and thrown rubble.</summary>
    public sealed class Brute : Foe
    {
        int state; float t, warn; Transform torso, head, armL, armR, legL, legR, shield; float guard = 220;
        protected override void Staggered() { if (state is 1 or 2) Rest(); }
        protected override void Setup() { Name = "Brute"; Max = 620; Size = 1.6f; Height = 3.6f; Pace = 3.4f; Weight = 4.5f; Tier = 3; Sense = 80; M = Kit.Spawn("creatures/px_brute", transform); torso = M.Node("torso"); head = M.Node("head"); armL = M.Node("arm_l"); armR = M.Node("arm_r"); legL = M.Node("leg_l"); legR = M.Node("leg_r"); shield = M.Node("shield"); Weak(head, .6f, Vector3.up*.3f); }
        protected override void Think(float dt)
        {
            t += dt;
            switch (state)
            {
                case 0: Choose(dt); break;
                case 1: Slam(dt); break;
                case 2: Hurl(dt); break;
                default:
                    Brake(dt);
                    if (t > 1.1f) { state = 0; t = Kit.R(-1, .4f); }
                    break;
            }
        }
        void Choose(float dt)
        {
            Face(To, 2.6f, dt);
            if (Far > 6) Walk(To, 1, dt);
            else Brake(dt);
            if (t > 2 && Far < 8 && To.y < 5 && Token(2))
            {
                state = 1;
                t = 0;
                warn = Telegraph.Begin(this, "brute.slam", head);
                Telegraph.Mark(this, "brute.slam", Ahead, -1, warn, false, true);
                Sfx.Play("boss_roar", Center, .55f, 1.15f);
            }
            else if (t > 3.4f && Far > 9 && Far < 55 && Token(2))
            {
                state = 2;
                t = 0;
                warn = Telegraph.Begin(this, "brute.throw", M.Node("fist_r"));
                Sfx.Play("servo", Center, .5f, .5f);
            }
        }
        Vector3 Ahead => transform.position+transform.forward*2.6f;
        void Slam(float dt)
        {
            Brake(dt);
            // Turns with the hero for the first half only: whoever moves on after that is out.
            if (t < warn-.45f)
            {
                Face(To, 4, dt);
                Telegraph.Shift(this, "brute.slam", Ahead);
            }
            if (t < warn) return;
            Vector3 p = Ahead;
            Telegraph.Strike(this, "brute.slam");
            Fx.Ring(p, Vector3.up, .6f, 9, .6f, Fx.White, Fx.Magenta, .16f);
            Fx.Emit(Puff.Pixel, p, Vector3.up, .6f, 40, 10, .3f, 1.4f, Color.white, 2);
            Fx.Emit(Puff.Dust, p, Vector3.up, .8f, 16, 7, 1.4f, 1.3f, new Color(.8f, .75f, .67f, .6f));
            Fx.Scorch(p, Vector3.up, 5, Fx.Magenta);
            Cam.Quake(p, .6f, 35);
            Sfx.Play("boss_step", p, 1, 1, 16);
            if (Game.Hero.Center.y < p.y+2.6f) Strike(p, "brute.slam");
            Rest();
        }
        void Hurl(float dt)
        {
            Brake(dt);
            Face(To, 6, dt);
            if (t < warn) return;
            var d = Attacks.Get("brute.throw");
            var b = Bolt.Shoot(M.At("fist_r")+Vector3.up*1.6f, Vector3.up, d.Damage*Settings.EnemyDamage, false, Fx.Violet, Fx.Magenta, .8f, "creatures/loot_voxel");
            Vector3 to = Lead(b.transform.position, d.Speed);
            float time = Mathf.Max(.5f, to.magnitude/d.Speed);
            b.Gravity = 14;
            b.V = to/time+Vector3.up*7*time;
            b.Blast = d.Radius;
            b.Style = Boom.Pixel;
            b.Radius = .5f;
            b.Attack = d;
            Telegraph.Strike(this, "brute.throw");
            Telegraph.Mark(this, "brute.throw", b.transform.position+to, -1, time, false);
            Sfx.Play("swing_heavy", Center);
            Rest();
        }
        void Rest()
        {
            state = 3;
            t = 0;
            Release();
        }
        public override bool Take(Hit h) { bool front = Vector3.Dot(Kit.Flat(-h.Dir).normalized, transform.forward) > .45f; if (guard > 0 && front && h.Kind != Element.Energy && state == 0 && stun <= 0 && !(h.Part && h.Part.name == "weak")) { guard -= h.GuardBreak ? 160 : h.Heavy || h.Kind == Element.Shock ? h.Damage*1.6f : h.Damage; h.Guard(.15f, true); h.Stagger *= .3f; if (guard <= 0 && shield) { h.Broken = true; Halt(2.5f); Debris.Throw(Instantiate(shield.gameObject, shield.position, shield.rotation).transform, transform.forward*4+Vector3.up*6); shield.gameObject.SetActive(false); Fx.Explode(shield.position, 2, Boom.Pixel, false); Hud.Note("Guard broken"); } } return base.Take(h); }
        protected override void Motion(float dt) { float s = Kit.Flat(V).magnitude, k = Mathf.Clamp01(s/2), ph = Mathf.Floor(age*12)/12*(2.4f+s*.7f); void R(Transform a, float x, float y = 0, float z = 0, float rate = 10) { if (a) a.localRotation = Kit.Damp(a.localRotation, Quaternion.Euler(x, y, z), rate, dt); } R(legL, Mathf.Sin(ph)*28*k); R(legR, -Mathf.Sin(ph)*28*k); if (torso) torso.localPosition = new Vector3(0, 1.44f+Mathf.Abs(Mathf.Cos(ph))*.12f*k, 0); if (state == 1) { bool up = t < warn-.14f; R(armR, up ? -165 : 10, 0, 0, up ? 7 : 26); R(armL, up ? -150 : 6, 0, 0, up ? 7 : 26); R(torso, up ? -14 : 30, 0, 0, 14); } else if (state == 2) { R(armR, -170); R(torso, -10, -16); } else { R(armR, state == 3 ? 15 : -Mathf.Sin(ph)*20*k); R(armL, guard > 0 && state == 0 ? -34 : Mathf.Sin(ph)*18*k, guard > 0 ? 24 : 0); R(torso, stun > 0 ? 24 : 4, 0, Mathf.Sin(ph)*3*k); } R(head, stun > 0 ? 25 : 0, Mathf.Sin(age)*12); }
    }

    /// <summary>Soldier of the Cinder Syndicate in brass and soot. Keeps distance, fires bursts, raises a door-sized shield.</summary>
    public sealed class Warden : Foe
    {
        float t; int burst; bool shieldUp; float strafe = 1; Transform pelvis, torso, head, uaL, faL, uaR, faR, thL, shL, thR, shR;
        protected override void Setup() { Name = "Cinder Warden"; Pixel = false; Max = 230; Size = .7f; Height = 2.2f; Pace = 4.6f; Weight = 1.8f; Tier = 2; M = Kit.Spawn("creatures/cinder_warden", transform); pelvis = M.Node("pelvis"); torso = M.Node("torso"); head = M.Node("head"); uaL = M.Node("upperarm_l"); faL = M.Node("forearm_l"); uaR = M.Node("upperarm_r"); faR = M.Node("forearm_r"); thL = M.Node("thigh_l"); shL = M.Node("shin_l"); thR = M.Node("thigh_r"); shR = M.Node("shin_r"); Weak(head, .22f, Vector3.up*.12f); t = Kit.R(-1, 1); }
        protected override void Think(float dt)
        {
            t += dt; if (Kit.Chance(dt*.4f)) strafe = -strafe; Vector3 side = Quaternion.Euler(0, 90*strafe, 0)*To; if (Far > 22 || !Sees) Walk(To, 1.2f, dt, false); else if (Far < 9) Walk(-To+side*.5f, .9f, dt, false); else Walk(side, .55f, dt, false); Face(To, 6, dt); shieldUp = burst == 0 && t < .4f;
            if (burst > 0) { if (t > .11f) { t = 0; if (burst == 7) Telegraph.Strike(this, "warden.burst"); burst--; Vector3 d = Lead(M.At("muzzle"), 58); Fire("warden.burst", M.Node("muzzle"), d+UnityEngine.Random.insideUnitSphere*d.magnitude*.035f, .16f, Fx.Amber, Fx.Coral, "enemy_shot", .55f); if (burst == 0) { t = Kit.R(-1.4f, -.3f); Release(); } } } else if (t > 1.2f && Far < 42 && Sees && Token(2)) { burst = 7; t = .11f-Telegraph.Begin(this, "warden.burst", M.Node("muzzle")); }
        }
        protected override void Staggered()
        {
            burst = 0;
            t = Kit.R(-.8f, 0);
        }
        public override bool Take(Hit h) { if (shieldUp && stun <= 0 && !h.GuardBreak && Vector3.Dot(Kit.Flat(-h.Dir).normalized, transform.forward) > .5f && h.Kind == Element.Kinetic) { h.Guard(.25f, true); } return base.Take(h); }
        protected override void Motion(float dt)
        {
            float s = Kit.Flat(V).magnitude, k = Mathf.Clamp01(s/3), ph = age*(3+s*1.3f), dir = Vector3.Dot(V, transform.forward) < -.5f ? -1 : 1; void R(Transform a, float x, float y = 0, float z = 0, float rate = 14) { if (a) a.localRotation = Kit.Damp(a.localRotation, Quaternion.Euler(x, y, z), rate, dt); } float sn = Mathf.Sin(ph)*dir; if (pelvis) pelvis.localPosition = new Vector3(0, 1.13f-.05f+Mathf.Abs(Mathf.Cos(ph))*.05f*k-(stun > 0 ? .15f : 0), 0); R(thL, -sn*32*k-6); R(shL, Mathf.Max(0, Mathf.Cos(ph))*46*k+10); R(thR, sn*32*k-6); R(shR, Mathf.Max(0, -Mathf.Cos(ph))*46*k+10); float pitch = aim != null && Awake ? -Mathf.Atan2(To.y, Kit.Flat(To).magnitude)*Mathf.Rad2Deg : 8;
            R(torso, 5+pitch*.35f+(stun > 0 ? 24 : 0), sn*6*k, 0); R(head, pitch*.3f, Mathf.Sin(age*.8f)*8); bool fire = Awake && (burst > 0 || t > .2f); R(uaR, fire ? pitch*.65f : 6-sn*14*k, 0, fire ? -6 : -10); R(faR, fire ? 0 : 8); R(uaL, shieldUp ? -64 : -28, shieldUp ? 24 : 6, 8); R(faL, shieldUp ? -40 : -36, shieldUp ? 26 : 6);
        }
    }

    /// <summary>Syndicate drone. Hovers, stitches lines of fire, sends a slow missile.</summary>
    public sealed class Hornet : Foe
    {
        float t, ph; int burst; bool missile; Transform body; readonly List<Transform> rotors = new List<Transform>(); public override Vector3 Center => transform.position;
        protected override void Setup() { Name = "Cinder Hornet"; Pixel = false; Flier = true; Max = 120; Size = .75f; Height = .9f; Pace = 11; Weight = .9f; Sense = 90; Tier = 1; M = Kit.Spawn("creatures/cinder_hornet", transform); body = M.Node("body"); foreach (var n in M.nodes) if (n && (n.name.StartsWith("rotor") || n.name.StartsWith("fan"))) rotors.Add(n); ph = Kit.R(0, 9); t = Kit.R(-1, 1); voice = Sfx.Loop("hover_loop", transform, 4); voice.volume = .25f*Sfx.Effects; }
        protected override void Think(float dt)
        {
            t += dt;
            Vector3 slot = aim.Center+Quaternion.Euler(0, ph*40+age*16, 0)*Vector3.forward*13+Vector3.up*(4.5f+Mathf.Sin(age+ph)*1.6f), d = slot-transform.position;
            Walk(d, Mathf.Clamp(d.magnitude/7, .15f, 1.7f)*(burst > 0 || missile ? .5f : 1), dt, false);
            Face(To, 7, dt);
            var mz = M.Node("muzzle") ?? M.Node("muzzle_l");
            if (burst > 0)
            {
                if (t < .13f) return;
                if (burst == 6) Telegraph.Strike(this, "hornet.burst");
                t = 0;
                burst--;
                Fire("hornet.burst", mz, Lead(Center, 52)+UnityEngine.Random.insideUnitSphere, .12f, Fx.Amber, Fx.Coral, "enemy_shot", .4f);
                if (burst > 0) return;
                t = Kit.R(-1.8f, -.4f);
                Release();
            }
            else if (missile)
            {
                if (t < 0) return;
                missile = false;
                Telegraph.Strike(this, "hornet.missile");
                var a = Attacks.Get("hornet.missile");
                var b = Bolt.Shoot(Center+transform.forward*.6f, transform.forward*a.Speed+Vector3.up*4, a.Damage*Settings.EnemyDamage, false, Fx.Amber, Fx.Coral, .3f, "weapons/missile");
                b.Aim = aim;
                b.Turn = 85;
                b.Blast = a.Radius;
                b.Life = 5;
                b.Attack = a;
                Sfx.Play("missiles", Center, .6f, .8f);
                t = -1.6f;
                Release();
            }
            else if (t > 1.3f && Far < 45 && Sees && Token(2))
            {
                missile = Kit.Chance(.3f);
                if (missile) t = -Telegraph.Begin(this, "hornet.missile", mz);
                else
                {
                    burst = 6;
                    t = .13f-Telegraph.Begin(this, "hornet.burst", mz);
                }
            }
        }
        protected override void Staggered()
        {
            burst = 0;
            missile = false;
            t = Kit.R(-1, 0);
        }
        protected override void Motion(float dt) { foreach (var r in rotors) r.Rotate(0, 1500*dt, 0, Space.Self); var lv = transform.InverseTransformDirection(V); var tr = body ? body : M.transform; tr.localRotation = Kit.Damp(tr.localRotation, Quaternion.Euler(Mathf.Clamp(lv.z*2.4f, -25, 30), 0, Mathf.Clamp(-lv.x*2.6f, -32, 32)+Mathf.Sin(age*3+ph)*3), 6, dt); }
    }

    /// <summary>Loot in the world: pops out, settles, glows in its rarity colour, flies to the player.</summary>
    public sealed class Pickup : MonoBehaviour
    {
        public static readonly List<Pickup> All = new List<Pickup>(); [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() => All.Clear();
        public string Id; public int N; public float Age; Vector3 v; bool rest, pulled; float ground = -999; Transform model; static readonly Dictionary<string, string> looks = new Dictionary<string, string> { { "credits", "creatures/loot_credit" }, { "heart", "creatures/loot_heart" }, { "medgel", "creatures/loot_heart" } };
        public static Pickup Drop(string id, int n, Vector3 p, float power = 1)
        {
            var d = Catalog.Get(id); string model = looks.TryGetValue(id, out var l) ? l : d?.Model ?? "creatures/chest"; bool gear = d != null && d.Equips; if (gear) model = d.Slot == Slot.Weapon || d.Slot == Slot.Melee ? d.Model : "creatures/chest"; if (d != null && d.Slot == Slot.Armor) model = "creatures/chest"; if (!Kit.Has(model)) model = "creatures/chest"; var go = new GameObject("loot_"+id) { layer = L.Pickup }; go.transform.position = p; var o = go.AddComponent<Pickup>(); o.Id = id; o.N = n; o.v = new Vector3(Kit.R(-4, 4), Kit.R(5, 8), Kit.R(-4, 4))*power; if (Kit.Has(model)) { var m = Kit.Spawn(model, go.transform); foreach (var c in m.GetComponentsInChildren<Collider>()) Destroy(c); o.model = m.transform; }
            Color col = id == "credits" ? new Color(1, .75f, .3f) : id == "heart" ? new Color(.4f, 1, .7f) : Looks.Rarity(d?.Rarity ?? Rarity.Common); int r = d == null ? 0 : (int)d.Rarity; var hc = col.linear*2; hc.a = 1; if (gear || r >= 2) { var b = Fx.Surface(go.transform, Fx.Cross, 5, hc*.6f, hc*.3f, new Vector4(.5f, 0, 0, 0), .1f); b.transform.localRotation = Quaternion.Euler(-90, 0, 0); o.tall = new Vector3(.22f+.04f*r, .22f+.04f*r, 2.2f+r*.6f); b.transform.localScale = Vector3.zero; o.pillar = b.transform; } var g = Fx.Surface(go.transform, Fx.Quad, 0, hc*.5f, hc*.2f, Vector4.zero, .2f); g.transform.localScale = Vector3.one*(gear ? 1.4f : .7f); o.halo = g.transform; All.Add(o); if (All.Count > 70) Destroy(All[0].gameObject); return o;
        }
        Transform halo, pillar; Vector3 tall; void OnDestroy() => All.Remove(this);
        void Update()
        {
            float dt = Time.deltaTime; Age += dt; var h = Game.Hero; if (halo) halo.rotation = Cam.View.transform.rotation; if (pillar && Age < 1.6f) { float k = Mathf.Clamp01((Age-.8f)/.6f); pillar.localScale = new Vector3(tall.x*k, tall.y*k, tall.z*k); /* the fall of the enemy comes first */ } if (model) { model.localRotation = Quaternion.Euler(0, Age*85, 0); model.localPosition = Vector3.up*(rest ? .1f+.08f*Mathf.Sin(Age*3) : 0); } if (!h) return; Vector3 d = h.Center-transform.position; float reach = h.Riding ? 9 : 5.5f; if (Age > .7f && h.Alive && (d.magnitude < reach || pulled)) { pulled = true; v = Vector3.Lerp(v, d.normalized*(14+h.Velocity.magnitude), dt*9); transform.position += v*dt; if (d.magnitude < 1) Collect(h); return; }
            if (rest) { if (Age > 150) Destroy(gameObject); return; } v.y -= 20*dt; Vector3 p = transform.position+v*dt; if (v.y < 0 && Kit.Ground(transform.position, out var g, .3f, .5f-v.y*dt)) { p.y = g.point.y+.4f; if (v.y < -4) { v = new Vector3(v.x*.4f, -v.y*.35f, v.z*.4f); } else rest = true; } if (p.y < World.Water) { p.y = World.Water+.2f; rest = true; } transform.position = p;
        }
        public void Collect(Hero h)
        {
            var p = Game.Profile; if (Id == "credits") { p.Earn(N); Hud.Gain(N); Sfx.Ui("coin", .5f); } else if (Id == "heart") { h.Heal(N); h.Shield = Mathf.Min(h.MaxShield, h.Shield+N); Sfx.Ui("pickup", .4f); } else { var d = Catalog.Get(Id); if (d != null && !d.Stacks && p.Owns(Id)) { int c = Mathf.Max(20, d.Price/4); p.Earn(c); Hud.Loot(Loc.F("{0} (duplicate): +{1} credits", Loc.T(d.Name), Loc.N(c)), Looks.Rarity(d.Rarity)); } else { p.Add(Id, N); Hud.Loot(N > 1 ? Loc.F("{0} × {1}", N, Loc.T(d?.Name ?? Id)) : d?.Name ?? Id, Looks.Rarity(d?.Rarity ?? Rarity.Common), d != null && d.Equips); Sfx.Ui(d != null && d.Rarity >= Rarity.Epic ? "pickup_rare" : "pickup", .6f); } } Fx.Flare(transform.position, .8f, .15f, Fx.White, Fx.Amber); Destroy(gameObject);
        }
    }
}
