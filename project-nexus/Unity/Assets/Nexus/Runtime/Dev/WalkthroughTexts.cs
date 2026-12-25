using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Text.RegularExpressions;
using UnityEngine;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>
    /// Part "texts": opens every screen, tab and box in every language and measures the letters that were drawn. It fails when a text is cut off, leaves
    /// the screen or its button, lies on another text, is too small to read, has no translation or shows a raw key. -nexus-lang de walks one language only,
    /// -nexus-textsize 0..2 sets the text size, -nexus-size 2560x1080 the window, -nexus-texts menus|items|hud|talk|person|atelier takes one piece. Pictures of the other parts are measured the same way, there the findings are only noted (-nexus-strict: they fail).
    /// </summary>
    public sealed partial class Walkthrough
    {
        /// <summary>The state of this picture is measured already.</summary>
        bool textsDone = false;
#if NEXUS_SIM
        IEnumerator Texts() { yield break; }
        void Notice(string where) { }
        IEnumerator Legible(string where, bool picture = true) { yield break; }
#else
        /// <summary>Smallest letters on a screen with 1080 lines, in pixels.</summary>
        const float Smallest = 18;
        static readonly Regex rawKey = new Regex(@"\{\d|\[[a-z]+\d?\]|(?<![A-Za-z])[a-z]+_[a-z_0-9]+");
        readonly Dictionary<string, HashSet<string>> translated = new Dictionary<string, HashSet<string>>();
        readonly Dictionary<string, int> fading = new Dictionary<string, int>();
        int textCount; float tiniest = 999; string tiniestText = "";

        sealed class Seen_ { public Label L; public Rect R; public Transform Canvas; }

        static Rect AreaOf(RectTransform t, Rect local)
        {
            Vector3 a = t.TransformPoint(local.min), b = t.TransformPoint(local.max);
            return Rect.MinMaxRect(Mathf.Min(a.x, b.x), Mathf.Min(a.y, b.y), Mathf.Max(a.x, b.x), Mathf.Max(a.y, b.y));
        }
        static bool Within(Rect a, Rect b, float slack) => a.xMin >= b.xMin-slack && a.xMax <= b.xMax+slack && a.yMin >= b.yMin-slack && a.yMax <= b.yMax+slack;
        static bool Cross(Rect a, Rect b, float slack) => Mathf.Min(a.xMax, b.xMax)-Mathf.Max(a.xMin, b.xMin) > slack && Mathf.Min(a.yMax, b.yMax)-Mathf.Max(a.yMin, b.yMin) > slack;
        static string Short_(string s) { s = Regex.Replace(s, "<[^>]*>", "").Replace('\n', ' '); return s.Length > 60 ? s.Substring(0, 57)+"..." : s; }

        /// <summary>Contrast of light letters with the picture around them, as the web guidelines count it. 3 is their limit for large letters.</summary>
        const float LeastContrast = 3;
        float weakest = 99; string weakestText = "";
        static float Light01(Color c) { float F(float v) => v <= .03928f ? v/12.92f : Mathf.Pow((v+.055f)/1.055f, 2.4f); return .2126f*F(c.r)+.7152f*F(c.g)+.0722f*F(c.b); }
        static float Contrast(Texture2D p, Rect at, Color letters)
        {
            var l = new List<float>();
            int x0 = Mathf.Clamp((int)at.xMin-2, 0, p.width-1), x1 = Mathf.Clamp((int)at.xMax+2, 0, p.width-1), y0 = Mathf.Clamp((int)at.yMin-1, 0, p.height-1), y1 = Mathf.Clamp((int)at.yMax+1, 0, p.height-1);
            int step = Mathf.Max(1, (int)Mathf.Sqrt((x1-x0)*(y1-y0)/3000f));
            for (int y = y0; y <= y1; y += step) for (int x = x0; x <= x1; x += step) l.Add(Light01(p.GetPixel(x, y)));
            if (l.Count < 20) return 99;
            l.Sort();
            // a third of the box at most is letters: the brighter end of what lies behind them, or the darker end for dark letters
            float own = Light01(letters);
            bool dark = own < .2f;
            float behind = l[(int)(l.Count*(dark ? .45f : .55f))];
            // muted letters are drawn half transparent
            own = dark ? own : Mathf.Lerp(behind, own, letters.a);
            // letters that are not in the picture (a black screen, something in front) cannot be read, whatever their colour says
            own = dark ? Mathf.Max(own, l[(int)(l.Count*.02f)]) : Mathf.Min(own, l[(int)(l.Count*.98f)]);
            return (Mathf.Max(own, behind)+.05f)/(Mathf.Min(own, behind)+.05f);
        }

        /// <summary>Everything that is wrong with the texts on the screen right now.</summary>
        List<string> TextFaults(Texture2D picture = null)
        {
            var faults = new List<string>();
            var shown = new List<Seen_>();
            var screen = new Rect(0, 0, Screen.width, Screen.height);
            float unit = Screen.height/1080f;
            var front = Hud.Question;
            foreach (var l in FindObjectsByType<Label>(FindObjectsSortMode.None))
            {
                if (!l.isActiveAndEnabled || string.IsNullOrWhiteSpace(l.text) || l.color.a*l.canvasRenderer.GetInheritedAlpha() < .15f || l.Drawn.width <= 0) continue;
                if (l.transform.parent.name == "numbers") continue;                         // damage numbers fly and fade in less than a second
                if (front && !l.transform.IsChildOf(front)) continue;                       // behind a question
                var canvas = l.canvas;
                if (!canvas || canvas.renderMode != RenderMode.ScreenSpaceOverlay || l.transform.lossyScale.x < .01f) continue;
                var at = AreaOf(l.rectTransform, l.Drawn);
                string text = Short_(l.text);
                var mask = l.GetComponentInParent<RectMask2D>();
                if (mask)
                {
                    var view = AreaOf((RectTransform)mask.transform, ((RectTransform)mask.transform).rect);
                    if (at.yMin < view.yMin-1 || at.yMax > view.yMax+1 || at.xMax < view.xMin || at.xMin > view.xMax) continue;      // scrolled away
                    if (mask.name != "compass" && (at.xMin < view.xMin-2 || at.xMax > view.xMax+2)) faults.Add($"cut off at the side: {text}");
                    if (mask.name == "compass") continue;
                }
                if (l.Clipped) faults.Add($"too long for its box ({l.rectTransform.rect.width:0} x {l.rectTransform.rect.height:0}, letters {l.Shown} of {l.fontSize}): {text}");
                if (!Within(at, screen, 1)) faults.Add($"leaves the screen: {text}");
                float size = l.Shown*l.transform.lossyScale.y/unit;
                if (size < tiniest) { tiniest = size; tiniestText = text; }
                if (size < Smallest-.4f) faults.Add($"too small ({size:0.0}): {text}");
                var b = l.GetComponentInParent<Button>();
                if (b && !Within(at, AreaOf((RectTransform)b.transform, ((RectTransform)b.transform).rect), 4*unit)) faults.Add($"outside of its button: {text}");
                if (rawKey.IsMatch(l.text)) faults.Add($"raw key: {text}");
                if (picture && !(Showroom.Inside && l.fontSize < 22))
                {
                    var ink = l.color;
                    ink.a *= l.canvasRenderer.GetInheritedAlpha();
                    // Coming or going at this very moment: nobody reads it there. Which texts that were is in the report, one that is always faint shows up in every state.
                    bool passing = ink.a < .7f;
                    if (passing) { fading.TryGetValue(text, out int times); fading[text] = times+1; }
                    float c = passing ? 99 : Contrast(picture, at, ink);
                    if (c < weakest) { weakest = c; weakestText = text; }
                    if (c < LeastContrast) faults.Add($"weak contrast ({c:0.0}): {text}");
                }
                shown.Add(new Seen_ { L = l, R = at, Canvas = canvas.transform });
            }
            textCount += shown.Count;
            for (int i = 0; i < shown.Count; i++)
                for (int k = i+1; k < shown.Count; k++)
                    if (Cross(shown[i].R, shown[k].R, 4*unit)) faults.Add($"on top of each other: {Short_(shown[i].L.text)} | {Short_(shown[k].L.text)}");
            // buttons: on the screen and not under another one
            var buttons = new List<(Button b, Rect r)>();
            foreach (var b in FindObjectsByType<Button>(FindObjectsSortMode.None))
            {
                if (!b.isActiveAndEnabled || !b.IsInteractable() || b.navigation.mode == Navigation.Mode.None || front && !b.transform.IsChildOf(front) || b.GetComponentInParent<RectMask2D>()) continue;
                var t = (RectTransform)b.transform;
                var r = AreaOf(t, t.rect);
                string name = b.name+" "+(b.GetComponentInChildren<Text>() is Text x && x ? Short_(x.text) : "");
                if (!Within(r, screen, 1)) faults.Add($"button leaves the screen: {name}");
                foreach (var (o, q) in buttons) if (Cross(r, q, 4*unit) && !o.transform.IsChildOf(t) && !t.IsChildOf(o.transform)) faults.Add($"buttons on top of each other: {name} | {o.name}");
                buttons.Add((b, r));
            }
            if (Loc.Missing != null)
            {
                foreach (var m in Loc.Missing) if (Foreign(m)) faults.Add($"no translation: {Short_(m)}");
                Loc.Missing.Clear();
            }
            return faults.Distinct().ToList();
        }
        /// <summary>A text without an entry that is not a translated text itself, a number or a name out of a file.</summary>
        bool Foreign(string s)
        {
            if (!s.Any(char.IsLetter) || Showroom.Inside && s == s.ToLowerInvariant()) return false;
            if (!translated.TryGetValue(Loc.Language, out var values))
            {
                values = new HashSet<string>();
                foreach (var f in Resources.LoadAll<TextAsset>("Data/loc"))
                    if (f.name.StartsWith(Loc.Language+"_")) foreach (var r in JsonUtility.FromJson<LocTable>(f.text).rows) values.Add(Loc.Tidy(r.Text));
                translated[Loc.Language] = values;
            }
            if (values.Contains(s)) return false;
            // filled patterns such as "+150 Credits"
            foreach (var v in values)
            {
                if (v.IndexOf('{') < 0) continue;
                string p = "^"+Regex.Replace(Regex.Escape(v), @"\\\{\d+[^}]*}", ".+")+"$";
                if (Regex.IsMatch(s, p, RegexOptions.Singleline)) return false;
            }
            if (Loc.Languages.Any(l => l.Name == s)) return false;                        // languages are written in their own language
            return !(s.Length < 3 || Regex.IsMatch(s, @"^[\d\W]*(km/h|m|x|ms|XP|p|K)?[\d\W]*$"));
        }
        /// <summary>For every picture of every part: findings are written down. With -nexus-strict they fail the part.</summary>
        void Notice(string where)
        {
            var l = TextFaults();
            if (l.Count > 0 && Array.IndexOf(Environment.GetCommandLineArgs(), "-nexus-strict") >= 0) Check($"{where}: {l.Count} texts with a problem", false);
            foreach (var f in l) log.AppendLine($"  TEXT {where}: {f}");
        }

        int stateCount;
        /// <summary>Measure one state. The layout needs two frames.</summary>
        IEnumerator Legible(string where, bool picture = true)
        {
            // an attack of the city in the middle of it would add its own lines
            foreach (var foe in Foe.All.ToArray()) if (foe && Game.State == Mode.Play && FreePlay.Now == FreePlay.Kind.None) Destroy(foe.gameObject);
            yield return null;
            Canvas.ForceUpdateCanvases();
            for (float t = 0; Hud.Dark && t < 4; t += Time.unscaledDeltaTime) yield return null;
            // boxes that slide in come to rest first
            Vector3 was = Vector3.one*9e9f;
            for (float t = 0; t < 1.5f; t += Time.unscaledDeltaTime)
            {
                Vector3 now = Vector3.zero;
                foreach (var l in FindObjectsByType<Label>(FindObjectsSortMode.None)) if (l.isActiveAndEnabled && (l.transform.parent.name == "objective" || l.transform.parent.parent && l.transform.parent.parent.name == "feed")) now += l.transform.parent.localPosition;
                if ((now-was).sqrMagnitude < .01f) break;
                was = now;
                yield return null;
            }
            yield return new WaitForEndOfFrame();
            var seen = picture ? ScreenCapture.CaptureScreenshotAsTexture() : null;
            var f = TextFaults(seen);
            if (seen) Destroy(seen);
            stateCount++;
            string name = Loc.Language+" "+where;
            if (f.Count > 0)
            {
                Check($"{name}: {f.Count} texts with a problem", false);
                foreach (var x in f.Take(12)) log.AppendLine("      "+x);
            }
            if (picture || f.Count > 0) { textsDone = true; yield return Shot(Loc.Language+"_"+Regex.Replace(where, @"[^\w.]+", "_")); textsDone = false; }
        }

        bool PushButton(string name)
        {
            var b = Named(name);
            if (b) b.onClick.Invoke();
            else log.AppendLine($"  no button {name} on {Hud.Screen}");
            return b;
        }

        IEnumerator Texts()
        {
            var h = Game.Hero;
            var p = Game.Profile;
            h.Teleport(World.On("plaza_center")+Vector3.forward*30, 0);
            Game.God = true;
            yield return Wait(1);
            // everything in the bag, so that every item is described once. Nothing about unlocking is claimed here.
            foreach (var d in Catalog.All) if (!p.Owns(d.Id)) p.Add(d.Id, 1, true);
            p.Earn(12345);
            if (int.TryParse(Argument("-nexus-textsize"), out int size)) { Access.TextSize = Mathf.Clamp(size, 0, 2); Settings.Apply(); }
            string only = Argument("-nexus-lang");
            if (Argument("-nexus-size") is string wish && wish.Split('x') is string[] side && side.Length == 2 && int.TryParse(side[0], out int wide) && int.TryParse(side[1], out int high))
            {
                Screen.SetResolution(wide, high, FullScreenMode.Windowed);
                yield return Until(() => Screen.width == wide && Screen.height == high, 4);
                yield return Wait(1);
                Check($"the window has the size {wide} x {high} ({Screen.width} x {Screen.height})", Screen.width == wide && Screen.height == high);
            }
            string part_ = Argument("-nexus-texts");                                        // menus, items, hud, talk, person, atelier, pilots
            foreach (var l in Loc.Languages)
            {
                if (only != null && l.Code != only) continue;
                Loc.Use(l.Code);
                Loc.Missing = l.Code == "en" ? null : new HashSet<string>();
                tiniest = 999;
                weakest = 99;
                textCount = stateCount = 0;
                int bad = failed;
                if (part_ == null || part_ == "menus") yield return MenuTexts();
                if (part_ == null || part_ == "items") yield return ItemTexts();
                if (part_ == null || part_ == "hud") yield return HudTexts();
                if (part_ == null || part_ == "talk") yield return TalkTexts();
                if (part_ == null || part_ == "person") yield return PersonTexts();
                if (part_ == null || part_ == "atelier") yield return AtelierTexts();
                if (part_ == null || part_ == "pilots") yield return PilotTexts();
                if (fading.Count > 0) log.AppendLine($"  {l.Name}: fading while the picture was taken: {string.Join(" | ", fading.OrderByDescending(f => f.Value).Take(12).Select(f => $"{f.Key} ({f.Value})"))}");
                fading.Clear();
                Check($"{l.Name}: {textCount} texts in {stateCount} states at {Screen.width}x{Screen.height}, text size {Access.TextSize}, smallest letters {tiniest:0.0} ({tiniestText}), weakest contrast {weakest:0.0} ({weakestText})", failed == bad);
            }
            Loc.Missing = null;
            Loc.Use("en");
            yield return Wait(.3f);
        }

        /// <summary>Pages of the settings on a computer, by the ids of their buttons.</summary>
        static readonly string[] SettingsPages = { "Game", "Controls", "Keys", "Picture", "Sound", "Access", "About" };

        IEnumerator MenuTexts()
        {
            Hud.Open("title", null);
            yield return Legible("title");
            foreach (var page in new[] { "begin", "modes" })
            {
                Hud.Open(page, null);
                yield return Legible(page);
            }
            Hud.Open("title", null);
            // what the title says about a save that could not be used
            foreach (var s in new[] { "Your save comes from a newer version of the game. A copy was kept.", "Your save was missing or damaged. The last backup was loaded.", "Your save was damaged and cannot be loaded. A copy was kept." })
            {
                Hud.Note(s);
                yield return Legible("note "+s.Substring(0, 14), s.Contains("newer"));
            }
            foreach (var label in new[] { "New story", "Start the story" })
            {
                var b = Labelled(Loc.T(label));
                if (!b || !Game.HasSave) continue;
                b.onClick.Invoke();
                yield return Legible("question");
                PushButton("cancel");
            }
            Hud.Close();
            Hud.Open("pause", null);
            yield return Legible("pause");
            Hud.Open("help", null);
            foreach (var page in HelpBook.Pages) { PushButton("help_"+page.Id); yield return Legible("help "+page.Id, page.Id == "power" || page.Id == "fight" || page.Id == "move"); }
            Hud.Close();
            Hud.Open("settings", null);
            foreach (var page in SettingsPages)
            {
                PushButton("settings_"+page);
                yield return null;
                var tab = Named("settings_"+page);
                string title = tab ? tab.GetComponentInChildren<Text>().text : "nothing";
                Check($"{Loc.Language}: the page {page} of the settings has its own title ({title})", title == Loc.T(page == "Access" ? "Accessibility" : page));
                yield return Legible("settings "+page);
                var list = InOrder<ScrollRect>().FirstOrDefault(s => s.isActiveAndEnabled);
                if (list && list.content.rect.height > list.viewport.rect.height+4) { list.verticalNormalizedPosition = 0; yield return Legible("settings "+page+" end"); }
            }
            PushButton("settings_Keys");
            yield return null;
            Labelled(Loc.T("Restore the default keys"))?.onClick.Invoke();
            yield return Legible("question keys", false);
            if (Hud.Question) PushButton("cancel");
            Hud.Close();
            if (!Controls.Touch) { Hud.Open("photo", null); yield return Legible("photo"); Hud.Close(); yield return null; }
            Hud.Open("map", null);
            yield return Legible("map");
            Hud.Close();
            Hud.Open("journal", null);
            foreach (var m in CampaignScript.All) if (Named("story_"+m.Id)) { PushButton("story_"+m.Id); yield return Legible("journal "+m.Id, m == CampaignScript.All[0]); }
            Hud.Close();
            FreePlay.Begin(FreePlay.Kind.Training);
            yield return Until(() => Hud.Screen == "training", 5);
            yield return Wait(.5f);
            yield return Legible("training");
            yield return EndTraining();
            // the longest lines a mission can end with
            foreach (var m in CampaignScript.All)
            {
                var rows = new List<(string, string)> { (Loc.T("Time"), "12:34"), (Loc.T("New attempts"), "3") };
                foreach (var x in m.Extras) rows.Add((Loc.T(x.Text), Loc.T("Not this time")));
                rows.Add((Loc.T("Pay"), Loc.F("{0} credits, {1} XP", Loc.N(1250), Loc.N(800))));
                Hud.Summary(m.Title, rows.ToArray(), Loc.T(m.Summary));
                yield return Legible("summary "+m.Id, m == CampaignScript.All[0]);
                Hud.Close();
            }
        }

        /// <summary>Back to the story and its profile.</summary>
        IEnumerator EndTraining()
        {
            Hud.Close();
            yield return Wait(.3f);
            var t = FreePlay.I;
            t.Clear();
            Destroy(t.gameObject);
            FreePlay.I = null;
            Game.EndPreview();
            Game.God = true;
            Game.Hero.Teleport(World.On("plaza_center")+Vector3.forward*30, 0);
            yield return Wait(.5f);
        }

        IEnumerator ItemTexts()
        {
            Hud.Open("inventory", null);
            PushButton("pane_0");
            foreach (Slot s in Enum.GetValues(typeof(Slot)))
            {
                if (!Named("cat_"+s)) continue;
                PushButton("cat_"+s);
                yield return Legible("bag "+s, s == Slot.Weapon || s == Slot.Consumable || s == Slot.Paint);
                foreach (var d in Catalog.All.Where(x => x.Slot == s)) if (Named("item_"+d.Id)) { PushButton("item_"+d.Id); yield return Legible("bag "+d.Id, false); }
            }
            PushButton("pane_1");
            for (int i = 0; i < Skills.Pages.Length; i++) { PushButton("page_"+i); yield return Legible("skills "+i); }
            PushButton("slot_1");
            yield return Legible("powers");
            PushButton("power_cancel");
            Hud.Close();
            foreach (var trade in new[] { 0, 1 })
            {
                Hud.Open("shop", null);
                PushButton("trade_"+trade);
                foreach (Slot s in Enum.GetValues(typeof(Slot))) if (Named("cat_"+s)) { PushButton("cat_"+s); yield return Legible((trade == 0 ? "buy " : "sell ")+s, s == Slot.Weapon || s == Slot.Material); }
                PushButton("trade_0");
                Hud.Close();
            }
            foreach (var place in new[] { "bench", "terrace" })
            {
                if (!Crafting.All.Any(r => r.Station == place)) continue;
                Hud.Open("craft", place);
                yield return Legible("craft "+place);
                foreach (var r in Crafting.All.Where(x => x.Station == place)) if (Named("make_"+r.Out)) { PushButton("make_"+r.Out); yield return Legible("craft "+r.Out, false); }
                Hud.Close();
            }
            Hud.Open("collection", null);
            for (int i = 0; Named("shelf_"+i); i++)
            {
                PushButton("shelf_"+i);
                yield return Legible("collection "+i, i == 0);
                foreach (var d in Catalog.All) if (Named("item_"+d.Id)) { PushButton("item_"+d.Id); yield return Legible("collection "+d.Id, false); }
            }
            Hud.Close();
        }

        IEnumerator HudTexts()
        {
            var h = Game.Hero;
            yield return Wait(.3f);
            // objectives of the whole story
            foreach (var m in CampaignScript.All)
                foreach (var s in m.Steps)
                    foreach (var g in s.Goals)
                    {
                        Hud.Objective(s.Title, g.Text);
                        yield return Legible($"objective {m.Id} {s.Id} {g.Id}", false);
                    }
            var busy = CampaignScript.All.SelectMany(m => m.Steps).SelectMany(s => s.Goals.Select(g => (s, g))).OrderByDescending(x => Loc.T(x.g.Text).Length).First();
            Hud.Objective(busy.s.Title, busy.g.Text);
            // prompts
            var use = new UseProbe();
            foreach (var u in Use.All.ToArray())
            {
                string label = u.Label();
                if (!use.New(label)) continue;
                Use.Now = u;
                yield return null;
                yield return Legible("prompt "+Short_(label), use.Count == 1);
            }
            // hints of the vehicles and places, each until it is on the screen
            int was = Access.Hints;
            Access.Hints = 0;
            foreach (var line in Resources.LoadAll<TextAsset>("Data/loc").Where(f => f.name != "de_help" && f.name.StartsWith("de_")).SelectMany(f => JsonUtility.FromJson<LocTable>(f.text).rows).Select(r => r.en).Where(s => s.StartsWith("[")).Distinct())
            {
                Hud.Help(line);
                yield return Until(() => Hud.Tips.Current != null, 9);
                yield return Wait(.3f);
                Check($"{Loc.Language}: the first hint of a line appears alone: {Hud.Tips.Current}", Hud.Tips.Current != null && Hud.Tips.Current.IndexOf('·') < 0);
                yield return Legible("hint "+Short_(line), line.StartsWith("[boost]"));
            }
            Hud.Help("");
            Access.Hints = was;
            // messages
            Hud.Note("Mawgrid swallowed a lamp and healed. Destroy the lamps first");
            Hud.Loot("+1250 credits", Ui.Amber);
            foreach (var d in Catalog.All.OrderByDescending(x => Loc.T(x.Name).Length).Take(5)) Hud.Loot(d.Name, Looks.Rarity(d.Rarity), d.Equips);
            Hud.Say("Halcyon", "Seals closed. Wings are yours.", 4);
            Game.Status = () => Loc.F("Distance {0} m     Van {1}%     EMP {2}", 120, 85, Loc.T("ready"));
            yield return Wait(.6f);
            yield return Legible("messages");
            Game.Status = null;
            yield return Wait(7);                                                          // the list of loot slides out
            foreach (var (a, b) in new[] { ("MAWGRID UNFOLDS", "Take off and finish it above the plaza"), ("LEVEL 12", "+1 skill point  ·  +100 credits"), ("POSTMASTER DEFEATED", "At the first attempt"), ("THE TERRACES", "Dig, build, craft") })
            {
                Hud.Banner(a, b);
                yield return Wait(.5f);
                yield return Legible("banner "+a, a[0] == 'M');
            }
            Hud.Banner("", "");
            // vehicles
            foreach (var v in FindObjectsByType<Vehicle>(FindObjectsSortMode.None).Where(x => x.isActiveAndEnabled).ToArray())
            {
                h.Teleport(v.transform.position+Vector3.up+v.transform.right*3, 0);
                yield return Wait(.4f);
                v.Enter();
                yield return Wait(1);
                yield return Legible("riding "+v.GetType().Name);
                if (Vehicle.Now) Vehicle.Now.Exit();
                yield return Wait(.4f);
            }
            // in the air, then calm
            h.Teleport(World.On("plaza_center")+Vector3.forward*30, 0);
            h.Change(Form.Suit, true);
            Controls.Press("fire");
            yield return Wait(.4f);
            yield return Legible("fight");
            h.TakeOff();
            yield return Wait(.6f);
            yield return Legible("flight");
            h.Teleport(World.On("plaza_center")+Vector3.forward*30, 0);
            yield return Wait(10);
            yield return Legible("calm");
            Hud.Objective(null, null);
        }

        /// <summary>All lines of the story as subtitles, all questions with their answers.</summary>
        IEnumerator TalkTexts()
        {
            var lines = CampaignTalks.All.SelectMany(t => t.Every()).ToList();
            foreach (var l in lines.Where(x => x.Text != null).OrderByDescending(x => Loc.T(x.Text).Length).Take(160))
            {
                Hud.Say(Cast.Name(l.Who), l.Text, 3);
                yield return Legible("line "+l.Who, false);
            }
            var longest = lines.Where(x => x.Text != null).OrderByDescending(x => Loc.T(x.Text).Length).First();
            Hud.Say(Cast.Name(longest.Who), longest.Text, 3);
            yield return Wait(.2f);
            yield return Legible("longest line");
            Hud.Say("", "", 0);
            var panel = FindAnyObjectByType<ChoicePanel>();
            var asks = lines.Where(x => x.Ask != null).Select(x => x.Ask).ToList();
            foreach (var q in asks)
            {
                Hud.Say("", "", 0);
                panel.Show(q);
                yield return Legible("question "+q.Id, q == asks[0]);
            }
            panel.Hide();
        }

        IEnumerator PersonTexts()
        {
            Showroom.I.Tailor();
            yield return Until(() => Hud.Screen == "person", 5);
            yield return Wait(.6f);
            PushButton("who_0");
            yield return Legible("person juno");
            PushButton("who_1");
            foreach (var b in PersonLook.Bodies)
            {
                Showroom.I.Draft.body = b.Id;
                Showroom.I.Draft.Clean();
                Showroom.I.Fit();
                for (int i = 0; i < 4; i++) { PushButton("person_"+i); yield return Legible($"person {b.Id} {i}", b == PersonLook.Bodies[0]); }
            }
            Hud.Close();
            Showroom.I.Leave();
            yield return Wait(2);
        }

        IEnumerator AtelierTexts()
        {
            Showroom.I.Enter();
            yield return Until(() => Hud.Screen == "showroom", 5);
            yield return Wait(.6f);
            for (int i = 0; i < Showroom.Tabs.Length; i++)
            {
                PushButton("tab_"+i);
                yield return Legible("atelier "+i);
                if (Showroom.Tabs[i] == "Sound") continue;
                foreach (var e in Showroom.I.Entries.Where(x => x.Tab == Showroom.Tabs[i]).ToArray())
                {
                    // an entry that opens a realm would end the visit: only its text is looked at
                    var run = e.Run;
                    if (e.Name.StartsWith("Realm:")) e.Run = () => { };
                    Showroom.I.Show(e);
                    e.Run = run;
                    yield return null;
                    yield return Legible("atelier "+e.Label, false);
                }
            }
            // the test bench: nothing chosen, one figure, three bodies
            Showroom.I.Show(Showroom.I.Entries.First(x => x.Model == "heroes/juno"));
            yield return Wait(.3f);
            Labelled(Loc.T("Test bench"))?.onClick.Invoke();
            yield return Legible("bench");
            Check($"{Loc.Language}: the page of the test bench opens", Labelled(Loc.T("Three bodies")));
            Labelled(Loc.T("Three bodies"))?.onClick.Invoke();
            yield return Wait(.5f);
            var end = FindObjectsByType<ScrollRect>(FindObjectsSortMode.None).Where(s => s.isActiveAndEnabled).OrderByDescending(s => s.transform.position.x).FirstOrDefault();
            if (end) end.verticalNormalizedPosition = 0;
            yield return Legible("bench three");
            Labelled(Loc.T("Look"))?.onClick.Invoke();
            yield return null;
            var ids = Showroom.I.Entries.Where(x => char.IsLower(x.Name[0])).Select(x => x.Name).ToArray();
            Check($"every sound and model has a name{(ids.Length > 0 ? ", not "+string.Join(", ", ids.Take(8)) : "")}", ids.Length == 0);
            Hud.Close();
            Showroom.I.Leave();
            yield return Wait(2);
        }

        /// <summary>The displays of the pilots: beings, abilities, matter. Only their texts, the rules have parts of their own.</summary>
        IEnumerator PilotTexts()
        {
            PilotPanel.Hands = false;
            Loc.Missing?.Clear();                                                           // names of clips from the Atelier are no texts
            foreach (string which in new[] { "a", "b", "e", "f", "g" })
            {
                PilotField.Enter(which);
                yield return Until(() => PilotField.I && PilotField.I.Mine && PilotField.I.Pilot == which, 12);
                yield return Wait(1);
                Check($"{Loc.Language}: pilot {which} opens", PilotField.I && PilotField.I.Mine);
                yield return Legible("pilot "+which);
            }
            if (PilotField.I) PilotField.I.Leave();
            yield return Until(() => !PilotField.Inside, 6);
            PilotPanel.Hands = true;
            yield return Wait(1);
            RealmStage.Wipe();
            Game.Hero.Teleport(new Vector3(20, .2f, 60), 0);                                // the gate refuses whoever is far away
            yield return Wait(.5f);
            var R = RealmStage.Open(null);
            R.Go("yard_in");
            yield return Until(() => R.Now.Realm.Id == "yard", 25);
            yield return Wait(1);
            Check($"{Loc.Language}: the proving ground opens", R.Now.Realm.Id == "yard");
            yield return Legible("realm yard");
            RealmStage.Wipe();
            yield return Wait(1);
        }
        sealed class UseProbe { readonly HashSet<string> seen = new HashSet<string>(); public int Count => seen.Count; public bool New(string s) => seen.Add(Regex.Replace(s, "[0-9]+", "0")); }
#endif
    }
}
