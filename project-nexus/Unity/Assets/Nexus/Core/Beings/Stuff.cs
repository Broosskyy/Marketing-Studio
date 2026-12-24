using System;

namespace Nexus
{
    /// <summary>What a body is made of. Decides what hurts it, never how strong the being is.</summary>
    public enum Stuff : byte { Flesh, Metal, Stone, Crystal, Liquid, Energy, Swarm, Plant }

    /// <summary>
    /// The way a body answers a hit. How strong the answer is comes from the rules of the fight, this is only its nature: a swarm has nothing to stagger with.
    /// </summary>
    public enum Manner : byte
    {
        /// <summary>Joints give way, balance is caught again.</summary>
        Buckle,
        /// <summary>The whole mass tilts and falls back.</summary>
        Rock,
        /// <summary>Parts fly apart and find together again.</summary>
        Scatter,
        /// <summary>A wave runs through the body.</summary>
        Ripple,
        /// <summary>Parts change places until the hole is closed.</summary>
        Rearrange,
        /// <summary>Light goes out where it was hit and comes back.</summary>
        Dim,
        /// <summary>Too light to stand against anything: it rolls away and is on its feet again.</summary>
        Tumble,
    }

    /// <summary>Damage taken per matter and kind of damage.</summary>
    public static class Toughness
    {
        // Columns: Kinetic, Blade, Energy, Blast, Shock, Impact, Frost, Gravity, Time. Every line has strengths and weaknesses, their mean is one (see the test).
        static readonly float[][] taken =
        {
            new[] { 1.00f, 1.15f, 1.00f, 1.00f, 1.00f, .95f, 1.00f, .95f, .95f },   // Flesh
            new[] {  .85f,  .80f, 1.00f, 1.05f, 1.35f, 1.05f, .95f, 1.00f, .95f },   // Metal
            new[] {  .85f,  .70f,  .95f, 1.25f,  .75f, 1.30f, 1.15f, 1.05f, 1.00f }, // Stone
            new[] {  .95f,  .80f,  .85f, 1.20f,  .90f, 1.40f, .90f, 1.05f, .95f },   // Crystal
            new[] {  .65f,  .60f, 1.05f, 1.15f, 1.35f,  .85f, 1.45f, .95f, .95f },   // Liquid
            new[] {  .75f,  .75f,  .70f, 1.05f, 1.15f,  .85f, 1.20f, 1.35f, 1.20f }, // Energy
            new[] {  .70f,  .75f, 1.10f, 1.40f, 1.15f,  .80f, 1.15f, 1.00f, .95f },  // Swarm
            new[] {  .85f, 1.35f, 1.20f, 1.05f,  .75f,  .85f, 1.10f, .90f, .95f },   // Plant
        };
        public static float Of(Stuff s, Element e) => taken[(int)s][(int)e];
        /// <summary>The kind of damage it stands worst, for hints and for the bot.</summary>
        public static Element Weak(Stuff s)
        {
            int w = 0;
            for (int i = 1; i < taken[(int)s].Length; i++) if (taken[(int)s][i] > taken[(int)s][w]) w = i;
            return (Element)w;
        }
    }
}
