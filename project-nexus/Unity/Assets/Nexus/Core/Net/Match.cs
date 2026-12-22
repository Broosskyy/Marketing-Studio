using System;

namespace Nexus.Net
{
    /// <summary>One body in a match, driven by a person or by the server.</summary>
    public sealed class Actor
    {
        public const int Past = 64;
        public int Id;
        public string Name = "";
        public bool Bot;
        public byte Team;
        public Kind Kind;
        public KindDef Def;
        public Pawn Body;
        public float Health, Shield;
        public bool Alive;
        public int RespawnAt, SafeUntil, HurtAt;
        public int Kills, Deaths, Assists, Score, Rung, Streak;
        public byte Shots, Swings;
        public string Paint = "paint_courier", Armor = "halcyon";
        /// <summary>Last processed input, sent back for prediction.</summary>
        public uint LastSeq;
        /// <summary>Ticks this body was in the match and ticks with real input, for rewards.</summary>
        public int Present, Busy;
        /// <summary>Inputs that came faster than time passes. A sign of a manipulated client.</summary>
        public int Hurried;
        public bool Away;
        internal readonly Cmd[] Queue = new Cmd[64];
        internal int Head, Waiting, Silent;
        internal float Budget;
        internal V3 Goal;
        internal Brain Brain;
        internal readonly V3[] PastPos = new V3[Past];
        internal readonly float[] PastHeight = new float[Past];
        internal readonly int[] PastTick = new int[Past];
        internal readonly int[] HurtBy = new int[Match.Max];
        public object Owner;

        public float Height => Body.Sliding ? Mover.Low : Def.Height;

        /// <summary>Where this body was at a tick, for the shooter's point of view.</summary>
        internal V3 At(float tick, out float height)
        {
            int a = (int)MathF.Floor(tick), i = a&(Past-1), j = (a+1)&(Past-1);
            if (PastTick[i] != a)
            {
                height = Height;
                return Body.Pos;
            }
            height = PastHeight[i];
            if (PastTick[j] != a+1) return PastPos[i];
            V3 d = PastPos[j]-PastPos[i];
            return d.Sqr > 9 ? PastPos[i] : PastPos[i]+d*(tick-a);
        }
    }

    /// <summary>What a match tells its room.</summary>
    public interface IWatch
    {
        void Killed(Actor victim, Actor killer, int gun, bool head);
        void Hurt(Actor victim, Actor by, float damage, bool head);
        void Blast(V3 at, float radius);
        void Spawned(Actor a);
        void Ended();
        void Said(string text, string arg);
    }

    /// <summary>
    /// The authoritative simulation of one match. Bodies move only through their inputs, shots are decided here against the positions
    /// the shooter saw, and the score is counted here.
    /// </summary>
    public sealed class Match
    {
        public const int Max = 24, Rewind = 18, Burst = 15;
        const float Dt = Tables.Dt;

        struct Shell
        {
            public bool On;
            public V3 P, V;
            public int Gun, Life;
            public Actor Owner;
        }

        public readonly ModeDef Mode;
        public readonly RuleSet Rules;
        public readonly Arena Arena;
        public readonly Actor[] Slots = new Actor[Max];
        public Board Board;
        public int Tick { get; private set; }
        public int Limit, Seconds;
        public bool Draw { get; private set; }
        /// <summary>Winning team, or the slot of the winning person without teams. -1 for a draw or a lost wave match.</summary>
        public int Winner { get; private set; } = -1;
        public bool Finished => Board.Phase == Phase.Result;
        public long ShotsFired, ShotsHit;
        readonly IWatch watch;
        readonly Random random;
        readonly Finder finder;
        readonly Shell[] shells = new Shell[64];
        readonly Seen[] seen = new Seen[Max];
        readonly float[] hold = new float[3];
        readonly int[] owners = { -1, -1, -1 }, takers = { -1, -1, -1 };
        int seenCount, spawnLeft, spawnNext, restUntil, names;
        float zoneClock;

        public Match(ModeDef mode, RuleSet rules, Arena arena, int seed, IWatch watch)
        {
            Mode = mode;
            Rules = rules;
            Arena = arena;
            this.watch = watch;
            random = new Random(seed);
            finder = new Finder(arena.Nav);
            Limit = mode.Limit;
            Seconds = mode.Seconds;
            Tick = 100;
            Board = new Board { Phase = Phase.Lobby };
        }

