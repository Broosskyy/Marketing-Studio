using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// What nobody asks for and what is worth a detour: three bells, lights on the moor, a round through wreaths in the air, the captain's bet,
    /// a rattling bead in the lanes, and seven places that keep something for the curious.
    /// </summary>
    public sealed partial class Harren
    {
        /// <summary>One of the hidden things was found.</summary>
        internal void Found(int n, string what)
        {
            if (!Game.Profile.Raise("hm_secret_"+n)) return; int all = Secrets; Sfx.Ui("stinger_anomaly", .7f); Hud.Banner(Loc.F("{0} OF {1} SECRETS", all, Hidden), what); Game.Profile.Learn(60); if (all == Hidden && Game.Profile.Raise("hm_curious")) { Game.Profile.Earn(600); Hud.Loot(Loc.T("Title: Curious Beyond Reason"), Looks.Rarity(Rarity.Epic), true); StartCoroutine(Warm()); }
            Game.Save();
        }
        // Whoever found everything also finds what is still warm under the valley.
        System.Collections.IEnumerator Warm() { yield return new WaitForSeconds(4); Reward("ember"); Game.Save(); }
        static int Hidden => Isles.There ? 7 : 6;
        public static int Secrets { get { int n = 0; for (int i = 1; i <= Hidden; i++) if (Game.Profile.Flag("hm_secret_"+i)) n++; return n; } }

        void Wonders()
        {
            Bells(); Belated(); Orrery(); Hollow(); Board();
            Chest(On("secret_1"), Yaw("secret_1"), "hm_chest_1", 2, () => Found(1, "The bridge was hiding its savings"));
            gameObject.AddComponent<Wisps>(); gameObject.AddComponent<Wreaths>(); gameObject.AddComponent<Bead>(); gameObject.AddComponent<TowerBet>(); gameObject.AddComponent<Battle>(); gameObject.AddComponent<Isles>();
        }

        // ---------------------------------------------------------------- three bells
        readonly Transform[] bells = new Transform[3]; readonly float[] swing = new float[3], swingV = new float[3]; readonly List<int> rung = new List<int>(); static readonly int[] order = { 0, 2, 0, 1 }; float rungT;
        static readonly float[] sizes = { .34f, .50f, .70f }, tones = { 1.5f, 1.12f, .75f };
        /// <summary>Where the bells hang: an open frame beside the church door, low enough for hands.</summary>
        public Vector3 BellAt(int i) => bells[i] ? bells[i].position : Vector3.zero;
        void Bells()
        {
            Vector3 door = On("church"); var q = Quaternion.Euler(0, Yaw("church"), 0); Vector3 at = Floor(door+q*new Vector3(7.5f, 0, -3)); var f = new Forge();
            foreach (int s in new[] { -1, 1 }) { foreach (int z in new[] { -1, 1 }) Garb.Pipe(f, new[] { new Vector3(2.2f*s, -.2f, .75f*z), new Vector3(2.05f*s, 1.5f, .3f*z), new Vector3(2.0f*s, 2.75f, 0) }, k => .11f, 8, 6); f.At(new Vector3(2.12f*s, .9f, 0)).Solid(Forge.Block(new Vector3(.07f, .07f, .55f)), .02f); }
            f.At(new Vector3(0, 2.75f, 0)).Solid(Forge.Block(new Vector3(2.45f, .11f, .11f)), .03f); f.Slot = 1; foreach (int s in new[] { -1, 1 }) f.At(new Vector3(0, 3.16f, .42f*s), Quaternion.Euler(38*s, 0, 0)).Solid(Forge.Block(new Vector3(2.7f, .035f, .62f)), .012f);
            var frame = Garb.Fit(f.Make("belfry", root, Wood, Garb.Leather)); f.Clear(); frame.SetPositionAndRotation(at, q*Quaternion.Euler(0, 90, 0)); foreach (int s in new[] { -1, 1 }) { var b = frame.gameObject.AddComponent<BoxCollider>(); b.center = new Vector3(2.1f*s, 1.4f, 0); b.size = new Vector3(.3f, 2.8f, 1.3f); }
            for (int i = 0; i < 3; i++)
            {
                int n = i; float r = sizes[i]; f.Skin((a, b) => { float w = a*Mathf.PI*2, x = b < .12f ? Mathf.Lerp(1, .88f, b/.12f) : b < .8f ? Mathf.Lerp(.88f, .48f, Mathf.Pow((b-.12f)/.68f, .62f)) : Mathf.Lerp(.48f, .04f, Mathf.Pow((b-.8f)/.2f, 2)); return new Vector3(Mathf.Sin(w)*x*r, -1.95f*r+1.8f*r*b, Mathf.Cos(w)*x*r); }, 28, 14, null, true);
                f.Slot = 1; f.At(new Vector3(0, -1.75f*r, 0)).Solid(Forge.Column(10, .16f*r, .16f*r, -.2f*r, .2f*r), .02f); f.M = Matrix4x4.identity; Garb.Pipe(f, new[] { Vector3.zero, new Vector3(0, -1.7f*r, 0) }, k => .018f, 6, 2); f.Slot = 2; Garb.Pipe(f, new[] { new Vector3(.02f, -1.7f*r, 0), new Vector3(.05f, -1.95f*r-.45f, .04f) }, k => .014f, 6, 3);
                var t = bells[i] = Garb.Fit(f.Make("bell_"+i, frame, Garb.Brass, Garb.Iron, Garb.Cloth(4))); f.Clear(); t.localPosition = new Vector3(-1.25f+1.2f*i, 2.64f, 0); string name = i == 0 ? "Ring the small bell" : i == 1 ? "Ring the middle bell" : "Ring the big bell"; Use.Add(t.position+Vector3.down*1.3f, 1.35f, name, () => Ding(n), () => Inside && !BridgeToll.Now);
            }
        }
        public void Ding(int i)
        {
            Vector3 p = bells[i].position+Vector3.down; swingV[i] += 260; Sfx.Play("hm_bell", p, .85f, tones[i], 26, 0); Fx.Ring(p, Vector3.up, .3f, 4, .8f, Fx.Amber, Fx.Amber*.3f, .04f); rungT = 6; if (Game.Profile.Flag("hm_bells")) return;
            rung.Add(i); if (rung.Count > 4) rung.RemoveAt(0); for (int k = 0; k < rung.Count; k++) if (rung[k] != order[k]) { rung.Clear(); if (i == order[0]) rung.Add(i); return; }
            if (rung.Count < 4) return; rung.Clear(); Game.Profile.Raise("hm_bells"); Director.C.Do("hm_bells"); StartCoroutine(Opened());
        }
        System.Collections.IEnumerator Opened()
        {
            // The church answers: windows go gold, all three bells ring by themselves, and the step before the door gives something back.
            Vector3 door = On("church"); var q = Quaternion.Euler(0, Yaw("church"), 0); yield return new WaitForSeconds(1.1f); for (int k = 0; k < 6; k++) { int i = k%3; swingV[i] += 200; Sfx.Play("hm_bell", bells[i].position, .6f, tones[i], 40, 0); Fx.Emit(Puff.Glow, door+q*new Vector3(Kit.R(-5, 5), Kit.R(2, 9), Kit.R(-9, -1)), Vector3.up, .8f, 16, 1.4f, .3f, 3.2f, Fx.Amber); Fx.Light(door+q*new Vector3(0, 4+k, -1), Fx.Amber, 40, 24, 1.2f); yield return new WaitForSeconds(.42f); }
            Hud.Banner("THE CHURCH OPENS ITS HAND", "Small, big, small, middle"); Sfx.Ui("stinger_victory", .7f); Chest(door+q*new Vector3(-2.6f, 0, 2.2f), Yaw("church"), "hm_chest_bells", 3); Game.Profile.Learn(120); Game.Save();
        }
        void Belated() { if (Game.Profile.Flag("hm_bells")) { var q = Quaternion.Euler(0, Yaw("church"), 0); Chest(On("church")+q*new Vector3(-2.6f, 0, 2.2f), Yaw("church"), "hm_chest_bells", 3); } }
        void Swinging(float dt) { if ((rungT -= dt) < 0) return; for (int i = 0; i < 3; i++) { swingV[i] += (-swing[i]*30-swingV[i]*.9f)*dt; swing[i] += swingV[i]*dt; bells[i].localRotation = Quaternion.Euler(swing[i], 0, 0); } }

        // ---------------------------------------------------------------- the academy: a sky one can turn
        readonly Transform[] arcs = new Transform[3]; readonly int[] turnOf = { 2, 3, 4 }; readonly float[] sky = new float[3]; float orreryT;
        /// <summary>For tests: where the three rings stand, 0 is right.</summary>
        public int Sky(int i) => turnOf[i];
        void Orrery()
        {
            Vector3 at = On("secret_6"); var f = new Forge(); f.Solid(Forge.Column(12, .85f, .72f, 0, .5f), .05f); f.Slot = 1; Garb.Pipe(f, new[] { new Vector3(0, .5f, 0), new Vector3(0, 1.7f, 0) }, k => .05f, 8, 3); f.Slot = 2; f.At(new Vector3(0, 1.75f, 0)).Skin(Round(.2f), 18, 12, inside: Vector3.zero); f.Slot = 1; f.M = Matrix4x4.identity;
            // The fixed notch all planets have to face.
            Garb.Pipe(f, new[] { new Vector3(0, .5f, .7f), new Vector3(0, 1.3f, 1.62f), new Vector3(0, 1.78f, 1.72f) }, k => .035f, 8, 8); f.Slot = 2; f.At(new Vector3(0, 1.85f, 1.74f)).Skin(Round(.07f), 12, 8, inside: Vector3.zero);
            var foot = Garb.Fit(f.Make("orrery", root, Rock, Garb.Brass, BridgeToll.Glow)); f.Clear(); foot.SetPositionAndRotation(at, Quaternion.Euler(0, Yaw("secret_6"), 0)); var box = foot.gameObject.AddComponent<CapsuleCollider>(); box.center = Vector3.up; box.height = 2; box.radius = .6f;
            string[] names = { "Turn the inner ring", "Turn the middle ring", "Turn the outer ring" };
            for (int i = 0; i < 3; i++)
            {
                int n = i; float r = .62f+.42f*i; var ring = new Vector3[25]; for (int k = 0; k < 25; k++) { float a = k*Mathf.PI/12; ring[k] = new Vector3(Mathf.Sin(a)*r, 0, Mathf.Cos(a)*r); } Garb.Pipe(f, ring, k => .022f, 8, 72); f.Slot = 1; f.At(new Vector3(0, 0, r)).Skin(Round(.10f+.02f*i), 14, 9, inside: Vector3.zero); f.M = Matrix4x4.identity;
                arcs[i] = Garb.Fit(f.Make("arc_"+i, foot, Garb.Brass, i == 1 ? BridgeToll.Glow : Garb.Iron)); f.Clear(); arcs[i].localPosition = Vector3.up*1.75f; sky[i] = turnOf[i]*60; arcs[i].localRotation = Quaternion.Euler(0, sky[i], 0);
                Vector3 p = foot.TransformPoint(Quaternion.Euler(0, 110+70*i, 0)*Vector3.forward*1.5f)+Vector3.up; Use.Add(p, 1.25f, names[i], () => Turned(n), () => Inside && !Game.Profile.Flag("hm_orrery"));
            }
            if (Game.Profile.Flag("hm_orrery")) for (int i = 0; i < 3; i++) turnOf[i] = 0;
        }
        public static Func<float, float, Vector3> Round(float r) => (a, b) => { float w = a*Mathf.PI*2, u = (b-.5f)*Mathf.PI; return new Vector3(Mathf.Sin(w)*Mathf.Cos(u), Mathf.Sin(u), Mathf.Cos(w)*Mathf.Cos(u))*r; };
        /// <summary>Every ring takes the next one with it: that is the whole riddle.</summary>
        public void Turned(int i)
        {
            for (int k = i; k <= Mathf.Min(2, i+1); k++) turnOf[k] = (turnOf[k]+1)%6; orreryT = 3; Vector3 p = arcs[0].position; Sfx.Play("servo_heavy", p, .4f, 1.7f, 12); Sfx.Play("hm_bell", p, .25f, 2.4f+.4f*i, 12, 0); if (Game.Profile.Raise("hm_orrery_hint")) Hud.Say("Halcyon", Loc.T("Each ring drags its neighbour along. All three planets want to face the brass finger."), 5);
            if (turnOf[0]+turnOf[1]+turnOf[2] > 0 || !Game.Profile.Raise("hm_orrery")) return; Fx.Explode(p, 3, Boom.Gold, false); Fx.Ring(p, Vector3.up, 1, 26, 2.4f, Fx.Amber, Fx.Teal, .05f); Fx.Emit(Puff.Glow, p, Vector3.up, 1, 90, 6, .22f, 3, Fx.Amber); Found(6, "It still knows where every star belongs"); StartCoroutine(Given("orbit", 2.6f));
        }
        System.Collections.IEnumerator Given(string id, float s) { yield return new WaitForSeconds(s); Reward(id); }
        void Turning(float dt) { if (!arcs[0]) return; bool on = Game.Profile.Flag("hm_orrery"); if (!on && (orreryT -= dt) < 0) return; if ((arcs[0].position-Cam.Position).sqrMagnitude > 3600) return; for (int i = 0; i < 3; i++) { sky[i] = on && orreryT <= 0 ? sky[i]+dt*(26-8*i) : Mathf.MoveTowardsAngle(sky[i], turnOf[i]*60, dt*110); arcs[i].localRotation = Quaternion.Euler(on ? 8*i : 0, sky[i], 0); } if (on) orreryT -= dt; }

        // ---------------------------------------------------------------- the hollow tree and the board
        void Hollow()
        {
            Vector3 at = On("secret_4"); var f = new Forge(); for (int i = 0; i < 11; i++) f.At(new Vector3((i%4-1.5f)*.26f, .06f+.045f*(i/4)+.01f*i, (i/4)*.12f), Quaternion.Euler(0, i*37, i%3*4)).Solid(Forge.Block(new Vector3(.12f, .006f, .08f)), .002f); f.Slot = 1; for (int i = 0; i < 11; i += 2) f.At(new Vector3((i%4-1.5f)*.26f, .075f+.045f*(i/4)+.01f*i, (i/4)*.12f)).Solid(Forge.Column(8, .018f, .015f, -.004f, .004f), .002f);
            var pile = Garb.Fit(f.Make("unsent", root, PilotMats.Of("hm_paper", "#E6D8B8", null, 1, 0, .1f), PilotMats.Of("hm_wax", "#8E1F1C", null, 1, 0, .55f))); pile.position = at; Use.Add(at+Vector3.up*.5f, 2.2f, "Read the letters", () =>
            {
                string[] lines = { "\"Dear Edda, the soup is thin and I am not. I think of you when the bell rings.\" Never posted.", "\"Dear Edda, I wrote you a letter yesterday but it was shy.\" Never posted.", "\"Dear Edda, today you laughed at a goose. I would like to be that goose.\" Never posted. Signed: Ruprecht." }; int n = Records.Get("hm_unsent"); Hud.Say("Halcyon", Loc.T(lines[n%3]), 6); Records.Set("hm_unsent", n+1); Sfx.Ui("ui_click"); if (n%3 == 2) Found(4, "A captain, a goose and eleven letters that never left");
            }, () => Inside);
        }
        /// <summary>A board in the market that always knows one thing that has not been done yet.</summary>
        void Board()
        {
            Vector3 at = Floor(On("market")+Quaternion.Euler(0, Yaw("market"), 0)*new Vector3(-4.4f, 0, 3.4f)); var f = new Forge(); foreach (int s in new[] { -1, 1 }) f.At(new Vector3(.78f*s, 1.05f, 0)).Solid(Forge.Block(new Vector3(.06f, 1.05f, .06f)), .015f); f.At(new Vector3(0, 1.45f, 0)).Solid(Forge.Block(new Vector3(.8f, .5f, .03f)), .01f); foreach (int s in new[] { -1, 1 }) f.At(new Vector3(0, 2.16f, .13f*s), Quaternion.Euler(34*s, 0, 0)).Solid(Forge.Block(new Vector3(.95f, .02f, .2f)), .008f);
            f.Slot = 1; var r = new System.Random(5); for (int i = 0; i < 8; i++) f.At(new Vector3(-.56f+.37f*(i%4), 1.68f-.42f*(i/4), .036f), Quaternion.Euler(0, 0, r.Next(-7, 8))).Solid(Forge.Block(new Vector3(.12f, .16f, .003f)), .001f); f.Slot = 2; for (int i = 0; i < 8; i++) f.At(new Vector3(-.56f+.37f*(i%4), 1.80f-.42f*(i/4), .046f)).Solid(Forge.Column(6, .014f, .014f, -.008f, .008f), .002f);
            var t = Garb.Fit(f.Make("board", root, Wood, PilotMats.Of("hm_paper", "#E6D8B8", null, 1, 0, .1f), Garb.Iron)); t.SetPositionAndRotation(at, Quaternion.Euler(0, Yaw("market")+180, 0)); var b = t.gameObject.AddComponent<BoxCollider>(); b.center = Vector3.up*1.1f; b.size = new Vector3(1.7f, 2.2f, .2f); Use.Add(at+Vector3.up*1.3f, 2.2f, "Read the board", () => Hud.Say(Loc.T("Notice board"), Loc.T(Hint()), 7), () => Inside);
            Mark.Add("hm_board", "Notice board", "star", at, new Color(.95f, .9f, .75f), () => Inside);
        }
        int board;
        string Hint()
        {
            var p = Game.Profile; var open = new List<string>(); void Tell(bool done, string s) { if (!done) open.Add(s); }
            Tell(p.Flag("hm_bells"), "Wanted: somebody who remembers the order of the bells. Ask small people. Signed: the parish."); Tell(p.Flag("hm_secret_2"), "Lost: one glass bead. Rolls away when approached. Rattles. Last seen by the well."); Tell(p.Flag("hm_secret_3"), "Moor, a warning: five of the lights are lying. The sixth one is shy and bows."); Tell(p.Flag("hm_bet_won"), "The captain bets three hundred that nobody climbs his tower on foot in two minutes. Wings do not count."); Tell(Records.Get("hm_round") > 0, "The Postman's Round: fourteen wreaths over the valley. Starts at the old gate. Flowers provided.");
            if (Step > HarrenThread.Index("mill")) Tell(p.Flag("hm_line"), "To all who can hold a pitchfork: the line meets at the field. Blow the horn when you are ready. Bring lunch.");
            Tell(p.Flag("hm_roads"), "Three toll camps on our roads. The robbers are polite. Please be polite as well, and firm."); Tell(p.Flag("hm_secret_6"), "Student seeks help with a sky in a cellar. It is stuck. Payment in knowledge."); Tell(p.Flag("hm_secret_4"), "Whoever keeps sighing in the hollow oak west of the forest road: we can hear you."); Tell(p.Flag("hm_secret_1"), "Something shines under the bridge on the evening side. The ferryman will not say more. He has said it twice."); Tell(p.Flag("hm_secret_5"), "The rock behind the castle sounds hollow. The captain says it does not. He says it very quickly.");
            return open.Count == 0 ? "Everything on this board is done. Somebody has pinned a flower here instead." : open[board++%open.Count];
        }
    }

    /// <summary>Lights over the moor. Five spin and lie, one bows and waits: that one knows the way to the island.</summary>
    public sealed class Wisps : MonoBehaviour
    {
        sealed class Wisp { public Transform T; public Vector3 At, Home; public float Phase, Gone; public bool True; }
        readonly List<Wisp> all = new List<Wisp>(); readonly List<Vector3> way = new List<Vector3>(); int hop; float t, laugh; bool ready, near;
        /// <summary>For tests: the honest light and how far it has come.</summary>
        public Vector3 Honest { get { foreach (var w in all) if (w.True) return w.At; return Vector3.zero; } } public bool There => hop >= way.Count-1;
        void Fill()
        {
            ready = true; Vector3 a = Harren.On("moor"), b = Harren.On("secret_3"); var r = new System.Random(9); for (int i = 0; i <= 5; i++) { Vector3 p = Vector3.Lerp(a, b, i/5f)+Vector3.Cross(Vector3.up, (b-a).normalized)*((i%2*2-1)*(i == 0 || i == 5 ? 0 : 9)); way.Add(Rest(p)); }
            for (int i = 0; i < 6; i++) { bool honest = i == 5; Vector3 p = honest ? way[0] : Rest(a+Quaternion.Euler(0, i*72+20, 0)*Vector3.forward*(16+7*(i%3))); Color c = honest ? Fx.Amber : new Color(.35f, .85f, 1); var s = Fx.Surface(transform, Fx.Quad, 0, c*1.5f, c*.5f, Vector4.zero, .25f); s.transform.localScale = Vector3.one*(honest ? 1.1f : 1.3f); all.Add(new Wisp { T = s.transform, At = p, Home = p, Phase = i*1.7f, True = honest }); }
        }
        static Vector3 Rest(Vector3 p) => (Kit.Ground(p+Vector3.up*6, out var g, 4, 30) ? Mathf.Max(g.point.y, HarrenPlan.Water) : HarrenPlan.Water)*Vector3.up+new Vector3(p.x, 1.5f, p.z);
        void Update()
        {
            var h = Game.Hero; if (!Harren.Inside || !h) return; if (!near && (t += Time.deltaTime) < .5f) return; if (!near) t = 0; near = (h.transform.position-Harren.At("moor")).sqrMagnitude < 40000; if (!ready) { if (!near) return; Fill(); } bool on = near && !BridgeToll.Now; if (all[0].T.gameObject.activeSelf != on) foreach (var w in all) w.T.gameObject.SetActive(on); if (!on) return;
            float dt = Time.deltaTime; t += dt; laugh -= dt; bool done = Game.Profile.Flag("hm_secret_3");
            foreach (var w in all)
            {
                Vector3 p; float d = Kit.Flat(h.transform.position-w.At).magnitude; if ((w.Gone -= dt) > 0 || w.True && done) { w.T.localScale = Vector3.zero; continue; }
                if (w.True)
                {
                    // It bows: slow, deep, and always towards the one it is waiting for.
                    float bow = Mathf.Pow(Mathf.Max(0, Mathf.Sin(t*1.5f)), 3); p = w.At+Kit.Flat(h.transform.position-w.At).normalized*bow*.6f+Vector3.down*bow*.8f; w.T.localScale = Vector3.one*(1.1f+.15f*bow); if (d < 5 && hop < way.Count-1) { hop++; w.At = way[hop]; Sfx.Play("motte_chirp", w.T.position, .5f, 1.1f+.08f*hop, 20); Fx.Beam(w.T.position, w.At, .14f, .9f, Fx.Amber*.6f, Fx.Amber*.2f, true); if (hop == way.Count-1) Treasure(); }
                    if (Kit.Chance(dt*3)) Fx.Emit(Puff.Glow, p, Vector3.up, .4f, 1, .3f, .12f, 2.2f, Fx.Amber);
                }
                else
                {
                    float a = t*4.5f+w.Phase; p = w.At+new Vector3(Mathf.Sin(a)*1.1f, .5f*Mathf.Sin(a*.7f), Mathf.Cos(a)*1.1f); w.T.localScale = Vector3.one*1.3f; if (Kit.Chance(dt*4)) Fx.Emit(Puff.Glow, p, Vector3.up, 1, 1, .8f, .10f, 1, new Color(.35f, .85f, 1));
                    // A liar keeps ahead, further and further out, then it is gone and somebody laughs.
                    if (d < 9) { Vector3 away = Kit.Flat(w.At-h.transform.position).normalized; w.At = Vector3.MoveTowards(w.At, Rest(w.At+away*6), dt*7); if ((w.At-w.Home).sqrMagnitude > 1500 || d < 2) { w.Gone = 14; w.At = w.Home; Fx.Emit(Puff.Smoke, p, Vector3.up, 1, 10, 2, 1.4f, 1.6f, new Color(.6f, .8f, .85f, .5f)); Sfx.Play("motte_chirp", p, .9f, .55f, 24); if (laugh <= 0) { laugh = 12; Hud.Note("Somebody giggles in the reeds"); if (Kit.Chance(.4f)) Harren.I.Prowl(h.transform.position); } } }
                }
                w.T.position = p; w.T.rotation = Cam.View.transform.rotation;
            }
        }
        void Treasure() => Harren.I.Chest(Harren.On("secret_3"), Harren.Yaw("secret_3"), "hm_chest_3", 3, () => Harren.I.Found(3, "The shy light was telling the truth"));
    }

    /// <summary>The Postman's Round: fourteen wreaths over the valley, in the suit, on wings or in whatever flies. The last postman still holds the record.</summary>
    public sealed class Wreaths : MonoBehaviour
    {
        // Local metres: x, height above the ground there, z. Down from the gate, under the bridge, through the town, around the tower.
        static readonly Vector3[] spots = { new Vector3(3, 6, 20), new Vector3(20, 14, 90), new Vector3(70, 12, 160), new Vector3(92, 13, 214), new Vector3(52, 5, 236), new Vector3(16, 4.6f, 230), new Vector3(-30, 5, 246), new Vector3(-24, 14, 300), new Vector3(22, 20, 318), new Vector3(46, 16, 326), new Vector3(98, 24, 352), new Vector3(150, 24, 396), new Vector3(196, 34, 352), new Vector3(140, 40, 290) };
        const float Gold = 48; readonly List<Transform> rings = new List<Transform>(); readonly List<Vector3> at = new List<Vector3>(); int next = -1; float time; Transform post; public bool Active => next >= 0; public int Passed => next; public int Count => spots.Length; public Vector3 Next => at[Mathf.Clamp(next, 0, at.Count-1)]; bool ready;
        void Fill()
        {
            ready = true; Vector3 g = Harren.On("gate"); var q = Quaternion.Euler(0, Harren.Yaw("gate"), 0); Vector3 p = g+q*new Vector3(-6, 0, 9); if (Kit.Ground(p, out var hit, 6, 14)) p = hit.point; post = Wreath(1.05f); post.SetPositionAndRotation(p+Vector3.up*1.9f, q); Use.Add(p+Vector3.up, 2.6f, "The Postman's Round", Begin, () => Harren.Inside && !Active && !BridgeToll.Now); Mark.Add("hm_round", "The Postman's Round", "race", p, new Color(.7f, .95f, .7f), () => Harren.Inside);
            foreach (var s in spots) { Vector3 w = Harren.Out(s.x, 160, s.z); at.Add((Physics.Raycast(w, Vector3.down, out var r, 260, L.Sight) ? Mathf.Max(r.point.y, HarrenPlan.Water) : HarrenPlan.Water)*Vector3.up+new Vector3(w.x, s.y, w.z)); }
        }
        Transform Wreath(float r)
        {
            var f = new Forge(); var rnd = new System.Random(3); float R(float a, float b) => a+(float)rnd.NextDouble()*(b-a); var ring = new Vector3[25]; for (int k = 0; k < 25; k++) { float a = k*Mathf.PI/12; ring[k] = new Vector3(Mathf.Sin(a)*r, Mathf.Cos(a)*r, 0); } Garb.Pipe(f, ring, k => .05f*Mathf.Sqrt(r), 7, 64);
            for (int i = 0; i < 420; i++) { float a = R(0, 6.28f), c = R(0, 6.28f); Vector3 o = new Vector3(Mathf.Sin(a), Mathf.Cos(a), 0), n = (o*Mathf.Cos(c)+Vector3.forward*Mathf.Sin(c)).normalized; f.Slot = i%9 == 0 ? 2 : 1; f.Blade(o*r+n*.05f, n, (Vector3.Cross(Vector3.forward, o)+n*.4f).normalized, R(.18f, .34f)*Mathf.Sqrt(r), .06f*Mathf.Sqrt(r), 2); }
            return Garb.Fit(f.Make("wreath", transform, PilotMats.Of("hm_wood", "#6A4A30", "wood", .6f, 0, .22f, "#94704B", .5f), PilotMats.Of("hm_wreath", "#5F8A3A", null, 1, 0, .2f, null, 0, 0, "foliage", null, 1, .35f), PilotMats.Of("hm_bloom", "#E8B04A", null, 1, 0, .2f, null, 0, 0, "surface", "#FFB84A", 1.4f)));
        }
        public void Begin()
        {
            foreach (var r in rings) if (r) Destroy(r.gameObject); rings.Clear(); for (int i = 0; i < at.Count; i++) { var w = Wreath(3.4f); Vector3 a = i == 0 ? post.position : at[i-1], b = i == at.Count-1 ? at[i]*2-a : at[i+1]; w.SetPositionAndRotation(at[i], Quaternion.LookRotation(b-a)); var s = Fx.Surface(w, Fx.Quad, 4, Fx.Amber*.8f, Fx.Coral*.2f, new Vector4(1, .05f, 0, 0), .5f); s.transform.localScale = Vector3.one*7.2f; w.gameObject.SetActive(i < 3); rings.Add(w); }
            next = 0; time = 0; Game.Status = () => Loc.F("Wreath {0}/{1}   {2:0.0} s", next, at.Count, time); Hud.Banner("THE POSTMAN'S ROUND", "Fourteen wreaths. Gold under forty-eight seconds"); Sfx.Ui("ui_objective");
        }
        void Update()
        {
            var h = Game.Hero; if (!Harren.Inside || !h) { if (Active) End(); return; } if (!ready) { if (Harren.Crossing) return; Fill(); } if (!Active) return; if (h.Dead || BridgeToll.Now) { Hud.Note("The round is over"); End(); return; }
            float dt = Time.deltaTime; if (next > 0) time += dt; else if (Kit.Flat(h.transform.position-post.position).sqrMagnitude > 64) time += dt; Vector3 c = h.Center, l = rings[next].InverseTransformPoint(c); if (time > 240) { Hud.Note("The round is over"); End(); return; }
            // Through means through: near the plane and inside the ring. Fast flyers cross more than a metre per picture.
            if (Mathf.Abs(l.z) > Mathf.Max(1.2f, h.Velocity.magnitude*dt*1.2f) || new Vector2(l.x, l.y).magnitude > 3.6f) return;
            var w = rings[next]; w.gameObject.SetActive(false); Fx.Ring(w.position, w.forward, 3, 8, .5f, Color.white, Fx.Amber, .08f); Fx.Emit(Puff.Glow, w.position, h.Velocity.normalized, .5f, 26, 7, .2f, 1.2f, Fx.Amber); Sfx.Play("hm_bell", w.position, .4f, 1.4f+.06f*next, 40, 0); Sfx.Ui("checkpoint"); next++; for (int i = next; i < Mathf.Min(rings.Count, next+3); i++) rings[i].gameObject.SetActive(true); if (next < rings.Count) return;
            int medal = time < Gold ? 3 : time < Gold*1.35f ? 2 : time < Gold*2 ? 1 : 0; bool best = Game.Profile.Beat("hm_round", time, true); int pay = 80+medal*80; Game.Profile.Earn(pay); Hud.Gain(pay); Game.Profile.Learn(60+medal*30); Records.Set("hm_round", Mathf.Max(Records.Get("hm_round"), medal+1)); Hud.Banner(Loc.F("{0:0.0} SECONDS", time), medal == 3 ? "Gold. The last postman takes off his hat" : best ? "Your best round so far" : "The letters arrived. That is what counts"); Sfx.Ui("stinger_victory", .7f); if (medal == 3 && Game.Profile.Raise("hm_postwoman")) Hud.Loot(Loc.T("Title: Honorary Postwoman of Eichfurt"), Looks.Rarity(Rarity.Epic), true); Game.Save(); End();
        }
        void End() { next = -1; Game.Status = null; foreach (var r in rings) if (r) Destroy(r.gameObject); rings.Clear(); }
        void OnDestroy() { if (Active) Game.Status = null; }
    }

    /// <summary>A glass bead that rattles through the lanes and does not want to be caught. Whoever follows it finds the string it fell from.</summary>
    public sealed class Bead : MonoBehaviour
    {
        // Lane by lane from the well to the wall behind the church, local x and z.
        static readonly Vector2[] lane = { new Vector2(46, 324), new Vector2(39, 321), new Vector2(31, 319.5f), new Vector2(21, 321), new Vector2(12.5f, 322.5f), new Vector2(16, 332), new Vector2(18.5f, 342), new Vector2(20.5f, 352), new Vector2(21, 362), new Vector2(21.5f, 372), new Vector2(21, 384), new Vector2(12, 382), new Vector2(3, 377), new Vector2(-6, 371), new Vector2(-13, 365), new Vector2(-14.5f, 358) };
        readonly List<Vector3> way = new List<Vector3>(); Transform bead; int hop; Vector3 p; float roll, tick; bool ready; Use take; public Vector3 At => p; public bool Home => ready && hop >= way.Count-1 && (p-way[way.Count-1]).sqrMagnitude < 1;
        void Fill()
        {
            ready = true; foreach (var l in lane) { Vector3 w = Harren.Out(l.x, 12, l.y); way.Add(Kit.Ground(w, out var g, 2, 16) ? g.point+Vector3.up*.22f : new Vector3(w.x, Harren.At("well").y+.3f, w.z)); }
            var f = new Forge(); f.Skin((a, b) => { float w = a*Mathf.PI*2, u = (b-.5f)*Mathf.PI; return new Vector3(Mathf.Sin(w)*Mathf.Cos(u), Mathf.Sin(u)*.85f, Mathf.Cos(w)*Mathf.Cos(u))*.21f; }, 20, 14, inside: Vector3.zero); f.Slot = 1; var ring = new Vector3[13]; for (int k = 0; k < 13; k++) { float a = k*Mathf.PI/6; ring[k] = new Vector3(Mathf.Sin(a)*.215f, 0, Mathf.Cos(a)*.215f); } Garb.Pipe(f, ring, k => .028f, 7, 36);
            bead = Garb.Fit(f.Make("bead", transform, PilotMats.Of("hm_glassbead", "#2E7FA8", null, 1, 0, .95f, null, 0, 0, "surface", "#3FB6E8", 1.6f), Garb.Brass)); p = way[0]; take = Use.Add(way[way.Count-1]+Vector3.up*.4f, 2.2f, "Put the bead on the string", Threaded, () => Home && !Game.Profile.Flag("hm_secret_2"));
        }
        void Threaded() { Use.All.Remove(take); Fx.Explode(p, 2, Boom.Gold, false); Fx.Emit(Puff.Glow, p, Vector3.up, .8f, 50, 4, .16f, 2, new Color(.35f, .8f, 1)); bead.gameObject.SetActive(false); Harren.I.Found(2, "One bead back on the string. The others have noticed"); StartCoroutine(Later()); }
        System.Collections.IEnumerator Later() { yield return new WaitForSeconds(2.6f); Harren.I.Reward("beads"); }
        void Update()
        {
            var h = Game.Hero; if (!Harren.Inside || !h || Game.Profile.Flag("hm_secret_2") || (h.transform.position-Harren.At("well")).sqrMagnitude > 22500) return; if (!ready) Fill();
            float dt = Time.deltaTime, d = Kit.Flat(h.transform.position-p).magnitude; Vector3 to = way[hop]-p; if (hop < way.Count-1 && d < 5.5f && to.sqrMagnitude < 1) { hop++; Sfx.Play("motte_chirp", p, .3f, 2, 12); }
            if (to.magnitude > .05f) { float v = Mathf.Min(to.magnitude, dt*(d < 6 ? 8.5f : 5)); p += to.normalized*v; if (Kit.Ground(p+Vector3.up*.6f, out var g, 1, 3)) p.y = Mathf.Lerp(p.y, g.point.y+.21f, .5f); bead.rotation = Quaternion.AngleAxis(v/.21f*Mathf.Rad2Deg, Vector3.Cross(Vector3.up, to.normalized))*bead.rotation; if ((tick -= dt) < 0) { tick = .16f; Sfx.Play("step_metal", p, .22f, 2.2f, 9, 0); } }
            // Waiting, it cannot keep still: that is how one finds it.
            else if ((tick -= dt) < 0) { tick = Kit.R(1.2f, 2.4f); roll = .3f; Sfx.Play("step_metal", p, .3f, 2.4f, 12, 0); Fx.Emit(Puff.Glow, p+Vector3.up*.2f, Vector3.up, .5f, 3, .9f, .09f, .9f, new Color(.35f, .8f, 1)); }
            roll = Mathf.Max(0, roll-dt); bead.position = p+Vector3.up*Mathf.Abs(Mathf.Sin(roll*21))*.12f;
        }
    }

    /// <summary>Captain Ruprecht's bet: on foot to the top of the castle tower in two minutes. Wings do not count.</summary>
    public sealed class TowerBet : MonoBehaviour
    {
        public const float Limit = 120; float t = -1; bool ready; public bool Active => t >= 0;
        void Fill()
        {
            ready = true; Vector3 p = Harren.On("tower_top"); Use.Add(Harren.On("castle_yard")+Vector3.up, 2.6f, () => Loc.T(Game.Profile.Flag("hm_bet_won") ? "Climb the tower again" : "Take the captain's bet"), Begin, () => Harren.Inside && !Active && !BridgeToll.Now && !Conversation.Active); Mark.Add("hm_bet", "The captain's bet", "star", Harren.On("castle_yard"), new Color(1, .8f, .55f), () => Harren.Inside && !Game.Profile.Flag("hm_bet_won"));
            Harren.I.Loose(5);
        }
        public void Begin() { var h = Game.Hero; if (h.Flying) return; t = 0; Hud.Banner("THE CAPTAIN'S BET", "To the top on foot. Two minutes. No wings"); Hud.Say("Ruprecht", Loc.T("I can see you from here. I can also see wings from here."), 4); Game.Status = () => Loc.F("To the top   {0:0} s", Mathf.Max(0, Limit-t)); Sfx.Ui("ui_objective"); Mark.Add("hm_top", "The top", "star", Harren.On("tower_top")+Vector3.up*2, new Color(1, .8f, .4f), () => Active); }
        void Update()
        {
            if (!Harren.Inside || !Game.Hero) { if (Active) End(); return; } if (!ready) { if (!Harren.Crossing) Fill(); return; } if (!Active) return; var h = Game.Hero; t += Time.deltaTime;
            if (h.Flying) { Hud.Note("The captain saw wings. The bet is off"); End(); return; } if (h.Dead || t > Limit) { Hud.Note("Two minutes are over. The captain is polite about it"); End(); return; }
            Vector3 d = h.transform.position-Harren.At("tower_top"); if (!h.Grounded || Mathf.Abs(d.y) > 2.5f || Kit.Flat(d).sqrMagnitude > 49) return; bool first = Game.Profile.Raise("hm_bet_won"); if (first) { Game.Profile.Earn(300); Hud.Gain(300); Game.Profile.Learn(140); Hud.Loot(Loc.T("Title: Taller than the Captain"), Looks.Rarity(Rarity.Rare), true); } Hud.Banner(Loc.F("{0:0} SECONDS", t), first ? "Three hundred. He pays in very small coins" : "The view is still free"); Fx.Emit(Puff.Glow, h.Center, Vector3.up, 1, 40, 5, .2f, 2, Fx.Amber); Sfx.Ui("stinger_victory", .7f); Game.Profile.Beat("hm_bet", t, true); Game.Save(); End();
        }
        void End() { t = -1; Game.Status = null; Mark.All.RemoveAll(m => m.Id == "hm_top"); }
    }

    /// <summary>Loose stones in the castle rock. One good blow, and there is a room behind them.</summary>
    public sealed class LooseStones : MonoBehaviour, ITarget
    {
        float hp = 60; public int Side => 2; public bool Alive => this && hp > 0; public Vector3 Center => transform.position+Vector3.up*1.1f; public float Radius => 1.2f; public int Surface => 2; Action open;
        public static LooseStones Make(Transform root, Vector3 p, float yaw, Material rock, Action open)
        {
            var r = new System.Random(55); var f = new Forge(); for (int i = 0; i < 16; i++) f.At(new Vector3((i%4-1.5f)*.62f+(i/4%2)*.2f, .3f+.52f*(i/4), (float)r.NextDouble()*.3f), Quaternion.Euler(r.Next(-12, 13), r.Next(-20, 21), r.Next(-12, 13))).Solid(Forge.Stone(r, new Vector3(.38f, .30f, .36f), 8, .14f), .03f); var t = f.Make("loose", root, rock); t.SetPositionAndRotation(p, Quaternion.Euler(0, yaw, 0)); t.gameObject.layer = L.World; var b = t.gameObject.AddComponent<BoxCollider>(); b.center = new Vector3(0, 1.1f, .1f); b.size = new Vector3(2.7f, 2.2f, .8f); var s = t.gameObject.AddComponent<LooseStones>(); s.open = open; Combat.Targets.Add(s); return s;
        }
        public bool Take(Hit h) { if (!Alive || !h.FromHero) return false; hp -= h.Damage; Fx.Emit(Puff.Chip, h.Point, h.Normal, .6f, 5, 5, .1f, 1, new Color(.5f, .47f, .4f, 1)); if (hp > 0) return true; Combat.Targets.Remove(this); Fx.Emit(Puff.Dust, Center, Vector3.up, 1, 26, 5, 1.6f, 1.6f, new Color(.72f, .67f, .58f, .7f)); Fx.Emit(Puff.Chip, Center, Vector3.up, 1, 30, 7, .26f, 1.6f, new Color(.5f, .47f, .4f, 1)); Sfx.Play("crash", Center, .9f, .6f, 26); Cam.Quake(Center, .3f, 20); open?.Invoke(); Destroy(gameObject); return true; }
        void OnDestroy() => Combat.Targets.Remove(this);
    }

    public sealed partial class Harren
    {
        public void Loose(int n)
        {
            if (Game.Profile.Flag("hm_chest_5")) return; Vector3 p = On("secret_5"); float yaw = Yaw("secret_5"); LooseStones.Make(root, p, yaw, Rock, () => Chest(p, yaw+180, "hm_chest_5", 3, () => Found(5, "The king's emergency cheese. It has survived him")));
        }
        /// <summary>Two wolves that heard the giggling.</summary>
        public void Prowl(Vector3 near) { if (stray.Count == 0 && !Danger(near, 40)) Event(2, near, Quaternion.Euler(0, Kit.R(0, 360), 0)*Vector3.forward); }
    }
}
