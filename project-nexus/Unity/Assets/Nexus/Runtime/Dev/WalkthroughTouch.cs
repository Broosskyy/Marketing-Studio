#if NEXUS_SIM
namespace Nexus { public sealed partial class Walkthrough { System.Collections.IEnumerator Touching(string what) => Wait(0); System.Collections.IEnumerator Phones() => Wait(0); } }
#else
using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using UnityEngine.UI;
using TouchPhase = UnityEngine.InputSystem.TouchPhase;
using Way = Nexus.Stand;

namespace Nexus
{
    /// <summary>
    /// The game played with simulated fingers only, in the shape of a phone or a tablet: start with -nexus-phone phone|small|tablet.
    /// Parts: touch (opening, flight, fight, vehicles, blocks, arcade, a dialogue), touchmenu (places of the buttons, all menus, settings, editor), touchnet (a practice match).
    /// The fingers go through a virtual touchscreen of the input system, so the way from the glass to the hero is the real one.
    /// What this cannot show: how it feels in the hand, how fast a phone is, and anything only Android does.
    /// </summary>
    public sealed partial class Walkthrough
    {
        /// <summary>A pane of glass and the fingers on it.</summary>
        sealed class Glass
        {
            readonly Touchscreen screen;
            readonly Dictionary<int, Vector2> at = new Dictionary<int, Vector2>();
            int next = 1;
            public Glass() { screen = InputSystem.AddDevice<Touchscreen>("test glass"); }
            public void Gone() { InputSystem.RemoveDevice(screen); }
            void Send(int id, Vector2 p, TouchPhase ph, Vector2 d = default) => InputSystem.QueueStateEvent(screen, new TouchState { touchId = id, position = p, delta = d, phase = ph, pressure = 1 });
            public int Down(Vector2 p) { int id = next++; at[id] = p; Send(id, p, TouchPhase.Began); return id; }
            public void To(int id, Vector2 p) { if (!at.TryGetValue(id, out var o) || (o-p).sqrMagnitude < .01f) return; at[id] = p; Send(id, p, TouchPhase.Moved, p-o); }
            public void Up(int id) { if (!at.TryGetValue(id, out var p)) return; at.Remove(id); Send(id, p, TouchPhase.Ended); }
            public void Lift() { foreach (int id in at.Keys.ToArray()) Up(id); }
            public Vector2 At(int id) => at.TryGetValue(id, out var p) ? p : default;
            public bool On(int id) => at.ContainsKey(id);
        }
        Glass glass;
        int left = -1, right = -1;
        string rightKey;

        // ---- where things are
        static TouchPad Touch_ => TouchPad.I;
        static Vector2 Px(Vector2 dp) => dp*Device.Density+Device.Safe.position;
        static TouchPad.Key Key_(string id) => Touch_.Visible ? Touch_.Shown.FirstOrDefault(k => k.Id == id) : null;
        static Vector2 Mid(Component c) { var v = new Vector3[4]; ((RectTransform)c.transform).GetWorldCorners(v); return (v[0]+v[2])/2; }

        // ---- the left thumb
        Vector2 stickFrom;
        /// <summary>Holds the stick in a direction. 1 is the rim, more than 1.3 is a sprint.</summary>
        void Stick(Vector2 v)
        {
            float r = TouchLayout.Big(TouchLayout.Stick, Touch_.Area)*.5f*Device.Density;
            if (left < 0 || !glass.On(left)) { stickFrom = Px(TouchLayout.Where(Touch_.Stand, TouchLayout.Stick, Touch_.Area)); left = glass.Down(stickFrom); return; }
            glass.To(left, stickFrom+Vector2.ClampMagnitude(v, 1.5f)*r);
        }
        void StickUp() { if (left >= 0) glass.Up(left); left = -1; }
        /// <summary>Stick direction for a place in the world, whatever the camera looks at.</summary>
        void StickTo(Vector3 to, float mag)
        {
            Vector3 d = Kit.Flat(to-Game.Hero.transform.position);
            float a = (Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg-Cam.Yaw)*Mathf.Deg2Rad;
            Stick(new Vector2(Mathf.Sin(a), Mathf.Cos(a))*mag);
        }

        // ---- the right thumb
        /// <summary>Free glass for turning the view.</summary>
        static Vector2 Free()
        {
            var a = Touch_.Area;
            for (float y = .74f; y > .2f; y -= .06f)
                for (float x = .58f; x < .95f; x += .05f)
                {
                    var p = new Vector2(a.x*x, a.y*y);
                    if (Touch_.Shown.All(k => (k.At-p).magnitude > Mathf.Max(k.Wide, k.Size)*.5f+34)) return p;
                }
            return new Vector2(a.x*.58f, a.y*.74f);
        }
        void RightUp() { if (right >= 0) glass.Up(right); right = -1; rightKey = null; }
        /// <summary>Turns the view towards a place by dragging: on free glass, or on a button that is held meanwhile. Lifts and sets down again at the edge like a thumb does. Returns the error in degrees.</summary>
        float LookAt(Vector3 at, string key = null)
        {
            Vector3 d = at-Cam.Position;
            float yaw = Mathf.DeltaAngle(Cam.Yaw, Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg), pitch = Cam.Pitch+Mathf.Asin(Mathf.Clamp(d.normalized.y, -1, 1))*Mathf.Rad2Deg;
            float off = new Vector2(yaw, pitch).magnitude;
            if (right >= 0 && (rightKey != key || !glass.On(right))) { RightUp(); return off; }
            if (right < 0)
            {
                var k = key == null ? null : Key_(key);
                if (key != null && k == null) return off;
                right = glass.Down(k != null ? Px(k.At) : Px(Free()));
                rightKey = key;
                return off;
            }
            Vector2 step = Vector2.ClampMagnitude(new Vector2(yaw, pitch)/(.42f*TouchLayout.Look)*.35f, 16)*Device.Density, to = glass.At(right)+step;
            var s = Device.Safe;
            if (to.x < s.x+s.width*.46f || to.x > s.xMax-6 || to.y < s.y+6 || to.y > s.yMax-6) { RightUp(); return off; }
            glass.To(right, to);
            return off;
        }

