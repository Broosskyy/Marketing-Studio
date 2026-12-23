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
            var t = new StringBuilder("place;hour;median brightness 0-255;nearly black %;bright end p95;hero brightness;surround brightness\n");
            var sheet = new Sheet(hours.Length, lit.Length, 480, 270);
            int dark = 0;
            for (int y = 0; y < lit.Length; y++)
            {
                h.Teleport(World.On(lit[y])+Vector3.up*.1f, World.Yaw(lit[y]));
                yield return Wait(1.6f);
                yield return Until(() => World.I.Stream.Waiting == 0, 5);
                for (int x = 0; x < hours.Length; x++)
                {
                    Look.Hour = hours[x];
                    yield return Wait(.9f);   // the lamps are looked at every .4 s
                    yield return null;
                    eye.transform.SetPositionAndRotation(Cam.View.transform.position, Cam.View.transform.rotation);
                    eye.fieldOfView = Cam.View.fieldOfView;
                    yield return Snap();
                    sheet.Put(x, y, cell);
                    var px = cell.GetPixels32();
                    var l = new List<float>(px.Length);
                    float hero = 0, round = 0;
                    int nh = 0, nr = 0;
                    Vector3 v = eye.WorldToViewportPoint(h.Center);
                    for (int i = 0; i < px.Length; i++)
                    {
                        float b = px[i].r*.299f+px[i].g*.587f+px[i].b*.114f;
                        l.Add(b);
                        float dx = (i%480)/480f-v.x, dy = i/480/270f-v.y;
                        if (Mathf.Abs(dx) < .03f && Mathf.Abs(dy) < .13f) { hero += b; nh++; }
                        else if (Mathf.Abs(dx) < .12f && Mathf.Abs(dx) > .07f && Mathf.Abs(dy) < .13f) { round += b; nr++; }
                    }
                    l.Sort();
                    float black = l.Count(b => b < 26)*100f/l.Count;
                    if (l[l.Count/2] < 40) dark++;
                    t.AppendLine(string.Join(";", lit[y], N(hours[x]), N(l[l.Count/2]), N(black), N(l[(int)(l.Count*.95f)]), N(hero/Mathf.Max(1, nh)), N(round/Mathf.Max(1, nr))));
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
            Check($"the brightness slider changes the picture (median {N(mid[0])}, {N(mid[1])}, {N(mid[2])}, bright end {N(top[0])}, {N(top[1])}, {N(top[2])})", mid[0] < mid[1]-4 && mid[2] > mid[1]+8 && top[2]/top[1] < mid[2]/mid[1]);
            Game.God = false;
            Check($"brightness was measured: {dark} of {lit.Length*hours.Length} views have a median below 40", true);
        }
    }
}
#endif
