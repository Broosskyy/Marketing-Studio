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
    ///   Look.Preset = "elven_forest";    sky and mood of a region from Data/light.json instead of the hour, "" ends it
    ///   Climate.Set("harrenmark", 3);    the air of another place, see Climate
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
        /// <summary>The camera is in the halls below the city. No sky reaches them, so hour and weather outside must not change their light.</summary>
        public static bool Buried;
        public static Vector3 RiftDir = new Vector3(0, .5f, 1);
        public static float Hurt, Focus, Speed;
        public static bool Studio;
        /// <summary>Name of a mood with its own sky. The light of regions that are not built yet can be tried on any place.</summary>
        public static string Preset = "";
        /// <summary>Camera whose picture sets the lens instead of the player's, for measurements.</summary>
        public static Camera Watch;
        /// <summary>What the lens adds by itself, in stops.</summary>
        public static float Auto { get; private set; }
        /// <summary>Last measured brightness, logarithm before exposure.</summary>
        public static float Measured => me && me.meter != null && me.meter.Known ? me.meter.Value : 0;
        public static Air Now;
        public static bool Raining => Now.Rain > .05f;

        Light sun;
        Material sky;
        ReflectionProbe probe;
        Volume volume;
        Bloom bloom;
        ColorAdjustments grade;
        LiftGammaGain tone;
        ShadowsMidtonesHighlights parts;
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
        Mood mood, moodTo;
        Meter meter;
        float goal, probeHour, hourWas;
        /// <summary>The mirror image shows this hour. Pictures of a test wait for it.</summary>
        public static bool MirrorReady => !me || !me.probe.enabled || me.probing < 0 && Mathf.Abs(Mathf.DeltaAngle(Hour*15, me.probeHour*15)) <= 9;
        /// <summary>Seconds until the reflections are taken again.</summary>
        public static float MirrorPause => me ? me.nextProbe-Time.unscaledTime : 0;
        int seen, jumps, probing = -1;
        Vector3 probeAt;
        string preset = "";
        Vector2 clouds, drift;
#if !NEXUS_SIM
        Clouds dome;
        Weather falling;
