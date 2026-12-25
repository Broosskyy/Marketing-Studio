using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Harrenmark, the first country beyond the city: loads it when somebody comes near the gate on Concord Plaza, brings the hero over and back,
    /// and knows whether one is there. What happens in the country is in the other files of this folder.
    /// </summary>
    public sealed partial class Harren : MonoBehaviour
    {
        public static Harren I { get; private set; }
        /// <summary>Is the hero in Harrenmark?</summary>
        public static bool Inside => I && Game.Hero && Game.Hero.transform.position.z > HarrenPlan.Border;
        /// <summary>Is a crossing under way?</summary>
        public static bool Crossing => I && I.crossing;
        public static bool Ready => I && I.ready;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Forget() => I = null;

        /// <summary>From the metres of the country into the scene.</summary>
        public static readonly Vector3 Origin = new Vector3(HarrenPlan.X, HarrenPlan.Y, HarrenPlan.Z);
        public static Vector3 Out(float x, float y, float z) => new Vector3(x, y, z)+Origin;
        public static Vector3 At(string anchor) => World.At(HarrenPlan.Prefix+anchor);
        public static Vector3 On(string anchor) => World.On(HarrenPlan.Prefix+anchor);
        public static float Yaw(string anchor) => World.Yaw(HarrenPlan.Prefix+anchor);
        /// <summary>Something big is going on: titles of places and levels stay out of the picture.</summary>
        public static bool Tense => Nexus.Battle.I && Nexus.Battle.I.Active || BridgeToll.Now;
        public static bool Has(string anchor) => World.Has(HarrenPlan.Prefix+anchor);

        [Serializable] class Inst { public string m; public float[] p; public float yaw, s = 1; public string v; public int t; }
        [Serializable] class Kind { public string m; public int k; }
        [Serializable] class FarDef { public string n; public int t, x, z; }
        [Serializable] class Anch { public string name; public float[] p; public float yaw; }
        [Serializable] class PathIn { public string name, kind; public bool closed; public float width; public float[] pts; }
        [Serializable] class Lit { public float[] p, color; public float range, intensity; }
        [Serializable] class Layout { public Inst[] instances; public Anch[] anchors; public PathIn[] paths; public Lit[] lights; public World.SpotDef[] spots; public Kind[] kinds; public FarDef[] far; }

        Transform root;
        /// <summary>Streams the houses, trees and small things in the metres of the country.</summary>
        public Streamer Stream { get; private set; }
        Lamps lamps;
        bool ready, loading, crossing;
        /// <summary>Longest frame of the last loading and of the last crossing in milliseconds, for tests.</summary>
        public float LoadWorst { get; private set; }
        public float CrossWorst { get; private set; }
        public Transform Root => root;

        public static void Create(Transform parent)
        {
            I = new GameObject("Harren").AddComponent<Harren>(); I.gameObject.AddComponent<HarrenPlaza>();
            I.transform.SetParent(parent, false);
            I.Gate();
        }
        void OnDestroy() => Stream?.Close();

        // ---------------------------------------------------------------- loading
        /// <summary>Begin to get the country ready. Safe to call every frame.</summary>
        public void Wake() { if (!ready && !loading) { loading = true; StartCoroutine(Load()); } }

        static Vector3 V(float[] a) => new Vector3(a[0], a[1], a[2]);
        IEnumerator Load()
        {
            LoadWorst = 0;
            root = World.I.Beyond;
            var ask = Resources.LoadAsync<TextAsset>("Data/harren");
            while (!ask.isDone) yield return null;
            var text = ask.asset as TextAsset;
            Layout data = null;
            if (text)
            {
                // The table is large. Read beside the game, so that nobody notices.
                string json = text.text;
                var task = System.Threading.Tasks.Task.Run(() => JsonUtility.FromJson<Layout>(json));
                while (!task.IsCompleted) yield return null;
                if (task.IsFaulted) Debug.LogError("Nexus: Data/harren cannot be read ("+task.Exception?.InnerException?.Message+")"); else data = task.Result;
            }
            foreach (var a in HarrenPlan.Anchors) World.Join(HarrenPlan.Prefix+a.Name, Out(a.X, HarrenPlan.Height(a.X, a.Z), a.Z), a.Yaw);
            foreach (var a in data?.anchors ?? new Anch[0]) World.Join(HarrenPlan.Prefix+a.name, V(a.p)+Origin, a.yaw);
            foreach (var p in data?.paths ?? new PathIn[0]) Add(p.name, p.kind, p.closed, p.width, p.pts);
            Stream = new Streamer(root);
            root.localPosition = Origin;
            float began = Time.realtimeSinceStartup;
            bool Late() => Time.realtimeSinceStartup-began > .006f;
            IEnumerator Breath() { yield return null; LoadWorst = Mathf.Max(LoadWorst, Time.unscaledDeltaTime*1000); began = Time.realtimeSinceStartup; }
            if (data?.instances != null && data.instances.Length > 0)
            {
                var kinds = new Dictionary<string, int>();
                foreach (var k in data.kinds ?? new Kind[0]) kinds[k.m] = k.k;
                foreach (var i in data.instances)
                {
                    var item = new Streamer.Item { Model = i.m, Paint = i.v, P = V(i.p), Yaw = i.yaw, Scale = i.s };
                    if (kinds.TryGetValue(i.m, out int tier) && tier > 0) { Stream.Add(tier, i.t == 1, item); continue; }
                    Streamer.Put(Streamer.Make(i.m, i.v, root).transform, item);
                    if (Late()) yield return Breath();
                }
                foreach (var f in data.far ?? new FarDef[0]) { Stream.Far(f.n, f.t == 1, f.x, f.z, root); if (Late()) yield return Breath(); }
            }
            else yield return Plain();
            yield return Fields();
            var lights = data?.lights ?? new Lit[0];
            var source = new Lamps.Lamp[lights.Length];
            for (int i = 0; i < source.Length; i++) source[i] = new Lamps.Lamp { P = V(lights[i].p)+Origin, C = Kit.C(lights[i].color), Range = lights[i].range, Power = lights[i].intensity };
            if (source.Length > 0) lamps = new Lamps(transform, source);
            spots = data?.spots ?? new World.SpotDef[0];
            foreach (var s in spots) { s.p[0] += Origin.x; s.p[1] += Origin.y; s.p[2] += Origin.z; }
            Physics.SyncTransforms();
            yield return null;
            Furnish();
            ready = true;
            loading = false;
        }
        World.SpotDef[] spots = new World.SpotDef[0];
        void Add(string name, string kind, bool closed, float width, float[] pts)
        {
            var d = new World.PathDef { name = HarrenPlan.Prefix+name, kind = HarrenPlan.Prefix+(string.IsNullOrEmpty(kind) ? name.Split('_')[0] : kind), closed = closed, width = width <= 0 ? 1 : width, pts = pts, P = new Vector3[pts.Length/3] };
            for (int i = 0; i < d.P.Length; i++) d.P[i] = Out(pts[i*3], pts[i*3+1], pts[i*3+2]);
            World.Join(d);
        }

        /// <summary>The ground and the houses around a point are there when this returns.</summary>
        public static void Prepare(Vector3 p)
        {
            if (!I || !I.ready) return;
            Vector3 l = p-Origin;
            if (!I.Stream.Has(l)) I.Stream.Need(l, 3);
        }

        /// <summary>Name of the place, for the display and the map.</summary>
        public static string Place(Vector3 p)
        {
            Vector3 l = p-Origin;
            return Loc.T(HarrenPlan.Name(l.x, l.z, near));
        }
        static readonly Func<string, (float x, float z)> near = a => { var v = At(a)-Origin; return (v.x, v.z); };

        // ---------------------------------------------------------------- every frame
        void Update()
        {
            var h = Game.Hero;
            if (!h || !World.Ready || !Cam.View) return;
            Threshold(h);
            if (!Inside) { if (was) Left(); return; }
            if (!was) Arrived();
            Vector3 eye = Cam.Position;
            Stream.Tick(eye-Origin, h.transform.position-Origin, Settings.Quality < 2 ? .0015f : .0025f);
            lamps?.Tick(Cam.View, Time.unscaledDeltaTime, false);
            if (Game.State == Mode.Play) Live(h, Time.deltaTime);
        }
        bool was;
        /// <summary>However one came in: over the gate, from the map or out of a save.</summary>
        void Arrived()
        {
            was = true;
            World.Water = HarrenPlan.Water;
            World.Deep = HarrenPlan.Deep;
            Climate.Set("harrenmark", 0);
            Keep(true);
            Enter();
        }
        void Left()
        {
            was = false;
            World.Water = World.Sea;
            World.Deep = 3;
            Climate.Set("meridian", 0);
            Keep(false);
            Exit();
        }
        /// <summary>The save remembers which side of the gate one is on.</summary>
        static void Keep(bool inside) => Records.Set("hm_inside", inside ? 1 : 0);

        // hooks for the other files
        partial void Enter();
        partial void Exit();
        partial void Furnish();
        partial void Live(Hero h, float dt);
    }

    /// <summary>Small numbers in the save that may go up and down, next to the records that only rise.</summary>
    static class Records
    {
        public static int Get(string key) { foreach (var r in Game.Profile.Data.records) if (r.k == key) return (int)r.v; return 0; }
        public static void Set(string key, int v)
        {
            var l = Game.Profile.Data.records;
            foreach (var r in l) if (r.k == key) { r.v = v; return; }
            l.Add(new Num { k = key, v = v });
        }
    }
}
