using System.Collections;
#if !NEXUS_SIM
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using Nexus.Net;
using Unity.Profiling;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
#endif

namespace Nexus
{
    /// <summary>
    /// Pilots C and D in the test bot. Parts: realms (one being through three realms, save and load, what a server refuses), matter (break, gather, build,
    /// forge, restore), matterbench (techniques compared, streaming, instancing, planet), farout (what breaks far from the origin).
    /// </summary>
    public sealed partial class Walkthrough
    {
#if NEXUS_SIM
        IEnumerator RealmPart(string p) => null;
#else
        IEnumerator RealmPart(string p) => p == "realms" ? Realms_() : p == "matter" ? Matter_() : p == "matterbench" ? MatterBench() : p == "farout" ? FarOut() : null;

        static string F(double v, int n = 2) => v.ToString("F"+n, System.Globalization.CultureInfo.InvariantCulture);
        static float Median(List<float> l) { if (l.Count == 0) return 0; var s = l.OrderBy(v => v).ToList(); return s[s.Count/2]; }

        // ---- film: every frame as a picture, time stands still while it is written
        bool realmFilm; int pictures;
        IEnumerator Film(string name)
        {
            string dir = Path.Combine(outDir, "film_"+name); Directory.CreateDirectory(dir); realmFilm = true; pictures = 0; Time.captureFramerate = 30;
            while (realmFilm) { yield return new WaitForEndOfFrame(); var t = ScreenCapture.CaptureScreenshotAsTexture(); File.WriteAllBytes(Path.Combine(dir, $"{++pictures:0000}.jpg"), t.EncodeToJPG(88)); Destroy(t); yield return null; }
            Time.captureFramerate = 0;
        }
        /// <summary>Seconds of game time, also while filming.</summary>
        static IEnumerator Beat(float s) { yield return new WaitForSeconds(s); }

        /// <summary>A picture without hero and display, from any place.</summary>
        IEnumerator View(string name, Vector3 from, Vector3 to, int w = 1280, int h = 720) { Eye(w, h, 50); Stand(from, to); eye.GetComponent<UniversalAdditionalCameraData>().renderPostProcessing = true; yield return Snap(); yield return Snap(); File.WriteAllBytes(Path.Combine(outDir, name+".jpg"), cell.EncodeToJPG(90)); }
        static string Differs(string a, string b) { int i = 0; while (i < a.Length && i < b.Length && a[i] == b[i]) i++; return i == a.Length && i == b.Length ? "" : a.Substring(Math.Max(0, i-60), Math.Min(120, a.Length-Math.Max(0, i-60)))+" | "+b.Substring(Math.Max(0, i-60), Math.Min(120, b.Length-Math.Max(0, i-60))); }
        IEnumerator Settle(RealmStage R) { yield return Until(() => R.Now.Stage == null || R.Now.Stage.Waiting == 0, 30); yield return Wait(.3f); }
        IEnumerator Cross(RealmStage R, string way, Action onTheWay = null)
        {
            var c = R.Go(way); if (c != CrossNo.None) { log.AppendLine($"  {way}: refused, {c}"); yield break; } onTheWay?.Invoke(); string to = RealmBook.Way(way).To; yield return Until(() => R.Now.Realm.Id == to || R.Last != CrossNo.None, 25); if (R.Last != CrossNo.None) log.AppendLine($"  {way}: broken off on the way, {R.Last}"); yield return Wait(1.2f);
        }