#endif
        /// <summary>How high the sun stands, 0 at the horizon and at night, 1 from about forty degrees on.</summary>
        float high = 1;
        float boomAt = -1;
        Vector3 boom;
        /// <summary>The clouds in the sky fit to the hour and the weather. Pictures of a test wait for it.</summary>
        public static bool CloudsReady
        {
#if NEXUS_SIM
            get => true;
#else
            get => !me || me.dome == null || Climate.Old || me.dome.Ready;
#endif
        }
        float nextProbe, nextEnvironment, thunder, nextMood, nextDrift, flash, windWay;
        bool lawns;
        Sky drifted;
        readonly List<Glow> glows = new List<Glow>();

        /// <summary>A shared lamp material that follows the time of day.</summary>
        struct Glow { public Material M; public Color Full; public float Day; public float Last; }

        // ---------------------------------------------------------------- setup
        public static void Create(Transform root)
        {
            Hour = 17.35f;
            Rift = Hurt = Focus = Speed = Wet = Exposure = Auto = 0;
            Buried = false;
            Preset = "";
            Watch = null;
            Ambience.Load();
            Climate.Load();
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
            Climate.Changed += Moved;
            mood = moodTo = Mood.Named("city");
            meter = Meter.Create();
            nextDrift = 300;
            Shader.SetGlobalTexture("_NxNoiseTex", NoiseTexture());
            BuildSky();
#if !NEXUS_SIM
            dome = Clouds.Create();
            falling = Nexus.Weather.Create();
#endif
            BuildGrading();
            BuildParticles();
            BuildShafts();
            rainLoop = Sfx.Loop("rain_loop", transform, 5, true);
            cityLoop = Sfx.Loop("city_loop", transform, 5, true);
            wildLoop = Sfx.Loop("wild_loop", transform, 5, true);
            foreach (var (name, day) in new[] { ("lamp_warm", .02f), ("sign_amber", .45f), ("sign_coral", .45f), ("sign_teal", .45f), ("sign_white", .4f), ("molten", 1) })
            {
                if (Kit.Def(name) == null) continue;
                var m = Kit.Mat(name);
                var full = m.GetColor(Kit.EmissionId);
                // Strong colours lose their hue long before white does: glowing metal would turn yellow.
                float most = Mathf.Max(.01f, full.maxColorComponent), pale = Mathf.Sqrt(Mathf.Min(full.r, Mathf.Min(full.g, full.b))/most);
                full *= Mathf.Min(1, Mathf.Lerp(.7f, Ambience.Table.grade.bulb, pale)/most);
                glows.Add(new Glow { M = m, Full = full, Day = day, Last = -1 });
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
            var g = Ambience.Table.grade;
            p.Add<Tonemapping>().mode.Override(g.curve == "aces" ? TonemappingMode.ACES : TonemappingMode.Neutral);
            bloom = p.Add<Bloom>();
            bloom.threshold.Override(g.threshold);
            bloom.intensity.Override(g.bloom);
            bloom.scatter.Override(g.scatter);
            bloom.highQualityFiltering.Override(true);
            grade = p.Add<ColorAdjustments>();
            grade.contrast.Override(7);
            grade.saturation.Override(7);
            grade.postExposure.Override(.25f);
            grade.colorFilter.Override(Color.white);
            tone = p.Add<LiftGammaGain>();
            tone.gamma.Override(new Vector4(1, 1, 1, 0));
            parts = p.Add<ShadowsMidtonesHighlights>();
            parts.shadows.Override(new Vector4(1, 1, 1, g.shadow));
            parts.shadowsStart.Override(0);
            parts.shadowsEnd.Override(g.shadowEnd);
            parts.active = g.shadow != 0;
            vignette = p.Add<Vignette>();
            vignette.intensity.Override(.16f);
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
#if !NEXUS_SIM
            me.dome?.Hurry();
#endif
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
        void Update()
        {
#if !NEXUS_SIM
            if (Settings.PerfPanel && UnityEngine.InputSystem.Keyboard.current != null && UnityEngine.InputSystem.Keyboard.current.f4Key.wasPressedThisFrame) Climate.Old = !Climate.Old;
#endif
            Tick(Time.deltaTime);
        }
        void OnDestroy()
        {
            meter?.Dispose();
#if !NEXUS_SIM
            dome?.Dispose();
            falling?.Dispose();
#endif
            Climate.Changed -= Moved;
        }
        /// <summary>Another place or another picture: the mood of the place counts from now on.</summary>
        void Moved() { nextMood = 0; nextProbe = nextEnvironment = 0; Climate.Colours(); }

        void Tick(float dt)
        {
            Hour = Mathf.Repeat(Hour+dt*Rate, 24);
            Climate.Tick(dt);
            Drifting(dt);
            if (dt > 0) Now = Air.Toward(Now, Air.Of[Weather], dt);
            Wet = Now.Wet;
            Vector3 cam = Cam.View ? Cam.View.transform.position : Vector3.zero;
            if (!lawns && World.Ready && World.I) { lawns = true; Meadow.Meridian(World.I.City); Climate.Colours(); }
            // The gusts travel on. Their way is summed up, so a change of the wind never makes the fields jump.
            float blow = (.22f+Now.Wind*.9f)*Climate.Now.Wind;
            windWay = Mathf.Repeat(windWay+dt*(2.5f+blow*7), 7400);
            Vector("_NxWind", new Vector4(.89f, .45f, blow, windWay));
            District(cam, dt);
            Daylight(dt);
            bool other = Surroundings(cam);
            Reflections(cam, other);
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
            bool busy = Nexus.Weather.Hold || Rift > 0 || Life.Panic || Mawgrid.Now || Game.State != Mode.Play;
            if (busy || (nextDrift -= dt) > 0) return;
            nextDrift = Climate.Pause;
            Weather = drifted = Climate.Next(Weather);
        }

        void District(Vector3 cam, float dt)
        {
            bool switched = Preset != preset || Climate.Jumped;
            Climate.Jumped = false;
            if ((nextMood -= dt) <= 0 || switched) { nextMood = .5f; moodTo = Preset.Length > 0 ? Mood.Named(Preset) : Studio || !World.Ready ? Mood.Named("city") : Climate.Mood.Length > 0 ? Mood.Named(Climate.Mood) : Mood.At(cam); }
            mood = switched ? moodTo : Mood.Toward(mood, moodTo, 1-Mathf.Exp(-dt*.8f));
            if (!switched) return;
            preset = Preset;
#if !NEXUS_SIM
            dome?.Hurry();
#endif
            Ambience.Snap();
            nextProbe = nextEnvironment = 0;
        }

        void Daylight(float dt)
        {
            float hour = Buried ? BuriedHour : Hour;
            var region = mood.Preset;
            // The halls below and the atelier were lit with the sky of 0.3.1 and keep it.
            bool classic = Climate.Old || Buried || Studio;
            var air = Climate.Now;
            var k = region != null ? SkyKey.Of(region.sky) : classic ? SkyKey.At(keys, hour) : Climate.At(hour);
            bool day;
            float arc;
            Quaternion direction;
            if (classic || region != null)
            {
                day = region != null ? region.night < .7f : hour > SunUp && hour < SunDown;
                Night = day ? Mathf.Max(Mathf.InverseLerp(7.2f, SunUp, hour), Mathf.InverseLerp(18.6f, SunDown, hour)) : 1;
                arc = day ? (hour-SunUp)/(SunDown-SunUp) : Mathf.Repeat(hour-SunDown, 24)/(24-SunDown+SunUp);
                direction = Quaternion.Euler(Mathf.Lerp(8, 172, arc), 118, 0);
            }
            else
            {
                var path = Climate.Sun(hour);
                day = path.Day;
                arc = path.Arc;
                Night = path.Night;
                direction = path.Turn;
            }
            // The light changes hands between sun and moon. It fades out first, so nobody sees the shadows jump.
            float handover = Mathf.Clamp01(Mathf.Min(arc, 1-arc)*26);
            if (region != null) { Night = region.night; direction = Quaternion.Euler(region.height, region.turn, 0); handover = 1; }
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
            if (classic || region != null) Ambience.Sky(top, mid, low, fog, sunColour*power, toLight, Night, mood);
            else
            {
                // The sky may be as violet as it wants, what it throws on walls and ground keeps only a part of that. Otherwise stone, grass and wood all take the same colour, most of all under a low sun.
                float keep = Mathf.Lerp(.24f, .72f, day ? Mathf.Clamp01(toLight.y*1.5f) : .25f);
                Color Pale(Color c) { float l = Ambience.Lum(c); return Color.Lerp(new Color(l, l, l*1.04f), c, keep)*air.Shade*(1+.60f*Night); }   // nights stay as readable as in the old picture
                Ambience.Sky(Pale(top), Pale(mid), Pale(low), Pale(fog), sunColour*power, toLight, Night, mood);
                RenderSettings.ambientSkyColor = (Color.Lerp(Pale(top), Pale(mid), .55f)*1.15f).gamma;
                RenderSettings.ambientEquatorColor = (Color.Lerp(Pale(mid), Pale(low), .5f)*.82f).gamma;
                high = day ? Mathf.Clamp01(toLight.y*1.5f) : 0;
            }
            Heavens(classic || region != null, air, sunColour*power, mid*air.Shade, grey);
            float size = classic || region != null ? CloudSize : air.Size;
            drift += new Vector2(.7f, .35f)*(dt*(1+Now.Wind*5)/size*6);
            // Every fourth repeat is the same again, see NxCloudField.
            clouds = new Vector2(Mathf.Repeat(drift.x, 4), Mathf.Repeat(drift.y, 4));
            Vector("_NxSkyTop", top);
            Vector("_NxSkyMid", mid);
            Vector("_NxSkyLow", low);
            Vector("_NxSunColor", sunColour*Mathf.Max(.25f, power*.6f));
            Vector("_NxCloud", new Vector4(region != null ? region.cover : classic ? Now.Cover : Mathf.Clamp01(Now.Cover+air.Cover), 1-grey*.35f, flash, Now.Fold));
            Vector("_NxCloudShadow", new Vector4(clouds.x, clouds.y, 1/size, Studio ? 0 : Now.CloudShadow*(1-Night)));
            Vector("_NxRift", new Vector4(RiftDir.x, RiftDir.y, RiftDir.z, Rift));
            Vector("_NxFogColor", Studio ? Kit.Hex("#20242C") : Color.Lerp(fog, Ambience.Here.Fog, Ambience.Here.Haze*Ambience.Here.Inside));
            Vector("_NxFogSun", glow);
            Vector("_NxFogParams", new Vector4(Studio ? .0004f : k.Density*Now.Fog, classic ? .0045f : air.Layer, classic ? 0 : air.Ground, 8));
            // w tells the shaders whether they draw the new picture or the one of 0.3.1.
            Vector("_NxAirTint", classic || region != null ? new Vector4(1, 1, 1, classic ? 0 : 1) : new Vector4(air.Extinct.r, air.Extinct.g, air.Extinct.b, 1));
            float dawn = classic ? Mathf.Clamp01(1-Mathf.Abs(Hour-6.6f)/1.8f)*.45f : Climate.Dawn(Hour);
            Vector("_NxMist", new Vector4(Studio ? 0 : (Now.Mist+(region != null ? region.mist : dawn))*.010f, .09f, classic ? -3 : air.Ground-3, 0));
            Vector("_NxWeather", new Vector4(Studio ? 0 : Wet, Now.Wind, Studio ? 0 : Night, Studio ? 0 : Now.Rain));
            Vector("_NxSunDir", new Vector4(toLight.x, toLight.y, toLight.z, day || Studio ? 0 : 1));   // w tells the sky shader to draw the moon
            var p = Profiles.Now;
            // Wet air and a low sun behind the viewer: a rainbow while the shower moves off.
            float bow = classic || region != null || !day ? 0 : Mathf.Clamp01(Wet*1.6f)*Mathf.Clamp01(1-Now.Rain*2.2f)*(1-grey)*(1-Night)*Mathf.InverseLerp(.72f, .5f, toLight.y)*Mathf.Clamp01(Now.Mist*3+.35f);
            Vector("_NxSkyMore", new Vector4(air.Cirrus*(1-grey*.6f), air.Stars, air.MoonSize, bow));
#if !NEXUS_SIM
            if (!classic && dome != null) dome.Tick(dt, Cam.View ? Cam.View.transform.position : Vector3.zero, drift, size, region != null ? 1 : air.Tower);
#endif
            Vector("_NxShafts", new Vector4(Studio ? .15f : Now.Shafts*(region != null ? region.shafts : 1)*Mathf.Lerp(1, .5f, Night), p.ShaftSteps, 140, .6f));
            Vector("_NxDither", new Vector4(dither, p.Dither > 0 ? Time.frameCount%8*5.588f : 0, 0, 0));
        }
        static void Vector(string name, Vector4 v) => Shader.SetGlobalVector(name, v);

        /// <summary>What stands in the sky besides sun and moon, and the bright edge of figures: warm on the side of the light, violet on the other.</summary>
        static void Heavens(bool off, in Climate.State air, Color light, Color sky, float grey)
        {
            if (off) { foreach (string n in new[] { "_NxPlanet", "_NxWhirl", "_NxRimWarm", "_NxRimCool" }) Vector(n, Vector4.zero); return; }
            Vector3 cam = Cam.View ? Cam.View.transform.position : Vector3.zero, at = (Vector3)air.Whirl-cam, p = air.PlanetAt;
            float far = Mathf.Max(1, at.magnitude), veil = 1-grey*.85f, room = 1-Ambience.Here.Inside*.7f;
            at /= far;
            Vector("_NxPlanet", new Vector4(p.x, p.y, p.z, Mathf.Sin(air.Planet*Mathf.Deg2Rad)));
            Vector("_NxPlanetBall", new Vector4(air.Ball.r, air.Ball.g, air.Ball.b, Mathf.Lerp(.55f, 1.1f, Night)*veil));
            Vector("_NxPlanetRing", air.Ring);
            // From very far the whirl keeps a readable size.
            Vector("_NxWhirl", new Vector4(at.x, at.y, at.z, air.WhirlPower > .01f ? Mathf.Clamp(air.Whirl.w/far, .10f, .55f) : 0));
            Vector("_NxWhirlTint", new Vector4(air.WhirlColour.r, air.WhirlColour.g, air.WhirlColour.b, air.WhirlPower*Mathf.Lerp(.75f, 1.1f, Night)*(1-grey*.4f)));
            // The edge has to beat a wall that stands in the sun, so it grows with the light of the hour. In rooms the lamps do most of it.
            Color warm = light*(1.0f*air.Rim*room), cool = (sky*2.4f+new Color(.12f, .08f, .30f))*(air.Rim*room);
            Vector("_NxRimWarm", warm);
            Vector("_NxRimCool", cool);
        }

        /// <summary>One value per light of the atelier: studio, dusk, noon, neon, silhouette.</summary>
        static readonly float[] stage = { 1, .7f, 1.3f, .45f, .08f };

        /// <summary>Rooms around the camera, and what the place under it wants from the lens.</summary>
        bool Surroundings(Vector3 cam)
        {
            var g = Ambience.Table.grade;
            var open = new Ambience.Place
            {
                Exposure = mood.Exposure+Night*(g.night+mood.Dark)+Now.Light, Low = g.low, High = g.high, Meter = Mathf.Lerp(g.meterDay, g.meterNight, Night), Warm = mood.Warm, Tint = mood.Tint, Contrast = mood.Contrast, Colour = mood.Colour,
                Figure = mood.Figure*Mathf.Lerp(.35f, 1, Night), Fog = Color.white*.5f,
            };
            if (!Climate.Old && !Buried && !Studio && mood.Preset == null)
            {
                // By day the place has its own colours, the night keeps what was measured for it.
                var c = Climate.Now;
                float day = 1-Night;
                open.Warm = Mathf.Lerp(open.Warm, open.Warm*c.Warmth+c.Warm, day);
                open.Tint = Mathf.Lerp(open.Tint, open.Tint*c.Warmth, day);
                open.Contrast += c.Contrast*day;
                open.Colour += c.Colour*day;
                open.Split = c.Split*Mathf.Lerp(.35f, 1, high)*(1-Now.Grey*.5f);
            }
            if (Studio && Showroom.I) Ambience.Stage = Mathf.MoveTowards(Ambience.Stage, stage[Mathf.Clamp(Showroom.I.Light, 0, stage.Length-1)], Time.unscaledDeltaTime*2);
            int tier = Profiles.Now.Tier;
            return Ambience.Tick(cam, Time.unscaledDeltaTime, open, tier == 0 ? 3 : tier == 1 ? 5 : 8);
        }

        /// <summary>The mirror image of the surroundings. Taken again after a while, when the hour jumps and when the camera enters another room, one side of the cube per frame.</summary>
        void Reflections(Vector3 cam, bool other)
        {
            float now = Time.unscaledTime;
            bool late = Mathf.Abs(Mathf.DeltaAngle(Hour*15, probeHour*15)) > 9;
            if (late) probeHour = Hour;
            if (late && Mathf.Abs(Mathf.DeltaAngle(Hour*15, hourWas*15)) > 9)
            {
                Ambience.Snap();   // the hours were skipped, the eye has had its time
#if !NEXUS_SIM
                dome?.Hurry();
#endif
            }
            hourWas = Hour;
            if (now > nextEnvironment || late) { nextEnvironment = now+12; DynamicGI.UpdateEnvironment(); }
            if (!probe.enabled) { Ambience.Mirror = Ambience.Open[0].w; return; }
            if (probing >= 0)
            {
                if (other || late) nextProbe = 0;
                if (!probe.IsFinishedRendering(probing)) return;
                probing = -1;
                Ambience.Mirror = Ambience.Level(probeAt);
            }
            if (!other && !late && now < nextProbe) return;
            nextProbe = now+Profiles.Now.ProbeEvery;
            // Outside the closest things would fill the mirror, inside they are the room.
            var room = Ambience.In;
            probe.nearClipPlane = room != null ? .4f : 6;
            probe.farClipPlane = room != null ? 160 : 900;
            probeAt = room != null ? cam : cam+Vector3.up*3;
            probe.transform.position = probeAt;
            probing = probe.RenderProbe();
        }

        /// <summary>
        /// The lens opens in dark places and closes in bright ones, by less than a stop. It has a goal it walks to slowly, ignores small changes and stands still while something flashes,
        /// so the picture never pumps. After a jump to another place it starts right.
        /// </summary>
        void Lens(float dt)
        {
            if (meter == null) { Auto = 0; return; }
            var g = Ambience.Table.grade;
            var here = Ambience.Here;
            meter.View = Watch ? Watch : Cam.View;
            meter.Tick();
            if (Ambience.Jumped) { jumps = 2; seen = meter.Count+1; }
            if (meter.Known && meter.Count > seen && Mathf.Abs(Exposure) < .02f)
            {
                seen = meter.Count;
                float want = Mathf.Clamp((here.Meter-meter.Value)*g.strength, here.Low, here.High);
                if (jumps > 0) { jumps--; Auto = goal = want; }
                else if (Mathf.Abs(want-goal) > g.still) goal = want;
            }
            goal = Mathf.Clamp(goal, here.Low, here.High);
            Auto = Mathf.MoveTowards(Auto, goal, Mathf.Min(dt, .05f)*g.speed);
        }

        void Falling(Vector3 cam)
        {
            var e = rain.emission;
            bool own = false;
#if !NEXUS_SIM
            if (falling != null)
            {
                own = !Climate.Old;
                falling.Tick(Time.deltaTime, cam, Now, Night, Climate.Old || Studio || Buried);
            }
#endif
            e.rateOverTime = Studio || own ? 0 : 2600*Now.Rain*Mathf.Min(1, Fx.Density);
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
            // Under a roof the rain is heard, but duller.
            Level(rainLoop, city || Climate.Mood.Length > 0 ? Now.Rain*(Nexus.Weather.Roofed ? .34f : .6f) : 0);
            Level(cityLoop, city && !wild ? .42f*Mathf.Lerp(1, .4f, Mathf.Clamp01(cam.y/160)) : 0);
            Level(wildLoop, wild ? .5f : 0);
        }

        void Lightning(Vector3 cam)
        {
            flash = Mathf.MoveTowards(flash, 0, Time.deltaTime*4);
            if (boomAt > 0 && Time.time > boomAt) { boomAt = -1; Sfx.Play("thunder", boom, 1, 1, 90); }
            bool storm = Weather == Sky.Storm && Now.Rain > .5f, fold = Weather == Sky.Fold && Now.Fold > .6f;
            if (!storm && !fold || Studio || Time.time < thunder) return;
            thunder = Time.time+Kit.R(6, 16)*(fold ? 1.6f : 1);
            Vector3 at = cam+Quaternion.Euler(0, Kit.R(0, 360), 0)*Vector3.forward*Kit.R(250, 500);
            at.y = 0;
            flash = 1;
            Fx.Lightning(at+Vector3.up*320, at, 16, fold ? Fx.Magenta : Color.white*3, fold ? Fx.Cyan : Kit.Hex("#9FC0FF", 2), .28f);
            // Sound needs its time: a second for every 340 metres.
            boom = at;
            boomAt = Time.time+Kit.Flat(at-cam).magnitude/340;
        }

        void Lamps()
        {
            for (int i = 0; i < glows.Count; i++)
            {
                var g = glows[i];
                float k = Mathf.Lerp(g.Day, 1, Mathf.Max(Mathf.InverseLerp(.25f, .6f, Night), Now.Grey*.6f, Climate.Old || Buried ? 0 : Mathf.InverseLerp(.66f, .32f, high)*.9f));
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
            Lens(dt);
            var g = Ambience.Table.grade;
            var here = Ambience.Here;
            vignette.intensity.value = .16f+Hurt*.28f+Focus*.14f;
            vignette.color.value = Color.Lerp(Color.black, new Color(.5f, .03f, .02f), Hurt);
            chroma.intensity.value = Mathf.Clamp01(Hurt*.6f+Speed*.35f+Focus*.4f);
            lens.intensity.value = -Speed*.22f;
            grade.saturation.value = here.Colour+g.colour+Now.Colour*(1-here.Inside)-Focus*38-Hurt*20;
            // Contrast as a power around middle grey. The contrast of the pipeline is a straight line in a logarithmic space and turns everything below
            // half a percent into pure black.
            float bend = Mathf.Max(.5f, 1+(here.Contrast+g.contrast)*.01f), hold = 2.474f*(bend-1)/bend;
            grade.contrast.value = 0;
            // Gamma instead of exposure: dark parts open up while the sky and lamps keep their drawing.
            tone.gamma.value = new Vector4(1, 1, 1, Settings.Brightness/bend-1);
            // The new picture has a stronger sun and richer colours, the same flash would fill it with one flat colour. It is shorter there and bleaches instead of dyeing.
            float burst = Climate.Old ? Exposure : Mathf.Min(Exposure, .15f+Exposure*.5f);
            if (!Climate.Old) grade.saturation.value -= Mathf.Clamp01(Exposure)*22;
            grade.postExposure.value = Mathf.Clamp(g.exposure+here.Exposure+Auto+burst, -.8f, 1.8f)+hold;
            bloom.intensity.value = g.bloom*Mathf.Lerp(1, .8f, Mathf.Clamp01(Exposure))+Now.Fold*.10f;
            // Shadows lean toward the sky, lights toward the sun. Only in the open and never in the old picture.
#if !NEXUS_SIM
            parts.active = g.shadow != 0 || here.Split > .01f;
            if (parts.active)
            {
                // Only the colour moves, a tint must not make shadows darker. The volume wants gamma values.
                Vector4 Lean(Color c, float w) { c = Color.Lerp(Color.white, c/Mathf.Max(.05f, Ambience.Lum(c)), here.Split).gamma; return new Vector4(c.r, c.g, c.b, w); }
                parts.shadows.value = Lean(Climate.Now.Shadow, g.shadow);
                parts.highlights.Override(Lean(Climate.Now.Light, 0));
            }
#endif
            white.temperature.value = here.Warm-Now.Grey*6*(1-here.Inside);
            white.tint.value = here.Tint+Now.Fold*10;
        }
    }
}
