using System;
using System.Collections.Generic;
using V3 = Nexus.Net.V3;

namespace Nexus
{
    public enum CastStage : byte { Idle, Ready, Act, After }

    /// <summary>Why an ability does not begin. The player reads it, a server answers with it.</summary>
    public enum CastNo : byte { None, Dead, Busy, Resting, Poor, NoPlace, NotAble, NeedsGround, NeedsAir, NoTarget, TooFar, Hidden }

    /// <summary>What the caster wants. This and the number of the ability is all a client may say.</summary>
    public struct CastAim
    {
        public V3 Point, Way;
        /// <summary>Key of the actor, 0 for none.</summary>
        public int Target;
    }

    public enum CueKind : byte { Ready, Act, Beat, End, Idle, Broken, Hit, Healed, FieldOn, FieldBeat, FieldOff, Spawned, Matter, Shifted }

    /// <summary>One moment that can be seen or heard. The rules write them down, the picture reads them and never answers.</summary>
    public struct Cue
    {
        public CueKind Kind;
        public AbilityDef Def;
        public AbilityPart Part;
        public IActor By, To;
        public V3 At, Way;
        /// <summary>Metres, and damage, healing or kilograms.</summary>
        public float Radius, Amount;
        /// <summary>Counts beats and the jumps of a chain, names a field, or is the reason why matter stayed.</summary>
        public int Index;
    }

    /// <summary>
    /// The one place where abilities work. Holds the fields, hands out damage and writes down what happened. Time goes in fixed beats of a sixtieth, so that the same
    /// input gives the same fight at every frame rate and on the server.
    /// </summary>
    public sealed class CastBoard
    {
        public const float Beat = 1/60f;
        public readonly ICastWorld World;
        public readonly List<Cue> Cues = new List<Cue>(64);

        sealed class Live { public int Id; public AbilityDef Def; public AbilityPart Part; public IActor By; public V3 At; public float Radius, Left, Next, Scale; }
        readonly List<Live> fields = new List<Live>();
        readonly Stack<Live> spare = new Stack<Live>();
        readonly List<IActor> found = new List<IActor>(32);
        readonly List<float> far = new List<float>(32);
        float left;
        int nextField = 1;

        public CastBoard(ICastWorld w) => World = w;
        public int Fields => fields.Count;

        /// <summary>Runs the fields. Casters tick themselves with the beats this returns.</summary>
        public int Tick(float dt)
        {
            left += dt;
            // A very long frame is not caught up in full: better a slower fight than a frame that takes even longer.
            int n = Math.Min(12, (int)(left/Beat+.001f));
            left = Math.Max(0, Math.Min(left-n*Beat, Beat));
            for (int i = 0; i < n; i++) Step();
            return n;
        }
        void Step()
        {
            for (int i = 0; i < fields.Count; i++)
            {
                var f = fields[i];
                f.Left -= Beat; f.Next -= Beat;
                if (f.Next <= 0)
                {
                    f.Next += Math.Max(Beat, f.Part.Every);
                    Say(new Cue { Kind = CueKind.FieldBeat, Def = f.Def, Part = f.Part, By = f.By, At = f.At, Radius = f.Radius, Index = f.Id });
                    if (f.Part.Parts != null) foreach (var p in f.Part.Parts) if (p.When == When.Beat) Work(f.Def, p, f.By, f.At, default, f.Radius, f.Scale);
                }
                if (f.Left > 0) continue;
                if (f.Part.Parts != null) foreach (var p in f.Part.Parts) if (p.When == When.End) Work(f.Def, p, f.By, f.At, default, 0, f.Scale);
                Say(new Cue { Kind = CueKind.FieldOff, Def = f.Def, Part = f.Part, By = f.By, At = f.At, Radius = f.Radius, Index = f.Id });
                fields.RemoveAt(i--); f.By = null; spare.Push(f);
            }
        }
        internal void Say(in Cue c) => Cues.Add(c);
        /// <summary>
        /// Somebody leaves the world for good, a player who goes offline for example: what they left standing goes with them, and nobody reads a cue about them any more.
        /// The end of a field does not work in this case. Whoever is only dead stays an actor, their fields run on.
        /// </summary>
        public void Forget(IActor a)
        {
            for (int i = fields.Count-1; i >= 0; i--) if (ReferenceEquals(fields[i].By, a)) { var f = fields[i]; fields.RemoveAt(i); f.By = null; spare.Push(f); }
            Cues.RemoveAll(c => ReferenceEquals(c.By, a) || ReferenceEquals(c.To, a));
        }

