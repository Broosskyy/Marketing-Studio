using System;

namespace Nexus
{
    /// <summary>How well something fits, best first.</summary>
    public enum FitGrade : byte
    {
        /// <summary>As it was made.</summary>
        Made,
        /// <summary>As it was made, but in the size of this body.</summary>
        Resized,
        /// <summary>Held in another way than it was made for: a sword that floats, a helmet over a face that is no head.</summary>
        Adapted,
        /// <summary>It goes into the body. The values count, nothing is seen.</summary>
        Absorbed,
        No,
    }

    /// <summary>The reason that belongs to the answer. Shown to the player, so there is always one.</summary>
    public enum FitWhy : byte { AsMade, TooLong, TooSmall, TooHeavy, NoSuchPlace, PlaceTaken, OtherWay, Bound }

    /// <summary>The answer to the question whether a being can wear something.</summary>
    public struct Fit
    {
        public FitGrade Grade;
        public FitWhy Why;
        public string Socket;
        public Carry Way;
        /// <summary>Factor on the size of the model.</summary>
        public float Scale;
        public bool Ok => Grade != FitGrade.No;
        public override string ToString() => $"{Grade} at {Socket} by {Way} x{Scale:0.##} ({Why})";
    }

    /// <summary>
    /// Decides how gear and body get together. There is always an answer and a reason, and the only thing that is refused is what belongs to somebody else.
    /// The way of carrying changes look and handling, never the values: otherwise some bodies would be the right ones and the rest a mistake.
    /// </summary>
    public static class Fitting
    {
        /// <summary>A workshop can make a thing this much smaller or larger. Beyond that it is no longer the same object and has to manifest or be absorbed.</summary>
        public const float Shrink = .4f, Grow = 2.5f;

        static readonly Carry[] resting = { Carry.Mount, Carry.Orbit, Carry.Absorb };

        /// <summary>Where a thing goes. With rest it is put away and not used: a weapon then looks for a back or a hip instead of a hand.</summary>
        public static Fit Try(Being b, GearDef g, string wish = null, bool rest = false)
        {
            var need = rest ? SocketFor.Store : g.Sort.For;
            var ways = rest ? resting : g.Ways;
            if (g.Bound != null && g.Bound != b.Id) return new Fit { Grade = FitGrade.No, Why = FitWhy.Bound, Scale = 1 };
            var plan = b.Plan;
            var best = new Fit { Grade = FitGrade.No, Why = FitWhy.NoSuchPlace, Scale = 1 };
            // What stood in the way of the way it was made for: this is the reason the player reads, not the last one that was looked at.
            var against = FitWhy.NoSuchPlace;
            float bestScore = float.MaxValue;
            foreach (var s in Sockets.Of(plan))
            {
                bool made = s.Has(need), wished = s.Id == wish;
                // A body without the right place offers what it has: everything that can hold a thing at all.
                if (!made && !s.Has(SocketFor.Wield | SocketFor.Store | SocketFor.Core)) continue;
                for (int w = 0; w < ways.Length; w++)
                {
                    var way = ways[w];
                    if (!s.Takes(way)) continue;
                    if (way == Carry.Absorb && !s.Has(SocketFor.Core) && !made) continue;
                    var f = Measure(plan, s, g, way);
                    bool taken = way != Carry.Absorb && Taken(b, s, g);
                    if (taken) f = new Fit { Grade = FitGrade.No, Why = FitWhy.PlaceTaken };
                    if (f.Grade == FitGrade.No) { if (made && (against == FitWhy.NoSuchPlace || w == 0)) against = f.Why; continue; }
                    if (way == Carry.Absorb && w > 0) f.Grade = FitGrade.Absorbed;
                    else if (!made || w > 0) f.Grade = FitGrade.Adapted;
                    // A place that is meant for it wins over any other, however the thing has to be held there.
                    // What a body does by nature with things at this place, it prefers: a face of water takes the helmet in instead of wearing a copy of it.
                    bool nature = made && way == s.Ways[0];
                    float score = (nature ? Math.Min((int)f.Grade, (int)FitGrade.Adapted) : (int)f.Grade)*100+(nature ? 0 : w*10)+(made ? 0 : 50)-(wished ? 500 : 0)+(f.Scale == 1 ? 0 : 1);
                    if (score < bestScore) { bestScore = score; best = f; best.Socket = s.Id; best.Way = way; }
                }
            }
            if (!best.Ok) best = new Fit { Grade = FitGrade.Absorbed, Socket = "core", Way = Carry.Absorb, Scale = 1 };
            if (best.Grade == FitGrade.Made) best.Why = FitWhy.AsMade;
            else if (best.Grade != FitGrade.Resized) best.Why = against == FitWhy.NoSuchPlace && HasPlace(plan, need) ? FitWhy.OtherWay : against;
            return best;
        }
        static bool HasPlace(BodyPlan b, SocketFor f) { foreach (var s in Sockets.Of(b)) if (s.Has(f)) return true; return false; }
        static bool Taken(Being b, BodySocket s, GearDef g)
        {
            foreach (var w in b.Gear) if (w.Socket == s.Id && w.Way != Carry.Absorb && w.Item != g.Id && Gears.Of(w.Item).Sort.Layer == g.Sort.Layer) return true;
            return false;
        }

        static Fit Measure(BodyPlan b, BodySocket s, GearDef g, Carry way)
        {
            // Absorbed or conjured things have the size that is needed.
            float natural = b.Height/Sizes.Person;
            if (way == Carry.Absorb) return new Fit { Grade = FitGrade.Made, Scale = 1 };
            if (way == Carry.Manifest) return new Fit { Grade = FitGrade.Made, Scale = natural };
            float room = s.Reach*b.Height, scale = 1;
            if (g.Sort.Frame) { room = b.Height*1.06f; if (g.Length < b.Height*.8f) scale = b.Height/g.Length; }
            var why = FitWhy.AsMade;
            if (g.Length > room) { scale = room/g.Length; why = FitWhy.TooLong; }
            else if (g.Length < room*.12f && g.Sort.Layer != Layer.Charm || scale > 1) { scale = Math.Max(scale, Math.Min(natural, room*.5f/g.Length)); why = FitWhy.TooSmall; }
            if (scale != 1 && (g.Rigid || scale < Shrink || scale > Grow)) return new Fit { Grade = FitGrade.No, Why = why };
            if (!g.Sort.Frame && g.Mass*scale*scale*scale > Math.Max(.05f, s.Bear*b.Mass)) return new Fit { Grade = FitGrade.No, Why = FitWhy.TooHeavy };
            return new Fit { Grade = scale == 1 ? FitGrade.Made : FitGrade.Resized, Why = why, Scale = scale };
        }
    }
}
