using System.Collections.Generic;

namespace Nexus
{
    /// <summary>
    /// Names of keys for hints on the screen. The input system names keys in the language of the keyboard, the game speaks the language of its settings:
    /// without this, an English game shows "Leer" and "Strg" on a German keyboard. Letters and digits keep the name the keyboard gives them, so Y and Z stay right.
    /// </summary>
    public static class KeyNames
    {
        static readonly Dictionary<string, string> names = new Dictionary<string, string>
        {
            { "<Keyboard>/space", "Space" }, { "<Keyboard>/tab", "Tab" }, { "<Keyboard>/capsLock", "Caps Lock" }, { "<Keyboard>/escape", "Esc" },
            { "<Keyboard>/leftShift", "Shift" }, { "<Keyboard>/rightShift", "Right Shift" }, { "<Keyboard>/leftCtrl", "Ctrl" }, { "<Keyboard>/rightCtrl", "Right Ctrl" },
            { "<Keyboard>/leftAlt", "Alt" }, { "<Keyboard>/rightAlt", "Right Alt" }, { "<Keyboard>/backspace", "Backspace" },
            { "<Mouse>/leftButton", "LMB" }, { "<Mouse>/rightButton", "RMB" }, { "<Mouse>/middleButton", "MMB" }, { "<Mouse>/forwardButton", "Mouse 5" }, { "<Mouse>/backButton", "Mouse 4" },
        };
        public static IEnumerable<string> All => names.Values;

        /// <param name="path">Path of the control, for example &lt;Keyboard&gt;/space.</param>
        /// <param name="shown">Name the input system gives it.</param>
        public static string Of(string path, string shown) => path != null && names.TryGetValue(path, out var n) ? Loc.T(n) : shown;
    }
}
