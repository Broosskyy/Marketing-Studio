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
        /// <summary>Room this body needs before the lens. At about a third of it from the head the body is no longer drawn.</summary>
        public float Near = .95f;

        public CameraDef Copy() => (CameraDef)MemberwiseClone();
        /// <summary>
        /// The view of a person for a body of this height in metres. Everything else in the camera follows from Height. Large bodies stand a little closer than their
        /// size asks for, because streets and halls do not grow with them.
        /// </summary>
        public static CameraDef Sized(float tall)
        {
            float k = tall/1.8f, d = k > 1 ? System.MathF.Pow(k, .88f) : k;
            var p = new CameraDef();
            return new CameraDef
            {
                Height = p.Height*k, Distance = p.Distance*d, Side = p.Side*d, AimDistance = p.AimDistance*d, AimSide = p.AimSide*d, FlyDistance = p.FlyDistance*d, FlyMore = p.FlyMore*d, Near = p.Near*k,
            };
        }

        public static CameraDef Suit() => new CameraDef { Distance = 3.7f };
        public static CameraDef Heavy() => new CameraDef { Height = 1.6f, Distance = 4.1f, Side = .58f, AimDistance = 2.05f, AimSide = .68f, FlyDistance = 4.8f, FlyMore = 1.8f, Near = 1.1f };
    }
}
