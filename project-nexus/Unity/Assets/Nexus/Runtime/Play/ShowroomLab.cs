using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Technical views of the showroom: triangles, texture layout, a fixed level of detail, numbers of a model.</summary>
    public static class ShowroomLab
    {
        public static readonly string[] Views = { "Finished", "Triangles", "Texture grid" };
        static Material wire;
        static Material grid;

        /// <summary>The views need a geometry stage, which phones and browsers often lack.</summary>
        public static bool Able => SystemInfo.supportsGeometryShaders;

        public static void View(NxModel m, int view)
        {
            if (!m || view <= 0 || !Able) return;
            if (!wire)
            {
                wire = new Material(Kit.Sh("Wire")) { hideFlags = HideFlags.HideAndDontSave };
                grid = new Material(wire) { hideFlags = HideFlags.HideAndDontSave };
                grid.SetFloat("_Checker", 1);
            }
            var use = view == 1 ? wire : grid;
            foreach (var p in m.parts)
            {
                if (!p.renderer) continue;
                var all = new Material[p.slots.Length];
                for (int i = 0; i < all.Length; i++) all[i] = use;
                p.renderer.sharedMaterials = all;
            }
        }

        /// <summary>-1 lets the distance decide.</summary>
        public static void Detail(NxModel m, int level)
        {
            if (!m) return;
            foreach (var g in m.GetComponentsInChildren<LODGroup>()) g.ForceLOD(level < g.lodCount ? level : g.lodCount-1);
        }

        public static int Levels(NxModel m)
        {
            int n = 1;
            if (m) foreach (var g in m.GetComponentsInChildren<LODGroup>()) n = Mathf.Max(n, g.lodCount);
            return n;
        }

        /// <summary>Counted from the loaded meshes, not estimated. Hidden parts (other outfits, other hair) are left out.</summary>
        public static string Numbers(NxModel m)
        {
            if (!m) return "";
            var triangles = new long[4];
            int shapes = 0;
            var materials = new HashSet<Material>();
            foreach (var p in m.parts)
            {
                if (!p.renderer || !p.renderer.gameObject.activeInHierarchy) continue;
                var skinned = p.renderer as SkinnedMeshRenderer;
                var filter = p.renderer.GetComponent<MeshFilter>();
                var mesh = skinned ? skinned.sharedMesh : filter ? filter.sharedMesh : null;
                if (!mesh) continue;
                int level = p.renderer.name.EndsWith("_lod1") ? 1 : p.renderer.name.EndsWith("_lod2") ? 2 : 0;
                for (int i = 0; i < mesh.subMeshCount; i++) triangles[level] += mesh.GetIndexCount(i)/3;
                shapes = Mathf.Max(shapes, mesh.blendShapeCount);
                foreach (var x in p.renderer.sharedMaterials) if (x) materials.Add(x);
            }
            string text = Loc.F("Triangles: {0}", triangles[0].ToString("N0"));
            if (triangles[1] > 0) text += "  /  "+triangles[1].ToString("N0");
            if (triangles[2] > 0) text += "  /  "+triangles[2].ToString("N0");
            text += "\n"+Loc.F("Materials: {0}", materials.Count);
            if (m.bones.Length > 0) text += "   "+Loc.F("Bones: {0}", m.bones.Length);
            if (shapes > 0) text += "\n"+Loc.F("Face shapes: {0}", shapes);
            return text;
        }
    }
}
