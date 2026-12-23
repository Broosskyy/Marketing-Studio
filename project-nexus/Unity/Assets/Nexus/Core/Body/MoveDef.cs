namespace Nexus
{
    /// <summary>
    /// What the simulation of a body needs: metres, seconds, degrees where it says so. The defaults are a normal person, Juno on foot. Suit() is the common
    /// powered suit, the entries in BodyPlans change what is special about one body, MoveProfiles holds whole families.
    /// </summary>
    public sealed class MoveDef
    {
        // ---- on the ground
        public float Run = 5.2f, Sprint = 8.6f, Crouch = 2.4f, Aim = 3.4f;
        /// <summary>Metres per second gained each second: from standing, and near the top speed.</summary>
        public float Push = 58, PushTop = 24;
        /// <summary>The same for braking: when nearly standing, and from 12 m/s on. Turnabout is braking by running the other way.</summary>
        public float Brake = 44, BrakeTop = 26, Turnabout = 70;
        /// <summary>Radians per second the way can bend at 4 m/s and at 13 m/s.</summary>
        public float Steer = 11, SteerTop = 5.5f;
        /// <summary>Speed from which stopping or turning back becomes a skid.</summary>
        public float Skid = 9.5f;

        // ---- facing
        /// <summary>How quickly the body turns where it goes, where it aims and in flight (share per second), and the most degrees per second.</summary>
        public float Turn = 13, TurnAim = 18, TurnFly = 6, TurnMost = 900;

        // ---- in the air
        public float Jump = 7.8f, AirJump = 7.2f;
        public int AirJumps = 1;
        /// <summary>Gravity, and its share while rising with the button held, while rising after letting go, and while falling.</summary>
        public float Gravity = 24, Hang = .72f, Rise = 1.12f, Fall = 1.12f, FallMost = 58;
        /// <summary>Pace that steering in the air can build up, how quickly, and how quickly pace is lost without steering.</summary>
        public float AirSpeed = 5.5f, AirPush = 20, AirDrag = 3;
        /// <summary>A press just after an edge or just before the ground still counts, for so long. The same for a dash pressed too early.</summary>
        public float Coyote = .13f, Early = .13f, EarlyDash = .22f;

        // ---- slide and dash
        /// <summary>Speed at the start of a slide, its length, how quickly it slows and the pace it ends in.</summary>
        public float Slide = 11, SlideTime = .85f, SlideDrag = 11, SlideEnd = 5;
        /// <summary>Speed and length of a dash, the wait after its start, its price in energy, and the pace that is left on the ground, in the air and in flight.</summary>
        public float DashSpeed = 11, DashTime = .3f, DashWait = .7f, DashCost, DashOut = 9, DashAir = 14, DashFly = 26;

        // ---- walls and ledges
        public float WallRun = 8, WallTime = 1.5f, WallJump = 8, WallOut = 8, WallOn = 9;
        /// <summary>Seconds onto a ledge and onto something knee to chest high.</summary>
        public float Climb = .44f, Vault = .30f;
        /// <summary>Speed and pull of the grapple line.</summary>
        public float Line = 25, LinePull = 95;

        // ---- landing
        /// <summary>Falling speed of a hard landing, the share of pace kept in it, and the speed from which it hurts. 0 never hurts.</summary>
        public float Hard = 13, Keep = 1, Hurt = 24;
        /// <summary>A hard landing on the run becomes a roll with at least this pace. 0: this body does not roll, it breaks through.</summary>
        public float Roll = 7.5f;
        /// <summary>How much the ground answers: dust, sound, camera, reach of a dive.</summary>
        public float Thud = 1, Slam = 1;

        // ---- flight
        public bool Flies;
        public float Fly = 21, FlyAim = 9, Boost = 50, BoostMost = 78, BoostWait = 1.5f;
        /// <summary>How quickly the speed follows the stick (share per second): normally, with boost, and without any input. Small numbers are inertia.</summary>
        public float FlyPush = 3.2f, BoostPush = 2.1f, FlyStop = 2.6f;
        /// <summary>Share of the speed sideways and straight up, upward speed of a take-off, degrees of banking per metre per second squared.</summary>
        public float FlySide = .85f, FlyUp = .8f, TakeOff = 13, Bank = 1.7f, BankMost = 62;

        public MoveDef Copy() => (MoveDef)MemberwiseClone();

        /// <summary>Any powered suit in 0.2.4.</summary>
        public static MoveDef Suit() => new MoveDef
        {
            Run = 6.6f, Sprint = 12.5f, Jump = 11.2f, AirJump = 10.5f, AirSpeed = 9, Slide = 16, DashSpeed = 46, DashTime = .19f, DashWait = .32f, DashCost = 10,
            WallRun = 12, WallJump = 11, Line = 34, Hurt = 0, Roll = 10, Flies = true,
        };
        /// <summary>HALCYON: light on its feet, best in the air.</summary>
        public static MoveDef Halcyon()
        {
            var m = Suit();
            m.Push = 62; m.PushTop = 28; m.Brake = 46; m.BrakeTop = 28; m.Turnabout = 76; m.Steer = 12; m.SteerTop = 6.2f;
            m.Turn = 14; m.AirSpeed = 9.5f; m.AirPush = 26; m.Fly = 22; m.FlyPush = 3.7f; m.BoostPush = 2.4f; m.FlyStop = 3.1f; m.Bank = 1.9f;
            return m;
        }
        /// <summary>
        /// BASALT: takes longer to get going, to turn and to stop, falls harder and shakes the ground. It gets something for its weight: it breaks through hard
        /// landings without a roll, its dive reaches further and its dash keeps shoving for longer.
        /// </summary>
        public static MoveDef Basalt()
        {
            var m = Suit();
            m.Run = 5.6f; m.Sprint = 10.4f; m.Crouch = 2.2f; m.Aim = 3.1f;
            m.Push = 36; m.PushTop = 15; m.Brake = 29; m.BrakeTop = 16; m.Turnabout = 44; m.Steer = 7; m.SteerTop = 3.4f; m.Skid = 8.6f;
            m.Turn = 8.5f; m.TurnAim = 14; m.TurnFly = 4.5f; m.TurnMost = 420;
            m.Jump = 10.8f; m.AirJump = 10; m.Fall = 1.34f; m.FallMost = 66; m.AirSpeed = 7.6f; m.AirPush = 13; m.AirDrag = 2;
            m.Slide = 14; m.SlideDrag = 8.5f; m.DashSpeed = 33; m.DashTime = .25f; m.DashWait = .5f; m.DashOut = 8; m.DashAir = 11; m.DashFly = 20;
            m.WallRun = 10.4f; m.WallJump = 10.6f; m.WallOut = 7; m.WallOn = 8; m.Climb = .56f; m.Vault = .40f; m.Line = 31; m.LinePull = 78;
            m.Hard = 11; m.Keep = .8f; m.Roll = 0; m.Thud = 1.8f; m.Slam = 1.2f;
            m.FlyPush = 2.3f; m.BoostPush = 1.6f; m.FlyStop = 1.8f; m.TakeOff = 12; m.Bank = 1.1f; m.BankMost = 40;
            return m;
        }
    }
}