        // ---- people
        public Actor Add(string name, bool bot, int team = -1, Kind kind = Kind.Person)
        {
            int i = 0;
            while (i < Max && Slots[i] != null) i++;
            if (i == Max) return null;
            var a = new Actor { Id = i, Name = name, Bot = bot, Kind = kind, Def = Tables.Kinds[(int)kind], Budget = Burst };
            a.Team = (byte)(kind != Kind.Person ? 1 : Mode.Teams == 1 ? 0 : Mode.Teams == 0 ? i : team >= 0 ? team : Smaller());
            if (bot) a.Brain = new Brain(Arena, finder, random.Next(), kind == Kind.Person ? .35f+(float)random.NextDouble()*.4f : a.Def.Skill);
            Slots[i] = a;
            return a;
        }

        public int Count(int team, bool people = false)
        {
            int n = 0;
            foreach (var a in Slots) if (a != null && a.Kind == Kind.Person && (team < 0 || a.Team == team) && (!people || !a.Bot)) n++;
            return n;
        }

        int Smaller() => Count(0) <= Count(1) ? 0 : 1;

        public void Remove(Actor a)
        {
            if (a == null || Slots[a.Id] != a) return;
            Slots[a.Id] = null;
            for (int i = 0; i < shells.Length; i++) if (shells[i].Owner == a) shells[i].On = false;
        }

        public bool Foes(Actor a, Actor b) => a != b && (Mode.Teams == 0 || a.Team != b.Team);

        // ---- input
        public void Push(Actor a, in Cmd c)
        {
            uint newest = a.Waiting > 0 ? a.Queue[(a.Head+a.Waiting-1)&63].Seq : a.LastSeq;
            if (c.Seq <= newest || c.Seq > newest+600) return;
            if (a.Waiting >= 40)
            {
                a.Head = (a.Head+1)&63;
                a.Waiting--;
                a.Hurried++;
            }
            a.Queue[(a.Head+a.Waiting)&63] = c;
            a.Waiting++;
        }

        /// <summary>Accept inputs from a new connection of the same person, which counts from the start again.</summary>
        public void Resume(Actor a, uint seq)
        {
            a.Waiting = 0;
            a.LastSeq = seq;
            a.Away = false;
        }

        void Drive(Actor a)
        {
            a.Budget = MathF.Min(Burst, a.Budget+1.02f);
            int n = a.Waiting == 0 ? 0 : a.Waiting > 12 ? 4 : a.Waiting > 5 ? 2 : 1;
            if (n == 0)
            {
                // Gravity does not wait for a bad line.
                if (++a.Silent > 20)
                {
                    var idle = new Cmd { Yaw = a.Body.Yaw, Pitch = a.Body.Pitch, Slot = a.Body.Slot, View = Tick*16 };
                    Act(a, idle, 0);
                }
                return;
            }
            a.Silent = 0;
            while (n-- > 0 && a.Waiting > 0 && a.Budget >= 1)
            {
                var c = a.Queue[a.Head];
                a.Head = (a.Head+1)&63;
                a.Waiting--;
                a.Budget--;
                a.LastSeq = c.Seq;
                if (c.X != 0 || c.Z != 0 || c.Keys != 0) a.Busy++;
                Act(a, c, c.Seq);
            }
        }

        void Act(Actor a, Cmd c, uint seed)
        {
            if (!a.Alive) return;
            if (Board.Phase == Phase.Countdown || Board.Phase == Phase.Result)
            {
                c.X = c.Z = 0;
                c.Keys = Keys.None;
            }
            var d = new Deed();
            Mover.Step(ref a.Body, c, Arena, Rules, a.Def, ref d);
            if (d.Fired) Fire(a, c, seed, d);
            if (d.Swung) Swing(a, c);
            if (a.Body.Pos.Y < -30) Harm(a, null, 9999, -1, false);
        }

        // ---- time
        /// <summary>Everyone to a spawn point, scores to zero, countdown on.</summary>
        public void Begin(int countdownTicks)
        {
            Board = new Board { Phase = Phase.Countdown, EndTick = Tick+countdownTicks };
            foreach (var a in Slots)
            {
                if (a == null) continue;
                a.Kills = a.Deaths = a.Assists = a.Score = a.Rung = a.Present = a.Busy = 0;
                Spawn(a);
            }
        }

