#if NEXUS_SIM
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>What the drawing calls of the pilots need and the engine-free simulation (Tools/sim) does not have. It draws nothing, so nothing happens here.</summary>
    static class SimGaps
    {
        public static void SetTangents(this Mesh m, List<Vector4> t) { }
        public static void SetColors(this Mesh m, List<Color32> c) { }
        public static void SetVertices(this Mesh m, Vector3[] v) { }
        public static void SetNormals(this Mesh m, Vector3[] n) { }
        public static int[] GetTriangles(this Mesh m, int slot) => new int[0];
        public static void SetVectorArray(this Material m, int id, Vector4[] v) { }
    }
}
#endif
