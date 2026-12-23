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
        Vector2 size;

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
            Ui.Flat(transform, new Color(.05f, .075f, .1f, .97f), true).Fill();
            var safe = Device.Safe;
            float d = Device.Density;
            size = new Vector2(safe.width, safe.height)/d;
            area = Ui.Box(transform, "area");
            area.anchorMin = area.anchorMax = area.pivot = Vector2.zero;
            area.anchoredPosition = new Vector2(safe.x, safe.y)/d;
            area.sizeDelta = size;
            Ui.Frame(area, Ui.Line).Fill();
            bar = Ui.Box(area, "bar").At(.5f, 1, 0, -64, Mathf.Min(size.x-20, 620), 104, .5f, 1);
            float w = (bar.sizeDelta.x-18)/4;
            for (int i = 0; i < pages.Length; i++)
            {
                var p = pages[i];
                var b = Ui.Button(bar, p.name, () => Page(p.s), null, 14, TextAnchor.MiddleCenter);
                b.R.At(0, 1, i%4*(w+6), -(i/4)*54, w, 48);
                b.B.name = "stand_"+p.s;
            }
            var foot = Ui.Box(area, "foot").At(.5f, .5f, 0, -20, 330, 100, .5f, .5f);
            Ui.Text(foot, "Drag the buttons to where your thumbs are", 14, Ui.Muted, TextAnchor.MiddleCenter).At(.5f, 1, 0, 0, 320, 30, .5f, 1);
            Ui.Button(foot, "Default places", () => { TouchLayout.Reset(stand); Page(stand); }, null, 14, TextAnchor.MiddleCenter).R.At(0, 0, 0, 6, 160, 48);
            var ok = Ui.Button(foot, "Done", Close, null, 14, TextAnchor.MiddleCenter);
            ok.R.At(1, 0, 0, 6, 160, 48);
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
            foreach (var b in bar.GetComponentsInChildren<Button>()) b.GetComponentInChildren<Text>().color = b.name == "stand_"+s ? Ui.Amber : Ui.Cream;
            foreach (var p in TouchLayout.Of(s))
            {
                if (!TouchLayout.Chosen(p, size)) continue;
                var k = TouchPad.Draw(area, p.Id, p.Icon);
                k.Spot = p;
                k.Bg.raycastTarget = true;
                if (p.Id == "use") k.Label.text = Loc.T("[Hand]");
                k.R.gameObject.AddComponent<Handle>().Set(this, k);
                keys.Add(k);
            }
            Show();
        }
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

        sealed class Handle : MonoBehaviour, IDragHandler, IPointerDownHandler
        {
            TouchEditor o;
            TouchPad.Key k;
            Vector2 off;
            public void Set(TouchEditor e, TouchPad.Key key) { o = e; k = key; }
            Vector2 At(PointerEventData e) => (e.position-new Vector2(Device.Safe.x, Device.Safe.y))/Device.Density;
            public void OnPointerDown(PointerEventData e) { off = k.At-At(e); transform.SetAsLastSibling(); Device.Tap(); }
            public void OnDrag(PointerEventData e) { TouchLayout.Move(o.stand, k.Spot, At(e)+off, o.size); o.Show(); }
        }
    }
#endif
}