        public void Step()
        {
            Tick++;
            if (Board.Phase == Phase.Lobby) return;
            Survey();
            for (int i = 0; i < Max; i++)
            {
                var a = Slots[i];
                if (a == null) continue;
                a.Present++;
                if (a.Bot) Decide(a);
                else Drive(a);
            }
            Fly();
            bool play = Board.Phase == Phase.Live || Board.Phase == Phase.Overtime;
            for (int i = 0; i < Max; i++)
            {
                var a = Slots[i];
                if (a == null) continue;
                Mend(a);
                if (!a.Alive && play && a.RespawnAt > 0 && Tick >= a.RespawnAt) Spawn(a);
                int k = Tick&(Actor.Past-1);
                a.PastPos[k] = a.Alive ? a.Body.Pos : new V3(0, -500, 0);
                a.PastHeight[k] = a.Height;
                a.PastTick[k] = Tick;
            }
            if (play && Mode.Id == "dom") Hold();
            if (play && Mode.Teams == 1) Waves();
            Clock();
        }

        void Mend(Actor a)
        {
            if (!a.Alive || a.Kind != Kind.Person || Rules.Shield <= 0 || Tick-a.HurtAt < Rules.ShieldWait*Tables.Rate) return;
            a.Shield = MathF.Min(Rules.Shield, a.Shield+Rules.ShieldRate*Dt);
        }

        void Clock()
        {
            if (Tick < Board.EndTick) return;
            if (Board.Phase == Phase.Countdown)
            {
                Board.Phase = Phase.Live;
                Board.EndTick = Tick+Seconds*Tables.Rate;
                return;
            }
            if (Board.Phase == Phase.Live)
            {
                if (Mode.Teams == 1)
                {
                    Finish(-1, false);
                    return;
                }
                if (Leader(out int best))
                {
                    Finish(best, false);
                    return;
                }
                Board.Phase = Phase.Overtime;
                Board.EndTick = Tick+60*Tables.Rate;
                watch.Said("Overtime: the next point decides", null);
                return;
            }
            if (Board.Phase == Phase.Overtime) Finish(-1, true);
        }

        /// <summary>The single best team or person. False when several share the first place.</summary>
        bool Leader(out int best)
        {
            best = -1;
            if (Mode.Teams == 2)
            {
                best = Board.ScoreA > Board.ScoreB ? 0 : 1;
                return Board.ScoreA != Board.ScoreB;
            }
            int top = -1;
            bool alone = false;
            foreach (var a in Slots)
            {
                if (a == null || a.Kind != Kind.Person) continue;
                int s = Mode.Id == "gun" ? a.Rung : a.Score;
                if (s > top)
                {
                    top = s;
                    best = a.Id;
                    alone = true;
                }
                else if (s == top) alone = false;
            }
            return alone;
        }

        void Finish(int winner, bool draw)
        {
            if (Finished) return;
            Winner = winner;
            Draw = draw;
            Board.Phase = Phase.Result;
            Board.EndTick = Tick+8*Tables.Rate;
            for (int i = 0; i < shells.Length; i++) shells[i].On = false;
            watch.Ended();
        }

        /// <summary>End at once, for example when everybody left.</summary>
        public void Abort() => Finish(-1, true);

        public bool Won(Actor a) => !Draw && Winner >= 0 && (Mode.Teams == 0 ? a.Id == Winner : a.Team == Winner);

        void Point(Actor a, int n)
        {
            a.Score += n;
            if (Mode.Teams == 2) Team(a.Team, n);
            bool over = Board.Phase == Phase.Overtime;
            if (Mode.Id == "ffa" && a.Score >= Limit || over && Mode.Teams == 0 && Leader(out int l) && l == a.Id) Finish(a.Id, false);
        }

        void Team(int team, int n)
        {
            if (team == 0) Board.ScoreA = (ushort)(Board.ScoreA+n);
            else Board.ScoreB = (ushort)(Board.ScoreB+n);
            int s = team == 0 ? Board.ScoreA : Board.ScoreB;
            if (s >= Limit || Board.Phase == Phase.Overtime && Board.ScoreA != Board.ScoreB) Finish(team, false);
        }

