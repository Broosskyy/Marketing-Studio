using System;

namespace Nexus
{
    /// <summary>The generators by name, as realms call them.</summary>
    public static class Grounds
    {
        public static IGround Get(string id) => id == "terraces" ? new TerraceGround() : id == "pebble" ? new PebbleGround() : id == "yard" ? new YardGround(false) : id == "yard_blocks" ? new YardGround(true) : (IGround)null;
        internal static byte Net(string id) => Matters.Get(id).Net;
    }

    /// <summary>
    /// A stone of thirty metres radius with a core that holds: hills, two craters, a cap of ice, a hot side with glass and lava, arches of living wood and
    /// needles of standing light.
    /// </summary>
    public sealed class PebbleGround : IGround
    {
        public const float R = 30;
        public string Id => "pebble"; public int Version => 1; public (int x, int y, int z) Low => (-4, -4, -4); public (int x, int y, int z) High => (4, 4, 4);
        static readonly byte core = Grounds.Net("bedrock"), rock = Grounds.Net("slate"), basalt = Grounds.Net("basalt"), moss = Grounds.Net("mycel"), ice = Grounds.Net("ice"), sand = Grounds.Net("sand"), glass = Grounds.Net("glass"), lava = Grounds.Net("lava"), lumen = Grounds.Net("lumen"), crystal = Grounds.Net("crystal"), ore = Grounds.Net("ore");
        static readonly (float x, float y, float z, float r)[] craters = { (.72f, .30f, .62f, .34f), (-.55f, -.62f, .56f, .46f) };
        static readonly (float x, float y, float z)[] needles = { (.42f, .86f, -.28f), (-.38f, .80f, .46f), (-.70f, .40f, -.59f), (.10f, -.10f, -.99f), (.93f, -.30f, -.2f), (-.96f, -.2f, .2f) };
        static readonly (float x, float y, float z, float ax, float ay, float az)[] arches = { (.12f, .93f, .34f, 1, 0, 0), (-.5f, .82f, -.28f, .3f, 0, 1), (.62f, .60f, -.5f, 0, .6f, .8f), (.2f, .1f, .97f, 1, .2f, 0) };

        public void Fill(int cx, int cy, int cz, byte[] id, byte[] fill)
        {
            // Nothing to do far from the ball.
            float mx = cx*16+8, my = cy*16+8, mz = cz*16+8; if (mx*mx+my*my+mz*mz > 62*62) return;
            for (int y = 0; y < 16; y++) for (int z = 0; z < 16; z++) for (int x = 0; x < 16; x++)
            {
                float px = cx*16+x+.5f, py = cy*16+y+.5f, pz = cz*16+z+.5f, d = MathF.Sqrt(px*px+py*py+pz*pz); if (d > 46) continue;
                float nx = px/d, ny = py/d, nz = pz/d, top = Height(nx, ny, nz), full = top-d; byte m = 0;
                if (full > -1)
                {
                    float cap = ny*-1-.72f+(Globe.Noise(nx*4, ny*4, nz*4, 9)-.5f)*.2f, hot = nx*.8f+ny*-.4f+nz*-.45f+(Globe.Noise(nx*5, ny*5, nz*5, 12)-.5f)*.3f;
                    float deep = top-d, vein = Globe.Noise(px*.16f, py*.16f, pz*.16f, 21);
                    m = d < 6 ? core : d < 10 ? lava : cap > 0 && deep < 4 ? ice : hot > .62f ? deep < 1.6f ? sand : deep < 2.6f ? glass : basalt : deep < 1.8f ? moss : vein > .80f ? ore : vein < .16f ? crystal : rock;
                }
                foreach (var n in needles)
                {
                    // A slim cone that stands on the ground.
                    float along = px*n.x+py*n.y+pz*n.z, l2 = MathF.Sqrt(n.x*n.x+n.y*n.y+n.z*n.z); along /= l2; if (along < 0) continue;
                    float ox = px-n.x/l2*along, oy = py-n.y/l2*along, oz = pz-n.z/l2*along, side = MathF.Sqrt(ox*ox+oy*oy+oz*oz), h = along-R, w = h > 11 ? -1 : 1.5f-h*.11f-side;
                    if (w > -.5f && h > -4 && w > full) { full = w; m = lumen; }
                }
                foreach (var a in arches)
                {
                    float l = MathF.Sqrt(a.x*a.x+a.y*a.y+a.z*a.z), ux = a.x/l, uy = a.y/l, uz = a.z/l, k = a.ax*ux+a.ay*uy+a.az*uz, sx = a.ax-ux*k, sy = a.ay-uy*k, sz = a.az-uz*k, sl = MathF.Sqrt(sx*sx+sy*sy+sz*sz); sx /= sl; sy /= sl; sz /= sl;
                    float foot = Height(ux, uy, uz), rx = px-ux*foot, ry = py-uy*foot, rz = pz-uz*foot, u = rx*ux+ry*uy+rz*uz, s = rx*sx+ry*sy+rz*sz, tx = rx-ux*u-sx*s, ty = ry-uy*u-sy*s, tz = rz-uz*u-sz*s;
                    float ring = MathF.Sqrt(u*u+s*s)-6, w = 1.15f-u*.05f-MathF.Sqrt(ring*ring+tx*tx+ty*ty+tz*tz); if (u > -3 && w > -.5f && w > full) { full = w; m = moss; }
                }
                if (m == 0) continue;
                int f = (int)((full+.5f)*255); if (f <= 0) continue; if (f > 255) f = 255;
                int i = MatterGrid.At(x, y, z); id[i] = m; fill[i] = (byte)f;
            }
        }
        /// <summary>Distance of the ground from the middle in a direction.</summary>
        public static float Height(float x, float y, float z)
        {
            float h = R+(Globe.Noise(x*2.6f, y*2.6f, z*2.6f, 3)-.5f)*7+(Globe.Noise(x*7, y*7, z*7, 4)-.5f)*2.2f;
            foreach (var c in craters) { float l = MathF.Sqrt(c.x*c.x+c.y*c.y+c.z*c.z), dx = x-c.x/l, dy = y-c.y/l, dz = z-c.z/l, a = MathF.Sqrt(dx*dx+dy*dy+dz*dz)/c.r; if (a < 1) h += -5*(1-a*a)+(a > .75f ? (a-.75f)*7 : 0); else if (a < 1.3f) h += 1.75f*(1.3f-a)/.3f; }
            // The place of arrival is even.
            float e = MathF.Sqrt(x*x+(y-1)*(y-1)+z*z); return e < .22f ? R+1+(h-R-1)*Math.Max(0, (e-.12f)/.1f) : h;
        }
    }

