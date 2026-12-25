using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine.Rendering;
#pragma warning disable
// Rendering stand-ins of the simulation: values are stored and checked, nothing is drawn.
namespace UnityEngine
{
    public class Shader : Object
    {
        public bool isSupported => true;
        HashSet<string> declared;
        /// <summary>Property names of the real .shader file, so that a typo in the game code shows up here.</summary>
        public bool Declares(string property)
        {
            if (declared == null)
            {
                declared = new();
                string file = Path.Combine(Sim.Res, "Shaders", name.Substring(name.LastIndexOf('/')+1)+".shader");
                if (File.Exists(file)) foreach (System.Text.RegularExpressions.Match m in System.Text.RegularExpressions.Regex.Matches(File.ReadAllText(file), @"(_\w+)\s*\([\x22]")) declared.Add(m.Groups[1].Value);
            }
            return declared.Count == 0 || declared.Contains(property);
        }
        static readonly Dictionary<string, int> ids = new(); public static readonly Dictionary<string, object> G = new(); public static int PropertyToID(string n) { if (!ids.TryGetValue(n, out int i)) ids[n] = i = ids.Count+1; return i; } public static string Name(int i) => ids.First(k => k.Value == i).Key; public static Shader Find(string n) => new Shader { name = n }; public static void SetGlobalVector(string n, Vector4 v) { if (((Vector3)v).Bad) Debug.LogError("NaN in global "+n); G[n] = v; } public static void SetGlobalFloat(string n, float v) => G[n] = v; public static void SetGlobalColor(string n, Color v) => G[n] = v; public static void SetGlobalVector(int n, Vector4 v) => G[Name(n)] = v; public static void SetGlobalTexture(string n, Texture v) => G[n] = v; public static void SetGlobalVectorArray(string n, Vector4[] v) => G[n] = v; public static void SetGlobalVectorArray(int n, Vector4[] v) => G[Name(n)] = v; public static void SetGlobalTexture(int n, Texture v) => G[Name(n)] = v; public static Vector4 GetGlobalVector(string n) => G.TryGetValue(n, out var v) && v is Vector4 q ? q : default; public static void EnableKeyword(string s) { } public static void DisableKeyword(string s) { }
    }

    public class Material : Object
    {
        static readonly HashSet<string> told = new();
        void Known(int i)
        {
            string p = Shader.Name(i);
            bool broadcast = p == "_State" || p == "_RevealColor";   // NxModel.State writes these to every part, Unity ignores what a shader lacks
            if (!broadcast && !shader.Declares(p) && told.Add(shader.name+p)) Debug.LogError($"shader {shader.name} has no property {p} (material {name})");
        }
        public Shader shader; public Dictionary<int, object> P = new(); public bool enableInstancing; public int renderQueue; public Material(Shader s) { if (s is null) throw new ArgumentNullException("shader"); shader = s; name = s.name; } public Material(Material m) { shader = m.shader; name = m.name; foreach (var k in m.P) P[k.Key] = k.Value; } static int I(string n) => Shader.PropertyToID(n); void S(int i, object v) { if (Dead) throw new MissingReferenceException("Material destroyed"); Known(i); P[i] = v; } public void SetVector(int i, Vector4 v) { if (float.IsNaN(v.x+v.y+v.z+v.w)) Debug.LogError("NaN in material "+name); S(i, v); } public void SetVector(string n, Vector4 v) => SetVector(I(n), v); public void SetColor(int i, Color v) => S(i, v); public void SetColor(string n, Color v) => S(I(n), v); public void SetFloat(int i, float v) => S(i, v); public void SetFloat(string n, float v) => S(I(n), v); public void SetInt(string n, int v) => S(I(n), v); public void SetTexture(string n, Texture v) => S(I(n), v); public void SetTexture(int n, Texture v) => S(n, v); public Vector4 GetVector(int i) => P.TryGetValue(i, out var v) ? v is Color c ? (Vector4)c : (Vector4)v : default; public Vector4 GetVector(string n) => GetVector(I(n)); public Color GetColor(int i) => P.TryGetValue(i, out var v) ? (Color)v : Color.white; public Color GetColor(string n) => GetColor(I(n)); public float GetFloat(string n) => P.TryGetValue(I(n), out var v) ? (float)v : 0; public void SetTextureOffset(string n, Vector2 v) { } public void SetTextureScale(string n, Vector2 v) { } public void EnableKeyword(string s) { } public void DisableKeyword(string s) { } public bool HasProperty(string n) => shader.Declares(n); public bool HasProperty(int n) => shader.Declares(Shader.Name(n)); public Color color { get => GetColor("_Color"); set => SetColor("_Color", value); } public Texture mainTexture;
    }

