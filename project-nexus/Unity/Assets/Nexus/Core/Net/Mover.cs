using System;

namespace Nexus.Net
{
    [Flags]
    public enum Keys : ushort { None, Jump = 1, Dash = 2, Slide = 4, Fire = 8, Aim = 16, Reload = 32, Sprint = 64, Melee = 128 }

    /// <summary>Input of one tick. Everything is an integer, so both sides compute with the same numbers.</summary>
    public struct Cmd
    {
        public uint Seq;
        /// <summary>Server tick the player saw when acting, times 16. Used for lag compensation.</summary>
        public int View;
        public sbyte X, Z;
        public ushort Yaw;
        public short Pitch;
        public Keys Keys;
        public byte Slot;

        public const float YawUnit = 2*MathF.PI/65536, PitchUnit = MathF.PI/2/32000;
        public float YawR => Yaw*YawUnit;
        public float PitchR => Pitch*PitchUnit;

        public void Look(float yaw, float pitch)
        {
            float turns = yaw/(2*MathF.PI);
            turns -= MathF.Floor(turns);
            Yaw = (ushort)(int)(turns*65536);
            float p = pitch < -1.5f ? -1.5f : pitch > 1.5f ? 1.5f : pitch;
            Pitch = (short)(p/PitchUnit);
        }

        public void Move(float x, float z)
        {
            X = (sbyte)(Math.Max(-1, Math.Min(1, x))*127);
            Z = (sbyte)(Math.Max(-1, Math.Min(1, z))*127);
        }
    }

    /// <summary>Everything the shared rules know about one body. A plain value, so prediction can store and replay it.</summary>
    public struct Pawn
    {
        public V3 Pos, Vel;
        public ushort Yaw;
        public short Pitch;
        public bool Grounded, Sliding;
        public byte AirLeft, Coyote, DashTime, Dashes, SlideTime, SlideWait, Fuel;
        public ushort DashWait;
        public sbyte DashX, DashZ;
        public Keys Held;
        // guns
        public byte Slot, Cool, Reload, Swap, Swing, Bloom;
        public uint Guns, Ammo;

        public int GunAt(int slot) => (int)(Guns >> slot*4) & 15;
        public int Gun => GunAt(Slot);
        public int AmmoAt(int slot) => (int)(Ammo >> slot*8) & 255;
        public int Rounds => AmmoAt(Slot);

        public void SetGun(int slot, int gun, int rounds)
        {
            Guns = Guns & ~(15u << slot*4) | (uint)gun << slot*4;
            SetAmmo(slot, rounds);
        }

        public void SetAmmo(int slot, int n) => Ammo = Ammo & ~(255u << slot*8) | (uint)n << slot*8;
    }

    /// <summary>What a step wants the world to do. The server resolves it, the client only shows it.</summary>
    public struct Deed
    {
        public bool Fired, Swung, Jumped, Dashed, Landed, Reloading;
        public int Gun;
        public float Spread, Fall;
    }

    /// <summary>One tick of movement and gun handling. Runs on the server and, for prediction, on the client. No randomness, no time, no allocation.</summary>
    public static class Mover
    {
        public const float Radius = .42f, Tall = 1.8f, Low = 1.1f, Eye = 1.55f, EyeLow = .85f;
        const float Dt = Tables.Dt;
        const int SlideTicks = 40;

        public static float Height(in Pawn p, KindDef kind) => p.Sliding ? Low : kind.Height;
        public static V3 EyeOf(in Pawn p, KindDef kind) => p.Pos+new V3(0, p.Sliding ? EyeLow : kind.Height*.86f, 0);

        /// <summary>A fresh body for a spawn.</summary>
        public static Pawn Make(RuleSet r, V3 at, float yaw)
        {
            var c = new Cmd();
            c.Look(yaw, 0);
            var p = new Pawn { Pos = at, Yaw = c.Yaw, Grounded = true, AirLeft = (byte)r.AirJumps, Dashes = (byte)r.Dashes, Fuel = (byte)r.HoverFuel };
            for (int i = 0; i < r.Loadout.Length && i < 4; i++)
            {
                var g = Tables.Gun(r.Loadout[i]);
                p.SetGun(i, g.Index, g.Mag);
            }
            return p;
        }

