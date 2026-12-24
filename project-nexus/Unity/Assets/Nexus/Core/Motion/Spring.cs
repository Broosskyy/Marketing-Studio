using System;

namespace Nexus
{
    /// <summary>
    /// Critically damped follower: as quick as possible without swinging past the goal, and with a speed of its own, so a new goal bends the way instead of
    /// breaking it. Solved exactly, therefore the same at every frame rate.
    /// </summary>
    public struct Follow
    {
        public float X, V;

        public Follow(float x)
        {
            X = x;
            V = 0;
        }
        /// <summary>Seconds is roughly the time to the goal: after it about nine tenths are done.</summary>
        public float To(float goal, float seconds, float dt)
        {
            if (seconds <= .001f || dt <= 0)
            {
                if (seconds <= .001f) Set(goal);
                return X;
            }
            float w = 3.9f/seconds, a = X-goal, b = V+w*a, e = MathF.Exp(-w*dt);
            X = goal+(a+b*dt)*e;
            V = (V-w*b*dt)*e;
            return X;
        }
        /// <summary>Stand still at a value.</summary>
        public void Set(float x)
        {
            X = x;
            V = 0;
        }
        /// <summary>Never beyond a limit, and no speed into it.</summary>
        public void Most(float limit)
        {
            if (X <= limit) return;
            X = limit;
            if (V > 0) V = 0;
        }
    }
}
