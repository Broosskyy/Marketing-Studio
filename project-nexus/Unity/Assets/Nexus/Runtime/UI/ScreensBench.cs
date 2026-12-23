using System.Linq;
using UnityEngine;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>The test bench page of the Atelier: movement, time, measuring lines, pictures.</summary>
    public sealed partial class Screens
    {
        bool bench;

        /// <summary>Fills the option list on the right in place of the usual entries.</summary>
        void BenchPage(RectTransform opt, System.Action<string> head, System.Action<string[], System.Func<int>, System.Action<int>, int> chips)
        {
            var S = Showroom.I; var B = Bench.I;
            if (S.Now == null || !S.Now.Rigged && !S.Team)
            {
                Ui.Text(opt, "Choose a figure on the left to see it walk, or show three bodies next to each other.", 23, Ui.Cream, TextAnchor.UpperLeft).Wrap().Row(96);
            }
            head("Figures"); chips(new[] { "Selection", "Three bodies" }, () => S.Team ? 1 : 0, i => S.Trio(i == 1), 2);
            head("Direction"); chips(Bench.Ways, () => B.Way, i => B.Way = i, 3);
            head("Pace"); chips(Bench.Paces, () => B.Pace, i => B.Pace = i, 3);
            head("Speed of time"); chips(Bench.RateNames, () => B.Rate, i => B.Rate = i, 3);
            chips(new[] { "One picture on", "Ten pictures on" }, () => -1, i => B.Step(i == 0 ? 1 : 10), 2);
            head("Show"); chips(new[] { "Bones", "Foot tracks" }, () => -1, i => { if (i == 0) B.Skeleton = !B.Skeleton; else B.Tracks = !B.Tracks; }, 2);
            Ui.Text(opt, Loc.F("Bones: {0}   Foot tracks: {1}", Loc.T(B.Skeleton ? "On" : "Off"), Loc.T(B.Tracks ? "On" : "Off")), 22, Ui.Muted).Row(30);
            Ui.Text(opt, "Green: the foot stands still. Red: it slides.", 22, Ui.Muted).Wrap().Row(52);
            head("Save"); chips(new[] { "Eight sides", "Film, 4 s" }, () => -1, i =>
            {
                string name = S.Team ? "three bodies" : S.Now?.Name ?? "atelier";
                uiHidden = true; Draw(); System.Action done = () => { uiHidden = false; Draw(); Hud.Note(Loc.F("Saved: {0}", B.Last)); };
                if (i == 0) B.Series(name, done); else B.Film(name, 4, done);
            }, 2);
            if (B.Last != "") Ui.Text(opt, B.Last, 18, Ui.Muted, TextAnchor.UpperLeft).Wrap().Row(74);
        }
    }
}