        // ---- taps
        IEnumerator Frames(int n) { for (int i = 0; i < n; i++) yield return null; }
        IEnumerator TapAt(Vector2 p) { int id = glass.Down(p); yield return Frames(3); glass.Up(id); yield return Frames(3); }
        /// <summary>Taps a button of the pad. hit tells whether it was there.</summary>
        IEnumerator Touch(string id, float hold = 0)
        {
            yield return Until(() => Key_(id) != null, 1.5f);
            var k = Key_(id);
            hit = k != null;
            if (!hit) { log.AppendLine($"  no button {id} in {Touch_.Stand}, shown: {string.Join(" ", Touch_.Shown.Select(x => x.Id))}"); yield break; }
            int f = glass.Down(Px(k.At));
            if (hold > 0) yield return Wait(hold); else yield return Frames(3);
            glass.Up(f);
            yield return Frames(3);
        }
        /// <summary>Opens a button with bubbles and slides onto one of them.</summary>
        IEnumerator Slide(string main, string id, float hold = 0)
        {
            hit = false;
            yield return Until(() => Key_(main) != null, 1.5f);
            var k = Key_(main);
            if (k == null) { log.AppendLine($"  no button {main} in {Touch_.Stand}"); yield break; }
            Vector2 a = Px(k.At);
            int f = glass.Down(a);
            yield return Frames(4);
            var b = Key_(id);
            if (b != null)
            {
                Vector2 to = Px(b.At);
                for (int i = 1; i <= 6; i++) { glass.To(f, Vector2.Lerp(a, to, i/6f)); yield return null; }
                if (hold > 0) yield return Wait(hold); else yield return Frames(2);
                hit = true;
            }
            else log.AppendLine($"  no bubble {id} at {main}, shown: {string.Join(" ", Touch_.Shown.Select(x => x.Id))}");
            glass.Up(f);
            yield return Frames(3);
        }
        /// <summary>Taps a menu button with a finger. Drags the list it is in until it can be reached.</summary>
        IEnumerator Poke(Func<Button> find, string name)
        {
            hit = false;
            yield return Until(() => find(), 3);
            yield return Frames(2);
            var b = find();
            if (!b) { log.AppendLine($"  no button {name} on screen {Hud.Screen}"); yield break; }
            var list = b.GetComponentInParent<ScrollRect>();
            for (int i = 0; list && i < 30; i++)
            {
                var c = new Vector3[4];
                list.viewport.GetWorldCorners(c);
                float y = Mid(b).y, edge = 26*Device.Density;
                if (y > c[0].y+edge && y < c[2].y-edge) break;
                float way = Mathf.Clamp(y < c[0].y+edge ? c[2].y-edge*2-y : c[0].y+edge*2-y, (c[0].y-c[2].y)*.6f, (c[2].y-c[0].y)*.6f);
                Vector2 from = new Vector2((c[0].x+c[2].x)*.5f, way > 0 ? c[0].y+edge*.7f : c[2].y-edge*.7f);
                yield return Pull(from, from+Vector2.up*way);
                b = find();
                if (!b) yield break;
                list = b.GetComponentInParent<ScrollRect>();
            }
            yield return TapAt(Mid(b));
            hit = true;
            yield return Frames(2);
        }
        IEnumerator Poke(string label) => Poke(() => Labelled(Loc.T(label)), label);
        IEnumerator Pull(Vector2 a, Vector2 b)
        {
            int f = glass.Down(a);
            yield return Frames(2);
            for (int i = 1; i <= 10; i++) { glass.To(f, Vector2.Lerp(a, b, i/10f)); yield return null; }
            yield return Frames(6);   // standing still before lifting, otherwise the list rolls on
            glass.Up(f);
            yield return Frames(3);
        }

        // ---- the run
        IEnumerator Touching(string what)
        {
            InputSystem.settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus;   // the window of a test need not be in front
            glass = new Glass();
            yield return Wait(3);
            log.AppendLine($"  screen {Screen.width}x{Screen.height}, {Device.Density:0.00} pixels per dp, {Screen.width/Device.Density:0}x{Screen.height/Device.Density:0} dp, class {Device.Class}, level {Settings.LevelNames[Settings.Level]}, a simulation on Windows and not a phone");
            Check("the game takes this start for a handheld", Device.Handheld);
            if (what == "touchmenu") yield return TouchMenus();
            else if (what == "touchnet") yield return TouchNet();
            else yield return TouchPlay();
            glass.Lift();
            yield return Frames(3);
            glass.Gone();
        }

        /// <summary>From the title into a new story, all by tapping.</summary>
        IEnumerator Fresh()
        {
            yield return Poke(() => Labelled("Start the story") ?? Labelled("New story"), "Start the story");
            yield return Wait(.5f);
            if (Labelled("Start over")) yield return Poke("Start over");
            yield return Wait(.3f);
            yield return Poke("Step by step");
            yield return Until(() => Game.State == Mode.Play && Cam.Directing, 8);
        }

        void Pad__(string name)
        {
            var clash = TouchLayout.Clashes(Touch_.Stand, Touch_.Area);
            var small = Touch_.Shown.Where(k => Mathf.Min(k.Size, k.Wide > k.Size ? 48 : k.Size) < 47.5f*Mathf.Min(1, TouchLayout.Scale(Touch_.Area))).Select(k => k.Id).ToList();
            Check($"{name}: {Touch_.Shown.Count} buttons, none on another one{(clash.Count > 0 ? " "+string.Join(", ", clash.Select(c => c.Item1.Id+"/"+c.Item2.Id)) : "")}, none too small {string.Join(" ", small)}", Touch_.Visible && clash.Count == 0 && small.Count == 0);
        }

