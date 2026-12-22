using System;

namespace Nexus
{
    /// <summary>
    /// Keeps the frame time near a target. First it lowers the render scale in small steps, only when that is used up it drops a quality level.
    /// It climbs back slowly and remembers which level was too much, so that the picture does not swing between two states.
    /// Engine free: feed it frame times, read Scale and Level.
    /// </summary>
    public sealed class FrameGovernor
    {
        public enum Change { None, Scale, Level }

        public float TargetMs = 1000/60f, MinScale = .6f;
        public int Level, MinLevel, MaxLevel;
        public float Scale { get; private set; } = 1;
        /// <summary>80th percentile of the last window in milliseconds.</summary>
        public float Typical { get; private set; }

        const float Window = 1.5f, Over = 1.10f, Under = .74f, Hitch = 250, HoldLevel = 180;
        readonly float[] frames = new float[512];
        int count, tooMuch = int.MaxValue;
        float windowTime, slow, fast, wait, hold;

        public FrameGovernor(int level, int min, int max)
        {
            Reset(level, min, max);
        }

        public void Reset(int level, int min, int max)
        {
            Level = level;
            MinLevel = min;
            MaxLevel = max;
            Scale = 1;
            count = 0;
            windowTime = slow = fast = hold = 0;
            wait = 3;
            tooMuch = int.MaxValue;
        }

        /// <summary>One frame. ms is the measured cost, dt the time that has passed.</summary>
        public Change Feed(float ms, float dt)
        {
            if (hold > 0 && (hold -= dt) <= 0) tooMuch = int.MaxValue;
            if (wait > 0) { wait -= dt; return Change.None; }
            if (ms > Hitch || ms <= 0) return Change.None;   // loading, focus loss
            if (count < frames.Length) frames[count++] = ms;
            windowTime += dt;
            if (windowTime < Window || count < 12) return Change.None;
            Array.Sort(frames, 0, count);
            Typical = frames[(int)(count*.8f)];
            float seconds = windowTime;
            count = 0;
            windowTime = 0;
            return Judge(seconds);
        }

        Change Judge(float seconds)
        {
            if (Typical > TargetMs*Over)
            {
                fast = 0;
                slow += seconds;
                if (Scale > MinScale+.001f)
                {
                    float step = Clamp((float)Math.Sqrt(TargetMs/Typical), .86f, .97f);
                    Scale = Math.Max(MinScale, Scale*step);
                    slow = 0;
                    wait = .5f;
                    return Change.Scale;
                }
                if (slow < 6 || Level <= MinLevel) return Change.None;
                tooMuch = Level;
                hold = HoldLevel;
                Level--;
                Scale = Math.Max(MinScale, .85f);
                slow = 0;
                wait = 4;
                return Change.Level;
            }
            slow = 0;
            if (Typical >= TargetMs*Under) { fast = 0; return Change.None; }
            fast += seconds;
            if (Scale < .999f)
            {
                if (fast < 4) return Change.None;
                Scale = Math.Min(1, Scale+.05f);
                fast = 1.5f;
                return Change.Scale;
            }
            if (fast < 20 || Level >= MaxLevel || Level+1 >= tooMuch) return Change.None;
            Level++;
            fast = 0;
            wait = 6;
            return Change.Level;
        }

        static float Clamp(float v, float a, float b) => v < a ? a : v > b ? b : v;
    }
}
