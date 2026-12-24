#if !NEXUS_SIM
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// A stage high above the city where figures are moved by a script instead of the player: level floor, ramps, stairs, rough ground.
    /// Part "stride" measures feet and joints of every way of moving and judges them, part "strips" draws picture strips of the same scenes or of single clips.
    /// Without a new build: -nexus-strips (file) names what to draw, -nexus-gaits (file) changes numbers of a way of moving ("heavy.Cadence = 0.9").
    /// </summary>
    public sealed partial class Walkthrough
    {
        // ---------------------------------------------------------------- stage
        static readonly Vector3 stageAt = new Vector3(0, 640, 0);
        static readonly string[] grounds = { "flat", "up", "down", "stairs", "descend", "rough", "gym" };
        /// <summary>"plain" lies above the others and is as wide as a giant needs: a sprint of fifty metres of body goes on for more than a kilometre.</summary>
        static Vector3 Ground0(string kind) => kind == "plain" ? stageAt+Vector3.up*200 : stageAt+Vector3.right*(Array.IndexOf(grounds, kind)*60);
        Transform stage;
        void Stage()
        {
            stage = new GameObject("Motion stage").transform;
            var grey = Kit.Mat("concrete");
            var dark = Kit.Mat("concrete_dark");
            void Block(Vector3 at, Vector3 size, Quaternion q, bool line = false)
            {
                var g = GameObject.CreatePrimitive(PrimitiveType.Cube);
                g.transform.SetParent(stage, false);
                g.transform.SetPositionAndRotation(at, q);
                g.transform.localScale = size;
                g.GetComponent<Renderer>().sharedMaterial = line ? dark : grey;
                if (line) Destroy(g.GetComponent<Collider>());
            }
            // Lines every half metre, so that a sliding foot can be seen.
            void Lines(Vector3 o, Quaternion q, float from, float to) { for (float z = from; z <= to; z += .5f) Block(o+q*new Vector3(0, .001f, z), new Vector3(6, .004f, .03f), q, true); }
            Vector3 p = Ground0("flat");
            Block(p+Vector3.down*.5f, new Vector3(50, 1, 400), Quaternion.identity);
            Lines(p, Quaternion.identity, -20, 60);
            for (int i = -6; i <= 6; i++) Block(p+new Vector3(i*.5f, .001f, 20), new Vector3(.03f, .004f, 80), Quaternion.identity, true);
            foreach (var (n, a) in new[] { ("up", -18f), ("down", 18f) })
            {
                var q = Quaternion.Euler(a, 0, 0);
                p = Ground0(n);
                Block(p+q*Vector3.down*.5f, new Vector3(6, 1, 90), q);
                Lines(p, q, -10, 40);
            }
            p = Ground0("stairs");
            Block(p+Vector3.down*.5f, new Vector3(6, 1, 20), Quaternion.identity);
            for (int i = 0; i < 110; i++) Block(p+new Vector3(0, .16f*(i+1)-1, 1.35f+.30f*i), new Vector3(6, 2, .3f), Quaternion.identity);
            p = Ground0("descend");
            Block(p+new Vector3(0, -.5f, -8.8f), new Vector3(6, 1, 20), Quaternion.identity);
            for (int i = 0; i < 110; i++) Block(p+new Vector3(0, -.16f*(i+1)-1, 1.35f+.30f*i), new Vector3(6, 2, .3f), Quaternion.identity);
            p = Ground0("rough");
            var r = new System.Random(5);
            for (int x = -4; x < 5; x++)
                for (int z = -4; z < 50; z++)
                {
                    float h = (float)r.NextDouble()*.12f;
                    Block(p+new Vector3(x*.45f, h-.5f, z*.45f), new Vector3(.45f, 1, .45f), Quaternion.Euler((float)r.NextDouble()*12-6, 0, (float)r.NextDouble()*12-6));
                }
            // Things to climb, to run along and to swing to.
            p = Ground0("gym");
            Block(p+new Vector3(0, -.5f, 40), new Vector3(24, 1, 120), Quaternion.identity);
            Lines(p, Quaternion.identity, -10, 40);
            Block(p+new Vector3(0, 1.05f, 12.5f), new Vector3(5, 2.1f, 3), Quaternion.identity);
            Block(p+new Vector3(-6, .5f, 12.5f), new Vector3(4, 1, 1.2f), Quaternion.identity);
            Block(p+new Vector3(8, 4, 24), new Vector3(1, 8, 36), Quaternion.identity);
            Block(p+new Vector3(0, 8, 64), new Vector3(8, 4, 8), Quaternion.identity);
            Physics.SyncTransforms();
        }
        /// <summary>Film scenes that were missing until 0.2.4: climbing, vaulting, wall run, grapple, blows from four sides, defeat. They follow the old scenes, so those stay picture for picture comparable.</summary>
        IEnumerator Gym(string name, Form form)
        {
            var h = Game.Hero;
            Vector3 p = Ground0("gym");
            reelYaw = 0;
            IEnumerator At(Vector3 o, float yaw = 0)
            {
                Controls.LetGo();
                Time.captureFramerate = 0;
                h.Teleport(p+o+Vector3.up*.05f, yaw);
                Cam.Yaw = yaw;
                Cam.Pitch = 5;
                yield return new WaitForSeconds(.4f);
                Time.captureFramerate = 30;
                for (int k = 0; k < was.Length; k++) was[k] = h.Rig.T[k].localRotation;
            }
            IEnumerator Act(string n, float s, Vector2 move, string press = null, float angle = 65, float far = 4.6f)
            {
                cuts.AppendLine($"{name} {n};{film}");
                Controls.AutoMove = move;
                if (press != null) Controls.Press(press);
                yield return Roll(name+" "+n, s, angle, far);
            }
            yield return At(new Vector3(0, 0, 8.6f));
            yield return Act("climb run up", .32f, Vector2.up, null, 112);   // From behind, otherwise the block stands in the picture.
            int climbs = h.Climbs;
            yield return Act("climb", 1.4f, Vector2.up, "jump", 112);
            Check($"{name} climbs the wall of the gym", h.Climbs > climbs);
            yield return At(new Vector3(-6, 0, 5));
            Controls.Keep("boost", true);
            yield return Act("vault", 1.6f, Vector2.up);
            yield return At(new Vector3(6.6f, 0, 8), 6);
            Controls.Keep("boost", true);
            yield return Act("wall run up", .7f, Vector2.up, null, -65, 5.5f);
            yield return Act("wall run", 1.7f, Vector2.up, "jump", -65, 5.5f);
            yield return At(new Vector3(0, 0, 38));
            Cam.Face(p+new Vector3(0, 9.4f, 60)-Cam.Position);
            int hooks = h.Hooks;
            yield return Act("grapple", 1.9f, Vector2.zero, "grapple", 75, 7);
            Check($"{name} swings to the platform", h.Hooks > hooks);
            yield return At(new Vector3(0, 0, 0));
            Game.God = false;
            foreach (var (n, d) in new[] { ("front", Vector3.back), ("right", Vector3.left), ("back", Vector3.forward), ("left", Vector3.right) })
            {
                h.Invulnerable = 0;
                h.Take(new Hit { Damage = 24, Dir = d, Kind = Element.Kinetic, Point = h.Center-d*.3f });
                yield return Act("blow from the "+n, .7f, Vector2.zero, null, 35, 3.6f);
                h.Health = h.MaxHealth;
            }
            if (form == Form.Civilian)
            {
                h.Invulnerable = 0;
                h.Take(new Hit { Damage = 5000, Dir = Vector3.back, Kind = Element.Kinetic, Point = h.Center });
                yield return Act("defeat", 2.2f, Vector2.zero, null, 50, 4);
                Time.captureFramerate = 0;
                yield return Until(() => !h.Dead, 8);
                yield return Wait(.5f);
            }
            Game.God = true;
            Controls.LetGo();
        }
        static float Level(Vector3 p) => Physics.Raycast(p+Vector3.up*.6f, Vector3.down, out var h, 4, L.Solid, QueryTriggerInteraction.Ignore) ? h.point.y : p.y-9;

        // ---------------------------------------------------------------- figures
        sealed class Figure
        {
            public Transform Root;
            public Rig Rig;
            /// <summary>All speeds of the scenes times this, for bodies that are smaller or larger than people.</summary>
            public float Like = 1;
            public void Gone() => Destroy(Root.gameObject);
        }
        static readonly Dictionary<string, string> usual = new Dictionary<string, string> { ["juno"] = "light", ["halcyon"] = "grace", ["basalt"] = "heavy", ["trooper_a"] = "fighter", ["trooper_b"] = "knight", ["cindermail"] = "heavy" };
        /// <summary>"basalt" moves like Basalt, "basalt:golem" puts another way of moving on the same body.</summary>
        static Figure Puppet(string who)
        {
            var w = who.Split(':');
            if (w[0] == "made") return Stranger(w[1]);
            var f = new Figure { Root = new GameObject("figure "+who).transform };
            bool suit = w[0] == "halcyon" || w[0] == "basalt";
            var m = Kit.Spawn("heroes/"+(suit ? "juno" : w[0]), f.Root);
            f.Rig = Rig.On(m, Gaits.Get(w.Length > 1 ? w[1] : usual.TryGetValue(w[0], out var g) ? g : "human"));
            f.Rig.Close = true;
            if (!suit) return f;
            m.Show(false);
            f.Rig.Adopt(Kit.Spawn("heroes/"+w[0], f.Root, Looks.Suit(0, 0)));
            return f;
        }

        // ---------------------------------------------------------------- scenes
        struct Want { public Vector3 V; public float Yaw, Hit, Drop; public bool Face, Hold, Low; public string Do, Play; }
        sealed class Scene_
        {
            public string World = "flat";
            /// <summary>Seconds that count, greatest change of speed, seconds before the count begins.</summary>
            public float Length = 4, Rate = 40, Start;
            public Func<float, Want> Script;
        }
        static Scene_ Steady(float speed, float angle, bool aim, bool low = false, string world = "flat")
        {
            Vector3 v = Quaternion.Euler(0, angle, 0)*Vector3.forward*speed;
            return new Scene_ { World = world, Length = world == "flat" ? 5 : 3.5f, Rate = 60, Start = 1.5f, Script = t => new Want { V = v, Face = aim, Hold = aim && !low, Low = low } };
        }
        static readonly Dictionary<string, Func<Scene_>> scenes = new Dictionary<string, Func<Scene_>>
        {
            ["slow"] = () => Steady(.9f, 0, false), ["walk"] = () => Steady(1.6f, 0, false), ["brisk"] = () => Steady(2.4f, 0, false), ["jog"] = () => Steady(3.6f, 0, false),
            ["run"] = () => Steady(5.2f, 0, false), ["sprint"] = () => Steady(8.6f, 0, false), ["suit run"] = () => Steady(6.6f, 0, false), ["suit sprint"] = () => Steady(12.5f, 0, false),
            ["aim f"] = () => Steady(3.4f, 0, true), ["aim fr"] = () => Steady(3.4f, 45, true), ["aim r"] = () => Steady(3.4f, 90, true), ["aim br"] = () => Steady(3.4f, 135, true),
            ["aim b"] = () => Steady(3.4f, 180, true), ["aim bl"] = () => Steady(3.4f, -135, true), ["aim l"] = () => Steady(3.4f, -90, true), ["aim fl"] = () => Steady(3.4f, -45, true),
            ["slow aim f"] = () => Steady(1.2f, 0, true), ["slow aim r"] = () => Steady(1.2f, 90, true), ["slow aim b"] = () => Steady(1.2f, 180, true), ["slow aim l"] = () => Steady(1.2f, -90, true),
            ["crouch"] = () => Steady(2.4f, 0, true, true), ["crouch r"] = () => Steady(2.4f, 90, true, true), ["crouch b"] = () => Steady(2.4f, 180, true, true),
            ["up"] = () => Steady(3, 0, false, false, "up"), ["down"] = () => Steady(3, 0, false, false, "down"), ["stairs"] = () => Steady(2.4f, 0, false, false, "stairs"),
            ["descend"] = () => Steady(2.4f, 0, false, false, "descend"), ["rough"] = () => Steady(2.4f, 0, false, false, "rough"), ["run up stairs"] = () => Steady(5.2f, 0, false, false, "stairs"),
            ["start"] = () => new Scene_ { Length = 1.6f, Rate = 58, Script = t => new Want { V = t > .3f ? Vector3.forward*5.2f : Vector3.zero } },
            ["stop"] = () => new Scene_ { Length = 2.2f, Start = .8f, Rate = 34, Script = t => new Want { V = t < 1.5f ? Vector3.forward*5.2f : Vector3.zero } },
            ["halt"] = () => new Scene_ { Length = 2.2f, Start = .8f, Script = t => new Want { V = t < 1.5f ? Vector3.forward*8.6f : Vector3.zero } },
            ["pivot"] = () => new Scene_ { Length = 2.2f, Start = .8f, Script = t => new Want { V = t < 1.5f ? Vector3.forward*5.2f : Vector3.back*5.2f } },
            ["corner"] = () => new Scene_ { Length = 2.2f, Start = .8f, Rate = 50, Script = t => new Want { V = t < 1.5f ? Vector3.forward*5.2f : Vector3.right*5.2f } },
            ["curve"] = () => new Scene_ { Length = 3.2f, Start = .8f, Rate = 60, Script = t => new Want { V = Quaternion.Euler(0, Mathf.Max(0, t-1)*150, 0)*Vector3.forward*5.2f } },
            ["strafe"] = () => new Scene_ { Length = 3.6f, Start = .6f, Rate = 50, Script = t => new Want { V = ((int)(t/.8f)%2 == 0 ? Vector3.right : Vector3.left)*3.4f, Face = true, Hold = true } },
            ["turn"] = () => new Scene_ { Length = 3, Script = t => new Want { Face = true, Yaw = t < .4f ? 0 : 90 } },
            ["turn about"] = () => new Scene_ { Length = 3, Script = t => new Want { Face = true, Yaw = t < .4f ? 0 : 175 } },
            ["spin"] = () => new Scene_ { Length = 4, Script = t => new Want { Face = true, Hold = true, Yaw = t*90 } },
            ["stand"] = () => new Scene_ { Length = 8, Script = t => default },
            ["speeds"] = () => new Scene_ { Length = 8, Rate = 4, Script = t => new Want { V = Vector3.forward*(t < 5 ? 12 : .3f) } },
            ["blow"] = () => new Scene_ { Length = 2, Script = t => new Want { Hit = t > .5f && t < .515f ? 1 : 0 } },
            ["blow running"] = () => new Scene_ { Length = 2, Start = .5f, Rate = 60, Script = t => new Want { V = Vector3.forward*5.2f, Hit = t > 1 && t < 1.015f ? 1 : 0 } },
            ["fall 5"] = () => new Scene_ { Length = 1.6f, Script = t => new Want { Drop = t > .3f && t < .315f ? 5 : 0 } },
            ["fall 12"] = () => new Scene_ { Length = 1.6f, Script = t => new Want { Drop = t > .3f && t < .315f ? 12 : 0 } },
            ["shoot running"] = () => new Scene_ { Length = 2, Start = .5f, Rate = 60, Script = t => new Want { V = Vector3.forward*3.4f, Do = t > 1 && t < 1.015f ? "melee_1" : null } },
        };
        static readonly string[] straight = { "slow", "walk", "brisk", "jog", "run", "sprint", "suit run", "suit sprint" };
        static readonly string[] changes = { "start", "stop", "halt", "pivot", "corner", "curve", "strafe", "turn", "turn about", "spin", "speeds" };

        sealed class Play_
        {
            public readonly Figure F;
            public Vector3 P, V;
            public float Yaw, T, YawV;
            readonly Scene_ s;
            readonly Vector3 origin;
            const float dt = 1/60f;
            public Play_(Figure f, Scene_ scene)
            {
                F = f;
                s = scene;
                origin = P = Ground0(s.World);
                var w = s.Script(0);
                if (s.Start > 0) V = w.V*F.Like;
                Put();
            }
            void Put()
            {
                // The strip of floor is not endless: far out the figure goes on at the start, on the same lines.
                P.y = Level(P);
                F.Root.SetPositionAndRotation(P, Quaternion.Euler(0, Yaw, 0));
            }
            public void Step()
            {
                var w = s.Script(T);
                w.V *= F.Like;
                var g = F.Rig.Gait;
                T += dt;
                V = Vector3.MoveTowards(V, w.V, s.Rate*F.Like*dt);
                Vector3 d = w.V.sqrMagnitude > .1f ? w.V : V;
                float want = w.Face ? w.Yaw : d.sqrMagnitude > .1f ? Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg : Yaw;
                F.Rig.Look = Mathf.DeltaAngle(Yaw, want)*.8f;
                Yaw = Rig.Turn(Yaw, want, ref YawV, g, dt);
                P += V*dt;
                Put();
                Vector3 l = Quaternion.Euler(0, -Yaw, 0)*V;
                F.Rig.LocalVelocity = l;
                if (w.Do != null) F.Rig.Do(w.Do);
                if (w.Hit > 0) F.Rig.Jolt(Vector3.back, w.Hit);
                if (w.Drop > 0) F.Rig.Impact(w.Drop);
                F.Rig.Hold(w.Hold ? "aim_rifle" : null, 1, .1f);
                if (l.magnitude > .15f*F.Like) F.Rig.Go(l, w.Face, w.Low);
                else F.Rig.Play(w.Low ? "crouch" : g.Idle, .3f);
                F.Rig.Tick(dt);
            }
        }

        // ---------------------------------------------------------------- numbers from files
        void Tune()
        {
            string f = Argument("-nexus-gaits");
            if (f == null || !File.Exists(f)) return;
            foreach (var line in File.ReadAllLines(f))
            {
                var p = line.Split('#')[0].Split('=', '.');
                int cut = line.IndexOf('.'), eq = line.IndexOf('=');
                if (cut < 0 || eq < cut || line.StartsWith("#")) continue;
                var g = Gaits.Get(line.Substring(0, cut).Trim());
                var field = typeof(GaitDef).GetField(line.Substring(cut+1, eq-cut-1).Trim());
                if (field == null) { log.AppendLine("  unknown number "+line); continue; }
                string v = line.Substring(eq+1).Trim();
                field.SetValue(g, field.FieldType == typeof(string) ? v : (object)float.Parse(v, CultureInfo.InvariantCulture));
            }
        }

        // ---------------------------------------------------------------- measuring
        IEnumerator Stride_()
        {
            Tune();
            Stage();
            yield return null;
            var t = new StringBuilder("body;scene;speed m/s;slide %;slide cm/s;longest slide cm;at s;under ground cm;at s;floats cm;steps per minute;in the air %;hip range cm;hip height cm;heading deg/s;joint peak deg/s;joint;at s\n");
            var all = new Dictionary<(string, string), FootMeter>();
            string bad = "", wide = "", deep = "", spun = "", pace_ = "", jerk = "";
            foreach (var who in new[] { "juno", "halcyon", "basalt", "trooper_a", "trooper_b", "citizen_a" })
            {
                foreach (var name in scenes.Keys)
                {
                    var f = Puppet(who);
                    var s = scenes[name]();
                    var r = new Play_(f, s);
                    while (r.T < s.Start) r.Step();
                    var m = new FootMeter(f.Rig, Level);
                    float speed = 0;
                    int n = 0;
                    while (r.T < s.Start+s.Length) { r.Step(); m.Sample(1/60f); speed += r.V.magnitude; n++; }
                    speed /= n;
                    all[(who, name)] = m;
                    float share = m.Slide*100/Mathf.Max(speed, .5f);
                    t.AppendLine(string.Join(";", who, name, N(speed), N(share), N(m.Slide*100), N(m.Longest*100), N(m.LongestTime), N(m.Under*100), N(m.UnderTime), N(m.Hover*100), m.Steps.ToString("0"), N(m.Air*100), N(m.Bob*100), N(m.HipMean*100), m.Heading.ToString("0"), m.Peak.ToString("0"), m.PeakBone, N(m.PeakTime)));
                    string at = $" {who} {name}";
                    if (straight.Contains(name)) { if (share > 5) bad += $"{at} {share:0.0}"; }
                    else if (!changes.Contains(name) && s.Script(s.Start).V.sqrMagnitude > 1 && share > 8) wide += $"{at} {share:0.0}";
                    if (m.Under > .01f) { deep += $"{at} {m.Under*100:0.0}"; log.AppendLine($"  deep{at}: {m.UnderWhat}"); }
                    if (m.Heading > 720) spun += $"{at} {m.Heading:0}";
                    if (straight.Contains(name))
                    {
                        float want = Nexus.Stride.StepsPerMinute(Nexus.Stride.Of(f.Rig.Gait, speed, Nexus.Stride.Leg));
                        if (Mathf.Abs(m.Steps/want-1) > .06f) { pace_ += $"{at} {m.Steps:0} instead of {want:0}"; log.AppendLine($"  landings of{at}: {m.Beats}"); }
                    }
                    f.Gone();
                    yield return null;
                }
                // A change may not throw a joint faster than the movements it connects.
                float calm = Mathf.Max(all[(who, "run")].Peak, all[(who, "sprint")].Peak)*1.25f;
                foreach (var name in changes) if (all[(who, name)].Peak > calm) Again(who, name);
                foreach (var name in changes) if (all[(who, name)].Peak > calm) jerk += $" {who} {name} {all[(who, name)].Peak:0} ({all[(who, name)].PeakBone}), run and sprint {calm/1.25f:0}";
            }
            // The scenes are the same every time, so the second look sees the same fault.
            void Again(string who, string name)
            {
                var f = Puppet(who);
                var s = scenes[name]();
                var r = new Play_(f, s);
                while (r.T < s.Start) r.Step();
                var m = new FootMeter(f.Rig, Level) { Curious = true };
                while (r.T < s.Start+s.Length) { r.Step(); m.Sample(1/60f); }
                log.AppendLine($"  {who} {name}: {m.PeakBone} {m.Peak:0} degrees per second at {m.PeakTime:0.00} s{m.PeakWhat}");
                f.Gone();
            }
            Table("stride", t);
            Check("straight ahead the feet slide at most 5 % of the speed"+bad, bad == "");
            Check("sideways, aiming, crouched and on slopes the feet slide at most 8 %"+wide, wide == "");
            Check("no foot goes more than 1 cm into the ground"+deep, deep == "");
            Check("no body turns faster than 720 degrees per second"+spun, spun == "");
            Check("steps per minute fit the speed and the length of the leg"+pace_, pace_ == "");
            Check("starting, stopping and turning never throw a joint"+jerk, jerk == "");
            FootMeter J(string w, string s) => all[(w, s)];
            Check($"Basalt takes fewer and heavier steps than Juno at the same speed ({J("basalt", "run").Steps:0} and {J("juno", "run").Steps:0} per minute, hips {J("basalt", "run").HipMean*100:0} and {J("juno", "run").HipMean*100:0} cm)", J("basalt", "run").Steps < J("juno", "run").Steps*.88f && J("basalt", "run").HipMean < J("juno", "run").HipMean-.02f);
            Check($"Halcyon stays in the air longer than Basalt ({J("halcyon", "run").Air*100:0} % and {J("basalt", "run").Air*100:0} %)", J("halcyon", "run").Air > J("basalt", "run").Air+.05f);
            Check($"standing figures do not take steps ({J("juno", "stand").Landings+J("basalt", "stand").Landings+J("halcyon", "stand").Landings} landings)", J("juno", "stand").Slide < .005f && J("basalt", "stand").Slide < .005f);
            yield return Price();
            Destroy(stage.gameObject);
        }
        /// <summary>What a figure costs: time of the whole rig per frame and memory, near, at middle distance and far away.</summary>
        IEnumerator Price()
        {
            var c = new StringBuilder("distance m;detail;microseconds per figure and frame;bytes per figure and frame\n");
            float leak = 0;
            foreach (float far in new[] { 8f, 30, 90 })
            {
                var f = Puppet("trooper_a");
                f.Rig.Close = false;
                // In front of the camera of the hero, at this distance, on real ground: the feet have something to look for.
                Vector3 p = Cam.Position+Vector3.forward*far;
                p.y = Level(new Vector3(p.x, Cam.Position.y, p.z));
                float turn = 0;
                // Runs in a circle of two metres, so that the distance stays the same.
                void Run(int n) { for (int i = 0; i < n; i++) { turn += 3.16f/2/60; var q = Quaternion.Euler(0, turn*Mathf.Rad2Deg, 0); f.Root.SetPositionAndRotation(p+q*Vector3.left*2, q); f.Rig.Go(new Vector3(0, 0, 3.16f)); f.Rig.Tick(1/60f); } }
                Run(120);
                yield return null;
                GC.Collect();
                int before = GC.CollectionCount(0);
                long memory = GC.GetTotalMemory(false);
                var w = System.Diagnostics.Stopwatch.StartNew();
                const int n = 3000;
                Run(n);
                w.Stop();
                float bytes = GC.CollectionCount(0) > before ? 9999 : (GC.GetTotalMemory(false)-memory)/(float)n;
                leak = Mathf.Max(leak, bytes);
                c.AppendLine(string.Join(";", far.ToString("0"), f.Rig.Detail, N((float)w.Elapsed.TotalMilliseconds*1000/n), N(bytes)));
                f.Gone();
                yield return null;
            }
            Table("price", c);
            Check($"a moving figure needs no memory per frame ({leak:0.0} bytes)", leak < 16);
        }

        // ---------------------------------------------------------------- pictures
        const string usualStrips = @"
steps; juno; walk
steps; halcyon; walk
steps; basalt; walk
steps; juno; run
steps; halcyon; suit run
steps; basalt; run
steps; juno; sprint
steps; halcyon; suit sprint
steps; basalt; suit run
aim; juno; aim f
aim; juno; aim fr
aim; juno; aim r; yaw=20
aim; juno; aim b
aim; juno; aim bl
aim; basalt; aim r; yaw=20
aim; juno; crouch
aim; juno; crouch r; yaw=20
ground; juno; up; tall=2.6
ground; juno; down; tall=2.6
ground; juno; stairs; tall=2.6
ground; juno; descend; tall=2.6
ground; juno; rough
ground; basalt; stairs; tall=2.6
change; juno; start; from=.3; to=1.2; fix
change; juno; stop; from=1.5; to=2.4; fix
change; juno; pivot; from=1.45; to=2.35; fix
change; basalt; pivot; from=1.45; to=2.35; fix
change; juno; corner; from=1.4; to=2.2; fix
change; juno; turn; from=.4; to=1.2; yaw=30; fix
change; juno; blow; from=.45; to=1.2
change; juno; fall 12; from=.25; to=1.1
change; basalt; fall 12; from=.25; to=1.1
families; juno:human; run
families; juno:fighter; run
families; juno:acrobat; run
families; juno:swift; run
families; juno:robot; run
families; juno:mage; run
families; juno:knight; run
families; juno:golem; run
families; juno:mystic; run
families; juno:float; run
idle; juno; clip:idle_light; yaw=25
idle; halcyon; clip:idle_grace; yaw=25
idle; basalt; clip:idle_heavy; yaw=25
";
        const string strangeStrips = @"
bodies; made:cube; stop; from=1.3; to=2.4
bodies; made:cloud; run
bodies; made:worm; walk
bodies; made:torso; run
bodies; made:dog; walk
bodies; made:dog; run
bodies; made:spider; run; tall=.6; up=.12
bodies; made:beetle; walk; tall=5; up=1.2
bodies; made:giant; walk; tall=60; up=26
";
        /// <summary>Lines "sheet; figure; scene or clip:name; option=value ..." with the options from, to, yaw, pitch, tall, up, fix, feet. Without a time a scene shows one step cycle.</summary>
        IEnumerator Strips()
        {
            Tune();
            Stage();
            yield return Bright(stageAt, 11);
            Game.Hero.Teleport(Ground0("gym")+new Vector3(0, .05f, -12), 0);
            const int columns = 9;
            Eye(280, 380, 16);
            string file = Argument("-nexus-strips");
            var lines = (file != null && File.Exists(file) ? File.ReadAllText(file) : usualStrips+strangeStrips).Split('\n').Select(l => l.Trim()).Where(l => l != "" && l[0] != '#').Select(l => l.Split(';').Select(x => x.Trim()).ToArray()).ToList();
            foreach (var group in lines.GroupBy(l => l[0]))
            {
                var rows = group.ToList();
                var sheet = new Sheet(columns, rows.Count, 280, 380);
                var names = new StringBuilder();
                for (int y = 0; y < rows.Count; y++)
                {
                    var l = rows[y];
                    float Opt(string k, float d) { foreach (var x in l) if (x.StartsWith(k+"=")) return float.Parse(x.Substring(k.Length+1), CultureInfo.InvariantCulture); return d; }
                    var f = Puppet(l[1]);
                    float tall = Opt("tall", 2.15f), yaw = Opt("yaw", 90), pitch = Opt("pitch", 5), mid = Opt("up", .95f);
                    bool still = l.Contains("fix");
                    IEnumerator Shoot(int x, float turn)
                    {
                        Vector3 c = f.Root.position+Vector3.up*mid;
                        Stand(c+Quaternion.Euler(-pitch, turn+yaw, 0)*Vector3.forward*(tall*.5f/Mathf.Tan(8*Mathf.Deg2Rad)), c);
                        yield return Snap();
                        sheet.Put(x, y, cell);
                    }
                    if (l[2].StartsWith("clip:"))
                    {
                        string n = l[2].Substring(5);
                        var c = f.Rig.Bank.Get(n, f.Rig.Gait.Set);
                        if (c == null) { log.AppendLine("  no clip "+n); names.AppendLine(n+" is missing"); f.Gone(); continue; }
                        names.AppendLine($"{l[1]}  {c.name}  {N(c.Length)} s");
                        f.Root.position = Ground0("flat");
                        f.Rig.Feet = l.Contains("feet");
                        f.Rig.Play(n, 0);
                        float t = 0, end = Opt("to", c.loop ? c.Length*(columns-1f)/columns : c.Length), from = Opt("from", 0);
                        for (int x = 0; x < columns; x++)
                        {
                            float to = Mathf.Max(.0005f, from+(end-from)*x/(columns-1));
                            while (t < to-1e-4f) { float d = Mathf.Min(1/60f, to-t); f.Rig.Tick(d); t += d; }
                            yield return Shoot(x, 0);
                        }
                    }
                    else
                    {
                        var s = scenes[l[2]]();
                        var r = new Play_(f, s);
                        float from = Opt("from", s.Start), to = Opt("to", -1);
                        while (r.T < from) r.Step();
                        if (to < 0)
                        {
                            do r.Step(); while (f.Rig.Walking && f.Rig.Phase > .05f);
                            from = r.T;
                            to = r.T+(f.Rig.Walking && f.Rig.Cadence > 0 ? 120/f.Rig.Cadence : 2)*(columns-1f)/columns;
                        }
                        names.AppendLine($"{l[1]}  {l[2]}  {N(r.V.magnitude)} m/s  {to-from:0.00} s");
                        for (int x = 0; x < columns; x++)
                        {
                            while (r.T < from+(to-from)*x/(columns-1)-.004f) r.Step();
                            yield return Shoot(x, still ? 0 : r.Yaw);
                        }
                    }
                    f.Gone();
                }
                sheet.Save("strip_"+group.Key);
                File.WriteAllText(Path.Combine(outDir, "strip_"+group.Key+".txt"), names.ToString());
            }
            Destroy(stage.gameObject);
            Check($"{lines.Count} strips were drawn", lines.Count > 0);
        }
    }
}
#endif
