using System;

namespace Nexus
{
    /// <summary>What a foot stands on.</summary>
    public enum Floor { Stone, Metal, Grate, Wood, Grass, Soil, Sand, Water, Snow, Glass, Cloth, Pixel }

    /// <summary>The way a step is set.</summary>
    public enum Tread { Sneak, Walk, Run, Sprint, Land }

    /// <summary>One step ready to be played: ground layer and body layer.</summary>
    public struct StepSound
    {
        public string Ground, Body;
        public float GroundVolume, GroundPitch, BodyVolume, BodyPitch;
    }

    /// <summary>
    /// Sound of steps from ground, body and speed. The moment comes from the clips: they carry an event for every foot that touches down.
    /// Nothing here knows the time, so a step cannot drift away from the picture.
    /// </summary>
    public static class Footing
    {
        static readonly string[] sounds = { "step_stone", "step_metal", "step_grate", "step_wood", "step_grass", "step_soil", "step_sand", "step_water", "step_snow", "step_glass", "step_cloth", "step_pixel" };
        /// <summary>Loudness of each floor: soft ones swallow the step, a grate rings.</summary>
        static readonly float[] level = { 1, 1.05f, 1.1f, 1, .85f, .85f, .75f, 1, .8f, .95f, .6f, .9f };
        /// <summary>How clearly the armour is heard: on snow and sand the plates are louder than the ground.</summary>
        static readonly float[] body = { 1, .9f, .8f, 1, 1.05f, 1.05f, 1.1f, .85f, 1.1f, .95f, 1.1f, 1 };
        public static string Sound(Floor f) => sounds[(int)f];

        public static Tread Read(float speed, bool low) => low || speed < 1.6f ? Tread.Sneak : speed < 4.2f ? Tread.Walk : speed < 8 ? Tread.Run : Tread.Sprint;

        /// <summary>Loudness of a tread before the body is taken into account.</summary>
        public static float Force(float speed, bool low)
        {
            float k = Math.Max(0, Math.Min(1, (speed-1)/9));
            float f = .26f+.44f*(float)Math.Sqrt(k);
            return low ? f*.38f : f;
        }

        public static StepSound Step(VoiceDef v, Floor floor, float speed, bool low)
        {
            float f = Force(speed, low), quick = Math.Max(0, Math.Min(1, (speed-2)/9));
            return new StepSound
            {
                Ground = Sound(floor),
                GroundVolume = Math.Min(1, f*level[(int)floor]*v.Ground),
                GroundPitch = v.GroundPitch*(1+.07f*quick),
                Body = v.Step,
                BodyVolume = v.Step == null ? 0 : Math.Min(1, f*body[(int)floor]*v.StepVolume/.5f),
                BodyPitch = v.StepPitch*(1+.05f*quick),
            };
        }

        /// <summary>Landing: 0 soft to 1 heavy, from the fall speed and the body.</summary>
        public static float Fall(VoiceDef v, float speed) => Math.Max(0, Math.Min(1, (speed-3)/Math.Max(1, v.LandHard*1.6f-3)));

        /// <summary>Floor from words in the name or tag of what was hit. Longest known words first, stone when nothing fits.</summary>
        static readonly (string word, Floor floor)[] words =
        {
            ("catwalk", Floor.Grate), ("grating", Floor.Grate), ("grate", Floor.Grate), ("gantry", Floor.Grate), ("scaffold", Floor.Grate),
            ("glass", Floor.Glass), ("window", Floor.Glass), ("skylight", Floor.Glass), ("water", Floor.Water), ("puddle", Floor.Water), ("canal", Floor.Water),
            ("snow", Floor.Snow), ("ice", Floor.Snow), ("sand", Floor.Sand), ("beach", Floor.Sand), ("dune", Floor.Sand),
            ("grass", Floor.Grass), ("meadow", Floor.Grass), ("moss", Floor.Grass), ("dirt", Floor.Soil), ("soil", Floor.Soil), ("mud", Floor.Soil), ("terrain", Floor.Grass),
            ("wood", Floor.Wood), ("plank", Floor.Wood), ("crate", Floor.Wood), ("bench", Floor.Wood), ("pier", Floor.Wood), ("deck_w", Floor.Wood), ("bark", Floor.Wood), ("trunk", Floor.Wood),
            ("metal", Floor.Metal), ("steel", Floor.Metal), ("container", Floor.Metal), ("tram", Floor.Metal), ("tank", Floor.Metal), ("rail", Floor.Metal), ("vehicle", Floor.Metal), ("mover", Floor.Metal), ("hull", Floor.Metal),
            ("carpet", Floor.Cloth), ("awning", Floor.Cloth), ("tent", Floor.Cloth), ("pixel", Floor.Pixel), ("voxel", Floor.Pixel), ("px_", Floor.Pixel),
        };
        public static bool Guess(string name, out Floor floor)
        {
            floor = Floor.Stone;
            if (string.IsNullOrEmpty(name)) return false;
            string n = name.ToLowerInvariant();
            foreach (var (word, f) in words)
            {
                int at = n.IndexOf(word, StringComparison.Ordinal);
                // "ice" must not match "office" or "police": short words need a border in front.
                if (at < 0 || word.Length < 4 && at > 0 && char.IsLetter(n[at-1])) continue;
                floor = f;
                return true;
            }
            return false;
        }
    }
}
