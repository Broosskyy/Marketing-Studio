using System;

namespace Nexus
{
    /// <summary>
    /// The one formula for damage: base × power of the caster × matter × place that was hit × armour × openness. The base is that of the ability with the law of the
    /// realm in it. Every source has its own limits, so
    /// that no pile of bonuses can end a fight in one blow and nobody becomes untouchable. Whoever wants to change damage changes one of these numbers and nothing else.
    /// </summary>
    public static class Damage
    {
        /// <summary>A foreign realm changes how something works, never whether: at most this much stronger or weaker.</summary>
        public const float Foreign = .15f;
        public const float PowerLeast = .5f, PowerMost = 2, PlaceMost = 2, ArmourMost = .6f, OpenMost = .3f;

        /// <summary>What a realm says about a family of abilities, held within the promise to the player.</summary>
        public static float Law(float said) => Clamp(said, 1-Foreign, 1+Foreign);
        /// <param name="armour">Share that armour keeps off, 0..1.</param>
        /// <param name="open">Strength of the state Open on the target, 0..1.</param>
        public static float Of(float basis, float power, float matter, float place = 1, float armour = 0, float open = 0) =>
            basis*Clamp(power, PowerLeast, PowerMost)*matter*Clamp(place, 1, PlaceMost)*(1-Clamp(armour, 0, ArmourMost))*(1+OpenMost*Clamp(open, 0, 1));
        static float Clamp(float v, float a, float b) => Math.Min(b, Math.Max(a, v));
    }
}
