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
            string N(float v) => v.ToString("0.0");
            string P(float v) => Mathf.RoundToInt(v*100)+"%";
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
            ch("Camera shoulder", new[] { "Left", "Right" }, () => Cam.Shoulder < 0 ? 0 : 1, v => Cam.Shoulder = v == 0 ? -1 : 1);
            ch("Camera follows by itself (controller and touch)", new[] { "Off", "Gentle", "Strong" }, () => Settings.AutoFollow, v => Settings.AutoFollow = v);
            sl("Camera shake", 0, 1.5f, () => Settings.Shake, v => Settings.Shake = v, P);
            tg("Calmer camera", () => Access.Still, v => Access.Still = v);
        }

        void KeyRows(Transform list, Func<string, float, Transform> row, ScrollRect sr)
        {
            foreach (var (id, label) in Controls.Rebindable)
            {
                string k = id, was = Controls.Key(k);
                var r = row(label, 56);
                Ui.Btn x = null;
                x = Ui.Button(r, Controls.Waiting == k ? Loc.T("Press a key") : was, () =>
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
            Ui.Button(list, "Restore the default keys", () => { Controls.ResetBindings(); Draw(); }, "reload", 26).Bg.Row(60);
        }
        /// <summary>The waiting is over. Without a change only the row itself goes back, because a new page would swallow the click that ended it.</summary>
        void Bound(Ui.Btn x, string k, string was, ScrollRect sr)
        {
            if (!x.B || now != "settings" || page != "Keys") return;
            if (Controls.Key(k) == was)
            {
                x.Label.text = was;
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
