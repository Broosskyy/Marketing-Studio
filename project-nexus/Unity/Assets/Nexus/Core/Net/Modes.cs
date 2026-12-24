using System;

namespace Nexus.Net
{
    public enum Phase : byte { Lobby, Countdown, Live, Overtime, Result }

    /// <summary>A way to play: teams, limits, arenas. Knows nothing about movement or damage, that is the job of a RuleSet.</summary>
    public sealed class ModeDef
    {
        public string Id, Name, Text;
        /// <summary>0 everyone alone, 1 all players together against waves, 2 two teams.</summary>
        public int Teams;
        public int Seats, Limit, Seconds;
        public string[] Arenas;

        public static readonly ModeDef[] All =
        {
            new ModeDef { Id = "tdm", Name = "Team Deathmatch", Text = "Two teams. Every opponent you beat is a point", Teams = 2, Seats = 10, Limit = 75, Seconds = 420, Arenas = new[] { "switchyard", "locks" } },
            new ModeDef { Id = "ffa", Name = "Free for All", Text = "Everybody for themselves", Teams = 0, Seats = 8, Limit = 30, Seconds = 420, Arenas = new[] { "switchyard", "locks" } },
            new ModeDef { Id = "dom", Name = "Domination", Text = "Hold three zones. Every held zone earns points", Teams = 2, Seats = 10, Limit = 200, Seconds = 480, Arenas = new[] { "locks" } },
            new ModeDef { Id = "gun", Name = "Gun Game", Text = "Every opponent you beat brings the next weapon. The last one is the blade", Teams = 0, Seats = 8, Limit = 10, Seconds = 480, Arenas = new[] { "switchyard" } },
            new ModeDef { Id = "waves", Name = "Breakwater", Text = "Together against six waves from the other reality", Teams = 1, Seats = 4, Limit = 6, Seconds = 900, Arenas = new[] { "breakwater" } },
        };

        public static int IndexOf(string id)
        {
            for (int i = 0; i < All.Length; i++) if (All[i].Id == id) return i;
            return -1;
        }
    }

    /// <summary>State of the match that everybody sees. Part of every snapshot, written only when it changed.</summary>
    public struct Board
    {
        public Phase Phase;
        public byte Wave, Foes;
        public int EndTick;
        public ushort ScoreA, ScoreB;
        /// <summary>Per zone two bits of owner (0 nobody, 1 team A, 2 team B) and six bits of progress of the attacker.</summary>
        public byte Zone0, Zone1, Zone2;

        public byte ZoneAt(int i) => i == 0 ? Zone0 : i == 1 ? Zone1 : Zone2;
        public int Owner(int i) => (ZoneAt(i) & 3)-1;
        public float Progress(int i) => (ZoneAt(i) >> 2)/63f;

        public void SetZone(int i, int owner, float progress)
        {
            byte b = (byte)(owner+1 | (int)(Math.Min(1, Math.Max(0, progress))*63) << 2);
            if (i == 0) Zone0 = b;
            else if (i == 1) Zone1 = b;
            else Zone2 = b;
        }

        public bool Same(in Board o) => Phase == o.Phase && Wave == o.Wave && Foes == o.Foes && EndTick == o.EndTick && ScoreA == o.ScoreA && ScoreB == o.ScoreB && Zone0 == o.Zone0 && Zone1 == o.Zone1 && Zone2 == o.Zone2;

        public void Write(BitWriter w)
        {
            w.UInt((uint)Phase, 3);
            w.Byte(Wave);
            w.Byte(Foes);
            w.Int(EndTick);
            w.UShort(ScoreA);
            w.UShort(ScoreB);
            w.Byte(Zone0);
            w.Byte(Zone1);
            w.Byte(Zone2);
        }

        public static Board Read(BitReader r)
        {
            return new Board
            {
                Phase = (Phase)r.UInt(3), Wave = (byte)r.Byte(), Foes = (byte)r.Byte(), EndTick = r.Int(), ScoreA = (ushort)r.UShort(), ScoreB = (ushort)r.UShort(),
                Zone0 = (byte)r.Byte(), Zone1 = (byte)r.Byte(), Zone2 = (byte)r.Byte(),
            };
        }
    }
}
