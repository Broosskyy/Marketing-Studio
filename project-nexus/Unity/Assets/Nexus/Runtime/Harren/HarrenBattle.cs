using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// The Line at the Field: the empty suits come for the whole village at once, and the village does not stay indoors. Guards, farmers and the hero on one side
    /// with warm light on their blades, up to fourteen suits on the other with cold light in their helmets. Three waves, each from somewhere else.
    /// Nobody dies: who has had enough goes down on a knee and is back a little later.
    /// </summary>
    public sealed class Battle : MonoBehaviour
    {
        public static Battle I { get; private set; }
        public bool Active { get; private set; }
        public int Wave { get; private set; } public int Fallen { get; private set; }
        public readonly List<Defender> Line = new List<Defender>(); public readonly List<EmptySuit> Suits = new List<EmptySuit>();
        public int Standing { get { int n = 0; foreach (var d in Line) if (d && d.Alive) n++; return n; } }
        Vector3 mid; Quaternion q; bool ready; float t, shout, low, mote; int turn; int due; Transform horn; readonly List<GameObject> fires = new List<GameObject>();
        static readonly int[] sizes = { 9, 12, 14 };
        static readonly string[] cries = { "Hold the line! No, the other end of it!", "That one is wearing my grandfather's helmet!", "Leave some for the rest of us!", "They fall apart! They really fall apart!", "Mind the wheat!", "For Eichfurt! And for lunch!" };

        void Awake() => I = this;
        void Fill()
        {
            ready = true; mid = Place; q = Facing; var f = new Forge(); Garb.Pipe(f, new[] { new Vector3(0, 0, 0), new Vector3(0, 1.5f, 0), new Vector3(0, 3.6f, 0) }, k => .07f-.02f*k, 8, 6);
            f.Slot = 1; Garb.Pipe(f, new[] { new Vector3(-.34f, 1.35f, .1f), new Vector3(-.12f, 1.12f, .14f), new Vector3(.16f, 1.14f, .14f), new Vector3(.4f, 1.46f, .1f) }, k => .02f+.055f*k*k, 12, 18); f.Slot = 2; f.Skin((a, b) => new Vector3(.05f+.95f*a, 3.45f-1.5f*b*(1-.25f*Mathf.Abs(a-.5f)*2), .05f*Mathf.Sin(a*7+b*2)), 14, 10); f.Skin((a, b) => new Vector3(.05f+.95f*a, 3.45f-1.5f*b*(1-.25f*Mathf.Abs(a-.5f)*2), .05f*Mathf.Sin(a*7+b*2)-.004f), 14, 10, null, true);
            horn = Garb.Fit(f.Make("horn", transform, PilotMats.Of("hm_wood", "#6A4A30", "wood", .6f, 0, .22f, "#94704B", .5f), Garb.Brass, Garb.Cloth(0))); horn.SetPositionAndRotation(mid, q); var c = horn.gameObject.AddComponent<CapsuleCollider>(); c.center = Vector3.up*1.8f; c.height = 3.6f; c.radius = .12f;
            Use.Add(mid+Vector3.up*1.3f, 2.6f, "Blow the horn of the line", Begin, () => Open && !Active && !Conversation.Active); Mark.Add("hm_line", "The Line at the Field", "skull", mid, new Color(1, .8f, .45f), () => Open);
        }
        public static Quaternion Facing => Quaternion.Euler(0, Harren.Has("line_field") ? Harren.Yaw("line_field") : HarrenPlan.LineYaw, 0);
        public static Vector3 Place { get { if (Harren.Has("line_field")) return Harren.On("line_field"); Vector3 p = Harren.Out(HarrenPlan.LineX, 9, HarrenPlan.LineZ); return Kit.Ground(p, out var g, 6, 20) ? g.point : p; } }
        static bool Open => Harren.Inside && Harren.Step > HarrenThread.Index("mill") && !BridgeToll.Now;
        Vector3 Spot(float x, float z) { Vector3 p = mid+q*new Vector3(x, 0, z); return Kit.Ground(p, out var g, 8, 18) ? g.point : p; }

        public void Begin()
        {
            if (Active) return; Active = true; Wave = 0; Fallen = 0; t = 0; due = 0; low = 0; Harren.I.Scatter(); Sfx.Play("horn", mid, 1, .8f, 90); Sfx.Song("combat_base", "combat_top"); Sfx.Intensity(.6f); Hud.Banner("THE LINE AT THE FIELD", "They come for everybody. So everybody came"); Hud.Say("Ruprecht", Loc.T("Shields left, pitchforks right! Juno, you stand wherever it is worst."), 5);
            int n = Settings.Quality < 1 ? 6 : Settings.Quality < 3 ? 8 : 10; for (int i = 0; i < n; i++) { float x = (i-(n-1)*.5f)*2.6f; Line.Add(Defender.Make(i, Spot(x, -3-(i%2)*1.6f), q, transform, Spot(x, 4+(i%2)*1.2f))); }
            for (int i = 0; i < 3; i++) Fx.Light(Spot((i-1)*8, 2)+Vector3.up*2.4f, Fx.Amber, 14, 14, 2); mote = 0;
            // Fires at both ends of the line and behind it.
            foreach (var (x, z) in new[] { (-15.5f, 3f), (15.5f, 3f), (-6f, -6f), (7f, -6f) }) { var fire = Kit.Spawn("harren/campfire", Spot(x, z), Quaternion.Euler(0, x*20, 0), transform); fire.gameObject.AddComponent<Hearth>(); fires.Add(fire.gameObject); }
            Game.Status = () => Loc.F("Wave {0}/3   suits {1}   line {2}", Mathf.Max(1, Wave), Suits.Count+due, Standing);
        }
        IEnumerator Come(int wave)
        {
            due = sizes[wave]; Hud.Banner(Loc.F("WAVE {0}", wave+1), wave == 0 ? "From the old road" : wave == 1 ? "From both sides" : "All that are left, and the one who counts"); if (wave == 2) Hud.Say("Halcyon", Loc.T("The large one is keeping a list. I believe we are on it."), 4);
            int room = Settings.Quality < 1 ? 7 : Settings.Quality < 3 ? 10 : 14;
            for (int i = 0; i < sizes[wave]; i++)
            {
                while (Active && Suits.Count >= room) yield return new WaitForSeconds(.3f); if (!Active) yield break;
                float x = (i-(sizes[wave]-1)*.5f)*2.5f, z = 24+3*(i%3); if (wave == 1 && i%2 == 0) { x = 25+i%3*2; z = 5+i*1.2f; } else if (wave == 1) { x = -25-i%3*2; z = 5+i*1.2f; }
                Vector3 p = Spot(x, z); bool big = wave == 2 && i == 7; var s = EmptySuit.Make(big ? EmptySuit.Kind_.Collector : i%4 == 3 ? EmptySuit.Kind_.Axe : EmptySuit.Kind_.Sword, p, Quaternion.LookRotation(Kit.Flat(mid-p)).eulerAngles.y); s.Awake = true; s.Common = !big; s.Rival = () => Opponent(s); s.Died += Down; Suits.Add(s); due--;
                Fx.Ring(p, Vector3.up, .3f, 3.4f, .7f, EmptySuit.Soul, EmptySuit.Soul*.4f, .1f); Fx.Emit(Puff.Glow, p, Vector3.up, .4f, 16, 4, .2f, 1.4f, EmptySuit.Soul); yield return new WaitForSeconds(.16f);
            }
        }
        /// <summary>A suit goes for the hero when the hero is near, and for the nearest of the line otherwise.</summary>
        ITarget Opponent(EmptySuit s)
        {
            var h = Game.Hero; Vector3 p = s.transform.position; if (h && h.Alive && ((h.transform.position-p).sqrMagnitude < 42 || Standing == 0)) return null; ITarget best = null; float d = 9e9f; foreach (var x in Line) if (x && x.Alive) { float m = (x.transform.position-p).sqrMagnitude+x.Pressed*18; if (m < d) { d = m; best = x; } } return best;
        }
        void Down(Foe f) { Suits.Remove(f as EmptySuit); Fallen++; Law.Fell(f); }

        void Update()
        {
            var h = Game.Hero; if (!Harren.Inside || !h) { if (Active) End(); return; } if (!ready) { if (!Harren.Crossing) Fill(); return; } if (!Active) return; float dt = Time.deltaTime; t += dt;
            if (h.Dead) { Lose("The line falls back to the mill and waits for you"); return; } if ((h.transform.position-mid).sqrMagnitude > 12100) { Lose("The line falls back to the mill. Nobody blames you"); return; }
            low = Standing == 0 ? low+dt : 0; if (low > 12) { Lose("The line falls back to the mill and waits for you"); return; } foreach (var d in Line) d.Pressed = 0; foreach (var s in Suits) if (s && s.Against is Defender v) v.Pressed++;
            // It takes until the evening. In the dusk both sides carry their own light.
            if (Look.Hour > 6 && Look.Hour < 19.6f) Look.Hour = Mathf.Min(19.6f, Look.Hour+dt*.13f);
            // Two crowds, two lights: warm sparks rise from the village, cold ones from the armour.
            if ((mote -= dt) < 0) { mote = .035f; if (Line.Count > 0) { var a = Line[turn%Line.Count]; if (a && a.Alive) Fx.Emit(Puff.Glow, a.Center+Vector3.up*.5f, Vector3.up, .5f, 1, 1.1f, .20f, 1.5f, Fx.Amber); } if (Suits.Count > 0) { var s = Suits[turn%Suits.Count]; if (s && s.Alive) Fx.Emit(Puff.Glow, s.Center+Vector3.up*.6f, Vector3.up, .5f, 1, 1.1f, .26f, 1.5f, EmptySuit.Soul); } turn++; }
            if ((shout -= dt) < 0) { shout = Kit.R(7, 12); var d = Line[UnityEngine.Random.Range(0, Line.Count)]; if (d && d.Alive && Suits.Count > 0) Hud.Say(Loc.T(d.Guard ? "Guard" : "Farmer"), Loc.T(cries[UnityEngine.Random.Range(0, cries.Length)]), 3); }
            if (Suits.Count > 0 || due > 0 || t < 4.5f) return; if (Wave < 3) { StartCoroutine(Come(Wave)); Wave++; t = 0; if (Wave > 1) foreach (var d in Line) d.Rise(1); return; } Win();
        }
        void Win()
        {
            Hud.Banner("THE LINE HELD", Loc.F("{0} suits, one afternoon, no one lost", Fallen)); Sfx.Ui("stinger_victory"); foreach (var d in Line) d.Cheer(); bool first = Game.Profile.Raise("hm_line"); int pay = first ? 500 : 160; Game.Profile.Earn(pay); Hud.Gain(pay); Game.Profile.Learn(first ? 260 : 80); if (first) { Director.C.Do("hm_line"); Hud.Loot(Loc.T("Title: Warden of the Line"), Looks.Rarity(Rarity.Epic), true); Harren.I.Chest(Spot(0, -7), q.eulerAngles.y+180, "hm_chest_line", 3); }
            Hud.Say("Ruprecht", Loc.T("Everybody still has both arms? Good. Then soup. Oswin pays, he does not know it yet."), 5); Active = false; Game.Status = null; Harren.I.Tune(); Game.Save(); StartCoroutine(Home());
        }
        void Lose(string why) { Hud.Banner("THE LINE FALLS BACK", why); End(); Harren.I.Tune(); }
        void Douse() { foreach (var f in fires) if (f) Destroy(f); fires.Clear(); }
        void End() { Douse(); Active = false; Game.Status = null; StopAllCoroutines(); due = 0; foreach (var s in Suits) if (s) { s.Died -= Down; Destroy(s.gameObject); } Suits.Clear(); foreach (var d in Line) if (d) Destroy(d.gameObject); Line.Clear(); }
        IEnumerator Home() { var mine = Line.ToArray(); Line.Clear(); yield return new WaitForSeconds(7); foreach (var d in mine) if (d) d.Leave(mid-q*Vector3.forward*60); Douse(); yield return new WaitForSeconds(14); foreach (var d in mine) if (d) Destroy(d.gameObject); }
        void OnDestroy() { if (Active) Game.Status = null; if (I == this) I = null; }
    }

    /// <summary>Somebody from the village who has decided to stand here today.</summary>
    public sealed class Defender : MonoBehaviour, ITarget
    {
        public bool Guard { get; private set; } public int Pressed; public int Side => 0; public bool Alive => this && hp > 0; public Vector3 Center => transform.position+Vector3.up*1.05f; public float Radius => .45f; public int Surface => 2;
        float hp = 100, max = 100, wait, down, look, speed; NxModel m; Rig rig; EmptySuit foe; Vector3 post, v, leave; bool leaving, joy; Transform tool;
        static Material Edge => PilotMats.Of("hm_oathedge", "#FFD79A", null, 1, 0, .3f, null, 0, 0, "surface", "#FFA838", 4.5f);
        public static Defender Make(int i, Vector3 p, Quaternion q, Transform root, Vector3 post)
        {
            var o = new GameObject("defender_"+i); o.transform.SetParent(root, false); o.transform.SetPositionAndRotation(p, q); var d = o.AddComponent<Defender>(); d.post = post; d.Guard = i%2 == 0; d.m = Harren.Neighbour(i*3+1, o.transform); if (d.Guard) { Garb.Kettle(d.m); Garb.Tabard(d.m, Garb.Cloth(0), Garb.Cloth(2)); }
            d.rig = Rig.On(d.m, Gaits.Get(d.Guard ? "knight" : "human").Vary(i)); d.rig.Event += d.OnAnim; string kind = i%4 == 1 ? "axe" : "sword"; d.tool = Garb.Fit(Garb.Arm(kind, d.m.Bone("hand_r"), false)); d.tool.localRotation = Quaternion.Euler(90, 0, 0);
            // The warm edge is the mark of this side: it is what the eye counts in the crowd.
            var f = new Forge(); Garb.Pipe(f, new[] { new Vector3(0, .22f, 0), new Vector3(0, .55f, 0), new Vector3(0, .92f, 0) }, k => .024f-.010f*k, 6, 6); var e = f.Make("edge", d.tool, Edge); f.Clear(); var belt = d.m.Bone("hips"); if (belt) { f.Skin(Harren.Round(.085f), 12, 8, inside: Vector3.zero); var lamp = f.Make("lamp", d.transform, Edge); f.Clear(); lamp.position = belt.position+d.transform.right*.24f-d.transform.forward*.16f; lamp.SetParent(belt, true); } e.localPosition = Vector3.zero; d.hp = d.max = d.Guard ? 130 : 90; Combat.Targets.Add(d); d.rig.Play("melee_ready", 0); return d;
        }
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0) return; Vector3 want = Vector3.zero, face = transform.forward;
            if (hp <= 0) { if ((down -= dt) < 0) Rise(.7f); }
            else if (leaving) { want = Kit.Flat(leave-transform.position).normalized*2.2f; face = want; }
            else if (!joy)
            {
                if ((look -= dt) < 0 || !foe || !foe.Alive || foe.Apart) { look = .5f; foe = null; float best = 324; if (Battle.I) foreach (var s in Battle.I.Suits) { if (!s || !s.Alive || s.Apart) continue; float k = (s.transform.position-transform.position).sqrMagnitude; if (k < best) { best = k; foe = s; } } }
                Vector3 to = foe ? Kit.Flat(foe.transform.position-transform.position) : Kit.Flat(post-transform.position); float far = to.magnitude, near = foe ? 1.75f : .8f; if (foe || far > .8f) face = to; if (far > near && !rig.Acting) want = to/far*Mathf.Min(far-near+1, foe ? 4.2f : 3); wait -= dt;
                if (foe && far < 2.3f && wait <= 0 && !rig.Acting) { wait = Kit.R(1.3f, 2.3f); rig.Do(Kit.Chance(.5f) ? "melee_1" : "melee_2", .9f); }
            }
            if (Battle.I) foreach (var o in Battle.I.Line) if (o && o != this) { Vector3 x = Kit.Flat(transform.position-o.transform.position); float k = x.sqrMagnitude; if (k < 1.7f && k > .001f) want += x.normalized*(1.7f-k)*1.4f; }
            v = Vector3.MoveTowards(v, hp > 0 ? want : Vector3.zero, 16*dt); Vector3 p = transform.position+v*dt; if (Kit.Ground(p+Vector3.up*.8f, out var g, 1, 4)) p.y = Mathf.Lerp(p.y, g.point.y, Mathf.Min(1, dt*14)); transform.position = p; if (Kit.Flat(face).sqrMagnitude > .01f && hp > 0) transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(Kit.Flat(face)), 1-Mathf.Exp(-8*dt));
            if ((Cam.Position-p).sqrMagnitude > 10000) return; Vector3 l = transform.InverseTransformDirection(v); if (hp <= 0) rig.Play("crouch", .25f); else if (l.magnitude > .3f) rig.Go(l, true); else rig.Play(joy ? "idle" : "melee_ready", .25f); rig.LocalVelocity = l; rig.Tick(dt);
        }
        void OnAnim(string e)
        {
            if (e != "hit" || !foe || !foe.Alive || hp <= 0 || (foe.transform.position-transform.position).sqrMagnitude > 8) return; Vector3 d = Kit.Flat(foe.transform.position-transform.position).normalized; foe.Take(new Hit { Damage = Guard ? 17 : 11, Dir = d, Point = foe.Center-d*.3f, Normal = -d, Stagger = 9, Push = 2 }); Fx.Emit(Puff.Spark, foe.Center-d*.35f, -d, .7f, 6, 5, .04f, .35f, Fx.Amber); Sfx.Play("suit_plate", foe.Center, .35f, Kit.R(1, 1.3f), 8, .05f);
        }
        public bool Take(Hit h)
        {
            if (!Alive || h.FromHero) return false; hp -= h.Damage; rig.Jolt(h.Dir, .5f); Fx.Emit(Puff.Spark, h.Point, -h.Dir, .7f, 5, 4, .04f, .35f, EmptySuit.Soul); if (hp > 0) { if (!rig.Acting) rig.Do("reel_front", 1.3f, true); return true; }
            hp = 0; down = Kit.R(9, 13); rig.Cancel(); Sfx.Play("body_heavy", transform.position, .6f, 1, 10); return true;
        }
        public void Rise(float k) { if (hp <= 0) Fx.Emit(Puff.Glow, Center, Vector3.up, .6f, 10, 1.6f, .14f, 1, Fx.Amber); hp = Mathf.Max(hp, max*k); }
        public void Cheer() { Rise(1); joy = true; rig.Do("cheer", Kit.R(.85f, 1.1f)); }
        public void Leave(Vector3 to) { leaving = true; joy = false; leave = to; tool.gameObject.SetActive(false); }
        void OnDestroy() => Combat.Targets.Remove(this);
    }
}
