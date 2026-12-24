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
    /// <summary>Measuring part "light": brightness of places by hour.</summary>
    public sealed partial class Walkthrough
    {
        // ---------------------------------------------------------------- brightness
        static readonly string[] lit =
        {
            "plaza_center", "oldtown_center", "blocks_center", "station_center", "harbour_center", "customs_yard", "works_center", "tech_center", "home_street", "wild_start", "gorge_start", "gorge_camp",
            "garage_inside", "arcade_cab_1", "shop_counter", "home_inside", "tea_inside", "customs_office", "customs_vault", "station_inside", "station_platform", "lab_inside", "foundry_inside", "dome_inside", "metro_center",
            "undercroft_start", "undercroft_valve_1", "undercroft_mirror_2", "undercroft_engine",
        };
        IEnumerator Light_()
        {
            var h = Game.Hero;
            float[] hours = { 9, 13, 17.4f, 19.3f, 22 };
            yield return Bright(World.On("plaza_center"), 12);
            Eye(480, 270, 60);
            settle = 6;
            var t = new StringBuilder("place;hour;"+Tone.Head+"\n");
            var sheet = new Sheet(hours.Length, lit.Length, 480, 270);
            var all = new List<(string name, float hour, Tone tone)>();
            int dark = 0;
            for (int y = 0; y < lit.Length; y++)
            {
                h.Teleport(World.On(lit[y])+Vector3.up*.1f, World.Yaw(lit[y]));
                yield return Wait(1.6f);
                yield return Until(() => World.I.Stream.Waiting == 0, 5);
                for (int x = 0; x < hours.Length; x++)
                {
                    Look.Hour = hours[x];
                    yield return Calm();
                    yield return Wait(.9f);   // the lamps are looked at every .4 s
                    yield return null;
                    Follow();
                    yield return Toned();
                    sheet.Put(x, y, cell);
                    if (tone.Mid < 40) dark++;
                    t.AppendLine(lit[y]+";"+N(hours[x])+";"+tone.Row);
                    all.Add((lit[y], hours[x], tone));
                }
            }
            sheet.Save("light");
            Table("light", t);
            // The slider in the menu has to change the picture, dark parts more than bright ones.
            h.Teleport(World.On("home_inside")+Vector3.up*.1f, World.Yaw("home_inside"));
            Look.Hour = 13;
            yield return Wait(2);
            float[] steps = { .7f, 1, 1.5f };
            var mid = new float[steps.Length];
            var top = new float[steps.Length];
            for (int i = 0; i < steps.Length; i++)
            {
                Settings.Brightness = steps[i];
                yield return Wait(.3f);
                eye.transform.SetPositionAndRotation(Cam.View.transform.position, Cam.View.transform.rotation);
                yield return Snap();
                var l = cell.GetPixels32().Select(c => c.r*.299f+c.g*.587f+c.b*.114f).OrderBy(b => b).ToArray();
                mid[i] = l[l.Length/2];
                top[i] = l[(int)(l.Length*.98f)];
            }
            Settings.Brightness = 1;
            yield return SameAsScreen();
            Check($"the brightness slider changes the picture (median {N(mid[0])}, {N(mid[1])}, {N(mid[2])}, bright end {N(top[0])}, {N(top[1])}, {N(top[2])})", mid[0] < mid[1]-4 && mid[2] > mid[1]+8 && top[2]/top[1] < mid[2]/mid[1]);
            Game.God = false;
            Check($"brightness was measured: {dark} of {lit.Length*hours.Length} views have a median below 40", all.Count == lit.Length*hours.Length);
            Judge("light", all);
        }

        /// <summary>
        /// All numbers come from a second camera that draws into a texture. They are only worth something if it shows what the player sees, so both are compared:
        /// middle of the picture without the edges, where the display of the game stands.
        /// </summary>
        IEnumerator SameAsScreen()
        {
            var notes = new List<string>();
            bool same = true;
            foreach (var (place, hour) in new[] { ("plaza_center", 13f), ("plaza_center", 22f), ("home_inside", 22f), ("foundry_inside", 22f) })
            {
                Game.Hero.Teleport(World.On(place)+Vector3.up*.1f, World.Yaw(place));
                Look.Hour = hour;
                yield return Wait(3);
                yield return new WaitForEndOfFrame();
                var screen = ScreenCapture.CaptureScreenshotAsTexture();
                var a = Middle(screen);
                Destroy(screen);
                Follow();
                yield return Snap();
                var b = Middle(cell);
                same &= Mathf.Abs(a.mid-b.mid) < 6 && Mathf.Abs(a.top-b.top) < 12 && Mathf.Abs(a.black-b.black) < 6;
                notes.Add($"{place} {N(hour)} h median {N(a.mid)}/{N(b.mid)}, bright end {N(a.top)}/{N(b.top)}, nearly black {N(a.black)}/{N(b.black)} %");
            }
            Check("the measuring camera shows what the screen shows (screen/camera): "+string.Join("; ", notes), same);
        }
        static (float mid, float top, float black) Middle(Texture2D t)
        {
            var px = t.GetPixels32();
            var l = new List<float>();
            int step = Mathf.Max(1, t.width/480);
            for (int y = t.height/5; y < t.height*4/5; y += step)
                for (int x = t.width/5; x < t.width*4/5; x += step) l.Add(Grey(px[y*t.width+x]));
            l.Sort();
            return (l[l.Count/2], l[(int)(l.Count*.95f)], 100f*l.Count(v => v < 26)/l.Count);
        }
    }
}
#endif
