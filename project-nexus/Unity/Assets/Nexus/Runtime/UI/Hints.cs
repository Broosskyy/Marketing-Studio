using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>
    /// Help with the controls while playing. A line such as "[boost] boost  ·  [jump] rise" becomes one hint after the other:
    /// never two at once, none while somebody talks, gone as soon as the player has done it, and nothing the player does already.
    /// </summary>
    public sealed class Hints
    {
        sealed class Hint { public string Text, Id; public string[] Keys; public HashSet<string> Left; public bool Done; public float Shown; public int Rounds; }
        const float Longest = 11, Breath = 1.1f, Again = 25;
        const string Store = "nexus.hints.known";

        readonly RectTransform box; readonly Image back, tick; readonly KeyLine line; readonly CanvasGroup group;
        readonly List<Hint> list = new List<Hint>();
        Hint now; string source = ""; float wait, held, praise, idle; bool story;
        static HashSet<string> known;

        /// <summary>The hint on the screen, for the checks.</summary>
        public string Current => now?.Text;
        public RectTransform Box => box;
        public int Waiting => list.Count(h => !h.Done);

        public Hints(Transform parent)
        {
            box = Ui.Box(parent, "hint").At(.5f, 0, 0, 152, 400, 56);
            group = box.gameObject.AddComponent<CanvasGroup>();
            group.blocksRaycasts = false;
            back = Ui.Panel(box, new Color(.03f, .045f, .065f, .74f)).Fill();
            line = new KeyLine(box, 27, Ui.Cream);
            tick = Ui.Glyph(box, "check", Ui.Teal).At(1, .5f, -14, 0, 30, 30);
            group.alpha = 0;
        }

        // ---- what the player has already done once
        static HashSet<string> Known => known ??= new HashSet<string>(Prefs.GetString(Store, "").Split('\n').Where(s => s != ""));
        public static void Forget() { known = new HashSet<string>(); Prefs.SetString(Store, ""); }
        static void Learn(string id) { if (Known.Add(id)) Prefs.SetString(Store, string.Join("\n", Known)); }

        /// <param name="english">The line with its actions in brackets, parts separated by "  ·  ". Empty ends the help.</param>
        public void Set(string english)
        {
            english ??= "";
            if (english == source) return;
            source = english;
            list.Clear();
            if (now != null) praise = Mathf.Min(praise, .3f);
            now = null;
            wait = .5f;
            idle = 0;
            if (english == "" || Access.Hints == 2) return;
            story = Story.I && Story.I.Running;
            var ids = Split(english);
            var texts = Split(Loc.T(english));
            for (int i = 0; i < texts.Length; i++)
            {
                string id = ids[Mathf.Min(i, ids.Length-1)];
                var keys = Loc.Pieces(texts[i]).Where(p => p.key != null).Select(p => p.key).Distinct().ToArray();
                if (keys.Any(k => !KeyCaps.Has(k))) continue;                                  // not possible with this device
                if (Access.Hints == 1 && !story && keys.Length > 0 && Known.Contains(id)) continue;
                list.Add(new Hint { Text = texts[i], Id = id, Keys = keys, Left = new HashSet<string>(keys) });
            }
        }
        static string[] Split(string s) => s.Split(new[] { "  ·  " }, StringSplitOptions.RemoveEmptyEntries);

        static bool Did(string key) => key == "move" ? Controls.Move.sqrMagnitude > .2f : Controls.Down(key);

        /// <param name="free">False while a scene is running or somebody talks: no new hint starts.</param>
        /// <param name="hidden">Nothing is drawn, for example in a scene.</param>
        /// <param name="lines">Line that is shown completely instead, for example how to leave a scene.</param>
        public void Tick(float dt, bool free, bool hidden, string lines)
        {
            if (lines != null)
            {
                Show(lines, false);
                group.alpha = Mathf.MoveTowards(group.alpha, 1, dt*5);
                return;
            }
            foreach (var h in list)
            {
                if (h.Done || h.Keys.Length == 0) continue;
                foreach (var k in h.Keys) if (h.Left.Count > 0 && Did(k)) h.Left.Remove(k);
                if (h.Left.Count > 0) continue;
                h.Done = true;
                Learn(h.Id);
                if (h == now) { praise = .8f; Sfx.Ui("ui_move", .4f); }
            }
            if (hidden) { group.alpha = 0; return; }
            if (now != null)
            {
                now.Shown += dt;
                if (now.Done)
                {
                    Show(now.Text, true);
                    praise -= dt;
                    if (praise <= 0) { now = null; wait = Breath; }
                }
                else
                {
                    Show(now.Text, false);
                    if (now.Shown > (now.Keys.Length == 0 ? 7 : Longest))
                    {
                        now.Shown = 0;
                        now.Rounds++;
                        if (now.Keys.Length == 0 || !story && now.Rounds >= 2) now.Done = true;
                        else if (list.Count > 1) { list.Remove(now); list.Add(now); }
                        now = null;
                        wait = 2.5f;
                    }
                }
            }
            else
            {
                held = free ? 0 : held+dt;
                if (free || held > 7) wait -= dt;
                if (wait <= 0)
                {
                    foreach (var h in list) if (!h.Done) { now = h; held = 0; if (TouchPad.On && h.Keys.Length > 0) TouchPad.Point(h.Keys[0]); break; }
                    // the story still waits for it: say it again
                    if (now == null && story && list.Count > 0 && (idle += dt) > Again)
                    {
                        idle = 0;
                        foreach (var h in list) { h.Done = false; h.Left = new HashSet<string>(h.Keys); }
                    }
                }
            }
            group.alpha = Mathf.MoveTowards(group.alpha, now != null ? 1 : 0, dt*(now != null ? 5 : 3));
        }

        void Show(string text, bool done)
        {
            tick.enabled = done;
            back.color = done ? new Color(.05f, .13f, .13f, .82f) : new Color(.03f, .045f, .065f, .74f);
            line.Set(text);
            float w = line.Width+44+(done ? 40 : 0), h = Mathf.Round(56*Access.TextScale);
            if (box.sizeDelta.x != w || box.sizeDelta.y != h) box.sizeDelta = new Vector2(w, h);
            line.R.At(0, .5f, 22, 0, line.R.sizeDelta.x, line.R.sizeDelta.y);
        }
    }
}
