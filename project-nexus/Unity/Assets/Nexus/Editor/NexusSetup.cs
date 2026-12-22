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
        const string Gen = "Assets/Nexus/Generated", ScenePath = "Assets/Nexus/Nexus.unity"; const int Revision = 4;
        static readonly string[] Levels = { "Low", "Medium", "High", "Ultra", "Cinematic" };

        static NexusSetup() { EditorApplication.delayCall += () => { if (!Application.isBatchMode && !EditorApplication.isPlayingOrWillChangePlaymode && !Ready()) Prepare(); }; }
        static bool Ready() => File.Exists(ScenePath) && GraphicsSettings.defaultRenderPipeline != null && File.Exists(Gen+"/revision.txt") && File.ReadAllText(Gen+"/revision.txt") == Revision.ToString();

        [MenuItem("Nexus/Prepare project", priority = 0)]
        public static void Prepare()
        {
            Directory.CreateDirectory(Gen); AssetDatabase.Refresh();
            var assets = new UniversalRenderPipelineAsset[Levels.Length]; for (int i = 0; i < Levels.Length; i++) assets[i] = Pipeline(i);
            GraphicsSettings.defaultRenderPipeline = assets[2]; Quality(assets); Player(); Scene(); File.WriteAllText(Gen+"/revision.txt", Revision.ToString()); AssetDatabase.SaveAssets(); AssetDatabase.Refresh(); Debug.Log("Nexus: project prepared. Open "+ScenePath+" and press Play.");
        }

        static UniversalRenderPipelineAsset Pipeline(int q)
        {
            string rp = $"{Gen}/Renderer_{Levels[q]}.asset", ap = $"{Gen}/URP_{Levels[q]}.asset"; AssetDatabase.DeleteAsset(ap); AssetDatabase.DeleteAsset(rp);
            var data = ScriptableObject.CreateInstance<UniversalRendererData>(); data.postProcessData = AssetDatabase.LoadAssetAtPath<PostProcessData>("Packages/com.unity.render-pipelines.universal/Runtime/Data/PostProcessData.asset"); data.renderingMode = q >= 1 ? RenderingMode.ForwardPlus : RenderingMode.Forward; AssetDatabase.CreateAsset(data, rp);
            if (q >= 2)
            {
                var ao = ScriptableObject.CreateInstance<ScreenSpaceAmbientOcclusion>(); ao.name = "Ambient occlusion"; AssetDatabase.AddObjectToAsset(ao, data); data.rendererFeatures.Add(ao); var s = new SerializedObject(ao);
                Set(s, "m_Settings.Intensity", 1.1f); Set(s, "m_Settings.Radius", .55f); Set(s, "m_Settings.DirectLightingStrength", .18f); Set(s, "m_Settings.Downsample", q < 3); Set(s, "m_Settings.AfterOpaque", false); Set(s, "m_Settings.Falloff", 120f); s.ApplyModifiedPropertiesWithoutUndo();
                AssetDatabase.TryGetGUIDAndLocalFileIdentifier(ao, out _, out long id); var r = new SerializedObject(data); var map = r.FindProperty("m_RendererFeatureMap"); if (map != null) { map.arraySize = 1; map.GetArrayElementAtIndex(0).longValue = id; r.ApplyModifiedPropertiesWithoutUndo(); }
            }
            data.SetDirty(); EditorUtility.SetDirty(data); var a = UniversalRenderPipelineAsset.Create(data); AssetDatabase.CreateAsset(a, ap); var o = new SerializedObject(a);
            Set(o, "m_RequireDepthTexture", true); Set(o, "m_RequireOpaqueTexture", q >= 1); Set(o, "m_SupportsHDR", true); Set(o, "m_MSAA", new[] { 1, 2, 4, 4, 8 }[q]); Set(o, "m_RenderScale", new[] { .75f, 1f, 1f, 1f, 1f }[q]);
            Set(o, "m_MainLightShadowmapResolution", new[] { 1024, 2048, 4096, 4096, 8192 }[q]); Set(o, "m_ShadowDistance", new[] { 60f, 110f, 180f, 260f, 340f }[q]); Set(o, "m_ShadowCascadeCount", new[] { 1, 2, 4, 4, 4 }[q]); Set(o, "m_SoftShadowsSupported", q >= 1); Set(o, "m_SoftShadowQuality", new[] { 1, 1, 2, 3, 3 }[q]);
            Set(o, "m_AdditionalLightsPerObjectLimit", new[] { 2, 4, 8, 8, 8 }[q]); Set(o, "m_AdditionalLightShadowsSupported", q >= 3); Set(o, "m_ColorGradingMode", q >= 1 ? 1 : 0); Set(o, "m_UseSRPBatcher", true); Set(o, "m_ReflectionProbeBlending", false); Set(o, "m_ShadowDepthBias", 1f); Set(o, "m_ShadowNormalBias", .7f); o.ApplyModifiedPropertiesWithoutUndo(); EditorUtility.SetDirty(a); return a;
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
                S("name", Levels[i]); S("customRenderPipeline", assets[i]); S("vSyncCount", 0); S("lodBias", new[] { .7f, 1f, 1.5f, 2f, 3f }[i]); S("anisotropicTextures", i == 0 ? 0 : 1); S("globalTextureMipmapLimit", i == 0 ? 1 : 0); S("skinWeights", i == 0 ? 2 : 4); S("streamingMipmapsActive", false); S("particleRaycastBudget", 64); S("maximumLODLevel", 0); var ex = q.FindPropertyRelative("excludedTargetPlatforms"); if (ex != null) ex.arraySize = 0;
            }
            o.FindProperty("m_CurrentQuality").intValue = 2;
            var per = o.FindProperty("m_PerPlatformDefaultQuality"); if (per != null) for (int i = 0; i < per.arraySize; i++) { var e = per.GetArrayElementAtIndex(i); string n = e.FindPropertyRelative("first").stringValue; e.FindPropertyRelative("second").intValue = n == "Android" || n == "iPhone" || n == "WebGL" ? 1 : 2; }
            o.ApplyModifiedPropertiesWithoutUndo();
        }

        static void Player()
        {
            PlayerSettings.companyName = "Meridian Works"; PlayerSettings.productName = "Nexus Ascension"; PlayerSettings.bundleVersion = "0.1.0"; PlayerSettings.colorSpace = ColorSpace.Linear; PlayerSettings.runInBackground = true; PlayerSettings.defaultScreenWidth = 1920; PlayerSettings.defaultScreenHeight = 1080; PlayerSettings.fullScreenMode = FullScreenMode.FullScreenWindow; PlayerSettings.resizableWindow = true;
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft; PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.Android, "works.meridian.nexusascension"); PlayerSettings.Android.minSdkVersion = AndroidSdkVersions.AndroidApiLevel26; PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64; PlayerSettings.SetScriptingBackend(NamedBuildTarget.Android, ScriptingImplementation.IL2CPP); PlayerSettings.Android.bundleVersionCode = 1;
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.Standalone, ScriptingImplementation.Mono2x); PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Gzip; PlayerSettings.WebGL.decompressionFallback = true; PlayerSettings.WebGL.initialMemorySize = 512; PlayerSettings.gcIncremental = true;
            var o = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/ProjectSettings.asset")[0]); var p = o.FindProperty("activeInputHandler"); if (p != null && p.intValue != 1) { p.intValue = 1; o.ApplyModifiedPropertiesWithoutUndo(); Debug.LogWarning("Nexus: input handling was switched to the Input System. Restart the editor once."); }
        }

        static void Scene()
        {
            var s = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); new GameObject("Nexus").AddComponent<Game>(); EditorSceneManager.SaveScene(s, ScenePath); EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) };
        }

        [MenuItem("Nexus/Build Windows", priority = 20)] public static void BuildWindows() => Build(BuildTarget.StandaloneWindows64, "Builds/Windows/NexusAscension.exe");
        [MenuItem("Nexus/Build Android APK", priority = 21)] public static void BuildAndroid() { EditorUserBuildSettings.buildAppBundle = false; Build(BuildTarget.Android, "Builds/Android/NexusAscension.apk"); }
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
