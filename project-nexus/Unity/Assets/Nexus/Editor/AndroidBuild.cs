using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using System.Xml;
using UnityEditor;
using UnityEditor.Android;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.UnityLinker;
using UnityEngine;
using UnityEngine.Rendering;

namespace Nexus.EditorTools
{
    /// <summary>
    /// Everything that belongs to the Android build: settings, tools, signature, code stripping, permissions, icon.
    /// Batch mode: -executeMethod Nexus.EditorTools.AndroidBuild.BuildAndroid, used by build.ps1 -Android.
    /// Settings that only the Android build needs are made right before it, so the Windows build never sees them.
    /// Works in an editor without the Android module as far as possible: classes of the module are looked up by name.
    /// </summary>
    public static class AndroidBuild
    {
        public const string Id = "works.meridian.nexusascension", Apk = "Builds/Android/NexusAscension.apk";
        /// <summary>Android 8.0: first version with adjustable vibration and adaptive icons.</summary>
        public const int LowestApi = 26;
        /// <summary>Android 15. Taken when the SDK in use has it, otherwise the newest one that is there.</summary>
        const int WantedApi = 35;
        const string Icons = "Assets/Nexus/Icons/";

        [MenuItem("Nexus/Build Android APK", priority = 21)]
        public static void BuildAndroid()
        {
            if (!BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.Android, BuildTarget.Android))
            {
                Stop("The module \"Android Build Support\" is not installed for this editor ("+Application.unityVersion+"). Docs/OverhaulV2/ANDROID_BUILD_AND_MOBILE.md, section \"Was der Besitzer tun muss\", says how to add it. Nothing was built.");
                return;
            }
            NexusSetup.EnsureReady();
            string sdk = Tools();
            Configure(sdk);
            bool signed = Sign(true);
            try
            {
                Directory.CreateDirectory(Path.GetDirectoryName(Apk));
                if (File.Exists(Apk)) File.Delete(Apk);   // a failed build must not leave an old file that looks new
                var r = BuildPipeline.BuildPlayer(new BuildPlayerOptions
                {
                    scenes = new[] { NexusSetup.ScenePath },
                    target = BuildTarget.Android,
                    locationPathName = Apk,
                    options = BuildOptions.CompressWithLz4HC,
                });
                if (r.summary.result != BuildResult.Succeeded) { Stop($"Android build: {r.summary.result}, {r.summary.totalErrors} errors"); return; }
                Debug.Log($"Nexus: Android built, {new FileInfo(Apk).Length/1048576} MiB in {r.summary.totalTime.TotalMinutes:0.0} min, {(signed ? "own test key" : "Unity's debug key")}: {Apk}");
            }
            finally { Sign(false); }
        }

