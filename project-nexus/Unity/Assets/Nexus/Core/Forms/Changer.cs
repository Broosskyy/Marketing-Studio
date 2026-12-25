using System;
using System.Collections.Generic;

namespace Nexus
{
    /// <summary>Why a form cannot begin. The menu and the voice line follow from it.</summary>
    public enum Refusal { None, Busy, SameForm, NotReady, WrongBase, Energy, Resting, UsedUp, Ground, Room, Fight }

    /// <summary>What the world around tells the rules. Filled by the game or the server.</summary>
    public struct Around
    {
        /// <summary>Share of full energy, 0..1.</summary>
        public float Energy;
        public bool Ground, Fighting;
        /// <summary>Free height and radius at the place, in metres. 0 means not checked.</summary>
        public float FreeHeight, FreeRadius;
    }

    /// <summary>
    /// The rules of changing form without anything to look at: one form worn, one prepared, stages, breaks, time limits, rests.
    /// The same class runs in the game, in tests and later on a server. It owns no clock and no random numbers.
    /// </summary>
    public sealed class Changer
    {
        public FormDef Now { get; private set; } = Forms.Get("self");
        /// <summary>The form being entered or left, null at rest.</summary>
        public FormDef Next { get; private set; }
        public string Prepared { get; set; }
        public bool Busy => Next != null;
        public bool Leaving { get; private set; }
        public int Stage { get; private set; }
        /// <summary>Seconds in the stage and in the worn form.</summary>
        public float Time { get; private set; }
        public float Worn { get; private set; }
        /// <summary>The body has already switched during a running change.</summary>
        public bool Switched { get; private set; }

        /// <summary>Marks passed since the last Tick, in order. "switch" and "end" come from the rules themselves.</summary>
        public readonly List<string> Marks = new List<string>();
        readonly Dictionary<string, float> rest = new Dictionary<string, float>();
        readonly HashSet<string> used = new HashSet<string>();
        readonly List<string> keys = new List<string>();

        ShiftWay Way => Shifts.Get((Leaving ? Now : Next)?.Way);
        ShiftStage[] Stages => Leaving ? Way.Out : Way.In;
        public ShiftStage Current => Busy ? Stages[Stage] : null;
        /// <summary>Progress of the whole change, 0..1.</summary>
        public float Progress
        {
            get
            {
                if (!Busy) return 1;
                float done = Time, all = 0; var s = Stages;
                for (int i = 0; i < s.Length; i++) { if (i < Stage) done += s[i].Length; all += s[i].Length; }
                return all > 0 ? Math.Min(1, done/all) : 1;
            }
        }
        /// <summary>What body, abilities and damage rules count right now.</summary>
        public FormDef Shown => Busy && Switched ? Next : Now;
        public float Move => Current?.Move ?? 1;
        public float Suffers => Shown.Suffers*(Current?.Suffers ?? 1);
        public float Resting(string id) => rest.TryGetValue(id, out float t) ? t : 0;

        public Refusal Check(FormDef f, in Around a)
        {
            if (Busy) return Refusal.Busy;
            if (f == Now) return Refusal.SameForm;
            if (!f.Ready) return Refusal.NotReady;
            if ((f.Kind == FormKind.Surge || f.Kind == FormKind.Ultimate) && Now.Id != f.Base) return Refusal.WrongBase;
            if (f.Kind == FormKind.Travel && a.Fighting) return Refusal.Fight;
            if (Resting(f.Id) > 0) return Refusal.Resting;
            if (f.OncePerFight && used.Contains(f.Id)) return Refusal.UsedUp;
            if (a.Energy+1e-4f < f.Needs) return Refusal.Energy;
            if (f.NeedsGround && !a.Ground) return Refusal.Ground;
            if (f.Body != null && f.Body != "armour" && a.FreeHeight > 0)
            {
                var b = Bodies.Get(f.Body) ?? BodyPlans.Get(f.Body);
                if (b.Height > a.FreeHeight || b.Radius > a.FreeRadius) return Refusal.Room;
            }
            return Refusal.None;
        }

