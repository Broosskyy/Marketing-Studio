using System;
using System.Collections;
using System.IO;
using UnityEngine;

namespace Nexus
{
    public enum Mode { Boot, Menu, Play }

    /// <summary>Entry point. Builds every system in code, owns time, save data and the global state. The scene only holds this component.</summary>
    [DefaultExecutionOrder(-100)]
    public sealed class Game : MonoBehaviour
    {
        public static Game I; public static Hero Hero; static Profile real, preview; public static Profile Profile => preview ?? real; public static Mode State = Mode.Boot; public static bool Paused, Dev, God; public static readonly System.Random Rng = new System.Random(); public static float TimeWarp = 1; public static Func<string> Status; public static Car Car; public static int Kills; public static float Played; static float stop, slow = 1, slowT; float saveNext = 40, marketNext = 30; public static bool Auto;   // automatic walkthrough
        public static string SaveFile => Box.Path;
        static SaveBox box; static SaveBox Box => box ?? (box = new SaveBox(Application.persistentDataPath, Auto ? $"nexus_auto_{Walkthrough.Tag}" : "nexus_save", JsonUtility.FromJson<SaveData>, d => JsonUtility.ToJson(d)));

        void Awake()
        {
            Loc_();
            I = this; Hero = null; State = Mode.Boot; Paused = Dev = God = false; TimeWarp = 1; Status = null; stop = 0; slow = 1; slowT = 0; Kills = 0; Played = 0; preview = null; Application.runInBackground = true; Time.maximumDeltaTime = .1f; Screen.sleepTimeout = SleepTimeout.NeverSleep; Device.Create(); Walkthrough.Args(); LoadSave(); L.Setup(); Controls.Create(); Cam.Create(transform); Sfx.Create(transform); Look.Create(transform); Fx.Create(transform); Telegraph.Create(transform); AmbientSound.Create(transform); Settings.Load();
            AutoQuality.Create(transform);
            CityTuner.Create(transform);
            PerfPanel.Create(transform);
            Hud.Create(transform); StartCoroutine(Boot());
        }
        static void Loc_()
        {
            foreach (var f in Resources.LoadAll<TextAsset>("Data/loc")) Loc.Add(JsonUtility.FromJson<LocTable>(f.text), f.name.Split('_')[0]);
        }
        IEnumerator Boot()
        {
            Hud.Loading(true); yield return null; World.Create(transform); yield return World.I.Load(); Anomaly.Create(transform); Life.Create(transform); yield return null; Setup(); yield return null; State = Mode.Menu; Hud.Loading(false); Story.Create(transform); Sfx.Song("menu_loop"); if (Direct) { Direct = false; Continue(); } else { Hud.Open("title", null); SaveNote(); } Look.Refresh(); if (Auto) Walkthrough.Begin(gameObject);
        }
        void Setup()
        {
            Vector3 deck = Deck(); Hero = Hero.Create(deck, 180); real.Gained += (d, n) => { }; real.LevelUp += l => { Hud.Level(l); Sfx.Ui("ui_levelup"); }; for (int i = 1; i <= 20; i++) if (World.Has("crate_"+i)) Crate.Make(World.On("crate_"+i), World.Yaw("crate_"+i), World.I.City);
            Car = Vehicle.Make<Car>("Kestrel", World.On("car_spawn")+Vector3.up*.4f, World.Yaw("car_spawn")); if (Kit.Has("vehicles/sprinter")) Vehicle.Make<Kart>("Sprinter", World.On("kart_spawn")+Vector3.up*.3f, World.Yaw("kart_spawn")); if (Kit.Has("vehicles/bastion")) Vehicle.Make<Tank>("Bastion", World.On("tank_spawn"), World.Yaw("tank_spawn")); if (Kit.Has("vehicles/colossus")) Vehicle.Make<Mech>("Colossus", World.On("mech_spawn"), World.Yaw("mech_spawn")); Vector3 bp = World.On("plaza_center")+new Vector3(-16, .3f, 32); if (Kit.Has("vehicles/hoverboard")) Vehicle.Make<Board>("Sandpiper", bp, 180);
            Use.Add(World.At("workbench")+Vector3.up, 3.2f, "Workbench: craft and upgrade", () => Hud.Open("craft", "bench")); Mark.Add("bench", "Parcel Garage", "wrench", World.At("workbench"), new Color(1, .7f, .3f)); Use.Add(World.At("shop_counter")+Vector3.up, 3.4f, "Harbour Market: buy and sell", () => Hud.Open("shop", null)); Mark.Add("shop", "Harbour Market", "bag", World.At("shop_counter"), new Color(.5f, .85f, .7f)); foreach (var m in World.Named) if (m) { var t = m.transform; if (m.name == "vending_machine") Use.Add(t.position+Vector3.up, 2.3f, "Med Gel, 40 credits", () => { if (Profile.Spend(40)) { Profile.Add("medgel"); Hud.Loot("Med Gel", Looks.Rarity(Rarity.Common)); Sfx.Play("buy", t.position); } else { Hud.Note("Not enough credits"); Sfx.Ui("ui_error"); } }); else if (m.name == "holo_terminal" && t.parent == World.I.City) Use.Add(t.position+Vector3.up, 2.6f, "City map", () => Hud.Open("map", null)); }
            Race.Create(transform); Parkour.Create(transform); Arcade.Create(transform); VoxelZone.Create(transform); Showroom.Create(transform); Activities.Create(transform); RealmStage.Create(transform); Harren.Create(transform);
        }
        /// <summary>A free spot on the launch deck, some metres behind the edge.</summary>
        public static Vector3 Deck() { Vector3 a = World.On("start_roof"); for (float z = 20; z > 2; z -= 2) { Vector3 p = a+Vector3.forward*z; if (Kit.Ground(p, out var h, 1.4f, 3) && Mathf.Abs(h.point.y-a.y) < .6f && !Physics.CheckCapsule(h.point+Vector3.up*.6f, h.point+Vector3.up*1.6f, .5f, L.Sight, QueryTriggerInteraction.Ignore) && !Physics.Linecast(h.point+Vector3.up*1.2f, a+Vector3.up*1.2f, L.Sight, QueryTriggerInteraction.Ignore)) return h.point; } return a; }

