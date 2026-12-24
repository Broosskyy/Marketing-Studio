using System;

namespace Nexus
{
    /// <summary>
    /// How speed becomes way, without engine types: running, braking, steering, falling, gliding, turning. A step gives the same result however finely the
    /// time is cut, so a slow picture moves a body as far as many quick ones. The game calls it with the numbers of a body (MoveDef), a server can do the same.
    /// Collision is not part of it: these functions say where a body wants to go.
    /// </summary>
    public static class Locomotion
    {
        /// <summary>Longest piece of time used where a rate depends on the speed itself.</summary>
        const float Piece = 1/240f;

        static float Length(float x, float z) => MathF.Sqrt(x*x+z*z);
        static float Clamp01(float v) => v < 0 ? 0 : v > 1 ? 1 : v;
        static float Unlerp(float a, float b, float v) => Clamp01((v-a)/(b-a));
        static float Lerp(float a, float b, float k) => a+(b-a)*k;

        /// <summary>
        /// One step on the ground. x z is the speed, wx wz the wanted one. Without push the body brakes. Quick off the mark, softer near the top speed,
        /// hard against the direction of travel; steering turns the speed before it changes its length, so a curve costs no pace.
        /// </summary>
        public static void Run(MoveDef m, ref float x, ref float z, float wx, float wz, bool push, float dt, out float dx, out float dz)
        {
            dx = dz = 0;
            if (dt <= 0) return;
            int n = (int)MathF.Ceiling(dt/Piece-.01f);
            float h = dt/n, want = Length(wx, wz);
            for (int i = 0; i < n; i++)
            {
                float speed = Length(x, z);
                if (!push)
                {
                    Toward(ref x, ref z, 0, 0, Lerp(m.Brake, m.BrakeTop, Unlerp(3, 12, speed)), h, ref dx, ref dz);
                    continue;
                }
                bool against = speed > 3 && x*wx+z*wz < 0;
                if (!against && speed > 2) Rotate(ref x, ref z, wx, wz, Lerp(m.Steer, m.SteerTop, Unlerp(4, 13, speed))*h);
                Toward(ref x, ref z, wx, wz, against ? m.Turnabout : Lerp(m.Push, m.PushTop, Unlerp(0, MathF.Max(6, want), speed)), h, ref dx, ref dz);
            }
        }

        /// <summary>Change a speed at a fixed rate and add the way to dx dz. Exact, also when the goal is reached in the middle of the step.</summary>
        public static void Toward(ref float x, ref float z, float tx, float tz, float rate, float dt, ref float dx, ref float dz)
        {
            float ax = tx-x, az = tz-z, gap = Length(ax, az), nx = tx, nz = tz, t = 0;
            if (gap > rate*dt)
            {
                float k = rate*dt/gap;
                nx = x+ax*k;
                nz = z+az*k;
                t = dt;
            }
            else if (rate > 0) t = gap/rate;
            dx += (x+nx)*.5f*t+nx*(dt-t);
            dz += (z+nz)*.5f*t+nz*(dt-t);
            x = nx;
            z = nz;
        }

        /// <summary>Turn a speed towards a direction by at most so many radians, its length stays.</summary>
        public static void Rotate(ref float x, ref float z, float tx, float tz, float most)
        {
            float cross = x*tz-z*tx, dot = x*tx+z*tz;
            if (cross == 0 && dot >= 0 || Length(tx, tz) < 1e-5f) return;
            float a = MathF.Atan2(cross, dot);
            a = a > most ? most : a < -most ? -most : a;
            float c = MathF.Cos(a), s = MathF.Sin(a), ox = x;
            x = ox*c-z*s;
            z = ox*s+z*c;
        }

        /// <summary>Height gained or lost in a step. Rising and falling have their own gravity, the turning point may lie inside the step.</summary>
        public static float Fall(ref float v, float rise, float fall, float most, float dt)
        {
            float y = 0;
            if (v > 0 && rise > 0)
            {
                float up = v/rise;
                if (up >= dt)
                {
                    y = v*dt-rise*dt*dt*.5f;
                    v -= rise*dt;
                    return y;
                }
                y = v*up*.5f;
                v = 0;
                dt -= up;
            }
            if (v < -most) v = -most;
            float left = fall > 0 ? (most+v)/fall : 9e9f;
            float t = left < dt ? left : dt;
            y += v*t-fall*t*t*.5f;
            v = left < dt ? -most : v-fall*t;
            return y-most*(dt-t);
        }

        /// <summary>Speed that nears its goal by a share per second, as in flight. Returns the way.</summary>
        public static float Glide(ref float v, float to, float rate, float dt)
        {
            float k = MathF.Exp(-rate*dt), off = v-to;
            v = to+off*k;
            return to*dt+(rate > 1e-4f ? off*(1-k)/rate : off*dt);
        }

        /// <summary>Turn an angle in degrees: quick at first, then settling, never faster than the body can. A heavy body needs its time.</summary>
        public static float Turn(float from, float to, float ease, float most, float dt)
        {
            float d = Angle(to-from), step = d*(1-MathF.Exp(-ease*dt)), limit = most*dt;
            return from+(step > limit ? limit : step < -limit ? -limit : step);
        }
        /// <summary>The same angle between -180 and 180.</summary>
        public static float Angle(float a)
        {
            a %= 360;
            return a > 180 ? a-360 : a < -180 ? a+360 : a;
        }

        // ---- what a body can reach, for tests, bots and level tools
        /// <summary>Height of a jump with the button held.</summary>
        public static float Height(MoveDef m) => m.Jump*m.Jump/(2*m.Gravity*m.Hang);
        /// <summary>Height with every jump in the air used at the top.</summary>
        public static float Highest(MoveDef m) => Height(m)+m.AirJumps*m.AirJump*m.AirJump/(2*m.Gravity*m.Hang);
        /// <summary>Seconds until the feet are back on the same height, button held.</summary>
        public static float AirTime(MoveDef m) => m.Jump/(m.Gravity*m.Hang)+MathF.Sqrt(2*Height(m)/(m.Gravity*m.Fall));
        /// <summary>Metres a sprinting jump carries over a gap.</summary>
        public static float Leap(MoveDef m) => m.Sprint*AirTime(m);
        /// <summary>Metres from full sprint to standing.</summary>
        public static float Braking(MoveDef m, float speed)
        {
            float x = speed, z = 0, way = 0;
            for (int i = 0; i < 2400 && x > .01f; i++)
            {
                Run(m, ref x, ref z, 0, 0, false, Piece, out float dx, out _);
                way += dx;
            }
            return way;
        }
        /// <summary>Seconds from standing to a share of the sprint.</summary>
        public static float Start(MoveDef m, float share = .9f)
        {
            float x = 0, z = 0;
            int i = 0;
            for (; i < 2400 && x < m.Sprint*share; i++) Run(m, ref x, ref z, m.Sprint, 0, true, Piece, out _, out _);
            return i*Piece;
        }
    }
}
