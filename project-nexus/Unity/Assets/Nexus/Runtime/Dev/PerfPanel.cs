using System.Text;
using Unity.Profiling;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Profiling;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>
    /// Small measurement panel, F3 or the setting "Performance panel". Works everywhere, also in the showroom.
    /// It shows only what the platform really measures. A dash means that the counter does not exist in this build.
    /// </summary>
    public sealed class PerfPanel : MonoBehaviour
    {
        static PerfPanel me;
        readonly FrameStats stats = new FrameStats();
        readonly StringBuilder line = new StringBuilder(512);
        ProfilerRecorder draws, passes, triangles, used, graphics;
        Text text;
        GameObject panel;
        bool recording;
        float next;

        public static void Create(Transform root)
        {
            me = Kit.Child(root, "Performance").gameObject.AddComponent<PerfPanel>();
        }

        /// <summary>The text as it is on screen, empty while the panel is closed.</summary>
        public static string Now => me && me.panel && me.panel.activeSelf ? me.text.text : "";
        public static FrameStats Stats => me ? me.stats : null;

        public static void Toggle()
        {
            Settings.PerfPanel = !Settings.PerfPanel;
        }

        void Build()
        {
            var canvas = Ui.Canvas(transform, "Performance", 900);
            var raycast = canvas.GetComponent<GraphicRaycaster>();
            if (raycast) raycast.enabled = false;
            var box = Ui.Panel(canvas.transform, new Color(.03f, .045f, .065f, .78f)).At(0, 1, 16, -16, 470, 214, 0, 1);
            panel = box.gameObject;
            text = Ui.Text(box.transform, "", 19, Ui.Cream, TextAnchor.UpperLeft).Fill(14, 10, 10, 8);
        }

        void Record(bool on)
        {
            if (recording == on) return;
            recording = on;
            if (!on)
            {
                draws.Dispose();
                passes.Dispose();
                triangles.Dispose();
                used.Dispose();
                graphics.Dispose();
                return;
            }
            draws = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Draw Calls Count");
            passes = ProfilerRecorder.StartNew(ProfilerCategory.Render, "SetPass Calls Count");
            triangles = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Triangles Count");
            used = ProfilerRecorder.StartNew(ProfilerCategory.Memory, "System Used Memory");
            graphics = ProfilerRecorder.StartNew(ProfilerCategory.Memory, "Gfx Used Memory");
        }

        void OnDestroy() => Record(false);

        void Update()
        {
            float ms = Time.unscaledDeltaTime*1000;
            if (ms > 0 && ms < 1000) stats.Add(ms);
            if (Keyboard.current != null && Keyboard.current.f3Key.wasPressedThisFrame) Toggle();
            bool show = Settings.PerfPanel;
            if (show && !panel) Build();
            if (panel && panel.activeSelf != show) panel.SetActive(show);
            Record(show);
            if (!show || Time.unscaledTime < next) return;
            next = Time.unscaledTime+.25f;
            Write();
        }

        static string Many(ProfilerRecorder r, float unit, string name, string format = "0")
        {
            return r.Valid && r.LastValue > 0 ? (r.LastValue/unit).ToString(format)+name : "–";
        }

        void Write()
        {
            float mean = stats.Average;
            var size = Settings.Internal;
            line.Clear();
            line.Append($"{(mean > 0 ? 1000/mean : 0):0} fps   {mean:0.0} ms   95 %: {stats.Percentile(.95f):0.0} ms\n");
            line.Append($"CPU {Cost(AutoQuality.CpuMs)}   GPU {Cost(AutoQuality.GpuMs)}\n");
            line.Append($"{Loc.T("Draw calls")} {Many(draws, 1, "")}   {Loc.T("State changes")} {Many(passes, 1, "")}\n");
            line.Append($"{Loc.T("Triangles")} {Many(triangles, 1e6f, " M", "0.00")}\n");
            line.Append($"{Loc.T("Memory")} {Many(used, 1048576, " MB")}   {Loc.T("Graphics")} {Many(graphics, 1048576, " MB")}   {Loc.T("Script")} {Profiler.GetMonoUsedSizeLong()/1048576} MB\n");
            line.Append($"{Loc.T(Settings.LevelNames[Settings.Level])}{(Settings.Auto ? " ("+Loc.T("automatic")+")" : "")}   {size.x}x{size.y} > {Screen.width}x{Screen.height}\n");
            line.Append($"{Loc.T("Particles")} {Fx.Particles}/{Profiles.Now.ParticleLimit}   {Loc.T("Effects")} {Fx.Surfaces}/{Profiles.Now.Surfaces}");
            text.text = line.ToString();
        }
        static string Cost(float ms) => ms > .01f ? ms.ToString("0.0")+" ms" : "–";
    }
}
