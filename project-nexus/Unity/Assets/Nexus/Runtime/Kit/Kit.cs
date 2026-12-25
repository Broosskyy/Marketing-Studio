using System;
using System.Collections.Generic;
using UnityEngine;
using Object = UnityEngine.Object;

namespace Nexus
{
    /// <summary>Physics layers by number. No names are needed in the project settings.</summary>
    public static class L
    {
        public const int World = 0, Trigger = 2, Hero = 8, Foe = 9, Vehicle = 10, Debris = 11, Pickup = 12, Glass = 13;
        public const int Solid = 1 << World | 1 << Vehicle, Shot = 1 << World | 1 << Foe | 1 << Vehicle, Sight = 1 << World;
        public static void Setup()
        {
            for (int i = 0; i < 32; i++) { Physics.IgnoreLayerCollision(Debris, i, i != World && i != Vehicle); Physics.IgnoreLayerCollision(Pickup, i, i != World); }
            Physics.IgnoreLayerCollision(Hero, Foe, true); Physics.IgnoreLayerCollision(Foe, Foe, true);
        }
    }

    /// <summary>Loads and caches models, materials and textures, and holds small helpers used everywhere.</summary>
    public static class Kit
    {
        public static readonly int StateId = Shader.PropertyToID("_State"), RevealId = Shader.PropertyToID("_RevealColor"), ColorId = Shader.PropertyToID("_Color"), EmissionId = Shader.PropertyToID("_Emission"), SurfaceId = Shader.PropertyToID("_Surface"), DetailId = Shader.PropertyToID("_Detail"), ScrollId = Shader.PropertyToID("_Scroll"), WearId = Shader.PropertyToID("_WearColor"), ShinyAId = Shader.PropertyToID("_ShinyA"), ShinyBId = Shader.PropertyToID("_ShinyB");
        [Serializable] public class MatDef { public string name, tex, shader; public float[] color, emission, wearColor; public float tile = 1, metallic, smoothness = .4f, bump = 1, coat, glow, wear, alpha = 1, wind; public bool cutout;
            public string texNormal, texMask, texDetail, texRegion; public float[] colorA, colorB, colorC, param, extra; public float cutoff; public bool twoSided;   // character materials, see CharacterMats
        }
        [Serializable] class MatFile { public MatDef[] materials; }
        static Dictionary<string, MatDef> defs; static readonly Dictionary<string, Material> mats = new Dictionary<string, Material>(); static readonly Dictionary<string, GameObject> prefabs = new Dictionary<string, GameObject>(); static readonly Dictionary<string, Texture2D> texs = new Dictionary<string, Texture2D>(); static readonly HashSet<string> missing = new HashSet<string>();
        public static readonly List<string> Missing = new List<string>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() { defs = null; mats.Clear(); prefabs.Clear(); texs.Clear(); missing.Clear(); Missing.Clear(); }

        static void Lost(string what) { if (missing.Add(what)) { Missing.Add(what); Debug.LogWarning("Nexus: missing "+what); } }
        public static void Lack(string what) => Lost(what);

        // ---- models
        public static bool Has(string path) => Prefab(path);
        static GameObject Prefab(string path) { if (!prefabs.TryGetValue(path, out var p)) prefabs.Add(path, p = Resources.Load<GameObject>("Models/"+path)); return p; }
        public static NxModel Spawn(string path, Transform parent = null, Func<string, Material> paint = null)
        {
            var p = Prefab(path); GameObject go; if (p) go = Object.Instantiate(p, parent, false); else { Lost("model "+path); go = new GameObject(); go.transform.SetParent(parent, false); go.AddComponent<NxModel>(); }
            go.name = path.Substring(path.LastIndexOf('/')+1); return go.GetComponent<NxModel>().Paint(paint);
        }
        public static NxModel Spawn(string path, Vector3 pos, Quaternion rot, Transform parent = null) { var m = Spawn(path, parent); m.transform.SetPositionAndRotation(pos, rot); return m; }

        // ---- materials
        static void LoadDefs() { defs = new Dictionary<string, MatDef>(); var t = Resources.Load<TextAsset>("Data/materials"); if (!t) { Lost("Data/materials"); return; } foreach (var m in JsonUtility.FromJson<MatFile>(t.text).materials) defs[m.name] = m; foreach (var f in Resources.LoadAll<TextAsset>("Data/people")) foreach (var m in JsonUtility.FromJson<MatFile>(f.text).materials) defs[m.name] = m; }
        public static MatDef Def(string name) { if (defs == null) LoadDefs(); return defs.TryGetValue(name, out var d) ? d : null; }
        public static Material Mat(string name)
        {
            if (mats.TryGetValue(name, out var m) && m) return m; var d = Def(name); if (d == null) { Lost("material "+name); d = Def("default") ?? new MatDef { name = name, shader = "surface" }; } mats[name] = m = Make(d); return m;
        }
        public static Shader Sh(string n) { var s = Resources.Load<Shader>("Shaders/"+n); if (!s) { Lost("shader "+n); s = Shader.Find("Universal Render Pipeline/Lit"); } return s; }
        public static Texture2D Tex(string n) { if (!texs.TryGetValue(n, out var t)) texs.Add(n, t = Resources.Load<Texture2D>("Textures/"+n)); return t; }
        public static Color C(float[] c, float a = 1) => c != null && c.Length >= 3 ? new Color(c[0], c[1], c[2], a) : Color.white;

