using System;

namespace Nexus.Net
{
    [Flags]
    public enum Look : byte { None, Alive = 1, Grounded = 2, Sliding = 4, Dashing = 8, Aiming = 16, Reloading = 32, Hovering = 64, Safe = 128 }

    /// <summary>One body as the others see it, in the resolution that is sent.</summary>
    public struct Ent
    {
        public const float Unit = 1/128f;
        public bool On;
        public short X, Y, Z;
        public ushort Yaw;
        public byte Pitch, Health, Shield, Gun, Shots, Swings;
        public Look Flags;

        public V3 Pos => new V3(X*Unit, Y*Unit, Z*Unit);
        public float YawR => Yaw*(2*MathF.PI/1024);
        public float PitchR => (Pitch-64)*(MathF.PI/2/64);
        public bool Has(Look f) => (Flags & f) != 0;

        static short Q(float v) => (short)Math.Max(-32768, Math.Min(32767, MathF.Round(v/Unit)));

        public static Ent Of(Actor a, int tick, RuleSet r)
        {
            ref Pawn b = ref a.Body;
            var f = Look.None;
            if (a.Alive) f |= Look.Alive;
            if (b.Grounded) f |= Look.Grounded;
            if (b.Sliding) f |= Look.Sliding;
            if (b.DashTime > 0) f |= Look.Dashing;
            if ((b.Held & Keys.Aim) != 0) f |= Look.Aiming;
            if (b.Reload > 0) f |= Look.Reloading;
            if (!b.Grounded && (b.Held & Keys.Jump) != 0 && b.Vel.Y > 0 && b.Fuel < r.HoverFuel) f |= Look.Hovering;
            if (tick < a.SafeUntil) f |= Look.Safe;
            float full = a.Kind == Kind.Person ? r.Health : a.Def.Health*2;
            return new Ent
            {
                On = true, X = Q(b.Pos.X), Y = Q(b.Pos.Y), Z = Q(b.Pos.Z), Yaw = (ushort)(b.Yaw >> 6), Pitch = (byte)(64+(int)(b.Pitch/32000f*63)), Flags = f,
                Gun = (byte)b.Gun, Shots = (byte)(a.Shots&15), Swings = (byte)(a.Swings&3),
                Health = (byte)Math.Min(127, (int)MathF.Ceiling(a.Health/full*100)), Shield = r.Shield > 0 ? (byte)Math.Min(127, (int)(a.Shield/r.Shield*100)) : (byte)0,
            };
        }
    }

    /// <summary>State of all bodies at one tick.</summary>
    public sealed class Frame
    {
        public int Tick;
        public Board Board;
        public readonly Ent[] Ents = new Ent[Match.Max];

        public void Clear()
        {
            Tick = 0;
            Board = default;
            Array.Clear(Ents, 0, Ents.Length);
        }

        public void Capture(Match m)
        {
            Tick = m.Tick;
            Board = m.Board;
            for (int i = 0; i < Ents.Length; i++) Ents[i] = m.Slots[i] == null ? default : Ent.Of(m.Slots[i], m.Tick, m.Rules);
        }

        // ---- delta against an older frame that the receiver has
        static void Axis(BitWriter w, short now, short old)
        {
            int d = now-old;
            bool small = d >= -128 && d < 128;
            w.Bool(small);
            if (small) w.SInt(d, 8);
            else w.SInt(now, 16);
        }

        static short Axis(BitReader r, short old) => r.Bool() ? (short)(old+r.SInt(8)) : (short)r.SInt(16);

        static bool SamePlace(in Ent a, in Ent b) => a.X == b.X && a.Y == b.Y && a.Z == b.Z;
        static bool SameView(in Ent a, in Ent b) => a.Yaw == b.Yaw && a.Pitch == b.Pitch;
        static bool SameState(in Ent a, in Ent b) => a.Flags == b.Flags && a.Gun == b.Gun && a.Shots == b.Shots && a.Swings == b.Swings;
        static bool SameLife(in Ent a, in Ent b) => a.Health == b.Health && a.Shield == b.Shield;

        public void Write(BitWriter w, Frame old)
        {
            bool same = Board.Same(old.Board);
            w.Bool(!same);
            if (!same) Board.Write(w);
            for (int i = 0; i < Ents.Length; i++)
            {
                ref Ent a = ref Ents[i];
                ref Ent b = ref old.Ents[i];
                bool place = SamePlace(a, b), view = SameView(a, b), state = SameState(a, b), life = SameLife(a, b);
                bool changed = a.On != b.On || a.On && !(place && view && state && life);
                w.Bool(changed);
                if (!changed) continue;
                w.Bool(a.On);
                if (!a.On) continue;
                w.Bool(!place);
                if (!place)
                {
                    Axis(w, a.X, b.X);
                    Axis(w, a.Y, b.Y);
                    Axis(w, a.Z, b.Z);
                }
                w.Bool(!view);
                if (!view)
                {
                    w.UInt(a.Yaw, 10);
                    w.UInt(a.Pitch, 7);
                }
                w.Bool(!state);
                if (!state)
                {
                    w.Byte((int)a.Flags);
                    w.UInt(a.Gun, 4);
                    w.UInt(a.Shots, 4);
                    w.UInt(a.Swings, 2);
                }
                w.Bool(!life);
                if (life) continue;
                w.UInt(a.Health, 7);
                w.UInt(a.Shield, 7);
            }
        }

