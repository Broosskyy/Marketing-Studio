using System;
using System.Collections.Generic;
using System.Globalization;

namespace Nexus.Net
{
    /// <summary>One solid of an arena: an upright box, or a wedge that rises in one direction.</summary>
    public struct Solid
    {
        public V3 Min, Max;
        /// <summary>0 box, 1 rises to +X, 2 to -X, 3 to +Z, 4 to -Z.</summary>
        public byte Ramp;
        public string Tag;

        public float Top(float x, float z)
        {
            if (Ramp == 0) return Max.Y;
            float k;
            if (Ramp <= 2) k = (Clamp(x, Min.X, Max.X)-Min.X)/(Max.X-Min.X);
            else k = (Clamp(z, Min.Z, Max.Z)-Min.Z)/(Max.Z-Min.Z);
            if (Ramp == 2 || Ramp == 4) k = 1-k;
            return Min.Y+(Max.Y-Min.Y)*k;
        }

        static float Clamp(float v, float a, float b) => v < a ? a : v > b ? b : v;
    }

    public struct Spawn
    {
        public V3 P;
        public float Yaw;
        public int Team;
    }

    public struct Zone
    {
        public string Name;
        public V3 P;
        public float R;
    }

    public struct Pad
    {
        public V3 P;
        public float R, Up;
    }

    /// <summary>
    /// The collision, spawn points and zones of one arena. Server and client build it from the same text, see Arenas.
    /// Lines: box tag x y z w h d | ramp tag x y z w h d dir | spawn team x y z yaw | zone name x y z r | pad x y z r up.
    /// "mirror" repeats everything before it, turned by half a circle and with the teams exchanged.
    /// </summary>
    public sealed class Arena
    {
        public const float Step = .48f;
        const float Cell = 4, Reach = 1.1f;
        public string Id, Name;
        public float HalfX, HalfZ;
        public Solid[] Solids;
        public readonly List<Spawn> Spawns = new List<Spawn>();
        public readonly List<Zone> Zones = new List<Zone>();
        public readonly List<Pad> Pads = new List<Pad>();
        public Nav Nav { get; private set; }
        int[][] grid;
        int nx, nz;

        public static Arena Parse(string text)
        {
            var a = new Arena();
            var solids = new List<Solid>();
            foreach (string raw in text.Split('\n'))
            {
                string line = raw.Trim();
                if (line.Length == 0 || line[0] == '#') continue;
                a.Line(line.Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries), solids);
            }
            a.Solids = solids.ToArray();
            a.Index();
            a.Nav = new Nav(a);
            return a;
        }

        static float F(string s) => float.Parse(s, CultureInfo.InvariantCulture);
        static V3 P(string[] f, int i) => new V3(F(f[i]), F(f[i+1]), F(f[i+2]));

        void Line(string[] f, List<Solid> solids)
        {
            switch (f[0])
            {
                case "arena":
                    Id = f[1];
                    Name = string.Join(" ", f, 2, f.Length-2);
                    break;
                case "size":
                    HalfX = F(f[1]);
                    HalfZ = F(f[2]);
                    break;
                case "box":
                case "ramp":
                    V3 c = P(f, 2), s = P(f, 5);
                    solids.Add(new Solid { Tag = f[1], Min = new V3(c.X-s.X/2, c.Y, c.Z-s.Z/2), Max = new V3(c.X+s.X/2, c.Y+s.Y, c.Z+s.Z/2), Ramp = f[0] == "box" ? (byte)0 : Direction(f[8]) });
                    break;
                case "spawn":
                    Spawns.Add(new Spawn { Team = int.Parse(f[1]), P = P(f, 2), Yaw = F(f[5])*MathF.PI/180 });
                    break;
                case "zone":
                    Zones.Add(new Zone { Name = f[1], P = P(f, 2), R = F(f[5]) });
                    break;
                case "pad":
                    Pads.Add(new Pad { P = P(f, 1), R = F(f[4]), Up = F(f[5]) });
                    break;
                case "mirror":
                    Mirror(solids);
                    break;
                default:
                    throw new FormatException("unknown arena line "+f[0]);
            }
        }

        static byte Direction(string s) => (byte)(s == "+x" ? 1 : s == "-x" ? 2 : s == "+z" ? 3 : 4);
        static V3 Turn(V3 p) => new V3(-p.X, p.Y, -p.Z);

