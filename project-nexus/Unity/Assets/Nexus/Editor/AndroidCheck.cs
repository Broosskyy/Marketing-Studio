using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Rendering;
using UnityEngine;
using UnityEngine.Rendering;

namespace Nexus.EditorTools
{
    /// <summary>
    /// What can be known about the Android build before the module is installed: the player settings, and whether every shader compiles for Vulkan and OpenGL ES.
    /// Batch mode: -executeMethod Nexus.EditorTools.AndroidCheck.Run. Writes Logs/android_check.txt, exit code 1 when something fails.
    /// </summary>
    public static class AndroidCheck
    {
        static readonly StringBuilder log = new StringBuilder();
        static int bad;
        static void Check(string what, bool ok, string note = "")
        {
            if (!ok) bad++;
            log.AppendLine($"{(ok ? "PASS" : "FAIL")}  {what}{(note == "" ? "" : ": "+note)}");
        }

        [MenuItem("Nexus/Check Android settings and shaders", priority = 24)]
        public static void Run()
        {
            log.Clear();
            bad = 0;
            try { Settings_(); Manifest_(); Content(); Shaders(); }
            catch (Exception e) { Check("the check ran to its end", false, e.ToString()); }
            log.Insert(0, $"Android check, Unity {Application.unityVersion}, version {PlayerSettings.bundleVersion}, module installed: {BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.Android, BuildTarget.Android)}\n{bad} problems\n\n");
            Directory.CreateDirectory("Logs");
            File.WriteAllText("Logs/android_check.txt", log.ToString());
            Debug.Log("Nexus: "+log);
            if (Application.isBatchMode) EditorApplication.Exit(bad > 0 ? 1 : 0);
        }

        static void Settings_()
        {
            AndroidBuild.Configure();
            var a = NamedBuildTarget.Android;
            Check("package id", PlayerSettings.GetApplicationIdentifier(a) == AndroidBuild.Id, PlayerSettings.GetApplicationIdentifier(a));
            Check("version number rises with the version", PlayerSettings.Android.bundleVersionCode == Handheld.VersionCode(PlayerSettings.bundleVersion), PlayerSettings.Android.bundleVersionCode.ToString());
            Check("IL2CPP for 64 bit ARM only", PlayerSettings.GetScriptingBackend(a) == ScriptingImplementation.IL2CPP && PlayerSettings.Android.targetArchitectures == AndroidArchitecture.ARM64);
            Check("Windows stays with Mono", PlayerSettings.GetScriptingBackend(NamedBuildTarget.Standalone) == ScriptingImplementation.Mono2x);
            Check("Vulkan first, then OpenGL ES", !PlayerSettings.GetUseDefaultGraphicsAPIs(BuildTarget.Android) && PlayerSettings.GetGraphicsAPIs(BuildTarget.Android).SequenceEqual(new[] { GraphicsDeviceType.Vulkan, GraphicsDeviceType.OpenGLES3 }));
            Check("lowest and wanted Android version", (int)PlayerSettings.Android.minSdkVersion == AndroidBuild.LowestApi, $"{(int)PlayerSettings.Android.minSdkVersion} and {(int)PlayerSettings.Android.targetSdkVersion}");
            Check("back arrives as a key", !PlayerSettings.Android.predictiveBackSupport);
            Check("no signature data in the project settings", !PlayerSettings.Android.useCustomKeystore && string.IsNullOrEmpty(PlayerSettings.Android.keystoreName));
            var names = QualitySettings.names;
            var active = Enumerable.Range(0, names.Length).Where(i => QualitySettings.IsPlatformIncluded("Android", i)).ToArray();
            Check("phones carry the levels Very low to High, in front", active.SequenceEqual(Enumerable.Range(0, Profiles.High+1)), string.Join(", ", active.Select(i => names[i])));
            Check("computers carry all levels", Enumerable.Range(0, names.Length).All(i => QualitySettings.IsPlatformIncluded("Standalone", i)));
        }

        static void Manifest_()
        {
            string x = AndroidBuild.Manifest.Fit("<?xml version=\"1.0\" encoding=\"utf-8\"?><manifest xmlns:android=\"http://schemas.android.com/apk/res/android\"><uses-permission android:name=\"android.permission.INTERNET\" /><uses-permission android:name=\"android.permission.RECORD_AUDIO\" /><uses-feature android:name=\"android.hardware.touchscreen\" /><application /></manifest>", out var gone);
            Check("manifest: vibration added, microphone removed, touch not required", x.Contains("permission.VIBRATE") && !x.Contains("RECORD_AUDIO") && x.Contains("android:required=\"false\"") && gone.Count == 1);
            var link = new System.Xml.XmlDocument();
            link.Load(AndroidBuild.LinkFile());
            Check("list for the code stripper is readable", link.GetElementsByTagName("assembly").Count >= 3);
        }

