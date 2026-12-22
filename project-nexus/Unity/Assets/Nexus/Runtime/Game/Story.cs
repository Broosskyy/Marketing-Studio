using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Directs the opening, the Fold event over the plaza and the boss, then hands the city to the player.</summary>
    public sealed class Story : MonoBehaviour
    {
        public static Story I; Quest quest; public Quest Quest => quest; public bool Running => quest != null && !quest.Done; bool gear = true; Transform chest; float started; int wave; Vector3 Plaza => World.On("plaza_center"); public float Best; float talk;
        public static void Create(Transform root) { I = new GameObject("Story").AddComponent<Story>(); I.transform.SetParent(root, false); I.title = true; Director.Create(I.transform); } bool title; float orbit;
        
        /// <summary>What the story currently permits: the suit is locked before the first suit-up and in the Undercroft, the energy form until chapter four unlocks it.</summary>
        public bool Allow(string what)
        {
            if (what == "suit") return gear && !Undercroft.NoSuit;
            if (what == "ascend") return Game.Dev || Game.Profile.Flag(Campaign.Ascend);
            return true;
        }
        public void Report(string ev, int n)
        {
            quest?.Report(ev, n);
            Director.Report(ev, n);
            if (Activities.I) Activities.I.Report(ev, n);
        }
        public Vector3? Goal { get { var s = quest?.Now; if (s == null) return Director.Goal; if (s.Anchor == null) return null; return s.Id == "rift" ? Plaza+Vector3.up*45 : s.Id == "deck" ? World.On("start_roof") : World.At(s.Anchor); } }

        public void Opening()
        {
            title = false; gear = false; wave = 0; broken = false; quest = Nexus.StoryQuests.Opening(); quest.Entered += Enter; quest.Finished += s => { Game.Profile.Earn(s.Credits); if (s.Xp > 0) Game.Profile.Learn(s.Xp); Sfx.Ui("ui_objective", .7f); }; quest.Completed += Done; started = Time.time; Look.Hour = 17.35f; Look.Weather = Sky.Clear; Life.Panic = false; Sfx.Song("explore_base", "explore_top"); var h = Game.Hero; Vector3 p = h.transform.position; h.Rig.Play("idle", 0);
            Cam.Direct(() => { Controls.Locked = false; Cam.Yaw = 180; Cam.Pitch = 4; Cam.Snap(); quest.Begin(); Hud.Say("Juno", "Forty-one parcels, one lunch break, zero crashes. Halcyon, tell me that was the last one.", 5.5f); StartCoroutine(Later(6, () => Hud.Say("Halcyon", "One left. Concord Plaza. The straight route is down.", 4.5f))); },
                new Cam.Shot { A = new Vector3(150, 62, -230), B = new Vector3(96, 88, -150), LookA = new Vector3(0, 70, 0), LookB = new Vector3(0, 90, 60), Time = 5, FovA = 52, FovB = 46 }, new Cam.Shot { A = new Vector3(-46, 26, -36), B = new Vector3(-22, 20, 4), LookA = new Vector3(0, 28, 60), LookB = new Vector3(6, 60, 120), Time = 4.4f, FovA = 58, FovB = 50 }, new Cam.Shot { A = p+new Vector3(3.4f, 1.1f, -4.8f), B = p+new Vector3(1.7f, 1.5f, -2.6f), LookA = p+Vector3.up*1.25f, LookB = p+Vector3.up*1.5f, Time = 4.2f, FovA = 40, FovB = 34 }); Hud.Say("", "Meridian. Nineteen years after the Fold.", 6.5f);
        }
        IEnumerator Later(float s, Action a) { yield return new WaitForSeconds(s); a(); }
        void Enter(Step s)
        {
            Hud.Objective(s.Title, s.Hint); switch (s.Id)
            {
                case "suit": gear = true; Hud.Help(Loc.F("Press {0} to suit up", Controls.Key("suit"))); break; case "jump": Hud.Help(Loc.F("{0} in the air, or {1}, starts flight", Controls.Key("jump"), Controls.Key("fly"))); Hud.Say("Halcyon", "Seals closed. Wings are yours.", 3.5f); break; case "fly": Hud.Help(Loc.F("{0} boost  ·  {1} rise  ·  {2} descend  ·  {3} dash", Controls.Key("boost"), Controls.Key("jump"), Controls.Key("down"), Controls.Key("dash"))); break;
                case "rift": Hud.Help(""); StartCoroutine(RiftOpens()); break; case "swarm": Hud.Help(Loc.F("{0} aim  ·  {1} fire  ·  {2} melee  ·  {3}-{4} abilities  ·  {5} lock on", Controls.Key("aim"), Controls.Key("fire"), Controls.Key("melee"), Controls.Key("skill1"), Controls.Key("skill4"), Controls.Key("lock"))); StartCoroutine(Swarm()); Hud.Say("Juno", "Those are game pieces. Why are game pieces eating the fountain?", 4.5f); break; case "slam": Hud.Help(Loc.F("Gain height, then hold {0} and {1}, or press {0} while falling", Controls.Key("down"), Controls.Key("boost"))); Hud.Say("Halcyon", "Something large is coming through. Clear the square first. From above.", 5); break;
                case "maw": Hud.Help(""); StartCoroutine(Boss()); break; case "loot": Reward(); break; case "upgrade": Hud.Help(Loc.F("{0} opens inventory and skills. The workbench is in the Parcel Garage", Controls.Key("inventory"))); Hud.Say("Halcyon", "That core is worth a year of rent. Spend it before the district council hears of it.", 5.5f); break;
            }
        }
        IEnumerator RiftOpens()
        {
            yield return new WaitForSeconds(1.2f); Life.Panic = true; Vector3 at = Plaza+Vector3.up*78; Anomaly.Tear(at, 62); Sfx.Ui("stinger_anomaly"); Sfx.Play("thunder", at, 1, 1, 120); Look.Weather = Sky.Storm; Cam.Quake(Game.Hero.Center, .6f, 60); Vector3 c = Game.Hero.Center; bool far = (at-c).magnitude > 60; if (far) { Vector3 d = (at-c).normalized, s = Vector3.Cross(Vector3.up, d); Game.Hero.Invulnerable = 6; Cam.Direct(() => { Controls.Locked = false; Cam.Face(at-Game.Hero.Center); Cam.Snap(); }, new Cam.Shot { A = c-d*5+s*2+Vector3.up*1.2f, B = c-d*7+s*3+Vector3.up*2, LookA = at, LookB = at, Time = 2.6f, FovA = 60, FovB = 44 }, new Cam.Shot { A = at+new Vector3(48, -58, -70), B = at+new Vector3(30, -62, -60), LookA = at, LookB = at+Vector3.down*30, Time = 3, FovA = 62, FovB = 56 }); } Hud.Banner("REALITY ANOMALY", "Concord Plaza"); Anomaly.Grow(Plaza, 62, 14); Sfx.Song("combat_base", "combat_top"); Sfx.Intensity(.3f); yield return new WaitForSeconds(3); Hud.Say("Juno", "The Fold. Not again. Not over my lunch spot.", 4);
        }
        IEnumerator Swarm()
        {
            Vector3 c = Plaza; T At<T>(float a, float r, float y = 0) where T : Foe { Vector3 p = c+Quaternion.Euler(0, a, 0)*Vector3.forward*r; if (y <= 0 && Kit.Ground(p, out var g, 8, 20)) p = g.point; else p += Vector3.up*y; var f = Foe.Spawn<T>(p, a+180); f.Awake = true; f.Sense = 200; return f; }
            for (int i = 0; i < 5; i++) { At<Skitter>(i*72, 13); yield return new WaitForSeconds(.18f); } for (int i = 0; i < 3; i++) { At<Kite>(i*120+30, 20, 16); yield return new WaitForSeconds(.25f); } while (Foe.All.Count > 4) yield return new WaitForSeconds(.3f); if (Step("swarm")) { At<Lancer>(60, 17); At<Lancer>(240, 17); yield return new WaitForSeconds(1); for (int i = 0; i < 4; i++) { At<Skitter>(i*90+20, 15); yield return new WaitForSeconds(.15f); } } while (Foe.All.Count > 3 && Step("swarm")) yield return new WaitForSeconds(.3f); if (Step("swarm")) { At<Brute>(180, 19); Hud.Say("Halcyon", "Heavy unit. It guards its front. Break the shield or go around.", 4.5f); for (int i = 0; i < 2; i++) At<Kite>(i*180, 20, 14); } while (Step("swarm")) { if (Foe.All.Count < 3) At<Skitter>(Kit.R(0, 360), 15); yield return new WaitForSeconds(1.2f); }
        }
        bool Step(string id) => quest != null && quest.Now?.Id == id;
        IEnumerator Boss()
        {
            yield return new WaitForSeconds(1); foreach (var f in Foe.All.ToArray()) f.Take(new Hit { Damage = 9999, Dir = Vector3.up, Point = f.Center }); Sfx.Song("boss_base", "boss_top"); Sfx.Intensity(.55f); Vector3 b = World.On("boss_spawn"); var h = Game.Hero; if ((h.transform.position-b).magnitude < 20) h.Teleport(Safe(b+Vector3.back*34), 0); var m = Mawgrid.Spawn(b, 180); m.Fallen = Fallen; h.Invulnerable = 6; Cam.Direct(() => { Controls.Locked = false; Cam.Face(b+Vector3.up*6-Game.Hero.Center); Cam.Snap(); Hud.Boss(true); }, new Cam.Shot { A = b+new Vector3(18, 3, -30), B = b+new Vector3(15, 2.4f, -27), LookA = b+Vector3.up*34, LookB = b+Vector3.up*5, Time = 1.5f, FovA = 66, FovB = 60 }, new Cam.Shot { A = b+new Vector3(9, 3, -24), B = b+new Vector3(4, 3.4f, -20), LookA = b+Vector3.up*6, LookB = b+Vector3.up*6.4f, Time = 3, FovA = 52, FovB = 46 }); yield return new WaitForSeconds(2.2f); Hud.Banner("MAWGRID", "Eater of labyrinths"); yield return new WaitForSeconds(3.5f); Hud.Say("Halcyon", "Its armour is fed by four pylons on the back. Air superiority would help.", 5);
        }
        static Vector3 Safe(Vector3 p) => Kit.Ground(p, out var g, 20, 40) ? g.point+Vector3.up*.1f : p;
        void Fallen()
        {
            Hud.Boss(false); Anomaly.Close(); Anomaly.Shrink(18); Life.Panic = false; Look.Weather = Sky.Clear; Sfx.Ui("stinger_victory"); Vector3 c = World.On("boss_spawn"); for (int i = 0; i < 14; i++) Pickup.Drop(i < 8 ? "credits" : i < 12 ? "voxel" : "prism", i < 8 ? 25 : 1, c+Vector3.up*3+UnityEngine.Random.insideUnitSphere*2, 1.4f); bool first = Game.Profile.Add("trophy_maw", 1, true); Game.Profile.Add("maw_heart"); Hud.Loot("Labyrinth Heart", Looks.Rarity(Rarity.Mythic), true); Controls.Locked = false; var h = Game.Hero; Cam.Face(c-h.Center); Cam.Snap(); Hud.Banner("THE PLAZA IS YOURS", "Mawgrid defeated"); StartCoroutine(Later(3, () => { Game.Music(); Game.Report("boss"); }));
        }
        void Reward()
        {
            Vector3 p = Safe(Plaza+new Vector3(0, 0, -11)); var m = Kit.Spawn("creatures/chest", transform); m.transform.SetPositionAndRotation(p, Quaternion.Euler(0, 180, 0)); m.transform.localScale = Vector3.one*1.7f; chest = m.transform; Fx.Beam(p, p+Vector3.up*40, 1.2f, 1.4f, Fx.White, Fx.Amber); var beam = Fx.Surface(chest, Fx.Cross, 5, Fx.Amber*.6f, Fx.Amber*.3f, new Vector4(1, 0, 0, 0), .4f); beam.transform.localRotation = Quaternion.Euler(-90, 0, 0); beam.transform.localScale = new Vector3(.8f, .8f, 14); Sfx.Ui("ui_reward"); Hud.Say("Juno", "It left a box. Monsters never leave a box.", 3.5f); Use u = null; u = Use.Add(p+Vector3.up, 3.6f, "Open", () => { u.Remove(); Destroy(beam.gameObject); StartCoroutine(OpenChest(m)); });
        }
        IEnumerator OpenChest(NxModel m)
        {
            Sfx.Play("chest_open", m.transform.position); var lid = m.Node("lid"); for (float t = 0; t < 1; t += Time.deltaTime*1.6f) { if (lid) lid.localRotation = Quaternion.Euler(-112*Kit.OutBack(t), 0, 0); yield return null; } Vector3 p = m.At("loot")+Vector3.up*.4f; Fx.Explode(p, 2.4f, Boom.Gold, false); Fx.Emit(Puff.Spark, p, Vector3.up, .4f, 60, 9, .06f, 1.6f, Fx.Amber); string[] gifts = { "helix", "shiny_mercury", "impact_bloom" }; foreach (var g in gifts) { Pickup.Drop(g, 1, p, .8f); yield return new WaitForSeconds(.25f); } for (int i = 0; i < 6; i++) Pickup.Drop("credits", 50, p); Game.Report("chest");
        }
        bool broken;
        void Done()
        {
            float t = Time.time-started;
            Game.Profile.Raise("opening_done");
            Game.Profile.Raise(Campaign.SeamKey);
            Game.Profile.Beat("opening", t, true);
            var reward = Director.Opened(!broken, t);
            Game.Save();
            Hud.Objective(null, null);
            Hud.Help("");
            var rows = new List<(string, string)>(Director.Rows(CampaignScript.Get("ch1"), reward))
            {
                (Loc.T("Enemies defeated"), Game.Kills.ToString()),
                (Loc.T("Level"), Game.Profile.Level.ToString()),
            };
            Hud.Summary("MERIDIAN STANDS", rows.ToArray(), Loc.T("The monster is gone. The parcel it came in is still on the plaza, and it rattles."));
            quest = null;
            StartCoroutine(Key());
        }
        /// <summary>The token falls out of the parcel. From here on the campaign takes over.</summary>
        IEnumerator Key()
        {
            while (Hud.Blocking) yield return null;
            yield return new WaitForSeconds(.6f);
            Conversation.Play(CampaignTalks.Get("ch1_key"), new List<Actor>(), () =>
            {
                Hud.Loot(Loc.T("Seam Key"), Looks.Rarity(Rarity.Epic), true);
                Free();
            });
        }
        public void Free() { title = false; gear = true; Life.Panic = false; Activities.I.Open(); Director.Resume(); }
        /// <summary>Everything unlocked and no story running: training, creative mode, arcade.</summary>
        public void Loose() { title = false; gear = true; quest = null; Life.Panic = false; }
        public void Skip() { StopAllCoroutines(); Hud.Say("", "", 0); Cam.Skip(); quest = null; foreach (var f in Foe.All.ToArray()) f.Take(new Hit { Damage = 9999, Dir = Vector3.up }); if (Mawgrid.Now) Destroy(Mawgrid.Now.gameObject); Hud.Boss(false); Hud.Objective(null, null); Anomaly.Close(); Anomaly.Shrink(); Look.Weather = Sky.Clear; Controls.Locked = false; Game.Profile.Raise("opening_done"); Director.C.Pass("ch1"); Free(); Game.Music(); }
        void Update()
        {
            if (title && Game.State == Mode.Menu) { orbit += Time.unscaledDeltaTime*3; Quaternion q = Quaternion.Euler(0, orbit+200, 0); Cam.Free = false; Cam.View.transform.position = new Vector3(0, 92+Mathf.Sin(orbit*.05f)*14, 20)+q*Vector3.back*170; Cam.View.transform.rotation = Quaternion.LookRotation(new Vector3(0, 78, 40)-Cam.View.transform.position)*Quaternion.Euler(0, -9, 0); Cam.View.fieldOfView = 46; Cam.Title = true; return; } Cam.Title = false; if (quest == null || quest.Done || !Game.Hero) return; var h = Game.Hero; broken |= h.Dead; var s = quest.Now; Vector3 p = h.transform.position; if (s.Id == "deck" && Kit.Flat(p-World.On("start_roof")).magnitude < 5) quest.Report("edge"); if (s.Id == "rift" && Anomaly.Open && Kit.Flat(p-Plaza).magnitude < 70) quest.Report("rift"); if (s.Id == "suit" && h.Armored) quest.Report("suit"); if (s.Id == "jump" && (h.Flying || h.Armored && p.y < World.At("start_roof").y-15)) quest.Report("airborne"); if (s.Id == "fly" && h.Flying && (h.Velocity.magnitude > 34 || Kit.Flat(p-Plaza).magnitude < 60)) quest.Report("boosted");
        }
    }

    /// <summary>Repeatable content after the opening: roof rifts, the Cinder camp, arena waves, parcels and NPC work.</summary>
    public sealed class Activities : MonoBehaviour
    {
        public static Activities I; public bool Opened; sealed class Site { public string Id; public Vector3 P; public List<Foe> Foes = new List<Foe>(); public float Wait; public Transform Tear; public bool Camp; public Mark M; } readonly List<Site> sites = new List<Site>(); int arena; bool fighting; readonly List<Foe> crowd = new List<Foe>(); Vector3 ring; (string t, string ev, int n, int pay) job; int jobCount; int jobIndex;
        /// <summary>The dispatcher at her table. Conversations borrow her.</summary>
        public Actor Ondra { get; private set; }
        public bool HasJob => job.t != null;
        public bool Fighting => fighting;
         static readonly (string t, string ev, int n, int pay)[] jobs = { ("Close 2 roof rifts", "site", 2, 320), ("Defeat 15 creatures", "kill", 15, 260), ("Finish the Meridian Loop", "race", 1, 300), ("Mine 20 blocks on the Terraces", "mine", 20, 180), ("Reach the gate of the Kite Line", "parkour", 1, 240), ("Light every lamp in the arcade", "arcade", 1, 260), ("Clear the Cinder camp", "camp", 1, 380) };
        public static void Create(Transform root)
        {
            I = new GameObject("Activities").AddComponent<Activities>(); I.transform.SetParent(root, false); for (int i = 1; i <= 6; i++) if (World.Has("invader_"+i)) { var s = new Site { Id = "invader_"+i, P = World.On("invader_"+i) }; s.M = Mark.Add(s.Id, "Roof rift", "rift", s.P, new Color(1, .3f, .7f), () => I.Opened && s.Wait <= 0); I.sites.Add(s); } var c = new Site { Id = "camp", P = World.On("wild_camp"), Camp = true }; c.M = Mark.Add("camp", "Cinder camp", "skull", c.P, new Color(1, .5f, .25f), () => I.Opened && c.Wait <= 0); I.sites.Add(c);
            Duel.Place(root);
            I.ring = World.On("ruin_ring"); Mark.Add("arena", "Fold Ring: arena", "sword", I.ring, new Color(1, .4f, .5f), () => I.Opened); Use.Add(I.ring+Vector3.up, 4, "Fold Ring: start arena waves", I.Arena, () => I.Opened && !I.fighting && !Director.Busy); for (int i = 1; i <= 6; i++) { string id = "secret_"+i; if (!World.Has(id) || Game.Profile.Flag(id)) continue; Vector3 p = World.On(id); var g = Kit.Spawn("creatures/chest", I.transform); g.transform.position = p; foreach (var x in g.GetComponentsInChildren<Collider>()) Destroy(x); var l = Fx.Surface(g.transform, Fx.Quad, 0, Fx.Amber*.4f, Fx.Amber*.15f, Vector4.zero, .3f); l.transform.localScale = Vector3.one*2.4f; l.transform.localPosition = Vector3.up*.4f; l.gameObject.AddComponent<Facing>(); Use u = null; u = Use.Add(p+Vector3.up*.5f, 2.6f, "Collect the lost parcel", () => { u.Remove(); Destroy(g.gameObject); Game.Profile.Raise(id); int n = 0; for (int k = 1; k <= 6; k++) if (Game.Profile.Flag("secret_"+k)) n++; Game.Profile.Earn(150); Game.Profile.Learn(60); Sfx.Ui("pickup_rare"); Hud.Banner($"LOST PARCEL {n}/6", n == 6 ? "All delivered: Opaline paint unlocked" : "+150 credits"); if (n == 6) Game.Profile.Add("paint_opal"); }); }
            Vector3 np = World.On("npc_mission"); I.Ondra = Actor.Make("Ondra", np, World.Yaw("npc_mission"), I.transform); Mark.Add("jobs", "Dispatcher Ondra", "letter", np, new Color(1, .85f, .5f), () => I.Opened); Use.Add(np+Vector3.up, 2.8f, () => I.job.t == null ? "Ask Ondra for work" : "Ondra: "+Loc.T(I.job.t), I.Talk, () => I.Opened && !Director.Busy && (I.HasJob || Director.C.Next?.Start != "npc_mission"));
        }
        void Talk() { Ondra.Look(Game.Hero.transform.position); Ondra.Act("talk", 3); if (job.t != null) { Hud.Say("Ondra", Loc.F("{0}. {1} of {2} so far. The pay does not spoil.", Loc.T(job.t), jobCount, job.n), 4); return; } job = jobs[jobIndex++%jobs.Length]; jobCount = 0; Hud.Say("Ondra", Loc.T(new[] { "Good, you still have both wings. ", "I had a normal courier for this. He quit. ", "Nobody else flies there. " }[jobIndex%3])+Loc.F("{0}. {1} credits.", Loc.T(job.t), job.pay), 5); Hud.Objective("Dispatch", job.t); }
        public void Report(string ev, int n) { if (job.t == null || job.ev != ev) return; jobCount += n; if (jobCount < job.n) { if (!Director.Busy) Hud.Objective("Dispatch", $"{Loc.T(job.t)}  ({jobCount}/{job.n})"); return; } Game.Profile.Earn(job.pay); Game.Profile.Learn(120); Hud.Banner("DISPATCH COMPLETE", $"+{job.pay} credits"); Sfx.Ui("ui_reward"); if (!Director.Busy) Hud.Objective(null, null); job = default; }
        public void Open() { Opened = true; }
        void Update()
        {
            if (!Opened || !Game.Hero || Director.Busy) return; Vector3 h = Game.Hero.transform.position; foreach (var s in sites) { if (s.Wait > 0) { s.Wait -= Time.deltaTime; continue; } float d = (s.P-h).magnitude; if (!s.Camp) { if (!s.Tear) { s.Tear = Kit.Child(transform, "rift"); s.Tear.position = s.P+Vector3.up*7; var q = Fx.Surface(s.Tear, Fx.Quad, 7, Fx.Magenta, Fx.Violet, Vector4.one, .5f); q.transform.localScale = Vector3.one*7; q.gameObject.AddComponent<Facing>(); } if (Kit.Chance(Time.deltaTime*4) && d < 160) Fx.Emit(Puff.Pixel, s.Tear.position+UnityEngine.Random.insideUnitSphere*3, Vector3.down, .4f, 1, 2, .3f, 2, Color.white); } if (s.Foes.Count == 0 && d < (s.Camp ? 85 : 75)) Fill(s); s.Foes.RemoveAll(f => !f || !f.Alive); if (s.Foes.Count == 0 && filled.Contains(s.Id)) Clear(s); else if (d > 190 && s.Foes.Count > 0) { foreach (var f in s.Foes) Destroy(f.gameObject); s.Foes.Clear(); filled.Remove(s.Id); } }
        }
        readonly HashSet<string> filled = new HashSet<string>(); void Fill(Site s) { if (!filled.Add(s.Id)) return; Vector3 P(float r) { for (int i = 0; i < 8; i++) { var o = UnityEngine.Random.insideUnitCircle*r; Vector3 p = s.P+new Vector3(o.x, 0, o.y); if (Kit.Ground(p, out var g, 2.5f, 4) && !Physics.CheckSphere(g.point+Vector3.up*1.2f, .7f, L.Sight, QueryTriggerInteraction.Ignore)) return g.point; } return s.P; } void A(Foe f) { f.Home = s.P; f.Leash = 30; s.Foes.Add(f); } if (s.Camp) Reinforce.Camp(s.P, A); else Reinforce.Rift(s.P, A);
            if (s.Camp) { A(Foe.Spawn<Warden>(P(12), Kit.R(0, 360))); for (int i = 0; i < 2; i++) A(Foe.Spawn<Hornet>(P(10)+Vector3.up*6, 0)); } else { for (int i = 0; i < 4; i++) A(Foe.Spawn<Skitter>(P(6), Kit.R(0, 360))); A(Foe.Spawn<Lancer>(P(6), 0)); for (int i = 0; i < 2; i++) A(Foe.Spawn<Kite>(s.P+Vector3.up*(8+i*3), 0)); } }
        void Clear(Site s) { filled.Remove(s.Id); s.Wait = 420; if (s.Tear) { Fx.Explode(s.Tear.position, 5, Boom.Void); Destroy(s.Tear.gameObject); } int pay = s.Camp ? 380 : 180; Game.Profile.Earn(pay); Game.Profile.Learn(100); Pickup.Drop(Loot.Gear(Game.Rng, 2), 1, s.P+Vector3.up*1.5f); Hud.Banner(s.Camp ? "CAMP CLEARED" : "RIFT CLOSED", $"+{pay} credits"); Sfx.Ui("ui_reward"); Game.Report(s.Camp ? "camp" : "site"); }
        void Arena() { fighting = true; arena = 0; Game.Hero.Safe = ring; StartCoroutine(Waves()); }
        IEnumerator Waves()
        {
            Anomaly.Grow(ring, 30, 14); Game.Status = () => Loc.F("Arena     Wave {0}/6     Enemies {1}", arena, crowd.Count); for (arena = 1; arena <= 6; arena++)
            {
                Hud.Big("WAVE "+arena); Sfx.Ui("race_go"); yield return new WaitForSeconds(1.4f); void S<T>(int n, float y = 0) where T : Foe { for (int i = 0; i < n; i++) { Vector3 p = ring+Quaternion.Euler(0, Kit.R(0, 360), 0)*Vector3.forward*Kit.R(9, 16); if (Kit.Ground(p, out var g, 8, 20)) p = g.point; var f = Foe.Spawn<T>(p+Vector3.up*y, 0); f.Awake = true; f.Sense = 120; crowd.Add(f); } } S<Skitter>(3+arena*2); if (arena > 1) S<Lancer>(arena/2+1); if (arena > 2) S<Kite>(arena-1, 9); if (arena > 3) S<Brute>(arena-3); if (arena%2 == 0) { S<Warden>(arena/2); S<Hornet>(arena/2, 7); }
                Reinforce.Wave(arena, ring, crowd.Add);
                while (crowd.Count > 0) { crowd.RemoveAll(f => !f || !f.Alive); if (Game.Hero.Dead || (Game.Hero.Center-ring).magnitude > 130) { foreach (var f in crowd) if (f) Destroy(f.gameObject); crowd.Clear(); Hud.Banner("ARENA LOST", "Wave "+arena); End(); yield break; } yield return new WaitForSeconds(.2f); } int pay = 60*arena; Game.Profile.Earn(pay); Hud.Note($"Wave cleared: +{pay} credits"); Pickup.Drop("heart", 60, ring+Vector3.up); yield return new WaitForSeconds(2);
            }
            Pickup.Drop(Loot.Gear(Game.Rng, 5), 1, ring+Vector3.up*2); Game.Profile.Learn(400); Hud.Banner("RING MASTER", "All six waves cleared"); Sfx.Ui("stinger_victory"); Game.Report("arena"); End();
        }
        void End() { fighting = false; Game.Status = null; Anomaly.Shrink(); }
    }
    public sealed class Facing : MonoBehaviour { void LateUpdate() { if (Cam.View) transform.rotation = Quaternion.LookRotation(transform.position-Cam.Position); } }
}