        /// <summary>All settings of the Android player. Called before every Android build and by the settings check.</summary>
        public static void Configure(string sdk = null)
        {
            var android = NamedBuildTarget.Android;
            PlayerSettings.SetApplicationIdentifier(android, Id);
            PlayerSettings.Android.bundleVersionCode = Handheld.VersionCode(PlayerSettings.bundleVersion);
            PlayerSettings.Android.minSdkVersion = (AndroidSdkVersions)LowestApi;
            PlayerSettings.Android.targetSdkVersion = sdk != null && !Directory.Exists(sdk+"/platforms/android-"+WantedApi) ? AndroidSdkVersions.AndroidApiLevelAuto : (AndroidSdkVersions)WantedApi;

            // machine code for 64 bit ARM only. All phones since about 2017, and the only kind the 4 GB of memory make sense for
            PlayerSettings.SetScriptingBackend(android, ScriptingImplementation.IL2CPP);
            PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
            PlayerSettings.SetIl2CppCompilerConfiguration(android, Il2CppCompilerConfiguration.Release);
            PlayerSettings.SetIl2CppCodeGeneration(android, Il2CppCodeGeneration.OptimizeSpeed);
            PlayerSettings.SetManagedStrippingLevel(android, ManagedStrippingLevel.Low);
            PlayerSettings.gcIncremental = true;

            // Vulkan first. OpenGL ES 3.2 for phones whose Vulkan driver is refused by Unity: Forward+ and the noise in the shaders need more than 3.0
            PlayerSettings.SetUseDefaultGraphicsAPIs(BuildTarget.Android, false);
            PlayerSettings.SetGraphicsAPIs(BuildTarget.Android, new[] { GraphicsDeviceType.Vulkan, GraphicsDeviceType.OpenGLES3 });
            PlayerSettings.openGLRequireES31 = true;
            PlayerSettings.openGLRequireES32 = true;
            PlayerSettings.SetMobileMTRendering(android, true);
            EditorUserBuildSettings.androidBuildSubtarget = MobileTextureSubtarget.ASTC;
            PlayerSettings.Android.optimizedFramePacing = true;

            // one file that can be installed by itself
            EditorUserBuildSettings.buildAppBundle = false;
            EditorUserBuildSettings.exportAsGoogleAndroidProject = false;
            PlayerSettings.Android.splitApplicationBinary = false;
            PlayerSettings.Android.buildApkPerCpuArchitecture = false;
            EditorUserBuildSettings.development = false;

            // window
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.AutoRotation;
            PlayerSettings.allowedAutorotateToPortrait = PlayerSettings.allowedAutorotateToPortraitUpsideDown = false;
            PlayerSettings.allowedAutorotateToLandscapeLeft = PlayerSettings.allowedAutorotateToLandscapeRight = true;
            PlayerSettings.Android.startInFullscreen = true;
            PlayerSettings.Android.renderOutsideSafeArea = true;   // the picture runs under the cutout, the controls stay beside it
            PlayerSettings.Android.applicationEntry = AndroidApplicationEntry.Activity;   // the other entry needs extra libraries from the internet
            PlayerSettings.Android.predictiveBackSupport = false;   // back has to arrive as a key, it opens the pause menu
            PlayerSettings.Android.androidIsGame = true;

            // permissions: nothing beyond what the code uses, see Manifest below
            PlayerSettings.Android.forceInternetPermission = false;
            PlayerSettings.Android.forceSDCardPermission = false;
            PlayerSettings.Android.preferredInstallLocation = AndroidPreferredInstallLocation.Auto;

            // levels a phone cannot choose are left out, with them their pipeline assets and shader variants
            for (int i = Profiles.High+1; i < QualitySettings.names.Length; i++)
                if (!QualitySettings.TryExcludePlatformAt("Android", i, out var why)) Debug.LogWarning($"Nexus: quality level {i} stays in the Android build ({why?.Message})");
            Picture();
            AssetDatabase.SaveAssets();
        }

        // ---- tools
        /// <summary>
        /// Uses the tools named in NEXUS_ANDROID_SDK, NEXUS_ANDROID_NDK and NEXUS_ANDROID_JDK, when they are set. build.ps1 fills them in.
        /// Returns the SDK folder in use, or null when it is not known.
        /// </summary>
        static string Tools()
        {
            var tools = Module("UnityEditor.Android.AndroidExternalToolsSettings");
            string sdk = null;
            foreach (var (name, property) in new[] { ("NEXUS_ANDROID_SDK", "sdkRootPath"), ("NEXUS_ANDROID_NDK", "ndkRootPath"), ("NEXUS_ANDROID_JDK", "jdkRootPath") })
            {
                var p = tools?.GetProperty(property);
                string path = Environment.GetEnvironmentVariable(name);
                if (!string.IsNullOrEmpty(path))
                {
                    if (!Directory.Exists(path)) Debug.LogWarning($"Nexus: {name} points to a folder that does not exist: {path}");
                    else p?.SetValue(null, path);
                }
                string now = p?.GetValue(null) as string;
                Debug.Log($"Nexus: {property} = {now}");
                if (property == "sdkRootPath" && !string.IsNullOrEmpty(now)) sdk = now;
            }
            return sdk;
        }
        static Type Module(string name) => AppDomain.CurrentDomain.GetAssemblies().Select(a => a.GetType(name)).FirstOrDefault(t => t != null);

