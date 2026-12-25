using System;
using System.Collections.Generic;
using System.Text;
using UnityEngine;
using UnityEngine.InputSystem;
#if !NEXUS_SIM
using UnityEngine.EventSystems;
using UnityEngine.UI;
#endif

namespace Nexus
{
    /// <summary>
    /// Which button does what. Every action has one place for keyboard or mouse and one for the pad, each can be changed and is stored under the name of the action.
    /// (Up to 0.2.4 the changes were stored by the identity of the binding, which is new at every start, so they were lost.)
    /// </summary>
    public static partial class Controls
    {
        public static readonly (string id, string label)[] Rebindable = { ("jump", "Jump / rise"), ("fly", "Flight on / off"), ("boost", "Sprint / boost"), ("dash", "Dash"), ("down", "Slide / descend"), ("fire", "Fire"), ("aim", "Aim"), ("melee", "Melee"), ("block", "Block / parry"), ("reload", "Reload"), ("swap", "Next weapon"), ("form", "Weapon form"), ("use", "Interact"), ("suit", "Suit up"), ("beings", "Choose a form"), ("overdrive", "Overdrive"), ("ascend", "Ascend"), ("skill1", "Power 1"), ("skill2", "Power 2"), ("skill3", "Power 3"), ("skill4", "Power 4"), ("ultimate", "Ultimate"), ("grenade", "Grenade"), ("heal", "Med gel"), ("slow", "Slow time"), ("lock", "Lock on"), ("grapple", "Grapple line"), ("shoulder", "Swap shoulder"), ("inspect", "Inspect weapon"), ("map", "Map"), ("inventory", "Inventory"), ("emote", "Emote") };
        const string Store = "nexus.keys", None = "";
        /// <summary>Index of the keyboard and of the pad binding of every action.</summary>
        static readonly Dictionary<string, (int key, int pad)> places = new Dictionary<string, (int, int)>();

        public static void Create()
        {
            StopRebind();
            Clear();
            places.Clear();
            Map?.Dispose();
            Map = new InputActionMap("play");
            var move = Map.AddAction("move", InputActionType.Value);
            move.AddCompositeBinding("2DVector").With("Up", "<Keyboard>/w").With("Down", "<Keyboard>/s").With("Left", "<Keyboard>/a").With("Right", "<Keyboard>/d");
            move.AddCompositeBinding("2DVector").With("Up", "<Keyboard>/upArrow").With("Down", "<Keyboard>/downArrow").With("Left", "<Keyboard>/leftArrow").With("Right", "<Keyboard>/rightArrow");
            move.AddBinding("<Gamepad>/leftStick");
            Map.AddAction("look", InputActionType.Value).AddBinding("<Mouse>/delta");
            Map.AddAction("stick", InputActionType.Value).AddBinding("<Gamepad>/rightStick");

            // A second key for the same action comes last. Actions without a button on the pad get an empty place there, the player may fill it.
            void B(string n, string key, string pad = None, string more = null)
            {
                var a = Map.AddAction(n, InputActionType.Button);
                a.AddBinding(key);
                a.AddBinding(pad);
                if (more != null) a.AddBinding(more);
                places[n] = (0, 1);
            }
            B("jump", "<Keyboard>/space", "<Gamepad>/buttonSouth");
            B("fly", "<Keyboard>/f", "<Gamepad>/leftStickPress");
            B("boost", "<Keyboard>/leftShift", "<Gamepad>/leftShoulder");
            B("dash", "<Keyboard>/leftAlt", "<Gamepad>/buttonEast");
            B("down", "<Keyboard>/leftCtrl", "<Gamepad>/rightStickPress");
            B("fire", "<Mouse>/leftButton", "<Gamepad>/rightTrigger");
            B("aim", "<Mouse>/rightButton", "<Gamepad>/leftTrigger");
            B("melee", "<Keyboard>/v", "<Gamepad>/buttonWest");
            B("block", "<Keyboard>/c", "<Gamepad>/rightShoulder");
            B("reload", "<Keyboard>/r", "<Gamepad>/dpad/down");
            B("swap", "<Keyboard>/tab", "<Gamepad>/buttonNorth");
            B("form", "<Keyboard>/g", "<Gamepad>/dpad/left");
            B("use", "<Keyboard>/e", "<Gamepad>/dpad/up");
            B("suit", "<Keyboard>/z", "<Gamepad>/dpad/right");
            B("overdrive", "<Keyboard>/x");
            B("ascend", "<Keyboard>/t");
            B("skill1", "<Keyboard>/1");
            B("skill2", "<Keyboard>/2");
            B("skill3", "<Keyboard>/3");
            B("skill4", "<Keyboard>/4");
            B("ultimate", "<Keyboard>/q");
            B("grenade", "<Keyboard>/5");
            B("heal", "<Keyboard>/h");
            B("slow", "<Keyboard>/b");
            B("lock", "<Mouse>/middleButton");
            B("map", "<Keyboard>/m");
            B("inventory", "<Keyboard>/i", "<Gamepad>/select");
            B("emote", "<Keyboard>/n");
            B("pause", "<Keyboard>/escape", "<Gamepad>/start");
            B("scroll_up", "<Mouse>/scroll/up");
            B("scroll_down", "<Mouse>/scroll/down");
            B("horn", "<Keyboard>/h", "<Gamepad>/leftStickPress");
            B("brake", "<Keyboard>/space", "<Gamepad>/buttonSouth");
            B("grapple", "<Keyboard>/capsLock", None, "<Mouse>/backButton");
            B("shoulder", "<Keyboard>/o", None, "<Mouse>/forwardButton");
            B("inspect", "<Keyboard>/y");
            B("beings", "<Keyboard>/j");
            foreach (var a in Map.actions) cache[a.name] = a;
            Recall();
            Map.Enable();
            Tune();
        }

