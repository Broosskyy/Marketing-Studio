using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace Nexus
{
    /// <summary>
    /// The first four quality levels as a phone or tablet draws them. Content is the same as on a computer, only the budgets are smaller.
    /// Different from the desktop on purpose: fewer pixels with FSR 1 instead of STP (which needs compute time phones do not have), no screen space
    /// occlusion and no light shafts (both read the whole depth picture and break the tile memory of phone graphics chips), shorter shadows.
    /// Computers never read these numbers.
    /// </summary>
    public static class ProfilesPhone
    {
        public static readonly QualityProfile[] All =
        {
            new QualityProfile
            {
                Key = "VeryLow", Name = "Very low", Tier = 0, Megapixels = .62f, MinScale = .38f, Upscaler = UpscalingFilterSelection.Linear, Smoothing = AntialiasingMode.None, MipLimit = 1, Lod = .5f,
                ShadowDistance = 28, Cascades = 1, ShadowSize = 512, SoftShadow = 0, ShadowMinSize = 4, Lamps = 2, Flashes = 1,
                Particles = .25f, ParticleLimit = 450, Surfaces = 30, Vegetation = .25f, Grass = 0, GrassFar = 0, Clouds = 512, Refraction = false, Lens = false,
            },
            new QualityProfile
            {
                Key = "Low", Name = "Low", Tier = 0, Megapixels = .95f, MinScale = .42f, Smoothing = AntialiasingMode.FastApproximateAntialiasing, Lod = .65f,
                ShadowDistance = 45, Cascades = 1, ShadowSize = 1024, SoftShadow = 0, ShadowMinSize = 2.5f, Lamps = 3, Flashes = 2,
                Particles = .4f, ParticleLimit = 900, Surfaces = 45, Vegetation = .45f, Grass = .1f, GrassFar = 20, Clouds = 768, Refraction = false, Lens = false,
            },
            new QualityProfile
            {
                Key = "Medium", Name = "Medium", Tier = 1, Megapixels = 1.35f, MinScale = .5f, Smoothing = AntialiasingMode.FastApproximateAntialiasing, Msaa = 2, Lod = .85f,
                ShadowDistance = 75, Cascades = 2, ShadowSize = 1024, SoftShadow = 1, ShadowMinSize = 1.6f, ProbeSize = 64, ProbeEvery = 60, Lamps = 6, Flashes = 4,
                Particles = .6f, ParticleLimit = 1600, Surfaces = 65, Vegetation = .7f, Grass = .2f, GrassFar = 30, Clouds = 1024, Refraction = false, Lens = false,
            },
            new QualityProfile
            {
                Key = "High", Name = "High", Tier = 1, Megapixels = 2.1f, MinScale = .6f, Msaa = 2, Lod = 1.1f,
                ShadowDistance = 110, Cascades = 2, ShadowSize = 2048, SoftShadow = 1, ShadowMinSize = 1.1f, ProbeSize = 64, ProbeEvery = 40, Lamps = 9, Flashes = 5,
                Particles = .8f, ParticleLimit = 2200, Surfaces = 80, Vegetation = .85f, Grass = .35f, GrassFar = 42, Clouds = 1024, Lens = false,
            },
        };

        /// <summary>
        /// The pipeline assets are built from the desktop numbers. What a phone wants differently is set once per change of the level.
        /// </summary>
        public static void Pipeline(UniversalRenderPipelineAsset a, QualityProfile p)
        {
#if !NEXUS_SIM
            a.supportsCameraOpaqueTexture = p.Refraction;
            a.mainLightShadowmapResolution = p.ShadowSize;
            a.maxAdditionalLightsCount = Mathf.Min(p.Lamps, 4);
            foreach (var data in a.rendererDataList)
                if (data) foreach (var f in data.rendererFeatures) if (f && f.isActive != p.Occlusion) f.SetActive(p.Occlusion);
#endif
        }
    }
}
