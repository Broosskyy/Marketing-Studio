#if !NEXUS_SIM
using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>
    /// Part "pad": menus without a mouse. A pad that exists only in this run moves through the screens, chooses, changes sliders and goes back.
    /// Every element of every screen has to be reachable, the marked one has to be visible, and a screen drawn new must not lose it.
    /// </summary>
    public sealed partial class Walkthrough
    {
        Gamepad menuPad;

        IEnumerator PadState_(GamepadState s, int frames = 3)
        {
            InputSystem.QueueStateEvent(menuPad, s);
            for (int i = 0; i < frames; i++) yield return null;
            InputSystem.QueueStateEvent(menuPad, new GamepadState());
            yield return null;
            yield return null;
        }
        IEnumerator Pad_(GamepadButton b) => PadState_(new GamepadState().WithButton(b));
        static string MarkedName => Nav.Now && Nav.Now.activeInHierarchy ? Nav.Now.name : "nothing";

        /// <summary>From one element with the four directions to all others, the way the event system moves.</summary>
        static HashSet<Selectable> PadReach(Selectable from)
        {
            var seen = new HashSet<Selectable> { from };
            var todo = new Queue<Selectable>(seen);
            while (todo.Count > 0)
            {
                var s = todo.Dequeue();
                foreach (var n in new[] { s.FindSelectableOnUp(), s.FindSelectableOnDown(), s is UnityEngine.UI.Slider ? null : s.FindSelectableOnLeft(), s is UnityEngine.UI.Slider ? null : s.FindSelectableOnRight() })
                    if (n && n.isActiveAndEnabled && seen.Add(n)) todo.Enqueue(n);
            }
            return seen;
        }

        /// <summary>A push marks something, everything can be reached, and nothing is marked outside of the view.</summary>
        IEnumerator Walkable(string where)
        {
            yield return Wait(.2f);
            Nav.Set(null);
            yield return Pad_(GamepadButton.DpadDown);
            var first = Nav.Now ? Nav.Now.GetComponent<Selectable>() : null;
            if (!first || !first.isActiveAndEnabled) { Check($"{where}: the first push marks an element", false); yield break; }
            var all = FindObjectsByType<Selectable>(FindObjectsSortMode.None).Where(s => s.isActiveAndEnabled && s.IsInteractable() && s.navigation.mode != Navigation.Mode.None && s.GetComponentInParent<Canvas>().rootCanvas == first.GetComponentInParent<Canvas>().rootCanvas).ToList();
            var got = PadReach(first);
            var lost = all.Where(s => !got.Contains(s)).Select(TextOf).ToList();
            // walk down to the end: the marked element stays in sight
            string hidden = null;
            int steps = 0;
            for (GameObject last = null; steps < 60 && Nav.Now != last; steps++)
            {
                last = Nav.Now;
                yield return Pad_(GamepadButton.DpadDown);
                if (!Nav.Now) { hidden = "the mark was lost"; break; }
                var r = (RectTransform)Nav.Now.transform;
                var mask = Nav.Now.GetComponentInParent<RectMask2D>();
                var view = mask ? AreaOf((RectTransform)mask.transform, ((RectTransform)mask.transform).rect) : new Rect(0, 0, Screen.width, Screen.height);
                if (!Within(AreaOf(r, r.rect), view, 6)) hidden = TextOf(Nav.Now.GetComponent<Selectable>());
            }
            Check($"{where}: {all.Count-lost.Count} of {all.Count} elements can be reached with a pad{(lost.Count > 0 ? ", not "+string.Join(", ", lost.Take(6)) : "")}", lost.Count == 0);
            Check($"{where}: the marked element stays in sight for {steps} steps{(hidden != null ? ", not "+hidden : "")}", hidden == null);
        }
        static string TextOf(Selectable s) { var t = s.GetComponentInChildren<Text>(); return s.name+(t && t.text != "" ? $" \"{Short_(t.text)}\"" : ""); }

        IEnumerator PadMenus()
        {
            Game.God = true;
            Game.Hero.Teleport(World.On("plaza_center")+Vector3.forward*30, 0);
            var p = Game.Profile;
            foreach (var d in Catalog.All) if (!p.Owns(d.Id)) p.Add(d.Id, 1, true);       // long lists; nothing about unlocking is claimed here
            // the window of a test run is rarely the active one, devices would sleep then
            var before = InputSystem.settings.backgroundBehavior;
            InputSystem.settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus;
            menuPad = InputSystem.AddDevice<Gamepad>("menu pad");
            yield return Wait(.5f);

            // ---- every screen can be reached
            foreach (var (screen, arg) in new[] { ("title", null), ("pause", null), ("help", null), ("inventory", null), ("shop", null), ("craft", "bench"), ("map", null), ("journal", null), ("collection", (string)null) })
            {
                Hud.Open(screen, arg);
                yield return Walkable(screen);
                if (screen == "inventory") { PushButton("pane_1"); yield return Walkable("skills"); PushButton("slot_1"); yield return Walkable("choice of a power"); PushButton("power_cancel"); yield return null; PushButton("pane_0"); }
                Hud.Close();
                yield return Wait(.2f);
            }
            FreePlay.Begin(FreePlay.Kind.Training);
            yield return Until(() => Hud.Screen == "training", 5);
            yield return Walkable("training");
            yield return EndTraining();
            Hud.Open("settings", null);
            foreach (var page in new[] { "Game", "Picture", "Sound", "Access", "Keys", "About" }) { PushButton("settings_"+page); yield return Walkable("settings "+page); }

            // ---- the mark survives a new drawing of the screen
            PushButton("settings_Game");
            yield return null;
            Nav.Set(Named("settings_Access").gameObject);
            yield return Pad_(GamepadButton.South);
            yield return null;
            Check($"choosing a page keeps the mark on it ({MarkedName})", MarkedName == "settings_Access");
            var larger = Labelled(Loc.T("Larger"));
            Nav.Set(larger.gameObject);
            yield return Pad_(GamepadButton.South);
            yield return Wait(.2f);
            Check($"the text size is chosen with the pad and the mark stays on it ({Access.TextSize}, {(Nav.Now ? TextOf(Nav.Now.GetComponent<Selectable>()) : "nothing")})", Access.TextSize == 1 && Nav.Now && Nav.Now.GetComponentInChildren<Text>().text == Loc.T("Larger"));
            yield return Shot("pad_text_size");
            Nav.Set(Labelled(Loc.T("Normal")).gameObject);
            Access.TextSize = 0;
            PushButton("settings_Access");
            yield return null;

            // ---- sliders
            var slide = FindObjectsByType<UnityEngine.UI.Slider>(FindObjectsSortMode.None).First(s => s.isActiveAndEnabled);
            Nav.Set(slide.gameObject);
            float value = slide.value;
            yield return Pad_(GamepadButton.DpadLeft);
            yield return Pad_(GamepadButton.DpadLeft);
            Check($"a slider follows the pad and keeps the mark ({value:0.00} to {slide.value:0.00})", slide && slide.value < value && MarkedName == slide.name);
            yield return Pad_(GamepadButton.DpadRight);
            yield return Pad_(GamepadButton.DpadRight);

            // ---- the answer to a click is seen while the menu is open
            Hud.Note("Not enough credits");
            yield return Wait(.1f);
            var answer = FindObjectsByType<Text>(FindObjectsSortMode.None).FirstOrDefault(t => t.text == Loc.T("Not enough credits"));
            Check($"a note can be seen while a menu is open ({(answer ? answer.canvas.name+", "+answer.color.a.ToString("0.0") : "not on the screen")})", answer && answer.isActiveAndEnabled && answer.color.a > .5f);

            // ---- the list of keys calls a button what the hints call it, in the language of the game
            PushButton("settings_Keys");
            yield return null;
            var strange = new List<string>();
            foreach (var (id, _) in Controls.Rebindable)
            {
                var b = Named("key_"+id);
                string says = b ? b.GetComponentInChildren<Text>().text : "no button";
                if (says != KeyCaps.Label(id) || says.Contains("Stick Press") || says.Contains("D-Pad")) strange.Add(id+" = "+says);
            }
            Check($"the keys page and the hints use the same names{(strange.Count > 0 ? ": "+string.Join(", ", strange) : "")}", strange.Count == 0);

            // ---- B and Esc close one thing at a time
            PushButton("settings_Keys");
            yield return null;
            Labelled(Loc.T("Restore the default keys"))?.onClick.Invoke();
            yield return null;
            yield return null;
            Check($"a question is open and its mark is inside ({MarkedName})", Hud.Question && Nav.Now && Nav.Now.transform.IsChildOf(Hud.Question));
            var inside = new HashSet<string>();
            for (int i = 0; i < 6; i++) { yield return Pad_(i%2 == 0 ? GamepadButton.DpadRight : GamepadButton.DpadUp); if (!Nav.Now || !Hud.Question || !Nav.Now.transform.IsChildOf(Hud.Question)) inside.Add(MarkedName); }
            Check($"the mark cannot leave the question{(inside.Count > 0 ? ": "+string.Join(", ", inside) : "")}", inside.Count == 0);
            yield return Shot("pad_question");
            yield return Pad_(GamepadButton.East);
            Check($"B answers the question with no and leaves the settings open ({Hud.Screen})", !Hud.Question && Hud.Screen == "settings");
            yield return Pad_(GamepadButton.East);
            yield return Wait(.2f);
            Check($"B leaves the settings ({Hud.Screen ?? "game"})", Hud.Screen != "settings");
            Hud.Close();
            Hud.Open("inventory", null);
            PushButton("pane_1");
            PushButton("slot_1");
            yield return null;
            bool list = Named("power_cancel");
            Controls.Press("pause");
            yield return Wait(.2f);
            Check($"Esc closes the list of powers and not the inventory ({Hud.Screen ?? "game"})", list && Hud.Screen == "inventory" && !Named("power_cancel"));
            Hud.Close();
            yield return Wait(.3f);

            // ---- the Atelier could not be left with Esc before 0.3
            Showroom.I.Enter();
            yield return Until(() => Hud.Screen == "showroom", 5);
            yield return Wait(.5f);
            yield return Walkable("atelier");
            Controls.Press("pause");
            yield return Until(() => !Showroom.Inside, 4);
            Check($"Esc leaves the Atelier ({Hud.Screen ?? "game"})", !Showroom.Inside && Hud.Screen == null);
            if (Showroom.Inside) { Hud.Close(); Showroom.I.Leave(); }
            yield return Wait(1.5f);
            Showroom.I.Tailor();
            yield return Until(() => Hud.Screen == "person", 5);
            yield return Wait(.5f);
            yield return Walkable("character editor");
            yield return Pad_(GamepadButton.East);
            yield return Until(() => Hud.Screen == null, 4);
            Check($"B leaves the character editor ({Hud.Screen ?? "game"})", Hud.Screen == null);
            if (Hud.Screen != null) { Hud.Close(); Showroom.I.Leave(); }
            yield return Wait(1.5f);

            // ---- the pad button that closes a menu does nothing in the game
            Game.Hero.Teleport(World.On("plaza_center")+Vector3.forward*30, 0);
            yield return Wait(.6f);
            Hud.Open("pause", null);
            yield return null;
            Nav.Set(Labelled(Loc.T("Resume")).gameObject);
            float y = Game.Hero.transform.position.y;
            yield return Pad_(GamepadButton.South);
            float high = 0;
            for (float t = 0; t < .6f; t += Time.unscaledDeltaTime) { high = Mathf.Max(high, Game.Hero.transform.position.y-y); yield return null; }
            Check($"A on \"Resume\" closes the menu and the hero does not jump ({high:0.00} m)", Hud.Screen == null && high < .3f);

            // ---- hints show the pad
            InputSystem.QueueStateEvent(menuPad, new GamepadState { leftStick = Vector2.up });
            yield return null;
            yield return null;
            InputSystem.QueueStateEvent(menuPad, new GamepadState());
            yield return null;
            Check($"hints name the buttons of the pad ({KeyCaps.Name("jump")}, {KeyCaps.Name("use")})", Controls.Pad && KeyCaps.Name("jump") == "A");
            Hud.Help("[jump] jump, again in the air  ·  [boost] boost");
            yield return Until(() => Hud.Tips.Current != null, 6);
            yield return Wait(.4f);
            yield return Shot("pad_hint");
            Hud.Help("");

            InputSystem.RemoveDevice(menuPad);
            InputSystem.settings.backgroundBehavior = before;
            yield return Wait(.3f);
            Game.God = false;
        }
    }
}
#endif
