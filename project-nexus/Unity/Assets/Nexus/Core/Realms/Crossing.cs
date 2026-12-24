using System;
using System.Collections.Generic;
using System.Globalization;
using System.Security.Cryptography;
using System.Text;
using Nexus.Net;

namespace Nexus
{
    /// <summary>What a being takes along through every passage. The realm never owns any of it.</summary>
    public sealed class Traveller
    {
        public string Id = "", Realm = "meridian";
        public V3 At;
        public float Yaw;
        /// <summary>Body height in metres.</summary>
        public float Height = 1.8f;
        /// <summary>Its own clock in seconds. Effects and rests run by it, so a realm where time is slow or fast changes neither.</summary>
        public double Age;
        public double LastHit = -1000;
        /// <summary>Does the profile have this flag?</summary>
        public Func<string, bool> Has;
        /// <summary>Short text of everything that must be the same on the other side: level, gear, open tasks, health, rests.</summary>
        public Func<string> State;
        internal long Crossing;
    }

    public enum CrossNo : byte { None, Unknown, Elsewhere, Far, Shut, Fighting, TooTall, Full, Busy, Late, Used, Forged, Changed }

    /// <summary>Leave to appear in a realm, once and soon. Signed, so that the server of the other realm need not ask the first one.</summary>
    public sealed class Ticket
    {
        public string Who, Passage, Room, Digest, Sign;
        public long Number, Until;
        internal string Body => Number.ToString(CultureInfo.InvariantCulture)+"|"+Until.ToString(CultureInfo.InvariantCulture)+"|"+Who+"|"+Passage+"|"+Room+"|"+Digest;
    }

    /// <summary>
    /// The server's side of all passages. A crossing has two halves: Leave checks everything while the being still stands where it was, Arrive makes
    /// the change in one step. Whatever goes wrong between them, the being is still in the first realm with all it has.
    /// </summary>
    public sealed class Gatehouse
    {
        readonly byte[] key;
        readonly Dictionary<string, HashSet<string>> rooms = new Dictionary<string, HashSet<string>>();
        readonly Dictionary<string, HashSet<string>> booked = new Dictionary<string, HashSet<string>>();
        readonly Dictionary<long, long> used = new Dictionary<long, long>();
        long number;
        /// <summary>Beings per room of a realm that is shared by all.</summary>
        public int Capacity = 40;
        /// <summary>Seconds a ticket is good for.</summary>
        public int Patience = 60;

        public Gatehouse(byte[] key, long firstNumber = 1) { this.key = key; number = firstNumber; }

        /// <summary>Which copy of the realm: everybody's, the group's or the being's own.</summary>
        public static string RoomOf(Realm r, string who, string group) => r.Share == Share.Everyone ? r.Id : r.Share == Share.Group ? r.Id+"/"+(string.IsNullOrEmpty(group) ? who : group) : r.Id+"/"+who;
        public int Count(string room) => rooms.TryGetValue(room, out var s) ? s.Count : 0;
        public void Enter(Traveller t, string group = null) { string r = RoomOf(RealmBook.Get(t.Realm), t.Id, group); if (!rooms.TryGetValue(r, out var s)) rooms[r] = s = new HashSet<string>(); s.Add(t.Id); }

        public CrossNo Leave(Traveller t, string passage, long now, out Ticket ticket, string group = null)
        {
            ticket = null; var p = RealmBook.Way(passage);
            if (p == null) return CrossNo.Unknown;
            if (p.From != t.Realm) return CrossNo.Elsewhere;
            float reach = p.Reach+1; if (!((t.At-p.At).Sqr <= reach*reach)) return CrossNo.Far;            // one metre for the way since the last message
            if (p.Needs != null && !(t.Has?.Invoke(p.Needs) ?? false)) return CrossNo.Shut;
            if (t.Age-t.LastHit < p.Calm) return CrossNo.Fighting;
            var to = RealmBook.Get(p.To); if (to.Tallest > 0 && t.Height*to.Laws.Scale > to.Tallest) return CrossNo.TooTall;
            if (t.Crossing != 0 && now <= t.Crossing) return CrossNo.Busy;
            string room = RoomOf(to, t.Id, group); int there = Count(room)+(booked.TryGetValue(room, out var b) ? b.Count : 0);
            if (there >= Capacity) return CrossNo.Full;
            if (b == null) booked[room] = b = new HashSet<string>(); b.Add(t.Id);
            t.Crossing = now+Patience;
            ticket = new Ticket { Number = number++, Until = now+Patience, Who = t.Id, Passage = passage, Room = room, Digest = Digest(t) };
            ticket.Sign = Sign(ticket.Body);
            return CrossNo.None;
        }

