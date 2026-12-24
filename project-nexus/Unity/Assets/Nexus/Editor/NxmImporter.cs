using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.AssetImporters;
using UnityEngine;
using UnityEngine.Rendering;

namespace Nexus.EditorTools
{
    /// <summary>Imports the models written by Art/nx.py: a prefab with one child per node, LOD group, colliders and material slot names.</summary>
    [ScriptedImporter(5, "nxm")]
    public class NxmImporter : ScriptedImporter
    {
        [Serializable] class Node { public string name; public int parent; public float[] p, r; public int mesh = -1, lod = -1; public string collider; }
        [Serializable] class Sub { public string mat; public int first, count; }
        [Serializable] class Shape { public string name; public int count, offset; }
        [Serializable] class MeshInfo { public string name; public int verts, indices, offset; public bool skinned; public Sub[] subs; public Shape[] shapes; }
        [Serializable] class Bone { public string name; public int parent; public float[] p; }
        [Serializable] class Head { public int version; public string name; public Node[] nodes; public MeshInfo[] meshes; public Bone[] bones; }

        public override void OnImportAsset(AssetImportContext ctx)
        {
            var file = Plain(File.ReadAllBytes(ctx.assetPath)); if (file.Length < 8 || Encoding.ASCII.GetString(file, 0, 4) != "NXM1") { ctx.LogImportError("Not an NXM file"); return; }
            int hl = BitConverter.ToInt32(file, 4), start = 8+hl; var head = JsonUtility.FromJson<Head>(Encoding.UTF8.GetString(file, 8, hl));
            var root = new GameObject(head.name); var model = root.AddComponent<NxModel>();

            Transform[] bones = null; Matrix4x4[] binds = null;
            if (head.bones != null && head.bones.Length > 0)
            {
                bones = new Transform[head.bones.Length]; binds = new Matrix4x4[bones.Length];
                for (int i = 0; i < bones.Length; i++) { var b = head.bones[i]; var t = new GameObject(b.name).transform; t.SetParent(b.parent < 0 ? root.transform : bones[b.parent], false); t.position = V(b.p); bones[i] = t; binds[i] = t.worldToLocalMatrix; }
                model.bones = bones;
            }

            var nodes = new Transform[head.nodes.Length]; var parts = new List<NxModel.Part>(); var lods = new List<Renderer>[3];
            for (int i = 0; i < nodes.Length; i++)
            {
                var n = head.nodes[i]; var go = new GameObject(n.name); nodes[i] = go.transform; go.transform.SetParent(n.parent < 0 ? root.transform : nodes[n.parent], false); go.transform.localPosition = V(n.p); go.transform.localRotation = new Quaternion(n.r[0], n.r[1], n.r[2], n.r[3]);
                if (n.mesh < 0) continue; var info = head.meshes[n.mesh]; bool hidden = n.name.StartsWith("col_"); var mesh = Read(file, start, info, hidden || info.skinned ? Vector3.zero : Quaternion.Inverse(go.transform.rotation)*Vector3.up); mesh.name = n.name;
                if (n.collider == "box") { var c = go.AddComponent<BoxCollider>(); c.center = mesh.bounds.center; c.size = mesh.bounds.size; }
                else if (n.collider == "mesh" || n.collider == "convex" || hidden) { var c = go.AddComponent<MeshCollider>(); c.convex = n.collider == "convex"; c.sharedMesh = mesh; }
                ctx.AddObjectToAsset("mesh_"+i, mesh); if (hidden) continue;
                Renderer r; if (info.skinned && bones != null) { mesh.bindposes = binds; var s = go.AddComponent<SkinnedMeshRenderer>(); s.sharedMesh = mesh; s.bones = bones; s.rootBone = bones[0]; var bb = mesh.bounds; bb.center = bones[0].InverseTransformPoint(bb.center); bb.Expand(.8f); s.localBounds = bb; s.quality = SkinQuality.Bone4; r = s; }
                else { go.AddComponent<MeshFilter>().sharedMesh = mesh; r = go.AddComponent<MeshRenderer>(); }
                r.sharedMaterials = new Material[info.subs.Length]; parts.Add(new NxModel.Part { renderer = r, slots = info.subs.Select(s => s.mat).ToArray() });
                if (n.lod >= 0) (lods[n.lod] = lods[n.lod] ?? new List<Renderer>()).Add(r);
                Readable(mesh, n.collider == "mesh" || n.collider == "convex" || hidden);
            }
            model.parts = parts.ToArray(); model.nodes = nodes;
            if (lods[1] != null || lods[2] != null)
            {
                var g = root.AddComponent<LODGroup>(); var l = new List<LOD>(); var screen = new[] { .30f, .085f, .006f }; int last = lods[2] != null ? 2 : 1;
                for (int i = 0; i <= last; i++) if (lods[i] != null) l.Add(new LOD(i == last ? .006f : screen[i], lods[i].ToArray())); g.SetLODs(l.ToArray()); g.RecalculateBounds();
            }
            ctx.AddObjectToAsset("root", root); ctx.SetMainObject(root);
        }

