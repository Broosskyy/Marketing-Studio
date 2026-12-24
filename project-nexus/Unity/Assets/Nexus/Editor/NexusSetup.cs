using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Nexus.EditorTools
{
    /// <summary>
    /// Prepares the project on first open (URP assets, quality levels, scene, player settings) and builds it.
    /// Menu: Nexus. Batch mode: -executeMethod Nexus.EditorTools.NexusSetup.BuildWindows (or BuildAndroid, BuildWeb, BuildLinux, Prepare).
    /// </summary>
    [InitializeOnLoad]
    public static class NexusSetup
    {
        public const string ScenePath = "Assets/Nexus/Nexus.unity"; const string Gen = "Assets/Nexus/Generated"; const int Revision = 6;
        static readonly string[] Levels = Profiles.All.Select(p => p.Key).ToArray();

        static NexusSetup() { EditorApplication.delayCall += () => { if (!Application.isBatchMode && !EditorApplication.isPlayingOrWillChangePlaymode && !Ready()) Prepare(); }; }
        static bool Ready() => File.Exists(ScenePath) && GraphicsSettings.defaultRenderPipeline != null && File.Exists(Gen+"/revision.txt") && File.ReadAllText(Gen+"/revision.txt") == Revision.ToString();

        [MenuItem("Nexus/Prepare project", priority = 0)]
        public static void Prepare()
        {
            Directory.CreateDirectory(Gen); AssetDatabase.Refresh();
            var assets = new UniversalRenderPipelineAsset[Levels.Length]; for (int i = 0; i < Levels.Length; i++) assets[i] = Pipeline(i);
            GraphicsSettings.defaultRenderPipeline = assets[Profiles.High]; Quality(assets); Player(); Scene(); File.WriteAllText(Gen+"/revision.txt", Revision.ToString()); AssetDatabase.SaveAssets(); AssetDatabase.Refresh(); Debug.Log("Nexus: project prepared. Open "+ScenePath+" and press Play.");
        }

        /// <summary>One URP asset and renderer per quality level, from the numbers in Profiles.</summary>
        static UniversalRenderPipelineAsset Pipeline(int q)
        {
            var p = Profiles.All[q];
            string rp = $"{Gen}/Renderer_{p.Key}.asset", ap = $"{Gen}/URP_{p.Key}.asset";
            AssetDatabase.DeleteAsset(ap);
            AssetDatabase.DeleteAsset(rp);
            var data = ScriptableObject.CreateInstance<UniversalRendererData>();
            data.postProcessData = AssetDatabase.LoadAssetAtPath<PostProcessData>("Packages/com.unity.render-pipelines.universal/Runtime/Data/PostProcessData.asset");
            data.renderingMode = q >= Profiles.Medium ? RenderingMode.ForwardPlus : RenderingMode.Forward;
            AssetDatabase.CreateAsset(data, rp);
            if (p.Occlusion) Occlusion(data, q);
            data.SetDirty();
            EditorUtility.SetDirty(data);

            var a = UniversalRenderPipelineAsset.Create(data);
            AssetDatabase.CreateAsset(a, ap);
            var o = new SerializedObject(a);
            Set(o, "m_RequireDepthTexture", true);
            Set(o, "m_RequireOpaqueTexture", p.Refraction);
            Set(o, "m_SupportsHDR", true);
            Set(o, "m_MSAA", p.Msaa);
            Set(o, "m_RenderScale", Profiles.ScaleFor(p, 1920, 1080));
            Set(o, "m_UpscalingFilter", (int)p.Upscaler);
            Set(o, "m_MainLightShadowmapResolution", p.ShadowSize);
            Set(o, "m_ShadowDistance", p.ShadowDistance);
            Set(o, "m_ShadowCascadeCount", p.Cascades);
            Set(o, "m_SoftShadowsSupported", p.SoftShadow > 0);
            Set(o, "m_SoftShadowQuality", Mathf.Max(1, p.SoftShadow));
            Set(o, "m_AdditionalLightsPerObjectLimit", p.Tier == 0 ? Mathf.Min(4, p.Lamps) : 8);
            Set(o, "m_AdditionalLightShadowsSupported", p.LampShadows > 0);
            Set(o, "m_AdditionalLightsShadowmapResolution", p.Tier >= 4 ? 4096 : 2048);
            Set(o, "m_ColorGradingMode", 1);   // one curve for all: the short table cuts the lights off before the curve
            Set(o, "m_UseSRPBatcher", true);
            Set(o, "m_ReflectionProbeBlending", false);
            Set(o, "m_ShadowDepthBias", 1f);
            Set(o, "m_ShadowNormalBias", .7f);
            o.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(a);
            return a;
        }

        /// <summary>Screen space occlusion before the opaque pass. Its depth and normal prepass also feeds the contact shadows.</summary>
        static void Occlusion(UniversalRendererData data, int q)
        {
            var ao = ScriptableObject.CreateInstance<ScreenSpaceAmbientOcclusion>();
            ao.name = "Ambient occlusion";
            AssetDatabase.AddObjectToAsset(ao, data);
            data.rendererFeatures.Add(ao);
            var s = new SerializedObject(ao);
            Set(s, "m_Settings.Intensity", .95f);
            Set(s, "m_Settings.Radius", .55f);
            Set(s, "m_Settings.DirectLightingStrength", .18f);
            Set(s, "m_Settings.Downsample", q < Profiles.Ultra);
            Set(s, "m_Settings.AfterOpaque", false);
            Set(s, "m_Settings.Source", 1);   // depth normals
            Set(s, "m_Settings.Falloff", 120f);
            s.ApplyModifiedPropertiesWithoutUndo();
            AssetDatabase.TryGetGUIDAndLocalFileIdentifier(ao, out _, out long id);
            var r = new SerializedObject(data);
            var map = r.FindProperty("m_RendererFeatureMap");
            if (map == null) return;
            map.arraySize = 1;
            map.GetArrayElementAtIndex(0).longValue = id;
            r.ApplyModifiedPropertiesWithoutUndo();
        }
        static void Set(SerializedObject o, string path, object v)
        {
            var p = o.FindProperty(path); if (p == null) { Debug.LogWarning("Nexus: setting not found "+path); return; }
            switch (p.propertyType) { case SerializedPropertyType.Boolean: p.boolValue = Convert.ToBoolean(v); break; case SerializedPropertyType.Float: p.floatValue = Convert.ToSingle(v); break; default: p.intValue = Convert.ToInt32(v); break; }
        }

        static void Quality(UniversalRenderPipelineAsset[] assets)
        {
            var o = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/QualitySettings.asset")[0]); var l = o.FindProperty("m_QualitySettings"); l.arraySize = Levels.Length;
            for (int i = 0; i < Levels.Length; i++)
            {
                var q = l.GetArrayElementAtIndex(i); void S(string n, object v) { var p = q.FindPropertyRelative(n); if (p == null) return; if (v is string s) p.stringValue = s; else if (v is UnityEngine.Object u) p.objectReferenceValue = u; else if (p.propertyType == SerializedPropertyType.Float) p.floatValue = Convert.ToSingle(v); else if (p.propertyType == SerializedPropertyType.Boolean) p.boolValue = Convert.ToBoolean(v); else p.intValue = Convert.ToInt32(v); }
                S("name", Levels[i]); S("customRenderPipeline", assets[i]); S("vSyncCount", 0); S("lodBias", Profiles.All[i].Lod); S("anisotropicTextures", i == 0 ? 0 : 1); S("globalTextureMipmapLimit", Profiles.All[i].MipLimit); S("skinWeights", i == 0 ? 2 : 4); S("streamingMipmapsActive", false); S("particleRaycastBudget", 64); S("maximumLODLevel", 0); var ex = q.FindPropertyRelative("excludedTargetPlatforms"); if (ex != null) ex.arraySize = 0;
            }
            o.FindProperty("m_CurrentQuality").intValue = Profiles.High;
            var per = o.FindProperty("m_PerPlatformDefaultQuality"); if (per != null) for (int i = 0; i < per.arraySize; i++) { var e = per.GetArrayElementAtIndex(i); string n = e.FindPropertyRelative("first").stringValue; e.FindPropertyRelative("second").intValue = n == "Android" || n == "iPhone" || n == "WebGL" ? Profiles.Low : Profiles.High; }
            o.ApplyModifiedPropertiesWithoutUndo();
        }

        static void Player()
        {
            PlayerSettings.companyName = "Meridian Works"; PlayerSettings.productName = "Nexus Ascension"; PlayerSettings.bundleVersion = "0.3.0"; PlayerSettings.colorSpace = ColorSpace.Linear; PlayerSettings.runInBackground = true; PlayerSettings.defaultScreenWidth = 1920; PlayerSettings.defaultScreenHeight = 1080; PlayerSettings.fullScreenMode = FullScreenMode.FullScreenWindow; PlayerSettings.resizableWindow = true;
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.AutoRotation; PlayerSettings.allowedAutorotateToPortrait = PlayerSettings.allowedAutorotateToPortraitUpsideDown = false; PlayerSettings.allowedAutorotateToLandscapeLeft = PlayerSettings.allowedAutorotateToLandscapeRight = true; PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.Android, AndroidBuild.Id); PlayerSettings.Android.minSdkVersion = (AndroidSdkVersions)AndroidBuild.LowestApi; PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64; PlayerSettings.SetScriptingBackend(NamedBuildTarget.Android, ScriptingImplementation.IL2CPP); PlayerSettings.Android.bundleVersionCode = Handheld.VersionCode(PlayerSettings.bundleVersion);
           
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.Standalone, ScriptingImplementation.Mono2x); PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Gzip; PlayerSettings.WebGL.decompressionFallback = true; PlayerSettings.WebGL.initialMemorySize = 512; PlayerSettings.gcIncremental = true;
            PlayerSettings.enableFrameTimingStats = true;   // measured by AutoQuality
            KeepGpuVariants();
            var o = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/ProjectSettings.asset")[0]); var p = o.FindProperty("activeInputHandler"); if (p != null && p.intValue != 1) { p.intValue = 1; o.ApplyModifiedPropertiesWithoutUndo(); Debug.LogWarning("Nexus: input handling was switched to the Input System. Restart the editor once."); }
        }

        /// <summary>The GPU driven path (Settings.GpuDriven) needs the BatchRendererGroup variants in the build.</summary>
        static void KeepGpuVariants()
        {
            var o = new SerializedObject(GraphicsSettings.GetGraphicsSettings());
            var p = o.FindProperty("m_BrgStripping");
            if (p == null) return;
            p.intValue = 2;   // keep all
            o.ApplyModifiedPropertiesWithoutUndo();
        }

        static void Scene()
        {
            var s = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); new GameObject("Nexus").AddComponent<Game>(); EditorSceneManager.SaveScene(s, ScenePath); EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) };
        }

        [MenuItem("Nexus/Build Windows", priority = 20)] public static void BuildWindows() => Build(BuildTarget.StandaloneWindows64, "Builds/Windows/NexusAscension.exe");
        /// <summary>Kept for scripts that call it here. The Android build lives in AndroidBuild.</summary>
        public static void BuildAndroid() => AndroidBuild.BuildAndroid();
        public static void EnsureReady() { if (!Ready()) Prepare(); }
        [MenuItem("Nexus/Build Browser", priority = 22)] public static void BuildWeb() => Build(BuildTarget.WebGL, "Builds/Web");
        [MenuItem("Nexus/Build Linux", priority = 23)] public static void BuildLinux() => Build(BuildTarget.StandaloneLinux64, "Builds/Linux/NexusAscension.x86_64");

        static void Build(BuildTarget t, string path)
        {
            if (!Ready()) Prepare(); if (!BuildPipeline.IsBuildTargetSupported(BuildPipeline.GetBuildTargetGroup(t), t)) { Fail($"Build support for {t} is not installed. Add the module in Unity Hub."); return; }
            Directory.CreateDirectory(Path.GetDirectoryName(path)); var r = BuildPipeline.BuildPlayer(new BuildPlayerOptions { scenes = new[] { ScenePath }, target = t, locationPathName = path, options = BuildOptions.None });
            if (r.summary.result != BuildResult.Succeeded) Fail($"Build {t}: {r.summary.result}, {r.summary.totalErrors} errors"); else { Debug.Log($"Nexus: {t} built, {r.summary.totalSize/1048576} MiB in {r.summary.totalTime.TotalMinutes:0.0} min: {path}"); if (!Application.isBatchMode) EditorUtility.RevealInFinder(path); }
        }
        static void Fail(string m) { Debug.LogError("Nexus: "+m); if (Application.isBatchMode) EditorApplication.Exit(1); }
    }
}