        // ---- life and death
        void Spawn(Actor a)
        {
            var s = Place(a);
            a.Body = Mover.Make(Rules, s.P, s.Yaw);
            if (Mode.Id == "gun") Arm(a);
            if (a.Kind != Kind.Person && a.Def.Gun != null) Only(ref a.Body, Tables.Gun(a.Def.Gun).Index);
            float more = a.Kind == Kind.Person ? 1 : 1+.12f*(Board.Wave-1);
            a.Health = a.Kind == Kind.Person ? Rules.Health : a.Def.Health*more;
            a.Shield = a.Kind == Kind.Person ? Rules.Shield : 0;
            a.Alive = true;
            a.RespawnAt = 0;
            a.SafeUntil = Tick+90;
            a.HurtAt = 0;
            Array.Clear(a.HurtBy, 0, a.HurtBy.Length);
            for (int i = 0; i < Actor.Past; i++) a.PastTick[i] = 0;
            a.Brain?.Reset(s.Yaw);
            watch.Spawned(a);
        }

        static void Only(ref Pawn p, int gun)
        {
            p.SetGun(0, gun, gun == Tables.Blade ? 1 : Tables.Guns[gun].Mag);
            for (int i = 1; i < 4; i++) p.SetGun(i, 0, 255);
            p.Slot = 0;
            p.Reload = 0;
            p.Swap = 14;
        }

        void Arm(Actor a)
        {
            string id = Tables.Ladder[Math.Min(a.Rung, Tables.Ladder.Length-1)];
            Only(ref a.Body, id == "tideblade" ? Tables.Blade : Tables.Gun(id).Index);
        }

        Spawn Place(Actor a)
        {
            Spawn best = Arena.Spawns[0];
            float score = -1e9f;
            foreach (var s in Arena.Spawns)
            {
                bool fits = a.Kind != Kind.Person ? s.Team == 3 : Mode.Teams == 2 ? s.Team == a.Team : Mode.Teams == 1 ? s.Team == 0 : s.Team != 3;
                if (!fits) continue;
                float near = 60;
                foreach (var o in Slots)
                {
                    if (o == null || o == a || !o.Alive) continue;
                    float d = (o.Body.Pos-s.P).Length;
                    if (d < 1.6f) near -= 40;
                    if (Foes(a, o)) near = MathF.Min(near, d);
                }
                near += (float)random.NextDouble()*(a.Kind != Kind.Person ? 60 : 9);
                if (near <= score) continue;
                score = near;
                best = s;
            }
            return best;
        }

        void Harm(Actor v, Actor by, float damage, int gun, bool head)
        {
            if (!v.Alive || Finished || Tick < v.SafeUntil && by != null || Board.Phase == Phase.Countdown) return;
            v.HurtAt = Tick;
            float s = MathF.Min(v.Shield, damage);
            v.Shield -= s;
            v.Health -= damage-s;
            if (by != null) v.HurtBy[by.Id] = Tick;
            watch.Hurt(v, by, damage, head);
            if (v.Health > 0) return;
            v.Health = 0;
            v.Alive = false;
            v.Deaths++;
            v.Streak = 0;
            v.RespawnAt = Tick+(int)(Rules.RespawnTime*Tables.Rate);
            for (int i = 0; i < Max; i++)
            {
                var o = Slots[i];
                if (o != null && o != by && o != v && v.HurtBy[i] > 0 && Tick-v.HurtBy[i] < 600) o.Assists++;
            }
            bool own = by == null || by == v;
            if (!own)
            {
                by.Kills++;
                by.Streak++;
            }
            watch.Killed(v, own ? null : by, gun, head);
            Count(v, own ? null : by, gun);
        }

        void Count(Actor v, Actor by, int gun)
        {
            if (Mode.Teams == 1)
            {
                if (v.Kind == Kind.Person) v.RespawnAt = 0;
                else if (by != null) by.Score += v.Def.Points;
                return;
            }
            if (by == null)
            {
                v.Score = Math.Max(0, v.Score-1);
                return;
            }
            if (Mode.Id == "gun")
            {
                Climb(v, by, gun);
                return;
            }
            if (Mode.Id == "dom") by.Score++;
            else Point(by, 1);
        }

