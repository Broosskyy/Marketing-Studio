using System;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// The lamps of the city. The layout has hundreds, a pool of lights stands in for those that matter most on the screen right now.
    /// A lamp that is chosen or dropped fades, and one that is already lit keeps an advantage, so nothing flickers while walking.
    /// The strongest few also cast shadows: a second light in the same spot that points down.
    /// </summary>
    public sealed class Lamps
    {
        public struct Lamp
        {
            public Vector3 P;
            public Color C;
            public float Range, Power;
            /// <summary>The room it hangs in, filled in by the pool.</summary>
            public Ambience.Room Room;
        }

        sealed class Slot
        {
            public Light L;
            public int Lamp = -1, Shade = -1;
            public float On;
            public bool Keep;
        }
        sealed class Shade
        {
            public Light L;
            public int Slot = -1;
            public float On;
            public bool Keep;
        }

        const float Pause = .15f, Reach = 130;
        readonly Lamp[] lamps;
        readonly float[] score;
        readonly int[] order;
        readonly Slot[] slots;
        readonly Shade[] shades;
        readonly bool[] held;
        float next;

        /// <summary>How many lamps shine and how many of them cast shadows, for checks and the performance display.</summary>
        public int Lit { get; private set; }
        public int Shaded { get; private set; }
        /// <summary>Largest change of a single lamp in this frame, 1 is its full strength.</summary>
        public float Step { get; private set; }

        public Lamps(Transform parent, Lamp[] source)
        {
            lamps = source;
            score = new float[source.Length];
            order = new int[source.Length];
            held = new bool[source.Length];
            for (int i = 0; i < lamps.Length; i++) lamps[i].Room = Ambience.At(lamps[i].P);
            int most = 0, shadows = 0;
            foreach (var p in Profiles.All) { most = Mathf.Max(most, p.Lamps); shadows = Mathf.Max(shadows, p.LampShadows); }
            slots = new Slot[most];
            shades = new Shade[shadows];
            for (int i = 0; i < most; i++) slots[i] = new Slot { L = Make(parent, "lamp", LightType.Point) };
            for (int i = 0; i < shadows; i++)
            {
                var l = Make(parent, "lamp shadow", LightType.Spot);
                l.transform.rotation = Quaternion.LookRotation(Vector3.down, Vector3.forward);
                l.spotAngle = 140;
                l.innerSpotAngle = 60;
                l.shadows = LightShadows.Soft;
                l.shadowStrength = .8f;
                l.shadowBias = .06f;
                l.shadowNormalBias = .5f;
                l.shadowNearPlane = .35f;
                shades[i] = new Shade { L = l };
            }
        }
        static Light Make(Transform parent, string name, LightType type)
        {
            var l = Kit.Child(parent, name).gameObject.AddComponent<Light>();
            l.type = type;
            l.shadows = LightShadows.None;
            l.enabled = false;
            return l;
        }

        /// <summary>Brightness of a lamp now. Rooms keep theirs around the clock, the street goes by the light outside.</summary>
        /// <summary>A lamp an arm away from a speaking face would burn the skin out in the picture.</summary>
        static float Beside(Vector3 p) => Conversation.Active ? Mathf.Clamp((p-Conversation.Face).sqrMagnitude/20, .12f, 1) : 1;
        float Level(in Lamp l)
        {
            if (l.Room != null) return l.Room.Def.lamp;
            var g = Ambience.Table.grade;
            return Mathf.Lerp(Mathf.InverseLerp(.35f, 1, Look.Now.Grey)*g.lampGrey, g.lampNight, Mathf.InverseLerp(.2f, .65f, Look.Night));
        }

        /// <summary>Share of the picture a lamp can light: strength times reach against distance. Behind the camera and in other rooms it counts less.</summary>
        float Weigh(in Lamp l, Vector3 eye, Vector3 look, Ambience.Room room)
        {
            Vector3 d = l.P-eye;
            float m = d.magnitude;
            if (m > Reach) return 0;
            float level = Level(l);
            if (level < .02f) return 0;
            float near = Mathf.Max(m, l.Range*.6f), v = l.Power*level*l.Range*l.Range/(near*near);
            if (m > l.Range) v *= Mathf.Lerp(.12f, 1, Mathf.InverseLerp(-.1f, .55f, Vector3.Dot(d, look)/m));
            if (l.Room != room && (l.Room == null || l.Room.Def.inside)) v *= m < 14 ? .5f : .2f;
            return v*Mathf.Clamp01((Reach-m)/20);
        }

        public void Tick(Camera view, float dt, bool jump)
        {
            var p = Profiles.Now;
            if ((next -= dt) <= 0 || jump) { next = Pause; Choose(view.transform.position, view.transform.forward, Mathf.Min(p.Lamps, slots.Length), Mathf.Min(p.LampShadows, shades.Length)); }
            // A frame that hangs must not let a lamp jump.
            float step = jump ? 1 : Mathf.Min(dt, .05f)/.4f;
            Lit = Shaded = 0;
            Step = 0;
            foreach (var s in shades)
            {
                var o = s.Slot >= 0 ? slots[s.Slot] : null;
                s.On = Mathf.MoveTowards(s.On, s.Keep && o != null && o.Lamp >= 0 ? 1 : 0, step*.5f);
                bool on = o != null && o.Lamp >= 0 && s.On > 0;
                if (s.L.enabled != on) s.L.enabled = on;
                if (!on) { if (o != null) o.Shade = -1; s.Slot = -1; continue; }
                ref var l = ref lamps[o.Lamp];
                s.L.transform.position = l.P;
                s.L.color = l.C;
                s.L.range = l.Range*1.15f;
                s.L.intensity = l.Power*Level(l)*o.On*s.On*.8f*Beside(l.P);
                Shaded++;
            }
            foreach (var s in slots)
            {
                if (s.Lamp < 0) continue;
                float old = s.On;
                s.On = Mathf.MoveTowards(s.On, s.Keep ? 1 : 0, step);
                if (!jump) Step = Mathf.Max(Step, Mathf.Abs(s.On-old));
                ref var l = ref lamps[s.Lamp];
                if (s.On <= 0 && !s.Keep) { held[s.Lamp] = false; s.Lamp = -1; s.L.enabled = false; continue; }
                s.L.transform.position = l.P;
                s.L.color = l.C;
                s.L.range = l.Range;
                float shade = s.Shade >= 0 ? shades[s.Shade].On : 0;
                s.L.intensity = l.Power*Level(l)*s.On*(1-shade*.8f)*Beside(l.P);
                if (!s.L.enabled) s.L.enabled = true;
                Lit++;
            }
        }

        void Choose(Vector3 eye, Vector3 look, int max, int shadows)
        {
            var room = Ambience.In;
            int n = 0;
            for (int i = 0; i < lamps.Length; i++)
            {
                float v = Weigh(lamps[i], eye, look, room);
                if (v < .012f) continue;
                if (held[i]) v *= 1.35f;
                score[n] = -v;
                order[n++] = i;
            }
            Array.Sort(score, order, 0, n);
            n = Mathf.Min(n, max);
            foreach (var s in slots)
            {
                s.Keep = false;
                for (int i = 0; i < n && !s.Keep; i++) s.Keep = s.Lamp >= 0 && order[i] == s.Lamp;
            }
            int busy = 0;
            foreach (var s in slots) if (s.Lamp >= 0) busy++;
            for (int i = 0; i < n; i++)
            {
                if (held[order[i]] || busy >= max) continue;
                foreach (var s in slots)
                {
                    if (s.Lamp >= 0) continue;
                    s.Lamp = order[i];
                    s.On = 0;
                    s.Keep = true;
                    held[s.Lamp] = true;
                    busy++;
                    break;
                }
            }
            // Shadows go to the first lamps of the list that hang close enough to see them.
            foreach (var s in shades) s.Keep = false;
            int given = 0;
            for (int i = 0; i < n && given < shadows; i++)
            {
                ref var l = ref lamps[order[i]];
                if ((l.P-eye).sqrMagnitude > 34*34) continue;
                int slot = -1;
                for (int k = 0; k < slots.Length && slot < 0; k++) if (slots[k].Lamp == order[i]) slot = k;
                if (slot < 0) continue;
                given++;
                if (slots[slot].Shade >= 0) { shades[slots[slot].Shade].Keep = true; continue; }
                for (int k = 0; k < shades.Length; k++)
                {
                    if (shades[k].Slot >= 0) continue;
                    shades[k].Slot = slot;
                    shades[k].On = 0;
                    shades[k].Keep = true;
                    slots[slot].Shade = k;
                    break;
                }
            }
        }
    }
}