    public static class QualitySettings { static int q = 2; public static string[] names = { "VeryLow", "Low", "Medium", "High", "Ultra", "Extreme", "Cinematic", "UltraPlus" }; public static int vSyncCount; public static float lodBias, shadowDistance; public static int globalTextureMipmapLimit; public static int GetQualityLevel() => q; public static void SetQualityLevel(int i, bool b = true) => q = i; }

    public static class SystemInfo { public static float batteryLevel = -1; public static BatteryStatus batteryStatus; public static bool supportsComputeShaders = true, supportsGeometryShaders = true; public static int graphicsShaderLevel = 50; public static string graphicsDeviceVersion = "none"; public static int systemMemorySize = 16000, graphicsMemorySize = 4000, processorCount = 4; public static string graphicsDeviceName = "none (simulation)", deviceModel = ""; public static GraphicsDeviceType graphicsDeviceType; public static bool supportsVibration; public static string operatingSystem = ""; }

    public class ReflectionProbe : Behaviour { public ReflectionProbeMode mode; public ReflectionProbeRefreshMode refreshMode; public ReflectionProbeTimeSlicingMode timeSlicingMode; public int resolution, importance, cullingMask; public Vector3 size, center; public bool hdr, boxProjection; public float nearClipPlane, farClipPlane, shadowDistance, intensity; public ReflectionProbeClearFlags clearFlags; public int RenderProbe() => 0; public bool IsFinishedRendering(int id) => true; }
}
namespace UnityEngine
{
    public enum BatteryStatus { Unknown, Charging, Discharging, NotCharging, Full }
    public struct FrameTiming { public double cpuFrameTime, cpuMainThreadFrameTime, cpuRenderThreadFrameTime, gpuFrameTime; }
    public static class FrameTimingManager { public static void CaptureFrameTimings() { } public static uint GetLatestTimings(uint n, FrameTiming[] t) => 0; }
    public class Display { public static Display main = new(); public int systemWidth = 1920, systemHeight = 1080; }
}
namespace UnityEngine.Rendering
{
    public enum GPUResidentDrawerMode { Disabled, InstancedDrawing }
}
namespace UnityEngine.Rendering.Universal
{
    public class UniversalRenderPipelineAsset : RenderPipelineAsset
    {
        public float renderScale = 1, shadowDistance;
        public int shadowCascadeCount, msaaSampleCount;
        public UpscalingFilterSelection upscalingFilter;
        public GPUResidentDrawerMode gpuResidentDrawerMode;
    }
    public enum UpscalingFilterSelection { Auto, Linear, Point, FSR, STP }

    public enum AntialiasingQuality { Low, Medium, High }
    public class UniversalAdditionalCameraData : MonoBehaviour { public AntialiasingQuality antialiasingQuality; public bool renderPostProcessing, renderShadows, requiresDepthTexture, requiresColorTexture; public AntialiasingMode antialiasing; }
}
namespace UnityEngine.Profiling
{
    public static class Profiler { public static long GetTotalAllocatedMemoryLong() => GC.GetTotalMemory(false); public static long GetMonoUsedSizeLong() => GC.GetTotalMemory(false); }
}
namespace Unity.Profiling
{
    /// <summary>Counters do not exist in the simulation, so the panel has to show its dash.</summary>
    public struct ProfilerCategory { public static ProfilerCategory Render, Memory; }
    public struct ProfilerRecorder { public bool Valid => false; public long LastValue => 0; public static ProfilerRecorder StartNew(ProfilerCategory c, string name) => default; public void Dispose() { } }
}