        IEnumerator TouchPlay()
        {
            measuring = true;
            Check("the pad is hidden in the menu", !Touch_.Visible);
            yield return Fresh();
            yield return Wait(1.5f);
            yield return Shot("cutscene");
            Check("a cutscene shows only the button to skip it", Touch_.Visible && Touch_.Shown.Count == 1 && Touch_.Shown[0].Id == "skip");
            yield return Touch("skip");
            yield return Until(() => !Cam.Directing, 2);
            Check("a tap skips the cutscene", !Cam.Directing && !Controls.Locked);
            var h = Game.Hero;
            yield return Wait(.6f);
            Pad__("on foot");
            yield return Shot("foot_civil");

            // walking, looking, sprinting
            float yaw = Cam.Yaw;
            Vector3 roof = World.On("start_roof"), from = h.transform.position;
            float t = 0;
            bool ran = false;
            while (Story.I.Quest?.Now?.Id == "deck" && t < 25)
            {
                t += Time.unscaledDeltaTime;
                StickTo(roof, t > 1 ? 1.45f : .8f);
                if (LookAt(roof+Vector3.up*1.5f) < 3) RightUp();
                ran |= Controls.Held("boost") && h.Speed > 5.5f;
                yield return null;
            }
            StickUp();
            RightUp();
            Check($"the stick walks to the edge ({(h.transform.position-from).magnitude:0} m)", Story.I.Quest?.Now?.Id == "suit");
            Check("pushing the stick over its rim sprints", ran);
            yield return Frames(4);
            Check("lifting the thumb stops everything", Controls.TouchHeld.Count == 0 && Controls.TouchMove == Vector2.zero);

            // suit through a bubble
            var forms = Key_("forms");
            int f = glass.Down(Px(forms.At));
            yield return Wait(.35f);
            yield return Shot("bubbles_forms");
            glass.Up(f);
            yield return Frames(3);
            Check("a tapped button leaves its bubbles open", Touch_.FanOpen && Key_("suit") != null);
            yield return Touch("suit");
            yield return Until(() => h.Armored && !h.Suit.Busy, 8);
            Check("the second tap puts the suit on", h.Armored);
            yield return Shot("foot_suit");
            Pad__("on foot with the suit");

            // take off
            Vector3 plaza = World.On("plaza_center");
            int taps = 0;
            while (!h.Flying && taps < 4) { taps++; yield return Touch("jump"); yield return Until(() => h.Flying, .3f); }
            Check($"jumping in the air starts the flight (tap {taps})", h.Flying && taps <= 3);
            yield return Until(() => Touch_.Stand == Way.Fly, 1);
            Pad__("flying");
            yield return FlyTo(plaza+new Vector3(-60, 50, -110), 22, 30, "flight");
            Check($"stick and thumb fly to the plaza ({Kit.Flat(h.transform.position-plaza).magnitude:0} m away)", Kit.Flat(h.transform.position-plaza).magnitude < 190);
            StickUp();
            RightUp();
            yield return Until(() => Anomaly.Open, 14);
            yield return Wait(1);
            if (Cam.Directing) yield return Touch("skip");
            yield return Until(() => !Cam.Directing, 8);
            yield return FlyTo(plaza+Vector3.up*9, 13, 30, null);

            yield return Until(() => Story.I.Quest?.Now?.Id == "swarm", 12);

            // fight
            int kills = Game.Kills;
            float shots = h.Guns.Ammo;
            StartCoroutine(Later("fight", 6));
            StartCoroutine(Later("fight", 15));
            yield return TouchFight(() => Story.I.Quest?.Now?.Id != "swarm", 150);
            Check($"creatures are defeated with fingers ({Game.Kills-kills})", Game.Kills > kills);
            Check("the swarm step completes", Story.I.Quest?.Now?.Id == "slam");

            // dive: left thumb over the rim for the boost, right thumb holds the button to descend
            for (int i = 0; i < 4 && !h.Flying; i++) { yield return Touch("jump"); yield return Until(() => h.Flying, .3f); }
            int up = Key_("jump") != null ? glass.Down(Px(Key_("jump").At)) : -1;
            yield return Until(() => h.transform.position.y > plaza.y+42, 9);
            Check($"holding the button rises ({h.transform.position.y-plaza.y:0} m)", h.transform.position.y > plaza.y+25);
            if (up >= 0) glass.Up(up);
            t = 0;
            while (t < 1.5f && LookAt(Cam.Position+Vector3.down*10+Kit.Flat(Cam.Forward)*2) > 8) { t += Time.unscaledDeltaTime; yield return null; }
            RightUp();
            yield return null;
            int down = Key_("down") != null ? glass.Down(Px(Key_("down").At)) : -1;
            t = 0;
            while (Story.I.Quest?.Now?.Id == "slam" && t < 9) { t += Time.unscaledDeltaTime; Stick(Vector2.up*1.45f); yield return null; }
            yield return Shot("slam");
            if (down >= 0) glass.Up(down);
            StickUp();
            Check("both thumbs dive and the landing counts", Story.I.Quest?.Now?.Id == "maw");

            // boss
            yield return Until(() => Mawgrid.Now, 10);
            yield return Wait(1);
            if (Cam.Directing) yield return Touch("skip");
            yield return Until(() => !Cam.Directing, 10);
            Game.God = true;
            StartCoroutine(Later("boss", 9));
            float began = Time.time;
            yield return TouchFight(() => Story.I.Quest?.Now?.Id == "loot", 300);
            Game.God = false;
            Check($"the boss is defeated with fingers ({Time.time-began:0} s, invulnerable test hero)", Story.I.Quest?.Now?.Id == "loot");
            Check($"powers went off through the bubbles ({string.Join(" ", cast_)})", cast_.Count >= 4);
            if (Story.I.Quest?.Now?.Id != "loot") Story.I.Skip();
            else yield return Chest();
            if (Hud.Screen == "summary") Hud.Close();
            yield return Wait(1);
            yield return Drives();
            yield return Others();
        }

        IEnumerator FlyTo(Vector3 to, float near, float max, string picture)
        {
            var h = Game.Hero;
            float t = 0;
            bool shot_ = picture == null;
            while ((h.transform.position-to).magnitude > near && t < max && !Cam.Directing)
            {
                t += Time.unscaledDeltaTime;
                LookAt(to);
                Stick(Vector2.up*((h.transform.position-to).magnitude > 45 ? 1.45f : .95f));
                if (!shot_ && t > 1.6f) { shot_ = true; yield return Shot(picture); }
                yield return null;
            }
            StickUp();
            RightUp();
            yield return null;
        }

        readonly HashSet<string> cast_ = new HashSet<string>();
        /// <summary>One finger holds fire and aims with it, the other one keeps moving. Now and then the right thumb goes to a power, dash, blade.</summary>
        IEnumerator TouchFight(Func<bool> done, float max)
        {
            var h = Game.Hero;
            float t = 0, skill = 1.5f;
            int k = 0;
            void Went(string id) => cast_.Add(id);
            h.Powers.Cast += Went;
            while (!done() && t < max)
            {
                t += Time.unscaledDeltaTime;
                if (Cam.Directing) { StickUp(); RightUp(); yield return Touch("skip"); yield return null; continue; }
                if (h.Dead) { StickUp(); RightUp(); yield return null; continue; }
                ITarget foe = null;
                float best = 9e9f;
                foreach (var x in Combat.Targets) if (x.Side == 1 && x.Alive) { float d = (x.Center-h.Center).sqrMagnitude; if (d < best) { best = d; foe = x; } }
                if (foe == null) { RightUp(); StickUp(); yield return null; continue; }
                LookAt(foe.Center, "fire");
                Stick(best > 500 ? Vector2.up*1.4f : new Vector2(Mathf.Sin(t*1.3f), best < 60 ? -.7f : .15f));
                skill -= Time.unscaledDeltaTime;
                if (skill < 0)
                {
                    skill = 2;
                    RightUp();
                    yield return Frames(2);
                    if (h.Ult >= 1 && Key_("ultimate") != null) yield return Touch("ultimate");
                    else if (h.Health < h.MaxHealth*.4f && Game.Profile.Count("medgel") > 0) yield return Slide("kit", "heal");
                    else switch (k++%7)
                    {
                        case 0: yield return Slide("power", "skill1"); break;
                        case 1: yield return Touch("dash"); break;
                        case 2: yield return Slide("power", "skill2", 1.1f); break;
                        case 3: yield return Touch("melee"); break;
                        case 4: yield return Slide("power", "skill4"); break;
                        case 5: yield return Slide("kit", "grenade"); break;
                        default: yield return Slide("power", "skill3"); break;
                    }
                }
                yield return null;
            }
            StickUp();
            RightUp();
            h.Powers.Cast -= Went;
            yield return Frames(3);
        }

