using UnityEngine;

namespace Nexus
{
    /// <summary>A being shown on the stage of the Atelier: it comes into being there as it does in the world, then stands and breathes.</summary>
    public sealed class BeingFigure
    {
        readonly Guise g; readonly ShiftWay way; float t; int stage, mark; bool runs;
        public BeingFigure(string id, Transform stand) { g = Guise.For(Game.Hero, id, stand); way = Shifts.Get(Forms.Get(id).Way); if (g != null) { g.K = 1; g.On = true; } }
        public void Replay() { t = 0; stage = mark = 0; runs = true; if (g != null) { g.K = 0; g.On = false; } }
        public void Tick(float dt)
        {
            if (g == null) return; dt = Mathf.Min(dt, .04f);
            if (runs)
            {
                t += dt; var s = way.In[stage]; while (mark < s.Marks.Length && s.Marks[mark].at <= t) g.Mark(s.Marks[mark++].name);
                float before = 0; for (int i = 0; i < stage; i++) before += way.In[i].Length; g.K = Mathf.Min(1, (before+t)/way.InLength);
                if (t >= s.Length) { if (s.Switch) g.On = true; t -= s.Length; mark = 0; if (++stage >= way.In.Length) { runs = false; g.K = 1; g.On = true; } }
            }
            g.Show(dt);
        }
        public void Drop() => g?.Drop();
    }
}
