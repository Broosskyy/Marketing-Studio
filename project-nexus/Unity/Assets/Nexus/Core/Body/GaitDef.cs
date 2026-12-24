namespace Nexus
{
    /// <summary>
    /// How a body moves: steps, posture, weight. The clips belong to a skeleton family, these numbers shape them and decide how the feet are placed.
    /// Factors are 1 for an average person. Speeds are not here, they belong to MoveDef.
    /// </summary>
    public sealed class GaitDef
    {
        public string Id = "human";
        /// <summary>Ending of the clip names this body prefers, for example "_heavy". A clip without such a version is taken from the common set.</summary>
        public string Set = "";
        /// <summary>Clip for standing still.</summary>
        public string Idle = "idle";

        // ---- steps
        /// <summary>Steps per minute, share of the time on the ground, distance of the feet: factors.</summary>
        public float Cadence = 1, Contact = 1, Width = 1;
        /// <summary>Longest way a foot stays on the ground under the moving body, in leg lengths.</summary>
        public float Reach = 1.1f;
        /// <summary>How high the feet are lifted: factor.</summary>
        public float Lift = 1;
        /// <summary>Seconds a foot needs to step back under a standing body.</summary>
        public float Settle = .26f;

        // ---- posture
        /// <summary>Up and down of the hips and swing of the arms: factors on the clip.</summary>
        public float Bounce = 1, Arms = 1;
        /// <summary>Hips lower than in the clip, metres for a leg of 0.86 m.</summary>
        public float Sink;
        /// <summary>Degrees added to the back, the neck takes them out again.</summary>
        public float Stoop;

        // ---- weight
        /// <summary>Fastest turn of the body, degrees per second.</summary>
        public float Turn = 500;
        /// <summary>How quickly the body starts to turn. Low numbers feel like mass.</summary>
        public float Eager = 13;
        /// <summary>Greatest lean when gaining or losing speed, and into a curve, in degrees.</summary>
        public float Lean = 11, Bank = 12;
        /// <summary>The hips hang on a spring: swings per second, damping (1 does not swing back), how far they lag behind.</summary>
        public float Spring = 2.6f, Damp = .62f, Lag = 1;
        /// <summary>How deep the knees give after a fall: factor.</summary>
        public float Landing = 1;
        /// <summary>In the air: how far the body tips into the direction of flight (factor) and how fast it follows (per second).</summary>
        public float Tip = 1, Glide = 5;
        /// <summary>No steps at all, the body floats this many metres above the ground.</summary>
        public float Float;

        public GaitDef Copy() => (GaitDef)MemberwiseClone();

        /// <summary>The same way of walking with small personal differences, so a street full of people does not march. The same number always gives the same person.</summary>
        public GaitDef Vary(int seed)
        {
            var r = new System.Random(seed*7919+17);
            float R(float a) => 1+((float)r.NextDouble()*2-1)*a;
            var g = Copy();
            g.Cadence *= R(.06f);
            g.Contact *= R(.05f);
            g.Width *= R(.35f);
            g.Lift *= R(.3f);
            g.Bounce *= R(.45f);
            g.Arms *= R(.5f);
            g.Stoop += (float)r.NextDouble()*9-3;
            g.Settle *= R(.2f);
            return g;
        }
    }
}