        /// <summary>Walks to the chest, opens it with the button that appears, puts something on in the inventory.</summary>
        IEnumerator Chest()
        {
            var h = Game.Hero;
            yield return Wait(4);
            var box = Use.All.FirstOrDefault(u => u.Label() == "Open");
            float t = 0;
            if (h.Flying) { yield return Touch("fly"); yield return Until(() => h.Grounded, 6); }
            while (box != null && Use.Now != box && t < 25) { t += Time.unscaledDeltaTime; StickTo(box.At, 1); if (LookAt(box.At) < 6) RightUp(); yield return null; }
            StickUp();
            RightUp();
            yield return Wait(.3f);
            Check("the button for things in reach appears at the chest", Key_("use") != null);
            yield return Shot("chest");
            yield return Touch("use");
            yield return Wait(4);
            Check("the chest gives its content", Game.Profile.Owns("maw_heart"));
            yield return Touch("inventory");
            yield return Until(() => Hud.Screen == "inventory", 2);
            Check("the bag opens the inventory", Hud.Screen == "inventory");
            yield return Poke("Cores");
            yield return Shot("inventory");
            yield return Poke(() => Named("pane_1"), "Skills");
            var skill = Skills.All.First(s => Skills.State(Game.Profile, s) == SkillState.Open);
            yield return Poke(() => Named("skill_"+skill.Id), skill.Name);
            yield return Wait(.3f);
            yield return Shot("skills");
            Check($"a skill is learned with a finger ({skill.Name})", hit && Game.Profile.Has(skill.Id));
            if (Hud.Screen != "summary") yield return Poke("×");
            yield return Until(() => Hud.Screen == "summary", 4);
            yield return Wait(.5f);
            yield return Shot("summary");
            Check("the opening is finished with fingers only", Game.Profile.Flag("opening_done"));
            Check("the board at the end of the chapter is there and can be read", Labelled(Loc.T("Explore Meridian")));
            yield return Poke("Explore Meridian");
            yield return Until(() => Hud.Screen == null, 2);
            // The parcel rattles: a short scene follows, which a finger can skip.
            for (float w = 0; w < 40 && (w < 2.5f || Cam.Directing); w += .25f)
            {
                if (Cam.Directing && Key_("skip") != null) yield return Touch("skip");
                yield return Wait(.25f);
            }
            Check("the scene after the chapter is over", !Cam.Directing && !Controls.Locked);
        }

        IEnumerator Drives()
        {
            var h = Game.Hero;
            var car = Game.Car;
            car.Place(World.On("race_start")+Vector3.up*.4f, World.Yaw("race_start"));
            h.Teleport(World.On("race_start")+Vector3.right*2.5f, 0);
            yield return Wait(.8f);
            yield return Shot("at_the_car");
            yield return Touch("use");
            yield return Until(() => Vehicle.Now == car, 2);
            Check("a tap boards the car", Vehicle.Now == car);
            yield return Wait(.5f);
            Pad__("car");
            int gas = glass.Down(Px(Key_("gas").At));
            float t = 0, most = 0, turned = 0, last = car.transform.eulerAngles.y;
            var path = World.Path("race_loop");
            while (t < 5)
            {
                t += Time.unscaledDeltaTime;
                Vector3 l = car.transform.InverseTransformPoint(World.Along(path, World.Nearest(path, car.transform.position)+10+car.Kmh*.12f, out _));
                Stick(new Vector2(Mathf.Clamp(Mathf.Atan2(l.x, l.z)*1.6f, -1, 1), 0));
                most = Mathf.Max(most, car.Kmh);
                turned += Mathf.Abs(Mathf.DeltaAngle(last, car.transform.eulerAngles.y));
                last = car.transform.eulerAngles.y;
                yield return null;
                if (t > 2.5f && t-Time.unscaledDeltaTime <= 2.5f) yield return Shot("car");
            }
            Check($"gas under one thumb, steering under the other ({most:0} km/h)", most > 40);
            glass.Up(gas);
            int brake = glass.Down(Px(Key_("back").At));
            yield return Until(() => car.Kmh < most*.4f, 4);
            Check($"the second pedal brakes ({car.Kmh:0} km/h)", car.Kmh < most*.6f);
            glass.Up(brake);
            StickUp();
            yield return Touch("use");
            yield return Until(() => !Vehicle.Now, 2);
            Check("the same button leaves the car", !Vehicle.Now);
            foreach (var v in Vehicle.All.Where(v => v is Tank || v is Mech || v is Board).ToArray())
            {
                string name = v.Title;
                foreach (var side in new[] { v.transform.right, -v.transform.right, -v.transform.forward, v.transform.forward })
                {
                    if (Kit.Ground(v.transform.position+side*(v.Radius+3), out var floor, 1.5f, 3)) h.Teleport(floor.point, 0); else continue;
                    yield return Wait(.4f);
                    t = 0;
                    while (t < 2.5f && Key_("use") == null) { t += Time.unscaledDeltaTime; StickTo(v.transform.position, .7f); yield return null; }
                    StickUp();
                    yield return Wait(.3f);
                    if (Key_("use") != null) break;
                }
                yield return Touch("use");
                yield return Until(() => Vehicle.Now == v, 2);
                Check($"{name}: boarded by tapping", Vehicle.Now == v);
                if (Vehicle.Now != v) continue;
                yield return Wait(.5f);
                Pad__(name);
                Vector3 was = v.transform.position;
                t = 0;
                int fire = Key_("fire") != null ? glass.Down(Px(Key_("fire").At)) : -1;
                while (t < 2.6f) { t += Time.unscaledDeltaTime; Stick(Vector2.up*.95f); yield return null; if (t > 1.2f && t-Time.unscaledDeltaTime <= 1.2f) yield return Shot(name.ToLowerInvariant().Replace(' ', '_')); }
                if (fire >= 0) glass.Up(fire);
                StickUp();
                Check($"{name}: moves with the stick ({(v.transform.position-was).magnitude:0.0} m)", (v.transform.position-was).magnitude > 1.5f);
                yield return Touch("use");
                yield return Until(() => !Vehicle.Now, 2);
            }
        }