        void Mirror(List<Solid> solids)
        {
            int n = solids.Count;
            for (int i = 0; i < n; i++)
            {
                var s = solids[i];
                byte r = s.Ramp == 0 ? (byte)0 : (byte)(s.Ramp%2 == 1 ? s.Ramp+1 : s.Ramp-1);
                solids.Add(new Solid { Tag = s.Tag, Ramp = r, Min = new V3(-s.Max.X, s.Min.Y, -s.Max.Z), Max = new V3(-s.Min.X, s.Max.Y, -s.Min.Z) });
            }
            n = Spawns.Count;
            for (int i = 0; i < n; i++) Spawns.Add(new Spawn { P = Turn(Spawns[i].P), Yaw = Spawns[i].Yaw+MathF.PI, Team = Spawns[i].Team < 2 ? 1-Spawns[i].Team : Spawns[i].Team });
            n = Pads.Count;
            for (int i = 0; i < n; i++) Pads.Add(new Pad { P = Turn(Pads[i].P), R = Pads[i].R, Up = Pads[i].Up });
        }

        void Index()
        {
            nx = (int)MathF.Ceiling(HalfX*2/Cell);
            nz = (int)MathF.Ceiling(HalfZ*2/Cell);
            grid = new int[nx*nz][];
            var l = new List<int>();
            for (int z = 0; z < nz; z++)
                for (int x = 0; x < nx; x++)
                {
                    float x0 = x*Cell-HalfX-Reach, x1 = x0+Cell+2*Reach, z0 = z*Cell-HalfZ-Reach, z1 = z0+Cell+2*Reach;
                    l.Clear();
                    for (int i = 0; i < Solids.Length; i++)
                        if (Solids[i].Min.X < x1 && Solids[i].Max.X > x0 && Solids[i].Min.Z < z1 && Solids[i].Max.Z > z0) l.Add(i);
                    grid[z*nx+x] = l.ToArray();
                }
        }

        /// <summary>Indices of the solids that can touch a body near this point.</summary>
        public int[] Near(float x, float z)
        {
            int i = (int)((x+HalfX)/Cell), j = (int)((z+HalfZ)/Cell);
            i = i < 0 ? 0 : i >= nx ? nx-1 : i;
            j = j < 0 ? 0 : j >= nz ? nz-1 : j;
            return grid[j*nx+i];
        }

        static bool Over(in Solid s, float x, float z, float r) => s.Min.X < x+r && s.Max.X > x-r && s.Min.Z < z+r && s.Max.Z > z-r;

        /// <summary>Highest standing surface under the footprint that is not above the limit. Very low number when there is none.</summary>
        public float Floor(float x, float z, float r, float limit)
        {
            float best = -1000;
            foreach (int i in Near(x, z))
            {
                ref Solid s = ref Solids[i];
                if (!Over(s, x, z, r)) continue;
                float t = s.Top(x, z);
                if (t <= limit && t > best) best = t;
            }
            return best;
        }

        /// <summary>Whether a standing body fits here, with feet at y.</summary>
        public bool Free(float x, float y, float z, float r, float height)
        {
            foreach (int i in Near(x, z))
            {
                ref Solid s = ref Solids[i];
                if (Over(s, x, z, r) && s.Top(x, z) > y+.02f && s.Min.Y < y+height) return false;
            }
            return true;
        }

        /// <summary>Lowest underside above the feet, for the head.</summary>
        public float Ceiling(float x, float y, float z, float r)
        {
            float best = 1000;
            foreach (int i in Near(x, z))
            {
                ref Solid s = ref Solids[i];
                if (Over(s, x, z, r) && s.Min.Y >= y+.5f && s.Min.Y < best) best = s.Min.Y;
            }
            return best;
        }

