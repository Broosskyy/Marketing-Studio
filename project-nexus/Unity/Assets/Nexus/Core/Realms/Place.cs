using System;
using Nexus.Net;

namespace Nexus
{
    /// <summary>
    /// A place anywhere: a sector of 1024 metres as whole numbers and metres within it. Every sum is exact to 0.03 millimetres at any distance,
    /// while a plain float is off by centimetres after some hundred kilometres. Thousands of tiny steps still add up their rounding (3 cm per 1000). Pictures and physics never see it, they get the difference to a near origin.
    /// </summary>
    public struct Place : IEquatable<Place>
    {
        public const int Size = 1024;
        public long SX, SY, SZ;
        /// <summary>0 up to Size.</summary>
        public float X, Y, Z;

        public Place(double x, double y, double z)
        {
            SX = (long)Math.Floor(x/Size); SY = (long)Math.Floor(y/Size); SZ = (long)Math.Floor(z/Size);
            X = (float)(x-SX*(double)Size); Y = (float)(y-SY*(double)Size); Z = (float)(z-SZ*(double)Size); Tidy();
        }
        void Tidy() { Tidy(ref SX, ref X); Tidy(ref SY, ref Y); Tidy(ref SZ, ref Z); }
        static void Tidy(ref long s, ref float v) { if (v >= 0 && v < Size) return; long n = (long)Math.Floor(v/(double)Size); s += n; v = (float)(v-n*(double)Size); if (v >= Size) { v = 0; s++; } }
        public static Place operator +(Place p, V3 d) { p.X += d.X; p.Y += d.Y; p.Z += d.Z; p.Tidy(); return p; }
        /// <summary>Way from b to a in metres. Good for near places, that is what it is for.</summary>
        public static V3 operator -(Place a, Place b) => new V3((float)((a.SX-b.SX)*(double)Size+(a.X-(double)b.X)), (float)((a.SY-b.SY)*(double)Size+(a.Y-(double)b.Y)), (float)((a.SZ-b.SZ)*(double)Size+(a.Z-(double)b.Z)));
        public bool Equals(Place o) => SX == o.SX && SY == o.SY && SZ == o.SZ && X == o.X && Y == o.Y && Z == o.Z;
        public override bool Equals(object o) => o is Place p && Equals(p);
        public override int GetHashCode() => (SX, SY, SZ, X, Y, Z).GetHashCode();
    }
}
