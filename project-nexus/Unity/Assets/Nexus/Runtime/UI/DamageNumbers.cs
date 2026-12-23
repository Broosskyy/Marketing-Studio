using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>
    /// Damage as figures. Hits of a fast weapon on one enemy run together in one figure that grows and holds its place beside the enemy, so numbers
    /// never pile up in front of it. Size and colour come from the strength class of the blow; the player chooses the scale or turns them off.
    /// </summary>
    public sealed class DamageNumbers : MonoBehaviour
    {
        sealed class Figure { public Text T; public ITarget On; public Vector3 At, Off; public float Age, Since, Sum, Side; public Blow Blow; public int Hits; public bool Loose; }
        static DamageNumbers me;
        static readonly List<DamageNumbers> roots = new List<DamageNumbers>();
        const int Most = 14;
        readonly List<Figure> live = new List<Figure>();
        readonly Stack<Figure> free = new Stack<Figure>();
        float side = 1;
        /// <summary>Figures on screen and hits that were counted, for tests.</summary>
        public static int Shown => me ? me.live.Count : 0;
        public static int Joined { get; private set; }
        public static float Largest { get { float m = 0; if (me) foreach (var f in me.live) m = Mathf.Max(m, f.Sum); return m; } }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() { me = null; roots.Clear(); Joined = 0; }
        /// <summary>The newest picture gets the figures: the online match draws over the normal one and gives them back when it ends.</summary>
        public static void Make(RectTransform root) => root.gameObject.AddComponent<DamageNumbers>();
        void Awake() { roots.Add(this); me = this; }
        void OnDestroy()
        {
            roots.Remove(this);
            if (me == this) me = roots.Count > 0 ? roots[roots.Count-1] : null;
        }

        public static void Add(ITarget on, Vector3 at, float v, Blow blow)
        {
            if (!me || !Settings.Numbers || v < .5f && blow != Blow.Immune) return;
            me.Put(on, at, v, blow);
        }
        void Put(ITarget on, Vector3 at, float v, Blow blow)
        {
            if (on != null)
                foreach (var f in live)
                    if (f.On == on && !f.Loose && Tally.Joins(f.Since, f.Age, f.Blow, blow))
                    {
                        f.Sum += v;
                        f.Hits++;
                        f.Since = 0;
                        f.Blow = Tally.Merge(f.Blow, blow);
                        Joined++;
                        Write(f);
                        return;
                    }
            if (live.Count >= Most) Drop(0);
            var n = free.Count > 0 ? free.Pop() : new Figure { T = Ui.Text(transform, "", 28, Ui.Cream, TextAnchor.MiddleCenter, false, true, true).At(0, 0, 0, 0, 200, 56, .5f, .5f) };
            side = -side;
            n.On = on;
            n.Side = side;
            // Beside the body, not on it.
            n.Off = on != null ? Vector3.ClampMagnitude(at-on.Center, on.Radius+.6f) : Vector3.zero;
            n.At = at;
            n.Age = n.Since = 0;
            n.Sum = v;
            n.Hits = 1;
            n.Blow = blow;
            n.Loose = false;
            n.T.gameObject.SetActive(true);
            Write(n);
            live.Add(n);
        }
        static void Write(Figure f)
        {
            f.T.text = f.Blow == Blow.Immune ? Loc.T("Immune") : Mathf.RoundToInt(f.Sum).ToString();
            f.T.fontSize = Tally.Size(f.Blow, f.Sum, Settings.NumberScale);
            f.T.color = Tone(f.Blow);
        }
        public static Color Tone(Blow b)
        {
            switch (b)
            {
                case Blow.Critical: return Ui.Amber;
                case Blow.Kill: case Blow.Broken: return Ui.Coral;
                case Blow.Shield: return Ui.Teal;
                case Blow.Armour: case Blow.Immune: case Blow.Blocked: return new Color(.72f, .76f, .80f);
                default: return Ui.Cream;
            }
        }
        void Drop(int i)
        {
            var f = live[i];
            f.T.gameObject.SetActive(false);
            f.On = null;
            free.Push(f);
            live.RemoveAt(i);
        }
        void LateUpdate()
        {
            float dt = Time.deltaTime;
            for (int i = live.Count-1; i >= 0; i--)
            {
                var f = live[i];
                f.Age += dt;
                f.Since += dt;
                if (!f.Loose && f.Since > Tally.Gap) f.Loose = true;
                if (!f.Loose && f.On != null && f.On.Alive) f.At = f.On.Center+f.Off;
                float gone = Mathf.Max(0, f.Since-Tally.Gap);
                if (gone > .55f || !Cam.View || !Cam.OnScreen(f.At, out var v)) { Drop(i); continue; }
                var r = f.T.rectTransform;
                r.anchorMin = r.anchorMax = v;
                float far = Mathf.Max(3, (f.At-Cam.Position).magnitude), body = f.On != null ? f.On.Radius : .5f;
                // The figure stands next to the outline of the body, whatever the distance.
                float beside = Mathf.Clamp(body*900/far, 22, 150);
                r.anchoredPosition = new Vector2(f.Side*beside, 18+gone*90);
                var c = f.T.color;
                c.a = Mathf.Clamp01((.55f-gone)*4);
                f.T.color = c;
                r.localScale = Vector3.one*(1+Mathf.Max(0, .10f-f.Since)*(f.Hits > 1 ? 1.6f : 4));
            }
        }
    }
}
