using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Loads and unloads the city around the hero. Ground stays; buildings come in blocks with a simple far version, trees and small props in cells.</summary>
    public sealed class Streamer
    {
        /// <summary>One thing of the layout, ready to be placed.</summary>
        public sealed class Item
        {
            public string Model, Paint;
            public Vector3 P;
            public float Yaw, Scale;
        }

        /// <summary>What a model looks like before the quality level takes something away.</summary>
        sealed class Kind
        {
            public bool Green;
            public UnityEngine.Rendering.ShadowCastingMode[] Shadow;
            public float[] Size;
        }

        sealed class Chunk
        {
            public int Tier;
            public Vector3 Center;
            public float Half;
            public bool On, Queued;
            public int Next;
            public NxModel Far;
            public readonly List<Item> Items = new List<Item>();
            public readonly List<NxModel> Live = new List<NxModel>();
        }

        const int Tall = 4;
        /// <summary>Undergrowth that may thin out. Trees stay, they are landmarks and have a trunk to hit.</summary>
        static readonly string[] green = { "grass", "bush", "flower", "ivy" };
        readonly Dictionary<string, Kind> kinds = new Dictionary<string, Kind>();
        static readonly float[] cell = { 0, 128, 96, 48, 300 };
        static readonly float[,] reach =
        {
            { 0, 210, 150, 60, 380 },
            { 0, 260, 200, 80, 450 },
            { 0, 320, 260, 110, 560 },
            { 0, 400, 330, 140, 700 },
            { 0, 520, 420, 180, 900 }
        };
        readonly Dictionary<(int, int, int), Chunk> chunks = new Dictionary<(int, int, int), Chunk>();
        readonly List<Chunk> all = new List<Chunk>();
        readonly List<Chunk> queue = new List<Chunk>();
        readonly Dictionary<string, Stack<NxModel>> pool = new Dictionary<string, Stack<NxModel>>();
        readonly Transform root, store;
        Vector3 last = new Vector3(9e5f, 0, 0);
        float scanNext;
        int refit = -1;

        public int Loaded { get; private set; }
        public int Waiting => queue.Count;

        public Streamer(Transform parent)
        {
            root = Kit.Child(parent, "Streamed");
            store = Kit.Child(parent, "Stored");
            store.gameObject.SetActive(false);
            Settings.Applied += Refit;
        }
        public void Close() => Settings.Applied -= Refit;
        void Refit() => refit = 0;

        /// <summary>
        /// Undergrowth thins out by its position, so the same bushes are missing every time and nothing changes while walking. Small things stop casting shadows.
        /// </summary>
        void Fit(NxModel m, Item i)
        {
            if (!kinds.TryGetValue(PoolKey(i.Model, i.Paint), out var k)) return;
            var p = Profiles.Now;
            bool hide = k.Green && Rank(i.P) > p.Vegetation;
            float s = i.Scale <= 0 ? 1 : i.Scale;
            for (int n = 0; n < m.parts.Length; n++)
            {
                var r = m.parts[n].renderer;
                if (!r) continue;
                if (r.forceRenderingOff != hide) r.forceRenderingOff = hide;
                var shadow = k.Size[n]*s < p.ShadowMinSize ? UnityEngine.Rendering.ShadowCastingMode.Off : k.Shadow[n];
                if (r.shadowCastingMode != shadow) r.shadowCastingMode = shadow;
            }
        }
        static float Rank(Vector3 p) => Mathf.Repeat(Mathf.Sin(p.x*12.9898f+p.z*78.233f)*43758.55f, 1);
        static Kind Learn(NxModel m, string model)
        {
            var k = new Kind { Green = Array.Exists(green, model.Contains), Shadow = new UnityEngine.Rendering.ShadowCastingMode[m.parts.Length], Size = new float[m.parts.Length] };
            for (int n = 0; n < m.parts.Length; n++)
            {
                var r = m.parts[n].renderer;
                if (!r) continue;
                var b = r.localBounds.size;
                k.Shadow[n] = r.shadowCastingMode;
                k.Size[n] = Mathf.Max(b.x, Mathf.Max(b.y, b.z));
            }
            return k;
        }

        /// <summary>For checks: share of the undergrowth that is hidden and the smallest thing that still casts a shadow.</summary>
        public (float hidden, float smallest) Tally()
        {
            int plants = 0, gone = 0;
            float least = 99;
            foreach (var c in all)
                for (int n = 0; n < c.Live.Count; n++)
                {
                    var m = c.Live[n];
                    var i = c.Items[n];
                    if (!m || !kinds.TryGetValue(PoolKey(i.Model, i.Paint), out var k)) continue;
                    for (int a = 0; a < m.parts.Length; a++)
                    {
                        var r = m.parts[a].renderer;
                        if (!r) continue;
                        if (k.Green && a == 0) { plants++; if (r.forceRenderingOff) gone++; }
                        if (r.shadowCastingMode != UnityEngine.Rendering.ShadowCastingMode.Off) least = Mathf.Min(least, k.Size[a]*(i.Scale <= 0 ? 1 : i.Scale));
                    }
                }
            return (plants > 0 ? gone/(float)plants : 0, least);
        }

        static (int, int, int) Key(int tier, Vector3 p) => (tier, Mathf.FloorToInt(p.x/cell[tier]), Mathf.FloorToInt(p.z/cell[tier]));

        public void Add(int tier, bool tall, Item item)
        {
            if (tall) tier = Tall;
            var key = Key(tier, item.P);
            if (!chunks.TryGetValue(key, out var c))
            {
                float s = cell[tier];
                c = new Chunk { Tier = tier, Half = s*.5f, Center = new Vector3((key.Item2+.5f)*s, 0, (key.Item3+.5f)*s) };
                chunks.Add(key, c);
                all.Add(c);
            }
            c.Items.Add(item);
        }

        /// <summary>Simple version of a building block, shown while the real one is not loaded.</summary>
        public void Far(string model, bool tall, int x, int z, Transform parent)
        {
            if (!chunks.TryGetValue((tall ? Tall : 1, x, z), out var c)) return;
            c.Far = Kit.Spawn("far/"+model, parent);
            c.Far.transform.localPosition = c.Center;
        }

        /// <summary>Distance from a point to the square of a chunk.</summary>
        static float Distance(Chunk c, Vector3 p)
        {
            float x = Mathf.Max(0, Mathf.Abs(p.x-c.Center.x)-c.Half);
            float z = Mathf.Max(0, Mathf.Abs(p.z-c.Center.z)-c.Half);
            return Mathf.Sqrt(x*x+z*z);
        }

        /// <summary>Call every frame. Works in small slices; only after a long jump the direct surroundings are loaded at once.</summary>
        public void Tick(Vector3 eye, Vector3 hero, float seconds)
        {
            if ((hero-last).sqrMagnitude > 90*90)
            {
                last = hero;
                Need(hero, 60);
                scanNext = 0;
            }
            last = Vector3.MoveTowards(last, hero, 90);
            scanNext -= Time.unscaledDeltaTime;
            if (scanNext <= 0)
            {
                scanNext = .3f;
                Scan(eye, hero);
            }
            float end = Time.realtimeSinceStartup+seconds;
            // Another quality level: what already stands is fitted block by block.
            for (; refit >= 0 && Time.realtimeSinceStartup < end; refit = refit+1 < all.Count ? refit+1 : -1)
            {
                if (refit >= all.Count) continue;
                var c = all[refit];
                for (int n = 0; n < c.Live.Count; n++) if (c.Live[n]) Fit(c.Live[n], c.Items[n]);
            }
            while (queue.Count > 0 && Time.realtimeSinceStartup < end)
            {
                var c = queue[queue.Count-1];
                if (!Step(c)) continue;
                queue.RemoveAt(queue.Count-1);
                c.Queued = false;
            }
        }

        /// <summary>Everything that has something solid within r metres of p is there when this returns.</summary>
        public void Need(Vector3 p, float r = 0)
        {
            foreach (var c in all)
            {
                if (c.On && c.Next >= c.Items.Count) continue;
                if (Distance(c, p) > r) continue;
                while (!Step(c)) { }
                if (c.Queued) queue.Remove(c);
                c.Queued = false;
            }
            Physics.SyncTransforms();
        }

        /// <summary>True when the building blocks at p are loaded. Cheap enough for every ground query.</summary>
        public bool Has(Vector3 p)
        {
            for (int tier = 1; tier <= Tall; tier++)
                if (chunks.TryGetValue(Key(tier, p), out var c) && (!c.On || c.Next < c.Items.Count)) return false;
            return true;
        }

        public void LoadAll(Vector3 p)
        {
            Scan(p, p);
            foreach (var c in queue)
            {
                while (!Step(c)) { }
                c.Queued = false;
            }
            queue.Clear();
            last = p;
        }

        void Scan(Vector3 eye, Vector3 hero)
        {
            int q = Mathf.Clamp(Settings.Quality, 0, 4);
            foreach (var c in all)
            {
                float d = Mathf.Min(Distance(c, eye), Distance(c, hero));
                float r = reach[q, c.Tier];
                if (!c.On && d < r)
                {
                    c.On = true;
                    c.Next = 0;
                    c.Queued = true;
                    queue.Add(c);
                }
                else if (c.On && d > r*1.12f+16) Unload(c);
            }
            if (queue.Count > 1) queue.Sort((a, b) => Order(b, hero).CompareTo(Order(a, hero)));
        }

        static float Order(Chunk c, Vector3 p) => Distance(c, p)+(c.Tier == 3 ? 60 : c.Tier == 2 ? 30 : 0);

        /// <summary>Places the next thing of a chunk. Returns true when the chunk is complete.</summary>
        bool Step(Chunk c)
        {
            c.On = true;
            if (c.Next < c.Items.Count) c.Live.Add(Place(c.Items[c.Next++], c.Tier));
            if (c.Next < c.Items.Count) return false;
            if (c.Far) c.Far.Show(false);
            return true;
        }

        static string PoolKey(string model, string paint) => string.IsNullOrEmpty(paint) ? model : model+"|"+paint;

        NxModel Place(Item i, int tier)
        {
            NxModel m;
            if (pool.TryGetValue(PoolKey(i.Model, i.Paint), out var stack) && stack.Count > 0)
            {
                m = stack.Pop();
                m.transform.SetParent(root, false);
            }
            else
            {
                m = Make(i.Model, i.Paint, root);
                if (!kinds.ContainsKey(PoolKey(i.Model, i.Paint))) kinds.Add(PoolKey(i.Model, i.Paint), Learn(m, i.Model));
                m.gameObject.name = PoolKey(m.gameObject.name, i.Paint);
                if (tier == 1 || tier == Tall) Movers.Attach(m, i.P);
            }
            Put(m.transform, i);
            Fit(m, i);
            Loaded++;
            return m;
        }

        void Unload(Chunk c)
        {
            if (c.Queued) queue.Remove(c);
            c.Queued = c.On = false;
            if (c.Far) c.Far.Show(true);
            bool keep = c.Tier == 2 || c.Tier == 3;
            for (int k = 0; k < c.Live.Count; k++)
            {
                var m = c.Live[k];
                if (!m) continue;
                Loaded--;
                string key = PoolKey(c.Items[k].Model, c.Items[k].Paint);
                if (!pool.TryGetValue(key, out var stack)) pool.Add(key, stack = new Stack<NxModel>());
                if (keep && stack.Count < 60)
                {
                    m.transform.SetParent(store, false);
                    stack.Push(m);
                }
                else UnityEngine.Object.Destroy(m.gameObject);
            }
            c.Live.Clear();
            c.Next = 0;
        }

        public static void Put(Transform t, Item i)
        {
            t.localPosition = i.P;
            t.localRotation = Quaternion.Euler(0, i.Yaw, 0);
            t.localScale = Vector3.one*(i.Scale <= 0 ? 1 : i.Scale);
        }

        /// <summary>Spawns a layout model with its colour variant and the shadow rules for plants.</summary>
        public static NxModel Make(string model, string paint, Transform parent)
        {
            var m = Kit.Spawn(model, parent, Swap(paint));
            bool grass = model.Contains("grass");
            if (!grass && !model.Contains("tree") && !model.Contains("bush")) return m;
            foreach (var r in m.GetComponentsInChildren<MeshRenderer>())
                if (grass || r.name.EndsWith("lod2")) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            return m;
        }

        /// <summary>"brick>brick_pale,slate>patina" as a material lookup.</summary>
        public static Func<string, Material> Swap(string paint)
        {
            if (string.IsNullOrEmpty(paint)) return null;
            var map = new Dictionary<string, string>();
            foreach (var s in paint.Split(','))
            {
                int k = s.IndexOf('>');
                if (k > 0) map[s.Substring(0, k)] = s.Substring(k+1);
            }
            return n => map.TryGetValue(n, out var to) ? Kit.Mat(to) : null;
        }
    }
}
