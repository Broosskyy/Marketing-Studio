namespace Nexus
{
    /// <summary>Stand-in with the same name and calls as the climate that comes with the sky. Leaves everything as it is.</summary>
    public static class Climate
    {
        public static string Now { get; private set; } = "meridian";
        public static void Set(string id, float seconds) => Now = id;
    }
}