        /// <summary>Names of files in Resources. Windows does not care about upper and lower case while developing, and two files that differ only in it cannot exist here.</summary>
        static void Content()
        {
            long size = 0;
            int textures = 0, large = 0;
            foreach (var g in AssetDatabase.FindAssets("t:Texture2D", new[] { "Assets/Nexus/Resources" }))
            {
                string p = AssetDatabase.GUIDToAssetPath(g);
                if (!(AssetImporter.GetAtPath(p) is TextureImporter t)) continue;
                textures++;
                var s = t.GetPlatformTextureSettings("Android");
                t.GetSourceTextureWidthAndHeight(out int w, out int h);
                int most = s.overridden ? s.maxTextureSize : t.maxTextureSize;
                float k = Mathf.Min(1, most/(float)Mathf.Max(w, h)), bits = s.format == TextureImporterFormat.ASTC_4x4 ? 8 : s.format == TextureImporterFormat.ASTC_5x5 ? 5.12f : 3.56f;
                size += (long)(w*k*h*k*bits/8*1.33f);
                if (!s.overridden) { large++; log.AppendLine("      no Android setting: "+p); }
            }
            log.AppendLine($"      {textures} textures, together {size/1048576} MB as ASTC with all mip levels, if every one were loaded at once");
            Check("every texture has a setting for Android", large == 0, large.ToString());
        }

        // ---- shaders
        static void Shaders()
        {
            var all = AssetDatabase.FindAssets("t:Shader", new[] { "Assets/Nexus/Resources" }).Select(AssetDatabase.GUIDToAssetPath).OrderBy(p => p).ToArray();
            Check("shaders found", all.Length > 10, all.Length.ToString());
            foreach (string path in all)
            {
                var shader = AssetDatabase.LoadAssetAtPath<Shader>(path);
                foreach (var api in new[] { ShaderCompilerPlatform.Vulkan, ShaderCompilerPlatform.GLES3x }) Compile(shader, api);
            }
        }

        /// <summary>The variants a phone really uses: plain, and with everything the levels up to High can switch on.</summary>
        static void Compile(Shader shader, ShaderCompilerPlatform api)
        {
            var data = ShaderUtil.GetShaderData(shader);
            var sub = data.GetSubshader(0);
            int done = 0, most = 0, instructions = 0;
            var wrong = new List<string>();
            string look = "";
            for (int i = 0; i < sub.PassCount; i++)
            {
                var pass = sub.GetPass(i);
                var known = new HashSet<string>(ShaderUtil.GetPassKeywords(shader, new PassIdentifier(0, (uint)i)).Select(k => k.name));
                var seen = new HashSet<string>();
                foreach (var set in new[]
                {
                    new string[0],
                    new[] { "_MAIN_LIGHT_SHADOWS", "_ADDITIONAL_LIGHTS" },
                    new[] { "_MAIN_LIGHT_SHADOWS_CASCADE", "_ADDITIONAL_LIGHTS", "_CLUSTER_LIGHT_LOOP", "_SHADOWS_SOFT", "_ADDITIONAL_LIGHT_SHADOWS" },
                    new[] { "_MAIN_LIGHT_SHADOWS_CASCADE", "_ADDITIONAL_LIGHTS", "_CLUSTER_LIGHT_LOOP", "INSTANCING_ON" },
                })
                {
                    var on = set.Where(known.Contains).ToArray();
                    if (!seen.Add(string.Join(" ", on))) continue;   // simple passes know few keywords
                    foreach (var stage in new[] { ShaderType.Vertex, ShaderType.Fragment })
                    {
                        if (!pass.HasShaderStage(stage)) continue;
                        var v = pass.CompileVariant(stage, on, api, BuildTarget.Android);
                        done++;
                        if (!v.Success) { wrong.Add($"{pass.Name} {stage} [{string.Join(" ", on)}]: "+string.Join(" | ", v.Messages.Select(m => m.message+" "+m.messageDetails).Take(3))); continue; }
                        if (api == ShaderCompilerPlatform.GLES3x)
                        {
                            string code = Glsl(v.ShaderData);
                            most = Mathf.Max(most, Samplers(code));
                            if (look == "") look = code.Substring(0, Mathf.Min(300, code.Length));
                        }
                        instructions = Mathf.Max(instructions, v.ShaderData.Length);
                    }
                }
            }
            Check($"{shader.name} for {api}", wrong.Count == 0 && done > 0, $"{done} variants, largest {instructions/1024f:0.0} kB");
            foreach (string w in wrong.Take(6)) log.AppendLine("      "+w);
            if (api == ShaderCompilerPlatform.GLES3x && most == 0 && !Plain.Contains(shader.name)) log.AppendLine("      the code begins: "+look);
            if (api == ShaderCompilerPlatform.GLES3x) Check($"{shader.name}: 1 to 16 textures in the pixel stage", most <= 16 && (most > 0 || Plain.Contains(shader.name)), most.ToString());
        }
        /// <summary>Shaders without any texture. For all others a count of 0 means that the counting is broken.</summary>
        static readonly string[] Plain = { "Nexus/Wire" };
        /// <summary>The compiler hands out GLSL for OpenGL ES. Both stages can come in one text, then the part for pixels is returned.</summary>
        static string Glsl(byte[] data)
        {
            var b = new System.Text.StringBuilder(data.Length);
            foreach (byte c in data) b.Append(c == 9 || c == 10 || c >= 32 && c < 127 ? (char)c : ' ');
            string s = b.ToString();
            int at = s.IndexOf("#ifdef FRAGMENT", System.StringComparison.Ordinal);
            return at >= 0 ? s.Substring(at) : s;
        }
        /// <summary>There is no list of textures for this platform, so the declarations are counted.</summary>
        static int Samplers(string code) => System.Text.RegularExpressions.Regex.Matches(code, @"\buniform\s+(?:\w+\s+)*?[iu]?sampler\w+\s+(\w+)").Cast<System.Text.RegularExpressions.Match>().Select(m => m.Groups[1].Value).Distinct().Count();
    }
}