        // ================================================================ pilot C
        IEnumerator Realms_()
        {
            var h = Game.Hero; int bugs = errors; h.Teleport(new Vector3(-28, .2f, 66), 0); yield return Wait(1); int leapt = 0; RealmStage.Wipe();
            // A state worth losing: hurt, an ability resting, the stronger form running out.
            Controls.Press("skill1"); yield return Wait(1.4f); h.Change(Form.Overdrive, true); h.Shield = 12; h.Health = 61; h.Energy = 40; h.Ult = .37f; var R = RealmStage.Open(null); var R0 = R; yield return null; string carried = RealmStage.Carried(); var rest = h.Powers.Skills.Where(k => k != null && k.Id != null).ToDictionary(k => k.Id, k => k.Left); float formLeft = h.FormTime, at = Time.time;
            Check($"an ability is resting before the journey ({string.Join(", ", rest.Where(r => r.Value > 0).Select(r => r.Key+" "+r.Value.ToString("0.0")))} s)", rest.Values.Any(v => v > 0));
            bool Same(string where)
            {
                float dt = Time.time-at; string now = RealmStage.Carried(), then = carried.Substring(0, carried.LastIndexOf('}')+1); now = now.Substring(0, now.LastIndexOf('}')+1); bool state = now == then; if (!state) log.AppendLine("  "+Differs(then, now)); bool vital = h.Health >= 60.5f && h.Ult >= .369f, rests = h.Powers.Skills.All(k => k == null || k.Id == null || Mathf.Abs(Mathf.Max(0, rest[k.Id]-dt)-k.Left) < .35f+dt*.05f || k.Left <= rest[k.Id] && k.Left >= rest[k.Id]-dt*2.2f-.35f), form = h.Form == Form.Overdrive ? Mathf.Abs(formLeft-dt-h.FormTime) < .8f : dt > formLeft-1;
                Check($"{where}: level, gear, tasks and money are the same", state); Check($"{where}: health {h.Health:0}, charge {h.Ult:0.00}, form {h.Form} {h.FormTime:0.0} s, resting abilities run on in the being's own time", vital && rests && form); return state && vital && rests && form;
            }
            yield return Jump_(h, v => city = v);
            Check("too far from the gate: refused", Refused(R, "pebble_direct", CrossNo.Far)); Check("a way that begins elsewhere: refused", Refused(R, "pebble_out", CrossNo.Elsewhere));
            h.Teleport(new Vector3(-28, .2f, 68), 0); yield return Wait(.3f); log.AppendLine($"  first drawing of the shaders of the realms: longest frame {R.FirstDraw:0} ms"); yield return Shot("meridian"); carried = RealmStage.Carried(); if (Environment.GetCommandLineArgs().Contains("-nexus-film")) StartCoroutine(Film("realms")); yield return Cross(R, "terraces_in"); Check("Meridian to the Terraces", R.Now.Realm.Id == "terraces"); if (R.Now.Realm.Id != "terraces") yield break; Same("Terraces"); yield return Settle(R); Cam.Pitch = 14; Cam.Yaw = 200; yield return Wait(.6f); yield return Shot("terraces");
            // The same hands work the ground here: take a block, build a wall.
            var T = R.Now.Stage; var me = R.Ready(); var V = T.In(h.transform.position); var spot = new V3(V.X-6, V.Y-1.5f, V.Z-6); for (int y = (int)V.Y+4; y > 2; y--) if (T.World.Grid.Solid((int)spot.X, y, (int)spot.Z)) { spot.Y = y; break; }   // the island is hilly
            var dug = T.World.Do(me, new MatterAsk { Do = MatterDo.Take, At = spot, Radius = 2.4f, Force = 200 }); Check($"ground of the Terraces can be taken ({dug.Cells} cells, {dug.Grams/1e6f:0.0} t, {dug.No})", dug.Ok); yield return Wait(.6f); yield return Shot("terraces_dug"); long bag = R.Doer.Bag.Total;
            h.Teleport(T.Out(32.5f, V.Y+.1f, 34.2f), 0); yield return Wait(.4f); int purse = Game.Profile.Credits; yield return Cross(R, "pebble_in", () => Game.Profile.Earn(5)); Check("Terraces to the Pebble", R.Now.Realm.Id == "pebble"); if (R.Now.Realm.Id != "pebble") yield break; Check($"what is earned while the gate opens comes along ({Game.Profile.Credits-purse} credits, looked twice: {R.Log[R.Log.Count-1].Again})", Game.Profile.Credits == purse+5 && R.Log[R.Log.Count-1].Again); Game.Profile.Spend(5); Same("Pebble"); Check($"matter of an own world stays there beyond the weekly amount ({bag/1e6f:0.0} t dug, {R.Doer.Bag.Total/1e6f:0.0} t carried, {R.Stayed/1e6f:0.0} t stayed)", R.Doer.Bag.Total+R.Stayed == bag && R.Doer.Bag.Total <= 5_000_000);
            yield return Settle(R); Cam.Pitch = 10; Cam.Yaw = 150; yield return Wait(.6f); yield return Shot("pebble"); Cam.Pitch = 34; Cam.Yaw = 30; yield return Wait(.5f); yield return Shot("pebble_down"); var P = R.Now.Stage;
            // Walk along the great circle: down must stay down and the start must come back.
            float pebble = 0; yield return Jump_(h, v => pebble = v); Check($"a jump goes higher: {city:0.0} m in the city, {pebble:0.0} m here", pebble > city*2.2f);
            h.Safe = h.transform.position; var start = P.In(h.transform.position); var turn0 = P.Root.rotation; float way = 0, off = 0, t0 = Time.time, worst = 0, air = 0, flown = 0, stuckT = 0; string took = ""; var stuckAt = start; bool far = false, back = false; var sync = new List<float>(); var last = P.In(h.transform.position); Cam.Yaw = 90; Cam.Pitch = 8; bool shotSide = false, shotFar = false;
            while (Time.time-t0 < 90 && !back)
            {
                Controls.AutoMove = Vector2.up; Controls.Keep("boost", true); Cam.Yaw = 90; // Only who has not got on for half a second jumps. On foot means on foot: flight is counted and fails the check.
                stuckT += Time.deltaTime; if (stuckT > .5f) { if (h.Grounded && (P.In(h.transform.position)-stuckAt).Sqr < 1) { Controls.Press("jump"); leapt++; } stuckT = 0; stuckAt = P.In(h.transform.position); }
                if (h.Flying) { if (flown == 0) took = $"{Time.time-t0:0.0} s, {leapt} jumps before"; flown += Time.deltaTime; } yield return null; var q = P.In(h.transform.position); float step = MathF.Sqrt((q-last).Sqr); way += step; last = q; Vector3 side = h.transform.position-R.Now.At; off = Mathf.Max(off, Mathf.Sqrt(side.x*side.x+side.z*side.z)); worst = Mathf.Max(worst, Time.unscaledDeltaTime); if (!h.Grounded) air += Time.deltaTime;
                float a = Vector3.Angle(new Vector3(q.X, q.Y, q.Z), new Vector3(start.X, start.Y, start.Z)); if (!shotSide && a > 80) { shotSide = true; yield return Shot("pebble_quarter"); } if (!shotFar && a > 165) { far = shotFar = true; yield return Shot("pebble_other_side"); } if (far && a < 20) back = true;
            }
            Controls.LetGo(); realmFilm = false; Check($"once around the Pebble on foot: {way:0} m in {Time.time-t0:0} s, {leapt} jumps over obstacles, {100*(1-air/Mathf.Max(.1f, Time.time-t0)):0} % of the time on the ground, {flown:0.0} s in flight {took}, hero stays within {off*100:0.0} cm of the top, worst frame {worst*1000:0} ms", back && off < 1.5f && flown == 0); yield return Shot("pebble_round");
            // Dig here, so that there is something to find again.
            var q0 = P.In(h.transform.position); var hole = R.Now.Stage.World.Do(R.Ready(), new MatterAsk { Do = MatterDo.Take, At = q0+new V3(0, 0, 0)+Ahead(P, h, 5), Radius = 3, Force = 200 }); Check($"the Pebble can be dug ({hole.Cells} cells, {hole.No})", hole.Ok); yield return Settle(R); yield return Shot("pebble_dug");
            // Save, forget everything, load from the disk.
            // The brass moth mends two points a second, now and then right between loading and looking.
            Game.Profile.Unequip(Slot.Pet); yield return null; yield return null; h.Health = 57; R.Write(); var before = P.In(h.transform.position); int edits = P.World.Grid.Edits; string text = MatterWire.SaveText(P.World); float energy = h.Energy, ult = h.Ult; string bags = R.Doer.Bag.Save(); RealmStage.Close(); yield return null; Check("back in the city with nothing of the realms in memory", !RealmStage.I && MatterStage.All.Count == 0); h.Health = 100; h.Ult = 0; yield return Wait(.5f); yield return Shot("closed");
            R = RealmStage.Open(null); yield return null; string file = Game.SaveFile.Replace(".json", "_realms.json"); var saved = JsonUtility.FromJson<RealmSave>(File.ReadAllText(file)).Tidy(); R.Resume(saved); P = R.Now.Stage; float dist = MathF.Sqrt((P.In(h.transform.position)-before).Sqr); yield return null;
            Check($"loaded: same realm, {dist:0.000} m from the old place, health {h.Health:0}, charge {h.Ult:0.00}, {P.World.Grid.Edits} of {edits} changed cells, bag the same", R.Now.Realm.Id == "pebble" && dist < .05f && Mathf.Abs(h.Health-57) < 2 && Mathf.Abs(h.Ult-ult) < .01f && P.World.Grid.Edits == edits && R.Doer.Bag.Save() == bags && MatterWire.SaveText(P.World).Length == text.Length); yield return Settle(R); yield return Shot("pebble_loaded");
            log.AppendLine($"  save of the realms: {new FileInfo(file).Length} bytes in all, ground of the Pebble {text.Length*3/4} bytes for {edits} cells");
            // What the server refuses.
            var gate = new V3(0, PebbleGround.R+1, 7); h.Teleport(R.Now.At+Vector3.up*40, 0); yield return Wait(.2f); var none = new Hit { Damage = 5, Kind = Element.Blast, Dir = Vector3.forward, Normal = Vector3.up, Point = h.Center }; h.Invulnerable = 0; R.Me.Realm = "pebble"; h.Health -= 3; yield return null; yield return null;
            ToGate(R, h, "pebble_home"); yield return null; Check("straight after a hit: refused", Refused(R, "pebble_home", CrossNo.Fighting)); yield return Wait(.3f); yield return Shot("gate_says_why"); yield return Wait(5.5f); ToGate(R, h, "pebble_home"); yield return null; string home = RealmStage.Carried(); yield return Cross(R, "pebble_home"); Check("Pebble to Meridian", R.Now.Realm.Id == "meridian"); if (R.Now.Realm.Id != "meridian") yield break; Check("everything came home", RealmStage.Carried() == home); Check("gravity, sky and light of the city are back", Mathf.Abs(h.Gravity-1) < .001f && RenderSettings.skybox && !RenderSettings.skybox.shader.name.Contains("Realm")); yield return Wait(1); yield return Shot("home"); float again = 0; yield return Jump_(h, v => again = v); Check($"a jump in the city is as before ({city:0.00} and {again:0.00} m)", Mathf.Abs(again-city) < .25f);
            // Ten more journeys for the numbers.
            for (int i = 0; i < 5; i++) { h.Teleport(new Vector3(28, .2f, 60), 0); yield return Wait(.5f); yield return Cross(R, "pebble_direct"); ToGate(R, h, "pebble_home"); yield return Wait(.3f); yield return Cross(R, "pebble_home"); }
            var s = new StringBuilder("way;first time;ready s;preparing the realm on the main thread ms;worst frame before ms;change ms;writing both saves ms;worst frame of the second after ms;at s\n"); var seen = new HashSet<string>(); foreach (var c in R0.Log.Concat(R.Log)) s.AppendLine($"{c.Way};{(seen.Add(RealmBook.Way(c.Way).To) ? "yes" : "no")};{F(c.Ready)};{F(c.Prepare, 1)};{F(c.WorstBefore, 1)};{F(c.Change, 1)};{F(c.Keep, 1)};{F(c.WorstAfter, 1)};{F(c.WorstAt)}"); Table("crossings", s); log.Append(s);
            Check($"{R.Log.Count} journeys, none failed", R.Log.All(c => c.No == CrossNo.None) && R.Log.Count >= 11); yield return DoorOfTheAtelier(); Check("no errors in the log", errors == bugs);
        }
        float city;
        static V3 Ahead(MatterStage s, Hero h, float m) { var f = s.Root.InverseTransformDirection(h.transform.forward*m+Vector3.down*1.2f); return new V3(f.x, f.y, f.z); }
        static bool Refused(RealmStage R, string way, CrossNo why) { string r = R.Now.Realm.Id; var c = R.Go(way); return c == why && R.Now.Realm.Id == r; }
        static void ToGate(RealmStage R, Hero h, string way) { var t = R.Now.Stage.Root.Find("gate_"+way); if (t) h.Teleport(t.position+t.up*.4f-t.forward*1.4f, 0); }
        /// <summary>A realm chosen in the Atelier like a player does it: the figure arrives there and the panel does not stay in the picture.</summary>
        IEnumerator DoorOfTheAtelier()
        {
            var R = RealmStage.I;
            var h = Game.Hero;
            if (R.Now.Realm.Id != RealmBook.Meridian.Id) { log.AppendLine($"  the door of the Atelier was not tried, the hero is in {R.Now.Realm.Id}"); Check("back in Meridian before the Atelier is opened", false); yield break; }
            h.Teleport(World.On("plaza_center")+Vector3.forward*30, 0);
            yield return Wait(.5f);
            Showroom.I.Enter();
            yield return Until(() => Showroom.Inside, 6);
            yield return Wait(1.5f);
            bool open = Hud.Screen != null;
            PilotDoor.Bot = true;
            Showroom.I.Show(Showroom.I.Entries.First(x => x.Name == "Realm: The Pebble"));
            yield return Until(() => R.Now.Realm.Id == "pebble" && !Showroom.Inside, 20);
            yield return Wait(1);
            PilotDoor.Bot = false;
            Check($"a realm chosen in the Atelier is entered, its panel is closed (screen {Hud.Screen ?? "none"}, in {R.Now.Realm.Id})", open && R.Now.Realm.Id == "pebble" && Hud.Screen == null && !Showroom.Inside && !Controls.Locked);
            yield return Shot("from_the_atelier");
        }
        IEnumerator Jump_(Hero h, Action<float> done) { yield return Until(() => h.Grounded, 6); yield return Wait(.3f); float y = h.transform.position.y, top = 0; Controls.Press("jump"); float t = Time.time; yield return null; yield return null; while (Time.time-t < 12 && (Time.time-t < .4f || !h.Grounded)) { top = Mathf.Max(top, h.transform.position.y-y); yield return null; } done(top); }

