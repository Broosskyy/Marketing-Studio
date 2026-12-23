using System;

namespace Nexus
{
    /// <summary>
    /// Decides how far a phone holds back: from the heat the system reports, its forecast and warnings about memory.
    /// It gives way at once and recovers slowly, otherwise picture and speed would swing with the temperature.
    /// Engine free: feed it readings, read Now, Cap, Scale, Sparks, MaxLevel and Textures.
    /// </summary>
    public sealed class HeatGuard
    {
        public enum Step { Free, Warm, Hot, Critical }

        /// <summary>Seconds of calmer readings before one step is given back.</summary>
        public const float Calm = 45;
        /// <summary>Two memory warnings within this many seconds are one more step, not a new start.</summary>
        public const float Together = 90;

        public Step Now { get; private set; }
        /// <summary>Texture sizes given back after memory warnings, 0..2. Not taken again until the game restarts: the system was close to closing it.</summary>
        public int Textures { get; private set; }
        /// <summary>Levels taken off after memory warnings that came although the textures were small already.</summary>
        public int Memory { get; private set; }

        float below, sinceWarning = 1e9f;

        /// <summary>
        /// status: 0 none, 1 light, 2 moderate, 3 severe and more, -1 unknown. headroom: 1 is the severe limit, NaN or negative when unknown.
        /// True when the step has changed.
        /// </summary>
        public bool Feed(int status, float headroom, float dt)
        {
            sinceWarning += dt;
            var want = Wanted(status, headroom);
            if (want >= Now) below = 0;
            if (want == Now) return false;
            if (want > Now) { Now = want; return true; }
            if ((below += dt) < Calm) return false;
            below = 0;
            Now--;
            return true;
        }

        public static Step Wanted(int status, float headroom)
        {
            bool known = headroom > 0;   // false for NaN as well
            if (status >= 3 || known && headroom >= 1) return Step.Critical;
            if (status == 2 || known && headroom >= .92f) return Step.Hot;
            if (status == 1 || known && headroom >= .82f) return Step.Warm;
            return Step.Free;
        }

        /// <summary>The system is short of memory. Gives back texture sizes first, then quality levels. False when nothing is left to give.</summary>
        public bool LowMemory()
        {
            bool again = sinceWarning < 2;   // several callbacks for one event
            sinceWarning = 0;
            if (again) return false;
            if (Textures < 2) { Textures++; return true; }
            if (Memory < 3) { Memory++; return true; }
            return false;
        }

        /// <summary>Frames per second to aim for, on a display with the given refresh rate.</summary>
        public int Cap(int wanted, int refresh)
        {
            int top = Now == Step.Critical ? 30 : Now == Step.Hot ? 45 : Now == Step.Warm ? 60 : int.MaxValue;
            return Pace(Math.Min(wanted <= 0 ? refresh : wanted, top), refresh);
        }

        /// <summary>The highest rate the display can show evenly that is not above the wish: 45 becomes 40 on a 120 Hz display and 30 on a 60 Hz one. Other numbers would stutter.</summary>
        public static int Pace(int wanted, int refresh)
        {
            int best = 30;
            foreach (int r in Handheld.Rates(refresh)) if (r <= wanted) best = r;
            return best;
        }

        public float Scale => Now == Step.Critical ? .72f : Now == Step.Hot ? .82f : Now == Step.Warm ? .92f : 1;
        public float Sparks => Now == Step.Critical ? .5f : Now == Step.Hot ? .7f : 1;
        /// <summary>Highest quality level the automatic adjustment may use.</summary>
        public int MaxLevel(int limit) => Math.Max(0, Math.Min(limit, Now == Step.Critical ? 0 : Now == Step.Hot ? 1 : limit)-Memory);
    }
}
