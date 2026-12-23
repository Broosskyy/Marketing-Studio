using System;
using System.Collections.Generic;
using System.Text;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>Keys and buttons in texts. A text says [jump]; the screen shows the key, the button of the pad or the picture on the touch screen, always as they are bound now.</summary>
    public static class KeyCaps
    {
        /// <summary>Pictures of the buttons in TouchPad. An action that is not here has no button on a touch screen.</summary>
        static readonly Dictionary<string, string> touch = new Dictionary<string, string>
        {
            { "fire", "gun" }, { "jump", "jump" }, { "aim", "eye" }, { "melee", "sword" }, { "dash", "dash" }, { "fly", "wing" }, { "down", "down" }, { "reload", "reload" }, { "swap", "swap" }, { "ultimate", "ult" },
            { "boost", "boost" }, { "suit", "suit" }, { "overdrive", "core" }, { "use", "hand" }, { "pause", "pause" }, { "inventory", "bag" }, { "map", "map" }, { "grenade", "grenade" }, { "heal", "heal" },
            { "grapple", "goal" }, { "block", "shield" }, { "shoulder", "eye" }, { "brake", "jump" }, { "move", "form" },
        };
        static readonly string[] steps = { "up", "left", "down", "right" };

        /// <summary>Picture of an action on a touch screen, null with keys or a pad.</summary>
        public static string Picture(string action)
        {
            if (!Controls.Touch || Controls.Pad) return null;
            if (action.StartsWith("skill", StringComparison.Ordinal) && Game.Hero) return Game.Hero.Powers.Skills[action[5]-'1'].Icon;
            return touch.TryGetValue(action, out var s) ? s : null;
        }
        /// <summary>Can the player do this with the device in use?</summary>
        public static bool Has(string action) => Controls.Touch && !Controls.Pad ? Picture(action) != null : Caps(action) != "";

        /// <summary>What is written on the key: "Space", "LB+X", "W A S D".</summary>
        public static string Caps(string action)
        {
#if !NEXUS_SIM
            if (action == "move")
            {
                if (Controls.Pad) return Loc.T("Left stick");
                var a = Controls.Map?.FindAction("move");
                if (a == null) return "";
                var s = new StringBuilder();
                foreach (var way in steps)
                    for (int i = 0; i < a.bindings.Count; i++)
                    {
                        if (!string.Equals(a.bindings[i].name, way, StringComparison.OrdinalIgnoreCase)) continue;
                        if (s.Length > 0) s.Append(' ');
                        s.Append(KeyNames.Of(a.bindings[i].effectivePath, a.GetBindingDisplayString(i, InputBinding.DisplayStringOptions.DontIncludeInteractions)));
                        break;
                    }
                return s.ToString();
            }
            if (Controls.Pad)
            {
                string k = Controls.Key(action);
                if (k.StartsWith("LB+", StringComparison.Ordinal)) return "LB+"+(k == "LB+Up" ? Loc.T("D-pad up") : k == "LB+Down" ? Loc.T("D-pad down") : k == "LB+Left" ? Loc.T("D-pad left") : k == "LB+Right" ? Loc.T("D-pad right") : k == "LB+View" ? Loc.T("View") : k.Substring(3));
                var a = Controls.Map?.FindAction(action);
                if (a != null) foreach (var b in a.bindings) if (b.effectivePath.StartsWith("<Gamepad>", StringComparison.Ordinal)) return KeyNames.Of(b.effectivePath, k);
                return "";
            }
#endif
            return Controls.Key(action);
        }
        /// <summary>For narrow places such as the slots of the HUD. A direction of the cross is one word there.</summary>
        public static string Short(string action)
        {
            string k = Controls.Key(action);
            switch (k)
            {
                case "LB+Up": return Loc.T("LB+Up");
                case "LB+Down": return Loc.T("LB+Down");
                case "LB+Left": return Loc.T("LB+Left");
                case "LB+Right": return Loc.T("LB+Right");
                default: return k.StartsWith("LB+", StringComparison.Ordinal) ? k : Label(action);
            }
        }
        /// <summary>What a list of keys shows: the name on the device in use, or the key when the pad has no button for it.</summary>
        public static string Label(string action) { string s = Caps(action); return s != "" ? s : Controls.Key(action); }
        /// <summary>The key inside a sentence. Without a key the action is called by its name.</summary>
        public static string Name(string action)
        {
            string s = Controls.Touch && !Controls.Pad ? "" : Caps(action);
            if (s != "") return s;
            foreach (var (id, label) in Controls.Rebindable) if (id == action) return Loc.T(label);
            return action == "move" ? Loc.T("Move") : action;
        }
        /// <summary>A text with the names of the keys in it.</summary>
        public static string In(string text) => Loc.Keys(text, k => "<color="+Ui.Hex(Ui.Amber)+">"+Name(k)+"</color>");
    }

    /// <summary>One line of text with drawn keys. Built again only when the text, the device or a binding changes.</summary>
    public sealed class KeyLine
    {
        public readonly RectTransform R;
        readonly int size; readonly Color ink; readonly StringBuilder stamp = new StringBuilder();
        string line, seen; float look;
        public float Width { get; private set; }
        public readonly CanvasGroup Group;

        /// <summary>The line starts at the left edge of its box and grows to the right.</summary>
        public KeyLine(Transform parent, int letters, Color c)
        {
            R = Ui.Box(parent, "keys");
            Group = R.gameObject.AddComponent<CanvasGroup>();
            Group.blocksRaycasts = false;
            Group.interactable = false;
            size = letters;
            ink = c;
        }

        /// <summary>True when the line was drawn again and may have another width.</summary>
        public bool Set(string text)
        {
            if (text == line && Time.unscaledTime < look) return false;
            look = Time.unscaledTime+.4f;
            string now = Stamp(text);
            if (text == line && now == seen) return false;
            line = text;
            seen = now;
            Draw();
            return true;
        }
        string Stamp(string text)
        {
            stamp.Clear();
            stamp.Append(Access.TextSize).Append(Loc.Language);
            if (!string.IsNullOrEmpty(text) && text.IndexOf('[') >= 0) foreach (var (_, key) in Loc.Pieces(text)) if (key != null) stamp.Append('|').Append(KeyCaps.Picture(key) ?? KeyCaps.Caps(key));
            return stamp.ToString();
        }
        void Draw()
        {
            Ui.Wipe(R);
            float x = 0, k = Access.TextScale, high = Mathf.Round(size*1.5f*k);
            foreach (var (text, key) in Loc.Pieces(line))
            {
                if (x > 0) x += key == null && (text[0] == ',' || text[0] == '.') ? 1 : size*.4f;
                if (key == null)
                {
                    var t = Ui.Text(R, null, size, ink, TextAnchor.MiddleLeft, false, true, true);
                    t.text = text;
                    float w = Mathf.Ceil(t.preferredWidth)+2;
                    t.At(0, .5f, x, 0, w, high);
                    x += w;
                    continue;
                }
                string picture = KeyCaps.Picture(key);
                if (picture != null)
                {
                    var disc = Ui.Img(R, Ui.Disc, Ui.Amber).At(0, .5f, x, 0, high*1.1f, high*1.1f);
                    Ui.Glyph(disc.transform, picture, Dark).At(.5f, .5f, 0, 0, high*.72f, high*.72f);
                    x += high*1.1f;
                    continue;
                }
                bool plus = false;
                foreach (var cap in KeyCaps.Caps(key).Split('+'))
                {
                    if (plus)
                    {
                        Ui.Text(R, "+", size, ink, TextAnchor.MiddleCenter, false, true, true).At(0, .5f, x, 0, size*.8f, high);
                        x += size*.8f;
                    }
                    plus = true;
                    var box = Ui.Panel(R, Ui.Amber);
                    var c = Ui.Text(box.transform, null, size, Dark, TextAnchor.MiddleCenter, false, true);
                    c.text = cap;
                    float w = Mathf.Max(high, Mathf.Ceil(c.preferredWidth)+size*.8f);
                    box.At(0, .5f, x, 0, w, high);
                    c.Fill(2, 0, 2, 0);
                    x += w;
                }
            }
            Width = x;
            R.sizeDelta = new Vector2(x, high);
        }
        static readonly Color Dark = new Color(.08f, .09f, .1f);
    }
}
