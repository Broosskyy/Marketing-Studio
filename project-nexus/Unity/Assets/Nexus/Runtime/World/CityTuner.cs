using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Nexus
{
    /// <summary>
    /// Fits the city to the quality level after it has been built: small things stop casting shadows, part of the undergrowth disappears.
    /// It only touches renderers, a few hundred per frame, and remembers how they were, so a higher level brings everything back.
    /// </summary>
    public sealed class CityTuner : MonoBehaviour
    {
        const int PerFrame = 500;
        static readonly string[] green = { "grass", "bush", "fern", "flower", "reed", "ivy", "shrub" };

        struct Entry
        {
            public MeshRenderer R;
            public ShadowCastingMode Shadow;
            public float Size, Rank;
            public bool Green;
        }
        readonly List<Entry> all = new List<Entry>();
        readonly HashSet<int> known = new HashSet<int>();
        bool dirty;

        /// <summary>For the panel and the walkthrough: renderers, how many are hidden, how many cast shadows.</summary>
        public static int Total, Hidden, Casters;

        public static void Create(Transform root) => Kit.Child(root, "City tuner").gameObject.AddComponent<CityTuner>();

        void OnEnable()
        {
            Total = Hidden = Casters = 0;
            Settings.Applied += Mark;
            StartCoroutine(Run());
        }
        void OnDisable() => Settings.Applied -= Mark;
        void Mark() => dirty = true;

        IEnumerator Run()
        {
            while (!World.Ready) yield return null;
            float tier = -1;
            while (true)
            {
                // Districts may arrive later, so the city is looked through again now and then. Known renderers cost nothing.
                yield return Collect();
                if (dirty || tier != Settings.Level || all.Count != Total)
                {
                    dirty = false;
                    tier = Settings.Level;
                    yield return Apply();
                }
                for (float t = 0; t < 15 && !dirty; t += Time.unscaledDeltaTime) yield return null;
            }
        }

        IEnumerator Collect()
        {
            var found = World.I.City.GetComponentsInChildren<MeshRenderer>(true);
            if (found.Length == known.Count) yield break;
            all.RemoveAll(e => !e.R);
            int n = 0;
            foreach (var r in found)
            {
                if (!r || !known.Add(r.GetInstanceID())) continue;
                Vector3 p = r.transform.position;
                float rank = Mathf.Repeat(Mathf.Sin(p.x*12.9898f+p.z*78.233f)*43758.55f, 1);
                all.Add(new Entry { R = r, Shadow = r.shadowCastingMode, Size = Longest(r), Rank = rank, Green = IsGreen(r.transform) });
                r.motionVectorGenerationMode = r.GetComponentInParent<Rigidbody>() ? MotionVectorGenerationMode.Object : MotionVectorGenerationMode.Camera;
                if (++n%PerFrame == 0) yield return null;
            }
        }
        static float Longest(Renderer r)
        {
            var s = r.bounds.size;
            return Mathf.Max(s.x, Mathf.Max(s.y, s.z));
        }
        static bool IsGreen(Transform t)
        {
            for (int up = 0; up < 5 && t && t != World.I.City; up++, t = t.parent)
                foreach (string g in green) if (t.name.Contains(g)) return true;
            return false;
        }

        IEnumerator Apply()
        {
            var p = Profiles.Now;
            int hidden = 0, casters = 0, n = 0;
            for (int i = 0; i < all.Count; i++)
            {
                var e = all[i];
                if (!e.R) continue;
                bool hide = e.Green && e.Rank > p.Vegetation;
                if (e.R.forceRenderingOff != hide) e.R.forceRenderingOff = hide;
                var shadow = e.Size < p.ShadowMinSize ? ShadowCastingMode.Off : e.Shadow;
                if (e.R.shadowCastingMode != shadow) e.R.shadowCastingMode = shadow;
                if (hide) hidden++;
                else if (shadow != ShadowCastingMode.Off) casters++;
                if (++n%PerFrame == 0) yield return null;
            }
            Total = all.Count;
            Hidden = hidden;
            Casters = casters;
        }
    }
}
