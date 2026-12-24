using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Nexus
{
    /// <summary>
    /// Fits the fixed part of the city to the quality level after it has been built: small things stop casting shadows. Streamed things are fitted by the Streamer.
    /// It only touches renderers, a few hundred per frame, and remembers how they were, so a higher level brings everything back.
    /// </summary>
    public sealed class CityTuner : MonoBehaviour
    {
        const int PerFrame = 500;

        struct Entry
        {
            public MeshRenderer R;
            public ShadowCastingMode Shadow;
            public float Size;
        }
        readonly List<Entry> all = new List<Entry>();
        readonly HashSet<int> known = new HashSet<int>();
        bool dirty;

        /// <summary>For the panel and the walkthrough: renderers and how many of them cast shadows.</summary>
        public static int Total, Casters;

        public static void Create(Transform root) => Kit.Child(root, "City tuner").gameObject.AddComponent<CityTuner>();

        void OnEnable()
        {
            Total = Casters = 0;
            Settings.Applied += Mark;
            StartCoroutine(Run());
        }
        void OnDisable() => Settings.Applied -= Mark;
        void Mark() => dirty = true;

        IEnumerator Run()
        {
            // After a training the scene is loaded again: for the first frames "ready" still speaks of the old city.
            while (!World.Ready || !World.I || !World.I.City) yield return null;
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
                all.Add(new Entry { R = r, Shadow = r.shadowCastingMode, Size = Longest(r) });
                r.motionVectorGenerationMode = r.GetComponentInParent<Rigidbody>() ? MotionVectorGenerationMode.Object : MotionVectorGenerationMode.Camera;
                if (++n%PerFrame == 0) yield return null;
            }
        }
        static float Longest(Renderer r)
        {
            var s = r.bounds.size;
            return Mathf.Max(s.x, Mathf.Max(s.y, s.z));
        }

        IEnumerator Apply()
        {
            var p = Profiles.Now;
            int casters = 0, n = 0;
            for (int i = 0; i < all.Count; i++)
            {
                var e = all[i];
                if (!e.R) continue;
                var shadow = e.Size < p.ShadowMinSize ? ShadowCastingMode.Off : e.Shadow;
                if (e.R.shadowCastingMode != shadow) e.R.shadowCastingMode = shadow;
                if (shadow != ShadowCastingMode.Off) casters++;
                if (++n%PerFrame == 0) yield return null;
            }
            Total = all.Count;
            Casters = casters;
        }
    }
}
