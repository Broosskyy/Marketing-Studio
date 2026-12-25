using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.UI;
using TouchPhase = UnityEngine.InputSystem.TouchPhase;

namespace Nexus
{
    /// <summary>
    /// Touch controls: a stick that starts where the thumb lands, a look area, and buttons that follow the situation (on foot, flying, each vehicle, blocks, arcade, online).
    /// Places come from TouchLayout. All sizes are in dp, so a button is as large under the thumb on every display.
    /// Every finger keeps the job it started with until it is lifted: a thumb that slides from the stick over a button does not press it.
    /// </summary>
    public sealed class TouchPad : MonoBehaviour
    {
        public static TouchPad I { get; private set; }

        /// <summary>One button on the screen.</summary>
        public sealed class Key
        {
            public string Id;
            public TouchSpot Spot;
            public RectTransform R;
            public Image Bg, Ring, Icon, Fill;
            public Text Label;
            public CanvasGroup G;
            public Vector2 At;
            public float Size, Wide;
            public bool Shown, On;
            /// <summary>Fingers on it.</summary>
            public int Down;
            public float Hint;
            public int Number = int.MinValue;
            public string Said;
        }
        enum Job { Stick, Look, Key, Fan, Scene, Nothing }
        sealed class Finger
        {
            public int Id;
            public Vector2 Start, At;
            public float Time, Way;
            public Job Job;
            public Key Key;
            /// <summary>Action held by this finger, null for none.</summary>
            public string Act;
            /// <summary>This finger also turns the view.</summary>
            public bool Turns;
        }

        const float Dead = .12f, SprintOn = 1.3f, SprintOff = 1.1f, PerDp = .42f, Slip = 1.18f;
        static readonly Color Dark = new Color(.045f, .065f, .09f, .55f), Edge = new Color(1, .92f, .78f, .4f), Press = new Color(1, .69f, .29f, .62f);
        static readonly string[] powers = { "skill1", "skill2", "skill3", "skill4" }, forms = { "suit", "beings", "overdrive", "ascend", "emote", "shoulder" }, kit = { "heal", "grenade", "slow", "lock", "form" };

        Canvas canvas;
        CanvasScaler scaler;
        RectTransform area, stick, knob, rush;
        Image stickRing, rushIcon;
        CanvasGroup group, stickGroup;
        readonly Dictionary<string, Key> keys = new Dictionary<string, Key>();
        readonly List<Key> shown = new List<Key>();
        readonly Dictionary<int, Finger> fingers = new Dictionary<int, Finger>();
        readonly Stack<Finger> pool = new Stack<Finger>();
        readonly List<int> gone = new List<int>();
        readonly HashSet<string> latched = new HashSet<string>();
        int[] done = new int[0];
        Vector2 size;
        Stand stand = (Stand)(-1);
        Rect safe;
        float scale;
        Vector2 origin, rest, push;
        bool sprint, wanted, scene, keep;
        string[] fan;
        Key fanKey;
        float fanTime, lastTap = -9;
        Vector2 lastTapAt;
        Key skip;

        /// <summary>Situation the buttons are laid out for.</summary>
        public Stand Stand => stand;
        public bool Visible => wanted;
        /// <summary>Somebody plays with the fingers right now, not with a controller.</summary>
        public static bool On => Controls.Touch && !Controls.Pad;
        public IReadOnlyList<Key> Shown => shown;
        /// <summary>Safe part of the screen in dp.</summary>
        public Vector2 Area => size;
        public bool FanOpen => fan != null;
        public Vector2 StickAt => origin;

        public static TouchPad Make(Transform p)
        {
            var c = Ui.Canvas(p, "Touch", 15);
            Destroy(c.GetComponent<GraphicRaycaster>());
            var o = c.gameObject.AddComponent<TouchPad>();
            o.canvas = c;
            o.scaler = c.GetComponent<CanvasScaler>();
            o.scaler.uiScaleMode = CanvasScaler.ScaleMode.ConstantPixelSize;
            o.Build();
            TouchLayout.Load();
            return I = o;
        }
        void Build()
        {
            area = Ui.Box(canvas.transform, "touch");
            area.anchorMin = area.anchorMax = area.pivot = Vector2.zero;
            group = area.gameObject.AddComponent<CanvasGroup>();
            group.blocksRaycasts = false;
            area.gameObject.SetActive(false);   // until the first Update wants it
            stick = Ui.Box(area, "stick").At(0, 0, 0, 0, 116, 116, .5f, .5f);
            stickGroup = stick.gameObject.AddComponent<CanvasGroup>();
            Ui.Img(stick, Ui.Disc, new Color(.045f, .065f, .09f, .32f)).Fill();
            stickRing = Ui.Img(stick, Ui.Arc, Edge).Fill();
            knob = Ui.Img(stick, Ui.Disc, new Color(1, .95f, .85f, .62f)).At(.5f, .5f, 0, 0, 50, 50).R();
            rushIcon = Ui.Glyph(stick, "boost", Ui.Amber).At(.5f, 1, 0, 20, 26, 26, .5f, .5f);
            rush = rushIcon.R();
        }