        public static void Step(ref Pawn p, in Cmd c, Arena a, RuleSet r, KindDef kind, ref Deed o)
        {
            Keys down = c.Keys & ~p.Held;
            p.Held = c.Keys;
            p.Yaw = c.Yaw;
            p.Pitch = c.Pitch;
            Handle(ref p, c, down, r, ref o);
            Walk(ref p, c, down, a, r, kind, ref o);
        }

        // ---- movement
        static void Walk(ref Pawn p, in Cmd c, Keys down, Arena a, RuleSet r, KindDef kind, ref Deed o)
        {
            float sin = MathF.Sin(c.YawR), cos = MathF.Cos(c.YawR), mx = c.X/127f, mz = c.Z/127f, m = MathF.Sqrt(mx*mx+mz*mz);
            if (m > 1)
            {
                mx /= m;
                mz /= m;
            }
            float wx = mx*cos+mz*sin, wz = mz*cos-mx*sin;
            bool aim = (c.Keys & Keys.Aim) != 0, sprint = (c.Keys & Keys.Sprint) != 0 && !aim && c.Z > 60 && p.Reload == 0;
            float speed = (aim ? r.Aim : sprint ? r.Sprint : r.Walk)*kind.Speed;

            if (p.DashWait > 0 && --p.DashWait == 0 && ++p.Dashes < r.Dashes) p.DashWait = (ushort)r.DashWait;
            if (p.SlideWait > 0) p.SlideWait--;
            Glide(ref p, down, r, wx, wz, m, a, ref o);
            if (p.DashTime > 0)
            {
                p.DashTime--;
                float k = p.DashTime > 0 ? r.DashSpeed : r.Sprint;
                p.Vel = new V3(p.DashX/127f*k, 0, p.DashZ/127f*k);
            }
            else if (p.SlideTime > 0)
            {
                p.SlideTime--;
                float k = 1-.9f*Dt;
                p.Vel.X = p.Vel.X*k+wx*2*Dt;
                p.Vel.Z = p.Vel.Z*k+wz*2*Dt;
            }
            else Steer(ref p, wx*speed, wz*speed, p.Grounded ? m > .05f ? 62 : 48 : 20, r);

            Rise(ref p, c, down, r, ref o);
            Collide(ref p, a, r, kind, ref o);
        }

        static void Glide(ref Pawn p, Keys down, RuleSet r, float wx, float wz, float m, Arena a, ref Deed o)
        {
            if ((down & Keys.Dash) != 0 && p.Dashes > 0 && p.DashTime == 0)
            {
                float dx = wx, dz = wz;
                if (m < .1f)
                {
                    dx = MathF.Sin(p.Yaw*Cmd.YawUnit);
                    dz = MathF.Cos(p.Yaw*Cmd.YawUnit);
                }
                float l = MathF.Sqrt(dx*dx+dz*dz);
                p.DashX = (sbyte)(dx/l*127);
                p.DashZ = (sbyte)(dz/l*127);
                p.DashTime = (byte)r.DashTicks;
                p.Dashes--;
                if (p.DashWait == 0) p.DashWait = (ushort)r.DashWait;
                p.SlideTime = 0;
                o.Dashed = true;
            }
            float fast = p.Vel.Flat;
            if ((down & Keys.Slide) != 0 && p.Grounded && p.SlideWait == 0 && p.DashTime == 0 && fast > r.Walk*.8f)
            {
                float k = MathF.Max(1, r.SlideSpeed/fast);
                p.Vel.X *= k;
                p.Vel.Z *= k;
                p.SlideTime = SlideTicks;
                p.SlideWait = SlideTicks+25;
            }
            bool low = p.SlideTime > 0;
            // Stay low while there is no room to stand up.
            if (!low && p.Sliding && !a.Free(p.Pos.X, p.Pos.Y, p.Pos.Z, Radius, Tall)) low = true;
            p.Sliding = low;
        }

