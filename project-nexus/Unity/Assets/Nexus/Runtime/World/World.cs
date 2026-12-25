using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Loads the city from Resources/Data/layout.json and answers questions about it: anchors, paths, zones, surfaces.</summary>
    public sealed class World : MonoBehaviour
    {
        [Serializable] class Inst { public string m; public float[] p; public float yaw, s = 1; public string v; public int t; } [Serializable] class Kind { public string m; public int k; } [Serializable] class FarDef { public string n; public int t, x, z; } [Serializable] class Anch { public string name; public float[] p; public float yaw; } [Serializable] public class PathDef { public string name, kind; public bool closed; public float width; public float[] pts; [NonSerialized] public Vector3[] P; [NonSerialized] public float[] D; [NonSerialized] public float Length; } [Serializable] class Lit { public float[] p, color; public float range, intensity; } [Serializable] class ZoneDef { public string name; public float[] c, size; } [Serializable] public class SpotDef { public int k; public float[] p; public float yaw; }
        [Serializable] class Layout { public Inst[] instances; public Anch[] anchors; public PathDef[] paths; public Lit[] lights; public SpotDef[] spots; public ZoneDef[] zones; public Kind[] kinds; public FarDef[] far; }
        /// <summary>Surface of the open water where the hero is, and how far below it nobody can stand any more.</summary>
        public static float Water = Sea, Deep = 3; public const float Sea = -4.5f; public static World I; public static float Progress; public static bool Ready; static Layout data; static readonly Dictionary<string, (Vector3 p, float yaw)> anchors = new Dictionary<string, (Vector3, float)>(); static readonly Dictionary<string, PathDef> paths = new Dictionary<string, PathDef>(); public Transform City, Showroom;
        public Transform Below;
        /// <summary>Another country, far in the north of the scene. It brings its own streamer.</summary>
        public Transform Beyond;
        public Streamer Stream;
        Lamps lamps;
        public static readonly List<NxModel> Named = new List<NxModel>(); public static int Triangles;

        public static void Create(Transform root) { I = new GameObject("World").AddComponent<World>(); I.transform.SetParent(root, false); Ready = false; Progress = 0; Water = Sea; Deep = 3; Named.Clear(); }
        static Vector3 V(float[] a) => new Vector3(a[0], a[1], a[2]);
        void OnDestroy() => Stream?.Close();
        public IEnumerator Load()
        {
            var t = Resources.Load<TextAsset>("Data/layout"); if (!t) { Debug.LogError("Nexus: Data/layout is missing"); Ready = true; yield break; } data = JsonUtility.FromJson<Layout>(t.text); anchors.Clear(); foreach (var a in data.anchors) anchors[a.name] = (V(a.p), a.yaw); paths.Clear(); foreach (var p in data.paths) { p.P = new Vector3[p.pts.Length/3]; for (int i = 0; i < p.P.Length; i++) p.P[i] = new Vector3(p.pts[i*3], p.pts[i*3+1], p.pts[i*3+2]); Measure(p); paths[p.name] = p; }
            yield return Fill();
        }

        /// <summary>Ground and landmarks are placed for good, everything else goes to the streamer.</summary>
        IEnumerator Fill()
        {
            City = Kit.Child(transform, "City");
            Showroom = Kit.Child(transform, "Showroom");
            Below = Kit.Child(transform, "Below");
            Beyond = Kit.Child(transform, "Beyond");
            Beyond.gameObject.SetActive(false);
            Stream = new Streamer(transform);
            var kinds = new Dictionary<string, int>();
            foreach (var k in data.kinds ?? new Kind[0]) kinds[k.m] = k.k;
            float budget = Time.realtimeSinceStartup;
            int n = 0;
            foreach (var i in data.instances)
            {
                n++;
                var item = new Streamer.Item { Model = i.m, Paint = i.v, P = V(i.p), Yaw = i.yaw, Scale = i.s };
                bool below = i.p[0] < -1500;
                if (kinds.TryGetValue(i.m, out int tier) && tier > 0 && i.p[0] < 1500)
                {
                    Stream.Add(below ? 1 : tier, !below && i.t == 1, item);
                    continue;
                }
                var m = Streamer.Make(i.m, i.v, i.p[0] > 1500 ? Showroom : below ? Below : City);
                Streamer.Put(m.transform, item);
                if (IsNamed(i.m)) Named.Add(m);
                if (Time.realtimeSinceStartup-budget <= .03f) continue;
                Progress = n/(float)data.instances.Length*.6f;
                yield return null;
                budget = Time.realtimeSinceStartup;
            }
            foreach (var f in data.far ?? new FarDef[0]) Stream.Far(f.n, f.t == 1, f.x, f.z, City);
            Progress = .65f;
            yield return null;
            var source = new Lamps.Lamp[data.lights.Length];
            for (int i = 0; i < source.Length; i++)
            {
                var d = data.lights[i];
                source[i] = new Lamps.Lamp { P = V(d.p), C = Kit.C(d.color), Range = d.range, Power = d.intensity };
            }
            Ambience.Build();
            lamps = new Lamps(transform, source);
            Travel.Create(transform);
            Stream.LoadAll(At("start_roof"));
            Physics.SyncTransforms();
            Showroom.gameObject.SetActive(false);
            Progress = .95f;
            yield return null;
            Ready = true;
        }

        /// <summary>The city, the atelier and the halls below the ground are far apart and never needed together. On at once, off with the camera.</summary>
        void Switch(Vector3 hero, Vector3 eye)
        {
            void Set(Transform root, bool a, bool b)
            {
                if (root.gameObject.activeSelf != (a || b)) root.gameObject.SetActive(a || b);
            }
            Set(City, Mathf.Abs(hero.x) <= 1000 && hero.z < HarrenPlan.Border, Mathf.Abs(eye.x) <= 1000 && eye.z < HarrenPlan.Border);
            Set(Beyond, hero.z > HarrenPlan.Border, eye.z > HarrenPlan.Border);
            Set(Showroom, hero.x > 1000, eye.x > 1000);
            Set(Below, hero.x < -2500, eye.x < -2500);
        }

        /// <summary>Makes sure that the ground and the buildings at a position exist right now, before somebody is put there.</summary>
        public static void Prepare(Vector3 p)
        {
            if (!I || I.Stream == null) return;
            I.Switch(p, Cam.View ? Cam.Position : p);
            if (p.z > HarrenPlan.Border) { Harren.Prepare(p); return; }
            if (!I.Stream.Has(p)) I.Stream.Need(p, 3);
        }

        static readonly string[] named = { "arcade_cabinet", "portal_gate", "showroom_stage", "vending_machine", "holo_terminal", "fountain", "fold_engine", "uc_mirror", "uc_valve", "uc_platform", "uc_gate", "uc_water" };

        /// <summary>Closest permanently loaded prop of that name, for example the movable parts of the Undercroft: World.Part("uc_mirror", position).</summary>
        public static NxModel Part(string name, Vector3 near)
        {
            NxModel best = null;
            float d = 9e9f;
            foreach (var m in Named)
            {
                if (!m || m.name != name) continue;
                float x = (m.transform.position-near).sqrMagnitude;
                if (x >= d) continue;
                d = x;
                best = m;
            }
            return best;
        }

        static bool IsNamed(string model)
        {
            foreach (var n in named) if (model.EndsWith(n)) return true;
            return false;
        }

        void Update()
        {
            if (!Ready || !Cam.View) return;
            Vector3 c = Cam.Position, h = Game.Hero ? Game.Hero.transform.position : c;
            Shader.SetGlobalVector("_NxPlayer", Game.Hero ? (Vector4)h : Vector4.zero);
            Switch(h, c);
            Stream.Tick(c, h, Settings.Quality < 2 ? .0015f : .0025f);
            Look.Buried = c.x < -2500;
            lamps.Tick(Cam.View, Time.unscaledDeltaTime, Ambience.Jumped);
        }

        /// <summary>The lamp pool, for checks.</summary>
        public Lamps Lights => lamps;

        /// <summary>Position and yaw of every building made from a model.</summary>
        public static IEnumerable<(Vector3 p, float yaw)> Of(string model)
        {
            if (data == null) yield break;
            foreach (var i in data.instances) if (i.m == model) yield return (V(i.p), i.yaw);
        }

        /// <summary>Places where people sit, sell, talk and work.</summary>
        public static SpotDef[] Spots => data?.spots ?? new SpotDef[0];

        /// <summary>A country beyond the city adds its places and ways, so that everything that asks for an anchor finds them too.</summary>
        public static void Join(string name, Vector3 p, float yaw) => anchors[name] = (p, yaw);
        public static void Join(PathDef p) { Measure(p); paths[p.name] = p; }
        public static bool Has(string a) => anchors.ContainsKey(a); public static Vector3 At(string a) => anchors.TryGetValue(a, out var v) ? v.p : Vector3.zero; public static float Yaw(string a) => anchors.TryGetValue(a, out var v) ? v.yaw : 0;
        /// <summary>Anchor position dropped onto the ground.</summary>
        public static Vector3 On(string a) { var p = At(a); Prepare(p); return Kit.Ground(p, out var h, 1.5f, 6) ? h.point : p; }
        public static PathDef Path(string n) => paths.TryGetValue(n, out var p) ? p : null; public static IEnumerable<PathDef> Paths(string kind) { foreach (var p in paths.Values) if (p.kind == kind) yield return p; }
        static void Measure(PathDef p) { int n = p.P.Length; p.D = new float[n+1]; for (int i = 1; i <= n; i++) p.D[i] = p.D[i-1]+(i < n || p.closed ? Vector3.Distance(p.P[i-1], p.P[i%n]) : 0); p.Length = p.D[n]; }
        public static Vector3 Along(PathDef p, float d, out Vector3 dir) { int n = p.P.Length; if (p.closed) d = Mathf.Repeat(d, p.Length); else d = Mathf.Clamp(d, 0, p.Length-.01f); int lo = 0, hi = n; while (hi-lo > 1) { int mid = (lo+hi)/2; if (p.D[mid] <= d) lo = mid; else hi = mid; } Vector3 a = p.P[lo], b = p.P[(lo+1)%n]; if (!p.closed && lo >= n-1) { a = p.P[n-2]; b = p.P[n-1]; dir = (b-a).normalized; return b; } float seg = p.D[lo+1]-p.D[lo]; dir = (b-a).normalized; return Vector3.Lerp(a, b, seg > 0 ? (d-p.D[lo])/seg : 0); }
        public static float Nearest(PathDef p, Vector3 x) { float best = 9e9f, at = 0; int n = p.P.Length; for (int i = 0; i < (p.closed ? n : n-1); i++) { Vector3 a = p.P[i], b = p.P[(i+1)%n], ab = b-a; float t = Mathf.Clamp01(Vector3.Dot(x-a, ab)/Mathf.Max(.01f, ab.sqrMagnitude)); float d = (a+ab*t-x).sqrMagnitude; if (d < best) { best = d; at = p.D[i]+t*ab.magnitude; } } return at; }
        public static bool In(string zone, Vector3 p) { if (data == null) return false; foreach (var z in data.zones) if (z.name == zone) { var d = p-V(z.c); return Mathf.Abs(d.x) < z.size[0]*.5f && Mathf.Abs(d.y) < z.size[1]*.5f && Mathf.Abs(d.z) < z.size[2]*.5f; } return false; }
        /// <summary>Named areas from the most to the least specific.</summary>
        static readonly (string zone, string title)[] places =
        {
            ("undercroft", "Undercroft"), ("metro", "Metro, Lower Hall"), ("garage", "Parcel Garage"), ("arcade", "Lamplight Arcade"), ("market", "Harbour Market"),
            ("camp", "Cinder Camp"), ("ruin_ring", "Fold Ring"), ("waterfall", "Hollow Falls"), ("spindle_deck", "The Spindle, Launch Deck"), ("plaza", "Concord Plaza"),
            ("canal", "Lantern Canal"), ("avenue", "Meridian Avenue"), ("quay", "Old Harbour"), ("customs", "Saltgate Customs"), ("oldtown", "Lanternhill Old Town"),
            ("station", "Station Quarter"), ("harbour", "Saltgate"), ("works", "The Works"), ("tech", "Observatory Quarter"), ("gorge", "Sunder Gorge"),
            ("wild", "Tamarind Heights"), ("showroom", "Atelier"), ("voxel", "The Terraces"), ("city", "Meridian")
        };

        public static string Place(Vector3 p)
        {
            if (p.z > HarrenPlan.Border) return Harren.Place(p);
            foreach (var (zone, title) in places)
                if (In(zone, p)) return Loc.T(title);
            return Loc.T("Outskirts");
        }

        public static string SurfaceAt(RaycastHit h) { string n = h.collider.name; if (n.Contains("terrain") || n.Contains("grass") || n.Contains("cliff") || n.Contains("rock")) return "grass"; if (n.Contains("pk_") || n.Contains("bridge") || n.Contains("monorail") || n.Contains("dock") || n.Contains("rail") || h.collider.gameObject.layer == L.Vehicle) return "metal"; return "stone"; }
    }

    /// <summary>Something the player can use by pressing the interact key nearby.</summary>
    public sealed class Use
    {
        public static readonly List<Use> All = new List<Use>(); [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() { All.Clear(); Now = null; } public static Use Now; public Transform T; public Vector3 P; public float R; public Func<string> Label; public Action Do; public Func<bool> When; public Vector3 At => T ? T.TransformPoint(P) : P; public bool Gone;
        public static Use Add(Vector3 p, float r, string label, Action act, Func<bool> when = null, Transform t = null) => Add(p, r, () => label, act, when, t); public static Use Add(Vector3 p, float r, Func<string> label, Action act, Func<bool> when = null, Transform t = null) { var u = new Use { P = p, R = r, Label = label, Do = act, When = when, T = t }; All.Add(u); return u; } public void Remove() { Gone = true; All.Remove(this); if (Now == this) Now = null; }
        public static void Tick(Hero h) { Now = null; if (!h || h.Dead || h.Riding || Controls.Locked) return; float best = 9e9f; foreach (var u in All) { float d = (u.At-h.Center).magnitude; if (d > u.R || d > best || (u.When != null && !u.When())) continue; best = d; Now = u; } if (Now != null && Controls.Down("use")) { Sfx.Ui("ui_click"); Now.Do(); } }
    }

    /// <summary>Places the map and compass can show.</summary>
    public sealed class Mark { public string Id, Name, Icon; public Vector3 P; public Transform T; public Color C = Color.white; public Func<bool> Show; public Vector3 At => T ? T.position : P; public static readonly List<Mark> All = new List<Mark>(); [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() => All.Clear(); public static Mark Add(string id, string name, string icon, Vector3 p, Color c, Func<bool> show = null) { var m = new Mark { Id = id, Name = name, Icon = icon, P = p, C = c, Show = show }; All.Add(m); return m; } }

    /// <summary>Supply crate that bursts into boards and loot.</summary>
    public sealed class Crate : MonoBehaviour, ITarget
    {
        float hp = 40; NxModel m; public int Side => 2; public bool Alive => this && hp > 0; public Vector3 Center => transform.position+Vector3.up*.5f; public float Radius => .6f; public int Surface => 0; public static Crate Make(Vector3 p, float yaw, Transform parent) { var go = new GameObject("crate"); go.transform.SetParent(parent, false); go.transform.SetPositionAndRotation(p, Quaternion.Euler(0, yaw, 0)); var c = go.AddComponent<Crate>(); c.m = Kit.Spawn("city/crate", go.transform); Combat.Targets.Add(c); return c; }
        void OnDestroy() => Combat.Targets.Remove(this);
        public bool Take(Hit h) { if (hp <= 0) return false; hp -= h.Damage; Impact.Prop(this, h); if (hp > 0) { Sfx.Play("block_break", Center, .3f); return true; } Sfx.Play("crate_break", Center); Fx.Emit(Puff.Chip, Center, h.Dir+Vector3.up, .7f, 26, 7, .16f, 1.6f, new Color(.75f, .55f, .34f), .4f); Fx.Emit(Puff.Dust, Center, Vector3.up, .8f, 6, 2.5f, .7f, .9f, new Color(.8f, .72f, .6f, .6f)); foreach (var d in Loot.Roll(Game.Rng, 1, false)) Pickup.Drop(d.Id, d.N, Center, .7f); Destroy(gameObject); return true; }
    }
}
