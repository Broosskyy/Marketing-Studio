using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Who one fights in Harrenmark, and when: camps, packs, the night at the mill, what waits on the roads and who comes after a broken word.</summary>
    public sealed partial class Harren
    {
        /// <summary>A group that exists only while the hero is near its place.</summary>
        sealed class Band
        {
            public string Id, Anchor; public float Near = 85, Far = 170, Again = 420; public Func<bool> When = () => true; public Action<Band> Come, Won;
            public readonly List<Foe> Here = new List<Foe>(); public bool Out; public float Wait; public int Left;
            public Vector3 At => On(Anchor);
        }
        readonly List<Band> bands = new List<Band>(); int bandTurn; float bandNext, roadNext = 50; bool fallen;
        Band Hunt(string id) => bands.Find(b => b.Id == id);
        /// <summary>For tests: how many of a group are still up, -1 when it is not there.</summary>
        public int Standing(string id) { var b = Hunt(id); return b == null || !b.Out ? -1 : b.Left; }
        /// <summary>For tests: has this group shown itself?</summary>
        public IReadOnlyList<Foe> Members(string id) => Hunt(id)?.Here;

        void Muster()
        {
            HarrenAttacks.Add();
            for (int i = 0; i < 3; i++) { int n = i; string at = "camp_"+(n+1); Camp(at, n); bands.Add(new Band { Id = at, Anchor = at, Come = b => Gang(b, n), Won = b => Broken(b, n), Again = 900 }); }
            bands.Add(new Band { Id = "wolves", Anchor = "forest_glade", Come = b => RootWolf.Run(b.At, 5, f => Join(b, f)), Won = b => Quiet(b), Again = 600 });
            bands.Add(new Band { Id = "mill", Anchor = "mill", Near = 60, When = () => HarrenThread.At(Step)?.Id == "mill" && !millWon, Come = Suits, Won = b => { millWon = true; StartCoroutine(Mill()); }, Again = 0 });
        }
        void Join(Band b, Foe f)
        {
            b.Here.Add(f); b.Left++;
            f.Died += x => { if (x is Robber r && r.Mood == GuardMood.Surrender) { } else Law.Fell(x); if (--b.Left <= 0 && b.Out) { b.Wait = b.Again; b.Out = false; b.Here.Clear(); b.Won?.Invoke(b); } };
        }
        void Drop(Band b) { b.Out = false; b.Left = 0; foreach (var f in b.Here) if (f) Destroy(f.gameObject); b.Here.Clear(); }
        /// <summary>Leaving the country or falling ends every fight. The groups gather again as if nothing had happened, only a little later.</summary>
        public void Scatter() { foreach (var b in bands) if (b.Out) { Drop(b); b.Wait = 4; } foreach (var f in stray) if (f) Destroy(f.gameObject); stray.Clear(); cart = null; }

        void Foes(Hero h, float dt)
        {
            if (h.Dead) { fallen = true; return; }
            if (fallen) { fallen = false; Scatter(); }
            foreach (var b in bands) if (!b.Out && b.Wait > 0) b.Wait -= dt;
            if (Battle.I && Battle.I.Active) return;
            Toll(h);
            if ((bandNext -= dt) <= 0 && !Conversation.Active && !BridgeToll.Now)
            {
                bandNext = .25f; var b = bands[bandTurn++%bands.Count]; float d = (b.At-h.transform.position).sqrMagnitude;
                if (!b.Out && b.Wait <= 0 && d < b.Near*b.Near && b.When()) { b.Out = true; b.Left = 0; b.Come(b); if (b.Left == 0) b.Out = false; }
                else if (b.Out && d > b.Far*b.Far) { bool any = false; foreach (var f in b.Here) if (f && f.Awake && (f.transform.position-h.transform.position).sqrMagnitude < 3600) any = true; if (!any) { Drop(b); b.Wait = 6; } }
            }
            Roads(h, dt);
        }

        /// <summary>Whoever stands on the middle of the bridge when it is time for it wakes the bridge.</summary>
        void Toll(Hero h)
        {
            if (BridgeToll.Now || HarrenThread.At(Step)?.Id != "bridge") return; if (!BridgeToll.Waiting && !Cam.Directing && !Conversation.Active) BridgeToll.Loom();
            if ( Conversation.Active || Cam.Directing || h.Riding) return;
            Vector3 l = Quaternion.Inverse(Quaternion.Euler(0, Yaw("bridge_mid"), 0))*(h.transform.position-At("bridge_mid")); if (Mathf.Abs(l.x) > 3.4f || Mathf.Abs(l.z) > 10 || Mathf.Abs(l.y) > 4) return;
            Scatter(); BridgeToll.Begin(() => Report("bridge", 1));
        }

        // ---------------------------------------------------------------- camps
        void Gang(Band b, int n)
        {
            bool beaten = Game.Profile.Flag("hm_camp_"+(n+1)); Vector3 c = b.At; float yaw = Yaw(b.Anchor); var squad = new Squad(); Squad.All.Add(squad);
            Vector3 Spot(float turn, float r) { Vector3 p = c+Quaternion.Euler(0, yaw+turn, 0)*Vector3.forward*r; return Kit.Ground(p, out var g, 5, 12) ? g.point : p; }
            if (!beaten) { var boss = Robber.Make(Robber.Trade.Leader, Spot(180, 3.4f), yaw, Robber.Bosses[n]); squad.Add(boss); Join(b, boss); }
            var hands = beaten ? new[] { Robber.Trade.Club, Robber.Trade.Jar } : n == 0 ? new[] { Robber.Trade.Club, Robber.Trade.Sword, Robber.Trade.Club } : n == 1 ? new[] { Robber.Trade.Sword, Robber.Trade.Club, Robber.Trade.Jar, Robber.Trade.Club } : new[] { Robber.Trade.Sword, Robber.Trade.Jar, Robber.Trade.Sword, Robber.Trade.Club, Robber.Trade.Jar };
            for (int i = 0; i < hands.Length; i++) { float a = 40+i*(280f/hands.Length); var r = Robber.Make(hands[i], Spot(a, 4.2f+i%2*2.4f), yaw+a+180, null); squad.Add(r); Join(b, r); }
        }
        void Broken(Band b, int n)
        {
            bool first = Game.Profile.Raise("hm_camp_"+(n+1)); int pay = first ? 240+60*n : 60; Game.Profile.Earn(pay); Game.Profile.Learn(first ? 160 : 40); Hud.Gain(pay); Sfx.Ui("stinger_victory", .7f);
            Hud.Banner(first ? "THE ROAD IS FREE" : "QUIET AGAIN", first ? Robber.Bosses[n].Name : "They really should learn a trade"); Director.C.Do("hm_camp"); if (first) Chest(b.At+Quaternion.Euler(0, Yaw(b.Anchor), 0)*new Vector3(0, 0, -4.6f), Yaw(b.Anchor), "hm_loot_camp_"+(n+1), 2);
            bool all = true; for (int i = 1; i <= 3; i++) all &= Game.Profile.Flag("hm_camp_"+i); if (all && Game.Profile.Raise("hm_roads")) { Game.Profile.Earn(500); Hud.Gain(500); Hud.Loot(Loc.T("Title: Warden of the Roads"), Looks.Rarity(Rarity.Epic), true); }
        }
        void Quiet(Band b) { bool first = Game.Profile.Raise("hm_wolves"); if (!first) return; Game.Profile.Earn(260); Game.Profile.Learn(160); Hud.Gain(260); Hud.Banner("THE WOOD LETS YOU PASS", "Rootwood"); Director.C.Do("hm_wolves"); Chest(b.At+Vector3.right*3, 0, "hm_loot_wolves", 2); }

        // ---------------------------------------------------------------- the night at the mill
        bool millWon;
        void Suits(Band b)
        {
            Vector3 c = b.At; Quaternion q = Quaternion.Euler(0, Yaw("mill"), 0);
            void One(EmptySuit.Kind_ k, float x, float z) { Vector3 p = c+q*new Vector3(x, 0, z); if (Kit.Ground(p, out var g, 5, 12)) Join(b, EmptySuit.Make(k, g.point, Yaw("mill")+180)); }
            One(EmptySuit.Kind_.Sword, -3.5f, 9); One(EmptySuit.Kind_.Sword, 3.5f, 10); One(EmptySuit.Kind_.Sword, 0, 13); One(EmptySuit.Kind_.Axe, 1, 17);
            Hud.Say("Halcyon", Loc.T("Four suits of armour. I hear no heartbeat in any of them."), 3.6f);
        }
        IEnumerator Mill()
        {
            yield return new WaitForSeconds(1.8f);
            while (Conversation.Active || Game.Hero.Dead) yield return null;
            var w = Person("Wendel"); talking.Clear(); if (w && w.gameObject.activeSelf) talking.Add(w);
            Conversation.Play(HarrenTalks.Get("toll_wendel"), talking, () => { millWon = false; Report("mill", 1); });
        }

        // ---------------------------------------------------------------- a broken word
        /// <summary>A broken word is a debt. Somebody with nobody inside comes for it, alone and in the open.</summary>
        public void Collect(Hero h)
        {
            Vector3 p = h.transform.position+Kit.Flat(Cam.Forward).normalized*11; if (!Kit.Ground(p, out var g, 6, 20) || g.normal.y < .7f) { p = h.transform.position-h.transform.forward*7; if (!Kit.Ground(p, out g, 6, 20)) return; }
            Fx.Beam(g.point, g.point+Vector3.up*26, 1.4f, .8f, Color.white, Fx.Coral); Sfx.Play("thunder", g.point, .6f, .8f, 30);
            var c = EmptySuit.Make(EmptySuit.Kind_.Collector, g.point, Quaternion.LookRotation(Kit.Flat(h.transform.position-g.point)).eulerAngles.y); stray.Add(c); c.Awake = true;
            c.Died += x => { stray.Remove(x); Game.Profile.Learn(80); Director.C.Do("hm_collector"); Hud.Banner("PAID IN FULL", "You may give your word again"); if (Game.Profile.Raise("hm_debt")) { Game.Profile.Earn(120); Hud.Gain(120); } };
            Hud.Say("The Collector", Loc.T(Kit.Pick("One word. Broken. I am here for the pieces.", "You said it. You did not do it. Hold still.", "Do not worry. This is only fair.")), 3.4f);
        }

        // ---------------------------------------------------------------- on the road
        readonly List<Foe> stray = new List<Foe>(); Transform cart; Actor trader; int roadLast = -1;
        /// <summary>Small things that happen to people who walk. Never two at once, never in town, never in the middle of something else.</summary>
        void Roads(Hero h, float dt)
        {
            for (int i = stray.Count-1; i >= 0; i--) { var f = stray[i]; if (!f) stray.RemoveAt(i); else if ((f.transform.position-h.transform.position).sqrMagnitude > 150*150) { Destroy(f.gameObject); stray.RemoveAt(i); } }
            if (cart && (cart.position-h.transform.position).sqrMagnitude > 160*160) { Destroy(cart.gameObject); cart = null; if (trader) Destroy(trader.gameObject); }
            if (stray.Count > 0 || cart || kite || Conversation.Active || Cam.Directing || BridgeToll.Now || Danger(h.transform.position, 40) || Step == 0) return;
            if ((roadNext -= dt) > 0) return; roadNext = 3;
            if (!Road(h.transform.position, out var p, out var way) || h.Flying) return;
            int n; do n = UnityEngine.Random.Range(0, 4); while (n == roadLast); roadLast = n; roadNext = Kit.R(80, 150); Event(n, p, way);
        }
        /// <summary>A place on the road ahead that one cannot see yet or only from far.</summary>
        bool Road(Vector3 from, out Vector3 p, out Vector3 way)
        {
            p = way = default; if (Place(from) == Loc.T("Eichfurt")) return false;
            foreach (var r in World.Paths("hm_road")) { if (r.name.StartsWith("hm_road_street")) continue; float s = World.Nearest(r, from); if ((World.Along(r, s, out var d)-from).sqrMagnitude > 90) continue; float at = s+(Vector3.Dot(d, Cam.Forward) > 0 ? 42 : -42); if (at < 8 || at > r.Length-8) continue; p = World.Along(r, at, out way); if (Kit.Ground(p, out var g, 5, 12)) p = g.point; return (p-On("market")).sqrMagnitude > 90*90; }
            return false;
        }
        /// <summary>Public for the test pictures.</summary>
        public void Event(int n, Vector3 p, Vector3 way)
        {
            float yaw = Quaternion.LookRotation(Kit.Flat(way)).eulerAngles.y; Quaternion q = Quaternion.Euler(0, yaw, 0); Vector3 G(float x, float z) { Vector3 a = p+q*new Vector3(x, 0, z); return Kit.Ground(a, out var g, 5, 12) ? g.point : a; }
            switch (n)
            {
                case 0: Held(p, yaw, G); break;
                case 1: { var s = EmptySuit.Make(EmptySuit.Kind_.Sword, G(0, 0), yaw+180); stray.Add(s); s.Died += Law.Fell; s.Died += x => { Game.Profile.Earn(40); Hud.Gain(40); }; if (Kit.Chance(.5f)) { var a = EmptySuit.Make(EmptySuit.Kind_.Axe, G(1.8f, 5), yaw+180); stray.Add(a); a.Died += Law.Fell; } break; }
                case 2: RootWolf.Run(G(6, 0), 3, f => { stray.Add(f); f.Died += Law.Fell; }); break;
                default: Letter(G(0, 0)); break;
            }
        }
        /// <summary>A cart that does not go on, a trader who would like to, and people who disagree.</summary>
        void Held(Vector3 p, float yaw, Func<float, float, Vector3> G)
        {
            cart = Cart(G(0, 0), yaw+8); trader = Actor.Make("Hannes", G(-1.9f, .4f), yaw+90, transform); if (trader) trader.Pose = "surrender"; var squad = new Squad(); Squad.All.Add(squad); int left = 0;
            foreach (var (t, x, z) in new[] { (Robber.Trade.Club, 2.4f, 2f), (Robber.Trade.Sword, -.6f, 3.6f), (Robber.Trade.Jar, 4f, 5f) })
            {
                var r = Robber.Make(t, G(x, z), yaw+200); squad.Add(r); stray.Add(r); left++;
                r.Died += f => { if (((Robber)f).Mood != GuardMood.Surrender) Law.Fell(f); if (--left > 0 || !cart) return; if (trader) { trader.Pose = "idle"; trader.Act("cheer", 3); } Hud.Say("Hannes", Loc.T(Kit.Pick("You are an angel! A loud one! Take this, and a cheese!", "They wanted the cheese. Nobody gets the cheese. You get some cheese.")), 4); Game.Profile.Earn(130); Game.Profile.Learn(70); Hud.Gain(130); Pickup.Drop("heart", 40, G(-1, 1.6f)+Vector3.up); Director.C.Do("hm_cart"); };
            }
        }
        Transform Cart(Vector3 p, float yaw)
        {
            var wood = PilotMats.Of("hm_wood", "#6A4A30", "wood", .6f, 0, .22f, "#94704B", .5f); var f = new Forge();
            f.At(new Vector3(0, .82f, 0)).Solid(Forge.Block(new Vector3(.75f, .05f, 1.25f)), .015f); foreach (int s in new[] { -1, 1 }) { f.At(new Vector3(.76f*s, 1.08f, 0), Quaternion.Euler(0, 0, -8*s)).Solid(Forge.Block(new Vector3(.03f, .24f, 1.25f)), .012f); f.At(new Vector3(.34f*s, .72f, 2.05f), Quaternion.Euler(7, 0, 0)).Solid(Forge.Block(new Vector3(.04f, .04f, .95f)), .012f); }
            f.At(new Vector3(0, 1.06f, -1.24f)).Solid(Forge.Block(new Vector3(.74f, .22f, .03f)), .012f);
            foreach (int s in new[] { -1, 1 }) { var turn = Quaternion.Euler(0, 0, 90); f.At(new Vector3(.93f*s, .62f, -.1f), turn).Turn(b => { float a = b*Mathf.PI*2; return new Vector2(.57f+.05f*Mathf.Cos(a), .045f*Mathf.Sin(a)); }, 26, 8); f.At(new Vector3(.93f*s, .62f, -.1f), turn).Solid(Forge.Column(10, .10f, .10f, -.09f, .09f), .01f); for (int i = 0; i < 8; i++) f.At(new Vector3(.93f*s, .62f, -.1f), Quaternion.Euler(i*45, 0, 0)).Solid(Forge.Block(new Vector3(.022f, .56f, .032f)), .006f); }
            // Three round cheeses, a sack and a barrel: worth a robbery.
            f.Slot = 1; for (int i = 0; i < 3; i++) f.At(new Vector3(-.36f+.05f*i, .95f+.17f*i, -.5f), Quaternion.Euler(0, 40*i, 0)).Solid(Forge.Column(16, .27f, .27f, -.08f, .08f), .03f); f.Slot = 2; f.At(new Vector3(.3f, 1.10f, .45f)).Skin((a, b) => { float w = a*Mathf.PI*2, k = Mathf.Sin(Mathf.PI*Mathf.Clamp01(b*.9f+.1f)); return new Vector3(Mathf.Sin(w)*.25f*k, -.25f+.6f*b, Mathf.Cos(w)*.22f*k); }, 14, 10); f.Slot = 0; f.At(new Vector3(.34f, 1.2f, -.45f)).Turn(b => new Vector2(.24f+.05f*Mathf.Sin(b*Mathf.PI), -.34f+.68f*b), 16, 8); f.At(new Vector3(.34f, 1.53f, -.45f)).Solid(Forge.Column(16, .235f, .235f, -.015f, .015f), .005f);
            var c = Garb.Fit(f.Make("cart", transform, wood, PilotMats.Of("hm_cheese", "#D9A441", null, 1, 0, .35f), Garb.Cloth(7))); c.SetPositionAndRotation(p, Quaternion.Euler(0, yaw, 0)); var box = c.gameObject.AddComponent<BoxCollider>(); box.center = new Vector3(0, .8f, 0); box.size = new Vector3(1.9f, 1.4f, 2.6f); return c;
        }

        // ---------------------------------------------------------------- a letter that got away
        Transform kite; Vector3 kiteV; float kiteT;
        /// <summary>A letter the wind has taken. It flees at the pace of somebody who runs, and lets a courier who flies or jumps have it.</summary>
        void Letter(Vector3 p)
        {
            var f = new Forge(); f.Solid(Forge.Block(new Vector3(.16f, .005f, .11f)), .002f); f.Slot = 1; f.At(new Vector3(0, .007f, 0)).Turn(b => new Vector2(.026f*(1-b*.9f), .006f*b), 14, 3); kite = Garb.Fit(f.Make("lost_letter", transform, PilotMats.Of("hm_paper", "#E6D8B8", null, 1, 0, .1f), PilotMats.Of("hm_wax", "#8E1F1C", null, 1, 0, .55f)));
            kite.position = p+Vector3.up*1.6f; kite.localScale = Vector3.one*1.6f; kiteT = 0; kiteV = Vector3.zero; Hud.Say("Halcyon", Loc.T("A letter without a courier! It is getting away!"), 3); var m = Mark.Add("hm_letter", "Lost letter", "letter", p, new Color(1, .86f, .55f), () => kite); m.T = kite;
        }
        void Fluttering(Hero h, float dt)
        {
            if (!kite) return; kiteT += dt; Vector3 d = kite.position-h.Center; float far = d.magnitude; float ground = Kit.Ground(kite.position, out var g, 4, 30) ? g.point.y : h.transform.position.y;
            Vector3 want = (far < 13 ? Kit.Flat(d).normalized*(kiteT < 25 ? 8.5f : 5) : Vector3.zero)+Quaternion.Euler(0, 90, 0)*Kit.Flat(d).normalized*Mathf.Sin(kiteT*1.3f)*4; want.y = (ground+1.7f+1.1f*Mathf.Sin(kiteT*1.9f)-kite.position.y)*2.4f; kiteV = Kit.Damp(kiteV, want, 2.4f, dt); kite.position += kiteV*dt; kite.rotation = Quaternion.Euler(28*Mathf.Sin(kiteT*3.1f), kiteT*70, 34*Mathf.Sin(kiteT*2.3f)); if (Kit.Chance(dt*8)) Fx.Emit(Puff.Glow, kite.position, Vector3.up, 1, 1, .4f, .08f, 1, Fx.Amber);
            if (far < 1.5f) { Fx.Emit(Puff.Glow, kite.position, Vector3.up, 1, 24, 3, .14f, 1, Fx.Amber); Sfx.Ui("pickup_rare"); int n = Records.Get("hm_letters")+1; Records.Set("hm_letters", n); int pay = 60+20*Mathf.Min(n, 5); Game.Profile.Earn(pay); Game.Profile.Learn(40); Hud.Gain(pay); Hud.Note(Loc.F("Caught! Letter {0} for Edda", n)); if (n == 3 && Game.Profile.Raise("hm_post")) Hud.Loot(Loc.T("Title: Honorary Postwoman of Eichfurt"), Looks.Rarity(Rarity.Rare), true); Lost(); }
            else if (far > 140 || kiteT > 90) Lost();
        }
        void Lost() { if (kite) Destroy(kite.gameObject); kite = null; Mark.All.RemoveAll(m => m.Id == "hm_letter"); }
    }
}
