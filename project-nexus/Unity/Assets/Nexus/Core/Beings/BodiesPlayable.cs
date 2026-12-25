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
            Knight();
            Ember();
            Cloud();
        }

        /// <summary>A person in forty kilos of steel. Slow to start, slow to stop, no second jump: whoever stands behind the shield does not have to run.</summary>
        static void Knight()
        {
            var m = new MoveDef
            {
                Run = 5.1f, Sprint = 8.8f, Crouch = 2.2f, Aim = 3.2f, Push = 34, PushTop = 14, Brake = 30, BrakeTop = 17, Turnabout = 42, Steer = 8, SteerTop = 4, Skid = 99,
                Turn = 9, TurnAim = 14, TurnMost = 560, Jump = 8.6f, AirJump = 0, AirJumps = 0, AirSpeed = 5.4f, AirPush = 10, Fall = 1.25f,
                Slide = 8, DashSpeed = 19, DashTime = .24f, DashWait = .8f, DashCost = 12, DashOut = 5, DashAir = 9, WallRun = 0, WallTime = 0,
                Climb = .62f, Vault = .46f, Hard = 13, Keep = .8f, Hurt = 0, Roll = 0, Thud = 1.6f, Slam = 1.2f,
            };
            var v = new VoiceDef { Step = "oath_step", StepVolume = .55f, Ground = .8f, GroundPitch = .85f, Rustle = "oath_rustle", RustleVolume = .30f, Land = "oath_land", LandHeavy = "oath_land", LandHard = 13, Slide = "slide_heavy", Dash = "oath_dash", DashPitch = 1 };
            Add(new BodyPlan { Id = "oathknight", Name = "Oath Knight", Weight = WeightClass.Heavy, Height = 1.8f, Radius = .34f, Mass = 118, Move = m, Voice = v, Gait = Gaits.Get("knight"), Camera = new CameraDef { Height = 1.72f, Distance = 4.0f, Side = .7f, AimDistance = 2.8f, AimSide = .8f, FlyDistance = 5, Near = 1.2f } },
                new BodySocket { Id = "hand", Bone = "hand_r", For = SocketFor.Wield | SocketFor.Arm, Ways = new[] { Carry.Hand }, X = .27f, Y = .56f, Z = .05f, Reach = .75f, Bear = 1 }, Sockets.Core(.74f, "chest"),
                Sockets.On("back", "chest", SocketFor.Trunk | SocketFor.Store | SocketFor.Drape, 0, .76f, -.12f, .5f, .5f), Sockets.On("crown", "head", SocketFor.Crown | SocketFor.Emit, 0, .98f, 0));
        }

        /// <summary>Nine tons that have learned to walk. What it hits it does not notice, what it wants to avoid it has to see early. The visible giant is twice as tall as its capsule, see EmberGuise.</summary>
        static void Ember()
        {
            var m = new MoveDef
            {
                Run = 4.4f, Sprint = 7.8f, Crouch = 2.2f, Aim = 2.8f, Push = 18, PushTop = 8, Brake = 20, BrakeTop = 10, Turnabout = 26, Steer = 5, SteerTop = 2.6f, Skid = 99,
                Turn = 5.5f, TurnAim = 9, TurnMost = 320, Jump = 8.4f, AirJump = 0, AirJumps = 0, AirSpeed = 4.6f, AirPush = 6, Fall = 1.45f,
                Slide = 7, DashSpeed = 17, DashTime = .30f, DashWait = 1.1f, DashCost = 14, DashOut = 4, DashAir = 7, WallRun = 0, WallTime = 0,
                Climb = .8f, Vault = .6f, Hard = 16, Keep = .7f, Hurt = 0, Roll = 0, Thud = 2.4f, Slam = 1.8f,
            };
            var v = new VoiceDef { Step = "ember_step", StepVolume = .8f, Ground = .9f, GroundPitch = .7f, Rustle = "ember_grind", RustleVolume = .35f, Land = "ember_land", LandHeavy = "ember_land", LandHard = 10, Slide = "slide_heavy", Dash = "ember_swing", DashPitch = .9f };
            Add(new BodyPlan { Id = "ember", Name = "Emberheart", Weight = WeightClass.Giant, Height = 1.8f, Radius = .34f, Mass = 900, Move = m, Voice = v, Gait = Gaits.Get("golem"), Camera = new CameraDef { Height = 3.0f, Distance = 7.2f, Side = 1.1f, AimDistance = 5.6f, AimSide = 1.6f, FlyDistance = 9, Near = 2.2f } },
                new BodySocket { Id = "hand", Bone = "hand_r", For = SocketFor.Wield | SocketFor.Arm, Ways = new[] { Carry.Hand }, X = .60f, Y = .42f, Z = .1f, Reach = 1.6f, Bear = 4 }, Sockets.Core(.62f, "chest"),
                Sockets.On("back", "chest", SocketFor.Trunk | SocketFor.Store | SocketFor.Drape, 0, .70f, -.4f, 1.2f, 1), Sockets.On("crown", "head", SocketFor.Crown | SocketFor.Emit, 0, .98f, .3f));
        }

        /// <summary>Nearly no weight at all: starts at once, is carried on by its own swing, and never comes down hard.</summary>
        static void Cloud()
        {
            var m = new MoveDef
            {
                Run = 6, Sprint = 10.5f, Crouch = 3, Aim = 4.4f, Push = 24, PushTop = 14, Brake = 11, BrakeTop = 9, Turnabout = 26, Steer = 7, SteerTop = 3.4f, Skid = 99,
                Turn = 10, TurnAim = 16, TurnFly = 9, TurnMost = 700, Jump = 9, AirJump = 8.6f, AirJumps = 1, AirSpeed = 7.4f, AirPush = 14, Fall = .42f,
                Slide = 10, DashSpeed = 27, DashTime = .25f, DashWait = .6f, DashCost = 8, DashOut = 10, DashAir = 13, DashFly = 28, WallRun = 0, WallTime = 0,
                Climb = .5f, Vault = .34f, Hard = 40, Keep = 1, Hurt = 0, Roll = 0, Thud = .15f, Slam = .5f,
                Fly = 17, FlyAim = 9, Boost = 36, BoostMost = 52, BoostWait = 1.5f, FlyPush = 3.4f, BoostPush = 2.2f, FlyStop = 2.4f, FlySide = .95f, FlyUp = .9f, TakeOff = 8, Bank = 1.2f, BankMost = 38,
            };
            var v = new VoiceDef { Step = "cloud_puff", StepVolume = 0, Ground = 0, GroundPitch = 1, Rustle = "cloud_puff", RustleVolume = 0, Land = "cloud_puff", LandHeavy = "cloud_puff", LandHard = 40, Slide = "slide_cloth", Dash = "cloud_dash", DashPitch = 1 };
            Add(new BodyPlan { Id = "cloud", Name = "Fairweather", Skeleton = "vapour", Weight = WeightClass.Floating, Height = 1.8f, Radius = .34f, Mass = 30, Move = m, Voice = v, Camera = new CameraDef { Height = 1.6f, Distance = 4.9f, Side = .6f, AimDistance = 3.6f, AimSide = .95f, FlyDistance = 6, Near = 1.4f } },
                Sockets.Core(.70f, "core"), Sockets.On("crown", "core", SocketFor.Crown | SocketFor.Emit, 0, 1.1f, 0), Sockets.On("wrap", "core", SocketFor.Trunk | SocketFor.Store, 0, .5f, -.4f, .8f, .4f));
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
            Add(new BodyPlan { Id = "orbit", Name = "Orbit", Skeleton = "system", Weight = WeightClass.Floating, Height = 1.8f, Radius = .34f, Mass = 160, Move = m, Voice = v, Camera = new CameraDef { Height = 1.95f, Distance = 6.4f, Side = .6f, AimDistance = 4.4f, AimSide = 1.05f, FlyDistance = 7.4f, Near = 1.5f } },
                Sockets.Core(.79f, "core"), Sockets.On("sky", "core", SocketFor.Crown | SocketFor.Emit, 0, 1.2f, 0), Sockets.On("ring", "ringed", SocketFor.Trunk | SocketFor.Store, 0, .78f, -.5f, .8f, .4f));
        }
    }
}
