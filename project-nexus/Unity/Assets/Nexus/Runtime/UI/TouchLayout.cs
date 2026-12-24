using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;
using UnityEngine;

namespace Nexus
{
    /// <summary>What the hero is doing, as far as the buttons are concerned.</summary>
    public enum Stand { Foot, Fly, Car, Tank, Mech, Board, Blocks, Arcade, Online }

    /// <summary>One button: where its middle is and how large it is. All numbers in dp, X from the side of the hand, Y from the lower edge (Top: from the upper edge).</summary>
    public sealed class TouchSpot
    {
        public readonly string Id, Icon;
        public readonly float X, Y, Size;
        /// <summary>Belongs to the hand that steers. The other hand has the action buttons.</summary>
        public readonly bool Stick;
        public readonly bool Top;
        public TouchSpot(string id, string icon, float x, float y, float size, bool stick = false, bool top = false) { Id = id; Icon = icon; X = x; Y = y; Size = size; Stick = stick; Top = top; }
    }

    /// <summary>
    /// Places of all touch buttons and the player's changes to them. Used by the pad, by the editor and by the test that looks for overlaps.
    /// The main buttons lie on an arc around the thumb of the right hand: attack in the middle, movement beside it, rare things further out.
    /// </summary>
    public static class TouchLayout
    {
        /// <summary>The player's choices.</summary>
        public static float Size = 1, Opacity = .85f, AimLook = .6f;
        /// <summary>The same number as in the settings of all devices.</summary>
        public static float Look { get => Settings.TouchSpeed; set => Settings.TouchSpeed = value; }
        /// <summary>LeftHanded: stick on the right. Spread: four power buttons instead of one that opens. Pedals: car with gas and brake buttons, off means the stick does both. HoldAim: aim only while the finger stays on the button.</summary>
        public static bool LeftHanded, Spread, Pedals = true, HoldAim, DoubleTapLock = true, Fixed;

        /// <summary>Middle of the resting stick and its radius.</summary>
        public static readonly TouchSpot Stick = new TouchSpot("stick", null, 122, 106, 116, true);