        /// <summary>Lets one part of an ability work at a place. A radius of 0 takes the one of the part. Returns the grams of matter that went into the bag, negative when they came out of it.</summary>
        internal long Work(AbilityDef d, AbilityPart p, IActor by, V3 at, V3 way, float radius, float scale)
        {
            float r = radius > 0 ? radius : p.Radius*Sizes.Width(by.Height);
            switch (p.Do)
            {
                case Do.Field:
                    var f = spare.Count > 0 ? spare.Pop() : new Live();
                    f.Id = nextField++; f.Def = d; f.Part = p; f.By = by; f.At = at; f.Radius = r; f.Left = p.Seconds; f.Next = 0; f.Scale = scale;
                    fields.Add(f);
                    Say(new Cue { Kind = CueKind.FieldOn, Def = d, Part = p, By = by, At = at, Way = way, Radius = r, Index = f.Id });
                    return 0;
                case Do.Spawn:
                    World.Spawn(p.What, at, way, r, p.Amount*scale, p.Seconds, by);
                    Say(new Cue { Kind = CueKind.Spawned, Def = d, Part = p, By = by, At = at, Way = way, Radius = r });
                    return 0;
                case Do.Break: case Do.Take: case Do.Give: case Do.Turn:
                    var a = World.Matter(by, new MatterCall
                    {
                        Do = p.Do == Do.Break ? MatterWork.Break : p.Do == Do.Take ? MatterWork.Take : p.Do == Do.Give ? MatterWork.Put : MatterWork.Turn,
                        At = at, Radius = r, Force = (int)(p.Amount*scale), Matter = p.Matter, Treat = p.Treat, Shape = p.What,
                    });
                    Say(new Cue { Kind = CueKind.Matter, Def = d, Part = p, By = by, At = at, Way = way, Radius = r, Amount = a.Grams*.001f, Index = a.No });
                    return p.Do == Do.Take ? a.Grams : p.Do == Do.Give ? -a.Grams : 0;
            }
            Gather(p, by, at, way, r, d.Range*Sizes.Reach(by.Height));
            for (int i = 0; i < found.Count; i++) Touch(d, p, by, found[i], at, way, r, far[i], scale, i);
            return 0;
        }

        /// <summary>Everybody a part reaches, nearest first, equal distances by key. Far gets the share of the radius.</summary>
        void Gather(AbilityPart p, IActor by, V3 at, V3 way, float r, float range)
        {
            found.Clear(); far.Clear();
            if (p.Whom == Whom.Self) { found.Add(by); far.Add(0); return; }
            var all = World.Actors;
            if (p.Spread == Spread.Chain)
            {
                V3 from = at;
                int most = p.Count > 0 ? p.Count : 4;
                while (found.Count < most)
                {
                    IActor best = null; float near = float.MaxValue;
                    for (int i = 0; i < all.Count; i++)
                    {
                        var a = all[i];
                        if (!Meant(p, by, a) || found.Contains(a)) continue;
                        float d = (a.Centre-from).Length-a.Radius;
                        if (d <= r && (d < near || d == near && a.Key < best.Key)) { best = a; near = d; }
                    }
                    if (best == null) break;
                    found.Add(best); far.Add(0); from = best.Centre;
                }
                return;
            }
            V3 dir = way.Sqr > 1e-6f ? way.Unit : by.View.Unit;
            bool own = (at-by.Centre).Sqr < 1e-6f;
            for (int i = 0; i < all.Count; i++)
            {
                var a = all[i];
                if (!Meant(p, by, a)) continue;
                if (p.Spread == Spread.Line)
                {
                    // Distance between the axis of the body and the line: a giant is hit at the knee, a small being under the line is not.
                    float along = Math.Max(0, Math.Min(range, V3.Dot(a.Centre-at, dir)));
                    V3 q = at+dir*along;
                    if ((q-Nearest(a, q)).Length-a.Radius <= r) Put(a, along/Math.Max(.01f, range));
                    continue;
                }
                // Around the caster it counts from skin to skin and from axis to axis: a broad body must not lose its reach to its own belly, and what a giant does starts
                // at the foot as well as at the chest.
                V3 near = Nearest(a, at), to = near-(own ? Nearest(by, near) : at);
                float dist = Math.Max(0, to.Length-a.Radius-(own ? by.Radius : 0));
                if (dist > r) continue;
                // Whoever stands right in front of the caster is always inside a cone, whatever the angle to the middle is.
                if (p.Spread == Spread.Cone && dist > a.Radius && V3.Dot(to.Unit, dir) < MathF.Cos(p.Angle*.5f*MathF.PI/180)) continue;
                Put(a, dist/Math.Max(.01f, r));
            }
            if (p.Count > 0 && found.Count > p.Count) { found.RemoveRange(p.Count, found.Count-p.Count); far.RemoveRange(p.Count, far.Count-p.Count); }
        }
        static bool Meant(AbilityPart p, IActor by, IActor a) => a.Alive && (p.Whom == Whom.Everybody ? a != by : p.Whom == Whom.Friends ? a.Side == by.Side : a.Side != by.Side);
        void Put(IActor a, float share)
        {
            int k = found.Count;
            while (k > 0 && (far[k-1] > share || far[k-1] == share && found[k-1].Key > a.Key)) k--;
            found.Insert(k, a); far.Insert(k, share);
        }
        /// <summary>Point on the upright axis of a body that is closest to q. Bodies are capsules here, whatever they look like.</summary>
        static V3 Nearest(IActor a, V3 q)
        {
            V3 f = a.Feet;
            float low = Math.Min(a.Radius, a.Height*.5f), y = Math.Max(f.Y+low, Math.Min(f.Y+Math.Max(low, a.Height-low), q.Y));
            return new V3(f.X, y, f.Z);
        }
        static V3 Flat(V3 v) => new V3(v.X, 0, v.Z).Unit;

