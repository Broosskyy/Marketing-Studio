using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace Nexus
{
    /// <summary>Everything one quality level decides. The editor setup builds the URP assets from the same numbers.</summary>
    public sealed class QualityProfile
    {
        public string Key, Name;
        /// <summary>0..4, for older code that indexes by Settings.Quality.</summary>
        public int Tier;

        // picture
        /// <summary>Millions of pixels rendered before upscaling. The render scale follows from this and the window size.</summary>
        public float Megapixels = 2;
        public float MinScale = .5f;
        public UpscalingFilterSelection Upscaler = UpscalingFilterSelection.FSR;
        public AntialiasingMode Smoothing = AntialiasingMode.SubpixelMorphologicalAntiAliasing;
        public int Msaa = 1, MipLimit;
        public float Lod = 1;

        // shadows
        public float ShadowDistance = 100, ContactShadow;
        public int Cascades = 2, ShadowSize = 2048, SoftShadow = 1, ContactSteps;
        /// <summary>How many lamps of the city cast shadows at the same time.</summary>
        public int LampShadows;
        /// <summary>Objects smaller than this (metres) cast no shadow.</summary>
        public float ShadowMinSize = .8f;

        // light and air
        public bool Occlusion;
        public int ShaftSteps, ProbeSize;
        public float ProbeEvery;
        public int Lamps = 14, Flashes = 6;

        // budgets
        public float Particles = 1, Vegetation = 1, Dither;
        public int ParticleLimit = 3000, Surfaces = 90;
        /// <summary>Blades of the meadows, 1 = 130 on a square metre close to the camera, and how many metres they reach.</summary>
        public float Grass = 1, GrassFar = 110;
        /// <summary>Width in pixels of the picture of the clouds around the sky.</summary>
        public int Clouds = 2048;
        /// <summary>Steps of the ray that looks for the mirror image in puddles and on wet ground, 0 = only the reflection probe.</summary>
        public int Mirror;

        // lens
        public bool Refraction = true, Blur, Bokeh, Lens = true;
    }

    /// <summary>The eight quality levels, detection of a sensible start and the limits for phones.</summary>
    public static class Profiles
    {
        public const int VeryLow = 0, Low = 1, Medium = 2, High = 3, Ultra = 4, Extreme = 5, Cinematic = 6, UltraPlus = 7;

        public static readonly QualityProfile[] All =
        {
            new QualityProfile
            {
                Key = "VeryLow", Name = "Very low", Tier = 0, Megapixels = .75f, MinScale = .4f, Upscaler = UpscalingFilterSelection.Linear, Smoothing = AntialiasingMode.None, MipLimit = 2, Lod = .55f,
                ShadowDistance = 35, Cascades = 1, ShadowSize = 512, SoftShadow = 0, ShadowMinSize = 3, Lamps = 3, Flashes = 2,
                Particles = .3f, ParticleLimit = 700, Surfaces = 40, Vegetation = .35f, Grass = .12f, GrassFar = 24, Clouds = 768, Refraction = false, Lens = false,
            },
            new QualityProfile
            {
                Key = "Low", Name = "Low", Tier = 0, Megapixels = 1.3f, Upscaler = UpscalingFilterSelection.FSR, Smoothing = AntialiasingMode.FastApproximateAntialiasing, MipLimit = 1, Lod = .7f,
                ShadowDistance = 60, Cascades = 1, ShadowSize = 1024, SoftShadow = 0, ShadowMinSize = 2, Lamps = 6, Flashes = 3,
                Particles = .45f, ParticleLimit = 1200, Surfaces = 55, Vegetation = .55f, Grass = .25f, GrassFar = 34, Clouds = 1024, Refraction = false, Lens = false,
            },
            new QualityProfile
            {
                Key = "Medium", Name = "Medium", Tier = 1, Megapixels = 2.1f, Msaa = 2,
                ShadowDistance = 110, Cascades = 2, ShadowSize = 2048, SoftShadow = 1, ShadowMinSize = 1.2f, ProbeSize = 64, ProbeEvery = 40, Lamps = 12, Flashes = 5,
                Particles = .7f, ParticleLimit = 2200, Surfaces = 75, Vegetation = .8f, Grass = .5f, GrassFar = 55, Clouds = 1536,
            },
            new QualityProfile
            {
                Key = "High", Name = "High", Tier = 2, Megapixels = 3, Upscaler = UpscalingFilterSelection.STP, Smoothing = AntialiasingMode.TemporalAntiAliasing, Lod = 1.4f,
                ShadowDistance = 170, Cascades = 4, ShadowSize = 2048, SoftShadow = 2, ShadowMinSize = .7f, ContactShadow = .6f, ContactSteps = 6, Occlusion = true, ShaftSteps = 8, ProbeSize = 128, ProbeEvery = 25, Lamps = 24, LampShadows = 1, Flashes = 8,
                ParticleLimit = 3600, Surfaces = 100, Mirror = 12, Grass = .75f, GrassFar = 80, Dither = 1, Blur = true, Bokeh = true,
            },
            new QualityProfile
            {
                Key = "Ultra", Name = "Ultra", Tier = 3, Megapixels = 3.7f, Upscaler = UpscalingFilterSelection.STP, Smoothing = AntialiasingMode.TemporalAntiAliasing, Lod = 1.8f,
                ShadowDistance = 230, Cascades = 4, ShadowSize = 4096, SoftShadow = 3, ShadowMinSize = .5f, ContactShadow = .75f, ContactSteps = 8, Occlusion = true, ShaftSteps = 12, ProbeSize = 128, ProbeEvery = 12, Lamps = 36, LampShadows = 2, Flashes = 10,
                Particles = 1.2f, ParticleLimit = 5000, Surfaces = 120, Clouds = 3072, Mirror = 18, Dither = 1, Blur = true, Bokeh = true,
            },
            new QualityProfile
            {
                Key = "Extreme", Name = "Extreme", Tier = 4, Megapixels = 5.6f, MinScale = .6f, Upscaler = UpscalingFilterSelection.STP, Smoothing = AntialiasingMode.TemporalAntiAliasing, Lod = 2.4f,
                ShadowDistance = 300, Cascades = 4, ShadowSize = 4096, SoftShadow = 3, ShadowMinSize = .5f, ContactShadow = .85f, ContactSteps = 11, Occlusion = true, ShaftSteps = 18, ProbeSize = 256, ProbeEvery = 6, Lamps = 56, LampShadows = 4, Flashes = 12,
                Particles = 1.4f, ParticleLimit = 7000, Surfaces = 140, Grass = 1.3f, GrassFar = 150, Clouds = 4096, Mirror = 26, Dither = 1, Blur = true, Bokeh = true,
            },
            new QualityProfile
            {
                Key = "Cinematic", Name = "Cinematic", Tier = 4, Megapixels = 99, MinScale = 1, Upscaler = UpscalingFilterSelection.STP, Smoothing = AntialiasingMode.TemporalAntiAliasing, Lod = 3.2f,
                ShadowDistance = 380, Cascades = 4, ShadowSize = 8192, SoftShadow = 3, ShadowMinSize = .5f, ContactShadow = .9f, ContactSteps = 16, Occlusion = true, ShaftSteps = 28, ProbeSize = 512, ProbeEvery = 3, Lamps = 80, LampShadows = 6, Flashes = 14,
                Particles = 1.6f, ParticleLimit = 9000, Surfaces = 160, Grass = 1.6f, GrassFar = 200, Clouds = 4096, Mirror = 36, Dither = 1, Blur = true, Bokeh = true,
            },
            // For screens with 3840 x 2160 pixels and more and the graphics cards that go with them. Everything that a large screen shows and a small one hides is raised: shadow distance, mirrors, probes, meadows, clouds. Lamps, flashes and particles stay as in Cinematic, more of them could not be measured or seen.
            new QualityProfile
            {
                Key = "UltraPlus", Name = "Ultra+ UHD", Tier = 4, Megapixels = 99, MinScale = 1, Upscaler = UpscalingFilterSelection.STP, Smoothing = AntialiasingMode.TemporalAntiAliasing, Lod = 4.5f,
                ShadowDistance = 480, Cascades = 4, ShadowSize = 8192, SoftShadow = 3, ShadowMinSize = .5f, ContactShadow = .95f, ContactSteps = 16, Occlusion = true, ShaftSteps = 32, ProbeSize = 1024, ProbeEvery = 3, Lamps = 80, LampShadows = 6, Flashes = 14,
                Particles = 1.6f, ParticleLimit = 9000, Surfaces = 200, Grass = 2.1f, GrassFar = 260, Clouds = 6144, Mirror = 40, Dither = 1, Blur = true, Bokeh = true,
            },
        };

        public static QualityProfile Now => Of(Settings.Level);
        /// <summary>Numbers of a level on this device: phones have their own ones.</summary>
        public static QualityProfile Of(int level)
        {
            var l = Device.Handheld ? ProfilesPhone.All : All;
            return l[Mathf.Clamp(level, 0, l.Length-1)];
        }

        /// <summary>Old saves know five levels: Low, Medium, High, Ultra, Cinematic.</summary>
        public static int FromOld(int quality)
        {
            return new[] { Low, Medium, High, Ultra, Cinematic }[Mathf.Clamp(quality, 0, 4)];
        }

        /// <summary>Highest level that makes sense on this device. Phones stop at High, the browser at Medium.</summary>
        public static int Limit
        {
            get
            {
                if (Application.platform == RuntimePlatform.WebGLPlayer) return Medium;
                return Device.Handheld ? High : UltraPlus;
            }
        }

        /// <summary>First guess from memory, processor and window size. The automatic adjustment corrects it later.</summary>
        public static int Detect()
        {
            int gpu = SystemInfo.graphicsMemorySize, ram = SystemInfo.systemMemorySize, cores = SystemInfo.processorCount;
            if (Application.platform == RuntimePlatform.WebGLPlayer) return ram > 6000 && cores >= 8 ? Medium : Low;
            if (Device.Handheld) return Handheld.Level(Device.Class);
            int level = gpu > 11000 ? Extreme : gpu > 7500 ? Ultra : gpu > 3500 ? High : gpu > 1800 ? Medium : Low;
            string name = (SystemInfo.graphicsDeviceName ?? "").ToLowerInvariant();
            bool shared = name.Contains("intel") && !name.Contains("arc") || name.Contains("radeon(tm) graphics") || name.Contains("vega 8") || name.Contains("llvmpipe");
            if (shared) level = Mathf.Min(level, Low);   // shares its memory with the processor, so the number above says little
            if (cores < 6) level = Mathf.Min(level, Medium);
            return level;
        }

        /// <summary>Render scale for a window of w by h pixels before the player's and the automatic factor.</summary>
        public static float ScaleFor(QualityProfile p, int w, int h)
        {
            float pixels = Mathf.Max(1, w*(float)h);
            return Mathf.Clamp(Mathf.Sqrt(p.Megapixels*1e6f/pixels), p.MinScale, 1);
        }
    }
}
