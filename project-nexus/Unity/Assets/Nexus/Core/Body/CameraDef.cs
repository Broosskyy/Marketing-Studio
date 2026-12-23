namespace Nexus
{
    /// <summary>Where the camera stands behind a body. What a situation makes of it (sprint, aim, flight) is in CameraModes.</summary>
    public sealed class CameraDef
    {
        /// <summary>Metres: height of the point looked at, distance, offset over the shoulder.</summary>
        public float Height = 1.52f, Distance = 3.1f, Side = .48f;
        /// <summary>The same while aiming.</summary>
        public float AimDistance = 1.75f, AimSide = .55f;
        /// <summary>Distance in flight, and how much is added at full boost.</summary>
        public float FlyDistance = 4.3f, FlyMore = 2.2f;
        /// <summary>Closer to the head than this the body becomes see-through.</summary>
        public float Near = .95f;

        public CameraDef Copy() => (CameraDef)MemberwiseClone();

        public static CameraDef Suit() => new CameraDef { Distance = 3.7f };
        public static CameraDef Heavy() => new CameraDef { Height = 1.6f, Distance = 4.1f, Side = .58f, AimDistance = 2.05f, AimSide = .68f, FlyDistance = 4.8f, FlyMore = 1.8f, Near = 1.1f };
    }
}