        void Touch(AbilityDef d, AbilityPart p, IActor by, IActor to, V3 at, V3 way, float r, float share, float scale, int index)
        {
            float amount = p.Amount*(p.Spread == Spread.Ball ? 1+(p.Rim-1)*share : 1);
            var kind = p.Kind ?? d.Kind;
            V3 touch = Nearest(to, at), dir;
            switch (p.Do)
            {
                case Do.Damage:
                    float done = to.Hurt(new Harm { Amount = Damage.Of(amount*scale, by.Power, Toughness.Of(to.Stuff, kind), 1, to.Armour, to.Open), Kind = kind, At = touch, Way = (touch-at).Unit, By = by.Key, Ability = d });
                    Say(new Cue { Kind = CueKind.Hit, Def = d, Part = p, By = by, To = to, At = touch, Way = (touch-at).Unit, Amount = done, Index = index });
                    break;
                case Do.Heal:
                    float heal = Damage.Of(amount*scale, by.Power, 1);
                    to.Mend(heal);
                    Say(new Cue { Kind = CueKind.Healed, Def = d, Part = p, By = by, To = to, At = to.Centre, Amount = heal, Index = index });
                    break;
                case Do.Guard: to.Guard(amount*scale, p.Seconds); break;
                case Do.Push: case Do.Pull:
                    dir = p.Spread == Spread.Cone || p.Spread == Spread.Line ? Flat(way) : Flat(to.Centre-at);
                    if (dir.Sqr < .5f) dir = Flat(by.View);
                    float v = Sizes.Shove(amount, to.Mass);
                    // Never past the middle: whoever is there already stays there.
                    if (p.Do == Do.Pull) v = -Math.Min(v, new V3(to.Centre.X-at.X, 0, to.Centre.Z-at.Z).Length*4);
                    if (v != 0) to.Shove(dir*v);
                    break;
                case Do.Lift: float up = Sizes.Shove(amount, to.Mass); if (up > 0) to.Shove(new V3(0, up, 0)); break;
                case Do.Gravity: to.Weigh(p.Amount, Math.Max(p.Seconds, p.Every*1.5f)); break;
                case Do.Ail:
                    // Large bodies are held for a shorter time, they are never immune.
                    float hold = p.Ail == Ailment.Hold ? Math.Min(1, Math.Max(.25f, Sizes.Shove(1, to.Mass)*1.2f)) : 1;
                    to.Ail(p.Ail, p.Amount, p.Seconds*hold);
                    break;
                case Do.Shift:
                    V3 was = to.Feet, goal = World.Floor(at-Flat(at-was)*r);
                    if (!World.Room(goal, to.Radius, to.Height)) break;
                    to.Place(goal);
                    Say(new Cue { Kind = CueKind.Shifted, Def = d, Part = p, By = by, To = to, At = goal, Way = goal-was });
                    break;
            }
        }
    }

