using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Walkthrough part "look": hours, weather, quality levels, effects, shiny families and materials, each once and with a picture.</summary>
    public sealed partial class Walkthrough
    {
        /// <summary>Scripted runs measure one fixed quality. The automatic adjustment would make them impossible to compare.</summary>
        public static bool Fixed => Game.Auto;

        IEnumerator LookPart()
        {
            var h = Game.Hero;
            h.Teleport(World.On("plaza_center")+Vector3.back*12, 0);
            Look.Drift = false;
            yield return Wait(1);
            yield return Hours();
            yield return Skies();
            yield return Levels();
            yield return Effects();
            yield return Shinies();
            Materials();
            yield return Panel();
            Look.Rate = 1/90f;
            Look.Drift = true;
            Look.Set(Sky.Clear, true);
        }

        IEnumerator Hours()
        {
            Look.Rate = 0;
            Look.Set(Sky.Clear, true);
            foreach (float hour in new[] { 6.4f, 9, 12.5f, 17.4f, 19.3f, 21, 1.5f })
            {
                Look.Hour = hour;
                yield return Wait(.4f);
                Cam.Face(new Vector3(.4f, .12f, 1));
                yield return Shot("hour_"+hour.ToString("00.0", System.Globalization.CultureInfo.InvariantCulture).Replace('.', '_'));
                bool dark = hour < 6 || hour > 19.8f;
                Check($"hour {hour:0.0}: night is {(dark ? "on" : "off or fading")} ({Look.Night:0.00})", dark ? Look.Night > .99f : Look.Night < .9f);
                var sun = RenderSettings.sun;
                Check($"hour {hour:0.0}: the light comes from above", sun && sun.transform.forward.y < -.05f && sun.intensity > 0);
                var light = Shader.GetGlobalVector("_NxSunDir");
                Check($"hour {hour:0.0}: the sky draws the {(dark ? "moon" : "sun")}", light.w == (dark ? 1 : 0));
                if (!dark) continue;
                Cam.Face(light);
                yield return Wait(.5f);
                yield return Shot("moon_"+hour.ToString("00.0", System.Globalization.CultureInfo.InvariantCulture).Replace('.', '_'));
            }
            Look.Hour = 16;
            Cam.Face(new Vector3(.4f, .12f, 1));      // the pictures that follow show the square again, not the moon
        }

        IEnumerator Skies()
        {
            foreach (Sky s in Enum.GetValues(typeof(Sky)))
            {
                Look.Set(s, true);
                yield return Wait(.6f);
                yield return Shot("weather_"+s.ToString().ToLowerInvariant());
                Check($"weather {s} is reached", Mathf.Abs(Look.Now.Cover-Air.Of[s].Cover) < .01f && Mathf.Abs(Look.Wet-Air.Of[s].Wet) < .01f);
            }
            Look.Set(Sky.Clear, true);
            Look.Weather = Sky.Rain;
            yield return Wait(.5f);
            Check("weather changes gradually", Look.Wet < .5f && Look.Now.Cover < .7f);
            Look.Set(Sky.Clear, true);
        }

        IEnumerator Levels()
        {
            int before = Settings.Level;
            bool auto = Settings.Auto;
            for (int i = 0; i <= Profiles.Limit; i++)
            {
                Settings.Pick(i);
                Settings.Apply();
                yield return Wait(1);
                yield return Shot("level_"+Profiles.All[i].Key.ToLowerInvariant());
                var size = Settings.Internal;
                Check($"level {Settings.LevelNames[i]}: {size.x}x{size.y}, {CityTuner.Casters} of {CityTuner.Total} fixed parts cast shadows, {World.I.Stream.Tally().hidden:P0} of the undergrowth hidden", Settings.Level == i && Settings.Quality == Profiles.All[i].Tier && size.x > 0);
            }
            Settings.Level = before;
            Settings.Auto = auto;
            Settings.Apply();
            Check("the old five steps still translate", Profiles.FromOld(0) == Profiles.Low && Profiles.FromOld(4) == Profiles.Cinematic);
        }

        IEnumerator Effects()
        {
            Vector3 P() => Game.Hero.Center+Cam.View.transform.forward*7;
            Color a = Fx.Cyan, b = Fx.Violet;
            var list = new List<(string, Action)>
            {
                ("ray", () => Fx.Ray(P()+Vector3.left*4, P()+Vector3.right*4, .4f, Fx.White, a, .5f)),
                ("lightning", () => Fx.Lightning(P()+Vector3.up*6, P(), .35f, Fx.White, a, .5f)),
                ("shock", () => Fx.Shock(P(), 5, .6f, Fx.Amber)),
                ("plasma", () => Fx.Plasma(P(), 2, .8f, a, b)),
                ("frost", () => Fx.Frost(P()+Vector3.down, Vector3.up, 4, 3)),
                ("lens", () => Fx.Lens(P(), 4, 1.2f)),
                ("tear", () => Fx.Tear(P(), -Cam.View.transform.forward, 3.4f, 1.6f, a, Fx.Magenta)),
                ("smoke", () => Fx.Smoke(P(), 1.6f, new Color(.5f, .48f, .46f))),
            };
            foreach (Boom s in Enum.GetValues(typeof(Boom))) list.Add(("explosion_"+s.ToString().ToLowerInvariant(), () => Fx.Explode(P(), 3, s)));
            foreach (var (name, run) in list)
            {
                run();
                yield return Wait(.12f);
                yield return Shot("fx_"+name);
                Check("effect "+name+" is visible", Fx.Surfaces+Fx.Particles > 0);
                yield return Wait(.5f);
            }
            foreach (Ground g in Enum.GetValues(typeof(Ground))) Fx.Hit(P()+UnityEngine.Random.insideUnitSphere, Vector3.up, g);
            foreach (MuzzleKind m in Enum.GetValues(typeof(MuzzleKind))) Fx.Muzzle(Game.Hero.transform, m, Fx.Amber, .6f);
            yield return Wait(.3f);
            for (int i = 0; i < 40; i++) Fx.Explode(P()+UnityEngine.Random.insideUnitSphere*8, 4, Boom.Fire, false);
            yield return null;
            Check($"forty explosions stay inside the budget ({Fx.Particles} particles, {Fx.Surfaces} surfaces)", Fx.Particles <= Profiles.Now.ParticleLimit*1.3f && Fx.Surfaces <= Profiles.Now.Surfaces);
            yield return Wait(3);
        }

        IEnumerator Shinies()
        {
            for (int f = 1; f <= Looks.Families; f++)
            {
                var m = Looks.Suit(0, f)("armor_primary");
                Check("shiny family "+Looks.FamilyNames[f], m && Mathf.RoundToInt(m.GetVector(Kit.ScrollId).w) == f);
            }
            yield return null;
        }

        void Materials()
        {
            int bad = 0;
            foreach (string shader in new[] { "Surface", "Armor", "Foliage", "Window", "Pixel", "Voxel", "Water", "Sky", "Fx", "Shafts", "Skin", "Hair", "Eye", "Cloth" })
            {
                var s = Resources.Load<Shader>("Shaders/"+shader);
                if (s && s.isSupported) continue;
                bad++;
                Check("shader "+shader+" exists and is supported", false);
            }
            Check("all shaders exist and are supported", bad == 0);
            var broken = new SortedSet<string>();
            foreach (var r in FindObjectsByType<Renderer>(FindObjectsSortMode.None))
                foreach (var m in r.sharedMaterials)
                    if (!m || !m.shader || m.shader.name.Contains("Error")) broken.Add(r.name);
            Check("no renderer without a working material"+(broken.Count > 0 ? ": "+string.Join(", ", broken) : ""), broken.Count == 0);
        }

        IEnumerator Panel()
        {
            Settings.PerfPanel = true;
            yield return Wait(.6f);
            yield return Shot("performance_panel");
            Check("the performance panel shows values", PerfPanel.Now.Contains("fps"));
            Settings.PerfPanel = false;
            yield return Wait(.3f);
            Check("the performance panel closes", PerfPanel.Now == "");
        }
    }
}
