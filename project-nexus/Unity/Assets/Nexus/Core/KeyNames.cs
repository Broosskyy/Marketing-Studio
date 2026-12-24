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
            { "<Keyboard>/enter", "Enter" }, { "<Keyboard>/upArrow", "Up arrow" }, { "<Keyboard>/downArrow", "Down arrow" }, { "<Keyboard>/leftArrow", "Left arrow" }, { "<Keyboard>/rightArrow", "Right arrow" },
            { "<Keyboard>/delete", "Delete" }, { "<Keyboard>/insert", "Insert" }, { "<Keyboard>/home", "Home" }, { "<Keyboard>/end", "End" }, { "<Keyboard>/pageUp", "Page up" }, { "<Keyboard>/pageDown", "Page down" },
            { "<Gamepad>/buttonSouth", "A" }, { "<Gamepad>/buttonEast", "B" }, { "<Gamepad>/buttonWest", "X" }, { "<Gamepad>/buttonNorth", "Y" },
            { "<Gamepad>/leftShoulder", "LB" }, { "<Gamepad>/rightShoulder", "RB" }, { "<Gamepad>/leftTrigger", "LT" }, { "<Gamepad>/rightTrigger", "RT" }, { "<Gamepad>/leftStickPress", "L3" }, { "<Gamepad>/rightStickPress", "R3" },
            { "<Gamepad>/dpad/up", "D-pad up" }, { "<Gamepad>/dpad/down", "D-pad down" }, { "<Gamepad>/dpad/left", "D-pad left" }, { "<Gamepad>/dpad/right", "D-pad right" }, { "<Gamepad>/select", "View" }, { "<Gamepad>/start", "Menu" },
            { "<Gamepad>/leftStick", "Left stick" }, { "<Gamepad>/rightStick", "Right stick" },
        };
        public static IEnumerable<string> All => names.Values;

        /// <param name="path">Path of the control, for example &lt;Keyboard&gt;/space.</param>
        /// <param name="shown">Name the input system gives it.</param>
        public static string Of(string path, string shown) => path != null && names.TryGetValue(path, out var n) ? Loc.T(n) : shown;
    }
}