        // ---- stored changes
        static readonly Dictionary<string, string> changed = new Dictionary<string, string>();
        static bool Known(string n)
        {
            foreach (var r in Rebindable) if (r.id == n) return true;
            return false;
        }
        /// <summary>One line for each change: action, k or p for the place, path of the button.</summary>
        static void Recall()
        {
            changed.Clear();
            foreach (var line in Prefs.GetString(Store, "").Split('\n'))
            {
                var p = line.Split('|');
                if (p.Length != 3 || !Known(p[0]) || !p[2].StartsWith("<")) continue;
                Put(p[0], p[1] == "p", p[2]);
            }
        }
        static void Put(string n, bool pad, string path)
        {
            changed[n+(pad ? "|p" : "|k")] = path;
#if !NEXUS_SIM
            cache[n].ApplyBindingOverride(pad ? places[n].pad : places[n].key, path);
#endif
        }
        static void Remember()
        {
            var b = new StringBuilder();
            foreach (var c in changed) b.Append(c.Key).Append('|').Append(c.Value).Append('\n');
            Prefs.SetString(Store, b.ToString());
            Prefs.Save();
        }
        public static void ResetBindings()
        {
            StopRebind();
            changed.Clear();
            Map.RemoveAllBindingOverrides();
            Prefs.DeleteKey(Store);
            Prefs.Save();
        }

