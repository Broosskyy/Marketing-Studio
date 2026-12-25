using System.Collections;
using System.Linq;
using UnityEngine;

namespace Nexus
{
    public sealed partial class Walkthrough
    {
        /// <summary>Journal, language and accessibility settings.</summary>
        IEnumerator Comfort()
        {
            Hud.Open("journal", null);
            yield return null;
            Check("journal opens", Hud.Screen == "journal");
            yield return Shot("menu_journal");
            Hud.Close();
            yield return Wait(.3f);
            string was = Loc.Language;
            Loc.Use("de");
            Hud.Open("settings", null);
            yield return null;
            Check("settings appear in German", GameObject.FindObjectsByType<UnityEngine.UI.Text>(FindObjectsSortMode.None).Any(t => t.text == "Bedienhilfen"));
            Hud.Close();
            Loc.Use(was);
            yield return Wait(.3f);

            Access.ToggleAim = true;
            Controls.Press("aim");
            yield return null;
            yield return null;
            yield return null;
            Check("aiming stays on after one press", Controls.Held("aim"));
            Controls.Press("aim");
            yield return null;
            yield return null;
            yield return null;
            Check("a second press ends it", !Controls.Held("aim"));
            Access.ToggleAim = false;

            Color teal = Ui.Teal;
            Access.Colours = 1;
            Settings.UiScale = 1.3f;
            Settings.Apply();
            var scaler = FindObjectsByType<UnityEngine.UI.CanvasScaler>(FindObjectsSortMode.None).First(c => c.name == "Play");
            Check("colours and text size change", Ui.Teal != teal && scaler.referenceResolution.x < 1500);
            Access.Colours = 0;
            Settings.UiScale = 1;
            Settings.Apply();
            Check("and change back", Ui.Teal == teal && Mathf.Abs(scaler.referenceResolution.x-1920) < 1);
        }

        /// <summary>Main menu, collection, training ring and creative island. The story profile must stay untouched.</summary>
        IEnumerator Modes()
        {
            int bugs = errors;
            foreach (var s in new[] { "title", "begin", "modes", "collection" })
            {
                Hud.Open(s, null);
                yield return null;
                yield return Shot("menu_"+s);
                Check($"{s} opens", Hud.Screen == s && errors == bugs);
                Hud.Close();
                yield return null;
            }
            int credits = Game.Profile.Credits;
            string rules = Rules.Now.Id;
            var real = Game.Profile.Data;
            FreePlay.Begin(FreePlay.Kind.Training);
            yield return Wait(2);
            Check("training opens its settings", Hud.Screen == "training");
            yield return Shot("menu_training");
            Hud.Close();
            yield return Wait(.5f);
            var t = FreePlay.I;
            t.Hostile = false;
            Rules.Use(Rules.Tactical);
            Check("tactical rules forbid flight", !Rules.Now.Flight);
            Rules.Use(rules);
            int known = real.skills.Count;
            yield return PutPower(3, "frost");
            Check($"training opens every power ({Game.Profile.Data.skills.Count} skills)", Skills.All.All(s => Game.Profile.Has(s.Id)) && PowerBook.Slot(Game.Profile, 3) == "frost");
            for (int i = 0; i < FreePlay.Opponents.Count; i++)
            {
                t.Opponent = i;
                t.Count = 3;
                t.Call();
                yield return Wait(1.2f);
                Check($"three opponents in the ring: {FreePlay.Opponents[i].Name} ({Foe.All.Count}, damage so far {t.Dealt:0})", Foe.All.Count >= 3);
            }
            float health = 0;
            float before = t.Dealt;                 // the companion moth deals damage too
            foreach (var f in Foe.All) health += f.Health;
            foreach (var f in Foe.All.ToArray()) f.Take(new Hit { Damage = 40, Dir = Vector3.forward, Point = f.Center, FromHero = true });
            foreach (var f in Foe.All) health -= f.Health;
            yield return Wait(.3f);
            float dealt = t.Dealt-before;
            Check($"damage is measured ({dealt:0} for {health:0} lost)", health > 10 && dealt >= health-.5f && dealt < health+30);
            bool still = true;
            foreach (var f in Foe.All) still &= !f.Awake;
            Check("opponents stand still when asked to", still);
            t.Clear();
            Destroy(t.gameObject);
            FreePlay.I = null;
            Game.EndPreview();
            Game.God = false;
            Rules.Use(rules);
            Check("training leaves the story profile alone", Game.Profile.Credits == credits && Game.Profile.Data == real && real.skills.Count == known);
            yield return Wait(.3f);

            int alloy = Game.Profile.Count("alloy");
            FreePlay.Begin(FreePlay.Kind.Creative);
            yield return Wait(3);
            Check("creative island is entered", VoxelZone.Inside);
            var map = VoxelZone.I.Map;
            int x = VoxelWorld.X/2+3, z = VoxelWorld.Z/2+3;
            int y = VoxelWorld.Y-4;
            map.Set(x, y, z, Block.Lamp);
            VoxelZone.I.Save();
            var again = new VoxelWorld();
            again.Load(Game.Profile.Data.voxels);
            Check("creative island is saved", again[x, y, z] == Block.Lamp);
            Check("creative mode has plenty of material", Game.Profile.Count("alloy") > 1000);
            Destroy(FreePlay.I.gameObject);
            FreePlay.I = null;
            Game.EndPreview();
            Check("creative mode leaves the story profile alone", Game.Profile.Count("alloy") == alloy && Game.Profile.Credits == credits);
            VoxelZone.I.Leave();
            yield return Wait(2);
            yield return Comfort();
            Check("menus and modes ran without an error", errors == bugs);
        }
    }
}
