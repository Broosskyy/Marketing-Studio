using UnityEngine;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>The page of forms: who can be worn, how they fight, and where the others are to be found.</summary>
    public sealed partial class Screens
    {
        string being;
        void BeingsPage()
        {
            var body = Head("Forms"); if (being == null || !Roster.Has(being)) being = (Roster.All.Find(b => Beings.Has(b.Id)) ?? Roster.All[0]).Id; float y = 0;
            foreach (var b in Roster.All)
            {
                bool has = Beings.Has(b.Id); var k = Ui.Button(body, has ? b.Name : "Unknown form", () => { being = b.Id; Draw(); }, has ? "form" : "lock", 27); k.R.At(0, 1, 0, -y, 400, 62); k.B.name = "being_"+b.Id; k.Mark(b.Id == being); if (b.Id == being) entry = k.R.gameObject; y += 70;
            }
            var d = Roster.Get(being); bool mine = Beings.Has(being); string why = Beings.Why(being); BeingStage.Show(being, !mine); ColorUtility.TryParseHtmlString(d.Tint, out var tint);
            var frame = Ui.Panel(body, new Color(.055f, .07f, .095f, 1)).At(0, 1, 424, 0, 620, 620); var pic = Ui.Box(frame.transform, "figure").gameObject.AddComponent<RawImage>(); pic.raycastTarget = false; pic.texture = BeingStage.Picture; pic.rectTransform.Fill(); live.Add(() => { if (pic && pic.texture != BeingStage.Picture) pic.texture = BeingStage.Picture; });
            var tag = Ui.Panel(frame.transform, new Color(1, 1, 1, .08f)).At(0, 0, 20, 20, 150, 34, 0, 0); Ui.Text(tag.transform, Prototypes.Tag, 20, Ui.Muted, TextAnchor.MiddleCenter).Fill();
            const float x = 1080, w = 640; Ui.Text(body, mine ? d.Name : "Unknown form", 44, Ui.Cream, TextAnchor.UpperLeft, true, true).At(0, 1, x, 4, w, 56); if (mine) Ui.Text(body, d.Title, 24, tint, TextAnchor.UpperLeft).At(0, 1, x, -54, w, 34);
            if (!mine) { Ui.Text(body, d.Hint, 28, Ui.Cream, TextAnchor.UpperLeft).Wrap().At(0, 1, x, -70, w, 120); return; }
            Ui.Text(body, d.Text, 23, Ui.Muted, TextAnchor.UpperLeft).Wrap().At(0, 1, x, -94, w, 66); Ui.Text(body, d.Moves, 23, Ui.Muted, TextAnchor.UpperLeft).Wrap().At(0, 1, x, -160, w, 62); y = 232;
            void Act(BeingAct a, string key) { Ui.Glyph(body, a.Icon, tint).At(0, 1, x, -y-6, 38, 38); Ui.Text(body, a.Name, 25, Ui.Cream, TextAnchor.UpperLeft, true).At(0, 1, x+54, -y, w-160, 32); Ui.Text(body, KeyCaps.Caps(key), 21, Ui.Muted, TextAnchor.UpperRight).At(0, 1, x+w-110, -y+2, 110, 30); Ui.Text(body, a.Text, 20, Ui.Muted, TextAnchor.UpperLeft).Wrap().At(0, 1, x+54, -y-32, w-60, 54); y += 92; }
            for (int i = 0; i < 3; i++) Act(d.Skills[i], "skill"+(i+1)); Act(d.Ultimate, "ultimate");
            var go = Ui.Button(body, "Take this form", () => { string id = being; Hide(); Game.Hero.Wear(id); }, "form", 27); go.R.At(0, 1, x, -y-6, 330, 60); go.B.name = "wear"; go.B.interactable = why == null; if (why != null) Ui.Text(body, why, 21, Ui.Muted, TextAnchor.MiddleLeft).Wrap().At(0, 1, x+350, -y-6, w-350, 60);
        }
    }
}
