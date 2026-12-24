using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Nexus
{
#if NEXUS_SIM
    public static class TouchEditor { public static void Open(Component owner) { } }
#else
    /// <summary>Moves the touch buttons: pick a situation, drag, done. Buttons that would lie on each other turn red.</summary>
    public sealed class TouchEditor : MonoBehaviour
    {
        static readonly (Stand s, string name)[] pages = { (Stand.Foot, "On foot"), (Stand.Fly, "Flying"), (Stand.Car, "Car"), (Stand.Tank, "Tank"), (Stand.Mech, "Walker"), (Stand.Board, "Board"), (Stand.Blocks, "Building"), (Stand.Online, "Online") };
        public static TouchEditor I { get; private set; }

        readonly List<TouchPad.Key> keys = new List<TouchPad.Key>();
        readonly HashSet<TouchSpot> bad = new HashSet<TouchSpot>();
        Stand stand;
        RectTransform area, bar;
        CanvasGroup barGroup;
        Text title;
        Vector2 size;
        const float Wide = 208, High = 142;

        public static void Open(Component owner)
        {
            if (I) return;
            var c = Ui.Canvas(owner.GetComponentInParent<Canvas>().rootCanvas.transform.parent, "TouchEditor", 40);
            var s = c.GetComponent<CanvasScaler>();
            s.uiScaleMode = CanvasScaler.ScaleMode.ConstantPixelSize;
            s.scaleFactor = Device.Density;
            I = c.gameObject.AddComponent<TouchEditor>();
            I.Build();
        }
        public static void Close() { if (I) { TouchLayout.Save(); if (TouchPad.I) TouchPad.I.Rebuild(); Destroy(I.gameObject); I = null; } }
        void OnDestroy() { if (I == this) I = null; }

        void Build()
        {
            Ui.Flat(transform, new Color(.05f, .075f, .1f, 1), true).Fill();
            var safe = Device.Safe;
            float d = Device.Density;
            size = new Vector2(safe.width, safe.height)/d;
            area = Ui.Box(transform, "area");
            area.anchorMin = area.anchorMax = area.pivot = Vector2.zero;
            area.anchoredPosition = new Vector2(safe.x, safe.y)/d;
            area.sizeDelta = size;
            Ui.Frame(area, Ui.Line).Fill();
            // One small block of controls. It looks for a place where it covers no button.
            bar = Ui.Box(area, "bar");
            bar.anchorMin = bar.anchorMax = bar.pivot = Vector2.zero;
            bar.sizeDelta = new Vector2(Wide, High);
            barGroup = bar.gameObject.AddComponent<CanvasGroup>();
            var hint = Ui.Text(bar, "Drag the buttons to where your thumbs are", 13, Ui.Muted, TextAnchor.MiddleCenter).Wrap();
            hint.At(.5f, 1, 0, 0, Wide, 36, .5f, 1);
            hint.raycastTarget = true;   // on very small displays the block has to lie on a button: it can be pushed aside by its text
            hint.gameObject.AddComponent<Mover>().Block = bar;
            void Turn(string name, int way, float x, float angle)
            {
                var b = Ui.Button(bar, null, () => { int at = System.Array.FindIndex(pages, p => p.s == stand); Page(pages[(at+way+pages.Length)%pages.Length].s); });
                b.R.At(x, 1, 0, -40, 48, 48);
                b.B.name = name;
                Ui.Glyph(b.R, "arrow", Ui.Cream).At(.5f, .5f, 0, 0, 22, 22, .5f, .5f).R().localRotation = Quaternion.Euler(0, 0, angle);
            }
            Turn("stand_back", -1, 0, 90);
            Turn("stand_next", 1, 1, -90);
            title = Ui.Text(bar, "", 16, Ui.Amber, TextAnchor.MiddleCenter, false, true).At(.5f, 1, 0, -40, Wide-100, 48, .5f, 1);
            var usual = Ui.Button(bar, "Default places", () => { TouchLayout.Reset(stand); Page(stand); }, null, 13, TextAnchor.MiddleCenter);
            usual.R.At(0, 1, 0, -94, 126, 48);
            var ok = Ui.Button(bar, "OK", Close, null, 14, TextAnchor.MiddleCenter);
            ok.R.At(1, 1, 0, -94, 76, 48);
            ok.Mark(true);
            Page(TouchPad.I && TouchPad.I.Stand >= Stand.Foot && TouchPad.I.Stand != Stand.Arcade ? TouchPad.I.Stand : Stand.Foot);
        }

        /// <summary>Buttons on the display right now, for the test bot.</summary>
        public IReadOnlyList<TouchPad.Key> Keys => keys;
        public void Page(Stand s)
        {
            stand = s;
            foreach (var k in keys) Destroy(k.R.gameObject);
            keys.Clear();
            title.text = Loc.T(System.Array.Find(pages, p => p.s == s).name);
            Add(TouchLayout.Stick);
            foreach (var p in TouchLayout.Of(s)) if (TouchLayout.Chosen(p, size)) Add(p);
            Show();
            Settle();
        }
        void Add(TouchSpot p)
        {
            var k = TouchPad.Draw(area, p.Id, p.Icon ?? "form");
            k.Spot = p;
            k.Bg.raycastTarget = true;
            if (p.Id == "use") k.Label.text = Loc.T("[Hand]");
            k.R.gameObject.AddComponent<Handle>().Set(this, k);
            keys.Add(k);
        }
        /// <summary>Puts the controls where they lie on no button, as near to the upper middle as possible.</summary>
        void Settle()
        {
            float best = float.MaxValue;
            Vector2 to = Vector2.zero;
            for (float y = size.y-High-6; y >= 6; y -= 8)
                for (float x = 6; x <= size.x-Wide-6; x += 8)
                {
                    float cost = Mathf.Abs(x+Wide*.5f-size.x*.5f)*.6f+(size.y-High-y);
                    foreach (var k in keys)
                    {
                        bool pill = k.Wide > k.Size;
                        float half = pill ? k.Wide*.5f-24 : 0, r = pill ? 24 : k.Size*.5f;
                        float dx = Mathf.Max(0, Mathf.Max(x-(k.At.x+half), k.At.x-half-(x+Wide))), dy = Mathf.Max(0, Mathf.Max(y-k.At.y, k.At.y-(y+High)));
                        float gap = Mathf.Sqrt(dx*dx+dy*dy)-r-4;
                        if (gap < 0) cost += 10000-gap;
                    }
                    if (cost < best) { best = cost; to = new Vector2(x, y); }
                }
            bar.anchoredPosition = to;
            bar.SetAsLastSibling();
            barGroup.alpha = 1;
            Free = best < 10000;
        }
        /// <summary>The controls cover no button.</summary>
        public bool Free { get; private set; }
        public Stand Now => stand;
        void Show()
        {
            bad.Clear();
            foreach (var (a, b) in TouchLayout.Clashes(stand, size)) { bad.Add(a); bad.Add(b); }
            foreach (var k in keys)
            {
                TouchPad.Put(k, TouchLayout.Where(stand, k.Spot, size), TouchLayout.Big(k.Spot, size), k.Spot.Id == "use" ? 110 : 0);
                k.Ring.color = bad.Contains(k.Spot) ? Ui.Coral : Ui.Line;
            }
        }

        sealed class Mover : MonoBehaviour, IDragHandler
        {
            public RectTransform Block;
            public void OnDrag(PointerEventData e) => Block.anchoredPosition += e.delta/Device.Density;
        }
        sealed class Handle : MonoBehaviour, IDragHandler, IPointerDownHandler, IPointerUpHandler
        {
            TouchEditor o;
            TouchPad.Key k;
            Vector2 off;
            public void Set(TouchEditor e, TouchPad.Key key) { o = e; k = key; }
            Vector2 At(PointerEventData e) => (e.position-new Vector2(Device.Safe.x, Device.Safe.y))/Device.Density;
            public void OnPointerDown(PointerEventData e) { off = k.At-At(e); transform.SetAsLastSibling(); Device.Tap(); }
            public void OnPointerUp(PointerEventData e) => o.Settle();
            public void OnDrag(PointerEventData e) { o.barGroup.alpha = .25f; TouchLayout.Move(o.stand, k.Spot, At(e)+off, o.size); o.Show(); }
        }
    }
#endif
}
