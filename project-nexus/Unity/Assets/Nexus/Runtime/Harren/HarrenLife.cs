using UnityEngine;

namespace Nexus
{
    /// <summary>What is going on in Harrenmark while the hero is there.</summary>
    public sealed partial class Harren
    {
        public Vector3? Goal => null;
        public void Report(string ev, int n) { }
        /// <summary>The music of the country.</summary>
        public void Tune() { Sfx.Song("explore_base", "explore_top"); Sfx.Intensity(0); }
        void Begin() { }

        partial void Furnish() { Doors(); }
        partial void Enter() { }
        partial void Exit() { }
        partial void Live(Hero h, float dt) { Discover(h.transform.position, dt); }
    }
}
