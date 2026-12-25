using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>In-game interface. Everything shown here is driven by live game state.</summary>
    public sealed partial class Hud : MonoBehaviour
    {
        public static Hud I; Canvas canvas, top; RectTransform play, corners, screens, cross, compass, feed, prompt, dmgRoot, numbers, bossBox, vitals, gunBox, skillBox, flight, target, objective, touch; Image hp, hpLag, sh, en, ult, ultGlow, hit, black, reload, bossBar, bossLag, enemyBar, subBack, banBack, banGlass, lockRing, goal, chargeRing, xp, vehBoost, vehArmor; Text hpT, ammo, ammoMax, gunName, formT, level, credits, objT, objH, sub, who, big, bannerA, bannerB, status, speed, alt, bossT, bossS, enemyName, place, goalT, load, vehT; readonly Image[] lines = new Image[4], pylons = new Image[4]; sealed class Drop { public RectTransform R; public float T; public string Key; public int N; public Text Line; } readonly List<Drop> drops = new List<Drop>(); Image needle; sealed class SkillUi { public Image Fill, Icon, Ring; public Text Key, Time; public Image KeyBack; } readonly List<SkillUi> skills = new List<SkillUi>(); readonly List<(Image i, float t, Vector3 dir)> hurts = new List<(Image, float, Vector3)>(); readonly Dictionary<Mark, (Image i, Text t)> marks = new Dictionary<Mark, (Image, Text)>(); Text[] card = new Text[4]; float hitT, bigT, bannerT, noteT, subT, fade, fadeDir, gap, hpShown = 1, bossShown = 1, placeT; Action onFade; Text note; string lastPlace = ""; int shownCredits; Image loadBar; RectTransform loading; Screens menu; float enemyT; Foe enemy; RawImage arcade; TouchPad pad; CanvasGroup playGroup; KeyLine promptLine; Hints hints; CanvasGroup[] calm; CanvasGroup creditsG; float awake = 8, calmA = 1, creditsT, letters;
        public static bool Blocking => I && I.menu.Open; public static string Screen => I ? I.menu.Current : null; public static Hints Tips => I ? I.hints : null; /// <summary>The question on top of the menus, or null.</summary>
        public static Transform Question => I ? I.menu.Question : null;
        static readonly Color Bar = new Color(1, 1, 1, .13f);

        public static void Create(Transform root)
        {
            I = new GameObject("Hud").AddComponent<Hud>(); I.transform.SetParent(root, false); Ui.Events(I.transform); I.canvas = Ui.Canvas(I.transform, "Play", 10); I.top = Ui.Canvas(I.transform, "Screens", 20); I.Build();
        }
        static Image Meter(Transform p, float x, float y, float w, float h, Color c, float ax = 0, float ay = 0) { var b = Ui.Flat(p, new Color(.03f, .045f, .065f, .62f)).At(ax, ay, x, y, w, h); var f = Ui.Flat(b.transform, c); f.Fill(1.5f, 1.5f, 1.5f, 1.5f); f.R().pivot = new Vector2(0, .5f); return f; }
        static void Set(Image i, float k) { var s = i.transform.localScale; s.x = Mathf.Clamp01(k); i.transform.localScale = s; }

        void Build()
        {
            play = Ui.Box(canvas.transform, "play").Fill(); playGroup = play.gameObject.AddComponent<CanvasGroup>(); playGroup.blocksRaycasts = true; dmgRoot = Ui.Box(play, "hurt").Fill(); numbers = Ui.Box(play, "numbers").Fill(); DamageNumbers.Make(numbers); Threats.Make(play);
            // crosshair
            cross = Ui.Box(play, "cross").At(.5f, .5f, 0, 0, 10, 10); for (int i = 0; i < 4; i++) { lines[i] = Ui.Flat(cross, new Color(1, .97f, .9f, .92f)); lines[i].At(.5f, .5f, 0, 0, i < 2 ? 11 : 2.4f, i < 2 ? 2.4f : 11); lines[i].gameObject.AddComponent<Outline>().effectColor = new Color(0, 0, 0, .35f); } var dot = Ui.Img(cross, Ui.Disc, new Color(1, .97f, .9f, .9f)).At(.5f, .5f, 0, 0, 5, 5); hit = Ui.Glyph(cross, "form", Ui.Cream).At(.5f, .5f, 0, 0, 52, 52); hit.transform.localRotation = Quaternion.Euler(0, 0, 45); hit.enabled = false; reload = Radial(cross, 62, Ui.Amber); chargeRing = Radial(cross, 74, Ui.Teal); lockRing = Ui.Glyph(play, "goal", new Color(1, .42f, .28f, .85f)).At(0, 0, 0, 0, 44, 44, .5f, .5f); lockRing.enabled = false;
            // soft shade in the corners keeps the figures readable over bright stone
            corners = Ui.Box(play, "shade").Fill(); var shade = new Color(.02f, .03f, .045f, .5f); Ui.Img(corners, Ui.Soft, shade).At(0, 0, 250, 96, 860, 300, .5f, .5f); Ui.Img(corners, Ui.Soft, shade).At(1, 0, -190, 96, 760, 320, .5f, .5f); Ui.Img(corners, Ui.Soft, new Color(.02f, .03f, .045f, .2f)).At(.5f, 1, 0, -46, 1100, 170, .5f, .5f);
            // vitals
            vitals = Ui.Box(play, "vitals").At(0, 0, 58, 52, 430, 110); Ui.Panel(vitals, new Color(.03f, .045f, .065f, .6f)).At(0, 0, -16, -6, 450, 118); level = Ui.Text(vitals, "", 46, Ui.Cream, TextAnchor.MiddleCenter, true, true, true).At(0, 0, 0, 12, 74, 74); var lr = Ui.Img(vitals, Ui.Arc, new Color(1, 1, 1, .14f)).At(0, 0, 0, 8, 84, 84); lr.R().pivot = new Vector2(0, 0); lr.R().anchoredPosition = new Vector2(-5, 6); xp = Ui.Img(vitals, Ui.Arc, Ui.Amber).At(0, 0, -5, 6, 84, 84); xp.type = Image.Type.Filled; xp.fillMethod = Image.FillMethod.Radial360; xp.fillOrigin = 2;
            formT = Ui.Text(vitals, "", 22, Ui.Amber, TextAnchor.LowerLeft, false, true, true).At(0, 0, 96, 72, 300, 26); hpT = Ui.Text(vitals, "", 24, Ui.Cream, TextAnchor.LowerRight, false, true, true).At(0, 0, 96, 72, 322, 26); sh = Meter(vitals, 96, 58, 322, 8, Ui.Teal); hpLag = Meter(vitals, 96, 38, 322, 16, new Color(1, .42f, .28f, .8f)); hp = Ui.Flat(hpLag.transform.parent, Ui.Cream).Fill(1.5f, 1.5f, 1.5f, 1.5f); hp.R().pivot = new Vector2(0, .5f); en = Meter(vitals, 96, 24, 322, 10, Ui.Amber);
            // weapon
            gunBox = Ui.Box(play, "gun").At(1, 0, -58, 48, 420, 120); gunBack = Glass(gunBox); ammo = Ui.Text(gunBox, "", 76, Ui.Cream, TextAnchor.LowerRight, true, true, true).At(1, 0, -62, 22, 200, 76); ammoMax = Ui.Text(gunBox, "", 30, Ui.Muted, TextAnchor.LowerLeft, false, true, true).At(1, 0, 0, 30, 54, 36); gunName = Ui.Text(gunBox, "", 24, Ui.Amber, TextAnchor.LowerRight, false, true, true).At(1, 0, 0, 0, 400, 28);
            // skills
            skillBox = Ui.Box(play, "skills").At(.5f, 0, 0, 50, 520, 96); string[] ic = { "missile", "beam", "shield", "well" }; for (int i = 0; i < 4; i++) { var s = new SkillUi(); var b = Ui.Img(skillBox, Ui.Disc, new Color(.045f, .065f, .09f, .72f)).At(.5f, 0, (i < 2 ? -196+i*84 : 112+(i-2)*84), 16, 68, 68, .5f, 0); s.Ring = Ui.Img(b.transform, Ui.Arc, new Color(1, .92f, .78f, .3f)).Fill(); s.Icon = Ui.Glyph(b.transform, ic[i], Ui.Cream).At(.5f, .5f, 0, 0, 36, 36); s.Fill = Ui.Img(b.transform, Ui.Disc, new Color(0, 0, 0, .62f)).Fill(2, 2, 2, 2); s.Fill.type = Image.Type.Filled; s.Fill.fillMethod = Image.FillMethod.Radial360; s.Fill.fillOrigin = 2; s.Fill.fillClockwise = false; s.Time = Ui.Text(b.transform, "", 28, Ui.Cream, TextAnchor.MiddleCenter, false, true, true).Fill(); s.KeyBack = Glass(b.transform); s.Key = Ui.Text(b.transform, "", 22, Ui.Cream, TextAnchor.UpperCenter, false, true, true).At(.5f, 0, 0, 1, 82, 26, .5f, 1); skills.Add(s); }
            var u = Ui.Img(skillBox, Ui.Disc, new Color(.045f, .065f, .09f, .78f)).At(.5f, 0, -42, 6, 92, 92, .5f, 0); u.R().anchoredPosition = new Vector2(0, 6); ultGlow = Ui.Img(u.transform, Ui.Soft, new Color(1, .69f, .29f, .0f)).Fill(-34, -34, -34, -34); Ui.Img(u.transform, Ui.Arc, Bar).Fill(); ult = Ui.Img(u.transform, Ui.Arc, Ui.Amber).Fill(); ult.type = Image.Type.Filled; ult.fillMethod = Image.FillMethod.Radial360; ult.fillOrigin = 2; Ui.Glyph(u.transform, "ult", Ui.Cream).At(.5f, .5f, 0, 0, 48, 48); skills.Add(new SkillUi { KeyBack = Glass(u.transform), Key = Ui.Text(u.transform, "", 22, Ui.Cream, TextAnchor.UpperCenter, false, true, true).At(.5f, 0, 0, 1, 90, 26, .5f, 1) });
            // compass, objective, credits, feed
            compass = Ui.Box(play, "compass").At(.5f, 1, 0, -26, 760, 60); compass.gameObject.AddComponent<RectMask2D>(); needle = Ui.Flat(play, new Color(1, .69f, .29f, .9f)).At(.5f, 1, 0, -24, 2.4f, 12); var ways = Loc.T(Ways).Split(' '); for (int i = 0; i < 24; i++) { string n = i%3 == 0 ? ways[i/3] : ""; Graphic g = n != "" ? Ui.Text(compass, n, n.Length == 1 ? 26 : 20, n.Length == 1 ? Ui.Cream : Ui.Muted, TextAnchor.UpperCenter, false, true, true) : (Graphic)Ui.Flat(compass, new Color(1, .95f, .85f, .42f)); g.At(.5f, 1, 0, n != "" ? 0 : -10, n != "" ? 40 : 2, n != "" ? 28 : 9); ticks.Add((g, i*15)); }
            objective = Ui.Box(play, "objective").At(0, 1, 58, -52, 520, 80); objBack = Glass(objective); Ui.Flat(objective, Ui.Amber).At(0, 1, 0, -4, 4, 62); objT = Ui.Text(objective, "", 32, Ui.Cream, TextAnchor.UpperLeft, true, true, true).At(0, 1, 18, 0, 480, 38); objH = Ui.Text(objective, "", 25, Ui.Cream, TextAnchor.UpperLeft, false, false, true).At(0, 1, 18, -38, 480, 30); credits = Ui.Text(play, "", 36, Ui.Cream, TextAnchor.UpperRight, true, true, true).At(1, 1, -98, -48, 300, 44); Ui.Glyph(credits.transform, "coin", Ui.Amber).At(1, .5f, 25, 0, 30, 30, .5f, .5f); feed = Ui.Box(play, "feed").At(1, 1, -58, -104, 420, 400); placeBack = Glass(play); place = Ui.Text(play, "", 40, Ui.Cream, TextAnchor.LowerLeft, true, false, true).At(0, 0, 58, 200, 600, 50); status = Ui.Text(play, "", 30, Ui.Cream, TextAnchor.UpperCenter, false, true, true).At(.5f, 1, 0, -98, 1000, 40);
            // boss, enemy
            bossBox = Ui.Box(play, "boss").At(.5f, 1, 0, -96, 900, 90); bossT = Ui.Text(bossBox, "", 34, Ui.Cream, TextAnchor.UpperCenter, true, true, true).At(.5f, 1, 0, 0, 900, 40); bossLag = Meter(bossBox, 0, -44, 900, 14, new Color(1, .42f, .28f, .9f), .5f, 1); bossBar = Ui.Flat(bossLag.transform.parent, new Color(1, .30f, .66f)).Fill(1.5f, 1.5f, 1.5f, 1.5f); bossBar.R().pivot = new Vector2(0, .5f); bossS = Ui.Text(bossBox, "", 26, Ui.Cream, TextAnchor.UpperCenter, false, false, true).At(.5f, 1, 0, -64, 900, 28); for (int i = 0; i < 4; i++) pylons[i] = Ui.Glyph(bossBox, "core", Ui.Teal).At(.5f, 1, (i-1.5f)*42, -94, 30, 30, .5f, 1); bossBox.gameObject.SetActive(false); target = Ui.Box(play, "enemy").At(0, 0, 0, 0, 150, 40, .5f, 0); enemyName = Ui.Text(target, "", 21, Ui.Cream, TextAnchor.LowerCenter, false, true, true).At(.5f, 0, 0, 12, 200, 24); enemyBar = Meter(target, 0, 0, 130, 8, Ui.Coral, .5f, 0); target.gameObject.SetActive(false);
            goal = Ui.Glyph(play, "goal", Ui.Amber).At(0, 0, 0, 0, 36, 36, .5f, .5f); goalBack = Glass(goal.transform); goalT = Ui.Text(goal.transform, "", 22, Ui.Cream, TextAnchor.UpperCenter, false, true, true).At(.5f, 0, 0, -4, 120, 24, .5f, 1);
            // flight and vehicle
            flight = Ui.Box(play, "flight").At(.5f, .5f, 330, -30, 200, 110, 0, .5f); flightBack = Glass(flight); speed = Ui.Text(flight, "", 44, Ui.Cream, TextAnchor.LowerLeft, true, true, true).At(0, .5f, 0, 0, 200, 50, 0, 0); alt = Ui.Text(flight, "", 24, Ui.Cream, TextAnchor.UpperLeft, false, true, true).At(0, .5f, 0, 0, 200, 60, 0, 1); vehT = Ui.Text(play, "", 84, Ui.Cream, TextAnchor.LowerRight, true, true, true).At(1, 0, -58, 78, 400, 90); vehBoost = Meter(play, -58, 58, 320, 12, Ui.Teal, 1, 0); vehArmor = Meter(play, -58, 38, 320, 8, Ui.Cream, 1, 0);
            // text
            prompt = Ui.Panel(play, Ui.Ink).At(.5f, .5f, 0, -190, 460, 54).R(); promptLine = new KeyLine(prompt, 27, Ui.Cream); hints = new Hints(play); statusBack = Glass(play); var notes = Ui.Box(top.transform, "notes").Fill(); noteBack = Glass(notes); note = Ui.Text(notes, "", 27, Ui.Amber, TextAnchor.MiddleCenter, false, true, true).At(.5f, .5f, 0, -140, 1400, 40); subBack = Glass(play); banGlass = Glass(play); banBack = Ui.Img(play, Ui.Soft, new Color(.02f, .03f, .045f, 0)).At(.5f, .5f, 0, 214, 1700, 330, .5f, .5f); who = Ui.Text(play, "", 26, Ui.Amber, TextAnchor.LowerCenter, true, true, true).At(.5f, 0, 0, 262, 1200, 32); sub = Ui.Text(play, "", 31, Ui.Cream, TextAnchor.UpperCenter, false, false, true).Wrap().At(.5f, 0, 0, 258, 1060, 72, .5f, 1); big = Ui.Text(play, "", 170, Ui.Cream, TextAnchor.MiddleCenter, true, true, true).At(.5f, .5f, 0, 80, 1000, 220); bannerA = Ui.Text(play, "", 84, Ui.Cream, TextAnchor.LowerCenter, true, true, true).At(.5f, .5f, 0, 196, 1700, 100, .5f, 0); bannerB = Ui.Text(play, "", 34, Ui.Amber, TextAnchor.UpperCenter, false, true, true).At(.5f, .5f, 0, 186, 1700, 44, .5f, 1);
            pad = TouchPad.Make(transform); screens = Ui.Box(top.transform, "screens").Fill(); menu = screens.gameObject.AddComponent<Screens>(); note.transform.parent.SetAsLastSibling(); arcade = Ui.Box(top.transform, "arcade").gameObject.AddComponent<RawImage>(); arcade.At(.5f, .5f, 0, 0, 912, 816); arcade.gameObject.SetActive(false); black = Ui.Flat(top.transform, new Color(.02f, .03f, .045f, 0)).Fill(); black.raycastTarget = false;
            loading = Ui.Flat(top.transform, new Color(.035f, .05f, .07f, 1)).Fill().R(); Ui.Text(loading, "PROJECT NEXUS", 104, Ui.Cream, TextAnchor.LowerLeft, true, true).At(0, 0, 120, 236, 1400, 120); Ui.Text(loading, "Ascension", 48, Ui.Amber, TextAnchor.LowerLeft, true).At(0, 0, 126, 184, 900, 56); loadBar = Meter(loading, 126, 140, 900, 6, Ui.Amber); load = Ui.Text(loading, "Loading Meridian", 26, Ui.Muted, TextAnchor.LowerLeft).At(0, 0, 126, 96, 900, 32); loading.gameObject.SetActive(false); note.text = ""; CanvasGroup G(Component c) { var g = c.gameObject.AddComponent<CanvasGroup>(); g.blocksRaycasts = false; return g; } calm = new[] { G(vitals), G(skillBox), G(gunBox), G(corners) }; creditsG = G(credits); Arrange(); hit.raycastTarget = false; play.gameObject.SetActive(false);
        }
        readonly List<(Graphic g, float a)> ticks = new List<(Graphic, float)>();
        static Image Radial(Transform p, float s, Color c) { var i = Ui.Img(p, Ui.Arc, c).At(.5f, .5f, 0, 0, s, s); i.type = Image.Type.Filled; i.fillMethod = Image.FillMethod.Radial360; i.fillOrigin = 2; i.fillAmount = 0; return i; }

        // ---- calls from the game
        public static void Loading(bool on) { if (I) I.loading.gameObject.SetActive(on); }
        public static void Note(string s) { if (I) { I.note.text = KeyCaps.In(Loc.Line(s)); I.noteT = Mathf.Clamp(1.4f+(s ?? "").Length*.045f, 2.6f, 6); } } /// <summary>Help with the controls, parts separated by "  ·  ", actions as [jump]. Empty ends it. See Hints.</summary>
        public static void Help(string s) { if (I) I.hints.Set(s); } public static void Say(string name, string text, float t) { if (!I || !Settings.Subtitles) return; I.who.text = Loc.T(name); I.sub.text = KeyCaps.In(Loc.Line(text)); I.subT = t; } public static void Objective(string t, string h) { if (!I) return; I.goalA = t; I.goalB = h; I.objT.text = Loc.Line(t) ?? ""; I.objH.text = KeyCaps.In(Loc.Line(h)) ?? ""; I.objective.gameObject.SetActive(!string.IsNullOrEmpty(t)); if (t != null) I.objPop = 1; } float objPop;
        public static void Banner(string a, string b) { if (!I) return; I.bannerA.text = Loc.Line(a); I.bannerB.text = KeyCaps.In(Loc.Line(b)); I.bannerT = 3.6f; } public static void Big(string s) { if (I) { I.big.text = Loc.Line(s); I.bigT = 1; } } public static void Hitmark(bool crit, bool kill) { if (!I) return; var b = Impact.Fresh ? Impact.Last : kill ? Blow.Kill : crit ? Blow.Critical : Blow.Light; I.hitT = Impacts.Of(b).Mark; I.hit.color = DamageNumbers.Tone(b); } public static void Kill(string n) { if (I && Story.Shown(Story.Part.Money)) Loot(Loc.F("{0} defeated", Loc.T(n)), Ui.Muted); }
        /// <summary>A new level never covers a fight: then it is one line at the side.</summary>
        public static void Level(int level)
        {
            if (!I || Story.Calm) return;
            bool busy = Story.I && Story.I.Running || Harren.Tense;
            foreach (var f in Foe.All) busy |= f && f.Awake && f.Alive;
            int points = Game.Profile.Data.points;
            if (busy) Loot(points > 1 ? Loc.F("Level {0}: {1} skill points to spend", level, points) : Loc.F("Level {0}: +1 skill point", level), Ui.Amber, true);
            else Banner(Loc.F("LEVEL {0}", level), Loc.F("+{0} skill point  ·  +{1} credits", 1, Loc.N(100)));
        }
        /// <summary>Credits picked up one after the other are one line with the sum.</summary>
        public static void Gain(int credits)
        {
            if (!I || Story.Calm) return;
            var d = I.drops.Find(x => x.Key == "credits" && x.T > .4f);
            if (d == null) { Loot(Loc.F("+{0} credits", Loc.N(credits)), new Color(1, .8f, .4f)); if (I.drops.Count == 0) return; d = I.drops[I.drops.Count-1]; d.Key = "credits"; d.N = credits; return; }
            d.N += credits;
            d.T = 3.2f;
            d.Line.text = Loc.F("+{0} credits", Loc.N(d.N));
        }
        public static void Damaged(Vector3 dir) { if (!I) return; var i = Ui.Glyph(I.dmgRoot, "arrow", Ui.Coral).At(.5f, .5f, 0, 0, 70, 46); I.hurts.Add((i, 1, -dir)); }
        public static void Number(Vector3 p, float v, bool crit) => DamageNumbers.Add(null, p, v, crit ? Blow.Critical : Blow.Light); public static void Number(ITarget on, Vector3 p, float v, Blow blow) => DamageNumbers.Add(on, p, v, blow);
        public static void Loot(string s, Color c, bool strong = false) { if (!I || !strong && Story.Calm) return; var same = I.drops.Find(x => x.Key == s && x.T > .4f); if (same != null) { same.N++; same.T = strong ? 5 : 3.2f; same.Line.text = $"{Loc.Line(s)}  ×{same.N}"; return; } if (I.drops.Count > (TouchPad.On ? 3 : 7)) { Destroy(I.drops[0].R.gameObject); I.drops.RemoveAt(0); } var b = Ui.Panel(I.feed, strong ? new Color(c.r*.25f, c.g*.25f, c.b*.25f, .9f) : new Color(.045f, .065f, .09f, .62f)).At(1, 1, 60, 0, 400, strong ? 48 : 36); Ui.Flat(b.transform, c).At(1, .5f, 0, 0, 4, strong ? 40 : 28); var line = Ui.Text(b.transform, Loc.Line(s), strong ? 28 : 24, strong ? c : Ui.Cream, TextAnchor.MiddleRight, false, true).Fill(8, 0, 16, 0); if (TouchPad.On) FromLeft(b.R()); I.drops.Add(new Drop { R = b.R(), T = strong ? 5 : 3.2f, Key = s, N = 1, Line = line }); }
        /// <summary>The screen is black or on its way.</summary>
        public static bool Dark => I && I.black && I.black.color.a > .01f;
        public static void Boss(bool on) { if (I) { I.bossBox.gameObject.SetActive(on); I.bossShown = 1; } } public static void Fade(Action act) { if (!I) { act(); return; } I.onFade = act; I.fadeDir = 1; } public static void Open(string screen, string arg) { if (I) I.menu.Show(screen, arg); } public static void Close() { if (I) I.menu.Hide(); } public static void Summary(string t, (string, string)[] rows, string text) { if (I) I.menu.Summary(Loc.Line(t), rows, text); } public static void Arcade(bool on) { if (!I) return; I.arcade.texture = Nexus.Arcade.I.Screen; I.arcade.gameObject.SetActive(on && Controls.Touch); I.arc = on; } bool arc;

        void Update()
        {
            float dt = Time.unscaledDeltaTime; if (loading.gameObject.activeSelf) { Set(loadBar, World.Progress); load.text = Loc.F("Loading Meridian  {0}%", Mathf.RoundToInt(World.Progress*100)); } if (fadeDir != 0) { fade = Mathf.Clamp01(fade+fadeDir*dt*3.2f); if (fadeDir > 0 && fade >= 1) { fadeDir = -1; var a = onFade; onFade = null; try { a?.Invoke(); } catch (Exception e) { Debug.LogException(e); } } else if (fadeDir < 0 && fade <= 0) fadeDir = 0; black.color = new Color(.02f, .03f, .045f, fade); }
            var h = Game.Hero; bool on = Game.State == Mode.Play && h && !Showroom.Inside && !menu.Open; if (play.gameObject.activeSelf != on) play.gameObject.SetActive(on); TouchPad.Allow(on); if (Game.State == Mode.Play && !Showroom.Inside) Keys(); Notes(dt, on); if (!on) return; Handy(); bool cine = Cam.Directing || arc; bool touchy = TouchPad.On;
            float show = cine ? 0 : 1; foreach (var r in new[] { vitals, skillBox, compass, objective, feed, cross }) { bool want = show > 0; if (r == cross && (h.Riding && !(Vehicle.Now is Tank || Vehicle.Now is Mech) || h.Dead)) want = false; if (r == skillBox && (h.Riding || !h.Armored || VoxelZone.Inside || touchy)) want = false; if (r == objective && objT.text == "" || r == vitals && !Story.Shown(Story.Part.Life) || r == cross && !Story.Shown(Story.Part.Gun) || r == compass && !Story.Shown(Story.Part.Ways) || r == skillBox && Story.Powers == 0) want = false; if (r.gameObject.activeSelf != want) r.gameObject.SetActive(want); } if (needle.enabled != compass.gameObject.activeSelf) needle.enabled = !needle.enabled; credits.gameObject.SetActive(!cine && Story.Shown(Story.Part.Money)); Rest(h, dt); corners.gameObject.SetActive(!cine && !touchy && Story.Shown(Story.Part.Life)); gunBox.gameObject.SetActive(!cine && !h.Riding && (!touchy || VoxelZone.Inside) && Story.Shown(Story.Part.Gun));
            Vitals(h, dt); Weapon(h, dt); Compass(h); Goal(h, cine); Enemy(h, cine); Texts(h, dt, cine);
        }
        void Keys()
        {
            if (Controls.Raw("pause") && !arc) { if (menu.Open) menu.Back(); else if (Cam.Directing) Cam.Skip(); else menu.Show("pause", null); return; } if (Cam.Directing) { if (Controls.Raw("jump")) Cam.Skip(); return; } if (menu.Open || arc) return; if (Controls.Raw("inventory")) menu.Show("inventory", null); else if (Controls.Raw("map")) menu.Show("map", null);
        }
        void Vitals(Hero h, float dt)
        {
            var p = Game.Profile; float k = h.Health/h.MaxHealth; hpShown = Mathf.MoveTowards(hpShown, k, dt*(hpShown > k ? .35f : 3)); Set(hp, k); Set(hpLag, hpShown); hp.color = k < .3f ? Color.Lerp(Ui.Coral, Ui.Cream, .5f+.5f*Mathf.Sin(Time.unscaledTime*9)) : Ui.Cream; Set(sh, h.MaxShield > 0 ? h.Shield/h.MaxShield : 0); Set(en, h.Energy/h.MaxEnergy); hpT.text = Mathf.CeilToInt(h.Health).ToString(); level.text = p.Level.ToString(); xp.fillAmount = p.LevelProgress; formT.text = h.Shaped ? h.Guise.Line : h.Form == Form.Civilian ? "Juno Varr" : h.Form == Form.Suit ? Catalog.Get(p.Worn(Slot.Armor))?.Name : h.Form == Form.Overdrive ? Loc.F("Overdrive  {0}", Mathf.RoundToInt(h.FormTime)) : Loc.F("Ascended  {0}", Mathf.RoundToInt(h.FormTime)); if (shownCredits != p.Credits) creditsT = 6; shownCredits = shownCredits == 0 ? p.Credits : (int)Mathf.MoveTowards(shownCredits, p.Credits, Mathf.Max(1, Mathf.Abs(p.Credits-shownCredits)*dt*6)); credits.text = Loc.N(shownCredits);
            if (skillBox.gameObject.activeSelf) { for (int i = 0; i < 5; i++) { var slot = skills[i].Key.transform.parent.gameObject; bool on = i < Story.Powers && (i > 3 || h.SlotAt(i) != null); if (slot.activeSelf != on) slot.SetActive(on); } for (int i = 0; i < 4; i++) { var s = h.SlotAt(i); var u = skills[i]; if (s == null) continue; float full = s.Wait*h.Cooldown; u.Fill.fillAmount = Game.Dev ? 0 : s.Left/full; u.Time.text = s.Left > .5f ? Mathf.CeilToInt(s.Left).ToString() : ""; bool ok = h.Energy >= s.Cost; u.Icon.color = ok ? Ui.Cream : new Color(.6f, .6f, .6f, .5f); u.Ring.color = s.Left <= 0 && ok ? new Color(.36f, .94f, .82f, .75f) : new Color(1, .92f, .78f, .22f); } ult.fillAmount = h.Ult; ultGlow.color = new Color(1, .69f, .29f, h.Ult >= 1 ? .45f+.25f*Mathf.Sin(Time.unscaledTime*5) : 0); if (Time.unscaledTime >= keysAt) { keysAt = Time.unscaledTime+.3f; for (int i = 0; i < 5; i++) skills[i].Key.text = KeyCaps.Short(i < 4 ? h.Powers.Skills[i].Key : "ultimate"); } }
            for (int i = 0; i < 4; i++) if (h.SlotAt(i) is Powers.Skill s) skills[i].Icon.sprite = Ui.Icon(s.Icon);   // slots can be reassigned
        }
        void Weapon(Hero h, float dt)
        {
            var g = h.Guns; bool veh = h.Riding && Vehicle.Now; vehT.gameObject.SetActive(veh); vehBoost.transform.parent.gameObject.SetActive(veh); vehArmor.transform.parent.gameObject.SetActive(veh); if (veh) { var v = Vehicle.Now; vehT.text = $"{v.Kmh:0} <size=30>km/h</size>"; Set(vehArmor, v.Armor/v.MaxArmor); Set(vehBoost, v is Car c ? c.Boost : v is Tank t ? t.Reload : v is Mech m ? m.Missiles : 1); }
            if (VoxelZone.Inside) { var b = VoxelZone.Palette[VoxelZone.I.Block]; string cost = VoxelWorld.Cost(b); ammo.text = Game.Profile.Count(cost).ToString(); ammoMax.text = ""; gunName.text = Loc.F("{0}  ·  uses {1}", Loc.T(b.ToString()), Loc.T(Catalog.Get(cost).Name)); reload.fillAmount = VoxelZone.I.Progress; }
            else if (h.Shaped) { ammo.text = ammoMax.text = gunName.text = ""; reload.fillAmount = 0; } else if (g.Def != null) { ammo.text = g.Drawn || !h.Blade.Out ? g.Ammo.ToString() : ""; ammoMax.text = ammo.text == "" ? "" : "/ "+g.Def.Mag; ammo.color = g.Ammo == 0 ? Ui.Coral : Ui.Cream; gunName.text = h.Blade.Out && !g.Drawn ? Catalog.Get(Game.Profile.Worn(Slot.Melee))?.Name : g.Name; reload.fillAmount = g.ReloadProgress; } chargeRing.fillAmount = g.ChargeLevel;
            float sp = 9+g.Spread*(h.Aiming ? 9 : 7); gap = Kit.Damp(gap, sp, 18, dt); bool hostile = g.Target != null; var col = hostile ? Ui.Coral : new Color(1, .97f, .9f, .92f); for (int i = 0; i < 4; i++) { lines[i].R().anchoredPosition = i == 0 ? Vector2.left*(gap+6) : i == 1 ? Vector2.right*(gap+6) : i == 2 ? Vector2.up*(gap+6) : Vector2.down*(gap+6); lines[i].color = col; lines[i].enabled = g.Drawn || h.Riding || h.Shaped; } hitT -= dt; hit.enabled = hitT > 0; hit.transform.localScale = Vector3.one*(.8f+hitT*2.4f);
            bool lockOn = h.Lock != null && h.Lock.Alive && Cam.OnScreen(h.Lock.Center, out var lv); lockRing.enabled = lockOn; if (lockOn) { Cam.OnScreen(h.Lock.Center, out lv); Put(lockRing.R(), lv); lockRing.transform.Rotate(0, 0, 60*dt); }
            flight.gameObject.SetActive(h.Flying && !Cam.Directing); if (h.Flying) { speed.text = $"{h.Velocity.magnitude*3.6f:0}"; float y = h.transform.position.y; float gr = Kit.Ground(h.transform.position, out var gh, 0, 400) ? gh.distance : y; alt.text = $"km/h\n{gr:0} m"; }
        }
        void Put(RectTransform r, Vector2 view) { r.anchorMin = r.anchorMax = view; r.anchoredPosition = Vector2.zero; }
        void Compass(Hero h)
        {
            if (!compass.gameObject.activeSelf) return; float yaw = Cam.View.transform.eulerAngles.y; const float W = 4.4f; foreach (var (g, a) in ticks) { float d = Mathf.DeltaAngle(yaw, a); bool on = Mathf.Abs(d) < 84; if (g.enabled != on) g.enabled = on; if (on) { var r = g.R(); r.anchoredPosition = new Vector2(d*W, r.anchoredPosition.y); var c = g.color; c.a = Mathf.Clamp01((84-Mathf.Abs(d))/26)*.9f; g.color = c; } }
            bool busy = Story.I && Story.I.Running; foreach (var m in Mark.All) { bool on = !busy && !VoxelZone.Inside && (m.Show == null || m.Show()) && (m.At-h.transform.position).magnitude < 420; if (!marks.TryGetValue(m, out var u)) { if (!on) continue; var i = Ui.Glyph(compass, m.Icon, m.C).At(.5f, 1, 0, -28, 24, 24); u = (i, null); marks[m] = u; } if (!on) { u.i.enabled = false; continue; } Vector3 to = m.At-h.transform.position; float d = Mathf.DeltaAngle(yaw, Mathf.Atan2(to.x, to.z)*Mathf.Rad2Deg); u.i.enabled = Mathf.Abs(d) < 80; u.i.R().anchoredPosition = new Vector2(d*W, -28); float s = Mathf.Lerp(1.1f, .65f, to.magnitude/420); u.i.transform.localScale = Vector3.one*s; }
            string p = World.Place(h.transform.position); if (p != lastPlace && !Harren.Tense) { lastPlace = p; placeT = Story.Calm ? 0 : 4; place.text = Loc.T(p); } 
        }
        void Goal(Hero h, bool cine) { var g = Story.I ? Story.I.Goal : null; bool on = g.HasValue && !cine; goal.gameObject.SetActive(on); if (!on) return; Vector3 v = Cam.View.WorldToViewportPoint(g.Value); if (v.z < 0) { v.x = 1-v.x; v.y = 0; if (v.x > .1f && v.x < .9f) v.x = v.x > .5f ? .96f : .04f; } var (lo, hi) = Between(); v.x = Mathf.Clamp(v.x, lo, hi); v.y = Mathf.Clamp(v.y, v.x < .2f ? .31f : .24f, .84f); Put(goal.R(), v); goalT.text = $"{(g.Value-h.transform.position).magnitude:0} m"; }
        void Enemy(Hero h, bool cine)
        {
            if (h.Guns.Target is Foe f && f.Alive) { enemy = f; enemyT = 2.2f; } enemyT -= Time.unscaledDeltaTime; bool on = enemy && enemy.Alive && enemyT > 0 && !cine && Cam.OnScreen(enemy.Center+Vector3.up*(enemy.Height*.6f+.3f), out _); target.gameObject.SetActive(on); if (on) { Cam.OnScreen(enemy.Center+Vector3.up*(enemy.Height*.6f+.3f), out var v); Put(target, v); enemyName.text = Loc.T(enemy.Name); Set(enemyBar, enemy.Ratio); }
            var b = Mawgrid.Now; if (bossBox.gameObject.activeSelf) { if (b && !cine) { bossT.text = b.Title; bossS.text = b.Sub; float k = b.Health/b.Max; bossShown = Mathf.MoveTowards(bossShown, k, Time.unscaledDeltaTime*.12f); Set(bossBar, k); Set(bossLag, bossShown); for (int i = 0; i < 4; i++) { bool a = b.Phase <= 1 && i < b.Nodes.Count; pylons[i].enabled = a; if (a) pylons[i].color = b.Nodes[i].Health > 0 ? Color.Lerp(Ui.Coral, Ui.Teal, b.Nodes[i].Ratio) : new Color(1, 1, 1, .15f); } } bossBox.localScale = b && !cine ? Vector3.one : Vector3.zero; }
            var pm = Postmaster.Now; if (pm && !b && bossBox.gameObject.activeSelf) { bossT.text = pm.Title; bossS.text = pm.Sub; float k = pm.Ratio; bossShown = Mathf.MoveTowards(bossShown, k, Time.unscaledDeltaTime*.12f); Set(bossBar, k); Set(bossLag, bossShown); foreach (var y in pylons) y.enabled = false; bossBox.localScale = cine ? Vector3.zero : Vector3.one; }
            var toll = BridgeToll.Now; if (toll && !b && !pm && bossBox.gameObject.activeSelf) { bossT.text = toll.Title; bossS.text = toll.Sub; float k = toll.Ratio; bossShown = Mathf.MoveTowards(bossShown, k, Time.unscaledDeltaTime*.12f); Set(bossBar, k); Set(bossLag, bossShown); foreach (var y in pylons) y.enabled = false; bossBox.localScale = cine ? Vector3.zero : Vector3.one; }
            for (int i = hurts.Count-1; i >= 0; i--) { var u = hurts[i]; u.t -= Time.unscaledDeltaTime*1.3f; if (u.t <= 0) { Destroy(u.i.gameObject); hurts.RemoveAt(i); continue; } float a = Vector3.SignedAngle(Kit.Flat(Cam.Forward), Kit.Flat(u.dir), Vector3.up)*Mathf.Deg2Rad; u.i.R().anchoredPosition = new Vector2(Mathf.Sin(a), Mathf.Cos(a))*230; u.i.transform.localRotation = Quaternion.Euler(0, 0, -a*Mathf.Rad2Deg); u.i.color = new Color(1, .42f, .28f, u.t); hurts[i] = u; }
        }
        Image objBack, noteBack, statusBack, gunBack, placeBack, goalBack, flightBack;
        float keysAt;                                                                       // asking for the name of a key makes a new string, three times a second is enough
        public static Image Glass(Transform p) { var i = Ui.Panel(p, new Color(.03f, .045f, .065f, 0)); i.R().anchorMin = i.R().anchorMax = i.R().pivot = Vector2.one*.5f; return i; }
        /// <summary>Dark glass exactly behind the letters of one or two texts.</summary>
        public static void Behind(Image back, float alpha, Text a, Text b, float wide = 32, float high = 18, float dark = .7f)
        {
#if !NEXUS_SIM   // no letters there
            Rect r = ((Label)a).Drawn, s = b ? ((Label)b).Drawn : default;
            bool one = a.text != "" && r.width > 0, two = b && b.text != "" && s.width > 0;
            Alpha(back, one || two ? Mathf.Clamp01(alpha)*dark : 0);
            if (!one && !two) return;
            r.position += (Vector2)a.rectTransform.localPosition;
            if (two)
            {
                s.position += (Vector2)b.rectTransform.localPosition;
                r = one ? Rect.MinMaxRect(Mathf.Min(r.xMin, s.xMin), Mathf.Min(r.yMin, s.yMin), Mathf.Max(r.xMax, s.xMax), Mathf.Max(r.yMax, s.yMax)) : s;
            }
            Vector2 size = new Vector2(Mathf.Ceil(r.width)+wide, Mathf.Ceil(r.height)+high);
            if (back.rectTransform.sizeDelta != size) back.rectTransform.sizeDelta = size;
            back.rectTransform.localPosition = r.center;
#endif
        }
        const string Ways = "N NE E SE S SW W NW"; string spoken, goalA, goalB;
        /// <summary>Texts and boxes that stay on the screen, again when the language or the text size changes.</summary>
        void Arrange()
        {
            spoken = Loc.Language; var ways = Loc.T(Ways).Split(' '); for (int i = 0; i < 8; i++) ((Text)ticks[i*3].g).text = ways[i]; if (goalA != null) { objT.text = Loc.Line(goalA) ?? ""; objH.text = KeyCaps.In(Loc.Line(goalB)) ?? ""; } lastPlace = "";
            float k = letters = Access.TextScale; objT.At(0, 1, 18, 0, 620, 40*k); objH.Wrap().At(0, 1, 18, -40*k, 620, 66*k); who.At(.5f, 0, 0, 262+48*(k-1)*2, 1200, 32*k); sub.At(.5f, 0, 0, 258+48*(k-1)*2, 1160, 76*k, .5f, 1); Moved(objT, objH, who, sub);
        }
        /// <summary>Displays step back when nothing happens: the hero is well, nobody hunts and no weapon is used. They return with the first shot, hit or key.</summary>
        void Rest(Hero h, float dt)
        {
            if (letters != Access.TextScale || spoken != Loc.Language) Arrange(); bool act = !Access.Quiet || h.Health < h.MaxHealth-1 || h.Energy < h.MaxEnergy*.55f || h.Form == Form.Overdrive || h.Form == Form.Ascended || h.Aiming || h.Guns.Reloading || bossBox.gameObject.activeSelf || VoxelZone.Inside || FreePlay.Now == FreePlay.Kind.Training; if (!act) foreach (var n in busy) if (Controls.Held(n) || Controls.Down(n)) { act = true; break; } if (!act) foreach (var f in Foe.All) if (f && f.Awake && f.Alive) { act = true; break; }
            awake = act ? 7 : awake-dt; calmA = Mathf.MoveTowards(calmA, awake > 0 ? 1 : 0, dt*(awake > 0 ? 7 : .9f)); calm[0].alpha = Mathf.Lerp(.85f, 1, calmA); Alpha(formT, calmA); for (int i = 1; i < calm.Length; i++) calm[i].alpha = calmA; creditsT -= dt; creditsG.alpha = Access.Quiet ? Mathf.MoveTowards(creditsG.alpha, creditsT > 0 ? 1 : 0, dt*2) : 1;
        }
        static readonly string[] busy = { "fire", "melee", "block", "skill1", "skill2", "skill3", "skill4", "ultimate", "grenade", "reload", "swap", "form", "heal", "suit", "overdrive", "ascend" };
        static void Alpha(Graphic g, float a) { var c = g.color; c.a = Mathf.Clamp01(a); g.color = c; }
        /// <summary>Short notes lie above everything, also above a menu: there they answer a click, at the top where no screen has anything.</summary>
        void Notes(float dt, bool playing)
        {
            if (noteT <= -1) return;
            float top = playing ? noteTop : 0; if (playing != noteLow || top != noteWas) { noteLow = playing; noteWas = top; note.At(.5f, playing && top == 0 ? .5f : 1, 0, playing ? top == 0 ? -140 : top : -6, 1400, 40); }
            noteT -= dt;
            Alpha(note, noteT*2);
            Behind(noteBack, noteT*2, note, null, 32, 18, playing ? .7f : .95f);
        }
        bool noteLow = true; float noteWas;
        void Texts(Hero h, float dt, bool cine)
        {
            var u = Use.Now; bool p = u != null && !cine && !TouchPad.On; prompt.gameObject.SetActive(p); if (p) { if (promptLine.Set("[use] "+Loc.Line(u.Label()))) { prompt.sizeDelta = new Vector2(Mathf.Max(200, promptLine.Width+28), Mathf.Round(54*Access.TextScale)); promptLine.R.At(0, .5f, 10, 0, promptLine.R.sizeDelta.x, promptLine.R.sizeDelta.y); } } Behind(statusBack, .8f, status, null); Behind(objBack, .8f, objT, objH); subT -= dt; Alpha(sub, subT*3); Behind(subBack, subT*3, who, sub); Behind(gunBack, 1, ammo, gunName); Behind(goalBack, 1, goalT, null, 14, 8); Behind(flightBack, 1, speed, alt, 24, 14); for (int i = 0; i < skills.Count; i++) Behind(skills[i].KeyBack, 1, skills[i].Key, null, 16, 8); Alpha(who, subT*3); bigT -= dt; Alpha(big, bigT*2.4f); big.transform.localScale = Vector3.one*(1+Mathf.Max(0, bigT-.7f)*1.6f); bannerT -= dt; float ba = Mathf.Min(bannerT*2, (3.6f-bannerT)*5); Alpha(bannerA, ba); Alpha(bannerB, ba); Alpha(banBack, Mathf.Clamp01(ba)*.6f); Behind(banGlass, Mathf.Clamp01(ba)*.8f, bannerB, null, 30, 14); placeT -= dt; Alpha(place, cine ? 0 : Mathf.Min(placeT, (4-placeT)*2)*.9f); Below(); Behind(placeBack, place.color.a, place, null); hints.Tick(dt, subT <= 0 && bannerT <= 0, cine || TouchPad.On && subT > 0, TouchPad.On ? null : arc ? Loc.T("[move] move  ·  [use] leave") : Cam.Directing ? Loc.T("[jump] skip") : null); status.text = cine ? "" : Game.Status != null ? Game.Status() : ""; status.R().anchoredPosition = new Vector2(0, bossBox.gameObject.activeSelf ? -190 : -98);
            objPop = Mathf.MoveTowards(objPop, 0, dt*1.6f); objective.anchoredPosition = new Vector2(objX-Kit.Ease(objPop)*140, objY); float y = 0; for (int i = drops.Count-1; i >= 0; i--) { var d = drops[i]; d.T -= dt; if (d.T <= 0) { Destroy(d.R.gameObject); drops.RemoveAt(i); continue; } var pos = d.R.anchoredPosition; d.R.anchoredPosition = new Vector2(Mathf.Lerp(pos.x, d.T < .3f ? 440 : 0, 1-Mathf.Exp(-12*dt)), Mathf.Lerp(pos.y, -y, 1-Mathf.Exp(-14*dt))); y += d.R.sizeDelta.y+6; }
        }
    }
}
