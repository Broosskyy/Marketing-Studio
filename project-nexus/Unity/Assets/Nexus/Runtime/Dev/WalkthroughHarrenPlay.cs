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

        IEnumerator HarrenPlay() { yield return null; }
        IEnumerator HarrenBoss() { yield return null; }
    }
}