        void Climb(Actor v, Actor by, int gun)
        {
            if (gun == Tables.Blade && v.Rung > 0)
            {
                v.Rung--;
                watch.Said("{0} lost a step to a blade", v.Name);
            }
            by.Rung++;
            by.Score = by.Rung;
            if (by.Rung >= Math.Min(Limit, Tables.Ladder.Length))
            {
                Finish(by.Id, false);
                return;
            }
            Arm(by);
            if (Board.Phase == Phase.Overtime && Leader(out int l)) Finish(l, false);
        }

        // ---- combat
        void Fire(Actor a, in Cmd c, uint seed, in Deed d)
        {
            a.Shots++;
            a.SafeUntil = Math.Min(a.SafeUntil, Tick);
            ShotsFired++;
            var g = Tables.Guns[d.Gun];
            V3 eye = Mover.EyeOf(a.Body, a.Def);
            if (g.Blast > 0)
            {
                Launch(a, g, eye, Mover.Pellet(a.Body, seed, 0, d.Spread));
                return;
            }
            float view = Seen(a, c);
            bool any = false;
            for (int p = 0; p < g.Pellets; p++)
            {
                V3 dir = Mover.Pellet(a.Body, seed, p, d.Spread);
                var hit = Trace(a, eye, dir, g.Range, view, out float t, out bool head);
                if (hit == null) continue;
                any = true;
                float k = t < g.Range*.45f ? 1 : MathF.Max(.55f, 1-(t/g.Range-.45f)*.8f);
                Harm(hit, a, g.Damage*k*Power(a)*(head ? MathF.Min(g.Crit, Rules.CritCap) : 1), g.Index, head);
            }
            if (any) ShotsHit++;
        }

        float Power(Actor a) => a.Kind == Kind.Person ? Rules.Damage : .32f;

        /// <summary>The tick the shooter saw. Never the future and at most 300 ms back.</summary>
        float Seen(Actor a, in Cmd c)
        {
            if (a.Bot) return Tick-1;
            float v = c.View/16f;
            return v > Tick-1 ? Tick-1 : v < Tick-Rewind ? Tick-Rewind : v;
        }

        Actor Trace(Actor a, V3 o, V3 dir, float range, float view, out float t, out bool head)
        {
            Arena.Ray(o, dir, range, out t, out _);
            Actor best = null;
            head = false;
            for (int i = 0; i < Max; i++)
            {
                var v = Slots[i];
                if (v == null || !v.Alive || !Foes(a, v)) continue;
                V3 p = v.At(view, out float h);
                if (!Body(o, dir, p, v.Def.Radius, h, out float at, out bool top) || at >= t) continue;
                t = at;
                best = v;
                head = top;
            }
            return best;
        }

        /// <summary>Ray against an upright cylinder. The upper fifth counts as the head when the ray passes near the middle.</summary>
        public static bool Body(V3 o, V3 d, V3 p, float r, float h, out float t, out bool head)
        {
            t = 0;
            head = false;
            float x = o.X-p.X, z = o.Z-p.Z, a = d.X*d.X+d.Z*d.Z, b = x*d.X+z*d.Z, c = x*x+z*z-r*r;
            float near = 0, far = 1e6f;
            if (a > 1e-8f)
            {
                float q = b*b-a*c;
                if (q < 0) return false;
                q = MathF.Sqrt(q);
                near = (-b-q)/a;
                far = (-b+q)/a;
            }
            else if (c > 0) return false;
            if (MathF.Abs(d.Y) > 1e-7f)
            {
                float y0 = (p.Y-o.Y)/d.Y, y1 = (p.Y+h-o.Y)/d.Y;
                near = MathF.Max(near, MathF.Min(y0, y1));
                far = MathF.Min(far, MathF.Max(y0, y1));
            }
            else if (o.Y < p.Y || o.Y > p.Y+h) return false;
            if (near > far || far < 0) return false;
            t = MathF.Max(0, near);
            if (a > 1e-8f)
            {
                float closest = MathF.Max(t, -b/a), y = o.Y+d.Y*closest-p.Y;
                float off = MathF.Sqrt(MathF.Max(0, x*x+z*z-b*b/a));
                head = h > 1.4f && y > h*.82f && off < r*.62f;
            }
            return true;
        }

