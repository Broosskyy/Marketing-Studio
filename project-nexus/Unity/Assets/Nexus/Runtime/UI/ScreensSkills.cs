using System.Linq;
using UnityEngine;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>The skill tree with all 27 nodes on four pages, and the four slots that hold the active powers.</summary>
    public sealed partial class Screens
    {
        int skillPage;
        /// <summary>Slot that is being filled, or -1.</summary>
        int filling = -1;

        void Skill(RectTransform b)
        {
            var p = Game.Profile;
            Ui.Text(b, Loc.F("Level {0}   ·   {1} skill {1|point|points}", p.Level, p.Data.points), 30, Ui.Amber, TextAnchor.UpperLeft, false, true).At(0, 1, 4, 0, 800, 40);
            for (int i = 0; i < Skills.Pages.Length; i++)
            {
                int k = i;
                var tabs = Ui.Button(b, Skills.Pages[i], () => { skillPage = k; Draw(); }, null, 26, TextAnchor.MiddleCenter);
                tabs.R.At(0, 1, i*288, -46, 280, 50);
                tabs.Mark(i == skillPage);
                tabs.B.name = "page_"+i;
            }
            if (skillPage == 0)
                for (int i = 0; i < 3; i++) Ui.Text(b, Skills.Title((SkillPath)i), 32, Ui.Cream, TextAnchor.UpperLeft, true, true).At(0, 1, i*384+4, -104, 340, 40);
            else Ui.Text(b, "Learned powers go into the four slots below.", 26, Ui.Muted, TextAnchor.UpperLeft).At(0, 1, 4, -108, 1000, 34);
            foreach (var s in Skills.All)
            {
                var (page, column, row) = Skills.Cell(s);
                if (page == skillPage) Node(b, p, s, column*384, -150-row*186);
            }
            Slots(b, p);
            if (filling >= 0) Choose(p);
        }

        void Node(RectTransform b, Profile p, SkillDef s, float x, float y)
        {
            var state = Skills.State(p, s);
            bool have = state == SkillState.Learned, can = state == SkillState.Open;
            if (s.Needs != null) Ui.Flat(b, p.Has(s.Needs) ? Ui.Amber : new Color(1, 1, 1, .15f)).At(0, 1, x+180, y+12, 4, 12);
            var c = Ui.Button(b, null, () => Learn(p, s));
            c.R.At(0, 1, x, y, 366, 174);
            c.B.name = "skill_"+s.Id;
            c.Mark(have);
            if (can) c.Edge.color = Ui.Teal;
            Ui.Glyph(c.R, have ? "check" : state == SkillState.Locked ? "lock" : s.Icon, have ? Ui.Amber : can ? Ui.Teal : Ui.Muted).At(0, 1, 20, -18, 38, 38);
            Ui.Text(c.R, s.Name, 29, have ? Ui.Amber : Ui.Cream, TextAnchor.MiddleLeft, true, true).At(0, 1, 72, -18, 280, 38);
            Ui.Text(c.R, s.Text, 24, Ui.Cream, TextAnchor.UpperLeft).Wrap().At(0, 1, 22, -64, 326, 66);
            string foot = have ? "Learned" : state == SkillState.Locked ? Loc.F("Learn {0} first", Loc.T(Skills.Get(s.Needs).Name)) : Loc.F("{0} {0|point|points}", s.Cost);
            Ui.Text(c.R, foot, 22, Ui.Muted, TextAnchor.LowerLeft, false, true).At(0, 0, 22, 12, 230, 26);
            if (s.Power != null) Ui.Text(c.R, "Power", 22, have ? Ui.Teal : Ui.Muted, TextAnchor.LowerRight, false, true).At(1, 0, -20, 12, 110, 26);
        }

        void Learn(Profile p, SkillDef s)
        {
            if (p.Unlock(s.Id))
            {
                Sfx.Ui("ui_levelup");
                Game.Hero.Refit();
                Game.Report("upgrade");
                if (s.Power != null) Hud.Note(Loc.F("{0} learned. Put it into a power slot.", Loc.T(s.Name)));
                Draw();
                return;
            }
            if (p.Has(s.Id)) return;
            Sfx.Ui("ui_error");
            Hud.Note(s.Needs != null && !p.Has(s.Needs) ? Loc.F("Learn {0} first", Loc.T(Skills.Get(s.Needs).Name)) : Loc.T("Not enough skill points"));
        }

        void Slots(RectTransform b, Profile p)
        {
            Ui.Text(b, "Power slots", 28, Ui.Amber, TextAnchor.UpperLeft, false, true).At(0, 1, 4, -716, 500, 34);
            for (int i = 0; i < PowerBook.Slots; i++)
            {
                int k = i;
                var d = PowerBook.Get(PowerBook.Slot(p, i));
                var c = Ui.Button(b, d.Name, () => { filling = k; Draw(); }, d.Icon, 26);
                c.R.At(0, 1, i*288, -756, 280, 70);
                c.B.name = "slot_"+i;
                c.Mark(filling == i);
                Ui.Text(c.R, KeyCaps.Caps("skill"+(i+1)), 22, Ui.Muted, TextAnchor.UpperRight, false, true).At(1, 1, -12, -6, 90, 26);
            }
        }

        /// <summary>All 15 powers by path. Those not learned yet say what opens them.</summary>
        void Choose(Profile p)
        {
            var veil = Ui.Flat(root, new Color(0, 0, 0, .7f), true).Fill();
            var box = Ui.Panel(veil.transform, Ui.Deep, true).At(.5f, .5f, 0, 0, 1180, 850);
            Ui.Text(box.transform, Loc.F("Power for slot {0}", filling+1), 42, Ui.Cream, TextAnchor.UpperLeft, true, true).At(0, 1, 36, -26, 800, 54);
            string now = PowerBook.Slot(p, filling);
            GameObject first = null;
            int column = 0;
            foreach (var path in new[] { SkillPath.Technology, SkillPath.Inner, SkillPath.Mystic })
            {
                float x = 36+column++*374, y = -140;
                Ui.Text(box.transform, Skills.Title(path), 30, Ui.Amber, TextAnchor.UpperLeft, false, true).At(0, 1, x, -96, 340, 38);
                foreach (var d in PowerBook.Of(path))
                {
                    bool known = PowerBook.Known(p, d.Id);
                    var c = Ui.Button(box.transform, null, () => Put(p, d));
                    c.R.At(0, 1, x, y, 360, 110);
                    c.B.name = "power_"+d.Id;
                    c.Mark(d.Id == now);
                    Ui.Glyph(c.R, known ? d.Icon : "lock", d.Id == now ? Ui.Amber : known ? Ui.Teal : Ui.Muted).At(0, 1, 16, -14, 34, 34);
                    Ui.Text(c.R, d.Name, 27, known ? Ui.Cream : Ui.Muted, TextAnchor.MiddleLeft, true, true).At(0, 1, 62, -14, 280, 34);
                    Ui.Text(c.R, known ? Loc.T(d.Text) : Loc.F("Learn {0} first", Loc.T(Skills.Get(d.Skill).Name)), 21, known ? Ui.Cream : Ui.Muted, TextAnchor.UpperLeft).Wrap().At(0, 1, 18, -54, 330, 52);
                    if (d.Id == now) first = c.R.gameObject;
                    y -= 118;
                }
            }
            var no = Ui.Button(box.transform, "Cancel", Cancel, null, 27, TextAnchor.MiddleCenter);
            no.R.At(1, 1, -36, -24, 200, 54);
            no.B.name = "power_cancel";
            void Cancel() { filling = -1; Unask(); }
            Ask(veil.transform, Cancel);
            entry = first ? first : no.R.gameObject;
        }

        void Put(Profile p, PowerDef d)
        {
            if (!PowerBook.Assign(p, filling, d.Id))
            {
                Sfx.Ui("ui_error");
                Hud.Note(Loc.F("Learn {0} first", Loc.T(Skills.Get(d.Skill).Name)));
                return;
            }
            Sfx.Ui("equip");
            filling = -1;
            Draw();
        }
    }
}
