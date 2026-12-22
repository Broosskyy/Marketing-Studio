using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>
    /// Menus used the way a player uses them. A click is a pointer at a place on the screen: it only reaches a button that is visible,
    /// in front of everything else and on the screen. Nothing here writes to the profile directly.
    /// </summary>
    public sealed partial class Walkthrough
    {
        /// <summary>True when the last click hit the button it was meant for.</summary>
        bool hit;

        static Button Named(string name) => FindObjectsByType<Button>(FindObjectsSortMode.None).FirstOrDefault(b => b.isActiveAndEnabled && b.name == name);
        static Button Labelled(string text) => FindObjectsByType<Button>(FindObjectsSortMode.None).FirstOrDefault(b => b.isActiveAndEnabled && b.GetComponentsInChildren<Text>().Any(t => t.text == text));

        IEnumerator Click(string name) => Click(() => Named(name), name);
        IEnumerator Click(Func<Button> find, string name)
        {
            hit = false;
            Button b = null;
            yield return Until(() => b = find(), 2);
            yield return null;                                  // the layout needs a frame after a redraw
            b = find();
            if (!b)
            {
                log.AppendLine($"  no button {name} on screen {Hud.Screen}");
                yield break;
            }
            var corner = new Vector3[4];
            ((RectTransform)b.transform).GetWorldCorners(corner);
            var e = new PointerEventData(EventSystem.current) { position = (corner[0]+corner[2])/2, button = PointerEventData.InputButton.Left };
            var under = new List<RaycastResult>();
            EventSystem.current.RaycastAll(e, under);
            var top = under.Count > 0 ? ExecuteEvents.GetEventHandler<IPointerClickHandler>(under[0].gameObject) : null;
            if (top != b.gameObject)
            {
                log.AppendLine($"  button {name} at {e.position} is covered by {(under.Count > 0 ? under[0].gameObject.name : "nothing")}");
                yield break;
            }
            e.pointerCurrentRaycast = e.pointerPressRaycast = under[0];
            ExecuteEvents.Execute(top, e, ExecuteEvents.pointerEnterHandler);
            ExecuteEvents.Execute(top, e, ExecuteEvents.pointerDownHandler);
            yield return null;
            if (!top) yield break;
            hit = true;
            ExecuteEvents.Execute(top, e, ExecuteEvents.pointerUpHandler);
            ExecuteEvents.Execute(top, e, ExecuteEvents.pointerClickHandler);
            yield return null;
            yield return null;
        }

        // ---- skills and powers
        /// <summary>The key for the inventory, then the tab with the skills.</summary>
        IEnumerator OpenSkills()
        {
            Controls.LetGo();
            yield return Until(() => Hud.Screen == null, 2);
            yield return Wait(.25f);
            Controls.Press("inventory");
            yield return Until(() => Hud.Screen == "inventory", 3);
            yield return Click("pane_1");
        }
        IEnumerator CloseSkills()
        {
            yield return Wait(.25f);
            Controls.Press("inventory");
            yield return Until(() => Hud.Screen == null, 3);
            yield return Wait(.2f);
        }

        /// <summary>Learn all 27 skills in the menu with points from experience, page by page.</summary>
        IEnumerator Talents()
        {
            var pr = Game.Profile;
            Check($"a new game starts without skills ({pr.Data.skills.Count})", pr.Data.skills.Count == 0);
            yield return OpenSkills();
            Check("the inventory key opens the skills", Hud.Screen == "inventory" && Named("skill_air_dash"));
            yield return Shot("skills_new_game");

            // refusals
            int points = pr.Data.points;
            yield return Click("skill_slipstream");
            Check("a skill behind another one is refused", hit && !pr.Has("slipstream") && pr.Data.points == points);
            if (points == 0)
            {
                yield return Click("skill_air_dash");
                Check("a skill without points is refused", hit && !pr.Has("air_dash"));
            }
            string was = PowerBook.Slot(pr, 0);
            yield return Click("slot_0");
            bool opened = hit;
            yield return Click("power_frost");
            Check("a power that is not learned cannot be slotted", opened && hit && PowerBook.Slot(pr, 0) == was);
            yield return Click("power_cancel");
            Check("the list of powers can be left", hit && !Named("power_cancel"));
            yield return CloseSkills();

            // points come from experience, one for each level
            int cost = Skills.All.Sum(s => s.Cost), level = pr.Level;
            points = pr.Data.points;
            for (int i = 0; i < 2000 && pr.Data.points < cost; i++) pr.Learn(500);
            Check($"levels {level} to {pr.Level} pay for all skills ({pr.Data.points} points, {cost} needed)", pr.Data.points >= cost && pr.Data.points-points == pr.Level-level);
            yield return Wait(.5f);

            yield return OpenSkills();
            points = pr.Data.points;
            for (int page = 0; page < Skills.Pages.Length; page++)
            {
                yield return Click("page_"+page);
                var learned = new List<string>();
                foreach (var s in Skills.All.Where(x => Skills.Cell(x).page == page).OrderBy(x => x.Tier))
                {
                    int before = pr.Data.points;
                    yield return Click("skill_"+s.Id);
                    if (hit && pr.Has(s.Id) && before-pr.Data.points == s.Cost) learned.Add(s.Name);
                    else log.AppendLine($"  {s.Id}: click {hit}, learned {pr.Has(s.Id)}, points {before} to {pr.Data.points}");
                }
                int all = Skills.All.Count(x => Skills.Cell(x).page == page);
                Check($"page {Skills.Pages[page]}: {learned.Count} of {all} skills learned by clicking ({string.Join(", ", learned)})", learned.Count == all);
                yield return Shot("skills_"+Skills.Pages[page].ToLowerInvariant().Replace(' ', '_'));
            }
            Check($"all {Skills.All.Count} skills are learned for {points-pr.Data.points} points", Skills.All.Count == 27 && Skills.All.All(s => pr.Has(s.Id)) && points-pr.Data.points == cost);
            Check($"all {PowerBook.All.Count} powers are open", PowerBook.All.Count == 15 && PowerBook.All.All(d => PowerBook.Known(pr, d.Id)));
            yield return Click("slot_2");
            Check("the list shows all 15 powers", PowerBook.All.All(d => Named("power_"+d.Id)));
            yield return Shot("power_list");
            yield return Click("power_cancel");
            yield return CloseSkills();
            Game.Save();
            var d2 = JsonUtility.FromJson<SaveData>(File.ReadAllText(Game.SaveFile));
            Check($"the skills are in the save file ({d2.skills.Count})", Skills.All.All(s => d2.skills.Contains(s.Id)));
        }

        /// <summary>Put a power into a slot through the menu.</summary>
        IEnumerator PutPower(int slot, string id)
        {
            yield return OpenSkills();
            yield return Click("slot_"+slot);
            bool a = hit;
            yield return Click("power_"+id);
            bool b = hit;
            yield return CloseSkills();
            if (!a || !b || PowerBook.Slot(Game.Profile, slot) != id || Hud.Screen != null) Check($"{id} goes into slot {slot+1} through the menu", false);
        }

        // ---- difficulty
        IEnumerator OpenSettings()
        {
            yield return Until(() => Hud.Screen == null && !Cam.Directing, 6);
            Controls.LetGo();
            yield return Wait(.3f);
            Controls.Press("pause");
            yield return Until(() => Hud.Screen == "pause", 3);
            yield return Click(() => Labelled("Settings"), "Settings");
            yield return Click("settings_Game");
        }
        IEnumerator CloseSettings()
        {
            Hud.Close();
            Hud.Close();
            yield return Until(() => Hud.Screen == null, 2);
            yield return Wait(.3f);
        }
        /// <summary>Before chapter 6 is done the menu offers three steps.</summary>
        IEnumerator FoldLocked()
        {
            yield return OpenSettings();
            Check("the settings open from the pause menu", Hud.Screen == "settings");
            Check("the Fold difficulty is not offered before chapter 6", !Director.FoldOpen && Named("choice_Hard") && !Named("choice_Fold"));
            yield return Shot("difficulty_locked");
            yield return Click("choice_Hard");
            Check("Hard can be chosen", hit && Settings.Difficulty == 2 && Director.Level.Name == "Hard");
            yield return Click("choice_Normal");
            Settings.Difficulty = 3;                            // as if the settings came from another save
            Settings.Fit();
            Check("a story without chapter 6 falls back to Hard", Settings.Difficulty == 2);
            Settings.Difficulty = 1;
            yield return Click("settings_About");
            yield return Shot("about");
            var words = string.Join(" ", FindObjectsByType<Text>(FindObjectsSortMode.None).Select(t => t.text));
            Check("the About page names every foreign part", new[] { "MakeHuman", "Mika Suominen", "CC0", "Jost", "Barlow Condensed", "SIL Open Font License" }.All(words.Contains));
            yield return Click("settings_Game");
            yield return CloseSettings();
        }
        /// <summary>After chapter 6 Fold can be chosen, works in a fight and stays after a restart.</summary>
        IEnumerator FoldChosen()
        {
            Check("the Fold difficulty is open after chapter 6", Director.FoldOpen);
            yield return OpenSettings();
            yield return Shot("difficulty_open");
            yield return Click("choice_Fold");
            Check("Fold can be chosen in the menu", hit && Settings.Difficulty == 3 && Director.Level.Name == "Fold");
            Check($"enemies hit twice as hard ({Settings.EnemyDamage:0.00})", Mathf.Approximately(Settings.EnemyDamage, 2));
            Settings.Save();
            Settings.Difficulty = 0;
            Settings.Load();
            Check("Fold is still chosen after loading the settings", Settings.Difficulty == 3);
            yield return Click("choice_Normal");
            Check("Normal can be chosen again", hit && Settings.Difficulty == 1);
            yield return CloseSettings();
        }
    }
}