        public static Material Make(MatDef d)
        {
            if (d.shader == "crystal") { var c = Make(new MatDef { name = d.name, color = d.color, tex = d.tex, tile = d.tile, smoothness = d.smoothness, bump = d.bump, glow = d.glow, emission = d.emission, wearColor = d.color, alpha = d.alpha, shader = "surface" }); c.shader = Sh("Crystal"); return c; }
            if (CharacterMats.Is(d.shader)) return CharacterMats.Make(d);
            if (d.shader == "hologram" || d.shader == "glass") return Fx.Mat(d.shader == "glass" ? 9 : 8, C(d.shader == "glass" ? d.color : d.emission).linear*(d.shader == "glass" ? 1 : 1.6f), C(d.color).linear, new Vector4(d.shader == "glass" ? d.alpha : 1, 0, 0, 0));
            string sh = d.shader == "armor" || (d.shader == "surface" && d.coat >= .5f) ? "Armor" : d.shader == "foliage" ? "Foliage" : d.shader == "window" ? "Window" : d.shader == "pixel" ? "Pixel" : d.shader == "water" ? "Water" : d.shader == "ground" ? "Ground" : d.shader == "fall" ? "Fall" : "Surface";
            var m = new Material(Sh(sh)) { name = d.name, enableInstancing = true }; m.SetColor(ColorId, C(d.color)); if (sh == "Ground") { Set(m, "_MainTex", d.tex+"_map_M"); foreach (var (k, t) in new[] { ("Grass", "meadow"), ("Path", "path"), ("Cobble", "cobble"), ("Rock", "rock"), ("Field", "field") }) { Set(m, "_"+k+"A", d.tex+"_"+t+"_A"); Set(m, "_"+k+"N", d.tex+"_"+t+"_N"); } m.SetVector(ScrollId, new Vector4(0, 0, 1, 0)); m.SetVector(StateId, new Vector4(1, 0, 0, 0)); return m; } if (sh == "Fall") { m.SetColor(EmissionId, C(d.emission).linear*d.glow); return m; } if (sh == "Water") { m.SetColor("_Shallow", new Color(.16f, .52f, .48f)); return m; }
            if (!string.IsNullOrEmpty(d.tex)) { Set(m, "_MainTex", d.tex+"_A"); Set(m, "_BumpMap", d.tex+"_N"); Set(m, "_MaskMap", d.tex+"_M"); }
            float glow = d.glow > 0 ? d.glow : 1; m.SetColor(EmissionId, C(d.emission).linear*glow); m.SetColor(WearId, C(d.wearColor)); m.SetVector(SurfaceId, new Vector4(d.metallic, d.smoothness, string.IsNullOrEmpty(d.tex) ? 0 : d.bump, 1/Mathf.Max(.01f, d.tile)));
            m.SetVector(DetailId, new Vector4(d.wear, d.coat, d.wind, .4f)); m.SetVector(ScrollId, new Vector4(0, 0, d.alpha, 0)); m.SetVector(StateId, new Vector4(1, 0, 0, 0)); return m;
        }
        static void Set(Material m, string prop, string tex) { var t = Tex(tex); if (t) m.SetTexture(prop, t); else Lost("texture "+tex); }

        // ---- helpers
        public static float Damp(float a, float b, float rate, float dt) => Mathf.Lerp(a, b, 1-Mathf.Exp(-rate*dt));
        public static Vector3 Damp(Vector3 a, Vector3 b, float rate, float dt) => Vector3.Lerp(a, b, 1-Mathf.Exp(-rate*dt));
        public static Quaternion Damp(Quaternion a, Quaternion b, float rate, float dt) => Quaternion.Slerp(a, b, 1-Mathf.Exp(-rate*dt));
        public static float R(float a, float b) => UnityEngine.Random.Range(a, b);
        public static bool Chance(float p) => UnityEngine.Random.value < p;
        public static T Pick<T>(params T[] a) => a[UnityEngine.Random.Range(0, a.Length)];
        public static Vector3 Flat(Vector3 v) { v.y = 0; return v; }
        public static float Ease(float t) { t = Mathf.Clamp01(t); return t*t*(3-2*t); }
        public static float OutBack(float t) { t = Mathf.Clamp01(t)-1; return t*t*(2.2f*t+1.2f)+1; }
        public static Color Hex(string h, float intensity = 1) { ColorUtility.TryParseHtmlString(h, out var c); c = c.linear*intensity; c.a = 1; return c; }
        public static Transform Child(Transform parent, string name, Vector3 local = default) { var t = new GameObject(name).transform; t.SetParent(parent, false); t.localPosition = local; return t; }
        public static bool Ground(Vector3 p, out RaycastHit h, float up = 2, float down = 60) => Physics.Raycast(p+Vector3.up*up, Vector3.down, out h, up+down, L.Sight, QueryTriggerInteraction.Ignore);
        /// <summary>A critically damped spring with room for overshoot, used for recoil, plates and UI.</summary>
        public static void Spring(ref Vector3 x, ref Vector3 v, Vector3 target, float freq, float damp, float dt) { dt = Mathf.Min(dt, .1f); float w = freq*Mathf.PI*2; int n = Mathf.Max(1, Mathf.CeilToInt(w*dt/.35f)); dt /= n; while (n-- > 0) { v += (w*w*(target-x)-2*damp*w*v)*dt; x += v*dt; } }
        public static void Spring(ref float x, ref float v, float target, float freq, float damp, float dt) { dt = Mathf.Min(dt, .1f); float w = freq*Mathf.PI*2; int n = Mathf.Max(1, Mathf.CeilToInt(w*dt/.35f)); dt /= n; while (n-- > 0) { v += (w*w*(target-x)-2*damp*w*v)*dt; x += v*dt; } }
    }
}