        static void Steer(ref Pawn p, float wx, float wz, float accel, RuleSet r)
        {
            float dx = wx-p.Vel.X, dz = wz-p.Vel.Z, l = MathF.Sqrt(dx*dx+dz*dz), most = accel*Dt;
            if (!p.Grounded && wx*wx+wz*wz < .01f) most *= .15f;
            float k = l <= most ? 1 : most/l;
            p.Vel.X += dx*k;
            p.Vel.Z += dz*k;
        }

        static void Rise(ref Pawn p, in Cmd c, Keys down, RuleSet r, ref Deed o)
        {
            if (p.DashTime > 0) return;
            if (p.Grounded) p.Coyote = 6;
            else if (p.Coyote > 0) p.Coyote--;
            bool hover = false;
            if ((down & Keys.Jump) != 0)
            {
                if (p.Coyote > 0) Leap(ref p, r.Jump, ref o);
                else if (p.AirLeft > 0)
                {
                    p.AirLeft--;
                    Leap(ref p, r.Jump*.95f, ref o);
                }
            }
            else if ((c.Keys & Keys.Jump) != 0 && !p.Grounded && p.Fuel > 0 && p.Vel.Y < r.HoverUp && r.HoverFuel > 0)
            {
                p.Fuel--;
                hover = true;
                p.Vel.Y = MathF.Min(r.HoverUp, p.Vel.Y+34*Dt);
            }
            if (!hover && !p.Grounded) p.Vel.Y = MathF.Max(-32, p.Vel.Y-r.Gravity*Dt);
        }

        static void Leap(ref Pawn p, float speed, ref Deed o)
        {
            p.Vel.Y = speed;
            p.Grounded = false;
            p.Coyote = 0;
            p.SlideTime = 0;
            o.Jumped = true;
        }

        static void Collide(ref Pawn p, Arena a, RuleSet r, KindDef kind, ref Deed o)
        {
            float height = Height(p, kind), rad = MathF.Min(kind.Radius, .9f);
            if (a.Slide(ref p.Pos, p.Vel.X*Dt, true, rad, height)) p.Vel.X = 0;
            if (a.Slide(ref p.Pos, p.Vel.Z*Dt, false, rad, height)) p.Vel.Z = 0;
            bool was = p.Grounded;
            float y = p.Pos.Y+p.Vel.Y*Dt, floor = a.Floor(p.Pos.X, p.Pos.Z, rad, p.Pos.Y+Arena.Step);
            if (p.Vel.Y > 0)
            {
                float top = a.Ceiling(p.Pos.X, p.Pos.Y, p.Pos.Z, rad)-height;
                if (y > top)
                {
                    y = MathF.Max(p.Pos.Y, top);
                    p.Vel.Y = 0;
                }
            }
            // A walking body follows slopes and steps downwards instead of hopping.
            bool land = p.Vel.Y <= 0 && (y <= floor || was && p.DashTime == 0 && floor > p.Pos.Y-Arena.Step);
            if (land)
            {
                if (!was)
                {
                    o.Landed = true;
                    o.Fall = -p.Vel.Y;
                }
                y = floor;
                p.Vel.Y = 0;
                p.AirLeft = (byte)r.AirJumps;
                if (p.Fuel < r.HoverFuel) p.Fuel++;
            }
            else if (y < floor) y = floor;
            p.Grounded = land;
            p.Pos.Y = y;
            if (land) Launch(ref p, a, ref o);
            p.Pos.X = MathF.Max(-a.HalfX, MathF.Min(a.HalfX, p.Pos.X));
            p.Pos.Z = MathF.Max(-a.HalfZ, MathF.Min(a.HalfZ, p.Pos.Z));
        }