        public void Read(BitReader r, Frame old)
        {
            Board = r.Bool() ? Board.Read(r) : old.Board;
            for (int i = 0; i < Ents.Length; i++)
            {
                Ent e = old.Ents[i];
                if (r.Bool())
                {
                    if (!r.Bool()) e = default;
                    else ReadEnt(r, ref e);
                }
                Ents[i] = e;
            }
        }

        static void ReadEnt(BitReader r, ref Ent e)
        {
            e.On = true;
            if (r.Bool())
            {
                e.X = Axis(r, e.X);
                e.Y = Axis(r, e.Y);
                e.Z = Axis(r, e.Z);
            }
            if (r.Bool())
            {
                e.Yaw = (ushort)r.UInt(10);
                e.Pitch = (byte)r.UInt(7);
            }
            if (r.Bool())
            {
                e.Flags = (Look)r.Byte();
                e.Gun = (byte)r.UInt(4);
                e.Shots = (byte)r.UInt(4);
                e.Swings = (byte)r.UInt(2);
            }
            if (!r.Bool()) return;
            e.Health = (byte)r.UInt(7);
            e.Shield = (byte)r.UInt(7);
        }
    }

    /// <summary>The own body in full precision, for prediction, and the input format.</summary>
    public static class Wiring
    {
        public static void Write(BitWriter w, in Pawn p)
        {
            w.Float(p.Pos.X);
            w.Float(p.Pos.Y);
            w.Float(p.Pos.Z);
            w.Float(p.Vel.X);
            w.Float(p.Vel.Y);
            w.Float(p.Vel.Z);
            w.UShort(p.Yaw);
            w.SInt(p.Pitch, 16);
            w.Bool(p.Grounded);
            w.Bool(p.Sliding);
            w.UInt(p.AirLeft, 2);
            w.UInt(p.Coyote, 3);
            w.UInt(p.DashTime, 5);
            w.UInt(p.Dashes, 2);
            w.UInt(p.SlideTime, 6);
            w.UInt(p.SlideWait, 7);
            w.Byte(p.Fuel);
            w.UInt(p.DashWait, 9);
            w.SInt(p.DashX, 8);
            w.SInt(p.DashZ, 8);
            w.Byte((int)p.Held);
            w.UInt(p.Slot, 2);
            w.Byte(p.Cool);
            w.Byte(p.Reload);
            w.UInt(p.Swap, 4);
            w.UInt(p.Swing, 6);
            w.UInt(p.Bloom, 7);
            w.UInt(p.Guns, 16);
            w.UInt(p.Ammo, 32);
        }

        public static Pawn ReadPawn(BitReader r)
        {
            return new Pawn
            {
                Pos = new V3(r.Float(), r.Float(), r.Float()), Vel = new V3(r.Float(), r.Float(), r.Float()), Yaw = (ushort)r.UShort(), Pitch = (short)r.SInt(16),
                Grounded = r.Bool(), Sliding = r.Bool(), AirLeft = (byte)r.UInt(2), Coyote = (byte)r.UInt(3), DashTime = (byte)r.UInt(5), Dashes = (byte)r.UInt(2),
                SlideTime = (byte)r.UInt(6), SlideWait = (byte)r.UInt(7), Fuel = (byte)r.Byte(), DashWait = (ushort)r.UInt(9), DashX = (sbyte)r.SInt(8), DashZ = (sbyte)r.SInt(8),
                Held = (Keys)r.Byte(), Slot = (byte)r.UInt(2), Cool = (byte)r.Byte(), Reload = (byte)r.Byte(), Swap = (byte)r.UInt(4), Swing = (byte)r.UInt(6), Bloom = (byte)r.UInt(7),
                Guns = r.UInt(16), Ammo = r.UInt(32),
            };
        }

        /// <summary>Newest input first in full, then older ones with only what differs.</summary>
        public static void Write(BitWriter w, in Cmd c, in Cmd newer, bool first)
        {
            if (first)
            {
                w.UInt(c.Seq, 32);
                w.Int(c.View);
            }
            else w.UInt((uint)Math.Min(63, Math.Max(0, newer.View-c.View)), 6);
            bool same = !first && c.X == newer.X && c.Z == newer.Z && c.Keys == newer.Keys && c.Slot == newer.Slot;
            w.Bool(same);
            if (!same)
            {
                w.SInt(c.X, 8);
                w.SInt(c.Z, 8);
                w.Byte((int)c.Keys);
                w.UInt(c.Slot, 2);
            }
            bool still = !first && c.Yaw == newer.Yaw && c.Pitch == newer.Pitch;
            w.Bool(still);
            if (still) return;
            w.UShort(c.Yaw);
            w.SInt(c.Pitch, 16);
        }

        public static Cmd ReadCmd(BitReader r, in Cmd newer, bool first)
        {
            var c = newer;
            if (first)
            {
                c.Seq = r.UInt(32);
                c.View = r.Int();
            }
            else
            {
                c.Seq = newer.Seq-1;
                c.View = newer.View-(int)r.UInt(6);
            }
            if (!r.Bool())
            {
                c.X = (sbyte)r.SInt(8);
                c.Z = (sbyte)r.SInt(8);
                c.Keys = (Keys)r.Byte();
                c.Slot = (byte)r.UInt(2);
            }
            if (r.Bool()) return c;
            c.Yaw = (ushort)r.UShort();
            c.Pitch = (short)r.SInt(16);
            return c;
        }
    }
}
