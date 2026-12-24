using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>Language and accessibility: text size, held or switched buttons, calmer flashes, colours, aim help.</summary>
    public static class Access
    {
        public static bool ToggleAim, ToggleBlock, ToggleBoost, Calm;
        /// <summary>Calmer camera: hardly any tilt, shake and widening with speed.</summary>
        public static bool Still;
        /// <summary>Letters of menus and displays: 0 normal, 1 larger, 2 largest.</summary>
        public static int TextSize;
        public static float TextScale => TextSize == 2 ? 1.25f : TextSize == 1 ? 1.12f : 1;
        /// <summary>Displays step back when nothing happens.</summary>
        public static bool Quiet = true;
        /// <summary>Hints while playing: 0 all, 1 only those not carried out yet, 2 none.</summary>
        public static int Hints = 1;
        /// <summary>0 default, 1 for red-green, 2 for blue-yellow weakness.</summary>
        public static int Colours;
        /// <summary>Help with a controller or on a touch screen, 0..1.</summary>
        public static float AimHelp = .6f;
                static readonly HashSet<string> latched = new HashSet<string>();
        static readonly List<CanvasScaler> scalers = new List<CanvasScaler>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset()
        {
            latched.Clear();
            scalers.Clear();
        }

        public static void Load()
        {
            string system = Application.systemLanguage == SystemLanguage.German ? "de" : "en";
            Loc.Use(Prefs.GetString("nexus.language", system));
            int f = Prefs.GetInt("nexus.access", 0);
            ToggleAim = (f & 1) != 0;
            ToggleBlock = (f & 2) != 0;
            ToggleBoost = (f & 4) != 0;
            Calm = (f & 8) != 0;
            Still = (f & 16) != 0;
            Colours = Mathf.Clamp(Prefs.GetInt("nexus.colours", 0), 0, 2);
            AimHelp = Mathf.Clamp01(Prefs.GetFloat("nexus.aimhelp", .6f));
            TextSize = Mathf.Clamp(Prefs.GetInt("nexus.textsize", 0), 0, 2);
            Quiet = Prefs.GetInt("nexus.quiet", 1) != 0;
            Hints = Mathf.Clamp(Prefs.GetInt("nexus.hints", 1), 0, 2);
        }

        public static void Save()
        {
            Prefs.SetString("nexus.language", Loc.Language);
            Prefs.SetInt("nexus.access", (ToggleAim ? 1 : 0)|(ToggleBlock ? 2 : 0)|(ToggleBoost ? 4 : 0)|(Calm ? 8 : 0)|(Still ? 16 : 0));
            Prefs.SetInt("nexus.colours", Colours);
            Prefs.SetFloat("nexus.aimhelp", AimHelp);
            Prefs.SetInt("nexus.textsize", TextSize);
            Prefs.SetInt("nexus.quiet", Quiet ? 1 : 0);
            Prefs.SetInt("nexus.hints", Hints);
        }

        public static void Apply()
        {
            Ui.Coral = Colours == 0 ? new Color(1, .42f, .28f) : Colours == 1 ? new Color(.95f, .62f, .05f) : new Color(.93f, .30f, .32f);
            Ui.Teal = Colours == 0 ? new Color(.36f, .94f, .82f) : Colours == 1 ? new Color(.38f, .72f, 1) : new Color(.30f, .90f, .88f);
            Ui.Amber = Colours == 2 ? new Color(1, .72f, .74f) : new Color(1, .69f, .29f);
            scalers.RemoveAll(s => !s);
            foreach (var s in scalers) Fit(s);
        }

        /// <summary>A smaller reference screen makes everything larger. Full-screen menus fill the height already, so they only shrink.</summary>
        public static void Fit(CanvasScaler s)
        {
            if (!scalers.Contains(s)) scalers.Add(s);
            // On a phone the finger decides: two units per dp, so that text and buttons keep a readable size on every display.
            if (Device.Small) { s.referenceResolution = new Vector2(Screen.width, Screen.height)/(Device.Density*.5f*Mathf.Clamp(Settings.UiScale, .85f, s.name == "Screens" || s.name == "Online" ? 1 : 1.15f)); return; }
            s.referenceResolution = new Vector2(1920, 1080)/Mathf.Clamp(Settings.UiScale, .8f, s.name == "Screens" || s.name == "Online" ? 1 : 1.3f);
        }

        // ---- aim help
        /// <summary>Slower turning on a target and a light pull towards it. Never with a mouse, never without the player steering or aiming.</summary>
        public static Vector2 Aid(Vector2 look, Transform eye, float dt)
        {
            var hero = Game.Hero;
            if (AimHelp <= 0 || !hero || Cam.Ride || !(Controls.Pad || Controls.Touch)) return look;
            if (!hero.Aiming && !Controls.Held("fire")) return look;
            var t = Combat.Seek(eye.position, eye.forward, 90, 7, 1);
            if (t == null) return look;
            Vector3 to = eye.InverseTransformPoint(t.Center);
            float yaw = Mathf.Atan2(to.x, to.z)*Mathf.Rad2Deg;
            float pitch = Mathf.Atan2(to.y, to.z)*Mathf.Rad2Deg;
            float near = 1-Mathf.Clamp01(new Vector2(yaw, pitch).magnitude/7);
            look *= 1-.45f*AimHelp*near;
            float pull = 1-Mathf.Exp(-2.5f*AimHelp*near*dt);
            return look+new Vector2(yaw, pitch)*pull;
        }

        // ---- switched instead of held buttons
        static readonly string[] switches = { "aim", "block", "boost" };
        static bool Switched(string id) => id == "aim" ? ToggleAim : id == "block" ? ToggleBlock : id == "boost" && ToggleBoost;
        /// <summary>Real button state in, wanted state out. Called once per question, the press itself is counted in Frame.</summary>
        public static bool Held(string id, bool pressed) => Switched(id) ? latched.Contains(id) : pressed;
        public static void Frame()
        {
            foreach (var id in switches)
            {
                if (!Switched(id)) latched.Remove(id);
                else if (Controls.Down(id) && !latched.Remove(id)) latched.Add(id);
            }
            // A switched sprint ends when the hero stands still for a moment, otherwise the next careful step becomes a run.
            if (latched.Count == 0 || !latched.Contains("boost")) { idle = 0; return; }
            idle = Controls.Move.sqrMagnitude < .04f && !(Game.Hero && Game.Hero.Flying) ? idle+Time.unscaledDeltaTime : 0;
            if (idle > .6f) latched.Remove("boost");
        }
        static float idle;
        /// <summary>Forget switched buttons, for example when a menu opens.</summary>
        public static void Release() => latched.Clear();
    }
}