        static void Launch(ref Pawn p, Arena a, ref Deed o)
        {
            var pads = a.Pads;
            for (int i = 0; i < pads.Count; i++)
            {
                V3 d = p.Pos-pads[i].P;
                if (d.X*d.X+d.Z*d.Z > pads[i].R*pads[i].R || MathF.Abs(d.Y) > .6f) continue;
                Leap(ref p, pads[i].Up, ref o);
            }
        }

        // ---- guns
        static void Handle(ref Pawn p, in Cmd c, Keys down, RuleSet r, ref Deed o)
        {
            if (p.Cool > 0) p.Cool--;
            if (p.Swap > 0) p.Swap--;
            if (p.Swing > 0) p.Swing--;
            if (p.Bloom > 0 && (p.Bloom -= (byte)Math.Min((int)p.Bloom, 3)) < 3) p.Bloom = 0;
            if (c.Slot != p.Slot && c.Slot < 4 && p.AmmoAt(c.Slot) != 255)
            {
                p.Slot = c.Slot;
                p.Swap = 14;
                p.Reload = 0;
            }
            if ((down & Keys.Melee) != 0 && p.Swing == 0)
            {
                p.Swing = 42;
                p.Reload = 0;
                o.Swung = true;
            }
            int index = p.Gun;
            if (index == Tables.Blade)
            {
                if ((c.Keys & Keys.Fire) != 0 && p.Swing == 0)
                {
                    p.Swing = 36;
                    o.Swung = true;
                }
                return;
            }
            var g = Tables.Guns[index < Tables.Guns.Length ? index : 0];
            if (p.Reload > 0)
            {
                if (--p.Reload == 0) p.SetAmmo(p.Slot, g.Mag);
                return;
            }
            bool pull = (g.Auto ? c.Keys : down) != 0 && ((g.Auto ? c.Keys : down) & Keys.Fire) != 0;
            // A held trigger also repeats a semi-automatic gun, a little slower than quick fingers.
            if (!g.Auto && (c.Keys & Keys.Fire) != 0 && p.Cool == 0) pull = true;
            bool ready = p.Cool == 0 && p.Swap == 0 && p.Swing < 24 && p.DashTime == 0;
            if (pull && ready && p.Rounds > 0)
            {
                p.SetAmmo(p.Slot, p.Rounds-1);
                p.Cool = (byte)g.Every;
                float move = MathF.Min(1, p.Vel.Flat/8)*r.MoveSpread;
                bool aim = (c.Keys & Keys.Aim) != 0;
                o.Fired = true;
                o.Gun = index;
                o.Spread = g.Spread*(aim ? .45f : 1.1f+move)*(p.Grounded ? 1 : 1+.5f*r.MoveSpread)+p.Bloom*.00025f;
                p.Bloom = (byte)Math.Min(120, p.Bloom+14);
            }
            else if (((down & Keys.Reload) != 0 || p.Rounds == 0 && p.Cool == 0) && p.Rounds < g.Mag && p.Swap == 0)
            {
                p.Reload = (byte)g.Reload;
                o.Reloading = true;
            }
        }

        /// <summary>Direction of one pellet. Both sides get the same one from the input number.</summary>
        public static V3 Pellet(in Pawn p, uint seq, int pellet, float spread)
        {
            float yaw = p.Yaw*Cmd.YawUnit, pitch = p.Pitch*Cmd.PitchUnit;
            uint h = (seq*2654435761u)^((uint)(pellet+1)*2246822519u);
            h ^= h >> 15;
            h *= 3266489917u;
            h ^= h >> 13;
            float angle = (h & 0xFFFF)/65536f*2*MathF.PI, off = MathF.Sqrt((h >> 16)/65536f)*spread;
            V3 f = V3.Aim(yaw, pitch), right = new V3(MathF.Cos(yaw), 0, -MathF.Sin(yaw)), up = V3.Aim(yaw, pitch+MathF.PI/2);
            return (f+right*(MathF.Cos(angle)*off)+up*(MathF.Sin(angle)*off)).Unit;
        }
    }
}
