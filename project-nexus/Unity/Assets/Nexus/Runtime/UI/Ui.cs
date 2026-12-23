using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.Events;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>Small toolkit on top of uGUI: fonts, icons, rounded panels, buttons, sliders, lists. All screens are built with it.</summary>
    public static class Ui
    {
        public static readonly Color Ink = new Color(.045f, .065f, .09f, .82f), Deep = new Color(.03f, .045f, .065f, .96f), Cream = new Color(.955f, .92f, .86f), Muted = new Color(.70f, .69f, .65f), Line = new Color(1, .92f, .78f, .16f), Clear = new Color(0, 0, 0, 0);
        /// <summary>Signal colours, changed by the colour setting.</summary>
        public static Color Amber = new Color(1, .69f, .29f), Teal = new Color(.36f, .94f, .82f), Coral = new Color(1, .42f, .28f);
        static Font head, headM, body, bodyB; static readonly Dictionary<string, Sprite> icons = new Dictionary<string, Sprite>(), items = new Dictionary<string, Sprite>(); static Sprite round, ring, soft, disc, arc; [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() { icons.Clear(); items.Clear(); round = ring = soft = disc = arc = null; head = null; }
        static Font F(string n) { var f = Resources.Load<Font>("UI/"+n); return f ? f : Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf"); }
        static void Load()
        {
            if (head) return; head = F("Jost-SemiBold"); headM = F("Jost-Medium"); body = F("BarlowCondensed-Medium"); bodyB = F("BarlowCondensed-SemiBold"); var t = Resources.Load<Texture2D>("UI/icons"); var n = Resources.Load<TextAsset>("UI/icons"); if (t && n) { var l = n.text.Split('\n'); float s = t.width/8f; for (int i = 0; i < l.Length; i++) if (l[i].Trim() != "") icons[l[i].Trim()] = Sprite.Create(t, new Rect(i%8*s, t.height-(i/8+1)*s, s, s), Vector2.one*.5f, 100); }
            t = Resources.Load<Texture2D>("UI/items"); n = Resources.Load<TextAsset>("UI/items"); if (t && n) { var l = n.text.Split('\n'); float w = t.width/8f, h = w*.75f; for (int i = 0; i < l.Length; i++) if (l[i].Trim() != "") items[l[i].Trim()] = Sprite.Create(t, new Rect(i%8*w, t.height-(i/8+1)*h, w, h), Vector2.one*.5f, 100); }
            round = Shape(48, 15, (d, r) => Mathf.Clamp01(.5f-d)); ring = Shape(48, 15, (d, r) => Mathf.Clamp01(.5f-d)*Mathf.Clamp01(d+2.2f)); soft = Shape(64, 31, (d, r) => Mathf.Pow(Mathf.Clamp01(-d/30), 1.6f)); disc = Shape(128, 0, null, d => Mathf.Clamp01((62-d))); arc = Shape(128, 0, null, d => Mathf.Clamp01(62-d)*Mathf.Clamp01(d-52));
        }
        static Sprite Shape(int n, int border, Func<float, float, float> box, Func<float, float> radial = null)
        {
            var t = new Texture2D(n, n, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, hideFlags = HideFlags.HideAndDontSave }; var p = new Color32[n*n]; float h = n*.5f, r = border > 0 ? border*.62f : 0; for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { float a; if (radial != null) a = radial(new Vector2(x+.5f-h, y+.5f-h).magnitude); else { float qx = Mathf.Abs(x+.5f-h)-(h-1-r), qy = Mathf.Abs(y+.5f-h)-(h-1-r); float d = new Vector2(Mathf.Max(qx, 0), Mathf.Max(qy, 0)).magnitude+Mathf.Min(Mathf.Max(qx, qy), 0)-r; a = box(d, r); } p[y*n+x] = new Color32(255, 255, 255, (byte)(a*255)); } t.SetPixels32(p); t.Apply(); return Sprite.Create(t, new Rect(0, 0, n, n), Vector2.one*.5f, 100, 0, SpriteMeshType.FullRect, Vector4.one*border);
        }
        public static Sprite Icon(string n) { Load(); return n != null && icons.TryGetValue(n, out var s) ? s : icons.TryGetValue("goal", out s) ? s : disc; } public static Sprite Disc { get { Load(); return disc; } } public static Sprite Arc { get { Load(); return arc; } } public static Sprite Soft { get { Load(); return soft; } } public static Sprite Ring { get { Load(); return ring; } }
        /// <summary>The rendered picture of an item where there is one, otherwise the icon of its slot. w is the width of a picture.</summary>
        public static Image Item(Transform p, ItemDef d, Color c, float ax, float ay, float x, float y, float w) { Load(); if (items.TryGetValue(d.Id, out var s)) return Img(p, s, Color.white).At(ax, ay, x, y, w, w*.75f, .5f, .5f); return Glyph(p, SlotIcon(d), c).At(ax, ay, x, y, w*.54f, w*.54f, .5f, .5f); } public static bool Pictured(ItemDef d) { Load(); return items.ContainsKey(d.Id); }
        public static string SlotIcon(ItemDef d) { switch (d.Slot) { case Slot.Weapon: return "gun"; case Slot.Melee: return "sword"; case Slot.Armor: return "armor"; case Slot.Core: return "core"; case Slot.Paint: return "paint"; case Slot.Shiny: return "shiny"; case Slot.Aura: return "aura"; case Slot.Trail: return "trail"; case Slot.Impact: return "impact"; case Slot.Pet: return "pet"; case Slot.CarPaint: return "car"; case Slot.Material: return "material"; case Slot.Consumable: return "heal"; default: return "trophy"; } }

        public static Canvas Canvas(Transform root, string name, int order)
        {
            var go = new GameObject(name); go.transform.SetParent(root, false); var c = go.AddComponent<Canvas>(); c.renderMode = RenderMode.ScreenSpaceOverlay; c.sortingOrder = order; var s = go.AddComponent<CanvasScaler>(); s.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize; Access.Fit(s); s.matchWidthOrHeight = .6f; go.AddComponent<GraphicRaycaster>(); return c;
        }
        public static void Events(Transform root) { if (EventSystem.current) return; var e = new GameObject("EventSystem"); e.transform.SetParent(root, false); e.AddComponent<EventSystem>(); var m = e.AddComponent<UnityEngine.InputSystem.UI.InputSystemUIInputModule>(); m.AssignDefaultActions(); }

        // ---- layout: anchors in 0..1, offsets in reference pixels
        public static RectTransform Box(Transform p, string n = "box") { var r = new GameObject(n, typeof(RectTransform)).GetComponent<RectTransform>(); r.SetParent(p, false); return r; }
        public static T At<T>(this T c, float ax, float ay, float x, float y, float w, float h, float px = -1, float py = -1) where T : Component { var r = (RectTransform)c.transform; r.anchorMin = r.anchorMax = new Vector2(ax, ay); r.pivot = new Vector2(px < 0 ? ax : px, py < 0 ? ay : py); r.anchoredPosition = new Vector2(x, y); r.sizeDelta = new Vector2(w, h); return c; }
        public static T Fill<T>(this T c, float l = 0, float t = 0, float r = 0, float b = 0) where T : Component { var x = (RectTransform)c.transform; x.anchorMin = Vector2.zero; x.anchorMax = Vector2.one; x.offsetMin = new Vector2(l, b); x.offsetMax = new Vector2(-r, -t); return c; }
        public static T Span<T>(this T c, float x0, float y0, float x1, float y1) where T : Component { var x = (RectTransform)c.transform; x.anchorMin = new Vector2(x0, y0); x.anchorMax = new Vector2(x1, y1); x.offsetMin = x.offsetMax = Vector2.zero; return c; }
        public static RectTransform R(this Component c) => (RectTransform)c.transform;

        public static Image Img(Transform p, Sprite s, Color c, bool sliced = false, bool ray = false) { var i = Box(p, "img").gameObject.AddComponent<Image>(); i.sprite = s; i.color = c; if (sliced) { i.type = Image.Type.Sliced; i.pixelsPerUnitMultiplier = 1; } i.raycastTarget = ray; return i; }
        public static Image Panel(Transform p, Color c, bool ray = false) { Load(); return Img(p, round, c, true, ray); } public static Image Frame(Transform p, Color c) { Load(); return Img(p, ring, c, true); } public static Image Flat(Transform p, Color c, bool ray = false) => Img(p, null, c, false, ray); public static Image Glyph(Transform p, string icon, Color c) { var i = Img(p, Icon(icon), c); i.preserveAspect = true; return i; }
        public static Text Text(Transform p, string s, int size, Color c, TextAnchor a = TextAnchor.MiddleLeft, bool title = false, bool strong = false, bool shadow = false)
        {
            Load(); var t = Box(p, "text").gameObject.AddComponent<Label>(); t.font = title ? strong ? head : headM : strong ? bodyB : body; t.fontSize = size; t.color = c; t.alignment = a; t.text = Loc.T(s); t.raycastTarget = false; t.horizontalOverflow = HorizontalWrapMode.Overflow; t.verticalOverflow = VerticalWrapMode.Overflow; if (shadow) { var o = t.gameObject.AddComponent<Shadow>(); o.effectColor = new Color(0, 0, 0, .55f); o.effectDistance = new Vector2(1.5f, -1.5f); } return t;
        }
        public static Text Wrap(this Text t) { t.horizontalOverflow = HorizontalWrapMode.Wrap; return t; }

        public sealed class Btn { public Button B; public Image Bg, Edge; public Text Label; public Image Icon; public RectTransform R => (RectTransform)B.transform; public void Mark(bool on) { Edge.color = on ? Amber : Line; Bg.color = on ? new Color(.30f, .20f, .09f, .92f) : Ink; if (Label) Label.color = on ? Amber : Cream; } }
        public static Btn Button(Transform p, string label, Action act, string icon = null, int size = 26, TextAnchor a = TextAnchor.MiddleLeft)
        {
            var bg = Panel(p, Ink, true); var b = bg.gameObject.AddComponent<Button>(); var o = new Btn { B = b, Bg = bg }; o.Edge = Frame(bg.transform, Line).Fill(); var cb = b.colors; cb.normalColor = Color.white; cb.highlightedColor = new Color(1.5f, 1.45f, 1.35f, 1.15f); cb.selectedColor = new Color(1.7f, 1.55f, 1.3f, 1.2f); cb.pressedColor = new Color(.8f, .8f, .8f, 1); cb.disabledColor = new Color(.6f, .6f, .6f, .5f); cb.colorMultiplier = 1.4f; cb.fadeDuration = .07f; b.colors = cb; var f = bg.gameObject.AddComponent<Focus>(); f.Edge = o.Edge; b.onClick.AddListener(() => { Sfx.Ui("ui_click", .6f); act?.Invoke(); }); if (icon != null) { o.Icon = Glyph(bg.transform, icon, Cream).At(0, .5f, 16, 0, size*1.15f, size*1.15f); } if (label != null) { o.Label = Text(bg.transform, label, size, Cream, a, false, true); o.Label.Fill(icon != null ? 16+size*1.15f+12 : a == TextAnchor.MiddleLeft ? 20 : 4, 0, 8, 0); } return o;
        }
        /// <summary>Highlights the focused control for mouse, pad and keyboard alike.</summary>
        public sealed class Focus : MonoBehaviour, IPointerEnterHandler, IPointerExitHandler, ISelectHandler, IDeselectHandler { public Image Edge; Color old; bool on; void Set(bool v) { if (!Edge || v == on) return; on = v; if (v) { old = Edge.color; Edge.color = Teal; Sfx.Ui("ui_move", .35f); } else Edge.color = old == Teal ? Line : old; } public void OnPointerEnter(PointerEventData e) => Set(true); public void OnPointerExit(PointerEventData e) => Set(false); public void OnSelect(BaseEventData e) { Set(true); Nav.Reveal((RectTransform)transform); } public void OnDeselect(BaseEventData e) => Set(false); void OnDisable() { on = false; } }

        public static UnityEngine.UI.Slider Slider(Transform p, float min, float max, float v, UnityAction<float> set, bool whole = false)
        {
            var r = Box(p, "slider"); var s = r.gameObject.AddComponent<UnityEngine.UI.Slider>(); var track = Panel(r, new Color(1, 1, 1, .14f), true); track.Span(0, .5f, 1, .5f); track.R().sizeDelta = new Vector2(0, 8); var area = Box(r, "fill area").Span(0, .5f, 1, .5f); area.sizeDelta = new Vector2(0, 8); var fill = Panel(area, Amber).Fill(); var ha = Box(r, "handles").Fill(); var h = Img(ha, Disc, Cream, false, true); h.R().sizeDelta = new Vector2(26, 0); h.R().anchorMin = Vector2.zero; h.R().anchorMax = new Vector2(0, 1); h.preserveAspect = true; s.fillRect = fill.R(); s.handleRect = h.R(); s.targetGraphic = h; s.minValue = min; s.maxValue = max; s.wholeNumbers = whole; s.value = v; s.onValueChanged.AddListener(set); var edge = Frame(r, Clear).Fill(-14, 4, -14, 4); r.gameObject.AddComponent<Focus>().Edge = edge; return s;
        }
        /// <summary>Vertical list that scrolls. Returns the content transform; children need a height through Row().</summary>
        public static RectTransform List(Transform p, out ScrollRect sr, float gap = 6, int columns = 1, Vector2 cell = default)
        {
            var v = Flat(p, new Color(0, 0, 0, .001f), true); v.gameObject.AddComponent<RectMask2D>(); sr = v.gameObject.AddComponent<ScrollRect>(); var c = Box(v.transform, "content"); c.anchorMin = new Vector2(0, 1); c.anchorMax = new Vector2(1, 1); c.pivot = new Vector2(.5f, 1); c.sizeDelta = Vector2.zero; sr.content = c; sr.viewport = v.R(); sr.horizontal = false; sr.scrollSensitivity = 40; sr.movementType = ScrollRect.MovementType.Clamped; if (columns > 1) { var g = c.gameObject.AddComponent<GridLayoutGroup>(); g.cellSize = cell; g.spacing = Vector2.one*gap; g.constraint = GridLayoutGroup.Constraint.FixedColumnCount; g.constraintCount = columns; } else { var l = c.gameObject.AddComponent<VerticalLayoutGroup>(); l.spacing = gap; l.childForceExpandHeight = false; l.childControlHeight = true; l.childControlWidth = true; } var f = c.gameObject.AddComponent<ContentSizeFitter>(); f.verticalFit = ContentSizeFitter.FitMode.PreferredSize; return c;
        }
        /// <summary>Height of a row in a list. Rows grow with the text size.</summary>
        public static T Row<T>(this T c, float h) where T : Component { h *= Access.TextScale; var l = c.gameObject.AddComponent<LayoutElement>(); l.minHeight = l.preferredHeight = h; return c; }
        public static void Wipe(Transform t) { for (int i = t.childCount-1; i >= 0; i--) { var c = t.GetChild(i).gameObject; c.SetActive(false); c.transform.SetParent(null, false); UnityEngine.Object.Destroy(c); } }
        /// <summary>Mark an element for pad and keyboard. With the mouse nothing is marked.</summary>
        public static void Select(GameObject g) { if (Nav.On || Controls.Pad) Nav.Set(g); }
        public static string Hex(Color c) => "#"+ColorUtility.ToHtmlStringRGB(c);
    }
}
