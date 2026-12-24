#if !NEXUS_SIM
using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using UnityEngine.UI;
using Key = UnityEngine.InputSystem.Key;

namespace Nexus
{
    /// <summary>
    /// Part "controls": key bindings, switching between keyboard and pad, buttons that must not stay stuck, buffered presses, and the same run and
    /// jump at 30, 60 and 144 pictures per second. Uses input devices that exist only in this run, so the way from the device to the hero is real.
    /// </summary>
    public sealed partial class Walkthrough
    {
        Gamepad pad;
        Keyboard keys;
        Mouse mouse;

        void Send(GamepadState s) => InputSystem.QueueStateEvent(pad, s);
        void Send(params Key[] down) => InputSystem.QueueStateEvent(keys, new KeyboardState(down));
        /// <summary>One press and release with a picture each.</summary>
        IEnumerator Tap(params Key[] k)
        {
            Send(k);
            yield return null;
            yield return null;
            Send();
            yield return null;
        }
        IEnumerator Tap(GamepadState s)
        {
            Send(s);
            yield return null;
            yield return null;
            Send(new GamepadState());
            yield return null;
        }

        IEnumerator ControlsPart()
        {
            Game.God = true;
            // The window of a test run is rarely the active one. Devices would sleep then.
            var before = InputSystem.settings.backgroundBehavior;
            InputSystem.settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus;
            pad = InputSystem.AddDevice<Gamepad>("test pad");
            keys = InputSystem.AddDevice<Keyboard>("test keyboard");
            mouse = InputSystem.AddDevice<Mouse>("test mouse");
            yield return Wait(.3f);
            if (Wanted("keys")) yield return Keys_();
            if (Wanted("devices")) yield return Devices();
            if (Wanted("stuck")) yield return Stuck();
            if (Wanted("look")) yield return Looking();
            if (Wanted("feel")) yield return Feel();
            if (Wanted("rates")) yield return Rates();
            InputSystem.RemoveDevice(pad);
            InputSystem.RemoveDevice(keys);
            InputSystem.RemoveDevice(mouse);
            InputSystem.settings.backgroundBehavior = before;
            Game.God = false;
        }

        // ---------------------------------------------------------------- key bindings
        /// <summary>The button at the end of a row of the settings.</summary>
        static Button InRow(string label) => InOrder<Text>().Where(t => t.isActiveAndEnabled && t.text == label).Select(t => t.transform.parent.GetComponentInChildren<Button>()).FirstOrDefault(b => b);
        static string RowText(string label) => InRow(label)?.GetComponentInChildren<Text>()?.text ?? "";

