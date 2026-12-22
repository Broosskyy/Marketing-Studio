using System;
using System.Collections.Generic;

namespace Nexus.Net
{
    /// <summary>The arenas as text, see Arena for the format. The tag of a solid decides how the client dresses it.</summary>
    public static class Arenas
    {
        const string Switchyard = @"
arena switchyard Switchyard Nine
size 36 28
box wall 0 0 -28.5 74 7 1
box wall -36.5 0 0 1 7 58
box block -19 0 -20 10 4 6
box block 14 0 -19 12 3.2 5
ramp ramp 23 0 -19 6 3.2 4 -x
box cover 11 3.2 -16.9 5 1 .5
box cover -1 0 -18 6 1.2 1.2
box crate -8 0 -12 2 2 2
box crate -10.1 0 -12 2 1.1 2
box cover 9 0 -10 1.2 1.2 5
box pillar -14 0 -6 1.6 6 1.6
box pillar 18 0 -8 1.6 6 1.6
box deck -29 3 -6 8 .5 16
ramp ramp -29 0 -18 4 3.5 8 +z
box cover -25.3 3.5 -8 .5 1 8
box crate -30.5 3.5 -9 1.6 1.3 1.6
box cover -20 0 4 1.2 1.2 5
ramp ramp 0 0 -8.5 4 3 7 +z
box pillar -4.4 0 -4.4 .8 2.4 .8
box pillar 4.4 0 -4.4 .8 2.4 .8
box cover -3.4 3 -4.7 3 1 .5
box cover 3.4 3 -4.7 3 1 .5
pad -21.5 0 -3 1.2 15
spawn 0 -33 0 -25.5 0
spawn 0 -27 0 -25.5 0
spawn 0 -12 0 -25.5 0
spawn 0 -7 0 -25.5 0
spawn 0 -1 0 -25.5 0
spawn 0 5 0 -25.5 0
spawn 0 11 0 -25.5 0
spawn 0 33 0 -25.5 0
spawn 2 -34 0 -4 90
spawn 2 -16 0 -10 45
spawn 2 13 0 -4 -90
spawn 2 -29 3.5 0 90
spawn 2 14 3.2 -20 0
mirror
box floor 0 -1 0 74 1 58
box deck 0 2.4 0 10 .6 10
box crate 0 3 0 2 1.3 2
spawn 2 2.5 3 2.5 200
";

        const string Locks = @"
arena locks Lantern Locks
size 44 30
box floor -24.5 -3.5 0 39 3.5 60
box wall -44.5 0 0 1 8 62
box wall 0 -3.5 -30.5 90 11.5 1
ramp ramp -3.9 -2.5 -12 2.2 2.5 8 -z
box deck 0 -.3 -21 10 .3 4
box block -33 0 -16 10 5 10
box cover -27 0 3 6 1.2 1
box cover -20.5 0 10 1 1.2 5
box crate -31.5 0 14.5 2.2 2.2 2.2
box crate -29.3 0 14.8 2 1.1 2
box deck -36 3 8 6 .5 16
ramp ramp -36 0 -3.5 4 3.5 7 +z
box cover -33.3 3.5 9 .5 1 9
box block -14 0 -8 6 3 5
box crate -14 0 0 2 1.2 4
box cover -9 0 8 1.2 1.2 6
box pillar -12 0 18 1.6 7 1.6
box pillar -22 0 -4 1.6 7 1.6
box cover -18 0 23 8 1.2 1.2
box cover -14 0 -22 1.2 1.2 7
box crate -21 0 -25 2 2 2
box cover -3.6 .3 -4.6 2.4 1 .6
pad 2.6 -2.5 -7.5 1.1 14
pad -40 0 14 1.2 15
spawn 0 -41.5 0 -26 90
spawn 0 -41.5 0 -21 90
spawn 0 -41.5 0 -9 90
spawn 0 -41.5 0 4 90
spawn 0 -41.5 0 9 90
spawn 0 -41.5 0 20 90
spawn 0 -41.5 0 25 90
spawn 0 -36 0 27 90
spawn 2 -24 0 -27 45
spawn 2 -10 0 26 135
spawn 2 -26 0 -8 0
spawn 2 0 -2.5 -26 0
spawn 2 -36 3.5 10 90
mirror
box floor 0 -3.5 0 10 1 60
box deck 0 -.3 0 10 .6 12
box crate 0 .3 0 1.6 1.3 1.6
zone A -27 0 9 5
zone B 0 .3 0 5
zone C 27 0 -9 5
";

        const string Breakwater = @"
arena breakwater Breakwater Court
size 30 30
box wall 0 0 -30.5 62 8 1
box wall -30.5 0 0 1 8 60
ramp ramp 0 0 -8 4 2.5 6 +z
box cover -3.5 2.5 -4.7 3 1 .5
box cover 3.5 2.5 -4.7 3 1 .5
box cover 0 0 -15 8 1.2 1.2
box crate -12 0 -12 2.4 2.4 2.4
box crate -9.7 0 -12 2 1.2 2
box block -20 0 5 4 4 8
box pillar 10 0 -20 1.6 6 1.6
box pillar -10 0 -21 1.6 6 1.6
box cover 18 0 -8 1.2 1.2 6
box crate 22 0 -16 2 2 2
box deck -26 3 -16 6 .5 12
ramp ramp -26 0 -6.5 4 3.5 7 -z
pad -16 0 -4 1.2 14
spawn 3 -27 0 -27 45
spawn 3 27 0 -27 -45
spawn 3 0 0 -28 0
spawn 3 -28 0 0 90
spawn 2 -14 0 -26 0
spawn 2 14 0 -24 0
spawn 2 -26 3.5 -18 45
mirror
box floor 0 -1 0 62 1 62
box block 0 0 0 10 2.5 10
box crate 0 2.5 0 1.6 1.2 1.6
spawn 0 -2.5 2.5 -2 180
spawn 0 2.5 2.5 -2 180
spawn 0 -2.5 2.5 2 0
spawn 0 2.5 2.5 2 0
spawn 0 -3.4 2.5 0 -90
spawn 0 3.4 2.5 0 90
spawn 0 0 2.5 -3 180
spawn 0 0 2.5 3 0
";

        public static readonly string[] Texts = { Switchyard, Locks, Breakwater };
        static readonly Arena[] parsed = new Arena[Texts.Length];
        static readonly object gate = new object();

        public static int Count => Texts.Length;

        /// <summary>The arena with this number. Parsed on first use. The object is read-only and may be shared between threads.</summary>
        public static Arena Get(int i)
        {
            lock (gate) return parsed[i] = parsed[i] ?? Arena.Parse(Texts[i]);
        }

        public static int IndexOf(string id)
        {
            for (int i = 0; i < Texts.Length; i++) if (Texts[i].Contains("arena "+id+" ")) return i;
            return -1;
        }
    }
}
