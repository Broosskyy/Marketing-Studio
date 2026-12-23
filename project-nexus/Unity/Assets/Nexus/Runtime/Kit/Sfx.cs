using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Audio: pooled 3D and 2D voices, loops, and stem based music that follows the action. Which class a sound belongs to, who gives up a voice when
    /// all are taken and which variant comes next is decided by Core/Sound/Mix.cs; this file only plays.
    /// </summary>
    public sealed class Sfx : MonoBehaviour
    {
        [Serializable] class Entry { public string name; public bool loop; public float gain = 1; public string kind; }
        [Serializable] class Bank { public Entry[] clips; }
        sealed class Group { public string Name; public int Id; public Bus Bus; public readonly List<string> Clips = new List<string>(); public Shuffle Order; public float LastT = -9; public Vector3 LastP; public float PrevT = -9; public Vector3 PrevP; }
        /// <summary>One sound that was asked for, for the report of the test bot.</summary>
        public struct Played { public string Name, Clip; public Bus Bus; public float Time, Volume, Loud; public long Ticks; public int Frame, Walls; public Vector3 At; public AudioSource Voice; }

        static Sfx me;
        static readonly Dictionary<string, Group> groups = new Dictionary<string, Group>();
        static readonly Dictionary<string, AudioClip> clips = new Dictionary<string, AudioClip>();
        static readonly Dictionary<string, float> gains = new Dictionary<string, float>();
        const int Voices = 40;
        AudioSource[] pool;
        AudioLowPassFilter[] filters;
        Mix.Voice[] state;
        float[] ends;
        class Track { public AudioSource Base, Top; public string Name; public float Vol; }
        Track now, old;
        float intensity, wantIntensity, duck;
        public static float Effects = .9f, Music = .55f;

        // ---- for the tests
        /// <summary>Names without a file. Must stay empty.</summary>
        public static readonly HashSet<string> Missing = new HashSet<string>();
        /// <summary>Everything that was played, only while the test bot runs.</summary>
        public static readonly List<Played> Log = new List<Played>();
        /// <summary>Sounds that got no voice, per class.</summary>
        public static readonly int[] Refused = new int[Mix.Classes];
        public static AudioSource[] Pool => me ? me.pool : null;

        public static void Create(Transform root)
        {
            groups.Clear();
            clips.Clear();
            gains.Clear();
            Missing.Clear();
            Log.Clear();
            Array.Clear(Refused, 0, Refused.Length);
            Quick();
            me = Kit.Child(root, "Audio").gameObject.AddComponent<Sfx>();
            var t = Resources.Load<TextAsset>("Audio/audio");
            if (t)
                foreach (var e in JsonUtility.FromJson<Bank>(t.text).clips)
                {
                    gains[e.name] = e.gain <= 0 ? 1 : e.gain;
                    Of(Family(e.name)).Clips.Add(e.name);
                }
            foreach (var g in groups.Values) g.Order = new Shuffle(g.Clips.Count, g.Id+Environment.TickCount%977);
            me.pool = new AudioSource[Voices];
            me.filters = new AudioLowPassFilter[Voices];
            me.state = new Mix.Voice[Voices];
            me.ends = new float[Voices];
            for (int i = 0; i < Voices; i++)
            {
                var s = Kit.Child(me.transform, "voice").gameObject.AddComponent<AudioSource>();
                s.playOnAwake = false;
                s.dopplerLevel = .2f;
                s.rolloffMode = AudioRolloffMode.Logarithmic;
                me.pool[i] = s;
                var f = me.filters[i] = s.gameObject.AddComponent<AudioLowPassFilter>();
                f.enabled = false;
            }
        }
        /// <summary>
        /// The stock buffer of 1024 samples adds 23 ms before anything is heard. Half of that is safe on desktop machines; phones keep the large one,
        /// because a missed buffer crackles.
        /// </summary>
        static void Quick()
        {
            if (Application.isMobilePlatform || Application.platform == RuntimePlatform.WebGLPlayer) return;
            var c = AudioSettings.GetConfiguration();
            if (c.dspBufferSize <= 512 && c.numRealVoices >= 56) return;
            c.dspBufferSize = 512;
            c.numRealVoices = 56;
            AudioSettings.Reset(c);
        }

        static string Family(string n) { int k = n.LastIndexOf('_'); return k > 0 && int.TryParse(n.Substring(k+1), out _) ? n.Substring(0, k) : n; }
        static Group Of(string name)
        {
            if (!groups.TryGetValue(name, out var g)) groups.Add(name, g = new Group { Name = name, Id = groups.Count, Bus = Mix.Class(name) });
            return g;
        }
        static AudioClip Load(string n)
        {
            if (clips.TryGetValue(n, out var c)) return c;
            clips.Add(n, c = Resources.Load<AudioClip>("Audio/"+n));
            if (!c)
            {
                Missing.Add(n);
                Debug.LogWarning("Nexus: missing sound "+n);
            }
            return c;
        }
        static AudioClip Next(Group g, out float gain)
        {
            string name = g.Clips.Count == 0 ? g.Name : g.Clips.Count == 1 ? g.Clips[0] : g.Clips[g.Order.Peek()];
            if (!gains.TryGetValue(name, out gain) || gain == 0) gain = 1;
            return Load(name);
        }
        /// <summary>The same sound twice at one place within the gap is one sound. Two enemies that call at the same moment are two.</summary>
        static bool Twice(Group g, Vector3 p, float gap)
        {
            float t = Time.unscaledTime;
            if (t < g.LastT) g.LastT = g.PrevT = -9;     // the clock started again
            if (t-g.LastT < gap && (p-g.LastP).sqrMagnitude < 9 || t-g.PrevT < gap && (p-g.PrevP).sqrMagnitude < 9) return true;
            g.PrevT = g.LastT;
            g.PrevP = g.LastP;
            g.LastT = t;
            g.LastP = p;
            return false;
        }

        int Voice(Bus bus, int name, float loud)
        {
            float t = Time.unscaledTime;
            for (int i = 0; i < pool.Length; i++)
            {
                state[i].Busy = pool[i].isPlaying;
                state[i].Left = ends[i]-t;
            }
            int at = Mix.Choose(state, bus, name, loud);
            if (at < 0) { Refused[(int)bus]++; return -1; }
            return at;
        }
        AudioSource Run(int i, Group g, AudioClip c, float vol, float pitch, float loud)
        {
            var s = pool[i];
            s.Stop();
            s.clip = c;
            s.loop = false;
            s.volume = vol;
            s.pitch = pitch;
            // Unity mutes the voices with the highest number first when the machine runs out.
            s.priority = 140-Mix.Of(g.Bus).Rank;
            if (g.Clips.Count > 1) g.Order.Take();
            state[i] = new Mix.Voice { Busy = true, Bus = g.Bus, Name = g.Id, Loud = loud };
            ends[i] = Time.unscaledTime+c.length/Mathf.Max(.1f, pitch);
            s.Play();
            return s;
        }
        static void Note(Group g, AudioClip c, float vol, float loud, int walls, Vector3 at, AudioSource s)
        {
            if (!Game.Auto || Log.Count > 60000) return;
            Log.Add(new Played { Name = g.Name, Clip = c.name, Bus = g.Bus, Time = Time.unscaledTime, Ticks = System.Diagnostics.Stopwatch.GetTimestamp(), Frame = Time.frameCount, Volume = vol, Loud = loud, Walls = walls, At = at, Voice = s });
        }

        /// <summary>Play at a place. near is the distance up to which it is heard in full; null when it would not be heard or no voice is free.</summary>
        public static AudioSource Play(string name, Vector3 pos, float vol = 1, float pitch = 1, float near = 6, float gap = .03f)
        {
            if (!me || name == null) return null;
            // General sounds of movement become those of the body that makes them.
            var h = Game.Hero;
            if (h && (pos-h.transform.position).sqrMagnitude < 4.5f) if ((name = h.Speaks(name, ref vol, ref pitch)) == null) return null;
            var g = Of(name);
            var d = Mix.Of(g.Bus);
            if (Twice(g, pos, Mathf.Max(gap, d.Gap))) return null;
            var c = Next(g, out float gain);
            if (!c) return null;
            Vector3 ear = Cam.View ? Cam.View.transform.position : pos;
            float far = (pos-ear).magnitude, v = vol*gain*Effects, loud = v*Mix.Fade(far, near);
            if (loud < Mix.Silent) return null;
            int walls = d.Walls && far > 3 ? Walls(ear, pos, far) : 0;
            Mix.Behind(walls, out float through, out float cutoff);
            cutoff = Mathf.Min(cutoff, Mix.Air(far));
            int i = me.Voice(g.Bus, g.Id, loud*through);
            if (i < 0) return null;
            var s = me.pool[i];
            s.transform.position = pos;
            s.spatialBlend = 1;
            s.minDistance = near;
            s.maxDistance = near*55;
            var f = me.filters[i];
            f.enabled = cutoff < 16000;
            if (f.enabled) f.cutoffFrequency = cutoff;
            me.Run(i, g, c, v*through, pitch*Kit.R(.96f, 1.04f)*Mathf.Lerp(.55f, 1, Mathf.Clamp01(Time.timeScale)), loud*through);
            Note(g, c, v*through, loud*through, walls, pos, s);
            return s;
        }
        /// <summary>0, 1 or 2 walls between ear and sound: one ray from each side, two different walls when they do not meet at the same one.</summary>
        static int Walls(Vector3 ear, Vector3 at, float far)
        {
            Vector3 d = (at-ear)/far;
            // Stop short of the source: most sounds begin on the surface they belong to.
            if (!Physics.Raycast(ear, d, out var a, far-.8f, L.Sight, QueryTriggerInteraction.Ignore)) return 0;
            return Physics.Raycast(at-d*.8f, -d, out var b, far-.8f, L.Sight, QueryTriggerInteraction.Ignore) && far-.8f-b.distance-a.distance > 1.5f ? 2 : 1;
        }

        public static AudioSource Ui(string name, float vol = 1, float pitch = 1)
        {
            if (!me || name == null) return null;
            var g = Of(name);
            if (Twice(g, Vector3.zero, Mix.Of(g.Bus).Gap)) return null;
            var c = Next(g, out float gain);
            if (!c) return null;
            float v = vol*gain*Effects;
            int i = me.Voice(g.Bus, g.Id, v);
            if (i < 0) return null;
            var s = me.pool[i];
            s.spatialBlend = 0;
            me.filters[i].enabled = false;
            me.Run(i, g, c, v, pitch, v);
            Note(g, c, v, v, 0, Vector3.zero, s);
            return s;
        }
        public static IEnumerable<string> Names => gains.Keys;
        public static bool Knows(string name) => gains.ContainsKey(name) || groups.TryGetValue(name, out var g) && g.Clips.Count > 0;
        public static float Gain(string clip) => gains.TryGetValue(clip, out float g) ? g : 1;
        public static AudioSource Audition(string name) => Ui(name);

        public static AudioSource Loop(string name, Transform parent, float near = 5, bool flat = false)
        {
            var s = Kit.Child(parent, "loop_"+name).gameObject.AddComponent<AudioSource>();
            s.clip = Load(name);
            s.loop = true;
            s.playOnAwake = false;
            s.volume = 0;
            s.spatialBlend = flat ? 0 : 1;
            s.minDistance = near;
            s.maxDistance = near*50;
            s.dopplerLevel = .4f;
            s.priority = 100;
            if (s.clip) { s.time = UnityEngine.Random.value*s.clip.length*.9f; s.Play(); }
            return s;
        }
        /// <summary>A source of its own that somebody starts and stops, such as the charge of a weapon.</summary>
        public static void Set(AudioSource s, string clip, float vol) { s.clip = Load(clip); s.volume = vol*Gain(clip)*Effects; }

        // ---- music
        public static void Song(string baseName, string topName = null, float fade = 1.6f) { if (me) me.Switch(baseName, topName); }
        public static string Playing => me && me.now != null ? me.now.Name : "";
        public static void Intensity(float v) { if (me) me.wantIntensity = v; }
        public static void Duck(float seconds) { if (me) me.duck = Mathf.Max(me.duck, seconds); }
        void Switch(string b, string t)
        {
            if (now != null && now.Name == b) return;
            if (old != null) Destroy(old.Base.gameObject);
            old = now;
            now = new Track { Name = b };
            var g = Kit.Child(transform, "music_"+b).gameObject;
            AudioSource S(string n)
            {
                var s = g.AddComponent<AudioSource>();
                s.clip = n == null ? null : Load(n);
                s.loop = true;
                s.spatialBlend = 0;
                s.volume = 0;
                s.ignoreListenerPause = true;
                s.priority = 0;
                return s;
            }
            now.Base = S(b);
            now.Top = S(t);
            double at = AudioSettings.dspTime+.12;
            if (now.Base.clip) now.Base.PlayScheduled(at);
            if (now.Top.clip) now.Top.PlayScheduled(at);
        }
        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            intensity = Mathf.MoveTowards(intensity, wantIntensity, dt*.7f);
            duck = Mathf.Max(0, duck-dt);
            float d = Mathf.Lerp(1, .25f, Mathf.Clamp01(duck*2));
            if (now != null)
            {
                now.Vol = Mathf.MoveTowards(now.Vol, 1, dt/1.5f);
                now.Base.volume = now.Vol*Music*d;
                now.Top.volume = now.Vol*Music*intensity*d;
            }
            if (old != null)
            {
                old.Vol = Mathf.MoveTowards(old.Vol, 0, dt/1.5f);
                old.Base.volume = old.Vol*Music*d;
                old.Top.volume = Mathf.Min(old.Top.volume, old.Vol*Music);
                if (old.Vol <= 0) { Destroy(old.Base.gameObject); old = null; }
            }
        }
    }
}
