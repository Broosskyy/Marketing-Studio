using System;
using UnityEngine;

namespace Nexus
{
    /// <summary>Hangs the rigid pieces of an armoured model (nodes named bone__piece) on the bones of the same model. Call before Rig.On.</summary>
    public static class Plates
    {
        public static void Hang(NxModel m)
        {
            Transform root = m.transform;
            foreach (var t in m.nodes)
            {
                if (!t || t.parent != root) continue;
                int k = t.name.IndexOf("__", StringComparison.Ordinal);
                if (k < 0) continue;
                var bone = m.Bone(t.name.Substring(0, k));
                if (bone) t.SetParent(bone, true);
            }
        }
    }
}