        IEnumerator Others()
        {
            var h = Game.Hero;
            // lock on by tapping twice
            h.Teleport(World.On("plaza_center"), 0);
            yield return Wait(.5f);
            var foe = Foe.Spawn<Skitter>(h.transform.position+Vector3.forward*14, 180);
            float t = 0;
            while (t < 2.5f && LookAt(foe.Center) > 2) { t += Time.unscaledDeltaTime; yield return null; }
            RightUp();
            yield return Wait(.5f);
            yield return TapAt(Px(Free()));
            yield return TapAt(Px(Free()));
            yield return Frames(3);
            Check("a double tap locks on", h.Lock != null);
            if (foe) foe.Take(new Hit { Damage = 9999, Dir = Vector3.up, Point = foe.Center });
            // aim is switched, not held
            yield return Touch("aim");
            yield return Wait(.3f);
            bool on = h.Aiming;
            yield return Touch("aim");
            yield return Wait(.3f);
            Check("a tap aims, the next one stops", on && !h.Aiming);

            // blocks
            VoxelZone.I.Enter();
            yield return Until(() => VoxelZone.Inside, 4);
            yield return Wait(2);
            Pad__("building");
            int have = Total();
            t = 0;
            while (t < 1.5f && LookAt(h.Center+Kit.Flat(Cam.Forward)*1.4f+Vector3.down*2.2f) > 4) { t += Time.unscaledDeltaTime; yield return null; }
            RightUp();
            yield return Shot("blocks");
            yield return Touch("fire", 3);
            Check($"holding the button takes blocks ({Total()-have})", Total() > have);
            VoxelZone.I.Leave();
            yield return Wait(2);

            // arcade
            Vector3 cab = World.On("arcade_cab_1");
            h.Teleport(cab+Quaternion.Euler(0, World.Yaw("arcade_cab_1"), 0)*Vector3.forward*1.3f, World.Yaw("arcade_cab_1")+180);
            Game.Profile.Earn(50);
            yield return Wait(.8f);
            yield return Touch("use");
            yield return Until(() => Arcade.I.Playing, 2);
            Check("a tap starts the arcade machine", Arcade.I.Playing);
            yield return Until(() => Touch_.Stand == Way.Arcade, 1);
            var keeper = Arcade.I.Now.Keeper;
            int x = keeper.X, y = keeper.Y;
            bool went = false;      // the stick goes round in a circle and may end where it began
            t = 0;
            while (t < 3 && Arcade.I.Playing) { t += Time.unscaledDeltaTime; Stick(new[] { Vector2.right, Vector2.up, Vector2.left, Vector2.down }[(int)(t*1.4f)%4]); yield return null; went |= Arcade.I.Now.Keeper.X != x || Arcade.I.Now.Keeper.Y != y; }
            yield return Shot("arcade");
            StickUp();
            Check("the stick moves in the arcade game", went);
            yield return Touch("leave");
            yield return Until(() => !Arcade.I.Playing, 2);
            Check("the arcade can be left", !Arcade.I.Playing);
            yield return Wait(1);

            // a dialogue with answers
            Conversation.Play(CampaignTalks.Get("ch2_teo") ?? CampaignTalks.Get("ch1_key"), new List<Actor>(), () => { });
            t = 0;
            while (Conversation.Active && Conversation.Asking == null && t < 60) { t += .6f; yield return TapAt(new Vector2(Screen.width*.5f, Screen.height*.6f)); yield return Wait(.6f); }
            Check("tapping goes on in a conversation", Conversation.Asking != null);
            if (Conversation.Asking != null)
            {
                yield return Wait(.5f);
                yield return Shot("answers");
                var rows = InOrder<Button>().Where(b => b.isActiveAndEnabled && b.GetComponentInParent<ChoicePanel>()).ToArray();
                Check($"answers are high enough for a finger ({rows.Length}, {rows.Min(b => ((RectTransform)b.transform).rect.height*b.GetComponentInParent<Canvas>().scaleFactor/Device.Density):0} dp)", rows.Length > 1 && rows.All(b => ((RectTransform)b.transform).rect.height*b.GetComponentInParent<Canvas>().scaleFactor/Device.Density > 38));
                yield return TapAt(Mid(rows[rows.Length-1]));
                yield return Wait(.4f);
                Check("an answer is given with a finger", Conversation.Asking == null);
            }
            Conversation.Cancel();
            yield return Wait(1);

            // another app comes to the front
            left = -1;
            Stick(Vector2.up);
            yield return Frames(2);
            Stick(Vector2.up*1.4f);
            yield return Frames(3);
            bool moved = Controls.TouchMove.magnitude > .5f;
            Device.Pause(true);
            yield return Frames(2);
            Check("leaving the app pauses and lets go of everything", moved && Hud.Screen == "pause" && Controls.TouchMove == Vector2.zero && Controls.TouchHeld.Count == 0);
            Device.Pause(false);
            StickUp();
            yield return Poke("Resume");
            yield return Until(() => Hud.Screen == null, 2);
            // memory and heat, as the system would report them
            int fps = Application.targetFrameRate;
            float scale = Settings.Internal.y;
            Device.Pretend(3, 1.1f, 30);
            yield return Wait(1);
            Check($"heat lowers frame rate or picture ({fps} to {Application.targetFrameRate} fps, {scale} to {Settings.Internal.y} lines)", Device.Guard.Now >= HeatGuard.Step.Hot && (Application.targetFrameRate < fps || Settings.Internal.y < scale));
            yield return Shot("warm");
            for (int i = 0; i < 12; i++) Device.Pretend(0, .4f, 30);
            Check($"it comes back when the device is cool ({Application.targetFrameRate} fps)", Device.Guard.Now == HeatGuard.Step.Free);
            int tex = Device.Textures;
            Device.Low();
            Check($"a memory warning gives back textures ({tex} to {Device.Textures})", Device.Textures > tex);
            // a controller takes over
            Check($"buttons answer with a tick ({Device.Shakes})", Device.Shakes > 20);
        }

        // ---- menus
        static Transform Canvas_(string name) => FindObjectsByType<Canvas>(FindObjectsSortMode.None).FirstOrDefault(c => c.name == name)?.transform;
        IEnumerator Page(string name, string canvas = "Screens")
        {
            yield return Wait(.6f);
            yield return Shot("menu_"+name);
            var flaws = TouchMenu.Flaws(Canvas_(canvas));
            Check($"{name}: every button is a finger wide and inside{(flaws.Count > 0 ? ": "+flaws.Count+", "+string.Join("; ", flaws.Take(6)) : "")}", flaws.Count == 0);
        }