        /// <summary>NXM2 files hold the same body as NXM1, split into byte planes and deflated. Returns the NXM1 form.</summary>
        public static byte[] Plain(byte[] f)
        {
            if (f.Length < 16 || f[3] != (byte)'2') return f; int hl = BitConverter.ToInt32(f, 4), size = BitConverter.ToInt32(f, 8), n = size/4; var r = new byte[8+hl+size]; f[3] = (byte)'1'; Buffer.BlockCopy(f, 0, r, 0, 8); f[3] = (byte)'2'; Buffer.BlockCopy(f, 16, r, 8, hl); var a = new byte[size];
            using (var s = new System.IO.Compression.DeflateStream(new MemoryStream(f, 16+hl, f.Length-16-hl), System.IO.Compression.CompressionMode.Decompress)) { int at = 0, k; while (at < size && (k = s.Read(a, at, size-at)) > 0) at += k; }
            for (int i = 0, o = 8+hl; i < n; i++) for (int k = 0; k < 4; k++) r[o++] = a[k*n+i]; return r;
        }
        static Vector3 V(float[] p) => new Vector3(p[0], p[1], p[2]);
        static void Readable(Mesh m, bool on) { var so = new SerializedObject(m); var p = so.FindProperty("m_IsReadable"); if (p != null) { p.boolValue = on; so.ApplyModifiedPropertiesWithoutUndo(); } }

        static Mesh Read(byte[] file, int start, MeshInfo info, Vector3 up)
        {
            int n = info.verts, at = start+info.offset; float[] F(int count) { var a = new float[count]; Buffer.BlockCopy(file, at, a, 0, count*4); at += count*4; return a; }
            var p = F(n*3); var nr = F(n*3); var uv = F(n*2); var pos = new Vector3[n]; var nrm = new Vector3[n]; var tex = new Vector2[n]; var col = new Color32[n];
            for (int i = 0; i < n; i++) { pos[i] = new Vector3(p[i*3], p[i*3+1], p[i*3+2]); nrm[i] = new Vector3(nr[i*3], nr[i*3+1], nr[i*3+2]); tex[i] = new Vector2(uv[i*2], uv[i*2+1]); col[i] = new Color32(file[at+i*4], file[at+i*4+1], file[at+i*4+2], file[at+i*4+3]); }
            at += n*4; BoneWeight[] w = null;
            if (info.skinned)
            {
                int ib = at; at += n*4; var f = F(n*4); w = new BoneWeight[n];
                for (int i = 0; i < n; i++)
                {
                    var k = new (int b, float w)[4]; float sum = 0; for (int j = 0; j < 4; j++) { k[j] = (file[ib+i*4+j], f[i*4+j]); sum += k[j].w; } Array.Sort(k, (a, b) => b.w.CompareTo(a.w)); if (sum < 1e-6f) { sum = 1; k[0].w = 1; }
                    w[i] = new BoneWeight { boneIndex0 = k[0].b, boneIndex1 = k[1].b, boneIndex2 = k[2].b, boneIndex3 = k[3].b, weight0 = k[0].w/sum, weight1 = k[1].w/sum, weight2 = k[2].w/sum, weight3 = k[3].w/sum };
                }
            }
            var idx = new int[info.indices]; Buffer.BlockCopy(file, at, idx, 0, idx.Length*4); if (up != Vector3.zero) Shade.Floors(pos, nrm, col, idx, up);
            var m = new Mesh { indexFormat = n > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16, vertices = pos, normals = nrm, uv = tex, colors32 = col, subMeshCount = info.subs.Length }; if (w != null) m.boneWeights = w;
            for (int s = 0; s < info.subs.Length; s++) { var part = new int[info.subs[s].count]; Array.Copy(idx, info.subs[s].first, part, 0, part.Length); m.SetTriangles(part, s, false); }
            m.RecalculateBounds(); m.RecalculateTangents(); if (info.shapes == null || info.shapes.Length == 0) { m.Optimize(); return m; }
            // Facial expressions. The vertex order has to stay as written, so only the index order is optimised.
            m.OptimizeIndexBuffers();
            foreach (var s in info.shapes) { at = start+s.offset; var hit = new int[s.count]; Buffer.BlockCopy(file, at, hit, 0, s.count*4); at += s.count*4; var a = F(s.count*3); var b = F(s.count*3); var dp = new Vector3[n]; var dn = new Vector3[n]; for (int i = 0; i < s.count; i++) { dp[hit[i]] = new Vector3(a[i*3], a[i*3+1], a[i*3+2]); dn[hit[i]] = new Vector3(b[i*3], b[i*3+1], b[i*3+2]); } m.AddBlendShapeFrame(s.name, 100, dp, dn, null); }
            return m;
        }
    }

