using System;
using System.Runtime.InteropServices;

namespace Nexus
{
    /// <summary>One corner as the graphics card reads it, 36 bytes. The colour carries tint times corner shading, its alpha the glow.</summary>
    [StructLayout(LayoutKind.Sequential)]
    public struct MatterCorner { public float X, Y, Z, NX, NY, NZ; public byte R, G, B, Glow; public float U, V; }

    /// <summary>
    /// The picture of one chunk, in buffers that are used again. Two ways to draw the same cells: Blocks shows every full cell as a cube,
    /// Smooth lays a surface through half full cells (surface nets). Both only read a padded copy and can run on any thread.
    /// </summary>
    public sealed class MatterMesh
    {
        public MatterCorner[] Corners = new MatterCorner[2048];
        public int[] Index = new int[3072];
        public int Count, Indices;
        readonly int[] net = new int[17*17*17];
        const int P = MatterGrid.Pad, S = MatterGrid.S;

        public void Clear() { Count = Indices = 0; }
        int Corner()
        {
            if (Count == Corners.Length) Array.Resize(ref Corners, Count*2);
            return Count++;
        }
        void Tri(int a, int b, int c)
        {
            if (Indices+3 > Index.Length) Array.Resize(ref Index, Index.Length*2);
            Index[Indices++] = a; Index[Indices++] = b; Index[Indices++] = c;
        }

        // ---- cubes
        static readonly int[] stepOf = { 1, P*P, P };   // x, y, z in the padded copy
        /// <summary>Visible faces with corner shading. ox, oy, oz decide the grain of the colour and are added to all positions, unless local asks for positions within the chunk.</summary>
        public void Blocks(byte[] id, int ox, int oy, int oz, bool local = false)
        {
            Clear(); int ax0 = local ? 0 : ox, ay0 = local ? 0 : oy, az0 = local ? 0 : oz;
            Span<int> ao = stackalloc int[4]; Span<int> p = stackalloc int[3];
            for (int y = 0; y < S; y++) for (int z = 0; z < S; z++) for (int x = 0; x < S; x++)
            {
                int at = x+1+P*(z+1+P*(y+1)); byte m = id[at];
                if (m == 0) continue;
                MatterDef def = null; float r = 0, g = 0, b = 0;
                for (int f = 0; f < 6; f++)
                {
                    int ax = f >> 1, sign = (f&1) == 0 ? 1 : -1, n = stepOf[ax]*sign;
                    if (id[at+n] != 0) continue;
                    if (def == null) def = Matters.Get(m);
                    int u = (ax+1)%3, v = (ax+2)%3, su = stepOf[u], sv = stepOf[v], o = Count;
                    float j = .92f+.08f*Hash((x+ox)*31+(y+oy)*57+(z+oz)*113);
                    if (f == 2 && def.TopR >= 0) { r = def.TopR; g = def.TopG; b = def.TopB; } else { r = def.R; g = def.G; b = def.B; }
                    r *= j; g *= j; b *= j;
                    for (int k = 0; k < 4; k++)
                    {
                        int du = k == 1 || k == 2 ? 1 : 0, dv = k >= 2 ? 1 : 0;
                        if (sign < 0) (du, dv) = (dv, du);
                        int a = at+n, au = du == 1 ? su : -su, av = dv == 1 ? sv : -sv;
                        bool s1 = id[a+au] != 0, s2 = id[a+av] != 0, co = id[a+au+av] != 0;
                        ao[k] = s1 && s2 ? 0 : 3-(s1 ? 1 : 0)-(s2 ? 1 : 0)-(co ? 1 : 0);
                        float q = .46f+.18f*ao[k];
                        p[0] = x+ax0; p[1] = y+ay0; p[2] = z+az0; if (sign > 0) p[ax]++; p[u] += du; p[v] += dv;
                        int at_ = Corner(); ref var c = ref Corners[at_];   // in two steps: the array may just have grown
                        c.X = p[0]; c.Y = p[1]; c.Z = p[2]; c.NX = ax == 0 ? sign : 0; c.NY = ax == 1 ? sign : 0; c.NZ = ax == 2 ? sign : 0; c.U = du; c.V = dv;
                        c.R = Byte(r*q); c.G = Byte(g*q); c.B = Byte(b*q); c.Glow = def.Glow;
                    }
                    if (ao[0]+ao[2] > ao[1]+ao[3]) { Tri(o, o+1, o+2); Tri(o, o+2, o+3); } else { Tri(o+1, o+2, o+3); Tri(o+1, o+3, o); }
                }
            }
        }