        // ---- names
        static string Path(string n, bool pad) => cache[n].bindings[pad ? places[n].pad : places[n].key].effectivePath;
        static string Pair(string n)
        {
            switch (n)
            {
                case "skill1": return "LB+X";
                case "skill2": return "LB+Y";
                case "skill3": return "LB+B";
                case "skill4": return "LB+Down";
                case "ultimate": return "LB+RB";
                case "overdrive": return "LB+Right";
                case "ascend": return "LB+Up";
                case "heal": return "LB+Left";
                case "grenade": return "LB+LT";
                case "lock": return "LB+R3";
                case "grapple": return "LB+L3";
                case "shoulder": return "LB+View";
                default: return null;
            }
        }
        /// <summary>Name of the button on the device in use. Without one on the pad the key is shown.</summary>
        public static string Key(string n)
        {
            if (TouchPad.On && !Hud.Blocking) { TouchPad.Point(n); return TouchPad.Name(n); }
            if (Map == null || !cache.TryGetValue(n, out var a) || !places.TryGetValue(n, out var at)) return "";
            if (Pad)
            {
                if (Path(n, true) != None) return a.GetBindingDisplayString(at.pad, InputBinding.DisplayStringOptions.DontIncludeInteractions);
                string pair = Pair(n);
                if (pair != null) return pair;
            }
            return KeyNames.Of(Path(n, false), a.GetBindingDisplayString(at.key, InputBinding.DisplayStringOptions.DontIncludeInteractions));
        }
        /// <summary>Label of another action on the same button, on either device.</summary>
        public static string Conflict(string n)
        {
            string key = Path(n, false), pad = Path(n, true);
            foreach (var r in Rebindable) if (r.id != n && (Path(r.id, false) == key || pad != None && Path(r.id, true) == pad)) return r.label;
            foreach (var b in cache["move"].bindings) if (b.effectivePath == key) return "Walk";
            return null;
        }

        // ---- choosing another button
        static InputActionRebindingExtensions.RebindingOperation op;
        static Action finish;
        /// <summary>The action that waits for a new button, or null.</summary>
        public static string Waiting { get; private set; }
        /// <summary>The keys page waits for a key.</summary>
        public static bool Listening => Waiting != null;

        /// <summary>
        /// Wait for a button and give it to this action. Escape or Start leaves everything as it is. Only one action waits at a time: asking for another one ends
        /// the first, and its caller hears about it like about any other end.
        /// </summary>
        public static void Rebind(string n, Action done)
        {
            if (Waiting == n) return;                          // the key that is being chosen also presses the marked button of the menu
            var before = finish;
            Drop();
            Waiting = n;
            finish = done;
            Map.Disable();
#if !NEXUS_SIM
            op = cache[n].PerformInteractiveRebinding()
                .WithExpectedControlType("Button")
                .WithControlsExcluding("<Pointer>/position").WithControlsExcluding("<Pointer>/delta").WithControlsExcluding("<Touchscreen>")
                .WithControlsExcluding("<Keyboard>/leftMeta").WithControlsExcluding("<Keyboard>/rightMeta").WithControlsExcluding("<Keyboard>/printScreen")
                .WithCancelingThrough("<Keyboard>/escape")
                .OnMatchWaitForAnother(.05f)
                .OnApplyBinding(Chosen)
                .OnComplete(o => End())
                .OnCancel(o => End());
            op.Start();
#endif
            before?.Invoke();
        }
        /// <summary>The menu closes: nobody waits any more, and the next key is a key again.</summary>
        public static void StopRebind()
        {
            var f = finish;
            if (Waiting == null) return;
            Drop();
            f?.Invoke();
        }
        static void End()
        {
            var f = finish;
            Drop();
            f?.Invoke();
        }
        static void Drop()
        {
            var o = op;
            op = null;                                          // disposing may report a cancel, which must not end the next one
            finish = null;
            Waiting = null;
            o?.Dispose();
            Map?.Enable();
        }
#if !NEXUS_SIM
        static readonly List<RaycastResult> under = new List<RaycastResult>();
        static void Chosen(InputActionRebindingExtensions.RebindingOperation o, string path)
        {
            bool pad = o.selectedControl != null && o.selectedControl.device is Gamepad;
            if (path == "<Mouse>/leftButton" && OnButton()) return;       // a click on another row means that row
            if (path.EndsWith("/start")) return;
            Put(Waiting, pad, path);
            Remember();
        }
        static bool OnButton()
        {
            var e = EventSystem.current;
            if (!e || Mouse.current == null) return false;
            under.Clear();
            e.RaycastAll(new PointerEventData(e) { position = Mouse.current.position.ReadValue() }, under);
            return under.Count > 0 && under[0].gameObject.GetComponentInParent<Selectable>();
        }
#endif
    }
}
