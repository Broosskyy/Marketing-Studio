using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>
    /// Attacks that begin outside the picture: the sign of the attack sits on an oval around the middle, a small wedge points to where it comes from and
    /// the ring runs out when it arrives. Same five shapes as in the world. At most five at once, the most urgent ones.
    /// </summary>
    public sealed class Threats : MonoBehaviour
    {
        sealed class Slot { public RectTransform Box; public Image Sign, Wedge, Time; }
        const int Most = 5;
        readonly Slot[] slots = new Slot[Most];
        readonly List<Telegraph.Sign> list = new List<Telegraph.Sign>();
        static readonly Sprite[] shapes = new Sprite[5];
        /// <summary>Signs shown at the edge right now, for tests.</summary>
        public static int Shown { get; private set; }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() { for (int i = 0; i < shapes.Length; i++) shapes[i] = null; Shown = 0; }

        public static Threats Make(RectTransform root)
        {
            var t = Ui.Box(root, "threats").Fill().gameObject.AddComponent<Threats>();
            for (int i = 0; i < Most; i++)
            {
                var s = t.slots[i] = new Slot { Box = Ui.Box(t.transform, "threat").At(.5f, .5f, 0, 0, 58, 58, .5f, .5f) };
                Ui.Img(s.Box, Ui.Soft, new Color(0, 0, 0, .55f)).At(.5f, .5f, 0, 0, 92, 92, .5f, .5f);
                s.Time = Ui.Img(s.Box, Ui.Ring, Color.white).At(.5f, .5f, 0, 0, 58, 58, .5f, .5f);
                s.Time.type = Image.Type.Filled;
                s.Time.fillMethod = Image.FillMethod.Radial360;
                s.Time.fillOrigin = 2;
                s.Sign = Ui.Img(s.Box, Shape(0), Color.white).At(.5f, .5f, 0, 0, 40, 40, .5f, .5f);
                s.Wedge = Ui.Glyph(s.Box, "arrow", Color.white).At(.5f, .5f, 0, 0, 26, 18, .5f, .5f);
                s.Box.gameObject.SetActive(false);
            }
            return t;
        }

        /// <summary>The same shapes as mode 26 of the effect shader, drawn once into small pictures.</summary>
        static Sprite Shape(int k)
        {
            if (shapes[k]) return shapes[k];
            const int N = 64;
            var t = new Texture2D(N, N, TextureFormat.RGBA32, false) { name = "threat_"+k, wrapMode = TextureWrapMode.Clamp };
            var px = new Color32[N*N];
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++)
                {
                    float sum = 0;
                    for (int q = 0; q < 4; q++) if (Inside(k, ((x+(q%2)*.5f+.25f)/N)*2-1, ((y+(q/2)*.5f+.25f)/N)*2-1)) sum += .25f;
                    px[y*N+x] = new Color32(255, 255, 255, (byte)(sum*255));
                }
            t.SetPixels32(px);
            t.Apply(false, true);
            return shapes[k] = Sprite.Create(t, new Rect(0, 0, N, N), new Vector2(.5f, .5f));
        }
        static bool Inside(int k, float x, float y)
        {
            float r = Mathf.Sqrt(x*x+y*y), ax = Mathf.Abs(x), ay = Mathf.Abs(y);
            switch (k)
            {
                case 0: return Mathf.Pow(ax, .55f)+Mathf.Pow(ay, .55f) < 1;
                case 1: return Mathf.Abs(r-.72f) < .12f || r < .26f;
                case 2: return Mathf.Abs(r-.82f) < .10f || r < .82f && Mathf.Repeat((x+y)*3, 1) < .42f;
                case 3: float u = Mathf.Abs(x+y)*.7071f, v = Mathf.Abs(x-y)*.7071f, lo = Mathf.Min(u, v), hi = Mathf.Max(u, v); return lo < .17f && hi > .24f && hi < .95f;
                default: float claw = Mathf.Pow(Mathf.Abs(Mathf.Cos(Mathf.Atan2(y, x)*2)), 6); return Mathf.Abs(r-.80f) < .11f || claw > .35f && r > .38f && r < .8f;
            }
        }

        void LateUpdate()
        {
            Shown = 0;
            list.Clear();
            var h = Game.Hero;
            bool on = h && !h.Dead && Cam.View && !Cam.Directing;
            if (on)
                foreach (var s in Telegraph.Live)
                    if (s.By && s.By.Alive && !Cam.OnScreen(s.From, out _) && (s.From-h.Center).sqrMagnitude < 4900) list.Add(s);
            if (list.Count > 1) list.Sort(Urgent);
            for (int i = 0; i < Most; i++)
            {
                var u = slots[i];
                bool use = i < list.Count;
                if (u.Box.gameObject.activeSelf != use) u.Box.gameObject.SetActive(use);
                if (!use) continue;
                Shown++;
                var s = list[i];
                Vector3 d = Cam.View.transform.InverseTransformDirection(s.From-h.Center);
                float a = Mathf.Atan2(d.x, d.z);   // 0 ahead, plus to the right: the same reading as the damage arrows
                u.Box.anchoredPosition = new Vector2(Mathf.Sin(a)*430, Mathf.Cos(a)*300);
                Color c = Telegraph.Tone(s.Def.Kind);
                c.a = Mathf.Clamp01(s.Age*10);
                u.Sign.sprite = Shape((int)s.Def.Kind);
                u.Sign.color = c;
                u.Time.color = new Color(c.r, c.g, c.b, c.a*.8f);
                u.Time.fillAmount = 1-Mathf.Clamp01(s.Age/s.Span);
                u.Wedge.color = c;
                u.Wedge.rectTransform.anchoredPosition = new Vector2(Mathf.Sin(a), Mathf.Cos(a))*46;
                u.Wedge.rectTransform.localRotation = Quaternion.Euler(0, 0, -a*Mathf.Rad2Deg);
                u.Box.localScale = Vector3.one*(1+Mathf.Max(0, .15f-s.Age)*3);
            }
        }
        static int Urgent(Telegraph.Sign a, Telegraph.Sign b) => (a.Span-a.Age).CompareTo(b.Span-b.Age);
    }
}
