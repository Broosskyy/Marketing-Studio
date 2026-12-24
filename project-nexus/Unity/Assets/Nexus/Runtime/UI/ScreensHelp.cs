using System;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>Help: the controls and systems on pages, with the keys as they are bound now.</summary>
    public sealed partial class Screens
    {
        string topic = "move";

        void Help()
        {
            var body = Head("Help");
            var page = HelpBook.Pages.FirstOrDefault(p => p.Id == topic) ?? HelpBook.Pages[0];
            for (int i = 0; i < HelpBook.Pages.Length; i++)
            {
                var p = HelpBook.Pages[i];
                var b = Ui.Button(body, p.Title, () => { topic = p.Id; Draw(); }, p.Icon, 27);
                b.R.At(0, 1, 0, -i*70, 440, 60);
                b.B.name = "help_"+p.Id;
                b.Mark(p == page);
                if (p == page) entry = b.R.gameObject;
            }
            var area = Ui.Panel(body, Ui.Ink).Fill(480, 0, 0, 0);
            Ui.Text(area.transform, page.Title, 44, Ui.Cream, TextAnchor.UpperLeft, true, true).At(0, 1, 44, -30, 900, 56);
            var list = Ui.List(Ui.Box(area.transform).Fill(44, 116, 30, 30), out var sr, 14);
            ((RectTransform)sr.transform).Fill();
            foreach (var english in page.Lines)
            {
                string text = Loc.T(english);
                var pieces = Loc.Pieces(text);
                // an action without a button on this device keeps its line only when the sentence still makes sense
                if (pieces.Count > 0 && pieces[0].key != null && !KeyCaps.Has(pieces[0].key)) continue;
                var row = Ui.Box(list).Row(66);
                var line = new KeyLine(row, 28, Ui.Cream);
                line.Set(text);
                line.R.At(0, .5f, 0, 0, line.R.sizeDelta.x, line.R.sizeDelta.y);
                float room = 1230;
                if (line.Width > room) line.R.localScale = Vector3.one*Mathf.Max(.7f, room/line.Width);
            }
        }
    }
}