        // ---- flow
        /// <summary>Skip the title once after the scene was loaded again.</summary>
        public static bool Direct;
        public static void NewGame() { var old = real.Data; try { Box.Retire(); } catch (Exception e) { Debug.LogWarning("Nexus: "+e.Message); } real = new Profile(); real.Data.custom = old.custom; real.Data.person = old.person; Combine(); Settings.Fit(); Hero.Refit(); Hero.Change(Form.Civilian, true); Hero.Teleport(Deck(), 180); State = Mode.Play; Story.I.Opening(); }
        public static void Continue() { State = Mode.Play; if (Profile.Flag("opening_done")) { Vector3 p = World.On("plaza_center")+new Vector3(0, 0, 30); Hero.Teleport(p, 180); Hero.Change(Form.Suit, true); Music(); Story.I.Free(); Harren.Resume(); } else { Hero.Teleport(Deck(), 180); Story.I.Opening(); } }
        static void Combine() { real.LevelUp += l => { Hud.Level(l); Sfx.Ui("ui_levelup"); }; Hero.Watch(); }
        public static bool HasSave => Box.Exists;
        static void LoadSave()
        {
            var d = Box.Load(); real = new Profile(d);
            if (Box.State != Found.Nothing && Box.State != Found.Good) Debug.LogWarning($"Nexus: save file is {Box.State}, kept as {Box.Kept}");
        }
        /// <summary>A save that could not be used is never dropped without a word.</summary>
        static void SaveNote()
        {
            switch (Box.State)
            {
                case Found.Newer: Hud.Note("Your save comes from a newer version of the game. A copy was kept."); break;
                case Found.Backup: Hud.Note("Your save was missing or damaged. The last backup was loaded."); break;
                case Found.Damaged: Hud.Note("Your save was damaged and cannot be loaded. A copy was kept."); break;
            }
        }
        public static void Save() { if (real == null || State == Mode.Boot) return; if (FreePlay.Now != FreePlay.Kind.None) { if (VoxelZone.Inside) VoxelZone.I.Save(); return; } if (VoxelZone.Inside) VoxelZone.I.Save(); real.Data.saved = DateTimeOffset.UtcNow.ToUnixTimeSeconds(); real.Data.playtime += Played; Played = 0; try { Box.Save(real.Data); } catch (Exception e) { Debug.LogWarning("Nexus: could not save ("+e.Message+")"); Hud.Note("Saving failed"); } }
        void OnApplicationPause(bool p) { if (p) Save(); Device.Pause(p); } void OnApplicationFocus(bool on) { if (!on) Controls.Release(); } void OnApplicationQuit() => Save();
        /// <summary>Copy of the profile with everything available. Used in the showroom, never saved.</summary>
        public static Profile Preview() { if (preview == null) { var d = JsonUtility.FromJson<SaveData>(JsonUtility.ToJson(real.Data)); foreach (var s in Skills.All) if (!d.skills.Contains(s.Id)) d.skills.Add(s.Id); preview = new Profile(d); Dev = true; } return preview; } public static void EndPreview() { preview = null; Dev = DevMode; } public static bool DevMode;

