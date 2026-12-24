using System.Collections.Generic;

namespace Nexus
{
    /// <summary>One family of bodies: how such a body moves and how the camera stands behind it. A form copies it and changes what is its own.</summary>
    public sealed class MoveProfile
    {
        public string Id, Name;
        public WeightClass Weight = WeightClass.Medium;
        public MoveDef Move = new MoveDef();
        public CameraDef Camera = new CameraDef();
    }

    /// <summary>
    /// Starting values for the families of forms. They are numbers that fit together, not finished forms: every one is checked for a jump, a way to stop and
    /// an order of weight (MotionTests), but nobody has played most of them yet.
    /// </summary>
    public static class MoveProfiles
    {
        static readonly Dictionary<string, MoveProfile> all = new Dictionary<string, MoveProfile>();
        public static IEnumerable<MoveProfile> All => all.Values;
        /// <summary>A copy of the numbers, so that a form can change them. Unknown names give the normal person.</summary>
        public static MoveDef Move(string id) => (all.TryGetValue(id ?? "", out var p) ? p : all["person"]).Move.Copy();
        public static CameraDef Camera(string id) => (all.TryGetValue(id ?? "", out var p) ? p : all["person"]).Camera.Copy();
        public static bool Has(string id) => id != null && all.ContainsKey(id);

        static void Add(string id, string name, WeightClass w, MoveDef m, CameraDef c = null) => all[id] = new MoveProfile { Id = id, Name = name, Weight = w, Move = m, Camera = c ?? new CameraDef() };

