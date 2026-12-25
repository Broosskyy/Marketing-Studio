using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Imported model. Knows its material slots by name, so that skins are a lookup and never a new asset.</summary>
    public sealed class NxModel : MonoBehaviour
    {
        [Serializable] public class Part { public Renderer renderer; public string[] slots; }
        public Part[] parts = new Part[0]; public Transform[] nodes = new Transform[0], bones = new Transform[0];
        Dictionary<string, Transform> map; Material[] own; static readonly Material[] none = new Material[0];
        /// <summary>The private material copies made by Own().</summary>
        public Material[] Mine => own ?? none;

        public Transform Node(string n)
        {
            if (map == null) { map = new Dictionary<string, Transform>(); foreach (var t in nodes) if (t && !map.ContainsKey(t.name)) map.Add(t.name, t); }
            return map.TryGetValue(n, out var r) ? r : null;
        }
        public Transform Bone(string n) { foreach (var b in bones) if (b && b.name == n) return b; return null; }
        public Vector3 At(string n) { var t = Node(n); return t ? t.position : transform.position; }

        /// <summary>Assign materials. Resolve returns the material for a slot name, or null for the default.</summary>
        public NxModel Paint(Func<string, Material> resolve = null)
        {
            resolve = Makers.Under(name, resolve);
            foreach (var p in parts) { if (!p.renderer) continue; var m = new Material[p.slots.Length]; for (int i = 0; i < m.Length; i++) m[i] = resolve?.Invoke(p.slots[i]) ?? Kit.Mat(p.slots[i]); p.renderer.sharedMaterials = m; }
            return this;
        }
        /// <summary>Give this instance its own copies, one per distinct material, so that reveal, hit and energy can be driven.</summary>
        public Material[] Own()
        {
            Release(); var made = new Dictionary<Material, Material>();
            foreach (var p in parts) { if (!p.renderer) continue; var m = p.renderer.sharedMaterials; for (int i = 0; i < m.Length; i++) { if (!m[i]) continue; if (!made.TryGetValue(m[i], out var c)) made.Add(m[i], c = new Material(m[i])); m[i] = c; } p.renderer.sharedMaterials = m; }
            own = new Material[made.Count]; made.Values.CopyTo(own, 0); return own;
        }
        void Release(float later = 0) { if (own != null) foreach (var m in own) if (m) Destroy(m, later); own = null; }
        /// <summary>Debris is cloned from this model and goes on using its materials, so they outlive it for a while. Without a material Unity draws magenta.</summary>
        void OnDestroy() => Release(12);
        public void State(Vector4 s) { if (own != null) foreach (var m in own) if (m.HasProperty(Kit.StateId)) m.SetVector(Kit.StateId, s); }
        public void State(Vector4 s, Color reveal) { if (own != null) foreach (var m in own) if (m.HasProperty(Kit.StateId)) { m.SetVector(Kit.StateId, s); m.SetColor(Kit.RevealId, reveal); } }
        public void Show(bool on) { foreach (var p in parts) if (p.renderer) p.renderer.enabled = on; }
        /// <summary>What belongs to the hero carries a mark for the shaders as well: it is drawn thinly when the lens has no room behind it (NxOwnBody).</summary>
        public void Layer(int layer)
        {
            foreach (var t in GetComponentsInChildren<Transform>(true)) t.gameObject.layer = layer;
            foreach (var p in parts) if (p.renderer) p.renderer.renderingLayerMask = layer == L.Hero ? p.renderer.renderingLayerMask | Own_ : p.renderer.renderingLayerMask & ~Own_;
        }
        const uint Own_ = 1u << 8;
        public Bounds Bounds { get { var b = new Bounds(transform.position, Vector3.zero); bool first = true; foreach (var p in parts) if (p.renderer) { if (first) b = p.renderer.bounds; else b.Encapsulate(p.renderer.bounds); first = false; } return b; } }
    }
}
