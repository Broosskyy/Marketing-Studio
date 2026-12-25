using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// The Bridge Toll. It does not hate anybody: it counts who has gone over it and thinks that a hundred and twelve people are lost.
    /// First it knocks on its own deck, and a fist that is stuck can be hurt. Then it goes out into the river, lifts the stones of the bed around itself and
    /// hides behind three lamps. At last it stands across the end of the bridge and rings: the bell in its chest is the heart. It ends on its knees, with an open hand.
    /// </summary>
    public sealed partial class BridgeToll : MonoBehaviour, ITarget
    {
        public static BridgeToll Now { get; private set; }
        /// <summary>It stands in the river and waits: to be seen from the whole town, not yet to be fought.</summary>
        public static BridgeToll Waiting { get; private set; }
        /// <summary>The furthest phase of earlier tries: who comes back goes on there.</summary>
        static int reached = 1; public static int Tries { get; private set; }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() { Now = Waiting = null; reached = 1; Tries = 0; }

        public enum Act { Loom, Rise, Wait, Fist, Stuck, Sweep, Stones, Wade, Spout, Fallen, Gape, Bells, Pound, Reel, Kneel, Paid }
        public Act Doing { get; private set; }
        public int Phase { get; private set; } = 1;
        public float Health, Max = 11500; public float Ratio => Mathf.Clamp01(Health/Max);
        public string Title => Loc.T("THE BRIDGE TOLL");
        public string Sub => Loc.T(Doing == Act.Kneel ? "It holds out its hand" : Phase == 1 ? Doing == Act.Stuck ? "The fist is stuck: strike it" : "Let it knock, then strike the fist" : Phase == 2 ? Doing == Act.Fallen ? "The bell is open" : "Put out the three lamps" : Open > 0 ? "The bell is open" : "Jump over the ringing");
        /// <summary>Seconds the bell in the chest can still be reached.</summary>
        public float Open { get; private set; }
        public int Lamps { get { int n = 0; foreach (var l in lamps) if (l && l.Alive) n++; return n; } }
        /// <summary>For tests: where to stand, and what to aim at.</summary>
        public ITarget Weak { get { foreach (var a in arms) if (a.Part.Alive) return a.Part; foreach (var l in lamps) if (l && l.Alive) return l; return heart && heart.Alive ? heart : null; } }
        /// <summary>Where one stands to put a coin into the open hand: in front of its fingers.</summary>
        public Vector3 Palm => B(-.3f, Road(8)+.2f, 8);

        public int Side => 1; public bool Alive => this && !beaten && Doing != Act.Rise && Doing != Act.Loom; public Vector3 Center => torso ? torso.TransformPoint(new Vector3(0, 5, 0)) : transform.position; public float Radius => 7; public int Surface => 2;
        bool beaten; float t, age, flash, warn, wait, tide, note; int count, turn; bool struck; Vector3 o, leanTo, aimAt, spot, stand; Quaternion q, face; float droop, high = -26, low = -26; TollHand[] hands; TollBell heart; TollSign sign; AudioSource hum;
        readonly List<Slab> slabs = new List<Slab>(); readonly List<TollLamp> lamps = new List<TollLamp>(); readonly float[] rings = new float[3]; Action done; static readonly float[] beat = { 0, 1.05f, 1.55f };

        /// <summary>Metres of the bridge: x across, y above the river, z along towards the town.</summary>
        Vector3 B(float x, float y, float z) => o+q*new Vector3(x, y, z);
        Vector3 Local(Vector3 p) => Quaternion.Inverse(q)*(p-o);
        /// <summary>Height of the roadway above the river.</summary>
        static float Road(float z) => 3.7f+2*(1-Mathf.Clamp01(z*z/729f));
        Hero H => Game.Hero;

        // ---------------------------------------------------------------- beginning
        static BridgeToll Make()
        {
            var b = new GameObject("BridgeToll") { layer = L.Foe }.AddComponent<BridgeToll>(); Vector3 mid = Harren.At("bridge_mid"); b.o = new Vector3(mid.x, HarrenPlan.Water, mid.z); b.q = Quaternion.Euler(0, Harren.Yaw("bridge_mid"), 0); b.emission = Glow.GetColor(Kit.EmissionId); b.Build(); b.halo = Fx.Surface(b.transform.parent, Fx.Quad, 0, Fx.Amber*.9f, Fx.Coral*.25f, Vector4.zero, .2f).transform;
            b.hands = new TollHand[2]; for (int i = 0; i < 2; i++) { var a = b.arms[i]; var p = b.hands[i] = a.Hand.gameObject.AddComponent<TollHand>(); p.Boss = b; a.Part = p; a.Hand.gameObject.AddComponent<SphereCollider>().radius = 1.75f; Combat.Targets.Add(p); }
            b.heart = b.bell.gameObject.AddComponent<TollBell>(); b.heart.Boss = b; var c = b.bell.gameObject.AddComponent<SphereCollider>(); c.center = new Vector3(0, -1.2f, 0); c.radius = 1.35f; Combat.Targets.Add(b.heart);
            b.sign = new GameObject("sign").AddComponent<TollSign>(); b.sign.transform.SetParent(b.transform, false); 
            b.stand = b.B(Off, 0, 0); b.face = b.q*Quaternion.Euler(0, -90, 0); b.transform.SetPositionAndRotation(b.stand+Vector3.up*b.high, b.face); b.aimAt = b.H.Center; foreach (var a in b.arms) { a.Now = a.Goal = b.Beside(a, 0); a.Q = a.GoalQ = b.face; } b.Pose(.001f); return b;
        }
        /// <summary>How far beside the axis of the bridge it stands.</summary>
        const float Off = 17.5f;
        /// <summary>It comes up out of the river, far away or near, and from then on it can be seen over the roofs. The first time everybody has to look.</summary>
        public static void Loom()
        {
            if (Waiting || Now) return; var b = Waiting = Make(); b.Doing = Act.Loom; b.t = 0; b.hum = Sfx.Loop("water_loop", b.transform, 30); if (!Game.Profile.Raise("hm_titan")) return;
            Sfx.Ui("stinger_anomaly", .8f); Vector3 e = Harren.Out(27, 21.5f, 303), l = b.B(Off, 9, 0); Cam.Direct(null, new Cam.Shot { A = e, B = e+Vector3.up*2.2f+(l-e).normalized*5, LookA = l+Vector3.down*4, LookB = l+Vector3.up*3, Time = 7.5f, FovA = 50, FovB = 44 }); Hud.Say("Halcyon", Loc.T("Juno. The river is standing up."), 5);
        }
        void Looming(float dt)
        {
            float k = Kit.Ease(Mathf.Clamp01((t-.6f)/5.4f)); high = Mathf.Lerp(-26, -5.5f, k); transform.position = stand+Vector3.up*high; leanTo = new Vector3(14*(1-k), 0, 3*Mathf.Sin(age*.5f)); droop = 0; if (hum) hum.volume = .55f*Sfx.Effects;
            if (k < 1) { if ((tide -= dt) <= 0) { tide = .42f; Cam.Quake(o, .10f, 260); Sfx.Play("boss_step", transform.position, .8f, .55f, 120); Foam(16); } } else if ((wait -= dt) <= 0) { wait = 11; Ring(.8f); }
            if (Harren.Crossing || !Harren.Inside || (H.Center-o).sqrMagnitude > 490000) { Waiting = null; Destroy(gameObject); }
        }
        void Foam(int n) => Fx.Emit(Puff.Smoke, new Vector3(transform.position.x, HarrenPlan.Water, transform.position.z), Vector3.up, .9f, n, 9, 2.6f, 1.8f, new Color(.85f, .93f, .95f, .75f), 7);
        public static void Begin(Action done)
        {
            if (Now) return; Tries++; var b = Now = Waiting ? Waiting : Make(); Waiting = null; b.done = done; b.low = b.high; if (b.hum) Destroy(b.hum.gameObject);
            Combat.Targets.Add(b); b.Health = b.Max *= 1+.06f*(Game.Profile.Level-1); b.Phase = Mathf.Clamp(reached, 1, 3); if (b.Phase > 1) b.Health = b.Max*(b.Phase == 2 ? .66f : .33f);
            b.Intro();
        }
        void Intro()
        {
            Doing = Act.Rise; t = 0; H.Safe = B(0, Road(-20)+.1f, -20); Sfx.Song("boss_base", "boss_top"); Sfx.Intensity(.35f); hum = Sfx.Loop("water_loop", transform, 30); if (hum) hum.volume = .8f; Look.Drift = false; if (Mathf.Abs(Mathf.DeltaAngle(Look.Hour*15, 19.1f*15)) > 30) Look.Hour = 19.1f;
            if (Tries > 1) return;
            Radio.Play(HarrenTalks.Get("toll_up")); Vector3 a = B(-2.3f, Road(-13)+1.3f, -17), b = B(-2.5f, Road(-13)+1.1f, -15);
            Cam.Direct(null, new Cam.Shot { A = B(-1.5f, Road(0)+1.2f, -7), B = B(-1.8f, Road(0)+1.3f, -6), LookA = B(1.5f, Road(0), 4), LookB = B(6, Road(0)+1, 3), Time = 1.8f, FovA = 52, FovB = 48 }, new Cam.Shot { A = a, B = b, LookA = B(13, 8, 0), LookB = B(13, 14.5f, 0), Time = 4.6f, FovA = 66, FovB = 74 }, new Cam.Shot { A = B(2, 17.5f, -11), B = B(4, 18.5f, -8), LookA = B(15, 19, 0), LookB = B(15.5f, 19.4f, 0), Time = 2.6f, FovA = 48, FovB = 40 });
        }
        /// <summary>Hands at rest: low beside the body, just over the water.</summary>
        Vector3 Beside(Arm a, float up) => transform.position+(transform.right*(a == arms[0] ? -6.4f : 6.4f)+transform.forward*4.2f+Vector3.up*(3.4f+up))*S;

        // ---------------------------------------------------------------- every frame
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0 || !H) return; age += dt; t += dt; flash = Kit.Damp(flash, 0, 10, dt); note -= dt; if (Open > 0) Open -= dt; if (hum) hum.volume = .55f*Sfx.Effects;
            if (Doing == Act.Loom) { Looming(dt); if (!this || Waiting != this && Now != this) return; aimAt = Vector3.Lerp(aimAt, H.Center, 1-Mathf.Exp(-dt)); foreach (var a in arms) { a.Goal = Beside(a, .8f+.5f*Mathf.Sin(age*.7f+(a == arms[0] ? 0 : 1.6f))); a.GoalQ = face*Quaternion.Euler(12, 0, 0); } Pose(dt); Light(0, 0); Heat(dt); return; }
            if (!beaten && Doing != Act.Rise) { if (H.Dead) { Leave(false); return; } if ((H.Center-o).sqrMagnitude > 125*125) { Leave(true); return; } }
            // A stone that floats is no place to come back to.
            float safe = Phase == 1 ? -6 : Phase == 2 ? 0 : -12; H.Safe = B(0, Road(safe)+.1f, safe);
            leanTo = Vector3.zero; aimAt = Vector3.Lerp(aimAt, H.Center, 1-Mathf.Exp(-3*dt)); foreach (var a in arms) { a.Haste = 1; if (a.Part.Open <= 0) { a.Goal = Beside(a, .5f*Mathf.Sin(age*.9f+(a == arms[0] ? 0 : 1.6f))); a.GoalQ = face*Quaternion.Euler(12, 0, 0); } }
            switch (Doing) { case Act.Rise: Rise(dt); break; case Act.Wait: Wait(dt); break; case Act.Fist: Fist(dt); break; case Act.Stuck: Stuck(dt); break; case Act.Sweep: Sweep(dt); break; case Act.Stones: Stones(dt); break; case Act.Wade: Wade(dt); break; case Act.Spout: Spout(dt); break; case Act.Fallen: Fallen(dt); break; case Act.Gape: Gape(); break; case Act.Bells: Bells(dt); break; case Act.Pound: Pound(dt); break; case Act.Reel: Reel(dt); break; case Act.Kneel: Kneel(dt); break; default: Paid(dt); break; }
            transform.position = Vector3.MoveTowards(transform.position, stand+Vector3.up*high, dt*(Doing == Act.Wade ? 11 : 7)); transform.rotation = Quaternion.RotateTowards(transform.rotation, face, dt*42); Pose(dt); Light(Mathf.Min(1, flash), Open > 0 ? 1 : 0); Heat(dt); Water(dt); foreach (var s in slabs) s.Tick(dt, age, transform.position); Push();
        }
        void Go(Act a) { Doing = a; t = 0; count = 0; struck = false; }
        void Rest(float s) { wait = s; Go(Act.Wait); }
        void Rise(float dt)
        {
            float k = Mathf.Clamp01((t-1.4f)/3.6f); high = Mathf.Lerp(low, -3, Kit.Ease(k)); transform.position = stand+Vector3.up*high; leanTo = new Vector3(18*(1-k), 0, 5*Mathf.Sin(t*2)); droop = 0;
            // Stones come loose from the parapet and find their place.
            if (k < 1 && Kit.Chance(dt*(t < 1.4f ? 8 : 16))) { Vector3 p = B(3.1f, Road(0)+.6f, Kit.R(-9, 9)); Fx.Emit(Puff.Dust, p, Vector3.up, .7f, 3, 2, .7f, 1, new Color(.72f, .67f, .58f, .6f)); Fx.Emit(Puff.Chip, p, q*Vector3.right+Vector3.up, .6f, 4, 5, .16f, 1.4f, new Color(.5f, .47f, .4f, 1)); }
            if (k > 0 && k < 1) { Cam.Quake(o, .16f, 60); if ((tide -= dt) <= 0) { tide = .38f; Sfx.Play("boss_step", transform.position, .7f, .7f, 50); Foam(18); } }
            if (k >= 1 && !struck) { struck = true; Ring(1); Sfx.Play("boss_roar", Center, .8f, .62f, 60); Hud.Boss(true); }
            if (t > (Tries > 1 ? 5.6f : 9.4f) && !Cam.Directing) { Sfx.Intensity(.8f); if (Phase == 2) Second(); else if (Phase == 3) Third(); else { Hud.Banner("THE BRIDGE TOLL", "It knocks. Somebody should answer"); Rest(1.2f); } }
        }
        void Wait(float dt)
        {
            if (Phase == 3) { high = Mathf.MoveTowards(high, -1.5f, dt*6); Grip(); } else high = Mathf.MoveTowards(high, Phase == 1 ? -3 : -4, dt*5);
            if (Phase == 1) { float z = Mathf.Clamp(Local(H.transform.position).z, -14, 14); stand = B(Off, 0, z); }
            if (t < wait) return;
            Vector3 l = Local(H.transform.position); bool air = l.y > Road(l.z)+5.5f || Mathf.Abs(l.x) > 5; turn++;
            if (Phase == 1) { if (air || Mathf.Abs(l.z) > 24) Hurl(5); else if (turn%3 == 0) Swipe(); else Knock(); }
            else if (Phase == 2) { if (turn%3 == 2) Hurl(5); else Jet(); }
            else { if (air || l.z < 0) { if (turn%2 == 0) Hurl(5); else Toll(); } else if (turn%2 == 0) Toll(); else { Go(Act.Pound); Aim_(); } }
        }

        // ---------------------------------------------------------------- one: it knocks
        void Knock()
        {
            Go(Act.Fist); Vector3 l = transform.InverseTransformPoint(H.Center); count = l.x < 0 ? 0 : 1; spot = Deck_(H.transform.position); warn = Telegraph.Begin(this, "toll.fist", head); Telegraph.Mark(this, "toll.fist", spot, -1, warn, true, true); Sfx.Play("servo_heavy", Center, .8f, .45f, 40);
        }
        /// <summary>The nearest place on the roadway.</summary>
        Vector3 Deck_(Vector3 p) { Vector3 l = Local(p); l.x = Mathf.Clamp(l.x, -1.7f, 1.7f); l.z = Mathf.Clamp(l.z, -25, 25); l.y = Road(l.z); return B(l.x, l.y, l.z); }
        void Fist(float dt)
        {
            var a = arms[count]; if (t < warn-.42f) { spot = Deck_(H.transform.position+Kit.Flat(H.Velocity)*.18f); Telegraph.Shift(this, "toll.fist", spot); }
            a.Haste = t < warn-.17f ? 2.2f : 7; a.Goal = t < warn-.17f ? spot+Vector3.up*(15+1.6f*Mathf.Sin(t*2)) : spot+Vector3.up*1.4f; a.GoalQ = face*Quaternion.Euler(t < warn-.17f ? -20 : 38, 0, 0); leanTo = new Vector3(t < warn-.17f ? -7 : 15, 0, 0);
            if (t < warn) return;
            a.Now = spot+Vector3.up*1.4f; a.V = Vector3.zero; Telegraph.Strike(this, "toll.fist"); Slam(spot, "toll.fist", 1); a.Part.Open = 3.1f; int hand = count; Go(Act.Stuck); count = hand;
            if (note <= 0 && Phase == 1) { note = 20; Hud.Note("The fist is stuck: strike it"); }
        }
        void Slam(Vector3 p, string id, float power)
        {
            Fx.Ring(p, Vector3.up, .8f, Attacks.Get(id).Radius*1.5f, .6f, Fx.White, Fx.Amber, .13f); Fx.Emit(Puff.Dust, p, Vector3.up, .85f, (int)(24*power), 8, 1.6f, 1.4f, new Color(.72f, .67f, .58f, .7f)); Fx.Emit(Puff.Chip, p, Vector3.up, .7f, (int)(22*power), 10, .2f, 1.5f, new Color(.5f, .47f, .4f, 1)); Fx.Scorch(p, Vector3.up, 4*power, Color.black, 16); Cam.Quake(p, .75f*power, 40); Sfx.Play("boss_step", p, 1, .75f, 40); Sfx.Play("hammer_slam", p, .8f, .7f, 30); Ring(.35f*power); Hurt(p, id, 3);
        }
        /// <summary>One blow around a place. Who is high enough above it is out of it.</summary>
        bool Hurt(Vector3 p, string id, float tall)
        {
            var d = Attacks.Get(id); Vector3 v = H.Center-p; if (Kit.Flat(v).magnitude > d.Radius+H.Radius || v.y > tall || v.y < -3) return false;
            H.Take(new Hit { Damage = d.Damage*Settings.EnemyDamage, Dir = (Kit.Flat(v).normalized+Vector3.up*.3f).normalized, Point = H.Center, Kind = d.Element, Push = d.Push, Attack = d }); return true;
        }
        void Stuck(float dt)
        {
            var a = arms[count]; bool pull = a.Part.Open < .55f; a.Part.Open -= dt; a.Goal = spot+Vector3.up*(pull ? 2.1f : 1.4f)+(pull ? UnityEngine.Random.insideUnitSphere*.25f : Vector3.zero); a.GoalQ = face*Quaternion.Euler(38, 0, 0); leanTo = new Vector3(17-(pull ? 6 : 0), 0, pull ? 4*Mathf.Sin(age*22) : 0); a.Haste = 3; droop = 8*Mathf.Sin(age*1.5f);
            if (pull && Kit.Chance(dt*24)) Fx.Emit(Puff.Chip, spot, Vector3.up, .8f, 2, 4, .1f, .9f, new Color(.5f, .47f, .4f, 1));
            if (a.Part.Open > 0) return; a.Part.Open = 0; droop = 0; Sfx.Play("crash", spot, .5f, .7f, 24); Rest(Health < Max*.8f ? .7f : 1.1f);
        }
        float from; void Swipe()
        {
            Go(Act.Sweep); Vector3 l = Local(H.transform.position); float s = l.z > 0 ? -1 : 1; if (Mathf.Abs(l.z) < 6 && Kit.Chance(.5f)) s = -s; from = s; count = Vector3.Dot(q*Vector3.forward*s, transform.right) > 0 ? 1 : 0; float z0 = Mathf.Clamp(l.z, -8, 8)-s*-11; spot = B(0, Road(z0), z0); sign.transform.position = spot+Vector3.up; warn = Telegraph.Begin(sign, "toll.sweep", arms[count].Hand); Telegraph.Lane(sign, "toll.sweep", q*Vector3.forward*-s, 22, 5.6f, warn); Sfx.Play("servo_heavy", Center, .9f, .4f, 40); if (Game.Profile.Raise("hm_toll_sweep")) Hud.Note("It wipes the table. Jump, or fly");
        }
        /// <summary>The hand comes along the roadway like a broom.</summary>
        void Sweep(float dt)
        {
            var a = arms[count]; float k = Mathf.Clamp01((t-warn)/.95f), z0 = Local(spot).z, z = z0-from*22*k*k*(3-2*k), lift = t < warn ? .9f : 0; a.Haste = 3.4f; a.Goal = B(0, Road(z)+.7f+lift, z); a.GoalQ = Quaternion.LookRotation(q*Vector3.left, Vector3.up); leanTo = new Vector3(13, 0, (count == 0 ? -1 : 1)*(t < warn ? 9 : -9*k)); stand = B(Off, 0, Mathf.Clamp(z, -14, 14));
            if (t < warn) return; if (!struck) { struck = true; hit = false; Telegraph.Strike(sign, "toll.sweep"); Sfx.Play("swing_heavy", a.Now, 1, .5f, 40); }
            if (k < 1) { Vector3 h = a.Hand.position; if (Kit.Chance(dt*40)) Fx.Emit(Puff.Dust, B(Kit.R(-2.5f, 2.5f), Road(z)+.2f, z), q*Vector3.forward*-from, .5f, 2, 6, .9f, .9f, new Color(.72f, .67f, .58f, .6f)); Vector3 d = Local(H.transform.position)-Local(h); if (!hit && Mathf.Abs(d.z) < 3 && Mathf.Abs(d.x) < 5 && H.transform.position.y < Road(z)+1.9f) { hit = true; var w = Attacks.Get("toll.sweep"); H.Take(new Hit { Damage = w.Damage*Settings.EnemyDamage, Dir = (q*Vector3.forward*-from+Vector3.up*.4f).normalized, Point = H.Center, Kind = w.Element, Push = w.Push, Attack = w }); } Cam.Quake(h, .12f, 30); return; }
            if (t > warn+1.5f) Rest(1);
        }
        bool hit;

        // ---------------------------------------------------------------- stones
        readonly Vector3[] marks = new Vector3[5];
        void Hurl(int n) { Go(Act.Stones); count = 0; warn = Telegraph.Begin(this, "toll.stones", head); Sfx.Play("boss_roar", Center, .6f, .75f, 45); }
        void Stones(float dt)
        {
            foreach (var a in arms) { a.Haste = 2; bool up = t < warn; a.Goal = up ? Beside(a, t < warn*.5f ? -3.5f : 9) : Beside(a, 5)+transform.forward*7; a.GoalQ = face*Quaternion.Euler(up ? -50 : 20, 0, 0); } leanTo = new Vector3(t < warn*.5f ? 16 : t < warn ? -12 : 9, 0, 0);
            if (t < warn+count*.24f || count >= 5) { if (t > warn+2.2f) Rest(1); return; }
            var d = Attacks.Get("toll.stones"); if (count == 0) Telegraph.Strike(this, "toll.stones"); Vector3 at = H.transform.position+Kit.Flat(H.Velocity)*Kit.R(.3f, .9f)+(count == 0 ? Vector3.zero : new Vector3(Kit.R(-5, 5), 0, Kit.R(-5, 5))); if (H.Flying) at = H.Center+H.Velocity*.6f; Vector3 p = arms[count%2].Hand.position+Vector3.up; Vector3 to = at-p; float time = Mathf.Max(.8f, to.magnitude/d.Speed); count++;
            var b = Bolt.Shoot(p, Vector3.up, d.Damage*Settings.EnemyDamage, false, Fx.Amber*.3f, Fx.Amber*.1f, .6f); b.Gravity = 15; b.V = to/time+Vector3.up*7.5f*time; b.Blast = d.Radius; b.Radius = .6f; b.Attack = d; b.Life = time+1.2f; var f = new Forge(); f.Solid(Forge.Stone(new System.Random(count*7+turn), Vector3.one*1.05f, 10, .2f), .05f); f.Make("stone", b.transform, Big).gameObject.AddComponent<Boulder>(); if (!H.Flying) Telegraph.Mark(sign, "toll.stones", at, -1, time, false); Sfx.Play("swing_heavy", p, .7f, .7f, 30);
        }

        // ---------------------------------------------------------------- two: out into the river
        void Second()
        {
            Phase = 2; reached = Mathf.Max(reached, 2); Go(Act.Wade); foreach (var h in hands) h.Open = 0; Open = 0; droop = 0; Telegraph.Cancel(this); Telegraph.Cancel(sign); Hud.Banner("IT GOES TO LOOK FOR THEM", "Put out the three lamps, then the bell is open"); Sfx.Play("boss_roar", Center, 1, .6f, 60); Sfx.Intensity(1); stand = B(35, 0, 3);
            if (Tries <= 1 || slabs.Count == 0) Cam.Direct(null, new Cam.Shot { A = B(-1.2f, Road(0)+2.2f, -6), B = B(-1.6f, Road(0)+3.4f, -5), LookA = B(20, 13, 0), LookB = B(34, 11, 3), Time = 4.2f, FovA = 66, FovB = 60 });
        }
        void Wade(float dt)
        {
            high = Mathf.MoveTowards(high, -4, dt*2); foreach (var a in arms) { a.Haste = 1.4f; if (t > 1.8f) { a.Goal = Beside(a, 6+3*Mathf.Sin(t*2)); a.GoalQ = face*Quaternion.Euler(-65, 0, 0); } } if (t < 2.2f && Kit.Chance(dt*3)) { Sfx.Play("boss_step", transform.position, .7f, .7f, 45); Cam.Quake(transform.position, .2f, 50); }
            // The stones of the bed rise one after the other.
            if (slabs.Count < 9 && t > 2+slabs.Count*.16f) { int i = slabs.Count; float turn = i*40, r = i%3 == 0 ? 14 : i%3 == 1 ? 18.5f : 23, up = i%3 == 0 ? 5.4f : i%3 == 1 ? 4.6f : 4.1f; slabs.Add(Slab.Make(transform, B(35, 0, 3), turn, r, up+(i%2)*.7f, i)); }
            if (t < 4.2f || Cam.Directing) return; Kindle(); Rest(1.4f);
        }
        void Kindle() { foreach (var l in lamps) if (l) Destroy(l.gameObject); lamps.Clear(); for (int i = 0; i < 3; i++) lamps.Add(TollLamp.Make(this, slabs[i*3+(rounds+i)%3], 1+.06f*(Game.Profile.Level-1))); rounds++; Ring(.5f, 1.2f); }
        int rounds;
        void Jet() { Go(Act.Spout); warn = Telegraph.Begin(this, "toll.spout", head); foreach (var a in arms) a.Haste = 2; }
        /// <summary>The river helps: three columns of water, one after the other, each where the hero stands.</summary>
        void Spout(float dt)
        {
            foreach (var a in arms) { a.Goal = Beside(a, 4+2.5f*Mathf.Sin(t*3+(a == arms[0] ? 0 : 1.5f))); a.GoalQ = face*Quaternion.Euler(-40, 0, 0); a.Haste = 1.6f; }
            for (int i = 0; i < 3; i++) if (t > i*.75f && count == i*2) { count++; marks[i] = H.Grounded ? H.transform.position : new Vector3(H.transform.position.x, HarrenPlan.Water+.2f, H.transform.position.z); Telegraph.Mark(sign, "toll.spout", marks[i], -1, warn, i == 0); break; } else if (t > i*.75f+warn && count == i*2+1 || count == i*2+1 && i < 2 && t > (i+1)*.75f && t > i*.75f+warn) { count++; Gush(marks[i]); break; }
            if (count >= 6 || t > 5) Rest(1.3f);
        }
        void Gush(Vector3 p)
        {
            Telegraph.Strike(sign, "toll.spout"); Vector3 w = new Vector3(p.x, HarrenPlan.Water, p.z); Fx.Beam(w, w+Vector3.up*(p.y-w.y+9), 3.4f, .7f, new Color(.8f, .95f, 1, .8f), new Color(.35f, .6f, .7f, .6f)); Fx.Emit(Puff.Smoke, p, Vector3.up, .35f, 26, 13, 1.8f, 1.3f, new Color(.85f, .93f, .95f, .8f), 1.2f); Fx.Ring(w, Vector3.up, 1, 7, .8f, Color.white, new Color(.4f, .7f, .8f, 1), .1f); Sfx.Play("step_water", p, 1, .5f, 40, 0); Sfx.Play("shockwave", p, .5f, 1.2f, 30); Hurt(p, "toll.spout", 9);
        }
        /// <summary>A lamp went out.</summary>
        public void Dark(TollLamp l)
        {
            Ring(.8f, 1.3f); flash = .6f; Sfx.Play("glass_break", l.Center, .9f, .7f, 30); int left = Lamps; if (left > 0) { Hud.Note(Loc.F("{0} lamps left", left)); return; }
            Telegraph.Cancel(this); Telegraph.Cancel(sign); Go(Act.Fallen); Open = 9; droop = 14; Sfx.Play("boss_hurt", Center, 1, .7f, 50); Hud.Note("The bell is open"); Fx.Explode(Center, 6, Boom.Gold, false);
        }
        void Fallen(float dt)
        {
            // It sinks forward and holds itself on two of its own stones.
            leanTo = new Vector3(26, 0, 3*Mathf.Sin(age*1.3f)); high = Mathf.MoveTowards(high, -7.5f, dt*6); foreach (var a in arms) { a.Goal = Beside(a, .4f)+transform.forward*4; a.GoalQ = face*Quaternion.Euler(28, 0, 0); a.Haste = 1.6f; }
            if (Open > 0) return; droop = 0; Kindle(); Rest(1);
        }

        // ---------------------------------------------------------------- three: across the road
        void Third()
        {
            Phase = 3; reached = 3; Go(Act.Reel); Open = 0; droop = 0; foreach (var h in hands) h.Open = 0; foreach (var l in lamps) if (l) Destroy(l.gameObject); lamps.Clear(); foreach (var s in slabs) if (s) s.Sink(); Telegraph.Cancel(this); Telegraph.Cancel(sign); high = -26; Foam(44); Sfx.Play("boss_step", transform.position, 1, .5f, 60);
        }
        /// <summary>Goes under, comes up at the end of the bridge and lays both hands on the parapets.</summary>
        void Reel(float dt)
        {
            if (count == 0) { if (t < 1.8f) return; count = 1; stand = B(0, 0, 30); transform.position = stand+Vector3.up*-26; face = q*Quaternion.Euler(0, 180, 0); transform.rotation = face; foreach (var a in arms) { a.Now = Beside(a, 0); a.V = Vector3.zero; } Hud.Banner("NOBODY LEAVES ANY MORE", "Jump over the ringing, then strike the bell"); Cam.Direct(null, new Cam.Shot { A = B(1.2f, Road(6)+1.5f, 4), B = B(.6f, Road(4)+1.6f, 1), LookA = B(0, 8, 24), LookB = B(0, 16, 28), Time = 3.8f, FovA = 66, FovB = 72 }); }
            high = Mathf.MoveTowards(high, -1.5f, dt*9); if (Kit.Chance(dt*12)) Cam.Quake(transform.position, .2f, 40); Grip(); leanTo = new Vector3(8, 0, 0); if (t > 5 && !Cam.Directing) { Ring(1); Rest(.8f); }
        }
        void Grip() { for (int i = 0; i < 2; i++) { var a = arms[i]; float x = i == 0 ? 4.6f : -4.6f; a.Goal = B(x, Road(16)+2.2f, 16); a.GoalQ = face*Quaternion.Euler(16, 0, 0); a.Haste = 1.4f; } }
        void Toll() { Go(Act.Bells); warn = Telegraph.Begin(this, "toll.bell", bell); spot = Deck_(B(0, 0, 17)); Telegraph.Mark(sign, "toll.bell", spot, -1, warn, true, true); for (int i = 0; i < 3; i++) rings[i] = -1; bellV += 40; }
        /// <summary>Three strokes, never in the same rhythm as steps. Each one runs down the roadway as a ring that one has to be above.</summary>
        void Bells(float dt)
        {
            Grip(); leanTo = new Vector3(8+6*Mathf.Sin(age*3), 0, 7*Mathf.Sin(age*4)); float end = warn+beat[2]+1.7f;
            for (int i = 0; i < 3; i++)
            {
                float u = t-warn-beat[i]; if (u < 0) continue; if (rings[i] < 0) { rings[i] = 0; if (i == 0) Telegraph.Strike(sign, "toll.bell"); Ring(1, i == 1 ? 1.25f : 1); Fx.Ring(spot, Vector3.up, 1, 42, 1.6f, Color.white, Fx.Amber, .05f); Cam.Quake(spot, .3f, 50); }
                if (u > 1.6f || rings[i] > 1) continue; float r = Mathf.Lerp(1, 42, u/1.6f), d = Kit.Flat(H.transform.position-spot).magnitude, l = Local(H.transform.position).z; if (Mathf.Abs(d-r) < 1.3f) { rings[i] = 2; if (H.transform.position.y < Road(Mathf.Clamp(l, -27, 27))+.65f && Mathf.Abs(Local(H.transform.position).x) < 4) { var a = Attacks.Get("toll.bell"); H.Take(new Hit { Damage = a.Damage*.7f*Settings.EnemyDamage, Dir = (Kit.Flat(H.Center-spot).normalized+Vector3.up*.3f).normalized, Point = H.Center, Kind = a.Element, Push = a.Push, Attack = a }); } }
            }
            if (t < end) return; if (Open <= 0) { Open = 5.4f; droop = 10; Hud.Note("The bell is open"); } Go(Act.Gape);
        }
        /// <summary>Rung out: it hangs over the roadway with an open chest and needs a moment.</summary>
        void Gape() { Grip(); leanTo = new Vector3(25, 0, 3*Mathf.Sin(age*1.3f)); high = Mathf.MoveTowards(high, -7, Time.deltaTime*6); if (Open > 0) return; droop = 0; Rest(.8f); }
        void Aim_() { warn = Telegraph.Begin(this, "toll.pound", head); marks[0] = Deck_(new Vector3(0, 0, 0)+Clamp3(H.transform.position)); Telegraph.Mark(sign, "toll.pound", marks[0], -1, warn, true); }
        /// <summary>As far down the bridge as the arms reach.</summary>
        Vector3 Clamp3(Vector3 p) { Vector3 l = Local(p); l.z = Mathf.Clamp(l.z, 8, 17); return B(l.x, 0, l.z); }
        /// <summary>Both fists in turn, three blows, faster each time.</summary>
        void Pound(float dt)
        {
            Grip(); var a = arms[count%2]; bool down = t > warn-.16f; a.Haste = down ? 7 : 2.6f; a.Goal = marks[0]+Vector3.up*(down ? 1.4f : 13); a.GoalQ = face*Quaternion.Euler(down ? 38 : -20, 0, 0); leanTo = new Vector3(down ? 18 : 2, 0, count%2 == 0 ? 5 : -5);
            if (t < warn) { if (t < warn-.4f) { marks[0] = Deck_(Clamp3(H.transform.position)); Telegraph.Shift(sign, "toll.pound", marks[0]); } return; }
            Telegraph.Strike(sign, "toll.pound"); Slam(marks[0], "toll.pound", .8f); if (++count >= 3) { int last = (count-1)%2; arms[last].Part.Open = 3; spot = marks[0]; Go(Act.Stuck); count = last; return; } t = 0; Aim_();
        }

        // ---------------------------------------------------------------- what it takes
        public bool Take(Hit h)
        {
            if (!Alive || Doing == Act.Kneel) return false; bool shut = Phase == 2 && Doing != Act.Fallen; float k = shut ? .03f : .18f; if (h.FromHero && note <= 0) { note = 16; Hud.Note(Phase == 1 ? "Solid stone. Wait for the fist" : Phase == 2 && shut ? "The lamps protect it" : "Solid stone. Wait for the bell"); } h.Kept = k; h.Damage *= k; Hurt(h, 1, h.Point); return true;
        }
        /// <summary>Everything that really hurts it ends here.</summary>
        public void Hurt(Hit h, float k, Vector3 at)
        {
            if (beaten) return; flash = Mathf.Max(flash, k > 1.2f ? .5f : .12f); float d = h.Damage*k, floor = Phase == 1 ? .66f : Phase == 2 ? .33f : 0; Health -= d; if (h.FromHero && k > 1) { Hud.Number(this, at, d, h.Crit ? Blow.Critical : Blow.Medium); if (Kit.Chance(.4f)) Fx.Emit(Puff.Chip, at, -h.Dir, .6f, 4, 6, .1f, 1, new Color(.5f, .47f, .4f, 1)); }
            if (Health > Max*floor) return; Health = Max*floor; if (Phase == 1) Second(); else if (Phase == 2) Third(); else Bow();
        }
        float rang; public void Struck() { if (Time.time < rang) return; rang = Time.time+.28f; Ring(.45f, Kit.R(.95f, 1.5f)); }

        /// <summary>For tests: seconds until the next ring of the bell reaches a place, 99 when none is on its way.</summary>
        public float RingIn(Vector3 p) { if (Doing != Act.Bells) return 99; float d = Kit.Flat(p-spot).magnitude, best = 99; for (int i = 0; i < 3; i++) { if (rings[i] > 1) continue; float s = warn+beat[i]+(d-1)/41*1.6f-t; if (s > -.05f && s < best) best = s; } return best; }
        /// <summary>For tests: seconds until the sweeping hand reaches a place.</summary>
        public float HandIn(Vector3 p) { if (Doing != Act.Sweep || t < warn-.2f) return 99; float d = Mathf.Abs(Local(p).z-Local(arms[count].Hand.position).z); return hit || struck && t > warn+1 ? 99 : d/20; }
        /// <summary>For tests: a place on the roadway, metres along from the middle.</summary>
        public Vector3 On(float x, float z) => B(x, Road(z), z);

        // ---------------------------------------------------------------- the end
        void Bow()
        {
            beaten = true; reached = 1; Open = 0; foreach (var h in hands) h.Open = 0; Go(Act.Kneel); Telegraph.Cancel(this, true); Telegraph.Cancel(sign, true); Ring(1.2f, .8f); Sfx.Play("boss_death", Center, .7f, .7f, 60); Sfx.Intensity(0); Game.Slow(.3f, 1.2f); Hud.Boss(false); Hud.Objective("The Bridge Toll", "Pay the toll");
            pay = Use.Add(Palm+Vector3.up*1.2f, 4.2f, "Pay the toll", Pay, () => Doing == Act.Kneel && t > 2.6f); var m = Mark.Add("hm_pay", "Pay the toll", "star", spot, new Color(1, .86f, .55f), () => Doing == Act.Kneel); m.T = arms[1].Hand;
        }
        Use pay;
        void Kneel(float dt)
        {
            // Low over the roadway, one hand for support, the other one open.
            high = Mathf.MoveTowards(high, -8.5f, dt*4); stand = B(0, 0, 30); leanTo = new Vector3(24, 0, 0); droop = 6; var a = arms[0]; a.Goal = B(4.6f, Road(17)+2, 17); a.GoalQ = face*Quaternion.Euler(16, 0, 0); a = arms[1]; a.Goal = B(-.3f, Road(15)+1.3f, 15.5f); a.GoalQ = face*Quaternion.Euler(0, 0, 180); a.Haste = .8f; if (hum) hum.volume *= .5f;
        }
        void Pay()
        {
            Use.All.Remove(pay); Mark.All.RemoveAll(m => m.Id == "hm_pay"); Go(Act.Paid); H.Velocity = Vector3.zero; Vector3 p = arms[1].Hand.position; Game.Profile.Spend(1); Sfx.Ui("coin"); Fx.Emit(Puff.Glow, p+Vector3.up, Vector3.up, .5f, 30, 2.4f, .16f, 1.8f, Fx.Amber); Fx.Light(p+Vector3.up*2, Fx.Amber, 24, 14, 1.6f); Hud.Say("Halcyon", Loc.T("All that. For one coin."), 3.4f);
            Cam.Direct(() => Conversation.Play(HarrenTalks.Get("toll_down"), new List<Actor>(), () => { paid = true; t = 0; }), new Cam.Shot { A = B(-3.6f, Road(1)+1.7f, 1.5f), B = B(-3.2f, Road(3)+1.5f, 3), LookA = B(.4f, Road(12)+3, 14), LookB = B(.6f, Road(14)+6.5f, 22), Time = 4.6f, FovA = 58, FovB = 54 });
        }
        bool paid, lit;
        void Paid(float dt)
        {
            if (!paid || t < 4) Kneel(dt); else { foreach (var a in arms) { a.Goal = Beside(a, -1); a.GoalQ = face; } } if (!paid) return;
            // A hundred and twelve small lights go up from the river: that was the counting.
            if (!lit) { lit = true; Vector3 e = B(-9, Road(0)+3, -10); Cam.Direct(null, new Cam.Shot { A = e, B = e+Vector3.up*2.4f, LookA = B(4, 6, 10), LookB = B(6, 17, 12), Time = 7, FovA = 58, FovB = 64 }); Ring(.6f, 1); Sfx.Ui("stinger_victory", .8f); }
            if (count < 112 && t > count*.05f) { count++; Vector3 p = B(Kit.R(-22, 22), .3f, Kit.R(-26, 30)); Fx.Emit(Puff.Glow, p, Vector3.up, .12f, 1, Kit.R(1.6f, 3.2f), .42f, 7, Fx.Amber); if (count%14 == 0) Ring(.14f, 1+.1f*(count/14%4)); }
            if (t > 4) { high = Mathf.MoveTowards(high, -26, dt*5); leanTo = new Vector3(10, 0, 0); } if (t < 8.4f || Cam.Directing) return;
            if (!Game.Profile.Owns(TollGavel.Id)) { Game.Profile.Add(TollGavel.Id, 1, true); Hud.Loot(Loc.T("The bridge leaves you its small bell"), Looks.Rarity(Rarity.Legendary), true); }
            var end = done; done = null; Close(); end?.Invoke();
        }
        void Close() { Look.Drift = true; if (halo) Destroy(halo.gameObject); Hud.Boss(false); Harren.I.Tune(); Destroy(gameObject); Now = null; }
        /// <summary>The hero fell or walked away: it lies down again and forgets nothing.</summary>
        void Leave(bool walked) { if (walked) { Hud.Banner("THE BRIDGE LIES DOWN AGAIN", "It will wait. It is good at that"); } Telegraph.Cancel(this, true); Telegraph.Cancel(sign, true); H.Safe = B(0, Road(-22)+.1f, -22); Close(); }

        // ---------------------------------------------------------------- water and weight
        void Water(float dt)
        {
            if ((tide -= dt) > 0 || Doing == Act.Rise) return; tide = .22f; Vector3 p = new Vector3(transform.position.x, HarrenPlan.Water+.1f, transform.position.z); float a = Kit.R(0, 6.28f); Fx.Emit(Puff.Smoke, p+new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a))*Kit.R(3.6f, 6), Vector3.up, .7f, 1, 1.1f, 1.5f, 1.3f, new Color(.9f, .96f, .97f, .35f)); if (Kit.Chance(.25f)) Fx.Ring(p, Vector3.up, 4.6f, 14, 2.4f, new Color(.8f, .9f, .92f, .4f), new Color(.6f, .75f, .8f, .1f), .05f);
        }
        /// <summary>Nobody stands inside of it.</summary>
        void Push() { if (Cam.Directing) return; Vector3 d = Kit.Flat(H.Center-transform.position); float r = 5.6f; if (d.magnitude < r && H.Center.y < transform.position.y+22) H.Shove(d.normalized*(r-d.magnitude)); }
    }

    /// <summary>A stone of the river bed that holds itself in the air. One can stand and ride on it.</summary>
    /// <summary>A thrown stone. It turns, and it makes itself small in front of the lens so that it never hides the fight.</summary>
    public sealed class Boulder : MonoBehaviour
    {
        void LateUpdate() { float d = (transform.position-Cam.Position).magnitude, k = Mathf.SmoothStep(0, 1, (d-3)/9); transform.localScale = Vector3.one*Mathf.Max(.02f, k); transform.localRotation *= Quaternion.Euler(150*Time.deltaTime, 90*Time.deltaTime, 0); }
    }
    public sealed class Slab : MonoBehaviour
    {
        Vector3 mid; float turn, r, up, k, drop; bool sink; Rigidbody body;
        public Vector3 Top => transform.position+Vector3.up*.55f;
        public static Slab Make(Transform by, Vector3 mid, float turn, float r, float up, int seed)
        {
            var rnd = new System.Random(seed+40); var f = new Forge(); f.At(Vector3.zero, Quaternion.Euler(0, seed*23, 0)).Solid(Forge.Stone(rnd, new Vector3(2.7f, .55f, 2.5f), 9, .1f), .09f); f.Slot = 1; for (int i = 0; i < 5; i++) f.At(new Vector3(((float)rnd.NextDouble()-.5f)*2.6f, -.75f-.3f*i, ((float)rnd.NextDouble()-.5f)*2.4f)).Solid(Forge.Stone(rnd, new Vector3(1.5f-.26f*i, .5f, 1.4f-.24f*i), 9, .2f), .06f);
            var o = Garb.Fit(f.Make("slab", by.parent, Kit.Mat("harren_stone_big"), Kit.Mat("harren_stone_dark"))); o.gameObject.layer = L.World; var c = o.gameObject.AddComponent<BoxCollider>(); c.size = new Vector3(4.7f, 1.05f, 4.4f); var s = o.gameObject.AddComponent<Slab>(); s.body = o.gameObject.AddComponent<Rigidbody>(); s.body.isKinematic = true; s.mid = mid; s.turn = turn; s.r = r; s.up = up;
            o.position = s.At(0, 0); Fx.Emit(Puff.Smoke, new Vector3(o.position.x, HarrenPlan.Water, o.position.z), Vector3.up, .7f, 12, 5, 1.4f, 1.2f, new Color(.85f, .93f, .95f, .7f), 2); Sfx.Play("crash", o.position, .35f, .6f, 26, .1f); return s;
        }
        Vector3 At(float age, float rise) { float a = (turn+age*4.5f)*Mathf.Deg2Rad; return mid+new Vector3(Mathf.Sin(a)*r, Mathf.Lerp(-3, up, rise)+.22f*Mathf.Sin(age*1.1f+turn), Mathf.Cos(a)*r); }
        public void Sink() => sink = true;
        public void Tick(float dt, float age, Vector3 _) { if (!this) return; k = Mathf.Min(1, k+dt*.6f); if (sink) drop += dt*dt*9+drop*dt*2; transform.position = At(age, Kit.Ease(k))+Vector3.down*drop; }
    }

    /// <summary>One of the three lamps the golem hides behind. Stands on a stone, burns until somebody disagrees.</summary>
    public sealed class TollLamp : MonoBehaviour, ITarget
    {
        BridgeToll boss; Slab on; float hp, age, next; Transform halo; public int Side => 1; public bool Alive => this && hp > 0; public Vector3 Center => transform.position+Vector3.up*2.5f; public float Radius => .9f; public int Surface => 2;
        public static TollLamp Make(BridgeToll b, Slab s, float k)
        {
            var f = new Forge(); Garb.Pipe(f, new[] { Vector3.zero, new Vector3(0, 1.1f, 0), new Vector3(0, 2.1f, 0) }, x => .11f-.03f*x, 8, 6); f.At(new Vector3(0, 2.12f, 0)).Solid(Forge.Column(6, .44f, .38f, -.06f, .04f), .02f); f.At(new Vector3(0, 2.95f, 0)).Solid(Forge.Column(6, .52f, .06f, 0, .4f), .02f); f.Slot = 1; f.At(new Vector3(0, 2.52f, 0)).Solid(Forge.Column(6, .30f, .36f, -.36f, .40f), .04f);
            var o = Garb.Fit(f.Make("toll_lamp", s.transform, Kit.Mat("harren_iron"), BridgeToll.Glow)); o.localPosition = new Vector3(0, .5f, 0); o.gameObject.layer = L.Foe; var c = o.gameObject.AddComponent<CapsuleCollider>(); c.center = new Vector3(0, 1.8f, 0); c.height = 3.6f; c.radius = .75f; var l = o.gameObject.AddComponent<TollLamp>(); l.boss = b; l.on = s; l.hp = 230*k; Combat.Targets.Add(l); l.halo = Fx.Surface(o, Fx.Quad, 0, Fx.Amber*.8f, Fx.Coral*.3f, Vector4.zero, .2f).transform; l.halo.localPosition = Vector3.up*2.5f; Fx.Light(l.Center, Fx.Amber, 20, 12, .8f); return l;
        }
        void Update()
        {
            age += Time.deltaTime; if (halo) { halo.rotation = Cam.View.transform.rotation; halo.localScale = Vector3.one*(3.4f+.5f*Mathf.Sin(age*3)); }
            // A thread of light runs from every lamp to the body it protects.
            if ((next -= Time.deltaTime) > 0 || !boss) return; next = .32f; Fx.Beam(Center, boss.Center, .10f, .36f, Fx.Amber*.7f, Fx.Coral*.4f, true);
        }
        public bool Take(Hit h) { if (!Alive || !h.FromHero) return false; hp -= h.Damage; Fx.Emit(Puff.Spark, Center, -h.Dir, .7f, 5, 6, .05f, .5f, Fx.Amber); if (hp > 0) return true; Combat.Targets.Remove(this); Fx.Explode(Center, 2.6f, Boom.Gold); Pickup.Drop("heart", 30, on.Top+Vector3.up); boss.Dark(this); Destroy(gameObject); return true; }
        void OnDestroy() => Combat.Targets.Remove(this);
    }
}
