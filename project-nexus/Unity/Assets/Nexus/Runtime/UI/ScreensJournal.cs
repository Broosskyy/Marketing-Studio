using System.Linq;
using UnityEngine;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>Journal: chapters and side stories with their state, what happened so far, open goals, choices, repeat.</summary>
    public sealed partial class Screens
    {
        string story;

        void Journal()
        {
            var body = Head("Journal");
            var all = Director.Chapters().Concat(Director.SideQuests()).ToList();
            var current = Director.Run?.Mission.Id;
            if (story == null || all.All(e => e.Mission.Id != story)) story = current ?? all.LastOrDefault(e => e.State != MissionState.Locked).Mission?.Id ?? all[0].Mission.Id;
            float y = 0;
            void Row(Director.Entry e)
            {
                bool shut = e.State == MissionState.Locked;
                var b = Ui.Button(body, shut ? "Not reached yet" : e.Mission.Title, () => { story = e.Mission.Id; Draw(); }, shut ? "lock" : e.State == MissionState.Done ? "check" : e.State == MissionState.Running ? "flag" : "goal", 26);
                b.R.At(0, 1, 0, -y, 470, 54);
                b.Mark(e.Mission.Id == story);
                y += 60;
            }
            Ui.Text(body, "Act one: Return to Sender", 26, Ui.Amber, TextAnchor.UpperLeft, false, true).At(0, 1, 4, 0, 470, 34);
            y = 42;
            foreach (var e in Director.Chapters()) Row(e);
            y += 14;
            Ui.Text(body, "Side stories", 26, Ui.Amber, TextAnchor.UpperLeft, false, true).At(0, 1, 4, -y, 470, 34);
            y += 42;
            foreach (var e in Director.SideQuests()) Row(e);

            var at = all.First(e => e.Mission.Id == story);
            var m = at.Mission;
            var page = Ui.Panel(body, Ui.Ink).At(0, 1, 510, 0, 820, 830);
            if (at.State == MissionState.Locked)
            {
                Ui.Text(page.transform, "Not reached yet", 44, Ui.Cream, TextAnchor.UpperLeft, true, true).At(0, 1, 40, -32, 740, 56);
                Ui.Text(page.transform, "Finish the chapter before it to open this one.", 28, Ui.Muted, TextAnchor.UpperLeft).Wrap().At(0, 1, 40, -98, 740, 80);
                return;
            }
            Ui.Text(page.transform, m.Title, 44, Ui.Cream, TextAnchor.UpperLeft, true, true).At(0, 1, 40, -32, 740, 56);
            Ui.Text(page.transform, m.Place, 26, Ui.Amber, TextAnchor.UpperLeft, false, true).At(0, 1, 40, -90, 740, 34);
            var area = Ui.Box(page.transform).At(0, 1, 40, -136, 740, 560);
            var list = Ui.List(area, out var sr, 8);
            ((RectTransform)sr.transform).Fill();
            void Line(string s, Color c, int size = 27)
            {
                s = Loc.T(s);
                Ui.Text(list, s, size, c, TextAnchor.UpperLeft).Wrap().Row(size*1.36f*Mathf.Max(1, Mathf.Ceil(s.Length*size*.47f/720f)));
            }
            Line(m.Summary, Ui.Muted);
            var log = Director.Log().Where(l => l.Mission.Id == m.Id).ToList();
            foreach (var l in log)
            {
                foreach (var s in l.Open) Line("•  "+Loc.T(s), Ui.Cream);
                foreach (var s in l.History) Line(s, Ui.Cream);
            }
            if (m.Extras.Length > 0) Line("Bonus goals", Ui.Amber, 25);
            foreach (var x in m.Extras) Line((at.Extras.Contains(x.Id) ? "✓  " : "–  ")+Loc.T(x.Text), at.Extras.Contains(x.Id) ? Ui.Teal : Ui.Muted);
            if (at.Best > 0) Line(Loc.F("Best time {0}:{1}", (int)at.Best/60, ((int)at.Best%60).ToString("00")), Ui.Muted);
            if (at.State != MissionState.Running && !Director.Busy)
            {
                var go = Ui.Button(page.transform, at.State == MissionState.Done ? "Play again" : "Start", () =>
                {
                    Hide();
                    Director.Play(m.Id);
                }, "arrow", 28);
                go.R.At(0, 0, 40, 36, 340, 60);
                Ui.Select(go.R.gameObject);
            }

            var side_ = Ui.Panel(body, Ui.Ink).At(1, 1, 0, 0, 420, 830);
            Ui.Text(side_.transform, "Your choices", 30, Ui.Amber, TextAnchor.UpperLeft, true, true).At(0, 1, 30, -30, 360, 40);
            var past = Director.Choices();
            float h = -84;
            if (past.Count == 0) Ui.Text(side_.transform, "None yet", 26, Ui.Muted, TextAnchor.UpperLeft).At(0, 1, 30, h, 360, 34);
            foreach (var c in past.Take(8))
            {
                Ui.Text(side_.transform, c.Question, 22, Ui.Muted, TextAnchor.UpperLeft).Wrap().At(0, 1, 30, h, 362, 54);
                Ui.Text(side_.transform, c.Answer, 25, Ui.Cream, TextAnchor.UpperLeft, false, true).Wrap().At(0, 1, 30, h-50, 362, 38);
                h -= 92;
            }
        }
    }
}
