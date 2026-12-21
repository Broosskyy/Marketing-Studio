using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kranich.Editor
{
    // Generate the renderer with the installed URP's own Create factory. Avoid
    // serializing a reference to a third party renderer GUID or sample project.
    public static class Ship
    {
        const string Scene="Assets/Scenes/Kranichbucht.unity";
        const string Folder="Assets/Resources/Settings/";
        [InitializeOnLoadMethod]
        static void AfterImport()
        {
            if(!Application.isBatchMode) EditorApplication.delayCall+=Prepare;
        }
        [MenuItem("Kranichbucht/Projekt einrichten")]
        public static void Prepare()
        {
            if(EditorApplication.isPlayingOrWillChangePlaymode) return;
            if(!AssetDatabase.IsValidFolder("Assets/Resources/Settings"))
                AssetDatabase.CreateFolder("Assets/Resources","Settings");
            string rendererPath=Folder+"Forward.asset";
            var renderer=AssetDatabase.LoadAssetAtPath<ScriptableObject>(rendererPath);
            if(!renderer) {
                var type=TypeCache.GetTypesDerivedFrom<ScriptableObject>().Single(t=>
                    t.FullName=="UnityEngine.Rendering.Universal.UniversalRendererData");
                renderer=ScriptableObject.CreateInstance(type);
                AssetDatabase.CreateAsset(renderer,rendererPath);
            }
            var urp=TypeCache.GetTypesDerivedFrom<RenderPipelineAsset>().Single(t=>
                t.FullName=="UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset");
            var factory=urp.GetMethods().Single(m=>m.IsStatic && m.Name=="Create" && m.GetParameters().Length==1);
            for(int q=0;q<3;q++) {
                string path=Folder+"Bay"+q+".asset";
                var asset=AssetDatabase.LoadAssetAtPath<RenderPipelineAsset>(path);
                if(!asset) {
                    asset=(RenderPipelineAsset)factory.Invoke(null,new object[]{renderer});
                    var values=new SerializedObject(asset);
                    values.FindProperty("m_RenderScale").floatValue=new[]{.78f,.94f,1f}[q];
                    values.FindProperty("m_ShadowDistance").floatValue=new[]{0f,46f,88f}[q];
                    values.FindProperty("m_ShadowCascadeCount").intValue=q==2?2:1;
                    values.FindProperty("m_MainLightShadowmapResolution").intValue=512<<q;
                    values.FindProperty("m_MainLightShadowsSupported").boolValue=q>0;
                    values.FindProperty("m_SoftShadowsSupported").boolValue=q>0;
                    values.FindProperty("m_UseSRPBatcher").boolValue=true;
                    values.FindProperty("m_SupportsHDR").boolValue=q==2;
                    values.FindProperty("m_MSAA").intValue=1<<q;
                    values.ApplyModifiedPropertiesWithoutUndo();
                    AssetDatabase.CreateAsset(asset,path);
                }
                if(q==2 && GraphicsSettings.defaultRenderPipeline!=asset)
                    GraphicsSettings.defaultRenderPipeline=asset;
            }
            MaterialAsset("Signal","Glow",false);
            MaterialAsset("Sky","Sky",false);
            MaterialAsset("Bay","Pigment",true);
            if(EditorBuildSettings.scenes.Length==0)
                EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(Scene,true)};
            AssetDatabase.SaveAssets();
        }
        static void MaterialAsset(string shaderName,string name,bool instancing)
        {
            string path=Folder+name+".mat";
            if(AssetDatabase.LoadAssetAtPath<Material>(path)) return;
            var shader=AssetDatabase.LoadAssetAtPath<Shader>("Assets/Resources/"+shaderName+".shader");
            if(!shader || ShaderUtil.ShaderHasError(shader)) throw new BuildFailedException(shaderName);
            AssetDatabase.CreateAsset(new Material(shader){enableInstancing=instancing},path);
        }
        [MenuItem("Kranichbucht/Build/WebGL")]
        public static void Web()
        {
            PlayerSettings.WebGL.compressionFormat=WebGLCompressionFormat.Gzip;
            PlayerSettings.WebGL.decompressionFallback=false;
            PlayerSettings.WebGL.template="PROJECT:Bucht";
            PlayerSettings.WebGL.threadsSupport=false;
            Build(BuildTarget.WebGL,"Builds/Web");
        }
        [MenuItem("Kranichbucht/Build/Android ARM64")]
        public static void Android()
        {
            PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.Android,"world.salvage.kranichbucht");
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.Android,ScriptingImplementation.IL2CPP);
            PlayerSettings.Android.targetArchitectures=AndroidArchitecture.ARM64;
            PlayerSettings.Android.minSdkVersion=AndroidSdkVersions.AndroidApiLevel26;
            PlayerSettings.defaultInterfaceOrientation=UIOrientation.AutoRotation;
            PlayerSettings.allowedAutorotateToLandscapeLeft=true;
            PlayerSettings.allowedAutorotateToLandscapeRight=true;
            PlayerSettings.allowedAutorotateToPortrait=false;
            PlayerSettings.allowedAutorotateToPortraitUpsideDown=false;
            EditorUserBuildSettings.buildAppBundle=false;
            EditorUserBuildSettings.androidBuildSystem=AndroidBuildSystem.Gradle;
            Build(BuildTarget.Android,"Builds/Kranichbucht.apk");
        }
        [MenuItem("Kranichbucht/Build/Linux x64")]
        public static void Linux()=>Build(BuildTarget.StandaloneLinux64,"Builds/Linux/Kranichbucht.x86_64");
        static void Build(BuildTarget target,string path)
        {
            if(EditorUserBuildSettings.activeBuildTarget!=target)
                throw new BuildFailedException("Zuerst Build Target wechseln: "+target);
            Prepare();
            Directory.CreateDirectory("Builds");
            var report=BuildPipeline.BuildPlayer(new BuildPlayerOptions{
                scenes=new[]{Scene},target=target,locationPathName=path,options=BuildOptions.StrictMode
            });
            if(report.summary.result!=BuildResult.Succeeded)
                throw new BuildFailedException(report.summary.result.ToString());
            Debug.Log($"Player {target} / {report.summary.totalSize} bytes / {report.summary.totalTime}");
        }
    }
}