        static readonly TouchSpot Pause = new TouchSpot("pause", "pause", 30, 30, 48, false, true), Map = new TouchSpot("map", "map", 88, 30, 48, false, true), Inventory = new TouchSpot("inventory", "bag", 146, 30, 48, false, true);
        static readonly TouchSpot Act = new TouchSpot("use", "hand", 378, 163, 56);
        /// <summary>The four powers side by side, for players who want them without opening.</summary>
        static readonly TouchSpot One = new TouchSpot("skill1", "missile", 120, 184, 60), Two = new TouchSpot("skill2", "beam", 314, 40, 54), Three = new TouchSpot("skill3", "shield", 314, 100, 54), Four = new TouchSpot("skill4", "well", 314, 226, 54), OneUp = new TouchSpot("skill1", "missile", 136, 174, 60), TwoUp = new TouchSpot("skill2", "beam", 328, 40, 54);
        static readonly Dictionary<Stand, TouchSpot[]> sets = new Dictionary<Stand, TouchSpot[]>
        {
            [Stand.Foot] = new[]
            {
                new TouchSpot("fire", "gun", 98, 80, 88), new TouchSpot("jump", "jump", 38, 152, 60), new TouchSpot("dash", "dash", 184, 46, 60), new TouchSpot("melee", "sword", 174, 118, 60), new TouchSpot("aim", "eye", 34, 220, 56),
                new TouchSpot("power", "rift", 120, 184, 64), new TouchSpot("ultimate", "ult", 102, 256, 60), new TouchSpot("down", "down", 250, 42, 52), new TouchSpot("block", "shield", 240, 130, 52), new TouchSpot("grapple", "arrow", 190, 188, 52),
                new TouchSpot("reload", "reload", 168, 252, 50), new TouchSpot("swap", "swap", 250, 252, 52), new TouchSpot("fly", "wing", 250, 192, 50), One, Two, Three, Four, Act,
                new TouchSpot("forms", "suit", 36, 206, 54, true), new TouchSpot("kit", "heal", 100, 222, 52, true), Pause, Map, Inventory,
            },
            [Stand.Fly] = new[]
            {
                new TouchSpot("fire", "gun", 112, 84, 84), new TouchSpot("jump", "jump", 36, 186, 56), new TouchSpot("down", "down", 34, 118, 56), new TouchSpot("boost", "boost", 198, 48, 60), new TouchSpot("melee", "sword", 190, 120, 56),
                new TouchSpot("power", "rift", 136, 174, 64), new TouchSpot("aim", "eye", 34, 254, 52), new TouchSpot("ultimate", "ult", 106, 248, 60), new TouchSpot("dash", "dash", 264, 46, 52), new TouchSpot("fly", "wing", 208, 188, 52), new TouchSpot("grapple", "arrow", 254, 130, 52),
                new TouchSpot("reload", "reload", 172, 250, 50), new TouchSpot("swap", "swap", 256, 252, 52), OneUp, TwoUp, Three, Four, Act,
                new TouchSpot("forms", "suit", 36, 206, 54, true), new TouchSpot("kit", "heal", 100, 222, 52, true), Pause, Map, Inventory,
            },
            [Stand.Car] = new[]
            {
                new TouchSpot("gas", "jump", 72, 92, 92), new TouchSpot("back", "down", 168, 64, 66), new TouchSpot("brake", "lock", 160, 144, 60), new TouchSpot("boost", "boost", 62, 186, 66), new TouchSpot("horn", "impact", 238, 128, 50), new TouchSpot("fly", "wing", 136, 222, 54), new TouchSpot("reload", "reload", 214, 196, 50), Act, Pause, Map,
            },
            [Stand.Tank] = new[] { new TouchSpot("fire", "impact", 104, 88, 92), new TouchSpot("aim", "gun", 44, 176, 66), new TouchSpot("boost", "boost", 196, 52, 64), Act, Pause, Map },
            [Stand.Mech] = new[] { new TouchSpot("fire", "gun", 104, 88, 92), new TouchSpot("aim", "missile", 44, 176, 66), new TouchSpot("melee", "sword", 188, 128, 62), new TouchSpot("boost", "boost", 198, 48, 62), new TouchSpot("jump", "jump", 124, 194, 62), Act, Pause, Map },
            [Stand.Board] = new[] { new TouchSpot("jump", "jump", 84, 92, 92), new TouchSpot("boost", "boost", 176, 60, 66), Act, Pause, Map },
            [Stand.Blocks] = new[]
            {
                new TouchSpot("fire", "wrench", 98, 80, 88), new TouchSpot("aim", "cube", 38, 158, 66), new TouchSpot("jump", "jump", 184, 46, 60), new TouchSpot("swap", "arrow", 116, 190, 60), new TouchSpot("scroll_up", "arrow", 178, 130, 56), new TouchSpot("dash", "dash", 250, 44, 52), new TouchSpot("fly", "wing", 246, 112, 52), new TouchSpot("down", "down", 310, 44, 52), Act,
                new TouchSpot("forms", "suit", 36, 206, 54, true), Pause, Inventory,
            },
            [Stand.Arcade] = new[] { new TouchSpot("leave", "check", 60, 60, 64) },
            [Stand.Online] = new[]
            {
                new TouchSpot("fire", "gun", 98, 80, 88), new TouchSpot("jump", "jump", 38, 152, 60), new TouchSpot("dash", "dash", 184, 46, 60), new TouchSpot("melee", "sword", 174, 118, 60), new TouchSpot("aim", "eye", 34, 220, 56), new TouchSpot("down", "down", 250, 42, 52),
                new TouchSpot("reload", "reload", 116, 186, 56), new TouchSpot("swap", "swap", 206, 198, 54), Pause, Map,
            },
        };
        public static IReadOnlyList<TouchSpot> Of(Stand s) => sets[s];
        /// <summary>Four power buttons need width. On short old displays they stay behind one button.</summary>
        public static bool Spreads(Vector2 area) => Spread && area.x >= 740;
        /// <summary>False for buttons the player's choices leave out, whatever happens in the game.</summary>
        public static bool Chosen(TouchSpot p, Vector2 area)
        {
            switch (p.Id)
            {
                case "gas": case "back": return Pedals;
                case "power": return !Spreads(area);
                case "skill1": case "skill2": case "skill3": case "skill4": return Spreads(area);
                default: return true;
            }
        }

