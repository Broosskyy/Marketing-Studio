using System;
using System.Collections.Generic;

namespace Nexus
{
    /// <summary>Classes of sound. Each has its place in the mix, its own number of voices and its own rank when voices run short.</summary>
    public enum Bus { Ui, Speech, Warn, Hero, Weapon, Impact, Boom, Creature, Step, Body, World, Handling }

    public sealed class BusDef
    {
        public Bus Bus;
        /// <summary>Higher wins when all voices are taken.</summary>
        public int Rank;
        /// <summary>Voices this class may use at once, and how many of the same sound.</summary>
        public int Voices, Same;
        /// <summary>Loudness of the loudest tenth of a second at full volume that a sound of this class should have, in dB, with the tolerance the table checks.</summary>
        public float Level, Spread;
        /// <summary>Swallowed by walls. Interface, warnings and the hero's own sounds are not.</summary>
        public bool Walls = true;
        /// <summary>Seconds in which the same sound from nearly the same place counts as one.</summary>
        public float Gap = .03f;
    }

    /// <summary>
    /// Rules of the mixer without engine types: which class a sound belongs to, who gives up a voice, which variant comes next.
    /// </summary>
    public static class Mix
    {
        static readonly BusDef[] all =
        {
            new BusDef { Bus = Bus.Ui, Rank = 70, Voices = 8, Same = 3, Level = -27, Spread = 12, Walls = false, Gap = .02f },
            new BusDef { Bus = Bus.Speech, Rank = 90, Voices = 3, Same = 1, Level = -18, Spread = 7, Walls = false },
            new BusDef { Bus = Bus.Warn, Rank = 95, Voices = 6, Same = 3, Level = -17, Spread = 6, Walls = false, Gap = .06f },
            new BusDef { Bus = Bus.Hero, Rank = 80, Voices = 12, Same = 4, Level = -17, Spread = 9, Walls = false },
            new BusDef { Bus = Bus.Weapon, Rank = 60, Voices = 14, Same = 7, Level = -14, Spread = 8 },
            new BusDef { Bus = Bus.Impact, Rank = 50, Voices = 14, Same = 5, Level = -17, Spread = 9 },
            new BusDef { Bus = Bus.Boom, Rank = 65, Voices = 8, Same = 4, Level = -12, Spread = 7 },
            new BusDef { Bus = Bus.Creature, Rank = 55, Voices = 10, Same = 4, Level = -17, Spread = 9 },
            new BusDef { Bus = Bus.Step, Rank = 25, Voices = 10, Same = 5, Level = -30, Spread = 5 },
            new BusDef { Bus = Bus.Body, Rank = 20, Voices = 6, Same = 3, Level = -28, Spread = 8 },
            new BusDef { Bus = Bus.World, Rank = 35, Voices = 10, Same = 4, Level = -20, Spread = 11 },
            // Magazines, bolts and holsters: meant for the hero alone, far below the shot.
            new BusDef { Bus = Bus.Handling, Rank = 45, Voices = 6, Same = 2, Level = -24, Spread = 5, Walls = false },
        };
        public static BusDef Of(Bus b) => all[(int)b];
        public static int Classes => all.Length;

        static readonly (string start, Bus bus)[] words =
        {
            ("ui_", Bus.Ui), ("arc_", Bus.Ui), ("hit_confirm", Bus.Ui), ("hit_crit", Bus.Ui), ("kill_confirm", Bus.Ui), ("buy", Bus.Ui), ("sell", Bus.Ui), ("equip", Bus.Ui), ("craft", Bus.Ui), ("checkpoint", Bus.Ui), ("race_", Bus.Ui),
            ("warn_", Bus.Warn), ("bot_alert", Bus.Warn), ("voice_", Bus.Speech),
            ("step_", Bus.Step), ("px_step", Bus.Step), ("body_", Bus.Body), ("cloth", Bus.Body), ("servo", Bus.Body), ("rustle", Bus.Body), ("draw_", Bus.Handling), ("stow_", Bus.Handling),
            ("parry", Bus.Hero), ("hurt_", Bus.Hero), ("block_", Bus.World), ("block", Bus.Hero), ("guard_", Bus.Hero), ("shield_", Bus.Hero), ("suit_", Bus.Hero), ("form_", Bus.Hero), ("helmet", Bus.Hero), ("overdrive", Bus.Hero), ("ascend", Bus.Hero), ("heal", Bus.Hero), ("revive", Bus.Hero), ("downed", Bus.Hero), ("low_health", Bus.Hero),
            ("dash", Bus.Hero), ("land_", Bus.Hero), ("slide_", Bus.Hero), ("climb_", Bus.Hero), ("wall_", Bus.Hero), ("grapple_", Bus.Hero), ("thruster", Bus.Hero), ("flight_", Bus.Hero), ("sonic", Bus.Boom), ("effort_", Bus.Hero), ("teleport", Bus.Hero), ("time_slow", Bus.Hero),
            ("shot_", Bus.Weapon), ("reload_", Bus.Handling), ("weapon_", Bus.Handling), ("dry", Bus.Handling), ("swing", Bus.Hero), ("blade_", Bus.Weapon), ("charge_", Bus.Weapon), ("missiles", Bus.Weapon), ("enemy_shot", Bus.Weapon), ("casing", Bus.Body), ("beam_", Bus.Weapon), ("chain", Bus.Weapon), ("fam_", Bus.Weapon), ("bolt_", Bus.Weapon), ("pump", Bus.Handling),
            ("hit_", Bus.Impact), ("impact_", Bus.Impact), ("ricochet", Bus.Impact), ("glass_", Bus.Impact), ("crate_", Bus.Impact), ("hammer_", Bus.Impact), ("crash", Bus.Impact), ("bodyfall", Bus.Impact),
            ("boom_", Bus.Boom), ("shockwave", Bus.Boom), ("emp", Bus.Boom), ("ultimate", Bus.Boom), ("gravity_well", Bus.Boom), ("thunder", Bus.Boom),
            ("px_", Bus.Creature), ("boss_", Bus.Creature), ("bot_", Bus.Creature), ("motte_", Bus.Creature), ("foe_", Bus.Creature), ("hound_", Bus.Creature), ("wraith_", Bus.Creature), ("troop_", Bus.Creature), ("mech_", Bus.Creature),
        };
        static readonly Dictionary<string, Bus> known = new Dictionary<string, Bus>();
        /// <summary>Class of a sound by its name. The first fitting beginning in the list wins, everything unknown belongs to the world.</summary>
        public static Bus Class(string name)
        {
            if (known.TryGetValue(name, out var b)) return b;
            b = Bus.World;
            foreach (var (start, bus) in words)
                if (name.StartsWith(start, StringComparison.Ordinal)) { b = bus; break; }
            return known[name] = b;
        }