        // ---- time
        public static void HitStop(float s) { if (!Auto) stop = Mathf.Max(stop, s); } public static void Slow(float scale, float seconds) { slow = scale; slowT = seconds; }
        void Update()
        {
            Device.Tick(Time.unscaledDeltaTime); if (NetPlay.Frame()) return;
            float dt = Time.unscaledDeltaTime; Controls.Frame(); Access.Frame(); Controls.RumbleTick(); stop -= dt; if (slowT > 0) { slowT -= dt; if (slowT <= 0) slow = 1; } Time.timeScale = Paused ? 0 : (stop > 0 ? .04f : 1)*(slowT > 0 ? slow : 1)*TimeWarp; Time.fixedDeltaTime = Mathf.Clamp(.02f*Time.timeScale, .002f, .02f); bool free = (State != Mode.Play || Paused || Hud.Blocking || Showroom.Inside) && !Cam.Free; Cursor.lockState = free ? CursorLockMode.None : CursorLockMode.Locked; Cursor.visible = free; if (State != Mode.Play) return; Played += Time.deltaTime; if (Hero) Use.Tick(Hero);
            Look.Focus = Hero && Hero.Aiming ? 1 : 0; saveNext -= dt; if (saveNext <= 0) { saveNext = 45; Save(); } marketNext -= dt; if (marketNext <= 0) { marketNext = 30; real.Market.Tick(.5f); } if (Time.frameCount%30 == 0) { int awake = 0; foreach (var f in Foe.All) if (f.Awake) awake++; if (!Boss) Sfx.Intensity(awake > 0 ? Mathf.Clamp01(.45f+awake*.12f) : 0); if (Settings.Quality >= 0 && awake > 0 && !fight && !Boss && !Race.I.Active && !VoxelZone.Inside) { fight = true; Sfx.Song("combat_base", "combat_top"); } else if (awake == 0 && fight && !Boss) { calm += 30; if (calm > 240) { fight = false; calm = 0; if (!Race.I.Active && !VoxelZone.Inside) Music(); } } else calm = 0; }
        }
        static bool fight; static int calm; /// <summary>A boss brings its own music, no other fight may replace it.</summary>
        static bool Boss => Mawgrid.Now || Postmaster.Now || BridgeToll.Now; void LateUpdate() => Controls.EndFrame();
        public static void Music() { fight = false; if (Boss) { Sfx.Song("boss_base", "boss_top"); Sfx.Intensity(.6f); } else if (Harren.Inside) Harren.I.Tune(); else { Sfx.Song("explore_base", "explore_top"); Sfx.Intensity(0); } }

        // ---- events
        public static void Report(string ev, int n = 1) { if (Story.I) Story.I.Report(ev, n); if (Harren.Inside) Harren.I.Report(ev, n); } public static bool Allow(string what) => !Story.I || Story.I.Allow(what);
        public static void Kill(Foe f, Hit h) { if (h.Damage >= 9000) return; Kills++; Profile.Learn(new[] { 0, 14, 32, 70 }[Mathf.Clamp(f.Tier, 0, 3)]); if (Hero) Hero.Ult = Mathf.Min(1, Hero.Ult+.035f*f.Tier); Sfx.Ui("kill_confirm", .6f); Hud.Kill(f.Name); Report("kill"); }
    }
}
