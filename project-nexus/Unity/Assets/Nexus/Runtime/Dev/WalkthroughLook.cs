namespace Nexus
{
    /// <summary>Walkthrough part "look": time of day, weather, quality, effects and materials.</summary>
    public sealed partial class Walkthrough
    {
        /// <summary>Scripted runs measure one fixed quality, except the part that tests the levels themselves.</summary>
        public static bool Fixed => Game.Auto;
    }
}