        // ================================================================ pilot D
        IEnumerator Matter_()
        {
            var h = Game.Hero; int bugs = errors; h.Teleport(new Vector3(20, .2f, 60), 0); yield return Wait(.5f); RealmStage.Wipe(); var R = RealmStage.Open(null); yield return Cross(R, "yard_in"); Check("the proving ground opens", R.Now.Realm.Id == "yard"); if (R.Now.Realm.Id != "yard") yield break; yield return Settle(R); var S = R.Now.Stage; var W = S.World; var M = MatterTool.I; var D = R.Doer; Look.Hour = 16.2f; Look.Rate = 0;
            bool shoot = Environment.GetCommandLineArgs().Contains("-nexus-film"); if (shoot) StartCoroutine(Film("matter"));
            IEnumerator LookAt(V3 stand, V3 at) { h.Teleport(S.Out(stand), 0); yield return null; yield return null; Vector3 p = S.Out(at); h.Turn(Mathf.DeltaAngle(h.transform.eulerAngles.y, Quaternion.LookRotation(Kit.Flat(p-h.transform.position)).eulerAngles.y)); for (int i = 0; i < 4; i++) { Aim(p); yield return null; } }
            string empty = MatterWire.SaveText(W); long sum = W.Held()+D.Bag.Total;
            yield return LookAt(new V3(-3, .1f, -8), new V3(-12, 7, 6)); yield return Beat(4); yield return Shot("ruin");
            // The tower: four blows at its foot with the ability, by the button.
            int fell = 0; long down = 0; W.Done += a => { fell += a.Fallen.Count; down += a.Fallen.Sum(f => (long)f.Cells.Count); };
            yield return LookAt(new V3(-3, .1f, -3), new V3(-9, 1.5f, 3)); Controls.Press("fire"); yield return Beat(.5f); Check($"the ability breaks the tower wall ({M.Last?.Cells} cells, {M.Last?.Grams/1e6f:0.0} t, {M.Last?.No})", M.Last != null && M.Last.Ok); yield return Shot("first_blow");
            foreach (var p in new[] { new V3(-8.4f, 1, 9), new V3(-12, 1, 2.4f), new V3(-15.6f, 1, 3), new V3(-15.6f, 1, 9), new V3(-12, 1, 9.6f), new V3(-8.4f, 1, 6), new V3(-15.6f, 1, 6), new V3(-10, 1, 2.4f), new V3(-14, 1, 2.4f), new V3(-10, 1, 9.6f), new V3(-14, 1, 9.6f), new V3(-8.4f, 1, 4), new V3(-8.4f, 1, 8) })
            {
                if (fell > 0) break; V3 c = new V3(-12, 0, 6), o = (p-c)*2.0f; yield return LookAt(new V3(c.X+o.X, .1f, c.Z+o.Z), p); M.Break(R, S, S.Out(p), 2.8f); yield return Beat(.45f);
            }
            Check($"the tower loses its hold and comes down in {fell} parts, {down} cells", fell > 0 && down > 60); yield return Beat(.35f); yield return Shot("tower_falls"); yield return Beat(2.2f); yield return Settle(R); yield return LookAt(new V3(-1, .1f, -7), new V3(-12, 2, 6)); yield return Beat(.6f); yield return Shot("tower_down");
            Check("nothing is lost so far", W.Held()+D.Bag.Total == sum);
            // Gather with the button held.
            foreach (var g in W.Heaps.ToArray()) { if (D.Bag.Free < 1000 || !W.Heaps.Contains(g)) continue; yield return LookAt(new V3(g.X+3.5f, g.Y+1.2f, g.Z+3.5f), new V3(g.X+.5f, g.Y+.4f, g.Z+.5f)); Controls.Keep("aim", true); yield return Beat(.35f); Controls.Keep("aim", false); }
            Check($"the rubble is gathered: {D.Bag.Total/1e6f:0.0} t, {W.Heaps.Count} heaps left", D.Bag.Total > 50_000_000); yield return Shot("gathered"); log.AppendLine("  bag: "+D.Bag.Save());
            // A bridge over the gap, from what was the tower.
            M.Matter = Matters.Get("brick").Net; M.Shape = "bridge"; yield return LookAt(new V3(4.5f, .1f, 16.6f), new V3(4.5f, -.3f, 19.2f)); yield return Beat(.8f); yield return Shot("bridge_plan"); Controls.Press("reload"); yield return Beat(.6f); Check($"a bridge stands ({M.Last?.Cells} cells of brick, {M.Last?.No})", M.Last != null && M.Last.Ok && M.Last.Do == MatterDo.Put && M.Last.Cells > 24); yield return Settle(R); yield return Shot("bridge");
            h.Teleport(S.Out(4.5f, .2f, 17), 0); Cam.Yaw = 0; Cam.Pitch = 16; float t = 0; bool dip = false; while (t < 6 && S.In(h.transform.position).Z < 30) { t += Time.deltaTime; Controls.AutoMove = Vector2.up; if (S.In(h.transform.position).Y < -1.5f) dip = true; yield return null; } Controls.LetGo(); Check($"the hero walks over it to the other side (z {S.In(h.transform.position).Z:0.0}, never below the edge: {!dip})", S.In(h.transform.position).Z > 28.5f && !dip); yield return Shot("across");
            // A wall as cover and something for the hand.
            M.Shape = "wall"; yield return LookAt(new V3(2, .1f, -6), new V3(2, .0f, -1)); Controls.Press("reload"); yield return Beat(.7f); Check($"a wall stands ({M.Last?.No})", M.Last != null && M.Last.Ok); yield return Settle(R); yield return Shot("wall");
            var col = new V3(6, 1.2f, 8); yield return LookAt(new V3(6, .1f, 3), col); for (int i = 0; i < 3 && D.Bag["metal"] < 1_000_000; i++) { M.Break(R, S, S.Out(col), 1.6f); yield return Beat(.3f); W.Do(R.Ready(), new MatterAsk { Do = MatterDo.Gather, At = col, Radius = 5 }); h.Change(Form.Overdrive, true); }
            log.AppendLine($"  metal in the bag {D.Bag["metal"]/1e6f:0.0} t, strength {R.Ready().Strength}"); M.Matter = D.Bag["metal"] > 0 ? Matters.Get("metal").Net : Matters.Get("brick").Net; int bare = R.Ready().Strength; Controls.Press("form"); yield return Beat(.8f); var made = M.Held; Check($"a maul is forged from {made?.Def.Id} ({made?.Kilos:0} kg, {made?.Damage:0} damage, {made?.Speed:0.00} blows per second), strength {bare} becomes {R.Ready().Strength}", made != null && R.Ready().Strength > bare); Cam.Yaw = h.transform.eulerAngles.y+150; Cam.Pitch = 6; yield return Beat(.5f); yield return Shot("maul");
            yield return LookAt(new V3(10, .1f, 11.2f), new V3(10, 1.4f, 14.5f)); int cells = W.Grid.Edits; Controls.Press("fire"); yield return Beat(1.8f); Check($"the maul breaks stone ({M.Last?.Cells} cells)", W.Grid.Edits > cells); yield return Shot("maul_blow"); M.Show(null);
            // Heat and cold.
            yield return LookAt(new V3(12, .1f, -4), new V3(15, -.2f, -2)); M.Turn(R, S, S.Out(15, -.4f, -2), Treat.Heat); yield return Beat(.4f); M.Turn(R, S, S.Out(15, -1.4f, -2), Treat.Heat); Check($"heat turns earth to brick ({M.Last?.Cells} cells)", M.Last.Ok); yield return Settle(R); yield return Shot("burnt");
            // Saved and loaded in the middle of the work.
            string mid = MatterWire.SaveText(W); var twin = new MatterWorld("yard", new MatterGrid(Grounds.Get("yard")), RealmBook.Yard.Laws, false); Check($"the changed yard survives saving ({W.Grid.Edits} cells, {mid.Length*3/4} bytes)", MatterWire.LoadText(twin, mid) == null && MatterWire.SaveText(twin) == mid); Check("still nothing lost", W.Held()+D.Bag.Total+D.Things.Sum(q => q.Grams) == sum);
            // Rights: somebody else owns a piece, a gate is nobody's.
            W.Plots.Add(new Plot { Id = "neighbour", Owner = "somebody", X0 = 10, Y0 = -10, Z0 = -14, X1 = 20, Y1 = 20, Z1 = -6 }); h.Teleport(S.Out(12, .2f, -4), 180); yield return null; var no = W.Do(R.Ready(), new MatterAsk { Do = MatterDo.Break, At = new V3(15, -.5f, -10), Radius = 2, Force = 200 }); var gate = W.Do(R.Ready(), new MatterAsk { Do = MatterDo.Break, At = new V3(0, -.5f, -13), Radius = 1, Force = 200 }); Check($"foreign ground and the gate stay whole ({no.No}, {gate.No})", no.No == MatterNo.Forbidden && gate.No == MatterNo.Guarded); W.Plots.Remove(W.Plots.Find("neighbour"));
            foreach (var (name, hour) in new[] { ("day", 12.5f), ("dusk", 19.3f) }) { Look.Hour = hour; yield return Beat(1.2f); yield return View("ground_"+name, S.Out(new V3(-2, 1.7f, -2)), S.Out(new V3(-9, -.6f, 4))); yield return View("yard_"+name, S.Out(new V3(2, 5, -14)), S.Out(new V3(2, 1, 12))); } Look.Hour = 16.2f; yield return Beat(.5f);
            // Everything back.
            yield return LookAt(new V3(-1, .1f, -7), new V3(-12, 5, 6)); double ms = Time.realtimeSinceStartupAsDouble; var (back, left) = W.Restore("owner", d => true); ms = (Time.realtimeSinceStartupAsDouble-ms)*1000; Check($"the place is as before: {back} cells back, {left} left, {W.Grid.Edits} still different, {ms:0} ms", W.Grid.Edits == 0 && left == 0); Check("and the matter is accounted for", W.Held()+D.Bag.Total+D.Things.Sum(q => q.Grams) == sum); yield return Settle(R); yield return Beat(.8f); yield return Shot("restored"); log.AppendLine("  still owed: "+string.Join(", ", W.Debts.Select(d => d.Key+" "+d.Value.Save())));
            realmFilm = false; yield return null; yield return null; Look.Rate = 1/90f; Check("no errors in the log", errors == bugs);
        }

