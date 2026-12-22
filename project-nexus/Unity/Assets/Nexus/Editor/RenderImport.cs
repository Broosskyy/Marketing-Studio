using System.IO;
using UnityEditor;
using UnityEngine;

namespace Nexus.EditorTools
{
    /// <summary>
    /// Runs after the general texture import (NxmImporter). Larger sources, such as painted character maps, keep up to 4096 pixels on
    /// desktop and 1024 on Android. Region maps (name ends in _R) are data and stay linear, like the masks.
    /// </summary>
    public sealed class RenderImport : AssetPostprocessor
    {
        const int Usual = 1024, Largest = 4096;

        public override int GetPostprocessOrder() => 10;
        public override uint GetVersion() => 1;

        void OnPreprocessTexture()
        {
            if (!assetPath.Contains("/Nexus/Resources/Textures/")) return;
            var t = (TextureImporter)assetImporter;
            string name = Path.GetFileNameWithoutExtension(assetPath);
            if (name.EndsWith("_R")) t.sRGBTexture = false;
            t.GetSourceTextureWidthAndHeight(out int w, out int h);
            int size = Mathf.Max(w, h);
            if (size <= Usual) return;
            t.maxTextureSize = Mathf.Min(Mathf.NextPowerOfTwo(size), Largest);
            t.textureCompression = TextureImporterCompression.CompressedHQ;
            var a = t.GetPlatformTextureSettings("Android");
            a.overridden = true;
            a.maxTextureSize = Usual;
            a.format = TextureImporterFormat.ASTC_6x6;
            t.SetPlatformTextureSettings(a);
        }
    }
}