    /// <summary>
    /// The shade in the red vertex colour is baked at the corners only. A wide floor whose corners all end inside a kerb or a wall
    /// gets no light at any corner and turns black from edge to edge. Such floors take the shade of an open floor instead.
    /// Art/nx.py does the same for new exports; this covers the files that were written before.
    /// </summary>
    public static class Shade
    {
        public const byte Dark = 60, Open = 214;
        public const float Area = 2, Width = 1.2f;
        /// <summary>Returns the number of repaired triangles.</summary>
        public static int Floors(Vector3[] pos, Vector3[] nrm, Color32[] col, int[] idx, Vector3 up)
        {
            var hit = new HashSet<int>(); int n = 0;
            for (int i = 0; i+2 < idx.Length; i += 3)
            {
                int a = idx[i], b = idx[i+1], c = idx[i+2];
                if (col[a].r >= Dark || col[b].r >= Dark || col[c].r >= Dark || Vector3.Dot(nrm[a], up) < .7f || Vector3.Dot(nrm[b], up) < .7f || Vector3.Dot(nrm[c], up) < .7f) continue;
                float area = Vector3.Cross(pos[b]-pos[a], pos[c]-pos[a]).magnitude/2, edge = Mathf.Max((pos[b]-pos[a]).magnitude, (pos[c]-pos[b]).magnitude, (pos[a]-pos[c]).magnitude);
                if (area < Area || 2*area/edge < Width) continue;
                hit.Add(a); hit.Add(b); hit.Add(c); n++;
            }
            foreach (int i in hit) col[i].r = Open;
            return n;
        }
    }

    /// <summary>Import rules by folder and suffix, so that no asset needs manual settings.</summary>
    public class NexusImportRules : AssetPostprocessor
    {
        void OnPreprocessTexture()
        {
            var t = (TextureImporter)assetImporter; if (assetPath.Contains("/Nexus/Resources/UI/")) { t.alphaIsTransparency = true; t.mipmapEnabled = true; t.npotScale = TextureImporterNPOTScale.None; t.wrapMode = TextureWrapMode.Clamp; t.maxTextureSize = 2048; t.textureCompression = TextureImporterCompression.CompressedHQ; var u = t.GetPlatformTextureSettings("Android"); u.overridden = true; u.maxTextureSize = 2048; u.format = TextureImporterFormat.ASTC_4x4; t.SetPlatformTextureSettings(u); return; }
            if (!assetPath.Contains("/Nexus/Resources/Textures/")) return; string n = Path.GetFileNameWithoutExtension(assetPath);
            t.wrapMode = TextureWrapMode.Repeat; t.filterMode = FilterMode.Trilinear; t.anisoLevel = 8; t.mipmapEnabled = true; t.maxTextureSize = 1024; bool person = assetPath.Contains("/Textures/people/"); if (person) { if (n.EndsWith("_head_A")) t.maxTextureSize = 2048; t.streamingMipmaps = true; if (n.EndsWith("_R")) t.sRGBTexture = false; if (n == "hair_strands_A") { t.mipMapsPreserveCoverage = true; t.alphaTestReferenceValue = .38f; } }
            if (n.EndsWith("_N")) t.textureType = TextureImporterType.NormalMap; else if (n.EndsWith("_M")) { t.sRGBTexture = false; t.alphaSource = TextureImporterAlphaSource.FromInput; }
            else if (n.StartsWith("leaf") || n.StartsWith("grass")) { t.mipMapsPreserveCoverage = true; t.alphaTestReferenceValue = .4f; }
            var a = t.GetPlatformTextureSettings("Android"); a.overridden = true; a.maxTextureSize = !person || n.Contains("_head_") ? 1024 : 512; a.format = TextureImporterFormat.ASTC_6x6; t.SetPlatformTextureSettings(a);
        }
        void OnPreprocessAudio()
        {
            if (!assetPath.Contains("/Nexus/Resources/Audio/")) return; var a = (AudioImporter)assetImporter; bool big = new FileInfo(assetPath).Length > 300000; var s = a.defaultSampleSettings;
            s.compressionFormat = AudioCompressionFormat.Vorbis; s.quality = .62f; s.loadType = big ? AudioClipLoadType.CompressedInMemory : AudioClipLoadType.DecompressOnLoad; s.preloadAudioData = true; a.defaultSampleSettings = s;
        }
    }
}
