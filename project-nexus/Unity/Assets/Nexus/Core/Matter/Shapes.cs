using System;
using System.Collections.Generic;

namespace Nexus
{
    /// <summary>
    /// Forms matter can be put into. Buildings are cells of one metre, things are cells of 1/16 metre. x is to the side, y up, z ahead,
    /// the origin is the cell the request points at.
    /// </summary>
    public sealed class Shape
    {
        public string Id, Name;
        /// <summary>Carried in a hand instead of standing in the world.</summary>
        public bool Thing;
        public (int x, int y, int z)[] Cells;
        /// <summary>Grams of a thing of this matter, rounded up so that nothing is free. A sixteenth metre cubed is 1/4096 of a cell.</summary>
        public long Grams(byte matter) => (Cells.Length*(long)Matters.Get(matter).Weight*1000+4095)/4096;
    }

    public static class Shapes
    {
        static readonly Dictionary<string, Shape> all = new Dictionary<string, Shape>();
        public static IEnumerable<Shape> All => all.Values;
        public static Shape Get(string id) => id != null && all.TryGetValue(id, out var s) ? s : null;

        static void Add(string id, string name, bool thing, Func<int, int, int, bool> inside, int rx, int y0, int y1, int z0, int z1)
        {
            var l = new List<(int, int, int)>();
            for (int y = y0; y <= y1; y++) for (int z = z0; z <= z1; z++) for (int x = -rx; x <= rx; x++) if (inside(x, y, z)) l.Add((x, y, z));
            all[id] = new Shape { Id = id, Name = name, Thing = thing, Cells = l.ToArray() };
        }

        static Shapes()
        {
            Add("block", "Block", false, (x, y, z) => true, 0, 0, 0, 0, 0);
            Add("wall", "Wall", false, (x, y, z) => y < 3 || (x&1) == 0, 3, 0, 3, 0, 0);
            Add("bridge", "Bridge", false, (x, y, z) => y == 0 || Math.Abs(x) == 1 && z%3 == 0, 1, 0, 1, 0, 11);
            Add("stairs", "Stairs", false, (x, y, z) => y == z || y == z-1, 1, 0, 5, 0, 6);
            Add("pillar", "Pillar", false, (x, y, z) => true, 0, 0, 5, 0, 0);
            Add("shelter", "Shelter", false, (x, y, z) => (Math.Abs(x) == 2 || z == 4 || y == 3 || z == 0 && Math.Abs(x) > 0) && !(z == 2 && y == 1), 2, 0, 3, 0, 4);

            // Things: y runs along the handle, the grip is around the origin.
            Add("maul", "Maul", true, (x, y, z) => y < 15 ? Math.Abs(x) <= 0 && z >= 0 && z <= 1 || y > 12 && Math.Abs(x) <= 1 && z >= -1 && z <= 2 : z >= -5 && z <= 6 && Math.Abs(x) <= 2 && !((z == -5 || z == 6) && (Math.Abs(x) == 2 || y == 15 || y == 20)), 2, -4, 20, -5, 6);
            Add("blade", "Blade", true, (x, y, z) => y < 3 ? x == 0 && z >= 0 && z <= 1 : y == 3 ? Math.Abs(x) <= 1 && z >= -2 && z <= 3 : x == 0 && z >= 0 && z <= (y > 21 ? 24-y : 2), 1, -3, 24, -2, 3);
            Add("shield", "Shield", true, (x, y, z) => z == 0 && x*x+y*y <= 72 || z == 1 && x*x+y*y <= 10, 8, -8, 8, 0, 1);
        }

        /// <summary>Quarter turns around the upright axis.</summary>
        public static (int x, int y, int z) Turn((int x, int y, int z) c, int turns)
        {
            switch (turns&3) { case 1: return (c.z, c.y, -c.x); case 2: return (-c.x, c.y, -c.z); case 3: return (-c.z, c.y, c.x); default: return c; }
        }
    }
}