        /// <summary>Begins a form. The caller takes f.Takes from the energy when the answer is None.</summary>
        public Refusal Begin(FormDef f, in Around a)
        {
            var r = Check(f, a);
            if (r != Refusal.None) return r;
            Start(f, false);
            return r;
        }

        /// <summary>Ends the worn form. Surges and ultimates fall back to their base, everything else to the person.</summary>
        public bool End()
        {
            if (Busy || Now.Kind == FormKind.Self) return false;
            Start(After(Now), true);
            return true;
        }
        static FormDef After(FormDef f) => (f.Kind == FormKind.Surge || f.Kind == FormKind.Ultimate) && f.Base != null ? Forms.Get(f.Base) : Forms.Get("self");

        /// <summary>A heavy hit. True when it threw back a change that had not yet switched.</summary>
        public bool Shock()
        {
            if (!Busy || Leaving || Switched || !Current.Breaks) return false;
            Rest(Next, .35f);
            Next = null; Stage = 0; Time = 0;
            Marks.Add("broken");
            return true;
        }

        /// <summary>At once, without a process: story, loading, respawn.</summary>
        public void Set(FormDef f)
        {
            Now = f; Next = null; Leaving = Switched = false; Stage = 0; Time = Worn = 0;
        }

        void Start(FormDef f, bool leaving) { Next = f; Leaving = leaving; Stage = 0; Time = 0; Switched = false; Enter(); }
        void Enter()
        {
            if (!Current.Switch || Switched) return;
            Switched = true; Marks.Add("switch");
        }

        public void Tick(float dt, bool fighting = false)
        {
            keys.Clear(); keys.AddRange(rest.Keys);
            foreach (var k in keys) { float t = rest[k]-dt; if (t <= 0) rest.Remove(k); else rest[k] = t; }
            if (!fighting) used.Clear();
            if (!Busy)
            {
                Worn += dt;
                if (Now.Lasts > 0 && Worn >= Now.Lasts || Now.Kind == FormKind.Travel && fighting) End();
                return;
            }
            // A long frame may cross several stages. Every mark is still reported exactly once.
            while (Busy && dt > 0)
            {
                var s = Current;
                float to = Math.Min(s.Length, Time+dt);
                foreach (var m in s.Marks) if ((m.at > Time || m.at == 0 && Time == 0) && m.at <= to) Marks.Add(m.name);
                dt -= to-Time; Time = to;
                if (Time < s.Length) return;
                Stage++; Time = 0;
                if (Stage < Stages.Length) { Enter(); continue; }
                Finish();
            }
        }

        void Finish()
        {
            var old = Now; Now = Next; Next = null; Stage = 0; Time = Worn = 0; Switched = false;
            if (Leaving) Rest(old, 1); else if (Now.OncePerFight) used.Add(Now.Id);
            Leaving = false;
            Marks.Add("end");
        }
        void Rest(FormDef f, float share) { if (f.Rest > 0) rest[f.Id] = f.Rest*share; }

        // ---- network
        /// <summary>Everything others need to show the change: worn form, next form, stage with two flags, time in 1/50 s. Four bytes.</summary>
        public uint Pack()
        {
            int t = Math.Min(255, (int)(Time*50+.5f));
            return Now.Net | (uint)(Next?.Net ?? 255) << 8 | (uint)(Stage | (Leaving ? 64 : 0) | (Switched ? 128 : 0)) << 16 | (uint)t << 24;
        }

        public void Unpack(uint v)
        {
            Now = Forms.Get((byte)v);
            byte n = (byte)(v >> 8); Next = n == 255 ? null : Forms.Get(n);
            int s = (int)(v >> 16) & 255; Leaving = (s & 64) != 0; Switched = (s & 128) != 0;
            Stage = Next == null ? 0 : Math.Min(s & 63, Stages.Length-1); Time = Next == null ? 0 : (v >> 24)/50f;
        }
    }
}
