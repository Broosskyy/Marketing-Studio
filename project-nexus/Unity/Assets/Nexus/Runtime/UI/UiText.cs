using UnityEngine;
using UnityEngine.UI;

namespace Nexus
{
#if NEXUS_SIM   // the simulation has no font to measure
    public sealed class Label : Text { public bool Clipped => false; public int Shown => fontSize; public Rect Drawn => default; public bool Shade; }
#else
    /// <summary>
    /// Text of all screens. It follows the text size of the settings and stays inside its box: where a translation is longer than the room, the letters
    /// shrink a little (never below three quarters of the planned size). What still does not fit is reported as Clipped, the test part "texts" fails on it.
    /// </summary>
    public sealed class Label : Text
    {
        const float Least = .75f;
        static readonly UIVertex[] quad = new UIVertex[4], dark = new UIVertex[4];
        string text_; Vector2 box_; int font_, size; float scale_; bool wrap_, clipped;

        /// <summary>A dark edge around the letters, for texts in front of the world: readable on snow, sand and sky.</summary>
        public bool Shade { get => shade; set { if (shade == value) return; shade = value; SetVerticesDirty(); } }
        bool shade;

        /// <summary>Where letters were drawn, in the space of this element. For the checks.</summary>
        public Rect Drawn { get; private set; }

        /// <summary>Size of the letters that are drawn, in units of the canvas.</summary>
        public int Shown { get { Fit(); return size; } }
        public bool Clipped { get { Fit(); return clipped; } }
        int Wanted => Mathf.RoundToInt(fontSize*Access.TextScale);

        TextGenerationSettings Settings(Vector2 box, int letters)
        {
            var s = GetGenerationSettings(box);
            s.fontSize = letters;
            return s;
        }
        float Wide(int letters) => cachedTextGeneratorForLayout.GetPreferredWidth(text, Settings(Vector2.zero, letters))/pixelsPerUnit;
        float High(int letters, float width) => cachedTextGeneratorForLayout.GetPreferredHeight(text, Settings(new Vector2(width, 0), letters))/pixelsPerUnit;

        public override float preferredWidth => Wide(Wanted);
        public override float preferredHeight => High(Wanted, rectTransform.rect.width);

        void Fit()
        {
            var box = rectTransform.rect.size;
            bool wrap = horizontalOverflow == HorizontalWrapMode.Wrap;
            float k = Access.TextScale;
            if (size > 0 && (ReferenceEquals(text_, text) || text_ == text) && box_ == box && font_ == fontSize && scale_ == k && wrap_ == wrap) return;
            text_ = text; box_ = box; font_ = fontSize; scale_ = k; wrap_ = wrap;
            size = Wanted;
            clipped = false;
            if (box.x < 2 || string.IsNullOrEmpty(text)) return;      // not laid out yet
            int least = Mathf.Min(size, Mathf.Max(Mathf.CeilToInt(fontSize*Least), Mathf.Min(fontSize, 20)));
            while (true)
            {
                float over = Over(box, wrap);
                if (over <= 1.004f) return;
                if (size <= least) { clipped = true; return; }
                size = Mathf.Max(least, Mathf.Min(size-1, wrap ? size-1 : Mathf.FloorToInt(size/over)));
            }
        }
        /// <summary>How many times the text is larger than its box. The first line always counts as fitting in height.</summary>
        float Over(Vector2 box, bool wrap)
        {
            float line = size*1.2f, high = High(size, wrap ? box.x : 0);
            float k = high > line*1.5f && high > box.y+line*.3f ? high/Mathf.Max(1, box.y+line*.3f) : 1;
            return wrap ? k : Mathf.Max(k, Wide(size)/box.x);
        }

        static void Edge(VertexHelper h, float w)
        {
            for (int d = 0; d < 5; d++)
            {
                var by = d == 4 ? new Vector3(0, -w*1.5f) : new Vector3((d & 1) == 0 ? -w : w, d < 2 ? -w : w);
                for (int j = 0; j < 4; j++)
                {
                    dark[j] = quad[j];
                    dark[j].position += by;
                    dark[j].color = new Color32(4, 7, 11, (byte)(quad[j].color.a*.42f));
                }
                h.AddUIVertexQuad(dark);
            }
        }

        protected override void OnPopulateMesh(VertexHelper h)
        {
            if (!font) return;
            Fit();
            m_DisableFontTextureRebuiltCallback = true;               // the generator asks for letters while the mesh is built
            cachedTextGenerator.PopulateWithErrors(text, Settings(rectTransform.rect.size, size), gameObject);
            var verts = cachedTextGenerator.verts;
            float unit = 1/pixelsPerUnit;
            int n = verts.Count;
            h.Clear();
            Vector2 low = Vector2.one*1e9f, top = -low, shift = Vector2.zero;
            if (n > 0)
            {
                float edge = Mathf.Clamp(size*.05f, 1.3f, 2.4f);
                Vector2 first = new Vector2(verts[0].position.x, verts[0].position.y)*unit, off = PixelAdjustPoint(first)-first;
                shift = off;
                for (int i = 0; i < n; i++)
                {
                    int k = i & 3;
                    quad[k] = verts[i];
                    quad[k].position = quad[k].position*unit+(Vector3)off;
                    if (k != 3 || (quad[2].position-quad[0].position).sqrMagnitude < .01f) continue;      // a space
                    if (shade) Edge(h, edge);
                    if (!shade) h.AddUIVertexQuad(quad);
                    for (int j = 0; j < 4; j += 2) { low = Vector2.Min(low, quad[j].position); top = Vector2.Max(top, quad[j].position); }
                }
            }
            // the letters on top of all edges
            if (shade)
                for (int i = 0; i < n; i++)
                {
                    int k = i & 3;
                    quad[k] = verts[i];
                    quad[k].position = quad[k].position*unit+(Vector3)shift;
                    if (k == 3) h.AddUIVertexQuad(quad);
                }
            Drawn = top.x > low.x ? Rect.MinMaxRect(low.x, low.y, top.x, top.y) : default;
            m_DisableFontTextureRebuiltCallback = false;
        }
    }
#endif
}
