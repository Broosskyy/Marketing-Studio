using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Audio: pooled 3D and 2D voices with random variants, loops, and stem based music that follows the action.</summary>
    public sealed class Sfx : MonoBehaviour
    {
        [Serializable] class Entry { public string name; public bool loop; public float gain = 1; public string kind; }
        [Serializable] class Bank { public Entry[] clips; }
        static Sfx me; static readonly Dictionary<string, List<string>> groups = new Dictionary<string, List<string>>(); static readonly Dictionary<string, AudioClip> clips = new Dictionary<string, AudioClip>(); static readonly Dictionary<string, float> gains = new Dictionary<string, float>(); static readonly Dictionary<string, float> last = new Dictionary<string, float>();
        AudioSource[] pool; int next; readonly List<AudioSource> loops = new List<AudioSource>(); readonly List<float> loopGain = new List<float>();
        class Track { public AudioSource Base, Top; public string Name; public float Vol; } Track now, old; float intensity, wantIntensity; float duck;
        public static float Effects = .9f, Music = .55f;

        public static void Create(Transform root)
        {
            groups.Clear(); clips.Clear(); gains.Clear(); last.Clear(); me = Kit.Child(root, "Audio").gameObject.AddComponent<Sfx>(); var t = Resources.Load<TextAsset>("Audio/audio"); if (t) foreach (var e in JsonUtility.FromJson<Bank>(t.text).clips) { gains[e.name] = e.gain <= 0 ? 1 : e.gain; string g = Group(e.name); if (!groups.TryGetValue(g, out var l)) groups.Add(g, l = new List<string>()); l.Add(e.name); }
            me.pool = new AudioSource[36]; for (int i = 0; i < me.pool.Length; i++) { var s = Kit.Child(me.transform, "voice").gameObject.AddComponent<AudioSource>(); s.playOnAwake = false; s.dopplerLevel = .2f; s.rolloffMode = AudioRolloffMode.Logarithmic; me.pool[i] = s; }
        }
        static string Group(string n) { int k = n.LastIndexOf('_'); return k > 0 && int.TryParse(n.Substring(k+1), out _) ? n.Substring(0, k) : n; }
        static AudioClip Load(string n) { if (!clips.TryGetValue(n, out var c)) { clips.Add(n, c = Resources.Load<AudioClip>("Audio/"+n)); if (!c) Debug.LogWarning("Nexus: missing sound "+n); } return c; }
        static AudioClip Any(string name, out float gain) { gain = 1; if (groups.TryGetValue(name, out var l)) name = l[UnityEngine.Random.Range(0, l.Count)]; gains.TryGetValue(name, out gain); if (gain == 0) gain = 1; return Load(name); }
        static bool Busy(string name, float gap) { float t = Time.unscaledTime; if (last.TryGetValue(name, out float l) && t-l < gap && t >= l) return true; last[name] = t; return false; }

        AudioSource Voice() { for (int i = 0; i < pool.Length; i++) { next = (next+1)%pool.Length; if (!pool[next].isPlaying) return pool[next]; } next = (next+1)%pool.Length; return pool[next]; }
        public static AudioSource Play(string name, Vector3 pos, float vol = 1, float pitch = 1, float near = 6, float gap = .03f)
        {
            if (!me || Busy(name, gap)) return null; var c = Any(name, out float g); if (!c) return null; var s = me.Voice(); s.transform.position = pos; s.spatialBlend = 1; s.minDistance = near; s.maxDistance = near*55; s.clip = c; s.volume = vol*g*Effects; s.pitch = pitch*Kit.R(.96f, 1.04f)*Mathf.Lerp(.55f, 1, Mathf.Clamp01(Time.timeScale)); s.loop = false; s.Play(); return s;
        }
        public static AudioSource Ui(string name, float vol = 1, float pitch = 1) { if (!me || Busy(name, .02f)) return null; var c = Any(name, out float g); if (!c) return null; var s = me.Voice(); s.spatialBlend = 0; s.clip = c; s.volume = vol*g*Effects; s.pitch = pitch; s.loop = false; s.Play(); return s; }
        public static IEnumerable<string> Names => gains.Keys; public static AudioSource Audition(string name) => Ui(name);
        public static AudioSource Loop(string name, Transform parent, float near = 5, bool flat = false) { var s = Kit.Child(parent, "loop_"+name).gameObject.AddComponent<AudioSource>(); s.clip = Any(name, out float g); s.loop = true; s.playOnAwake = false; s.volume = 0; s.spatialBlend = flat ? 0 : 1; s.minDistance = near; s.maxDistance = near*50; s.dopplerLevel = .4f; if (s.clip) { s.time = UnityEngine.Random.value*s.clip.length*.9f; s.Play(); } return s; }

        // ---- music
        public static void Song(string baseName, string topName = null, float fade = 1.6f) { if (me) me.Switch(baseName, topName); }
        public static void Intensity(float v) { if (me) me.wantIntensity = v; }
        public static void Duck(float seconds) { if (me) me.duck = Mathf.Max(me.duck, seconds); }
        void Switch(string b, string t)
        {
            if (now != null && now.Name == b) return; if (old != null) { Destroy(old.Base.gameObject); } old = now; now = new Track { Name = b }; var g = Kit.Child(transform, "music_"+b).gameObject; AudioSource S(string n) { var s = g.AddComponent<AudioSource>(); s.clip = n == null ? null : Load(n); s.loop = true; s.spatialBlend = 0; s.volume = 0; s.ignoreListenerPause = true; s.priority = 0; return s; }
            now.Base = S(b); now.Top = S(t); double at = AudioSettings.dspTime+.12; if (now.Base.clip) now.Base.PlayScheduled(at); if (now.Top.clip) now.Top.PlayScheduled(at);
        }
        void Update()
        {
            float dt = Time.unscaledDeltaTime; intensity = Mathf.MoveTowards(intensity, wantIntensity, dt*.7f); duck = Mathf.Max(0, duck-dt); float d = Mathf.Lerp(1, .25f, Mathf.Clamp01(duck*2));
            if (now != null) { now.Vol = Mathf.MoveTowards(now.Vol, 1, dt/1.5f); now.Base.volume = now.Vol*Music*d; now.Top.volume = now.Vol*Music*intensity*d; }
            if (old != null) { old.Vol = Mathf.MoveTowards(old.Vol, 0, dt/1.5f); old.Base.volume = old.Vol*Music*d; old.Top.volume = Mathf.Min(old.Top.volume, old.Vol*Music); if (old.Vol <= 0) { Destroy(old.Base.gameObject); old = null; } }
        }
    }
}
