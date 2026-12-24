#if !NEXUS_SIM
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Nexus
{
    /// <summary>
    /// How deep the weapon in hand stands in the figure as it is drawn. The models of the game cannot be read by scripts, so the points come back from the buffers of the graphics card.
    /// A measurement that finds nothing proves nothing: Sees() pushes the weapon into the chest first and wants that to be found.
    /// </summary>
    public sealed partial class Walkthrough
    {
        readonly Dictionary<Vector3Int, List<(Vector3 p, Vector3 n)>> skin = new Dictionary<Vector3Int, List<(Vector3, Vector3)>>();
        readonly Dictionary<Mesh, (Vector3[] p, Vector3[] n)> shapes = new Dictionary<Mesh, (Vector3[], Vector3[])>();
        const float Cell = .04f;
        int skinPoints, gunPoints;

        /// <summary>Points and directions of a model, read once.</summary>
        (Vector3[] p, Vector3[] n) Shape(Mesh m)
        {
            if (shapes.TryGetValue(m, out var s)) return s;
            if (m.isReadable) s = (m.vertices, m.normals);
            else s = (Pull(m, VertexAttribute.Position), Pull(m, VertexAttribute.Normal));
            return shapes[m] = s;
        }
        static Vector3[] Pull(Mesh m, VertexAttribute a)
        {
            if (!m.HasVertexAttribute(a)) return new Vector3[0];
            using (var b = m.GetVertexBuffer(m.GetVertexAttributeStream(a))) return Pull(b, m.GetVertexAttributeOffset(a), m.GetVertexAttributeFormat(a));
        }
        static Vector3[] Pull(GraphicsBuffer b, int at, VertexAttributeFormat f)
        {
            var raw = new byte[b.count*b.stride];
            b.GetData(raw);
            var r = new Vector3[b.count];
            for (int i = 0; i < r.Length; i++)
            {
                int o = i*b.stride+at;
                for (int k = 0; k < 3; k++)
                    r[i][k] = f == VertexAttributeFormat.Float32 ? System.BitConverter.ToSingle(raw, o+k*4)
                        : f == VertexAttributeFormat.Float16 ? Mathf.HalfToFloat(System.BitConverter.ToUInt16(raw, o+k*2))
                        : f == VertexAttributeFormat.SNorm16 ? System.BitConverter.ToInt16(raw, o+k*2)/32767f
                        : f == VertexAttributeFormat.SNorm8 ? (sbyte)raw[o+k]/127f : 0;
            }
            return r;
        }

        static Vector3Int CellOf(Vector3 p) => new Vector3Int(Mathf.FloorToInt(p.x/Cell), Mathf.FloorToInt(p.y/Cell), Mathf.FloorToInt(p.z/Cell));
        /// <summary>The surface of the figure as it stands. Both hands are left out, they are meant to touch.</summary>
        void Skin(Rig rig)
        {
            skin.Clear();
            skinPoints = 0;
            Vector3 a = rig.HandR.position, b = rig.HandL.position;
            foreach (var r in rig.GetComponentsInChildren<Renderer>())
            {
                if (!r.enabled || r.GetComponentInParent<NxModel>() is NxModel own && Weapon_(rig, own) || r.name.Contains("lod") || r.name.StartsWith("layer")) continue;
                Vector3[] p, n;
                Matrix4x4 m;
                if (r is SkinnedMeshRenderer s)
                {
                    if (!s.sharedMesh) continue;
                    using (var v = s.GetVertexBuffer())
                    {
                        if (v == null) continue;
                        // what the skinning wrote: place, direction, tangent, relative to the root bone and already in the size of the world
                        p = Pull(v, 0, VertexAttributeFormat.Float32);
                        n = Pull(v, 12, VertexAttributeFormat.Float32);
                    }
                    var root = s.rootBone ? s.rootBone : s.transform;
                    m = Matrix4x4.TRS(root.position, root.rotation, Vector3.one);
                }
                else if (r is MeshRenderer && r.GetComponent<MeshFilter>() is MeshFilter f && f.sharedMesh) { (p, n) = Shape(f.sharedMesh); m = r.transform.localToWorldMatrix; }
                else continue;
                if (n.Length != p.Length) continue;
                for (int i = 0; i < p.Length; i++)
                {
                    Vector3 w = m.MultiplyPoint3x4(p[i]);
                    if ((w-a).sqrMagnitude < .0225f || (w-b).sqrMagnitude < .0225f) continue;
                    var k = CellOf(w);
                    if (!skin.TryGetValue(k, out var l)) skin[k] = l = new List<(Vector3, Vector3)>();
                    l.Add((w, m.MultiplyVector(n[i]).normalized));
                    skinPoints++;
                }
            }
        }
        /// <summary>Points of the weapon in hand against that surface, in millimetres. Below zero: could not be measured, because the figure is not drawn.</summary>
        void Deep(Rig rig, out float deep, out string where)
        {
            deep = 0;
            where = "";
            gunPoints = 0;
            var main = rig.Grip.Main;
            if (main == null || !main.M || !main.M.gameObject.activeInHierarchy) return;
            Skin(rig);
            if (skinPoints < 1000) { deep = -1; return; }
            foreach (var r in main.M.GetComponentsInChildren<MeshRenderer>())
            {
                var f = r.GetComponent<MeshFilter>();
                if (!r.enabled || !f || !f.sharedMesh || r.name.Contains("lod")) continue;
                var v = Shape(f.sharedMesh).p;
                var m = r.transform.localToWorldMatrix;
                for (int i = 0; i < v.Length; i += 2)
                {
                    Vector3 p = m.MultiplyPoint3x4(v[i]);
                    var k = CellOf(p);
                    float best = Cell*Cell*1.5f, side = 0;
                    gunPoints++;
                    for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++)
                        if (skin.TryGetValue(k+new Vector3Int(x, y, z), out var l)) foreach (var q in l) { Vector3 d = p-q.p; float e = d.sqrMagnitude; if (e < best) { best = e; side = Vector3.Dot(d, q.n); } }
                    if (-side*1000 <= deep) continue;
                    deep = -side*1000;
                    Vector3 o = rig.Chest.InverseTransformPoint(p);
                    where = $"{r.name} at {o.x*100:0} {o.y*100:0} {o.z*100:0} cm from the chest";
                }
            }
        }
        /// <summary>The drawn skin is one frame older than the bones. Hold the figure still until it has caught up, also where a scope hides it.</summary>
        IEnumerator Still()
        {
            Freeze(true);
            yield return new WaitForEndOfFrame();
        }
        void Shown(ScriptableRenderContext c, Camera cam) { if (Game.Hero) Game.Hero.Fade(false); }
        /// <summary>The proof that the measurement sees at all.</summary>
        void Sees(Rig rig, string body)
        {
            var m = rig.Grip.Main;
            if (m == null || !m.M) { Check($"depth on {body}: no weapon in hand", false); return; }
            var t = m.M.transform;
            Vector3 p = t.position;
            t.position = rig.Chest.position+(p-t.TransformPoint(new Vector3(m.D.Middle.x, m.D.Middle.y, m.D.Middle.z)));
            Deep(rig, out float deep, out _);
            t.position = p;
            Check($"depth on {body} is really measured: {skinPoints} points of the figure, {gunPoints} of the weapon, pushed into the chest it reads {N(deep)} mm", deep > 25 && skinPoints > 1000 && gunPoints > 100);
        }
    }
}
#endif