        /// <summary>
        /// The own test key. Tools/android/key.ps1 creates it outside of Git, build.ps1 hands file and password over in the environment of this process.
        /// Neither may end up in the project settings, so both are taken out again after the build.
        /// </summary>
        static bool Sign(bool on)
        {
            string store = Environment.GetEnvironmentVariable("NEXUS_KEYSTORE"), pass = Environment.GetEnvironmentVariable("NEXUS_KEYSTORE_PASS");
            bool have = on && !string.IsNullOrEmpty(store) && !string.IsNullOrEmpty(pass) && File.Exists(store);
            if (on && !have) Debug.LogWarning("Nexus: no own key given. The APK gets Unity's debug key and can only be replaced by APKs from the same computer.");
            PlayerSettings.Android.useCustomKeystore = have;
            PlayerSettings.Android.keystoreName = have ? Path.GetFullPath(store) : "";
            PlayerSettings.Android.keyaliasName = have ? "nexus" : "";
            PlayerSettings.Android.keystorePass = PlayerSettings.Android.keyaliasPass = have ? pass : "";
            if (!on) AssetDatabase.SaveAssets();
            return have;
        }

        /// <summary>Icon in two layers, so that every launcher can cut its own shape.</summary>
        static void Picture()
        {
            var fore = AssetDatabase.LoadAssetAtPath<Texture2D>(Icons+"android_fore.png");
            var back = AssetDatabase.LoadAssetAtPath<Texture2D>(Icons+"android_back.png");
            var flat = AssetDatabase.LoadAssetAtPath<Texture2D>(Icons+"icon.png");
            if (!fore || !back || !flat) { Debug.LogWarning("Nexus: icon pictures are missing in "+Icons); return; }
            var kinds = Module("UnityEditor.Android.AndroidPlatformIconKind");
            foreach (var name in new[] { "Adaptive", "Round", "Legacy" })
            {
                if (!(kinds?.GetField(name)?.GetValue(null) is PlatformIconKind kind)) continue;
                var all = PlayerSettings.GetPlatformIcons(NamedBuildTarget.Android, kind);
                foreach (var i in all) { if (name == "Adaptive") i.SetTextures(back, fore); else i.SetTextures(flat); }
                PlayerSettings.SetPlatformIcons(NamedBuildTarget.Android, kind, all);
            }
        }

        static void Stop(string why)
        {
            Debug.LogError("Nexus: "+why);
            if (Application.isBatchMode) EditorApplication.Exit(1);
        }

