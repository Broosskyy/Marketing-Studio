using System;

namespace Nexus
{
    /// <summary>Lap timing over ordered gates. A gate only counts in sequence, so shortcuts do not work.</summary>
    public sealed class RaceClock
    {
        public readonly int Gates, Laps; public int Next { get; private set; } public int Lap { get; private set; } public float Time { get; private set; } public float LapTime { get; private set; } public float Best { get; private set; } = float.MaxValue; public bool Running { get; private set; } public bool Done { get; private set; }
        public RaceClock(int gates, int laps) { if (gates < 2 || laps < 1) throw new ArgumentException("A race needs at least two gates and one lap"); Gates = gates; Laps = laps; }
        public void Start() { Next = 1 % Gates; Lap = 1; Time = LapTime = 0; Running = true; Done = false; }
        public void Stop() => Running = false;
        public void Tick(float dt) { if (Running) { Time += dt; LapTime += dt; } }
        /// <summary>Report that gate i was crossed. Returns true if it was the expected one.</summary>
        public bool Cross(int i) { if (!Running || i != Next) return false; Next = (Next+1)%Gates; if (i == 0) { Best = Math.Min(Best, LapTime); LapTime = 0; if (Lap >= Laps) { Running = false; Done = true; } else Lap++; } return true; }
        public float Progress => Done ? Laps : Math.Max(0, Lap-1)+((Next+Gates-1)%Gates)/(float)Gates;
        /// <summary>0 none, 1 bronze, 2 silver, 3 gold.</summary>
        public static int Medal(float t, float gold) => t <= gold ? 3 : t <= gold*1.15f ? 2 : t <= gold*1.4f ? 1 : 0;
        public static string Format(float t) => t >= float.MaxValue || t < 0 ? "--:--.--" : $"{(int)t/60}:{(int)t%60:00}.{(int)(t*100)%100:00}";
    }
}