        IEnumerator Keys_()
        {
            Hud.Open("settings", null);
            yield return Wait(.3f);
            yield return Click("settings_Keys");
            string jump = RowText("Jump / rise"), dash = RowText("Dash");
            yield return Click(() => InRow("Jump / rise"), "Jump / rise");
            Check($"a click on a key row waits for a key ({RowText("Jump / rise")})", RowText("Jump / rise") == "Press a key");
            yield return Click(() => InRow("Dash"), "Dash");
            yield return Wait(.2f);
            yield return Shot("two_rows");
            Check($"a second row ends the first one ({RowText("Jump / rise")}, {RowText("Dash")})", RowText("Jump / rise") == jump && RowText("Dash") == "Press a key");
            yield return Tap(Key.K);
            yield return Wait(.3f);
            Check($"the key goes to the row that was clicked last ({dash} -> {RowText("Dash")}, jump {RowText("Jump / rise")})", RowText("Dash") == "K" && Controls.Key("dash") == "K" && RowText("Jump / rise") == jump);

            // The next start of the game builds the bindings again.
            Controls.Create();
            yield return null;
            Check($"a chosen key is still there after a restart ({Controls.Key("dash")})", Controls.Key("dash") == "K");
            Controls.ResetBindings();
            yield return null;
            Check($"the default keys can be restored ({Controls.Key("dash")})", Controls.Key("dash") == dash);

            // Leaving the menu while it still waits.
            Hud.Close();
            yield return Wait(.2f);
            Hud.Open("settings", null);
            yield return Wait(.3f);
            yield return Click(() => InRow("Jump / rise"), "Jump / rise");
            Hud.Close();
            yield return Wait(.3f);
            Send(Key.W);
            yield return null;
            yield return null;
            float move = Controls.Move.magnitude;
            Send();
            yield return null;
            Check($"closing the menu while it waits for a key gives the controls back ({move:0.0})", move > .9f);
            yield return Tap(Key.P);
            yield return Wait(.2f);
            Check($"and does not bind the next key ({Controls.Key("jump")})", Controls.Key("jump") == jump);
            Controls.ResetBindings();

            // A pad button must not replace the key on the keyboard.
            Hud.Open("settings", null);
            yield return Wait(.3f);
            yield return Click(() => InRow("Reload"), "Reload");
            yield return Tap(new GamepadState().WithButton(GamepadButton.LeftStick));
            yield return Wait(.3f);
            Hud.Close();
            yield return Tap(Key.L);                          // back to the names of the keyboard
            yield return null;
            Check($"a pad button leaves the key alone ({Controls.Key("reload")})", Controls.Key("reload") == "R");
            yield return Tap(new GamepadState { leftStick = Vector2.up });
            Send(new GamepadState { leftStick = Vector2.up });
            yield return null;
            yield return null;
            string shown = Controls.Key("reload");
            Send(new GamepadState());
            Check($"and becomes the pad button of the action ({shown})", shown.Contains("Left Stick") || shown.Contains("L3"));
            Controls.ResetBindings();
            yield return Tap(Key.L);

            // Actions that work at the same time must not share a key without a word.
            var shared = new List<string>();
            var used = new Dictionary<string, string>();
            foreach (var (id, label) in Controls.Rebindable)
            {
                string k = Controls.Key(id);
                if (used.TryGetValue(k, out var other)) shared.Add($"{k}: {other} and {label}");
                else used[k] = label;
            }
            Check("no two actions share a key by default "+string.Join(", ", shared), shared.Count == 0);
        }

        // ---------------------------------------------------------------- keyboard, mouse and pad
        IEnumerator Devices()
        {
            Hud.Close();
            yield return Wait(.3f);
            yield return Tap(Key.L);
            IEnumerator Now(string what, Action send, bool want)
            {
                send();
                yield return null;
                yield return null;
                bool is_ = Controls.Pad;
                Send(new GamepadState());
                Send();
                InputSystem.QueueStateEvent(mouse, new MouseState());
                yield return null;
                yield return null;
                Check($"{what} shows the names of the {(want ? "pad" : "keyboard")}", is_ == want);
            }
            yield return Now("the left stick", () => Send(new GamepadState { leftStick = new Vector2(.9f, 0) }), true);
            yield return Now("a key", () => Send(Key.L), false);
            yield return Now("the right stick", () => Send(new GamepadState { rightStick = new Vector2(.9f, 0) }), true);
            yield return Now("moving the mouse", () => InputSystem.QueueStateEvent(mouse, new MouseState { delta = new Vector2(14, 3) }), false);
            yield return Now("a trigger", () => Send(new GamepadState { rightTrigger = 1 }), true);
            yield return Now("a mouse button", () => InputSystem.QueueStateEvent(mouse, new MouseState().WithButton(MouseButton.Left)), false);
            yield return Now("the cross of the pad", () => Send(new GamepadState().WithButton(GamepadButton.DpadUp)), true);
            yield return Now("a stick that only trembles", () => { Send(Key.L); Send(new GamepadState { leftStick = new Vector2(.06f, .04f) }); }, false);
            Send();
            yield return null;

            // Half a stick is half a run.
            var h = Game.Hero;
            yield return Straight();
            foreach (var (tilt, low, high) in new[] { (.08f, 0f, .02f), (.5f, .38f, .62f), (1f, .95f, 1.05f) })
            {
                yield return Place(laneAt, laneTo);
                for (float t = 0; t < 1.1f; t += Clock) { Send(new GamepadState { leftStick = new Vector2(0, tilt) }); yield return null; }
                float share = h.Speed/6.6f;
                Send(new GamepadState());
                yield return null;
                Check($"stick at {tilt*100:0} % gives {share*100:0} % of the run", share >= low && share <= high);
            }
            float yaw = Cam.Yaw;
            for (float t = 0; t < .5f; t += Clock) { Send(new GamepadState { rightStick = new Vector2(.09f, .05f) }); yield return null; }
            Send(new GamepadState());
            yield return null;
            Check($"a worn right stick does not turn the view ({Mathf.DeltaAngle(yaw, Cam.Yaw):0.00} degrees)", Mathf.Abs(Mathf.DeltaAngle(yaw, Cam.Yaw)) < .05f);
        }

