using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Nexus
{
    /// <summary>
    /// All input in one place: keyboard and mouse, gamepad and touch. Everybody asks here, in the frame the button is pressed in. Which key does what, and how the
    /// player changes it, is in Bindings.cs.
    /// </summary>
    public static partial class Controls
    {
        public static InputActionMap Map;
        static readonly Dictionary<string, InputAction> cache = new Dictionary<string, InputAction>();

        /// <summary>The device used last: a pad, or keyboard and mouse. Decides which button names are shown.</summary>
        public static bool Pad { get; private set; }
        public static bool Touch;
        static bool locked;
        static int freed = -1;
        /// <summary>Closed while a menu, a talk or a film is on. Closing lets go of everything that was switched on or held by a finger.</summary>
        public static bool Locked
        {
            get => locked;
            set
            {
                if (value == locked) return;
                locked = value;
                if (value) Release();
                else freed = Time.frameCount;
            }
        }
        public static Vector2 TouchMove, TouchLook;
        public static readonly HashSet<string> TouchHeld = new HashSet<string>(), TouchDown = new HashSet<string>(), TouchUp = new HashSet<string>();
        static readonly HashSet<string> synthetic = new HashSet<string>(), syntheticDown = new HashSet<string>();
        static readonly HashSet<string> nextDown = new HashSet<string>(), nextUp = new HashSet<string>(), nextAuto = new HashSet<string>();
        public static Vector2? AutoMove, AutoLook;

        static void Clear()
        {
            cache.Clear();
            TouchHeld.Clear();
            TouchDown.Clear();
            TouchUp.Clear();
            nextDown.Clear();
            nextUp.Clear();
            nextAuto.Clear();
            synthetic.Clear();
            syntheticDown.Clear();
            AutoMove = AutoLook = null;
            TouchMove = TouchLook = Vector2.zero;
            locked = false;
            Touch = Device.Handheld;
        }
        /// <summary>Nothing stays pressed: switched buttons, fingers, vibration. For menus, films, vehicles, a defeat and when the window loses the focus.</summary>
        public static void Release()
        {
            Access.Release();
            TouchHeld.Clear();
            nextDown.Clear();
            TouchMove = TouchLook = Vector2.zero;
            Quiet();
        }

        // ---- buttons
        /// <summary>The left shoulder button together with another one reaches the powers on a pad.</summary>
        static bool Combo => Gamepad.current != null && Gamepad.current.leftShoulder.isPressed;
        static bool ComboDown(Gamepad g, string n)
        {
            switch (n)
            {
                case "skill1": return g.buttonWest.wasPressedThisFrame;
                case "skill2": return g.buttonNorth.wasPressedThisFrame;
                case "skill3": return g.buttonEast.wasPressedThisFrame;
                case "skill4": return g.dpad.down.wasPressedThisFrame;
                case "ultimate": return g.rightShoulder.wasPressedThisFrame;
                case "overdrive": return g.dpad.right.wasPressedThisFrame;
                case "ascend": return g.dpad.up.wasPressedThisFrame;
                case "heal": return g.dpad.left.wasPressedThisFrame;
                case "grenade": return g.leftTrigger.wasPressedThisFrame;
                case "lock": return g.rightStickButton.wasPressedThisFrame;
                case "grapple": return g.leftStickButton.wasPressedThisFrame;
                case "shoulder": return g.selectButton.wasPressedThisFrame;
                default: return false;
            }
        }
        /// <summary>What a button does alone is off while it is part of a combination.</summary>
        static bool Covered(string n)
        {
            switch (n)
            {
                case "fly": case "inventory": case "form": case "melee": case "swap": case "dash": case "reload": case "block": case "suit": case "use": case "down":
                    return cache.TryGetValue(n, out var a) && a.WasPressedThisFrame() && a.activeControl?.device is Gamepad;
                default: return false;
            }
        }
        /// <summary>While the wheel of the forms is open, only its own keys and the way go on.</summary>
        static bool Choosing(string n) => FormWheel.Shown && n != "suit" && n != "beings" && n != "jump" && n != "boost" && n != "pause";
        static bool Pressed(string n) => cache.TryGetValue(n, out var a) && a.WasPressedThisFrame();

        public static bool Down(string n)
        {
            if (syntheticDown.Contains(n)) return true;
            // The press that closed a menu or a film is used up, it must not make the hero jump as well.
            if (locked || Map == null || freed == Time.frameCount || Choosing(n)) return false;
            if (TouchDown.Contains(n)) return true;
            if (Combo)
            {
                if (ComboDown(Gamepad.current, n)) return true;
                if (Covered(n)) return false;
            }
            return Pressed(n);
        }
        public static bool Held(string n)
        {
            if (synthetic.Contains(n)) return true;
            if (locked || Map == null || Choosing(n)) return false;
            if (TouchHeld.Contains(n)) return true;
            if (Combo)
            {
                var g = Gamepad.current;
                if (n == "skill1" && g.buttonWest.isPressed || n == "skill2" && g.buttonNorth.isPressed || n == "skill3" && g.buttonEast.isPressed || n == "skill4" && g.dpad.down.isPressed) return true;
            }
            return Access.Held(n, cache.TryGetValue(n, out var a) && a.IsPressed());
        }
        public static bool Up(string n)
        {
            if (locked || Map == null) return false;
            return TouchUp.Contains(n) || cache.TryGetValue(n, out var a) && a.WasReleasedThisFrame();
        }
        /// <summary>Menu keys work even while gameplay input is locked.</summary>
        public static bool Raw(string n) => Map != null && Pressed(n) || TouchDown.Contains(n) || syntheticDown.Contains(n);

        // ---- sticks and mouse
        public static Vector2 Move
        {
            get
            {
                if (AutoMove.HasValue) return AutoMove.Value;
                if (locked || Map == null) return Vector2.zero;
                return Vector2.ClampMagnitude(cache["move"].ReadValue<Vector2>()+TouchMove, 1);
            }
        }
        /// <summary>Seconds a look stick has been at its edge: a long turn becomes quicker, small corrections stay fine.</summary>
        static float edge;
        /// <summary>Look delta in degrees for this frame. The mouse gives a way, a stick a speed.</summary>
        public static Vector2 Look
        {
            get
            {
                if (AutoLook.HasValue) return AutoLook.Value*Cam.Step;
                if (locked || Map == null || FormWheel.Shown) return Vector2.zero;
                Vector2 m = Vector2.zero;
                if (Cursor.lockState == CursorLockMode.Locked || Application.isMobilePlatform) m = cache["look"].ReadValue<Vector2>()*(.085f*Settings.Sensitivity);
                var s = cache["stick"].ReadValue<Vector2>();
                float x = s.x, y = s.y;
                Stick.Shape(ref x, ref y, 0, 1.8f);
                m += new Vector2(x, y*.8f)*(210*Settings.PadSpeed*(1+.45f*Mathf.Clamp01((edge-.25f)*2.5f))*Cam.Step);
                m += TouchLook;   // degrees already, TouchPad knows how large the display is
                if (Settings.InvertY) m.y = -m.y;
                return m;
            }
        }

        /// <summary>Stick, mouse and three buttons for the free camera, which flies while the game stands still and everything else is locked.</summary>
        public static void Pilot(out Vector2 look, out Vector2 move, out float up, out bool fast, out bool lens)
        {
            bool shut = locked;
            locked = false;
            look = Look;
            move = Move;
            up = (Held("jump") ? 1 : 0)-(Held("down") ? 1 : 0);
            fast = Held("boost");
            lens = Held("aim");
            locked = shut;
        }

        // ---- once per frame
        /// <summary>Touch and scripted presses are collected during a frame and shown to everybody in the next one, whatever the script order.</summary>
        public static void TouchPress(string n)
        {
            TouchHeld.Add(n);
            nextDown.Add(n);
        }
        public static void TouchRelease(string n)
        {
            TouchHeld.Remove(n);
            nextUp.Add(n);
        }
        static void Hand(HashSet<string> from, HashSet<string> to)
        {
            foreach (var k in from) to.Add(k);
            from.Clear();
        }
        public static void Frame()
        {
            Hand(nextDown, TouchDown);
            Hand(nextUp, TouchUp);
            Hand(nextAuto, syntheticDown);
            Watch();
            bool far = Map != null && cache["stick"].ReadValue<Vector2>().sqrMagnitude > .9f;
            edge = far ? edge+Cam.Step : 0;
        }
        public static void EndFrame()
        {
            TouchDown.Clear();
            TouchUp.Clear();
            syntheticDown.Clear();
        }

        /// <summary>Which device is in use. A stick that only trembles does not count, and neither does a mouse on a shaking table.</summary>
        static void Watch()
        {
            if (Device.Fingers)
            {
                Touch = true;
                Pad = false;
                return;
            }
#if !NEXUS_SIM
            var g = Gamepad.current;
            if (g == null) Pad = false;
            bool keys = Keyboard.current != null && Keyboard.current.anyKey.wasPressedThisFrame;
            var m = Mouse.current;
            if (m != null && !Device.Handheld) keys |= m.delta.ReadValue().sqrMagnitude > 9 || m.leftButton.wasPressedThisFrame || m.rightButton.wasPressedThisFrame || m.middleButton.wasPressedThisFrame || m.scroll.ReadValue().sqrMagnitude > .01f;
            bool pad = g != null && g.wasUpdatedThisFrame && Used(g);
            if (keys) Pad = false;
            else if (pad) Pad = true;
            // Computers with a touch screen: the buttons on the screen go away as soon as something else is used.
            if ((keys || pad) && !Device.Handheld) Touch = false;
#endif
        }
#if !NEXUS_SIM
        static bool Used(Gamepad g)
        {
            const float Moved = .16f;
            return g.leftStick.ReadValue().sqrMagnitude > Moved || g.rightStick.ReadValue().sqrMagnitude > Moved || g.leftTrigger.ReadValue() > .35f || g.rightTrigger.ReadValue() > .35f || g.dpad.ReadValue().sqrMagnitude > .1f
                || g.buttonSouth.isPressed || g.buttonEast.isPressed || g.buttonWest.isPressed || g.buttonNorth.isPressed || g.leftShoulder.isPressed || g.rightShoulder.isPressed
                || g.leftStickButton.isPressed || g.rightStickButton.isPressed || g.startButton.isPressed || g.selectButton.isPressed;
        }
#endif
        /// <summary>Settings that the devices themselves need to know. Called whenever settings change.</summary>
        public static void Tune()
        {
#if !NEXUS_SIM
            var s = InputSystem.settings;
            if (Mathf.Abs(s.defaultDeadzoneMin-Settings.DeadZone) > .001f) s.defaultDeadzoneMin = Settings.DeadZone;
            if (Mathf.Abs(s.defaultDeadzoneMax-Stick.Full) > .001f) s.defaultDeadzoneMax = Stick.Full;
#endif
            if (!Settings.Vibration) Quiet();
        }

        // ---- scripted input for the automatic walkthrough
        public static void Press(string n) => nextAuto.Add(n);
        public static void Keep(string n, bool on)
        {
            if (!on) synthetic.Remove(n);
            else if (synthetic.Add(n)) nextAuto.Add(n);
        }
        public static void LetGo()
        {
            synthetic.Clear();
            syntheticDown.Clear();
            nextAuto.Clear();
            AutoMove = AutoLook = null;
        }

        // ---- vibration
        static float rumbleEnd, rumbleLow, rumbleHigh;
        /// <summary>A weak pulse never cuts a strong one short.</summary>
        public static void Rumble(float low, float high, float time)
        {
            if (Touch && !Pad && !locked && Settings.Vibration && Settings.Vibes > 0) { Device.Rumble(low*Settings.Vibes, high*Settings.Vibes, time); return; }
            if (!Settings.Vibration || Settings.Vibes <= 0 || !Pad || Gamepad.current == null || locked) return;
            low = Mathf.Clamp01(low*Settings.Vibes);
            high = Mathf.Clamp01(high*Settings.Vibes);
            bool on = rumbleEnd > Time.unscaledTime;
            rumbleLow = on ? Mathf.Max(rumbleLow, low) : low;
            rumbleHigh = on ? Mathf.Max(rumbleHigh, high) : high;
            Gamepad.current.SetMotorSpeeds(rumbleLow, rumbleHigh);
            rumbleEnd = Mathf.Max(rumbleEnd, Time.unscaledTime+time);
        }
        public static void RumbleTick() { if (rumbleEnd > 0 && Time.unscaledTime > rumbleEnd) Quiet(); } /// <summary>The keys page waits for a key.</summary>
        static void Quiet()
        {
            if (rumbleEnd <= 0) return;
            rumbleEnd = 0;
            Gamepad.current?.ResetHaptics();
        }
    }
}