        // ---- steps inside the build
        /// <summary>Classes that are only found by name at run time. Unused code around them may go.</summary>
        sealed class Keep : IUnityLinkerProcessor
        {
            public int callbackOrder => 0;
            public string GenerateAdditionalLinkXmlFile(BuildReport report, UnityLinkerBuildPipelineData data) => report.summary.platform == BuildTarget.Android ? LinkFile() : null;
        }
        public static string LinkFile()
        {
            string path = Path.GetFullPath("Library/NexusAndroidLink.xml");
            File.WriteAllText(path, @"<linker>
  <!-- Save files, dialogue and tables are read with JsonUtility, which finds fields by name. -->
  <assembly fullname=""Nexus"" preserve=""all"" />
  <assembly fullname=""Nexus.Core"" preserve=""all"" />
  <!-- Online mode: RSA.Create(), Aes.Create() and the hashes look their class up by name. -->
  <assembly fullname=""mscorlib"">
    <type fullname=""System.Security.Cryptography.RSACryptoServiceProvider"" preserve=""all"" />
    <type fullname=""System.Security.Cryptography.RNGCryptoServiceProvider"" preserve=""all"" />
    <type fullname=""System.Security.Cryptography.RijndaelManaged"" preserve=""all"" />
    <type fullname=""System.Security.Cryptography.SHA256Managed"" preserve=""all"" />
    <type fullname=""System.Security.Cryptography.SHA1Managed"" preserve=""all"" />
    <type fullname=""System.Security.Cryptography.SHA1CryptoServiceProvider"" preserve=""all"" />
    <type fullname=""System.Security.Cryptography.HMACSHA256"" preserve=""all"" />
    <type fullname=""System.Security.Cryptography.CryptoConfig"" preserve=""all"" />
  </assembly>
  <assembly fullname=""System.Core"" ignoreIfMissing=""1"">
    <type fullname=""System.Security.Cryptography.AesManaged"" preserve=""all"" />
    <type fullname=""System.Security.Cryptography.AesCryptoServiceProvider"" preserve=""all"" />
    <type fullname=""System.Security.Cryptography.SHA256Cng"" preserve=""all"" />
  </assembly>
</linker>
");
            return path;
        }

        /// <summary>Permissions and flags in the final manifest. Also a gate: a permission nobody asked for stops the build.</summary>
        public sealed class Manifest : IPostGenerateGradleAndroidProject
        {
            const string Ns = "http://schemas.android.com/apk/res/android";
            /// <summary>Network for the online mode (Unity adds the state permission with it), vibration as answer to touch and hits. No access to files, camera, microphone, place or contacts.</summary>
            public static readonly string[] Allowed = { "android.permission.INTERNET", "android.permission.ACCESS_NETWORK_STATE", "android.permission.VIBRATE" };
            public int callbackOrder => 100;
            public void OnPostGenerateGradleAndroidProject(string library)
            {
                string path = library+"/src/main/AndroidManifest.xml";
                string text = File.ReadAllText(path), done = Fit(text, out var gone);
                if (done != text) File.WriteAllText(path, done, new UTF8Encoding(false));
                Debug.Log($"Nexus: manifest checked, permissions {string.Join(", ", Allowed.Select(a => a.Substring(19)))}"+(gone.Count > 0 ? ", removed "+string.Join(", ", gone) : ""));
            }
            /// <summary>Adds what is missing and marks everything else as removed, also for libraries that are merged later.</summary>
            public static string Fit(string xml, out List<string> gone)
            {
                gone = new List<string>();
                var d = new XmlDocument { PreserveWhitespace = true };
                d.LoadXml(xml);
                var root = d.DocumentElement;
                var have = new HashSet<string>();
                foreach (var e in root.GetElementsByTagName("uses-permission").Cast<XmlElement>().ToArray())
                {
                    string n = e.GetAttribute("name", Ns);
                    if (Allowed.Contains(n)) { have.Add(n); continue; }
                    gone.Add(n);
                    root.RemoveChild(e);
                }
                foreach (string n in Allowed)
                {
                    if (have.Contains(n)) continue;
                    var e = d.CreateElement("uses-permission");
                    e.SetAttribute("name", Ns, n);
                    root.AppendChild(e);
                }
                // A phone without a controller or a gyroscope is still welcome.
                foreach (var e in root.GetElementsByTagName("uses-feature").Cast<XmlElement>())
                    if (e.GetAttribute("name", Ns).StartsWith("android.hardware.") && !e.GetAttribute("name", Ns).Contains("vulkan")) e.SetAttribute("required", Ns, "false");
                if (root.GetElementsByTagName("application").Cast<XmlElement>().FirstOrDefault() is XmlElement app)
                {
                    app.SetAttribute("allowBackup", Ns, "true");   // the save game moves to a new phone with the owner's backup
                    app.SetAttribute("appCategory", Ns, "game");
                }
                return d.OuterXml;
            }
        }
    }
}
