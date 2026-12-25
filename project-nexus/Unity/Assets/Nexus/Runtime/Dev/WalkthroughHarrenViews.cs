#if !NEXUS_SIM
using System;
using System.Collections;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Part "harrenviews": nineteen fixed viewpoints at eye level in Harrenmark at noon, in the evening and at night, 1920 x 1080, to compare one state of the country with the next.
    /// -nexus-views 1,5,7 takes only some of them, -nexus-moods noon,night only some hours.
    /// </summary>
    public sealed partial class Walkthrough
    {
        /// <summary>Name, camera from and to in the metres of the country. The second number is the height above the ground (or above the floor that lies there).</summary>
        static readonly (string name, Vector3 from, Vector3 to)[] outlooks =
        {
            ("valley", new Vector3(-10, 2.2f, 8), new Vector3(84, 6, 350)),
            ("hillroad", new Vector3(47, 1.8f, 59), new Vector3(-4, 4, 236)),
            ("bridge", new Vector3(-41, 1.7f, 205), new Vector3(8, 5, 246)),
            ("deck", new Vector3(-10.5f, 1.75f, 215), new Vector3(30, 12, 300)),
            ("market", new Vector3(31.1f, 1.75f, 315.9f), new Vector3(47.1f, 9.6f, 326.1f)),
            ("square", new Vector3(61, 1.8f, 330.4f), new Vector3(32.3f, 9, 319.5f)),
            ("street", new Vector3(17, 1.75f, 321.4f), new Vector3(-26, 9, 336)),
            ("church", new Vector3(21.5f, 1.8f, 350), new Vector3(2, 15, 353)),
            ("mill", new Vector3(80, 1.8f, 189), new Vector3(93, 5, 231)),
            ("castle", new Vector3(179.5f, 1.8f, 415), new Vector3(167, 52, 388)),
            ("yard", new Vector3(169.8f, 1.8f, 394), new Vector3(171, 55, 366)),
            ("tower", new Vector3(167.8f, 1.75f, 364.3f), new Vector3(0, 58, -40)),
            ("wood", new Vector3(-81, 1.8f, 497), new Vector3(-98, 6, 575)),
            ("moor", new Vector3(208, 1.9f, 93), new Vector3(275, 2, 74)),
            ("ruin", new Vector3(271, 1.8f, 616), new Vector3(278, 17, 650)),
            ("ring", new Vector3(-7, 1.8f, 2), new Vector3(2, 51, -40)),
            ("falls", new Vector3(141.6f, 1.8f, 262.3f), new Vector3(155.6f, 27, 312.7f)),
            ("isle", new Vector3(-66, 1.8f, 66), new Vector3(110, 66, 300)),
            ("line", new Vector3(-90, 1.8f, 388), new Vector3(165, 50, 372)),
            ("fields", new Vector3(75, 1.8f, 149), new Vector3(62, 14, 330)),
        };

        IEnumerator HarrenViews()
        {
            var h = Game.Hero;
            string which = Option("-nexus-views"), hours = Option("-nexus-moods");
            var pick = which.Length > 0 ? which.Split(',').Select(int.Parse).Select(i => i-1).ToArray() : Enumerable.Range(0, outlooks.Length).ToArray();
            var when = tempers.Where(m => m.name != "rain" && hours.Length == 0 || hours.Split(',').Contains(m.name)).ToArray();
            Game.Profile.Raise("hm_gate");
            Game.Profile.Raise("hm_seen");
            Harren.I.Direct("post_station");
            yield return Until(() => Harren.Inside && !Harren.Crossing, 60);
            Check("the country is there", Harren.Inside);
            Look.Drift = false;
            Look.Rate = 0;
            Game.God = true;
            Eye(1920, 1080, 60);
            settle = 10;
            var t = new StringBuilder("view;mood;triangles;"+Tone.Head+"\n");
            var sheet = new Sheet(when.Length, pick.Length, 480, 270);
            for (int y = 0; y < pick.Length; y++)
            {
                var v = outlooks[pick[y]];
                Vector3 p = Harren.Out(v.from.x, 0, v.from.z), to = Harren.Out(v.to.x, v.to.y, v.to.z);
                Vector3 back = (p-to); back.y = 0; back = back.normalized;
                Harren.Prepare(p);
                yield return null;
                Physics.SyncTransforms();
                Vector3 high = p+Vector3.up*(v.name == "tower" ? 72 : v.name == "isle" ? 63 : v.name == "castle" || v.name == "yard" ? 44 : Harren.I.Ground(v.from.x, v.from.z).height+(v.name == "deck" ? 9 : 2.4f));
                float floor = Physics.Raycast(high, Vector3.down, out var ground, 90, L.Solid, QueryTriggerInteraction.Ignore) ? ground.point.y : 0;
                Check($"{v.name}: there is a floor at {floor:0.0} m", ground.collider);
                h.Teleport(new Vector3(p.x, floor+.1f, p.z)+back*1.2f, 0);
                yield return Wait(1.8f);
                yield return Until(() => Harren.I.Stream.Waiting == 0, 8);
                Cam.Free = true;
                Vector3 eyeAt = new Vector3(p.x, floor+v.from.y, p.z);
                Cam.View.transform.SetPositionAndRotation(eyeAt, Quaternion.LookRotation(to-eyeAt));
                for (int x = 0; x < when.Length; x++)
                {
                    Look.Hour = when[x].hour;
                    Look.Set(when[x].sky, true);
                    yield return Calm();
                    yield return Wait(1.4f);
                    eye.transform.SetPositionAndRotation(eyeAt, Quaternion.LookRotation(to-eyeAt));
                    eye.fieldOfView = 60;
                    yield return Toned(false);
                    File.WriteAllBytes(Path.Combine(outDir, $"{v.name}_{when[x].name}.jpg"), cell.EncodeToJPG(92));
                    t.AppendLine(v.name+";"+when[x].name+";"+Drawn(eye)+";"+tone.Row);
                    var small = Small(cell, 480, 270);
                    sheet.Put(x, y, small);
                    Destroy(small);
                }
                Cam.Free = false;
            }
            sheet.Save("harrenviews");
            Table("harrenviews", t);
            Game.God = false;
            Check($"{pick.Length*when.Length} pictures from fixed viewpoints were taken", true);
        }

        /// <summary>Triangles of everything that is on and inside the picture, an estimate without shadows.</summary>
        static int Drawn(Camera c)
        {
            var planes = GeometryUtility.CalculateFrustumPlanes(c);
            long n = 0;
            foreach (var r in FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None))
            {
                if (!r.isVisible || !r.enabled || !GeometryUtility.TestPlanesAABB(planes, r.bounds)) continue;
                var f = r.GetComponent<MeshFilter>();
                if (f && f.sharedMesh) for (int s = 0; s < f.sharedMesh.subMeshCount; s++) n += f.sharedMesh.GetIndexCount(s)/3;
            }
            return (int)Mathf.Min(n, int.MaxValue);
        }
    }
}
#else
namespace Nexus { public sealed partial class Walkthrough { System.Collections.IEnumerator HarrenViews() { yield break; } } }
#endif
