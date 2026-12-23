using System;
using UnityEngine;

namespace Nexus
{
    /// <summary>Rigid parts of a model that is shown by itself.</summary>
    public sealed partial class Rig
    {
        /// <summary>
        /// Hangs the rigid parts of this model, named bone__piece, on its own joints. The hero gets this from Adopt when the suit is put on.
        /// A suit that stands alone in the Atelier needs it too, or its body moves inside plates that stand still.
        /// </summary>
        public int Hang(NxModel m)
        {
            var root = m.transform; int n = 0;
            foreach (var t in m.nodes)
            {
                int k = t.name.IndexOf("__", StringComparison.Ordinal);
                if (k < 0 || t.parent != root) continue;
                int bone = Array.FindIndex(T, x => x && x.name == t.name.Substring(0, k));
                if (bone < 0) continue;
                // Before the first Tick the joints still stand as in the model, so the present place is the right one.
                t.SetParent(T[bone], true); n++;
            }
            return n;
        }
    }
}