        // ---- surface nets
        /// <summary>
        /// A smooth surface where the fill passes one half. Every 2x2x2 group of cells with a change gets one corner, placed at the mean of the
        /// crossings on its edges. Neighbouring chunks compute the shared corners alike, so there are no seams.
        /// </summary>
        public void Smooth(byte[] id, byte[] fill, int ox, int oy, int oz, bool local = false)
        {
            Clear(); int ax0 = local ? 0 : ox, ay0 = local ? 0 : oy, az0 = local ? 0 : oz;
            // The shader draws its grain in the space of the realm and needs to know which chunk this is: three times six bits, exact in a float.
            float place = local ? ((ox >> 4)+32&63)+64*((oy >> 4)+32&63)+4096*((oz >> 4)+32&63) : 32+64*32+4096*32;   // without "local" the corners are in the space of the realm already
            const int N = 17;                                        // groups -1..15 in each direction
            for (int y = 0; y < N; y++) for (int z = 0; z < N; z++) for (int x = 0; x < N; x++)
            {
                int at = x+P*(z+P*y), mask = 0;
                for (int k = 0; k < 8; k++) if (fill[at+corner[k]] >= 128) mask |= 1 << k;
                int cell = x+N*(z+N*y);
                if (mask == 0 || mask == 255) { net[cell] = -1; continue; }
                float px = 0, py = 0, pz = 0; int cuts = 0;
                for (int e = 0; e < 12; e++)
                {
                    int a = edgeA[e], b = edgeB[e];
                    if ((mask >> a & 1) == (mask >> b & 1)) continue;
                    float fa = fill[at+corner[a]], fb = fill[at+corner[b]], t = (127.5f-fa)/(fb-fa);
                    px += (a&1)+t*((b&1)-(a&1)); pz += (a >> 1&1)+t*((b >> 1&1)-(a >> 1&1)); py += (a >> 2)+t*((b >> 2)-(a >> 2));
                    cuts++;
                }
                px /= cuts; py /= cuts; pz /= cuts;
                // Next to worked matter the corner goes to the corner of the cell. All neighbours decide alike, so there is no gap to the smooth part.
                bool sharp = false; for (int k = 0; k < 8 && !sharp; k++) sharp = (mask >> k&1) != 0 && Matters.Get(id[at+corner[k]]).Sharp;
                if (sharp) px = py = pz = .5f;
                // Direction from full to empty: the gradient of the fill, blended to the place of the corner. Worked matter does not count, the ground at the
                // foot of a wall stays even.
                float F(int k) => fill[at+corner[k]];
                float D(int a, int b) => sharp && (Matters.Get(id[at+corner[a]]).Sharp || Matters.Get(id[at+corner[b]]).Sharp) ? 0 : F(a)-F(b);
                float L(float a, float b, float t) => a+(b-a)*t;
                float nx = L(L(D(0, 1), D(2, 3), pz), L(D(4, 5), D(6, 7), pz), py);
                float nz = L(L(D(0, 2), D(1, 3), px), L(D(4, 6), D(5, 7), px), py);
                float ny = L(L(D(0, 4), D(1, 5), px), L(D(2, 6), D(3, 7), px), pz);
                float len = MathF.Sqrt(nx*nx+ny*ny+nz*nz); if (len < 1e-4f) { ny = 1; len = 1; }
                nx /= len; ny /= len; nz /= len;
                // Colour: the kinds around, each by how much of it is there.
                float r = 0, g = 0, b2 = 0, glow = 0, sum = 0, grain = 0;
                for (int k = 0; k < 8; k++)
                {
                    byte m = id[at+corner[k]]; float w = fill[at+corner[k]];
                    if (m == 0 || w <= 0) continue;
                    var d = Matters.Get(m); if (d.Sharp) continue;
                    float top = d.Grain < 0 ? Math.Max(0, Math.Min(1, (ny-.45f)*4)) : 0; bool wild = d.WildR >= 0, two = d.TopR >= 0, turf = wild && two;   // turf has the green of the parks, a little greyer
                    r += w*L(wild ? d.WildR : d.R, turf ? .42f : two ? d.TopR : d.R, top); g += w*L(wild ? d.WildG : d.G, turf ? .48f : two ? d.TopG : d.G, top); b2 += w*L(wild ? d.WildB : d.B, turf ? .32f : two ? d.TopB : d.B, top);
                    grain += w*(d.Grain < 0 ? -top : d.Grain); glow += w*(d.Glow > 60 ? d.Glow : 0); sum += w;
                }
                float shade = (.93f+.07f*Hash((x+ox)*31+(y+oy)*57+(z+oz)*113))/Math.Max(1, sum);
                net[cell] = Count;
                int at_ = Corner(); ref var c = ref Corners[at_];   // in two steps: the array may just have grown
                c.X = ax0+x-.5f+px; c.Y = ay0+y-.5f+py; c.Z = az0+z-.5f+pz; c.NX = nx; c.NY = ny; c.NZ = nz; c.U = place; c.V = grain/Math.Max(1, sum);
                c.R = Byte(r*shade); c.G = Byte(g*shade); c.B = Byte(b2*shade); c.Glow = (byte)(glow/Math.Max(1, sum));
            }
            // The edge from a cell to the next one in a direction belongs to the four groups around it. Only edges that begin inside the chunk count here.
            for (int y = 1; y < N; y++) for (int z = 1; z < N; z++) for (int x = 1; x < N; x++)
            {
                int at = x+P*(z+P*y); bool here = fill[at] >= 128; int cell = x+N*(z+N*y);
                if (here != fill[at+1] >= 128) Face(net[cell-N*N-N], net[cell-N*N], net[cell], net[cell-N], here, id[here ? at : at+1], here ? 1 : -1, 0, 0);
                if (here != fill[at+P] >= 128) Face(net[cell-1-N*N], net[cell-N*N], net[cell], net[cell-1], !here, id[here ? at : at+P], 0, 0, here ? 1 : -1);
                if (here != fill[at+P*P] >= 128) Face(net[cell-1-N], net[cell-N], net[cell], net[cell-1], here, id[here ? at : at+P*P], 0, here ? 1 : -1, 0);
            }
        }
        static readonly int[] corner = { 0, 1, P, P+1, P*P, P*P+1, P*P+P, P*P+P+1 };   // bit 0 x, bit 1 z, bit 2 y
        static readonly int[] edgeA = { 0, 2, 4, 6, 0, 1, 4, 5, 0, 1, 2, 3 }, edgeB = { 1, 3, 5, 7, 2, 3, 6, 7, 4, 5, 6, 7 };

