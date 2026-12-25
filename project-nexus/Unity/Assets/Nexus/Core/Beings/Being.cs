using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Text;

namespace Nexus
{
    /// <summary>A piece of gear on a being: what, where, how.</summary>
    public struct Worn
    {
        public string Item, Socket;
        public Carry Way;
    }

    /// <summary>
    /// Whoever acts: player, enemy, companion, somebody at the other end of the line. Every part stands for itself and can change without the others:
    /// where it comes from, what it is, which body it has, what it has learned, wears, can do, can become, lives on, looks like and has reached.
    /// The rules never ask for a species, they ask the body for a socket, the being for a Can flag, or either for a measure.
    /// </summary>
    public sealed class Being
    {
        public string Id = "", Name = "";
        public string Origin = "meridian", Kind = "human", Body = "juno";
        /// <summary>Factor on the usual size of the body.</summary>
        public float Size = 1;
        /// <summary>What it has specialised in, several at once. The first is what it calls itself, the names of SkillPath are paths as well.</summary>
        public readonly List<string> Paths = new List<string>();
        public readonly List<Worn> Gear = new List<Worn>();
        /// <summary>Known abilities. The first ones are in the slots.</summary>
        public readonly List<string> Abilities = new List<string>();
        /// <summary>Forms it can take, ids of Forms.</summary>
        public readonly List<string> Forms = new List<string>();
        /// <summary>What it lives on: name and highest value.</summary>
        public readonly SortedDictionary<string, float> Pools = new SortedDictionary<string, float>(StringComparer.Ordinal);
        /// <summary>Colours, finishes, faces: never read by a rule.</summary>
        public readonly SortedDictionary<string, string> Looks = new SortedDictionary<string, string>(StringComparer.Ordinal);
        public int Level = 1, Xp;
        /// <summary>Lines of a later version that this one does not understand. They are written back unchanged.</summary>
        public readonly List<string> Unknown = new List<string>();

        public BeingKind Is => BeingKinds.Get(Kind);
        public BodyPlan Plan => Bodies.Grown(Body, Size);
        public float Height => Plan.Height;
        /// <summary>What it can do: from birth, and what the form adds or takes.</summary>
        public Can Able(FormDef form = null) => form == null || form.Kind == FormKind.Self ? Is.Can : form.Can;
        public string Pool => Is.Pools.Length > 0 ? Is.Pools[0] : "energy";

        /// <summary>A being of a kind with everything that belongs to it.</summary>
        public static Being Of(string kind, string name = null, string body = null, float size = 1)
        {
            var k = BeingKinds.Get(kind);
            var b = new Being { Kind = k.Id, Body = body ?? k.Body, Name = name ?? k.Name, Size = size };
            foreach (var p in k.Pools) b.Pools[p] = 100;
            b.Abilities.AddRange(k.Born);
            return b;
        }

        /// <summary>
        /// The hero of every save there is. Nothing is stored twice: until another being can be played, the profile stays the only truth and this is a view of it.
        /// </summary>
        public static Being From(Profile p)
        {
            string armour = p.Worn(Slot.Armor);
            var b = new Being { Id = "hero", Name = "Juno Varr", Body = "juno", Level = p.Level, Xp = p.Data.xp };
            foreach (SkillPath path in Enum.GetValues(typeof(SkillPath)))
                if (Skills.Of(path).Any(s => p.Has(s.Id))) b.Paths.Add(path.ToString().ToLowerInvariant());
            for (int i = 0; i < PowerBook.Slots; i++) b.Abilities.Add(PowerBook.Slot(p, i));
            foreach (var d in PowerBook.All) if (!b.Abilities.Contains(d.Id) && PowerBook.Known(p, d.Id)) b.Abilities.Add(d.Id);
            foreach (var f in Nexus.Forms.All) if (f.Ready && (!Roster.Has(f.Id) || Roster.Owned(p, f.Id))) b.Forms.Add(f.Id);
            foreach (var s in new[] { Slot.Paint, Slot.Shiny, Slot.Aura, Slot.Trail, Slot.Impact }) { string id = p.Worn(s); if (id != null) b.Looks[s.ToString().ToLowerInvariant()] = id; }
            b.Pools["energy"] = 100;
            if (armour != null) b.Wear(armour, "chest");
            // The first gun is in the hand, everything else rests on the body until it is drawn.
            foreach (var s in new[] { "weapon1", "weapon2", "weapon3", "melee" }) { string id = p.Get(s); if (id != null) b.Wear(id, null, s != "weapon1"); }
            string core = p.Worn(Slot.Core);
            if (core != null) b.Wear(core);
            return b;
        }

        /// <summary>Puts something on where it fits best, or at a wish. The answer says where it went, or why not.</summary>
        public Fit Wear(string item, string wish = null, bool rest = false)
        {
            var f = Fitting.Try(this, Gears.Of(item), wish, rest);
            if (f.Ok) Gear.Add(new Worn { Item = item, Socket = f.Socket, Way = f.Way });
            return f;
        }
        public bool Take(string item) => Gear.RemoveAll(w => w.Item == item) > 0;

        /// <summary>
        /// Another body, for example by a form: everything worn looks for its place again. Whatever finds none is absorbed, nothing is ever lost.
        /// </summary>
        public void Reshape(string body, float size = 1)
        {
            var had = Gear.ToArray();
            Body = body; Size = size;
            Gear.Clear();
            foreach (var w in had)
            {
                // The old place is tried first, so that taking a form and leaving it ends where it began.
                var f = Fitting.Try(this, Gears.Of(w.Item), w.Socket);
                Gear.Add(new Worn { Item = w.Item, Socket = f.Ok ? f.Socket : "core", Way = f.Ok ? f.Way : Carry.Absorb });
            }
        }