        // ---- when it is there
        /// <summary>From the HUD in every frame: the single player screen is free for play.</summary>
        public static void Allow(bool play) { if (I) I.keep = play; }
        bool Wanted()
        {
            if (!On) return false;
            if (NetPlay.Active) return NetPlay.I.InMatch && !NetPlay.I.Screens.Open;
            return keep;
        }
        Stand Situation()
        {
            if (NetPlay.Active) return Stand.Online;
            if (Arcade.I && Arcade.I.Playing) return Stand.Arcade;
            var v = Vehicle.Now;
            if (v) return v is Tank ? Stand.Tank : v is Mech ? Stand.Mech : v is Board ? Stand.Board : Stand.Car;
            if (VoxelZone.Inside) return Stand.Blocks;
            return Game.Hero.Flying ? Stand.Fly : Stand.Foot;
        }

        /// <summary>Lets go of everything, when a menu opens or another app comes to the front.</summary>
        public void Drop()
        {
            foreach (var f in fingers.Values)
            {
                string a = f.Act;
                f.Act = null;   // first, or the finger itself would count as somebody who still holds it
                f.Key = null;
                if (a != null) Release(a);
                pool.Push(f);
            }
            fingers.Clear();
            foreach (var k in keys.Values) k.Down = 0;
            foreach (var a in latched) Controls.TouchRelease(a);
            latched.Clear();
            if (sprint) Sprint(false);
            Controls.TouchHeld.Clear();
            Controls.TouchMove = Controls.TouchLook = push = Vector2.zero;
            CloseFan();
        }
        void OnDestroy() { if (I == this) I = null; }

        void Update()
        {
            bool want = Wanted();
            if (want != wanted)
            {
                wanted = want;
                area.gameObject.SetActive(want);
                Drop();
                Edges();
            }
            Controls.TouchLook = Vector2.zero;
            if (!want) { Forget(); return; }
            // A film or a talk lets go of everything (Controls.Locked). What was switched on by a tap must not look switched on afterwards.
            if (Controls.Locked && latched.Count > 0) latched.Clear();
            if (Controls.Locked && sprint) Sprint(false);
            Place();
            scene = !NetPlay.Active && Cam.Directing;
            Refresh();
            Read();
            Steer();
            Paint(Time.unscaledDeltaTime);
        }
        /// <summary>Fingers that are down while the pad is hidden belong to the menu, also after it closes.</summary>
        void Forget()
        {
            var ts = Touchscreen.current;
            if (ts == null) return;
            if (done.Length != ts.touches.Count) done = new int[ts.touches.Count];
            for (int i = 0; i < done.Length; i++) done[i] = ts.touches[i].touchId.ReadValue();
        }

