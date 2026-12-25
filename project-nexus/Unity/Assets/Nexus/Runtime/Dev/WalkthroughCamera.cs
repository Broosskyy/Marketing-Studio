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
    /// Parts "camera" (walls and corners), "camerarooms" (small rooms and streets), "camerafights" (fights, big bosses, flight, lifts, vehicles) and
    /// "cameraviews" (body sizes, talks, every situation once): real play in four runs of a few minutes each.
    /// Every picture that is shown is measured after everything has moved: is the camera inside something, can the player be seen, did it jump.
    /// -nexus-scenes walls,street limits the run, -nexus-slow makes long pictures like a busy PC, -nexus-films writes pictures for short films.
    /// </summary>
    public sealed partial class Walkthrough
    {
        /// <summary>Parts for camera and controls, null for all others.</summary>
        IEnumerator ControlPart(string p) => CameraParts.TryGetValue(p, out var scenes) ? CameraPart(scenes) : p == "controls" ? ControlsPart() : null;
        static readonly Dictionary<string, string[]> CameraParts = new()
        {
            ["camera"] = new[] { "walls", "corners" }, ["camerarooms"] = new[] { "rooms", "mirror", "street" },
            ["camerafights"] = new[] { "fight", "lock", "postmaster", "mawgrid", "air", "arch", "lifts", "drive", "colossus" }, ["cameraviews"] = new[] { "sizes", "talks", "states", "modes" },
        };
        string[] course;

        /// <summary>-nexus-wear basalt plays any part in another armour, to see that nothing is impossible in it.</summary>
        IEnumerator Worn()
        {
            string id = Argument("-nexus-wear");
            if (!string.IsNullOrEmpty(id)) StartCoroutine(Keep());
            return null;
            IEnumerator Keep()
            {
                int worn = 0;
                while (true)
                {
                    var p = Game.Profile;
                    if (p != null && Game.Hero && Game.Hero.Armored && !Game.Hero.Busy && Game.Hero.Body.Id != id)
                    {
                        p.Add(id, 1, true);
                        p.Equip(id);
                        if (worn++ < 3) log.AppendLine($"  {id} put on, t={Time.realtimeSinceStartup:0}");
                    }
                    yield return Wait(1);
                }
            }
        }

        // ---------------------------------------------------------------- measuring
        /// <summary>Sums over the pictures of one scene.</summary>
        sealed class Watcher
        {
            public string Name;
            public int Frames, Wall, Body, Seen, Whole, Scoped, Jumps, Bosses, Framed, Near, NearSeen, Rides;
            /// <summary>Situations of the camera that came up.</summary>
            public readonly HashSet<string> Modes = new HashSet<string>();
            public float Points, Jump, Turn, Shiver, ShiverMax;
            /// <summary>Milliseconds of the camera, all pictures together and the longest one. How often the lens stood aside instead of jumping.</summary>
            public double Cost, CostMost;
            public int Held = Cam.Held;
            public ITarget Boss;
            /// <summary>What the test player looks at. Whoever turns to the small ones does not expect the big one in the picture.</summary>
            public ITarget Aimed;
            /// <summary>Turning by the test bot, which is no fault of the camera. Told: numbers for the report, without a verdict.</summary>
            public bool Steered, Told;
            /// <summary>Size of the body compared with a person: half a metre is much for a person, for one of 12 m it is a finger's breadth.</summary>
            public float Large = 1;
            public readonly StringBuilder Notes = new StringBuilder();
            const int Hides = 1<<L.World | 1<<L.Foe | 1<<L.Vehicle;
            static readonly Collider[] near = new Collider[24];
            Vector3 cam, at, rel, relOld;
            Quaternion rot;
            int run;

            bool hold, rode;
            /// <summary>The next picture starts afresh, after a teleport by the test.</summary>
            public void Cut() { run = 0; hold = false; last.Clear(); }
            /// <summary>The pictures that led to a jump or to a hidden hero, line by line.</summary>
            public readonly StringBuilder Story = new StringBuilder();
            readonly Queue<string> last = new Queue<string>();
            int told, tell, lost, tooNear, covered, outside, unframed;
            public void Hear(string line)
            {
                last.Enqueue(line);
                if (last.Count > 45) last.Dequeue();
                if (tell > 0) { tell--; Story.AppendLine(line); }
            }
            void Tell(string what)
            {
                if (tell > 0 || told > 14) return;
                told++;
                Story.AppendLine().AppendLine($"# {Name}: {what}");
                foreach (var l in last) Story.AppendLine(l);
                Story.AppendLine("#");
                tell = 12;
            }
            public string Why => $"  {Name}: hero hidden in {tooNear} pictures by a lens closer than .8 m, in {covered} by something in between, in {outside} by standing outside the picture";
            /// <summary>Nothing counts from here to the next cut: the test puts the hero somewhere else.</summary>
            public void Hold() => hold = true;

            static bool Inside(Vector3 p, Vector3 eye, float small)
            {
                if (Physics.CheckSphere(p, .07f*small, L.Sight, QueryTriggerInteraction.Ignore)) return true;
                // A way out that meets a wall which cannot be seen on the way back ends inside of it.
                return Physics.Linecast(eye, p, L.Sight, QueryTriggerInteraction.Ignore) && !Physics.Linecast(p, eye, L.Sight, QueryTriggerInteraction.Ignore);
            }
            static bool Clear(Vector3 from, Vector3 to, Transform own)
            {
                Vector3 d = to-from;
                if (!Physics.Raycast(from, d.normalized, out var h, d.magnitude-.05f, Hides, QueryTriggerInteraction.Ignore)) return true;
                return own && h.collider.transform.IsChildOf(own) || Through(h.collider);
            }
            /// <summary>The giant is drawn open between camera and hero.</summary>
            static bool Through(Collider c) => Mawgrid.Now && c.transform.IsChildOf(Mawgrid.Now.transform);

            public void Take()
            {
                var h = Game.Hero;
                var view = Cam.View;
                if (hold || !h || !view || Cam.Directing || Cam.Title || Cam.Orbit || Cam.Free) { run = 0; return; }
                Transform own = Cam.Ride ? Cam.Ride.root == Cam.Ride ? Cam.Ride : Cam.Ride.GetComponentInParent<Vehicle>()?.transform : null;
                Vector3 p = view.transform.position, hero = Cam.Ride ? Cam.Ride.position : h.transform.position;
                Frames++;
                Cost += Cam.Cost;
                CostMost = Math.Max(CostMost, Cam.Cost);
                if (Modes.Count < 40) Modes.Add(Cam.Mode);
                Vector3 eye = Cam.Ride ? hero+Vector3.up*1.6f : h.Rig.Chest.position;
                bool wall = Inside(p, eye, Mathf.Min(1, Size(h)));
                if (wall) { Wall++; if (Wall < 6) Notes.AppendLine($"  {Name}: camera in a wall at {p:0.00}, hero {hero:0.00}, yaw {Cam.Yaw:0} pitch {Cam.Pitch:0}, {Cam.Report()}"); }
                bool scoped = h.Aiming && h.Guns.Zoom > 3 || Cam.Mode == CameraModes.Scope.Id;      // also while the lens is on its way out of the scope
                int n = Physics.OverlapSphereNonAlloc(p, .12f, near, 1<<L.Foe | 1<<L.Vehicle, QueryTriggerInteraction.Ignore);
                bool body = false;
                for (int i = 0; i < n; i++) if (!own || !near[i].transform.IsChildOf(own)) body = true;
                if (body) { Body++; if (Body < 6) Notes.AppendLine($"  {Name}: camera in {near[0].name} at {p:0.00}, hero {hero:0.00}, {Cam.Report()}"); }
                // With less than a metre between back and wall nobody can stand in the picture without the view being turned. These pictures are counted on their own.
                bool pressed = !Cam.Ride && !scoped && Physics.SphereCast(hero+Vector3.up*(h.Low ? .7f : 1.2f)*Size(h), .1f*Size(h), -view.transform.forward, out _, 1.1f*Size(h), L.Solid, QueryTriggerInteraction.Ignore);
                if (Cam.Ride) Rides++;
                else if (scoped) Scoped++;
                else if (pressed) { Near++; if (See(h, p, hero, false)) NearSeen++; }
                else See(h, p, hero, true);
                if (Boss != null && Boss.Alive && !h.Dead && !scoped && (Aimed == null || Aimed == Boss))
                {
                    Bosses++;
                    bool there = Cam.OnScreen(Boss.Center, out var bv), here = Cam.OnScreen(h.Center, out var hv);
                    if (there && here) Framed++;
                    else if (unframed++ < 6) Notes.AppendLine($"  {Name}: not both in the picture, opponent {bv:0.00} at {(Boss.Center-h.Center).magnitude:0.0} m, hero {hv:0.00}, yaw {Cam.Yaw:0} pitch {Cam.Pitch:0}, {Cam.Report()}");
                }
                bool other = rode != (bool)Cam.Ride;                  // got in or out: the picture moves on, the measured body is another one
                rode = Cam.Ride;
                if (!other && run > 0 && (hero-at).sqrMagnitude > 25) run = 0;      // put somewhere else
                if (run > 0) Step(p, other ? at : hero, view.transform.rotation, h);
                cam = p;
                at = hero;
                rot = view.transform.rotation;
                run++;
            }
            bool See(Hero h, Vector3 p, Vector3 hero, bool count)
            {
                var r = h.Rig;
                float z = Size(h);
                int k = 0;
                bool trunk = false;
                for (int i = 0; i < 5; i++)
                {
                    Vector3 q = i == 0 ? r.HeadBone.position+Vector3.up*.08f*z : i == 1 ? r.Chest.position : i == 2 ? r.FootL.position+Vector3.up*.05f*z : i == 3 ? r.FootR.position+Vector3.up*.05f*z : hero+Vector3.up*(h.Low ? .5f : .95f)*z;
                    if (!Cam.OnScreen(q, out _) || !Clear(p, q, null)) continue;
                    k++;
                    if (i < 2) trunk = true;
                }
                bool shown = Shown(h), seen = shown && trunk && k >= 2;
                if (!count) return seen;
                if (shown) Points += k/5f;
                // All five points stand in the middle of the body. A lamp post of 13 cm with a collision shape of 28 cm hides them all while the shoulders are
                // plainly seen on both sides of it. So the elbows are asked as well, and that is the number that is judged.
                foreach (var e in new[] { r.ForeL, r.ForeR })
                    if (e && Cam.OnScreen(e.position, out _) && Clear(p, e.position, null)) { k++; trunk = true; }
                bool whole = shown && trunk && k >= 2;
                if (whole) Whole++;
                if (seen) Seen++;
                if (whole) { lost = 0; return seen; }
                if ((p-r.HeadBone.position).magnitude < .8f*z) tooNear++;
                else if (Cam.OnScreen(r.HeadBone.position, out _) && Cam.OnScreen(r.Chest.position, out _)) covered++;
                else outside++;
                if (++lost == 4) Tell("hero not seen");
                if (Judged-Whole < 9) Notes.AppendLine($"  {Name}: hero not seen ({k} of 7 points, drawn {shown}) from {p:0.00}, hero {hero:0.00}, yaw {Cam.Yaw:0} pitch {Cam.Pitch:0}, {Cam.Report()}, v {h.Velocity.magnitude:0.0}");
                return seen;
            }
            static float Size(Hero h) => h.transform.lossyScale.y;
            /// <summary>Is the body drawn at all? A camera in the head switches it off.</summary>
            public static bool Shown(Hero h)
            {
                foreach (var r in h.Suit.GetComponentsInChildren<SkinnedMeshRenderer>()) if (r.enabled) return true;
                return false;
            }
            void Step(Vector3 p, Vector3 hero, Quaternion q, Hero h)
            {
                // Steps are given for a picture of 1/60 s, a slow picture may move further.
                float k = Mathf.Min(1, 1/60f/Mathf.Max(.001f, Clock));
                float turn = Quaternion.Angle(q, rot), input = Controls.AutoLook.HasValue ? Controls.AutoLook.Value.magnitude*Clock : 0;
                float arc = Mathf.Max(Vector3.Distance(p, hero), 1.5f)*turn*Mathf.Deg2Rad;
                float jump = Mathf.Max(0, (p-cam).magnitude-(hero-at).magnitude-arc*1.05f)*k;
                if (jump > Jump) Jump = jump;
                if (jump > .5f*Large) { Jumps++; Tell($"jump of {jump:0.00} m"); if (Jumps < 10) Notes.AppendLine($"  {Name}: camera jumps {jump:0.00} m from {cam:0.00} to {p:0.00}, hero {hero:0.00}, turn {turn:0.0}, {Cam.Report()}, v {h.Velocity.magnitude:0.0}"); }
                if (!Steered) Turn = Mathf.Max(Turn, (turn-input)*k);
                Vector3 now = p-hero;
                if (run > 2) { float s = (now-2*rel+relOld).magnitude*1000; Shiver += s; ShiverMax = Mathf.Max(ShiverMax, s); }
                relOld = rel;
                rel = now;
            }
            float Seconds => Frames;
            public int Judged => Frames-Scoped-Near-Rides;
            public float SeenShare => Judged > 0 ? Seen*100f/Judged : 100;
            /// <summary>The same with the elbows, see See.</summary>
            public float WholeShare => Judged > 0 ? Whole*100f/Judged : 100;
            /// <summary>With the pictures close to a wall, counted like the first measurement did.</summary>
            public float AllShare => Frames > Scoped+Rides ? (Seen+NearSeen)*100f/(Frames-Scoped-Rides) : 100;
            public float PointShare => Judged > 0 ? Points*100f/Judged : 100;
            public float FramedShare => Bosses > 0 ? Framed*100f/Bosses : 100;
            public string Row => string.Join(";", Name, Frames, Wall, Body, N(SeenShare), N(PointShare), Jump.ToString("0.000", System.Globalization.CultureInfo.InvariantCulture), Jumps, N(Turn), N(Shiver/Mathf.Max(1, Frames)), N(ShiverMax), Bosses > 0 ? N(FramedShare) : "", N(Near*100f/Mathf.Max(1, Frames)), N(AllShare), N(WholeShare), Cam.Held-Held, (Cost/Mathf.Max(1, Frames)).ToString("0.000", System.Globalization.CultureInfo.InvariantCulture), CostMost.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture), string.Join(" ", Modes));
        }
        /// <summary>Length of this picture. Films advance in fixed steps.</summary>
        static float Clock => Time.captureDeltaTime > 0 ? Time.captureDeltaTime : Time.unscaledDeltaTime;

        Watcher watch;
        readonly List<Watcher> watched = new List<Watcher>();
        string filming;
        int filmed;
        RenderTexture big, small;
        Texture2D shotT;
        static readonly int[] slows = { 8, 0, 25, 3, 40, 12, 0, 60, 5, 18, 30, 0, 85, 10, 22, 0, 45, 6, 15, 35, 0, 70, 9 };
        IEnumerator Watch_()
        {
            bool slow = Device.Args.Contains("-nexus-slow");
            var end = new WaitForEndOfFrame();
            while (true)
            {
                yield return end;
                watch?.Take();
                // -nexus-slow: every picture takes as long as on a busy PC, long and short ones in the same order in every run.
                if (slow) System.Threading.Thread.Sleep(slows[Time.frameCount%slows.Length]);
                if (filming != null) Expose();
            }
        }
        /// <summary>One picture of the film as the player sees it, half the size of the screen.</summary>
        void Expose()
        {
            int w = 960, h = 540;
            if (!big || big.width != Screen.width) { big = new RenderTexture(Screen.width, Screen.height, 0, RenderTextureFormat.ARGB32); small = new RenderTexture(w, h, 0, RenderTextureFormat.ARGB32); shotT = new Texture2D(w, h, TextureFormat.RGB24, false); }
            ScreenCapture.CaptureScreenshotIntoRenderTexture(big);
            Graphics.Blit(big, small, new Vector2(1, -1), new Vector2(0, 1));
            var old = RenderTexture.active;
            RenderTexture.active = small;
            shotT.ReadPixels(new Rect(0, 0, w, h), 0, 0);
            shotT.Apply();
            RenderTexture.active = old;
            File.WriteAllBytes(Path.Combine(outDir, "film_"+filming, $"{filmed++:0000}.jpg"), shotT.EncodeToJPG(86));
        }
        /// <summary>Plays a scene in fixed steps of 1/30 s and keeps every picture.</summary>
        IEnumerator Film_(string name, IEnumerator scene)
        {
            string dir = Path.Combine(outDir, "film_"+name);
            if (Directory.Exists(dir)) Directory.Delete(dir, true);
            Directory.CreateDirectory(dir);
            filmed = 0;
            Time.captureFramerate = 30;
            yield return null;
            filming = name;
            yield return scene;
            filming = null;
            Time.captureFramerate = 0;
        }

        bool Wanted(string name)
        {
            string only = Argument("-nexus-scenes");
            return string.IsNullOrEmpty(only) ? course == null || course.Contains(name) : only.Split(',').Contains(name);
        }
        readonly StringBuilder story = new StringBuilder();
        IEnumerator Scene(string name, IEnumerator play, ITarget boss = null, bool steered = false)
        {
            watch = new Watcher { Name = name, Boss = boss, Steered = steered };
            watched.Add(watch);
            Cam.Trace = watch.Hear;
            yield return play;
            Done();
        }
        /// <summary>Ends the watching and writes down what was noticed.</summary>
        void Done()
        {
            var w = watch;
            watch = null;
            Cam.Trace = null;
            Controls.LetGo();
            if (w.Notes.Length > 0) log.Append(w.Notes);
            log.AppendLine(w.Why);
            story.Append(w.Story);
            Debug.Log("CAMERA "+w.Row);
        }

        // ---------------------------------------------------------------- places
        /// <summary>Several ground points that pass the test, at least a few metres apart.</summary>
        static List<(Vector3 p, Vector3 d)> Spots(int count, float apart, Func<Vector3, Vector3, (bool ok, Vector3 p, Vector3 d)> test, float step = 6)
        {
            var l = new List<(Vector3 p, Vector3 d)>();
            Find((p, d) =>
            {
                var r = test(p, d);
                if (r.ok && l.All(x => (x.p-r.p).sqrMagnitude > apart*apart)) l.Add((r.p, r.d));
                return l.Count >= count;
            }, step);
            return l;
        }
        static bool Wall(Vector3 p, Vector3 d, float reach, out RaycastHit w) => Ray(p+Vector3.up*1.2f, d, reach, out w) && Mathf.Abs(w.normal.y) < .1f && Ray(p+Vector3.up*2.4f, d, reach+.4f, out _);
        static bool Room(Vector3 p) => !Physics.CheckCapsule(p+Vector3.up*.5f, p+Vector3.up*1.5f, .36f, L.Solid, QueryTriggerInteraction.Ignore) && Kit.Ground(p+Vector3.up*.3f, out var g, .5f, .6f) && g.normal.y > .9f;

        /// <summary>Look once around, up and down on the way, without walking.</summary>
        IEnumerator LookAround(float seconds, float speed = 90)
        {
            for (float t = 0; t < seconds; t += Clock)
            {
                Controls.AutoLook = new Vector2(speed, Mathf.Sin(t*1.7f)*34);
                yield return null;
            }
            Controls.AutoLook = null;
        }
        /// <summary>Turn the view like a player: at most so fast, slower near the goal.</summary>
        static void Turn(Vector3 to, float fast = 200)
        {
            Vector3 d = to-Cam.Position;
            float yaw = Mathf.DeltaAngle(Cam.Yaw, Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg), pitch = Mathf.DeltaAngle(Cam.Pitch, -Mathf.Asin(Mathf.Clamp(d.normalized.y, -1, 1))*Mathf.Rad2Deg);
            Controls.AutoLook = new Vector2(Mathf.Clamp(yaw*7, -fast, fast), Mathf.Clamp(-pitch*7, -fast*.6f, fast*.6f));
        }

        // ---------------------------------------------------------------- scenes
        IEnumerator Walls(IList<(Vector3 p, Vector3 d)> places)
        {
            foreach (var (p, d) in places)
            {
                watch.Hold();
                yield return Place(p, d);
                watch.Cut();
                yield return LookAround(4.2f);
                Vector3 side = Vector3.Cross(Vector3.up, d);
                foreach (float s in new[] { 1f, -1f })
                {
                    Controls.AutoMove = Vector2.up;
                    Controls.Keep("boost", true);
                    for (float t = 0; t < 1.6f; t += Clock) { Turn(Cam.Position+side*s*20-Vector3.up*3); yield return null; }
                }
                Controls.LetGo();
            }
        }
        IEnumerator Rooms(string[] anchors)
        {
            foreach (var a in anchors)
            {
                if (!World.Has(a)) continue;
                Vector3 at = World.On(a), d = Quaternion.Euler(0, World.Yaw(a), 0)*Vector3.forward;
                // Next to the anchor stands a person, there may be a counter on it.
                foreach (float r in new[] { 1.2f, 1.8f, 2.4f, 0 })
                    if (Room(at+d*r)) { at += d*r; break; }
                watch.Hold();
                yield return Place(at, d);
                yield return Wait(1);
                watch.Cut();
                yield return LookAround(4.2f);
                for (int i = 0; i < 4; i++)
                {
                    Controls.AutoMove = Vector2.up;
                    float yaw = World.Yaw(a)+i*90+40;
                    for (float t = 0; t < 1.3f; t += Clock) { Turn(Cam.Position+Quaternion.Euler(12, yaw, 0)*Vector3.forward*20); yield return null; }
                }
                Controls.LetGo();
                if (a == "shop_counter" || a == "home_inside" || a == "tea_inside") yield return Shot("room_"+a);
            }
        }
        /// <summary>Runs from place to place through the streets, jumps now and then, turns early or late.</summary>
        /// <summary>
        /// The turning mirrors of the cistern: a closed body 2.2 m wide. Once around with the hero in front of it, beside it and behind it. At the anchor itself, the
        /// foot of the mirror, the hero stands inside of that body. No player gets there, but tests and films do: the lens still has to stand well behind the hero.
        /// </summary>
        IEnumerator Mirrors()
        {
            foreach (var a in new[] { "undercroft_mirror_1", "undercroft_mirror_4" })
            {
                watch.Hold();
                Vector3 at = World.On(a);
                yield return Place(at, Quaternion.Euler(0, World.Yaw(a), 0)*Vector3.forward);
                yield return Wait(1);
                float far = (Cam.View.transform.position-Game.Hero.Rig.Chest.position).magnitude;
                Check($"at the foot of {a} the camera stands behind the hero ({far:0.0} m)", far > 2);
                for (int i = 0; i < 4; i++)
                {
                    Vector3 d = Quaternion.Euler(0, World.Yaw(a)+i*90, 0)*Vector3.forward, p = at+d*1.7f;
                    // The anchor stands on the foot of the mirror, the hero on the floor beside it.
                    if (!Kit.Ground(p, out var g, .5f, 3) || !Room(g.point)) { Check($"{a}: there is room on side {i}", false); continue; }
                    p = g.point;
                    watch.Hold();
                    yield return Place(p, i % 2 == 0 ? d : -d);
                    watch.Cut();
                    yield return LookAround(4.2f);
                    if (i < 2) yield return Shot($"mirror_{a[^1]}_{i}");
                }
            }
        }
        IEnumerator Street(float seconds)
        {
            var h = Game.Hero;
            var r = new System.Random(7);
            Vector3 c = World.On("plaza_center"), goal = c;
            float left = 0, jump = 2, still = 0;
            for (float t = 0; t < seconds; t += Clock)
            {
                left -= Clock;
                still = h.Speed < 1 ? still+Clock : 0;
                if (left <= 0 || still > .8f || Kit.Flat(goal-h.transform.position).magnitude < 4)
                {
                    float a = (float)r.NextDouble()*Mathf.PI*2;
                    goal = c+new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a))*(30+(float)r.NextDouble()*110)+Vector3.up;
                    left = 6;
                    still = 0;
                }
                Turn(new Vector3(goal.x, Cam.Position.y-3, goal.z), 150);
                Controls.AutoMove = Vector2.up;
                Controls.Keep("boost", t%14 < 9);
                if ((jump -= Clock) < 0) { jump = 2.7f; Controls.Press("jump"); }
                yield return null;
            }
        }
        /// <summary>A fight the way a player of middling skill leads it: the view follows at a limited speed.</summary>
        IEnumerator Battle(Func<bool> over, float seconds, bool ground = true)
        {
            var h = Game.Hero;
            float act = 1;
            int k = 0;
            string[] keys = { "dash", "melee", "melee", "skill1", "jump", "melee", "dash", "skill2" };
            for (float t = 0; t < seconds && !over(); t += Clock)
            {
                if (h.Dead) { Controls.LetGo(); yield return null; continue; }
                ITarget foe = null;
                float best = 9e9f;
                foreach (var x in Combat.Targets) if (x.Side == 1 && x.Alive) { float d = (x.Center-h.Center).sqrMagnitude; if (d < best) { best = d; foe = x; } }
                if (watch != null) watch.Aimed = foe;
                if (foe != null) Turn(foe.Center, 260);
                bool gun = t%9 < 5;
                Controls.Keep("fire", gun);
                Controls.Keep("aim", gun && t%9 > 2);
                Controls.AutoMove = best > 120 ? Vector2.up : new Vector2(Mathf.Sin(t*1.3f), best < 20 && gun ? -.8f : .2f);
                if ((act -= Clock) < 0) { act = .7f; if (!gun || k%3 == 0) Controls.Press(keys[k%keys.Length]); k++; }
                if (ground && h.Flying) Controls.Press("fly");
                yield return null;
            }
            Controls.LetGo();
        }
        void Troop(Vector3 at, params Action<Vector3>[] kinds)
        {
            for (int i = 0; i < kinds.Length; i++)
            {
                Vector3 p = at+Quaternion.Euler(0, i*360f/kinds.Length+20, 0)*Vector3.forward*7;
                kinds[i](Kit.Ground(p, out var g, 3, 6) ? g.point : p);
            }
        }
        /// <summary>Between the houses and over them, with and without boost, now and then against a wall.</summary>
        IEnumerator Airborne(float seconds)
        {
            var h = Game.Hero;
            var r = new System.Random(11);
            Vector3 c = World.On("plaza_center"), goal = c+Vector3.up*20;
            float left = 0;
            if (!h.Flying) h.TakeOff();
            for (float t = 0; t < seconds; t += Clock)
            {
                if ((left -= Clock) < 0 || (goal-h.transform.position).magnitude < 12)
                {
                    float a = (float)r.NextDouble()*Mathf.PI*2;
                    goal = c+new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a))*(40+(float)r.NextDouble()*110)+Vector3.up*(6+(float)r.NextDouble()*30);
                    left = 5;
                }
                if (!h.Flying) h.TakeOff();
                Turn(goal, 130);
                Controls.AutoMove = Vector2.up;
                Controls.Keep("boost", t%12 > 6);
                h.Energy = h.MaxEnergy;
                yield return null;
            }
            Controls.LetGo();
        }
        /// <summary>
        /// Taking off inside the ring of the Atelier gate, as in the film of 0.3: the hero is caught in the curve of the stone and the lens has no room behind him.
        /// What counts is that the own back does not fill the picture.
        /// </summary>
        IEnumerator Arch()
        {
            var h = Game.Hero;
            // The ring stands four metres behind the anchor, 2.9 m of radius, its middle 4 m over the ground.
            Vector3 front = Quaternion.Euler(0, World.Yaw("showroom_portal"), 0)*Vector3.forward, gate = World.At("showroom_portal")-front*4;
            if (!Physics.CheckSphere(gate+Vector3.up*7.3f, .5f, L.Sight)) { front = -front; gate = World.At("showroom_portal")-front*4; }
            Check("the ring of the gate is where the scene expects it", Physics.CheckSphere(gate+Vector3.up*7.3f, .5f, L.Sight));
            int all = 0, near = 0, dense = 0, shot = 0;
            float thin = 0;
            for (int i = 0; i < 8; i++)
            {
                Vector3 along = Quaternion.Euler(0, i < 4 ? 90 : -90, 0)*front, d = Quaternion.Euler(0, new[] { 0, 12, -12, 28 }[i%4], 0)*along, from = gate-along*(i%2)+Vector3.up*1.2f;
                yield return Place(Kit.Ground(from+Vector3.up, out var g, 1.5f, 4) ? g.point : from, d);
                h.TakeOff();
                yield return Wait(.5f);
                Controls.AutoMove = Vector2.up;
                Controls.Keep("boost", true);
                float close = 0;
                for (float t = 0; t < 3; t += Clock)
                {
                    Cam.Pitch = -24;
                    h.Energy = h.MaxEnergy;
                    yield return null;
                    Vector3 lens = Cam.View.transform.position, foot = h.transform.position;
                    float gap = Vector3.Distance(lens, new Vector3(foot.x, Mathf.Clamp(lens.y, foot.y+.3f, foot.y+1.7f), foot.z));
                    all++;
                    close = gap < .8f ? close+Clock : 0;
                    thin = Mathf.Max(thin, Cam.Thinned);
                    if (gap >= .8f) continue;
                    near++;
                    if (close > .25f && Cam.Thinned < .6f && Watcher.Shown(h)) dense++;
                    if (close > .5f && shot < 4) { shot++; yield return Shot($"arch_{i}"); close = -9; }
                }
                Controls.LetGo();
                if (h.Flying) Controls.Press("fly");
                yield return Wait(.6f);
            }
            Check($"under the arch the own back never fills the picture (lens closer than .8 m in {near} of {all} pictures, body drawn solid in {dense} of them, thinnest {100*thin:0} %)", dense == 0);
        }
        IEnumerator Lifts()
        {
            var h = Game.Hero;
            Vector3 at = World.On("plaza_center")+new Vector3(14, 0, 24);
            foreach (Vector3 by in new[] { Vector3.up*7, Vector3.right*9, new Vector3(5, 4, 3) })
            {
                var plate = Kit.Spawn("city/pk_mover", null).transform;
                plate.position = at;
                foreach (var c in plate.GetComponentsInChildren<MeshCollider>()) c.convex = true;
                plate.gameObject.AddComponent<Rigidbody>().isKinematic = true;
                var s = plate.gameObject.AddComponent<Slider>();
                s.By = by;
                s.Period = 4;
                watch.Hold();
                yield return null;
                yield return Place(plate.position+Vector3.up*.6f, Vector3.forward);
                yield return Wait(.6f);
                watch.Cut();
                yield return Wait(6);
                if (!h.Grounded) log.AppendLine($"  lift {by}: the hero is not on the plate");
                Destroy(plate.gameObject);
            }
        }
        int parked;
        IEnumerator Drive(Vehicle v, Vector3 at, float yaw, float seconds)
        {
            if (!v) yield break;
            watch.Hold();
            v.Place(at, yaw);
            Game.Hero.Teleport(at+Quaternion.Euler(0, yaw, 0)*Vector3.right*2.6f, yaw);
            yield return Wait(.6f);
            watch.Cut();
            v.Enter();
            for (float t = 0; t < seconds; t += Clock)
            {
                Controls.AutoMove = new Vector2(Mathf.Sin(t*.9f), t%8 < 6 ? 1 : -1);
                Controls.AutoLook = new Vector2(Mathf.Sin(t*.6f)*50, 0);
                yield return null;
            }
            Controls.LetGo();
            yield return Shot("drive_"+v.Title);
            v.Exit();
            yield return null;
            // Asked from both sides, because the walls of a house have only one.
            Vector3 seat = v.transform.position+Vector3.up*1.2f, stands = Game.Hero.transform.position+Vector3.up*1.2f;
            Check($"{v.Title}: whoever gets out does not stand behind a wall, vehicle {seat:0.0}, hero {stands:0.0}", !Physics.Linecast(seat, stands, L.Sight, QueryTriggerInteraction.Ignore) && !Physics.Linecast(stands, seat, L.Sight, QueryTriggerInteraction.Ignore));
            yield return Wait(1.2f);
            watch.Hold();
            // Out of the way of the next one, and none inside of another.
            v.Place(at+Quaternion.Euler(0, yaw, 0)*Vector3.back*(60+14*parked++)+Vector3.up*.2f, yaw);
        }

        /// <summary>Runs the mech into corners and along walls: its body must never stand in a house.</summary>
        IEnumerator Colossus(List<(Vector3 p, Vector3 d)> spots)
        {
            var v = Vehicle.All.OfType<Mech>().FirstOrDefault();
            if (!v) yield break;
            static bool In(Vector3 p, float r) => Physics.CheckCapsule(p+Vector3.up*3, p+Vector3.up*4.9f, r, L.Sight, QueryTriggerInteraction.Ignore);
            Vector3 home = v.transform.position; float turned = v.transform.eulerAngles.y;
            int places = 0, pictures = 0, bad = 0; float way = 0; string where = "";
            foreach (var (p, d) in spots)
            {
                Vector3 start = p+d*6;
                if (In(start, 1.6f) || Physics.Linecast(p+d*.5f+Vector3.up*3, start+Vector3.up*3, L.Sight, QueryTriggerInteraction.Ignore)) continue;
                places++;
                float yaw = Quaternion.LookRotation(-d).eulerAngles.y;
                v.Place(start, yaw);
                Game.Hero.Teleport(start+Vector3.up*.2f, yaw);
                yield return Wait(.4f);
                v.Enter();
                int here = 0; Vector3 last = v.transform.position;
                for (float t = 0; t < 5; t += Clock)
                {
                    Cam.Yaw = yaw;
                    Controls.AutoMove = new Vector2(Mathf.Sin(t*2.5f)*.9f, 1);
                    yield return null;
                    pictures++;
                    way += Kit.Flat(v.transform.position-last).magnitude; last = v.transform.position;
                    if (In(last, .9f)) here++;
                }
                bad += here;
                if (here > 0) where += $", {here} at {last:0.0}";
                Controls.LetGo();
                v.Exit();
                yield return Wait(.5f);
            }
            v.Place(home, turned);
            Check($"Colossus: never stands in a wall, {places} corners and walls, {bad} of {pictures} pictures{where}", places >= 5 && bad == 0);
            Check($"Colossus: keeps walking along walls ({way/Mathf.Max(1, places):0.0} m at each place)", way > places*4);
        }

        // ---------------------------------------------------------------- the part
        IEnumerator CameraPart(string[] scenes)
        {
            course = scenes;
            watched.Clear();
            story.Clear();
            var h = Game.Hero;
            Look.Rate = 0;
            Look.Drift = false;
            Look.Set(Sky.Clear, true);
            Look.Hour = 14;
            Game.God = true;
            StartCoroutine(Watch_());
            var walls = Spots(8, 12, (p, d) =>
            {
                if (!Wall(p, d, 4, out var w)) return (false, p, d);
                Vector3 at = new Vector3(w.point.x, p.y, w.point.z)+w.normal*.5f;
                return (Room(at), at, w.normal);
            });
            var corners = Spots(6, 12, (p, d) =>
            {
                Vector3 side = Vector3.Cross(Vector3.up, d);
                if (!Wall(p, d, 6, out var a) || Vector3.Dot(-a.normal, d) < .9f || !Wall(p, side, 6, out var b) || Vector3.Dot(-b.normal, side) < .9f) return (false, p, d);
                Vector3 at = p+d*(a.distance-.6f)+side*(b.distance-.6f);
                return (Room(at), at, -(d+side).normalized);
            });
            log.AppendLine($"  {walls.Count} walls, {corners.Count} corners");
            foreach (var (name, form, armour) in new[] { ("person", Form.Civilian, "halcyon"), ("suit", Form.Suit, "halcyon"), ("heavy", Form.Suit, "basalt") })
            {
                yield return Dress(form, armour);
                if (Wanted("walls")) yield return Scene("walls "+name, Walls(walls));
                if (Wanted("corners")) yield return Scene("corners "+name, Walls(corners));
                if (Wanted("rooms")) yield return Scene("rooms "+name, Rooms(new[] { "shop_counter", "home_inside", "tea_inside", "metro_center", "arcade_cab_1", "metro_in", "workbench" }));
                if (Wanted("mirror") && name == "suit") yield return Scene("beside a mirror", Mirrors());
                if (Wanted("street"))
                {
                    yield return Place(World.On("plaza_center")+new Vector3(0, 0, 34), Vector3.forward);
                    yield return Scene("street "+name, Street(name == "heavy" ? 25 : 30));
                }
            }
            yield return Dress(Form.Suit, "halcyon");
            Vector3 open = World.On("plaza_center")+new Vector3(0, 0, 34);
            if (Wanted("fight"))
            {
                yield return Place(open, Vector3.forward);
                Troop(open, p => Foe.Spawn<Skitter>(p, 0).Health *= 6, p => Foe.Spawn<Lancer>(p, 0).Health *= 6, p => Foe.Spawn<Brute>(p, 0).Health *= 6, p => Foe.Spawn<Skitter>(p, 0).Health *= 6);
                StartCoroutine(Later("fight", 6));
                yield return Scene("fight in the open", Battle(() => false, 30), null, true);
                Clear();
                yield return Wait(.5f);
                Vector3 at = walls.Count > 2 ? walls[2].p : open;
                yield return Place(at, walls[2].d);
                Troop(at+walls[2].d*3, p => Foe.Spawn<Lancer>(p, 0).Health *= 6, p => Foe.Spawn<Brute>(p, 0).Health *= 6, p => Foe.Spawn<Skitter>(p, 0).Health *= 6);
                StartCoroutine(Later("fight_wall", 6));
                yield return Scene("fight at a wall", Battle(() => false, 30), null, true);
                Clear();
            }
            if (Wanted("lock")) yield return LockScene(open);
            if (Wanted("postmaster"))
            {
                Vector3 at = World.On(Duel.Anchor);
                float yaw = World.Yaw(Duel.Anchor);
                yield return Place(at+Quaternion.Euler(0, yaw, 0)*Vector3.forward*-10, Quaternion.Euler(0, yaw, 0)*Vector3.forward);
                Duel.Begin(at, yaw, () => { });
                yield return Until(() => Postmaster.Now, 5);
                yield return Wait(3);
                StartCoroutine(Later("duel", 8));
                yield return Scene("duel", Battle(() => !Postmaster.Now, 40), Postmaster.Now, true);
                Duel.Cancel();
                yield return Wait(.5f);
                Clear();
            }
            if (Wanted("mawgrid"))
            {
                Vector3 at = World.On("boss_spawn");
                yield return Place(at+Vector3.back*22, Vector3.forward);
                var boss = Mawgrid.Spawn(at, 180);
                yield return Until(() => !Cam.Directing, 12);
                yield return Wait(5);
                yield return Until(() => !Cam.Directing, 12);
                StartCoroutine(Later("giant", 6));
                StartCoroutine(Later("giant_near", 18));
                yield return Scene("giant", Battle(() => !Mawgrid.Now, 45), boss, true);
                if (boss) Destroy(boss.gameObject);
                yield return Wait(1);
            }
            if (Wanted("air"))
            {
                yield return Place(open, Vector3.forward);
                StartCoroutine(Later("air", 9));
                yield return Scene("flight between houses", Airborne(45));
                if (h.Flying) Controls.Press("fly");
                yield return Wait(2);
            }
            if (Wanted("arch")) yield return Arch();
            if (Wanted("lifts")) yield return Scene("on moving plates", Lifts());
            if (Wanted("drive"))
            {
                Vector3 road = World.On("race_start");
                float yaw = World.Yaw("race_start");
                yield return Scene("Kestrel", Drive(Game.Car, road+Vector3.up*.4f, yaw, 14));
                foreach (var v in Vehicle.All.ToArray()) if (v && v != Game.Car && (v is Tank || v is Mech || v is Board)) yield return Scene(v.Title, Drive(v, road+Vector3.up*.4f, yaw, 9));
            }
            if (Wanted("colossus")) yield return Colossus(corners.Concat(walls).ToList());
            if (Wanted("sizes")) yield return BodySizes(open);
            if (Wanted("talks")) yield return Talks(open, walls);
            if (Wanted("states")) yield return States(open);
            if (Wanted("modes")) yield return Modes(open, walls);
            if (Environment.GetCommandLineArgs().Contains("-nexus-films")) yield return Films(open, walls, corners);
            Game.God = false;
            var s = new StringBuilder("scene;pictures;in a wall;in a body;player seen %;points of the body seen %;largest jump m;jumps over 0.5 m;turned by itself deg;trembling mm;largest trembling mm;boss and player in the picture %;back to a wall %;player seen with these %;player seen, with elbows %;stood aside;camera ms;camera ms at most;situations\n");
            foreach (var w in watched) s.AppendLine(w.Row);
            Table("camera", s);
            Table("camera_story", new StringBuilder(Cam.Traced+"\n").Append(story));
            Judge();
        }
        /// <summary>A target that circles and jumps is kept in view while the hero walks around it.</summary>
        IEnumerator LockScene(Vector3 open)
        {
            var h = Game.Hero;
            yield return Place(open, Vector3.forward);
            var f = Dummy<Lancer>(open+Vector3.forward*8, 90000);
            yield return Wait(.5f);
            Aim(f.Center);
            yield return null;
            Controls.Press("lock");
            yield return Wait(.2f);
            Check("the lock takes the enemy in front", h.Lock != null);
            IEnumerator Around()
            {
                for (float t = 0; t < 10; t += Clock)
                {
                    if (f) f.transform.position = open+Quaternion.Euler(0, t*70, 0)*Vector3.forward*(8+4*Mathf.Sin(t));
                    Controls.AutoMove = new Vector2(Mathf.Sin(t), Mathf.Cos(t*.7f));
                    yield return null;
                }
            }
            yield return Scene("locked on", Around(), f, true);
            h.Lock = null;
            Clear();
        }

        /// <summary>Conversations in the open and with the back to a wall: the camera of the talk stays out of walls and heads and shows the one who speaks.</summary>
        IEnumerator Talks(Vector3 open, IList<(Vector3 p, Vector3 d)> walls)
        {
            var h = Game.Hero;
            yield return Dress(Form.Civilian, "halcyon");
            var end = new WaitForEndOfFrame();
            int frames = 0, wall = 0, head = 0, face = 0, n = 0;
            string first = "";
            foreach (var (p, d) in new[] { (open, Vector3.forward) }.Concat(walls.Take(5)))
            {
                yield return Place(p+d*.3f, d);
                Vector3 to = p+d*2.1f;
                if (Kit.Ground(to+Vector3.up, out var g, 1, 4)) to = g.point;
                var other = Actor.Make("Ondra", to, Angle(-d), Game.I.transform);
                yield return null;
                bool over = false;
                Conversation.Play(CampaignTalks.Get("ch2_brief"), new List<Actor> { other }, () => over = true);
                float line = 0;
                for (float t = 0; t < 40 && !over; t += Clock)
                {
                    if ((line += Clock) > 1.3f) { line = 0; Controls.Press("use"); }
                    if (line > .6f && line-Clock <= .6f && n < 12 && t < 5) { n++; yield return Shot("talk"); }
                    yield return end;
                    if (!Cam.Directing || !Conversation.Active) continue;
                    frames++;
                    Vector3 c = Cam.Position, own = h.Rig.HeadBone.position+Vector3.up*.08f;
                    if (Physics.CheckSphere(c, .07f, L.Sight, QueryTriggerInteraction.Ignore)) { wall++; if (first == "") first = $"wall at {c:0.00}"; }
                    if ((c-own).magnitude < .3f || (c-other.Head).magnitude < .3f) { head++; if (first == "") first = $"head at {c:0.00}"; }
                    bool Sees(Vector3 q) => Cam.OnScreen(q, out _) && !Physics.Linecast(c, q, L.Sight, QueryTriggerInteraction.Ignore);
                    if (Sees(own) || Sees(other.Head)) face++;
                }
                Conversation.Cancel();
                Destroy(other.gameObject);
                yield return Wait(.3f);
            }
            Controls.LetGo();
            Check($"talks: camera never in a wall or a head ({wall} and {head} of {frames} pictures) {first}", frames > 200 && wall+head == 0);
            Check($"talks: a face is seen in {face*100f/Mathf.Max(1, frames):0.0} % of the pictures", face >= frames*.99f);
        }

        /// <summary>
        /// The same hero as small as a cat and as tall as a house, on the open square and in a street: does the camera fit every size? The body is only scaled for
        /// the pictures, it does not walk, because the movement still counts with a capsule of 1.8 m.
        /// </summary>
        IEnumerator BodySizes(Vector3 open)
        {
            var h = Game.Hero;
            yield return Dress(Form.Suit, "halcyon");
            yield return Straight();
            var b = h.Body;
            var foot = h.GetComponent<CharacterController>();
            var (tall, view, step) = (b.Height, b.Camera, foot.stepOffset);
            foot.stepOffset = .05f;
            foreach (float t in new[] { .3f, .8f, 3, 6, 12, 25 })
            {
                b.Height = t;
                b.Camera = CameraDef.Sized(t);
                h.transform.localScale = Vector3.one*(t/1.8f);
                foreach (var (name, p, d) in new[] { ("square", open, Vector3.forward), ("street", laneAt+laneTo*25, laneTo) })
                {
                    IEnumerator Stand()
                    {
                        watch.Told = true;
                        watch.Large = t/1.8f;
                        watch.Hold();
                        yield return Place(p, d);
                        yield return Wait(.6f);
                        watch.Cut();
                        yield return LookAround(4.2f);
                        Cam.Yaw = Angle(d)+25;
                        Cam.Pitch = 8;
                        yield return Wait(1);
                    }
                    yield return Scene($"{t:0.0} m, {name}", Stand());
                    yield return Shot($"size_{t*100:0}cm_{name}");
                }
            }
            b.Height = tall;
            b.Camera = view;
            h.transform.localScale = Vector3.one;
            foot.stepOffset = step;
            yield return Place(open, Vector3.forward);
        }

        /// <summary>What must not be left over from one state of the camera in the next.</summary>
        IEnumerator States(Vector3 open)
        {
            var h = Game.Hero;
            yield return Dress(Form.Suit, "halcyon");
            yield return Place(open, Vector3.forward);
            h.TakeOff();
            for (float t = 0; t < 1.5f; t += Clock) { Controls.AutoMove = new Vector2(1, .4f); Controls.AutoLook = new Vector2(140, 0); yield return null; }
            float roll = Cam.Roll;
            Controls.LetGo();
            h.Teleport(open+Vector3.up*.1f, 0);
            yield return null;
            Check($"the camera is level right after a teleport out of a curve (was {roll:0.0}, is {Cam.Roll:0.0} degrees)", Mathf.Abs(Cam.Roll) < .3f);
            yield return Wait(.5f);

            // The lock must not outlive the enemy's reach, a vehicle or a defeat.
            var f = Dummy<Lancer>(open+Vector3.forward*8, 90000);
            yield return Wait(.4f);
            Aim(f.Center);
            yield return null;
            Controls.Press("lock");
            yield return Wait(.2f);
            Game.Car.Place(open+Vector3.right*4, 0);
            yield return Wait(.3f);
            Game.Car.Enter();
            yield return Wait(.3f);
            bool kept = h.Lock != null;
            Game.Car.Exit();
            Check("getting into a vehicle ends the lock", !kept);
            h.Lock = null;
            yield return Wait(.3f);
            Game.God = false;
            yield return Place(open, Vector3.forward);
            Aim(f.Center);
            yield return null;
            Controls.Press("lock");
            yield return Wait(.2f);
            h.Invulnerable = 0;
            h.Take(new Hit { Damage = 99999, Dir = Vector3.back });
            bool dead = h.Dead;
            yield return Wait(.6f);
            yield return Shot("death");
            yield return Until(() => !h.Dead, 12);
            Check("the lock ends with a defeat", dead && h.Lock == null);
            h.Lock = null;
            Game.God = true;
            Clear();
            yield return Wait(.5f);

            // A cut scene that starts while the shake or a scope is on ends in the normal picture.
            yield return Place(open, Vector3.forward);
            float fov = Cam.View.fieldOfView;
            Cam.Direct(null, new Cam.Shot { A = open+new Vector3(3, 3, -5), B = open+new Vector3(-3, 3, -5), LookA = open, LookB = open, Time = .8f, FovA = 20 });
            yield return Wait(.3f);
            Check("a directed shot runs and locks the controls", Cam.Directing && Controls.Locked);
            yield return Until(() => !Cam.Directing, 3);
            yield return null;
            Check($"after a directed shot the picture is back at once (opening {fov:0} -> {Cam.View.fieldOfView:0})", Mathf.Abs(Cam.View.fieldOfView-fov) < 3 && !Controls.Locked);

            // Through a scope neither body nor weapon are drawn. A scene that begins at that moment must show both again.
            Game.Profile.Add("longshore", 1, true);
            Game.Profile.Equip("longshore", 1);
            Controls.Press("weapon1");
            yield return Wait(.8f);
            Controls.Keep("aim", true);
            yield return Until(() => Cam.Mode == "scope", 3);
            yield return Wait(.5f);
            bool gone = !Watcher.Shown(h);
            Cam.Direct(null, new Cam.Shot { A = open+new Vector3(2, 2, -4), B = open+new Vector3(-2, 2, -4), LookA = open+Vector3.up, LookB = open+Vector3.up, Time = .8f });
            yield return Wait(.3f);
            bool there = Watcher.Shown(h);
            Controls.Keep("aim", false);
            yield return Until(() => !Cam.Directing, 3);
            Check($"a directed shot that begins in a scope shows the hero (hidden in the scope {gone}, seen in the shot {there})", gone && there);
            Game.Profile.Equip("lark", 1);
            yield return Wait(.3f);
        }

        /// <summary>Every situation once, brought about by playing, with a picture. The name says which one the camera thinks it is in.</summary>
        IEnumerator Modes(Vector3 open, IList<(Vector3 p, Vector3 d)> walls)
        {
            var h = Game.Hero;
            var missed = new List<string>();
            IEnumerator See(string id, float wait = .1f)
            {
                yield return Until(() => Cam.Mode == id, 2.5f);
                if (Cam.Mode != id) missed.Add($"{id} (was {Cam.Mode})");
                yield return Wait(wait);
                yield return Shot("mode_"+id);
            }
            IEnumerator Start_(Form f = Form.Suit)
            {
                Controls.LetGo();
                Clear();
                if (h.Form != f) yield return Dress(f, "halcyon");
                if (h.Flying) Controls.Press("fly");
                watch.Hold();
                yield return Place(open, Vector3.forward);
                yield return Wait(.4f);
                watch.Cut();
            }
            yield return Straight();
            watch = new Watcher { Name = "all situations" };
            watched.Add(watch);
            Cam.Trace = watch.Hear;
            yield return Start_();
            yield return See("explore", .6f);
            watch.Hold();
            yield return Place(laneAt, laneTo);
            watch.Cut();
            Controls.AutoMove = Vector2.up;
            Controls.Keep("boost", true);
            yield return See("sprint", .8f);
            Controls.Keep("down", true);
            yield return See("slide", .25f);
            Controls.LetGo();
            yield return Wait(1);
            Controls.Keep("down", true);
            yield return See("crouch", .4f);
            yield return Start_();
            h.Teleport(open+Vector3.up*22, 0);
            yield return See("fall", .1f);
            yield return Start_();
            Controls.Press("jump");
            yield return Wait(.2f);
            Controls.Press("fly");
            yield return See("fly", .8f);
            Controls.AutoMove = Vector2.up;
            Controls.AutoLook = new Vector2(0, 30);
            yield return Wait(.5f);
            Controls.AutoLook = null;
            Controls.Keep("boost", true);
            yield return See("fast", .8f);
            yield return Start_();
            // Weapons by size.
            foreach (var (gun, id) in new[] { ("vesper", "aim_light"), ("lark", "aim"), ("arclight", "aim_heavy"), ("longshore", "scope") })
            {
                Game.Profile.Add(gun, 1, true);
                Game.Profile.Equip(gun, 1);
                Controls.Press("weapon1");
                yield return Wait(.8f);
                if (h.Guns.ItemId != gun) { h.Guns.Swap(0); yield return Wait(.5f); }
                Controls.Keep("aim", true);
                yield return See(id, .5f);
                Controls.Keep("aim", false);
                yield return Wait(.4f);
            }
            Game.Profile.Equip("lark", 1);
            yield return Start_();
            var f = Dummy<Skitter>(open+Vector3.forward*9, 90000);
            f.Awake = true;
            yield return See("fight", .8f);
            Controls.Press("melee");
            yield return See("melee", .2f);
            yield return Start_();                              // the strike has carried the hero to the opponent
            f = Dummy<Skitter>(open+Vector3.forward*9, 90000);
            f.Awake = true;
            Aim(f.Center);
            yield return null;
            Controls.Press("lock");
            yield return See("lock", .7f);
            h.Lock = null;
            yield return Start_();
            var big = Dummy<Brute>(open+Vector3.forward*10, 90000);
            big.Awake = true;
            yield return See("boss", 1);
            yield return Start_();
            Controls.Press("overdrive");
            h.Energy = h.MaxEnergy;
            yield return See("change", .5f);
            yield return Wait(2);
            yield return Start_();
            var side = Spots(1, 1, (p, d) =>
            {
                if (!Wall(p, d, 5, out var w)) return (false, p, d);
                bool ok = Along(new[] { (new Vector3(w.point.x, p.y, w.point.z)+w.normal*.5f, w.normal) }, out var s, out var a);
                return (ok, s, a);
            }, 4);
            if (side.Count > 0)
            {
                watch.Hold();
                yield return Place(side[0].p, side[0].d);
                watch.Cut();
                Controls.AutoMove = Vector2.up;
                Controls.Keep("boost", true);
                yield return Wait(.4f);
                Controls.Press("jump");
                Controls.Keep("jump", true);
                yield return See("wall", .15f);
                Controls.LetGo();
            }
            else missed.Add("wall (no straight one found)");
            // Free flight of the photo mode: straight at a wall and into the ground, while the game stands still.
            yield return Start_();
            if (walls.Count > 0) yield return Place(walls[0].p+walls[0].d*3, -walls[0].d);
            Hud.Open("photo", null);
            Vector3 stood = h.transform.position;
            int inside = 0;
            float went = 0;
            for (float t = 0; t < 5; t += Clock)
            {
                Vector3 was = Cam.Position;
                Controls.AutoMove = Vector2.up;
                Controls.AutoLook = new Vector2(t < 1.5f ? 0 : 50, t < 1.5f ? 0 : -18);
                yield return null;
                went += (Cam.Position-was).magnitude;
                if (Physics.CheckSphere(Cam.Position, .07f, L.Sight, QueryTriggerInteraction.Ignore)) inside++;
            }
            Controls.LetGo();
            for (float t = 0; t < 1.2f; t += Clock)
            {
                Turn(h.Center);
                Controls.AutoMove = (Cam.Position-h.Center).magnitude > 4 ? new Vector2(0, 1) : new Vector2(.6f, 0);
                yield return null;
            }
            Controls.LetGo();
            yield return Shot("mode_photo");
            bool free = Cam.Free;
            float left = (h.transform.position-stood).magnitude;      // before the game goes on: then the hero finishes the step it had begun
            Hud.Close();
            yield return null;
            yield return null;
            float back = (Cam.Position-h.Center).magnitude;
            Check($"photo mode flies ({went:0.0} m, free {free}), stays out of walls ({inside} pictures inside), leaves the hero where they are ({left:0.000} m) and gives the picture back ({back:0.0} m, free {Cam.Free})", free && went > 4 && inside == 0 && left < .05f && !Cam.Free && back < 7);
            yield return Start_();
            Game.Car.Place(open+Vector3.right*4, 0);
            yield return Wait(.3f);
            Game.Car.Enter();
            yield return See("ride", 1);
            Game.Car.Exit();
            yield return Wait(.5f);
            Check($"every situation has its picture{(missed.Count > 0 ? ", missing: "+string.Join(", ", missed) : "")}", missed.Count == 0);
            yield return Start_();
            Done();
        }

        /// <summary>A start beside a wall that goes on for a while, with free ground along it.</summary>
        static bool Along(IList<(Vector3 p, Vector3 d)> walls, out Vector3 start, out Vector3 along)
        {
            foreach (var (p, d) in walls)
                for (int s = -1; s <= 1; s += 2)
                {
                    along = Vector3.Cross(Vector3.up, d)*s;
                    start = p+d*.2f;
                    bool ok = true;
                    for (float m = 0; ok && m < 14; m += 1)
                        ok = Physics.Raycast(start+along*m+Vector3.up*1.2f, -d, 1.1f, L.Sight, QueryTriggerInteraction.Ignore) && Physics.Raycast(start+along*m+Vector3.up*2.6f, -d, 1.1f, L.Sight, QueryTriggerInteraction.Ignore)
                            && !Physics.CheckCapsule(start+along*m+Vector3.up*.6f, start+along*m+Vector3.up*2.4f, .36f, L.Solid, QueryTriggerInteraction.Ignore);
                    if (ok) return true;
                }
            start = along = Vector3.zero;
            return false;
        }

        IEnumerator Films(Vector3 open, IList<(Vector3 p, Vector3 d)> walls, IList<(Vector3 p, Vector3 d)> corners)
        {
            watch = new Watcher { Name = "films" };
            yield return Dress(Form.Suit, "halcyon");
            yield return Place(open, Vector3.forward);
            yield return Film_("street", Street(12));
            if (corners.Count > 0) yield return Film_("corner", Walls(corners.Take(1).ToList()));
            yield return Film_("room", Rooms(new[] { "home_inside" }));
            yield return Place(open, Vector3.forward);
            yield return Film_("flight", Airborne(12));
            watch = null;
        }

        void Judge()
        {
            foreach (var w in watched)
            {
                if (w.Told)
                {
                    log.AppendLine($"  {w.Name}: {w.Wall} of {w.Frames} pictures in a wall, seen in {w.SeenShare:0.0} %, largest jump {w.Jump:0.00} m, for a person that would be {w.Jump/w.Large:0.00} m");
                    continue;
                }
                bool fight = w.Steered;
                Check($"{w.Name}: camera never in a wall or a body ({w.Wall} and {w.Body} of {w.Frames} pictures)", w.Wall == 0 && w.Body == 0);
                if (w.Judged > 200) Check($"{w.Name}: the player is seen in {w.WholeShare:0.0} % of the pictures (middle of the body only: {w.SeenShare:0.0} %)", w.WholeShare >= (fight ? 97 : 99.5f));
                Check($"{w.Name}: largest jump of the camera {w.Jump:0.00} m", w.Jump <= .5f);
                if (w.Bosses > 60) Check($"{w.Name}: opponent and player together in {w.FramedShare:0} % of the pictures", w.FramedShare >= 90);
            }
        }
    }
}
#endif