        static MoveProfiles()
        {
            Add("person", "Normal person", WeightClass.Light, new MoveDef());
            Add("light", "Light fighter", WeightClass.Light, new MoveDef { Run = 5.8f, Sprint = 9.6f, Push = 66, PushTop = 28, Brake = 50, BrakeTop = 30, Turnabout = 80, Steer = 13, SteerTop = 7, Turn = 15, Jump = 8.6f, AirJump = 7.8f, AirSpeed = 6.5f, AirPush = 24, DashSpeed = 15, DashTime = .26f, DashWait = .5f, WallRun = 9, Slide = 12, Hurt = 28 });
            Add("fighter", "Heavy fighter", WeightClass.Heavy, new MoveDef { Run = 4.8f, Sprint = 7.8f, Push = 40, PushTop = 17, Brake = 34, BrakeTop = 20, Turnabout = 50, Steer = 8, SteerTop = 4.2f, Turn = 10, TurnMost = 560, Jump = 7.2f, AirJump = 6.4f, AirPush = 14, Fall = 1.25f, DashSpeed = 10, DashTime = .34f, DashWait = .85f, Climb = .52f, Vault = .36f, Hard = 11, Keep = .85f, Roll = 6.5f, Thud = 1.3f, Hurt = 27 }, new CameraDef { Distance = 3.4f, Side = .52f });
            Add("acrobat", "Acrobat", WeightClass.Light, new MoveDef { Run = 5.8f, Sprint = 9.8f, Push = 70, PushTop = 30, Brake = 54, BrakeTop = 34, Turnabout = 88, Steer = 14, SteerTop = 8, Turn = 17, TurnMost = 1100, Jump = 9.2f, AirJump = 8.6f, AirJumps = 2, Hang = .66f, AirSpeed = 7.5f, AirPush = 30, AirDrag = 4, Coyote = .16f, DashSpeed = 15, DashTime = .26f, DashWait = .45f, WallRun = 10, WallTime = 2.2f, WallJump = 9.5f, WallOut = 9, Climb = .32f, Vault = .22f, Hard = 16, Roll = 9, Hurt = 34, Thud = .7f });
            Add("runner", "Sprinter", WeightClass.Light, new MoveDef { Run = 7.2f, Sprint = 15, Push = 60, PushTop = 20, Brake = 48, BrakeTop = 32, Turnabout = 74, Steer = 11, SteerTop = 4.6f, Turn = 15, Jump = 8.4f, AirSpeed = 8, AirPush = 18, Slide = 17, SlideTime = 1, DashSpeed = 22, DashTime = .2f, DashWait = .5f, WallRun = 12, Hurt = 28 }, new CameraDef { Distance = 3.5f });
            Add("flyer", "Flyer", WeightClass.Light, With(MoveDef.Halcyon(), m => { m.Fly = 25; m.Boost = 56; m.BoostMost = 88; m.FlyPush = 4.2f; m.BoostPush = 2.7f; m.FlyStop = 3.4f; m.TurnFly = 8; m.Bank = 2.1f; m.Run = 5.6f; m.Sprint = 9.6f; }), new CameraDef { Distance = 3.6f, FlyDistance = 4.6f, FlyMore = 2.6f });
            Add("exo", "Heavy exosuit", WeightClass.Heavy, MoveDef.Basalt(), CameraDef.Heavy());
            Add("robot", "Robot", WeightClass.Medium, new MoveDef { Run = 5.4f, Sprint = 9.4f, Push = 44, PushTop = 30, Brake = 44, BrakeTop = 40, Turnabout = 60, Steer = 8, SteerTop = 5, Turn = 9, TurnMost = 360, Jump = 8.4f, AirJump = 7.6f, Rise = 1, Fall = 1.2f, AirPush = 12, AirDrag = 1, DashSpeed = 24, DashTime = .2f, DashWait = .6f, DashCost = 8, Roll = 0, Hard = 14, Keep = .9f, Hurt = 0, Thud = 1.3f });
            Add("mage", "Mage", WeightClass.Light, new MoveDef { Run = 4.6f, Sprint = 7.4f, Push = 42, PushTop = 22, Brake = 34, BrakeTop = 24, Turn = 11, Jump = 7.4f, AirJump = 7.4f, Hang = .56f, Fall = .74f, FallMost = 22, AirSpeed = 6, AirPush = 16, DashSpeed = 26, DashTime = .16f, DashWait = .9f, DashCost = 8, DashOut = 5, Roll = 0, Keep = 1, Hard = 18, Hurt = 0, Thud = .5f });
            Add("knight", "Knight", WeightClass.Heavy, new MoveDef { Run = 4.6f, Sprint = 7.2f, Crouch = 2, Aim = 3, Push = 34, PushTop = 14, Brake = 28, BrakeTop = 17, Turnabout = 40, Steer = 6.5f, SteerTop = 3.8f, Skid = 7, Turn = 8.5f, TurnMost = 420, Jump = 6.9f, AirJump = 5.6f, Fall = 1.4f, AirPush = 10, DashSpeed = 11, DashTime = .36f, DashWait = .9f, Slide = 9, WallTime = .6f, Climb = .62f, Vault = .42f, Hard = 10, Keep = .7f, Roll = 0, Hurt = 28, Thud = 1.6f, Slam = 1.1f }, new CameraDef { Distance = 3.6f, Height = 1.58f, Side = .55f });
            Add("golem", "Golem", WeightClass.Giant, new MoveDef { Run = 4.2f, Sprint = 7.8f, Crouch = 2.4f, Aim = 2.8f, Push = 18, PushTop = 7, Brake = 15, BrakeTop = 9, Turnabout = 20, Steer = 3.6f, SteerTop = 1.9f, Skid = 6.5f, Turn = 5, TurnAim = 8, TurnMost = 200, Jump = 9.4f, AirJump = 0, AirJumps = 0, Hang = .95f, Rise = 1.4f, Fall = 1.6f, FallMost = 70, AirSpeed = 5, AirPush = 6, AirDrag = 1, Slide = 9, SlideDrag = 6, DashSpeed = 17, DashTime = .42f, DashWait = 1.4f, DashOut = 6, WallTime = 0, Climb = .8f, Vault = .5f, Hard = 8, Keep = .55f, Roll = 0, Hurt = 0, Thud = 3, Slam = 1.6f }, new CameraDef { Height = 2.5f, Distance = 6.2f, Side = .9f, AimDistance = 3.6f, AimSide = 1.1f, Near = 1.7f });
            Add("mystic", "Mystic being", WeightClass.Medium, new MoveDef { Run = 5.4f, Sprint = 9.6f, Push = 40, PushTop = 24, Brake = 30, BrakeTop = 22, Steer = 10, SteerTop = 6.5f, Turn = 10, Jump = 9, AirJump = 8.4f, Hang = .6f, Fall = .86f, FallMost = 34, AirSpeed = 7, AirPush = 22, DashSpeed = 30, DashTime = .18f, DashWait = .7f, Roll = 0, Hard = 18, Hurt = 0, Thud = .6f });
            Add("beast", "Beast on four legs", WeightClass.Heavy, new MoveDef { Run = 6.4f, Sprint = 13.5f, Push = 46, PushTop = 18, Brake = 36, BrakeTop = 20, Turnabout = 48, Steer = 7.5f, SteerTop = 3.2f, Turn = 9, TurnMost = 480, Jump = 9.4f, AirJump = 0, AirJumps = 0, AirPush = 9, Slide = 14, DashSpeed = 24, DashTime = .3f, DashWait = .9f, WallTime = .5f, Climb = .4f, Vault = .24f, Hard = 13, Keep = .9f, Roll = 0, Hurt = 30, Thud = 1.4f }, new CameraDef { Height = 1.3f, Distance = 4.4f, Side = .3f, Near = 1.4f });
            Add("floating", "Floating energy", WeightClass.Floating, With(MoveDef.Suit(), m => { m.Run = 6; m.Sprint = 11; m.Push = 22; m.PushTop = 14; m.Brake = 12; m.BrakeTop = 10; m.Turnabout = 26; m.Steer = 6; m.SteerTop = 4.4f; m.Skid = 99; m.Turn = 7; m.Hang = .5f; m.Fall = .6f; m.FallMost = 18; m.AirPush = 20; m.AirDrag = 6; m.Roll = 0; m.Hard = 40; m.Thud = 0; m.Fly = 20; m.FlyPush = 2.2f; m.FlyStop = 1.6f; m.Bank = .8f; }), new CameraDef { Distance = 4, Height = 1.6f });
            Add("giant", "Giant", WeightClass.Giant, new MoveDef { Run = 6.5f, Sprint = 11, Crouch = 3, Aim = 4, Push = 14, PushTop = 6, Brake = 13, BrakeTop = 9, Turnabout = 17, Steer = 2.6f, SteerTop = 1.4f, Skid = 99, Turn = 3.4f, TurnAim = 5, TurnMost = 110, Jump = 13, AirJump = 0, AirJumps = 0, Hang = 1, Rise = 1.3f, Fall = 1.5f, FallMost = 80, AirPush = 4, AirDrag = .5f, Slide = 12, SlideDrag = 5, DashSpeed = 20, DashTime = .6f, DashWait = 2, WallTime = 0, Climb = 1.1f, Vault = .7f, Hard = 8, Keep = .5f, Roll = 0, Hurt = 0, Thud = 5, Slam = 2.2f }, new CameraDef { Height = 6.4f, Distance = 13, Side = 1.8f, AimDistance = 7.5f, AimSide = 2.2f, Near = 4 });
            Add("small", "Small body", WeightClass.Light, new MoveDef { Run = 4.4f, Sprint = 8, Crouch = 1.8f, Aim = 2.8f, Push = 72, PushTop = 34, Brake = 60, BrakeTop = 42, Turnabout = 90, Steer = 16, SteerTop = 9, Turn = 19, TurnMost = 1300, Jump = 7.4f, AirJump = 6.8f, AirPush = 26, DashSpeed = 14, DashTime = .2f, DashWait = .4f, Climb = .5f, Vault = .36f, Hard = 15, Hurt = 30, Thud = .3f }, new CameraDef { Height = .95f, Distance = 2.3f, Side = .34f, AimDistance = 1.3f, AimSide = .4f, Near = .7f });
        }
        static MoveDef With(MoveDef m, System.Action<MoveDef> change)
        {
            change(m);
            return m;
        }
    }
}
