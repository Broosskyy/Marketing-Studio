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
    /// <summary>Measuring parts "gait" (sliding feet) and "reel" (film of fixed movement scenes).</summary>
    public sealed partial class Walkthrough
    {
        // ---------------------------------------------------------------- feet
        IEnumerator Gait()
        {
            var h = Game.Hero;
            Vector3 a = default, d = default;
            Find((p, v) =>
            {
                a = p;
                d = v;
                return Free(p, p+v*42) && Free(p, p+Quaternion.Euler(0, 90, 0)*v*20) && Free(p, p+Quaternion.Euler(0, -90, 0)*v*20);
            });
            yield return Bright(a, 12);
            var t = new StringBuilder("body;movement;speed m/s;foot slides m/s;share of speed %;steps per minute;highest foot cm;foot below ground cm;body faces away from travel deg\n");
            var cases = new (string n, Vector2 move, bool aim, bool boost, bool low)[]
            {
                ("walk slowly", Vector2.up*.25f, false, false, false), ("walk", Vector2.up*.5f, false, false, false), ("run", Vector2.up, false, false, false), ("sprint", Vector2.up, false, true, false),
                ("aim forward", Vector2.up, true, false, false), ("aim right", Vector2.right, true, false, false), ("aim left", Vector2.left, true, false, false), ("aim back", Vector2.down, true, false, false),
                ("aim forward right", new Vector2(.7f, .7f), true, false, false), ("aim back left", new Vector2(-.7f, -.7f), true, false, false), ("crouch", Vector2.up, false, false, true),
            };
            float worst = 0;
            foreach (var (name, form, armour) in wearers)
            {
                yield return Dress(form, armour);
                foreach (var c in cases)
                {
                    yield return Place(c.move.y < 0 ? a+d*20 : a+d*2, d);
                    Cam.Pitch = 4;
                    Controls.Keep("aim", c.aim);
                    Controls.Keep("boost", c.boost);
                    Controls.Keep("down", c.low);
                    Controls.AutoMove = c.move;
                    yield return new WaitForSeconds(1);
                    var foot = new[] { new List<Vector4>(), new List<Vector4>() };
                    float speed = 0, off = 0, time = 0;
                    int n = 0;
                    while (time < 1.6f)
                    {
                        yield return null;
                        time += Time.deltaTime;
                        n++;
                        speed += h.Speed;
                        if (h.Speed > .2f) off += Vector3.Angle(h.transform.forward, Kit.Flat(h.Velocity));
                        for (int i = 0; i < 2; i++)
                        {
                            Vector3 p = (i == 0 ? h.Rig.FootR : h.Rig.FootL).position;
                            foot[i].Add(new Vector4(p.x, p.y-h.transform.position.y, p.z, time));
                        }
                    }
                    Controls.LetGo();
                    speed /= n;
                    float slide = 0, span = 0, high = 0, low = 9;
                    int steps = 0;
                    foreach (var f in foot)
                    {
                        float floor = f.Select(v => v.y).OrderBy(v => v).ElementAt(f.Count/20);
                        high = Mathf.Max(high, f.Max(v => v.y)-floor);
                        low = Mathf.Min(low, floor);
                        bool down = false;
                        for (int i = 1; i < f.Count; i++)
                        {
                            bool on = f[i].y < floor+.015f && f[i-1].y < floor+.015f;
                            if (on && !down) steps++;
                            down = on;
                            if (!on) continue;
                            slide += new Vector2(f[i].x-f[i-1].x, f[i].z-f[i-1].z).magnitude;
                            span += f[i].w-f[i-1].w;
                        }
                    }
                    float s = span > 0 ? slide/span : 0;
                    worst = Mathf.Max(worst, s);
                    t.AppendLine(string.Join(";", name, c.n, speed.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture), s.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture), N(s/Mathf.Max(.1f, speed)*100), (steps/1.6f*60).ToString("0"), N(high*100), N(low*100), N(off/n)));
                }
            }
            Table("gait", t);
            Game.God = false;
            Check($"the feet were measured, worst sliding {worst:0.0} m/s", worst > 0);
        }

        // ---------------------------------------------------------------- film
        int film;
        string scene;
        StringBuilder jumps;
        Quaternion[] was;
        /// <summary>Films for some seconds at 30 pictures per second of game time and notes joints that jump between two pictures.</summary>
        IEnumerator Roll(string name, float seconds, float angle = 65, float far = 3.6f)
        {
            var h = Game.Hero;
            scene = name;
            for (int i = 0; i < seconds*30; i++)
            {
                yield return null;
                Vector3 c = h.transform.position+Vector3.up*1.05f;
                Stand(c+Quaternion.Euler(0, reelYaw+angle, 0)*Vector3.forward*far+Vector3.up*.35f, c);
                for (int k = 0; k < h.Rig.T.Length; k++)
                {
                    var q = h.Rig.T[k].localRotation;
                    float turn = Quaternion.Angle(q, was[k]);
                    if (turn > 40 && !AnimBank.Bones[k].StartsWith("scarf") && !AnimBank.Bones[k].StartsWith("fing") && !AnimBank.Bones[k].StartsWith("thumb")) jumps.AppendLine($"{scene};{film};{h.Rig.Current};{AnimBank.Bones[k]};{turn:0}");
                    was[k] = q;
                }
                yield return Snap();
                File.WriteAllBytes(Path.Combine(outDir, $"film_{film++:0000}.jpg"), cell.EncodeToJPG(90));
            }
            film += 0;
        }
        float reelYaw;
        IEnumerator Reel()
        {
            var h = Game.Hero;
            Vector3 a = default, d = default;
            Find((p, v) =>
            {
                a = p;
                d = v;
                return Free(p, p+v*42) && Free(p, p+Quaternion.Euler(0, 90, 0)*v*12) && Free(p, p+Quaternion.Euler(0, -90, 0)*v*12);
            });
            yield return Bright(a, 12);
            Eye(960, 540, 40);
            was = new Quaternion[h.Rig.T.Length];
            jumps = new StringBuilder("scene;picture;clip;joint;degrees in one picture\n");
            var cuts = new StringBuilder("scene;first picture\n");
            reelYaw = Angle(d);
            foreach (var (name, form, armour) in wearers)
            {
                Time.captureFramerate = 0;
                yield return Dress(form, armour);
                yield return Place(a+d*3, d);
                yield return Wait(.5f);
                Time.captureFramerate = 30;
                IEnumerator Go(string n, float s, Vector2 move, string keep = null, string press = null, float angle = 65, float far = 3.6f)
                {
                    cuts.AppendLine($"{name} {n};{film}");
                    Controls.LetGo();
                    Controls.AutoMove = move;
                    if (keep != null) foreach (var k in keep.Split(',')) Controls.Keep(k, true);
                    if (press != null) Controls.Press(press);
                    yield return Roll(name+" "+n, s, angle, far);
                }
                IEnumerator Home()
                {
                    Controls.LetGo();
                    h.Teleport(a+d*3+Vector3.up*.05f, Angle(d));
                    Cam.Yaw = Angle(d);
                    Cam.Pitch = 5;
                    for (int i = 0; i < 12; i++) yield return null;
                    for (int k = 0; k < was.Length; k++) was[k] = h.Rig.T[k].localRotation;
                }
                yield return Home();
                yield return Go("idle", 2, Vector2.zero, null, null, 25);
                yield return Go("walk", 2.4f, Vector2.up*.3f);
                yield return Go("run", 1.6f, Vector2.up);
                yield return Go("sprint", 1.2f, Vector2.up, "boost");
                yield return Go("stop", .9f, Vector2.zero);
                yield return Go("turn round", 1.2f, Vector2.down);
                yield return Home();
                yield return Go("run right", .9f, Vector2.right);
                yield return Go("run left", 1.1f, Vector2.left);
                yield return Home();
                yield return Go("aim standing", .8f, Vector2.zero, "aim");
                yield return Go("aim forward", 1.2f, Vector2.up, "aim");
                yield return Go("aim right", 1.4f, Vector2.right, "aim", null, 35);
                yield return Go("aim left", 1.4f, Vector2.left, "aim", null, 35);
                yield return Go("aim back", 1.4f, Vector2.down, "aim");
                yield return Home();
                yield return Go("jump standing", 1.1f, Vector2.zero, null, "jump");
                yield return Go("jump running", 1.6f, Vector2.up, null, "jump");
                yield return Home();
                yield return Go("crouch", 1.6f, Vector2.up, "down");
                yield return Go("roll or dash", .9f, Vector2.up, null, "dash");
                yield return Home();
                for (int i = 0; i < 3; i++) yield return Go("melee "+(i+1), .6f, Vector2.zero, null, "melee", 35);
                yield return Go("melee end", .8f, Vector2.zero, null, null, 35);
                if (form != Form.Civilian)
                {
                    yield return Home();
                    h.TakeOff();
                    yield return Go("take off and hover", 1.8f, Vector2.zero, null, null, 45, 5);
                    yield return Go("fly", 1.6f, Vector2.up, null, null, 75, 5.5f);
                    yield return Go("fly boost", 1, Vector2.up, "boost", null, 75, 6.5f);
                    yield return Go("brake", 1.2f, Vector2.zero, null, null, 75, 5.5f);
                }
                Controls.LetGo();
            }
            Time.captureFramerate = 0;
            Table("reel_jumps", jumps);
            Table("reel_scenes", cuts);
            Game.God = false;
            Check($"the movement film has {film} pictures", film > 500);
        }
    }
}
#endif
