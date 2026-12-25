namespace Nexus
{
    /// <summary>
    /// Bodies of the beings that can be played (Roster). They keep the capsule of a person whatever they look like: where Juno got in, every one of them gets out again,
    /// and turning back is possible everywhere. What differs is weight, way and view.
    /// </summary>
    public static partial class Bodies
    {
        static void Playable()
        {
            Beads();
            Orbit();
        }

        /// <summary>A hundred kilos on a cord: quick to start, wide in the turns, pays for its reach with a poor grip in the air.</summary>
        static void Beads()
        {
            var m = new MoveDef
            {
                Run = 6.2f, Sprint = 13.2f, Crouch = 3.4f, Aim = 3.6f, Push = 46, PushTop = 17, Brake = 38, BrakeTop = 17, Turnabout = 52, Steer = 9, SteerTop = 3.6f, Skid = 99,
                Turn = 12, TurnAim = 17, TurnMost = 760, Jump = 10.2f, AirJump = 9.4f, AirJumps = 1, AirSpeed = 7.4f, AirPush = 18, Fall = 1.2f,
                Slide = 14, DashSpeed = 34, DashTime = .22f, DashWait = .55f, DashCost = 8, DashOut = 11, DashAir = 13, WallRun = 0, WallTime = 0,
                Climb = .5f, Vault = .34f, Hard = 15, Keep = .95f, Hurt = 0, Roll = 0, Thud = 1.2f, Slam = 1,
            };
            var v = new VoiceDef { Step = "bead_roll", StepVolume = .3f, Ground = .5f, GroundPitch = 1.1f, Rustle = "bead_click", RustleVolume = .35f, Land = "bead_land", LandHeavy = "bead_land", LandHard = 15, Slide = "slide_heavy", Dash = "bead_whip", DashPitch = .85f };
            Add(new BodyPlan { Id = "beads", Name = "String of Beads", Skeleton = "chain", Weight = WeightClass.Medium, Height = 1.8f, Radius = .34f, Mass = 110, Move = m, Voice = v, Camera = new CameraDef { Height = 1.35f, Distance = 4.5f, Side = .6f, AimDistance = 3.1f, AimSide = .85f, FlyDistance = 5.2f, Near = 1.3f } },
                new BodySocket { Id = "lead", Bone = "bead_0", For = SocketFor.Crown | SocketFor.Wield | SocketFor.Arm | SocketFor.Emit, Ways = new[] { Carry.Orbit, Carry.Manifest }, X = 0, Y = .92f, Z = .3f, Reach = 1.2f, Bear = .2f },
                Sockets.On("cord", "bead_6", SocketFor.Trunk | SocketFor.Store | SocketFor.Drape, 0, .4f, 0, .8f, .4f), Sockets.On("tail", "bead_12", SocketFor.Leg, 0, .1f, -.4f), Sockets.Core(.55f, "bead_5"));
        }

        /// <summary>Weighs what a planet weighs but touches nothing: starts slowly, never quite stops, and is at home in the air.</summary>
        static void Orbit()
        {
            var m = new MoveDef
            {
                Run = 5.6f, Sprint = 9.6f, Crouch = 3, Aim = 3.8f, Push = 20, PushTop = 12, Brake = 13, BrakeTop = 10, Turnabout = 24, Steer = 6, SteerTop = 3, Skid = 99,
                Turn = 9, TurnAim = 15, TurnFly = 8, TurnMost = 620, Jump = 8.4f, AirJump = 8, AirJumps = 1, AirSpeed = 7, AirPush = 14, Fall = .62f,
                Slide = 10, DashSpeed = 28, DashTime = .26f, DashWait = .7f, DashCost = 9, DashOut = 10, DashAir = 13, DashFly = 30, WallRun = 0, WallTime = 0,
                Climb = .6f, Vault = .4f, Hard = 30, Keep = 1, Hurt = 0, Roll = 0, Thud = .3f, Slam = .8f,
                Fly = 19, FlyAim = 9, Boost = 44, BoostMost = 66, BoostWait = 1.6f, FlyPush = 3, BoostPush = 2, FlyStop = 2.2f, FlySide = .9f, FlyUp = .85f, TakeOff = 9, Bank = 1.2f, BankMost = 40,
            };
            var v = new VoiceDef { Step = "orb_pass", StepVolume = 0, Ground = 0, GroundPitch = 1, Rustle = "orb_chime", RustleVolume = 0, Land = "orb_land", LandHeavy = "orb_land", LandHard = 40, Slide = "slide_cloth", Dash = "orb_dash", DashPitch = 1 };
            Add(new BodyPlan { Id = "orbit", Name = "Orbit", Skeleton = "system", Weight = WeightClass.Floating, Height = 1.8f, Radius = .34f, Mass = 160, Move = m, Voice = v, Camera = new CameraDef { Height = 1.55f, Distance = 4.9f, Side = .6f, AimDistance = 3.5f, AimSide = 1.05f, FlyDistance = 5.6f, Near = 1.5f } },
                Sockets.Core(.79f, "core"), Sockets.On("sky", "core", SocketFor.Crown | SocketFor.Emit, 0, 1.2f, 0), Sockets.On("ring", "ringed", SocketFor.Trunk | SocketFor.Store, 0, .78f, -.5f, .8f, .4f));
        }
    }
}
