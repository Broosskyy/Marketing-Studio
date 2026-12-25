using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Nexus
{
#if NEXUS_SIM
    public static class TouchMenu { public static void Fit(RectTransform root, string name) { } public static float Side(float usual) => usual; public static void Map(RawImage sheet, RectTransform frame, List<(Vector2 at, RectTransform row)> pins, ScrollRect list) { } }
#else
    /// <summary>
    /// Makes the menus fit for fingers after they were built for a monitor, so that there is one set of menus and not a second one for phones:
    /// everything that can be tapped is at least 48 dp high, what stood below moves down, columns that no longer fit can be dragged,
    /// panels end at the edge of the display and nothing lies under a cutout. Runs once per screen change, only on handhelds.
    /// </summary>
    public static class TouchMenu
    {
        enum Kind { Top, Bottom, Middle, Stretch }
        sealed class Item { public RectTransform R; public float T, Old, New, L, Right, From; public Kind K; public bool Tap, Box, Text; public int Group; }

        static float min, gap;
        static string screen;
        static int count;
        /// <summary>The marks of the map are too small for a finger. A tap shows the nearest place in the list, from there one travels.</summary>
        public static void Map(RawImage sheet, RectTransform frame, List<(Vector2 at, RectTransform row)> pins, ScrollRect list)
        {
            sheet.gameObject.AddComponent<MapTap>().Act = e => Nearest(frame, pins, list, e);
        }
        sealed class MapTap : MonoBehaviour, IPointerClickHandler
        {
            public System.Action<PointerEventData> Act;
            public void OnPointerClick(PointerEventData e) => Act(e);
        }
        static GameObject found;
        static void Nearest(RectTransform frame, List<(Vector2 at, RectTransform row)> pins, ScrollRect list, PointerEventData e)
        {
            if (pins.Count == 0 || !RectTransformUtility.ScreenPointToLocalPointInRectangle(frame, e.position, e.pressEventCamera, out var p)) return;
            p -= frame.rect.center;
            var (at, row) = pins[0];
            foreach (var x in pins) if ((x.at-p).sqrMagnitude < (at-p).sqrMagnitude) (at, row) = x;
            float high = list.content.rect.height, seen = list.viewport.rect.height;
            float y = -list.content.InverseTransformPoint(row.TransformPoint(row.rect.center)).y;
            list.StopMovement();
            list.content.anchoredPosition = new Vector2(list.content.anchoredPosition.x, Mathf.Clamp(y-seen*.5f, 0, Mathf.Max(0, high-seen)));
            // A finger has no selection like a pad has: the place gets a frame of its own.
            if (found) UnityEngine.Object.Destroy(found);
            var mark = Ui.Frame(row, Ui.Amber).Fill();
            mark.name = "found";
            found = mark.gameObject;
            Sfx.Ui("ui_open", .4f);
        }
        /// <summary>How far each column was dragged. A menu is rebuilt after every tap and must not jump back.</summary>
        static readonly Dictionary<string, float> dragged = new Dictionary<string, float>();
        /// <summary>Units of the canvas for 48 dp. The test bot measures with it.</summary>
        public static float Smallest => min;

        public static void Fit(RectTransform root, string name)
        {
            if (!Device.Handheld || !root) return;
            var c = root.GetComponentInParent<Canvas>();
            if (!c) return;
            c = c.rootCanvas;
            float u = Device.Density/c.scaleFactor;
            min = Handheld.Finger*u;
            gap = 4*u;
            if (screen != name) { screen = name; dragged.Clear(); }
            count = 0;
            if (EventSystem.current) EventSystem.current.pixelDragThreshold = Mathf.Max(10, Mathf.RoundToInt(9*Device.Density));
            if (Device.Small) foreach (var t in root.GetComponentsInChildren<Text>(true)) if (t.fontSize < 24) t.fontSize = 24;
            Rows(root);
            var s = Device.Safe;
            var edge = new Vector4(s.xMin/c.scaleFactor+8*u, (Screen.height-s.yMax)/c.scaleFactor+8*u, (Screen.width-s.xMax)/c.scaleFactor+8*u, s.yMin/c.scaleFactor+8*u);
            Sides(root, edge);
            Grow(root, true);
            Clamp(root, edge, true);
            Aside(root);
        }

        static float left = .3f;
        static readonly Vector3[] a = new Vector3[4], b = new Vector3[4];
        /// <summary>The grown button in the upper corner pushes the number beside it away. Also notes where the free part for the figure ends.</summary>
        static void Aside(RectTransform root)
        {
            var taps = root.GetComponentsInChildren<Selectable>();
            left = 1;
            foreach (var s in taps) { ((RectTransform)s.transform).GetWorldCorners(a); left = Mathf.Min(left, a[0].x/Screen.width); }
            foreach (Transform t in root)
            {
                if (!t.GetComponent<Text>() || !(t is RectTransform r) || r.anchorMin.x < .9f) continue;
                r.GetWorldCorners(a);
                float right = a[2].x, low = a[0].y, high = a[2].y;
                foreach (RectTransform x in r) { x.GetWorldCorners(b); right = Mathf.Max(right, b[2].x); }
                foreach (var s in taps)
                {
                    ((RectTransform)s.transform).GetWorldCorners(b);
                    if (b[0].y > high || b[2].y < low || b[0].x < a[0].x || b[0].x-gap*r.lossyScale.x >= right) continue;
                    r.anchoredPosition -= new Vector2((right-b[0].x)/r.lossyScale.x+gap, 0);
                    break;
                }
            }
        }
        /// <summary>How far the camera looks past the figure that stands beside a menu. On a wide low display the menu begins further left than on a monitor.</summary>
        public static float Side(float usual)
        {
            if (!Device.Small || !Cam.View) return usual;
            return Mathf.Max(usual, Cam.OrbitDist*Mathf.Tan(Cam.View.fieldOfView*.5f*Mathf.Deg2Rad)*Cam.View.aspect*(1-Mathf.Clamp(left, .2f, .5f)));
        }

        // ---- lists: the layout group does the moving, only heights are needed
        static void Rows(RectTransform root)
        {
            foreach (var e in root.GetComponentsInChildren<LayoutElement>(true))
            {
                if (e.GetComponent<Selectable>()) { e.minHeight = e.preferredHeight = Mathf.Max(e.preferredHeight, min); continue; }
                bool any = false;
                foreach (Transform t in e.transform)
                {
                    var tap = t.GetComponent<Selectable>();
                    if (!tap) continue;
                    any = true;
                    var r = (RectTransform)t;
                    if (r.anchorMin.y == r.anchorMax.y && r.sizeDelta.y < min) r.sizeDelta = new Vector2(r.sizeDelta.x, min);
                    if (tap is UnityEngine.UI.Slider s && s.handleRect) s.handleRect.sizeDelta = new Vector2(min*.45f, 0);
                }
                if (any) e.minHeight = e.preferredHeight = Mathf.Max(e.preferredHeight, min+gap);
            }
        }

        // ---- reading a child
        static bool Is(RectTransform r, out Item i)
        {
            i = null;
            if (!r || !r.gameObject.activeSelf) return false;
            var p = (RectTransform)r.parent;
            float h = p.rect.height, w = p.rect.width;
            bool tap = r.GetComponent<Selectable>(), text = r.GetComponent<Text>(), list = r.GetComponent<ScrollRect>();
            var k = r.anchorMin.y != r.anchorMax.y ? Kind.Stretch : r.anchorMin.y > .9f ? Kind.Top : r.anchorMin.y < .1f ? Kind.Bottom : Kind.Middle;
            bool box = !tap && !text && !list && r.childCount > 0;
            // Shades and frames behind the content stay where they are.
            if (!tap && !text && !list && !box && k != Kind.Top && k != Kind.Bottom) return false;
            i = new Item
            {
                R = r, K = k, Tap = tap, Box = box, Text = text && !tap,
                T = h-(r.anchorMax.y*h+r.offsetMax.y), Old = r.rect.height, New = r.rect.height,
                L = r.anchorMin.x*w+r.offsetMin.x, Right = r.anchorMax.x*w+r.offsetMax.x,
            };
            if (k == Kind.Bottom) i.T = r.offsetMin.y;   // for these the distance from the lower edge
            return true;
        }
        static List<Item> Children(RectTransform p)
        {
            var l = new List<Item>();
            foreach (Transform t in p) if (Is(t as RectTransform, out var i)) l.Add(i);
            return l;
        }
        static void SetTop(RectTransform r, float t, float h)
        {
            r.anchorMin = new Vector2(r.anchorMin.x, 1);
            r.anchorMax = new Vector2(r.anchorMax.x, 1);
            r.offsetMax = new Vector2(r.offsetMax.x, -t);
            r.offsetMin = new Vector2(r.offsetMin.x, -t-h);
        }
        static void SetBottom(RectTransform r, float b, float h)
        {
            r.offsetMin = new Vector2(r.offsetMin.x, b);
            r.offsetMax = new Vector2(r.offsetMax.x, b+h);
        }
        /// <summary>Things that share a part of the width influence each other, others do not.</summary>
        static void Groups(List<Item> l)
        {
            for (int i = 0; i < l.Count; i++) l[i].Group = i;
            for (int i = 0; i < l.Count; i++)
                for (int j = 0; j < i; j++)
                {
                    if (l[i].Group == l[j].Group || l[i].L >= l[j].Right-1 || l[j].L >= l[i].Right-1) continue;
                    int from = l[i].Group, to = l[j].Group;
                    foreach (var x in l) if (x.Group == from) x.Group = to;
                }
        }
        static bool List(RectTransform r) { foreach (Transform t in r) if (t.GetComponent<ScrollRect>()) return true; return false; }
        static bool Picture(RectTransform r) { foreach (Transform t in r) if (t.GetComponent<RawImage>()) return true; return false; }
        static bool Cover(RectTransform r) => r.anchorMin == Vector2.zero && r.anchorMax == Vector2.one && r.offsetMin == Vector2.zero && r.offsetMax == Vector2.zero;

        // ---- left and right edge
        static void Sides(RectTransform p, Vector4 edge)
        {
            foreach (Transform t in p)
            {
                if (!Is(t as RectTransform, out var i)) continue;
                var r = i.R;
                if (Cover(r)) { if (i.Box) Sides(r, edge); continue; }
                float w = p.rect.width;
                if (r.anchorMin.x == r.anchorMax.x)
                {
                    float by = i.L < edge.x && r.anchorMin.x < .4f ? edge.x-i.L : i.Right > w-edge.z && r.anchorMin.x > .6f ? w-edge.z-i.Right : 0;
                    if (by != 0) r.anchoredPosition += new Vector2(by, 0);
                    continue;
                }
                if (i.L < edge.x) r.offsetMin = new Vector2(r.offsetMin.x+edge.x-i.L, r.offsetMin.y);
                if (i.Right > w-edge.z) r.offsetMax = new Vector2(r.offsetMax.x-(i.Right-w+edge.z), r.offsetMax.y);
            }
        }

        // ---- first pass, from the inside out: sizes and new places
        static void Grow(RectTransform p, bool whole)
        {
            if (Picture(p) || p.GetComponent<LayoutGroup>()) return;
            // The menus are drawn for a height of 1080. What hangs on the middle line hangs on the upper edge here.
            if (whole)
                foreach (var i in Children(p))
                    if (i.K == Kind.Middle && i.R.pivot.y != .5f) SetTop(i.R, Mathf.Max(p.rect.height, 1080)*.5f-i.R.offsetMax.y, i.Old);
            Wrap(p);
            var l = Children(p);
            foreach (var i in l)
            {
                if (i.Tap)
                {
                    i.New = Mathf.Max(i.Old, min);
                    if (i.R.anchorMin.x == i.R.anchorMax.x && i.R.sizeDelta.x < min) i.R.sizeDelta = new Vector2(min, i.R.sizeDelta.y);
                    foreach (Transform g in i.R) if (g.GetComponent<Image>() is Image m && i.New > i.Old && m.raycastTarget && !m.GetComponent<Selectable>()) m.raycastTarget = false;
                }
                else if (i.Box)
                {
                    Grow(i.R, whole && Cover(i.R));
                    if (i.K != Kind.Stretch && !Picture(i.R)) i.New = Mathf.Max(i.Old, Need(i.R));
                }
            }
            Groups(l);
            Pairs(l);
            Flow(l, Kind.Top);
            Flow(l, Kind.Bottom);
        }

        /// <summary>A column of buttons that stands beside panels gets a box of its own, so that it can be dragged alone.</summary>
        static void Wrap(RectTransform p)
        {
            var l = Children(p);
            Groups(l);
            var done = new HashSet<int>();
            foreach (var i in l)
            {
                if (!done.Add(i.Group)) continue;
                var g = l.FindAll(x => x.Group == i.Group);
                if (g.Count == l.Count || g.Count < 3 || g.Exists(x => x.K != Kind.Top || x.Box || x.R.GetComponent<ScrollRect>()) || g.FindAll(x => x.Tap).Count < 3) continue;
                float a = float.MaxValue, b = 0, x0 = float.MaxValue, x1 = 0;
                foreach (var x in g) { a = Mathf.Min(a, x.T); b = Mathf.Max(b, x.T+x.Old); x0 = Mathf.Min(x0, x.L); x1 = Mathf.Max(x1, x.Right); }
                var box = Ui.Box(p, "column").At(0, 1, x0, -a, x1-x0, b-a);
                box.SetSiblingIndex(g[0].R.GetSiblingIndex());
                foreach (var x in g)
                {
                    float wide = x.Right-x.L;
                    x.R.SetParent(box, false);
                    x.R.At(0, 1, x.L-x0, -(x.T-a), wide, x.Old, 0, 1);
                }
            }
        }

        /// <summary>Three or more buttons at the foot of a panel stand side by side. Otherwise they would cover what they belong to.</summary>
        static void Pairs(List<Item> l)
        {
            var foot = l.FindAll(i => i.K == Kind.Bottom && i.Tap);
            if (foot.Count < 3 || foot.Exists(i => Mathf.Abs(i.L-foot[0].L) > 2 || Mathf.Abs(i.Right-foot[0].Right) > 2) || foot[0].Right-foot[0].L < min*3) return;
            foot.Sort((a, b) => b.T.CompareTo(a.T));
            float low = foot[foot.Count-1].T, x0 = foot[0].L, wide = foot[0].Right-x0, half = (wide-gap*2)*.5f;
            int rows = (foot.Count+1)/2;
            for (int n = 0; n < foot.Count; n++)
            {
                var i = foot[n];
                bool last = n == foot.Count-1 && n%2 == 0;
                i.R.At(0, 0, x0+(n%2)*(half+gap*2), low+(rows-1-n/2)*(min+gap*2), last ? wide : half, min, 0, 0);
                i.T = i.R.offsetMin.y;
                i.Old = i.New = min;
            }
        }

        /// <summary>
        /// Moves apart what has grown. Columns that only share a headline are moved each for itself: beside a long text
        /// the buttons of the next column would otherwise count as one row and lie on top of each other.
        /// </summary>
        static void Flow(List<Item> all, Kind k)
        {
            var done = new HashSet<int>();
            foreach (var first in all)
            {
                if (!done.Add(first.Group)) continue;
                var l = all.FindAll(i => i.Group == first.Group && (i.K == k || i.K == Kind.Stretch));
                foreach (var i in l) i.From = i.K == Kind.Stretch && k == Kind.Bottom ? i.R.offsetMin.y : i.T;
                l.Sort((a, b) => a.From.CompareTo(b.From));
                var columns = Columns(l, out var loose);
                foreach (var c in columns) Down(c, k);
                Follow(l, loose, k);
            }
        }
        static bool Over(Item a, Item b) => a.L < b.Right-1 && b.L < a.Right-1;
        static List<List<Item>> Columns(List<Item> l, out List<Item> loose)
        {
            var c = new List<List<Item>>();
            foreach (var i in l.FindAll(x => !x.Text))
            {
                var hit = c.FindAll(x => x.Exists(y => Over(i, y)));
                var one = new List<Item> { i };
                foreach (var x in hit) { one.AddRange(x); c.Remove(x); }
                c.Add(one);
            }
            loose = new List<Item>();
            foreach (var i in l.FindAll(x => x.Text))
            {
                var hit = c.FindAll(x => x.Exists(y => !y.Text && Over(i, y)));
                if (hit.Count == 1) hit[0].Add(i); else loose.Add(i);
            }
            foreach (var x in c) x.Sort((a, b) => a.From.CompareTo(b.From));
            return c;
        }
        static void Down(List<Item> l, Kind k)
        {
            float shift = 0, end = float.MinValue, grown = float.MinValue;
            foreach (var i in l)
            {
                float at = i.From;
                if (at > end-2) { if (end > float.MinValue) shift = Mathf.Max(shift, grown-end); }   // a new row begins below everything so far
                if (i.K == Kind.Stretch)
                {
                    if (k == Kind.Bottom) i.R.offsetMin += new Vector2(0, shift); else i.R.offsetMax -= new Vector2(0, shift);
                    end = Mathf.Max(end, at+min);
                    grown = Mathf.Max(grown, at+shift+min);
                    continue;
                }
                Put(i, k, at+shift);
                end = Mathf.Max(end, at+i.Old);
                grown = Mathf.Max(grown, at+shift+i.New);
            }
        }
        static void Put(Item i, Kind k, float at)
        {
            i.T = at;
            if (k == Kind.Top) SetTop(i.R, at, i.New); else SetBottom(i.R, at, i.New);
        }
        /// <summary>Texts over several columns stay below what they were below, texts beside a column stay in their row.</summary>
        static void Follow(List<Item> l, List<Item> loose, Kind k)
        {
            foreach (var i in loose)
            {
                if (i.K == Kind.Stretch) continue;
                float shift = 0;
                foreach (var j in l)
                {
                    if (j.Text || j.K == Kind.Stretch) continue;
                    if (Over(i, j)) { if (j.From+j.Old <= i.From+2) shift = Mathf.Max(shift, j.T+j.New-j.From-j.Old); }
                    else if (j.From < i.From+i.Old-2 && i.From < j.From+j.Old-2) shift = Mathf.Max(shift, j.T-j.From);
                }
                Put(i, k, i.From+shift);
            }
        }

        /// <summary>Height a box wants for what is in it.</summary>
        static float Need(RectTransform p)
        {
            float top = 0, foot = 0, both = 0;
            foreach (var i in Children(p))
                switch (i.K)
                {
                    case Kind.Top: top = Mathf.Max(top, i.T+i.R.rect.height); break;
                    case Kind.Bottom: foot = Mathf.Max(foot, i.T+i.R.rect.height); break;
                    case Kind.Stretch: both = Mathf.Max(both, i.T+i.R.offsetMin.y+(i.Box && !Cover(i.R) ? Need(i.R) : i.R.GetComponent<ScrollRect>() ? min*2 : 0)); break;
                }
            return Mathf.Max(both, foot > 0 && top > 0 ? top+foot+gap : top+foot);
        }

        // ---- second pass, from the outside in: what is too high ends at the edge and can be dragged
        static void Clamp(RectTransform p, Vector4 edge, bool whole)
        {
            var l = Children(p);
            Groups(l);
            Beside(p, l);
            float h = p.rect.height;
            if (whole) Lift(l, h, edge);
            bool over = false;
            foreach (var i in l)
            {
                if (i.K == Kind.Stretch)
                {
                    if (!i.Box) continue;
                    if (whole && Cover(i.R)) { Clamp(i.R, edge, true); continue; }
                    Inside(i.R, i.R.rect.height);
                    continue;
                }
                float room = h-(whole ? edge.w : 0);
                foreach (var f in l) if (f != i && f.K == Kind.Bottom && f.Group == i.Group && i.K == Kind.Top) room = Mathf.Min(room, h-f.T-f.R.rect.height-gap);
                if (i.K == Kind.Middle)
                {
                    float all = h-(whole ? edge.y+edge.w : 0);
                    if (i.R.rect.height <= all) { if (i.Box) Inside(i.R, i.R.rect.height); continue; }
                    if (Picture(i.R)) { i.R.localScale = Vector3.one*(all/i.R.rect.height); i.R.anchoredPosition = new Vector2(i.R.anchoredPosition.x, 0); continue; }
                    i.R.sizeDelta = new Vector2(i.R.sizeDelta.x, all);
                    i.R.anchoredPosition = new Vector2(i.R.anchoredPosition.x, 0);
                    if (i.Box) Inside(i.R, all);
                    continue;
                }
                if (i.K == Kind.Bottom) { if (i.Box) Inside(i.R, i.R.rect.height); continue; }
                float free = room-i.T;
                if (i.R.rect.height <= free+1) { if (i.Box) Inside(i.R, i.R.rect.height); continue; }
                if (!i.Box || free < min*1.5f) { over = true; continue; }
                if (Picture(i.R)) { i.R.localScale = Vector3.one*(free/i.R.rect.height); continue; }
                SetTop(i.R, i.T, free);
                Inside(i.R, free);
            }
            if (over && !whole && !p.GetComponent<ScrollRect>()) Scroll(p);
        }
        static void Inside(RectTransform r, float h)
        {
            if (Picture(r) || r.GetComponent<LayoutGroup>()) return;
            bool deeper = List(r);
            foreach (var i in Children(r)) deeper |= i.K == Kind.Stretch && i.Box;
            if (!deeper && Need(r) > h+1) Scroll(r); else Clamp(r, Vector4.zero, false);
        }

        /// <summary>Uses the empty space above the first line before anything has to be dragged.</summary>
        static void Lift(List<Item> l, float h, Vector4 edge)
        {
            var done = new HashSet<int>();
            foreach (var f in l)
            {
                if (!done.Add(f.Group)) continue;
                float a = float.MaxValue, b = 0;
                foreach (var i in l) if (i.Group == f.Group && i.K == Kind.Top) { a = Mathf.Min(a, i.T); b = Mathf.Max(b, i.T+i.R.rect.height); }
                float by = Mathf.Min(b-(h-edge.w), a-edge.y);
                if (by <= 0 || a == float.MaxValue) continue;
                foreach (var i in l) if (i.Group == f.Group && i.K == Kind.Top) { i.T -= by; SetTop(i.R, i.T, i.R.rect.height); }
            }
        }

        /// <summary>A list that reaches under the panel on the right loses width, a grid loses columns.</summary>
        static void Beside(RectTransform p, List<Item> l)
        {
            float w = p.rect.width;
            foreach (var a in l)
            {
                if (a.K == Kind.Middle || !a.Box || !List(a.R) || a.R.anchorMin.x > .5f || a.R.anchorMin.x != a.R.anchorMax.x) continue;
                float to = w;
                foreach (var b in l) if (b != a && b.Box && b.R.anchorMin.x > .9f && b.R.anchorMin.x == b.R.anchorMax.x && b.K == a.K && b.L > a.L) to = Mathf.Min(to, b.L-gap*2);
                float wide = to-a.L;
                if (wide >= a.Right-a.L || wide < min*2) continue;
                var g = a.R.GetComponentInChildren<GridLayoutGroup>();
                if (g)
                {
                    int n = Mathf.Max(1, Mathf.FloorToInt((wide+g.spacing.x)/(g.cellSize.x+g.spacing.x)));
                    g.constraintCount = Mathf.Min(g.constraintCount, n);
                }
                a.R.sizeDelta = new Vector2(wide, a.R.sizeDelta.y);
                a.Right = a.L+wide;
            }
        }

        // ---- dragging
        static void Scroll(RectTransform p)
        {
            var l = Children(p);
            float foot = 0, top = 0;
            foreach (var i in l)
            {
                if (i.K == Kind.Bottom) foot = Mathf.Max(foot, i.T+i.R.rect.height);
                if (i.K == Kind.Top) top = Mathf.Max(top, i.T+i.R.rect.height);
            }
            bool along = foot > p.rect.height*.55f;   // too much at the foot to keep it in view
            int at = 0;
            foreach (Transform t in p) if (!Is(t as RectTransform, out _)) at = Mathf.Max(at, t.GetSiblingIndex()+1);
            var view = Ui.Flat(p, new Color(0, 0, 0, .001f), true).Fill(0, 0, 0, along || foot == 0 ? 0 : foot+gap);
            view.name = "drag";
            view.transform.SetSiblingIndex(at);
            view.gameObject.AddComponent<RectMask2D>();
            var s = view.gameObject.AddComponent<ScrollRect>();
            var c = Ui.Box(view.transform, "content");
            c.anchorMin = new Vector2(0, 1);
            c.anchorMax = c.pivot = Vector2.one;
            c.pivot = new Vector2(.5f, 1);
            float high = top+gap+(along ? foot : 0);
            c.offsetMin = new Vector2(0, -high);
            c.offsetMax = Vector2.zero;
            foreach (var i in l)
            {
                if (i.K == Kind.Bottom && !along || i.K == Kind.Stretch && !i.Box) continue;
                float t = i.K == Kind.Bottom ? high-i.T-i.R.rect.height : i.T, h = i.R.rect.height;
                float w = p.rect.width, wide = i.Right-i.L;
                i.R.SetParent(c, false);
                if (i.R.anchorMin.x == i.R.anchorMax.x) i.R.sizeDelta = new Vector2(wide, i.R.sizeDelta.y);
                SetTop(i.R, t, h);
            }
            s.content = c;
            s.viewport = view.R();
            s.horizontal = false;
            s.scrollSensitivity = 40;
            s.movementType = ScrollRect.MovementType.Clamped;
            // A thin bar tells that there is more.
            var bar = Ui.Flat(view.transform, new Color(1, .92f, .78f, .35f)).At(1, 1, -1, 0, 5, 40);
            float seen = view.R().rect.height;
            string key = screen+count++;
            if (dragged.TryGetValue(key, out float y)) c.anchoredPosition = new Vector2(0, Mathf.Clamp(y, 0, Mathf.Max(0, high-seen)));
            void Show()
            {
                if (!bar) return;
                float k = Mathf.Clamp(seen/high, .1f, 1), pos = c.anchoredPosition.y;
                dragged[key] = pos;
                bar.R().sizeDelta = new Vector2(5, seen*k);
                bar.R().anchoredPosition = new Vector2(-1, -Mathf.Clamp01(pos/Mathf.Max(1, high-seen))*seen*(1-k));
            }
            s.onValueChanged.AddListener(_ => Show());
            Show();
        }

        /// <summary>Everything on a canvas that a finger can hit, for the check of the test bot: smaller than 48 dp in either direction, partly outside, or partly under another one.</summary>
        public static List<string> Flaws(Transform root)
        {
            var bad = new List<string>();
            var corners = new Vector3[4];
            float need = Handheld.Finger*Device.Density-1;
            var safe = Device.Safe;
            var seen = new List<(string id, Rect at, Transform t)>();
            foreach (var s in root.GetComponentsInChildren<Selectable>())
            {
                if (!s.IsInteractable()) continue;
                var r = (RectTransform)s.transform;
                r.GetWorldCorners(corners);
                float w = corners[2].x-corners[0].x, h = corners[2].y-corners[0].y;
                bool scrolled = s.GetComponentInParent<ScrollRect>();
                string id = s.name+" "+(s.GetComponentInChildren<Text>() ? s.GetComponentInChildren<Text>().text : "");
                if (w < need || h < need) bad.Add($"{id}: {w/Device.Density:0} x {h/Device.Density:0} dp");
                if (!scrolled && (corners[0].x < safe.xMin-1 || corners[2].x > safe.xMax+1 || corners[0].y < safe.yMin-1 || corners[2].y > safe.yMax+1)) bad.Add($"{id}: outside of the screen");
                var at = Rect.MinMaxRect(corners[0].x, corners[0].y, corners[2].x, corners[2].y);
                if (scrolled && s.GetComponentInParent<ScrollRect>().viewport is RectTransform v)
                {
                    v.GetWorldCorners(corners);
                    at = Rect.MinMaxRect(Mathf.Max(at.xMin, corners[0].x), Mathf.Max(at.yMin, corners[0].y), Mathf.Min(at.xMax, corners[2].x), Mathf.Min(at.yMax, corners[2].y));
                }
                if (at.width > 0 && at.height > 0) seen.Add((id, at, s.transform));
            }
            float much = 6*Device.Density;
            for (int i = 0; i < seen.Count; i++)
                for (int j = 0; j < i; j++)
                {
                    var (a, b) = (seen[i], seen[j]);
                    if (a.t.IsChildOf(b.t) || b.t.IsChildOf(a.t)) continue;
                    float x = Mathf.Min(a.at.xMax, b.at.xMax)-Mathf.Max(a.at.xMin, b.at.xMin), y = Mathf.Min(a.at.yMax, b.at.yMax)-Mathf.Max(a.at.yMin, b.at.yMin);
                    if (x > much && y > much) bad.Add($"{a.id} lies over {b.id} ({x/Device.Density:0} x {y/Device.Density:0} dp)");
                }
            return bad;
        }
    }
#endif

    public sealed partial class Screens
    {
        /// <summary>Two fingers on a model or on the hero: nearer and further away, as the wheel does.</summary>
        sealed class Pinch : MonoBehaviour
        {
            float last;
            void Update()
            {
                var t = UnityEngine.InputSystem.Touchscreen.current;
                int n = 0;
                Vector2 a = default, b = default;
                if (t != null) for (int i = 0; i < t.touches.Count; i++) if (t.touches[i].press.isPressed) { if (n == 0) a = t.touches[i].position.ReadValue(); else b = t.touches[i].position.ReadValue(); n++; }
                if (n != 2) { last = 0; return; }
                float d = (a-b).magnitude/Device.Density;
                if (last > 0) { if (Showroom.Inside) Showroom.I.Zoom((d-last)*.006f); else Cam.OrbitDist = Mathf.Clamp(Cam.OrbitDist-(d-last)*.02f, 2.2f, 8); }
                last = d;
            }
        }

        /// <summary>Page "Touch" of the settings. The rows are drawn by the helpers of the settings screen.</summary>
        void TouchPage(Action<string, float, float, Func<float>, Action<float>, Func<float, string>> slide, Action<string, Func<bool>, Action<bool>> tick, Transform list)
        {
            string Pc(float v) => Mathf.RoundToInt(v*100)+"%";
            void Set(Action a) { a(); TouchLayout.Save(); if (TouchPad.I) TouchPad.I.Rebuild(); }
            Ui.Button(list, "Move the buttons", () => TouchEditor.Open(this), "hand", 26).Bg.Row(60);
            slide("Look speed", .2f, 3, () => TouchLayout.Look, v => Set(() => TouchLayout.Look = v), v => Loc.N(v, "0.0"));
            slide("Look speed while aiming", .2f, 1.5f, () => TouchLayout.AimLook, v => Set(() => TouchLayout.AimLook = v), v => Loc.N(v, "0.0"));
            slide("Size of the buttons", .8f, 1.2f, () => TouchLayout.Size, v => Set(() => TouchLayout.Size = v), Pc);
            slide("Visibility of the buttons", .3f, 1, () => TouchLayout.Opacity, v => Set(() => TouchLayout.Opacity = v), Pc);
            tick("Left-handed", () => TouchLayout.LeftHanded, v => Set(() => TouchLayout.LeftHanded = v));
            tick("Four power buttons side by side", () => TouchLayout.Spread, v => Set(() => TouchLayout.Spread = v));
            tick("Stick stays in one place", () => TouchLayout.Fixed, v => Set(() => TouchLayout.Fixed = v));
            tick("Aim only while the button is held", () => TouchLayout.HoldAim, v => Set(() => TouchLayout.HoldAim = v));
            tick("Double tap locks on to an opponent", () => TouchLayout.DoubleTapLock, v => Set(() => TouchLayout.DoubleTapLock = v));
            tick("Gas and brake as buttons", () => TouchLayout.Pedals, v => Set(() => TouchLayout.Pedals = v));
            tick("Vibration", () => Settings.Vibration, v => Settings.Vibration = v);
        }
    }
}