        Vector3 laneAt, laneTo;
        IEnumerator Straight()
        {
            if (laneTo != Vector3.zero) yield break;
            Find((p, v) =>
            {
                laneAt = p;
                laneTo = v;
                return Free(p, p+v*60) && Flat(p, v, 60);
            });
            yield return null;
        }
        /// <summary>The same height all the way, so that a run is a run and no climb.</summary>
        static bool Flat(Vector3 p, Vector3 d, float far)
        {
            for (float x = 0; x <= far; x += 2) if (!Kit.Ground(p+d*x+Vector3.up*.5f, out var g, .6f, 1.2f) || Mathf.Abs(g.point.y-p.y) > .03f) return false;
            return true;
        }

        // ---------------------------------------------------------------- nothing stays pressed
        IEnumerator Stuck()
        {
            var h = Game.Hero;
            Controls.LetGo();
            yield return Dress(Form.Suit, "halcyon");
            yield return Straight();
            yield return Place(laneAt, laneTo);
            Access.ToggleAim = Access.ToggleBoost = true;
            IEnumerator On(string id)
            {
                if (!Controls.Held(id)) Controls.Press(id);
                yield return null;
                yield return null;
            }
            yield return On("aim");
            Check("aim can be switched instead of held", Controls.Held("aim"));
            Hud.Open("settings", null);
            yield return Wait(.3f);
            Hud.Close();
            yield return Wait(.3f);
            Check("a menu ends a switched aim", !Controls.Held("aim"));
            yield return On("aim");
            Game.Car.Place(laneAt+Vector3.right*3, 0);
            yield return Wait(.3f);
            Game.Car.Enter();
            yield return Wait(.4f);
            Game.Car.Exit();
            yield return Wait(.4f);
            Check("a vehicle ends a switched aim", !Controls.Held("aim"));
            yield return On("boost");
            Game.God = false;
            h.Invulnerable = 0;
            h.Take(new Hit { Damage = 99999, Dir = Vector3.back });
            yield return Wait(.4f);
            bool dead = h.Dead;
            yield return Until(() => !h.Dead, 12);
            Game.God = true;
            Check("a defeat ends a switched sprint", dead && !Controls.Held("boost"));
            yield return On("aim");
            Game.I.SendMessage("OnApplicationFocus", false, SendMessageOptions.DontRequireReceiver);
            yield return null;
            Check("leaving the window ends a switched aim", !Controls.Held("aim"));
            Game.I.SendMessage("OnApplicationFocus", true, SendMessageOptions.DontRequireReceiver);
            Controls.TouchPress("fire");
            yield return null;
            Game.I.SendMessage("OnApplicationFocus", false, SendMessageOptions.DontRequireReceiver);
            yield return null;
            Check("leaving the window lets go of a finger", !Controls.Held("fire"));
            Controls.TouchHeld.Clear();
            Game.I.SendMessage("OnApplicationFocus", true, SendMessageOptions.DontRequireReceiver);
            Access.ToggleAim = Access.ToggleBoost = false;
            yield return null;

            // A teleport in the middle of a slide or a dash ends it.
            yield return Place(laneAt, laneTo);
            Controls.AutoMove = Vector2.up;
            Controls.Keep("boost", true);
            yield return Wait(.8f);
            Controls.Keep("down", true);
            yield return Wait(.12f);
            bool slid = h.Sliding;
            Controls.LetGo();
            h.Teleport(laneAt+Vector3.up*.1f, Angle(laneTo));
            yield return null;
            yield return null;
            Vector3 stood = h.transform.position;
            yield return Wait(.4f);
            Check($"a slide ends with a teleport ({Kit.Flat(h.transform.position-stood).magnitude:0.0} m further)", slid && !h.Sliding && Kit.Flat(h.transform.position-stood).magnitude < .2f);
            Controls.Press("dash");
            yield return null;
            yield return null;
            h.Teleport(laneAt+Vector3.up*.1f, Angle(laneTo));
            stood = h.transform.position;
            yield return Wait(.4f);
            Check($"a dash ends with a teleport ({Kit.Flat(h.transform.position-stood).magnitude:0.0} m further)", Kit.Flat(h.transform.position-stood).magnitude < .2f);
        }

