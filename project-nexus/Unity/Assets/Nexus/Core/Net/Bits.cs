using System;
using System.Text;

namespace Nexus.Net
{
    /// <summary>Writes values of any bit width into a fixed buffer. Never allocates after construction.</summary>
    public sealed class BitWriter
    {
        public readonly byte[] Data;
        int bit;
        /// <summary>Set when a write did not fit. The content must not be sent then.</summary>
        public bool Overflow { get; private set; }

        public BitWriter(int capacity)
        {
            Data = new byte[capacity];
        }

        public int Bits => bit;
        public int Length => (bit+7) >> 3;

        public void Reset()
        {
            bit = 0;
            Overflow = false;
        }

        /// <summary>Forget everything after a position that was read from Bits before.</summary>
        public void Rewind(int position)
        {
            bit = position;
            Overflow = false;
        }

        public void UInt(uint value, int bits)
        {
            if (bit+bits > Data.Length*8)
            {
                Overflow = true;
                return;
            }
            if (bits < 32) value &= (1u << bits)-1;
            while (bits > 0)
            {
                int at = bit >> 3, used = bit & 7;
                int take = Math.Min(8-used, bits);
                if (used == 0) Data[at] = 0;
                Data[at] |= (byte)((value & ((1u << take)-1)) << used);
                value = take == 32 ? 0 : value >> take;
                bit += take;
                bits -= take;
            }
        }

        public void Bool(bool v) => UInt(v ? 1u : 0u, 1);
        public void Byte(int v) => UInt((uint)v, 8);
        public void UShort(int v) => UInt((uint)v, 16);
        public void Int(int v) => UInt((uint)v, 32);

        public void Long(long v)
        {
            UInt((uint)v, 32);
            UInt((uint)(v >> 32), 32);
        }

        /// <summary>Signed value in the given width. The caller guarantees the range.</summary>
        public void SInt(int v, int bits) => UInt((uint)v, bits);

        public void Float(float v) => Int(BitConverter.SingleToInt32Bits(v));

        /// <summary>UTF-8 text, cut to at most 255 bytes at a character boundary.</summary>
        public void Text(string s)
        {
            s = s ?? "";
            byte[] b = Encoding.UTF8.GetBytes(s);
            int n = Math.Min(b.Length, 255);
            while (n < b.Length && n > 0 && (b[n] & 0xC0) == 0x80) n--;
            Byte(n);
            for (int i = 0; i < n; i++) Byte(b[i]);
        }

        public void Bytes(byte[] b, int offset, int count)
        {
            for (int i = 0; i < count; i++) Byte(b[offset+i]);
        }
    }

    /// <summary>Reads what BitWriter wrote. Reading past the end sets Bad and returns zeros, it never throws.</summary>
    public sealed class BitReader
    {
        byte[] data;
        int bit, end;
        public bool Bad { get; private set; }

        public int Left => end-bit;

        public BitReader Set(byte[] source, int offset, int count)
        {
            data = source;
            bit = offset*8;
            end = (offset+count)*8;
            Bad = offset < 0 || count < 0 || source == null || offset+count > source.Length;
            if (Bad) end = bit;
            return this;
        }

        public uint UInt(int bits)
        {
            if (bit+bits > end)
            {
                Bad = true;
                bit = end;
                return 0;
            }
            uint value = 0;
            int done = 0;
            while (done < bits)
            {
                int used = bit & 7;
                int take = Math.Min(8-used, bits-done);
                uint part = (uint)(data[bit >> 3] >> used) & ((1u << take)-1);
                value |= part << done;
                done += take;
                bit += take;
            }
            return value;
        }

        public bool Bool() => UInt(1) != 0;
        public int Byte() => (int)UInt(8);
        public int UShort() => (int)UInt(16);
        public int Int() => (int)UInt(32);

        public long Long()
        {
            uint lo = UInt(32);
            uint hi = UInt(32);
            return (long)((ulong)hi << 32 | lo);
        }

        public int SInt(int bits)
        {
            uint v = UInt(bits);
            if (bits < 32 && (v & (1u << (bits-1))) != 0) v |= ~((1u << bits)-1);
            return (int)v;
        }

        /// <summary>A float that is never NaN or infinite.</summary>
        public float Float()
        {
            float v = BitConverter.Int32BitsToSingle(Int());
            if (float.IsNaN(v) || float.IsInfinity(v))
            {
                Bad = true;
                return 0;
            }
            return v;
        }

        public string Text()
        {
            int n = Byte();
            if (n*8 > Left)
            {
                Bad = true;
                bit = end;
                return "";
            }
            var b = new byte[n];
            for (int i = 0; i < n; i++) b[i] = (byte)Byte();
            return Encoding.UTF8.GetString(b);
        }

        /// <summary>Copies bytes out. Returns false when there are not enough.</summary>
        public bool Bytes(byte[] into, int count)
        {
            if (count > into.Length || count*8 > Left)
            {
                Bad = true;
                return false;
            }
            for (int i = 0; i < count; i++) into[i] = (byte)Byte();
            return true;
        }
    }

    /// <summary>Plain three component vector, so that shared rules need no engine types.</summary>
    public struct V3
    {
        public float X, Y, Z;

        public V3(float x, float y, float z)
        {
            X = x;
            Y = y;
            Z = z;
        }

        public static V3 operator +(V3 a, V3 b) => new V3(a.X+b.X, a.Y+b.Y, a.Z+b.Z);
        public static V3 operator -(V3 a, V3 b) => new V3(a.X-b.X, a.Y-b.Y, a.Z-b.Z);
        public static V3 operator *(V3 a, float k) => new V3(a.X*k, a.Y*k, a.Z*k);
        public static float Dot(V3 a, V3 b) => a.X*b.X+a.Y*b.Y+a.Z*b.Z;
        public static V3 Lerp(V3 a, V3 b, float k) => a+(b-a)*k;
        public float Sqr => X*X+Y*Y+Z*Z;
        public float Length => MathF.Sqrt(Sqr);
        public float Flat => MathF.Sqrt(X*X+Z*Z);

        public V3 Unit
        {
            get
            {
                float l = Length;
                return l > 1e-6f ? this*(1/l) : default;
            }
        }

        /// <summary>Direction of a view. Yaw 0 looks along +Z, positive pitch looks up. Radians.</summary>
        public static V3 Aim(float yaw, float pitch)
        {
            float c = MathF.Cos(pitch);
            return new V3(MathF.Sin(yaw)*c, MathF.Sin(pitch), MathF.Cos(yaw)*c);
        }

        public override string ToString() => $"({X:0.00}, {Y:0.00}, {Z:0.00})";
    }
}