        // ---- places
        void Place()
        {
            var s = Device.Safe;
            float d = Device.Density;
            var now = Situation();
            bool moved = s != safe || d != scale;
            if (now == stand && !moved && !dirty) return;
            dirty = false;
            safe = s;
            scale = d;
            scaler.scaleFactor = d;
            area.anchoredPosition = new Vector2(s.x, s.y)/d;
            area.sizeDelta = size = new Vector2(s.width, s.height)/d;
            if (now != stand) Change(now);
            foreach (var k in keys.Values) k.Spot = null;
            foreach (var p in TouchLayout.Of(stand))
            {
                var k = Get(p.Id, p.Icon);
                k.Spot = p;
                k.Said = null;
                Put(k, TouchLayout.Where(stand, p, size), TouchLayout.Big(p, size));
            }
            float r = TouchLayout.Big(TouchLayout.Stick, size);
            rest = TouchLayout.Where(stand, TouchLayout.Stick, size);
            stick.sizeDelta = new Vector2(r, r);
            knob.sizeDelta = new Vector2(r, r)*.44f;
            if (!Any(Job.Stick)) origin = rest;
            stick.anchoredPosition = origin;
            Edges();
        }
        bool dirty;
        /// <summary>After a change in the settings or the editor.</summary>
        public void Rebuild() => dirty = true;
        void Change(Stand to)
        {
            stand = to;
            CloseFan();
            // Aim or block that was switched on by a tap ends with the situation. A finger that is still down keeps its action if the button exists here too.
            foreach (var a in latched) Controls.TouchRelease(a);
            latched.Clear();
            foreach (var f in fingers.Values)
            {
                if (f.Key == null) continue;
                bool stays = false;
                foreach (var p in TouchLayout.Of(to)) stays |= p.Id == f.Key.Id;
                if (stays && f.Job == Job.Key) continue;
                Lift(f);
                f.Job = Job.Nothing;
            }
            if (sprint) Sprint(false);
        }
        void Edges()
        {
            if (!wanted) { Device.KeepEdges(); return; }
            float r = TouchLayout.Big(TouchLayout.Stick, size)*scale, x = TouchLayout.LeftHanded ? Screen.width-r*.8f : 0;
            Device.KeepEdges(new Rect(x, safe.y+rest.y*scale-r*.8f, r*.8f, r*1.6f));
        }

        Key Get(string id, string icon)
        {
            if (!keys.TryGetValue(id, out var k))
            {
                k = Draw(area, id, icon);
                keys[id] = k;
                k.R.gameObject.SetActive(false);
            }
            k.Icon.sprite = Ui.Icon(icon);
            return k;
        }
        /// <summary>The picture of a button, also used by the editor.</summary>
        public static Key Draw(Transform p, string id, string icon)
        {
            var k = new Key { Id = id, R = Ui.Box(p, id) };
            k.R.anchorMin = k.R.anchorMax = Vector2.zero;
            k.R.pivot = Vector2.one*.5f;
            k.G = k.R.gameObject.AddComponent<CanvasGroup>();
            bool pill = id == "use" || id == "skip";
            k.Bg = pill ? Ui.Panel(k.R, Dark).Fill() : Ui.Img(k.R, Ui.Disc, Dark).Fill();
            k.Fill = Ui.Img(k.R, pill ? null : Ui.Disc, new Color(0, 0, 0, .5f)).Fill();
            k.Fill.type = Image.Type.Filled;
            k.Fill.fillMethod = Image.FillMethod.Radial360;
            k.Fill.fillOrigin = 2;
            k.Fill.fillClockwise = false;
            k.Fill.fillAmount = 0;
            if (pill) k.Fill.enabled = false;
            k.Ring = pill ? Ui.Frame(k.R, Edge).Fill() : Ui.Img(k.R, Ui.Arc, Edge).Fill();
            k.Icon = Ui.Glyph(k.R, icon, Ui.Cream);
            k.Label = Ui.Text(k.R, "", 13, Ui.Cream, TextAnchor.MiddleCenter, false, true, true);
            if (pill) k.Label.Wrap();
            return k;
        }
        public static void Put(Key k, Vector2 at, float size, float wide = 0)
        {
            k.At = at;
            k.Size = size;
            k.Wide = wide > 0 ? wide : size;
            k.R.anchoredPosition = at;
            k.R.sizeDelta = new Vector2(k.Wide, wide > 0 ? 48 : size);
            if (k.Id == "use" || k.Id == "skip")
            {
                k.Icon.At(0, .5f, 24, 0, 24, 24, .5f, .5f);
                k.Label.fontSize = 15;
                k.Label.alignment = TextAnchor.MiddleLeft;
                k.Label.Fill(42, 0, 8, 0);
                return;
            }
            k.Icon.At(.5f, .5f, 0, 0, size*.5f, size*.5f);
            k.Label.fontSize = Mathf.RoundToInt(Mathf.Clamp(size*.2f, 11, 16));
            k.Label.At(.5f, 0, 0, size*.13f, size, 16, .5f, .5f);
        }

