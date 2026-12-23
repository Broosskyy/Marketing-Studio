using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Nexus
{
    /// <summary>All input in one place: keyboard and mouse, gamepad and touch, with rebinding that is stored between sessions.</summary>
    public static class Controls
    {
        public static InputActionMap Map; static InputAction A(string n) => Map.FindAction(n); static readonly Dictionary<string, InputAction> cache = new Dictionary<string, InputAction>();
        public static readonly (string id, string label)[] Rebindable = { ("jump", "Jump / rise"), ("fly", "Flight on / off"), ("boost", "Sprint / boost"), ("dash", "Dash"), ("down", "Slide / descend"), ("fire", "Fire"), ("aim", "Aim"), ("melee", "Melee"), ("block", "Block / parry"), ("reload", "Reload"), ("swap", "Next weapon"), ("form", "Weapon form"), ("use", "Interact"), ("suit", "Suit up"), ("overdrive", "Overdrive"), ("ascend", "Ascend"), ("skill1", "Power 1"), ("skill2", "Power 2"), ("skill3", "Power 3"), ("skill4", "Power 4"), ("ultimate", "Ultimate"), ("grenade", "Grenade"), ("heal", "Med gel"), ("slow", "Slow time"), ("lock", "Lock on"), ("grapple", "Grapple line"), ("shoulder", "Swap shoulder"), ("inspect", "Inspect weapon"), ("map", "Map"), ("inventory", "Inventory"), ("emote", "Emote") };
        public static bool Pad { get; private set; } public static bool Touch; public static bool Locked; public static Vector2 TouchMove, TouchLook; public static readonly HashSet<string> TouchHeld = new HashSet<string>(), TouchDown = new HashSet<string>(), TouchUp = new HashSet<string>(); static readonly HashSet<string> synthetic = new HashSet<string>(), syntheticDown = new HashSet<string>(); public static Vector2? AutoMove, AutoLook;

        public static void Create()
        {
            cache.Clear(); TouchHeld.Clear(); TouchDown.Clear(); TouchUp.Clear(); synthetic.Clear(); syntheticDown.Clear(); AutoMove = AutoLook = null; Locked = false; Map?.Dispose(); Map = new InputActionMap("play");
            var move = Map.AddAction("move", InputActionType.Value); move.AddCompositeBinding("2DVector").With("Up", "<Keyboard>/w").With("Down", "<Keyboard>/s").With("Left", "<Keyboard>/a").With("Right", "<Keyboard>/d"); move.AddCompositeBinding("2DVector").With("Up", "<Keyboard>/upArrow").With("Down", "<Keyboard>/downArrow").With("Left", "<Keyboard>/leftArrow").With("Right", "<Keyboard>/rightArrow"); move.AddBinding("<Gamepad>/leftStick");
            var look = Map.AddAction("look", InputActionType.Value); look.AddBinding("<Mouse>/delta"); var stick = Map.AddAction("stick", InputActionType.Value); stick.AddBinding("<Gamepad>/rightStick");
            void B(string n, string key, string pad = null) { var a = Map.AddAction(n, InputActionType.Button); a.AddBinding(key); if (pad != null) a.AddBinding(pad); }
            B("jump", "<Keyboard>/space", "<Gamepad>/buttonSouth"); B("fly", "<Keyboard>/f", "<Gamepad>/leftStickPress"); B("boost", "<Keyboard>/leftShift", "<Gamepad>/leftShoulder"); B("dash", "<Keyboard>/leftAlt", "<Gamepad>/buttonEast"); B("down", "<Keyboard>/leftCtrl", "<Gamepad>/rightStickPress"); B("fire", "<Mouse>/leftButton", "<Gamepad>/rightTrigger"); B("aim", "<Mouse>/rightButton", "<Gamepad>/leftTrigger"); B("melee", "<Keyboard>/v", "<Gamepad>/buttonWest"); B("block", "<Keyboard>/c", "<Gamepad>/rightShoulder");
            B("reload", "<Keyboard>/r", "<Gamepad>/dpad/down"); B("swap", "<Keyboard>/tab", "<Gamepad>/buttonNorth"); B("form", "<Keyboard>/g", "<Gamepad>/dpad/left"); B("use", "<Keyboard>/e", "<Gamepad>/dpad/up"); B("suit", "<Keyboard>/z", "<Gamepad>/dpad/right"); B("overdrive", "<Keyboard>/x"); B("ascend", "<Keyboard>/t"); B("skill1", "<Keyboard>/1"); B("skill2", "<Keyboard>/2"); B("skill3", "<Keyboard>/3"); B("skill4", "<Keyboard>/4"); B("ultimate", "<Keyboard>/q"); B("grenade", "<Keyboard>/5"); B("heal", "<Keyboard>/h"); B("slow", "<Keyboard>/b"); B("lock", "<Mouse>/middleButton"); B("map", "<Keyboard>/m"); B("inventory", "<Keyboard>/i", "<Gamepad>/select"); B("emote", "<Keyboard>/n"); B("pause", "<Keyboard>/escape", "<Gamepad>/start");
            B("scroll_up", "<Mouse>/scroll/up"); B("scroll_down", "<Mouse>/scroll/down"); B("horn", "<Keyboard>/h", "<Gamepad>/leftStickPress"); B("brake", "<Keyboard>/space", "<Gamepad>/buttonSouth");
            B("grapple", "<Keyboard>/capsLock"); B("shoulder", "<Keyboard>/o"); B("inspect", "<Keyboard>/y"); Map.FindAction("grapple").AddBinding("<Mouse>/backButton"); Map.FindAction("shoulder").AddBinding("<Mouse>/forwardButton");
            foreach (var a in Map.actions) cache[a.name] = a; string saved = Prefs.GetString("nexus.bindings", ""); if (saved != "") try { Map.LoadBindingOverridesFromJson(saved); } catch (Exception e) { Debug.LogWarning("Nexus: stored key bindings are not readable, using defaults ("+e.Message+")"); Prefs.DeleteKey("nexus.bindings"); }
            Map.Enable(); Touch = Device.Handheld;
        }
        static bool combo => Gamepad.current != null && Gamepad.current.leftShoulder.isPressed;   // left shoulder plus a face button reaches skills on a pad

        public static bool Down(string n)
        {
            if (syntheticDown.Contains(n)) return true; if (Locked || Map == null) return false; if (TouchDown.Contains(n)) return true; var g = Gamepad.current;
            if (g != null && combo) { switch (n) { case "skill1": if (g.buttonWest.wasPressedThisFrame) return true; break; case "skill2": if (g.buttonNorth.wasPressedThisFrame) return true; break; case "skill3": if (g.buttonEast.wasPressedThisFrame) return true; break; case "skill4": if (g.dpad.down.wasPressedThisFrame) return true; break; case "ultimate": if (g.rightShoulder.wasPressedThisFrame) return true; break; case "overdrive": if (g.dpad.right.wasPressedThisFrame) return true; break; case "ascend": if (g.dpad.up.wasPressedThisFrame) return true; break; case "heal": if (g.dpad.left.wasPressedThisFrame) return true; break; case "grenade": if (g.leftTrigger.wasPressedThisFrame) return true; break; case "lock": if (g.rightStickButton.wasPressedThisFrame) return true; break; case "grapple": if (g.leftStickButton.wasPressedThisFrame) return true; break; case "shoulder": if (g.selectButton.wasPressedThisFrame) return true; break; case "fly": case "inventory": case "form": case "melee": case "swap": case "dash": case "reload": case "block": case "suit": case "use": if (A(n).WasPressedThisFrame() && A(n).activeControl?.device is Gamepad) return false; break; } }
            return cache.TryGetValue(n, out var a) && a.WasPressedThisFrame();
        }
        public static bool Held(string n) { if (synthetic.Contains(n)) return true; if (Locked || Map == null) return false; if (TouchHeld.Contains(n)) return true; if (combo && (n == "skill1" && Gamepad.current.buttonWest.isPressed || n == "skill2" && Gamepad.current.buttonNorth.isPressed || n == "skill3" && Gamepad.current.buttonEast.isPressed || n == "skill4" && Gamepad.current.dpad.down.isPressed)) return true; return Access.Held(n, cache.TryGetValue(n, out var a) && a.IsPressed()); }
        public static bool Up(string n) { if (Locked || Map == null) return false; if (TouchUp.Contains(n)) return true; return cache.TryGetValue(n, out var a) && a.WasReleasedThisFrame(); }
        /// <summary>Menu keys work even while gameplay input is locked.</summary>
        public static bool Raw(string n) => Map != null && cache.TryGetValue(n, out var a) && a.WasPressedThisFrame() || TouchDown.Contains(n) || syntheticDown.Contains(n);
        public static Vector2 Move { get { if (AutoMove.HasValue) return AutoMove.Value; if (Locked || Map == null) return Vector2.zero; var v = cache["move"].ReadValue<Vector2>()+TouchMove; return Vector2.ClampMagnitude(v, 1); } }
        /// <summary>Look delta in degrees for this frame.</summary>
        public static Vector2 Look
        {
            get
            {
                if (AutoLook.HasValue) return AutoLook.Value*Time.unscaledDeltaTime; if (Locked || Map == null) return Vector2.zero; var m = cache["look"].ReadValue<Vector2>()*.085f*Settings.Sensitivity; var s = cache["stick"].ReadValue<Vector2>(); if (Cursor.lockState != CursorLockMode.Locked && !Application.isMobilePlatform) m = Vector2.zero;
                s *= s.magnitude; m += s*(210*Settings.Sensitivity*Time.unscaledDeltaTime); m += TouchLook; if (Settings.InvertY) m.y = -m.y; return m;
            }
        }
        static readonly HashSet<string> nextDown = new HashSet<string>(), nextUp = new HashSet<string>(), nextAuto = new HashSet<string>(); static void Move_(HashSet<string> from, HashSet<string> to) { foreach (var k in from) to.Add(k); from.Clear(); }
        /// <summary>Touch and scripted presses are collected during a frame and shown to everybody in the next one, whatever the script order.</summary>
        public static void TouchPress(string n) { TouchHeld.Add(n); nextDown.Add(n); } public static void TouchRelease(string n) { TouchHeld.Remove(n); nextUp.Add(n); }
        public static void Frame() { Move_(nextDown, TouchDown); Move_(nextUp, TouchUp); Move_(nextAuto, syntheticDown); Pad = Gamepad.current != null && Gamepad.current.wasUpdatedThisFrame && (Gamepad.current.leftStick.ReadValue().sqrMagnitude > .1f || Gamepad.current.buttonSouth.isPressed) || Pad && !(Keyboard.current != null && Keyboard.current.anyKey.isPressed); Fingers = Touchscreen.current != null && Touchscreen.current.primaryTouch.press.isPressed; if (Fingers) { Touch = true; Pad = false; } }
        /// <summary>A finger is on the screen.</summary>
        public static bool Fingers { get; private set; }
        /// <summary>Somebody is doing something, for the display timeout of phones.</summary>
        public static bool Busy => Fingers || Keyboard.current != null && Keyboard.current.anyKey.isPressed || Gamepad.current != null && Gamepad.current.wasUpdatedThisFrame;
        /// <summary>Let go of everything that is held by touch, when another app comes to the front.</summary>
        public static void Release() { TouchHeld.Clear(); nextDown.Clear(); nextUp.Clear(); TouchMove = TouchLook = Vector2.zero; Access.Release(); }
        public static void EndFrame() { TouchDown.Clear(); TouchUp.Clear(); syntheticDown.Clear(); }

        // Scripted input for the automatic walkthrough.
        public static void Press(string n) => nextAuto.Add(n); public static void Keep(string n, bool on) { if (on) { if (synthetic.Add(n)) nextAuto.Add(n); } else synthetic.Remove(n); } public static void LetGo() { synthetic.Clear(); syntheticDown.Clear(); AutoMove = AutoLook = null; }

        public static string Key(string n)
        {
            if (TouchPad.On && !Hud.Blocking) { TouchPad.Point(n); return TouchPad.Name(n); }
            if (Map == null || !cache.TryGetValue(n, out var a)) return ""; if (Pad) { string c = n == "skill1" ? "LB+X" : n == "skill2" ? "LB+Y" : n == "skill3" ? "LB+B" : n == "skill4" ? "LB+Down" : n == "ultimate" ? "LB+RB" : n == "overdrive" ? "LB+Right" : n == "ascend" ? "LB+Up" : n == "grapple" ? "LB+L3" : n == "shoulder" ? "LB+View" : null; if (c != null) return c; }
            for (int i = 0; i < a.bindings.Count; i++) { bool g = a.bindings[i].effectivePath.StartsWith("<Gamepad>"); if (g == Pad) { string shown = a.GetBindingDisplayString(i, InputBinding.DisplayStringOptions.DontIncludeInteractions); return Pad ? shown : KeyNames.Of(a.bindings[i].effectivePath, shown); } } return a.GetBindingDisplayString(0);
        }
        static InputActionRebindingExtensions.RebindingOperation op;
        public static void Rebind(string n, Action done)
        {
            op?.Dispose(); var a = cache[n]; Map.Disable(); op = a.PerformInteractiveRebinding(0).WithControlsExcluding("<Mouse>/position").WithControlsExcluding("<Mouse>/delta").WithCancelingThrough("<Keyboard>/escape").OnMatchWaitForAnother(.05f).OnComplete(o => End()).OnCancel(o => End()); op.Start();
            void End() { op?.Dispose(); op = null; Map.Enable(); Prefs.SetString("nexus.bindings", Map.SaveBindingOverridesAsJson()); Prefs.Save(); done?.Invoke(); }
        }
        public static void ResetBindings() { Map.RemoveAllBindingOverrides(); Prefs.DeleteKey("nexus.bindings"); }
        public static string Conflict(string n) { string p = cache[n].bindings[0].effectivePath; foreach (var r in Rebindable) if (r.id != n && cache[r.id].bindings[0].effectivePath == p) return r.label; return null; }
        public static void Rumble(float low, float high, float time) { if (!Settings.Vibration) return; if (Touch && !Pad) Device.Rumble(low, high, time); if (Gamepad.current != null && Pad) { Gamepad.current.SetMotorSpeeds(low, high); rumbleEnd = Time.unscaledTime+time; } }
        static float rumbleEnd; public static void RumbleTick() { if (rumbleEnd > 0 && Time.unscaledTime > rumbleEnd) { rumbleEnd = 0; Gamepad.current?.ResetHaptics(); } }
    }
}
