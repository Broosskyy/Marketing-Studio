using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>All full-screen menus. Each screen is rebuilt when it opens, so it always shows the current state.</summary>
    public sealed partial class Screens : MonoBehaviour
    {
        public bool Open => root.gameObject.activeSelf; public string Current => Open ? now : null; RectTransform root; string now, arg, from; Slot tab = Slot.Weapon; string picked; bool selling, stage; int skillPane; string page = "Game"; int roomTab; bool uiHidden; float held; Transform bodyKeep; readonly List<Action> live = new List<Action>(); float scroll;
        static Color Dim => Settings.Contrast ? new Color(.02f, .03f, .045f, .97f) : new Color(.03f, .045f, .065f, .88f);
        void Awake() { root = Ui.Box(transform, "root").Fill(); root.gameObject.SetActive(false); }

        // ---- flow
        public void Show(string screen, string a)
        {
            if (screen == "title" && !Open) from = null; bool first = now == null; now = screen; arg = a; if (screen == "settings" && from == null) from = "title"; root.gameObject.SetActive(true); held = 0; scroll = 0; dialog = null; fresh = true; if (screen == "pause" || screen == "settings" || screen == "map" || screen == "shop" || screen == "craft" || screen == "photo" || screen == "help") Pause(true); if (screen == "inventory") { filling = -1; Portrait(true); } if (first && screen != "title" && screen != "showroom" && screen != "person") Sfx.Ui("ui_open", .6f); Draw();
        }
        void Pause(bool on) { if (Game.State != Mode.Play) return; Game.Paused = on; if (on || !Nav.Cancel && !Pressed) Controls.Locked = on || Cam.Directing; else StartCoroutine(Later(() => { if (!Open) Controls.Locked = Cam.Directing; })); }
        /// <summary>The button of a pad that leaves a menu must not make the hero jump or dash as well.</summary>
        static bool Pressed => UnityEngine.InputSystem.Gamepad.current != null && UnityEngine.InputSystem.Gamepad.current.buttonSouth.wasPressedThisFrame;
        static System.Collections.IEnumerator Later(Action a) { yield return null; a(); }
        /// <summary>The inventory shows the hero live. During a fight the game pauses instead.</summary>
        void Portrait(bool on)
        {
            var h = Game.Hero; if (on) { bool calm = !h.Riding && !h.Dead && h.Grounded && !Mawgrid.Now && !Foe.All.Any(f => f && f.Awake); if (!calm) { Pause(true); return; } stage = true; Controls.Locked = true; h.Guns.Holster(); Cam.Orbit = true; Cam.OrbitYaw = h.transform.eulerAngles.y+158; Cam.OrbitPitch = 5; Cam.OrbitDist = 5.6f; Look.Portrait(5.6f); } else if (stage) { stage = false; Cam.Orbit = false; Controls.Locked = false; Look.Portrait(0); Cam.Snap(); }
        }
        public void Hide() { if (!Open) return; Controls.StopRebind(); Cam.Free = false; dialog = null; Portrait(false); Pause(false); root.gameObject.SetActive(false); now = null; from = null; live.Clear(); if (EventSystem.current) EventSystem.current.SetSelectedGameObject(null); Sfx.Ui("ui_back", .5f); }
        /// <summary>What Esc and B do: close the question on top, otherwise leave the screen.</summary>
        public void Back()
        {
            if (dialog) { var close = shut; dialog = null; close(); return; } if (now == "showroom") { if (uiHidden) { uiHidden = false; Draw(); return; } Hide(); Showroom.I.Leave(); return; } if (now == "person") { Hide(); Showroom.I.Leave(); return; } if (now == "training") { Hide(); return; } if (now == "help" && from != null) { string to = from; from = null; Show(to, null); return; } Controls.StopRebind(); if (now == "collection") { Show("title", null); return; } if (now == "settings") { Settings.Save(); string f = from; from = null; if (f != null) { Show(f, null); return; } } if (now == "title") { Device.Leave(); return; } Hide();
        }
        public Transform Question => dialog;
        /// <summary>A question over a screen: nothing behind it can be reached until it is answered.</summary>
        Transform dialog; Action shut; GameObject entry; bool fresh;
        void Ask(Transform veil, Action close) { dialog = veil; shut = close; foreach (Transform t in root) { if (t == veil) continue; if (!t.TryGetComponent<CanvasGroup>(out var g)) g = t.gameObject.AddComponent<CanvasGroup>(); g.interactable = false; } }
        /// <summary>Leave a question without an answer.</summary>
        void Unask() { dialog = null; asked = true; Draw(); } bool asked;
        void Update()
        {
            if (!Open) return; for (int i = 0; i < live.Count; i++) live[i](); if (stage && Game.Hero) { Cam.OrbitAt = Game.Hero.Center+Cam.View.transform.right*TouchMenu.Side(1.35f); Look.Portrait(Cam.OrbitDist); } Nav.Tick(dialog ? dialog : root, entry); if (Controls.Listening) held = 0; else if (held > .05f && (Nav.Cancel || Controls.Raw("pause") && (Game.State != Mode.Play || Showroom.Inside))) { held = 0; Back(); if (!Open) return; } if (now == "inventory" && held > .2f && Controls.Raw("inventory") || now == "map" && held > .2f && Controls.Raw("map")) Hide(); held += Time.unscaledDeltaTime;
        }
        void Draw()
        {
            if (fresh) Nav.Forget(); else if (!asked) Nav.Keep(root); bool start = fresh; fresh = asked = false; entry = null; dialog = null; Ui.Wipe(root); live.Clear(); Fill(); if (!start && !dialog) Nav.Back(root); else if (entry && Nav.On) Nav.Set(entry);
        }
        void Fill() { switch (now) { case "summary": board?.Invoke(); break; case "title": Title(); break; case "pause": PauseMenu(); break; case "settings": SettingsMenu(); break; case "inventory": Inventory(); break; case "shop": Shop(); break; case "craft": Craft(); break; case "map": Map(); break; case "showroom": Room(); break; case "person": Person(); break; case "training": Training(); break; case "collection": Collection(); break; case "journal": Journal(); break; case "photo": PhotoMode(); break; case "help": Help(); break; } TouchMenu.Fit(root, now); }
        RectTransform Head(string title, bool cover = true)
        {
            if (cover) Ui.Flat(root, Dim, true).Fill(); Ui.Text(root, title, 58, Ui.Cream, TextAnchor.UpperLeft, true, true).At(0, 1, 90, -54, 900, 70); var c = Ui.Text(root, "", 36, Ui.Cream, TextAnchor.UpperRight, true, true).At(1, 1, -190, -66, 300, 44); Ui.Glyph(c.transform, "coin", Ui.Amber).At(1, .5f, 38, 0, 30, 30, .5f, .5f); live.Add(() => c.text = Loc.N(Game.Profile.Credits)); var b = Ui.Button(root, "", Back, "arrow").R.At(1, 1, -70, -54, 64, 64); b.GetComponentsInChildren<Image>().First(i => i.name == "img" && i.sprite == Ui.Icon("arrow")).At(.5f, .5f, 0, 0, 30, 30).transform.localRotation = Quaternion.Euler(0, 0, 90); b.name = "back"; return Ui.Box(root, "body").Fill(90, 150, 70, 60);
        }

        // ---- title
        void Begin() { Hints.Forget(); Hide(); Hud.Fade(Game.NewGame); }
        void Confirm(string t, string text, string yes, Action act)
        {
            var veil = Ui.Flat(root, new Color(0, 0, 0, .6f), true).Fill(); var p = Ui.Panel(veil.transform, Ui.Deep).At(.5f, .5f, 0, 0, 760, 320*Access.TextScale); Ui.Text(p.transform, t, 44, Ui.Cream, TextAnchor.UpperLeft, true, true).At(0, 1, 44, -36, 660, 54); Ui.Text(p.transform, text, 28, Ui.Muted, TextAnchor.UpperLeft).Wrap().At(0, 1, 44, -102, 670, 106*Access.TextScale); var no = Ui.Button(p.transform, "Cancel", Unask, null, 28, TextAnchor.MiddleCenter); no.R.At(0, 0, 44, 36, 326, 64); no.B.name = "cancel"; var ok = Ui.Button(p.transform, yes, () => { dialog = null; Destroy(veil.gameObject); act(); }, null, 28, TextAnchor.MiddleCenter); ok.R.At(1, 0, -44, 36, 326, 64); ok.B.name = "confirm"; TouchMenu.Fit(veil.R(), now); Nav.Keep(root); Ask(veil.transform, Unask); entry = no.R.gameObject; if (Nav.On) Nav.Set(entry);
        }

        void PauseMenu()
        {
            Ui.Flat(root, Dim, true).Fill(); Ui.Text(root, "Paused", 76, Ui.Cream, TextAnchor.LowerLeft, true, true).At(0, .5f, 122, 250, 900, 90, 0, 0); var col = Ui.Box(root).At(0, .5f, 122, 220, 520, 600, 0, 1); float y = 0; GameObject first = null; void B(string t, string icon, Action a) { var b = Ui.Button(col, t, a, icon, 30); b.R.At(0, 1, 0, -y, 520, 62); first = first ? first : b.R.gameObject; y += 72; }
            B("Resume", "arrow", Hide); B("Inventory and skills", "bag", () => { Hide(); Show("inventory", null); }); B("Map", "map", () => { Hide(); Show("map", null); }); if (FreePlay.Now == FreePlay.Kind.None) B("Journal", "letter", () => { Hide(); Show("journal", null); }); B("Settings", "gear", () => { from = "pause"; Show("settings", null); }); B("Help", "eye", () => { from = "pause"; Show("help", null); }); if (CanPhoto) B("Photo mode", "eye", () => { Hide(); Show("photo", null); }); if (Story.I.Running) B("Skip the opening", "dash", () => Confirm("Skip the opening?", "You miss the flight, the anomaly and the boss fight. The boss can be challenged again later.", "Skip", () => { Hide(); Story.I.Skip(); })); if (Director.Run != null) { B(Loc.T("Back to checkpoint"), "flag", () => { Hide(); Director.Retry(); }); B(Loc.T("Leave mission"), "dash", () => { Hide(); Director.Abandon(); }); } else B("Return to a safe place", "hand", () => { Hide(); var h = Game.Hero; if (Vehicle.Now) Vehicle.Now.Exit(); if (VoxelZone.Inside) { VoxelZone.I.Leave(); return; } h.Teleport(Story.I.Running ? Game.Deck() : World.On("plaza_center")+new Vector3(0, 0, 30), 180); }); if (FreePlay.Now != FreePlay.Kind.None) { if (FreePlay.Now == FreePlay.Kind.Training) B("Training settings", "sword", () => { Hide(); Show("training", null); }); B("Back to the main menu", "pause", () => { Hide(); FreePlay.End(); }); } else B("Save and return to title", "pause", () => { Game.Save(); Hide(); Hud.Fade(() => { Time.timeScale = 1; SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex); }); });
            entry = first; if (TouchPad.On) { Ui.Select(first); return; } var i = Ui.Box(root).At(1, .5f, -122, 0, 760, 620); Ui.Text(i, "Controls", 34, Ui.Amber, TextAnchor.UpperLeft, true, true).At(0, 1, 0, 0, 400, 44); int n = 0; foreach (var (id, label) in Controls.Rebindable) { if (KeyCaps.Picture(id) == null && !KeyCaps.Has(id)) continue; int c = n/16, r = n%16; if (KeyCaps.Picture(id) is string pic) Ui.Glyph(i, pic, Ui.Cream).At(0, 1, c*390, -60-r*38, 30, 30); else Ui.Text(i, KeyCaps.Caps(id), 24, Ui.Cream, TextAnchor.UpperLeft, false, true).At(0, 1, c*390, -60-r*38, 124, 32); Ui.Text(i, label, 24, Ui.Muted, TextAnchor.UpperLeft).At(0, 1, c*390+134, -60-r*38, 246, 32); n++; } entry = first; Ui.Select(first);
        }

        // ---- settings
        void SettingsMenu()
        {
            var b = Head("Settings"); string[] pages = Controls.Touch ? new[] { "Game", "Touch", "Controls", "Keys", "Picture", "Sound", "Access", "About" } : new[] { "Game", "Controls", "Keys", "Picture", "Sound", "Access", "About" }; if (!pages.Contains(page)) page = "Game"; for (int i = 0; i < pages.Length; i++) { string p = pages[i]; var x = Ui.Button(b, p == "Access" ? "Accessibility" : p, () => { page = p; scroll = 0; Draw(); }, null, 28); x.R.At(0, 1, 0, -i*72, 270, 62); x.B.name = "settings_"+p; x.Mark(p == page); } var area = Ui.Box(b).Fill(320, 0, 0, 0); area.offsetMax = new Vector2(-300, 0); var list = Ui.List(area, out var sr, 10); ((RectTransform)sr.transform).Fill(); Transform Row(string label, float h = 62) { var r = Ui.Panel(list, new Color(1, 1, 1, .04f)).Row(h); var t = Ui.Text(r.transform, label, 27, Ui.Cream).Wrap(); t.Fill(24, 0, 610, 0); return r.transform; } void Space(Transform r, float right) => r.GetChild(0).R().offsetMax = new Vector2(-right, 0);
            void Sl(string label, float min, float max, Func<float> get, Action<float> set, Func<float, string> f) { var r = Row(label); var t = Ui.Text(r, f(get()), 26, Ui.Amber, TextAnchor.MiddleRight, false, true).At(1, .5f, -24, 0, 110, 40); Ui.Slider(r, min, max, get(), v => { set(v); t.text = f(v); Settings.Apply(); }).At(1, .5f, -150, 0, 420, 44); r.GetComponentInChildren<UnityEngine.UI.Slider>().name = "slider_"+label; }
            void Tg(string label, Func<bool> get, Action<bool> set) { var r = Row(label); Ui.Btn x = null; x = Ui.Button(r, get() ? "On" : "Off", () => { set(!get()); x.Label.text = Loc.T(get() ? "On" : "Off"); x.Mark(get()); Settings.Apply(); }, null, 26, TextAnchor.MiddleCenter); x.R.At(1, .5f, -24, 0, 140, 46); x.B.name = "switch_"+label; x.Mark(get()); Space(r, 180); }
            void Ch(string label, string[] o, Func<int> get, Action<int> set) { var r = Row(label); float w = Mathf.Min(150, 760f/o.Length); var l = new List<Ui.Btn>(); for (int i = 0; i < o.Length; i++) { int k = i; var x = Ui.Button(r, o[i], () => { set(k); for (int j = 0; j < l.Count; j++) l[j].Mark(j == get()); Settings.Apply(); }, null, 24, TextAnchor.MiddleCenter); x.R.At(1, .5f, -24-(o.Length-1-i)*(w+8), 0, w, 46); x.B.name = "choice_"+o[i]; x.Mark(i == get()); l.Add(x); } Space(r, 30+o.Length*(w+8)); }
            string Pc(float v) => Loc.F("{0}%", Mathf.RoundToInt(v*100)); switch (page)
            {
                case "Game": Ch("Difficulty", Challenge.All.Take(Director.FoldOpen ? 4 : 3).Select(c => c.Name).ToArray(), () => Settings.Difficulty, v => Settings.Difficulty = v); if (!Director.FoldOpen) Ui.Text(list, "The hardest difficulty, Fold, opens after chapter 6.", 23, Ui.Muted, TextAnchor.UpperRight).Row(30); Ch("Hints while playing", new[] { "All", "Only new ones", "Off" }, () => Access.Hints, v => Access.Hints = v); Ch("Displays while playing", new[] { "Calm", "Always all" }, () => Access.Quiet ? 0 : 1, v => Access.Quiet = v == 0); Ch("Damage numbers", new[] { "Off", "Small", "Normal", "Large" }, () => !Settings.Numbers ? 0 : Settings.NumberScale < .9f ? 1 : Settings.NumberScale > 1.2f ? 3 : 2, v => { Settings.Numbers = v > 0; if (v > 0) Settings.NumberScale = v == 1 ? .75f : v == 2 ? 1 : 1.35f; }); Tg("Subtitles", () => Settings.Subtitles, v => Settings.Subtitles = v); Tg("Darker menu backgrounds", () => Settings.Contrast, v => Settings.Contrast = v); break;
                case "Picture": 
                    Ch("Quality", Settings.LevelNames.Take(Profiles.Limit+1).ToArray(), () => Settings.Level, v => Settings.Pick(v));
                    Tg("Adjust the quality to the speed", () => Settings.Auto, v => Settings.Auto = v);
                    if (Settings.CanResize) Ch("Resolution", Settings.Resolutions, () => Settings.Resolution, v => Settings.Resolution = v);
                    if (Settings.Mobile) Ch("Battery saver", new[] { "Off", "Automatic", "On" }, () => (int)Settings.Battery, v => Settings.Battery = (Saver)v);
                    Sl("Brightness", .7f, 1.5f, () => Settings.Brightness, v => Settings.Brightness = v, Pc);
                    Tg("Performance panel (F3)", () => Settings.PerfPanel, v => Settings.PerfPanel = v);
                    Sl("Render scale", .5f, 1.5f, () => Settings.Scale, v => Settings.Scale = v, Pc); Sl("Field of view", 55, 95, () => Settings.Fov, v => Settings.Fov = v, v => v.ToString("0")+"°"); Tg("Motion blur", () => Settings.Blur, v => Settings.Blur = v); int[] caps = Settings.Mobile ? Handheld.Rates(Device.Refresh) : new[] { 0, 30, 60, 120, 144 }; Ch("Frame limit", caps.Select(v => v == 0 ? "V-sync" : v.ToString()).ToArray(), () => Mathf.Max(0, Array.IndexOf(caps, Settings.FrameCap)), v => Settings.FrameCap = caps[v]); if (!Device.Handheld && Application.platform != RuntimePlatform.WebGLPlayer) Tg("Full screen", () => Screen.fullScreen, v => Screen.fullScreenMode = v ? FullScreenMode.FullScreenWindow : FullScreenMode.Windowed); break;
                case "Access":
                    Ch("Language", Loc.Languages.Select(l => l.Name).ToArray(), () => Loc.Index, v => { if (v == Loc.Index) return; Loc.Use(Loc.Languages[v].Code); Draw(); });
                    Ch("Text size", new[] { "Normal", "Larger", "Largest" }, () => Access.TextSize, v => { if (v == Access.TextSize) return; Access.TextSize = v; scroll = sr.verticalNormalizedPosition; Draw(); });
                    Sl("Size of displays while playing", .8f, 1.3f, () => Settings.UiScale, v => Settings.UiScale = v, Pc);
                    Ch("Signal colours", new[] { "Normal", "Red-green", "Blue-yellow" }, () => Access.Colours, v => Access.Colours = v);
                    Tg("Subtitles", () => Settings.Subtitles, v => Settings.Subtitles = v);
                    Tg("Darker menu backgrounds", () => Settings.Contrast, v => Settings.Contrast = v);
                    Tg("Calmer flashes", () => Access.Calm, v => Access.Calm = v);
                    Sl("Camera shake", 0, 1.5f, () => Settings.Shake, v => Settings.Shake = v, Pc);
                    Sl("Aim help with controller and touch", 0, 1, () => Access.AimHelp, v => Access.AimHelp = v, Pc);
                    Tg("Aim: press once instead of holding", () => Access.ToggleAim, v => Access.ToggleAim = v);
                    Tg("Block: press once instead of holding", () => Access.ToggleBlock, v => Access.ToggleBlock = v);
                    Tg("Sprint: press once instead of holding", () => Access.ToggleBoost, v => Access.ToggleBoost = v);
                    break;
                case "Touch": TouchPage((a, lo, hi, get, set, say) => Sl(a, lo, hi, get, set, say), (a, get, set) => Tg(a, get, set), list); break;
                case "Sound": Sl("Overall", 0, 1, () => Settings.Volume, v => Settings.Volume = v, Pc); Sl("Music", 0, 1, () => Settings.Music, v => Settings.Music = v, Pc); Sl("Effects", 0, 1, () => Settings.Effects, v => Settings.Effects = v, Pc); break;
                case "Keys": KeyRows(list, Row, sr); break;
                case "Controls": ControlRows(Sl, Tg, Ch); break;
                case "About": foreach (var s in new[] { "Buildings, landscape, creatures, vehicles, weapons, textures, animations, sounds and music were made for this project with its own scripts. No sample libraries, asset packs or AI-generated pictures are used.", "People: bodies, faces, expressions and skin weights build on the MakeHuman base mesh and on face units by Mika Suominen, both CC0 1.0. The project's own scripts shape them further and add hair, clothes, armour and skin.", Loc.F("Engine: Unity {0} with the Universal Render Pipeline.", Application.unityVersion), "Fonts by other authors, included unchanged: Jost and Barlow Condensed, both under the SIL Open Font License 1.1.", "Written with the help of Claude, an AI model by Anthropic. Models are built with Blender's Python module.", "Credits are play money. The game has no real purchases." }) Ui.Text(list, s, 27, Ui.Cream, TextAnchor.UpperLeft).Wrap(); break;
            }
            if (entry == null) entry = b.GetComponentsInChildren<Button>().FirstOrDefault(x => x.name == "settings_"+page)?.gameObject; if (scroll > 0) { Canvas.ForceUpdateCanvases(); sr.verticalNormalizedPosition = scroll; }
        }

        // ---- item grid shared by inventory and shop
        static readonly (Slot s, string t, string i)[] Cats = { (Slot.Weapon, "Weapons", "gun"), (Slot.Melee, "Blades", "sword"), (Slot.Armor, "Exosuits", "armor"), (Slot.Core, "Cores", "core"), (Slot.Paint, "Paint", "paint"), (Slot.Shiny, "Shiny", "shiny"), (Slot.Aura, "Auras", "aura"), (Slot.Trail, "Trails", "trail"), (Slot.Impact, "Impacts", "impact"), (Slot.Pet, "Companions", "pet"), (Slot.CarPaint, "Kestrel", "car"), (Slot.Material, "Materials", "material"), (Slot.Consumable, "Supplies", "heal"), (Slot.Record, "Trophies", "trophy") };
        void Categories(Transform p, Func<Slot, bool> has) { int n = 0; foreach (var c in Cats) { if (!has(c.s)) continue; var s = c.s; var b = Ui.Button(p, c.t, () => { tab = s; picked = null; Draw(); }, c.i, 24); b.R.At(0, 1, 0, -n*58, 218, 52); b.B.name = "cat_"+s; b.Mark(tab == s); n++; } }
        void Grid(Transform area, IEnumerable<ItemDef> items, Func<ItemDef, string> note, Func<ItemDef, bool> mark)
        {
            var l = items.ToList(); if (l.Count == 0) { Ui.Text(area, "Nothing here yet", 30, Ui.Muted, TextAnchor.UpperLeft).At(0, 1, 6, -10, 400, 40); return; } if (picked == null || l.All(d => d.Id != picked)) picked = l[0].Id; var list = Ui.List(area, out var sr, 10, 3, new Vector2(196, 192)); ((RectTransform)sr.transform).Fill(); foreach (var d in l)
            {
                var id = d.Id; var c = Looks.Rarity(d.Rarity); var b = Ui.Button(list, null, () => { picked = id; scroll = sr.verticalNormalizedPosition; Draw(); }); b.B.name = "item_"+id; b.Bg.color = new Color(.06f+c.r*.10f, .08f+c.g*.10f, .11f+c.b*.10f, .94f); if (picked == id) b.Edge.color = Ui.Amber; var g = Ui.Item(b.R, d, Tint(d), .5f, 1, 0, -58, 134); if (d.Slot == Slot.Paint && !Ui.Pictured(d)) { var p = Looks.Of((int)d.A); g.color = p.Primary; Ui.Img(b.R, Ui.Disc, p.Secondary).At(.5f, 1, 38, -70, 24, 24); Ui.Img(b.R, Ui.Disc, p.Glow).At(.5f, 1, 38, -40, 24, 24); } Ui.Text(b.R, d.Name, 23, Ui.Cream, TextAnchor.MiddleCenter, false, true).Wrap().At(.5f, 0, 0, 30, 184, 48); Ui.Text(b.R, note(d), 21, mark(d) ? Ui.Teal : Ui.Muted, TextAnchor.MiddleCenter, false, true).At(.5f, 0, 0, 6, 184, 24); Ui.Flat(b.R, c).At(.5f, 0, 0, 0, 150, 3); if (d.Id == picked) Ui.Select(b.R.gameObject);
            }
            if (scroll > 0) { Canvas.ForceUpdateCanvases(); sr.verticalNormalizedPosition = scroll; }
        }
        static Color Tint(ItemDef d) => d.Slot == Slot.Shiny ? Kit.Hex(new[] { "#C8D2DE", "#6BFFC9", "#A58BFF", "#6BE8FF", "#FF8A5C", "#FF5AA0" }[Mathf.Clamp((int)d.A-1, 0, 5)]).gamma : d.Slot == Slot.Paint ? Ui.Cream : Color.Lerp(Ui.Cream, Looks.Rarity(d.Rarity), .45f);
        Transform Detail(Transform p, ItemDef d, bool big = false)
        {
            var c = Looks.Rarity(d.Rarity); Ui.Panel(p, new Color(.03f, .045f, .065f, .9f)).Fill(); Ui.Flat(p, c).At(0, 1, 0, -30, 5, 74); Ui.Text(p, d.Name, 40, Ui.Cream, TextAnchor.UpperLeft, true, true).At(0, 1, 32, -24, 460, 48); Ui.Text(p, Loc.T(d.Rarity.ToString())+"  ·  "+Loc.T(Cats.First(x => x.s == d.Slot).t), 25, c, TextAnchor.UpperLeft, false, true).At(0, 1, 32, -74, 460, 30); var t = Ui.Text(p, Loc.T(d.Text)+Makers.Line(d.Model), 26, Ui.Cream, TextAnchor.UpperLeft).Wrap().At(0, 1, 32, -122, 420, 100); var stats = Stats(d); float y = -222; if (big) { Ui.Item(p, d, Color.white, .5f, 1, 0, -320, 280); y = -440; } foreach (var (n, v, max) in stats) { Ui.Text(p, n, 23, Ui.Muted, TextAnchor.MiddleLeft).At(0, 1, 32, y, 166, 28); Ui.Flat(p, new Color(1, 1, 1, .1f)).At(0, 1, 206, y-10, 164, 8); Ui.Flat(p, Ui.Amber).At(0, 1, 206, y-10, 164*Mathf.Clamp01(v/max), 8); Ui.Text(p, Loc.N(v, v >= 10 ? "0" : "0.0#"), 23, Ui.Cream, TextAnchor.MiddleRight, false, true).At(0, 1, 380, y, 74, 28); y -= 36; } return p;
        }
        static List<(string, float, float)> Stats(ItemDef d)
        {
            var l = new List<(string, float, float)>(); switch (d.Slot) { case Slot.Weapon: var w = Catalog.Gun(d.Id); l.Add(("Damage", w.Damage*w.Pellets, 340)); l.Add(("Per second", w.Dps, 330)); l.Add(("Range (m)", w.Range, 800)); l.Add(("Magazine", w.Mag, 44)); l.Add(("Reload (s)", w.Reload, 2.6f)); break; case Slot.Melee: l.Add(("Damage", d.A, 135)); l.Add(("Reach (m)", d.B, 3.6f)); l.Add(("Speed", d.C, 1.5f)); break; case Slot.Armor: l.Add(("Health", d.A, 380)); l.Add(("Energy", d.B, 130)); l.Add(("Flight", d.C, 1)); break; case Slot.Core: l.Add(("Damage", d.A, 1.4f)); l.Add(("Recharge", d.B, 1.4f)); l.Add(("Cooldowns", d.C, 1)); break; case Slot.Pet: l.Add(("Sting", d.A, 12)); l.Add(("Heal", d.B, 3)); break; } return l;
        }

        void Inventory()
        {
            var p = Game.Profile; if (!stage) Ui.Flat(root, Dim, true).Fill(); else { Drag(root); Ui.Img(root, Ui.Soft, new Color(.02f, .035f, .055f, .9f)).At(1, .5f, 900, 0, 2300, 2300, 1, .5f); Ui.Panel(root, new Color(.03f, .045f, .065f, .8f)).At(1, .5f, -30, 0, 1210, 1040); } var b = Ui.Box(root).At(1, .5f, -60, 0, 1150, 980); string[] tabs = { "Equipment", "Skills" }; for (int i = 0; i < 2; i++) { int k = i; var x = Ui.Button(b, i == 1 && p.Data.points > 0 ? Loc.F("Skills ({0})", p.Data.points) : tabs[i], () => { skillPane = k; Draw(); }, i == 0 ? "bag" : "skill", 28); x.R.At(0, 1, i*270, 0, 258, 58); x.B.name = "pane_"+i; x.Mark(skillPane == i); } var cr = Ui.Text(b, "", 34, Ui.Cream, TextAnchor.UpperRight, true, true).At(1, 1, -120, -8, 260, 44); Ui.Glyph(cr.transform, "coin", Ui.Amber).At(1, .5f, 34, 0, 28, 28, .5f, .5f); live.Add(() => cr.text = Loc.N(p.Credits)); var q = Ui.Button(b, "×", Hide, null, 40, TextAnchor.MiddleCenter); q.R.At(1, 1, 0, 0, 58, 58); var body = Ui.Box(b).Fill(0, 86, 0, 0); if (skillPane == 1) { Skill(body); return; }
            var cats = Ui.Box(body).At(0, 1, 0, 0, 218, 820); Categories(cats, s => true); var area = Ui.Box(body).At(0, 1, 234, 0, 618, 860); var det = Ui.Box(body).At(1, 1, 60, 0, 480, 640, 1, 1); area.sizeDelta = new Vector2(400+10, 860); det.At(1, 1, 0, 0, 480, 780);
            var l = Catalog.All.Where(d => d.Slot == tab && p.Owns(d.Id)); Cols = 2; Grid2(area, l, d => d.Stacks ? "× "+p.Count(d.Id) : Slotname(d), d => Slotname(d) != ""); var it = Catalog.Get(picked); if (it == null || it.Slot != tab || !p.Owns(it.Id)) { det.gameObject.SetActive(false); return; } Detail(det, it); float y = 28; void Act(string t, Action a, bool on = false) { var x = Ui.Button(det, t, () => { a(); Draw(); }, null, 26, TextAnchor.MiddleCenter); x.R.At(.5f, 0, 0, y, 416, 54); x.Mark(on); y += 62; }
            if (it.Price > 0 && it.Id != "maw_heart") Act(Loc.F("Sell for {0}", Loc.N(p.Market.Bid(it))), () => { int got = p.Sell(it.Id); if (got > 0) { Sfx.Ui("sell"); Hud.Loot($"+{got} credits", Ui.Amber); } else { Sfx.Ui("ui_error"); Hud.Note("Take it off before selling"); } }); if (it.Slot == Slot.Weapon) { for (int s = 3; s >= 1; s--) { int k = s; bool on = p.Get("weapon"+s) == it.Id; Act(Loc.F(on ? "In slot {0}" : "Put in slot {0}", s), () => Wear(it, k), on); } } else if (it.Equips) { bool on = p.Worn(it.Slot) == it.Id; bool off = on && (it.Slot == Slot.Shiny || it.Slot == Slot.Aura || it.Slot == Slot.Pet); Act(on ? off ? "Take off" : "Wearing" : "Equip", () => { if (off) p.Unequip(it.Slot); else Wear(it, 1); }, on); } else if (it.Slot == Slot.Consumable) Act("Use", () => { if (it.Id == "medgel" && p.Remove(it.Id)) { Game.Hero.Heal(it.A); Sfx.Ui("heal"); } else if (it.Id == "cell" && p.Remove(it.Id)) { Game.Hero.Energy = Game.Hero.MaxEnergy; Game.Hero.Ult = Mathf.Min(1, Game.Hero.Ult+it.A); Sfx.Ui("heal"); } });
        }
        int Cols = 3; void Grid2(RectTransform area, IEnumerable<ItemDef> l, Func<ItemDef, string> note, Func<ItemDef, bool> mark) { Grid(area, l, note, mark); var g = area.GetComponentInChildren<GridLayoutGroup>(); if (g) { g.constraintCount = Cols; } Cols = 3; }
        void Wear(ItemDef d, int slot) { var p = Game.Profile; if (!p.Equip(d.Id, slot)) return; Sfx.Ui("equip"); var h = Game.Hero; if (d.Slot == Slot.Armor || d.Slot == Slot.Paint || d.Slot == Slot.Shiny || d.Slot == Slot.Aura || d.Slot == Slot.Core) if (!h.Armored && Game.Allow("suit")) h.Change(Form.Suit); if (d.Slot == Slot.CarPaint ) Car.Skin(); h.Refit(); Game.Report("upgrade"); }
        static string Slotname(ItemDef d) { var p = Game.Profile; if (d.Slot == Slot.Weapon) { for (int i = 1; i <= 3; i++) if (p.Get("weapon"+i) == d.Id) return Loc.F("Slot {0}", i); return ""; } return d.Equips && p.Worn(d.Slot) == d.Id ? "Equipped" : ""; }
        /// <summary>Invisible surface behind a screen that turns the orbit camera.</summary>
        sealed class Turner : MonoBehaviour, IDragHandler, IScrollHandler { public void OnDrag(PointerEventData e) { float k = 1080f/Screen.height; Cam.OrbitYaw += e.delta.x*.28f*k; Cam.OrbitPitch = Mathf.Clamp(Cam.OrbitPitch-e.delta.y*.18f*k, -25, 70); } public void OnScroll(PointerEventData e) { if (Showroom.Inside) Showroom.I.Zoom(Mathf.Sign(e.scrollDelta.y)*.1f); else Cam.OrbitDist = Mathf.Clamp(Cam.OrbitDist-Mathf.Sign(e.scrollDelta.y)*.4f, 2.2f, 8); } }
        void Drag(Transform p) { var i = Ui.Flat(p, new Color(0, 0, 0, .001f), true).Fill(); i.gameObject.AddComponent<Turner>(); if (Device.Handheld) i.gameObject.AddComponent<Pinch>(); }

        void Shop()
        {
            var b = Head("Harbour Market"); var p = Game.Profile; for (int i = 0; i < 2; i++) { int k = i; var x = Ui.Button(b, i == 0 ? "Buy" : "Sell", () => { selling = k == 1; picked = null; scroll = 0; Draw(); }, i == 0 ? "bag" : "coin", 28); x.R.At(0, 1, i*200, 0, 188, 56); x.B.name = "trade_"+i; x.Mark(selling == (i == 1)); } var all = Catalog.All.Where(d => selling ? p.Owns(d.Id) && d.Price > 0 && d.Id != "maw_heart" : d.Price > 0 && d.Slot != Slot.Record && d.Id != "maw_heart" && !(d.Slot == Slot.Material && d.Id != "alloy" && d.Id != "prism")).ToList(); if (all.All(d => d.Slot != tab)) tab = all.Count > 0 ? all[0].Slot : Slot.Weapon; var cats = Ui.Box(b).At(0, 1, 0, -82, 218, 780); Categories(cats, s => all.Any(d => d.Slot == s)); var area = Ui.Box(b).At(0, 1, 246, -82, 1030, 780); string Price(ItemDef d, int n) { float s = p.Market.Supply(d.Id); return Loc.F(s > 1.5f ? "{0}  (low)" : s < -1.5f ? "{0}  (high)" : "{0}", Loc.N(n)); } Cols = 5; Grid2(area, all.Where(d => d.Slot == tab), d => selling ? Price(d, p.Market.Bid(d)) : !d.Stacks && p.Owns(d.Id) ? "Owned" : Price(d, p.Market.Ask(d)), d => !selling && !d.Stacks && p.Owns(d.Id)); var it = Catalog.Get(picked); if (it == null) return; var det = Ui.Box(b).At(1, 1, 0, -82, 480, 766); Detail(det, it, true); bool owned = !it.Stacks && p.Owns(it.Id); int price = selling ? p.Market.Bid(it) : p.Market.Ask(it); Ui.Text(det, Loc.F("You own {0}", p.Count(it.Id)), 25, Ui.Muted, TextAnchor.LowerLeft).At(0, 0, 32, 104, 300, 32);
            var go = Ui.Button(det, selling ? Loc.F("Sell for {0}", Loc.N(price)) : owned ? "Already yours" : Loc.F("Buy for {0}", Loc.N(price)), () => { if (selling) { int got = p.Sell(it.Id); if (got > 0) { Sfx.Ui("sell"); Game.Report("sell"); } else { Sfx.Ui("ui_error"); Hud.Note("Take it off before selling"); } } else { var r = p.Purchase(it.Id); if (r == Buy.Ok) { Sfx.Ui("buy"); if (it.Equips) Wear(it, 3); } else { Sfx.Ui("ui_error"); Hud.Note(r == Buy.NoCredits ? "Not enough credits" : r == Buy.Owned ? "You already own this" : "Not for sale"); } } Draw(); }, null, 30, TextAnchor.MiddleCenter); go.R.At(.5f, 0, 0, 30, 416, 62); go.Mark(!owned && (selling || p.Credits >= price)); Ui.Text(b, "Prices follow supply: what you sell often gets cheaper and recovers over time.", 24, Ui.Muted, TextAnchor.LowerRight).At(1, 0, 0, 0, 900, 30);
        }

        void Craft()
        {
            string st = arg ?? "bench"; var b = Head(st == "bench" ? "Workbench" : "Terrace crafting"); var p = Game.Profile; var rs = Crafting.All.Where(r => r.Station == st).ToList(); var area = Ui.Box(b).Fill(0, 0, 560, 0); var list = Ui.List(area, out var sr, 10); ((RectTransform)sr.transform).Fill(); if (picked == null || rs.All(r => r.Out != picked)) picked = rs[0].Out; foreach (var r in rs)
            {
                var d = Catalog.Get(r.Out); var id = r.Out; bool can = Crafting.Can(p, r), own = !d.Stacks && p.Owns(d.Id); var x = Ui.Button(list, null, () => { picked = id; scroll = sr.verticalNormalizedPosition; Draw(); }); x.Bg.Row(92); x.B.name = "make_"+id; if (picked == id) x.Edge.color = Ui.Amber; Ui.Item(x.R, d, Tint(d), 0, .5f, 50, 0, 92); Ui.Text(x.R, Loc.T(d.Name)+(r.N > 1 ? " × "+r.N : ""), 30, own ? Ui.Muted : Ui.Cream, TextAnchor.MiddleLeft, false, true).At(0, .5f, 112, 16, 400, 36); Ui.Text(x.R, own ? "Already yours" : can ? "Ready to craft" : "Materials missing", 23, own ? Ui.Muted : can ? Ui.Teal : Ui.Coral, TextAnchor.MiddleLeft, false, true).At(0, .5f, 112, -18, 400, 28); float w = 0; foreach (var (i, n) in r.In.Reverse()) { var m = Catalog.Get(i); bool ok = p.Count(i) >= n; Ui.Text(x.R, Loc.T(m.Name)+$"\n{p.Count(i)} / {n}", 23, ok ? Ui.Cream : Ui.Coral, TextAnchor.MiddleRight, false, true).At(1, .5f, -26-w, 0, 170, 60); w += 180; }
            }
            if (scroll > 0) { Canvas.ForceUpdateCanvases(); sr.verticalNormalizedPosition = scroll; } var re = rs.First(r => r.Out == picked); var it = Catalog.Get(picked); var det = Ui.Box(b).At(1, 1, 0, 0, 500, 860); Detail(det, it, true); bool ready = Crafting.Can(p, re); if (re.Credits > 0) Ui.Text(det, Loc.F("Fee: {0} credits", Loc.N(re.Credits)), 25, p.Credits >= re.Credits ? Ui.Muted : Ui.Coral, TextAnchor.LowerLeft).At(0, 0, 32, 104, 300, 32); var go = Ui.Button(det, "Craft", () => { if (Crafting.Make(p, re)) { Sfx.Ui("craft"); Hud.Banner(Loc.T(it.Name).ToUpper(), "Crafted"); if (it.Equips) Wear(it, 1); Game.Report("upgrade"); Game.Report("craft"); } else { Sfx.Ui("ui_error"); Hud.Note(!it.Stacks && p.Owns(it.Id) ? "You already own this" : "Not enough materials or credits"); } Draw(); }, "wrench", 30); go.R.At(.5f, 0, 0, 30, 416, 62); go.Mark(ready); Ui.Text(det, "Crafted gear is put on straight away.", 23, Ui.Muted, TextAnchor.LowerLeft).At(0, 0, 32, 138, 420, 30);
        }

        // ---- map
        static readonly Vector2 MapC = new Vector2(20, 75); const float MapR = 620;   // same numbers as in Art/ui/map.py
        /// <summary>The marks of the map are too small for a finger. A tap shows the nearest place in the list, from there one travels.</summary>
        sealed class MapTap : MonoBehaviour, IPointerClickHandler
        {
            public System.Action<PointerEventData> Act;
            public void OnPointerClick(PointerEventData e) => Act(e);
        }
        static void Nearest(RectTransform frame, List<(Vector2 at, RectTransform row)> pins, ScrollRect list, PointerEventData e)
        {
            if (pins.Count == 0 || !RectTransformUtility.ScreenPointToLocalPointInRectangle(frame, e.position, e.pressEventCamera, out var p)) return;
            p -= frame.rect.center;
            var (at, row) = pins[0];
            foreach (var x in pins) if ((x.at-p).sqrMagnitude < (at-p).sqrMagnitude) (at, row) = x;
            float high = list.content.rect.height, seen = list.viewport.rect.height;
            float y = -list.content.InverseTransformPoint(row.TransformPoint(row.rect.center)).y;
            list.StopMovement();
            list.content.anchoredPosition = new Vector2(list.content.anchoredPosition.x, Mathf.Clamp(y-seen*.5f, 0, Mathf.Max(0, high-seen)));
            Ui.Select(row.gameObject);
            Sfx.Ui("ui_open", .4f);
        }
        void Map()
        {
            var b = Head("Meridian"); var tex = Resources.Load<Texture2D>("UI/map"); var frame = Ui.Box(b).At(0, .5f, 0, -8, 870, 870); var raw = Ui.Box(frame).Fill().gameObject.AddComponent<RawImage>(); raw.texture = tex; Ui.Frame(frame, Ui.Line).Fill(); Vector2 P(Vector3 w) => new Vector2((w.x-MapC.x)/MapR*435, (w.z-MapC.y)/MapR*435); bool busy = Story.I.Running, fight = Foe.All.Any(f => f && f.Awake) || Mawgrid.Now; var area = Ui.Box(b).Fill(940, 0, 0, 0); var list = Ui.List(area, out var sr, 8); ((RectTransform)sr.transform).Fill(0, 60, 0, 0); Ui.Text(area, busy ? "Travel opens after the first mission" : fight ? "No travel while something is hunting you" : "Choose a place to travel there", 26, Ui.Muted, TextAnchor.UpperLeft).At(0, 1, 0, 0, 700, 34); GameObject first = null; var pins = new List<(Vector2 at, RectTransform row)>(); foreach (var m in Mark.All)
            {
                if (m.Show != null && !m.Show()) continue; var mark = m; void Go() { if (busy || fight || Race.I.Active || VoxelZone.Inside) { Hud.Note("Not possible right now"); Sfx.Ui("ui_error"); return; } Hide(); Hud.Fade(() => { if (Vehicle.Now) Vehicle.Now.Exit(); Vector3 to = Spot(mark.At); Game.Hero.Teleport(to, Quaternion.LookRotation(Kit.Flat(mark.At-to)+Vector3.forward*.01f).eulerAngles.y); Game.Hero.Safe = to; Sfx.Play("teleport", to); }); }
                if (Mathf.Abs(mark.At.x) < MapR) { var pin = Ui.Img(frame, Ui.Disc, new Color(.03f, .045f, .065f, .86f), false, true); pin.R().At(.5f, .5f, P(m.At).x, P(m.At).y, 36, 36); Ui.Glyph(pin.transform, m.Icon, m.C).At(.5f, .5f, 0, 0, 23, 23); if (Device.Handheld) pin.raycastTarget = false; else { var pb = pin.gameObject.AddComponent<Button>(); pb.onClick.AddListener(Go); pb.navigation = new Navigation { mode = Navigation.Mode.None }; } } var x = Ui.Button(list, Loc.Line(m.Name), Go, m.Icon, 27); x.Bg.Row(58); x.Icon.color = m.C; if (Mathf.Abs(mark.At.x) < MapR) pins.Add((P(mark.At), x.R)); entry = first = first ? first : x.R.gameObject; float d = (m.At-Game.Hero.transform.position).magnitude; if (d < 1200) Ui.Text(x.R, Loc.F("{0} m", Mathf.RoundToInt(d)), 24, Ui.Muted, TextAnchor.MiddleRight, false, true).At(1, .5f, -22, 0, 140, 40);
            }
            if (Device.Handheld) raw.gameObject.AddComponent<MapTap>().Act = at => Nearest(frame, pins, sr, at);
            var me = Ui.Glyph(frame, "arrow", Ui.Amber); me.R().At(.5f, .5f, 0, 0, 38, 38); live.Add(() => { var h = Game.Hero.transform; me.R().anchoredPosition = P(h.position); me.transform.localRotation = Quaternion.Euler(0, 0, -Cam.View.transform.eulerAngles.y); }); if (Story.I.Goal is Vector3 g) { var q = Ui.Glyph(frame, "goal", Ui.Amber); q.R().At(.5f, .5f, P(g).x, P(g).y, 34, 34); } Ui.Select(first);
        }
        /// <summary>Free standing room near a place, never inside geometry.</summary>
        static Vector3 Spot(Vector3 c) { for (float r = 2.5f; r < 14; r += 1.6f) for (int a = 0; a < 12; a++) { Vector3 p = c+Quaternion.Euler(0, a*30+r*17, 0)*Vector3.back*r; if (Kit.Ground(p, out var g, 1.6f, 6) && Mathf.Abs(g.point.y-c.y) < 2.5f && !Physics.CheckCapsule(g.point+Vector3.up*.6f, g.point+Vector3.up*1.7f, .5f, L.Sight, QueryTriggerInteraction.Ignore)) return g.point+Vector3.up*.05f; } return c+Vector3.up*.2f; }

        // ---- mission end
        public void Summary(string title, (string, string)[] rows, string text)
        {
            // Kept, not only drawn: the chapter can end inside of a click on another screen, which then draws itself once more.
            Hud.Fade(() => { });
            Portrait(false);
            now = "summary";
            arg = null;
            fresh = true;
            root.gameObject.SetActive(true);
            Pause(true);
            board = () => Board(title, rows, text);
            Draw();
        }
        System.Action board;
        void Board(string title, (string, string)[] rows, string text)
        {
            Ui.Flat(root, Dim, true).Fill(); var p = Ui.Box(root).At(.5f, .5f, 0, 0, 1080, 720); Ui.Text(p, title, 92, Ui.Cream, TextAnchor.UpperLeft, true, true).At(0, 1, 0, 0, 1080, 110); Ui.Flat(p, Ui.Amber).At(0, 1, 4, -120, 120, 5); float y = -170; foreach (var (k, v) in rows) { var a = Ui.Text(p, k, 34, Ui.Muted, TextAnchor.UpperLeft); a.name = "row_label"; a.At(0, 1, 4, y, 640, 44); var c = Ui.Text(p, v, v.Length > 40 ? 28 : v.Length > 28 ? 32 : 38, Ui.Cream, TextAnchor.UpperRight, true, true); c.name = "row_value"; c.At(0, 1, 4, y, 1160, 48); y -= 58; } Ui.Text(p, KeyCaps.In(text), 30, Ui.Cream, TextAnchor.UpperLeft).Wrap().At(0, 1, 4, y-24, 900, 120); var b = Ui.Button(p, "Explore Meridian", Hide, "arrow", 32); b.R.At(0, 0, 0, 0, 420, 70); b.Mark(true); Ui.Select(b.R.gameObject);
        }

        // ---- showroom
        ScrollRect os_;
        void Room()
        {
            var S = Showroom.I; Drag(root); if (uiHidden && Bench.I.Working) return; if (uiHidden) { var s = Ui.Button(root, "Show controls", () => { uiHidden = false; Draw(); }, "eye", 24); s.R.At(1, 0, -40, 40, 230, 54); return; } var left = Ui.Panel(root, new Color(.03f, .045f, .065f, .9f), true).At(0, .5f, 40, 0, 430, 1000); Ui.Text(left.transform, "Atelier", 44, Ui.Cream, TextAnchor.UpperLeft, true, true).At(0, 1, 26, -18, 300, 56); for (int i = 0; i < Showroom.Tabs.Length; i++) { int k = i; var t = Ui.Button(left.transform, Showroom.Tabs[i], () => { roomTab = k; scroll = 0; Draw(); }, null, 22, TextAnchor.MiddleCenter); t.R.At(0, 1, 22+(i%3)*130, -86-(i/3)*50, 124, 44); t.B.name = "tab_"+i; t.Mark(i == roomTab); } var area = Ui.Box(left.transform).Fill(22, 246, 18, 22); var list = Ui.List(area, out var sr, 6); ((RectTransform)sr.transform).Fill(); var names = new List<(Ui.Btn b, Showroom.Entry e)>(); foreach (var e in S.Entries.Where(x => x.Tab == Showroom.Tabs[roomTab])) { var en = e; var b = Ui.Button(list, e.Label, () => { S.Show(en); scroll = sr.verticalNormalizedPosition; Draw(); }, null, 25); b.Bg.Row(48); b.Mark(S.Now == e); names.Add((b, e)); } if (scroll > 0) { Canvas.ForceUpdateCanvases(); sr.verticalNormalizedPosition = scroll; }
            if (S.Now != null) { var glass = Hud.Glass(root); var nameT = Ui.Text(root, S.Now.Label, 54, Ui.Cream, TextAnchor.LowerCenter, true, true, true).At(.5f, 0, 0, 84, 900, 66); var infoT = Ui.Text(root, S.Now.Info ?? "", 27, Ui.Cream, TextAnchor.UpperCenter, false, false, true).Wrap().At(.5f, 0, 0, 82, 920, 72, .5f, 1); live.Add(() => Hud.Behind(glass, 1, nameT, infoT)); } var drawn = S.Now; var form = Game.Hero.Form; live.Add(() => { if (S.Now != drawn || Game.Hero.Form != form) { keep = os_ ? os_.verticalNormalizedPosition : keep; if (S.Now != null) roomTab = Mathf.Max(0, Array.IndexOf(Showroom.Tabs, S.Now.Tab)); Draw(); } });
            var r = Ui.Panel(root, new Color(.03f, .045f, .065f, .9f), true).At(1, .5f, -40, 0, 430, 1000); var opt = Ui.List(r.transform, out var os, 8); os_ = os; ((RectTransform)os.transform).Fill(22, 18, 18, 176); void H(string t) => Ui.Text(opt, t, 24, Ui.Amber, TextAnchor.LowerLeft, false, true).Row(34); void Chips(string[] o, Func<int> get, Action<int> set, int per = 3) { for (int i = 0; i < o.Length; i += per) { var row = Ui.Box(opt).Row(42); for (int j = 0; j < per && i+j < o.Length; j++) { int k = i+j; float w = 386f/per; var x = Ui.Button(row, o[k], () => { set(k); keep = os.verticalNormalizedPosition; Draw(); }, null, 21, TextAnchor.MiddleCenter); x.R.At(0, .5f, j*w, 0, w-6, 40); x.Mark(get() == k); } } } void Sl(string t, float a, float b, float v, Action<float> set) { var row = Ui.Box(opt).Row(40); Ui.Text(row, t, 23, Ui.Cream).At(0, .5f, 0, 0, 130, 36); Ui.Slider(row, a, b, v, x => set(x)).At(1, .5f, -14, 0, 230, 36); }
            H("Page"); Chips(new[] { "Look", "Test bench" }, () => bench ? 1 : 0, i => { bench = i == 1; keep = 0; if (!bench) { Bench.I.Clear(); if (S.Team) S.Trio(false); } }, 2); if (bench) BenchPage(opt, H, (o, get, set, per) => Chips(o, get, set, per));
            else {
            H("Light"); Chips(Showroom.Lights, () => S.Light, i => S.Light = i); Sl("Turntable", -60, 60, S.Spin, v => S.Spin = v); var n = S.Now; bool styled = n != null && (n.Tab == "Characters" && !n.Name.StartsWith("Citizen") || n.Tab == "Arsenal" || n.Tab == "Vehicles" || n.Name.StartsWith("Motte")); if (styled) { if (n.Tab != "Vehicles") { H("Paint"); Chips(Enumerable.Range(0, 6).Select(i => Looks.Of(i).Name).ToArray(), () => S.Paint, i => { S.Paint = i; S.Restyle(); }, 2); } H("Shiny finish"); Chips(n.Tab == "Vehicles" ? new[] { "None", "", "", "Deep Sky" }.Where(x => x != "").ToArray() : new[] { "None", "Mercury", "Veins", "Deep Sky", "Hologram", "Plasma", "Pixel" }, () => n.Tab == "Vehicles" ? S.Shiny == 3 ? 1 : 0 : S.Shiny, i => { S.Shiny = n.Tab == "Vehicles" ? i*3 : i; S.Restyle(); }); }
            if (n != null && n.Live) { H("Form"); var forms = new[] { "Civilian", "Suit", "Overdrive", "Ascended" }; Chips(forms, () => (int)Game.Hero.Form, i => S.SetForm((Form)i), 2); H("Exosuit"); Chips(new[] { "Halcyon", "Basalt" }, () => Game.Profile.Worn(Slot.Armor) == "basalt" ? 1 : 0, i => S.Suit(i == 0 ? "halcyon" : "basalt"), 2); H("Aura"); Chips(new[] { "None", "Ember", "Tide", "Storm", "Glitch" }, () => S.Aura, i => { S.Aura = i; S.Restyle(); }); } if (n != null && (n.Live || n.Rigged)) { H("Animation"); var clips = AnimBank.Names.OrderBy(x => x).ToArray(); Chips(clips.Select(x => x.Replace('_', ' ')).ToArray(), () => Array.IndexOf(clips, S.Clip), i => S.Play(clips[i]), 2); } if (n != null && !n.Live && !n.Effect && !n.Sound && n.Tab != "World") { Sl("Build-up", 0, 1, S.Reveal, v => S.Reveal = v); Sl("Energy", 0, 1, S.Energy, v => S.Energy = v); } if (n != null && !n.Live && !n.Effect && !n.Sound) { H("Compare"); Chips(new[] { S.Pinned == n ? "Kept" : "Keep for comparison", "Clear" }, () => S.Pinned == n ? 0 : -1, i => S.Pin(i == 0), 2); if (S.Pinned != null && S.Pinned != n) Ui.Text(opt, Loc.F("Next to it: {0}", S.Pinned.Label), 22, Ui.Muted).Row(30); if (ShowroomLab.Able) { H("Technical view"); Chips(ShowroomLab.Views, () => S.View, i => { S.View = i; S.Technical(); }); } int lv = S.Levels; if (lv > 1) { H("Level of detail"); Chips(new[] { "By distance", "Near", "Far" }.Concat(lv > 2 ? new[] { "Farthest" } : new string[0]).ToArray(), () => S.Detail+1, i => { S.Detail = i-1; S.Technical(); }, 2); } Ui.Text(opt, S.Numbers, 22, Ui.Cream, TextAnchor.UpperLeft).Row(84); } if (n != null && n.Effect) { H("Playback"); Chips(new[] { "Loop", "Once" }, () => S.Loop ? 0 : 1, i => S.Loop = i == 0, 2); } H("Quality"); Chips(Settings.LevelNames, () => Settings.Level, i => { Settings.Pick(i); Settings.Apply(); }); } if (keep > 0) { Canvas.ForceUpdateCanvases(); os.verticalNormalizedPosition = keep; }
            var foot = Ui.Box(r.transform).Span(0, 0, 1, 0); foot.sizeDelta = new Vector2(0, 170); foot.pivot = new Vector2(.5f, 0); var dv = Ui.Button(foot, Game.DevMode ? "Dev mode in the city: on" : "Dev mode in the city: off", () => { Game.DevMode = !Game.DevMode; Hud.Note(Game.DevMode ? "Unlimited energy and no cooldowns in the city" : "Normal rules in the city"); keep = os.verticalNormalizedPosition; Draw(); }, "skill", 23); dv.R.At(0, 0, 22, 112, 386, 48); dv.Mark(Game.DevMode); Ui.Button(foot, "Hide controls", () => { uiHidden = true; Draw(); }, null, 23, TextAnchor.MiddleCenter).R.At(0, 0, 22, 60, 386, 44); Ui.Button(foot, "Back to the city", () => { Hide(); S.Leave(); }, "arrow", 23).R.At(0, 0, 22, 8, 386, 46);
        }
        float keep;
    }
}
