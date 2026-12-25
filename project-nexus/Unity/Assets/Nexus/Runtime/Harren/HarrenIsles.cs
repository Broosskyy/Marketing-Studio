using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// The three islands in the air. On each hangs a wind chime as tall as a door. Whoever makes all three sound before the first one falls silent
    /// has flown like the wind and is told so. On the lowest one, which can be reached on foot, a table is laid for two.
    /// </summary>
    public sealed class Isles : MonoBehaviour
    {
        const float Limit = 16, Reach = 6.5f;
        readonly Transform[] chimes = new Transform[3]; readonly float[] ring = new float[3]; readonly bool[] sung = new bool[3]; float t = -1; bool ready; int count; Transform[][] pipes;
        public bool Active => t >= 0; public int Count => count; public bool Sung(int i) => sung[i]; public Vector3 Chime(int i) => chimes[i] ? chimes[i].position+Vector3.up*2.6f : Vector3.zero; public static bool There => Harren.Has("isle_1") && Harren.Has("isle_2") && Harren.Has("isle_3");

        void Fill()
        {
            ready = true; if (!There) return; pipes = new Transform[3][]; var f = new Forge();
            for (int i = 0; i < 3; i++)
            {
                string a = "isle_"+(i+1); Vector3 p = Harren.On(a)+Quaternion.Euler(0, Harren.Yaw(a), 0)*new Vector3(2.6f, 0, 1.8f); if (Kit.Ground(p, out var g, 3, 5)) p = g.point;
                f.Clear(); foreach (int s in new[] { -1, 1 }) Garb.Pipe(f, new[] { new Vector3(1.5f*s, -.2f, 0), new Vector3(1.42f*s, 2.2f, 0), new Vector3(1.1f*s, 4.1f, 0), new Vector3(0, 4.7f, 0) }, k => .10f-.03f*k, 8, 14); var post = chimes[i] = Garb.Fit(f.Make("chime", transform, PilotMats.Of("hm_wood", "#6A4A30", "wood", .6f, 0, .22f, "#94704B", .5f))); f.Clear(); post.SetPositionAndRotation(p, Quaternion.Euler(0, Harren.Yaw(a)+30, 0)); pipes[i] = new Transform[5];
                for (int k = 0; k < 5; k++) { float l = .75f+.22f*k; f.Solid(Forge.Column(12, .062f, .062f, -l-.35f, -.35f), .008f); f.Slot = 1; f.At(new Vector3(0, -.35f-l, 0)).Solid(Forge.Column(12, .066f, .066f, -.03f, .03f), .006f); f.M = Matrix4x4.identity; f.Slot = 0; Garb.Pipe(f, new[] { Vector3.zero, new Vector3(0, -.36f, 0) }, q => .01f, 5, 2); var c = pipes[i][k] = Garb.Fit(f.Make("pipe", post, Garb.Brass, BridgeToll.Glow)); f.Clear(); c.localPosition = new Vector3(-.72f+.36f*k, 4.25f+.18f*(2-Mathf.Abs(k-2)), 0); }
                int n = i; Use.Add(p+Vector3.up*1.6f, 3, "Strike the wind chime", () => Sing(n), () => Harren.Inside && !sung[n]); Mark.Add("hm_isle_"+n, "Wind chime", "star", p+Vector3.up*3, new Color(.6f, .95f, 1), () => Harren.Inside && (Active && !sung[n] || Harren.Known(a)));
            }
            Table();
        }
        void Table()
        {
            var f = new Forge(); Vector3 p = Harren.On("isle_1")+Quaternion.Euler(0, Harren.Yaw("isle_1"), 0)*new Vector3(-2.4f, 0, .6f); if (Kit.Ground(p, out var g, 3, 5)) p = g.point; f.At(new Vector3(0, .74f, 0)).Solid(Forge.Column(14, .56f, .56f, -.03f, .03f), .012f); f.At(new Vector3(0, .36f, 0)).Solid(Forge.Column(10, .09f, .06f, -.36f, .36f), .02f); foreach (int s in new[] { -1, 1 }) f.At(new Vector3(.95f*s, .23f, 0)).Solid(Forge.Column(10, .24f, .20f, -.23f, .23f), .02f);
            f.Slot = 1; foreach (int s in new[] { -1, 1 }) f.At(new Vector3(.27f*s, .79f, .1f)).Turn(b => new Vector2(.035f+.018f*b, .09f*b), 14, 6); f.At(new Vector3(0, .77f, -.16f)).Turn(b => new Vector2(Mathf.Lerp(.05f, .09f, Mathf.Sin(b*Mathf.PI)), .22f*b), 16, 10); f.Slot = 2; f.At(new Vector3(.02f, .772f, .30f), Quaternion.Euler(0, 14, 0)).Solid(Forge.Block(new Vector3(.11f, .003f, .075f)), .001f);
            var t = Garb.Fit(f.Make("table", transform, PilotMats.Of("hm_wood", "#6A4A30", "wood", .6f, 0, .22f, "#94704B", .5f), Garb.Brass, PilotMats.Of("hm_paper", "#E6D8B8", null, 1, 0, .1f))); t.SetPositionAndRotation(p, Quaternion.Euler(0, Harren.Yaw("isle_1")+20, 0)); var c = t.gameObject.AddComponent<BoxCollider>(); c.center = Vector3.up*.4f; c.size = new Vector3(1.1f, .8f, 1.1f);
            seat = p; Use.Add(p+Vector3.up, 2.9f, "Look at the table", () => { Harren.I.Found(7, "A table for two, and one cup is still warm"); Hud.Say("Halcyon", Loc.T("The note says: \"I waited until the tea was ready. I will wait again tomorrow.\" It is dated tomorrow."), 7); }, () => Harren.Inside);
        }
        public void Sing(int i)
        {
            if (sung[i]) return; sung[i] = true; count++; ring[i] = 4; Vector3 p = Chime(i); for (int k = 0; k < 3; k++) Sfx.Play("hm_bell", p, .5f, 2f+.5f*k+.25f*i, 60, 0); Fx.Ring(p, Vector3.up, 1, 18, 1.4f, Fx.White, Fx.Teal, .05f); Fx.Emit(Puff.Glow, p, Vector3.up, .8f, 40, 5, .2f, 2.4f, Fx.Teal);
            if (count == 1) { t = 0; Hud.Banner("THE THREE WINDS", "Ring all three chimes before the first one falls silent"); Game.Status = () => Loc.F("Chimes {0}/3   {1:0.0} s", count, Mathf.Max(0, Limit-t)); }
            for (int k = 0; k < 3; k++) if (!sung[k]) Fx.Beam(p+Vector3.up*3, Chime(k), .10f, 2.4f, Fx.Teal*.4f, Fx.Teal*.08f); if (count < 3) return;
            bool first = Game.Profile.Raise("hm_winds"), best = Game.Profile.Beat("hm_winds", t, true); int pay = first ? 400 : 90; Game.Profile.Earn(pay); Hud.Gain(pay); Game.Profile.Learn(first ? 180 : 40); Hud.Banner(Loc.F("{0:0.0} SECONDS", t), first ? "The three winds know your name now" : best ? "Your best flight so far" : "The winds enjoyed it"); Sfx.Ui("stinger_victory", .7f); if (first) { Hud.Loot(Loc.T("Title: Friend of the Three Winds"), Looks.Rarity(Rarity.Epic), true); Harren.I.Chest(Harren.On("isle_"+(i+1)), Harren.Yaw("isle_"+(i+1)), "hm_chest_winds", 3); } Game.Save(); End();
        }
        Vector3 seat; float steam;
        void Update()
        {
            var h = Game.Hero; if (!Harren.Inside || !h) { if (Active) End(); return; } if (!ready) { if (!Harren.Crossing) Fill(); return; } if (!chimes[0]) return; float dt = Time.deltaTime;
            // One cup is still warm: the steam can be seen from the chime.
            if ((steam -= dt) < 0 && (h.Center-seat).sqrMagnitude < 2500) { steam = .16f; Fx.Emit(Puff.Smoke, seat+Vector3.up*.95f, Vector3.up, .1f, 1, .35f, .16f, 2.2f, new Color(1, .96f, .88f, .5f)); }
            for (int i = 0; i < 3; i++)
            {
                float d = (h.Center-Chime(i)).sqrMagnitude; if (d > 40000 && ring[i] <= 0) continue;
                // A fast pass is enough, one does not have to land.
                if (!sung[i] && d < Reach*Reach && h.Velocity.sqrMagnitude > 60) Sing(i); ring[i] = Mathf.Max(0, ring[i]-dt); if (d > 14400) continue; for (int k = 0; k < 5; k++) pipes[i][k].localRotation = Quaternion.Euler((1.6f+ring[i]*5)*Mathf.Sin(Time.time*(2.1f+.3f*k)+k*1.3f), 0, (1+ring[i]*3)*Mathf.Sin(Time.time*(1.7f+.2f*k)+k));
            }
            if (!Active) return; t += dt; if (t < Limit && !h.Dead) return; Hud.Note("The first chime has fallen silent. Once more?"); End();
        }
        void End() { t = -1; count = 0; for (int i = 0; i < 3; i++) sung[i] = false; Game.Status = null; quiet = 3; }
        float quiet; void LateUpdate() { if (quiet > 0) { quiet -= Time.deltaTime; if (quiet > 0) for (int i = 0; i < 3; i++) sung[i] = true; else for (int i = 0; i < 3; i++) sung[i] = false; } }
        void OnDestroy() { if (Active) Game.Status = null; }
    }

    /// <summary>What Harrenmark leaves in Meridian: a stall, a cart and somebody who can sell stones to a mountain; and a sign of the word one has given the bridge.</summary>
    public sealed class HarrenPlaza : MonoBehaviour
    {
        Transform home; Actor trader; float next;
        public bool Standing => home; public static readonly Vector3 At = new Vector3(13, .12f, 70);
        void Update()
        {
            if ((next -= Time.deltaTime) > 0) return; next = 1; bool on = Prototypes.On && !Harren.Inside && Harren.Done("home") && World.I && Story.I; if (on && !home) Build(); if (home && home.gameObject.activeSelf != on) home.gameObject.SetActive(on);
        }
        void Build()
        {
            home = new GameObject("harren_plaza").transform; home.SetParent(World.I.City, false); Vector3 G(float x, float z) { Vector3 p = At+new Vector3(x, 0, z); return Kit.Ground(p+Vector3.up*2, out var g, 1, 6) ? g.point : p; }
            Kit.Spawn("harren/stall_1", G(0, 0), Quaternion.Euler(0, 200, 0), home); Kit.Spawn("harren/stall_3", G(5.2f, 1.6f), Quaternion.Euler(0, 215, 0), home); Kit.Spawn("harren/cart_1", G(9.5f, -3), Quaternion.Euler(0, 120, 0), home); Kit.Spawn("harren/sacks", G(-2.6f, 1.2f), Quaternion.Euler(0, 40, 0), home); Kit.Spawn("harren/goods", G(2.7f, 2.2f), Quaternion.Euler(0, 160, 0), home);
            string word = Director.C.Choice("hm_word"); var f = new Forge();
            foreach (int s in new[] { -1, 1 })
            {
                Garb.Pipe(f, new[] { Vector3.zero, new Vector3(0, 2.6f, 0), new Vector3(0, 5.4f, 0) }, k => .06f-.02f*k, 8, 6); f.Slot = 1; f.At(new Vector3(0, 5.5f, 0)).Skin(Harren.Round(.11f), 12, 8, inside: Vector3.zero); f.M = Matrix4x4.identity; f.Slot = 2; for (int back = 0; back < 2; back++) f.Skin((a, b) => new Vector3(.05f+1.15f*a, 5.2f-2.6f*b*(1-.22f*Mathf.Abs(a-.5f)*2), .09f*Mathf.Sin(a*6+b*3)-.004f*0), 16, 12, null, back == 1);
                var t = Garb.Fit(f.Make("banner", home, PilotMats.Of("hm_wood", "#6A4A30", "wood", .6f, 0, .22f, "#94704B", .5f), Garb.Brass, Garb.Cloth(s < 0 ? 0 : 5))); f.Clear(); t.position = new Vector3(8*s, .12f, 80); if (Kit.Ground(t.position+Vector3.up*2, out var g, 1, 6)) t.position = g.point;
            }
            if (word == "mine") { Vector3 p = G(-5, 3); Garb.Pipe(f, new[] { Vector3.zero, new Vector3(0, 1.6f, 0) }, k => .05f, 8, 3); f.At(new Vector3(0, 1.62f, 0)).Solid(Forge.Column(6, .19f, .16f, -.03f, .03f), .01f); f.At(new Vector3(0, 2.08f, 0)).Solid(Forge.Column(6, .22f, .03f, 0, .17f), .01f); f.Slot = 1; f.At(new Vector3(0, 1.86f, 0)).Solid(Forge.Column(6, .13f, .15f, -.2f, .2f), .02f); var l = Garb.Fit(f.Make("lantern", home, Garb.Iron, BridgeToll.Glow)); f.Clear(); l.position = p; Use.Add(Vector3.up*1.4f, 2.2f, "Look at the lantern", () => Hud.Say("Halcyon", Loc.T("One light, every night, for one courier. You did say it, Juno. Every time."), 5), () => home && home.gameObject.activeSelf, l); }
            else { Vector3 p = G(-5, 3); f.At(new Vector3(0, .84f, 0)).Solid(Forge.Block(new Vector3(.8f, .04f, .4f)), .012f); foreach (int x in new[] { -1, 1 }) f.At(new Vector3(.68f*x, .42f, 0)).Solid(Forge.Block(new Vector3(.05f, .42f, .34f)), .012f); f.Slot = 1; var r = new System.Random(8); bool many = word == "letters"; int n = many ? 44 : 9; for (int i = 0; i < n; i++) f.At(new Vector3(-.6f+.3f*(i%5), .885f+.012f*(i/5), -.1f+.14f*(i%2)), Quaternion.Euler(0, r.Next(-14, 15), 0)).Solid(Forge.Block(new Vector3(.11f, .005f, .07f)), .001f); var d = Garb.Fit(f.Make("letters", home, PilotMats.Of("hm_wood", "#6A4A30", "wood", .6f, 0, .22f, "#94704B", .5f), PilotMats.Of("hm_paper", "#E6D8B8", null, 1, 0, .1f))); f.Clear(); d.position = p; Use.Add(Vector3.up, 2.2f, "Look at the letters", () => Hud.Say("Halcyon", Loc.T(many ? "A hundred and twelve, sorted by street. Four of them are only drawings of cows. I will deliver them with care." : "Nine letters. Nobody had to write them. That is why they are nice."), 6), () => home && home.gameObject.activeSelf, d); }
            trader = Actor.Make("Gerlind", G(.6f, -1.7f), 200, home); int said = 0; string[] lines = { "Fresh from the other side! Honey that has never seen an elevator!", "This stone? From Harrenmark. Genuine. It lay on the ground there.", "A gentleman paid me with a tiny picture of money. I gave him a tiny picture of bread.", "You are the one with the bridge! For you the honey costs the same, but I smile." }; if (trader) Use.Add(Vector3.up, 2.4f, () => Loc.F("Talk to {0}", "Gerlind"), () => { Hud.Say("Gerlind", Loc.T(lines[said++%lines.Length]), 5); trader.Act("wave", 2); if (Game.Profile.Raise("hm_honey")) { Pickup.Drop("heart", 40, trader.transform.position+trader.transform.forward+Vector3.up); Hud.Loot(Loc.T("A jar of honey"), Looks.Rarity(Rarity.Uncommon), true); } }, () => home && home.gameObject.activeSelf && !Conversation.Active, trader.transform);
        }
        void OnDestroy() { if (home) Destroy(home.gameObject); }
    }
}
