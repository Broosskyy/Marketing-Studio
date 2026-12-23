using UnityEngine;

namespace Nexus
{
    /// <summary>Locomotion: which steps the legs take and how fast they run.</summary>
    public sealed partial class Rig
    {
        /// <summary>Walk, run and sprint share one phase, so feet stay in step while the speed changes.</summary>
        public void Move(float speed, bool backwards = false, float blend = .16f) { string n = backwards ? "back" : "move"; if (cur != n) { from.Set(basePose); cur = n; clip = null; fade = 0; fadeLen = blend; moving = true; } moveSpeed = speed; }

        void SampleBase(float dt)
        {
            if (moving)
            {
                bool back = cur == "back"; float s = Mathf.Max(.2f, moveSpeed); RigClip a, b; float k; if (back) { a = b = AnimBank.Get("run_back"); k = 0; } else if (s < 1.45f) { a = b = AnimBank.Get("walk"); k = 0; } else if (s < 5.6f) { a = AnimBank.Get("walk"); b = AnimBank.Get("run"); k = Mathf.InverseLerp(1.45f, 5.6f, s); } else { a = AnimBank.Get("run"); b = AnimBank.Get("sprint"); k = Mathf.InverseLerp(5.6f, 9.6f, s); }
                float len = Mathf.Lerp(a.Length, b.Length, k), native = Mathf.Lerp(a.speed, b.speed, k), rate = Mathf.Clamp(s/native, .35f, 1.7f)/len, old = phase; phase += dt*rate; foreach (var e in a.events) { float t = e.t/a.Length; if (old < t && phase >= t) Event?.Invoke(e.name); } if (phase >= 1) phase -= 1;
                AnimBank.Sample(a, phase*a.Length, tmpA); if (k > 0) { AnimBank.Sample(b, phase*b.Length, tmpB); AnimBank.Blend(tmpA, tmpB, k, mix); } else mix.Set(tmpA);
                if (s < .9f) { AnimBank.Sample(AnimBank.Get("idle"), Time.time, tmpB); AnimBank.Blend(tmpB, mix, s/.9f, tmpA); mix.Set(tmpA); }
            }
            else { float o = time; time += dt; Fire(clip, o, time); if (clip.loop && time > clip.Length) time -= clip.Length; AnimBank.Sample(clip, time, mix); }
            if (fade < 1) { fade = Mathf.Min(1, fade+dt/fadeLen); AnimBank.Blend(from, mix, Kit.Ease(fade), basePose); } else basePose.Set(mix);
        }
    }
}
