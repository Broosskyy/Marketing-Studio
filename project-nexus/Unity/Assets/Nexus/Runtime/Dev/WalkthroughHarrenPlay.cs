using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Nexus
{
    /// <summary>Harrenmark, second part: people, main thread, boss. The bot walks, talks and fights with the real controls and gives itself nothing.</summary>
    public sealed partial class Walkthrough
    {
        /// <summary>Everybody with a name from the front, some of those without, and the armour with nobody inside.</summary>
        IEnumerator HarrenFolkPart()
        {
            var h = Game.Hero; Game.Profile.Raise("hm_gate"); Game.Profile.Raise("hm_seen"); Harren.I.Direct("post_station"); yield return Until(() => Harren.Inside && !Harren.Crossing, 40); Look.Drift = false; Look.Hour = 11; Look.Refresh(); yield return Wait(4);
            foreach (var p in HarrenFolk.All)
            {
                var s = HarrenFolk.At(p, Look.Hour); h.Teleport(Harren.On(s.Anchor)+new Vector3(9, .2f, 0), 0); yield return Wait(1.6f);
                var a = Harren.Person(p.Id); Check(p.Id+" is where the day says", a && a.gameObject.activeSelf && (a.transform.position-Harren.At(s.Anchor)).magnitude < 14); if (!a) continue;
                Vector3 f = a.transform.forward, c = a.transform.position, side = Vector3.Cross(Vector3.up, f); float k = p.Height < .9f ? .72f : 1;
                Cam.Direct(null, new Cam.Shot { A = c+f*3.1f*k+side*.9f+Vector3.up*1.25f*k, B = c+f*3.1f*k+side*.9f+Vector3.up*1.25f*k, LookA = c+Vector3.up*.95f*k, LookB = c+Vector3.up*.95f*k, Time = 20, FovA = 40, FovB = 40 });
                yield return Wait(.5f); yield return Shot("folk_"+p.Id); Cam.Skip(); yield return null;
            }
            // a row of villagers and armour on the open field
            if (Harren.Has("line_field")) { h.Teleport(Harren.On("line_field")+Vector3.up*.2f, 0); yield return Wait(1.5f); }
            var row = new GameObject("row").transform; Vector3 o = h.transform.position+new Vector3(0, 0, 9); var names = new List<Rig>();
            for (int i = 0; i < 11; i++) { var m = Harren.Sample(i, row); Vector3 q = o+new Vector3((i-5)*1.05f, 2, 0); if (Kit.Ground(q, out var g, 3, 20)) q = g.point; m.transform.SetPositionAndRotation(q, Quaternion.Euler(0, 180, 0)); var r = Rig.On(m); r.Play("idle", 0); names.Add(r); }
            for (int turn = 0; turn < 2; turn++)
            {
                Cam.Direct(null, new Cam.Shot { A = o+new Vector3(0, 1.5f, -8.5f), B = o+new Vector3(0, 1.5f, -8.5f), LookA = o+Vector3.up*.95f, LookB = o+Vector3.up*.95f, Time = 20, FovA = 42, FovB = 42 });
                for (float t = 0; t < 1.2f; t += Time.deltaTime) { foreach (var r in names) { if (turn == 1) r.Move(1.4f); r.Tick(Time.deltaTime); } yield return null; }
                yield return Shot(turn == 0 ? "row_front" : "row_walk"); Cam.Skip(); yield return null; foreach (var r in names) r.transform.rotation = Quaternion.Euler(0, turn == 0 ? 40 : 180, 0);
            }
            Destroy(row.gameObject); Look.Drift = true;
        }

        /// <summary>From where the hero stands to a place, on the roads of the country, by the shortest chain of them.</summary>
        IEnumerator Roadwise(Vector3 goal, float max)
        {
            var h = Game.Hero; float began = Time.realtimeSinceStartup; var roads = World.Paths("hm_road").ToList(); var points = new List<Vector3>(); var link = new List<List<(int, float)>>();
            int Node(Vector3 p) { for (int i = 0; i < points.Count; i++) if (Kit.Flat(points[i]-p).sqrMagnitude < 20) return i; points.Add(p); link.Add(new List<(int, float)>()); return points.Count-1; }
            foreach (var r in roads) { int last = -1; for (float s = 0; ; s += 6) { bool end = s >= r.Length; int n = Node(World.Along(r, Mathf.Min(s, r.Length-.02f), out _)); if (last >= 0 && n != last) { float d = (points[n]-points[last]).magnitude; link[n].Add((last, d)); link[last].Add((n, d)); } last = n; if (end) break; } }
            for (int i = 0; i < points.Count; i++) for (int k = i+1; k < points.Count; k++) if (Kit.Flat(points[i]-points[k]).sqrMagnitude < 64) { link[i].Add((k, 9)); link[k].Add((i, 9)); }
            int Near(Vector3 p) { int b = 0; for (int i = 1; i < points.Count; i++) if (Kit.Flat(points[i]-p).sqrMagnitude < Kit.Flat(points[b]-p).sqrMagnitude) b = i; return b; }
            int from = Near(h.transform.position), to = Near(goal); var far = Enumerable.Repeat(9e9f, points.Count).ToArray(); var next = new int[points.Count]; var open = new List<int> { to }; far[to] = 0;
            while (open.Count > 0) { int u = open.OrderBy(i => far[i]).First(); open.Remove(u); foreach (var (v, d) in link[u]) if (far[u]+d < far[v]) { far[v] = far[u]+d; next[v] = u; if (!open.Contains(v)) open.Add(v); } }
            for (int u = from; u != to && far[u] < 1e8f && Time.realtimeSinceStartup-began < max; u = next[u]) yield return WalkTo(points[u], 4, 14);
            yield return WalkTo(goal, 3, Mathf.Max(6, max-(Time.realtimeSinceStartup-began)));
        }

        /// <summary>Every new enemy: standing, warning, striking, falling apart. The bot fights with the real controls.</summary>
        IEnumerator HarrenFoes()
        {
            var h = Game.Hero; Game.Profile.Raise("hm_gate"); Game.Profile.Raise("hm_seen"); Harren.I.Direct("post_station"); yield return Until(() => Harren.Inside && !Harren.Crossing, 40); Look.Drift = false; Look.Hour = 15.5f; Look.Refresh();
            h.Teleport(Harren.On("field"), Harren.Yaw("field")); yield return Wait(3); Vector3 o = h.transform.position, f = h.transform.forward; Vector3 G(float x, float z) { Vector3 p = o+h.transform.right*x+f*z; return Kit.Ground(p, out var g, 6, 20) ? g.point : p; }
            float yaw = h.transform.eulerAngles.y+180;
            IEnumerator Portrait(string name, Vector3 at, float far, float high) { Vector3 side = Vector3.Cross(Vector3.up, f); Vector3 a = at-f*far+side*far*.35f+Vector3.up*high; Cam.Direct(null, new Cam.Shot { A = a, B = a, LookA = at+Vector3.up*high*.72f, LookB = at+Vector3.up*high*.72f, Time = 20, FovA = 42, FovB = 42 }); yield return Wait(.5f); yield return Shot(name); Cam.Skip(); yield return null; }
            void Clear() { foreach (var x in Foe.All.ToArray()) if (x) Destroy(x.gameObject); }
            // the suits
            Clear(); var suits = new[] { EmptySuit.Make(EmptySuit.Kind_.Sword, G(-1.6f, 7), yaw), EmptySuit.Make(EmptySuit.Kind_.Axe, G(0, 7.5f), yaw), EmptySuit.Make(EmptySuit.Kind_.Collector, G(1.8f, 7), yaw) }; yield return Wait(.6f); yield return Portrait("suits", G(0, 7), 5.2f, 1.5f);
            Clear(); yield return null; h.Teleport(o, yaw-180); Cam.Face(f); h.Invulnerable = 99; var one = EmptySuit.Make(EmptySuit.Kind_.Sword, G(0, 5), yaw); yield return Until(() => Telegraph.Live.Count > 0, 9); yield return Wait(.3f); yield return Shot("suit_warns"); yield return Wait(.25f); yield return Shot("suit_strikes");
            float began = Time.realtimeSinceStartup; h.Invulnerable = 0; yield return Fight(() => !one || one.Apart, 40); yield return Wait(.45f); yield return Shot("suit_apart"); Check("an empty suit falls apart when it is beaten", one && one.Apart); yield return Wait(1.5f); yield return Shot("suit_pieces"); yield return Until(() => !one || !one.Apart, 5); yield return Shot("suit_joined"); Check("and puts itself together once", one && one.Alive && one.Risen);
            yield return Fight(() => !one || !one.Alive, 40); Check($"it can be beaten for good ({Time.realtimeSinceStartup-began:0} s)", !one || !one.Alive);
            Clear(); yield return Wait(.5f); var axe = EmptySuit.Make(EmptySuit.Kind_.Axe, G(0, 5), yaw); h.Invulnerable = 30; yield return Until(() => Telegraph.Live.Count > 0, 9); yield return Wait(.75f); yield return Shot("axe_strikes"); h.Invulnerable = 0; Clear();
            // a camp
            h.Heal(9999); var camp = Harren.On("camp_1"); h.Teleport(camp+Quaternion.Euler(0, Harren.Yaw("camp_1"), 0)*Vector3.forward*24, Harren.Yaw("camp_1")+180); yield return Wait(2.6f); yield return Shot("camp_far"); Check("the camp is there", Harren.I.Standing("camp_1") == 4);
            Vector3 cam = camp+Quaternion.Euler(0, Harren.Yaw("camp_1")+24, 0)*Vector3.forward*11+Vector3.up*3.2f; Cam.Direct(null, new Cam.Shot { A = cam, B = cam, LookA = camp+Vector3.up*.8f, LookB = camp+Vector3.up*.8f, Time = 20, FovA = 50, FovB = 50 }); yield return Wait(.6f); yield return Shot("camp"); Cam.Skip(); yield return null;
            began = Time.realtimeSinceStartup; StartCoroutine(Later("camp_fight", 7)); yield return Fight(() => Game.Profile.Flag("hm_camp_1"), 90); Check($"the camp can be broken up ({Time.realtimeSinceStartup-began:0} s)", Game.Profile.Flag("hm_camp_1")); yield return Wait(1); yield return Shot("camp_won");
            // the pack
            h.Heal(9999); h.Teleport(Harren.On("forest_glade")+new Vector3(0, .2f, -20), 0); yield return Wait(2); var pack = Harren.I.Members("wolves"); Check("the pack is there", pack != null && pack.Count == 5); if (pack != null && pack.Count > 1 && pack[0]) { Vector3 at = pack[0].transform.position; f = pack[0].transform.forward*-1; yield return Portrait("wolf_old", at, 4.2f, 1.6f); }
            began = Time.realtimeSinceStartup; h.Invulnerable = 60; yield return Wait(3); yield return Shot("wolves"); yield return Until(() => Telegraph.Live.Any(s => s.Def.Id == "wolf.root"), 14); yield return Wait(.6f); yield return Shot("wolf_root"); yield return Wait(.5f); yield return Shot("wolf_erupts"); h.Invulnerable = 0;
            yield return Fight(() => Game.Profile.Flag("hm_wolves"), 90); Check($"the pack can be driven off ({Time.realtimeSinceStartup-began:0} s)", Game.Profile.Flag("hm_wolves"));
            // on the road
            h.Heal(9999); h.Teleport(Harren.At("camp_3")+new Vector3(0, 2, -60), 0); yield return Wait(1.5f); foreach (var r in World.Paths("hm_road")) if (r.name == "hm_road_far") { float s = 120; Vector3 a = World.Along(r, s, out var w); h.Teleport(a+Vector3.up*.3f, Quaternion.LookRotation(Kit.Flat(w)).eulerAngles.y); yield return Wait(2); Harren.I.Event(0, World.Along(r, s+16, out w), w); }
            Cam.Face(h.transform.forward); yield return Wait(1.2f); yield return Shot("cart"); Look.Drift = true;
        }

        /// <summary>The main thread from the plaza to the last talk, on foot and with the real controls. Nothing is given to the bot; it may fall and come back.</summary>
        IEnumerator HarrenPlay()
        {
            var h = Game.Hero; float began = Time.realtimeSinceStartup; h.Teleport(World.On("plaza_center")+new Vector3(-6, 0, 16), 0); yield return Wait(.5f); yield return Until(() => Cam.Directing, 6); yield return Until(() => !Cam.Directing, 9); yield return CrossOver(); yield return Until(() => !Harren.Crossing && !Cam.Directing, 30); yield return Wait(1);
            IEnumerator Reach(string who, string shot) { yield return Until(() => Harren.Person(who) && Harren.Person(who).gameObject.activeSelf || Harren.I.Goal.HasValue, 5); var g = Harren.I.Goal; if (g.HasValue) yield return Roadwise(g.Value, 170); yield return Until(() => Harren.Person(who) && Harren.Person(who).gameObject.activeSelf, 8); var a = Harren.Person(who); if (a) yield return WalkTo(a.transform.position, 1.9f, 14); yield return Wait(.3f); int was = Harren.Step; for (int k = 0; k < 3 && !Conversation.Active; k++) { Controls.Press("use"); yield return Until(() => Conversation.Active, 2); if (!Conversation.Active && a) yield return WalkTo(a.transform.position, 1.4f, 3); } yield return Wait(1.6f); yield return Shot(shot); yield return Chat(0); yield return Wait(1); Check($"talk with {who} moves the thread on", Harren.Step > was); }
            // the letter
            Vector3 desk = Harren.I.Goal ?? Harren.On("post_station"); yield return WalkTo(desk, 2.6f, 20); var u = Use.All.Find(x => x.Label() == "Take the letter"); if (u != null) yield return WalkTo(u.At, 1.7f, 10); yield return Shot("play_station"); Controls.Press("use"); yield return Wait(1); Check("the letter is found", Harren.Step == 1);
            yield return Reach("Edda", "play_edda"); yield return Reach("Ruprecht", "play_ruprecht");
            // a word at the stone
            Vector3 stone = Harren.On("oath_stone_3"); yield return WalkTo(stone, 2.4f, 40); yield return Wait(.3f); Controls.Press("use"); yield return Until(() => Conversation.Active, 4); yield return Chat(0); yield return Wait(2); yield return Shot("play_oath"); Check("the word is given", Law.Book.Now != null && Harren.Step == 4);
            // iron at the door
            yield return Roadwise(Harren.On("mill"), 200); yield return Wait(1); yield return Shot("play_mill"); StartCoroutine(Later("play_mill_fight", 4)); yield return Fight(() => Harren.Step > 4 || Conversation.Active, 120); Controls.LetGo(); yield return Until(() => Conversation.Active || Harren.Step > 4, 12); yield return Chat(0); yield return Wait(1); Check("the mill is free", Harren.Step == 5);
            // the king's stone, the bridge, the end
            yield return Reach("Ruprecht", "play_stone"); yield return Until(() => BridgeToll.Waiting && !Cam.Directing, 16); yield return Shot("play_titan"); h.Heal(0); yield return Roadwise(Harren.On("bridge_b"), 170); yield return TollFight(false); yield return Reach("Edda", "play_home"); Check($"the whole thread can be played ({(Time.realtimeSinceStartup-began)/60:0.0} min)", Harren.Step >= HarrenThread.Steps.Length);
            // and Meridian afterwards
            yield return Wait(1.5f); h.Teleport(Harren.On("gate")+Quaternion.Euler(0, Harren.Yaw("gate"), 0)*Vector3.forward*2.5f, Harren.Yaw("gate")+180); yield return Wait(.6f); Controls.Press("use"); yield return Until(() => !Harren.Inside && !Harren.Crossing, 25); yield return Wait(2.5f); h.Teleport(HarrenPlaza.At+new Vector3(-4, .3f, -10), 25); Cam.Face(new Vector3(5, 0, 10)); yield return Wait(1.6f); yield return Shot("play_plaza"); var stall = Harren.I.GetComponent<HarrenPlaza>(); Check("traders of Harrenmark stand on the plaza", stall && stall.Standing);
        }
        /// <summary>The whole village against the suits. The bot fights with everybody else.</summary>
        IEnumerator HarrenLine()
        {
            var h = Game.Hero; Game.Profile.Raise("hm_gate"); Game.Profile.Raise("hm_seen"); Harren.I.Direct("post_station"); yield return Until(() => Harren.Inside && !Harren.Crossing, 40); Records.Set("hm_step", 5); Look.Drift = false; Look.Hour = 17.6f; Look.Refresh();
            h.Teleport(Nexus.Battle.Place+Nexus.Battle.Facing*new Vector3(1, .2f, -1.6f), Nexus.Battle.Facing.eulerAngles.y); yield return Wait(2.5f); Controls.Press("use"); yield return Wait(1.2f); var b = Nexus.Battle.I; Check("the horn calls the line", b && b.Active); if (!b || !b.Active) yield break; yield return Wait(1.6f); yield return Shot("line_stands");
            for (int w = 1; w <= 3; w++) { yield return Until(() => b.Wave >= w || !b.Active, 90); Cam.Face(Nexus.Battle.Facing*Vector3.forward); yield return Wait(2.2f); yield return Shot("line_wave_"+w); StartCoroutine(Later("line_fight_"+w, 5)); int now = w; yield return Fight(() => !b.Active || b.Wave > now || b.Suits.Count == 0 && b.Wave == now, 150); Controls.LetGo(); }
            yield return Until(() => !b.Active, 60); yield return Wait(1.2f); yield return Shot("line_held"); Check($"the line holds ({b.Fallen} suits, {b.Standing} standing)", Game.Profile.Flag("hm_line")); Look.Drift = true;
        }
        /// <summary>Everything that is there for the curious: bells, bead, sky, lights, wreaths, tower.</summary>
        IEnumerator HarrenWonder()
        {
            var h = Game.Hero; Game.Profile.Raise("hm_gate"); Game.Profile.Raise("hm_seen"); Harren.I.Direct("post_station"); yield return Until(() => Harren.Inside && !Harren.Crossing, 40); Look.Drift = false; Look.Hour = 18.2f; Look.Refresh(); var me = Harren.I;
            IEnumerator Go(string label, Vector3 at) { h.Teleport(at+Vector3.up*.2f, 0); yield return null; yield return Wait(.35f); foreach (var x in Use.All.ToArray()) if (x.Label() == Loc.T(label)) { x.Do(); break; } yield return Wait(.5f); }
            // bells: small, big, small, middle
            Vector3 Foot(int i) => me.BellAt(i)+Vector3.down*2.5f; h.Teleport(Foot(1)+Quaternion.Euler(0, Harren.Yaw("church"), 0)*new Vector3(0, 0, 6), 0); Cam.Face(Foot(1)-h.transform.position); yield return Wait(1.5f); yield return Shot("bells"); yield return Go("Ring the small bell", Foot(0)); yield return Go("Ring the big bell", Foot(2)); yield return Go("Ring the small bell", Foot(0)); yield return Go("Ring the middle bell", Foot(1)); yield return Wait(2.6f); yield return Shot("bells_answer"); Check("the bells open the church", Game.Profile.Flag("hm_bells")); yield return Wait(2);
            // the bead that runs away
            h.Teleport(Harren.On("well")+new Vector3(3, .2f, 0), 270); yield return Wait(1.6f); var bead = me.GetComponent<Bead>(); yield return Shot("bead"); float t = 0; while (!bead.Home && t < 60) { t += Time.unscaledDeltaTime; Aim(bead.At); Controls.AutoMove = Vector2.up; Controls.Keep("boost", true); if ((h.transform.position-bead.At).magnitude > 30) h.Teleport(bead.At+Vector3.back*3, 0); yield return null; } Controls.LetGo(); Check("the bead can be followed home", bead.Home); yield return WalkTo(bead.At, 1.4f, 10); yield return Shot("bead_home"); Controls.Press("use"); yield return Wait(3.4f); yield return Shot("bead_gift"); Check("the beads are won", Beings.Has("beads")); h.Unshape(true);
            // the sky in the cellar
            h.Teleport(Harren.On("secret_6")+new Vector3(2.6f, .2f, 2.6f), 225); yield return Wait(2); yield return Shot("orrery"); for (int i = 0; i < 3; i++) for (int k = 0; k < 6 && me.Sky(i) != 0; k++) { me.Turned(i); yield return Wait(.55f); } yield return Wait(1); yield return Shot("orrery_turns"); yield return Wait(3); Check("the sky can be put right", Game.Profile.Flag("hm_orrery") && Beings.Has("orbit")); h.Unshape(true);
            // lights on the moor, by night
            Look.Hour = 21.4f; Look.Refresh(); h.Teleport(Harren.On("moor")+new Vector3(-9, .2f, -4), 70); yield return Wait(2.5f); yield return Shot("moor"); var w = me.GetComponent<Wisps>(); for (t = 0; t < 70 && !w.There; t += 1) { yield return WalkTo(w.Honest, 3.5f, 14); yield return Wait(.2f); } yield return Wait(1); yield return Shot("moor_island"); Check("the honest light leads to the island", w.There); h.Teleport(Harren.On("secret_3")+Vector3.forward*1.6f, 180); yield return Wait(.6f); Controls.Press("use"); yield return Wait(1.4f); Check("and there is something there", Game.Profile.Flag("hm_secret_3")); yield return Shot("moor_treasure");
            // the round through the wreaths, flown
            Look.Hour = 10.5f; Look.Refresh(); h.Heal(999); h.Teleport(Harren.On("gate")+Quaternion.Euler(0, Harren.Yaw("gate"), 0)*new Vector3(-6, .2f, 7.6f), 0); yield return Wait(2.5f); yield return Shot("wreath_start"); Controls.Press("use"); yield return Wait(.6f); var g = me.GetComponent<Wreaths>(); Check("the round begins", g.Active); h.TakeOff(); int seen = 0; for (t = 0; t < 150 && g.Active; t += Time.unscaledDeltaTime) { Vector3 to = g.Next-h.Center; Aim(g.Next); Controls.AutoMove = Vector2.up; Controls.Keep("boost", to.magnitude > 34 && Vector3.Dot(h.Velocity.normalized, to.normalized) > .9f); if (!h.Flying && !h.Dead) h.TakeOff(); if (g.Passed > seen) { seen = g.Passed; if (seen == 5 || seen == 9) StartCoroutine(Later("wreath_"+seen, .7f)); } yield return null; } Controls.LetGo(); Check($"the round can be flown ({t:0.0} s, {seen} of {g.Count})", Records.Get("hm_round") > 0); yield return Shot("wreath_end"); yield return Wait(1);
            // everything else that hides
            foreach (int n in new[] { 1, 4, 5 }) { h.Teleport(Harren.On("secret_"+n)+Quaternion.Euler(0, Harren.Yaw("secret_"+n), 0)*Vector3.forward*(n == 5 ? 4.5f : 1.5f)+Vector3.up*.2f, Harren.Yaw("secret_"+n)+180); yield return Wait(1.8f); yield return Shot("secret_"+n); if (n == 5) { for (float s = 0; s < 9; s += Time.unscaledDeltaTime) { var pile = Combat.Targets.Find(x => x is LooseStones && x.Alive && (x.Center-h.Center).sqrMagnitude < 400); if (pile == null) break; Aim(pile.Center); Controls.Keep("fire", true); yield return null; } Controls.LetGo(); yield return Wait(1); yield return WalkTo(Harren.On("secret_5"), 1.6f, 6); } for (int k = 0; k < 3; k++) { Controls.Press("use"); yield return Wait(.6f); } Check("secret "+n, Game.Profile.Flag("hm_secret_"+n)); }
            // the captain's bet: up the winding stair on foot
            { h.Teleport(Harren.On("castle_yard")+Vector3.up*.2f, 180); yield return Wait(2); Controls.Press("use"); yield return Wait(.6f); var bet = me.GetComponent<TowerBet>(); Check("the bet begins", bet.Active); Vector3 axis = Harren.Out(172.3f, 42, 366.4f), front = Quaternion.Euler(0, 335, 0)*Vector3.forward; axis.y = h.transform.position.y; yield return WalkTo(axis+front*7.5f, 1, 15); yield return Shot("tower_door"); yield return WalkTo(axis+front*2.6f, .6f, 8, false); bool shot = false; float from = h.transform.position.y, top = Harren.On("tower_top").y;
              for (t = 0; t < 100 && bet.Active; t += Time.unscaledDeltaTime) { Vector3 r = Kit.Flat(h.transform.position-axis); bool up = h.transform.position.y > top-.4f; Vector3 to = up ? axis+r.normalized*4.4f : axis+Quaternion.Euler(0, -38, 0)*r.normalized*2.2f; Vector3 d = Kit.Flat(to-h.transform.position); Cam.Yaw = Angle(d); Controls.AutoMove = Vector2.up*.8f; if (!shot && h.transform.position.y > from+12) { shot = true; StartCoroutine(Later("tower_stair", .1f)); } yield return null; }
              Controls.LetGo(); yield return Wait(1); yield return Shot("tower_top"); Check($"the tower can be climbed on foot ({t:0} s, {h.transform.position.y-from:0} m)", Game.Profile.Flag("hm_bet_won")); }
            Check($"six of the seven secrets ({Harren.Secrets})", Harren.Secrets == 6); Look.Drift = true;
        }
        /// <summary>The three islands: a look at each, the table for two, and the flight from chime to chime.</summary>
        IEnumerator HarrenIsles()
        {
            var h = Game.Hero; Game.Profile.Raise("hm_gate"); Game.Profile.Raise("hm_seen"); Harren.I.Direct("post_station"); yield return Until(() => Harren.Inside && !Harren.Crossing, 40); Look.Drift = false; Look.Hour = 18.4f; Look.Refresh(); yield return Wait(1); Check("the islands are there", Isles.There); if (!Isles.There) yield break; var s = Harren.I.GetComponent<Isles>();
            for (int i = 0; i < 3; i++) { string a = "isle_"+(i+1); Vector3 p = Harren.On(a); h.Teleport(p+Quaternion.Euler(0, Harren.Yaw(a), 0)*new Vector3(-1, .2f, -5), Harren.Yaw(a)); Cam.Face(s.Chime(i)-h.transform.position); yield return Wait(2.2f); yield return Shot(a); }
            h.Teleport(Harren.On("isle_1")+Quaternion.Euler(0, Harren.Yaw("isle_1"), 0)*new Vector3(-1.4f, .2f, -1.9f), Harren.Yaw("isle_1")); yield return Wait(.8f); yield return Shot("table"); var seat = Use.All.Find(x => Kit.Flat(x.At-h.transform.position).magnitude < 6); if (seat != null) yield return WalkTo(seat.At, 1.4f, 6); yield return Wait(.3f); Controls.Press("use"); yield return Wait(.8f); Check("the table is a secret", Game.Profile.Flag("hm_secret_7"));
            h.Teleport(Harren.On("gate")+new Vector3(8, .2f, 8), 0); yield return Wait(2); yield return Shot("isles_from_gate"); h.Heal(999); int k = 0; foreach (int i in new[] { 0, 2, 1 }) { float t = 0; if (!h.Flying) h.TakeOff(); while (!s.Sung(i) && t < 40) { t += Time.unscaledDeltaTime; Vector3 to = s.Chime(i)-h.Center; Aim(s.Chime(i)); Controls.AutoMove = Vector2.up; Controls.Keep("boost", to.magnitude > 20); if (!h.Flying && !h.Dead) h.TakeOff(); yield return null; } if (++k < 3) StartCoroutine(Later("chime_"+k, .3f)); }
            Controls.LetGo(); yield return Wait(.8f); yield return Shot("three_winds"); Check($"the three winds can be flown ({Game.Profile.Record("hm_winds"):0.0} s)", Game.Profile.Flag("hm_winds")); Look.Drift = true;
        }
        /// <summary>The Bridge Toll, all three phases, with the real controls. The bot may fall and come back like everybody else; it is not made invulnerable.</summary>
        IEnumerator HarrenBoss()
        {
            var h = Game.Hero; Game.Profile.Raise("hm_gate"); Game.Profile.Raise("hm_seen"); Harren.I.Direct("post_station"); yield return Until(() => Harren.Inside && !Harren.Crossing, 40);
            // The part begins at the bridge: the way to it belongs to the other part.
            Records.Set("hm_step", 6); h.Teleport(Harren.On("market"), 200); yield return Until(() => BridgeToll.Waiting, 8); Check("the titan stands up in the river", BridgeToll.Waiting); yield return Wait(4.2f); yield return Shot("toll_far"); yield return Until(() => !Cam.Directing, 9);
            h.Teleport(Harren.On("smithy")+new Vector3(-3, .2f, -4), 200); Cam.Face(Harren.At("bridge_mid")+new Vector3(14, 9, 0)-h.transform.position); yield return Wait(1.4f); yield return Shot("toll_from_town"); h.Teleport(Harren.On("bridge_a"), Harren.Yaw("bridge_a")); yield return Wait(1); yield return Shot("toll_from_bank"); yield return TollFight(true); Look.Drift = true;
        }
        /// <summary>Listens to a talk to the end like somebody who reads fast; takes the given answer.</summary>
        IEnumerator Chat(int answer)
        {
            float t = 0, press = 0; while (Conversation.Active && t < 90) { t += Time.unscaledDeltaTime; if ((press -= Time.unscaledDeltaTime) <= 0) { press = .9f; if (Conversation.Asking != null) Controls.Press("skill"+(1+answer)); else Controls.Press("use"); } yield return null; }
        }
        /// <summary>From the end of the bridge until the toll is paid.</summary>
        IEnumerator TollFight(bool pictures)
        {
            var h = Game.Hero; float began = Time.realtimeSinceStartup; int falls = 0; bool down = false; var seen = new HashSet<string>(); float[] phase = new float[5]; float worst = 0, jump = 0, heal = 0, skill = 0; int k = 0;
            yield return WalkTo(Harren.At("bridge_mid"), 4, 20); yield return Until(() => BridgeToll.Now, 6); Check("the bridge wakes up", BridgeToll.Now); if (!BridgeToll.Now) yield break;
            if (pictures) { yield return Wait(1.6f); yield return Shot("toll_wakes"); yield return Wait(2.2f); yield return Shot("toll_rises"); yield return Wait(1.9f); yield return Shot("toll_stands"); yield return Wait(2.2f); yield return Shot("toll_face"); }
            while (Time.realtimeSinceStartup-began < 600)
            {
                var b = BridgeToll.Now; float dt = Clock; jump -= dt; heal -= dt; if (h.Health < h.MaxHealth*.45f && heal <= 0) { heal = 3; Controls.Press("heal"); } if (h.Dead) { if (!down) falls++; down = true; Controls.LetGo(); yield return null; continue; } down = false;
                if (!b) { Controls.LetGo(); yield return WalkTo(Harren.At("bridge_mid"), 4, 12); yield return null; continue; }
                if (b.Doing == BridgeToll.Act.Kneel) break; if (Cam.Directing) { Controls.LetGo(); yield return null; continue; }
                phase[b.Phase] += dt; worst = Mathf.Max(worst, Time.unscaledDeltaTime);
                if (pictures && seen.Add(b.Phase+" "+b.Doing)) StartCoroutine(Later($"toll_{b.Phase}_{b.Doing}".ToLowerInvariant(), b.Doing == BridgeToll.Act.Fist ? .9f : b.Doing == BridgeToll.Act.Sweep ? 1.6f : b.Doing == BridgeToll.Act.Stones ? 1.5f : b.Doing == BridgeToll.Act.Bells ? 1.7f : b.Doing == BridgeToll.Act.Wade ? 5 : 1.1f));
                // Where to stand: on the roadway, off every sign on the ground.
                Vector3 want = b.On(0, b.Phase == 1 ? 0 : b.Phase == 2 ? -2 : 3), me = h.transform.position; foreach (var s in Telegraph.Live) if (s.Flat && !s.Lane && Kit.Flat(me-s.Place).magnitude < s.Def.Radius+1.6f) { Vector3 along = b.On(0, 10)-b.On(0, 0); float side = Vector3.Dot(me-s.Place, along) >= 0 ? 1 : -1; want = me+along.normalized*side*6; }
                var weak = b.Weak; Vector3 at = weak != null ? weak.Center : b.Center; Aim(at); Controls.Keep("fire", weak != null || b.Doing == BridgeToll.Act.Wait);
                Vector3 go = Kit.Flat(want-me); Vector3 fw = Kit.Flat(Cam.Forward).normalized, rt = Vector3.Cross(Vector3.up, fw); Controls.AutoMove = go.magnitude < 1.2f ? Vector2.zero : new Vector2(Vector3.Dot(go.normalized, rt), Vector3.Dot(go.normalized, fw));
                if (jump <= 0 && (b.RingIn(me) < .26f || b.HandIn(me) < .62f)) { jump = .28f; Controls.Press("jump"); } if (weak != null && (skill += dt) > 1.6f) { skill = 0; Controls.Press("skill"+(1+k++%4)); }
                yield return null;
            }
            Controls.LetGo(); var toll = BridgeToll.Now; log.AppendLine($"The Bridge Toll: {phase[1]:0} s knocking, {phase[2]:0} s in the river, {phase[3]:0} s ringing, {falls} falls, longest picture {worst*1000:0} ms"); Check("it goes down on its knees", toll && toll.Doing == BridgeToll.Act.Kneel); if (!toll || toll.Doing != BridgeToll.Act.Kneel) yield break;
            yield return Wait(3.4f); if (h.Flying) { Controls.Press("fly"); yield return Until(() => h.Grounded, 6); } if (pictures) yield return Shot("toll_kneels"); yield return WalkTo(toll.Palm, 3.2f, 25); yield return Wait(.4f); if (pictures) yield return Shot("toll_palm"); int step = Harren.Step; Controls.Press("use"); yield return Wait(2.5f); if (pictures) yield return Shot("toll_paid"); yield return Until(() => Conversation.Active, 8); Check("paying the toll leads to the talk", Conversation.Active);
            yield return Chat(0); yield return Wait(4); if (pictures) yield return Shot("toll_lights"); yield return Until(() => !BridgeToll.Now, 20); yield return Wait(1); Check("the thread goes on", Harren.Step == step+1); if (pictures) yield return Shot("toll_after");
        }
    }
}