        // ---- which buttons make sense right now
        bool Useful(string id)
        {
            var h = Game.Hero;
            var r = Rules.Now;
            if (!TouchLayout.Chosen(keys[id].Spot, size)) return false;
            if (stand == Stand.Online) return true;
            if (stand == Stand.Arcade) return id == "leave";
            if (!h || h.Dead) return id == "pause";
            switch (id)
            {
                case "use": return Use.Now != null || h.Riding;
                case "horn": case "brake": return true;
                case "fly": return stand == Stand.Car ? Vehicle.Now is Car c && c.CanHover : h.Winged && r.Flight;
                case "reload": if (h.Shaped) return false; return stand == Stand.Car ? Vehicle.Now.transform.up.y < .5f : h.Guns.Def != null && (h.Guns.Reloading || h.Guns.Ammo < h.Guns.Def.Mag);
                case "power": return Open(powers) > 0;
                case "skill1": case "skill2": case "skill3": case "skill4": return Ready(id);
                case "forms": return Open(forms) > 0;
                case "kit": return Open(kit) > 0;
                case "ultimate": return r.Ultimate && h.Armored;
                case "grapple": return r.Grapple;
                case "down": return stand != Stand.Blocks || h.Flying;
                case "map": return !VoxelZone.Inside;
                default: return true;
            }
        }
        /// <summary>Same question for a bubble.</summary>
        static bool Ready(string id)
        {
            var h = Game.Hero;
            var r = Rules.Now;
            switch (id)
            {
                case "skill1": case "skill2": case "skill3": case "skill4":
                    int i = id[5]-'1';
                    var s = h.SlotAt(i);
                    return i < r.PowerSlots && s != null && (h.Armored || !s.Def.Suit);
                case "suit": return h.Armored || r.Suit && Game.Allow("suit");
                case "beings": return Beings.Any;
                case "overdrive": return h.Armored && h.Guise == null && r.Forms;
                case "ascend": return h.Armored && h.Guise == null && r.Forms && Game.Allow("ascend");
                case "slow": return h.Armored && h.Guise == null && r.SlowTime;
                case "heal": return Game.Profile.Count("medgel") > 0;
                case "form": return h.Guns.ItemId == "triad";
                case "emote": return h.Grounded && h.Form == Form.Civilian;
                default: return true;
            }
        }
        static int Open(string[] list) { int n = 0; foreach (var s in list) if (Ready(s)) n++; return n; }

        void Refresh()
        {
            foreach (var k in keys.Values)
            {
                bool on;
                if (k == skip) on = scene && Conversation.Asking == null;
                else if (scene) on = false;
                else if (k.Spot == null) on = fan != null && System.Array.IndexOf(fan, k.Id) >= 0 && Ready(k.Id);
                else on = Useful(k.Id);
                if (on == k.Shown) continue;
                k.Shown = on;
                k.R.gameObject.SetActive(on);
                if (on) { shown.Add(k); continue; }
                shown.Remove(k);
                foreach (var f in fingers.Values) if (f.Key == k) { Lift(f); f.Job = Job.Nothing; }
                if (latched.Remove(k.Id)) Release(k.Id);
            }
            if (skip == null)
            {
                skip = Get("skip", "arrow");
                skip.Label.text = Loc.T("Skip");
            }
            if (scene) Put(skip, new Vector2(size.x-62, size.y-36), 48, 108);
            bool s = !scene;
            if (stick.gameObject.activeSelf != s) stick.gameObject.SetActive(s);
            if (scene && fan != null) CloseFan();
        }

        // ---- fingers
        void Read()
        {
            var ts = Touchscreen.current;
            if (ts == null) return;
            var t = ts.touches;
            if (done.Length != t.Count) done = new int[t.Count];
            foreach (var f in fingers.Values) gone.Add(f.Id);
            for (int i = 0; i < t.Count; i++)
            {
                int id = t[i].touchId.ReadValue();
                if (id == 0) continue;
                var ph = t[i].phase.ReadValue();
                bool up = ph == TouchPhase.Ended || ph == TouchPhase.Canceled || ph == TouchPhase.None;
                if (!fingers.TryGetValue(id, out var f))
                {
                    // A quick tap may already be over when this frame looks at it. It counts once.
                    if (done[i] == id || ph == TouchPhase.None || ph == TouchPhase.Canceled) continue;
                    f = Begin(id, Dp(t[i].startPosition.ReadValue()));
                }
                Move(f, Dp(t[i].position.ReadValue()));
                done[i] = id;
                if (up) End(f, ph == TouchPhase.Canceled);
                gone.Remove(id);
            }
            // Lost without an end: the display was switched off, or the device is gone.
            foreach (int id in gone) if (fingers.TryGetValue(id, out var f)) End(f, true);
            gone.Clear();
        }
        Vector2 Dp(Vector2 pixels) => (pixels-safe.position)/scale;

