using System;

namespace Nexus.Net
{
    /// <summary>What a computer player may know about somebody else.</summary>
    public struct Seen
    {
        public int Id;
        public bool Alive;
        public byte Team;
        public V3 Pos;
        public float Height;
    }

    /// <summary>
    /// Plays by producing the same input as a person. Used for the bots of the server and for automatic test clients.
    /// It gets positions through walls only as a rough goal to walk to and shoots only at what it can see.
    /// </summary>
    public sealed class Brain
    {
        public float Skill;
        readonly Arena arena;
        readonly Finder finder;
        readonly Random random;
        readonly int[] path = new int[96];
        int count, next, target = -1, clock, sight, strafe = 1, strafeEnd, repath, jumpAgain, burst;
        float yaw, pitch, errYaw, errPitch;
        bool visible;
        V3 last;
        int lastAt, trapped;

        public int Target => visible ? target : -1;

        public Brain(Arena a, Finder f, int seed, float skill)
        {
            arena = a;
            finder = f;
            random = new Random(seed);
            Skill = skill;
        }

        public void Reset(float facing)
        {
            count = 0;
            target = -1;
            visible = false;
            yaw = facing;
            pitch = 0;
        }

        static float Wrap(float a)
        {
            while (a > MathF.PI) a -= 2*MathF.PI;
            while (a < -MathF.PI) a += 2*MathF.PI;
            return a;
        }

        /// <summary>One tick of thought. The goal is where to go while nobody is in sight.</summary>
        public Cmd Think(in Pawn me, int id, byte team, bool teams, KindDef kind, Seen[] all, int n, bool hasGoal, V3 goal)
        {
            clock++;
            var c = new Cmd { Slot = me.Slot };
            V3 eye = Mover.EyeOf(me, kind);
            if (clock%8 == id%8) Look(eye, id, team, teams, all, n);
            int t = Find(all, n, target);
            if (t < 0 || !all[t].Alive) visible = false;
            bool melee = kind.Reach > 0 && kind.Gun == null && kind.Points > 0;
            V3 at = t >= 0 ? all[t].Pos : default;
            float far = t >= 0 ? (at-me.Pos).Length : 999;
            if (visible && t >= 0) Aim(ref c, me, eye, all[t], far, melee);
            else Relax(ref c, me);
            if (visible && !melee && far < 26 && kind.Points == 0) Dance(ref c, me, far);
            else if (visible && kind.Points > 0 && !melee && far < 16) Dance(ref c, me, far);
            else
            {
                V3 to = visible || !hasGoal && t >= 0 ? at : hasGoal ? goal : me.Pos;
                bool rest = hasGoal && !visible && (goal-me.Pos).Flat < 2.2f && MathF.Abs(goal.Y-me.Pos.Y) < 2;
                if (!rest) Travel(ref c, me, to, kind);
            }
            return c;
        }

        static int Find(Seen[] all, int n, int id)
        {
            for (int i = 0; i < n; i++) if (all[i].Id == id) return i;
            return -1;
        }

        void Look(V3 eye, int id, byte team, bool teams, Seen[] all, int n)
        {
            float best = 1e9f;
            int pick = -1;
            bool see = false;
            for (int i = 0; i < n; i++)
            {
                if (!all[i].Alive || all[i].Id == id || teams && all[i].Team == team) continue;
                float d = (all[i].Pos-eye).Length;
                bool clear = d < 70 && arena.Sight(eye, all[i].Pos+new V3(0, all[i].Height*.7f, 0));
                float score = d+(clear ? 0 : 200)-(all[i].Id == target ? 6 : 0);
                if (score >= best) continue;
                best = score;
                pick = all[i].Id;
                see = clear;
            }
            if (see && (!visible || pick != target))
            {
                sight = clock;
                Error(1.6f);
            }
            target = pick;
            visible = see;
        }

        void Error(float k)
        {
            float e = (1-Skill)*.075f*k+.004f;
            errYaw = ((float)random.NextDouble()*2-1)*e;
            errPitch = ((float)random.NextDouble()*2-1)*e*.6f;
        }

        void Aim(ref Cmd c, in Pawn me, V3 eye, in Seen s, float far, bool melee)
        {
            if (clock%18 == 0) Error(1);
            V3 d = s.Pos+new V3(0, s.Height*.68f, 0)-eye;
            float wantYaw = MathF.Atan2(d.X, d.Z)+errYaw, wantPitch = MathF.Atan2(d.Y, d.Flat)+errPitch;
            float turn = .10f+Skill*.12f, dy = Wrap(wantYaw-yaw);
            yaw += dy*turn+Math.Sign(dy)*MathF.Min(MathF.Abs(dy), .012f);
            pitch += (wantPitch-pitch)*turn*1.4f;
            c.Look(yaw, pitch);
            if (melee)
            {
                if (far < 2.4f) c.Keys |= Keys.Melee;
                return;
            }
            Choose(ref c, me, far);
            int gun = me.GunAt(c.Slot);
            if (gun == Tables.Blade)
            {
                if (far < 2.6f) c.Keys |= Keys.Fire;
                return;
            }
            bool ready = clock-sight > 34-(int)(Skill*22);
            float tolerance = MathF.Atan2(.55f, far)+.02f;
            bool on = MathF.Abs(Wrap(wantYaw-yaw)) < tolerance && far < Tables.Guns[gun].Range*.9f;
            if (far > 18 && on) c.Keys |= Keys.Aim;
            if (--burst < -14) burst = 26+random.Next(20);
            if (ready && on && burst > 0) c.Keys |= Keys.Fire;
        }