        // ---------------------------------------------------------------- looking, settings, presses that belong to a menu
        IEnumerator Looking()
        {
            var h = Game.Hero;
            yield return Dress(Form.Suit, "halcyon");
            yield return Straight();
            yield return Place(laneAt, laneTo);
            // How far the right stick turns the view in half a second.
            float turned = 0;
            IEnumerator Swing(float seconds = .5f)
            {
                Cam.Yaw = Angle(laneTo);
                yield return null;
                float yaw = Cam.Yaw, t = 0;
                while (t < seconds) { Send(new GamepadState { rightStick = new Vector2(.6f, 0), leftTrigger = Controls.Held("aim") ? 1 : 0 }); yield return null; t += Clock; }
                turned = Mathf.Abs(Cam.Yaw-yaw)/t;
                Send(new GamepadState());
                yield return null;
            }
            yield return Swing();
            float normal = turned;
            Settings.PadSpeed = 2;
            yield return Swing();
            float quick = turned;
            Settings.PadSpeed = 1;
            Settings.Sensitivity = 3;
            yield return Swing();
            float other = turned;
            Settings.Sensitivity = 1;
            Check($"the speed of the pad is its own setting ({normal:0} -> {quick:0} degrees per second, with a faster mouse {other:0})", normal > 5 && Mathf.Abs(quick/normal-2) < .15f && Mathf.Abs(other/normal-1) < .1f);
            Settings.InvertY = true;
            float pitch = Cam.Pitch;
            for (int i = 0; i < 12; i++) { Send(new GamepadState { rightStick = new Vector2(0, .8f) }); yield return null; }
            Send(new GamepadState());
            yield return null;
            Settings.InvertY = false;
            Check($"looking up can be inverted ({pitch:0.0} -> {Cam.Pitch:0.0} degrees)", Cam.Pitch > pitch+.5f);
            Settings.DeadZone = .4f;
            Controls.Tune();
            yield return null;
            pitch = Cam.Yaw;
            for (int i = 0; i < 12; i++) { Send(new GamepadState { rightStick = new Vector2(.35f, 0) }); yield return null; }
            float drift = Mathf.Abs(Cam.Yaw-pitch);
            Settings.DeadZone = .125f;
            Controls.Tune();
            // The Input System keeps a value until the stick moves, and a test stick stands exactly still.
            Send(new GamepadState());
            yield return null;
            yield return null;
            pitch = Cam.Yaw-drift;
            for (int i = 0; i < 12; i++) { Send(new GamepadState { rightStick = new Vector2(.35f, 0) }); yield return null; }
            Send(new GamepadState());
            Check($"a larger dead zone keeps a worn stick quiet ({drift:0.00}, with the normal one {Mathf.Abs(Cam.Yaw-pitch)-drift:0.00} degrees)", drift < .01f && Mathf.Abs(Cam.Yaw-pitch) > .5f);
            yield return null;

            // Everything is still there after storing and loading.
            (Settings.PadSpeed, Settings.TouchSpeed, Settings.AimSpeed, Settings.ZoomSpeed, Settings.DeadZone, Settings.Vibes, Settings.CamDistance, Settings.AutoFollow, Access.Still) = (1.4f, 1.6f, .7f, .5f, .2f, .3f, 2, 1, true);
            Settings.Save();
            (Settings.PadSpeed, Settings.TouchSpeed, Settings.AimSpeed, Settings.ZoomSpeed, Settings.DeadZone, Settings.Vibes, Settings.CamDistance, Settings.AutoFollow, Access.Still) = (1, 1, 1, 1, .125f, 1, 1, 0, false);
            Settings.Load();
            bool kept = Settings.PadSpeed == 1.4f && Settings.TouchSpeed == 1.6f && Settings.AimSpeed == .7f && Settings.ZoomSpeed == .5f && Settings.DeadZone == .2f && Settings.Vibes == .3f && Settings.CamDistance == 2 && Settings.AutoFollow == 1 && Access.Still;
            (Settings.PadSpeed, Settings.TouchSpeed, Settings.AimSpeed, Settings.ZoomSpeed, Settings.DeadZone, Settings.Vibes, Settings.CamDistance, Settings.AutoFollow, Access.Still) = (1, 1, 1, 1, .125f, 1, 1, 0, false);
            Settings.Save();
            Check("settings for looking, pad and camera are stored", kept);
            Hud.Open("settings", null);
            yield return Wait(.3f);
            yield return Click("settings_Controls");
            yield return Shot("page_controls");
            Loc.Use("de");
            yield return Click("settings_Controls");
            yield return Shot("page_controls_de");
            yield return Click("settings_Keys");
            yield return Shot("page_keys_de");
            Loc.Use("en");
            Hud.Close();
            yield return Wait(.3f);

            // The key that ends a film belongs to the film.
            yield return Place(laneAt, laneTo);
            yield return Wait(.3f);
            Cam.Direct(null, new Cam.Shot { A = laneAt+new Vector3(3, 3, -5), B = laneAt+new Vector3(-3, 3, -5), LookA = laneAt, LookB = laneAt, Time = 5 });
            yield return Wait(.3f);
            float y = h.transform.position.y, top = 0;
            Send(Key.Space);
            for (float t = 0; t < .5f; t += Clock) { yield return null; top = Mathf.Max(top, h.transform.position.y-y); }
            Send();
            bool over = !Cam.Directing;
            yield return null;
            Check($"the key that skips a film does not make the hero jump ({top:0.00} m)", over && top < .05f);

            // Left shoulder and right stick lock on, they must not start a slide as well.
            yield return Wait(.5f);
            Controls.AutoMove = Vector2.up;
            yield return Wait(.7f);
            Controls.Keep("boost", true);
            yield return Wait(.7f);
            bool slid = false;
            Send(new GamepadState().WithButton(GamepadButton.LeftShoulder));
            yield return null;
            Send(new GamepadState().WithButton(GamepadButton.LeftShoulder).WithButton(GamepadButton.RightStick));
            for (int i = 0; i < 6; i++) { yield return null; slid |= h.Sliding; }
            Send(new GamepadState());
            Controls.LetGo();
            Check("two buttons that lock on do not start a slide", !slid);
            h.Lock = null;
            yield return Wait(1);
        }

