using System;

namespace Nexus
{
    /// <summary>
    /// Ceiling of the whole mix. Forty voices and music can add up to more than the sound card takes, and what is cut off there crackles. This turns
    /// everything down for a moment instead: within a block it looks ahead and is down before the peak comes. Quiet passages pass unchanged.
    /// </summary>
    public sealed class Limiter
    {
        public const float Ceiling = .89f;      // one decibel below the top, for what a compressed copy adds
        readonly float down, up;
        float gain = 1;
        float[] need = new float[0];
        /// <summary>Deepest cut since the start, 1 is none.</summary>
        public float Deepest { get; private set; } = 1;
        public Limiter(int rate) { down = 1/(.0015f*rate); up = 1/(.18f*rate); }

        public void Run(float[] d, int channels)
        {
            int n = channels > 0 ? d.Length/channels : 0;
            if (n == 0) return;
            if (need.Length < n) need = new float[n];
            bool calm = gain >= 1;
            for (int i = 0, k = 0; i < n; i++)
            {
                float peak = 0;
                for (int c = 0; c < channels; c++, k++) { float a = Math.Abs(d[k]); if (a > peak) peak = a; }
                need[i] = peak > Ceiling ? Ceiling/peak : 1;
                if (peak > Ceiling) calm = false;
            }
            if (calm) return;
            for (int i = n-2; i >= 0; i--) if (need[i] > need[i+1]+down) need[i] = need[i+1]+down;
            for (int i = 0, k = 0; i < n; i++)
            {
                gain = Math.Min(need[i], Math.Min(1, gain+up));
                if (gain < Deepest) Deepest = gain;
                for (int c = 0; c < channels; c++, k++) d[k] *= gain;
            }
        }
    }
}
