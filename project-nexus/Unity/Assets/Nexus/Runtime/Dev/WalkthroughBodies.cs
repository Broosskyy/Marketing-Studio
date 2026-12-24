#if !NEXUS_SIM
using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Part "bodies": figures that are no people, put together from blocks. No joints at all, no head, no arms, no legs, four, eight and six legs, 0.2 to 50 metres.
    /// They walk, stagger, float and fall through the same Rig as everybody else. Checked: nothing throws, nobody gets joints of people, feet hold, bodies without legs still have weight.
    /// </summary>
    public sealed partial class Walkthrough
    {
        /// <summary>Joints as "name parent x y z" for a body of the size it has in the world. Blocks run from joint to joint.</summary>
        static NxModel Made(string name, Transform at, string joints, float thick, string mat = "concrete", params (Vector3 at, Vector3 size, string on)[] blocks)
        {
            var root = Kit.Child(at, name);
            var m = root.gameObject.AddComponent<NxModel>();
            var made = new Dictionary<string, Transform>();
            var parts = new List<NxModel.Part>();
            void Block(Vector3 p, Vector3 size, Quaternion q, Transform on)
            {
                var g = GameObject.CreatePrimitive(PrimitiveType.Cube);
                DestroyImmediate(g.GetComponent<Collider>());
                g.transform.SetParent(on, false);
                g.transform.SetPositionAndRotation(p, q);
                g.transform.localScale = size;
                var r = g.GetComponent<Renderer>();
                r.sharedMaterial = Kit.Mat(mat);
                parts.Add(new NxModel.Part { renderer = r, slots = new[] { mat } });
            }
            foreach (var line in joints.Split(new[] { ';' }, StringSplitOptions.RemoveEmptyEntries))
            {
                var w = line.Trim().Split(' ');
                float F(int i) => float.Parse(w[i], System.Globalization.CultureInfo.InvariantCulture);
                bool top = w[1] == "-";
                var t = Kit.Child(top ? root : made[w[1]], w[0]);
                t.position = root.position+new Vector3(F(2), F(3), F(4));
                made[w[0]] = t;
                if (top) continue;
                Vector3 a = t.parent.position, d = t.position-a;
                if (d.magnitude > .001f) Block(a+d*.5f, new Vector3(thick, thick, d.magnitude), Quaternion.LookRotation(d, Mathf.Abs(d.normalized.y) > .9f ? Vector3.forward : Vector3.up), t.parent);
                if (w[0].StartsWith("foot")) Block(t.position+new Vector3(0, -t.position.y*.5f+root.position.y*.5f, thick*.6f), new Vector3(thick*1.3f, thick*.7f, thick*2.4f), Quaternion.identity, t);
            }
            foreach (var (p, size, on) in blocks) Block(root.position+p, size, Quaternion.identity, on != null ? made[on] : root);
            m.bones = made.Values.ToArray();
            m.parts = parts.ToArray();
            return m;
        }
        /// <summary>Pairs of legs from hip joint, knee and foot of the right side.</summary>
        static string Pairs(string trunk, params (Vector3 hip, Vector3 knee, Vector3 foot)[] pairs)
        {
            var s = new StringBuilder();
            string V(Vector3 v, int side) => FormattableString.Invariant($"{v.x*side} {v.y} {v.z}");
            for (int i = 0; i < pairs.Length; i++)
                foreach (int side in new[] { 1, -1 })
                {
                    string e = (i > 0 ? (i+1).ToString() : "")+(side > 0 ? "_r" : "_l");
                    s.Append($"thigh{e} {trunk} {V(pairs[i].hip, side)};shin{e} thigh{e} {V(pairs[i].knee, side)};foot{e} shin{e} {V(pairs[i].foot, side)};");
                }
            return s.ToString();
        }
        static readonly string[] strangers = { "cube", "cloud", "worm", "torso", "dog", "spider", "beetle", "giant" };
        static Figure Stranger(string what)
        {
            var f = new Figure { Root = new GameObject("figure "+what).transform };
            Vector3 V(float x, float y, float z) => new Vector3(x, y, z);
            switch (what)
            {
                // No joints at all.
                case "cube": f.Rig = Rig.On(Made(what, f.Root, "", 0, "concrete", (V(0, .6f, 0), Vector3.one*1.2f, null)), Gaits.Get("heavy")); break;
                case "cloud":
                {
                    var r = new System.Random(3);
                    float R(float a) => ((float)r.NextDouble()*2-1)*a;
                    f.Rig = Rig.On(Made(what, f.Root, "", 0, "concrete", Enumerable.Range(0, 24).Select(i => (V(R(.5f), 1.1f+R(.6f), R(.5f)), Vector3.one*(.1f+.15f*(float)r.NextDouble()), (string)null)).ToArray()), Gaits.Get("float"));
                    break;
                }
                // Joints without any role. Its owner draws the pose.
                case "worm":
                {
                    f.Rig = Rig.On(Made(what, f.Root, "ring0 - 0 .15 .6;ring1 ring0 0 .15 .3;ring2 ring1 0 .15 0;ring3 ring2 0 .15 -.3;ring4 ring3 0 .15 -.6;ring5 ring4 0 .15 -.9", .24f), Gaits.Get("human"));
                    float t = 0;
                    f.Rig.Draw = p => { t += 1/60f; for (int i = 0; i < p.Q.Length; i++) p.Q[i] = Quaternion.AngleAxis(Mathf.Sin(t*6-i*1.1f)*22, Vector3.up); };
                    break;
                }
                // A person of the common family without head, neck and arms: plays the clips of people, but has no such roles.
                case "torso":
                {
                    var m = Kit.Spawn("heroes/juno", f.Root);
                    m.bones = m.bones.Where(b => b && !new[] { "neck", "head", "arm_", "fore_", "hand_", "fing", "thumb", "scarf" }.Any(b.name.StartsWith)).ToArray();
                    f.Rig = Rig.On(m, Gaits.Get("human"));
                    break;
                }
                case "dog":
                    f.Rig = Rig.On(Made(what, f.Root, "body - 0 .62 0;neck body 0 .72 .42;head neck 0 .86 .62;"+Pairs("body", (V(.12f, .6f, -.38f), V(.12f, .34f, -.30f), V(.12f, .06f, -.42f)), (V(.12f, .58f, .36f), V(.12f, .33f, .28f), V(.12f, .06f, .38f))), .09f, "concrete",
                        (V(0, .64f, 0), V(.26f, .28f, .95f), "body"), (V(0, .88f, .70f), V(.16f, .16f, .26f), "head")), Gaits.Get("light"));
                    break;
                case "spider":
                    f.Rig = Rig.On(Made(what, f.Root, "body - 0 .11 0;"+Pairs("body", Enumerable.Range(0, 4).Select(i => (V(.03f, .11f, -.045f+.03f*i), V(.13f, .20f, -.13f+.087f*i), V(.22f, .012f, -.20f+.133f*i))).ToArray()), .012f, "concrete",
                        (V(0, .115f, -.06f), V(.09f, .08f, .12f), "body"), (V(0, .11f, .04f), V(.06f, .05f, .07f), "body")), Gaits.Get("swift"));
                    break;
                case "beetle":
                    f.Rig = Rig.On(Made(what, f.Root, "body - 0 1.1 0;"+Pairs("body", (V(.5f, 1.1f, -.9f), V(1.1f, 1.7f, -1.2f), V(1.6f, .1f, -1.5f)), (V(.5f, 1.1f, 0), V(1.2f, 1.7f, 0), V(1.8f, .1f, 0)), (V(.5f, 1.1f, .9f), V(1.1f, 1.7f, 1.2f), V(1.6f, .1f, 1.5f))), .16f, "concrete",
                        (V(0, 1.2f, 0), V(1.2f, .8f, 2.6f), "body")), Gaits.Get("robot"));
                    break;
                // Two legs and a trunk, no arms, no head, 50 metres.
                case "giant":
                    f.Rig = Rig.On(Made(what, f.Root, "hips - 0 26 0;"+Pairs("hips", (V(3.2f, 25, 0), V(3.4f, 14, .6f), V(3.4f, 2, 0))), 3.4f, "concrete", (V(0, 38, 0), V(13, 24, 8), "hips")), Gaits.Get("golem"));
                    break;
            }
            f.Rig.Close = true;
            // The same relative speed: a leg four times as long walks twice as fast.
            f.Like = Mathf.Sqrt(Mathf.Max(.02f, f.Rig.Build));
            return f;
        }

        IEnumerator Bodies()
        {
            Stage();
            var plain = GameObject.CreatePrimitive(PrimitiveType.Cube);
            plain.name = "Plain for giants";
            plain.transform.SetParent(stage, false);
            plain.transform.SetPositionAndRotation(Ground0("plain")+Vector3.down*2, Quaternion.identity);
            plain.transform.localScale = new Vector3(4000, 4, 4000);
            plain.layer = L.World;
            Physics.SyncTransforms();
            yield return null;
            var t = new StringBuilder("body;scene;legs;size;speed m/s;slide %;under ground, share of a leg %;steps per minute;body turns deg/s;tilt of the trunk deg;seconds measured;slide % from 1.5 to 6.5 s, the first steps of a large body\n");
            string broke = "", stolen = "", slip = "", deep = "", stiff = "";
            var list = new[] { "slow", "walk", "run", "sprint", "aim r", "aim b", "crouch", "stop", "pivot", "strafe", "turn about", "stand", "blow", "blow running", "fall 12", "stairs", "rough" };
            foreach (var who in strangers)
            {
                foreach (var name in list)
                {
                    var f = Stranger(who);
                    var g = f.Rig;
                    if (name == "slow")
                    {
                        // Only what the model has. A role that is missing must not be one of its other joints.
                        bool torso = who == "torso";
                        if (g.HasHead != (who == "dog") || g.HasHands || !torso && g.T.Length != Mathf.Max(1, g.GetComponent<NxModel>().bones.Length)) stolen += $" {who} head {g.HasHead} hands {g.HasHands} joints {g.T.Length}";
                        foreach (var place in new[] { g.Hips, g.Chest, g.HeadBone, g.HandR, g.HandL, g.FootR, g.FootL, g.ForeR, g.ForeL }) if (!place) stolen += $" {who} has a place that is nowhere";
                    }
                    float tilt = 0, speed = 0, tall = Mathf.Max(.1f, g.Build*.862f);
                    int n = 0;
                    FootMeter m = null, first = null;
                    bool steady = Array.IndexOf(list, name) < 7;
                    float seconds = 0;
                    try
                    {
                        var s = scenes[name]();
                        float from = s.Start, to = s.Start+s.Length;
                        // Time goes with the root of the size, as the speeds do. One cycle of the giant lasts seven seconds: in the five seconds of a person he has not even ended his first step,
                        // and the floor for people ends after two hundred metres.
                        if (steady && f.Like > 1.2f) { s.Start *= f.Like; s.Length *= f.Like; s.World = "plain"; }
                        seconds = s.Length;
                        var r = new Play_(f, s);
                        while (r.T < s.Start)
                        {
                            r.Step();
                            if (s.Start <= from || r.T < from || r.T > to) continue;
                            first ??= new FootMeter(g, Level, g.Build);
                            first.Sample(1/60f);
                        }
                        m = new FootMeter(g, Level, g.Build);
                        while (r.T < s.Start+s.Length)
                        {
                            r.Step();
                            m.Sample(1/60f);
                            speed += r.V.magnitude;
                            n++;
                            tilt = Mathf.Max(tilt, Vector3.Angle(g.Hips.up, Vector3.up));
                            // Everything somebody could ask of a person, asked of a body that cannot do it.
                            if (name == "stand" && n%30 == 0) { string[] all = { "melee_1", "reload", "wave", "takeoff", "no such clip" }; g.Do(all[n/30%5]); g.Hold(n%60 == 0 ? "aim_rifle" : null); g.Aim = new Vector2(30, 20); g.AimWeight = n%60 == 0 ? 1 : 0; g.Look = 40; g.Recoil(.5f); g.Between("hover", "fly", .5f); g.Play(n%90 == 0 ? "death" : "crouch"); }
                            foreach (var x in g.T) { var p = x.position; if (float.IsNaN(p.x+p.y+p.z) || (p-f.Root.position).magnitude > 60+tall*3) throw new Exception("joint "+x.name+" is at "+p); }
                        }
                    }
                    catch (Exception e) { broke += $" {who} {name}: {e.GetType().Name} {e.Message}"; log.AppendLine("  "+who+" "+name+"\n"+e); }
                    speed /= Mathf.Max(1, n);
                    float share = m == null ? 0 : m.Slide*100/Mathf.Max(speed, .5f*f.Like), under = m == null ? 0 : m.Under/tall*100;
                    t.AppendLine(string.Join(";", who, name, g.Legs, N(g.Build), N(speed), N(share), N(under), m == null ? "" : m.Steps.ToString("0"), m == null ? "" : m.Body.ToString("0"), N(tilt), N(seconds), first == null ? "" : N(first.Slide*100/Mathf.Max(speed, .5f*f.Like))));
                    if (g.Legs > 0 && steady && share > (name == "aim r" || name == "aim b" || name == "crouch" ? 8 : 5)) slip += $" {who} {name} {share:0.0}";
                    if (g.Legs > 0 && steady && under > 1.2f) deep += $" {who} {name} {under:0.0}";
                    if (g.Legs == 0 && (name == "stop" || name == "blow") && tilt < 2) stiff += $" {who} {name} {tilt:0.0}";
                    f.Gone();
                    yield return null;
                }
            }
            Table("bodies", t);
            Check("bodies without joints, head, hands or feet play everything without an error"+broke, broke == "");
            Check("no body gets joints it does not have, and every place on it can be looked at"+stolen, stolen == "");
            Check("feet of two, four, six and eight legs hold: at most 5 % ahead, 8 % otherwise"+slip, slip == "");
            Check("no foot goes deeper than 1.2 % of a leg into level ground"+deep, deep == "");
            Check("bodies without legs lean when they brake and stagger from a blow"+stiff, stiff == "");
            Destroy(stage.gameObject);
        }
    }
}
#endif
