using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;

namespace Nexus
{
    /// <summary>
    /// A planet as a simulation and not as matter: a cube folded into a ball, some ten thousand cells of heights, water, warmth and life. A blow of
    /// cosmic size changes these numbers; when somebody goes there, the ground of the place is made from them. Whole numbers only, one step is
    /// one hour of the planet.
    /// </summary>
    public sealed class Globe
    {
        public readonly int N, Count;
        /// <summary>Metres of rock above the mean, millimetres of water, tenths of a degree, thousandths of full growth, warmth of open wounds.</summary>
        public readonly int[] Rock, Water, Heat, Life, Wound;
        readonly int[] near;
        readonly float[] dir;
        int hour;
        public int Hour => hour;

        public Globe(int n, int seed)
        {
            N = n; Count = 6*n*n; Rock = new int[Count]; Water = new int[Count]; Heat = new int[Count]; Life = new int[Count]; Wound = new int[Count]; near = new int[Count*4]; dir = new float[Count*3];
            for (int f = 0; f < 6; f++) for (int v = 0; v < n; v++) for (int u = 0; u < n; u++)
            {
                int i = u+n*(v+n*f); Dir(f, u+.5f, v+.5f, out float x, out float y, out float z); dir[i*3] = x; dir[i*3+1] = y; dir[i*3+2] = z;
                for (int k = 0; k < 4; k++) { Dir(f, u+.5f+(k == 0 ? 1 : k == 1 ? -1 : 0), v+.5f+(k == 2 ? 1 : k == 3 ? -1 : 0), out x, out y, out z); near[i*4+k] = At(x, y, z); }
                float h = 0, a = 2600, s = 1.6f; for (int o = 0; o < 5; o++) { h += a*(Noise(dir[i*3]*s, dir[i*3+1]*s, dir[i*3+2]*s, seed+o)-.5f); a *= .55f; s *= 2.1f; }
                Rock[i] = (int)(h*2); Water[i] = Math.Max(0, 200-Rock[i])*1000; Heat[i] = 150; Life[i] = 0;
            }
        }

        void Dir(int f, float u, float v, out float x, out float y, out float z)
        {
            float a = u/N*2-1, b = v/N*2-1;
            switch (f) { case 0: x = 1; y = b; z = -a; break; case 1: x = -1; y = b; z = a; break; case 2: x = a; y = 1; z = -b; break; case 3: x = a; y = -1; z = b; break; case 4: x = a; y = b; z = 1; break; default: x = -a; y = b; z = -1; break; }
            float l = MathF.Sqrt(x*x+y*y+z*z); x /= l; y /= l; z /= l;
        }
        /// <summary>Cell under a direction from the middle.</summary>
        public int At(float x, float y, float z)
        {
            float ax = MathF.Abs(x), ay = MathF.Abs(y), az = MathF.Abs(z), a, b; int f;
            if (ax >= ay && ax >= az) { f = x > 0 ? 0 : 1; a = x > 0 ? -z/ax : z/ax; b = y/ax; } else if (ay >= az) { f = y > 0 ? 2 : 3; a = x/ay; b = y > 0 ? -z/ay : z/ay; } else { f = z > 0 ? 4 : 5; a = z > 0 ? x/az : -x/az; b = y/az; }
            int u = Math.Max(0, Math.Min(N-1, (int)((a+1)*.5f*N))), v = Math.Max(0, Math.Min(N-1, (int)((b+1)*.5f*N)));
            return u+N*(v+N*f);
        }
        public void Direction(int i, out float x, out float y, out float z) { x = dir[i*3]; y = dir[i*3+1]; z = dir[i*3+2]; }

        /// <summary>Water runs down, warmth spreads, clouds rain, life follows both. Water is only moved, never made.</summary>
        public void Step()
        {
            hour++; long up = 0;
            for (int i = 0; i < Count; i++)
            {
                int j = near[i*4+(hour&3)], h = Heat[i], w = Water[i];
                int d = (Rock[i]*1000+w-Rock[j]*1000-Water[j])/4; if (d > 0) { d = Math.Min(d, w); Water[i] = w -= d; Water[j] += d; } else if (d < 0) { d = Math.Min(-d, Water[j]); Water[i] = w += d; Water[j] -= d; }
                int sun = 320-(int)(520*dir[i*3+1]*dir[i*3+1])-Math.Max(0, Rock[i])/16+Wound[i]*8;
                Heat[i] = h += (sun-h)/16+(Heat[j]-h)/8;
                if (h > 0 && w > 0) { int e = Math.Min(w, 1+h/40); Water[i] = w -= e; up += e; }
                bool good = h > 40 && h < 330 && w > 20 && w < 20000; int l = Life[i];
                Life[i] = Math.Max(0, Math.Min(1000, l+(good ? 2+Life[j]/60 : -8)-Wound[i])); if (Wound[i] > 0 && (hour&7) == 0) Wound[i]--;
            }
            int each = (int)(up/Count), rest = (int)(up%Count); for (int i = 0; i < Count; i++) Water[i] += each+(i < rest ? 1 : 0);
        }

