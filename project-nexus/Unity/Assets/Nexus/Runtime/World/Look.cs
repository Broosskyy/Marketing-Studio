using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Nexus
{
    /// <summary>
    /// Sun, moon, sky, fog, weather, reflections and grading. Drives the global shader values.
    ///
    ///   Look.Weather = Sky.Rain;         starts a transition, Look.Set(Sky.Rain, true) switches at once
    ///   Look.Hour = 21; Look.Rate = 0;   time of day in hours, hours per second
    ///   Look.Drift = false;              the weather no longer changes by itself (missions that need a fixed sky)
    ///   Look.Exposure = 2;               a flash that fades, limited so that a fight stays readable
    ///   Look.Now                         current state of the air, Look.Night 0..1
    /// </summary>
    public sealed class Look : MonoBehaviour
    {
        const float SunUp = 6, SunDown = 19.8f, CloudSize = 2600;
        /// <summary>The halls below were lit for the hour of the opening, so that is the hour they keep.</summary>
        const float BuriedHour = 17.35f;
        static Look me;

        public static float Hour = 17.35f, Rate = 1/90f;
        public static Sky Weather;
        /// <summary>Weather changes by itself every few minutes while nothing else sets it.</summary>
        public static bool Drift = true;
        public static float Wet, Rift, Night, Exposure;
        /// <summary>1 under a roof, 0 outside. Rooms get brighter lamps and the picture opens up a little.</summary>
        public static float Shelter;
        public static bool Roofed;
        /// <summary>The camera is in the halls below the city. No sky reaches them, so hour and weather outside must not change their light.</summary>
        public static bool Buried;
        public static Vector3 RiftDir = new Vector3(0, .5f, 1);
        public static float Hurt, Focus, Speed;
        public static bool Studio;
        public static Air Now;
        public static bool Raining => Now.Rain > .05f;

        Light sun;
        Material sky;
        ReflectionProbe probe;
        Volume volume;
        Bloom bloom;
        ColorAdjustments grade;
        LiftGammaGain tone;
        Vignette vignette;
        ChromaticAberration chroma;
        MotionBlur blur;
        DepthOfField dof;
        LensDistortion lens;
        WhiteBalance white;
        ParticleSystem rain, flakes;
        MeshRenderer shafts;
        AudioSource rainLoop, cityLoop, wildLoop;
        SkyKey[] keys;
        Mood mood = Mood.Default, moodTo = Mood.Default;
        Vector2 clouds;
        float nextProbe, nextEnvironment, thunder, nextMood, nextDrift, flash;
        Sky drifted;
        readonly List<Glow> glows = new List<Glow>();

        /// <summary>A shared lamp material that follows the time of day.</summary>
        struct Glow { public Material M; public Color Full; public float Day; public float Last; }

        // ---------------------------------------------------------------- setup
        public static void Create(Transform root)
        {
            Hour = 17.35f;
            Rift = Hurt = Focus = Speed = Wet = Exposure = Shelter = 0;
            Roofed = Buried = false;
            Studio = false;
            Weather = Sky.Clear;
            Drift = true;
            Now = Air.Of[Sky.Clear];
            me = Kit.Child(root, "Look").gameObject.AddComponent<Look>();
            me.Build();
            Refresh();
            me.Tick(0);
        }

        void Build()
        {
            keys = SkyKey.Day();
            nextDrift = 300;
            Shader.SetGlobalTexture("_NxNoiseTex", NoiseTexture());
            BuildSky();
            BuildGrading();
            BuildParticles();
            BuildShafts();
            rainLoop = Sfx.Loop("rain_loop", transform, 5, true);
            cityLoop = Sfx.Loop("city_loop", transform, 5, true);
            wildLoop = Sfx.Loop("wild_loop", transform, 5, true);
            foreach (var (name, day) in new[] { ("lamp_warm", .02f), ("sign_amber", .45f), ("sign_coral", .45f), ("sign_teal", .45f), ("sign_white", .4f) })
            {
                if (Kit.Def(name) == null) continue;
                var m = Kit.Mat(name);
                glows.Add(new Glow { M = m, Full = m.GetColor(Kit.EmissionId), Day = day, Last = -1 });
            }
        }

        void BuildSky()
        {
            sun = Kit.Child(transform, "Sun").gameObject.AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.shadows = LightShadows.Soft;
            sun.shadowStrength = .92f;
            sky = new Material(Kit.Sh("Sky"));
            RenderSettings.sun = sun;
            RenderSettings.skybox = sky;
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.fog = false;
            RenderSettings.defaultReflectionMode = DefaultReflectionMode.Skybox;
            RenderSettings.defaultReflectionResolution = 128;
            probe = Kit.Child(transform, "Reflections").gameObject.AddComponent<ReflectionProbe>();
            probe.mode = ReflectionProbeMode.Realtime;
            probe.refreshMode = ReflectionProbeRefreshMode.ViaScripting;
            probe.timeSlicingMode = ReflectionProbeTimeSlicingMode.IndividualFaces;
            probe.size = Vector3.one*4000;
            probe.hdr = true;
            probe.nearClipPlane = 6;
            probe.farClipPlane = 900;
            probe.shadowDistance = 0;
            probe.importance = 1;
            probe.cullingMask = 1 << L.World;
            probe.clearFlags = ReflectionProbeClearFlags.Skybox;
        }

        void BuildGrading()
        {
            volume = Kit.Child(transform, "Grading").gameObject.AddComponent<Volume>();
            volume.isGlobal = true;
            var p = volume.profile = ScriptableObject.CreateInstance<VolumeProfile>();
            p.Add<Tonemapping>().mode.Override(TonemappingMode.ACES);
            bloom = p.Add<Bloom>();
            bloom.threshold.Override(1.05f);
            bloom.intensity.Override(.62f);
            bloom.scatter.Override(.68f);
            bloom.highQualityFiltering.Override(true);
            grade = p.Add<ColorAdjustments>();
            grade.contrast.Override(7);
            grade.saturation.Override(7);
            grade.postExposure.Override(.25f);
            grade.colorFilter.Override(Color.white);
            tone = p.Add<LiftGammaGain>();
            tone.gamma.Override(new Vector4(1, 1, 1, 0));
            vignette = p.Add<Vignette>();
            vignette.intensity.Override(.2f);
            vignette.smoothness.Override(.5f);
            vignette.color.Override(Color.black);
            chroma = p.Add<ChromaticAberration>();
            chroma.intensity.Override(0);
            blur = p.Add<MotionBlur>();
            blur.intensity.Override(.35f);
            blur.quality.Override(MotionBlurQuality.Medium);
            dof = p.Add<DepthOfField>();
            dof.mode.Override(DepthOfFieldMode.Off);
            lens = p.Add<LensDistortion>();
            lens.intensity.Override(0);
            white = p.Add<WhiteBalance>();
            white.temperature.Override(4);
            white.tint.Override(0);
        }

        ParticleSystem Fall(string name, int max, float life, float size, Vector3 speed, int mode, Color colour)
        {
            var go = Kit.Child(transform, name).gameObject;
            var p = go.AddComponent<ParticleSystem>();
            p.Stop();
            var m = p.main;
            m.maxParticles = max;
            m.startLifetime = life;
            m.startSpeed = 0;
            m.startSize = size;
            m.simulationSpace = ParticleSystemSimulationSpace.World;
            m.startColor = colour;
            var e = p.emission;
            e.rateOverTime = 0;
            var s = p.shape;
            s.shapeType = ParticleSystemShapeType.Box;
            s.scale = new Vector3(44, 1, 44);
            var v = p.velocityOverLifetime;
            v.enabled = true;
            v.space = ParticleSystemSimulationSpace.World;
            v.x = new ParticleSystem.MinMaxCurve(speed.x);
            v.y = new ParticleSystem.MinMaxCurve(speed.y);
            v.z = new ParticleSystem.MinMaxCurve(speed.z);
            var r = go.GetComponent<ParticleSystemRenderer>();
            r.sharedMaterial = Fx.Mat(mode, Color.white*.6f, Color.white*.4f, Vector4.zero, .5f);
            r.shadowCastingMode = ShadowCastingMode.Off;
            return p;
        }

        void BuildParticles()
        {
            rain = Fall("Rain", 2600, .9f, .022f, new Vector3(-3, -26, -2), 0, new Color(.75f, .82f, .9f, .5f));
            var r = rain.GetComponent<ParticleSystemRenderer>();
            r.renderMode = ParticleSystemRenderMode.Stretch;
            r.velocityScale = .035f;
            r.lengthScale = 0;
            rain.Play();
            // Fold weather: small squares that rise instead of falling.
            flakes = Fall("Squares", 420, 9, .07f, new Vector3(-.8f, 1.5f, .5f), 12, new Color(.75f, .55f, .95f, .8f));
            var s = flakes.shape;
            s.scale = new Vector3(60, 14, 60);
            flakes.Play();
        }

        /// <summary>A screen sized quad in front of the camera that gathers sunlight along the view ray.</summary>
        void BuildShafts()
        {
            var shader = Resources.Load<Shader>("Shaders/Shafts");
            if (!shader) { Kit.Lack("shader Shafts"); return; }
            var t = Kit.Child(transform, "Light shafts");
            var mesh = new Mesh { name = "screen" };
            mesh.SetVertices(new List<Vector3> { new Vector3(-1, -1), new Vector3(-1, 1), new Vector3(1, 1), new Vector3(1, -1) });
            mesh.SetTriangles(new[] { 0, 1, 2, 0, 2, 3 }, 0);
            mesh.bounds = new Bounds(Vector3.zero, Vector3.one*4000);
            t.gameObject.AddComponent<MeshFilter>().sharedMesh = mesh;
            shafts = t.gameObject.AddComponent<MeshRenderer>();
            shafts.sharedMaterial = new Material(shader) { name = "shafts" };
            shafts.shadowCastingMode = ShadowCastingMode.Off;
            shafts.receiveShadows = false;
            t.gameObject.layer = 1;
            shafts.enabled = false;
        }

        /// <summary>Tiling noise for clouds, cloud shadow, water and puddles: R billow, G ridges, B streaks, A white.</summary>
        static Texture2D NoiseTexture()
        {
            const int n = 256;
            var rng = new System.Random(7);
            float[] Value(int cx, int cy)
            {
                var g = new float[cx*cy];
                for (int i = 0; i < g.Length; i++) g[i] = (float)rng.NextDouble();
                var a = new float[n*n];
                for (int y = 0; y < n; y++)
                    for (int x = 0; x < n; x++)
                    {
                        float fx = x*cx/(float)n, fy = y*cy/(float)n;
                        int ix = (int)fx, iy = (int)fy;
                        fx -= ix;
                        fy -= iy;
                        fx = fx*fx*(3-2*fx);
                        fy = fy*fy*(3-2*fy);
                        float G(int xx, int yy) => g[xx%cx+yy%cy*cx];
                        a[x+y*n] = Mathf.Lerp(Mathf.Lerp(G(ix, iy), G(ix+1, iy), fx), Mathf.Lerp(G(ix, iy+1), G(ix+1, iy+1), fx), fy);
                    }
                return a;
            }
            float[] Fbm(int cx, int cy)
            {
                var sum = new float[n*n];
                float low = 9, high = -9;
                for (int k = 0; k < 4; k++)
                {
                    var v = Value(cx << k, cy << k);
                    for (int i = 0; i < sum.Length; i++) sum[i] += v[i]*Mathf.Pow(.5f, k);
                }
                foreach (float s in sum) { low = Mathf.Min(low, s); high = Mathf.Max(high, s); }
                for (int i = 0; i < sum.Length; i++) sum[i] = (sum[i]-low)/(high-low);
                return sum;
            }
            float[] billow = Fbm(4, 4), ridge = Fbm(8, 8), streak = Fbm(3, 16);
            var px = new Color32[n*n];
            for (int i = 0; i < px.Length; i++) px[i] = new Color32((byte)(billow[i]*255), (byte)((1-Mathf.Abs(ridge[i]*2-1))*255), (byte)(streak[i]*255), (byte)rng.Next(256));
            var t = new Texture2D(n, n, TextureFormat.RGBA32, true, true) { name = "noise", wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Trilinear };
            t.SetPixels32(px);
            t.Apply(true, true);
            return t;
        }

        // ---------------------------------------------------------------- outside calls
        /// <summary>Change the weather. At once for scene changes, otherwise over roughly ten seconds.</summary>
        public static void Set(Sky weather, bool atOnce = false)
        {
            Weather = weather;
            if (!me) return;
            me.drifted = weather;
            me.nextDrift = Mathf.Max(me.nextDrift, 300);
            if (!atOnce) return;
            Now = Air.Of[weather];
            me.Tick(0);
        }

        /// <summary>Called by Settings.Apply.</summary>
        public static void Refresh()
        {
            if (!me) return;
            var p = Profiles.Now;
            me.blur.active = Settings.Blur && p.Blur;
            me.chroma.active = p.Lens;
            me.lens.active = p.Lens;
            me.bloom.highQualityFiltering.value = p.Tier >= 2;
            me.probe.enabled = p.ProbeSize > 0;
            if (p.ProbeSize > 0) me.probe.resolution = p.ProbeSize;
            me.nextProbe = 0;
            me.sun.shadows = p.SoftShadow == 0 ? LightShadows.Hard : LightShadows.Soft;
            if (me.shafts) me.shafts.enabled = p.ShaftSteps > 0;
            // Contact shadows read the depth of the prepass. It only exists together with the screen space occlusion.
            Shader.SetGlobalVector("_NxContact", p.Occlusion ? new Vector4(p.ContactShadow, .35f, p.ContactSteps, 0) : Vector4.zero);
            Shader.SetGlobalVector("_NxQuality", new Vector4(p.Refraction ? 1 : 0, p.Tier >= 2 ? 10+p.Tier*6 : 0, p.Tier >= 1 ? 1 : 0, p.Tier >= 2 ? 1 : 0));
            me.dither = p.Dither;
            var data = Cam.View ? Cam.View.GetComponent<UniversalAdditionalCameraData>() : null;
            if (!data) return;
            data.antialiasing = p.Smoothing;
            data.antialiasingQuality = p.Tier >= 3 ? AntialiasingQuality.High : AntialiasingQuality.Medium;
        }
        float dither;

        /// <summary>Focus distance for portraits, 0 turns the blur off.</summary>
        public static void Portrait(float distance)
        {
            if (!me) return;
            me.dof.mode.value = distance > 0 && Profiles.Now.Bokeh ? DepthOfFieldMode.Bokeh : DepthOfFieldMode.Off;
            if (distance <= 0) return;
            me.dof.focusDistance.Override(distance);
            me.dof.aperture.Override(3.2f);
            me.dof.focalLength.Override(70);
        }

        // ---------------------------------------------------------------- every frame
        void Update() => Tick(Time.deltaTime);

        void Tick(float dt)
        {
            Hour = Mathf.Repeat(Hour+dt*Rate, 24);
            Drifting(dt);
            if (dt > 0) Now = Air.Toward(Now, Air.Of[Weather], dt);
            Wet = Now.Wet;
            Vector3 cam = Cam.View ? Cam.View.transform.position : Vector3.zero;
            District(cam, dt);
            Daylight(dt);
            Reflections(cam);
            Falling(cam);
            Sound(cam);
            Lightning(cam);
            Lamps();
            Grading(Time.unscaledDeltaTime);
        }

        void Drifting(float dt)
        {
            if (!Drift || Studio) return;
            if (Weather != drifted) { drifted = Weather; nextDrift = 360; }
            bool busy = Rift > 0 || Life.Panic || Mawgrid.Now || Game.State != Mode.Play;
            if (busy || (nextDrift -= dt) > 0) return;
            nextDrift = Kit.R(200, 420);
            Weather = drifted = Next(Weather);
        }
        static Sky Next(Sky now)
        {
            switch (now)
            {
                case Sky.Clear: return Kit.Pick(Sky.Haze, Sky.Overcast, Sky.Overcast);
                case Sky.Haze: return Kit.Pick(Sky.Clear, Sky.Clear, Sky.Overcast);
                case Sky.Overcast: return Kit.Pick(Sky.Clear, Sky.Clear, Sky.Rain);
                case Sky.Rain: return Kit.Pick(Sky.Overcast, Sky.Overcast, Sky.Storm);
                case Sky.Storm: return Sky.Rain;
                default: return Sky.Clear;
            }
        }

        void District(Vector3 cam, float dt)
        {
            if ((nextMood -= dt) <= 0) { nextMood = .5f; moodTo = World.Ready && !Studio ? Mood.At(cam) : Mood.Default; }
            mood = Mood.Toward(mood, moodTo, 1-Mathf.Exp(-dt*.8f));
        }

        void Daylight(float dt)
        {
            float hour = Buried ? BuriedHour : Hour;
            var k = SkyKey.At(keys, hour);
            bool day = hour > SunUp && hour < SunDown;
            Night = day ? Mathf.Max(Mathf.InverseLerp(7.2f, SunUp, hour), Mathf.InverseLerp(18.6f, SunDown, hour)) : 1;
            float arc = day ? (hour-SunUp)/(SunDown-SunUp) : Mathf.Repeat(hour-SunDown, 24)/(24-SunDown+SunUp);
            var direction = Quaternion.Euler(Mathf.Lerp(8, 172, arc), 118, 0);
            // The light changes hands between sun and moon. It fades out first, so nobody sees the shadows jump.
            float handover = Mathf.Clamp01(Mathf.Min(arc, 1-arc)*26);
            float grey = Buried ? 0 : Now.Grey;
            float lum = k.Mid.grayscale;
            var cloudy = new Color(lum, lum*1.02f, lum*1.08f)*.75f;
            Color top = Color.Lerp(k.Top, cloudy*.8f, grey), mid = Color.Lerp(k.Mid, cloudy, grey), low = Color.Lerp(k.Low, cloudy*1.15f, grey), fog = Color.Lerp(k.Fog, cloudy, grey);
            Color sunColour = k.Sun, glow = k.FogSun*(1-grey*.85f);
            float power = k.Power*(1-grey*.72f)*handover;
            float other = Mathf.Max(Rift*.55f, Now.Fold*.7f);
            if (other > 0)
            {
                float bright = Mathf.Lerp(.35f, 1, 1-Night);
                top = Color.Lerp(top, Kit.Hex("#2A1650", 1+bright), other);
                mid = Color.Lerp(mid, Kit.Hex("#6A4C88", bright*1.3f), other*.65f);
                low = Color.Lerp(low, Kit.Hex("#C8709C", bright), Now.Fold*.45f);
                fog = Color.Lerp(fog, Kit.Hex("#7C5C94", bright), Now.Fold*.5f);
            }
            fog = Color.Lerp(fog, mood.Fog*Mathf.Lerp(1, .12f, Night)*Mathf.Max(.4f, fog.grayscale*1.6f), mood.FogShare*.6f);
            if (Studio) { direction = Quaternion.Euler(42, 150, 0); power = 1.6f; sunColour = Color.white; }
            sun.transform.rotation = direction;
            sun.color = sunColour.gamma;
            sun.intensity = power;
            RenderSettings.ambientSkyColor = (Color.Lerp(top, mid, .55f)*1.15f).gamma;
            RenderSettings.ambientEquatorColor = (Color.Lerp(mid, low, .5f)*.82f).gamma;
            RenderSettings.ambientGroundColor = (fog*.42f).gamma;
            RenderSettings.ambientIntensity = 1;

            Vector3 toLight = -sun.transform.forward;
            clouds += new Vector2(.7f, .35f)*(dt*(1+Now.Wind*5)/CloudSize*6);
            clouds = new Vector2(Mathf.Repeat(clouds.x, 1), Mathf.Repeat(clouds.y, 1));
            Vector("_NxSkyTop", top);
            Vector("_NxSkyMid", mid);
            Vector("_NxSkyLow", low);
            Vector("_NxSunColor", sunColour*Mathf.Max(.25f, power*.6f));
            Vector("_NxCloud", new Vector4(Now.Cover, 1-grey*.35f, flash, Now.Fold));
            Vector("_NxCloudShadow", new Vector4(clouds.x, clouds.y, 1/CloudSize, Studio ? 0 : Now.CloudShadow*(1-Night)));
            Vector("_NxRift", new Vector4(RiftDir.x, RiftDir.y, RiftDir.z, Rift));
            Vector("_NxFogColor", Studio ? Kit.Hex("#20242C") : fog);
            Vector("_NxFogSun", glow);
            Vector("_NxFogParams", new Vector4(Studio ? .0004f : k.Density*Now.Fog, .0045f, 0, 8));
            float dawn = Mathf.Clamp01(1-Mathf.Abs(Hour-6.6f)/1.8f);
            Vector("_NxMist", new Vector4(Studio ? 0 : (Now.Mist+dawn*.45f)*.010f, .09f, -3, 0));
            Vector("_NxWeather", new Vector4(Studio ? 0 : Wet, Now.Wind, Studio ? 0 : Night, Studio ? 0 : Now.Rain));
            Vector("_NxSunDir", new Vector4(toLight.x, toLight.y, toLight.z, day || Studio ? 0 : 1));   // w tells the sky shader to draw the moon
            var p = Profiles.Now;
            Vector("_NxShafts", new Vector4(Studio ? .15f : Now.Shafts*Mathf.Lerp(1, .5f, Night), p.ShaftSteps, 140, .6f));
            Vector("_NxDither", new Vector4(dither, p.Dither > 0 ? Time.frameCount%8*5.588f : 0, 0, 0));
        }
        static void Vector(string name, Vector4 v) => Shader.SetGlobalVector(name, v);

        void Reflections(Vector3 cam)
        {
            float now = Time.unscaledTime;
            if (now > nextEnvironment) { nextEnvironment = now+12; DynamicGI.UpdateEnvironment(); }
            if (!probe.enabled || now < nextProbe) return;
            nextProbe = now+Profiles.Now.ProbeEvery;
            probe.transform.position = cam+Vector3.up*3;
            probe.RenderProbe();
        }

        void Falling(Vector3 cam)
        {
            var e = rain.emission;
            e.rateOverTime = Studio ? 0 : 2600*Now.Rain*Mathf.Min(1, Fx.Density);
            rain.transform.position = cam+Vector3.up*14;
            var f = flakes.emission;
            f.rateOverTime = Studio ? 0 : 46*Now.Fold*Mathf.Min(1, Fx.Density);
            flakes.transform.position = cam+Vector3.up*2;
        }

        void Sound(Vector3 cam)
        {
            bool city = Vector3.Distance(Kit.Flat(cam), Vector3.zero) < 420, wild = city && cam.z > 235;
            float step = Time.unscaledDeltaTime*.6f;
            void Level(AudioSource s, float v) { if (s) s.volume = Mathf.MoveTowards(s.volume, v*Sfx.Effects, step); }
            Level(rainLoop, city ? Now.Rain*.6f : 0);
            Level(cityLoop, city && !wild ? .42f*Mathf.Lerp(1, .4f, Mathf.Clamp01(cam.y/160)) : 0);
            Level(wildLoop, wild ? .5f : 0);
        }

        void Lightning(Vector3 cam)
        {
            flash = Mathf.MoveTowards(flash, 0, Time.deltaTime*4);
            bool storm = Weather == Sky.Storm && Now.Rain > .5f, fold = Weather == Sky.Fold && Now.Fold > .6f;
            if (!storm && !fold || Studio || Time.time < thunder) return;
            thunder = Time.time+Kit.R(6, 16)*(fold ? 1.6f : 1);
            Vector3 at = cam+Quaternion.Euler(0, Kit.R(0, 360), 0)*Vector3.forward*Kit.R(250, 500);
            at.y = 0;
            flash = 1;
            Fx.Lightning(at+Vector3.up*320, at, 16, fold ? Fx.Magenta : Color.white*3, fold ? Fx.Cyan : Kit.Hex("#9FC0FF", 2), .28f);
            Sfx.Play("thunder", at, 1, 1, 90);
        }

        void Lamps()
        {
            for (int i = 0; i < glows.Count; i++)
            {
                var g = glows[i];
                float k = Mathf.Lerp(g.Day, 1, Mathf.Max(Mathf.InverseLerp(.25f, .6f, Night), Now.Grey*.6f));
                if (!g.M || Mathf.Abs(k-g.Last) < .01f) continue;
                g.Last = k;
                g.M.SetColor(Kit.EmissionId, g.Full*k);
                glows[i] = g;
            }
        }

        void Grading(float dt)
        {
            Hurt = Mathf.MoveTowards(Hurt, 0, dt*1.4f);
            Focus = Mathf.MoveTowards(Focus, Time.timeScale < .6f ? 1 : 0, dt*4);
            // Bright moments fade quickly and never exceed one and a half stops, so enemies stay visible.
            Exposure = Mathf.MoveTowards(Mathf.Clamp(Exposure, -1.5f, 1.5f), 0, dt*1.9f);
            Shelter = Mathf.MoveTowards(Shelter, Roofed ? 1 : 0, dt*1.2f);
            vignette.intensity.value = .2f+Hurt*.28f+Focus*.14f;
            vignette.color.value = Color.Lerp(Color.black, new Color(.5f, .03f, .02f), Hurt);
            chroma.intensity.value = Mathf.Clamp01(Hurt*.6f+Speed*.35f+Focus*.4f);
            lens.intensity.value = -Speed*.22f;
            grade.saturation.value = mood.Colour+Now.Colour-Focus*38-Hurt*20;
            grade.contrast.value = mood.Contrast;
            // Gamma instead of exposure: dark parts open up while the sky and lamps keep their drawing.
            tone.gamma.value = new Vector4(1, 1, 1, Settings.Brightness-1);
            grade.postExposure.value = Mathf.Clamp(.25f+Exposure+Night*.35f+Now.Light+Shelter*.45f, -.8f, 1.6f);
            bloom.intensity.value = Mathf.Lerp(.62f, .5f, Mathf.Clamp01(Exposure))+Now.Fold*.12f;
            white.temperature.value = mood.Warm-Now.Grey*6;
            white.tint.value = mood.Tint+Now.Fold*10;
        }
    }
}