        Finger Begin(int id, Vector2 at)
        {
            var f = pool.Count > 0 ? pool.Pop() : new Finger();
            f.Id = id;
            f.Start = f.At = at;
            f.Time = Time.unscaledTime;
            f.Way = 0;
            f.Key = null;
            f.Act = null;
            f.Turns = false;
            f.Job = Job.Nothing;
            fingers[id] = f;
            if (OnUi(at)) return f;
            if (scene)
            {
                f.Job = Job.Scene;
                if (skip.Shown && Hit(skip, at) < 1) { f.Key = skip; Down(skip); Do("pause"); }
                return f;
            }
            Key best = null;
            float near = 1;
            foreach (var k in shown)
            {
                float d = Hit(k, at);
                if (fan != null && k.Spot == null) d -= 1;   // an open bubble lies above what is behind it
                if (d < near) { near = d; best = k; }
            }
            if (best != null) { Take(f, best); return f; }
            if (fan != null) CloseFan();
            bool side = TouchLayout.LeftHanded ? at.x > size.x*.56f : at.x < size.x*.44f;
            if (side && !Any(Job.Stick) && at.y < size.y*.82f && (!TouchLayout.Fixed || (at-rest).magnitude < stick.sizeDelta.x))
            {
                f.Job = Job.Stick;
                float r = stick.sizeDelta.x*.5f;
                origin = TouchLayout.Fixed ? rest : new Vector2(Mathf.Clamp(at.x, r*.8f, size.x-r*.8f), Mathf.Clamp(at.y, r*.8f, size.y-r));
                return f;
            }
            f.Job = Job.Look;
            f.Turns = true;
            return f;
        }
        /// <summary>Below 1 the finger is on the button. A little more than the picture counts, the nearest button wins.</summary>
        static float Hit(Key k, Vector2 at)
        {
            Vector2 d = at-k.At;
            if (k.Wide > k.Size) return Mathf.Max(Mathf.Abs(d.x)/(k.Wide*.5f+4), Mathf.Abs(d.y)/28);
            return d.magnitude/Mathf.Max(k.Size*.5f*Slip, 24);
        }
        bool Any(Job j) { foreach (var f in fingers.Values) if (f.Job == j) return true; return false; }

        static readonly List<RaycastResult> hits = new List<RaycastResult>();
        static PointerEventData pointer;
        /// <summary>Answers in a dialogue and other normal buttons lie above the pad.</summary>
        bool OnUi(Vector2 at)
        {
            var e = EventSystem.current;
            if (!e) return false;
            pointer = pointer ?? new PointerEventData(e);
            pointer.position = at*scale+safe.position;
            hits.Clear();
            e.RaycastAll(pointer, hits);
            foreach (var h in hits) if (h.gameObject.GetComponentInParent<Selectable>()) return true;
            return false;
        }

        void Take(Finger f, Key k)
        {
            f.Key = k;
            Down(k);
            string[] list = k.Id == "power" ? powers : k.Id == "forms" ? forms : k.Id == "kit" ? kit : null;
            if (list != null)
            {
                f.Job = Job.Fan;
                if (fanKey == k) { CloseFan(); f.Job = Job.Key; return; }
                if (Open(list) == 1) { f.Job = Job.Key; foreach (var s in list) if (Ready(s)) Hold(f, s); return; }
                OpenFan(k, list);
                return;
            }
            f.Job = Job.Key;
            f.Turns = k.Id == "fire" || k.Id == "aim" || k.Id == "block" || k.Id.StartsWith("skill") || k.Id == "boost" && stand == Stand.Fly || k.Id == "jump" && stand == Stand.Fly;
            if (Toggles(k.Id))
            {
                if (latched.Remove(k.Id)) Release(k.Id);
                else { latched.Add(k.Id); Controls.TouchPress(k.Id); }
                return;
            }
            if (k.Id == "gas" || k.Id == "back") return;
            Hold(f, k.Id == "leave" ? "use" : k.Id);
        }
        static bool Toggles(string id) => id == "aim" ? !TouchLayout.HoldAim && !(Vehicle.Now) && !VoxelZone.Inside : id == "block" ? Access.ToggleBlock : id == "boost" && Access.ToggleBoost;
        void Down(Key k) { k.Down++; k.Hint = 0; Device.Tap(); }