        /// <summary>Layout for many displays without drawing them: overlaps, edges, and how far the thumb has to reach.</summary>
        void Shapes()
        {
            var was = (TouchLayout.Size, TouchLayout.Spread, TouchLayout.LeftHanded);
            var areas = new[] { ("5.5 inch, 16:9", new Vector2(640, 360)), ("6.1 inch, 19.5:9", new Vector2(780, 360)), ("6.5 inch, 20:9", new Vector2(819, 384)), ("7 inch, 21:9", new Vector2(960, 411)), ("8 inch tablet", new Vector2(960, 600)), ("11 inch tablet", new Vector2(1280, 800)) };
            foreach (var (name, area) in areas)
            {
                int clashes = 0, outside = 0;
                float far = 0;
                string farthest = "";
                foreach (float size in new[] { .8f, 1, 1.2f })
                    foreach (bool spread in new[] { false, true })
                        foreach (bool hand in new[] { false, true })
                        {
                            (TouchLayout.Size, TouchLayout.Spread, TouchLayout.LeftHanded) = (size, spread, hand);
                            foreach (Way s in Enum.GetValues(typeof(Way)))
                            {
                                var c = TouchLayout.Clashes(s, area);
                                clashes += c.Count;
                                if (c.Count > 0) log.AppendLine($"  {name} size {size} spread {spread} left {hand} {s}: {string.Join(", ", c.Select(x => x.Item1.Id+"/"+x.Item2.Id))}");
                                foreach (var p in TouchLayout.Of(s))
                                {
                                    if (!TouchLayout.Chosen(p, area)) continue;
                                    var at = TouchLayout.Where(s, p, area);
                                    float r = TouchLayout.Big(p, area)*.5f;
                                    if (at.x-r < 0 || at.y-r < 0 || at.x+r > area.x || at.y+r > area.y) outside++;
                                    if (p.Top || p.Id == "use" || size > 1) continue;
                                    // the thumb turns around a point at the lower edge of the hand's side
                                    float reach = (at-new Vector2(at.x > area.x*.5f ? area.x : 0, TouchLayout.Lift(area))).magnitude;
                                    if (reach > far) { far = reach; farthest = s+" "+p.Id; }
                                }
                            }
                        }
                Check($"{name} ({area.x:0}x{area.y:0} dp): 12 variants without overlaps ({clashes}) or parts outside ({outside}), the longest way of a thumb is {far:0} dp ({farthest})", clashes == 0 && outside == 0 && far <= Handheld.Thumb*(area.y >= 600 ? 1.18f : 1));
            }
            (TouchLayout.Size, TouchLayout.Spread, TouchLayout.LeftHanded) = was;
        }