        // ================================================================ techniques compared
        static readonly System.Diagnostics.Stopwatch bench = new System.Diagnostics.Stopwatch();
        static double Took(Action a, int n = 1) { bench.Restart(); for (int i = 0; i < n; i++) a(); bench.Stop(); return bench.Elapsed.TotalMilliseconds/n; }
        readonly FrameTiming[] stamp = new FrameTiming[1]; readonly List<float> busy = new List<float>(), card = new List<float>();
        /// <summary>Work of the main thread and of the graphics card per frame. The length of a frame says nothing here, the bot runs with a limit of 60.</summary>
        IEnumerator Meter(int frames = 120) { busy.Clear(); card.Clear(); for (int i = 0; i < 12; i++) yield return null; for (int i = 0; i < frames; i++) { yield return null; if (FrameTimingManager.GetLatestTimings(1, stamp) == 0) continue; busy.Add((float)stamp[0].cpuMainThreadFrameTime); card.Add((float)stamp[0].gpuFrameTime); } }
        /// <summary>The quiet fifth of all frames. Other programs on this computer only ever make a frame longer.</summary>
        static float Quiet(List<float> l) { if (l.Count == 0) return 0; var s = l.OrderBy(v => v).ToList(); return s[s.Count/5]; }

        IEnumerator MatterBench()
        {
            var h = Game.Hero; int bugs = errors; Vector3 at = new Vector3(-1700, 400, 0); h.Teleport(at+new Vector3(0, 3, -30), 0); h.TakeOff(); Look.Rate = 0; Look.Hour = 14; yield return Wait(2); var root = new GameObject("bench").transform; var draws = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Draw Calls Count"); var setpass = ProfilerRecorder.StartNew(ProfilerCategory.Render, "SetPass Calls Count"); var fl = new List<float>();
            string cpu = $"{SystemInfo.processorType}, {SystemInfo.processorCount} threads, {SystemInfo.graphicsDeviceName}, measured under load beside other work"; log.AppendLine("  "+cpu);
            void Hold() { h.Teleport(at+new Vector3(0, 6, -34), 0); h.TakeOff(); Cam.Pitch = 8; }
            // ---- 1. the same ruin as blocks and as smooth ground
            var s = new StringBuilder("# "+cpu+"\ntechnique;what;value;unit\n"); void Row(string a, string b, double v, string u, int n = 2) { s.AppendLine($"{a};{b};{F(v, n)};{u}"); }
            Hold(); yield return Meter(); long emptyDraws = draws.LastValue; float emptyMs = Quiet(busy), emptyGpu = Quiet(card);
            foreach (bool cubes in new[] { true, false })
            {
                string name = cubes ? "blocks" : "smooth"; var laws = RealmBook.Yard.Laws; var w = new MatterWorld("yard", new MatterGrid(Grounds.Get(cubes ? "yard_blocks" : "yard")), laws, cubes, new MatterRules { Pace = 0 }); var st = MatterStage.Create(name, root, at-Vector3.up*4, w); st.AtOnce = true; st.Budget = 1e9f; st.Load(new V3(0, 0, 0), 80); yield return Until(() => st.Waiting == 0, 30); yield return Wait(.5f); var q = st.Spent; var (bytes, corners, tris, shown) = st.Weight();
                Row(name, "chunks shown", shown, "count", 0); Row(name, "ground of one chunk", q.Make/Math.Max(1, w.Grid.Live), "ms"); Row(name, "corners per shown chunk", corners/(double)shown, "count", 0); Row(name, "triangles per shown chunk", tris/(double)shown, "count", 0); Row(name, "mesh memory per shown chunk", bytes/1024.0/shown, "KB", 1); Row(name, "cells in memory per chunk", 8192/1024.0, "KB", 1);
                Hold(); yield return Meter(); Row(name, "draw calls for the whole ruin, shadows included", draws.LastValue-emptyDraws, "count", 0); Row(name, "main thread per frame, more than an empty sky", Quiet(busy)-emptyMs, "ms"); Row(name, "graphics card per frame, more than an empty sky", Quiet(card)-emptyGpu, "ms"); yield return View("ruin_"+name, at+new Vector3(-6, 7, -30), at+new Vector3(1, 0, 8));
                // Forty blows on the surface, everything in the frame of the blow.
                var d = new Doer { Id = "b", At = new V3(0, 0, 0), Reach = 200, Strength = 250 }; var r = new System.Random(4); for (int i = 0; i < 6; i++) { w.Do(d, new MatterAsk { Do = MatterDo.Break, At = new V3(-34+i*6, -.5f, -34), Radius = 2.2f, Force = 250 }); st.Finish(); } w.Restore("x", _ => true); st.Finish(); yield return null;   // the first calls also pay for compiling
                st.ClearTimes(); var one = new List<float>(); double rules = 0, worst = 0; int blows = 0, cells = 0; long ask = 0, delta = 0; var pen = new BitWriter(256);
                for (int i = 0; i < 40; i++)
                {
                    float x = r.Next(-30, 30)+.5f, z = r.Next(-30, 18)+.5f; int y = 14; while (y > -12 && !w.Grid.Solid((int)MathF.Floor(x), y, (int)MathF.Floor(z))) y--; var a = MatterWire.Rounded(new MatterAsk { Do = MatterDo.Break, At = new V3(x, y+.5f, z), Radius = 2.2f, Force = 250, Seq = (uint)i+1 }); MatterAnswer ans = null; double t1 = Took(() => ans = w.Do(d, a)); if (!ans.Ok) continue; blows++; rules += t1; cells += w.History.Last.Cells.Count; pen.Reset(); MatterWire.Write(pen, a); ask += pen.Length; delta += MatterWire.Delta(w.History.Last, cubes).Length; double t2 = Took(() => st.Finish()); worst = Math.Max(worst, t1+t2); one.Add((float)(t1+t2)); yield return null;
                }
                q = st.Spent; Row(name, "cells changed per blow of 2.2 m", cells/(double)blows, "count", 0); Row(name, "rules per blow (rights, hold, history)", rules/blows, "ms"); Row(name, "chunks redrawn per blow", q.Chunks/(double)blows, "count", 1); Row(name, "copy per chunk", q.Copy/q.Chunks, "ms", 3); Row(name, "mesh per chunk", q.Mesh/q.Chunks, "ms", 3); Row(name, "upload per chunk", q.Upload/q.Chunks, "ms", 3); Row(name, "collider per chunk", q.Bake/q.Chunks, "ms", 3); Row(name, "assign per chunk", q.Assign/q.Chunks, "ms", 3); Row(name, "whole blow at once on the main thread, median", Median(one), "ms"); Row(name, "whole blow at once on the main thread, worst", worst, "ms");
                Row(name, "network: request", ask/(double)blows, "bytes", 0); Row(name, "network: changed cells", delta/(double)blows, "bytes", 0); byte[] save = MatterWire.Save(w); Row(name, "save after all blows", save.Length, "bytes", 0); Row(name, "save per changed cell", save.Length/(double)w.Grid.Edits, "bytes");
                // The same with worker threads: what the main thread still feels.
                st.AtOnce = false; st.Budget = 2; float peak = 0; var wait = new List<float>(); for (int i = 0; i < 25; i++) { float x = r.Next(-30, 30)+.5f, z = r.Next(-30, 18)+.5f; int y = 14; while (y > -14 && !w.Grid.Solid((int)MathF.Floor(x), y, (int)MathF.Floor(z))) y--; bench.Restart(); w.Do(d, new MatterAsk { Do = MatterDo.Break, At = new V3(x, y+.5f, z), Radius = 2.2f, Force = 250 }); float t0 = Time.realtimeSinceStartup; int n = 0; while (st.Waiting > 0 && n++ < 200) { yield return null; } wait.Add((Time.realtimeSinceStartup-t0)*1000); peak = Mathf.Max(peak, Time.unscaledDeltaTime*1000); } Row(name, "with worker threads: blow to finished picture and collider, median", Median(wait), "ms", 0);
                double turn = 0; for (int i = 0; i < 60; i++) { st.Root.rotation = Quaternion.Euler(i*.1f, 0, 0); turn += Took(Physics.SyncTransforms); yield return null; } Row(name, $"physics: turning all {shown} colliders as one body", turn/60, "ms", 3); st.Root.rotation = Quaternion.identity; Physics.SyncTransforms();
                double rays = Took(() => { for (int i = 0; i < 2000; i++) Physics.Raycast(at+new Vector3(r.Next(-40, 40), 30, r.Next(-40, 40)), Vector3.down, 80, L.Sight); }); Row(name, "2000 rays against the ground", rays, "ms");
                double all = Took(() => w.Restore("x", _ => true)); Row(name, "restore of everything", all, "ms"); Check($"{name}: restored", w.Grid.Edits == 0); Destroy(st.gameObject); yield return Wait(.3f);
            }
            // ---- 2. prepared pieces
            foreach (int n in new[] { 30, 60, 150, 400 })
            {
                string name = "pieces "+n; var floor = GameObject.CreatePrimitive(PrimitiveType.Cube); floor.transform.SetParent(root); floor.transform.position = at+Vector3.down*4.5f; floor.transform.localScale = new Vector3(60, 1, 60); { var fm = floor.GetComponent<MeshFilter>(); fm.mesh.SetColors(Enumerable.Repeat(new Color32(120, 130, 100, 0), fm.mesh.vertexCount).ToArray()); fm.mesh.SetUVs(0, new Vector2[fm.mesh.vertexCount]); floor.GetComponent<MeshRenderer>().sharedMaterial = MatterStage.Dress(false); } var f = MatterFracture.Create(root, at+Vector3.down*4, new Vector3(12, 6, 1), n, 7, "brick"); Hold(); yield return Meter(20); long before = draws.LastValue; var (b, c, t) = f.Weight();
                Row(name, "cutting, once and beforehand", f.CutMs, "ms", 1); Row(name, "mesh memory", b/1024.0, "KB", 1); Row(name, "triangles", t, "count", 0);  int loose = 0; Row(name, "blow of 2.2 m on the main thread", Took(() => loose = f.Hit(at+new Vector3(0, -2.4f, 0), 2.2f, 7)), "ms"); Row(name, "pieces that come loose", loose, "count", 0); yield return null; yield return null; yield return null; Row(name, "draw calls broken, more than whole", draws.LastValue-before, "count", 0);
                if (n == 150) yield return View("ruin_pieces_hit", at+new Vector3(-5, 1, -11), at+Vector3.down*1.5f); var step = new List<float>(); var mode = Physics.simulationMode; Physics.simulationMode = SimulationMode.Script; int still = -1; for (int i = 0; i < 300; i++) { step.Add((float)Took(() => Physics.Simulate(.02f))); if (still < 0 && i > 20 && f.Awake_ == 0) still = i; if (i%5 == 0) yield return null; } Physics.simulationMode = mode; Row(name, "physics step while they fall, mean of the first 50", step.Take(50).Average(), "ms"); Row(name, "physics step, worst", step.Max(), "ms"); Row(name, "seconds until all sleep (-1: not within 6)", still < 0 ? -1 : still*.02, "s", 1);
                var (now, rest) = f.Bytes; Row(name, "network: which pieces are loose", now, "bytes", 0); Row(name, "network: where they came to rest", rest, "bytes", 0); if (n == 150) yield return View("ruin_pieces", at+new Vector3(-5, 1, -11), at+Vector3.down*1.5f); f.Restore(); Destroy(f.gameObject); Destroy(floor); yield return Wait(.3f);
            }
            Table("techniques", s); log.Append(s);

            // ---- 3. many blocks: single objects, instancing, merged chunks
            s = new StringBuilder("# "+cpu+"\nblocks;how;main thread per frame ms;graphics card per frame ms;draw calls;set pass calls\n"); var cube = GameObject.CreatePrimitive(PrimitiveType.Cube); var box = cube.GetComponent<MeshFilter>().sharedMesh; Destroy(cube); var stone = new Material(Resources.Load<Material>("Pilots/cubes_instanced")) { enableInstancing = true }; int[] many = { 1000, 10000, 50000 };
            var white = Instantiate(box); white.SetColors(Enumerable.Repeat(new Color32(170, 165, 175, 0), white.vertexCount).ToArray());
            foreach (int n in many) foreach (string how in new[] { "objects", "instanced", "chunks", "chunks far, two metre cells" })
            {
                if (how == "objects" && n > 10000) continue; int side = Mathf.CeilToInt(Mathf.Pow(n*4, 1/3f)); var r = new System.Random(1); var p = new List<Vector3>(); for (int y = 0; y < side && p.Count < n; y++) for (int z = 0; z < side && p.Count < n; z++) for (int x = 0; x < side && p.Count < n; x++) if (r.Next(4) == 0) p.Add(new Vector3(x-side/2, y-side/2, z)); var group = new GameObject("many").transform; group.SetParent(root); group.position = at; bool run = true;
                if (how == "objects") foreach (var v in p) { var g = new GameObject("b"); g.transform.SetParent(group, false); g.transform.localPosition = v; g.AddComponent<MeshFilter>().sharedMesh = white; g.AddComponent<MeshRenderer>().sharedMaterial = stone; }
                else if (how == "instanced") { var parts = p.Select((v, i) => (v, i)).GroupBy(q => q.i/511).Select(q => q.Select(k => Matrix4x4.Translate(at+k.v)).ToArray()).ToList(); IEnumerator Draw() { var rp = new RenderParams(stone) { shadowCastingMode = ShadowCastingMode.On, receiveShadows = true, worldBounds = new Bounds(at, Vector3.one*400) }; while (run) { foreach (var m in parts) Graphics.RenderMeshInstanced(rp, white, 0, m); yield return null; } } StartCoroutine(Draw()); }
                else { bool half = how != "chunks"; var g = new MatterGrid(new MeadowGround(4, -4, 5, true)); if (half) { var set = new HashSet<(int, int, int)>(); foreach (var v in p) set.Add((Mathf.FloorToInt(v.x/2), Mathf.FloorToInt(v.y/2), Mathf.FloorToInt(v.z/2))); foreach (var (x, y, z) in set) g.Set(x, y, z, 3); } else foreach (var v in p) g.Set((int)v.x, (int)v.y, (int)v.z, 3); var w = new MatterWorld("m", g, new Laws { Shapes = true }, true); var st = MatterStage.Create("m", group, at, w); st.AtOnce = true; st.Budget = 1e9f; if (half) st.Root.localScale = Vector3.one*2; st.Finish(); }
                h.Teleport(at+new Vector3(0, 0, -side*1.1f-8), 0); h.TakeOff(); Cam.Pitch = 0; yield return Meter(); s.AppendLine($"{n};{how};{F(Quiet(busy))};{F(Quiet(card))};{draws.LastValue-emptyDraws};{setpass.LastValue}"); yield return View($"many_{n}_"+how.Split(' ', ',')[0]+(how.Contains("far") ? "_far" : ""), at+new Vector3(side*.7f, side*.5f, -side*.9f), at+Vector3.forward*side*.4f, 640, 400); Color32 mid = cell.GetPixels32()[640*200+320], sky = cell.GetPixels32()[640*396+4]; Check($"{n} {how}: they are drawn", Math.Abs(mid.r-sky.r)+Math.Abs(mid.g-sky.g)+Math.Abs(mid.b-sky.b) > 30); run = false; Destroy(group.gameObject); yield return Wait(.3f);
            }
            Table("many_blocks", s); log.Append(s);

            // ---- 4. an endless ground that comes and goes while one flies over it
            s = new StringBuilder($"# {cpu}, view radius 96 m, {MatterStage.Hands} chunks in work at once, 2 ms of the main thread per frame\nspeed m/s;chunks made per second;most waiting;main thread per frame ms;longest frame ms;chunks at once;mesh memory MB;ground complete ahead\n");
            foreach (float speed in new[] { 7f, 40f, 120f, 340f })
            {
                var w = new MatterWorld("endless", new MatterGrid(new MeadowGround(100000, -1, 3, false)), new Laws { Shapes = true }, false); var st = MatterStage.Create("endless", root, at+Vector3.down*20, w); Vector3 c = Vector3.zero; bool In(int x, int y, int z, float r) { float dx = x*16+8-c.x, dz = z*16+8-c.z; return dx*dx+dz*dz < r*r && y >= -1 && y < 3; } st.Wanted = (x, y, z) => In(x, y, z, 112); st.Load(new V3(0, 0, 0), 96); yield return Until(() => st.Waiting == 0, 30); int made0 = st.Spent.Chunks, most = 0, holes = 0, n = 0; fl.Clear(); busy.Clear(); float t = 0; while (t < 5) { t += Time.unscaledDeltaTime; c.z += speed*Time.unscaledDeltaTime; st.Root.position = at+Vector3.down*20-c; if (n%4 == 0) { st.Load(new V3(c.x, 8, c.z), 96); st.Trim(12); } n++; most = Mathf.Max(most, st.Waiting); Physics.SyncTransforms(); if (!Physics.Raycast(at+new Vector3(0, 60, 48), Vector3.down, 120, L.Sight)) holes++; fl.Add(Time.unscaledDeltaTime*1000); if (FrameTimingManager.GetLatestTimings(1, stamp) > 0) busy.Add((float)stamp[0].cpuMainThreadFrameTime); yield return null; } var (mb, _, _, shown) = st.Weight(); s.AppendLine($"{F(speed, 0)};{F((st.Spent.Chunks-made0)/t, 0)};{most};{F(Quiet(busy), 1)};{F(fl.Max(), 1)};{shown};{F(mb/1048576.0, 1)};{(holes == 0 ? "yes" : $"no, {holes*100/n} % of frames with a hole 48 m ahead")}"); if (speed == 40) { h.Teleport(at+new Vector3(0, 6, 0), 0); h.TakeOff(); Cam.Pitch = 14; yield return Wait(.6f); yield return View("endless", at+new Vector3(0, 14, 0), at+new Vector3(0, -2, 60)); } Destroy(st.gameObject); yield return Wait(.4f);
            }
            Table("streaming", s); log.Append(s);

            // ---- 5. simulation instead of matter
            s = new StringBuilder("# "+cpu+"\nwhat;cells;edge of a cell on a planet of 6000 km radius km;one step ms;strike ms;save bytes\n"); foreach (int n in new[] { 16, 32, 64, 128, 256 }) { Globe g = null; double make = Took(() => g = new Globe(n, 5)); for (int i = 0; i < 60; i++) g.Step(); double st = Took(g.Step, 20), hit = Took(() => g.Strike(.3f, .5f, .8f, .3f, 3000)); byte[] sv = g.Save(); s.AppendLine($"planet;{g.Count};{F(Math.Sqrt(4*Math.PI*6000.0*6000/g.Count), 0)};{F(st, 3)};{F(hit)};{sv.Length}"); yield return null; }
            foreach (int n in new[] { 16, 32, 64 }) { var a = new int[n*n*n]; var b = new int[n*n*n]; void Step() { for (int y = 1; y < n-1; y++) for (int z = 1; z < n-1; z++) for (int x = 1; x < n-1; x++) { int i = x+n*(z+n*y); b[i] = (a[i]*2+a[i-1]+a[i+1]+a[i-n]+a[i+n]+a[i-n*n]+a[i+n*n]) >> 3; } (a, b) = (b, a); } s.AppendLine($"heat in a cube of 64 m with cells of {64/n} m;{n*n*n};;{F(Took(Step, 30), 3)};;"); yield return null; } Table("simulation", s); log.Append(s); yield return Planet(root, at);
            draws.Dispose(); setpass.Dispose(); Destroy(root.gameObject); Look.Rate = 1/90f; Check("no errors in the log", errors == bugs);
        }
        /// <summary>Gentle hills without end, or nothing at all.</summary>
        sealed class MeadowGround : IGround
        {
            readonly int size, low, high; readonly bool empty; public MeadowGround(int size, int low, int high, bool empty) { this.size = size; this.low = low; this.high = high; this.empty = empty; } public string Id => "meadow"; public int Version => 1; public (int x, int y, int z) Low => (-size, low, -size); public (int x, int y, int z) High => (size, high, size); static readonly byte a = Matters.Get("mycel").Net, b = Matters.Get("slate").Net;
            public void Fill(int cx, int cy, int cz, byte[] id, byte[] fill) { if (empty) return; for (int z = 0; z < 16; z++) for (int x = 0; x < 16; x++) { float px = cx*16+x, pz = cz*16+z, top = Globe.Noise(px*.021f, 0, pz*.021f, 1)*26+Globe.Noise(px*.08f, 3, pz*.08f, 2)*6; for (int y = 0; y < 16; y++) { float f = (top-cy*16-y)*255; if (f <= 0) break; int i = MatterGrid.At(x, y, z); id[i] = top-cy*16-y < 2.5f ? a : b; fill[i] = (byte)Math.Min(255f, Math.Max(1f, f)); } } }
        }
        /// <summary>The planet of numbers as a ball: before, struck, a hundred days later.</summary>
        IEnumerator Planet(Transform root, Vector3 at)
        {
            var g = new Globe(96, 11); for (int i = 0; i < 900; i++) g.Step(); var mat = new Material(Kit.Sh("Voxel")); var go = new GameObject("planet"); go.transform.SetParent(root); go.transform.position = at; var f = go.AddComponent<MeshFilter>(); go.AddComponent<MeshRenderer>().sharedMaterial = mat; Game.Hero.Teleport(at+new Vector3(0, -2, -30), 0); Game.Hero.TakeOff(); Cam.Pitch = -3;
            Mesh Ball() { var v = new List<Vector3>(); var n = new List<Vector3>(); var c = new List<Color32>(); var uv = new List<Vector2>(); var ix = new List<int>(); int N = g.N; var own = new Vector3[g.Count]; for (int i = 0; i < g.Count; i++) { g.Direction(i, out float x, out float y, out float z); own[i] = new Vector3(x, y, z); }
                // Every side reaches one field over its edge and takes the values of the neighbour there.
                int W = N+2; var dir = new Vector3[6*W*W]; for (int face = 0; face < 6; face++) for (int y = 0; y < W; y++) for (int x = 0; x < W; x++) { int cx = Mathf.Clamp(x-1, 0, N-1), cy = Mathf.Clamp(y-1, 0, N-1), dx = x-1-cx, dy = y-1-cy; Vector3 O(int a, int b) => own[a+N*(b+N*face)]; dir[x+W*(y+W*face)] = (O(cx, cy)+(dx == 0 ? Vector3.zero : O(cx, cy)-O(cx-dx, cy))+(dy == 0 ? Vector3.zero : O(cx, cy)-O(cx, cy-dy))).normalized; }
                for (int e = 0; e < dir.Length; e++) { int i = g.At(dir[e].x, dir[e].y, dir[e].z); float high = Mathf.Max(g.Rock[i], g.Rock[i]+g.Water[i]/1000f); v.Add(dir[e]*(9+high*.00016f)); n.Add(dir[e]); uv.Add(Vector2.one*.5f); float w = g.Water[i]/1000f, life = g.Life[i]/1000f, hot = Mathf.Clamp01(g.Wound[i]/40f); Color k = w > 60 ? Color.Lerp(new Color(.24f, .62f, .74f), new Color(.08f, .20f, .46f), w/2500) : g.Heat[i] < 0 ? new Color(.92f, .94f, .98f) : Color.Lerp(Color.Lerp(new Color(.80f, .62f, .44f), new Color(.52f, .44f, .46f), g.Rock[i]/2500f), new Color(.36f, .60f, .34f), life); k = Color.Lerp(k, new Color(1, .36f, .10f), hot); k.a = hot; c.Add(k); } for (int face = 0; face < 6; face++) for (int y = 0; y+1 < W; y++) for (int x = 0; x+1 < W; x++) { int i = x+W*(y+W*face); var a = Vector3.Dot(Vector3.Cross(dir[i+1]-dir[i], dir[i+W]-dir[i]), dir[i]) > 0; if (a) ix.AddRange(new[] { i, i+1, i+W, i+1, i+W+1, i+W }); else ix.AddRange(new[] { i, i+W, i+1, i+1, i+W, i+W+1 }); } var m = new Mesh { indexFormat = IndexFormat.UInt32 }; m.SetVertices(v); m.SetNormals(n); m.SetColors(c); m.SetUVs(0, uv); m.SetTriangles(ix, 0); m.RecalculateNormals(); m.RecalculateBounds(); return m; }
            f.sharedMesh = Ball(); yield return Wait(.8f); yield return View("planet_1", at+new Vector3(6, 7, -24), at); Vector3 to = (Cam.Position-at).normalized; go.transform.rotation = Quaternion.identity; g.Strike(to.x+.25f, to.y+.2f, to.z, .34f, 9000); f.sharedMesh = Ball(); yield return Wait(.4f); yield return View("planet_2", at+new Vector3(6, 7, -24), at); for (int i = 0; i < 2400; i++) { g.Step(); if (i%200 == 0) yield return null; } f.sharedMesh = Ball(); yield return Wait(.4f); yield return View("planet_3", at+new Vector3(6, 7, -24), at);
        }