        void Hold(Finger f, string act)
        {
            if (f.Act == act) return;
            if (f.Act != null) { string old = f.Act; f.Act = null; Release(old); }
            f.Act = act;
            if (act != null) Controls.TouchPress(act);
        }
        /// <summary>Ends an action unless another finger, a latch or the stick still holds it.</summary>
        void Release(string act)
        {
            foreach (var f in fingers.Values) if (f.Act == act) return;
            if (latched.Contains(act) || act == "boost" && sprint) return;
            Controls.TouchRelease(act);
        }
        static void Do(string act) { Controls.TouchPress(act); Controls.TouchRelease(act); }

        void Move(Finger f, Vector2 at)
        {
            Vector2 d = at-f.At;
            f.At = at;
            f.Way += d.magnitude;
            if (f.Turns) Controls.TouchLook += d*(PerDp*TouchLayout.Look*(latched.Contains("aim") || Controls.TouchHeld.Contains("aim") ? TouchLayout.AimLook : 1));
            if (f.Job == Job.Stick)
            {
                float r = stick.sizeDelta.x*.5f;
                Vector2 p = (at-origin)/r;
                // The stick follows a thumb that wanders off, so that turning back takes a short way.
                if (!TouchLayout.Fixed && p.magnitude > 1.7f) { origin = at-p.normalized*(1.7f*r); p = p.normalized*1.7f; }
                push = p;
            }
            else if (f.Job == Job.Fan && fan != null)
            {
                Key over = null;
                float near = 1;
                foreach (var k in shown) if (k.Spot == null && k != skip) { float h = Hit(k, at); if (h < near) { near = h; over = k; } }
                if (over == null || over == f.Key) return;
                f.Key.Down--;
                if (f.Act != null) Hold(f, null);
                f.Key = over;
                Down(over);
                // A power that lasts as long as the button starts when the finger arrives, all others when it lets go.
                if (Lasts(over.Id)) Hold(f, over.Id);
            }
        }
        static bool Lasts(string id) => id.StartsWith("skill") && Game.Hero && Game.Hero.SlotAt(id[5]-'1')?.Def?.Mode == CastMode.Hold;

        void End(Finger f, bool cancelled)
        {
            fingers.Remove(f.Id);
            if (f.Job == Job.Fan && fan != null)
            {
                bool slid = f.Key != null && f.Key.Spot == null;
                if (slid) { if (f.Act == null && !cancelled) Do(f.Key.Id); CloseFan(); }
                else fanTime = 3;   // only tapped: the bubbles stay open for the second tap
            }
            else if (f.Job == Job.Key && f.Key.Spot == null && fan != null) CloseFan();
            else if (f.Job == Job.Scene && f.Key == null && !cancelled && f.Way < 20) Do("use");   // next line
            else if (f.Job == Job.Look && !cancelled) Tap(f);
            else if (f.Job == Job.Stick) { push = Vector2.zero; origin = rest; if (sprint) Sprint(false); }
            Lift(f);
            pool.Push(f);
        }
        void Lift(Finger f)
        {
            if (f.Key != null) f.Key.Down = Mathf.Max(0, f.Key.Down-1);
            f.Key = null;
            if (f.Act == null) return;
            string a = f.Act;
            f.Act = null;
            Release(a);
        }
        void Tap(Finger f)
        {
            float now = Time.unscaledTime;
            if (now-f.Time > .25f || f.Way > 14) return;
            if (TouchLayout.DoubleTapLock && now-lastTap < .35f && (f.At-lastTapAt).magnitude < 60 && stand <= Stand.Fly) { lastTap = -9; Do("lock"); Device.Tap(); return; }
            lastTap = now;
            lastTapAt = f.At;
        }

        // ---- bubbles
        void OpenFan(Key k, string[] list)
        {
            CloseFan();
            fan = list;
            fanKey = k;
            fanTime = 9;
            int n = Open(list), i = 0;
            foreach (var s in list)
            {
                if (!Ready(s)) continue;
                var b = Get(s, Icon(s));
                b.Spot = null;
                Put(b, TouchLayout.Bubble(k.At, i++, n, k.Spot.Stick, size), 52*TouchLayout.Scale(size));
                b.R.SetAsLastSibling();
            }
            Refresh();
        }
        void CloseFan() { fan = null; fanKey = null; }
        static string Icon(string id)
        {
            switch (id)
            {
                case "overdrive": return "core";
                case "ascend": return "aura";
                case "shoulder": return "eye";
                case "beings": return "swap";
                default: return id.StartsWith("skill") ? Game.Hero.SlotAt(id[5]-'1')?.Icon : id;
            }
        }