        /// <summary>The marks on the map are smaller than a finger: a tap picks the nearest place in the list and does not travel.</summary>
        IEnumerator MapTaps()
        {
            var sheet = FindObjectsByType<RawImage>(FindObjectsSortMode.None).FirstOrDefault(r => r.texture && r.texture.name == "map");
            Vector3 home = Game.Hero.transform.position;
            var got = new List<GameObject>();
            var c = new Vector3[4];
            if (sheet) sheet.rectTransform.GetWorldCorners(c);
            foreach (var at in new[] { new Vector2(.3f, .3f), new Vector2(.7f, .75f) })
            {
                int f = glass.Down(new Vector2(Mathf.Lerp(c[0].x, c[2].x, at.x), Mathf.Lerp(c[0].y, c[2].y, at.y)));
                yield return Frames(3);
                glass.Up(f);
                yield return Wait(.4f);
                var mark = GameObject.Find("found");
                got.Add(mark ? mark.transform.parent.gameObject : null);
            }
            yield return Shot("menu_map_tap");
            Check($"a tap on the map picks a place in the list ({string.Join(", ", got.Select(g => g ? g.GetComponentInChildren<Text>().text : "nothing"))}) and does not travel",
                got.All(g => g && g.GetComponentInParent<ScrollRect>()) && got[0] != got[1] && Hud.Screen == "map" && (Game.Hero.transform.position-home).magnitude < 1);
        }
        IEnumerator TouchMenus()
        {
            Shapes();
            yield return Page("title");
            Check("nothing of the pad is left in the menu", !Touch_.GetComponentsInChildren<Graphic>().Any(g => g.isActiveAndEnabled));
            yield return Poke("Settings");
            yield return Until(() => Hud.Screen == "settings", 2);
            foreach (var p in new[] { "Game", "Controls", "Keys", "Picture", "Sound", "Access", "About", "Touch" }) { yield return Poke(() => Named("settings_"+p), p); yield return Page("settings_"+p.ToLowerInvariant()); }

            // dragging a list moves the list and presses nothing
            yield return Poke(() => Named("settings_Access"), "Access");
            yield return Wait(.3f);
            var row = Named("choice_Deutsch");
            var list = row.GetComponentInParent<ScrollRect>();
            float was = list.verticalNormalizedPosition;
            Vector2 a = Mid(row);
            yield return Pull(a, a+Vector2.up*110*Device.Density);
            Check($"a drag that starts on a button scrolls ({was:0.00} to {list.verticalNormalizedPosition:0.00}) and does not press it", list && list.verticalNormalizedPosition < was-.02f && Loc.Language == "en");

            // a slider
            yield return Poke(() => Named("settings_Touch"), "Touch");
            yield return Wait(.3f);
            var s = FindObjectsByType<UnityEngine.UI.Slider>(FindObjectsSortMode.None).Where(x => x.isActiveAndEnabled).OrderByDescending(x => x.transform.position.y).First();
            float look = TouchLayout.Look;
            Vector2 knob = Mid(s.handleRect);
            yield return Pull(knob, knob+Vector2.right*70*Device.Density);
            Check($"a slider follows the finger (look speed {look:0.0} to {TouchLayout.Look:0.0})", TouchLayout.Look > look+.1f);
            yield return Pull(Mid(s.handleRect), knob);

            // the editor
            yield return Poke("Move the buttons");
            yield return Wait(.5f);
            yield return Shot("editor");
            var e = TouchEditor.I;
            Check("the editor opens", e);
            if (e)
            {
                var area = new Vector2(Device.Safe.width, Device.Safe.height)/Device.Density;
                var jump = e.Keys.First(k => k.Id == "jump");
                Vector2 before = TouchLayout.Where(Way.Foot, jump.Spot, area);
                yield return Pull(Px(jump.At), Px(jump.At+new Vector2(-150, 150)));
                Vector2 after = TouchLayout.Where(Way.Foot, jump.Spot, area);
                Check($"a button is dragged to another place ({before} to {after})", (after-before).magnitude > 60);
                yield return Shot("editor_moved");
                string text = TouchLayout.Pack();
                yield return Poke("OK");
                yield return Frames(3);
                Check("the editor closes", !TouchEditor.I);
                TouchLayout.Reset();
                TouchLayout.Load();
                Check($"the place is still there after loading the settings ({text})", (TouchLayout.Where(Way.Foot, jump.Spot, area)-after).magnitude < 1 && TouchLayout.Pack() == text);
                yield return Poke("Move the buttons");
                yield return Wait(.3f);
                yield return Poke("Default places");
                Check("one tap brings the usual places back", (TouchLayout.Where(Way.Foot, jump.Spot, area)-before).magnitude < 1);
                e = TouchEditor.I;
                int seen = 0;
                string covered = "";
                for (int i = 0; i < 8; i++)
                {
                    seen |= 1 << (int)e.Now;
                    if (!e.Free) covered += " "+e.Now;   // right-handed there is room on every display
                    if (e.Now == Way.Fly || e.Now == Way.Car || e.Now == Way.Online) yield return Shot("editor_"+e.Now.ToString().ToLowerInvariant());
                    yield return Poke(() => Named("stand_next"), "next situation");
                    yield return Wait(.1f);
                }
                Check($"eight situations can be changed, the controls of the editor cover no button{covered}", covered == "" && e.Now == Way.Foot && seen == (1 << (int)Way.Foot | 1 << (int)Way.Fly | 1 << (int)Way.Car | 1 << (int)Way.Tank | 1 << (int)Way.Mech | 1 << (int)Way.Board | 1 << (int)Way.Blocks | 1 << (int)Way.Online));
                yield return Poke("OK");
                yield return Frames(3);
                Check("the editor closes again", !TouchEditor.I);
            }
            Hud.Open("title", null);
            yield return Wait(.3f);
            Hud.Open("begin", null);
            yield return Page("begin");
            Hud.Open("title", null);
            yield return Wait(.3f);
            yield return Poke("More modes");
            yield return Page("modes");
            yield return Poke("Collection");
            yield return Page("collection");
            Hud.Open("title", null);
            yield return Fresh();
            yield return Page("skip", "Touch");
            yield return Touch("skip");
            yield return Wait(.5f);

            // left-handed and with four power buttons
            Story.I.Skip();
            yield return Until(() => Hud.Screen == null && !Cam.Directing, 4);
            Hud.Close();
            Game.Hero.Change(Form.Suit, true);
            yield return Wait(1);
            foreach (var (name, left_, spread) in new[] { ("pad_right", false, false), ("pad_left", true, false), ("pad_four_powers", false, true) })
            {
                (TouchLayout.LeftHanded, TouchLayout.Spread) = (left_, spread);
                Touch_.Rebuild();
                yield return Wait(.4f);
                Pad__(name);
                yield return Shot(name);
            }
            TouchLayout.Load();
            Touch_.Rebuild();
            yield return Wait(.3f);
            yield return Touch("pause");
            yield return Until(() => Hud.Screen == "pause", 2);
            Check("the button in the corner pauses", Hud.Screen == "pause");
            yield return Page("pause");
            yield return Poke("Resume");
            yield return Wait(.4f);
            yield return Touch("map");
            yield return Until(() => Hud.Screen == "map", 2);
            yield return Page("map");
            yield return MapTaps();
            Hud.Close();
            yield return Wait(.3f);
            yield return Touch("inventory");
            yield return Until(() => Hud.Screen == "inventory", 2);
            yield return Page("inventory");
            yield return Poke(() => Named("pane_1"), "Skills");
            yield return Page("skills");
            yield return Poke(() => Named("slot_1"), "slot 2");
            yield return Page("powers");
            yield return Poke(() => Named("power_cancel"), "Cancel");
            Hud.Close();
            foreach (var (n, arg) in new[] { ("shop", (string)null), ("craft", "bench"), ("journal", null), ("help", null) }) { yield return Wait(.3f); Hud.Open(n, arg); yield return Page(n); Hud.Close(); }
            Showroom.I.Enter();
            yield return Wait(4);
            yield return Page("atelier");
            Showroom.I.Leave();
            yield return Wait(3);
            Showroom.I.Tailor();
            yield return Wait(4);
            yield return Page("person");
            Hud.Close();
            Showroom.I.Leave();
            yield return Wait(3);
            // Last of all: the way back from the training loads the city again, and this part with it.
            FreePlay.Begin(FreePlay.Kind.Training);
            yield return Wait(3);
            Hud.Open("training", null);
            yield return Page("training");
            Hud.Close();
        }

        // ---- online
        IEnumerator TouchNet()
        {
            yield return Poke("More modes");
            yield return Poke("Online");
            yield return For(() => NetPlay.Active, 3);
            yield return Page("online", "Online");
            yield return Poke("Practice with bots");
            yield return For(() => Labelled("Start"), 12);
            yield return Page("online_modes", "Online");
            yield return Poke("Team Deathmatch");
            yield return Poke("Start");
            yield return For(() => Labelled("Start the match"), 8);
            yield return Page("online_room", "Online");
            yield return Poke("Start the match");
            var play = NetPlay.I;
            yield return For(() => play.InMatch && Touch_.Visible && Touch_.Stand == Way.Online, 20);
            Check("the pad works in an online match", Touch_.Visible && Touch_.Stand == Way.Online);
            Pad__("online");
            yield return For(() => play.Net.Alive && play.Net.Board.Phase == Nexus.Net.Phase.Live, 15);
            var from = play.Net.Me.Pos;
            float yaw = play.Yaw, t = 0;
            int ammo = play.Net.Me.AmmoAt(play.Hand);
            Stick(Vector2.up);
            while (t < 1.6f) { t += Time.unscaledDeltaTime; Stick(Vector2.up*1.4f); yield return Beat(); }
            StickUp();
            var to = play.Net.Me.Pos;
            Check($"the stick runs ({new Vector2(to.X-from.X, to.Z-from.Z).magnitude:0.0} m)", new Vector2(to.X-from.X, to.Z-from.Z).magnitude > 3);
            int f = glass.Down(Px(Key_("fire").At));
            yield return Wait(.2f);
            for (int i = 1; i < 20; i++) { glass.To(f, Px(Key_("fire").At)+Vector2.left*i*4*Device.Density); yield return Beat(); }
            yield return Shot("online_match");
            glass.Up(f);
            yield return For(() => false, .3f);
            Check($"one thumb fires ({ammo} to {play.Net.Me.AmmoAt(play.Hand)}) and turns ({Mathf.DeltaAngle(yaw, play.Yaw):0} degrees)", play.Net.Me.AmmoAt(play.Hand) < ammo && Mathf.Abs(Mathf.DeltaAngle(yaw, play.Yaw)) > 10);
            int m = glass.Down(Px(Key_("map").At));
            yield return For(() => false, .5f);
            yield return Shot("online_board");
            glass.Up(m);
            yield return Touch("pause");
            yield return For(() => play.Screens.Open, 2);
            yield return Page("online_pause", "Online");
            yield return Poke("Leave the match");
            yield return For(() => !play.InMatch, 5);
            NetPlay.Close();
            yield return Wait(1);
        }

