using System;

namespace Nexus
{
    /// <summary>The last few seconds of frame times: average, percentiles, share of slow frames.</summary>
    public sealed class FrameStats
    {
        readonly float[] ring, sorted;
        int next;
        public int Count { get; private set; }

        public FrameStats(int size = 240)
        {
            ring = new float[size];
            sorted = new float[size];
        }

        public void Add(float ms)
        {
            ring[next] = ms;
            next = (next+1)%ring.Length;
            if (Count < ring.Length) Count++;
        }

        public float Average
        {
            get
            {
                float sum = 0;
                for (int i = 0; i < Count; i++) sum += ring[i];
                return Count > 0 ? sum/Count : 0;
            }
        }

        /// <summary>Frame time that a share q of the frames does not exceed.</summary>
        public float Percentile(float q)
        {
            if (Count == 0) return 0;
            Array.Copy(ring, sorted, Count);
            Array.Sort(sorted, 0, Count);
            return sorted[Math.Min(Count-1, Math.Max(0, (int)Math.Ceiling(Count*q)-1))];
        }
    }
}
