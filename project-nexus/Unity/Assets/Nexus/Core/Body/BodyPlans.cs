namespace Nexus
{
    /// <summary>The entries. Numbers that are not named keep the default of their class.</summary>
    public static partial class BodyPlans
    {
        static void People()
        {
            Add(new BodyPlan { Id = "juno", Name = "Juno", Weight = WeightClass.Light, Mass = 62, Voice = new VoiceDef
            {
                Step = "body_soft", StepVolume = .22f, StepPitch = 1.05f, Ground = .8f, GroundPitch = 1.07f, RustleVolume = .3f,
                Land = "land_light", LandHard = 11, Slide = "slide_cloth", Dash = "cloth", Effort = "effort_breath",
            } });
            Add(new BodyPlan { Id = "halcyon", Name = "Halcyon", Weight = WeightClass.Medium, Mass = 140, Move = MoveDef.Suit(), Voice = new VoiceDef
            {
                Step = "body_servo", StepVolume = .34f, Ground = 1, GroundPitch = .97f, Rustle = "rustle_suit", RustleVolume = .28f, Servo = "servo", ServoPitch = 1.25f,
                Land = "land_suit", LandHard = 15, Slide = "slide_suit",
            } });
            Add(new BodyPlan { Id = "basalt", Name = "Basalt", Weight = WeightClass.Heavy, Mass = 310, Move = MoveDef.Suit(), Voice = new VoiceDef
            {
                Step = "body_heavy", StepVolume = .55f, StepPitch = .92f, Ground = 1.2f, GroundPitch = .82f, Rustle = "rustle_heavy", RustleVolume = .36f, Servo = "servo_heavy", ServoPitch = .9f,
                Land = "land_giant", LandHeavy = "land_giant", LandHard = 12, LandPitch = .95f, Slide = "slide_heavy", DashPitch = .82f,
            } });
        }
    }
}
