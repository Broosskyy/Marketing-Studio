using System;

namespace Nexus
{
    /// <summary>One step cycle: seconds for two steps, share of it a foot is on the ground, metres the body travels over a standing foot.</summary>
    public struct Pace { public float Cycle, Duty, Travel; }

    /// <summary>
    /// Which step belongs to a speed. Steps per minute and time on the ground follow measured human walking and running, scaled by the length of the leg
    /// (a leg twice as long walks at the same relative speed with 1.41 times the time per step). Pure numbers without an engine, so a server and the tests can use them.
    /// </summary>
    public static class Stride
    {
        /// <summary>Hip joint to ankle of the common skeleton in metres.</summary>
        public const float Leg = .862f;
        /// <summary>Slower than this the feet do not walk, they only follow with single steps.</summary>
        public const float Slowest = .22f;

        static readonly float[] speed = { .2f, .6f, 1, 1.4f, 1.9f, 2.6f, 3.4f, 5.2f, 6.6f, 8.6f, 10.4f, 12.5f, 16 };
        static readonly float[] steps = { 48, 80, 99, 113, 130, 152, 163, 178, 188, 212, 225, 238, 262 };
        static readonly float[] ground = { .68f, .65f, .635f, .62f, .58f, .47f, .40f, .30f, .26f, .225f, .20f, .18f, .155f };

        static float Read(float[] table, float v)
        {
            if (v <= speed[0]) return table[0];
            for (int i = 1; i < speed.Length; i++)
                if (v < speed[i]) return table[i-1]+(table[i]-table[i-1])*(v-speed[i-1])/(speed[i]-speed[i-1]);
            return table[table.Length-1];
        }

        /// <param name="v">Speed over the ground in metres per second.</param>
        /// <param name="leg">Length of the leg in metres.</param>
        /// <param name="side">0 along the direction the hips face, 1 straight sideways.</param>
        /// <param name="back">1 walking backwards.</param>
        /// <param name="climb">Metres up or down per metre ahead. The steeper, the shorter and quicker the steps: on stairs nobody lifts a foot over a metre.</param>
        public static Pace Of(GaitDef g, float v, float leg, float side = 0, float back = 0, bool low = false, float climb = 0)
        {
            float k = (float)Math.Sqrt(leg/Leg), like = v/k, steep = Math.Min(.7f, Math.Abs(climb));
            float cad = Read(steps, like)*g.Cadence*(1+.12f*side+.06f*back)*(low ? 1.12f : 1)*(1+.4f*steep+.75f*steep*steep)/k, duty = Math.Min(.72f, Read(ground, like)*g.Contact);
            var p = new Pace { Cycle = 120/cad };
            // Sideways and backwards the leg reaches less far. What the foot cannot cover on the ground is covered in the air.
            float most = leg*g.Reach*(1-.30f*side-.16f*back)*(low ? .84f : 1);
            p.Duty = Math.Max(.14f, Math.Min(duty, most/Math.Max(.01f, v*p.Cycle)));
            p.Travel = v*p.Cycle*p.Duty;
            return p;
        }

        public static float StepsPerMinute(in Pace p) => 120/p.Cycle;

        static readonly float[] way = { 0, 45, 80, 92, 112, 135, 180 };
        static readonly float[] hips = { 0, 27, 48, 46, 0, -27, 0 };
        /// <summary>How far the hips turn towards a travel direction (degrees, 0 ahead, 90 right) while the chest keeps facing ahead. Backwards they turn the other way, so the legs always work nearly along their own axis.</summary>
        public static float Hips(float angle)
        {
            float a = Math.Abs(angle), s = Math.Sign(angle);
            for (int i = 1; i < way.Length; i++)
                if (a <= way[i]) return s*(hips[i-1]+(hips[i]-hips[i-1])*(a-way[i-1])/(way[i]-way[i-1]));
            return 0;
        }
    }
}