    /// <summary>
    /// The proving ground: earth on rock, a gap eight metres wide and a ruin (tower, wall with a gate, arch, columns). The same plan as blocks or as
    /// smooth ground, so that both techniques can be compared on equal things.
    /// </summary>
    public sealed class YardGround : IGround
    {
        readonly bool cubes;
        public YardGround(bool cubes) { this.cubes = cubes; }
        public string Id => cubes ? "yard_blocks" : "yard"; public int Version => 1; public (int x, int y, int z) Low => (-3, -1, -3); public (int x, int y, int z) High => (3, 2, 3);
        static readonly byte bed = Grounds.Net("bedrock"), stone = Grounds.Net("stone"), dirt = Grounds.Net("dirt"), grass = Grounds.Net("grass"), brick = Grounds.Net("brick"), metal = Grounds.Net("metal"), plank = Grounds.Net("plank"), glass = Grounds.Net("glass"), ore = Grounds.Net("ore");

        /// <summary>What stands at a point, 0 for nothing.</summary>
        static byte Plan(float x, float y, float z)
        {
            if (y < 0)
            {
                if (y < -14.5f) return bed;
                if (z > 20 && z < 28 && y > -11) return 0;                                                        // the gap
                return y > -1 ? grass : y > -3 ? dirt : Globe.Noise(x*.2f, y*.2f, z*.2f, 5) > .78f ? ore : stone;
            }
            float ax = MathF.Abs(x+12), az = MathF.Abs(z-6);                                                      // the tower
            if (ax < 4 && az < 4 && y < 13) { bool wall = ax > 3 || az > 3, door = az < 1.01f && x > -10 && y < 3; if (wall && !door) return y > 6 && y < 9 && (ax < 1.01f || az < 1.01f) ? glass : y > 12 && ((int)MathF.Floor(x)+(int)MathF.Floor(z)&1) == 0 ? (byte)0 : brick; return y > 5 && y < 6 || y > 11 && y < 12 ? plank : (byte)0; }
            if (z > 14 && z < 15 && x > -6 && x < 14 && y < 5) return MathF.Abs(x-4) < 2 && y < 3 ? (byte)0 : y > 4 && ((int)MathF.Floor(x)&1) == 0 ? (byte)0 : brick;    // the wall with its gate
            float rx = MathF.Sqrt((x-14)*(x-14)+y*y); if (MathF.Abs(z-4) < 1 && rx > 6 && rx < 8) return stone;                                                          // the arch
            for (int i = 0; i < 3; i++) { float cx = x-2-i*4, cz = z-8; if (MathF.Abs(cx) < 1 && MathF.Abs(cz) < 1 && y < 7-i*2) return i == 1 ? metal : brick; }            // columns
            return 0;
        }

        public void Fill(int cx, int cy, int cz, byte[] id, byte[] fill)
        {
            for (int y = 0; y < 16; y++) for (int z = 0; z < 16; z++) for (int x = 0; x < 16; x++)
            {
                float px = cx*16+x, py = cy*16+y, pz = cz*16+z; int i = MatterGrid.At(x, y, z); byte m = Plan(px+.5f, py+.5f, pz+.5f);
                if (cubes) { if (m != 0) { id[i] = m; fill[i] = 255; } continue; }
                // Round the edges: how much of a slightly larger box around the cell is filled.
                if (Matters.Get(m).Sharp) { id[i] = m; fill[i] = 255; continue; }                                  // worked matter has edges
                int n = 0; byte any = m; for (int a = 0; a < 27; a++) { byte q = Plan(px+.5f+(a%3-1)*.62f, py+.5f+(a/3%3-1)*.62f, pz+.5f+(a/9-1)*.62f); if (q == 0 || m == 0 && Matters.Get(q).Sharp) continue; n++; if (any == 0) any = q; }
                if (n == 0) continue; int f = Math.Min(255, n*255/22+(m != 0 ? 40 : -20)); if (f <= 0) continue; id[i] = any; fill[i] = (byte)f;
            }
        }
    }
}
