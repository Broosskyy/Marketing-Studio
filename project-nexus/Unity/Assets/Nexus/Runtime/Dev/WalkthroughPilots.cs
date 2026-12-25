#if !NEXUS_SIM
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Parts "pilota", "pilotb", "pilotf" and "pilotg": the pilots of the multiverse. Everything goes through the same doors as the player (Want, Jump, Cast), nothing is set to the
    /// result it should have. Lines that begin with "=" are measured numbers. With -nexus-film the part also writes its pictures for a video.
    /// </summary>
    public sealed partial class Walkthrough
    {
        IEnumerator PilotPart(string p) => p == "pilota" ? PilotA() : p == "pilotb" ? PilotB() : p == "pilote" ? PilotE() : p == "pilotf" ? PilotF() : p == "pilotg" ? PilotG() : null;
        static PilotField PF => PilotField.I;
        void Value(string s) { log.AppendLine("=     "+s); Debug.Log("[walk] = "+s); }
        static string N(float v, string f = "0.00") => v.ToString(f, System.Globalization.CultureInfo.InvariantCulture);

        // ---- film: every picture at a fixed step of game time, however long the PC needs for it
        bool pilotFilm; int reel; string reelName; const int Rate = 30;
        void Roll(string name)
        {
            if (!Environment.GetCommandLineArgs().Contains("-nexus-film")) return; if (pilotFilm) { Cut(); } reelName = Path.Combine(outDir, "film_"+name); if (Directory.Exists(reelName)) Directory.Delete(reelName, true); Directory.CreateDirectory(reelName); pilotFilm = true; reel = 0; PilotCam.Film = true; Time.captureDeltaTime = 1f/Rate; StartCoroutine(Rolling());
        }
        void Cut() { pilotFilm = PilotCam.Film = false; Time.captureDeltaTime = 0; }
        IEnumerator Rolling()
        {
            string dir = reelName; var end = new WaitForEndOfFrame(); var t = new Texture2D(Screen.width, Screen.height, TextureFormat.RGB24, false);
            while (pilotFilm && dir == reelName) { yield return end; if (!pilotFilm || dir != reelName) break; t.ReadPixels(new Rect(0, 0, Screen.width, Screen.height), 0, 0); t.Apply(false); File.WriteAllBytes(Path.Combine(dir, $"{reel++:00000}.jpg"), t.EncodeToJPG(88)); } Destroy(t);
        }
        /// <summary>Game time, so that a film and a normal run do the same.</summary>
        static IEnumerator Pass(float s) { yield return new WaitForSeconds(s); }
        IEnumerator For(float s, Action<float> each) { for (float t = 0; t < s; t += Time.deltaTime) { each(t); yield return null; } }
        IEnumerator Till(Func<bool> f, float max) { for (float t = 0; t < max && !f(); t += Time.deltaTime) yield return null; }

        IEnumerator OpenPilot(string which)
        {
            PilotPanel.Hands = false; if (PF) { PF.Setup(which); yield return Pass(.6f); yield break; }
            
            // The way a player takes: Atelier, entry, stage.
            if (which == "a") { Showroom.I.Enter(); yield return Until(() => Showroom.Inside, 6); yield return Wait(1.5f); var e = Showroom.I.Entries.Where(x => x.Name.StartsWith("Pilot:")).ToArray(); Check("the Atelier lists the five pilots", e.Length == 5); PilotDoor.Bot = true; if (e.Length > 0) e[0].Run(); } else PilotDoor.Open(which); yield return Until(() => PF && PF.Mine, 12); yield return Wait(1.5f); Check("the pilot "+which+" opens", PF && PF.Mine && PF.Pilot == which); Check("the hero of the game waits outside and is not lost", Game.Hero && !Game.Hero.enabled);
        }
        IEnumerator ClosePilot()
        {
            Cut(); PF.Leave(); yield return Until(() => !PilotField.Inside, 6); yield return Wait(1); var h = Game.Hero; Check("leaving gives the hero, the view and the sky back", !PilotField.Inside && h.enabled && Cam.View.nearClipPlane > .05f && (h.transform.position-new Vector3(-900, 240, -1500)).magnitude > 200); PilotPanel.Hands = true;
        }
        static void View_(Vector3 at, Vector3 to, float fov) { PF.Eye.At = at; PF.Eye.To = to; PF.Eye.Fov = fov; }
        static void Free_(PilotBody b, float yaw, float pitch) { PF.Eye.At = null; PF.Eye.Take(b); Cam.Yaw = yaw; Cam.Pitch = pitch; }
        static PilotBody Who(string name) => PF.Bodies_.Find(b => b.Being.Name == name);
        static Vector3 Spot(float x, float z) { var p = PF.transform.position+new Vector3(x, 0, z); p.y = PF.Ground.Height(p)+.03f; return p; }
        /// <summary>Share of the picture height a body fills.</summary>
        static float Share(PilotBody b) { var v = Cam.View; Vector3 a = v.WorldToViewportPoint(b.transform.position), c = v.WorldToViewportPoint(b.transform.position+Vector3.up*b.Height*(b.Low ? .3f : 1)); return Mathf.Abs(c.y-a.y); }

        // ---- A: one base, beings that have nothing in common
        IEnumerator PilotA()
        {
            yield return OpenPilot("a"); var all = PF.Bodies_.ToList();
            Check("at least five completely different beings stand on one field", all.Count >= 5 && all.Select(b => b.Being.Is.Id).Distinct().Count() == all.Count); Check("all of them are the same class with another plan", all.All(b => b.GetType() == typeof(PilotBody)) && all.Select(b => b.Plan.Id).Distinct().Count() == all.Count); Check("every body has its own look", all.Select(b => b.Figure.GetType()).Distinct().Count() == all.Count);
            foreach (var b in all) { var r = b.GetComponentsInChildren<Renderer>().Concat(b.Figure.Space.GetComponentsInChildren<Renderer>()).Where(x => x.enabled).ToArray(); int tris = r.Sum(x => { var mf = x.GetComponent<MeshFilter>(); var m = x is SkinnedMeshRenderer s ? s.sharedMesh : mf ? mf.sharedMesh : null; long n = 0; if (m) for (int i = 0; i < m.subMeshCount; i++) n += m.GetIndexCount(i)/3; return (int)n; }); Value($"{b.Being.Name}: {b.Being.Is.Id}, {N(b.Height)} m, {N(b.Mass, "0.#")} kg, {b.Being.Is.Stuff}, run {N(b.Plan.Move.Run, "0.0")} m/s, sockets {b.Being.Plan.Id} {Sockets.Of(b.Plan).Count()}, abilities {string.Join(" ", b.Being.Abilities)}, renderers {r.Length}, triangles {tris}"); }
            View_(new Vector3(0, 1.75f, -9.2f), new Vector3(0, 1.12f, 0), 46); PilotPanel.Text = false; yield return Pass(1.2f); yield return Shot("lineup"); View_(new Vector3(-7.5f, 1.3f, -4.2f), new Vector3(-1.5f, 1.0f, 0), 34); yield return Pass(.2f); yield return Shot("lineup_side");
            foreach (var b in all) { float h = Mathf.Max(.45f, b.Height); View_(b.transform.localPosition+new Vector3(-h*.55f, h*.72f, -h*2.1f), b.transform.localPosition+Vector3.up*b.Height*.52f, 36); yield return Pass(.15f); yield return Shot("portrait_"+b.Being.Name); }
            // Everybody runs, jumps, is hit and answers. The others stand aside.
            Roll("a"); int n = 0;
            foreach (var b in all)
            {
                foreach (var x in all) if (x != b) x.Put(Spot(-19+all.IndexOf(x)*2.2f, -20), 0); PF.Be(b); b.Restore(); b.Put(Spot(-6, -3), 90); float h = Mathf.Max(.5f, b.Height); b.Foe = null; b.Fastest = 0; Vector3 from = b.transform.position;
                View_(new Vector3(-4, h*.9f, -3-h*3.1f), new Vector3(-4, h*.5f, -3), 40); bool shot = false; yield return For(1.5f, t => { b.Want = Vector3.right; b.Run = false; b.Aim = b.Center+Vector3.right*9; float x = b.transform.localPosition.x+h*.25f; View_(new Vector3(x, h*.9f, -3-h*3.1f), new Vector3(x, h*.5f, -3), 40); if (t > 1.1f && !shot) { shot = true; StartCoroutine(Shot("move_"+b.Being.Name)); } });
                float went = Kit.Flat(b.transform.position-from).magnitude; float speed = Kit.Flat(b.V).magnitude; Check($"{b.Being.Name} moves in its own way", went > b.Plan.Move.Run*.7f); b.Want = Vector3.zero; b.Jump = true; float low = b.transform.position.y, high = low; bool up = false; b.Hold = true; yield return For(.5f, t => { high = Mathf.Max(high, b.transform.position.y); if (t > .2f && !up) { up = true; StartCoroutine(Shot("leap_"+b.Being.Name)); } }); b.Hold = false; yield return Till(() => b.Grounded, 3); yield return Pass(.35f);
                float health = b.Health; b.Hurt(new Harm { Amount = 55, Kind = Element.Impact, At = PilotField.N(b.Center+Vector3.left*b.Radius), Way = PilotField.N(Vector3.right) }); yield return Pass(.13f); yield return Shot("hit_"+b.Being.Name); Check($"{b.Being.Name} is hurt and stays a body", b.Health < health && b.Alive); yield return Pass(.7f);
                Value($"{b.Being.Name}: speed reached {N(speed, "0.0")} of {N(b.Plan.Move.Run, "0.0")} m/s, leap {N(high-low)} m"); n++;
            }
            Cut();
            // The course: a gate half a metre high, a wall of three metres, a trench. Nobody is told how.
            foreach (var b in all)
            {
                foreach (var x in all) if (x != b) x.Put(Spot(-19+all.IndexOf(x)*2.2f, -20), 0); PF.Be(b); b.Restore(); b.Put(Spot(0, 3), 0); bool low = false, climb = false, fly = (b.Can & Can.Fly) != 0; float gate = -1, wall = -1, trench = -1; string how = ""; float t0 = Time.time; bool s1 = false, s2 = false;
                yield return Till(() =>
                {
                    float z = b.transform.localPosition.z; b.Want = Vector3.forward; b.Run = false; b.Hold = (b.Can & Can.Fly) != 0; if (b.Low) low = true; if (b.Climbing) climb = true; float t = Time.time-t0; if (gate < 0 && z > 8.2f) gate = t; if (wall < 0 && z > 14.4f) wall = t; if (trench < 0 && z > 23) trench = t; if (z > 15 && b.Grounded && z < 22.5f) b.Jump = true; Free_(b, 38, 14); if (!s1 && z > 6.4f && t > .5f) { s1 = true; StartCoroutine(Shot("gate_"+b.Being.Name)); } if (!s2 && z > 11.6f && b.transform.localPosition.y > 1.2f) { s2 = true; StartCoroutine(Shot("wall_"+b.Being.Name)); }
                    return trench > 0;
                }, 14); how = (low ? "flat " : "")+(climb ? "climbing " : "")+(fly ? "flying " : ""); Value($"course {b.Being.Name}: gate {(gate < 0 ? "no" : N(gate, "0.0")+" s")}, wall {(wall < 0 ? "no" : N(wall, "0.0")+" s")}, trench {(trench < 0 ? "no" : N(trench, "0.0")+" s")}, {(how == "" ? "on foot" : how.Trim())}");
                bool small = b.Height < .5f, squeeze = (b.Can & Can.Squeeze) != 0; if (small || squeeze) Check($"{b.Being.Name} gets through the low gate", gate > 0); else if (!fly && (b.Can & Can.Climb) == 0) Check($"{b.Being.Name} does not fit through the low gate", gate < 0);
            }
            // Its own answer to a fight, through the same door.
            foreach (var x in all) x.Put(Spot(-19+all.IndexOf(x)*2.2f, -20), 0); var target = PF.Add(Being.Of("construct", "Target"), new Vector3(0, 0, 3), 180, 1); target.Calm = true; target.Max = target.Health = 4000; Roll("a_abilities");
            foreach (var b in all)
            {
                foreach (var x in all) if (x != b) x.Put(Spot(-19+all.IndexOf(x)*2.2f, -20), 0); PF.Be(b); b.Restore(); b.Put(Spot(0, 3-Mathf.Max(4.2f, b.Height*2.2f)), 0); target.Restore(); target.Put(Spot(0, 3), 180); yield return Pass(.25f); b.AimAt(target); string id = b.Being.Abilities[0]; float was = target.Health; var no = b.Cast(id); float tall = b.Height, zm = 3-Mathf.Max(4.2f, tall*2.2f)*.5f; View_(new Vector3(4.6f+tall*.7f, .9f+tall*.5f, zm-2.8f), new Vector3(0, .6f+tall*.3f, zm+.2f), 44); var d = Abilities.Get(id); float ready = d.Ready*Sizes.Time(b.Height); yield return Pass(ready+d.Act*.55f); yield return Shot("cast_"+b.Being.Name); yield return Pass(d.Act*.45f+1.1f); Check($"{b.Being.Name} casts {d.Name}", no == CastNo.None && target.Health < was); Value($"{b.Being.Name}: {d.Name} did {N(was-target.Health, "0")} damage, target moved {N(Kit.Flat(target.transform.position-Spot(0, 3)).magnitude, "0.0")} m");
            }
            Cut(); PF.Remove(target); PilotPanel.Text = true; PF.Eye.At = null; PF.Be(all[1]); all[1].Put(Spot(0, -3), 0); Free_(all[1], 0, 12); yield return Pass(.8f); yield return Shot("panel");
            foreach (var b in all) { PF.Be(b); b.Restore(); b.Put(Spot(0, -6), 0); Free_(b, 0, 12); yield return Pass(.7f); float s = Share(b); Value($"{b.Being.Name} ({N(b.Height)} m) fills {N(s*100, "0")} % of the picture height, near plane {N(PF.Eye.Near, "0.000")} m"); Check($"{b.Being.Name} is neither a dot nor a wall in its own view", s > .2f && s < .85f); }
            Check("nothing went wrong on the way", errors == 0); yield return ClosePilot();
        }

        // ---- B: fantasy, geometry and technology against the same opponent
        IEnumerator PilotB()
        {
            yield return OpenPilot("b"); PilotPanel.Text = false; string[] names = { "Sedge", "Tessel", "Gimbal" }; var used = new Dictionary<string, HashSet<string>>(); Action<Cue> hear = c => { if (c.Kind == CueKind.Act && c.By is PilotBody p) { if (!used.TryGetValue(p.Being.Name, out var s)) used[p.Being.Name] = s = new HashSet<string>(); s.Add(c.Def.Id); } }; PF.Heard += hear;
            foreach (var name in names)
            {
                PF.Setup("b"); yield return null; foreach (var x in PF.Bodies_.ToList()) if (x.Side == 0 && x.Being.Name != name) PF.Remove(x); var b = Who(name); var rival = Who("Tor"); if (!b.GetComponent<PilotMind>()) b.gameObject.AddComponent<PilotMind>().B = b; b.GetComponent<PilotMind>().enabled = true; PF.Mine = b; b.Calm = false; b.Max = b.Health = 900; PF.Done.Clear(); Vector3 cam = new Vector3(13, 5.5f, -7); View_(cam, new Vector3(0, 2.2f, 3), 44);
                float t0 = Time.time; int pics = 0; yield return Till(() => { Vector3 m = (b.transform.localPosition+rival.transform.localPosition)*.5f; View_(m+new Vector3(12, 4.2f, -5.5f), m+Vector3.up*2.1f, 46); if (b.Caster.Stage == CastStage.Act && b.Caster.Now != null && b.Caster.Now.Id != "strike" && b.Caster.Done > .5f && pics < 3 && Time.time-t0 > pics*5) { pics++; StartCoroutine(Shot($"{name}_{b.Caster.Now.Id}")); } return !b.Alive || !rival.Alive; }, 20);
                float took = Time.time-t0, dealt = PF.Done.Where(k => k.Key.StartsWith(b.Key+" ")).Sum(k => k.Value), got = PF.Done.Where(k => k.Key.StartsWith(rival.Key+" ")).Sum(k => k.Value); Value($"{name} alone, {N(took, "0.0")} s: dealt {N(dealt, "0")} ({N(dealt/took, "0.0")} a second), took {N(got, "0")}, by ability: {string.Join(", ", PF.Done.Where(k => k.Key.StartsWith(b.Key+" ")).Select(k => k.Key.Split(' ')[1]+" "+N(k.Value, "0")))}"); Check($"{name} hurts the opponent with its own abilities", dealt > 150 && used.ContainsKey(name) && used[name].Any(x => x != "strike"));
            }
            var own = names.Select(x => used[x].Where(a => a != "strike").ToArray()).ToArray(); Check("no ability is shared by two of them", own.SelectMany(x => x).Distinct().Count() == own.Sum(x => x.Length)); foreach (var x in used) Value($"{x.Key} used {string.Join(", ", x.Value)}");
            Check("player, helpers and opponent cast through the same class", PF.Bodies_.All(b => b.Caster != null && b.Caster.GetType() == typeof(Caster)));
            // Together, with the player's view of one of them for a while.
            PF.Setup("b"); yield return null; { var m = PF.Mine.gameObject.AddComponent<PilotMind>(); m.B = PF.Mine; var rival = Who("Tor"); PF.Done.Clear(); Roll("b"); float t0 = Time.time, next = 1.6f; int k = 0; yield return Till(() =>
                {
                    float t = Time.time-t0; Vector3 mid = Vector3.zero; int n = 0; foreach (var b in PF.Bodies_) if (b.Alive) { mid += b.transform.localPosition; n++; } mid /= Mathf.Max(1, n); float a = 200+t*7; Vector3 off = Quaternion.Euler(0, a, 0)*Vector3.forward*15; PF.Eye.Fov = 46; Vector3 at = mid+off+Vector3.up*4.6f; PF.Eye.At = PF.Eye.At.HasValue ? Vector3.Lerp(PF.Eye.At.Value, at, Time.deltaTime*3) : at; PF.Eye.To = PF.Eye.To.HasValue ? Vector3.Lerp(PF.Eye.To.Value, mid+Vector3.up*2.2f, Time.deltaTime*4) : mid; if (t > next) { next += 2.7f; if (k++ < 9) StartCoroutine(Shot("together")); }
                    if (t > 34 && pilotFilm) Cut(); return !rival.Alive || PF.Bodies_.All(b => b.Side == 1 || !b.Alive);
                }, 70); Cut(); Value($"together: {(rival.Alive ? "not won" : "won")} after {N(Time.time-t0, "0.0")} s, "+string.Join(", ", PF.Bodies_.Where(b => b.Side == 0).Select(b => $"{b.Being.Name} {N(b.Health, "0")}/{N(b.Max, "0")}, dealt {N(PF.Done.Where(x => x.Key.StartsWith(b.Key+" ")).Sum(x => x.Value), "0")}"))); Check("the three together win against the giant", !rival.Alive); yield return Pass(1.2f); yield return Shot("end"); }
            PF.Heard -= hear; Check("nothing went wrong on the way", errors == 0); PilotPanel.Text = true; yield return ClosePilot();
        }

        // ---- F: six abilities, six families, one door
        IEnumerator PilotF()
        {
            yield return OpenPilot("f"); PilotPanel.Text = false; yield return Pass(.5f); double weighed = PF.Ground.Mass; var cues = new Dictionary<string, int[]>(); Action<Cue> hear = c => { if (!cues.TryGetValue(c.Def.Id, out var a)) cues[c.Def.Id] = a = new int[20]; a[(int)c.Kind]++; }; PF.Heard += hear;
            var by = new Dictionary<string, string> { { "lantern_oath", "Sedge" }, { "rootrise", "Sedge" }, { "stitchline", "Gimbal" }, { "closing_figure", "Tessel" }, { "small_eclipse", "Juno" }, { "borrowed_ground", "Tor" } }; var one = PF.Mine; Check("one body can do all six", PilotField.Six.All(x => { var d = Abilities.Get(x); return one.Caster.Check(d, one.Aiming(d, PF.Bodies_.First(o => o.Side == 1))) == CastNo.None; })); Vector3 mine = one.transform.position; var home = PF.Bodies_.ToDictionary(x => x, x => x.transform.position); var others = PF.Bodies_.Where(x => x.Side == 1).ToArray(); var posts = others.Select(x => x.transform.position).ToArray(); Vector3 mid = new Vector3(0, 0, 6.5f); Roll("f");
            foreach (string id in PilotField.Six)
            {
                var d = Abilities.Get(id); var b = Who(by[id]); foreach (var x in PF.Bodies_) if (x.Side == 0 && x != b) x.Put(x == one ? Spot(12, -14) : home[x], 0); PF.Be(b); bool large = b.Height > 5; for (int i = 0; i < others.Length; i++) { others[i].Max = 1000; others[i].Restore(); others[i].Put(posts[i], 180); } b.Restore(); bool close = d.Aim == Targeting.Around; b.Put(close ? Spot(0, 3.2f) : large ? Spot(0, -9) : Spot(0, -4), 0); b.AimAt(others[1]); PF.Done.Clear(); b.Caster.Drop(); yield return Pass(.9f);
                bool high = id == "small_eclipse"; View_(close ? new Vector3(8.2f, 5, -5) : large ? new Vector3(15, 5.2f, -8) : new Vector3(5.4f, 2.9f, -9.6f), close ? new Vector3(0, .9f, 4) : large ? new Vector3(0, 2.6f, 0) : new Vector3(0, high ? 2.6f : 1.1f, 1.5f), large ? 52 : high ? 46 : 38); yield return Pass(.35f); float was = others.Sum(x => x.Health), t0 = Time.time; float k = Sizes.Time(b.Height), ready = d.Ready*k, whole = d.Id == "small_eclipse" ? 2.6f : d.Act, after = d.After*k; var no = b.Cast(id); Check($"{d.Name} begins", no == CastNo.None); if (no != CastNo.None) { Value($"{id} refused: {no}"); continue; }
                yield return Pass(ready*.75f); Check($"{d.Name} announces itself before it hurts", others.Sum(x => x.Health) >= was-.01f); yield return Shot(id+"_1_ready"); yield return Pass(ready*.25f+whole*.55f); yield return Shot(id+"_2_act"); yield return Pass(Mathf.Max(0, t0+ready+whole+.07f-Time.time)); yield return Shot(id+"_3_end"); yield return Pass(.45f); yield return Shot(id+"_4_after"); yield return Pass(1.5f); yield return Shot(id+"_5_left");
                float done = was-others.Sum(x => x.Health); int n = others.Count(x => x.Health < x.Max-1); Check($"{d.Name} reaches somebody", done > 20); Value($"{id} by {b.Being.Name}: family {d.Family}, ready {N(ready)} s, act {N(whole)} s, after {N(after)} s, damage {N(done, "0")} on {n}, cues {cues[id].Sum()}, moved {N(others.Select((x, i) => Kit.Flat(x.transform.position-posts[i]).magnitude).Max(), "0.0")} m"); yield return Pass(1.2f);
            }
            Cut(); PF.Heard -= hear; Check("every one has its own family", PilotField.Six.Select(x => Abilities.Get(x).Family).Distinct().Count() == 6); double now = PF.Ground.Mass; Value($"ground: {weighed:0.0} kg before, {now:0.0} kg after the throw, still held {PF.Bag:0.0} kg, last rebuild {N(PF.Ground.LastMs)} ms for {PF.Ground.LastTiles} tiles"); Check("what is lifted out of the ground lies there again", Math.Abs(now+PF.Bag-weighed) < 1); PF.Ground.Undo(true); Check("the ground can be put back as it was", Math.Abs(PF.Ground.Mass-weighed) < .5);
            Check("the shows clear up after themselves", PF.Shows.Live <= 1); Check("nothing went wrong on the way", errors == 0); PilotPanel.Text = true; yield return ClosePilot();
        }

        // ---- G: from thirty centimetres to thirty metres and beyond
        IEnumerator PilotG()
        {
            yield return OpenPilot("g"); PilotPanel.Text = false; var small = Who("Thimble"); var juno = Who("Juno"); var tors = PF.Bodies_.Where(b => b.Being.Is.Id == "giant").OrderBy(b => b.Height).ToArray(); var mid = tors[0]; var big = tors[1]; Check("thirty centimetres and thirty metres stand on the same ground", small.Height < .35f && big.Height >= 30);
            View_(new Vector3(-26, 9, -30), new Vector3(0, 12.5f, 8), 48); yield return Pass(1); yield return Shot("sizes"); View_(new Vector3(3.4f, .35f, -6.6f), new Vector3(-.6f, 1.6f, 6), 50); yield return Pass(.2f); yield return Shot("sizes_low");
            // Speeds, steps, slopes, rest and camera of one plan at many sizes.
            foreach (var x in PF.Bodies_) x.Calm = true;
            foreach (var (kind, name, k) in new[] { ("smallfolk", "Thimble", .67f), ("smallfolk", "Thimble", 1f), ("smallfolk", "Thimble", 2f), ("human", "Juno", 1f), ("giant", "Tor", .1f), ("giant", "Tor", .2f), ("giant", "Tor", .4f), ("giant", "Tor", 1f), ("giant", "Tor", 2f) })
            {
                var b = PF.Add(Being.Of(kind, name, null, k), k*(name == "Tor" ? 30 : 1) > 20 ? new Vector3(-38, 0, 0) : new Vector3(-24, 0, -18), 90, 0); PF.Be(b); Free_(b, 90, 12); yield return Pass(1); float lo = 9e9f, hi = -9e9f; yield return For(1, t => { lo = Mathf.Min(lo, b.transform.position.y); hi = Mathf.Max(hi, b.transform.position.y); }); float share = Share(b), free = PF.Eye.Blocked; float x0 = b.transform.position.x, t0 = Time.time; b.Fastest = 0; int lost = 0, all = 0; Vector3 last = b.transform.position; float jerk = 0, was = 0; yield return For(b.Height > 40 ? 2.6f : b.Height > 20 ? 3.4f : 2, t => { b.Want = Vector3.right; b.Run = false; all++; if (t > .5f && !b.Grounded) lost++; float v = (b.transform.position-last).magnitude/Mathf.Max(.0001f, Time.deltaTime); if (t > 1) jerk = Mathf.Max(jerk, Mathf.Abs(v-was)); was = v; last = b.transform.position; }); b.Want = Vector3.zero;
                Value($"{N(b.Height)} m, {N(b.Mass, "0.##")} kg: speed {N(b.Fastest, "0.0")} of {N(b.Plan.Move.Run, "0.0")} m/s = {N(b.Fastest/b.Height, "0.0")} body heights a second, off the ground {lost} of {all} pictures, largest jump of speed {N(jerk, "0.0")} m/s, trembles at rest {N((hi-lo)*1000, "0.0")} mm, fills {N(share*100, "0")} % of the picture, near plane {N(PF.Eye.Near, "0.000")} m, camera free {N(free*100, "0")} %, step {N(b.C.stepOffset)} m, skin {N(b.C.skinWidth, "0.000")} m"); Check($"a body of {N(b.Height)} m walks at the speed of its plan", b.Fastest > b.Plan.Move.Run*.8f); Check($"a body of {N(b.Height)} m stands still", hi-lo < b.Height*.01f); if (Mathf.Abs(b.Height-.6f) < .01f || b.Height > 50 || b.Height < .25f) yield return Shot($"view_{N(b.Height)}"); PF.Remove(b); yield return null;
            }
            // The same with the numbers the hero has today: what a fixed step, skin and probe do to other sizes.
            foreach (float h in new[] { .2f, .3f, .6f, 1.8f, 6, 30 })
            {
                var o = new GameObject("fixed"); o.transform.position = Spot(-24, -18)+Vector3.up*.1f; o.layer = L.Debris; var c = o.AddComponent<CharacterController>(); c.height = h; c.radius = h*.19f; c.center = Vector3.up*h*.5f; c.stepOffset = Mathf.Min(.42f, h); c.skinWidth = .08f; c.minMoveDistance = .001f; float v = 0, dist = 0; int ground = 0, all = 0; float speed = 4.5f*Sizes.Pace(h); Vector3 a = o.transform.position; float gap = 0; yield return For(1.5f, t => { v -= 24*Time.deltaTime; var f = c.Move(new Vector3(speed, v, 0)*Time.deltaTime); all++; if ((f & CollisionFlags.Below) != 0) { ground++; v = -1; } }); dist = o.transform.position.x-a.x; gap = o.transform.position.y-PF.Ground.Height(o.transform.position); Value($"fixed numbers at {N(h)} m: floats {N(gap*100, "0.0")} cm above the ground = {N(gap/h*100, "0")} % of its height, walks up steps of {N(c.stepOffset/h*100, "0")} % of its height, way {N(dist, "0.0")} of {N(speed*1.5f, "0.0")} m"); Destroy(o); yield return null;
            }
            // A small body climbs a giant and rides on it.
            PF.Be(small); small.Restore(); big.Calm = true; big.Want = Vector3.zero; var tor = (TorFigure)big.Figure; yield return Pass(.5f); Vector3 heel = tor.FootR.position; small.Put(new Vector3(heel.x, PF.Ground.Height(heel)+.05f, heel.z-6), 0); float top = 0, begin = Time.time; bool pic = false; yield return Till(() => { Vector3 to = Kit.Flat(tor.FootR.position-small.transform.position); small.Want = to.normalized; small.Run = false; small.Jump = small.Grounded && Time.frameCount%30 == 0; top = Mathf.Max(top, small.transform.position.y-PF.Ground.Height(small.transform.position)); Free_(small, 0, -8); if (!pic && top > 2) { pic = true; StartCoroutine(Shot("climb")); } return top > 9; }, 25); Value($"climbing the leg of the giant: {N(top, "0.0")} m in {N(Time.time-begin, "0.0")} s"); Check("a small body climbs a giant", top > 4);
            Vector3 sh = tor.Shoulder; small.Want = Vector3.zero; small.Put(sh+Vector3.up*.6f, 180); yield return Pass(1.2f); bool on = small.On == big; Check("a small body stands on the shoulder of the giant", on); View_(small.transform.position-PF.transform.position+new Vector3(-1.5f, 1.5f, -2.2f), small.transform.position-PF.transform.position+Vector3.up*.2f, 46); yield return null; yield return Shot("shoulder");
            Roll("g"); small.Slips = small.Anchored = 0; Vector3 rel = tor.Chest.InverseTransformPoint(small.transform.position); float off = 0, ride0 = big.transform.position.x+big.transform.position.z; Vector3 bigFrom = big.transform.position; juno.Restore(); juno.Put(Spot(4, 6), 0); juno.Max = juno.Health = 400; big.Trampled = 0; mid.Put(Spot(-16, 10), 90); big.Calm = false; float rode = 0, ridden = 0; int k2 = 0; bool watch = true;
            // Measured when the picture is drawn, that is what somebody sees.
            IEnumerator Watch() { while (watch) { yield return new WaitForEndOfFrame(); if (watch) off = Mathf.Max(off, (tor.Chest.InverseTransformPoint(small.transform.position)-rel).magnitude); } }
            StartCoroutine(Watch());
            yield return For(11, t => { { Vector3 o = Kit.Flat(big.transform.localPosition); float far = o.magnitude; Vector3 round = far > 1 ? Vector3.Cross(Vector3.up, o/far)-o/far*Mathf.Clamp((far-16)/8, -1, 1) : Vector3.forward; big.Want = round.normalized*.5f; } big.Run = false; if (small.On == big) rode += Time.deltaTime; ridden += Time.deltaTime; Vector3 c = Kit.Flat(big.transform.localPosition); if (t < 5) View_(new Vector3(c.x-21, 3, c.z-20), new Vector3(c.x, 11.5f, c.z), 52); else { Vector3 s = small.transform.localPosition; View_(s+new Vector3(-3.2f, 1.5f, -4.4f), s+Vector3.up*.15f, 50); } if (t > 2.4f*(k2+1) && k2 < 4) { k2++; StartCoroutine(Shot("ride")); } }); watch = false; big.Want = Vector3.zero; Cut();
            Value($"riding: giant walked {N((big.transform.position-bigFrom).magnitude, "0.0")} m, small body on it {N(rode/ridden*100, "0")} % of the time, lost the ground {small.Slips} times, found a new place {small.Anchored} times, moved {N(off, "0.00")} m on it"); Check("it keeps its place while the giant walks", rode/ridden > .9f && off < .3f); Value($"under the feet: Juno was pushed aside {big.Trampled} times, health {N(juno.Health, "0")} of 400"); 
            // Down on somebody who does not move. She is put where the raised foot will land, as soon as the giant walks steadily: while it gains speed the foot lands further ahead than it says, and a giant who has to find her misses her in every second run.
            big.Trampled = 0; juno.Health = 400; bool put = false; float gone = Time.time, putAt = 0; Vector3 ahead = Kit.Flat(-big.transform.localPosition).normalized; yield return Till(() => { big.Want = ahead*.5f; if (put && Time.time-putAt > 2.5f) put = false; /* the foot came down beside her: put her under the next one */ if (!put && Time.time-gone > 2 && tor.Swings(out var lands)) { put = true; putAt = Time.time; juno.Put(lands, 0); } Vector3 j = put ? juno.transform.localPosition : tor.FootR.position-PF.transform.position; View_(j+new Vector3(-9, 2.4f, -9), j+Vector3.up*2.2f, 52); return big.Trampled > 0; }, 16);
            float cost = 400-juno.Health; yield return Shot("trample"); big.Want = Vector3.zero; Value($"stepped on: {big.Trampled} times, one step cost {N(cost, "0")} of 400 health"); Check("a step of the giant hurts and nobody dies of one", big.Trampled == 1 && cost > 0 && cost < 400*.35f && juno.Alive);
            // The same push for everybody.
            foreach (var b in new[] { small, juno, mid, big }) { b.Restore(); b.Calm = true; b.Want = Vector3.zero; } small.Put(Spot(-6, -8), 0); juno.Put(Spot(-3, -8), 0); mid.Put(Spot(6, -8), 0); big.Put(Spot(10, 22), 180); yield return Pass(1); foreach (var b in new[] { small, juno, mid, big }) { Vector3 a = b.transform.position; float v = Sizes.Shove(14, b.Mass); b.Shove(PilotField.N(new Vector3(0, v*.3f, -v))); yield return Pass(1.4f); Value($"a push of 14 on {N(b.Mass, "0.##")} kg: {N(v, "0.0")} m/s, went {N(Kit.Flat(b.transform.position-a).magnitude, "0.0")} m"); }
            // Small against large and large against small.
            var a1 = PF.Add(Being.Of("smallfolk", "Bell"), new Vector3(0, 0, -.4f), 0, 0); PF.Be(a1); var foe = PF.Rival(new Vector3(0, 0, 4)); Destroy(foe.GetComponent<PilotMind>()); foe.Calm = true; foreach (var b in new[] { small, juno, mid }) b.Put(Spot(-20, -20+b.Key), 0); big.Put(Spot(16, 26), 180); yield return Pass(1); a1.AimAt(foe); float hp = foe.Health; View_(new Vector3(-7, 1.4f, -6), new Vector3(0, 2.4f, 2), 50); var no = a1.Cast("loud_little"); yield return Pass(.55f); yield return Shot("small_against_large"); yield return Pass(.6f); Value($"0.3 m against 6 m: {no}, {N(hp-foe.Health, "0")} damage"); Check("a small body reaches a large one", foe.Health < hp);
            foe.AimAt(a1); hp = a1.Health; Vector3 stood = a1.transform.position; no = foe.Cast("borrowed_ground"); yield return Pass(1.15f); yield return Shot("large_against_small"); yield return Pass(1.8f); Value($"6 m against 0.3 m: {no}, {N(hp-a1.Health, "0")} of {N(a1.Max, "0")} damage"); Check("a large body reaches a small one and does not end it with one blow", no == CastNo.None && a1.Health < hp && a1.Alive);
            // Where the physics of Unity gets into trouble: towers of boxes and what a walking giant does to loose things.
            foreach (float s in new[] { .03f, .1f, .5f, 2, 5 })
            {
                var l = new List<Rigidbody>(); Vector3 p = Spot(-25, 8); for (int i = 0; i < 8; i++) { var g = GameObject.CreatePrimitive(PrimitiveType.Cube); g.transform.position = p+Vector3.up*(s*(i+.5f)+.02f); g.transform.localScale = Vector3.one*s; g.layer = L.World; var r = g.AddComponent<Rigidbody>(); r.mass = Mathf.Max(.01f, 300*s*s*s); l.Add(r); } yield return Pass(4); float drift = l.Select((r, i) => Kit.Flat(r.transform.position-p).magnitude).Max(), high = l.Max(r => r.transform.position.y)-p.y; bool stands = high > 7*s; Value($"tower of eight boxes of {N(s, "0.00")} m: {(stands ? "stands" : "fell")}, {l.Count(r => r.IsSleeping())} asleep after 4 s, largest shift to the side {N(drift/s*100, "0")} % of a box, below the ground {l.Count(r => r.transform.position.y < p.y-s)}"); foreach (var r in l) Destroy(r.gameObject); yield return null;
            }
            { var l = new List<Rigidbody>(); for (int i = 0; i < 30; i++) { var g = GameObject.CreatePrimitive(PrimitiveType.Cube); g.transform.position = Spot(16+(i%6-2.5f)*1.3f, 12+(i/6)*1.3f)+Vector3.up*.35f; g.transform.localScale = Vector3.one*.6f; g.layer = L.Debris; var r = g.AddComponent<Rigidbody>(); r.mass = 60; l.Add(r); } float fast = 0; big.Calm = false; yield return For(7, t => { big.Want = Vector3.back; foreach (var r in l) fast = Mathf.Max(fast, r.linearVelocity.magnitude); }); big.Want = Vector3.zero; int under = l.Count(r => r.position.y < PF.Ground.Height(r.position)-.5f); Value($"thirty loose boxes under a walking giant: fastest {N(fast, "0.0")} m/s, pushed through the ground {under}"); Check("loose things survive the giant", fast < 40 && under == 0); foreach (var r in l) Destroy(r.gameObject); }
            Free_(big, 180, 8); PF.Be(big); Cam.Yaw = 180; yield return Pass(4); yield return Shot("view_30"); Check("nothing went wrong on the way", errors == 0); PilotPanel.Text = true; yield return ClosePilot();
        }
    }
}
#else
using System.Collections;

namespace Nexus
{
    public sealed partial class Walkthrough { IEnumerator PilotPart(string p) => null; }
}
#endif
