using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Nexus
{
    /// <summary>The longer checks: small bots finish the race, the Kite Line, the arcade machine and the arena; every ability, weapon, vehicle, button and showroom entry is used once.</summary>
    public sealed partial class Walkthrough
    {
        IEnumerator Part(string p) => p == "city" ? City() : p == "play" ? Play() : p == "arms" ? Arms() : p == "menus" ? Menus() : ShowAll();
        static IEnumerator Wait(float s) { yield return new WaitForSecondsRealtime(s); }
        static float Angle(Vector3 d) => Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg;

        IEnumerator Play()
        {
            var h = Game.Hero; var pr = Game.Profile;
            // arcade: walk the maze towards the nearest lamp, away from shades
            h.Teleport(World.On("arcade_cab_1")+Quaternion.Euler(0, World.Yaw("arcade_cab_1"), 0)*Vector3.forward*1.3f, World.Yaw("arcade_cab_1")+180); yield return Wait(.6f); Check("the arcade machine can be used", Use.Now != null && Use.Now.Label().StartsWith("Play")); int games = 0; bool won = false; pr.Earn(200);
            while (games++ < 6 && !won) { Arcade.I.Start_(); yield return null; float t = 0; bool pictured = games > 1; while (Arcade.I.Playing && !Arcade.I.Now.Over && !Arcade.I.Now.Won && t < 240) { t += Time.unscaledDeltaTime; if (t > 6 && !pictured) { pictured = true; yield return Shot("arcade_play"); } var g = Arcade.I.Now; var d = Lamp(g); Controls.AutoMove = new Vector2(d.x, -d.y); yield return null; } won = Arcade.I.Now.Won; Controls.LetGo(); yield return Until(() => !Arcade.I.Playing, 5); Arcade.I.Quit(); }
            Check($"the arcade game can be won ({games-1} tries)", won); Check("control returns after the arcade", !Controls.Locked && !Cam.Orbit);
            // race
            Race.I.Begin(); yield return Wait(1); yield return Shot("race_grid"); var path = World.Path("race_loop"); var car = Game.Car; float rt = 0, stuck = 0; int races = pr.Record("race") > 0 ? 1 : 0; bool mid = false;
            while (Race.I.Active && rt < 200) { rt += Time.unscaledDeltaTime; Vector3 p = car.transform.position; float at = World.Nearest(path, p), v = car.B.linearVelocity.magnitude; Vector3 l = car.transform.InverseTransformPoint(World.Along(path, at+8+v*.5f, out _)); World.Along(path, at+16+v*1.1f, out var a); float want = Mathf.Lerp(44, 13, Mathf.InverseLerp(6, 60, Vector3.Angle(car.transform.forward, a))); Controls.AutoMove = new Vector2(Mathf.Clamp(Mathf.Atan2(l.x, l.z)*2.4f, -1, 1), v < want ? 1 : v > want+5 ? -.8f : 0); Controls.Keep("boost", v > 12 && want > 38); stuck = v < 1.5f && rt > 7 ? stuck+Time.unscaledDeltaTime : 0; if (stuck > 3) { stuck = 0; World.Along(path, at, out var d); car.Place(World.Along(path, at+3, out _), Angle(d)); } if (rt > 20 && !mid) { mid = true; yield return Shot("race"); } yield return null; }
            Controls.LetGo(); Check($"the race can be finished ({RaceClock.Format(Race.I.Clock.Time)}, gate {Race.I.Clock.Next})", pr.Record("race") > 0); if (Vehicle.Now) Vehicle.Now.Exit(); yield return Wait(1);
            // Kite Line
            yield return Kite();
            // arena
            Game.God = true; h.Change(Form.Suit, true); h.Teleport(World.On("ruin_ring")+Vector3.forward*3, 0); yield return Wait(.5f); var use = Use.All.FirstOrDefault(u => u.Label().StartsWith("Fold Ring")); Check("the arena can be started", use != null && use.When()); use?.Do(); StartCoroutine(Later("arena", 14)); yield return Wait(3); bool ring = false; float at2 = 0; while (at2 < 240 && !ring) { float s = Time.realtimeSinceStartup; yield return Fight(() => Foe.All.Count == 0, 60); yield return Wait(1); if ((h.Center-World.On("ruin_ring")).magnitude > 60) h.Teleport(World.On("ruin_ring"), 0); ring = Game.Status == null; at2 += Time.realtimeSinceStartup-s; } Check("all six arena waves can be cleared (invulnerable test hero)", ring && pr.Level > 1); Game.God = false;
            // voxel zone: place, craft, keep
            VoxelZone.I.Enter(); yield return Wait(2); foreach (var i in new[] { "stone", "dirt", "timber" }) if (Catalog.Get(i) != null) pr.Add(i, 20, true); Cam.Pitch = 48; Controls.Keep("fire", true); yield return Wait(4); Controls.LetGo(); int have = Total(); Cam.Pitch = 35; Controls.Keep("aim", true); yield return Wait(1.5f); Controls.LetGo(); Check("blocks can be placed", Total() < have); yield return Shot("terraces_build"); string before = null; VoxelZone.I.Leave(); yield return Wait(1.5f); before = pr.Data.voxels; Check("the Terraces are stored", !string.IsNullOrEmpty(before)); VoxelZone.I.Enter(); yield return Wait(1.5f); VoxelZone.I.Leave(); yield return Wait(1.5f); Check("the Terraces load again unchanged", pr.Data.voxels == before);
        }
        static int Total() => Game.Profile.Data.items.Sum(i => i.n);
        static Vector2 Lamp(Lamplighter g)
        {
            int W = Lamplighter.W, H = Lamplighter.H; var danger = new float[W, H]; if (g.Flare < 1.2f) foreach (var s in g.Shades) for (int x = 0; x < W; x++) for (int y = 0; y < H; y++) { float d = Mathf.Abs(s.Px-x)+Mathf.Abs(s.Py-y); if (d < 5) danger[x, y] += (5-d)*6; }
            int sx = g.Keeper.X, sy = g.Keeper.Y; if (g.Keeper.T > 0) { sx += g.Keeper.Dx; sy += g.Keeper.Dy; } var cost = new float[W, H]; var from = new Vector2Int[W, H]; for (int x = 0; x < W; x++) for (int y = 0; y < H; y++) cost[x, y] = 9e9f; cost[sx, sy] = 0; var open = new List<Vector2Int> { new Vector2Int(sx, sy) }; Vector2Int goal = new Vector2Int(-1, 0); var dirs = new[] { new Vector2Int(1, 0), new Vector2Int(-1, 0), new Vector2Int(0, 1), new Vector2Int(0, -1) };
            while (open.Count > 0) { int b = 0; for (int i = 1; i < open.Count; i++) if (cost[open[i].x, open[i].y] < cost[open[b].x, open[b].y]) b = i; var c = open[b]; open.RemoveAt(b); var m = g.Map[c.x, c.y]; if ((m == Lamplighter.Tile.Lamp || m == Lamplighter.Tile.Flare) && (c.x != sx || c.y != sy)) { goal = c; break; } foreach (var d in dirs) { var n = c+d; if (!g.Free(n.x, n.y)) continue; float k = cost[c.x, c.y]+1+danger[n.x, n.y]; if (k < cost[n.x, n.y]-.001f) { cost[n.x, n.y] = k; from[n.x, n.y] = c; open.Add(n); } } }
            if (goal.x < 0) return Vector2.zero; while (from[goal.x, goal.y] != new Vector2Int(sx, sy)) goal = from[goal.x, goal.y]; return new Vector2(goal.x-sx, goal.y-sy);
        }

        IEnumerator Kite()
        {
            var h = Game.Hero; Parkour.I.Begin(); yield return Wait(.6f); Vector3 o = World.At("parkour_dir"); Quaternion q = Quaternion.Euler(0, World.Yaw("parkour_dir"), 0); var way = Parkour.I.Route; float t = 0, air = 0; int at = 1; bool shot = false; int falls = 0; float lastY = h.transform.position.y;
            while (Parkour.I.Active && t < 230)
            {
                float dt = Time.deltaTime; t += Time.unscaledDeltaTime; Vector3 p = h.transform.position; float z = (Quaternion.Inverse(q)*(p-o)).z; if (p.y < lastY-9) falls++; lastY = p.y; at = 0; while (at < way.Count-1 && (Quaternion.Inverse(q)*(way[at].position-o)).z < z+(h.Grounded ? 1.1f : -.6f)) at++; Vector3 to = way[at].position-p; Vector3 flat = Kit.Flat(to); Cam.Yaw = Angle(flat); Cam.Pitch = 12; float gap = flat.magnitude;
                bool ground = Physics.Raycast(p+flat.normalized*.75f+Vector3.up*.5f, Vector3.down, 1.3f, L.Solid, QueryTriggerInteraction.Ignore); bool ready = !way[at].GetComponent<Slider>() || gap < 6.6f && to.y < 2.6f; bool go = ground || ready;
                if (h.Grounded) { air = 0; Controls.AutoMove = go ? Vector2.up*Mathf.Clamp(gap*.6f, .35f, 1) : Vector2.zero; Controls.Keep("boost", gap > 3.5f && go); if (!ground && ready && gap > 1.2f) Controls.Press("jump"); }
                else { air += dt; Controls.AutoMove = Vector2.up*Mathf.Clamp01(gap*.55f); Controls.Keep("boost", gap > 3); if (h.Velocity.y < -.5f && air > .3f && (to.y > -1.5f && gap > 1.4f) && air < 5) { Controls.Press("jump"); air += 9; } }
                if (t > 14 && !shot) { shot = true; yield return Shot("kite_line"); } yield return null;
            }
            Controls.LetGo(); bool done = Game.Profile.Record("parkour") > 0; if (!done) Debug.Log($"[walk] kite line stopped at z {(Quaternion.Inverse(q)*(h.transform.position-o)).z:0.0}, falls {falls}"); Check($"the Kite Line can be finished ({falls} falls)", done); if (Parkour.I.Active) h.Change(Form.Suit, true); yield return Wait(.5f);
        }

        IEnumerator Arms()
        {
            var h = Game.Hero; Game.God = true; Vector3 at = World.On("plaza_center")+new Vector3(0, 0, 34); h.Teleport(at, 0); yield return Wait(.5f); void Foes() { if (Foe.All.Count > 4) return; for (int i = 0; i < 3; i++) { Vector3 p = at+new Vector3(i*5-5, 0, 16); if (Kit.Ground(p, out var g, 4, 8)) p = g.point; Foe.Spawn<Skitter>(p, 180).Awake = true; } Foe.Spawn<Kite>(at+new Vector3(0, 9, 20), 180).Awake = true; Foe.Spawn<Brute>(at+new Vector3(9, .2f, 18), 180).Awake = true; Foe.Spawn<Warden>(at+new Vector3(-9, .2f, 18), 180).Awake = true; Foe.Spawn<Hornet>(at+new Vector3(-6, 6, 18), 180).Awake = true; Foe.Spawn<Lancer>(at+new Vector3(6, .2f, 22), 180).Awake = true; }
            // every ability
            foreach (var s in h.Powers.Skills) { Foes(); h.Energy = 999; s.Left = 0; yield return Until(() => !h.Busy && !h.Powers.Channeling, 5); var f = Foe.All.FirstOrDefault(x => x); if (f) Aim(f.Center); yield return null; Controls.Keep(s.Key, true); yield return null; yield return null; bool used = s.Left > 0; if (s.Key == "skill2") yield return Wait(1.4f); Controls.LetGo(); Check($"ability {s.Name} starts", used); yield return Wait(.5f); yield return Shot("ability_"+s.Key); yield return Wait(1); if (s.Key == "skill3") { Controls.Press("skill3"); yield return Wait(.6f); } }
            Foes(); Controls.Press("grenade"); yield return Wait(1.6f); h.Energy = 999; Controls.Press("slow"); yield return Wait(.6f); Check("slow motion runs", h.Powers.Slowing); Controls.Press("slow"); yield return Wait(.4f); Check("slow motion ends", !h.Powers.Slowing && Game.TimeWarp == 1);
            // weapons
            foreach (var d in Catalog.All.Where(x => x.Slot == Slot.Weapon).ToList()) { Foes(); Game.Profile.Add(d.Id, 1, true); Game.Profile.Equip(d.Id, 1); Controls.Press("weapon1"); yield return Wait(.7f); var f = Foe.All.FirstOrDefault(x => x && x.Alive); if (f) Aim(f.Center); float hp = Foe.All.Where(x => x).Sum(x => x.Health); int n = Foe.All.Count, k = Game.Kills; Controls.Keep("aim", true); Controls.Keep("fire", true); float t = 0; while (t < 2.6f) { t += Time.deltaTime; f = Foe.All.FirstOrDefault(x => x && x.Alive && (x.Center-h.Center).magnitude < 60); if (f) Aim(f.Center); if (d.Id == "arclight" || d.Id == "longshore") Controls.Keep("fire", t%1.6f < 1.45f); yield return null; } Controls.LetGo(); Check($"weapon {d.Name} does damage", Game.Kills > k || Foe.All.Where(x => x).Sum(x => x.Health) < hp); Controls.Press("reload"); yield return Wait(.3f); }
            // blades
            foreach (var d in Catalog.All.Where(x => x.Slot == Slot.Melee).ToList()) { Foes(); Game.Profile.Add(d.Id, 1, true); Game.Profile.Equip(d.Id); yield return null; float dealt = 0; for (int i = 0; i < 6; i++) { var f = Foe.All.Where(x => x && x.Alive).OrderBy(x => (x.Center-h.Center).sqrMagnitude).FirstOrDefault(); if (f) { Aim(f.Center); if ((f.Center-h.Center).magnitude > 4) h.Teleport(Kit.Ground(f.transform.position+Vector3.back*2.2f, out var g, 3, 12) ? g.point : at, 0); } float hp = Foe.All.Where(x => x).Sum(x => x.Health); int k = Game.Kills; Controls.Press("melee"); yield return Wait(.42f); if (Game.Kills > k || Foe.All.Where(x => x).Sum(x => x.Health) < hp) dealt++; } Check($"blade {d.Name} hits", dealt > 0); }
            // forms
            foreach (var x in Catalog.All.Where(x => x.Slot == Slot.Armor).ToList()) { Game.Profile.Add(x.Id, 1, true); Game.Profile.Equip(x.Id); h.Change(Form.Civilian, true); yield return Wait(.3f); Controls.Press("suit"); yield return Until(() => h.Armored && !h.Suit.Busy, 8); Check($"suit-up into {x.Name}", h.Armored); yield return Shot("suit_"+x.Id); }
            Game.Dev = true; h.Ult = 1; Foes(); yield return Until(() => !h.Busy, 5); h.Change(Form.Ascended, false); yield return Until(() => h.Form == Form.Ascended && !h.Suit.Busy, 8); Check("the energy form is reached", h.Form == Form.Ascended); yield return Wait(.6f); yield return Shot("ascended"); yield return Until(() => !h.Busy, 6); Foes(); int before = Game.Kills; h.Ult = 1; float y0 = h.Center.y; Controls.Press("ultimate"); yield return Wait(1.2f); Check("the ultimate starts and lifts the hero", h.Center.y > y0+1); yield return Wait(1.4f); yield return Shot("ultimate"); yield return Wait(2); Check("the ultimate defeats enemies", Game.Kills > before); Game.Dev = false; foreach (var f in Foe.All.ToArray()) if (f) f.Take(new Hit { Damage = 99999, Dir = Vector3.up }); h.Change(Form.Suit, true); yield return Wait(1);
            // vehicles
            foreach (var v in Vehicle.All.ToArray()) { if (!v || v == Game.Car) continue; h.Teleport(v.transform.position+v.transform.right*2.6f+Vector3.up*.3f, 0); yield return Wait(.6f); v.Enter(); yield return null; Check($"{v.Title} can be boarded", Vehicle.Now == v); Vector3 from = v.transform.position; Controls.AutoMove = Vector2.up; float top = 0, t = 0; while (t < 4) { t += Time.deltaTime; top = Mathf.Max(top, v.Kmh); if (t > 2) Controls.Keep("fire", true); yield return null; } yield return Shot("ride_"+v.name.ToLower()); Controls.LetGo(); Check($"{v.Title} moves ({Kit.Flat(v.transform.position-from).magnitude:0} m, {top:0} km/h)", Kit.Flat(v.transform.position-from).magnitude > 3); v.Exit(); yield return Wait(.5f); Check($"{v.Title} can be left", !Vehicle.Now && !h.Riding); }
            // defeat and return
            Game.God = false; h.Teleport(at, 0); yield return Wait(.3f); h.Take(new Hit { Damage = 99999, Dir = Vector3.up }); yield return Wait(.3f); Check("the hero can be defeated", h.Dead); yield return Until(() => !h.Dead, 12); Check("the hero returns after defeat", !h.Dead && h.Health > 0);
        }

        IEnumerator Menus()
        {
            var pr = Game.Profile; pr.Earn(4000); foreach (var i in new[] { "alloy", "prism", "ore", "voxel", "crystal" }) pr.Add(i, 40, true); int credits = pr.Credits; var shop = Catalog.All.FirstOrDefault(d => d.Price > 0 && d.Equips && !pr.Owns(d.Id)); if (shop != null) { var r = pr.Purchase(shop.Id); Check($"buying works ({shop.Name}: {r})", pr.Owns(shop.Id) && pr.Credits < credits); } credits = pr.Credits; Check("selling works", pr.Sell("alloy") > 0 && pr.Credits > credits); var rec = Crafting.All.First(r => r.Id == "medgel"); int gel = pr.Count("medgel"); Check("crafting works", Crafting.Make(pr, rec) && pr.Count("medgel") > gel); pr.Learn(5000); pr.Data.points += 4;
            foreach (var (s, a) in new[] { ("pause", (string)null), ("inventory", null), ("shop", null), ("craft", "bench"), ("craft", "terrace"), ("map", null), ("settings", null) })
            {
                int clicked = 0, bugs = errors; var seen = new HashSet<string>(); for (int round = 0; round < 90; round++) { if (Hud.Screen != s) { Hud.Close(); yield return null; yield return null; Hud.Open(s, a); yield return null; yield return null; if (Hud.Screen != s) break; } UnityEngine.UI.Button next = null; string key = null; foreach (var b in FindObjectsByType<UnityEngine.UI.Button>(FindObjectsSortMode.None)) { if (!b.isActiveAndEnabled || !b.interactable) continue; string k = Caption(b); if (k.Contains("Quit") || k.ToLower().Contains("title") || k.Contains("New game") || k.Contains("Reset") || k.Contains("Travel") || seen.Contains(k)) continue; next = b; key = k; break; } if (!next) break; seen.Add(key); clicked++; next.onClick.Invoke(); yield return null; if (Cam.Orbit && Hud.Screen == null) { Hud.Close(); Showroom.I.Leave(); } }
                Check($"screen {s} {a}: {clicked} different buttons pressed without an error", clicked > 1 && errors == bugs); yield return Shot("menu_"+s); Hud.Close(); yield return Wait(.4f);
            }
            if (VoxelZone.Inside) { VoxelZone.I.Leave(); yield return Wait(1); } Check("play continues after all menus", !Hud.Blocking && !Controls.Locked && Time.timeScale > 0);
        }
        static string Caption(UnityEngine.UI.Button b) { var t = b.GetComponentsInChildren<UnityEngine.UI.Text>(); string s = string.Join("|", t.Select(x => x.text)); if (s == "") { var r = (RectTransform)b.transform; s = b.name+r.GetSiblingIndex()+"/"+r.parent.GetSiblingIndex(); } return System.Text.RegularExpressions.Regex.Replace(s, "[0-9]+", "#").Length > 1 ? s : s+b.transform.GetSiblingIndex(); }

        IEnumerator ShowAll()
        {
            Game.Hero.Teleport(World.On("plaza_center")+Vector3.forward*30, 0); yield return Wait(.5f); Showroom.I.Enter(); yield return Wait(2); int n = 0, bugs = errors; var bad = new List<string>(); foreach (var e in Showroom.I.Entries.ToArray()) { int was = errors; Showroom.I.Show(e); yield return null; yield return null; if (e.Tab == Showroom.Tabs[0] || e.Tab == Showroom.Tabs[1]) { Showroom.I.Shiny = 1+n%4; Showroom.I.Restyle(); yield return null; Showroom.I.Shiny = 0; } yield return Wait(e.Tab == Showroom.Tabs[5] ? .5f : .1f); n++; if (errors > was) bad.Add(e.Name); }
            Check($"{n} showroom entries open without an error {string.Join(", ", bad.Take(8))}", n > 60 && errors == bugs); var live = Showroom.I.Entries[0]; Showroom.I.Show(live); yield return Wait(.5f); foreach (Form f in Enum.GetValues(typeof(Form))) { Showroom.I.SetForm(f); yield return Wait(2.4f); Check($"showroom shows form {f}", Game.Hero.Form == f); yield return Shot("showroom_form_"+f.ToString().ToLower()); } Showroom.I.SetForm(Form.Civilian); yield return Wait(1); Showroom.I.SetForm(Form.Ascended); yield return Wait(6); Check("showroom reaches the energy form directly from the courier outfit", Game.Hero.Form == Form.Ascended); for (int i = 0; i < Showroom.Lights.Length; i++) { Showroom.I.Light = i; yield return Wait(.4f); } Hud.Close(); Showroom.I.Leave(); yield return Wait(2); Check("leaving the showroom restores the player", !Cam.Orbit && !Controls.Locked);
        }
    }
}