        // ---- text for saves: one line per part, unknown lines survive
        const string Version = "being 1";
        public string Pack()
        {
            var s = new StringBuilder(Version);
            void L(string key, string value) { if (!string.IsNullOrEmpty(value)) s.Append('\n').Append(key).Append(' ').Append(value); }
            L("id", Id); L("name", Clean(Name)); L("origin", Origin); L("kind", Kind); L("body", Body);
            if (Size != 1) L("size", Size.ToString("R", CultureInfo.InvariantCulture));
            L("level", Level.ToString(CultureInfo.InvariantCulture)); if (Xp != 0) L("xp", Xp.ToString(CultureInfo.InvariantCulture));
            foreach (var p in Paths) L("path", p);
            foreach (var w in Gear) L("gear", w.Item+" "+w.Socket+" "+(int)w.Way);
            foreach (var a in Abilities) L("ability", a);
            foreach (var f in Forms) L("form", f);
            foreach (var p in Pools) L("pool", p.Key+" "+p.Value.ToString("R", CultureInfo.InvariantCulture));
            foreach (var l in Looks) L("look", l.Key+" "+Clean(l.Value));
            foreach (var u in Unknown) s.Append('\n').Append(u);
            return s.ToString();
        }
        static string Clean(string s) => s?.Replace('\n', ' ').Replace('\r', ' ');

        /// <summary>Reads what Pack wrote. Empty text is no being yet, then the caller takes From. Damaged lines are left out, nothing throws.</summary>
        public static Being Unpack(string text)
        {
            if (string.IsNullOrEmpty(text) || !text.StartsWith("being ", StringComparison.Ordinal)) return null;
            var b = new Being();
            foreach (var raw in text.Split('\n').Skip(1))
            {
                string line = raw.TrimEnd('\r');
                int k = line.IndexOf(' ');
                if (k < 1) continue;
                string key = line.Substring(0, k), v = line.Substring(k+1);
                var w = v.Split(' ');
                bool N(string t, out float n) => float.TryParse(t, NumberStyles.Float, CultureInfo.InvariantCulture, out n) && !float.IsNaN(n) && !float.IsInfinity(n);
                switch (key)
                {
                    case "id": b.Id = v; break;
                    case "name": b.Name = v; break;
                    case "origin": b.Origin = v; break;
                    case "kind": b.Kind = v; break;
                    case "body": b.Body = v; break;
                    case "size": if (N(v, out float size) && size > 0) b.Size = size; break;
                    case "level": if (int.TryParse(v, out int level)) b.Level = Math.Max(1, level); break;
                    case "xp": if (int.TryParse(v, out int xp)) b.Xp = Math.Max(0, xp); break;
                    case "path": b.Paths.Add(v); break;
                    case "gear": if (w.Length == 3 && int.TryParse(w[2], out int way) && way >= 0 && way <= (int)Carry.Absorb) b.Gear.Add(new Worn { Item = w[0], Socket = w[1], Way = (Carry)way }); break;
                    case "ability": b.Abilities.Add(v); break;
                    case "form": b.Forms.Add(v); break;
                    case "pool": if (w.Length == 2 && N(w[1], out float pool)) b.Pools[w[0]] = pool; break;
                    case "look": b.Looks[w[0]] = v.Substring(Math.Min(v.Length, w[0].Length+1)); break;
                    default: b.Unknown.Add(line); break;
                }
            }
            return b;
        }

        // ---- what others need to know once, when somebody joins or changes: not part of the snapshots
        /// <summary>Kind, body, size and form. Two bytes of body index leave room for every body there will be, the size goes in steps of a hundredth.</summary>
        public void Write(Nexus.Net.BitWriter w, byte form)
        {
            w.Byte(Is.Net);
            w.UShort(BodyIndex(Body));
            w.UInt((uint)Math.Min(8191, Math.Max(1, (int)MathF.Round(Size*100))), 13);
            w.Byte(form);
            w.UInt((uint)Math.Min(15, Gear.Count), 4);
            foreach (var g in Gear.Take(15)) { w.UShort(Gears.Index(g.Item)); w.UInt((uint)g.Way, 3); w.UInt((uint)Math.Max(0, Array.FindIndex(Sockets.Of(Plan), s => s.Id == g.Socket)), 4); }
        }
        public static Being Read(Nexus.Net.BitReader r, out byte form)
        {
            var b = new Being { Kind = BeingKinds.Get((byte)r.Byte()).Id, Body = BodyAt((int)r.UShort()) };
            b.Size = r.UInt(13)*.01f;
            form = (byte)r.Byte();
            int n = (int)r.UInt(4);
            for (int i = 0; i < n; i++)
            {
                string item = Gears.At((int)r.UShort()); var way = (Carry)Math.Min((uint)Carry.Absorb, r.UInt(3)); int at = (int)r.UInt(4);
                var s = Sockets.Of(b.Plan);
                if (item != null) b.Gear.Add(new Worn { Item = item, Way = way, Socket = s[Math.Min(at, s.Length-1)].Id });
            }
            return b;
        }
        static readonly List<string> order = Bodies.All.Select(x => x.Id).ToList();
        static ushort BodyIndex(string id) => (ushort)Math.Max(0, order.IndexOf(id));
        static string BodyAt(int i) => i >= 0 && i < order.Count ? order[i] : "juno";
    }
}