        /// <summary>One face between a full and an empty cell. Worked matter gets corners of its own, so that wall, window and ground meet in a clean line.</summary>
        void Face(int a, int b, int c, int d, bool turn, byte of, int nx, int ny, int nz)
        {
            var m = Matters.Get(of);
            if (m.Sharp && a >= 0 && b >= 0 && c >= 0 && d >= 0) { a = Own(a, m, nx, ny, nz); b = Own(b, m, nx, ny, nz); c = Own(c, m, nx, ny, nz); d = Own(d, m, nx, ny, nz); }
            Quad(a, b, c, d, turn);
        }
        int Own(int i, MatterDef m, int nx, int ny, int nz)
        {
            int n = Corner(); ref var c = ref Corners[n]; c = Corners[i]; bool wild = m.WildR >= 0;
            c.NX = nx; c.NY = ny; c.NZ = nz; c.R = Byte(wild ? m.WildR : m.R); c.G = Byte(wild ? m.WildG : m.G); c.B = Byte(wild ? m.WildB : m.B); c.Glow = m.Glow; c.V = m.Grain; return n;
        }
        void Quad(int a, int b, int c, int d, bool turn)
        {
            if (a < 0 || b < 0 || c < 0 || d < 0) return;
            // Cut along the shorter diagonal, that hides long thin triangles.
            float ac = Gap(a, c), bd = Gap(b, d);
            if (turn) (b, d) = (d, b);
            if (ac <= bd) { Tri(a, b, c); Tri(a, c, d); } else { Tri(b, c, d); Tri(b, d, a); }
        }
        float Gap(int a, int b) { ref var p = ref Corners[a]; ref var q = ref Corners[b]; float x = p.X-q.X, y = p.Y-q.Y, z = p.Z-q.Z; return x*x+y*y+z*z; }

        static byte Byte(float v) => (byte)Math.Max(0, Math.Min(255, v*255));
        internal static float Hash(int n) { unchecked { n = (n << 13)^n; return ((n*(n*n*15731+789221)+1376312589)&0x7fffffff)/2147483647f; } }
    }
}
