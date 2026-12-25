#if !NEXUS_SIM
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Part "glanz": twelve fixed viewpoints at noon, in the evening, at night and in the rain, 1920 x 1080, to compare one state of the picture with the next.
    /// -nexus-views 1,5,7 takes only some of them, -nexus-moods noon,rain only some hours.
    /// </summary>
    public sealed partial class Walkthrough
    {
        /// <summary>Name, anchor the hero stands at, camera from and to as offsets along the world axes.</summary>
        static readonly (string name, string anchor, Vector3 from, Vector3 to)[] sights =
        {
            ("plaza", "plaza_center", new Vector3(3, 1.9f, -32), new Vector3(-4, 9, 60)),
            ("oldtown", "oldtown_center", new Vector3(-9, 2.1f, -3), new Vector3(20, 4, 4)),
            ("quay", "boss_node_6", new Vector3(26, 2.2f, -26), new Vector3(120, 1, -70)),
            ("avenue", "boss_node_5", new Vector3(5, 1.8f, -30), new Vector3(0, 6, 60)),
            ("wild", "wild_start", new Vector3(4, 2.2f, 8), new Vector3(-14, 5, 70)),
            ("gorge", "gorge_lookout", new Vector3(-3, 2.6f, 0), new Vector3(60, -6, -40)),
            ("flight", "plaza_center", new Vector3(-40, 95, -90), new Vector3(20, 10, 60)),
            ("camp", "wild_camp", new Vector3(9, 2.4f, -14), new Vector3(-12, 3, 22)),
            ("blocks", "blocks_center", new Vector3(8, 2.0f, -14), new Vector3(-10, 3, 20)),
            ("tech", "tech_center", new Vector3(16, 2.2f, 14), new Vector3(-8, 5, -30)),
            ("station", "station_center", new Vector3(14, 2.0f, -10), new Vector3(-10, 6, 22)),
            ("falls", "gorge_falls", new Vector3(-12, 3.2f, -8), new Vector3(20, 8, 10)),
        };
        static readonly (string name, float hour, Sky sky)[] tempers = { ("noon", 13, Sky.Clear), ("evening", 18.4f, Sky.Clear), ("night", 22.5f, Sky.Clear), ("rain", 15, Sky.Rain) };

        static string Option(string name) { var a = Device.Args; int i = Array.IndexOf(a, name); return i >= 0 && i+1 < a.Length ? a[i+1] : ""; }

        IEnumerator Glanz()
        {
            var h = Game.Hero;
            string which = Option("-nexus-views"), hours = Option("-nexus-moods");
            var pick = which.Length > 0 ? which.Split(',').Select(int.Parse).Select(i => i-1).ToArray() : Enumerable.Range(0, sights.Length).ToArray();
            var when = tempers.Where(m => hours.Length == 0 || hours.Split(',').Contains(m.name)).ToArray();
            yield return Bright(World.On("plaza_center"), 13);
            Eye(1920, 1080, 60);
            settle = 10;
            var t = new StringBuilder("view;mood;"+Tone.Head+"\n");
            var sheet = new Sheet(when.Length, pick.Length, 480, 270);
            for (int y = 0; y < pick.Length; y++)
            {
                var v = sights[pick[y]];
                Vector3 o = World.On(v.anchor);
                h.Teleport(o+Vector3.up*.1f, World.Yaw(v.anchor));
                yield return Wait(1.6f);
                yield return Until(() => World.I.Stream.Waiting == 0, 6);
                Cam.Free = true;
                Cam.View.transform.SetPositionAndRotation(o+v.from, Quaternion.LookRotation(v.to-v.from));
                for (int x = 0; x < when.Length; x++)
                {
                    Look.Hour = when[x].hour;
                    Look.Set(when[x].sky, true);
                    yield return Calm();
                    yield return Until(() => Look.CloudsReady, 3);
                    yield return Wait(when[x].sky == Sky.Rain ? 2.2f : 1.4f);
                    Follow();
                    eye.fieldOfView = 60;
                    yield return Toned(false);
                    File.WriteAllBytes(Path.Combine(outDir, $"{v.name}_{when[x].name}.jpg"), cell.EncodeToJPG(92));
                    t.AppendLine(v.name+";"+when[x].name+";"+tone.Row);
                    var small = Small(cell, 480, 270);
                    sheet.Put(x, y, small);
                    Destroy(small);
                }
                Cam.Free = false;
            }
            Look.Set(Sky.Clear, true);
            sheet.Save("glanz");
            Table("glanz", t);
            Game.God = false;
            Check($"{pick.Length*when.Length} pictures from fixed viewpoints were taken", true);
        }
        static Texture2D Small(Texture2D from, int w, int h)
        {
            var rt = RenderTexture.GetTemporary(w, h, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
            var old = RenderTexture.active;
            Graphics.Blit(from, rt);
            RenderTexture.active = rt;
            var t = new Texture2D(w, h, TextureFormat.RGB24, false);
            t.ReadPixels(new Rect(0, 0, w, h), 0, 0);
            t.Apply();
            RenderTexture.active = old;
            RenderTexture.ReleaseTemporary(rt);
            return t;
        }
    }
}
#endif
