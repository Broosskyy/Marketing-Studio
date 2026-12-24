using System;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>The character editor. Works on a draft; nothing is stored before "Use this character".</summary>
    public sealed partial class Screens
    {
        int personTab; static readonly string[] personTabs = { "Body", "Face", "Hair", "Clothes" }; readonly System.Random dice = new System.Random();
        /// <summary>The skin colours only tint a painted skin. Without its tone the light ones all look white on a button.</summary>
        static readonly Color SkinTone = new Color(.92f, .75f, .65f);
        static Color Rgb(int v) => new Color((v >> 16 & 255)/255f, (v >> 8 & 255)/255f, (v & 255)/255f);

        void Person()
        {
            var S = Showroom.I; var d = S.Draft; Drag(root); var left = Ui.Panel(root, new Color(.03f, .045f, .065f, .82f), true).At(0, .5f, 40, 0, 520, 1000); Ui.Text(left.transform, "Character editor", 44, Ui.Cream, TextAnchor.UpperLeft, true, true).At(0, 1, 26, -18, 460, 56);
            void Again() { S.Fit(); Draw(); }
            var who = new[] { "Juno Varr", "Own character" }; for (int i = 0; i < 2; i++) { int k = i; var b = Ui.Button(left.transform, who[i], () => { S.Custom = k == 1; S.Fit(); S.Closeup(0); Draw(); }, null, 25, TextAnchor.MiddleCenter); b.R.At(0, 1, 26+i*236, -92, 228, 52); b.B.name = "who_"+i; b.Mark(S.Custom == (k == 1)); }
            if (!S.Custom) Ui.Text(left.transform, "Juno is the heroine of the story. Your own character flies, fights and wears every exosuit in the same way. Looks never change strength.", 26, Ui.Muted, TextAnchor.UpperLeft).Wrap().At(0, 1, 28, -170, 464, 200);
            else
            {
                for (int i = 0; i < 4; i++) { int k = i; var b = Ui.Button(left.transform, personTabs[i], () => { personTab = k; S.Closeup(k == 1 || k == 2 ? 2 : 0); keep = 0; Draw(); }, null, 23, TextAnchor.MiddleCenter); b.R.At(0, 1, 26+i*118, -158, 112, 46); b.B.name = "person_"+i; b.Mark(personTab == k); }
                var area = Ui.Box(left.transform).Fill(26, 218, 22, 210); var list = Ui.List(area, out var sr, 8); ((RectTransform)sr.transform).Fill();
                void H(string t) => Ui.Text(list, t, 24, Ui.Amber, TextAnchor.LowerLeft, false, true).Row(36);
                void Chips(string[] o, int now, Action<int> set, int per = 2) { for (int i = 0; i < o.Length; i += per) { var row = Ui.Box(list).Row(48); for (int j = 0; j < per && i+j < o.Length; j++) { int k = i+j; float w = 466f/per; var x = Ui.Button(row, o[k], () => { set(k); keep = sr.verticalNormalizedPosition; Again(); }, null, 23, TextAnchor.MiddleCenter); x.R.At(0, .5f, j*w, 0, w-6, 46); x.Mark(k == now); } } }
                void Swatches(int[] c, int now, Action<int> set, bool none = false, Color? tint = null) { int off = none ? 1 : 0; for (int i = 0; i < c.Length+off; i += 8) { var row = Ui.Box(list).Row(54); for (int j = 0; j < 8 && i+j < c.Length+off; j++) { int k = i+j-off; var x = Ui.Button(row, k < 0 ? "–" : "", () => { set(k); keep = sr.verticalNormalizedPosition; Again(); }, null, 26, TextAnchor.MiddleCenter); x.R.At(0, .5f, j*58, 0, 52, 50); if (k >= 0) x.Bg.color = Rgb(c[k])*(tint ?? Color.white); x.Edge.color = k == now ? Ui.Teal : Ui.Line; if (k == now) Ui.Img(x.Bg.transform, Ui.Disc, Ui.Teal).At(1, 0, -4, 4, 14, 14); } } }
                void Sl(string t, float a, float b, float v, Action<float> set) { var row = Ui.Box(list).Row(44); Ui.Text(row, t, 25, Ui.Cream).At(0, .5f, 0, 0, 170, 40); Ui.Slider(row, a, b, v, x => { set(x); S.Fit(); }).At(1, .5f, -14, 0, 270, 40); }
                var body = PersonLook.Body(d.body);
                switch (personTab)
                {
                    case 0: H("Build"); Chips(PersonLook.Bodies.Select(b => Loc.T(b.Name)+(b.Female ? "  ♀" : "  ♂")).ToArray(), Array.IndexOf(PersonLook.Bodies, body), i => { d.body = PersonLook.Bodies[i].Id; d.Clean(); }); H("Skin"); Swatches(PersonLook.Skins, d.skin, i => d.skin = i, false, SkinTone); Sl("Height", .94f, 1.06f, d.height, v => d.height = v); break;
                    case 1: H("Eyes"); Swatches(PersonLook.Eyes, d.eyes, i => d.eyes = i); H("Face"); foreach (var (id, label) in PersonLook.Sliders) { string s = id; Sl(label, -1, 1, d.Slider(s), v => d.Slider(s, v)); } break;
                    case 2: H("Hairstyle"); Chips(body.Hair.Select(h => PersonLook.HairNames[h]).ToArray(), Array.IndexOf(body.Hair, d.hair), i => d.hair = body.Hair[i]); H("Colour"); Swatches(PersonLook.Hairs, d.hairColour, i => d.hairColour = i); break;
                    default: H("Outfit"); Chips(body.Wear.Select(w => PersonLook.WearNames[w]).ToArray(), Array.IndexOf(body.Wear, d.wear), i => { d.wear = body.Wear[i]; d.colourA = d.colourB = d.colourC = -1; }); H("Main colour"); Swatches(PersonLook.Cloths, d.colourA, i => d.colourA = i, true); H("Second colour"); Swatches(PersonLook.Cloths, d.colourB, i => d.colourB = i, true); H("Trousers"); Swatches(PersonLook.Cloths, d.colourC, i => d.colourC = i, true); break;
                }
                if (keep > 0) { Canvas.ForceUpdateCanvases(); sr.verticalNormalizedPosition = keep; }
                Ui.Button(left.transform, "Random character", () => { S.Draft = PersonLook.Random(dice); keep = 0; S.Fit(); S.Closeup(personTab == 1 || personTab == 2 ? 2 : 0); Draw(); }, null, 24, TextAnchor.MiddleCenter).R.At(0, 0, 26, 146, 464, 48);
            }
            var ok = Ui.Button(left.transform, "Use this character", () => { Hide(); S.Keep(); }, null, 27, TextAnchor.MiddleCenter); ok.R.At(0, 0, 26, 84, 464, 54); ok.Mark(true); Ui.Button(left.transform, "Back without changes", () => { Hide(); S.Leave(); }, null, 24, TextAnchor.MiddleCenter).R.At(0, 0, 26, 26, 464, 48);
            var view = new[] { "Full figure", "Upper body", "Face" }; for (int i = 0; i < 3; i++) { int k = i; Ui.Button(root, view[i], () => S.Closeup(k), null, 23, TextAnchor.MiddleCenter).R.At(1, 0, -40-(2-i)*190, 40, 180, 50); }
            var mood = new[] { "Neutral", "Smile", "Angry", "Surprised" }; var id_ = new[] { "calm", "happy", "angry", "surprised" }; for (int i = 0; i < 4; i++) { int k = i; Ui.Button(root, mood[i], () => S.Mood(id_[k]), null, 23, TextAnchor.MiddleCenter).R.At(1, 0, -40-(3-i)*142, 98, 134, 46); }
        }
    }
}
