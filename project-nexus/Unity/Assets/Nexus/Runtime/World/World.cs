using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Loads the city from Resources/Data/layout.json and answers questions about it: anchors, paths, zones, surfaces.</summary>
    public sealed class World : MonoBehaviour
    {
        [Serializable] class Inst { public string m; public float[] p; public float yaw, s = 1; } [Serializable] class Anch { public string name; public float[] p; public float yaw; } [Serializable] public class PathDef { public string name, kind; public bool closed; public float width; public float[] pts; [NonSerialized] public Vector3[] P; [NonSerialized] public float[] D; [NonSerialized] public float Length; } [Serializable] class Lit { public float[] p, color; public float range, intensity; } [Serializable] class ZoneDef { public string name; public float[] c, size; } [Serializable] class Layout { public Inst[] instances; public Anch[] anchors; public PathDef[] paths; public Lit[] lights; public ZoneDef[] zones; }
        public const float Water = -4.5f; public static World I; public static float Progress; public static bool Ready; static Layout data; static readonly Dictionary<string, (Vector3 p, float yaw)> anchors = new Dictionary<string, (Vector3, float)>(); static readonly Dictionary<string, PathDef> paths = new Dictionary<string, PathDef>(); public Transform City, Showroom; readonly List<Light> pool = new List<Light>(); float lightNext; public static readonly List<NxModel> Named = new List<NxModel>(); public static int Triangles;

        public static void Create(Transform root) { I = new GameObject("World").AddComponent<World>(); I.transform.SetParent(root, false); Ready = false; Progress = 0; Named.Clear(); }
        static Vector3 V(float[] a) => new Vector3(a[0], a[1], a[2]);
        public IEnumerator Load()
        {
            var t = Resources.Load<TextAsset>("Data/layout"); if (!t) { Debug.LogError("Nexus: Data/layout is missing"); Ready = true; yield break; } data = JsonUtility.FromJson<Layout>(t.text); anchors.Clear(); foreach (var a in data.anchors) anchors[a.name] = (V(a.p), a.yaw); paths.Clear(); foreach (var p in data.paths) { p.P = new Vector3[p.pts.Length/3]; for (int i = 0; i < p.P.Length; i++) p.P[i] = new Vector3(p.pts[i*3], p.pts[i*3+1], p.pts[i*3+2]); Measure(p); paths[p.name] = p; }
            City = Kit.Child(transform, "City"); Showroom = Kit.Child(transform, "Showroom"); float budget = Time.realtimeSinceStartup; int n = 0; foreach (var i in data.instances)
            {
                var parent = i.p[0] > 1500 ? Showroom : City; var m = Kit.Spawn(i.m, parent); m.transform.localPosition = V(i.p); m.transform.localRotation = Quaternion.Euler(0, i.yaw, 0); m.transform.localScale = Vector3.one*(i.s <= 0 ? 1 : i.s); if (i.m.EndsWith("arcade_cabinet") || i.m.EndsWith("portal_gate") || i.m.EndsWith("showroom_stage") || i.m.EndsWith("vending_machine") || i.m.EndsWith("holo_terminal") || i.m.EndsWith("bench") || i.m.EndsWith("fountain")) Named.Add(m);
                if (i.m.Contains("tree") || i.m.Contains("grass") || i.m.Contains("bush")) foreach (var r in m.GetComponentsInChildren<MeshRenderer>()) if (r.name.EndsWith("lod2") || i.m.Contains("grass")) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                n++; if (Time.realtimeSinceStartup-budget > .03f) { Progress = n/(float)data.instances.Length*.9f; yield return null; budget = Time.realtimeSinceStartup; }
            }
            for (int i = 0; i < 24; i++) { var l = Kit.Child(transform, "lamp").gameObject.AddComponent<Light>(); l.type = LightType.Point; l.shadows = LightShadows.None; l.enabled = false; pool.Add(l); } Physics.SyncTransforms(); Showroom.gameObject.SetActive(false); Progress = .95f; yield return null; Ready = true;
        }
        void Update()
        {
            if (!Ready || !Cam.View) return; Vector3 c = Cam.Position; Shader.SetGlobalVector("_NxPlayer", Game.Hero ? (Vector4)Game.Hero.transform.position : Vector4.zero); lightNext -= Time.unscaledDeltaTime; if (lightNext > 0) return; lightNext = .4f; bool far = c.x > 1000 || c.x < -1000; if (Showroom.gameObject.activeSelf != c.x > 1000) Showroom.gameObject.SetActive(c.x > 1000); if (City.gameObject.activeSelf == far) City.gameObject.SetActive(!far);
            int max = far && c.x < 0 ? 0 : new[] { 4, 8, 14, 20, 24 }[Settings.Quality]; Array.Sort(data.lights, (a, b) => (V(a.p)-c).sqrMagnitude.CompareTo((V(b.p)-c).sqrMagnitude)); for (int i = 0; i < pool.Count; i++) { bool on = i < max && i < data.lights.Length && (V(data.lights[i].p)-c).sqrMagnitude < 8100; pool[i].enabled = on; if (!on) continue; var d = data.lights[i]; pool[i].transform.position = V(d.p); pool[i].color = Kit.C(d.color); pool[i].range = d.range; bool indoor = far || d.range > 14; pool[i].intensity = d.intensity*Mathf.Lerp(indoor ? .8f : .25f, 1.6f, Look.Night); }
        }

        public static bool Has(string a) => anchors.ContainsKey(a); public static Vector3 At(string a) => anchors.TryGetValue(a, out var v) ? v.p : Vector3.zero; public static float Yaw(string a) => anchors.TryGetValue(a, out var v) ? v.yaw : 0;
        /// <summary>Anchor position dropped onto the ground.</summary>
        public static Vector3 On(string a) { var p = At(a); return Kit.Ground(p, out var h, 1.5f, 6) ? h.point : p; }
        public static PathDef Path(string n) => paths.TryGetValue(n, out var p) ? p : null; public static IEnumerable<PathDef> Paths(string kind) { foreach (var p in paths.Values) if (p.kind == kind) yield return p; }
        static void Measure(PathDef p) { int n = p.P.Length; p.D = new float[n+1]; for (int i = 1; i <= n; i++) p.D[i] = p.D[i-1]+(i < n || p.closed ? Vector3.Distance(p.P[i-1], p.P[i%n]) : 0); p.Length = p.D[n]; }
        public static Vector3 Along(PathDef p, float d, out Vector3 dir) { int n = p.P.Length; if (p.closed) d = Mathf.Repeat(d, p.Length); else d = Mathf.Clamp(d, 0, p.Length-.01f); int lo = 0, hi = n; while (hi-lo > 1) { int mid = (lo+hi)/2; if (p.D[mid] <= d) lo = mid; else hi = mid; } Vector3 a = p.P[lo], b = p.P[(lo+1)%n]; if (!p.closed && lo >= n-1) { a = p.P[n-2]; b = p.P[n-1]; dir = (b-a).normalized; return b; } float seg = p.D[lo+1]-p.D[lo]; dir = (b-a).normalized; return Vector3.Lerp(a, b, seg > 0 ? (d-p.D[lo])/seg : 0); }
        public static float Nearest(PathDef p, Vector3 x) { float best = 9e9f, at = 0; int n = p.P.Length; for (int i = 0; i < (p.closed ? n : n-1); i++) { Vector3 a = p.P[i], b = p.P[(i+1)%n], ab = b-a; float t = Mathf.Clamp01(Vector3.Dot(x-a, ab)/Mathf.Max(.01f, ab.sqrMagnitude)); float d = (a+ab*t-x).sqrMagnitude; if (d < best) { best = d; at = p.D[i]+t*ab.magnitude; } } return at; }
        public static bool In(string zone, Vector3 p) { if (data == null) return false; foreach (var z in data.zones) if (z.name == zone) { var d = p-V(z.c); return Mathf.Abs(d.x) < z.size[0]*.5f && Mathf.Abs(d.y) < z.size[1]*.5f && Mathf.Abs(d.z) < z.size[2]*.5f; } return false; }
        static readonly string[] order = { "garage", "arcade", "market", "camp", "ruin_ring", "waterfall", "spindle_deck", "plaza", "canal", "avenue", "harbour", "wild", "showroom", "voxel", "city" }; static readonly Dictionary<string, string> titles = new Dictionary<string, string> { { "garage", "Parcel Garage" }, { "arcade", "Lamplight Arcade" }, { "market", "Harbour Market" }, { "camp", "Cinder Camp" }, { "ruin_ring", "Fold Ring" }, { "waterfall", "Hollow Falls" }, { "spindle_deck", "The Spindle, Launch Deck" }, { "plaza", "Concord Plaza" }, { "canal", "Lantern Canal" }, { "avenue", "Meridian Avenue" }, { "harbour", "Old Harbour" }, { "wild", "Tamarind Heights" }, { "showroom", "Atelier" }, { "voxel", "The Terraces" }, { "city", "Meridian" } };
        public static string Place(Vector3 p) { foreach (var z in order) if (In(z, p)) return titles[z]; return "Outskirts"; }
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
        public bool Take(Hit h) { if (hp <= 0) return false; hp -= h.Damage; if (hp > 0) { Sfx.Play("block_break", Center, .4f); return true; } Sfx.Play("crate_break", Center); Fx.Emit(Puff.Chip, Center, h.Dir+Vector3.up, .7f, 26, 7, .16f, 1.6f, new Color(.75f, .55f, .34f), .4f); Fx.Emit(Puff.Dust, Center, Vector3.up, .8f, 6, 2.5f, .7f, .9f, new Color(.8f, .72f, .6f, .6f)); foreach (var d in Loot.Roll(Game.Rng, 1, false)) Pickup.Drop(d.Id, d.N, Center, .7f); Destroy(gameObject); return true; }
    }
}
