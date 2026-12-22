using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Nexus
{
    public enum Sky { Clear, Overcast, Rain, Storm }

    /// <summary>Sun, sky, fog, weather, reflections and grading. Drives the global shader values.</summary>
    public sealed class Look : MonoBehaviour
    {
        static Look me; public static float Hour = 17.35f, Rate = 1/90f; public static Sky Weather; public static float Wet, Rift; public static Vector3 RiftDir = new Vector3(0, .5f, 1); public static float Hurt, Focus, Speed; public static bool Studio;
        Light sun; Material sky; ReflectionProbe probe; Volume volume; Bloom bloom; ColorAdjustments grade; Vignette vig; ChromaticAberration chroma; MotionBlur blur; DepthOfField dof; LensDistortion lens; WhiteBalance white; ParticleSystem rain; float cover = .45f, wind, nextProbe, nextEnv, thunder; AudioSource rainLoop, cityLoop, wildLoop; public static float Exposure = 0;

        struct Key { public float H; public Color Sun, Top, Mid, Low, Fog, FogSun; public float Power, Density; }
        static Color C(string h, float k = 1) => Kit.Hex(h, k);
        Key[] keys; static Key[] Make() => new[]
        {
            new Key { H = 0, Sun = C("#7FA0E8"), Top = C("#0B1430"), Mid = C("#1A2A52"), Low = C("#2C3B60"), Fog = C("#1C2946"), FogSun = C("#2A3A66", .3f), Power = .38f, Density = .0011f },
            new Key { H = 5.2f, Sun = C("#8FA8E0"), Top = C("#16254E"), Mid = C("#43507E"), Low = C("#B0808A"), Fog = C("#4E5878"), FogSun = C("#C08070", .4f), Power = .4f, Density = .0014f },
            new Key { H = 7, Sun = C("#FFB47A"), Top = C("#3E6CA8"), Mid = C("#9FB4CC"), Low = C("#F5C6A0"), Fog = C("#C9B9AE"), FogSun = C("#FFB070", .8f), Power = 1.7f, Density = .0013f },
            new Key { H = 11, Sun = C("#FFF1DC"), Top = C("#2F6FBE"), Mid = C("#7FB2DE"), Low = C("#CFE2EA"), Fog = C("#B4CBD8"), FogSun = C("#FFF0D0", .35f), Power = 2.5f, Density = .0008f },
            new Key { H = 15.5f, Sun = C("#FFE6C0"), Top = C("#2F68B0"), Mid = C("#86B0D4"), Low = C("#E2DCCB"), Fog = C("#C2C8C6"), FogSun = C("#FFDDA0", .55f), Power = 2.4f, Density = .0009f },
            new Key { H = 17.4f, Sun = C("#FFC184"), Top = C("#35609E"), Mid = C("#A9B2BE"), Low = C("#FFCF9A"), Fog = C("#D6BFA2"), FogSun = C("#FFB060", 1.1f), Power = 2.3f, Density = .0011f },
            new Key { H = 19.2f, Sun = C("#FF8450"), Top = C("#24386E"), Mid = C("#8A6F92"), Low = C("#FF9C6A"), Fog = C("#94707A"), FogSun = C("#FF7A48", .9f), Power = 1.2f, Density = .0013f },
            new Key { H = 20.6f, Sun = C("#8FA0E0"), Top = C("#0F1A3C"), Mid = C("#2C3866"), Low = C("#5A4E74"), Fog = C("#2C3556"), FogSun = C("#403C66", .3f), Power = .42f, Density = .0012f },
            new Key { H = 24, Sun = C("#7FA0E8"), Top = C("#0B1430"), Mid = C("#1A2A52"), Low = C("#2C3B60"), Fog = C("#1C2946"), FogSun = C("#2A3A66", .3f), Power = .38f, Density = .0011f },
        };

        public static void Create(Transform root)
        {
            me = Kit.Child(root, "Look").gameObject.AddComponent<Look>(); me.keys = Make(); Hour = 17.35f; Rift = 0; Hurt = Focus = Speed = 0; Studio = false; Weather = Sky.Clear; Wet = 0; Exposure = 0;
            var s = me.sun = Kit.Child(me.transform, "Sun").gameObject.AddComponent<Light>(); s.type = LightType.Directional; s.shadows = LightShadows.Soft; s.shadowStrength = .92f; RenderSettings.sun = s; me.sky = new Material(Kit.Sh("Sky")); RenderSettings.skybox = me.sky; RenderSettings.ambientMode = AmbientMode.Trilight; RenderSettings.fog = false; RenderSettings.defaultReflectionMode = DefaultReflectionMode.Skybox; RenderSettings.defaultReflectionResolution = 128;
            var p = me.probe = Kit.Child(me.transform, "Reflections").gameObject.AddComponent<ReflectionProbe>(); p.mode = ReflectionProbeMode.Realtime; p.refreshMode = ReflectionProbeRefreshMode.ViaScripting; p.timeSlicingMode = ReflectionProbeTimeSlicingMode.IndividualFaces; p.resolution = 128; p.size = Vector3.one*4000; p.hdr = true; p.nearClipPlane = 6; p.farClipPlane = 900; p.shadowDistance = 0; p.importance = 1; p.cullingMask = 1 << L.World; p.clearFlags = ReflectionProbeClearFlags.Skybox;
            var v = me.volume = Kit.Child(me.transform, "Grading").gameObject.AddComponent<Volume>(); v.isGlobal = true; var f = v.profile = ScriptableObject.CreateInstance<VolumeProfile>(); f.Add<Tonemapping>().mode.Override(TonemappingMode.ACES); me.bloom = f.Add<Bloom>(); me.bloom.threshold.Override(1.05f); me.bloom.intensity.Override(.62f); me.bloom.scatter.Override(.68f); me.bloom.highQualityFiltering.Override(true); me.grade = f.Add<ColorAdjustments>(); me.grade.contrast.Override(7); me.grade.saturation.Override(7); me.grade.postExposure.Override(.25f); me.grade.colorFilter.Override(Color.white);
            me.vig = f.Add<Vignette>(); me.vig.intensity.Override(.2f); me.vig.smoothness.Override(.5f); me.vig.color.Override(Color.black); me.chroma = f.Add<ChromaticAberration>(); me.chroma.intensity.Override(0); me.blur = f.Add<MotionBlur>(); me.blur.intensity.Override(.35f); me.blur.quality.Override(MotionBlurQuality.Medium); me.dof = f.Add<DepthOfField>(); me.dof.mode.Override(DepthOfFieldMode.Off); me.lens = f.Add<LensDistortion>(); me.lens.intensity.Override(0); me.white = f.Add<WhiteBalance>(); me.white.temperature.Override(4);
            me.Rain(); me.rainLoop = Sfx.Loop("rain_loop", me.transform, 5, true); me.cityLoop = Sfx.Loop("city_loop", me.transform, 5, true); me.wildLoop = Sfx.Loop("wild_loop", me.transform, 5, true); Refresh(); me.Tick(0, true);
        }
        public static void Refresh() { if (!me) return; int q = Settings.Quality; me.blur.active = Settings.Blur && q >= 2; me.chroma.active = q >= 1; me.bloom.highQualityFiltering.value = q >= 2; me.lens.active = q >= 1; me.probe.enabled = q >= 1; me.probe.resolution = q >= 3 ? 256 : 128; me.sun.shadows = q == 0 ? LightShadows.Hard : LightShadows.Soft; if (me.nextProbe > 0) me.nextProbe = 0; }
        public static void Portrait(float distance) { if (!me) return; me.dof.mode.value = distance > 0 && Settings.Quality >= 2 ? DepthOfFieldMode.Bokeh : DepthOfFieldMode.Off; if (distance > 0) { me.dof.focusDistance.Override(distance); me.dof.aperture.Override(3.2f); me.dof.focalLength.Override(70); } }

        void Rain()
        {
            var go = Kit.Child(transform, "Rain").gameObject; rain = go.AddComponent<ParticleSystem>(); rain.Stop(); var m = rain.main; m.maxParticles = 2600; m.startLifetime = .9f; m.startSpeed = 0; m.startSize = .022f; m.simulationSpace = ParticleSystemSimulationSpace.World; m.startColor = new Color(.75f, .82f, .9f, .5f); var e = rain.emission; e.rateOverTime = 0; var s = rain.shape; s.shapeType = ParticleSystemShapeType.Box; s.scale = new Vector3(44, 1, 44); var v = rain.velocityOverLifetime; v.enabled = true; v.space = ParticleSystemSimulationSpace.World; v.x = new ParticleSystem.MinMaxCurve(-3); v.y = new ParticleSystem.MinMaxCurve(-26); v.z = new ParticleSystem.MinMaxCurve(-2);
            var r = go.GetComponent<ParticleSystemRenderer>(); r.renderMode = ParticleSystemRenderMode.Stretch; r.velocityScale = .035f; r.lengthScale = 0; r.sharedMaterial = Fx.Mat(0, Color.white*.6f, Color.white*.4f, Vector4.zero, .5f); r.shadowCastingMode = ShadowCastingMode.Off; rain.Play();
        }

        void Update() => Tick(Time.deltaTime, false);
        void Tick(float dt, bool first)
        {
            Hour = Mathf.Repeat(Hour+dt*Rate, 24); int i = 0; while (i < keys.Length-2 && keys[i+1].H <= Hour) i++; var a = keys[i]; var b = keys[i+1]; float k = Mathf.InverseLerp(a.H, b.H, Hour); bool day = Hour > 6 && Hour < 19.8f; float night = day ? Mathf.Max(Mathf.InverseLerp(7.2f, 6, Hour), Mathf.InverseLerp(18.6f, 19.8f, Hour)) : 1;
            float arc = day ? (Hour-6)/13.8f : Mathf.Repeat(Hour-19.8f, 24)/10.2f; var dir = Quaternion.Euler(Mathf.Lerp(8, 172, arc), 118, 0); if (Studio) { dir = Quaternion.Euler(42, 150, 0); }
            float wetTo = Weather >= Sky.Rain ? 1 : 0, coverTo = Weather == Sky.Clear ? .42f : Weather == Sky.Overcast ? .74f : Weather == Sky.Rain ? .86f : .95f; cover = first ? coverTo : Mathf.MoveTowards(cover, coverTo, dt*.05f); Wet = first ? wetTo : Mathf.MoveTowards(Wet, wetTo, dt*(wetTo > 0 ? .06f : .02f)); wind = Mathf.MoveTowards(wind, Weather == Sky.Storm ? 1 : Weather == Sky.Rain ? .5f : .12f, dt*.1f); float grey = Mathf.InverseLerp(.5f, .95f, cover);
            Color sunC = Color.Lerp(a.Sun, b.Sun, k), top = Color.Lerp(a.Top, b.Top, k), mid = Color.Lerp(a.Mid, b.Mid, k), low = Color.Lerp(a.Low, b.Low, k), fog = Color.Lerp(a.Fog, b.Fog, k), fs = Color.Lerp(a.FogSun, b.FogSun, k); float lum = mid.grayscale; var gray = new Color(lum, lum*1.02f, lum*1.08f)*.75f; top = Color.Lerp(top, gray*.8f, grey); mid = Color.Lerp(mid, gray, grey); low = Color.Lerp(low, gray*1.15f, grey); fog = Color.Lerp(fog, gray, grey); fs *= 1-grey*.85f;
            float power = Mathf.Lerp(a.Power, b.Power, k)*(1-grey*.72f); if (Studio) { power = 1.6f; sunC = Color.white; } sun.transform.rotation = dir; sun.color = sunC.gamma; sun.intensity = power; if (Rift > 0) { top = Color.Lerp(top, Kit.Hex("#2A1650"), Rift*.55f); mid = Color.Lerp(mid, Kit.Hex("#6A4C88"), Rift*.35f); }
            RenderSettings.ambientSkyColor = (Color.Lerp(top, mid, .55f)*1.15f).gamma; RenderSettings.ambientEquatorColor = (Color.Lerp(mid, low, .5f)*.82f).gamma; RenderSettings.ambientGroundColor = (fog*.42f).gamma; RenderSettings.ambientIntensity = 1;
            void V(string n, Color c) => Shader.SetGlobalVector(n, c); V("_NxSkyTop", top); V("_NxSkyMid", mid); V("_NxSkyLow", low); V("_NxSunColor", sunC*Mathf.Max(.25f, power*.6f)); Shader.SetGlobalVector("_NxCloud", new Vector4(cover, 1-grey*.35f, 1+wind*3, Rift)); Shader.SetGlobalVector("_NxRift", new Vector4(RiftDir.x, RiftDir.y, RiftDir.z, Rift));
            V("_NxFogColor", Studio ? Kit.Hex("#20242C") : fog); V("_NxFogSun", fs); Shader.SetGlobalVector("_NxFogParams", new Vector4(Studio ? .0004f : Mathf.Lerp(a.Density, b.Density, k)*(1+grey*1.4f), .0045f, 0, 8)); Shader.SetGlobalVector("_NxWeather", new Vector4(Wet, wind, night, 0)); Shader.SetGlobalVector("_NxSunDir", -sun.transform.forward);
            Night = night; if (Time.unscaledTime > nextEnv) { nextEnv = Time.unscaledTime+12; DynamicGI.UpdateEnvironment(); } var cam = Cam.View ? Cam.View.transform.position : Vector3.zero; if (probe.enabled && Time.unscaledTime > nextProbe) { nextProbe = Time.unscaledTime+(Settings.Quality >= 3 ? 9 : 25); probe.transform.position = cam+Vector3.up*3; probe.RenderProbe(); }
            var e = rain.emission; e.rateOverTime = Weather >= Sky.Rain && !Studio ? (Weather == Sky.Storm ? 2600 : 1600)*Fx.Density : 0; rain.transform.position = cam+Vector3.up*14; bool city = Vector3.Distance(Kit.Flat(cam), Vector3.zero) < 420, wild = city && cam.z > 235; float udt = Time.unscaledDeltaTime*.6f; void Vol(AudioSource s, float v) { if (s) s.volume = Mathf.MoveTowards(s.volume, v*Sfx.Effects, udt); } Vol(rainLoop, Weather >= Sky.Rain && city ? .5f : 0); Vol(cityLoop, city && !wild ? .42f*Mathf.Lerp(1, .4f, Mathf.Clamp01(cam.y/160)) : 0); Vol(wildLoop, wild ? .5f : 0);
            if (Weather == Sky.Storm && Time.time > thunder) { thunder = Time.time+Kit.R(6, 16); Vector3 at = cam+Quaternion.Euler(0, Kit.R(0, 360), 0)*Vector3.forward*Kit.R(250, 500); at.y = 0; Fx.Beam(at+Vector3.up*320, at, 16, .28f, Color.white*3, Kit.Hex("#9FC0FF", 2), true); Sfx.Play("thunder", at, 1, 1, 90); }
            Hurt = Mathf.MoveTowards(Hurt, 0, Time.unscaledDeltaTime*1.4f); Focus = Mathf.MoveTowards(Focus, Time.timeScale < .6f ? 1 : 0, Time.unscaledDeltaTime*4); vig.intensity.value = .2f+Hurt*.28f+Focus*.14f; vig.color.value = Color.Lerp(Color.black, new Color(.5f, .03f, .02f), Hurt); chroma.intensity.value = Mathf.Clamp01(Hurt*.6f+Speed*.35f+Focus*.4f); lens.intensity.value = -Speed*.22f; grade.saturation.value = 7-Focus*38-Hurt*20; grade.postExposure.value = .25f+Exposure+night*.35f; Exposure = Mathf.MoveTowards(Exposure, 0, Time.unscaledDeltaTime*1.6f);
        }
        public static float Night;
    }
}