        // ---- the stick
        void Sprint(bool on)
        {
            sprint = on;
            if (on) { Controls.TouchPress("boost"); Device.Tap(); }
            else Release("boost");
        }
        void Steer()
        {
            float m = push.magnitude;
            Vector2 v = m < Dead ? Vector2.zero : push/m*Mathf.Min(1, (m-Dead)/(1-Dead));
            bool runs = stand == Stand.Foot || stand == Stand.Fly || stand == Stand.Online || stand == Stand.Board || stand == Stand.Blocks;
            if (!sprint && runs && m > SprintOn && push.y > .3f) Sprint(true);
            else if (sprint && (m < SprintOff || push.y < 0)) Sprint(false);
            if (stand == Stand.Car)
            {
                int pedal = (Held("gas") ? 1 : 0)-(Held("back") ? 1 : 0);
                if (TouchLayout.Pedals) v.y = pedal != 0 ? pedal : Mathf.Abs(v.y) > Mathf.Abs(v.x) && Mathf.Abs(v.y) > .5f ? v.y : 0;
            }
            // The boost button alone flies straight ahead.
            else if (stand == Stand.Fly && v == Vector2.zero && Held("boost")) v = Vector2.up;
            Controls.TouchMove = scene ? Vector2.zero : v;
            stick.anchoredPosition = origin;
            knob.anchoredPosition = Vector2.ClampMagnitude(push, 1)*(stick.sizeDelta.x*.36f);
        }
        bool Held(string id) => keys.TryGetValue(id, out var k) && k.Down > 0;

        // ---- colours, numbers, waiting times
        /// <summary>A text names this action: let its button glow for a while.</summary>
        public static void Point(string id)
        {
            if (!I) return;
            string at = System.Array.IndexOf(powers, id) >= 0 && !TouchLayout.Spreads(I.size) ? "power" : System.Array.IndexOf(forms, id) >= 0 ? "forms" : System.Array.IndexOf(kit, id) >= 0 ? "kit" : id;
            I.hint = at;
            I.hintUntil = Time.unscaledTime+14;
        }
        string hint;
        float hintUntil;
        /// <summary>What a button is called in a text, where a keyboard has a key.</summary>
        public static string Name(string id)
        {
            foreach (var (n, label) in names) if (n == id) return Loc.T(label).Trim('[', ']');   // texts put brackets around actions, not around names
            foreach (var (n, label) in Controls.Rebindable) if (n == id) return Loc.T(label);
            return "";
        }
        /// <summary>Name of the picture on the button for an action, null when there is no button for it. For texts that show the picture instead of a name.</summary>
        public static string Picture(string id)
        {
            foreach (string s in powers) if (s == id) return Icon(id);
            foreach (var p in TouchLayout.Of(Stand.Foot)) if (p.Id == id) return p.Icon;
            foreach (var p in TouchLayout.Of(Stand.Fly)) if (p.Id == id) return p.Icon;
            foreach (var p in TouchLayout.Of(Stand.Car)) if (p.Id == id) return p.Icon;
            return System.Array.IndexOf(forms, id) >= 0 || System.Array.IndexOf(kit, id) >= 0 ? Icon(id) : null;
        }
        static readonly (string, string)[] names = { ("suit", "[Suit]"), ("jump", "[Jump]"), ("fly", "[Flight]"), ("use", "[Hand]"), ("boost", "[Boost]"), ("ascend", "[Ascend]"), ("inventory", "[Bag]"), ("map", "[Map]"), ("aim", "[Aim]"), ("fire", "[Fire]"), ("melee", "[Blade]"), ("dash", "[Dash]") };

