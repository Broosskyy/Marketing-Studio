#if !NEXUS_SIM
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Part "beings": every playable being is chosen through the wheel, walks, jumps, climbs or flies, fights a real group in the city, is hit, is nearly beaten and turns back.
    /// -nexus-who beads limits it to one, -nexus-what look,moves,fight,film,rules limits what is done, films lie in film_* as pictures.
    /// </summary>
    public sealed partial class Walkthrough
    {
        IEnumerator BeingPart(string p) => p == "beings" ? BeingsRun() : p == "beingsfilm" ? BeingsFilm() : null;
        static bool Doing(string what) { string w = Argument("-nexus-what"); return w == null || w.Split(',').Contains(what); }

        IEnumerator BeingsRun()
        {
            var h = Game.Hero; Game.Profile.Unequip(Slot.Pet); BeingHour(15); StartCoroutine(Watch_()); string only = Argument("-nexus-who"); Beings.Found += id => log.AppendLine($"  found {id}");
            yield return GateFirst(); if (Doing("rules")) yield return BeingRules();
            if (Doing("menu")) { Hud.Open("beings", null); yield return Wait(1); yield return Shot("page_locked"); Hud.Close(); yield return Wait(.4f); }
            foreach (var d in Roster.All.ToArray())
            {
                if (only != null && !only.Split(',').Contains(d.Id)) continue; Beings.Unlock(d.Id); Gone(); Game.God = false;
                if (Doing("look")) yield return BeingLook(d);
                if (Doing("moves")) yield return BeingMoves(d);
                if (Doing("film")) yield return BeingFilms(d);
                if (Doing("fight")) yield return BeingFight(d);
                if (Doing("edges")) yield return BeingEdges(d);
                if (Doing("menu")) yield return BeingMenus(d);
            }
            if (Doing("fight") && only == null) yield return SuitFight();
        }
        static void BeingHour(float hour) { Look.Rate = 0; Look.Drift = false; Look.Set(Sky.Clear, true); Look.Hour = hour; }
        /// <summary>Through the wheel, like a player: hold the key, point, let go.</summary>
        IEnumerator Choose(string id, bool wait = true)
        {
            var h = Game.Hero; int i = id == "juno" ? 0 : id == "suit" ? 1 : 2+Roster.All.FindIndex(b => b.Id == id), n = 2+Roster.All.Count; float a = i/(float)n*Mathf.PI*2;
            Controls.Keep("suit", true); yield return Until(() => FormWheel.Shown, 2); Controls.AutoPoint = new Vector2(Mathf.Sin(a), Mathf.Cos(a)); yield return Wait(.12f); if (!wheelSeen) { wheelSeen = true; yield return Wait(.25f); yield return Shot("wheel"); }
            Controls.Keep("suit", false); yield return null; yield return null; Controls.AutoPoint = null; if (wait) yield return Until(() => !h.Shifting && !h.Busy, 5);
        }
        bool wheelSeen;

        /// <summary>What a shape cannot do has to end well: a change that is broken off, a talk, a car, a defeat. Afterwards Juno must be able to walk.</summary>
        IEnumerator BeingEdges(BeingDef d)
        {
            var h = Game.Hero; Gone(); Game.God = false; BeingHour(15); yield return Place(Yard, Vector3.back); if (h.Guise != null) yield return Choose("juno"); yield return Wait(.6f);
            IEnumerator Free_(string after) { yield return Until(() => h.Guise == null && !h.Busy && !h.Dead, 8); yield return Wait(.3f); Vector3 p = h.transform.position; Controls.AutoMove = Vector2.up; yield return Wait(.9f); Controls.LetGo(); float m = (h.transform.position-p).magnitude; Check($"{d.Id}: {after}, Juno is back and walks ({Num(m, "0.0")} m)", h.Guise == null && !h.Shaped && m > 1.5f); yield return Wait(.5f); }
            h.Health = h.MaxHealth; h.Shield = h.MaxShield; h.Become(d.Id); float longest = 0; for (float t = 0; t < 2 && (h.Guise == null || h.Guise.K < .10f); t += Time.unscaledDeltaTime) { yield return null; longest = Mathf.Max(longest, Time.unscaledDeltaTime); } bool began = h.Shifting && h.Guise != null && !h.Guise.On; log.AppendLine($"  {d.Id}: longest picture at the start of the change {longest*1000:0} ms"); h.Take(new Hit { Damage = 20, Heavy = true, Stagger = 80, Kind = Element.Impact, Dir = -h.transform.forward, Point = h.Center }); yield return Wait(.12f); yield return Shot(d.Id+"_broken"); yield return Free_($"a heavy hit breaks the change off (it had begun: {began})");
            yield return Wait(1.2f); yield return Choose(d.Id); bool was = h.Shaped; Vector3 to = h.transform.position+h.transform.forward*2; if (Kit.Ground(to+Vector3.up, out var g, 1, 4)) to = g.point; var other = Actor.Make("Ondra", to, h.transform.eulerAngles.y+180, Game.I.transform); yield return null; bool over = false;
            Conversation.Play(CampaignTalks.Get("ch2_brief"), new List<Actor> { other }, () => over = true); yield return Wait(1.2f); Check($"{d.Id}: a talk is held as Juno (shaped before: {was})", was && !h.Shaped); yield return Shot(d.Id+"_talk"); for (float t = 0; t < 40 && !over; t += Clock) { Controls.Press("interact"); Controls.Press("jump"); yield return Wait(.2f); } if (other) Destroy(other.gameObject); yield return Free_($"after the talk (it ended: {over})");
            yield return Choose(d.Id); h.Take(new Hit { Damage = 9999, Heavy = true, Kind = Element.Impact, Dir = -h.transform.forward, Point = h.Center }); yield return Wait(.5f); bool down = h.Dead; yield return Shot(d.Id+"_down"); yield return Until(() => !h.Dead, 10); yield return Free_($"after a defeat (beaten: {down})");
        }
        /// <summary>The page, and the figure in the Atelier that can be taken along into the city.</summary>
        IEnumerator BeingMenus(BeingDef d)
        {
            var h = Game.Hero; Gone(); if (h.Guise != null) yield return Choose("juno"); Hud.Open("beings", null); yield return Wait(.5f); yield return Tap_("being_"+d.Id); yield return Wait(1.2f); yield return Shot(d.Id+"_page"); yield return Tap_("wear"); yield return Until(() => h.Shaped && !h.Shifting, 6); Check($"{d.Id}: taken from the page", h.Shaped && h.Guise.Id == d.Id); yield return Choose("juno");
            Showroom.I.Enter(); yield return Until(() => Hud.Screen == "showroom", 5); yield return Wait(.6f); Showroom.I.Show(Showroom.I.Entries.First(e => e.Being == d.Id)); yield return Wait(.9f); yield return Shot(d.Id+"_atelier_change"); yield return Wait(2.5f); yield return Shot(d.Id+"_atelier");
            Hud.Close(); Showroom.I.Try(d.Id); yield return Until(() => h.Shaped && !h.Shifting, 9); Check($"{d.Id}: tried from the Atelier", h.Shaped && h.Guise.Id == d.Id && Beings.Trial); yield return Choose("juno"); Beings.Trial = false; if (Hud.Screen != null) Hud.Close();
        }
        IEnumerator Tap_(string name) { var o = GameObject.Find(name); var b = o ? o.GetComponent<UnityEngine.UI.Button>() : null; if (!b || !b.interactable) { Check($"the button {name} can be pressed", false); yield break; } b.onClick.Invoke(); yield return null; }
        static Vector3 Yard => World.On("plaza_center")+new Vector3(-6, 0, -10);

        /// <summary>The gate to Harrenmark shows once that it woke, as soon as somebody comes within 48 m, and holds the camera for it. That is seen through first, like a player would, so that it does not fall into a test.</summary>
        IEnumerator GateFirst()
        {
            if (!Prototypes.On || Game.Profile.Flag("hm_gate")) yield break; yield return Place(Yard+Vector3.forward*8, Vector3.forward); float t = 0; while (t < 5 && !Game.Profile.Flag("hm_gate")) { t += Time.unscaledDeltaTime; yield return null; }
            t = 0; float calm = 0; while (t < 25 && calm < 1.5f) { t += Time.unscaledDeltaTime; calm = Cam.Directing || Controls.Locked || Conversation.Active ? 0 : calm+Time.unscaledDeltaTime; yield return null; } log.AppendLine($"  the gate has had its scene: {Game.Profile.Flag("hm_gate")}, {Num(t, "0.0")} s");
        }
        IEnumerator BeingRules()
        {
            var h = Game.Hero; yield return Place(Yard, Vector3.forward); foreach (var b in Roster.All) if (Beings.Has(b.Id)) { log.AppendLine($"  {b.Id} was there already"); yield break; }
            float free = 0; while (free < 3 && !Controls.Locked) { free += Time.unscaledDeltaTime; yield return null; } Check($"no scene takes the controls on this stage ({Num(free, "0.0")} s, {Num(Vector3.Distance(new Vector3(0, .12f, 84), h.transform.position), "0")} m to the gate of Harrenmark)", free >= 3);
            Check("nothing found: the key is the old one, no wheel", !Beings.Any && Beings.Why("beads") == "Not found yet" && !h.Become("beads")); Controls.Keep("suit", true); yield return Wait(.5f); Controls.Keep("suit", false); Check("held without a being the key puts the suit on or off at once", !FormWheel.Shown && h.Busy); yield return Until(() => !h.Busy && !h.Suit.Busy, 6);
        }

        /// <summary>Close and at playing distance, at noon, in the evening and at night.</summary>
        static float Wide(string id) => id == "ember" ? 2.2f : id == "orbit" ? 2.3f : id == "oathknight" ? 1.3f : id == "cloud" ? 1.25f : 1;
        IEnumerator BeingLook(BeingDef d)
        {
            var h = Game.Hero; yield return Place(Yard, Vector3.forward); yield return Choose(d.Id); Check($"{d.Id}: chosen on the wheel", h.Shaped && h.Guise.Id == d.Id);
            foreach (var (name, hour) in new[] { ("noon", 12.5f), ("evening", 19.1f), ("night", 23f) })
            {
                BeingHour(hour); yield return Wait(1.2f); foreach (var (view, yaw, dist, pitch) in new[] { ("near", 150f, 2.6f, 6f), ("side", 80f, 4.2f, 8f) }) { Cam.Orbit = true; float wide = Wide(d.Id); Cam.OrbitAt = h.Center+Vector3.up*(d.Id == "ember" ? 1.1f : d.Id == "orbit" ? .8f : d.Id is "oathknight" or "cloud" ? .15f : -.15f); Cam.OrbitYaw = h.transform.eulerAngles.y+yaw; Cam.OrbitPitch = pitch; Cam.OrbitDist = dist*wide; yield return Wait(.5f); yield return Shot($"{d.Id}_{name}_{view}"); }
                Cam.Orbit = false; Cam.Snap(); yield return Wait(.5f); yield return Shot($"{d.Id}_{name}_play");
            }
            BeingHour(15);
        }
        IEnumerator BeingMoves(BeingDef d)
        {
            var h = Game.Hero; yield return Place(Yard, Vector3.back); if (!h.Shaped || h.Guise.Id != d.Id) yield return Choose(d.Id); BeingHour(15); Vector3 from = h.transform.position;
            int stomps = (h.Guise as EmberGuise)?.Stomps ?? 0; Controls.AutoMove = Vector2.up; yield return Wait(1.1f); yield return Shot(d.Id+"_run"); Check($"{d.Id}: runs ({(h.transform.position-from).magnitude:0.0} m)", (h.transform.position-from).magnitude > 4); Controls.Keep("boost", true); yield return Wait(1.3f); yield return Shot(d.Id+"_sprint"); Check($"{d.Id}: sprints at {h.Speed:0.0} m/s", h.Speed > d.Body.Move.Run);
            Controls.Press("jump"); yield return Wait(.28f); yield return Shot(d.Id+"_jump"); Controls.Press("jump"); yield return Wait(1.2f); Controls.LetGo(); yield return Wait(.8f); yield return Shot(d.Id+"_stop"); if (h.Guise is EmberGuise giant) { Check($"{d.Id}: its feet come down with weight ({giant.Stomps-stomps} times)", giant.Stomps-stomps > 4); stomps = giant.Stomps; } Controls.Press("dash"); yield return Wait(.12f); yield return Shot(d.Id+"_dash"); yield return Wait(.6f); if (h.Guise is EmberGuise slid) Check($"{d.Id}: a dash tears the ground open ({slid.Stomps-stomps} times)", slid.Stomps-stomps > 1);
            if ((d.Form.Can & Can.Climb) != 0)
            {
                // The nearest straight wall of the square, found by looking around.
                float best = 99; Vector3 dir = Vector3.forward; RaycastHit wall = default; for (int i = 0; i < 48; i++) { Vector3 v = Quaternion.Euler(0, i*7.5f, 0)*Vector3.forward; if (Physics.Raycast(Yard+Vector3.up*1.2f, v, out var w, 80, L.Sight, QueryTriggerInteraction.Ignore) && Mathf.Abs(w.normal.y) < .05f && Physics.Raycast(w.point+w.normal*.6f+Vector3.up*5, -w.normal, 1, L.Sight, QueryTriggerInteraction.Ignore) && w.distance < best) { best = w.distance; dir = -w.normal; wall = w; } }
                if (best < 99) { yield return Place(wall.point+wall.normal*2.2f-Vector3.up*1.1f, dir); float y = h.transform.position.y, top = y; Controls.AutoMove = Vector2.up; yield return Wait(1.1f); yield return Shot(d.Id+"_climb"); bool on = h.Crawling; float t = 0; while (t < 6) { t += Time.unscaledDeltaTime; top = Mathf.Max(top, h.transform.position.y); yield return null; } Controls.LetGo(); Check($"{d.Id}: goes up a wall ({top-y:0.0} m, on it {on})", top-y > 4); yield return Shot(d.Id+"_roof"); }
            }
            if ((d.Form.Can & Can.Fly) != 0) { yield return Place(Yard, Vector3.back); Controls.Press("fly"); yield return Wait(.8f); yield return Shot(d.Id+"_hover"); Cam.Pitch = -9; Controls.AutoMove = Vector2.up; Controls.Keep("boost", true); yield return Wait(1.6f); yield return Shot(d.Id+"_fly"); Check($"{d.Id}: flies at {h.Velocity.magnitude:0} m/s", h.Flying && h.Velocity.magnitude > 15); Controls.LetGo(); yield return Wait(1.2f); Controls.Press("fly"); yield return Until(() => h.Grounded, 8); }
            yield return Place(Yard, Vector3.forward); h.Health = h.MaxHealth*.12f; h.Shield = 0; yield return Wait(1); yield return Shot(d.Id+"_weak"); h.Health = h.MaxHealth; Controls.Keep("block", true); yield return Wait(.6f); yield return Shot(d.Id+"_guard"); Controls.Keep("block", false);
            Controls.Press("suit"); yield return Wait(.45f); yield return Shot(d.Id+"_back"); yield return Until(() => !h.Shifting, 4); Check($"{d.Id}: a tap is the way back", h.Guise == null && !h.Shaped); yield return Shot(d.Id+"_juno");
        }

        /// <summary>One scene for each blow, 30 pictures a second, against somebody who does not fight back.</summary>
        IEnumerator BeingFilms(BeingDef d)
        {
            var h = Game.Hero; BeingHour(15); yield return Place(Yard, Vector3.forward); if (h.Guise != null) yield return Choose("juno"); Game.God = true;
            // Seen from the side: from behind, the enemy hides the blow.
            bool aside = false; void Side_() { Cam.Orbit = aside; if (!aside) return; Cam.OrbitAt = h.Center+h.transform.forward*1.6f; Cam.OrbitYaw = h.transform.eulerAngles.y+62; Cam.OrbitPitch = 13; Cam.OrbitDist = 8.4f*(d.Id == "ember" ? 2.15f : d.Id == "orbit" ? 1.25f : 1); }
            IEnumerator Quiet_(float s) { float t = 0; while (t < s) { t += Clock; Side_(); yield return null; } }
            yield return Quiet_(.6f); yield return Film_(d.Id+"_in", One()); IEnumerator One() { h.Become(d.Id); yield return Quiet_(1.9f); }
            Foe Dummy(float far, float side = 0) { Vector3 p = h.transform.position+h.transform.forward*far+h.transform.right*side; if (Kit.Ground(p, out var g, 2, 4)) p = g.point; var f = Foe.Spawn<Lancer>(p, 180); f.Health = f.Max = 4000; f.Pace = 0; return f; }
            IEnumerator Scene(string name, float far, float s, Action<float> play, int foes = 1) { aside = name != "far"; Gone(); yield return Place(Yard, Vector3.forward); for (int i = 0; i < foes; i++) Dummy(far+.6f+i/3*2.4f+i%2*.5f, i%3*1.8f-.3f); h.Energy = h.MaxEnergy; h.Ult = 1; foreach (var k in h.Guise.Skills) k.Left = 0; yield return Quiet_(.7f); yield return Film_($"{d.Id}_{name}", Play_()); Controls.LetGo(); IEnumerator Play_() { float t = 0; while (t < s) { play(t); t += Clock; Side_(); yield return null; } } }
            yield return Scene("chain", 4.2f, 2.1f, t => Controls.Keep("fire", t < 1.5f), 3);
            if (d.Far != null) yield return Scene("far", 13, 1.6f, t => { Controls.Keep("aim", true); if (Foe.All.Count > 0) Aim(Foe.All[0].Center); Controls.Keep("fire", t > .3f && t < 1); }, 1);
            for (int i = 0; i < 3; i++) { int k = i; yield return Scene(d.Skills[i].Id, d.Skills[i].Id == "sort" ? 5 : 6, d.Skills[i].Length+1, t => { if (t == 0) Controls.Press("skill"+(k+1)); }, 3); }
            yield return Scene(d.Ultimate.Id, 5, d.Ultimate.Length+.8f, t => { if (t == 0) Controls.Press("ultimate"); }, 5);
            aside = true; Gone(); yield return Place(Yard, Vector3.back); yield return Film_(d.Id+"_run", Run_()); IEnumerator Run_() { Controls.AutoMove = Vector2.up; yield return Quiet_(1); Controls.Keep("boost", true); yield return Quiet_(1.2f); Controls.Press("jump"); yield return Quiet_(.9f); Controls.LetGo(); yield return Quiet_(.9f); }
            yield return Film_(d.Id+"_out", Out_()); IEnumerator Out_() { h.Unshape(); yield return Quiet_(1.1f); } aside = false; Side_(); Cam.Snap(); Game.God = false;
        }

        /// <summary>
        /// Part "beingsfilm": one minute with sound of every being for people who want to judge it: the change, a run, all blows, the strongest power. film_0000.jpg at 30 pictures a second,
        /// film.wav and cuts.csv with the second every scene begins and ends. What lies between two scenes is the cut and belongs out.
        /// </summary>
        IEnumerator BeingsFilm()
        {
            var h = Game.Hero; Game.Profile.Unequip(Slot.Pet); Game.God = true; Gone(); yield return GateFirst(); yield return Place(Yard, Vector3.forward); if (h.Guise != null) yield return Choose("juno"); yield return Wait(1);
            var cuts = new StringBuilder("scene;start;end\n"); string only = Argument("-nexus-who"); int view = 0; float turn = 0, near = 1; pictured = topped = 0;
            // 0: from behind as in play. 1: half from the front, slowly around it. 2: from the side, so that the enemy does not hide the blow.
            void See() { Cam.Orbit = view > 0; if (view == 0) return; bool giant = h.Guise is EmberGuise; Cam.OrbitAt = h.Center+(view == 2 ? h.transform.forward*1.8f : Vector3.zero)+Vector3.up*(giant ? 1.0f : .15f); Cam.OrbitYaw = h.transform.eulerAngles.y+(view == 1 ? 152-turn*9 : 74+turn*4); Cam.OrbitPitch = view == 1 ? 5 : 12; Cam.OrbitDist = (view == 1 ? 5.2f : 7.6f)*near; }
            IEnumerator For(float s, Action<float> play = null) { float t = 0; while (t < s) { play?.Invoke(t); t += Clock; turn += Clock; See(); yield return null; } }
            IEnumerator Take(string name, float s, Action<float> play) { int from = pictured; yield return For(s, play); Controls.LetGo(); cuts.AppendLine($"{name};{Num(from/30f)};{Num(pictured/30f)}"); }
            IEnumerator Cut(int to, float hour, int foes = 0, float far = 5, float life = 5000)
            {
                Foe first = null; Controls.LetGo(); Gone(); BeingHour(hour); h.Teleport(Yard+Vector3.up*.1f, 0); Cam.Yaw = 0; Cam.Pitch = 8; view = to; turn = 0; h.Energy = h.MaxEnergy; h.Ult = 1; if (h.Guise != null) foreach (var k in h.Guise.Skills) k.Left = 0; yield return null;
                for (int i = 0; i < foes; i++) { Vector3 p = h.transform.position+h.transform.forward*(far+.6f+i/3*2.4f+i%2*.5f)+h.transform.right*(i%3*1.8f+.2f); if (Kit.Ground(p, out var g, 2, 4)) p = g.point; Foe f = i%2 == 0 ? Foe.Spawn<Lancer>(p, 180) : Foe.Spawn<Skitter>(p, 180); f.Health = f.Max = life; f.Pace = .25f; f.Awake = true; if (i == 0) first = f; } h.Lock = first; yield return For(.6f); /* A blow goes where the view goes, and this view looks from the side: locked on the first enemy it does not run past it. */ if (first && first.Alive) h.Lock = first;
            }
            rolling = true; var crew = StartCoroutine(FilmCrew()); yield return null;
            foreach (var (id, hour) in new[] { ("beads", 15.5f), ("orbit", 21.8f), ("oathknight", 18.7f), ("ember", 19.5f) })
            {
                var d = Roster.Get(id); if (d == null || only != null && !only.Split(',').Contains(id)) continue; Beings.Unlock(id); near = id == "ember" ? 1.95f : id == "orbit" ? 1.4f : 1.05f;
                yield return Cut(1, hour); yield return Take(id+" change", 2.7f, t => { if (t == 0) h.Become(id); }); yield return Until(() => !h.Shifting, 3); bool there = h.Shaped && h.Guise.Id == id;
                yield return Cut(0, hour); bool jumped = false; yield return Take(id+" run", 2.8f, t => { Controls.AutoMove = Vector2.up; Controls.Keep("boost", t > .9f); if (t > 1.7f && !jumped) { jumped = true; Controls.Press("jump"); } });
                yield return Cut(2, hour, 3, 4.4f); yield return Take(id+" blows", 2.6f, t => Controls.Keep("fire", t < 2));
                for (int i = 0; i < 3; i++) { int k = i+1; yield return Cut(2, hour, 3, d.Skills[i].Id == "sort" ? 4.6f : 6); yield return Take($"{id} {d.Skills[i].Id}", Mathf.Clamp(d.Skills[i].Length+.7f, 1.6f, 2.6f), t => { if (t == 0) Controls.Press("skill"+k); }); }
                yield return Cut(2, hour, 5, 5, 320); near *= 1.25f; int down = Foe.All.Count(f => f && f.Alive); yield return Take($"{id} {d.Ultimate.Id}", Mathf.Clamp(d.Ultimate.Length+1.1f, 2.6f, 4.6f), t => { if (t == 0) Controls.Press("ultimate"); });
                Check($"{id}: change, blows and strongest power are on film ({down-Foe.All.Count(f => f && f.Alive)} of {down} enemies beaten by the last)", there); near /= 1.25f; h.Unshape(); yield return For(1.2f);
            }
            rolling = false; yield return crew; view = 0; See(); Controls.LetGo(); Gone(); Cam.Snap(); Game.God = false; File.WriteAllText(Path.Combine(outDir, "cuts.csv"), cuts.ToString());
            Check($"film with sound: {pictured} pictures, {pictured/30f:0} s", pictured > 300); Check($"the sum of all sounds is never cut off ({topped} samples at the top)", topped == 0);
        }

        // ---- a normal group in the city, once for each being and once for the suit
        // Enemies grow with the level and the level rises during the test: everybody gets the same group, or whoever is measured last has it hardest.
        Foe[] Group() { Gone(); var l = new List<Foe>(); Vector3 c = Yard+Vector3.forward*13; for (int i = 0; i < 6; i++) { Vector3 p = c+new Vector3((i-2.5f)*2.6f, 0, i%2*3); if (Kit.Ground(p, out var g, 3, 6)) p = g.point; l.Add(i < 3 ? Foe.Spawn<Skitter>(p, 180) : i < 5 ? (Foe)Foe.Spawn<Lancer>(p, 180) : Foe.Spawn<Brute>(p, 180)); } foreach (var f in l) { f.Awake = true; f.Health = f.Max /= 1+.07f*(Game.Profile.Level-1); } return l.ToArray(); }
        readonly List<(string who, float time, float lost)> fights = new List<(string, float, float)>();
        IEnumerator BeingFight(BeingDef d)
        {
            var h = Game.Hero; BeingHour(15); var times = new List<float>(); var lost = new List<float>();
            for (int round = 0; round < 3; round++)
            {
                yield return Place(Yard, Vector3.forward); if (!h.Shaped || h.Guise.Id != d.Id) yield return Choose(d.Id); h.Health = h.MaxHealth; h.Shield = h.MaxShield; h.Energy = h.MaxEnergy; h.Ult = 0; foreach (var k in h.Guise.Skills) k.Left = 0; int landed = h.Guise.Landed; var g = Group(); float t = 0, worst = 1, skill = 0; /* the same rhythm Fight() has for HALCYON */ int next = 1; bool pictured = false; float near_ = 0, locked = 0, idle = 0, slow = 0, held = 0; int seen = landed;
                while (g.Any(f => f && f.Alive) && t < 70 && !h.Dead)
                {
                    t += Time.deltaTime; worst = Mathf.Min(worst, h.Health/h.MaxHealth); if (Controls.Locked) locked += Time.deltaTime; if (Time.unscaledDeltaTime > .05f) slow += Time.deltaTime; if (h.Guise != null && h.Guise.Landed != seen) { seen = h.Guise.Landed; idle = 0; } else if ((idle += Time.deltaTime) > 8) { idle = 0; log.AppendLine($"    8 s without a blow: hero {h.transform.position}, left {string.Join(" ", g.Where(f => f && f.Alive).Select(f => $"{f.GetType().Name} {f.transform.position} {(f.Center-h.Center).magnitude:0.0} m"))}, doing {h.Guise?.Now?.Id}"); } Foe near = null; float best = 9e9f; foreach (var f in g) if (f && f.Alive) { float m = (f.Center-h.Center).sqrMagnitude; if (m < best) { best = m; near = f; } } if (!near) break; best = Mathf.Sqrt(best); if (best < d.Chain[0].Reach+.8f) near_ += Time.deltaTime; Aim(near.Center);
                    float want = d.Chain[0].Reach*.75f; Controls.AutoMove = best > want ? Vector2.up : best < want*.4f ? Vector2.down : new Vector2(Mathf.Sin(t*.8f)*.5f, 0); Controls.Keep("boost", best > want+4); Controls.Keep("fire", best < want+1.4f+(h.Guise?.Leap ?? 0)); if (h.Guise != null && h.Guise.Guarding) held += Time.deltaTime; bool warned = Telegraph.Live.Any(s => s.Age > s.Span*.5f && (s.T.position-h.Center).magnitude < 7); Controls.Keep("block", warned && h.Guise != null && h.Guise.Now == null);
                    if ((skill -= Time.deltaTime) < 0 && best < Mathf.Clamp(d.Skills[next-1].Reach*.8f, 9, 22)) { skill = 2.2f; Controls.Press("skill"+next); next = next%3+1; } if (h.Ult >= 1 && best < 8) Controls.Press("ultimate"); if (!pictured && t > 3 && best < 5) { pictured = true; yield return Shot($"{d.Id}_fight_{round}"); } yield return null;
                }
                Controls.LetGo(); times.Add(t); lost.Add(1-worst); log.AppendLine($"  {d.Id} round {round+1}: {Num(t, "0.0")} s, {(h.Guise != null ? h.Guise.Landed-landed : 0)} blows landed, in reach {Num(near_, "0.0")} s, guard up {Num(held, "0.0")} s, controls locked {Num(locked, "0.0")} s, pictures over 50 ms {Num(slow, "0.0")} s, least life {worst:0%}{(h.Dead ? ", beaten" : "")}"); if (h.Dead) yield return Until(() => !h.Dead, 6); yield return Wait(.6f);
            }
            Check($"{d.Id}: ends a normal group ({string.Join(", ", times.Select(x => Num(x, "0.0")))} s, took {lost.Average():0%} of its life)", times.Count(x => x < 69) == 3); fights.Add((d.Id, times.Average(), lost.Average()));
        }
        IEnumerator SuitFight()
        {
            var h = Game.Hero; yield return Place(Yard, Vector3.forward); yield return Choose("suit"); if (!h.Armored) h.Change(Form.Suit, true); var times = new List<float>();
            for (int round = 0; round < 5; round++) { yield return Place(Yard, Vector3.forward); h.Health = h.MaxHealth; h.Shield = h.MaxShield; h.Energy = h.MaxEnergy; h.Ult = 0; foreach (var k in h.Powers.Skills) k.Left = 0; var g = Group(); float from = Time.time; yield return Fight(() => g.All(f => !f || !f.Alive), 70); times.Add(Time.time-from); Controls.LetGo(); yield return Until(() => !h.Dead, 6); yield return Wait(.6f); }
            log.AppendLine($"  halcyon with rifle and abilities: {string.Join(", ", times.Select(x => Num(x, "0.0")))} s"); float suit = times.Average(); foreach (var f in fights) Check($"{f.who} needs {Num(f.time/suit)} times as long as HALCYON", f.time > suit*.45f && f.time < suit*2);
        }
    }
}
#else
namespace Nexus { public sealed partial class Walkthrough { System.Collections.IEnumerator BeingPart(string p) => null; } }
#endif
