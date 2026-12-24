using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Nexus
{
    /// <summary>Stored settings. A scripted test run starts from the defaults and keeps changes in memory, so that it never touches the player's own settings.</summary>
    public static class Prefs
    {
        static readonly bool scripted = Device.Has("-nexus-walk");
        static readonly Dictionary<string, object> memory = new Dictionary<string, object>();

        static T Get<T>(string k, T d) => memory.TryGetValue(k, out var v) && v is T t ? t : d;
        public static int GetInt(string k, int d) => scripted ? Get(k, d) : PlayerPrefs.GetInt(k, d);
        public static float GetFloat(string k, float d) => scripted ? Get(k, d) : PlayerPrefs.GetFloat(k, d);
        public static string GetString(string k, string d) => scripted ? Get(k, d) : PlayerPrefs.GetString(k, d);
        public static void SetInt(string k, int v) { if (scripted) memory[k] = v; else PlayerPrefs.SetInt(k, v); }
        public static void SetFloat(string k, float v) { if (scripted) memory[k] = v; else PlayerPrefs.SetFloat(k, v); }
        public static void SetString(string k, string v) { if (scripted) memory[k] = v; else PlayerPrefs.SetString(k, v); }
        public static void DeleteKey(string k) { if (scripted) memory.Remove(k); else PlayerPrefs.DeleteKey(k); }
        public static void Save() { if (!scripted) PlayerPrefs.Save(); }
    }

    public enum Saver { Off, Auto, On }

    /// <summary>
    /// User settings. Stored in PlayerPrefs, applied live.
    ///
    /// For the settings screen:
    ///   Level 0..6 with LevelNames, up to Profiles.Limit. Setting it by hand turns Auto off, call Pick(level).
    ///   Auto        adjusts render scale and level by frame time (AutoQuality)
    ///   Battery     Off, Auto, On: phones only, 30 frames and at most Low while it is active (Saving)
    ///   Resolution  index into Resolutions, 0 = as the desktop. Desktop builds only, see CanResize
    ///   Scale       player's render scale .5 to 1.5 on top of the profile, Internal shows the result in pixels
    ///   FrameCap    0 = v-sync. PerfPanel shows the small measurement panel (F3)
    /// Quality and Names are the old five steps. Code that indexes an array of five may keep using Quality.
    /// </summary>
    public static class Settings
    {
        public static readonly string[] Names = { "Low", "Medium", "High", "Ultra", "Cinematic" };
        public static readonly string[] LevelNames = Array.ConvertAll(Profiles.All, p => p.Name);
        public static readonly string[] Resolutions = { "Desktop", "720p", "900p", "1080p", "1440p", "4K" };
        static readonly int[] heights = { 0, 720, 900, 1080, 1440, 2160 };

        public static int Level = Profiles.High, Resolution;
        public static bool Auto = true, PerfPanel, GpuDriven;
        public static Saver Battery = Saver.Auto;
        /// <summary>Old quality step 0..4, derived from the level.</summary>
        public static int Quality { get => Profiles.All[Level].Tier; set => Pick(Profiles.FromOld(value)); }

        public static int FrameCap, Difficulty = 1;
        public static float Sensitivity = 1, Fov = 68, Volume = 1, Music = .55f, Effects = .9f, Shake = 1, UiScale = 1, Scale = 1, Brightness = 1;
        /// <summary>Look speed of the pad and of a finger, factors on both and on the mouse while aiming and through a scope.</summary>
        public static float PadSpeed = 1, TouchSpeed = 1, AimSpeed = 1, ZoomSpeed = 1;
        /// <summary>Radius of a stick without effect, strength of the vibration.</summary>
        public static float DeadZone = .125f, Vibes = 1;
        /// <summary>Distance of the camera: 0 near, 1 normal, 2 far. AutoFollow: 0 off, 1 gentle, 2 strong, for pad and touch.</summary>
        public static int CamDistance = 1, AutoFollow;
        public static bool InvertY, Vibration = true, Subtitles = true, Blur = true, Numbers = true, Contrast;
        /// <summary>Scale of the damage figures. Off is the flag Numbers.</summary>
        public static float NumberScale = 1;
        public static float EnemyDamage => Challenge.Of(Difficulty).EnemyDamage;
        public static bool Mobile => Device.Handheld;
        public static event Action Applied;

        /// <summary>Factor of the automatic adjustment, 1 when it is off.</summary>
        public static float Dynamic = 1;
        /// <summary>True while the battery saver limits the picture.</summary>
        public static bool Saving { get; private set; }
        public static bool CanResize => !Device.Handheld && Application.platform != RuntimePlatform.WebGLPlayer;
        static int shownResolution = -1;

        // ---- store
        static float F(string k, float d) => Prefs.GetFloat("nexus."+k, d);
        static bool B(string k, bool d) => Prefs.GetInt("nexus."+k, d ? 1 : 0) == 1;

        /// <summary>The Fold difficulty needs a story that has reached the end of act one. Settings are shared by all saves, so a new game falls back to Hard.</summary>
        public static void Fit() { if (Difficulty > 2 && !Director.FoldOpen) Difficulty = 2; }

        public static void Load()
        {
            Level = LoadLevel();
            Auto = B("auto", true);
            Battery = (Saver)Mathf.Clamp(Prefs.GetInt("nexus.battery", (int)Saver.Auto), 0, 2);
            Resolution = Mathf.Clamp(Prefs.GetInt("nexus.resolution", 0), 0, heights.Length-1);
            PerfPanel = B("panel", false);
            GpuDriven = B("gpudriven", false);
            Difficulty = Mathf.Clamp(Prefs.GetInt("nexus.difficulty", 1), 0, Challenge.All.Length-1);
            Fit();
            FrameCap = Mathf.Clamp(Prefs.GetInt("nexus.cap", Mobile ? Handheld.Rate(Device.Class) : 0), 0, 1000);
            Sensitivity = F("sens", 1);
            PadSpeed = F("padspeed", Sensitivity);              // up to 0.2.4 one value served all devices
            TouchSpeed = F("touchspeed", Sensitivity);
            AimSpeed = F("aimspeed", 1);
            ZoomSpeed = F("zoomspeed", 1);
            DeadZone = Mathf.Clamp(F("deadzone", .125f), .02f, .5f);
            Vibes = Mathf.Clamp01(F("vibes", 1));
            CamDistance = Mathf.Clamp(Prefs.GetInt("nexus.camdistance", 1), 0, 2);
            AutoFollow = Mathf.Clamp(Prefs.GetInt("nexus.autofollow", 0), 0, 2);
            Fov = F("fov", 68);
            Volume = F("volume", 1);
            Music = F("music", .55f);
            Effects = F("effects", .9f);
            Shake = F("shake", 1);
            Brightness = Mathf.Clamp(F("brightness", 1), .7f, 1.5f);
            UiScale = F("ui", 1);
            Scale = Mathf.Clamp(F("scale", 1), .5f, 1.5f);
            InvertY = B("invert", false);
            Vibration = B("vibration", true);
            Subtitles = B("subtitles", true);
            Blur = B("blur", true);
            Numbers = B("numbers", true);
            NumberScale = Mathf.Clamp(F("numberscale", 1), .5f, 2);
            Contrast = B("contrast", false);
            Access.Load();
            Dynamic = 1;
            shownResolution = 0;   // the window starts as the player left it, only a chosen size changes it
            Walkthrough.Options();
            Apply();
        }

        /// <summary>New key first, then the old five steps, then detection. The old key is never removed.</summary>
        static int LoadLevel()
        {
            int level = Prefs.GetInt("nexus.level", -1);
            if (level < 0)
            {
                int old = Prefs.GetInt("nexus.quality", -1);
                level = old >= 0 ? Profiles.FromOld(old) : Profiles.Detect();
            }
            return Mathf.Clamp(level, 0, Profiles.Limit);
        }

        public static void Save()
        {
            Prefs.SetInt("nexus.level", Level);
            Prefs.SetInt("nexus.quality", Quality);
            Prefs.SetInt("nexus.battery", (int)Battery);
            Prefs.SetInt("nexus.resolution", Resolution);
            Prefs.SetInt("nexus.cap", FrameCap);
            Prefs.SetInt("nexus.difficulty", Difficulty);
            Prefs.SetInt("nexus.camdistance", CamDistance);
            Prefs.SetInt("nexus.autofollow", AutoFollow);
            var numbers = new Dictionary<string, float> { { "sens", Sensitivity }, { "padspeed", PadSpeed }, { "touchspeed", TouchSpeed }, { "aimspeed", AimSpeed }, { "zoomspeed", ZoomSpeed }, { "deadzone", DeadZone }, { "vibes", Vibes }, { "fov", Fov }, { "volume", Volume }, { "music", Music }, { "effects", Effects }, { "shake", Shake }, { "ui", UiScale }, { "scale", Scale }, { "brightness", Brightness }, { "numberscale", NumberScale } };
            foreach (var n in numbers) Prefs.SetFloat("nexus."+n.Key, n.Value);
            var flags = new Dictionary<string, bool> { { "invert", InvertY }, { "vibration", Vibration }, { "subtitles", Subtitles }, { "blur", Blur }, { "numbers", Numbers }, { "contrast", Contrast }, { "auto", Auto }, { "panel", PerfPanel }, { "gpudriven", GpuDriven } };
            foreach (var f in flags) Prefs.SetInt("nexus."+f.Key, f.Value ? 1 : 0);
            Access.Save();
            Prefs.Save();
            Apply();
        }

        // ---- picture
        /// <summary>The player chooses a level. Automatic adjustment stays off until it is switched on again.</summary>
        public static void Pick(int level)
        {
            Level = Mathf.Clamp(level, 0, Profiles.Limit);
            Auto = false;
            Dynamic = 1;
        }

        /// <summary>Go back to detection and automatic adjustment.</summary>
        public static void Automatic()
        {
            Level = Profiles.Detect();
            Auto = true;
            Dynamic = 1;
            Apply();
        }

        /// <summary>Checked by AutoQuality every few seconds: on battery and below 20 percent, or always when set to On.</summary>
        public static bool WantsSaving()
        {
            if (!Mobile || Battery == Saver.Off) return false;
            if (Battery == Saver.On) return true;
            float left = SystemInfo.batteryLevel;
            return SystemInfo.batteryStatus == BatteryStatus.Discharging && left >= 0 && left < (Saving ? .25f : .2f);
        }

        /// <summary>Render scale that is in use: profile for this window, player, automatic.</summary>
        public static float EffectiveScale
        {
            get
            {
                float s = Profiles.ScaleFor(Profiles.Now, Screen.width, Screen.height)*Scale*Mathf.Clamp(Dynamic, .4f, 1)*Device.Scale;
                return Mathf.Clamp(Saving ? s*.85f : s, .33f, 1.5f);
            }
        }
        /// <summary>Pixels rendered before upscaling, for the settings screen and the panel.</summary>
        public static Vector2Int Internal => new Vector2Int(Mathf.RoundToInt(Screen.width*EffectiveScale), Mathf.RoundToInt(Screen.height*EffectiveScale));

        public static int TargetFps => Saving ? 30 : Device.Cap(FrameCap > 0 ? FrameCap : 60);

        public static void Apply()
        {
            Saving = WantsSaving();
            if (Saving && Level > Profiles.Low) Dynamic = Mathf.Min(Dynamic, .8f);
            var p = Profiles.Now;
            if (QualitySettings.names.Length > Level && QualitySettings.GetQualityLevel() != Level) QualitySettings.SetQualityLevel(Level, true);
            QualitySettings.lodBias = p.Lod;
            QualitySettings.globalTextureMipmapLimit = p.MipLimit+Device.Textures;
            int cap = Saving ? 30 : Device.Cap(FrameCap);
            Application.targetFrameRate = cap <= 0 ? -1 : cap;
            QualitySettings.vSyncCount = cap <= 0 && !Mobile && !Application.isBatchMode && !Game.Auto ? 1 : 0;   // a test run measures the real cost
            AudioListener.volume = Volume;
            Sfx.Music = Music;
            Sfx.Effects = Effects;
            Access.Apply();
            Controls.Tune();
            Fx.Density = p.Particles*Device.Sparks;
            Pipeline(p);
            Resize();
            Look.Refresh();
            Applied?.Invoke();
        }

        /// <summary>Only the render scale, cheap enough for every adjustment step.</summary>
        public static void ApplyScale()
        {
            if (!(GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset a)) return;
            float s = Mathf.Round(EffectiveScale*50)/50;
            if (Mathf.Abs(a.renderScale-s) > .005f) a.renderScale = s;
        }

        static void Pipeline(QualityProfile p)
        {
            if (!(GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset a)) return;
            if (Mobile) ProfilesPhone.Pipeline(a, p);
            a.shadowDistance = p.ShadowDistance;
            a.shadowCascadeCount = p.Cascades;
            a.msaaSampleCount = p.Smoothing == AntialiasingMode.TemporalAntiAliasing ? 1 : p.Msaa;
            bool compute = SystemInfo.supportsComputeShaders;
            a.upscalingFilter = p.Upscaler == UpscalingFilterSelection.STP && !compute ? UpscalingFilterSelection.FSR : p.Upscaler;
            // Experimental, no menu entry: draws the city through the GPU Resident Drawer. Never tried in Unity. URP switches to its probe atlas then,
            // which the Nexus shaders do not read, so reflections would come from the sky only.
            a.gpuResidentDrawerMode = GpuDriven && compute && Level >= Profiles.High && !Mobile ? GPUResidentDrawerMode.InstancedDrawing : GPUResidentDrawerMode.Disabled;
            ApplyScale();
        }

        static void Resize()
        {
            if (!CanResize || Application.isBatchMode || shownResolution == Resolution) return;
            shownResolution = Resolution;
            int w = Display.main.systemWidth, h = Display.main.systemHeight;
            if (heights[Resolution] > 0)
            {
                w = Mathf.RoundToInt(w*heights[Resolution]/(float)Mathf.Max(1, h));
                h = heights[Resolution];
            }
            Screen.SetResolution(w, h, Screen.fullScreenMode);
        }
    }
}