        /// <summary>Moves along one axis and stops at walls. Low edges are climbed by the caller. Returns true when something was hit.</summary>
        public bool Slide(ref V3 p, float d, bool alongX, float r, float height)
        {
            if (d == 0) return false;
            float x = alongX ? p.X+d : p.X, z = alongX ? p.Z : p.Z+d;
            bool hit = false;
            foreach (int i in Near(p.X, p.Z))
            {
                ref Solid s = ref Solids[i];
                if (!Over(s, x, z, r) || s.Min.Y >= p.Y+height || s.Top(x, z) <= p.Y+Step) continue;
                // Already inside, for example after a rounding error: never push through to the other side.
                if (Over(s, p.X, p.Z, r) && s.Top(p.X, p.Z) > p.Y+Step) continue;
                hit = true;
                const float gap = .001f;
                if (alongX) x = d > 0 ? s.Min.X-r-gap : s.Max.X+r+gap;
                else z = d > 0 ? s.Min.Z-r-gap : s.Max.Z+r+gap;
            }
            p.X = x;
            p.Z = z;
            return hit;
        }

        /// <summary>First solid on a ray. The direction has length 1.</summary>
        public bool Ray(V3 o, V3 d, float max, out float t, out V3 normal)
        {
            t = max;
            normal = default;
            bool any = false;
            for (int i = 0; i < Solids.Length; i++)
                if (Hit(Solids[i], o, d, t, out float at, out V3 n))
                {
                    t = at;
                    normal = n;
                    any = true;
                }
            return any;
        }

        public bool Sight(V3 a, V3 b)
        {
            V3 d = b-a;
            float l = d.Length;
            if (l < .01f) return true;
            d = d*(1/l);
            for (int i = 0; i < Solids.Length; i++)
                if (Hit(Solids[i], a, d, l, out _, out _)) return false;
            return true;
        }

        static bool Hit(in Solid s, V3 o, V3 d, float max, out float t, out V3 n)
        {
            float enter = 0, leave = max;
            t = 0;
            n = default;
            int face = 0;
            if (!Cut(o.X, d.X, s.Min.X, s.Max.X, 1, ref enter, ref leave, ref face)) return false;
            if (!Cut(o.Y, d.Y, s.Min.Y, s.Max.Y, 3, ref enter, ref leave, ref face)) return false;
            if (!Cut(o.Z, d.Z, s.Min.Z, s.Max.Z, 5, ref enter, ref leave, ref face)) return false;
            if (s.Ramp != 0 && !Wedge(s, o, d, ref enter, ref leave, ref face)) return false;
            if (face == 0) return false;
            t = enter;
            n = Normal(s, face);
            return true;
        }

        static bool Cut(float o, float d, float a, float b, int id, ref float enter, ref float leave, ref int face)
        {
            if (MathF.Abs(d) < 1e-7f) return o > a && o < b;
            float x = (a-o)/d, y = (b-o)/d;
            int f = id;
            if (x > y)
            {
                float k = x;
                x = y;
                y = k;
                f = id+1;
            }
            if (x > enter)
            {
                enter = x;
                face = f;
            }
            if (y < leave) leave = y;
            return enter < leave;
        }

        /// <summary>Slope as a half space: n * p is at most c inside the wedge.</summary>
        static V3 Slope(in Solid s, out float c)
        {
            float h = s.Max.Y-s.Min.Y;
            bool x = s.Ramp <= 2;
            float l = x ? s.Max.X-s.Min.X : s.Max.Z-s.Min.Z, k = (s.Ramp%2 == 1 ? -h : h)/l;
            V3 n = (x ? new V3(k, 1, 0) : new V3(0, 1, k)).Unit;
            V3 low = new V3(s.Ramp == 2 ? s.Max.X : s.Min.X, s.Min.Y, s.Ramp == 4 ? s.Max.Z : s.Min.Z);
            c = V3.Dot(n, low);
            return n;
        }

        static bool Wedge(in Solid s, V3 o, V3 d, ref float enter, ref float leave, ref int face)
        {
            V3 n = Slope(s, out float c);
            float along = V3.Dot(n, d), far = c-V3.Dot(n, o);
            if (MathF.Abs(along) < 1e-7f) return far > 0;
            float t = far/along;
            if (along < 0)
            {
                if (t > enter)
                {
                    enter = t;
                    face = 7;
                }
            }
            else if (t < leave) leave = t;
            return enter < leave;
        }

        static V3 Normal(in Solid s, int face)
        {
            switch (face)
            {
                case 1: return new V3(-1, 0, 0);
                case 2: return new V3(1, 0, 0);
                case 3: return new V3(0, -1, 0);
                case 4: return new V3(0, 1, 0);
                case 5: return new V3(0, 0, -1);
                case 6: return new V3(0, 0, 1);
                default: return Slope(s, out _);
            }
        }
    }
}