        // ---- geometry, all in dp from the lower left corner of the safe area
        /// <summary>Tablets are held at the sides, not at the corners: everything a little higher and larger.</summary>
        static bool Large(Vector2 area) => area.y >= 600;
        /// <summary>Factor for sizes and distances. Very low screens shrink the whole cluster instead of letting the top row fall off.</summary>
        public static float Scale(Vector2 area) => Mathf.Min(Size*(Large(area) ? 1.18f : 1), Mathf.Max(.7f, (area.y-6)/344));
        public static float Lift(Vector2 area) => Large(area) ? Mathf.Min(110, area.y*.12f) : 0;

        public static Vector2 Where(Stand stand, TouchSpot p, Vector2 area)
        {
            float k = Scale(area), x = p.X*k, y = p.Top ? area.y-p.Y*k : p.Y*k+Lift(area);
            // On narrow screens the button for things in reach ends beside the stick.
            if (p.Id == "use") x = Mathf.Min(x, area.x-(Stick.X+Stick.Size*.5f+8)*k-Pill*.5f);
            bool left = p.Stick != LeftHanded && !p.Top;   // the top row stays where every game has it
            var at = new Vector2(left ? x : area.x-x, y);
            if (moved.TryGetValue(stand+"."+p.Id, out var m)) at += new Vector2(m.x*(LeftHanded && !p.Top ? -1 : 1), m.y);
            return Inside(at, p.Size*k*.5f, area);
        }
        public static float Big(TouchSpot p, Vector2 area) => p.Size*Scale(area);
        static Vector2 Inside(Vector2 at, float r, Vector2 area) => new Vector2(Mathf.Clamp(at.x, r+2, area.x-r-2), Mathf.Clamp(at.y, r+2, area.y-r-2));

        /// <summary>Pairs of buttons, with the stick, that are closer together than 4 dp. Buttons are round, the one for things in reach is a wide pill.</summary>
        public static List<(TouchSpot, TouchSpot)> Clashes(Stand stand, Vector2 area)
        {
            var bad = new List<(TouchSpot, TouchSpot)>();
            var l = new List<TouchSpot>();
            if (stand != Stand.Arcade) l.Add(Stick);
            foreach (var p in sets[stand]) if (Chosen(p, area)) l.Add(p);
            for (int i = 0; i < l.Count; i++)
                for (int j = 0; j < i; j++)
                {
                    Vector2 a = Where(stand, l[i], area), b = Where(stand, l[j], area), d = a-b;
                    float ra = Big(l[i], area)*.5f, rb = Big(l[j], area)*.5f;
                    bool pill = l[i].Id == "use" || l[j].Id == "use";
                    float x = pill ? Mathf.Max(0, Mathf.Abs(d.x)-Pill*.5f) : d.x;
                    float r = pill ? 24+(l[i].Id == "use" ? rb : ra) : ra+rb;
                    if (new Vector2(x, d.y).magnitude < r+4) bad.Add((l[j], l[i]));
                }
            return bad;
        }
        /// <summary>Usual width of the button for things in reach. Only long texts make it wider.</summary>
        public const float Pill = 110;
        /// <summary>Middle and width of that button for a text that wants the given width. It grows away from the action buttons and ends before the stick.</summary>
        public static (Vector2 at, float wide) Reach(Stand stand, Vector2 area, float want)
        {
            var at = Where(stand, Act, area);
            float way = LeftHanded ? 1 : -1, from = at.x-way*Pill*.5f, to = Where(stand, Stick, area).x-way*(Big(Stick, area)*.5f+8);
            float wide = Mathf.Clamp(want, 96, Mathf.Clamp(Mathf.Abs(to-from), Pill, 172));
            return (new Vector2(from+way*wide*.5f, at.y), wide);
        }

