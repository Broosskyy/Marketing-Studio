using System;
using System.Collections.Generic;

namespace Nexus
{
    /// <summary>
    /// Harrenmark as numbers: where the whole country lies in the scene, its river, its roads and its places. The country has its own metres
    /// (x right, y up, z forward, the town around 52, 330) and <see cref="Z"/> is the only place that says where they begin.
    /// The ground formula stands in wherever no finished ground is there.
    /// </summary>
    public static class HarrenPlan
    {
        /// <summary>Where the country begins in the scene.</summary>
        public const float X = 0, Y = 0, Z = 4000;
        /// <summary>Beyond this line one is in Harrenmark and nowhere else.</summary>
        public const float Border = 2500;
        /// <summary>Surface of the river, and how far below it nobody can stand any more.</summary>
        public const float Water = 0, Deep = 1.25f;
        /// <summary>In front of every name that Harrenmark adds to the anchors and paths of the city.</summary>
        public const string Prefix = "hm_";

        /// <summary>Middle of the river from west to east, x and z.</summary>
        public static readonly float[] River = { -620, 760, -330, 520, -190, 360, -60, 262, 60, 214, 190, 206, 330, 150, 470, 20, 640, -160 };
        /// <summary>The path from the post station over the bridge to the market.</summary>
        public static readonly float[] Way = { -3, -14, 0, 6, 6, 34, -6, 80, -34, 130, -30, 176, -12, 214, 6, 262, 24, 300, 44, 330 };
        /// <summary>From the market up to the castle and on to the mountains.</summary>
        public static readonly float[] Up = { 44, 330, 90, 372, 150, 420, 230, 470, 330, 560, 420, 740 };
        /// <summary>Where the village makes its stand: a mown field in the wheat west of the hill, no tree within 39 metres, the castle ahead.</summary>
        public const float LineX = -100, LineZ = 118, LineYaw = 46, LineR = 34;

        /// <summary>A place with a name. The first one that is near enough counts.</summary>
        public sealed class Place
        {
            public string Anchor, Name, Icon;
            public float R;
            /// <summary>Can one travel there from the map?</summary>
            public bool Travel;
        }
        public static readonly Place[] Places =
        {
            new Place { Anchor = "tower_top", Name = "Harren Castle", R = 62 },
            new Place { Anchor = "castle_gate", Name = "Harren Castle", Icon = "shield", R = 45, Travel = true },
            new Place { Anchor = "bridge_mid", Name = "The King's Bridge", Icon = "road", R = 32, Travel = true },
            new Place { Anchor = "mill", Name = "Wendel's Mill", Icon = "gear", R = 36, Travel = true },
            new Place { Anchor = "market", Name = "Eichfurt", Icon = "bag", R = 95, Travel = true },
            new Place { Anchor = "post_station", Name = "The Old Post Station", Icon = "letter", R = 60, Travel = true },
            new Place { Anchor = "ferry", Name = "The Ferry", Icon = "arrow", R = 30, Travel = true },
            new Place { Anchor = "forest_glade", Name = "Rootwood", Icon = "eye", R = 90, Travel = true },
            new Place { Anchor = "moor", Name = "The Lantern Moor", Icon = "star", R = 90, Travel = true },
            new Place { Anchor = "academy_ruin", Name = "The Fallen Academy", Icon = "rift", R = 60, Travel = true },
            new Place { Anchor = "field", Name = "The Long Fields", R = 90 },
        };
        public const string Everywhere = "Harrenmark";

        /// <summary>Stand-in places for as long as the finished country does not bring its own: name, x, z, yaw.</summary>
        public static readonly (string Name, float X, float Z, float Yaw)[] Anchors =
        {
            ("gate", -8, -10, 20), ("post_station", 4, -2, 0), ("mill", 80, 238, 160), ("bridge_a", -31, 180, 28), ("bridge_b", -14, 212, 208), ("bridge_mid", -23, 196, 28),
            ("market", 48, 332, 180), ("well", 56, 324, 0), ("smithy", 20, 318, 90), ("tavern", 74, 318, 270), ("church", 66, 346, 200), ("castle_gate", 150, 340, 205), ("castle_yard", 165, 372, 205),
            ("oath_stone_1", 22, 92, 200), ("oath_stone_2", -120, 330, 120), ("oath_stone_3", 196, 300, 250), ("forest_glade", -260, 430, 90), ("moor", 260, 60, 0), ("academy_ruin", 330, 420, 230), ("tower_top", 172, 380, 205),
            ("camp_1", -150, 120, 60), ("camp_2", 250, 250, 270), ("camp_3", -80, 470, 180),
            ("secret_1", 12, 14, 0), ("secret_2", -23, 188, 0), ("secret_3", 66, 356, 0), ("secret_4", -270, 446, 0), ("secret_5", 290, 86, 0), ("secret_6", 340, 436, 0), ("field", -90, 60, 0), ("ferry", 130, 224, 200),
        };

        static float Smooth(float a, float b, float x) { x = Math.Max(0, Math.Min(1, (x-a)/(b-a))); return x*x*(3-2*x); }
        static float Bump(float x, float z, float cx, float cz, float r) => 1-Smooth(0, r, (float)Math.Sqrt((x-cx)*(x-cx)+(z-cz)*(z-cz)));
        /// <summary>Distance from a point to a line of points.</summary>
        public static float Distance(float[] line, float x, float z)
        {
            float best = 1e9f;
            for (int i = 0; i+3 < line.Length; i += 2)
            {
                float ax = line[i], az = line[i+1], bx = line[i+2]-ax, bz = line[i+3]-az, k = Math.Max(0, Math.Min(1, ((x-ax)*bx+(z-az)*bz)/(bx*bx+bz*bz))), dx = ax+bx*k-x, dz = az+bz*k-z;
                best = Math.Min(best, dx*dx+dz*dz);
            }
            return (float)Math.Sqrt(best);
        }
        /// <summary>Stand-in ground: the hill of the post station, the river, the rock of the castle, soft country in between.</summary>
        public static float Height(float x, float z)
        {
            float soft = (float)(Math.Sin(x*.013f+1)*Math.Cos(z*.011f)*3.2+Math.Sin(x*.031f+z*.027f)*1.1);
            float h = 7+soft*(1-Bump(x, z, 52, 330, 130)), river = Distance(River, x, z);
            h += 30*Bump(x, z, -6, -4, 130)+34*Bump(x, z, 165, 372, 74)*1.02f+Math.Max(0, Math.Abs(x)-420)*.12f+Math.Max(0, z-700)*.2f;
            return h+(-2.8f-h)*(1-Smooth(9, 34, river));
        }

        /// <summary>The place of a point given in the metres of the country, by distance on the ground.</summary>
        public static string Name(float x, float z, Func<string, (float x, float z)> at)
        {
            foreach (var p in Places)
            {
                var (ax, az) = at(p.Anchor);
                if ((x-ax)*(x-ax)+(z-az)*(z-az) < p.R*p.R) return p.Name;
            }
            return Everywhere;
        }
    }
}
