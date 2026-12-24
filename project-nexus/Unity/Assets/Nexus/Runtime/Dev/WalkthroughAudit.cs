#if !NEXUS_SIM
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace Nexus
{
    /// <summary>
    /// Measuring parts for the visual quality of the real build. They write tables and picture sheets and judge little on their own:
    /// "grips" holds every weapon with every body, "gait" measures sliding feet, "reel" films fixed movement scenes, "light" measures the brightness of places by hour.
    /// </summary>
    public sealed partial class Walkthrough
    {
        IEnumerator AuditPart(string p)
        {
            switch (p)
            {
                case "grips": return Grips();
                case "holds": return Holds();
                case "edges": return Edges();
                case "hands": return HandsPart();
                case "gait": return Gait();
                case "reel": return Reel();
                case "stride": return Stride_();
                case "strips": return Strips();
                case "bodies": return Bodies();
                case "light": return Light_();
                case "bench": return TestBench();
                case "views": return Views();
                case "sight": return Sight();
                case "uhd": return Uhd();
                case "fields": return Fields();
                case "zones": return Zones();
                case "moods": return Moods();
                default: return null;
            }
        }

        // ---------------------------------------------------------------- second camera
        Camera eye;
        Texture2D cell;
        /// <summary>Pictures the second camera draws before the one that counts.</summary>
        int settle;
        void Eye(int w, int h, float fov)
        {
            if (!eye)
            {
                eye = new GameObject("Audit camera").AddComponent<Camera>();
                eye.nearClipPlane = .02f;
                eye.farClipPlane = 1500;
                var d = eye.gameObject.AddComponent<UniversalAdditionalCameraData>();
                d.renderPostProcessing = true;
                d.antialiasing = AntialiasingMode.SubpixelMorphologicalAntiAliasing;
            }
            if (eye.targetTexture) eye.targetTexture.Release();
            // The pipeline takes the format of the target for everything it calculates inside. With 8 bits lamps end at white before exposure and dark
            // colours fall into steps. The game on the screen has neither, so the picture is made with floating point and turned into 8 bits afterwards.
            eye.targetTexture = new RenderTexture(w, h, 24, RenderTextureFormat.ARGBHalf, RenderTextureReadWrite.Linear);
            eye.fieldOfView = fov;
            eye.enabled = false;
            cell = new Texture2D(w, h, TextureFormat.RGB24, false);
        }
        void Stand(Vector3 at, Vector3 look) => eye.transform.SetPositionAndRotation(at, Quaternion.LookRotation(look-at));
        /// <summary>Picture of this frame into the cell texture. The camera has to stand before.</summary>
        IEnumerator Snap()
        {
            eye.enabled = true;
            for (int i = 0; i < settle; i++) yield return null;
            yield return new WaitForEndOfFrame();
            var old = RenderTexture.active;
            var flat = RenderTexture.GetTemporary(cell.width, cell.height, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
            Graphics.Blit(eye.targetTexture, flat);
            RenderTexture.active = flat;
            cell.ReadPixels(new Rect(0, 0, cell.width, cell.height), 0, 0);
            cell.Apply();
            RenderTexture.active = old;
            RenderTexture.ReleaseTemporary(flat);
            eye.enabled = false;
        }
        sealed class Sheet
        {
            public readonly Texture2D T;
            readonly int w, h, rows;
            public Sheet(int columns, int rows, int w, int h)
            {
                this.w = w;
                this.h = h;
                this.rows = rows;
                T = new Texture2D(columns*w, rows*h, TextureFormat.RGB24, false);
            }
            public void Put(int x, int y, Texture2D c) => T.SetPixels32(x*w, (rows-1-y)*h, w, h, c.GetPixels32());
            public void Save(string name)
            {
                T.Apply();
                File.WriteAllBytes(Path.Combine(outDir, name+".jpg"), T.EncodeToJPG(88));
                Destroy(T);
            }
        }
        static void Table(string name, StringBuilder s) => File.WriteAllText(Path.Combine(outDir, name+".csv"), s.ToString(), new UTF8Encoding(true));
        static string N(float v) => v.ToString("0.0", System.Globalization.CultureInfo.InvariantCulture);

        static readonly (string name, Form form, string armour)[] wearers = { ("juno", Form.Civilian, "halcyon"), ("halcyon", Form.Suit, "halcyon"), ("basalt", Form.Suit, "basalt") };

        IEnumerator Bright(Vector3 at, float hour)
        {
            Look.Rate = 0;
            Look.Drift = false;
            Look.Set(Sky.Clear, true);
            Look.Hour = hour;
            Game.God = true;
            // Below full size the picture is put together from the ones before it. This camera takes single pictures, so an old one would shine through.
            Settings.Auto = false;
            Settings.Scale = Settings.Dynamic = 1;
            Settings.ApplyScale();
            yield return Place(at, Vector3.forward);
        }
        IEnumerator Dress(Form form, string armour)
        {
            var h = Game.Hero;
            Game.Profile.Add(armour, 1, true);
            Game.Profile.Equip(armour);
            h.Change(form, true);
            yield return Wait(.5f);
        }

        // ---------------------------------------------------------------- words on the screen
        /// <summary>With -nexus-words (and for example -nexus-lang de): notes every second which new texts appear, to see how much a new player has to read.</summary>
        IEnumerator Words()
        {
            string language = Argument("-nexus-lang");
            if (!string.IsNullOrEmpty(language)) Loc.Use(language);
            var known = new HashSet<string>();
            var s = new StringBuilder("second;words visible;new words;new texts\n");
            float began = Time.realtimeSinceStartup;
            while (true)
            {
                yield return new WaitForSecondsRealtime(1);
                int all = 0, more = 0;
                var fresh = new List<string>();
                foreach (var x in FindObjectsByType<UnityEngine.UI.Text>(FindObjectsSortMode.None))
                {
                    if (!x.isActiveAndEnabled || x.color.a < .1f || string.IsNullOrWhiteSpace(x.text) || x.canvasRenderer.GetInheritedAlpha() < .1f) continue;
                    int n = x.text.Split(' ', '\n').Count(w => w.Any(char.IsLetter));
                    all += n;
                    if (n > 0 && known.Add(x.text)) { more += n; fresh.Add(x.text.Replace('\n', ' ').Replace(';', ',')); }
                }
                s.AppendLine($"{Time.realtimeSinceStartup-began:0};{all};{more};{string.Join(" | ", fresh)}");
                Table("words", s);
            }
        }
    }
}
#else
using System.Collections;

namespace Nexus
{
    /// <summary>The simulation draws no pictures, so it has nothing to measure here.</summary>
    public sealed partial class Walkthrough
    {
        IEnumerator AuditPart(string p) => null;
        IEnumerator Words() { yield break; }
    }
}
#endif