        /// <summary>Middle of a bubble around an opened button: on an arc that points to the middle of the screen.</summary>
        public static Vector2 Bubble(Vector2 centre, int i, int count, bool stick, Vector2 area)
        {
            float k = Scale(area), r = 96*k, step = 36, from = stick ? 78 : 96;
            float a = stick ? from-i*step : from+i*step;
            if (LeftHanded) a = 180-a;
            return Inside(centre+new Vector2(Mathf.Cos(a*Mathf.Deg2Rad), Mathf.Sin(a*Mathf.Deg2Rad))*r, 26*k, area);
        }

        // ---- changes of the player
        static readonly Dictionary<string, Vector2> moved = new Dictionary<string, Vector2>();
        public static bool Changed => moved.Count > 0;
        /// <summary>Puts a button somewhere else in one situation.</summary>
        public static void Move(Stand stand, TouchSpot p, Vector2 to, Vector2 area)
        {
            string key = stand+"."+p.Id;
            moved.Remove(key);
            Vector2 d = to-Where(stand, p, area);
            if (LeftHanded && !p.Top) d.x = -d.x;
            if (d.sqrMagnitude > 1) moved[key] = d;
        }
        public static void Reset(Stand? stand = null)
        {
            if (stand == null) { moved.Clear(); return; }
            foreach (var p in sets[stand.Value]) moved.Remove(stand.Value+"."+p.Id);
        }

        public static void Load()
        {
            float F(string k, float d, float a, float b) => Mathf.Clamp(Prefs.GetFloat("nexus.touch."+k, d), a, b);
            Size = F("size", 1, .8f, 1.2f);
            Opacity = F("opacity", .85f, .3f, 1);
            AimLook = F("aimlook", .6f, .2f, 1.5f);
            int f = Prefs.GetInt("nexus.touch.flags", Defaults);
            LeftHanded = (f & 1) != 0;
            Spread = (f & 2) != 0;
            Pedals = (f & 4) != 0;
            HoldAim = (f & 8) != 0;
            DoubleTapLock = (f & 16) != 0;
            Fixed = (f & 32) != 0;
            Unpack(Prefs.GetString("nexus.touch.places", ""));
        }
        /// <summary>Pedals and double tap are on. A tablet has room for four power buttons.</summary>
        static int Defaults => 4|16|(Device.Handheld && !Device.Small ? 2 : 0);
        public static void Save()
        {
            Prefs.SetFloat("nexus.touch.size", Size);
            Prefs.SetFloat("nexus.touch.opacity", Opacity);
            Prefs.SetFloat("nexus.touch.aimlook", AimLook);
            Prefs.SetInt("nexus.touch.flags", (LeftHanded ? 1 : 0)|(Spread ? 2 : 0)|(Pedals ? 4 : 0)|(HoldAim ? 8 : 0)|(DoubleTapLock ? 16 : 0)|(Fixed ? 32 : 0));
            Prefs.SetString("nexus.touch.places", Pack());
        }
        public static string Pack()
        {
            var s = new StringBuilder();
            foreach (var m in moved) s.Append(m.Key).Append(':').Append(m.Value.x.ToString("0.#", CultureInfo.InvariantCulture)).Append(',').Append(m.Value.y.ToString("0.#", CultureInfo.InvariantCulture)).Append(';');
            return s.ToString();
        }
        /// <summary>Damaged or outdated entries are skipped, the button then stands where it belongs.</summary>
        public static void Unpack(string text)
        {
            moved.Clear();
            foreach (var part in (text ?? "").Split(';'))
            {
                int a = part.IndexOf(':'), b = part.IndexOf(',');
                if (a < 1 || b < a) continue;
                if (!float.TryParse(part.Substring(a+1, b-a-1), NumberStyles.Float, CultureInfo.InvariantCulture, out float x) || !float.TryParse(part.Substring(b+1), NumberStyles.Float, CultureInfo.InvariantCulture, out float y)) continue;
                if (Mathf.Abs(x) < 3000 && Mathf.Abs(y) < 3000) moved[part.Substring(0, a)] = new Vector2(x, y);
            }
        }
    }
}