        /// <summary>Something hits: a bowl with a rim, heat, dead ground. Rock is moved, not lost. Returns the cells that changed.</summary>
        public int Strike(float x, float y, float z, float radius, int depth)
        {
            float l = MathF.Sqrt(x*x+y*y+z*z); x /= l; y /= l; z /= l; long dug = 0; var rim = new List<int>(); int n = 0;
            for (int i = 0; i < Count; i++)
            {
                float c = dir[i*3]*x+dir[i*3+1]*y+dir[i*3+2]*z, a = MathF.Acos(Math.Max(-1, Math.Min(1, c)))/radius; if (a > 1.6f) continue; n++;
                if (a < 1) { int d = (int)(depth*(1-a*a)); Rock[i] -= d; dug += d; Wound[i] = Math.Max(Wound[i], (int)(60*(1-a))+5); Life[i] = 0; } else rim.Add(i);
            }
            if (rim.Count > 0) { int each = (int)(dug/rim.Count), rest = (int)(dug%rim.Count); for (int i = 0; i < rim.Count; i++) { Rock[rim[i]] += each+(i < rest ? 1 : 0); Life[rim[i]] /= 3; } }
            return n;
        }
        public (long rock, long water) Total() { long r = 0, w = 0; for (int i = 0; i < Count; i++) { r += Rock[i]; w += Water[i]; } return (r, w); }

        /// <summary>The whole planet, packed: what a server keeps and what a being gets that comes near.</summary>
        public byte[] Save()
        {
            using (var m = new MemoryStream())
            {
                using (var z = new DeflateStream(m, CompressionLevel.Optimal, true)) foreach (var a in new[] { Rock, Water, Heat, Life, Wound }) { var hi = new byte[Count*4]; int last = 0; for (int i = 0; i < Count; i++) { int d = a[i]-last; last = a[i]; hi[i] = (byte)d; hi[Count+i] = (byte)(d >> 8); hi[2*Count+i] = (byte)(d >> 16); hi[3*Count+i] = (byte)(d >> 24); } z.Write(hi, 0, hi.Length); }
                return m.ToArray();
            }
        }
        public bool Load(byte[] b)
        {
            try
            {
                using (var z = new DeflateStream(new MemoryStream(b), CompressionMode.Decompress)) foreach (var a in new[] { Rock, Water, Heat, Life, Wound }) { var hi = new byte[Count*4]; int at = 0; while (at < hi.Length) { int k = z.Read(hi, at, hi.Length-at); if (k <= 0) return false; at += k; } int last = 0; for (int i = 0; i < Count; i++) a[i] = last += hi[i] | hi[Count+i] << 8 | hi[2*Count+i] << 16 | hi[3*Count+i] << 24; }
                return true;
            }
            catch (InvalidDataException) { return false; }
        }

        /// <summary>Smooth value noise from whole number hashes, the same on every computer.</summary>
        public static float Noise(float x, float y, float z, int seed)
        {
            int ix = (int)MathF.Floor(x), iy = (int)MathF.Floor(y), iz = (int)MathF.Floor(z); float fx = x-ix, fy = y-iy, fz = z-iz; fx = fx*fx*(3-2*fx); fy = fy*fy*(3-2*fy); fz = fz*fz*(3-2*fz);
            float H(int a, int b, int c) { unchecked { uint h = (uint)((ix+a)*374761393+(iy+b)*668265263+(iz+c)*1274126177+seed*974711); h = (h^h >> 13)*1274126177; h ^= h >> 16; return (h&0xFFFFFF)/16777215f; } }
            float L(float a, float b, float t) => a+(b-a)*t;
            return L(L(L(H(0, 0, 0), H(1, 0, 0), fx), L(H(0, 1, 0), H(1, 1, 0), fx), fy), L(L(H(0, 0, 1), H(1, 0, 1), fx), L(H(0, 1, 1), H(1, 1, 1), fx), fy), fz);
        }
    }
}