        public CrossNo Arrive(Traveller t, Ticket k, long now)
        {
            if (k == null || k.Sign == null || !Same(k.Sign, Sign(k.Body))) return CrossNo.Forged;
            if (k.Who != t.Id) return CrossNo.Forged;
            if (used.ContainsKey(k.Number)) return CrossNo.Used;
            if (now > k.Until) { Cancel(t, k); return CrossNo.Late; }
            var p = RealmBook.Way(k.Passage); if (p == null || p.From != t.Realm) { Cancel(t, k); return CrossNo.Elsewhere; }
            if (Digest(t) != k.Digest) { Cancel(t, k); return CrossNo.Changed; }
            used[k.Number] = k.Until; if (used.Count > 4096) foreach (var u in new List<KeyValuePair<long, long>>(used)) if (u.Value < now) used.Remove(u.Key);
            foreach (var r in rooms.Values) r.Remove(t.Id);
            Cancel(t, k); if (!rooms.TryGetValue(k.Room, out var s)) rooms[k.Room] = s = new HashSet<string>(); s.Add(t.Id);
            t.Realm = p.To; t.At = p.Exit; t.Yaw = p.ExitYaw;
            return CrossNo.None;
        }
        /// <summary>The other side did not get ready or the being thought better of it. It simply stays.</summary>
        public void Cancel(Traveller t, Ticket k) { t.Crossing = 0; if (k != null && booked.TryGetValue(k.Room, out var b)) b.Remove(t.Id); }

        static string Digest(Traveller t) { using (var h = SHA256.Create()) return Hex(h.ComputeHash(Encoding.UTF8.GetBytes(t.State?.Invoke() ?? "")), 8); }
        string Sign(string s) { using (var h = new HMACSHA256(key)) return Hex(h.ComputeHash(Encoding.UTF8.GetBytes(s)), 16); }
        static string Hex(byte[] b, int n) { var s = new StringBuilder(n*2); for (int i = 0; i < n; i++) s.Append(b[i].ToString("x2")); return s.ToString(); }
        static bool Same(string a, string b) { if (a.Length != b.Length) return false; int d = 0; for (int i = 0; i < a.Length; i++) d |= a[i]^b[i]; return d == 0; }
    }

    /// <summary>Where a being is and what it left behind. Plain fields for the JSON of Unity. Carries the moment of the profile it belongs to.</summary>
    [Serializable] public class RealmSave
    {
        public string realm = "";
        public float x, y, z, yaw, health, shield, energy, ult, formTime;
        public string form = "", bag = "";
        public List<string> things = new List<string>();
        /// <summary>Abilities that still rest, "id:seconds".</summary>
        public List<string> rests = new List<string>();
        public List<RealmVisit> visits = new List<RealmVisit>();
        public bool Any => !string.IsNullOrEmpty(realm);
        public RealmVisit Visit(string id) { var v = visits.Find(q => q.realm == id); if (v == null) visits.Add(v = new RealmVisit { realm = id }); return v; }
        /// <summary>Repairs what a damaged or older file may contain.</summary>
        public RealmSave Tidy()
        {
            things = things ?? new List<string>(); rests = rests ?? new List<string>(); visits = visits ?? new List<RealmVisit>(); visits.RemoveAll(v => v == null || !RealmBook.Has(v.realm)); foreach (var v in visits) { v.exports = v.exports ?? new Exports(); v.things = v.things ?? new List<string>(); v.things.RemoveAll(t => Made.Load(t) == null); } things.RemoveAll(t => Made.Load(t) == null);
            float s = x+y+z+yaw+health+shield+energy+ult+formTime; if (!string.IsNullOrEmpty(realm) && !RealmBook.Has(realm) || float.IsNaN(s) || float.IsInfinity(s)) { realm = ""; x = y = z = yaw = health = shield = energy = ult = formTime = 0; }
            return this;
        }
    }
    [Serializable] public class RealmVisit { public string realm = "", matter = ""; public double seconds; public Exports exports = new Exports(); public List<string> things = new List<string>(); }
}