    /// <summary>The abilities of one actor: what it is doing, what rests, whether it may.</summary>
    public sealed class Caster
    {
        public readonly IActor By;
        readonly CastBoard board;
        readonly Dictionary<string, float> rest = new Dictionary<string, float>();
        readonly List<string> keys = new List<string>();

        public AbilityDef Now { get; private set; }
        public CastStage Stage { get; private set; }
        /// <summary>Seconds in this stage, and its length for this body.</summary>
        public float T { get; private set; }
        public float Length { get; private set; }
        public float Done => Length > 0 ? Math.Min(1, T/Length) : 1;
        public CastAim Aim { get; private set; }
        /// <summary>Socket the ability leaves the body from.</summary>
        public string From { get; private set; }
        /// <summary>Kilograms this ability has in hand.</summary>
        public float Load => grams*.001f;
        /// <summary>Share of the usual speed the caster has right now.</summary>
        public float Moving => Now == null ? 1 : Stage == CastStage.After ? Math.Max(Now.Moving, .6f) : Now.Moving;
        float next, law = 1, paid;
        long grams;
        int beat;
        bool held;
        V3 begin;

        public Caster(IActor by, CastBoard board) { By = by; this.board = board; }
        public float Resting(string id) => rest.TryGetValue(id, out var r) ? r : 0;

        /// <summary>Whether it may begin now. The same question is asked by the key, by the bot and by the server.</summary>
        public CastNo Check(AbilityDef d, in CastAim aim)
        {
            if (!By.Alive) return CastNo.Dead;
            if (Now != null) return CastNo.Busy;
            if (Resting(d.Id) > 0) return CastNo.Resting;
            if (By.Pool(d.Pool) < d.Cost) return CastNo.Poor;
            if ((By.Can & d.Need.Can) != d.Need.Can) return CastNo.NotAble;
            if (d.Need.Ground && !By.Grounded) return CastNo.NeedsGround;
            if (d.Need.Air && By.Grounded) return CastNo.NeedsAir;
            if (d.Need.Strict && Find(d.Need.From) == null) return CastNo.NoPlace;
            // A little more than the range, because the target has moved on while the message was under way.
            float most = d.Range*Sizes.Reach(By.Height)*1.05f+By.Radius;
            if (d.Aim == Targeting.One)
            {
                var t = Actor(aim.Target);
                if (t == null || !t.Alive) return CastNo.NoTarget;
                if ((t.Centre-By.Centre).Length-t.Radius > most) return CastNo.TooFar;
                if (!board.World.Sight(By.Centre, t.Centre)) return CastNo.Hidden;
            }
            else if (d.Aim == Targeting.Point)
            {
                // From the axis of the body and not from its middle: the chest of a giant is fifteen metres above the ground it wants to hit.
                V3 f = By.Feet;
                if ((aim.Point-new V3(f.X, Math.Max(f.Y, Math.Min(f.Y+By.Height, aim.Point.Y)), f.Z)).Length > most) return CastNo.TooFar;
            }
            return CastNo.None;
        }
        BodySocket Find(SocketFor f) { var l = By.Sockets; for (int i = 0; i < l.Count; i++) if (l[i].Has(f)) return l[i]; return null; }
        IActor Actor(int key) { if (key == 0) return null; var l = board.World.Actors; for (int i = 0; i < l.Count; i++) if (l[i].Key == key) return l[i]; return null; }

        public CastNo Cast(AbilityDef d, CastAim aim)
        {
            var no = Check(d, aim);
            if (no != CastNo.None) return no;
            Now = d; held = true; beat = 0; grams = 0; law = Damage.Law(board.World.Law(d.Family)); begin = By.Feet;
            if (aim.Way.Sqr < 1e-6f) aim.Way = d.Aim == Targeting.Point ? Level(aim.Point) : d.Aim == Targeting.One ? (Actor(aim.Target).Centre-By.Centre).Unit : By.View;
            Aim = aim;
            From = (Find(d.Need.From) ?? Find(SocketFor.Core))?.Id ?? "core";
            By.Pay(d.Pool, d.Cost); paid = d.Cost;
            Enter(CastStage.Ready, d.Ready, CueKind.Ready);
            return no;
        }
        /// <summary>Direction to a place from the point of the body at the same height. Taken from the middle, a wave of a giant would run into the ground at its feet.</summary>
        V3 Level(V3 p)
        {
            V3 f = By.Feet, w = p-new V3(f.X, Math.Max(f.Y, Math.Min(f.Y+By.Height, p.Y)), f.Z);
            return w.Sqr > 1e-6f ? w.Unit : By.View;
        }
        /// <summary>The key was let go: what is held ends, everything else goes on.</summary>
        public void LetGo() => held = false;
        /// <summary>Follows the view while it is held.</summary>
        public void Turn(V3 way, V3 point) { if (Now == null || !Now.Held) return; var a = Aim; a.Way = way; a.Point = point; Aim = a; }

