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
            // Columns as in the table of 0.2.3 (Docs/OverhaulV2/daten/gait_vorher.csv). "Under ground" now looks at heel, ball and toes and not at the ankle.
            var t = new StringBuilder("body;movement;speed m/s;foot slides m/s;share of speed %;steps per minute;highest foot cm;sole under ground cm;body faces away from travel deg;in the air %;heading deg/s;joint peak deg/s;joint;share by the formula of 0.2.3 %\n");
            var cases = new (string n, Vector2 move, bool aim, bool boost, bool low)[]
            {
                // As slow as "walk slowly" of 0.2.3: a quarter of the stick is four times as quick today, so tables are compared by speed and not by name.
                ("hardly walk", Vector2.up*.065f, false, false, false), ("walk slowly", Vector2.up*.25f, false, false, false), ("walk", Vector2.up*.5f, false, false, false), ("run", Vector2.up, false, false, false), ("sprint", Vector2.up, false, true, false),
                ("aim forward", Vector2.up, true, false, false), ("aim right", Vector2.right, true, false, false), ("aim left", Vector2.left, true, false, false), ("aim back", Vector2.down, true, false, false),
                ("aim forward right", new Vector2(.7f, .7f), true, false, false), ("aim back left", new Vector2(-.7f, -.7f), true, false, false), ("crouch", Vector2.up, false, false, true),
            };
            string wide = "", deep = "", spun = "", beat = "";
            var steps = new Dictionary<string, float>();
            FootMeter m = null;
            float off = 0, speed = 0;
            var ankle = new[] { new List<Vector4>(), new List<Vector4>() };
            // The old measure: an ankle within 1.5 cm of its lowest height counts as standing. Kept so that both tables can be compared.
            float Old()
            {
                float slide = 0, span = 0;
                foreach (var f in ankle)
                {
                    float floor = f.Select(v => v.y).OrderBy(v => v).ElementAt(f.Count/20);
                    for (int i = 1; i < f.Count; i++)
                    {
                        if (f[i].y >= floor+.015f || f[i-1].y >= floor+.015f) continue;
                        slide += new Vector2(f[i].x-f[i-1].x, f[i].z-f[i-1].z).magnitude;
                        span += f[i].w-f[i-1].w;
                    }
                }
                return span > 0 ? slide/span : 0;
            }
            IEnumerator Watch(float seconds)
            {
                m = new FootMeter(h.Rig, Level);
                off = speed = 0;
                foreach (var l in ankle) l.Clear();
                int n = 0;
                while (m.Time < seconds)
                {
                    yield return null;
                    m.Sample(Time.deltaTime);
                    for (int i = 0; i < 2; i++)
                    {
                        Vector3 p = (i == 0 ? h.Rig.FootR : h.Rig.FootL).position;
                        ankle[i].Add(new Vector4(p.x, p.y-h.transform.position.y, p.z, m.Time));
                    }
                    speed += h.Speed;
                    if (h.Speed > .2f) off += Vector3.Angle(h.transform.forward, Kit.Flat(h.Velocity));
                    n++;
                }
                speed /= n;
                off /= n;
            }
            string F2(float v) => v.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture);
            void Row(string who, string what)
            {
                if (m.Under > .010f) log.AppendLine($"  {who} {what}: {m.UnderWhat}, body at {h.transform.position.y:0.00} m, falling with {-h.Velocity.y:0.0} m/s at the end");
                t.AppendLine(string.Join(";", who, what, F2(speed), F2(m.Slide), N(m.Slide/Mathf.Max(.1f, speed)*100), m.Steps.ToString("0"), N((m.High-.085f)*100), N(m.Under*100), N(off), N(m.Air*100), m.Heading.ToString("0"), m.Peak.ToString("0"), m.PeakBone, N(Old()/Mathf.Max(.1f, speed)*100)));
            }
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
                    // As long as there is room: a sprint needs fifteen metres per second.
                    // Fifty steps in a minute are two or three in three seconds, too few to count a pace.
                    yield return Watch(c.boost ? 2 : c.n == "hardly walk" ? 7 : 3);
                    Controls.LetGo();
                    Row(name, c.n);
                    float share = m.Slide/Mathf.Max(.1f, speed)*100;
                    bool ahead = !c.aim && !c.low;
                    if (share > (ahead ? 5 : 8)) wide += $" {name} {c.n} {share:0.0}";
                    if (m.Under > .010f) deep += $" {name} {c.n} {m.Under*100:0.0}";
                    if (m.Heading > 720) spun += $" {name} {c.n} {m.Heading:0}";
                    steps[name+c.n] = m.Steps;
                    if (ahead)
                    {
                        float want = Nexus.Stride.StepsPerMinute(Nexus.Stride.Of(h.Body.Gait, speed, Nexus.Stride.Leg));
                        if (Mathf.Abs(m.Steps/want-1) > .08f) { beat += $" {name} {c.n} {m.Steps:0} instead of {want:0}"; log.AppendLine($"  {name} {c.n}: speed {F2(speed)}, now {F2(h.Speed)}, the rig plans {h.Rig.Cadence:0}, landings {m.Beats}"); }
                    }
                }
                // Changes: start, stop, round about, blows from the keyboard in every direction.
                (string n, float s, System.Action go)[] turns =
                {
                    ("start", 1, () => Controls.AutoMove = Vector2.up), ("stop", 1.2f, () => Controls.AutoMove = Vector2.zero), ("start sideways", 1, () => Controls.AutoMove = Vector2.right), ("round about", 1.2f, () => Controls.AutoMove = Vector2.left),
                    ("sprint and stop", 1.6f, () => { Controls.AutoMove = Vector2.zero; }), ("jump running", 1.6f, () => { Controls.AutoMove = Vector2.up; Controls.Press("jump"); }), ("blow", .9f, () => { Controls.LetGo(); Controls.Press("melee"); }),
                };
                yield return Place(a+d*8, d);
                foreach (var c in turns)
                {
                    if (c.n == "sprint and stop") { Controls.AutoMove = Vector2.up; Controls.Keep("boost", true); yield return new WaitForSeconds(.9f); Controls.Keep("boost", false); }
                    c.go();
                    yield return Watch(c.s);
                    Row(name, c.n);
                    // The strike itself throws the chest around, there only the body counts.
                    float turned = c.n == "blow" ? m.Body : m.Heading;
                    if (turned > 720) spun += $" {name} {c.n} {turned:0}";
                }
                Controls.LetGo();
                if (form == Form.Civilian) continue;
                yield return Place(a+d*2, d);
                h.TakeOff();
                (string n, float s, System.Action go)[] air =
                {
                    ("take off", 1.4f, () => { }), ("fly", 1.2f, () => Controls.AutoMove = Vector2.up), ("fly boost", 1, () => Controls.Keep("boost", true)), ("fly round", 1.2f, () => { Controls.Keep("boost", false); Controls.AutoMove = Vector2.right; }), ("fly stop", 1.2f, () => Controls.LetGo()),
                };
                foreach (var c in air)
                {
                    c.go();
                    yield return Watch(c.s);
                    Row(name, c.n);
                    if (m.Heading > 720) spun += $" {name} {c.n} {m.Heading:0}";
                }
                Controls.LetGo();
            }
            Table("gait", t);
            Game.God = false;
            Check("the hero's feet slide at most 5 % ahead and 8 % sideways, aiming and crouched"+wide, wide == "");
            Check("no sole goes deeper than 1 cm into the ground"+deep, deep == "");
            Check("no body turns faster than 720 degrees per second"+spun, spun == "");
            Check("steps per minute fit speed and leg"+beat, beat == "");
            Check($"the three bodies walk differently: running {steps["junorun"]:0}, {steps["halcyonrun"]:0} and {steps["basaltrun"]:0} steps per minute", steps["basaltrun"] < steps["junorun"]*.9f && steps["basaltrun"] < steps["halcyonrun"]*.92f);
        }

        // ---------------------------------------------------------------- film
        int film;
        string scene;
        StringBuilder jumps, cuts;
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
            cuts = new StringBuilder("scene;first picture\n");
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
            Stage();
            foreach (var (name, form, armour) in wearers)
            {
                Time.captureFramerate = 0;
                yield return Dress(form, armour);
                yield return Gym(name, form);
            }
            Destroy(stage.gameObject);
            Time.captureFramerate = 0;
            Table("reel_jumps", jumps);
            Table("reel_scenes", cuts);
            Game.God = false;
            Check($"the movement film has {film} pictures", film > 500);
        }
    }
}
#endif
