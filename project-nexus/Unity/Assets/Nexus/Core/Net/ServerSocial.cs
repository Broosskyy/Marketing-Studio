using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;

namespace Nexus.Net
{
    /// <summary>Parties, friends, chat, mute and reports.</summary>
    public sealed partial class Server
    {
        // ---- party
        void PartyNew(Session s)
        {
            if (s.Party != null || !Allowed(s)) return;
            var p = new Party { Code = Fresh() };
            p.Members.Add(s);
            parties[p.Code] = p;
            s.Party = p;
            Tell(p);
        }

        void PartyJoin(Session s, string code)
        {
            code = code.Trim().ToUpperInvariant();
            if (!Allowed(s)) return;
            if (!parties.TryGetValue(code, out var p))
            {
                Note(s, "There is no party with this code");
                return;
            }
            if (s.Party == p) return;
            if (p.Members.Count >= 4)
            {
                Note(s, "The party is full");
                return;
            }
            PartyLeave(s);
            p.Members.Add(s);
            s.Party = p;
            Tell(p);
        }

        void PartyLeave(Session s)
        {
            var p = s.Party;
            if (p == null) return;
            p.Members.Remove(s);
            s.Party = null;
            var m = Msg(Down.Party);
            m.Text("");
            m.Byte(0);
            Send(s, m);
            if (p.Members.Count == 0) parties.Remove(p.Code);
            else Tell(p);
        }

        void Tell(Party p)
        {
            foreach (var s in p.Members)
            {
                var m = Msg(Down.Party);
                m.Text(p.Code);
                m.Byte(p.Members.Count);
                foreach (var x in p.Members)
                {
                    m.Text(x.Account.Id);
                    m.Text(x.Account.Name);
                    m.Bool(x == p.Leader);
                }
                Send(s, m);
            }
        }

        // ---- chat
        static string Tidy(string t)
        {
            var b = new StringBuilder();
            foreach (char c in t) if (!char.IsControl(c) && b.Length < 160) b.Append(c);
            return b.ToString().Trim();
        }

        void Chat(Session s, BitReader r)
        {
            var channel = (Channel)r.Byte();
            string to = r.Text(), text = Tidy(r.Text());
            if (r.Bad || text.Length == 0) return;
            if (!s.Chat.Take(Now))
            {
                Note(s, "Too many messages. Wait a moment");
                return;
            }
            if (s.Account.MutedUntil > Bank.Now)
            {
                Note(s, "You cannot write at the moment");
                return;
            }
            s.Said.Enqueue($"{Bank.Now} {channel} {text}");
            while (s.Said.Count > 20) s.Said.Dequeue();
            IEnumerable<Session> all;
            if (channel == Channel.Room) all = s.Room?.Members;
            else if (channel == Channel.Party) all = s.Party?.Members;
            else all = Sessions.TryGetValue(to, out var one) ? new[] { one, s } : null;
            if (all == null)
            {
                Note(s, "Nobody is there to read this");
                return;
            }
            foreach (var x in all)
            {
                if (x.Account.Blocked.Contains(s.Account.Id)) continue;
                var m = Msg(Down.Chat);
                m.Byte((int)channel);
                m.Text(s.Account.Id);
                m.Text(s.Account.Name);
                m.Text(text);
                Send(x, m);
            }
        }

        void Mute(Session s, BitReader r)
        {
            string id = r.Text();
            bool on = r.Bool();
            if (r.Bad || Bank.Find(id) == null || id == s.Account.Id) return;
            if (on && s.Account.Blocked.Count < 200) s.Account.Blocked.Add(id);
            else s.Account.Blocked.Remove(id);
            Bank.Save(s.Account);
            Note(s, on ? "Muted" : "No longer muted");
        }

        void Report(Session s, BitReader r)
        {
            string id = r.Text(), reason = Tidy(r.Text());
            var who = Bank.Find(id);
            if (r.Bad || who == null || !Allowed(s)) return;
            string said = Sessions.TryGetValue(id, out var x) ? string.Join(" / ", x.Said) : "";
            Bank.Write("reports.log", string.Join("\t", Bank.Now, s.Account.Id, id, who.Name.Replace('\t', ' '), reason, x?.Room?.Code ?? "", said));
            Note(s, "Thank you. The report was recorded");
        }

        // ---- friends
        void Friend(Session s, BitReader r)
        {
            var op = (FriendOp)r.Byte();
            string id = r.Text().Trim().ToUpperInvariant();
            if (r.Bad || !Allowed(s)) return;
            var me = s.Account;
            if (op == FriendOp.List)
            {
                Friends(s);
                return;
            }
            var who = Bank.Find(id);
            if (who == null || who == me)
            {
                Note(s, "Nobody has this friend code");
                return;
            }
            if (op == FriendOp.Invite)
            {
                Invite(s, who);
                return;
            }
            if (op == FriendOp.Remove)
            {
                me.Friends.Remove(id);
                me.Asked.Remove(id);
                who.Friends.Remove(me.Id);
            }
            else if (op == FriendOp.Accept || me.Asked.Contains(id))
            {
                if (!me.Asked.Remove(id)) return;
                me.Friends.Add(id);
                who.Friends.Add(me.Id);
            }
            else if (!who.Blocked.Contains(me.Id) && !who.Friends.Contains(me.Id) && who.Asked.Count < 100) who.Asked.Add(me.Id);
            Bank.Save(me);
            Bank.Save(who);
            Friends(s);
            if (Sessions.TryGetValue(who.Id, out var o)) Friends(o);
        }

        void Invite(Session s, Account who)
        {
            if (!s.Account.Friends.Contains(who.Id) || !Sessions.TryGetValue(who.Id, out var o))
            {
                Note(s, "This friend is not online");
                return;
            }
            if (s.Party == null) PartyNew(s);
            if (s.Party == null) return;
            Note(o, "{0} invites you to a party. Code: {1}", s.Account.Name+"|"+s.Party.Code);
            Note(s, "Invitation sent");
        }

        void Friends(Session s)
        {
            var m = Msg(Down.Friends);
            foreach (var id in s.Account.Friends.Concat(s.Account.Asked).Take(200))
            {
                var a = Bank.Find(id);
                if (a == null) continue;
                m.Bool(true);
                m.Text(id);
                m.Text(a.Name);
                m.Bool(s.Account.Asked.Contains(id));
                m.Bool(Sessions.TryGetValue(id, out var o) && o.Online);
            }
            m.Bool(false);
            Send(s, m);
        }
    }
}
