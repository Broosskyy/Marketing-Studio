using UnityEngine;

namespace Nexus
{
    /// <summary>Measures the frame time and lets the FrameGovernor choose render scale and level. Also watches the battery saver and the window size.</summary>
    public sealed class AutoQuality : MonoBehaviour
    {
        public static AutoQuality I;
        /// <summary>Smoothed cost of processor and graphics card in milliseconds. 0 when the platform does not measure it.</summary>
        public static float CpuMs, GpuMs;
        readonly FrameTiming[] timing = new FrameTiming[1];
        FrameGovernor governor;
        int width, height;
        float check;

        public static void Create(Transform root)
        {
            I = Kit.Child(root, "Quality").gameObject.AddComponent<AutoQuality>();
        }

        void OnEnable()
        {
            Settings.Applied += Restart;
            Restart();
        }
        void OnDisable() => Settings.Applied -= Restart;

        void Restart()
        {
            if (governor == null) governor = new FrameGovernor(Settings.Level, 0, Profiles.Limit);
            if (governor.Level != Settings.Level || !Settings.Auto) governor.Reset(Settings.Level, 0, Ceiling());
            governor.TargetMs = 1000f/Settings.TargetFps;
            governor.MaxLevel = Ceiling();
        }
        /// <summary>Climbing by itself ends one step above the detected level. Extreme and Cinematic are the player's choice.</summary>
        static int Ceiling() => Device.MaxLevel(Mathf.Clamp(Profiles.Detect()+1, 0, Mathf.Min(Profiles.Limit, Profiles.Ultra)));

        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            Measure(dt);
            if ((check -= dt) <= 0) Watch();
            if (!Settings.Auto || Walkthrough.Fixed || !Application.isFocused || Showroom.Inside) return;
            // With v-sync the frame time never falls below the display interval, so the pure cost is used when it is known.
            float cost = Mathf.Max(CpuMs, GpuMs);
            float ms = cost > .5f ? Mathf.Max(cost, dt*1000 > governor.TargetMs*1.2f ? dt*1000 : 0) : dt*1000;
            var change = governor.Feed(ms, dt);
            if (change == FrameGovernor.Change.None) return;
            Settings.Dynamic = governor.Scale;
            if (change == FrameGovernor.Change.Scale) { Settings.ApplyScale(); return; }
            Settings.Level = governor.Level;
            Settings.Apply();
        }

        void Measure(float dt)
        {
            FrameTimingManager.CaptureFrameTimings();
            if (FrameTimingManager.GetLatestTimings(1, timing) == 0) return;
            float k = 1-Mathf.Exp(-dt*4);
            CpuMs = Mathf.Lerp(CpuMs, (float)timing[0].cpuMainThreadFrameTime, k);
            GpuMs = Mathf.Lerp(GpuMs, (float)timing[0].gpuFrameTime, k);
        }

        void Watch()
        {
            check = 2;
            if (Settings.WantsSaving() != Settings.Saving) Settings.Apply();
            if (width == Screen.width && height == Screen.height) return;
            width = Screen.width;
            height = Screen.height;
            Settings.ApplyScale();
        }
    }
}