        // ---- what the profiles for phones ask for, measured on this computer
        /// <summary>
        /// Goes through the four profiles for phones and writes memory, draw calls and triangles into a table. These are numbers of a Windows computer with its own
        /// graphics card and uncompressed code: they show how much work a profile makes and whether the levels differ, not how fast a phone is.
        /// </summary>
        IEnumerator Phones()
        {
            var draws = Unity.Profiling.ProfilerRecorder.StartNew(Unity.Profiling.ProfilerCategory.Render, "Draw Calls Count");
            var passes = Unity.Profiling.ProfilerRecorder.StartNew(Unity.Profiling.ProfilerCategory.Render, "SetPass Calls Count");
            var tris = Unity.Profiling.ProfilerRecorder.StartNew(Unity.Profiling.ProfilerCategory.Render, "Triangles Count");
            var shadow = Unity.Profiling.ProfilerRecorder.StartNew(Unity.Profiling.ProfilerCategory.Render, "Shadow Casters Count");
            var used = Unity.Profiling.ProfilerRecorder.StartNew(Unity.Profiling.ProfilerCategory.Memory, "System Used Memory");
            var gfx = Unity.Profiling.ProfilerRecorder.StartNew(Unity.Profiling.ProfilerCategory.Memory, "Gfx Used Memory");
            var table = new System.Text.StringBuilder("place;profile;picture;draw calls;state changes;triangles;shadow casters;textures MB;all textures full MB;graphics MB;process MB;script MB;frame ms;cpu ms;gpu ms\n");
            var h = Game.Hero;
            Settings.Auto = false;
            Game.God = true;
            Vector3 plaza = World.On("plaza_center");
            var places = new (string n, Vector3 p, float yaw, float pitch, bool fight)[] { ("plaza", plaza+new Vector3(0, 0, -26), 0, 2, false), ("above the city", plaza+new Vector3(-60, 60, -110), 28, 14, false), ("market", World.On("shop_counter")+Vector3.back*6, 0, 4, false), ("fight", plaza+new Vector3(0, 0, -20), 0, 4, true) };
            foreach (var (n, p, yaw, pitch, fight) in places)
            {
                for (int level = 0; level < 4; level++)
                {
                    Settings.Pick(level);
                    Settings.Apply();
                    h.Teleport(p, yaw);
                    Cam.Yaw = yaw;
                    Cam.Pitch = pitch;
                    if (p.y > plaza.y+20) h.TakeOff();
                    if (fight) for (int i = 0; i < 8; i++) { var foe = Foe.Spawn<Skitter>(p+Quaternion.Euler(0, i*45, 0)*Vector3.forward*11, i*45+180); foe.Awake = true; }
                    yield return Wait(3.5f);
                    if (fight) Controls.Keep("fire", true);
                    double d = 0, s = 0, t = 0, c = 0, ms = 0, cpu_ = 0, gpu_ = 0;
                    int frames_ = 0;
                    float end = Time.unscaledTime+2.5f;
                    while (Time.unscaledTime < end)
                    {
                        yield return null;
                        d += draws.LastValue; s += passes.LastValue; t += tris.LastValue; c += shadow.LastValue; ms += Time.unscaledDeltaTime*1000; cpu_ += AutoQuality.CpuMs; gpu_ += AutoQuality.GpuMs;
                        frames_++;
                    }
                    Controls.LetGo();
                    const double MB = 1048576;
                    var size = Settings.Internal;
                    string F(double v, string f = "0") => v.ToString(f, System.Globalization.CultureInfo.InvariantCulture);
                    table.AppendLine(string.Join(";", n, Settings.LevelNames[level], size.x+"x"+size.y, F(d/frames_, "0"), F(s/frames_, "0"), F(t/frames_, "0"), F(c/frames_, "0"), F(Texture.currentTextureMemory/MB, "0"), F(Texture.totalTextureMemory/MB, "0"), F(gfx.LastValue/MB, "0"), F(used.LastValue/MB, "0"), F(UnityEngine.Profiling.Profiler.GetMonoUsedSizeLong()/MB, "0"), F(ms/frames_, "0.0"), F(cpu_/frames_, "0.0"), F(gpu_/frames_, "0.0")));
                    yield return Shot(n.Replace(' ', '_')+"_"+level);
                    foreach (var foe in Foe.All.ToArray()) foe.Take(new Hit { Damage = 9999, Dir = Vector3.up, Point = foe.Center });
                    if (h.Flying) h.Teleport(plaza, 0);
                }
            }
            Game.God = false;
            System.IO.File.WriteAllText(System.IO.Path.Combine(outDir, "profiles.csv"), table.ToString());
            log.AppendLine("  measured on Windows, not on a phone");
            log.Append(table);
            var rows = table.ToString().Split('\n').Skip(1).Where(l => l != "").Select(l => l.Split(';')).ToList();
            float At(string place, int level, int col) => float.Parse(rows.First(r => r[0] == place && r[1] == Settings.LevelNames[level])[col], System.Globalization.CultureInfo.InvariantCulture);
            Check("a lower profile never draws more triangles", places.All(p => At(p.n, 0, 5) <= At(p.n, 1, 5)*1.05f && At(p.n, 1, 5) <= At(p.n, 2, 5)*1.05f && At(p.n, 2, 5) <= At(p.n, 3, 5)*1.05f));
            Check("a lower profile never needs more texture memory", places.All(p => At(p.n, 0, 7) <= At(p.n, 1, 7)+8 && At(p.n, 1, 7) <= At(p.n, 2, 7)+8 && At(p.n, 2, 7) <= At(p.n, 3, 7)+8));
            foreach (var r in new[] { draws, passes, tris, shadow, used, gfx }) r.Dispose();
        }
    }
}
#endif