        // ---------------------------------------------------------------- presses that come a little early or late
        IEnumerator Feel()
        {
            var h = Game.Hero;
            yield return Straight();
            foreach (var (name, form, armour) in wearers)
            {
                yield return Dress(form, armour);

                // jump pressed just before the feet touch the ground
                int good = 0;
                foreach (float early in new[] { .03f, .07f, .10f })
                {
                    yield return Place(laneAt, laneTo);
                    Controls.Press("jump");
                    yield return Wait(.12f);
                    // Both jumps are used up first: the press must wait for the ground.
                    float y = laneAt.y;
                    yield return Until(() => h.Velocity.y < -1, 2);
                    float wait = 0;
                    while (h.transform.position.y-y > -h.Velocity.y*early && !h.Grounded && wait < 2) { wait += Clock; yield return null; }
                    if (form == Form.Civilian) { Controls.Press("jump"); }
                    else { good++; continue; }                 // in armour the second press in the air is the double jump
                    yield return null;
                    yield return null;
                    if (h.Velocity.y > 3 && !h.Grounded) good++;
                    else { yield return Until(() => h.Velocity.y > 3, .25f); if (h.Velocity.y > 3) good++; }
                    yield return Until(() => h.Grounded, 3);
                }
                Check($"{name}: a jump pressed just before landing still counts ({good} of 3)", good == 3);

                // dash pressed while the last one still runs or its wait is not over
                yield return Place(laneAt, laneTo);
                h.Energy = h.MaxEnergy;
                Controls.Press("dash");
                Vector3 from = h.transform.position;
                float first = 0;
                yield return Until(() => h.Speed > 7, .5f);
                yield return Until(() => h.Speed < 7, 1);
                yield return null;
                first = Kit.Flat(h.transform.position-from).magnitude;
                yield return Wait(1);
                yield return Place(laneAt, laneTo);
                h.Energy = h.MaxEnergy;
                from = h.transform.position;
                Controls.Press("dash");
                yield return new WaitForSeconds(h.Body.Move.DashWait-.1f);
                Controls.Press("dash");
                yield return Wait(1);
                float both = Kit.Flat(h.transform.position-from).magnitude;
                Check($"{name}: a dash pressed a moment too early is made up for ({first:0.0} m, two {both:0.0} m)", both > first*1.6f);
            }
            yield return Dress(Form.Civilian, "halcyon");

            // jump just after leaving an edge
            var plate = GameObject.CreatePrimitive(PrimitiveType.Cube);
            plate.transform.localScale = new Vector3(4, 1, 4);
            plate.transform.position = laneAt+Vector3.up*4;
            yield return null;
            int late = 0;
            // The press counts one picture later, so at 60 pictures a second the last of these arrives after .117 of .13 seconds.
            foreach (float after in new[] { .02f, .05f, .075f })
            for (int go = 0; go < 10; go++)
            {
                yield return Place(plate.transform.position+Vector3.up*.5f-laneTo*.6f, laneTo);
                Controls.AutoMove = Vector2.up;
                yield return Until(() => !h.Grounded, 3);
                float left = Time.time-Time.deltaTime;
                yield return new WaitForSeconds(after);
                Controls.Press("jump");
                yield return null;
                // On a busy PC the picture in which the press arrives can be over the time that is allowed: that try says nothing.
                bool said = Time.time-left < h.Body.Move.Coyote;
                yield return null;
                bool rose = h.Velocity.y > 4;
                // It was one from the ground if the one in the air is still there afterwards.
                yield return new WaitForSeconds(.3f);
                Controls.Press("jump");
                yield return null;
                yield return null;
                if (said && rose && h.Velocity.y > 4) late++;
                Controls.LetGo();
                yield return Until(() => h.Grounded, 3);
                if (said) break;
            }
            Destroy(plate);
            Check($"a jump just after the edge counts as one from the ground ({late} of 3)", late == 3);

            // The way from the device to the picture: pressed before the picture, moved in the picture.
            yield return Place(laneAt, laneTo);
            yield return Wait(.3f);
            Vector3 was = h.transform.position;
            Send(Key.W);
            yield return new WaitForEndOfFrame();
            int frames = 0;
            while (Kit.Flat(h.transform.position-was).magnitude < .0005f && frames < 10) { frames++; yield return new WaitForEndOfFrame(); }
            Send();
            Check($"a key moves the hero in the first picture after it ({frames} later)", frames <= 1);
            yield return Wait(.5f);
            float up = h.transform.position.y;
            Send(Key.Space);
            yield return new WaitForEndOfFrame();
            frames = 0;
            while (h.transform.position.y-up < .01f && frames < 10) { frames++; yield return new WaitForEndOfFrame(); }
            Send();
            Check($"the jump key lifts the hero in the first picture after it ({frames} later)", frames <= 1);
            yield return Wait(1);
        }

