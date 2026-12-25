using UnityEngine;

namespace Nexus
{
    /// <summary>What is going on in Harrenmark while the hero is there: the one place that calls everything else.</summary>
    public sealed partial class Harren
    {
        /// <summary>The music of the country.</summary>
        public void Tune() { Sfx.Song("harren_base", "harren_top"); Sfx.Intensity(Step >= 4 ? .6f : .25f); }
        void Begin() { shownStep = null; }

        partial void Furnish() { Doors(); Desk(); Settle(); Stones(); Muster(); Wonders(); OathSight.Create(transform); }
        partial void Enter() { shownStep = null; Law.Resume(); Owed(); }
        partial void Exit() { Law.Rest(); Scatter(); Lost(); Hud.Objective(null, null); }
        partial void Live(Hero h, float dt)
        {
            Discover(h.transform.position, dt);
            Souls(h, dt);
            Law.Tick(h, dt);
            Foes(h, dt);
            Fluttering(h, dt);
            Swinging(dt); Turning(dt);
            Scenes(h, dt);
            Objective();
            if (letter && letter.gameObject.activeSelf != (Step == 0)) letter.gameObject.SetActive(Step == 0);
        }
    }
}