        // ================================================================ far from the origin
        IEnumerator FarOut()
        {
            int bugs = errors; const int Layer_ = 30; Look.Rate = 0; Look.Hour = 15; yield return Wait(1); float[] far = { 0, 0, 1000, 2000, 5000, 10000, 20000, 50000, 100000, 200000, 500000, 1000000 }; var s = new StringBuilder("# steps of the floats, a walk of 5 m with the character controller at 60 steps per second, a stack of five boxes after 3 s, and one picture against the same picture at the origin\ndistance m;smallest step mm;walk error mm;uneven steps %;stack drift mm;stack stands;twenty dice of 10 cm: still lying on the ground;speed of the dice at rest mm/s;picture mean difference 0-255;pixels off by more than 16 %\n"); Color32[] zero = null; Eye(960, 540, 60); eye.cullingMask = 1 << Layer_; eye.GetComponent<UniversalAdditionalCameraData>().renderPostProcessing = false; eye.clearFlags = CameraClearFlags.SolidColor; eye.backgroundColor = new Color(.5f, .6f, .7f); var sheet = new Sheet(4, 3, 960, 540); int k = 0; var keepSim = Physics.simulationMode; int firstWalk = -1, firstLook = -1;
            foreach (float d in far)
            {
                var o = new Vector3(d, 3000, 0); var root = new GameObject("far").transform; root.position = o; var mat = MatterStage.Dress(false); GameObject B(Vector3 p, Vector3 size, Quaternion? r = null) { var g = GameObject.CreatePrimitive(PrimitiveType.Cube); g.layer = Layer_; g.transform.SetParent(root, false); g.transform.localPosition = p; g.transform.localScale = size; if (r.HasValue) g.transform.localRotation = r.Value; var m = Instantiate(g.GetComponent<MeshFilter>().sharedMesh); m.SetColors(Enumerable.Repeat(new Color32(200, 180, 160, 0), m.vertexCount).ToArray()); m.SetUVs(0, new Vector2[m.vertexCount]); g.GetComponent<MeshFilter>().sharedMesh = m; g.GetComponent<MeshRenderer>().sharedMaterial = mat; return g; }
                B(new Vector3(0, -.5f, 0), new Vector3(30, 1, 30)); for (int i = 0; i < 9; i++) B(new Vector3(-6+i*1.5f, .5f+i%3*.3f, 5+i%2), new Vector3(.8f, 1+i%3*.6f, .8f), Quaternion.Euler(0, i*17, 0)); for (int i = 0; i < 20; i++) B(new Vector3(-7+i*.7f, 1.6f, 8), new Vector3(.05f, 3.2f, .05f));
                eye.transform.SetPositionAndRotation(o+new Vector3(-3, 2.4f, -5), Quaternion.Euler(12, 18, 0)); yield return Wait(.5f); yield return Snap(); yield return Snap(); yield return Snap(); var px = cell.GetPixels32(); if (zero == null) zero = px; double diff = 0; int off = 0; for (int i = 0; i < px.Length; i++) { int e = Math.Abs(px[i].r-zero[i].r)+Math.Abs(px[i].g-zero[i].g)+Math.Abs(px[i].b-zero[i].b); diff += e/3.0; if (e > 48) off++; } diff /= px.Length; double share = off*100.0/px.Length; if (k < 12) sheet.Put(k%4, k++/4, cell);
                // a walk
                var w = new GameObject("walker"); w.transform.position = o+new Vector3(-2, .05f, -3); var cc = w.AddComponent<CharacterController>(); cc.height = 1.8f; cc.radius = .34f; cc.center = Vector3.up*.92f; cc.skinWidth = .04f; cc.minMoveDistance = 0; Physics.SyncTransforms(); for (int i = 0; i < 10; i++) cc.Move(Vector3.down*.02f);
                var xs = new List<float>(); w.transform.position = o+new Vector3(-6, .05f, -3); Physics.SyncTransforms(); Vector3 from = w.transform.position; for (int i = 0; i < 300; i++) { var p0 = w.transform.position; cc.Move(new Vector3(1/60f, -.01f, 0)); xs.Add(w.transform.position.x-p0.x); } float along = w.transform.position.x-from.x, uneven = Mathf.Sqrt(xs.Sum(v => (v-1/60f)*(v-1/60f))/xs.Count)*60*100, err = Mathf.Abs(along-5)*1000; Destroy(w);
                // a stack
                var stack = new List<Rigidbody>(); for (int i = 0; i < 5; i++) { var g = B(new Vector3(4, .5f+i*1.001f, -2), Vector3.one); g.AddComponent<Rigidbody>().mass = 50; stack.Add(g.GetComponent<Rigidbody>()); } Physics.simulationMode = SimulationMode.Script; var dice = new List<Rigidbody>(); for (int i = 0; i < 20; i++) { var g = B(new Vector3(-8+i*.45f, 1+i%4*.3f, -6), Vector3.one*.1f, Quaternion.Euler(i*31, i*57, 0)); g.AddComponent<Rigidbody>().mass = 1; dice.Add(g.GetComponent<Rigidbody>()); } for (int i = 0; i < 150; i++) Physics.Simulate(.02f); int lie = dice.Count(b => { float y = b.transform.localPosition.y; return y > .03f && y < .13f; }); float rest = dice.Average(b => b.linearVelocity.magnitude)*1000; Physics.simulationMode = keepSim; Physics.SyncTransforms(); float drift = 0; bool stands = true; for (int i = 0; i < 5; i++) { var q = stack[i].transform.localPosition; drift = Mathf.Max(drift, new Vector2(q.x-4, q.z+2).magnitude*1000); if (Mathf.Abs(q.y-.5f-i) > .1f) stands = false; }
                float grain = d == 0 ? 0 : (BitConverter.ToSingle(BitConverter.GetBytes(BitConverter.ToInt32(BitConverter.GetBytes(d), 0)+1), 0)-d)*1000; s.AppendLine($"{F(d, 0)};{F(grain, 3)};{F(err, 1)};{F(uneven, 1)};{F(drift, 1)};{(stands ? "yes" : "no")};{lie};{F(rest, 1)};{F(diff)};{F(share, 1)}"); if (firstWalk < 0 && uneven > 5) firstWalk = (int)d; if (firstLook < 0 && share > 1) firstLook = (int)d; Destroy(root.gameObject); yield return null;
            }
            sheet.Save("far_pictures"); Table("far_from_origin", s); log.Append(s); log.AppendLine($"  steps of a walk get uneven by more than 5 % from {firstWalk} m, the picture differs in more than 1 % of its pixels from {firstLook} m"); Check("the test ran at all distances", errors == bugs); Look.Rate = 1/90f;
        }
#endif
    }
}
