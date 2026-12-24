#if !NEXUS_SIM
using System;
using System.Collections.Generic;
using System.Linq;
using Nexus.Net;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Pilot C: the same being walks between realms with different laws. Every realm is a place of its own in the scene, made ready while the being is
    /// still in the other one. Rules and saves work in the space of the realm; the picture turns a round realm under the hero, so that for body and
    /// camera down stays down. Reached from the Atelier (tab World) or with the option -nexus-pilot, never in the normal game.
    /// </summary>
    [DefaultExecutionOrder(40)]
    public sealed class RealmStage : MonoBehaviour
    {
        public static RealmStage I { get; private set; }
        /// <summary>Is the hero in one of the pilot realms?</summary>
        public static bool Away => I && I.Now != null && I.Now.Realm != RealmBook.Meridian;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Forget() => I = null;

        public sealed class Site { public Realm Realm; public MatterStage Stage; public Vector3 At; public Quaternion Turn = Quaternion.identity; public double Asked, Cost; public Vector3 Out(V3 p) => Stage ? Stage.Out(p) : new Vector3(p.X, p.Y, p.Z); public V3 In(Vector3 p) => Stage ? Stage.In(p) : new V3(p.x, p.y, p.z); }
        public Site Now { get; private set; }
        public Traveller Me { get; private set; }
        /// <summary>The same checks a server makes. Here it stands in the game.</summary>
        public Gatehouse House { get; private set; }
        public Doer Doer { get; } = new Doer { Id = "me" };
        /// <summary>Measured: seconds of getting ready, main thread for preparing, longest frame meanwhile, the change itself, writing the save, longest frame of the second after and when it was.</summary>
        public sealed class Crossed { public string Way; public float Prepare, Ready, WorstBefore, Change, Keep, WorstAfter, WorstAt; public CrossNo No; /** The gate had to look twice, because something was earned on the way. */ public bool Again; }
        public readonly List<Crossed> Log = new List<Crossed>();
        public CrossNo Last { get; private set; }
        readonly Dictionary<string, Site> sites = new Dictionary<string, Site>();
        Passage going; Ticket ticket; Crossed log; float since, after, nextTry; Material sky, oldSky; bool started; float gravity = 1; Light sun;
        static readonly Vector3 PebbleAt = new Vector3(-1700, 260, 900), TerracesAt = new Vector3(-1732, 60, -932), YardAt = new Vector3(-1700, 120, 2200);
        static long Clock => (long)Time.realtimeSinceStartupAsDouble;

        /// <summary>Called once at the start. Without option or Atelier nothing of the pilots runs.</summary>
        public static void Create(Transform parent)
        {
            var s = Showroom.I; if (s) foreach (var (name, realm, info) in new[] { ("Realm: The Pebble", "pebble", "A small round world with little gravity. The way back is the gate where you arrive"), ("Realm: Terraces, new rules", "terraces", "The block island, worked by the same rules as every other ground. Your own island is not touched"), ("Realm: Proving Ground", "yard", "Break, gather, build, forge. Fire breaks, aim gathers, reload builds, form forges") }) { string to = realm; s.Entries.Add(new Showroom.Entry { Tab = Showroom.Tabs[4], Name = name, Effect = true, Size = 9, Info = info, Run = () => { if (Game.Auto && !PilotDoor.Bot) return; Hud.Close(); s.Leave(); Open(parent).StartFrom(to); } }); }
            if (Environment.GetCommandLineArgs().Any(a => a == "-nexus-pilot")) Open(parent).Gates();
        }
        public static RealmStage Open(Transform parent) { if (I) return I; I = Kit.Child(parent, "Realms").gameObject.AddComponent<RealmStage>(); MatterTool.Create(I.transform); return I; }
        void Awake()
        {
            var key = new byte[32]; new System.Random(Environment.TickCount).NextBytes(key); island = Island(); House = new Gatehouse(key); Me = new Traveller { Id = "me", Has = f => Game.Profile.Flag(f), State = Owned }; Now = Of(RealmBook.Meridian); House.Enter(Me); StartCoroutine(FirstUse());
            var save = Save; if (save != null) { Doer.Bag.Load(save.bag); foreach (string t in save.things) { var m = Made.Load(t); if (m != null) Doer.Things.Add(m); } } Doer.Bag.Room = 400_000_000;
        }
        void OnDestroy() { Restore(); if (sky) Destroy(sky); if (I == this) I = null; }
        /// <summary>Longest frame while the shaders of the realms were drawn for the first time, in milliseconds. The driver compiles them then.</summary>
        public float FirstDraw { get; private set; }
        System.Collections.IEnumerator FirstUse()
        {
            var box = GameObject.CreatePrimitive(PrimitiveType.Quad); Destroy(box.GetComponent<Collider>()); var m = Instantiate(box.GetComponent<MeshFilter>().sharedMesh); m.SetColors(new Color32[m.vertexCount]); box.SetActive(false);
            for (int k = 0; k < 2; k++)
            {
                var mat = MatterStage.Dress(k == 0); var g = new GameObject("first use"); g.transform.SetParent(Cam.I ? Cam.I.transform : transform, false); g.transform.localPosition = Vector3.forward*3; g.transform.localScale = Vector3.one*.004f; g.AddComponent<MeshFilter>().sharedMesh = m; g.AddComponent<MeshRenderer>().sharedMaterial = mat;
                for (int i = 0; i < 4; i++) { yield return null; FirstDraw = Mathf.Max(FirstDraw, Time.unscaledDeltaTime*1000); } Destroy(g); Destroy(mat);
            }
            Destroy(m); Destroy(box);
        }
        // The pilots keep their own file next to the save of the game, so that nothing they do can harm that one.
        static string File => Game.SaveFile.Replace(".json", "_realms.json");
        static RealmSave held; static string heldOf;
        static RealmSave Save
        {
            get
            {
                if (held != null && heldOf == File) return held; heldOf = File; held = null;
                foreach (string p in new[] { File, File+".bak" }) try { if (System.IO.File.Exists(p)) { held = JsonUtility.FromJson<RealmSave>(System.IO.File.ReadAllText(p)); if (held != null) break; } } catch (Exception e) { Debug.LogWarning("Nexus: "+p+" is not readable ("+e.Message+")"); }
                return held = (held ?? new RealmSave()).Tidy();
            }
        }
        /// <summary>State, place and ground to the disk, first beside the old file and then in its place.</summary>
        public void Write()
        {
            Store(); try { string t = File+".tmp"; System.IO.File.WriteAllText(t, JsonUtility.ToJson(Save)); if (System.IO.File.Exists(File)) System.IO.File.Copy(File, File+".bak", true); System.IO.File.Copy(t, File, true); System.IO.File.Delete(t); } catch (Exception e) { Debug.LogWarning("Nexus: could not save the realms ("+e.Message+")"); }
        }
        /// <summary>For the test bot: begin without anything from an earlier run.</summary>
        public static void Wipe() { Close(); foreach (string p in new[] { File, File+".bak" }) if (System.IO.File.Exists(p)) System.IO.File.Delete(p); held = null; }
        void OnApplicationQuit() => Write(); void OnApplicationPause(bool p) { if (p) Write(); }

        /// <summary>Everything that has to be the same on the other side, in one line.</summary>
        static readonly List<Num> none = new List<Num>();
        public static string Carried() => Owned()+(Game.Hero ? Game.Hero.Form.ToString() : "");
        /// <summary>What the gate compares before and after. The form is not in it, a strong one may run out on the way.</summary>
        static string Owned()
        {
            // The whole profile. Clock, playing time and the prices of the market belong to the world and go on meanwhile.
            var d = Game.Profile.Data; float time = d.playtime; double saved = d.saved; var supply = d.supply; d.playtime = 0; d.saved = 0; d.supply = none;
            try { return JsonUtility.ToJson(d); } finally { d.playtime = time; d.saved = saved; d.supply = supply; }
        }

        // ---------------------------------------------------------------- places
        public Site Of(Realm r)
        {
            if (sites.TryGetValue(r.Id, out var s)) return s; s = sites[r.Id] = new Site { Realm = r }; if (r.Ground == null) return s; double began = Time.realtimeSinceStartupAsDouble;
            bool cubes = r.Ground == "terraces"; MatterGrid grid; if (cubes) grid = (island ?? Island()).Result.Grid; else grid = new MatterGrid(Grounds.Get(r.Ground));
            // The Terraces start as a copy of the island in the save, with everything built there. From the first save of the realm on it has its own copy,
            // and nothing ever goes back into the text of the old island.
            var w = new MatterWorld(r.Id, grid, r.Laws, cubes, new MatterRules { Regrow = 0 }); w.Find = id => id == Doer.Id ? Doer : null;
            var visit = Save.Visit(r.Id); string bad = MatterWire.LoadText(w, visit.matter); if (bad != null) Debug.LogWarning("Nexus: the ground of "+r.Id+" starts anew, its save "+bad);
            s.At = r.Id == "pebble" ? PebbleAt : r.Id == "terraces" ? TerracesAt : YardAt; s.Stage = MatterStage.Create("realm_"+r.Id, transform, s.At, w);
            if (r.Id == "pebble") { w.Plots.Add(new Plot { Id = "arrival", Guarded = true, X0 = -4, Y0 = 20, Z0 = -4, X1 = 4, Y1 = 48, Z1 = 4 }); Gate(s, new Vector3(0, PebbleGround.R+1, 7), 0, "pebble_home", "Back to Meridian"); Gate(s, new Vector3(6, PebbleGround.R+.4f, -4), 125, "pebble_out", "To the Terraces"); }
            if (r.Id == "yard") { w.Plots.Add(new Plot { Id = "arrival", Guarded = true, X0 = -3, Y0 = -4, Z0 = -16, X1 = 3, Y1 = 8, Z1 = -10 }); Gate(s, new Vector3(0, 0, -15), 0, "yard_home", "Back to Meridian"); }
            if (r.Id == "terraces") { var t = Top(w); w.Plots.Add(new Plot { Id = "arrival", Guarded = true, X0 = 30, Y0 = (int)t.Y-3, Z0 = 30, X1 = 34, Y1 = (int)t.Y+6, Z1 = 36 }); Gate(s, new Vector3(32, t.Y, 35), 0, "pebble_in", "To the Pebble"); Gate(s, new Vector3(28, Top(w, 28, 31).Y, 31), 90, "terraces_out", "Back to Meridian"); }
            s.Stage.gameObject.SetActive(true); s.Cost = (Time.realtimeSinceStartupAsDouble-began)*1000; return s;
        }
        /// <summary>The whole island is made beside the game as soon as the pilots begin.</summary>
        static System.Threading.Tasks.Task<VoxelWorld> Island() { string old = Game.Profile.Data.voxels; return System.Threading.Tasks.Task.Run(() => { var v = new VoxelWorld(); v.Load(old); return v; }); }
        System.Threading.Tasks.Task<VoxelWorld> island;
        static V3 Top(MatterWorld w, int x = 32, int z = 32) { int y = 47; while (y > 1 && (!w.Grid.Solid(x, y, z) || Matters.Get(w.Grid.Id(x, y, z)).Breaks == BreakWay.Splinter || w.Grid.Id(x, y, z) == (byte)Block.Leaves)) y--; return new V3(x+.5f, y+1.05f, z+.5f); }
        void Gate(Site s, Vector3 at, float yaw, string way, string label)
        {
            var t = Kit.Child(s.Stage.Root, "gate_"+way, at); t.localRotation = Quaternion.FromToRotation(Vector3.up, s.Realm.Laws.Pull == Pull.Centre ? at.normalized : Vector3.up)*Quaternion.Euler(0, yaw, 0); var m = Kit.Spawn("city/portal_gate", t); m.transform.localPosition = Vector3.zero; m.transform.localRotation = Quaternion.identity; m.transform.localScale = Vector3.one*.62f;
            var n = m.Node("disc"); if (n) n.GetComponent<MeshRenderer>().sharedMaterial = Fx.Mat(7, way.EndsWith("home") || way.EndsWith("out") ? Fx.Amber : Fx.Violet, Fx.Teal, Vector4.one, .4f); gates.Add((t, way, s)); uses.Add(Use.Add(Vector3.up*1.3f, 3.2f, label, () => Go(way), () => Now == s && going == null, t));
        }
        readonly List<Use> uses = new List<Use>(); readonly List<(Transform t, string way, Site s)> gates = new List<(Transform, string, Site)>();

        /// <summary>With the start option there are two gates in the city as well.</summary>
        void Gates()
        {
            foreach (var (way, label) in new[] { ("terraces_in", "To the Terraces, new rules"), ("pebble_direct", "To the Pebble"), ("yard_in", "To the Proving Ground") }) { var p = RealmBook.Way(way); uses.Add(Use.Add(new Vector3(p.At.X, p.At.Y+1, p.At.Z), 2.6f, label, () => Go(way), () => Now.Realm == RealmBook.Meridian && going == null)); }
            var s = Save; if (s.Any && s.realm != "meridian") resume = true;
        }
        bool resume;

        // ---------------------------------------------------------------- the way
        /// <summary>From the Atelier: the being starts at the gate of the realm, wherever it was.</summary>
        public void StartFrom(string realm) { pending = realm; pendingT = 1.2f; } string pending; float pendingT;

        /// <summary>Starts a crossing. Nothing changes before the other side is ready, and if it does not get ready the being stays.</summary>
        public CrossNo Go(string way)
        {
            var h = Game.Hero; if (going != null) return Last = CrossNo.Busy; if (h.Dead || h.Riding || Story.I && Story.I.Running || Race.I.Active || Mawgrid.Now || VoxelZone.Inside || Showroom.Inside || FreePlay.Now != FreePlay.Kind.None) { if (!h.Dead) { Hud.Note("Finish what you are doing first"); Sfx.Ui("ui_error"); } return Last = CrossNo.Busy; }
            Fill(); Last = House.Leave(Me, way, Clock, out ticket); if (Last != CrossNo.None) { Hud.Note(Why(Last, RealmBook.Way(way))); Sfx.Ui("ui_error"); return Last; }
            going = RealmBook.Way(way); var to = Of(RealmBook.Get(going.To)); log = new Crossed { Way = way }; since = Time.realtimeSinceStartup; Warm(to); Sfx.Play("portal_open", h.Center); return CrossNo.None;
        }
        /// <summary>Says what to do, not only that it does not go on: whoever is attacked at a gate must know how long to keep out of the blows.</summary>
        string Why(CrossNo n, Passage p) => n == CrossNo.Far ? "Step closer to the gate" : n == CrossNo.Fighting ? Loc.F("Not in the middle of a fight. The gate opens after {0} s without a hit", Mathf.Max(1, Mathf.CeilToInt((float)(p.Calm-(Me.Age-Me.LastHit))))) : n == CrossNo.Full ? "This realm is full" : n == CrossNo.TooTall ? "You are too large for this realm" : n == CrossNo.Shut ? "This way is still closed" : "The way does not open";
        /// <summary>Brings everything near the exit into memory. Called early when a being walks towards a gate.</summary>
        public void Warm(Site s)
        {
            if (!s.Stage || s.Asked > 0) return; s.Asked = Time.realtimeSinceStartupAsDouble; s.Stage.gameObject.SetActive(true); bool ball = s.Realm.Id == "pebble"; s.Stage.Load(ball ? new V3(0, 0, 0) : Exit(s.Realm, null), ball ? 60 : 70);   // the exit on the Pebble is only known once its ground is
        }
        V3 Exit(Realm r, Passage p) { if (r.Id == "terraces") return Top(Of(r).Stage.World); if (r.Id == "pebble") { var g = Of(r).Stage.World.Grid; int y = 46; while (y > 0 && !g.Solid(0, y, 0)) y--; return new V3(0, y+1.6f, 0); } return p != null ? p.Exit : r.Entry; }

        void Fill()
        {
            var h = Game.Hero; Me.At = Now.In(h.transform.position); Me.Yaw = h.transform.eulerAngles.y; Me.Age = Time.timeAsDouble;
            // The gates of the pilot stand where the ground is, the book only knows the realm. One reach decides for both.
            foreach (var (t, way, s) in gates) if (s == Now) { var p = RealmBook.Way(way); if ((t.position-h.transform.position).magnitude < p.Reach+1) Me.At = p.At; }
            if (hurtAt > 0) Me.LastHit = hurtAt; Doer.At = Now.In(h.Center); Doer.Seq = 0;
            float law = Now.Realm.Laws.Power("matter"); int best = 0; foreach (var q in Doer.Things) best = Mathf.Max(best, q.Force); Doer.Strength = (int)((h.Form == Form.Civilian ? 25 : h.Form == Form.Overdrive ? 95 : h.Form == Form.Ascended ? 130 : 60)*law)+(MatterTool.Holding ? best : 0); Doer.Reach = 34;
        }
        /// <summary>The doer as it stands now, for tools and abilities.</summary>
        public Doer Ready() { Fill(); return Doer; }

        float health = -1, writeNext = 45; double hurtAt;
        void Update()
        {
            var h = Game.Hero; if (!h || Game.State != Mode.Play || !World.Ready) return; float dt = Time.deltaTime;
            float total = h.Health+h.Shield; if (health >= 0 && total < health-.5f) hurtAt = Time.timeAsDouble; health = total;
            if (pending != null && !Showroom.Inside && (pendingT -= Time.unscaledDeltaTime) <= 0) { string to = pending; pending = null; var way = RealmBook.Passages.First(p => p.From == "meridian" && p.To == to); h.Teleport(new Vector3(way.At.X, way.At.Y+.1f, way.At.Z), 0); hurtAt = 0; Me.LastHit = -1000; Go(way.Id); }
            if (resume) { resume = false; Resume(Save); }
            if (Away && (writeNext -= Time.unscaledDeltaTime) <= 0) { writeNext = 45; Write(); }
            if (going != null) Cross();
            else
            {
                if (log != null) { after += Time.unscaledDeltaTime; if (Time.unscaledDeltaTime*1000 > log.WorstAfter) { log.WorstAfter = Time.unscaledDeltaTime*1000; log.WorstAt = after; } if (after > 1) log = null; }
                // Whoever comes near a gate gets the other side prepared.
                for (int i = 0; i < gates.Count; i++) if (gates[i].s == Now && (gates[i].t.position-h.transform.position).sqrMagnitude < 14*14) Warm(Of(RealmBook.Get(RealmBook.Way(gates[i].way).To)));   // by number: a new realm brings its own gates
            }
            if (Now.Stage) { Turn(h); Now.Stage.World.Tick(dt*Now.Realm.Laws.Time); var q = Now.In(h.transform.position); if (q.Sqr > Now.Realm.Size*Now.Realm.Size || Now.Realm.Laws.Pull == Pull.Even && q.Y < -40) { h.Teleport(Now.Out(Exit(Now.Realm, null)), h.transform.eulerAngles.y); Hud.Note("The realm brought you back"); } }
        }

        void Cross()
        {
            log.WorstBefore = Mathf.Max(log.WorstBefore, Time.unscaledDeltaTime*1000); var to = Of(RealmBook.Get(going.To)); bool there = !to.Stage || to.Stage.Ready(to.Realm.Id == "pebble" ? new V3(0, 0, 0) : Exit(to.Realm, null), 40);
            if (!there) { if (Time.realtimeSinceStartup-since > 20) { House.Cancel(Me, ticket); Last = log.No = CrossNo.Late; Log.Add(log); going = null; log = null; Hud.Note("The way closed again"); } return; }
            log.Ready = Time.realtimeSinceStartup-since; double t = Time.realtimeSinceStartupAsDouble; Last = House.Arrive(Me, ticket, Clock);
            // Something was earned or spent since the ticket was written, a foe may have burnt down meanwhile. The being is still here with all it has: the gate looks again.
            if (Last == CrossNo.Changed) { log.Again = true; Fill(); Last = House.Leave(Me, going.Id, Clock, out ticket); if (Last == CrossNo.None) Last = House.Arrive(Me, ticket, Clock); }
            log.No = Last; Log.Add(log); var p = going; going = null; ticket = null;
            if (Last != CrossNo.None) { Hud.Note(Why(Last, p)); Sfx.Ui("ui_error"); log = null; return; }
            Border(Now.Realm, to.Realm); Place(to, to.Realm == RealmBook.Meridian ? new V3(p.Exit.X, p.Exit.Y, p.Exit.Z) : Exit(to.Realm, p), p.ExitYaw); log.Change = (float)(Time.realtimeSinceStartupAsDouble-t)*1000; log.Prepare = (float)to.Cost; after = 0;
            var h = Game.Hero; Fx.Shell(h.Center, .4f, 5, .5f, Fx.White, Fx.Violet); Fx.Warp(h.Center, 9, .5f, .1f); Sfx.Play("teleport", h.Center); Hud.Banner(to.Realm.Name.ToUpperInvariant(), Words(to.Realm)); t = Time.realtimeSinceStartupAsDouble; Game.Save(); Write(); log.Keep = (float)(Time.realtimeSinceStartupAsDouble-t)*1000;
        }
        /// <summary>What was dug or made in a world of one's own stays there, apart from what was brought in and a small amount per week.</summary>
        void Border(Realm from, Realm to)
        {
            double now = DateTimeOffset.UtcNow.ToUnixTimeSeconds(); var a = Save.Visit(from.Id); foreach (var t in Doer.Things.ToList()) if (!a.exports.Pass(from, t, now)) { Doer.Things.Remove(t); a.things.Add(t.Save()); if (MatterTool.I && MatterTool.I.Held == t) MatterTool.I.Show(null); }
            Stayed = a.exports.Leave(from, Doer.Bag, now); var b = Save.Visit(to.Id); b.exports.Enter(to, Doer.Bag); foreach (string t in b.things) { var m = Made.Load(t); if (m != null) Doer.Things.Add(m); } b.things.Clear(); if (Stayed > 0) Hud.Note(Loc.F("{0} t stay in this world", Loc.N(Stayed/1e6f, "0.0")));
        }
        /// <summary>Grams that stayed behind at the last crossing.</summary>
        public long Stayed { get; private set; }
        static string Words(Realm r) => r.Id == "pebble" ? "A small world. Everything falls to its middle, slowly" : r.Id == "yard" ? "Break it, gather it, build something new" : r.Id == "terraces" ? "The same island, the rules of every ground" : "Your home";

        void Place(Site to, V3 at, float yaw)
        {
            var h = Game.Hero; var from = Now; Now = to; Restore(); if (from.Stage && from != to) from.Stage.gameObject.SetActive(false);
            if (to.Stage) { to.Stage.gameObject.SetActive(true); to.Stage.Root.position = to.At; if (to.Realm.Laws.Pull == Pull.Centre) { var up = new Vector3(at.X, at.Y, at.Z); to.Turn = Quaternion.FromToRotation(up, Vector3.up); to.Stage.Root.rotation = to.Turn; } Physics.SyncTransforms(); Sky_(to.Realm); }
            if (Anomaly.I) Anomaly.I.enabled = !to.Stage;                                                              // belongs to the city and would pull the gravity back to one
            Vector3 p = to.Out(at); h.Gravity = to.Realm.Laws.Gravity; h.Teleport(p, yaw); h.Safe = p; Me.Realm = to.Realm.Id;
        }
        void Restore() { if (Anomaly.I) Anomaly.I.enabled = true; if (Game.Hero) Game.Hero.Gravity = gravity; if (oldSky) { RenderSettings.skybox = oldSky; oldSky = null; Look.Refresh(); } }

        /// <summary>A round realm turns so that the hero always stands on top of it. Rules, saves and other beings never notice, they live in the realm's own space.</summary>
        void Turn(Hero h)
        {
            if (Now.Realm.Laws.Pull != Pull.Centre) return; Vector3 c = Now.At, r = h.transform.position-c; float side = r.x*r.x+r.z*r.z, len = r.magnitude; if (side < 1e-6f || len < 2) return;
            Now.Turn = Quaternion.Normalize(Quaternion.FromToRotation(r/len, Vector3.up)*Now.Turn); Now.Stage.Root.rotation = Now.Turn; h.transform.position = c+Vector3.up*len; h.Safe = c+Vector3.up*(PebbleGround.R+6); Physics.SyncTransforms();
        }

        // ---------------------------------------------------------------- light and sky
        void Sky_(Realm r)
        {
            if (r.Laws.Pull != Pull.Centre) return; if (!sky) sky = new Material(Kit.Sh("RealmSky")); oldSky = RenderSettings.skybox; RenderSettings.skybox = sky; if (!sun) sun = RenderSettings.sun;
        }
        /// <summary>After Look has set the sky of the city: this realm has its own sun, no air and light from its neighbour.</summary>
        void LateUpdate()
        {
            if (Now == null || Now.Realm.Laws.Pull != Pull.Centre || !oldSky) return; var turn = Now.Stage.Root.rotation; Color a = Kit.Hex("#5A3FC8"), b = Kit.Hex("#39C8B4"); float day = (float)(Now.Stage.World.Now*.35); var sunIn = Quaternion.Euler(0, day, 0)*new Vector3(.62f, .46f, .64f).normalized; Vector3 to = turn*sunIn;
            Shader.SetGlobalMatrix("_NxRealmTurn", Matrix4x4.Rotate(Quaternion.Inverse(turn))); Shader.SetGlobalVector("_NxRealmA", a); Shader.SetGlobalVector("_NxRealmB", b); Shader.SetGlobalVector("_NxRealmSun", sunIn); Shader.SetGlobalVector("_NxRealmNear", new Vector4(-.42f, .34f, .84f, .34f));
            bool up = to.y > -.12f; Vector3 near = turn*new Vector3(-.42f, .34f, .84f).normalized; if (!sun) sun = RenderSettings.sun; if (sun) { sun.transform.rotation = Quaternion.LookRotation(up ? -to : -(near.y > -.1f ? near : Vector3.up)); sun.color = up ? new Color(1, .90f, .76f) : new Color(.55f, .95f, .9f); sun.intensity = up ? 2.1f*Mathf.Clamp01((to.y+.12f)*5) : .5f; }
            RenderSettings.ambientSkyColor = new Color(.40f, .42f, .66f); RenderSettings.ambientEquatorColor = new Color(.30f, .38f, .50f); RenderSettings.ambientGroundColor = new Color(.20f, .17f, .30f);
            Vector3 l = up ? to : near; V("_NxSunDir", new Vector4(l.x, l.y, l.z, up ? 0 : 1)); V("_NxFogParams", new Vector4(.00005f, .0045f, 0, 8)); V("_NxFogColor", a*.04f); V("_NxFogSun", Vector4.zero); V("_NxMist", Vector4.zero); V("_NxWeather", new Vector4(0, .1f, up ? 0 : 1, 0)); V("_NxCloudShadow", new Vector4(0, 0, 1/2600f, 0)); V("_NxShafts", new Vector4(0, 0, 140, .6f)); V("_NxRift", Vector4.zero);
        }
        static void V(string n, Vector4 v) => Shader.SetGlobalVector(n, v);

        // ---------------------------------------------------------------- saves
        /// <summary>Collects place, state and all changed ground. Write puts it on the disk.</summary>
        public void Store()
        {
            var s = Save; var h = Game.Hero; if (!h) return; var p = Now.In(h.transform.position); s.realm = Now.Realm.Id; s.x = p.X; s.y = p.Y; s.z = p.Z; s.yaw = h.transform.eulerAngles.y; s.health = h.Health; s.shield = h.Shield; s.energy = h.Energy; s.ult = h.Ult; s.form = h.Form.ToString(); s.formTime = h.FormTime; s.bag = Doer.Bag.Save(); s.things = Doer.Things.Select(t => t.Save()).ToList();
            s.rests = h.Powers.Skills.Where(k => k != null && k.Id != null).Select(k => k.Id+":"+k.Left.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture)).ToList();
            foreach (var q in sites.Values) if (q.Stage) { var v = s.Visit(q.Realm.Id); v.matter = MatterWire.SaveText(q.Stage.World); v.seconds = q.Stage.World.Now; }
        }
        /// <summary>Puts the being back where the save says, with the state it had there.</summary>
        public void Resume(RealmSave s)
        {
            var r = RealmBook.Get(s.realm); var to = Of(r); Warm(to); if (to.Stage) to.Stage.Finish(); var h = Game.Hero; Place(to, new V3(s.x, s.y, s.z), s.yaw); House.Enter(Me);
            if (Enum.TryParse(s.form, out Form f) && f != h.Form) { if (f != Form.Civilian && h.Form == Form.Civilian) h.Change(Form.Suit, true); h.Change(f, true); } h.Health = Mathf.Clamp(s.health, 1, h.MaxHealth); h.Shield = Mathf.Clamp(s.shield, 0, h.MaxShield); h.Energy = Mathf.Clamp(s.energy, 0, h.MaxEnergy); h.Ult = Mathf.Clamp01(s.ult);
            foreach (string t in s.rests) { int k = t.IndexOf(':'); if (k < 1 || !float.TryParse(t.Substring(k+1), System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out float left)) continue; foreach (var q in h.Powers.Skills) if (q != null && q.Id == t.Substring(0, k)) q.Left = Mathf.Clamp(left, 0, 600); }
        }
        /// <summary>Forgets everything of the pilots that is in memory, as if the program had ended. What was written stays on the disk.</summary>
        public static void Close() { if (!I) return; var p = I.transform.parent; I.Place(I.Of(RealmBook.Meridian), RealmBook.Meridian.Entry, 0); foreach (var u in I.uses) u.Remove(); DestroyImmediate(I.gameObject); I = null; held = null; }
    }
}
#endif
