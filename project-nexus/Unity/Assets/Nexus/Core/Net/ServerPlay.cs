using System;
using System.Linq;

namespace Nexus.Net
{
    /// <summary>Queue, rooms and input.</summary>
    public sealed partial class Server
    {
        internal string MatchId(string code, int game) => $"{boot}-{code}-{game}";

        void Input(Session s, BitReader r)
        {
            int epoch = r.Byte(), ack = r.Int(), n = (int)r.UInt(4);
            if (n == 0 || n > 12 || s.Room == null) return;
            var list = commands;
            for (int i = 0; i < n; i++) list[i] = Wiring.ReadCmd(r, i > 0 ? list[i-1] : default, i == 0);
            if (r.Bad) return;
            // Oldest first. Those that arrived before are skipped by their number.
            for (int i = n-1; i >= 0; i--) s.Room.Input(s, epoch, ack, list[i]);
            if (s.Actor != null && s.Actor.Hurried > 120 && !s.Flagged)
            {
                s.Flagged = true;
                Bank.Anomaly("speed", s.Account.Id, $"{s.Actor.Hurried} inputs faster than time");
            }
        }

        readonly Cmd[] commands = new Cmd[16];

        // ---- queue
        bool Allowed(Session s)
        {
            if (s.Asks.Take(Now)) return true;
            Note(s, "Too fast. Wait a moment");
            return false;
        }

        void Enqueue(Session s, BitReader r)
        {
            int mode = r.Byte(), rules = r.Byte();
            if (r.Bad || mode != 255 && mode >= ModeDef.All.Length || rules >= Tables.Rules.Length || !Allowed(s)) return;
            if (s.Party != null && s.Party.Leader != s)
            {
                Note(s, "Only the party leader can start the search");
                return;
            }
            foreach (var p in Group(s))
            {
                LeaveRoom(p);
                p.QueueMode = mode == 255 ? random.Next(ModeDef.All.Length) : mode;
                p.QueueRules = rules;
                p.QueuedAt = Now;
                var m = Msg(Down.Queued);
                m.Bool(true);
                Send(p, m);
            }
            Matchmake(Now);
        }

        readonly Random random = new Random();

        static Session[] Group(Session s) => s.Party == null ? new[] { s } : s.Party.Members.ToArray();

        void Dequeue(Session s)
        {
            if (s.QueueMode < 0) return;
            s.QueueMode = -1;
            var m = Msg(Down.Queued);
            m.Bool(false);
            Send(s, m);
        }

        /// <summary>
        /// Puts everybody who searches into the fullest public room of that kind with enough free seats, or opens one. With so few
        /// people a rating would only make them wait, see Docs/Online.md.
        /// </summary>
        void Matchmake(double now)
        {
            foreach (var s in Sessions.Values.Where(s => s.QueueMode >= 0 && s.Online && (s.Party == null || s.Party.Leader == s)).OrderBy(s => s.QueuedAt).ToList())
            {
                var g = Group(s).Where(p => p.Online).ToArray();
                var room = Rooms.Where(x => !x.Private && x.ModeIndex == s.QueueMode && x.RulesIndex == s.QueueRules && x.Open && x.Members.Count+g.Length <= x.Seats).OrderByDescending(x => x.Members.Count).FirstOrDefault();
                if (room == null)
                {
                    room = new Room(this, Fresh(), false, s.QueueMode, s.QueueRules, -1);
                    Rooms.Add(room);
                }
                foreach (var p in g)
                {
                    Dequeue(p);
                    room.Enter(p);
                }
            }
        }

        string Fresh()
        {
            string c;
            do c = Crypt.Code(5);
            while (Rooms.Any(r => r.Code == c) || parties.ContainsKey(c));
            return c;
        }

        // ---- rooms by code
        void Create(Session s, BitReader r)
        {
            int mode = r.Byte(), rules = r.Byte(), arena = r.Byte();
            bool bots = r.Bool();
            if (r.Bad || mode >= ModeDef.All.Length || rules >= Tables.Rules.Length || !Allowed(s)) return;
            if (s.Room != null && s.Room.Private && s.Room.Host == s && !s.Room.Playing)
            {
                // The host changes the settings of the open lobby.
                s.Room.SetMode(mode, arena);
                s.Room.RulesIndex = rules;
                s.Room.Bots = bots;
                s.Room.Tell();
                return;
            }
            Dequeue(s);
            LeaveRoom(s);
            var room = new Room(this, Fresh(), true, mode, rules, arena) { Bots = bots };
            Rooms.Add(room);
            room.Enter(s);
        }

        void Join(Session s, BitReader r)
        {
            string code = r.Text().Trim().ToUpperInvariant();
            if (!Allowed(s)) return;
            var room = Rooms.FirstOrDefault(x => x.Code == code);
            if (room == null) Note(s, "There is no room with this code");
            else if (s.Room == room) return;
            else if (!room.Open) Note(s, "The room is full");
            else
            {
                Dequeue(s);
                LeaveRoom(s);
                room.Enter(s);
            }
        }

        void Begin(Session s)
        {
            if (s.Room == null || !s.Room.Private || s.Room.Playing) return;
            if (s.Room.Host != s) Note(s, "Only the host can start");
            else if (!s.Room.Bots && s.Room.Mode.Teams != 1 && s.Room.Members.Count < 2) Note(s, "Two people are needed without bots");
            else s.Room.Start();
        }

        internal void LeaveRoom(Session s)
        {
            var room = s.Room;
            if (room == null) return;
            room.Exit(s);
            Send(s, Msg(Down.NoRoom));
            if (room.Members.Count == 0) Rooms.Remove(room);
        }

        void SetLook(Session s, BitReader r)
        {
            string paint = r.Text(), armor = r.Text();
            if (r.Bad || Catalog.Get(paint)?.Slot != Slot.Paint || Catalog.Get(armor)?.Slot != Slot.Armor) return;
            if (Bank.Balance(s.Account.Id, paint) < 1 || Bank.Balance(s.Account.Id, armor) < 1)
            {
                Note(s, "You do not own this online yet");
                return;
            }
            s.Account.Paint = paint;
            s.Account.Armor = armor;
            Bank.Save(s.Account);
            Profile(s);
        }

        void Rename(Session s, BitReader r)
        {
            string n = Bank.CleanName(r.Text());
            if (r.Bad || !Allowed(s)) return;
            s.Account.Name = n;
            Bank.Save(s.Account);
            Profile(s);
        }

        /// <summary>Deletes the account of the person who asks.</summary>
        void Forget(Session s)
        {
            Bank.Forget(s.Account);
            s.Link.Close("account deleted");
        }
    }
}
