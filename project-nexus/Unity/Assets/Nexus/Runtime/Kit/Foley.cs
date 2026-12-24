using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Sounds of bodies in contact with the world, for everybody who walks: hero, people of the syndicate, other players. What is under the foot is read
    /// from the thing that was hit, the rest comes from Core/Sound/Footing.cs and the voice of the body.
    /// </summary>
    public static class Foley
    {
        static readonly Dictionary<int, Floor> known = new Dictionary<int, Floor>();
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() => known.Clear();

        /// <summary>People in boots and light gear, and the heavy ones with plates.</summary>
        public static readonly VoiceDef Boots = new VoiceDef { Step = "body_soft", StepVolume = .4f, Ground = .8f, GroundPitch = .95f };
        public static readonly VoiceDef Plates = new VoiceDef { Step = "body_heavy", StepVolume = .4f, StepPitch = 1.15f, Ground = .9f, GroundPitch = .86f };

        public static Floor On(RaycastHit h) => On(h.collider, h);
        static Floor On(Collider c, RaycastHit h)
        {
            if (VoxelZone.Inside) return Floor.Pixel;
            if (!c) return Floor.Stone;
            int id = c.GetInstanceID();
            if (known.TryGetValue(id, out var f)) return f;
            if (known.Count > 4000) known.Clear();
            f = Floor.Stone;
            bool found = false;
            var t = c.transform;
            for (int up = 0; up < 4 && t && !found; up++, t = t.parent) found = Footing.Guess(t.name, out f);
            if (!found)
            {
                string s = World.SurfaceAt(h), n = c.name;
                f = s == "metal" ? Floor.Metal : s == "grass" && !n.Contains("rock") && !n.Contains("cliff") ? Floor.Grass : Floor.Stone;
            }
            return known[id] = f;
        }
        public static Floor Below(Vector3 p) => Kit.Ground(p, out var h, .5f, 1.2f) ? On(h) : Floor.Stone;

        /// <summary>One foot touches down. Comes from the event of a clip, never from a timer.</summary>
        public static void Step(VoiceDef v, Vector3 at, Floor floor, float speed, bool low, float vol = 1)
        {
            var s = Footing.Step(v, floor, speed, low);
            Sfx.Play(s.Ground, at, s.GroundVolume*vol, s.GroundPitch, 3, .02f);
            if (s.Body != null) Sfx.Play(s.Body, at, s.BodyVolume*vol, s.BodyPitch, 3, .02f);
            if (Look.Wet > .5f && (floor == Floor.Stone || floor == Floor.Metal || floor == Floor.Glass)) Sfx.Play("step_water", at, s.GroundVolume*vol*.35f*Look.Wet, 1.15f, 3, .02f);
        }
    }
}
