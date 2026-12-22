using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Nexus
{
    /// <summary>User settings with five quality profiles. Stored in PlayerPrefs, applied live.</summary>
    public static class Settings
    {
        public static readonly string[] Names = { "Low", "Medium", "High", "Ultra", "Cinematic" };
        public static int Quality = 2, FrameCap = 0; public static float Sensitivity = 1, Fov = 68, Volume = 1, Music = .55f, Effects = .9f, Shake = 1, UiScale = 1, Scale = 1; public static int Difficulty = 1; public static float EnemyDamage => new[] { .55f, 1, 1.45f }[Difficulty]; public static bool InvertY, Vibration = true, Subtitles = true, Blur = true, Numbers = true, Contrast;
        public static void Load()
        {
            int def = Application.isMobilePlatform || Application.platform == RuntimePlatform.WebGLPlayer ? (SystemInfo.systemMemorySize > 5000 ? 1 : 0) : SystemInfo.graphicsMemorySize > 7000 ? 3 : SystemInfo.graphicsMemorySize > 2500 ? 2 : 1; float F(string k, float d) => PlayerPrefs.GetFloat("nexus."+k, d); bool B(string k, bool d) => PlayerPrefs.GetInt("nexus."+k, d ? 1 : 0) == 1;
            Quality = Mathf.Clamp(PlayerPrefs.GetInt("nexus.quality", def), 0, 4); Difficulty = Mathf.Clamp(PlayerPrefs.GetInt("nexus.difficulty", 1), 0, 2); FrameCap = PlayerPrefs.GetInt("nexus.cap", Application.isMobilePlatform ? 60 : 0); Sensitivity = F("sens", 1); Fov = F("fov", 68); Volume = F("volume", 1); Music = F("music", .55f); Effects = F("effects", .9f); Shake = F("shake", 1); UiScale = F("ui", 1); Scale = F("scale", 1); InvertY = B("invert", false); Vibration = B("vibration", true); Subtitles = B("subtitles", true); Blur = B("blur", true); Numbers = B("numbers", true); Contrast = B("contrast", false); Apply();
        }
        public static void Save()
        {
            PlayerPrefs.SetInt("nexus.quality", Quality); PlayerPrefs.SetInt("nexus.cap", FrameCap); PlayerPrefs.SetInt("nexus.difficulty", Difficulty); foreach (var (k, v) in new[] { ("sens", Sensitivity), ("fov", Fov), ("volume", Volume), ("music", Music), ("effects", Effects), ("shake", Shake), ("ui", UiScale), ("scale", Scale) }) PlayerPrefs.SetFloat("nexus."+k, v); foreach (var (k, v) in new[] { ("invert", InvertY), ("vibration", Vibration), ("subtitles", Subtitles), ("blur", Blur), ("numbers", Numbers), ("contrast", Contrast) }) PlayerPrefs.SetInt("nexus."+k, v ? 1 : 0); PlayerPrefs.Save(); Apply();
        }
        public static void Apply()
        {
            if (QualitySettings.names.Length > Quality && QualitySettings.GetQualityLevel() != Quality) QualitySettings.SetQualityLevel(Quality, true); AudioListener.volume = Volume; Sfx.Music = Music; Sfx.Effects = Effects; Application.targetFrameRate = FrameCap <= 0 ? -1 : FrameCap; QualitySettings.vSyncCount = FrameCap <= 0 && !Application.isMobilePlatform && !Application.isBatchMode ? 1 : 0; Fx.Density = new[] { .45f, .7f, 1, 1.25f, 1.5f }[Quality];
            if (GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset a) a.renderScale = Mathf.Clamp(Scale*(Quality == 0 ? .75f : 1), .4f, 2); Look.Refresh();
        }
        public static bool Mobile => Application.isMobilePlatform;
    }
}