        /// <summary>A voice that is playing, as the choice sees it.</summary>
        public struct Voice { public bool Busy; public Bus Bus; public int Name; public float Loud, Left; }

        /// <summary>
        /// Voice for a new sound: index, or -1 when it should stay silent. A class over its limit replaces its own quietest voice; a full pool gives up the
        /// voice with the lowest rank, and among equals the quietest. Nothing is taken from a higher rank, so a warning is never lost to a casing.
        /// </summary>
        public static int Choose(Voice[] v, Bus bus, int name, float loud)
        {
            var d = Of(bus);
            int free = -1, own = -1, twin = -1, low = -1, owns = 0, twins = 0;
            for (int i = 0; i < v.Length; i++)
            {
                if (!v[i].Busy) { if (free < 0) free = i; continue; }
                if (v[i].Bus == bus)
                {
                    owns++;
                    if (own < 0 || Weak(v[i], v[own])) own = i;
                    if (v[i].Name == name) { twins++; if (twin < 0 || Weak(v[i], v[twin])) twin = i; }
                }
                if (low < 0 || Below(v[i], v[low])) low = i;
            }
            if (twins >= d.Same) return Yields(v[twin], loud) ? twin : -1;
            if (owns >= d.Voices) return Yields(v[own], loud) ? own : -1;
            if (free >= 0) return free;
            if (low < 0) return -1;
            int rank = Of(v[low].Bus).Rank;
            return rank < d.Rank || rank == d.Rank && Yields(v[low], loud) ? low : -1;
        }
        /// <summary>A voice that is nearly over or quieter than the new sound makes room.</summary>
        static bool Yields(in Voice old, float loud) => old.Left < .08f || old.Loud*Math.Min(1, old.Left*3) <= loud*1.05f;
        static bool Weak(in Voice a, in Voice b) => a.Loud*Math.Min(1, a.Left*3) < b.Loud*Math.Min(1, b.Left*3);
        static bool Below(in Voice a, in Voice b) { int x = Of(a.Bus).Rank, y = Of(b.Bus).Rank; return x < y || x == y && Weak(a, b); }

        /// <summary>Loudness at a distance with the logarithmic roll-off that the game uses: full up to near, then halved with every doubling.</summary>
        public static float Fade(float distance, float near) => distance <= near ? 1 : near/distance;
        /// <summary>Beyond this loudness nobody hears it, so it takes no voice.</summary>
        public const float Silent = .012f;

        /// <summary>Loudness and upper limit in Hz behind walls: the first wall takes most of the highs, more walls take the rest.</summary>
        public static void Behind(int walls, out float volume, out float cutoff)
        {
            volume = walls <= 0 ? 1 : walls == 1 ? .62f : .4f;
            cutoff = walls <= 0 ? 22000 : walls == 1 ? 1900 : 900;
        }
        /// <summary>Upper limit in Hz that air leaves over a distance. A fight two streets away rumbles instead of hissing.</summary>
        public static float Air(float metres) => metres < 28 ? 22000 : Math.Max(1400, 22000*(float)Math.Pow(28/metres, 1.15));
    }

    /// <summary>
    /// Order of variants: every one comes once before any comes again, and the last of a round is never the first of the next.
    /// Pure chance repeats one of four steps immediately every fourth time, which is exactly what an ear picks up as a machine.
    /// </summary>
    public sealed class Shuffle
    {
        readonly int[] order;
        int at;
        uint seed;
        public Shuffle(int n, int start)
        {
            order = new int[Math.Max(1, n)];
            for (int i = 0; i < order.Length; i++) order[i] = i;
            seed = (uint)start*2654435761u+1;
            Mix();
        }
        int Random(int n)
        {
            seed ^= seed << 13;
            seed ^= seed >> 17;
            seed ^= seed << 5;
            return (int)(seed%(uint)n);
        }
        void Mix()
        {
            int last = order[order.Length-1];
            for (int i = order.Length-1; i > 0; i--)
            {
                int k = Random(i+1);
                (order[i], order[k]) = (order[k], order[i]);
            }
            if (order.Length > 1 && order[0] == last) (order[0], order[order.Length-1]) = (order[order.Length-1], order[0]);
            at = 0;
        }
        /// <summary>The variant that comes next. It counts as used only after Take, so that a sound without a voice does not shift the order that is heard.</summary>
        public int Peek()
        {
            if (at >= order.Length) Mix();
            return order[at];
        }
        public void Take() => at++;
        public int Next()
        {
            int k = Peek();
            Take();
            return k;
        }
    }
}