        void Swing(Actor a, in Cmd c)
        {
            a.Swings++;
            a.SafeUntil = Math.Min(a.SafeUntil, Tick);
            float view = Seen(a, c), reach = a.Def.Reach+.4f;
            V3 eye = a.Body.Pos+new V3(0, a.Height*.6f, 0), f = V3.Aim(c.YawR, 0);
            Actor best = null;
            float near = reach;
            for (int i = 0; i < Max; i++)
            {
                var v = Slots[i];
                if (v == null || !v.Alive || !Foes(a, v)) continue;
                V3 p = v.At(view, out float h)+new V3(0, h*.5f, 0), d = p-eye;
                float l = d.Length-v.Def.Radius;
                if (l > near || l > .4f && V3.Dot(d, f) < d.Length*.45f || !Arena.Sight(eye, p)) continue;
                near = l;
                best = v;
            }
            if (best == null) return;
            float damage = a.Kind == Kind.Person ? Catalog.Get("tideblade").A : a.Def.Damage;
            bool blade = a.Body.Gun == Tables.Blade;
            Harm(best, a, blade ? 140 : damage*(a.Kind == Kind.Person ? Rules.Damage : 1), Tables.Blade, false);
        }

        void Launch(Actor a, NetGun g, V3 eye, V3 dir)
        {
            for (int i = 0; i < shells.Length; i++)
            {
                if (shells[i].On) continue;
                shells[i] = new Shell { On = true, P = eye, V = dir*g.Speed, Gun = g.Index, Life = 240, Owner = a };
                return;
            }
        }

        void Fly()
        {
            for (int i = 0; i < shells.Length; i++)
            {
                if (!shells[i].On) continue;
                ref Shell s = ref shells[i];
                float len = s.V.Length*Dt;
                V3 dir = s.V.Unit;
                var hit = Trace(s.Owner, s.P, dir, len, Tick-1, out float t, out _);
                bool wall = t < len && hit == null;
                s.P = s.P+dir*t;
                if (hit == null && !wall && --s.Life > 0) continue;
                s.On = false;
                Explode(s.P-dir*.1f, s.Owner, hit, s.Gun);
            }
        }

        void Explode(V3 at, Actor by, Actor direct, int gun)
        {
            var g = Tables.Guns[gun];
            watch.Blast(at, g.Blast);
            for (int i = 0; i < Max; i++)
            {
                var v = Slots[i];
                if (v == null || !v.Alive || v != by && !Foes(by, v)) continue;
                V3 c = v.Body.Pos+new V3(0, v.Height*.5f, 0);
                float d = MathF.Max(0, (c-at).Length-v.Def.Radius);
                if (v != direct && (d > g.Blast || !Arena.Sight(at, c))) continue;
                float k = v == direct ? 1 : 1-.75f*d/g.Blast;
                if (v != by) ShotsHit++;
                Harm(v, by, g.Damage*k*(v == by ? .4f : Power(by)), gun, false);
            }
        }

        // ---- bots
        void Survey()
        {
            seenCount = 0;
            for (int i = 0; i < Max; i++)
            {
                var a = Slots[i];
                if (a != null) seen[seenCount++] = new Seen { Id = i, Alive = a.Alive && Tick >= a.SafeUntil, Team = a.Team, Pos = a.Body.Pos, Height = a.Height };
            }
        }

        void Decide(Actor a)
        {
            if (!a.Alive) return;
            bool goal = Mode.Id == "dom" && Goal(a, out a.Goal);
            var c = a.Brain.Think(a.Body, a.Id, a.Team, Mode.Teams != 0, a.Def, seen, seenCount, goal, a.Goal);
            c.Seq = ++a.LastSeq;
            Act(a, c, c.Seq);
        }

        bool Goal(Actor a, out V3 goal) => ZoneFor(Arena, Board, a.Team, a.Id, a.Body.Pos, out goal);

        /// <summary>The zone a player of a team should walk to. Spreads a team over the zones.</summary>
        public static bool ZoneFor(Arena arena, in Board board, int team, int id, V3 from, out V3 goal)
        {
            goal = default;
            float best = 1e9f;
            for (int i = 0; i < arena.Zones.Count; i++)
            {
                bool mine = board.Owner(i) == team;
                float s = (arena.Zones[i].P-from).Length+(mine ? 45 : 0)+((id/2+i)%3)*14;
                if (s >= best) continue;
                best = s;
                goal = arena.Zones[i].P;
            }
            return best < 1e9f;
        }

