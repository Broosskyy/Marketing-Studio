#if UNITY_ANDROID && !UNITY_EDITOR && !NEXUS_SIM
#define PHONE
#endif
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Nexus
{
    /// <summary>
    /// The phone or tablet the game runs on: start options, size of a finger, safe area, frame rates, heat, battery, memory warnings, back button, vibration.
    /// On Windows everything answers neutrally. With -nexus-phone phone|small|tablet a Windows build behaves like a handheld of that shape,
    /// so that layouts and limits can be tested without one. That is a test of the layout, not of a phone's speed.
    /// </summary>
    public static class Device
    {
        /// <summary>Shape of a pretended device: pixels, pixels per dp, cutout on the left in pixels.</summary>
        public sealed class Shape { public string Id; public int W, H; public float Density, Cutout; public int Refresh = 60, Memory = 5600, Cores = 8, Clock = 2400; }
        public static readonly Shape[] Shapes =
        {
            new Shape { Id = "phone", W = 2400, H = 1080, Density = 2.8125f, Cutout = 96, Refresh = 120, Memory = 7400, Clock = 2800 },
            new Shape { Id = "small", W = 1600, H = 720, Density = 2, Refresh = 60, Memory = 3700, Clock = 2000 },
            new Shape { Id = "tablet", W = 2560, H = 1600, Density = 2, Refresh = 90, Memory = 7400, Clock = 2600 },
        };
        /// <summary>Set while a Windows build pretends to be a handheld.</summary>
        public static Shape Pretended { get; private set; }

        /// <summary>Phone, tablet or a pretended one. Decides limits, profiles and layouts.</summary>
        public static bool Handheld { get; private set; }
        /// <summary>A handheld whose screen is lower than 600 dp: menus need larger parts than on a tablet or a monitor.</summary>
        public static bool Small => Handheld && Screen.height/Density < 600;
        public static readonly HeatGuard Guard = new HeatGuard();
        static string[] args;

        // ---- start options
        /// <summary>
        /// Options the program was started with, never null. Android has none, there the text extra "unity" of the start call is read as well:
        /// adb shell am start -n works.meridian.nexusascension/com.unity3d.player.UnityPlayerActivity -e unity "-nexus-walk -nexus-part touch"
        /// </summary>
        public static string[] Args
        {
            get
            {
                if (args != null) return args;
                var l = new List<string>();
                try { var own = Environment.GetCommandLineArgs(); if (own != null) l.AddRange(own); }
                catch (Exception) { }   // not offered on every platform
                l.AddRange(Nexus.Handheld.Split(Extra("unity")));
                return args = l.ToArray();
            }
        }
        public static bool Has(string option) => Array.IndexOf(Args, option) >= 0;
        /// <summary>The word after an option, or null.</summary>
        public static string After(string option)
        {
            int i = Array.IndexOf(Args, option);
            return i >= 0 && i+1 < Args.Length ? Args[i+1] : null;
        }

        // ---- start
        public static void Create()
        {
            string shape = Application.isMobilePlatform ? null : After("-nexus-phone");
            Pretended = shape == null ? null : Array.Find(Shapes, s => s.Id == shape) ?? Shapes[0];
            Handheld = Application.isMobilePlatform || Pretended != null;
            if (!Handheld) return;
            Measure();
            Class = Pretended != null ? Nexus.Handheld.Class(Pretended.Memory, Pretended.Cores, Pretended.Clock) : Real();
            next = 6;
            if (Application.isMobilePlatform) Turn();
            else Shaped();
#if !NEXUS_SIM
            Application.lowMemory -= Low;
            Application.lowMemory += Low;
#endif
            Debug.Log($"Nexus: handheld {Class}, {Screen.width}x{Screen.height}, {Density:0.00} pixels per dp, up to {Refresh} Hz, {SystemInfo.systemMemorySize} MB, {SystemInfo.graphicsDeviceName} ({SystemInfo.graphicsDeviceType})");
        }
        static PhoneClass Real()
        {
            int clock = 0;
#if !NEXUS_SIM
            clock = SystemInfo.processorFrequency;
#endif
            return Nexus.Handheld.Class(SystemInfo.systemMemorySize, SystemInfo.processorCount, clock);
        }
        public static PhoneClass Class { get; private set; } = PhoneClass.Middle;

        /// <summary>Both landscape directions follow the hand, unless the owner locked the rotation.</summary>
        static void Turn()
        {
#if !NEXUS_SIM
            Screen.autorotateToPortrait = Screen.autorotateToPortraitUpsideDown = false;
            Screen.autorotateToLandscapeLeft = Screen.autorotateToLandscapeRight = true;
#endif
            Screen.orientation = ScreenOrientation.AutoRotation;
        }

        /// <summary>The window gets the shape of the pretended display, as large as it fits on a monitor of 1920x1200.</summary>
        static void Shaped()
        {
            float k = Mathf.Min(1, Mathf.Min(1800f/Pretended.W, 1100f/Pretended.H));
            Screen.SetResolution(Mathf.RoundToInt(Pretended.W*k), Mathf.RoundToInt(Pretended.H*k), FullScreenMode.Windowed);
        }

        // ---- size
        static int wide, high;
        static float density = 1;
        /// <summary>Pixels per dp. A dp is about a 160th of an inch, the owner's setting for the display size is part of it.</summary>
        public static float Density => Pretended != null ? Pretended.Density*Screen.height/Pretended.H : density;
        /// <summary>Highest refresh rate the display offers.</summary>
        public static int Refresh { get; private set; } = 60;

        static void Measure()
        {
            if (Pretended != null) { Refresh = Pretended.Refresh; return; }
            float d = Screen.dpi > 0 ? Screen.dpi/160 : 2;
#if PHONE
            Try("display", () =>
            {
                using (var a = Activity()) using (var r = a.Call<AndroidJavaObject>("getResources")) using (var m = r.Call<AndroidJavaObject>("getDisplayMetrics")) d = m.Get<float>("density");
            });
#endif
            density = Mathf.Clamp(d, Mathf.Min(Screen.width, Screen.height)/1400f, Mathf.Min(Screen.width, Screen.height)/300f);
#if !NEXUS_SIM
            double best = Screen.currentResolution.refreshRateRatio.value;
            foreach (var r in Screen.resolutions) best = Math.Max(best, r.refreshRateRatio.value);
            Refresh = best > 20 ? (int)Math.Round(best) : 60;
#endif
        }

        /// <summary>Part of the screen without cutouts, in pixels from the lower left corner.</summary>
        public static Rect Safe
        {
            get
            {
                if (Pretended == null) return Screen.safeArea;
                float cut = Pretended.Cutout*Screen.width/Pretended.W;
                return new Rect(cut, 0, Screen.width-cut, Screen.height);
            }
        }

        // ---- speed
        /// <summary>Frame rate in use for a wish of the player. 0 means as fast as the display. Heat lowers it.</summary>
        public static int Cap(int wish) => Handheld ? Guard.Cap(wish, Refresh) : wish;
        public static float Scale => Handheld ? Guard.Scale : 1;
        public static float Sparks => Handheld ? Guard.Sparks : 1;
        public static int Textures => Handheld ? Guard.Textures : 0;
        public static int MaxLevel(int limit) => Handheld ? Guard.MaxLevel(limit) : limit;

        static float next, idle, told = -999, headroomWait;
        static float headroom = float.NaN;
        static int status = -1;
        /// <summary>Last readings for the measurement panel: status of the system and forecast.</summary>
        public static int Status => status;
        public static float Headroom => headroom;

        /// <summary>Once per frame from Game. Asks the system only every five seconds.</summary>
        public static void Tick(float dt)
        {
            if (!Handheld) return;
            Awake(dt);
            // Folded open, split screen, or the first frame after the window got its shape: everything that counts in dp is fitted again.
            if (Screen.width != wide || Screen.height != high)
            {
                bool first = wide == 0;
                wide = Screen.width;
                high = Screen.height;
                if (!first) Settings.Apply();
            }
            if ((next -= dt) > 0) return;
            next = 5;
            Read();
            if (Guard.Feed(status, headroom, 5)) React();
        }
        static void Read()
        {
#if PHONE
            if (sdk == 0) Try("version", () => { using (var v = new AndroidJavaClass("android.os.Build$VERSION")) sdk = v.GetStatic<int>("SDK_INT"); });
            if (sdk < 29) return;
            Try("heat", () =>
            {
                if (power == null) using (var a = Activity()) power = a.Call<AndroidJavaObject>("getSystemService", "power");
                status = power.Call<int>("getCurrentThermalStatus");
                headroomWait -= 5;
                if (sdk < 30 || headroomWait > 0) return;
                headroomWait = 15;   // asked more often than every ten seconds it answers NaN
                headroom = power.Call<float>("getThermalHeadroom", 10);
            });
#endif
        }
        /// <summary>Readings from a test instead of a sensor.</summary>
        public static void Pretend(int s, float room, float seconds)
        {
            status = s;
            headroom = room;
            if (Guard.Feed(s, room, seconds)) React();
        }
        static void React()
        {
            Debug.Log($"Nexus: heat {Guard.Now} (status {status}, forecast {headroom:0.00})");
            Settings.Apply();
            if (Guard.Now < HeatGuard.Step.Hot || Time.unscaledTime-told < 300) return;
            told = Time.unscaledTime;
            Hud.Note("The device is getting warm. Picture and speed are reduced for a while.");
        }

        /// <summary>The system is short of memory: give back what can be loaded again, before it closes the game.</summary>
        public static void Low()
        {
            bool less = Guard.LowMemory();
            Debug.LogWarning($"Nexus: memory is short, textures {Guard.Textures}, levels {Guard.Memory}");
            Game.Save();
            if (less) Settings.Apply();
            Resources.UnloadUnusedAssets();
            GC.Collect();
        }

        /// <summary>A finger is on the screen.</summary>
        public static bool Fingers => Touchscreen.current != null && Touchscreen.current.primaryTouch.press.isPressed;
        static bool Busy => Fingers || Keyboard.current != null && Keyboard.current.anyKey.isPressed || Gamepad.current != null && Gamepad.current.wasUpdatedThisFrame;
        /// <summary>The display stays on while somebody plays. In a menu that nobody touches for three minutes the system may switch it off.</summary>
        static void Awake(float dt)
        {
            idle = Busy ? 0 : idle+dt;
            int want = idle > 180 && (Game.Paused || Game.State != Mode.Play) ? -2 : SleepTimeout.NeverSleep;   // -2: as set in the system
            if (Screen.sleepTimeout != want) Screen.sleepTimeout = want;
        }

        // ---- leaving and coming back
        /// <summary>Another app is in front. Nothing may stay pressed, and the fight waits.</summary>
        public static void Pause(bool away)
        {
            if (!Handheld) return;
            Controls.Release();
            if (TouchPad.I) TouchPad.I.Drop();
            if (!away) { next = 1; return; }
            if (Game.State == Mode.Play && !NetPlay.Active && !Cam.Directing && !Hud.Blocking && !Showroom.Inside) Hud.Open("pause", null);
        }
        /// <summary>Back on the first screen: the game goes to the background like every other app, it is not closed.</summary>
        public static void Leave()
        {
#if PHONE
            Game.Save();
            Try("leave", () => { using (var a = Activity()) a.Call<bool>("moveTaskToBack", true); });
#endif
        }

        // ---- vibration
        static float quiet;
        /// <summary>A light tick under a finger.</summary>
        public static void Tap() => Shake(12, 70);
        /// <summary>The same values a controller gets.</summary>
        public static void Rumble(float low, float high, float time) => Shake(Mathf.Clamp((int)(time*1000*.6f), 12, 90), Mathf.Clamp((int)(Mathf.Max(low, high)*210), 40, 230));
        static void Shake(int ms, int strength)
        {
            if (!Handheld || !Settings.Vibration || Time.unscaledTime < quiet) return;
            quiet = Time.unscaledTime+.05f;
            Shakes++;
#if PHONE
            Try("vibration", () =>
            {
                if (motor == null) using (var a = Activity()) motor = a.Call<AndroidJavaObject>("getSystemService", "vibrator");
                using (var e = new AndroidJavaClass("android.os.VibrationEffect")) using (var one = e.CallStatic<AndroidJavaObject>("createOneShot", (long)ms, strength)) motor.Call("vibrate", one);
            });
#endif
        }
        /// <summary>Counted for the test bot, which has nothing to feel.</summary>
        public static int Shakes { get; private set; }

        // ---- edges
        /// <summary>Asks the system not to read swipes at the given places as "back". Pixels from the lower left corner. Android grants 200 dp per side.</summary>
        public static void KeepEdges(params Rect[] areas)
        {
#if PHONE
            if (sdk < 29) return;
            int height = Screen.height;
            Try("edges", () =>
            {
                var a = Activity();
                a.Call("runOnUiThread", new AndroidJavaRunnable(() => Try("edges", () =>
                {
                    using (a) using (var w = a.Call<AndroidJavaObject>("getWindow")) using (var v = w.Call<AndroidJavaObject>("getDecorView")) using (var l = new AndroidJavaObject("java.util.ArrayList"))
                    {
                        foreach (var r in areas) using (var j = new AndroidJavaObject("android.graphics.Rect", (int)r.xMin, height-(int)r.yMax, (int)r.xMax, height-(int)r.yMin)) l.Call<bool>("add", j);
                        v.Call("setSystemGestureExclusionRects", l);
                    }
                })));
            });
#endif
        }

        // ---- Android
        static string Extra(string name)
        {
            string s = null;
#if PHONE
            Try("options", () => { using (var a = Activity()) using (var i = a.Call<AndroidJavaObject>("getIntent")) s = i.Call<string>("getStringExtra", name); });
#endif
            return s;
        }
#if PHONE
        static AndroidJavaObject power, motor;
        static int sdk;
        static readonly HashSet<string> broken = new HashSet<string>();
        static AndroidJavaObject Activity() { using (var u = new AndroidJavaClass("com.unity3d.player.UnityPlayer")) return u.GetStatic<AndroidJavaObject>("currentActivity"); }
        /// <summary>A system call that a maker has changed or removed must not stop the game. It is reported once and not asked again.</summary>
        static void Try(string what, Action act)
        {
            if (broken.Contains(what)) return;
            try { act(); }
            catch (Exception e) { broken.Add(what); Debug.LogWarning($"Nexus: Android does not answer ({what}): {e.Message}"); }
        }
#endif
    }
}