        void Paint(float dt)
        {
            if (fan != null && (fanTime -= dt) < 0) CloseFan();
            group.alpha = 1;
            float calm = TouchLayout.Opacity;
            stickGroup.alpha = Any(Job.Stick) ? Mathf.Max(calm, .8f) : calm*.7f;
            stickRing.color = sprint ? Ui.Amber : Edge;
            rushIcon.color = sprint ? Ui.Amber : new Color(1, .92f, .78f, Any(Job.Stick) ? .35f : 0);
            bool glow = Time.unscaledTime < hintUntil;
            var h = NetPlay.Active ? null : Game.Hero;
            for (int i = 0; i < shown.Count; i++)
            {
                var k = shown[i];
                bool on = k.Down > 0 || latched.Contains(k.Id) || k == fanKey || k.Id == "boost" && sprint;
                bool faded = fan != null && k.Spot != null && k != fanKey && k != skip;
                k.G.alpha = faded ? calm*.35f : on ? 1 : calm;
                k.Bg.color = on ? Press : Dark;
                float s = Mathf.Lerp(k.R.localScale.x, k.Down > 0 ? .92f : 1, 1-Mathf.Exp(-30*dt));
                k.R.localScale = new Vector3(s, s, 1);
                k.Ring.color = glow && k.Id == hint ? Color.Lerp(Edge, Ui.Amber, .5f+.5f*Mathf.Sin(Time.unscaledTime*6)) : Edge;
                if (h) Live(k, h);
                else if (k.Id == "fire") Count(k, Ammo(), true);
            }
        }
        static int Ammo()
        {
            var n = NetPlay.I;
            return n && n.Net != null ? n.Net.Me.AmmoAt(n.Hand) : -1;
        }
        void Live(Key k, Hero h)
        {
            switch (k.Id)
            {
                case "fire":
                    if (stand <= Stand.Fly) Count(k, h.Guns.Def != null && (h.Guns.Drawn || !h.Blade.Out) ? h.Guns.Ammo : -1, true);
                    else if (stand == Stand.Blocks) Count(k, -1, true);
                    break;
                case "swap":
                    if (stand == Stand.Blocks) Count(k, Game.Profile.Count(VoxelWorld.Cost(VoxelZone.Palette[VoxelZone.I.Block])), false);
                    else Count(k, -1, false);
                    break;
                case "reload": k.Fill.fillAmount = stand == Stand.Car ? 0 : h.Guns.ReloadProgress > 0 ? 1-h.Guns.ReloadProgress : 0; break;
                case "ultimate":
                    k.Fill.fillAmount = 1-h.Ult;
                    if (h.Ult >= 1) k.Ring.color = Color.Lerp(Edge, Ui.Amber, .5f+.5f*Mathf.Sin(Time.unscaledTime*5));
                    break;
                case "heal": Count(k, Game.Profile.Count("medgel"), false); break;
                case "fly": if (h.Flying) k.Ring.color = Ui.Teal; break;
                case "aim": if (h.Aiming) k.Ring.color = Ui.Teal; break;
                case "forms": if (h.Form == Form.Overdrive || h.Form == Form.Ascended) k.Ring.color = Ui.Amber; break;
                case "skill1": case "skill2": case "skill3": case "skill4":
                    var s = h.SlotAt(k.Id[5]-'1'); if (s == null) break;
                    float full = s.Wait*h.Cooldown*Rules.Now.PowerWait;
                    k.Fill.fillAmount = Game.Dev || full <= 0 ? 0 : Mathf.Clamp01(s.Left/full);
                    k.Icon.sprite = Ui.Icon(s.Icon);
                    k.Icon.color = h.Energy >= s.Cost ? Ui.Cream : new Color(.6f, .6f, .6f, .5f);
                    Count(k, s.Left > .5f ? Mathf.CeilToInt(s.Left) : -1, false);
                    break;
                case "use":
                    string say = Use.Now != null ? Use.Now.Label() : "Leave";
                    if (k.Said == say) break;
                    k.Said = say;
                    k.Label.text = Loc.Line(say);
                    k.Label.fontSize = 15;
                    var (at, wide) = TouchLayout.Reach(stand, size, k.Label.preferredWidth+58);
                    Put(k, at, k.Size, wide);
                    if (k.Label.preferredWidth > wide-48) k.Label.fontSize = 12;   // two lines
                    break;
            }
        }
        static void Count(Key k, int n, bool raised)
        {
            if (k.Number == n) return;
            k.Number = n;
            k.Label.text = n < 0 || n == 255 ? "" : n.ToString();
            k.Icon.R().anchoredPosition = new Vector2(0, raised && k.Label.text != "" ? k.Size*.07f : 0);
        }
    }
}