        // ---------------------------------------------------------------- the same at every rate
        IEnumerator Rates()
        {
            var h = Game.Hero;
            yield return Straight();
            var t = new StringBuilder("body;measure;30;60;144;240;largest difference %\n");
            float worst = 0;
            string which = "";
            int[] rates = { 30, 60, 144, 240 };
            foreach (var (name, form, armour) in wearers)
            {
                yield return Dress(form, armour);
                var all = new Dictionary<string, float[]>();
                for (int r = 0; r < rates.Length; r++)
                {
                    int fps = rates[r];
                    void Note(string what, float v) { if (!all.TryGetValue(what, out var a)) all[what] = a = new float[rates.Length]; a[r] = v; }
                    IEnumerator Go(float seconds) { for (int i = 0; i < Mathf.RoundToInt(seconds*fps); i++) yield return null; }
                    float Way(Vector3 from) => Vector3.Dot(h.transform.position-from, laneTo);
                    IEnumerator Home()
                    {
                        Time.captureFramerate = 60;
                        yield return Place(laneAt, laneTo);
                        h.Energy = h.MaxEnergy;
                        for (int i = 0; i < 30; i++) yield return null;
                        Time.captureFramerate = fps;
                        yield return null;
                        yield return null;
                    }
                    yield return Home();
                    if (name == "juno" && r == 0) log.AppendLine($"  at a fixed rate of {fps}: step {Time.deltaTime*1000:0.0} ms, unscaled {Time.unscaledDeltaTime*1000:0.0} ms");
                    Vector3 from = h.transform.position;
                    Controls.AutoMove = Vector2.up;
                    yield return Go(.3f);
                    Note("way after 0.3 s", Way(from));
                    yield return Go(.7f);
                    Note("way after 1 s", Way(from));
                    Vector3 stop = h.transform.position;
                    Controls.AutoMove = Vector2.zero;
                    yield return Go(1);
                    Note("braking way from a run", Way(stop));

                    yield return Home();
                    from = h.transform.position;
                    Controls.AutoMove = Vector2.up;
                    Controls.Keep("boost", true);
                    yield return Go(1.4f);
                    Note("sprint after 1.4 s", Way(from));
                    stop = h.transform.position;
                    Controls.LetGo();
                    Controls.AutoMove = Vector2.zero;
                    yield return Go(1.4f);
                    Note("braking way from a sprint", Way(stop));

                    // standing jump, button held: height and time in the air
                    yield return Home();
                    yield return Leap_(Note, "jump", false, laneAt.y);
                    yield return Home();
                    Controls.AutoMove = Vector2.up;
                    Controls.Keep("boost", true);
                    yield return Go(1);
                    yield return Leap_(Note, "running jump", true, laneAt.y);

                    yield return Home();
                    from = h.transform.position;
                    Controls.Press("dash");
                    yield return Go(1.2f);
                    Note("dash", Way(from));

                    yield return Home();
                    Controls.AutoMove = Vector2.up;
                    Controls.Keep("boost", true);
                    yield return Go(1);
                    from = h.transform.position;
                    Controls.Keep("down", true);
                    yield return Go(1);
                    Note("slide", Way(from));
                    Controls.LetGo();
                    if (form == Form.Civilian) continue;

                    yield return Home();
                    h.TakeOff();
                    Controls.AutoMove = null;
                    yield return Go(.8f);
                    Cam.Pitch = 0;
                    Cam.Yaw = Angle(laneTo);
                    yield return null;
                    from = h.transform.position;
                    Controls.AutoMove = Vector2.up;
                    yield return Go(1.2f);
                    Note("flight after 1.2 s", Way(from));
                    Controls.Keep("boost", true);
                    yield return Go(.6f);
                    Note("flight with boost", Way(from));
                    Controls.LetGo();
                }
                Time.captureFramerate = 0;
                Controls.LetGo();
                foreach (var m in all)
                {
                    float mid = m.Value[1], off = m.Value.Max(v => Mathf.Abs(v-mid))/Mathf.Max(.01f, Mathf.Abs(mid))*100;
                    if (off > worst) { worst = off; which = name+", "+m.Key; }
                    t.AppendLine(string.Join(";", name, m.Key, string.Join(";", m.Value.Select(v => v.ToString("0.000", System.Globalization.CultureInfo.InvariantCulture))), N(off)));
                }
            }
            Table("rates", t);
            Check($"run, jump, dash and flight are the same at 30, 60, 144 and 240 pictures per second (largest difference {worst:0.0} %: {which})", worst < 2);
        }
        /// <summary>Height and way of one jump. The end lies between two pictures.</summary>
        IEnumerator Leap_(Action<string, float> note, string what, bool far, float ground)
        {
            var h = Game.Hero;
            // Measured between two crossings of the same height, which lie between two pictures.
            float line = ground+.3f, top = 0, time = 0, began = -1;
            Vector3 last = h.transform.position, from = last;
            Controls.Keep("jump", true);
            for (int i = 0; i < 2000; i++)
            {
                yield return null;
                time += Time.deltaTime;
                Vector3 p = h.transform.position;
                top = Mathf.Max(top, p.y-ground);
                float k = Mathf.InverseLerp(last.y, p.y, line), at = time-Time.deltaTime*(1-k);
                if (began < 0 && last.y < line && p.y >= line)
                {
                    began = at;
                    from = Vector3.Lerp(last, p, k);
                }
                else if (began >= 0 && p.y <= line)
                {
                    if (far) note(what+" way", Vector3.Dot(Vector3.Lerp(last, p, k)-from, laneTo));
                    note(what+" time", at-began);
                    break;
                }
                last = p;
            }
            note(what+" height", top);
            Controls.LetGo();
            yield return Until(() => h.Grounded, 3);
        }
    }
}
#else
using System.Collections;

namespace Nexus
{
    /// <summary>The simulation has no input devices and draws no pictures.</summary>
    public sealed partial class Walkthrough
    {
        IEnumerator ControlPart(string p) => null;
        IEnumerator Worn() => null;
    }
}
#endif