        /// <summary>A hard hit. Only the preparation can be broken, and then the price comes back.</summary>
        public bool Break()
        {
            if (Now == null || Stage != CastStage.Ready || !Now.Breakable) return false;
            By.Pay(Now.Pool, -paid);
            rest[Now.Id] = Math.Min(1.5f, Now.Rest);
            Say(CueKind.Broken);
            Leave();
            return true;
        }
        /// <summary>Ends everything at once: death, change of realm. Matter in hand stays in the bag.</summary>
        public void Drop() { if (Now == null) return; Say(CueKind.Broken); Leave(); }
        void Leave() { Now = null; Stage = CastStage.Idle; T = Length = 0; grams = 0; }

        void Enter(CastStage s, float seconds, CueKind cue)
        {
            // Large bodies need longer to get ready and to recover. What the ability does lasts the same for everybody.
            Stage = s; T = 0; Length = seconds*(s == CastStage.Act ? 1 : Sizes.Time(By.Height));
            Say(cue);
        }
        void Say(CueKind k) => board.Say(new Cue { Kind = k, Def = Now, By = By, To = Now.Aim == Targeting.One ? Actor(Aim.Target) : null, At = Spot(Where.Aim), Way = Aim.Way, Radius = Now.Radius*Sizes.Width(By.Height), Index = beat, Amount = Load });

        V3 Spot(Where w)
        {
            if (w == Where.Begin) return begin;
            if (w == Where.Caster || Now.Aim == Targeting.Self || Now.Aim == Targeting.Around || Now.Aim == Targeting.Way) return By.Centre;
            return Now.Aim == Targeting.One ? Actor(Aim.Target)?.Centre ?? Aim.Point : Aim.Point;
        }

        /// <summary>So many beats of the board.</summary>
        public void Tick(int beats) { for (int i = 0; i < beats; i++) Step(); }
        void Step()
        {
            if (rest.Count > 0)
            {
                keys.Clear();
                foreach (var k in rest.Keys) keys.Add(k);
                foreach (var k in keys) { float r = rest[k]-CastBoard.Beat; if (r <= 0) rest.Remove(k); else rest[k] = r; }
            }
            if (Now == null) return;
            if (!By.Alive) { Drop(); return; }
            T += CastBoard.Beat;
            const float hair = CastBoard.Beat*.5f;
            switch (Stage)
            {
                case CastStage.Ready:
                    if (T+hair < Length) return;
                    Enter(CastStage.Act, Now.Act, CueKind.Act);
                    rest[Now.Id] = Now.Rest;
                    next = Now.Every;
                    Run(When.Start);
                    break;
                case CastStage.Act:
                    if (Now.Every > 0 && T+hair >= next && T <= Length+hair)
                    {
                        next += Now.Every; beat++;
                        if (Now.Upkeep > 0) { float cost = Now.Upkeep*Now.Every; if (By.Pool(Now.Pool) < cost) held = false; else By.Pay(Now.Pool, cost); }
                        Say(CueKind.Beat);
                        Run(When.Beat);
                    }
                    if (T+hair < Length && (!Now.Held || held)) return;
                    Run(When.End);
                    Enter(CastStage.After, Now.After, CueKind.End);
                    break;
                case CastStage.After:
                    if (T+hair < Length) return;
                    Say(CueKind.Idle);
                    Leave();
                    break;
            }
        }
        /// <summary>Parts work in the order in which they are written down.</summary>
        void Run(When w)
        {
            foreach (var p in Now.Parts)
            {
                if (p.When != w) continue;
                float weight = p.Weighs ? .5f+.5f*Math.Min(1, Load/Math.Max(1, Now.Load)) : 1;
                grams = Math.Max(0, grams+board.Work(Now, p, By, Spot(p.Where), Aim.Way, 0, law*weight));
            }
        }
    }
}
