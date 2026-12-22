using System;

namespace Nexus
{
    /// <summary>Flight of a spark without collision tests: when it reaches the floor and how it leaves it. Heights in metres, gravity positive downward.</summary>
    public static class Bounce
    {
        /// <summary>Seconds until a throw from height above the floor lands. Infinity when it never does.</summary>
        public static float Lands(float height, float up, float gravity)
        {
            if (height <= 0) return up <= 0 ? 0 : gravity > 0 ? 2*up/gravity : float.PositiveInfinity;
            if (gravity <= 0) return up < 0 ? height/-up : float.PositiveInfinity;
            return (up+(float)Math.Sqrt(up*up+2*gravity*height))/gravity;
        }

        /// <summary>Vertical speed after landing: what is left of the fall, turned around.</summary>
        public static float Up(float up, float gravity, float seconds, float spring) => Math.Max(0, (gravity*seconds-up)*spring);

        /// <summary>How many of the wanted particles may be made when the budget is nearly used up. Falls from all to a quarter.</summary>
        public static float Share(int alive, int limit)
        {
            if (limit <= 0) return 0;
            float full = alive/(float)limit;
            if (full >= 1) return 0;
            return full < .6f ? 1 : 1-(full-.6f)/.4f*.75f;
        }
    }
}
