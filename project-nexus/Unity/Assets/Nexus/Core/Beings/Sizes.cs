using System;

namespace Nexus
{
    /// <summary>What two bodies are to each other because of their size.</summary>
    public enum Meeting : byte
    {
        /// <summary>They push each other like people do.</summary>
        Peers,
        /// <summary>The larger one shoves the smaller one aside without noticing.</summary>
        Brush,
        /// <summary>The larger one is ground and weather for the smaller one: it can be stepped on, climbed and ridden.</summary>
        Terrain,
    }

    /// <summary>
    /// The laws of size. One metre is one metre, so a body of another height needs other speeds, times and views to look right and to play well.
    /// Speeds and times follow the pendulum (root of the length), the same reason why a large animal seems slow. Strength never follows size:
    /// whoever picks a small being must not be weaker.
    /// </summary>
    public static class Sizes
    {
        public const float Person = 1.8f, Least = .2f, Most = 60;
        static float K(float height) => Math.Min(Most, Math.Max(Least, height))/Person;
        static float Pow(float a, float b) => MathF.Pow(a, b);

        /// <summary>Factor on walking and jumping speed.</summary>
        public static float Pace(float height) => MathF.Sqrt(K(height));
        /// <summary>Factor on the length of a gesture. Bounded, because half a second of preparation is all a fight can wait for.</summary>
        public static float Time(float height) => Math.Min(1.7f, Math.Max(.75f, Pow(K(height), .25f)));
        /// <summary>Factor on how far an ability gets, and on how wide it is. Weaker than the size itself: a thumb-sized being has to reach its opponent, a giant must not clear a district.</summary>
        public static float Reach(float height) => Math.Min(2.4f, Math.Max(.6f, Pow(K(height), .35f)));
        public static float Width(float height) => Math.Min(3.2f, Math.Max(.5f, Pow(K(height), .45f)));
        /// <summary>
        /// Camera distance. Large bodies stand a little closer than their size asks for, because streets do not grow with them. CameraDef.Sized has .88 for forms up to a few metres;
        /// measured with whole bodies that fills 64 percent of the picture at thirty metres, with .95 every size stays between 47 and 55.
        /// </summary>
        public static float View(float height) { float k = K(height); return k > 1 ? Pow(k, .95f) : k; }
        /// <summary>Near plane of the lens in metres: a small body is close to it, a large one would waste depth precision.</summary>
        public static float Near(float height) => Math.Min(.6f, Math.Max(.02f, .12f*K(height)));
        /// <summary>Kilograms of a grown or shrunk body.</summary>
        public static float Mass(float mass, float factor) => mass*factor*factor*factor;

        /// <summary>
        /// Change of speed that a push gives a body. Real masses here lie between half a kilogram and two hundred tons, real physics would throw one out of the
        /// world and never move the other. The exponent keeps the order and stays readable. Below a tenth nothing moves at all.
        /// </summary>
        public static float Shove(float push, float mass)
        {
            float v = push*Math.Min(1.7f, Pow(75/Math.Max(.05f, mass), .33f));
            return v < push*.1f ? 0 : v;
        }

        public static Meeting Meet(float a, float b)
        {
            float r = Math.Max(a, b)/Math.Max(.01f, Math.Min(a, b));
            return r < 2.6f ? Meeting.Peers : r < 7 ? Meeting.Brush : Meeting.Terrain;
        }
        /// <summary>
        /// Share of full health a step costs somebody under the foot. Standing under a giant is allowed: only a foot that comes down fast hurts, never more than a
        /// third, and Warned has to have passed since the shadow of the foot could be seen.
        /// </summary>
        public static float Trample(float big, float small, float falling, float shadow) =>
            Meet(big, small) == Meeting.Peers || big < small || falling < 1.5f || shadow < Warned ? 0 : Math.Min(.34f, .06f*falling/MathF.Sqrt(K(big))*Math.Min(3, big/small/4));
        /// <summary>Seconds a foot has to be seen coming.</summary>
        public const float Warned = .45f;

        /// <summary>Highest step a body walks up without a jump.</summary>
        public static float Step(float height) => Math.Min(3.5f, .23f*height);
        /// <summary>Steepest slope in degrees: whoever is small finds hold everywhere.</summary>
        public static float Slope(float height) => height < .6f ? 62 : height < 4 ? 50 : 42;
    }
}