        // ---- domination
        void Hold()
        {
            var zones = Arena.Zones;
            for (int i = 0; i < zones.Count && i < 3; i++)
            {
                int a = 0, b = 0;
                foreach (var p in Slots)
                {
                    if (p == null || !p.Alive) continue;
                    V3 d = p.Body.Pos-zones[i].P;
                    if (d.Flat > zones[i].R || MathF.Abs(d.Y) > 3) continue;
                    if (p.Team == 0) a++;
                    else b++;
                }
                Capture(i, a, b);
                Board.SetZone(i, owners[i], hold[i]);
            }
            zoneClock += Dt;
            if (zoneClock < 2) return;
            zoneClock -= 2;
            int pa = 0, pb = 0;
            for (int i = 0; i < 3; i++)
            {
                if (owners[i] == 0) pa++;
                if (owners[i] == 1) pb++;
            }
            // Both scores change together, so that neither side profits from being counted first.
            Board.ScoreA = (ushort)(Board.ScoreA+pa);
            Board.ScoreB = (ushort)(Board.ScoreB+pb);
            bool full = Board.ScoreA >= Limit || Board.ScoreB >= Limit;
            if ((full || Board.Phase == Phase.Overtime) && Leader(out int l)) Finish(l, false);
        }

        void Capture(int i, int a, int b)
        {
            if (a > 0 && b > 0) return;
            int team = a > 0 ? 0 : b > 0 ? 1 : -1, n = Math.Min(3, a+b);
            if (team < 0 || team == owners[i])
            {
                hold[i] = MathF.Max(0, hold[i]-Dt*.4f);
                return;
            }
            if (takers[i] != team)
            {
                takers[i] = team;
                hold[i] = 0;
            }
            hold[i] += Dt*(.18f+.07f*n);
            if (hold[i] < 1) return;
            hold[i] = 0;
            owners[i] = team;
            foreach (var p in Slots) if (p != null && p.Alive && p.Team == team && (p.Body.Pos-Arena.Zones[i].P).Flat < Arena.Zones[i].R) p.Score += 2;
            watch.Said(team == 0 ? "Team Coral took zone {0}" : "Team Teal took zone {0}", Arena.Zones[i].Name);
        }

        // ---- waves
        void Waves()
        {
            int foes = 0, up = 0, people = 0;
            foreach (var a in Slots)
            {
                if (a == null) continue;
                if (a.Kind != Kind.Person)
                {
                    if (a.Alive) foes++;
                    else if (Tick-a.HurtAt > 60) Remove(a);
                    continue;
                }
                people++;
                if (a.Alive) up++;
            }
            Board.Foes = (byte)Math.Min(255, foes+spawnLeft);
            if (people > 0 && up == 0)
            {
                Finish(-1, false);
                return;
            }
            if (foes+spawnLeft == 0)
            {
                Rest();
                return;
            }
            if (spawnLeft > 0 && foes < 10 && Tick >= spawnNext)
            {
                spawnNext = Tick+28;
                Arrive();
            }
        }

        void Rest()
        {
            if (restUntil == 0)
            {
                if (Board.Wave >= Limit)
                {
                    Finish(0, false);
                    return;
                }
                restUntil = Tick+(Board.Wave == 0 ? 2 : 6)*Tables.Rate;
                foreach (var a in Slots)
                {
                    if (a == null || a.Kind != Kind.Person) continue;
                    if (!a.Alive) Spawn(a);
                    else a.Health = Rules.Health;
                }
                return;
            }
            if (Tick < restUntil) return;
            restUntil = 0;
            Board.Wave++;
            int people = Math.Max(1, Count(0));
            spawnLeft = 3+Board.Wave*2+people*2;
            watch.Said("Wave {0}", Board.Wave.ToString());
        }

        void Arrive()
        {
            spawnLeft--;
            names++;
            var kind = Board.Wave >= 3 && names%9 == 0 ? Kind.Brute : Board.Wave >= 2 && names%3 == 0 ? Kind.Lancer : Kind.Skitter;
            var a = Add(Tables.Kinds[(int)kind].Name, true, 1, kind);
            if (a != null) Spawn(a);
        }
    }
}
