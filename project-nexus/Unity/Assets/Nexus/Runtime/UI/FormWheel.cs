using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>
    /// All forms around one point. Held key: point with mouse or stick, let go to choose. Fingers: tap one. The number keys work as well. The game goes on slowly behind it,
    /// so it can be used in a fight. Whatever is not found yet is a dark outline with a hint.
    /// </summary>
    public sealed class FormWheel : MonoBehaviour
    {
        static FormWheel me; public static bool Shown => me && me.open;
        sealed class Leaf { public string Id; public Image Back, Edge, Icon; public Text Key; public Vector2 Way; }
        readonly List<Leaf> leaves = new List<Leaf>(); Text title, line, small; string key; bool open, sticky, slowed; Vector2 point; int on = -1; CanvasGroup group; RectTransform ring; float shown;

        public static void Open(string by)
        {
            if (!me) { var c = Ui.Canvas(Hud.I.transform, "Forms", 16); me = c.gameObject.AddComponent<FormWheel>(); me.group = c.gameObject.AddComponent<CanvasGroup>(); }
            me.Show(by);
        }
        public static void Close() { if (Shown) me.Shut(); }

        static readonly string[] first = { "juno", "suit" };
        void Show(string by)
        {
            if (open) return; key = by; open = true; sticky = TouchPad.On; point = Vector2.zero; on = -1; gameObject.SetActive(true); Build(); if (Game.TimeWarp == 1) { Game.TimeWarp = .14f; slowed = true; } Sfx.Ui("ui_open", .7f);
        }
        void Shut() { open = false; if (slowed) Game.TimeWarp = 1; slowed = false; }
        void OnDisable() { if (open) Shut(); }

        void Build()
        {
            Ui.Wipe(transform); leaves.Clear(); var veil = Ui.Img(transform, Ui.Soft, new Color(.02f, .03f, .045f, .82f), false, sticky).At(.5f, .5f, 0, 0, 1500, 1200, .5f, .5f); if (sticky) veil.gameObject.AddComponent<Button>().onClick.AddListener(Shut);
            ring = Ui.Box(transform, "ring").At(.5f, .5f, 0, 0, 10, 10, .5f, .5f); Ui.Img(ring, Ui.Arc, new Color(1, .92f, .78f, .10f)).At(.5f, .5f, 0, 0, 640, 640, .5f, .5f); int n = first.Length+Roster.All.Count, i = 0;
            void Add(string id)
            {
                float a = i/(float)n*Mathf.PI*2; var way = new Vector2(Mathf.Sin(a), Mathf.Cos(a)); bool has = !Roster.Has(id) || Beings.Has(id), can = has && (id != "suit" || Game.Hero.Form != Form.Civilian || Game.Allow("suit"));
                var b = Ui.Img(ring, Ui.Disc, new Color(.045f, .065f, .09f, .9f), false, sticky).At(.5f, .5f, way.x*250, way.y*250, 150, 150, .5f, .5f); var e = Ui.Img(b.transform, Ui.Arc, Ui.Line).Fill(); var g = Ui.Img(b.transform, BeingIcon.Of(id), can ? Tint(id) : new Color(.02f, .025f, .035f, 1)).At(.5f, .5f, 0, 0, 104, 104, .5f, .5f); if (!has) Ui.Glyph(b.transform, "lock", Ui.Muted).At(.5f, .5f, 38, -42, 26, 26, .5f, .5f);
                var k = Ui.Text(b.transform, TouchPad.On || Controls.Pad ? "" : (i+1).ToString(), 20, Ui.Muted, TextAnchor.MiddleCenter, false, true).At(.5f, .5f, way.x*96, way.y*96, 30, 26, .5f, .5f); int at = i; if (sticky) { var x = b.gameObject.AddComponent<Button>(); x.name = "form_"+id; x.onClick.AddListener(() => { on = at; Take(); }); }
                leaves.Add(new Leaf { Id = id, Back = b, Edge = e, Icon = g, Key = k, Way = way }); i++;
            }
            foreach (var f in first) Add(f); foreach (var b in Roster.All) Add(b.Id);
            title = Ui.Text(ring, "", 36, Ui.Cream, TextAnchor.MiddleCenter, true, true, true).At(.5f, .5f, 0, 34, 330, 44, .5f, .5f); line = Ui.Text(ring, "", 22, Ui.Cream, TextAnchor.UpperCenter, false, false, true).Wrap().At(.5f, .5f, 0, -44, 300, 104, .5f, .5f); small = Ui.Text(ring, "", 19, Ui.Amber, TextAnchor.MiddleCenter, false, true, true).At(.5f, .5f, 0, 66, 300, 24, .5f, .5f); Say();
        }
        static Color Tint(string id) { if (id == "juno") return Ui.Cream; if (id == "suit") return Ui.Teal; ColorUtility.TryParseHtmlString(Roster.Get(id).Tint, out var c); return c; }
        string Current() { var h = Game.Hero; return h.Guise != null && !h.Guise.Leaving ? h.Guise.Id : h.Form == Form.Civilian ? "juno" : "suit"; }
        void Say()
        {
            string id = on >= 0 ? leaves[on].Id : Current(); var d = Roster.Get(id); bool has = d == null || Beings.Has(id); small.text = d != null ? Prototypes.Tag : "";
            title.text = id == "juno" ? "Juno Varr" : id == "suit" ? Loc.T(Catalog.Get(Game.Profile.Worn(Slot.Armor))?.Name) : has ? Loc.T(d.Name) : "?"; line.text = id == "juno" ? Loc.T("Light on her feet, talks to everybody") : id == "suit" ? Loc.T("Weapons, powers and flight") : has ? Loc.T(d.Moves) : Loc.T(d.Hint);
        }

        void Update()
        {
            shown = Mathf.MoveTowards(shown, open ? 1 : 0, Time.unscaledDeltaTime*9); group.alpha = shown; ring.localScale = Vector3.one*(.86f+.14f*Kit.Ease(shown)); if (!open) { if (shown <= 0) gameObject.SetActive(false); return; }
            var h = Game.Hero; if (!h || h.Dead || h.Riding || Game.State != Mode.Play || Beings.Away || Controls.Locked) { Shut(); return; }
            point = Controls.PointAt(point); int was = on; if (point.magnitude > .35f) { float best = -2; for (int i = 0; i < leaves.Count; i++) { float d = point.normalized.x*leaves[i].Way.x+point.normalized.y*leaves[i].Way.y; if (d > best) { best = d; on = i; } } }
            for (int i = 0; i < Mathf.Min(4, leaves.Count); i++) if (Controls.Raw("skill"+(i+1))) { on = i; Take(); return; } if (leaves.Count > 4 && Controls.Raw("grenade")) { on = 4; Take(); return; }
            if (on != was) { Sfx.Ui("ui_move", .5f); Say(); }
            string now = Current(); for (int i = 0; i < leaves.Count; i++) { var l = leaves[i]; bool hot = i == on; l.Back.color = hot ? new Color(.16f, .15f, .13f, .97f) : new Color(.045f, .065f, .09f, .9f); l.Edge.color = hot ? Ui.Amber : l.Id == now ? Ui.Teal : Ui.Line; float s = Mathf.Lerp(l.Back.transform.localScale.x, hot ? 1.14f : 1, 1-Mathf.Exp(-18*Time.unscaledDeltaTime)); l.Back.transform.localScale = Vector3.one*s; }
            if (!sticky && !Controls.Held(key)) { if (on >= 0) Take(); else Shut(); }
        }
        void Take() { string id = leaves[on].Id; Shut(); Game.Hero.Wear(id); }
    }

    /// <summary>Signs of the forms, drawn as distances instead of taken from a picture, so that they stay sharp in every size.</summary>
    public static class BeingIcon
    {
        static readonly Dictionary<string, Sprite> all = new Dictionary<string, Sprite>(); [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() => all.Clear();
        static float Disc(Vector2 p, float x, float y, float r) => (p-new Vector2(x, y)).magnitude-r;
        static float Seg(Vector2 p, Vector2 a, Vector2 b, float r) { Vector2 d = b-a; float k = Mathf.Clamp01(((p.x-a.x)*d.x+(p.y-a.y)*d.y)/d.sqrMagnitude); return (p-a-d*k).magnitude-r; }
        static float Oval(Vector2 p, float a, float w, float h, float thick) { float c = Mathf.Cos(a), s = Mathf.Sin(a); var q = new Vector2(p.x*c+p.y*s, -p.x*s+p.y*c); float k = new Vector2(q.x/w, q.y/h).magnitude; float g = new Vector2(q.x/(w*w), q.y/(h*h)).magnitude/Mathf.Max(k, .01f); return Mathf.Abs(k-1)/Mathf.Max(g, .01f)-thick; }
        static float At(string id, Vector2 p)
        {
            float d = 9; switch (id)
            {
                case "beads": { var b = new (float x, float y, float r)[] { (-.62f, -.62f, .10f), (-.36f, -.70f, .14f), (-.02f, -.68f, .18f), (.36f, -.52f, .20f), (.50f, -.08f, .22f), (.18f, .24f, .20f), (-.18f, .42f, .17f), (-.12f, .76f, .13f) }; foreach (var q in b) d = Mathf.Min(d, Disc(p, q.x, q.y, q.r)); return d; }
                case "orbit": d = Disc(p, 0, 0, .24f); d = Mathf.Min(d, Oval(p, .42f, .86f, .32f, .022f)); d = Mathf.Min(d, Oval(p, -.75f, .66f, .26f, .018f)); d = Mathf.Min(d, Disc(p, .74f, .44f, .15f)); d = Mathf.Min(d, Disc(p, -.66f, -.10f, .11f)); return Mathf.Min(d, Disc(p, -.34f, .56f, .08f));
                case "oathknight": { float w = p.y > 0 ? .56f : .56f*Mathf.Sqrt(Mathf.Clamp01(1-Mathf.Pow(-p.y/.86f, 2))); d = Mathf.Max(Mathf.Abs(p.x)-w, Mathf.Max(p.y-.74f, -.86f-p.y)); float line = Mathf.Min(Mathf.Abs(Disc(p, 0, .28f, .20f))-.035f, Seg(p, new Vector2(0, .08f), new Vector2(0, -.56f), .035f)); return Mathf.Max(d, -line+.02f); }
                case "ember": { float w = Mathf.Lerp(.24f, .60f, Mathf.InverseLerp(-.86f, .22f, p.y)); d = Mathf.Max(Mathf.Abs(p.x)-w, Mathf.Max(p.y-.22f, -.86f-p.y)); var q = new (float x, float h)[] { (-.52f, .58f), (-.30f, .86f), (.34f, .46f), (.56f, .66f) }; foreach (var c in q) d = Mathf.Min(d, Mathf.Max(Mathf.Abs(p.x-c.x)-.085f, Mathf.Max(p.y-c.h, -p.y))); d = Mathf.Min(d, Disc(p, .03f, .36f, .15f)); float crack = Mathf.Min(Seg(p, new Vector2(0, .14f), new Vector2(-.13f, -.18f), .03f), Mathf.Min(Seg(p, new Vector2(-.13f, -.18f), new Vector2(.08f, -.40f), .03f), Seg(p, new Vector2(.08f, -.40f), new Vector2(0, -.80f), .03f))); return Mathf.Max(d, -crack); }
                case "cloud": { d = Mathf.Min(Disc(p, 0, .02f, .44f), Mathf.Min(Disc(p, -.46f, -.12f, .30f), Disc(p, .46f, -.12f, .30f))); d = Mathf.Min(d, Mathf.Min(Disc(p, .08f, .44f, .30f), Disc(p, -.18f, .72f, .14f))); d = Mathf.Max(d, -.34f-p.y); float eye = Mathf.Min(Seg(p, new Vector2(-.15f, .06f), new Vector2(-.15f, .22f), .065f), Seg(p, new Vector2(.15f, .06f), new Vector2(.15f, .22f), .065f)); d = Mathf.Max(d, -eye); float bolt = Mathf.Min(Seg(p, new Vector2(.08f, -.42f), new Vector2(-.08f, -.62f), .05f), Mathf.Min(Seg(p, new Vector2(-.08f, -.62f), new Vector2(.08f, -.64f), .05f), Seg(p, new Vector2(.08f, -.64f), new Vector2(-.06f, -.88f), .05f))); return Mathf.Min(d, bolt); }
                case "suit": d = Mathf.Max(Disc(p, 0, .52f, .24f), -.9f); d = Mathf.Min(d, Seg(p, new Vector2(-.42f, .12f), new Vector2(.42f, .12f), .16f)); d = Mathf.Min(d, Seg(p, new Vector2(-.12f, 0), new Vector2(-.07f, -.42f), .15f)); d = Mathf.Min(d, Seg(p, new Vector2(.12f, 0), new Vector2(.07f, -.42f), .15f)); d = Mathf.Min(d, Seg(p, new Vector2(-.5f, .3f), new Vector2(-.86f, .66f), .05f)); return Mathf.Min(d, Seg(p, new Vector2(.5f, .3f), new Vector2(.86f, .66f), .05f));
                default: d = Disc(p, 0, .46f, .24f); return Mathf.Min(d, Mathf.Max(Disc(p, 0, -.62f, .62f), -.72f-p.y));
            }
        }
        public static Sprite Of(string id)
        {
            if (all.TryGetValue(id, out var s) && s) return s; const int N = 128; var t = new Texture2D(N, N, TextureFormat.RGBA32, true) { wrapMode = TextureWrapMode.Clamp, hideFlags = HideFlags.HideAndDontSave }; var c = new Color32[N*N];
            for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) c[y*N+x] = new Color32(255, 255, 255, (byte)(255*Mathf.Clamp01(.5f-At(id, new Vector2(x+.5f-N/2, y+.5f-N/2)/(N*.5f))*N*.5f))); t.SetPixels32(c); t.Apply(); return all[id] = Sprite.Create(t, new Rect(0, 0, N, N), Vector2.one*.5f, 100);
        }
    }

    public static partial class Controls
    {
        /// <summary>Pointing at something on a ring: the mouse draws a point about, a stick points straight at it.</summary>
        public static Vector2 PointAt(Vector2 was)
        {
            if (AutoPoint.HasValue) return AutoPoint.Value; if (Map == null) return was; Vector2 s = cache["stick"].ReadValue<Vector2>(); if (s.sqrMagnitude < .2f && Pad) s = cache["move"].ReadValue<Vector2>(); if (Pad) return s.sqrMagnitude > .2f ? s : was;
#if NEXUS_SIM
            return was;
#else
            var m = Mouse.current; return m == null ? was : Vector2.ClampMagnitude(was+m.delta.ReadValue()*.009f, 1);
#endif
        }
        /// <summary>Scripted pointing for the automatic walkthrough.</summary>
        public static Vector2? AutoPoint;
    }
    public sealed partial class Hero
    {
        /// <summary>A choice from the wheel or the page: juno, suit or a being.</summary>
        public void Wear(string id)
        {
            if (Roster.Has(id)) { if (Guise != null && Guise.Id == id && !Guise.Leaving) return; Become(id); return; }
            var f = id == "suit" ? Form.Suit : Form.Civilian; if (f == Form.Suit && Form == Form.Civilian && !Suits()) { Hud.Note(Loc.T("Not here")); Sfx.Ui("ui_error", .5f); return; } if (Guise == null) { if (f != Form || Form == Form.Overdrive || Form == Form.Ascended) Change(f); return; }
            // Under the shape nobody sees her change clothes.
            nextShape = null; if (Guise.On && f != Form) { Form = f; Suit.Wear(f != Form.Civilian, true); Suit.Set(0, 0); } Unshape();
        }
    }
}
