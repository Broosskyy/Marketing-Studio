using System;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>Settings pages for looking, camera and pad, and for the keys.</summary>
    public sealed partial class Screens
    {
        delegate void SliderRow(string label, float min, float max, Func<float> get, Action<float> set, Func<float, string> f);
        delegate void SwitchRow(string label, Func<bool> get, Action<bool> set);
        delegate void ChoiceRow(string label, string[] o, Func<int> get, Action<int> set);

        void ControlRows(SliderRow sl, SwitchRow tg, ChoiceRow ch)
        {
            string N(float v) => Loc.N(v, "0.0");
            string P(float v) => Loc.F("{0}%", Mathf.RoundToInt(v*100));
            if (!Application.isMobilePlatform) sl("Mouse sensitivity", .2f, 3, () => Settings.Sensitivity, v => Settings.Sensitivity = v, N);
            sl("Controller sensitivity", .2f, 3, () => Settings.PadSpeed, v => Settings.PadSpeed = v, N);
            if (Controls.Touch || Application.isMobilePlatform) sl("Touch sensitivity", .2f, 3, () => Settings.TouchSpeed, v => Settings.TouchSpeed = v, N);
            sl("Sensitivity while aiming", .2f, 2, () => Settings.AimSpeed, v => Settings.AimSpeed = v, P);
            sl("Sensitivity through a scope", .2f, 2, () => Settings.ZoomSpeed, v => Settings.ZoomSpeed = v, P);
            tg("Invert vertical look", () => Settings.InvertY, v => Settings.InvertY = v);
            sl("Dead zone of the sticks", .02f, .4f, () => Settings.DeadZone, v => Settings.DeadZone = v, P);
            tg("Controller vibration", () => Settings.Vibration, v => Settings.Vibration = v);
            sl("Strength of the vibration", 0, 1, () => Settings.Vibes, v => Settings.Vibes = v, P);
            ch("Camera distance", new[] { "Near", "Normal", "Far" }, () => Settings.CamDistance, v => Settings.CamDistance = v);
            ch("Camera shoulder", new[] { "Left side", "Right side" }, () => Cam.Shoulder < 0 ? 0 : 1, v => Cam.Shoulder = v == 0 ? -1 : 1);
            ch("Camera follows by itself (controller and touch)", new[] { "Off", "Gentle", "Strong" }, () => Settings.AutoFollow, v => Settings.AutoFollow = v);
            sl("Camera shake", 0, 1.5f, () => Settings.Shake, v => Settings.Shake = v, P);
            tg("Calmer camera", () => Access.Still, v => Access.Still = v);
        }

        // ---- photo mode
        static bool CanPhoto => !Controls.Touch && Application.platform != RuntimePlatform.WebGLPlayer && !Cam.Directing;
        /// <summary>The game stands still and the camera flies. One line of help, which is not on the picture.</summary>
        void PhotoMode()
        {
            if (!Cam.Free) Cam.Release();
            var help = Ui.Text(root, Loc.F("{0} up · {1} down · {2} faster · {3} closer · {4} take the picture · {5} back", Controls.Key("jump"), Controls.Key("down"), Controls.Key("boost"), Controls.Key("aim"), Controls.Key("fire"), Controls.Pad ? "Start" : "Esc"), 26, Ui.Cream, TextAnchor.LowerCenter, false, true).At(.5f, 0, 0, 36, 1500, 40);
            int hide = 0;
            live.Add(() =>
            {
                help.enabled = hide <= 0;
                if (hide > 0 && --hide == 1) Expose();
                if (held > .3f && hide == 0 && Controls.Raw("fire")) hide = 4;
            });
        }
        /// <summary>Saves what the camera sees next to the saved games. Nothing leaves the computer.</summary>
        static void Expose()
        {
#if !NEXUS_SIM
            string dir = System.IO.Path.Combine(Application.persistentDataPath, "Photos");
            System.IO.Directory.CreateDirectory(dir);
            ScreenCapture.CaptureScreenshot(System.IO.Path.Combine(dir, DateTime.Now.ToString("yyyy-MM-dd_HH-mm-ss")+".png"));
#endif
            Sfx.Ui("ui_click");
        }

        void KeyRows(Transform list, Func<string, float, Transform> row, ScrollRect sr)
        {
            foreach (var (id, label) in Controls.Rebindable)
            {
                string k = id, was = Controls.Key(k);
                var r = row(label, 56);
                Ui.Btn x = null;
                x = Ui.Button(r, Controls.Waiting == k ? Loc.T("Press a key") : KeyCaps.Label(k), () =>
                {
                    x.Label.text = Loc.T("Press a key");
                    x.Mark(true);
                    Controls.Rebind(k, () => Bound(x, k, was, sr));
                }, null, 25, TextAnchor.MiddleCenter);
                x.Mark(Controls.Waiting == k);
                x.R.At(1, .5f, -24, 0, 240, 42);
                x.B.name = "key_"+k;
                string c = Controls.Conflict(k);
                if (c != null) Ui.Text(r, Loc.F("also: {0}", Loc.T(c)), 22, Ui.Coral, TextAnchor.MiddleRight).At(1, .5f, -280, 0, 320, 40);
            }
            Ui.Button(list, "Restore the default keys", () => Confirm("Restore the default keys?", "All changes to the keys are lost.", "Restore", () => { Controls.ResetBindings(); Draw(); }), "reload", 26).Bg.Row(60);
        }
        /// <summary>The waiting is over. Without a change only the row itself goes back, because a new page would swallow the click that ended it.</summary>
        void Bound(Ui.Btn x, string k, string was, ScrollRect sr)
        {
            if (!x.B || now != "settings" || page != "Keys") return;
            if (Controls.Key(k) == was)
            {
                x.Label.text = KeyCaps.Label(k);
                x.Mark(false);
                return;
            }
            held = 0;
            scroll = sr ? sr.verticalNormalizedPosition : 0;
            string c = Controls.Conflict(k);
            Draw();
            if (c != null) Hud.Note(Loc.F("Also used by: {0}", Loc.T(c)));
        }
    }
}
