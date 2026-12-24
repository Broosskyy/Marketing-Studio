using System;

namespace Nexus
{
    /// <summary>Turns the raw position of a stick into a wish: a round dead zone, the rest spread over the full range, and a curve for fine aiming.</summary>
    public static class Stick
    {
        /// <summary>Beyond this the stick counts as pushed fully, because worn sticks do not reach the edge.</summary>
        public const float Full = .97f;

        /// <summary>Dead is the radius without effect, 0 to .5. Bend above 1 makes the middle finer and leaves the edge as it is.</summary>
        public static void Shape(ref float x, ref float y, float dead, float bend = 1)
        {
            float l = MathF.Sqrt(x*x+y*y);
            if (l <= dead || l < 1e-5f)
            {
                x = y = 0;
                return;
            }
            float k = MathF.Min(1, (l-dead)/MathF.Max(.01f, Full-dead));
            if (bend != 1) k = MathF.Pow(k, bend);
            x *= k/l;
            y *= k/l;
        }
    }

    /// <summary>A press that waits a moment for its chance, so that a button pushed slightly early is not lost.</summary>
    public struct Press
    {
        float left;
        public bool Waits => left > 0;
        public void Hit(float seconds) => left = seconds;
        public void Tick(float dt) => left = left > dt ? left-dt : 0;
        public void Drop() => left = 0;
        /// <summary>True once if a press waits.</summary>
        public bool Take()
        {
            bool on = left > 0;
            left = 0;
            return on;
        }
    }
}