        /// <summary>Shotgun close, rifle otherwise. In Gun Game there is only one slot.</summary>
        void Choose(ref Cmd c, in Pawn me, float far)
        {
            if (clock%30 != 0) return;
            int best = me.Slot;
            float value = -1;
            for (int i = 0; i < 4; i++)
            {
                if (me.AmmoAt(i) == 255 || me.GunAt(i) == Tables.Blade) continue;
                var g = Tables.Guns[me.GunAt(i)];
                float v = far > g.Range*.8f ? 0 : g.Damage*g.Pellets*60/g.Every*(far > 12 ? MathF.Min(1, .035f/(g.Spread*(g.Pellets > 1 ? 2 : 1)+.02f)) : 1);
                if (g.Blast > 0) v = far > 9 ? v*.7f : 0;
                if (me.AmmoAt(i) == 0) v *= .2f;
                if (v <= value) continue;
                value = v;
                best = i;
            }
            c.Slot = (byte)best;
        }

        void Relax(ref Cmd c, in Pawn me)
        {
            pitch *= .92f;
            c.Look(yaw, pitch);
            int gun = me.Gun;
            if (gun != Tables.Blade && me.Reload == 0 && me.Rounds*2 < Tables.Guns[gun].Mag && clock%40 == 0) c.Keys |= Keys.Reload;
        }

        void Dance(ref Cmd c, in Pawn me, float far)
        {
            if (clock > strafeEnd)
            {
                strafe = random.Next(3)-1;
                strafeEnd = clock+25+random.Next(50);
                if (random.NextDouble() < .16) c.Keys |= Keys.Jump;
                if (random.NextDouble() < .10) c.Keys |= Keys.Dash;
            }
            bool blade = me.Gun == Tables.Blade;
            c.Move(strafe, blade ? 1 : far > 17 ? .8f : far < 6 ? -.7f : .15f);
            if (blade) c.Keys |= Keys.Sprint;
            Stuck(ref c, me);
        }

        void Stuck(ref Cmd c, in Pawn me)
        {
            if (clock-lastAt < 45) return;
            bool still = (me.Pos-last).Flat < .7f;
            trapped = still ? trapped+1 : 0;
            last = me.Pos;
            lastAt = clock;
            if (!still) return;
            c.Keys |= Keys.Jump;
            strafe = random.Next(2)*2-1;
            count = 0;
            repath = 0;
        }

        void Travel(ref Cmd c, in Pawn me, V3 to, KindDef kind)
        {
            V3 flat = to-me.Pos;
            if (flat.Flat < 2.5f && MathF.Abs(flat.Y) < 1.2f)
            {
                Go(ref c, flat, me, false);
                return;
            }
            if (clock >= repath || next >= count)
            {
                repath = clock+50+random.Next(40);
                count = finder.Find(finder.Nav.Nearest(me.Pos), finder.Nav.Nearest(to), path);
                next = count > 1 ? 1 : 0;
            }
            if (next >= count)
            {
                Go(ref c, flat, me, false);
                Stuck(ref c, me);
                return;
            }
            V3 p = finder.Nav.Points[path[next]], d = p-me.Pos;
            if (d.Flat < .8f && MathF.Abs(d.Y) < 1.3f && ++next < count)
            {
                p = finder.Nav.Points[path[next]];
                d = p-me.Pos;
            }
            bool up = d.Y > .55f && d.Flat < 2.4f && !OnSlope(me, p);
            Go(ref c, d, me, up);
            if (!up && d.Flat > 3 && kind.Points == 0) c.Keys |= Keys.Sprint;
            Stuck(ref c, me);
        }

        bool OnSlope(in Pawn me, V3 p)
        {
            float x = (me.Pos.X+p.X)/2, z = (me.Pos.Z+p.Z)/2, y = arena.Floor(x, z, .05f, me.Pos.Y+1.2f);
            return MathF.Abs(y-(me.Pos.Y+p.Y)/2) < .45f;
        }

        /// <summary>Walk in a world direction, whatever way the eyes look.</summary>
        void Go(ref Cmd c, V3 d, in Pawn me, bool jump)
        {
            float l = d.Flat;
            if (l < .05f) return;
            float dir = MathF.Atan2(d.X, d.Z);
            if (!visible)
            {
                yaw += Wrap(dir-yaw)*.16f;
                c.Look(yaw, pitch);
            }
            float rel = Wrap(dir-c.YawR);
            c.Move(MathF.Sin(rel), MathF.Cos(rel));
            if (!jump) return;
            if (me.Grounded)
            {
                if (clock%6 == 0) c.Keys |= Keys.Jump;
                jumpAgain = clock+16;
            }
            else if (clock == jumpAgain) c.Keys |= Keys.Jump;
        }
    }
}
