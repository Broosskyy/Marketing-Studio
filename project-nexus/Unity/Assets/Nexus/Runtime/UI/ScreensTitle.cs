using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>Main menu, training settings and the collection.</summary>
    public sealed partial class Screens
    {
        int shelf;

        void Title()
        {
            Ui.Img(root, Ui.Soft, new Color(.02f, .035f, .055f, .92f)).At(0, .5f, -900, 0, 2300, 2300, 0, .5f);
            Ui.Img(root, Ui.Soft, new Color(.02f, .035f, .055f, .75f)).At(0, .5f, 0, 274, 560, 190, 0, .5f);                 // amber letters need more shade than the white ones
            Ui.Text(root, "PROJECT NEXUS", 112, Ui.Cream, TextAnchor.LowerLeft, true, true).At(0, .5f, 118, 300, 1300, 130, 0, 0);
            Ui.Text(root, "Ascension", 50, Ui.Amber, TextAnchor.UpperLeft, true, false, true).At(0, .5f, 126, 306, 900, 62, 0, 1);
            var col = Ui.Box(root).At(0, .5f, 122, 218, 460, 700, 0, 1);
            float y = 0;
            GameObject first = null;

            void Big(string text, string icon, Action act)
            {
                var b = Ui.Button(col, text, act, icon, 31);
                b.R.At(0, 1, 0, -y, 460, 68);
                first = first ? first : b.R.gameObject;
                y += 78;
            }
            if (Game.HasSave) Big("Continue", "arrow", () => { Hide(); Game.Continue(); });
            Big(Game.HasSave ? "New story" : "Start the story", "wing", () =>
            {
                if (Game.HasSave) Confirm("Start over?", "Your current save is replaced. One backup copy stays on disk.", "Start over", Begin);
                else Begin();
            });
            Big("Online", "rift", () => { Hide(); NetPlay.Open(); });
            Big("Co-op", "shield", () => { Hide(); NetPlay.Open("waves"); });
            Big("Settings", "gear", () => { from = "title"; Show("settings", null); });
            if (!Application.isMobilePlatform && Application.platform != RuntimePlatform.WebGLPlayer) Big("Quit", "dash", () => { Game.Save(); Application.Quit(); });

            var grid = Ui.Box(root).At(0, .5f, 620, 218, 700, 420, 0, 1);
            int n = 0;
            void Tile(string text, string hint, string icon, Action act)
            {
                var b = Ui.Button(grid, null, act);
                b.R.At(0, 1, n%3*232, -(n/3)*204, 220, 192);
                Ui.Glyph(b.R, icon, Ui.Amber).At(.5f, 1, 0, -24, 54, 54);
                Ui.Text(b.R, text, 27, Ui.Cream, TextAnchor.MiddleCenter, false, true).At(.5f, 1, 0, -88, 206, 32);
                Ui.Text(b.R, hint, 21, Ui.Muted, TextAnchor.UpperCenter).Wrap().At(.5f, 1, 0, -122, 196, 60);
                n++;
            }
            Tile("Training", "Opponents, powers and combos", "sword", () => { Hide(); FreePlay.Begin(FreePlay.Kind.Training); });
            Tile("Creative", "Build an island of your own", "cube", () => { Hide(); FreePlay.Begin(FreePlay.Kind.Creative); });
            Tile("Arcade", "Lamplighter on the old cabinet", "coin", () => { Hide(); FreePlay.Begin(FreePlay.Kind.Arcade); });
            Tile("Character editor", "Face, hair, clothes", "suit", () => { Hide(); Game.State = Mode.Play; Look.Weather = Sky.Clear; Showroom.I.Tailor(); });
            Tile("Collection", "What you own and what is missing", "trophy", () => Show("collection", null));
            Tile("Atelier", "Every model, effect and sound", "eye", () =>
            {
                Hide();
                Game.State = Mode.Play;
                Look.Weather = Sky.Clear;
                if (!Game.Profile.Flag("opening_done")) Story.I.Free();
                else Game.Continue();
                Showroom.I.Enter();
            });
            Ui.Text(root, Loc.F("Prototype {0}", Application.version), 22, Ui.Cream, TextAnchor.LowerLeft, false, false, true).At(0, 0, 122, 44, 800, 30);
            entry = first;
        }

        void Training()
        {
            var t = FreePlay.I;
            var p = Ui.Panel(root, Ui.Deep, true).At(0, .5f, 60, 0, 520, 1010);
            Ui.Text(p.transform, "Training", 46, Ui.Cream, TextAnchor.UpperLeft, true, true).At(0, 1, 30, -24, 440, 60);
            float y = -100;
            void H(string s) { Ui.Text(p.transform, s, 25, Ui.Amber, TextAnchor.LowerLeft, false, true).At(0, 1, 30, y, 440, 32); y -= 40; }
            void Chips(string[] o, int now, Action<int> set, int per)
            {
                float w = 460f/per;
                for (int i = 0; i < o.Length; i++)
                {
                    int k = i;
                    var b = Ui.Button(p.transform, o[i], () => { set(k); Draw(); }, null, 24, TextAnchor.MiddleCenter);
                    b.R.At(0, 1, 30+i%per*w, y-i/per*52, w-6, 46);
                    b.Mark(i == now);
                }
                y -= (o.Length+per-1)/per*52+12;
            }
            H("Opponent");
            Chips(FreePlay.Opponents.Select(o => o.Name).ToArray(), t.Opponent, i => t.Opponent = i, 3);
            H("Number");
            Chips(new[] { "1", "2", "3", "4", "5", "6" }, t.Count-1, i => t.Count = i+1, 6);
            H("Rules");
            Chips(Rules.All.Select(r => r.Name).ToArray(), Rules.All.ToList().IndexOf(Rules.Now), i => Rules.Use(Rules.All[i]), 3);
            Chips(new[] { "Fight back", "Stand still" }, t.Hostile ? 0 : 1, i => t.Hostile = i == 0, 2);
            Chips(new[] { "Endless energy", "Normal energy" }, t.Endless ? 0 : 1, i => t.Endless = i == 0, 2);
            Chips(new[] { "Unbreakable", "Normal health" }, t.Safe ? 0 : 1, i => t.Safe = i == 0, 2);
            var go = Ui.Button(p.transform, "Call opponents", () => { Hide(); t.Call(); }, null, 28, TextAnchor.MiddleCenter);
            go.R.At(0, 0, 30, 158, 460, 58);
            go.Mark(true);
            Ui.Button(p.transform, "Clear the ring", () => { t.Clear(); Hide(); }, null, 25, TextAnchor.MiddleCenter).R.At(0, 0, 30, 96, 460, 52);
            Ui.Button(p.transform, "Back to the main menu", () => { Hide(); FreePlay.End(); }, null, 25, TextAnchor.MiddleCenter).R.At(0, 0, 30, 34, 460, 52);
            Ui.Select(go.R.gameObject);
        }

        /// <summary>All items of the game by kind. Missing ones are dark and say where they come from.</summary>
        void Collection()
        {
            var body = Head("Collection");
            var pr = Game.Profile;
            var kinds = Cats.Where(c => c.s != Slot.Material && c.s != Slot.Consumable).ToArray();
            shelf = Mathf.Clamp(shelf, 0, kinds.Length-1);
            for (int i = 0; i < kinds.Length; i++)
            {
                int k = i;
                var all = Catalog.All.Where(d => d.Slot == kinds[k].s).ToArray();
                var b = Ui.Button(body, Loc.T(kinds[i].t)+$"   {all.Count(d => pr.Owns(d.Id))}/{all.Length}", () => { shelf = k; picked = null; scroll = 0; Draw(); }, kinds[i].i, 24);
                b.R.At(0, 1, 0, -i*58, 300, 52);
                b.B.name = "shelf_"+i;
                b.Mark(i == shelf);
            }
            var list = Ui.Box(body).At(0, 1, 330, 0, 640, 820);
            var items = Catalog.All.Where(d => d.Slot == kinds[shelf].s).OrderBy(d => d.Rarity).ToList();
            Grid(list, items, d => pr.Owns(d.Id) ? Loc.T("Owned") : Loc.T(d.Rarity.ToString()), d => pr.Owns(d.Id));
            var it = Catalog.Get(picked);
            if (it == null) return;
            var side = Ui.Panel(body, Ui.Ink).At(1, 1, 0, 0, 620, 640);
            bool have = pr.Owns(it.Id);
            Ui.Item(side.transform, it, have ? Tint(it) : new Color(.3f, .32f, .36f), .5f, 1, 0, -170, 380).color = have ? Color.white : new Color(.16f, .18f, .22f);
            Ui.Text(side.transform, it.Name, 42, Ui.Cream, TextAnchor.UpperLeft, true, true).At(0, 1, 36, -330, 540, 52);
            Ui.Text(side.transform, it.Rarity.ToString(), 26, Looks.Rarity(it.Rarity), TextAnchor.UpperLeft, false, true).At(0, 1, 36, -386, 540, 34);
            Ui.Text(side.transform, it.Text, 27, Ui.Muted, TextAnchor.UpperLeft).Wrap().At(0, 1, 36, -428, 548, 100);
            Ui.Text(side.transform, have ? "In your collection" : Source(it), 27, have ? Ui.Teal : Ui.Amber, TextAnchor.UpperLeft, false, true).Wrap().At(0, 1, 36, -550, 548, 70);
        }

        static string Source(ItemDef d)
        {
            if (Crafting.All.Any(r => r.Out == d.Id)) return "Can be crafted at a workbench";
            if (d.Price > 0) return Loc.F("Harbour Market, about {0} credits", Loc.N(d.Price));
            return "Reward from the story, a boss or an activity";
        }
    }
}
