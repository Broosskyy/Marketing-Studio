using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Bots for the campaign: chapter2 to chapter6, sidequests, campaign and replay. They press the same buttons as a player: talk, answer, drive, shoot, turn mirrors
    /// and shove blocks. Where a bot is too clumsy to reach a spot it is moved there; the report counts these lifts.
    /// </summary>
    public sealed partial class Walkthrough
    {
        /// <summary>Answers the bot gives. Anything not listed gets the first option.</summary>
        readonly Dictionary<string, string> answers = new Dictionary<string, string>();
        readonly HashSet<string> asked = new HashSet<string>();
        int lifts;
        static Campaign C => Director.C;
        static MissionRun Now => Director.Run;
        static string Step => Now?.Step?.Id;
        static Hero H => Game.Hero;

        IEnumerator StoryPart(string p)
        {
            switch (p)
            {
                case "chapter2": return Single(2);
                case "chapter3": return Single(3);
                case "chapter4": return Single(4);
                case "chapter5": return Single(5);
                case "chapter6": return Single(6);
                case "sidequests": return SideQuests();
                case "campaign": return WholeCampaign();
                case "replay": return Replay();
                default: return null;
            }
        }

        // ---- tools
        IEnumerator Listener()
        {
            while (true)
            {
                if (Conversation.Active && !Game.Paused)
                {
                    var q = Conversation.Asking;
                    if (q != null)
                    {
                        asked.Add(q.Id);
                        yield return Wait(.5f);
                        if (Conversation.Asking != q) continue;
                        string want = answers.TryGetValue(q.Id, out var a) ? a : q.Options[0].Id;
                        if (want != "timeout") Controls.Press("skill"+(1+Mathf.Max(0, Array.FindIndex(q.Options, o => o.Id == want))));
                        else yield return Until(() => Conversation.Asking != q, 40);
                        yield return Wait(.2f);
                    }
                    else
                    {
                        yield return Wait(.35f);
                        if (Conversation.Active && Conversation.Asking == null) Controls.Press("use");
                    }
                }
                yield return null;
            }
        }
        /// <summary>Everything before a chapter counts as done, with the given answers.</summary>
        void Before(int chapter)
        {
            for (int i = 1; i < chapter; i++) C.Pass("ch"+i);
            foreach (var a in answers) if (a.Key.StartsWith("ch") && a.Key[2]-'0' < chapter) C.Choose(a.Key, a.Value);
            if (chapter > 4) Game.Profile.Raise(Campaign.Ascend);
        }
        void Lift(Vector3 p, float yaw = 0)
        {
            lifts++;
            if (Vehicle.Now) Vehicle.Now.Exit();
            H.Teleport(p+Vector3.up*.1f, yaw);
        }
        /// <summary>Goes to a point: flies when it is far, walks the rest.</summary>
        IEnumerator Go(Vector3 p, float near = 2, float max = 30)
        {
            if (H.Armored && (H.transform.position-p).magnitude > 14)
            {
                yield return Fly(p+Vector3.up*6, 5, max, 2.5f);
                if (H.Flying) Controls.Press("fly");
                yield return Until(() => H.Grounded, 5);
            }
            yield return Stroll(p, near, 8);
            if ((H.transform.position-p).magnitude > near+1.6f) Lift(Places.Free(p, 3));
        }
        IEnumerator Stroll(Vector3 p, float near, float max, bool hop = false)
        {
            float t = 0, still = 0;
            Vector3 was = H.transform.position;
            while (Kit.Flat(p-H.transform.position).magnitude > near && t < max)
            {
                float dt = Time.deltaTime;
                t += dt;
                Controls.Keep("boost", sprint);
                Cam.Yaw = Angle(Kit.Flat(p-H.transform.position));
                Cam.Pitch = 10;
                Controls.AutoMove = Vector2.up*Mathf.Clamp(Kit.Flat(p-H.transform.position).magnitude*.5f, .3f, 1);
                still = (H.transform.position-was).magnitude < 1.2f*dt ? still+dt : 0;
                was = H.transform.position;
                if (hop && H.Grounded && !Physics.Raycast(H.transform.position+Kit.Flat(p-H.transform.position).normalized*.7f+Vector3.up*.5f, Vector3.down, 1.2f, L.Solid, QueryTriggerInteraction.Ignore)) Controls.Press("jump");
                if (still > .35f)
                {
                    Controls.Press("jump");
                    still = 0;
                }
                yield return null;
            }
            sprint = false;
            Controls.LetGo();
        }
        bool sprint;
        /// <summary>Goes to a use point and presses the interact key.</summary>
        IEnumerator UseIt(string label, float max = 30)
        {
            Use u = null;
            yield return Until(() => (u = Use.All.FirstOrDefault(x => x.Label().StartsWith(label) && (x.When == null || x.When()))) != null, 8);
            if (u == null)
            {
                Check($"\"{label}\" is offered", false);
                yield break;
            }
            for (int i = 0; i < 3 && Use.All.Contains(u) && Use.Now != u; i++)
            {
                yield return Go(u.At+Vector3.down, Mathf.Min(1.6f, u.R*.6f), max);
                yield return Wait(.2f);
                if (Use.Now != u && !Conversation.Active) Lift(Places.Free(u.At+Vector3.down, Mathf.Max(1, u.R-1)));
                yield return Wait(.2f);
            }
            Check($"\"{label}\" can be used{(Use.Now == u ? "" : $" (offered instead: {Use.Now?.Label() ?? "nothing"}, {(u.At-H.Center).magnitude:0.0} m away, reach {u.R:0.0}, listed {Use.All.Contains(u)}, allowed {u.When == null || u.When()})")}", Use.Now == u);
            Controls.Press("use");
            yield return Wait(.3f);
        }
        IEnumerator StartMission(string id)
        {
            var m = CampaignScript.Get(id);
            Hud.Close();
            string s = m.Chapter > 0 ? $"Chapter {m.Chapter}:" : m.Title;
            yield return Wait(.6f);
            yield return UseIt(s);
            yield return Until(() => Now != null && Now.Mission == m, 3);
            Check($"{id} starts from its place in the city", Now != null && Now.Mission == m);
        }
        /// <summary>Every line of the result screen has a gap between the label on the left and the value on the right.</summary>
        static bool RowsFit()
        {
            var all = FindObjectsByType<UnityEngine.UI.Text>(FindObjectsSortMode.None);
            var labels = all.Where(x => x.name == "row_label").ToArray();
            var values = all.Where(x => x.name == "row_value").ToArray();
            return labels.Length > 0 && labels.Length == values.Length && labels.All(l =>
            {
                var v = values.FirstOrDefault(x => Mathf.Abs(x.rectTransform.anchoredPosition.y-l.rectTransform.anchoredPosition.y) < 1);
                return v && l.preferredWidth+v.preferredWidth+20 <= v.rectTransform.rect.width;
            });
        }
        IEnumerator EndMission(string id, float max = 40)
        {
            Debug.Log($"[walk] {id}: the bot was moved {lifts} times so far");
            yield return Until(() => C.Done(id) && Now == null && Hud.Blocking, max);
            Check($"{id} ends with a result", C.Done(id) && Now == null && Hud.Blocking);
            yield return Wait(1);
            Check($"{id}: no label of the result runs into its value", RowsFit());
            yield return Shot(id+"_summary");
            Hud.Close();
            yield return Wait(.5f);
            Check($"control returns after {id}", !Controls.Locked && !Cam.Directing);
        }
        /// <summary>Waits for a step. Fails the check when it does not come.</summary>
        IEnumerator StepIs(string id, float max)
        {
            yield return Until(() => Step == id, max);
            Check($"step {Now?.Mission.Id}/{id}", Step == id);
        }
        IEnumerator Fails(string what, Func<bool> back)
        {
            yield return Until(() => Now != null && Now.Failed, 60);
            Check(what+": the mission fails", Now != null && Now.Failed);
            yield return Until(() => Now != null && !Now.Failed && back(), 12);
            Check(what+": the checkpoint is loaded", Now != null && !Now.Failed && Now.Retries > 0 && back());
            yield return Wait(.5f);
        }
        void Begin()
        {
            asked.Clear();
            lifts = 0;
            StartCoroutine(Listener());
        }

        IEnumerator Single(int n)
        {
            Begin();
            Game.God = true;
            answers["ch2.teo"] = "trust";
            answers["ch2.fate"] = "free";
            answers["ch3.ledger"] = "torn";
            answers["ch4.engine"] = "stop";
            answers["ch5.help"] = "teo";
            answers["ch6.offer"] = "ask";
            answers["ch6.vane"] = "work";
            Before(n);
            yield return StartMission("ch"+n);
            yield return Chapter(n, n%2 == 0);
            yield return EndMission("ch"+n);
            if (n == 6) yield return FoldChosen();
        }
        IEnumerator Chapter(int n, bool fail) => n == 2 ? Chapter2(fail) : n == 3 ? Chapter3(!fail) : n == 4 ? Chapter4(fail) : n == 5 ? Chapter5() : Chapter6(fail);

        // ---- chapter two
        IEnumerator Chapter2(bool fail)
        {
            yield return StepIs("garage", 60);
            yield return Shot("ch2_garage");
            yield return UseIt("Look into locker 44");
            yield return Until(() => !Conversation.Active, 30);
            Check("the locker is optional and found", C.Deed("ch2.locker") && Step == "garage");
            yield return UseIt("Read the scanner");
            yield return StepIs("drive", 60);
            var car = Game.Car;
            yield return Go(car.transform.position+car.transform.right*-2.2f, 1.5f);
            Lift(Places.Free(car.transform.position-car.transform.right*2.3f, 2));
            yield return Wait(.3f);
            Controls.Press("use");
            yield return Until(() => Vehicle.Now == car, 4);
            Check("the car can be boarded", Vehicle.Now == car);
            var scene = (ReturnAddress)Director.Scene;
            yield return Drive(() => Step == "chase", 120, scene);
            yield return StepIs("chase", 2);
            if (fail)
            {
                Controls.LetGo();
                Controls.Keep("down", true);
                yield return Fails("losing the van", () => Step == "chase" && Vehicle.Now == car);
                Controls.LetGo();
            }
            Vector3 wet = car.transform.position;
            car.transform.position = car.B.position = new Vector3(wet.x, World.Water-2, wet.z);
            yield return null;
            yield return null;
            float off = Kit.Flat(World.Along(Places.Chase, World.Nearest(Places.Chase, wet), out _)-car.transform.position).magnitude;
            Check($"a car in the water comes back onto the road beside it ({off:0.0} m, height {car.transform.position.y:0.0})", off < 4 && car.transform.position.y > -1 && Vehicle.Now == car);
            StartCoroutine(Later("ch2_chase", 9));
            // Losing is part of the chase, so the bot may use the checkpoint like a player. Every lost attempt is written into the result.
            string lost = "";
            for (int tries = 0; tries < 3 && Step == "chase"; tries++)
            {
                float t = Time.time;
                yield return Drive(() => Step != "chase" || Now.Failed, 260, scene);
                lost += $", {Time.time-t:0} s";
                if (Now == null || !Now.Failed) break;
                lost += $" lost at {scene.Gap:0} m {(Vehicle.Now ? "out of reach" : "with a wrecked car")}, van {(scene.Target ? scene.Target.Ratio*100 : 0):0} %";
                yield return Until(() => Now != null && !Now.Failed && Step == "chase" && Vehicle.Now == car, 12);
            }
            Check($"the van is stopped (bot moved {lifts}{lost})", Step == "teo");
            yield return Until(() => Conversation.Active, 8);
            yield return Wait(1);
            yield return Shot("ch2_teo");
        }
        /// <summary>Stays with the parcel thief by its marker and leaves every other foe alone.</summary>
        IEnumerator Hunt(float max)
        {
            float t = 0;
            while (CityEvents.Now != null && t < max)
            {
                t += Time.deltaTime;
                var thief = CityEvents.I.Thief;
                if (!thief || H.Dead)
                {
                    Controls.LetGo();
                    yield return null;
                    continue;
                }
                if (!H.Flying) H.TakeOff();
                float d = (thief.Center-H.Center).magnitude;
                Vector3 to = d > 45 ? thief.Center+Vector3.up*10 : thief.Center;
                Aim(to);
                Controls.AutoMove = d > 14 ? Vector2.up : Vector2.zero;
                Controls.Keep("boost", d > 40);
                Controls.Keep("fire", d < 60);
                yield return null;
            }
            Controls.LetGo();
        }
        IEnumerator Drive(Func<bool> done, float max, ReturnAddress scene)
        {
            var car = Game.Car;
            var path = Places.Chase;
            float t = 0, stuck = 0, back = 0;
            Vector3 moved = car.transform.position;
            while (!done() && t < max)
            {
                t += Time.deltaTime;
                if (Vehicle.Now != car || !scene || !scene.Target)
                {
                    Controls.LetGo();
                    yield return null;
                    continue;
                }
                Vector3 p = car.transform.position;
                float at = World.Nearest(path, p), v = car.B.linearVelocity.magnitude, gap = scene.Gap;
                Vector3 to = World.Along(path, at+8+v*.5f, out _);
                World.Along(path, at+16+v*1.1f, out var ahead);
                Vector3 door = World.On("garage_door");
                if ((p-door).magnitude < 16 && p.x > door.x-5) to = door+Vector3.left*9;
                float want = Mathf.Lerp(58, 14, Mathf.InverseLerp(6, 60, Vector3.Angle(car.transform.forward, ahead)));
                if (gap < 24 && Vector3.Angle(car.transform.forward, scene.Target.Center-p) < 40)
                {
                    to = scene.Target.Center;
                    want = Mathf.Max(want, scene.Target.Speed+12);
                }
                Vector3 l = car.transform.InverseTransformPoint(to);
                float steer = Mathf.Atan2(l.x, l.z);
                back -= Time.deltaTime;
                if (back <= 0 && Mathf.Abs(steer) > 1.2f && v < 9) back = 1.6f;
                Controls.AutoMove = back > 0 ? new Vector2(-Mathf.Sign(steer), -1) : new Vector2(Mathf.Clamp(steer*2.4f, -1, 1), v < want ? 1 : v > want+5 ? -.8f : 0);
                Controls.Keep("boost", v > 12 && want > 36);
                if (gap < 24 && Step == "chase" && Time.frameCount%20 == 0) Controls.Press("skill3");
                moved = Kit.Damp(moved, p, 1, Time.deltaTime);
                stuck = v < 3 || (p-moved).magnitude < 1.5f ? stuck+Time.deltaTime : 0;
                if (stuck > 3)
                {
                    stuck = 0;
                    lifts++;
                    Vector3 q = World.Along(path, at+4, out var d);
                    car.Place(q+Vector3.up*.3f, Angle(d));
                }
                yield return null;
            }
            Controls.LetGo();
        }

        // ---- chapter three
        IEnumerator Chapter3(bool quiet)
        {
            var scene = (Customs)Director.Scene;
            yield return StepIs("gate", 5);
            yield return Shot("ch3_gate");
            if (quiet) yield return Sneak(scene);
            else
            {
                yield return Fly(Places.Spot("customs_yard")+Vector3.up*3, 6, 20);
                yield return Until(() => scene.Alarm, 15);
                Check($"flying into the yard raises the alarm{(scene.Alarm ? "" : $" (guards {scene.Guards.Count(x => x)}, most alert {scene.Guards.Where(x => x).Select(x => x.Notice).DefaultIfEmpty(0).Max():0.00}, nearest {scene.Guards.Where(x => x).Select(x => (x.transform.position-H.transform.position).magnitude).DefaultIfEmpty(0).Min():0} m)")}", scene.Alarm);
                StartCoroutine(Later("ch3_alarm", 4));
                yield return Fight(() => !scene.Alarm, 150);
                Check("the loud way clears the yard", !scene.Alarm && Step == "yard");
            }
            yield return StepIs("yard", 5);
            foreach (string w in new[] { "Cut the ropes", "Cut the ropes", "Cut the ropes", "Read the freight list" })
            {
                yield return UseIt(w);
                yield return Wait(.6f);
            }
            yield return StepIs("vault", 8);
            yield return UseIt("Open the vault");
            yield return Wait(1);
            yield return Shot("ch3_vault");
            yield return StepIs("out", 60);
            Check("quiet stays quiet", C.Deed("ch3.quiet") == quiet);
            if (!quiet) yield return Fight(() => Foe.All.Count == 0, 90);
            yield return Go(Places.Spot("customs_exit"), 4);
            yield return Until(() => Conversation.Active, 10);
        }
        /// <summary>Takes down every guard from behind. The bot is put behind each one, everything after that is the button.</summary>
        IEnumerator Sneak(Customs scene)
        {
            Controls.Keep("down", true);
            int tied = 0;
            for (int i = 0; i < 12 && scene.Guards.Count > 0 && !scene.Alarm; i++)
            {
                Guard g = scene.Guards.Where(x => x).OrderBy(x => scene.Guards.Count(o => o && o != x && Vector3.Angle(o.transform.forward, x.transform.position-o.transform.position) < 60 && (o.transform.position-x.transform.position).magnitude < 30)).First();
                Lift(g.transform.position-g.transform.forward*1.7f, Angle(g.transform.forward));
                yield return null;
                yield return null;
                Controls.Press("use");
                yield return Wait(.15f);
                if (g && g.Foe.Alive || scene.Alarm) Debug.Log($"[walk] guard {i}: offered {Use.Now?.Label() ?? "nothing"}, {(g ? $"{(g.transform.position-H.transform.position).magnitude:0.0} m away, notice {g.Notice:0.00}" : "gone")}, most alert {scene.Guards.Where(x => x).Select(x => x.Notice).DefaultIfEmpty(0).Max():0.00}, alarm {scene.Alarm}, hero speed {H.Velocity.magnitude:0.0}");
                if (g && g.Foe.Alive) continue;
                tied++;
            }
            Controls.LetGo();
            Check($"{tied} guards are tied up from behind without an alarm", tied > 4 && !scene.Alarm);
            yield return Stroll(Places.Spot("customs_yard"), 6, 10);
        }

        // ---- chapter four
        IEnumerator Chapter4(bool fail)
        {
            var scene = (Undercroft)Director.Scene;
            yield return UseIt("Climb down");
            yield return StepIs("light", 60);
            Check("the suit is folded away", !H.Armored && !Game.Allow("suit"));
            yield return Shot("ch4_light");
            Vector3 o = scene.Origin;
            Vector3 V(float x, float y, float z) => o+new Vector3(x, y, z);
            // fall into the water once
            Vector3 dry = H.transform.position;
            yield return Stroll(V(0, 1, -30), 3, 3);
            yield return Until(() => H.Grounded && H.transform.position.y > .8f+o.y, 6);
            Check("a fall ends on the last safe spot", (H.transform.position-dry).magnitude < 14 && H.transform.position.y > .8f+o.y);
            yield return Ride("the first platform", V(-3.5f, 1, -37.2f), V(-3.5f, 1, -24), () => H.transform.position.z-o.z > -26.5f, 40);
            // mirrors
            Vector3[] stand = scene.Stands;
            int turns = 0;
            for (int i = 0; i < 3 && !scene.Lit; i++)
            {
                yield return Around(scene, stand[i]);
                int[] goal = Goal4(scene.Mirrors);
                while (goal != null && scene.Mirrors.Target(i) != goal[i] && turns++ < 20)
                {
                    Controls.Press("use");
                    yield return Wait(.25f);
                }
            }
            Check($"the light reaches the lens ({turns} turns)", scene.Lit);
            yield return Wait(.5f);
            yield return Shot("ch4_beam");
            yield return StepIs("valves", 6);
            // water
            yield return Turn(scene, 0);
            Check("one open valve lifts both rafts half way", scene.Water.Shared);
            yield return Turn(scene, 1);
            yield return Turn(scene, 0);
            yield return Until(() => scene.RaftHeight(0)-o.y < 1.1f, 14);
            yield return Turn(scene, 0);
            sprint = true;
            yield return Ride("the left raft", V(-31.7f, 1, 12.5f), V(-31.7f, 1, 15.5f), () => H.transform.position.y-o.y > 3.7f, 25);
            yield return Stroll(V(-29, 4, 21), 1.5f, 6);
            yield return Turn(scene, 2);
            yield return Shot("ch4_water");
            // down again, over to the right raft, open its shaft and get on while it rises
            yield return Stroll(V(-31.7f, 4, 15.5f), 1, 5);
            yield return Turn(scene, 1);
            for (int i = 0; i < 3; i++)
            {
                sprint = true;
                yield return Stroll(V(30.5f, 1, 18), 2, 8);
                sprint = true;
                yield return Stroll(V(25.2f, 1, 22), .8f, 5);
                if (scene.RaftHeight(1)-o.y < 2.1f) break;
                yield return Turn(scene, 1);
                yield return Until(() => scene.RaftHeight(1)-o.y < 1.1f, 12);
                yield return Turn(scene, 1);
            }
            yield return Ride("the right raft", V(25, 1, 22), V(22, 1, 22), () => H.transform.position.y-o.y > 3.7f, 25);
            yield return Stroll(V(18, 4, 22), 1.5f, 6);
            yield return StepIs("climb", 6);
            // jump course
            yield return Stroll(Places.Spot("undercroft_mirror_4"), 1.8f, 8);
            for (int i = 0; i < 5 && !scene.Powered; i++)
            {
                Controls.Press("use");
                yield return Wait(.25f);
            }
            Check("the last mirror starts the platforms", scene.Powered);
            yield return Course(scene, o);
            yield return StepIs("engine", 4);
            yield return Shot("ch4_hall");
            yield return Stroll(V(0, 4, 41.8f), .7f, 5);
            yield return Stroll(V(0, 1, 35), .8f, 5);
            yield return Stroll(V(0, 1, 32), 2, 8, true);
            Game.God = false;
            yield return Until(() => Conversation.Active, 6);
            yield return Until(() => Now.Count("near") > 0, 40);
            StartCoroutine(Later("ch4_swarm", 3));
            yield return Fight(() => Step != "engine" && !Conversation.Active, 90);
            Game.God = true;
            Check("the energy form wakes up", Game.Profile.Flag(Campaign.Ascend) && H.Armored);
            yield return StepIs("clamps", 5);
            yield return Until(() => H.Form == Form.Ascended && !H.Busy, 6);
            yield return Shot("ch4_ascended");
            if (fail)
            {
                Game.God = false;
                H.Invulnerable = 0;
                yield return Until(() => !Cam.Directing, 5);
                for (int i = 0; i < 40 && !H.Dead; i++)
                {
                    H.Invulnerable = 0;
                    H.Take(new Hit { Damage = 200, Dir = Vector3.up, Point = H.Center });
                    yield return Wait(.1f);
                }
                yield return Fails("going down at the engine", () => Step == "clamps" && !H.Dead);
                Game.God = true;
            }
            yield return Fight(() => Step != "clamps", 120);
            yield return StepIs("choice", 3);
        }
        static int[] Goal4(LightPath m)
        {
            // Tries every setting, the same way a person turns until it fits.
            var old = m.Facing.ToArray();
            int[] best = null;
            for (int a = 0; a < 3 && best == null; a++) for (int b = 0; b < 3 && best == null; b++) for (int c = 0; c < 3 && best == null; c++)
            {
                m.Facing[0] = a;
                m.Facing[1] = b;
                m.Facing[2] = c;
                m.Trace(out bool lit, out _);
                if (lit) best = new[] { m.Target(0), m.Target(1), m.Target(2) };
            }
            for (int i = 0; i < 3; i++) m.Facing[i] = old[i];
            return best;
        }
        /// <summary>Walks to a stand over the walkways: every way in the hall goes through the crosswalk.</summary>
        IEnumerator Around(Undercroft scene, Vector3 to)
        {
            Vector3 o = scene.Origin, p = H.transform.position-o, q = to-o;
            if (Mathf.Abs(p.x-q.x) > 6)
            {
                // lanes that pass the columns
                float Lane(float x) => Mathf.Sign(x)*(Mathf.Abs(x) > 22 ? 30.5f : 17);
                if (p.z > -17) yield return Stroll(o+new Vector3(Lane(p.x), 1, -19.5f), 2, 14);
                yield return Stroll(o+new Vector3(Lane(q.x), 1, -19.5f), 2, 16);
                if (q.z > -12) yield return Stroll(o+new Vector3(Lane(q.x), 1, q.z-2), 2, 14);
            }
            yield return Stroll(to, 1.9f, 14);
            if (Kit.Flat(H.transform.position-to).magnitude > 2.4f) Lift(Places.Free(to+Vector3.back*1.6f, 3));
            yield return Wait(.2f);
        }
        IEnumerator Turn(Undercroft scene, int valve)
        {
            Vector3 p = Places.Spot("undercroft_valve_"+(valve+1));
            bool was = scene.Water.Open(valve);
            if (Mathf.Abs(H.transform.position.y-p.y) > 1.5f) yield return Stroll(scene.Origin+new Vector3(-31.7f, 1, 10), 1.5f, 6);
            yield return Around(scene, p);
            Controls.Press("use");
            yield return Wait(.4f);
            Check($"valve {valve+1} turns", scene.Water.Open(valve) != was);
        }
        /// <summary>Waits at the edge for a platform, steps on it, and rides until the condition holds.</summary>
        IEnumerator Ride(string what, Vector3 edge, Vector3 to, Func<bool> done, float max)
        {
            float t = 0;
            yield return Stroll(edge, .7f, 14);
            while (!done() && t < max)
            {
                t += Time.deltaTime;
                Vector3 p = H.transform.position, d = Kit.Flat(to-p);
                Cam.Yaw = Angle(d);
                bool ground = Physics.Raycast(p+d.normalized*.75f+Vector3.up*2.6f, Vector3.down, out var top, 3.6f, L.Solid, QueryTriggerInteraction.Ignore);
                if (ground && H.Grounded && top.point.y > p.y+.25f) Controls.Press("jump");
                else if (ground && !H.Grounded && H.Velocity.y < 1 && top.point.y > p.y+.1f) Controls.Press("jump");
                Controls.AutoMove = ground && d.magnitude > .5f ? Vector2.up*Mathf.Clamp(d.magnitude*.6f, .25f, .8f) : Vector2.zero;
                yield return null;
            }
            Controls.LetGo();
            Check($"{what} carries Juno ({t:0} s)", done());
        }
        IEnumerator Course(Undercroft scene, Vector3 o)
        {
            float t = 0;
            Vector3 goal = o+new Vector3(5, 4, 42.4f);
            float lastX = 0;
            while (Step == "climb" && t < 90)
            {
                t += Time.deltaTime;
                Vector3 p = H.transform.position;
                // next foothold in the direction of the goal
                Transform next = null;
                float best = 9e9f;
                foreach (Mover m in scene.GetComponentsInChildren<Mover>()) Consider(m.transform);
                foreach (Crumble c in scene.GetComponentsInChildren<Crumble>()) Consider(c.transform);
                void Consider(Transform x)
                {
                    float z = x.position.z;
                    if (z < p.z+1.3f || z > goal.z || x.position.y < p.y-2 || Mathf.Abs(x.position.x-o.x-12) > 14) return;
                    if (z < best)
                    {
                        best = z;
                        next = x;
                    }
                }
                Vector3 to = next ? next.position : goal;
                Vector3 d = Kit.Flat(to-p);
                Cam.Yaw = Angle(d);
                if (H.Grounded)
                {
                    bool ground = Physics.Raycast(p+d.normalized*.75f+Vector3.up*.5f, Vector3.down, 1.4f, L.Solid, QueryTriggerInteraction.Ignore);
                    float x = scene.Ferry.position.x;
                    bool near = x-o.x > 13 && x > lastX;
                    lastX = x;
                    bool ready = d.magnitude < 5.4f && (p.z-o.z > 31.8f || near);
                    Controls.AutoMove = ground || ready ? Vector2.up*Mathf.Clamp(d.magnitude*.6f, .3f, 1) : Vector2.zero;
                    if (!ground && ready && d.magnitude > 1.4f) Controls.Press("jump");
                }
                else Controls.AutoMove = Vector2.up*Mathf.Clamp01(d.magnitude*.6f);
                yield return null;
            }
            Controls.LetGo();
            Check($"the jump course can be crossed ({t:0} s)", Step != "climb");
        }

        // ---- chapter five
        IEnumerator Chapter5()
        {
            var scene = (FallingBlocks)Director.Scene;
            yield return Go(Places.Spot("blocks_center"), 20);
            yield return StepIs("first", 10);
            yield return Until(() => !Conversation.Active && Step == "first", 40);
            yield return Wait(2);
            yield return Shot("ch5_first");
            float t = Time.time;
            yield return Shove(scene, () => Step != "first", 150);
            Check($"the first row can be filled ({Time.time-t:0} s)", Step != "first");
            yield return StepIs("escort", 60);
            StartCoroutine(Later("ch5_escort", 14));
            t = Time.time;
            yield return Shove(scene, () => Step != "escort", 330);
            Check($"five people get through ({Time.time-t:0} s)", Step == "spell");
            StartCoroutine(Later("ch5_spell", 10));
            t = Time.time;
            yield return Shove(scene, () => Step != "spell", 300);
            Check($"the rows spell the address ({Time.time-t:0} s)", Step == "out");
        }
        /// <summary>Shoves blocks where it helps: frees whoever is stuck, fills rows, shoots raiders in between.</summary>
        IEnumerator Shove(FallingBlocks scene, Func<bool> done, float max)
        {
            float t = 0;
            while (!done() && t < max && scene.Field != null)
            {
                float t0 = Time.time;
                var raider = Combat.Targets.OfType<Raider>().FirstOrDefault(r => r && r.Alive);
                if (raider && Kit.Chance(.5f))
                {
                    float a = 0;
                    while (a < 2.2f && raider && raider.Alive && !Conversation.Active)
                    {
                        a += Time.deltaTime;
                        Aim(raider.Center);
                        Controls.Keep("fire", true);
                        yield return null;
                    }
                    Controls.LetGo();
                }
                var stuck = scene.People5.FirstOrDefault(w => w && w.Pinned);
                (Cube cube, int dx, int dz) m = (null, 0, 0);
                if (stuck)
                {
                    var c = scene.CellOf(stuck.transform.position);
                    foreach (var k in scene.Field.Cubes) if (k.X == c.X && k.Z == c.Z && k.Y == scene.Field.Top(c.X, c.Z)-1) foreach (var (x, z) in new[] { (1, 0), (-1, 0), (0, 1), (0, -1) }) if (m.cube == null && Free(scene, k, x, z)) m = (k, x, z);
                }
                if (m.cube == null)
                {
                    m = (scene.Hint.Cube, scene.Hint.Dx, scene.Hint.Dz);
                }
                if (m.cube == null || !(m.cube.View is StreetBlock b) || !b)
                {
                    yield return Wait(.3f);
                    t += Time.time-t0;
                    continue;
                }
                Vector3 dir = new Vector3(m.dx, 0, m.dz), stand = b.transform.position-dir*2.45f;
                stand.y = scene.Center(0, 0, 0).y;
                if ((H.transform.position-stand).magnitude > 1.5f)
                {
                    if (Kit.Ground(stand+Vector3.up*6, out var g, 1, 9)) stand = g.point;
                    if (Mathf.Abs(stand.y-b.transform.position.y) < 1 && Kit.Flat(H.transform.position-stand).magnitude < 7) yield return Stroll(stand, .7f, 2);
                    if (Kit.Flat(H.transform.position-stand).magnitude > 1.2f) Lift(stand, Angle(dir));
                }
                Cam.Yaw = Angle(dir);
                Controls.AutoMove = Vector2.up*.3f;
                yield return Wait(.12f);
                Controls.LetGo();
                if (Use.Now != null && Use.Now.Label() == Loc.T("Shove")) Controls.Press("use");
                yield return Wait(.3f);
                t += Time.time-t0;
            }
            Controls.LetGo();
        }
        static bool Free(FallingBlocks s, Cube c, int dx, int dz)
        {
            int x = c.X+dx, z = c.Z+dz;
            return x >= 0 && z >= 0 && x < s.Field.Width && z < s.Field.Length && s.Field.At(x, c.Y, z) == null;
        }

        // ---- chapter six
        IEnumerator Chapter6(bool fail)
        {
            var scene = (PostRoof)Director.Scene;
            yield return StepIs("climb", 5);
            Vector3 roof = Places.Spot("post_roof"), door = Places.Spot("post_door");
            // out from under the portico first, then up
            Vector3 street = door+Kit.Flat(door-roof).normalized*24;
            yield return Fly(street+Vector3.up*6, 6, 12);
            yield return Fly(street+Vector3.up*36, 6, 12);
            yield return Fly(roof+Vector3.up*9-Kit.Flat(roof-H.transform.position).normalized*18, 8, 40);
            yield return StepIs("seals", 10);
            yield return Shot("ch6_seals");
            yield return Fight(() => Step != "seals", 150);
            yield return StepIs("offer", 5);
            yield return Until(() => Conversation.Active, 8);
            yield return Wait(1);
            yield return Shot("ch6_offer");
            yield return StepIs("duel", 80);
            Check("the Postmaster stands on the roof", scene.Boss && scene.Boss.Alive);
            yield return Until(() => !Cam.Directing, 8);
            if (fail)
            {
                Game.God = false;
                for (int i = 0; i < 60 && !H.Dead; i++)
                {
                    H.Invulnerable = 0;
                    H.Take(new Hit { Damage = 200, Dir = Vector3.up, Point = H.Center });
                    yield return Wait(.1f);
                }
                yield return Fails("losing the duel", () => Step == "duel" && scene.Boss && scene.Boss.Alive);
                Game.God = true;
                yield return Until(() => !Cam.Directing, 8);
            }
            StartCoroutine(Later("ch6_duel", 10));
            float t = Time.time;
            yield return Fight(() => Step != "duel", 400);
            Check($"the Postmaster can be beaten ({Time.time-t:0} s)", Step == "letter");
            yield return Until(() => Conversation.Id == "ch6_letter", 90);
            yield return Wait(.5f);
            yield return Shot("ch6_letter");
            yield return StepIs("home", 60);
            yield return Go(World.On("npc_mission")+Quaternion.Euler(0, World.Yaw("npc_mission"), 0)*Vector3.forward*3, 2, 60);
            yield return Until(() => Conversation.Active, 6);
            yield return Wait(.5f);
            yield return Shot("ch6_home");
        }

        // ---- side stories and events
        IEnumerator SideQuests()
        {
            Begin();
            Game.God = true;
            Before(4);
            answers["sq1.who"] = "tomo";
            yield return StartMission("sq1");
            yield return StepIs("clues", 60);
            foreach (string s in new[] { "Look at the mailbox", "Ask the boy", "Look at the envelopes", "Look at the oil stain" })
            {
                yield return UseIt(s);
                yield return Until(() => !Conversation.Active, 30);
            }
            yield return StepIs("guess", 5);
            yield return Until(() => asked.Contains("sq1.who") && C.Chose("sq1.who", "tomo"), 40);
            Check("a wrong guess is answered and asked again", Step == "guess");
            answers["sq1.who"] = "motte";
            yield return StepIs("nest", 60);
            yield return UseIt("Look into the nest");
            yield return Wait(1);
            yield return Shot("sq1_nest");
            yield return StepIs("back", 60);
            yield return UseIt("Give Nela her letter");
            yield return EndMission("sq1");

            yield return StartMission("sq2");
            yield return StepIs("run", 60);
            for (int i = 0; i < 3; i++)
            {
                yield return Until(() => !Conversation.Active, 40);
                yield return UseIt("Hand over the soup");
            }
            yield return StepIs("tell", 60);
            yield return UseIt("Talk to Basri");
            yield return EndMission("sq2");

            yield return StartMission("sq3");
            yield return StepIs("cells", 60);
            for (int i = 0; i < 3; i++)
            {
                yield return Wait(.4f);
                yield return UseIt("Take out the cell");
                Check("the cell is in Juno's hands", ((FirstPlace)Director.Scene).Carrying);
                yield return UseIt("Put the cell in");
            }
            yield return StepIs("end", 5);
            yield return UseIt("Talk to Wim");
            yield return EndMission("sq3");

            yield return StartMission("sq4");
            yield return StepIs("guard", 60);
            StartCoroutine(Later("sq4_guard", 6));
            yield return Fight(() => Step != "guard", 200);
            yield return EndMission("sq4", 60);
            yield return Until(() => Aftermath.Present("Nine"), 3);
            Check("people of the finished stories stand in the city", Aftermath.Present("Nela") && Aftermath.Present("Basri") && Aftermath.Present("Wim") && Aftermath.Present("Nine"));

            foreach (CityEvents.Kind k in Enum.GetValues(typeof(CityEvents.Kind)))
            {
                H.Teleport(World.On("plaza_center")+new Vector3(0, 0, 30), 180);
                yield return Wait(1);
                int n = CityEvents.Solved;
                bool ok = false;
                for (int i = 0; i < 8 && !ok; i++)
                {
                    ok = CityEvents.I.Begin(k);
                    if (!ok) yield return Wait(.5f);
                }
                Check($"city event {k} starts", ok);
                yield return Fly(CityEvents.At+Vector3.up*8, 14, 20);
                if (k == CityEvents.Kind.Pursuit) yield return Hunt(140);
                else yield return Fight(() => CityEvents.Now == null, 100);
                Check($"city event {k} is solved", CityEvents.Solved == n+1);
                yield return Wait(1);
            }
            H.Teleport(World.On("plaza_center")+new Vector3(0, 0, 30), 180);
            yield return Wait(1);
            CityEvents.I.Begin(CityEvents.Kind.Rescue);
            Director.Play("ch4");
            yield return Wait(.5f);
            Check("a mission ends a running city event", CityEvents.Now == null && Now != null);
            Director.Abandon();
            yield return Wait(.5f);
            Check("a mission can be left", Now == null && !Controls.Locked);
        }

        // ---- everything in one go, twice
        static readonly Dictionary<string, string> First = new Dictionary<string, string>
        {
            ["ch2.teo"] = "press", ["ch2.fate"] = "watch", ["ch3.ledger"] = "rook", ["ch4.engine"] = "run", ["ch5.help"] = "rook", ["ch6.offer"] = "bluff", ["ch6.vane"] = "arrest",
        };
        static readonly Dictionary<string, string> Second = new Dictionary<string, string>
        {
            ["ch2.teo"] = "trust", ["ch2.fate"] = "timeout", ["ch3.ledger"] = "burn", ["ch4.engine"] = "stop", ["ch5.help"] = "ondra", ["ch6.offer"] = "refuse", ["ch6.vane"] = "work",
        };
        IEnumerator WholeCampaign()
        {
            Begin();
            Game.God = true;
            foreach (var a in First) answers[a.Key] = a.Value;
            for (int n = 2; n <= 6; n++)
            {
                yield return StartMission("ch"+n);
                yield return Chapter(n, n == 2 || n == 6);
                yield return EndMission("ch"+n);
                if (n == 3) yield return Until(() => Aftermath.Present("Rook"), 3);
                if (n == 3) Check("Teo sits in the cell after being watched", Aftermath.Present("Teo") && Aftermath.Present("Rook"));
            }
            foreach (var a in First) Check($"choice {a.Key} is {a.Value}", C.Chose(a.Key, a.Value));
            Check("no chapter is left", C.Next == null && Director.Chapters().All(c => c.State == MissionState.Done));
            Check("Vane is not in the city after the arrest", !Aftermath.Present("Vane"));
            Check($"the log tells the story ({Director.Log().Count} entries)", Director.Log().Count >= 5 && Director.Choices().Count >= 7);
            yield return FoldChosen();
            yield return Again();
        }
        /// <summary>Only the second round, with the chapters marked as done.</summary>
        IEnumerator Replay()
        {
            Begin();
            Game.God = true;
            for (int n = 2; n <= 6; n++) C.Pass("ch"+n);
            yield return FoldChosen();
            yield return Again();
        }
        /// <summary>Chapter select: everything once more, loud and with the other answers.</summary>
        IEnumerator Again()
        {
            foreach (var a in Second) answers[a.Key] = a.Value;
            for (int n = 2; n <= 6; n++)
            {
                yield return Until(() => Now == null, 5);
                Check($"chapter {n} can be played again", Director.Play("ch"+n));
                yield return Chapter(n, n == 3);
                yield return EndMission("ch"+n);
            }
            foreach (var a in Second)
                if (a.Value != "timeout") Check($"choice {a.Key} is now {a.Value}", C.Chose(a.Key, a.Value));
            Check("letting the time run out keeps silent", C.Choice("ch2.fate") == "watch");
            yield return Wait(1.5f);
            Check("Vane stands in the city and carries mail", Aftermath.Present("Vane"));
        }
    }
}
