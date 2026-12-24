namespace Nexus
{
    /// <summary>The entries. Numbers that are not named keep the default of their class.</summary>
    public static partial class BodyPlans
    {
        static void People()
        {
            Add(new BodyPlan { Id = "juno", Name = "Juno", Weight = WeightClass.Light, Mass = 62, Fit = Fits.Of("juno"), Gait = Gaits.Get("light") });
            Add(new BodyPlan { Id = "halcyon", Name = "Halcyon", Weight = WeightClass.Medium, Mass = 140, Fit = Fits.Of("halcyon"), Move = MoveDef.Halcyon(), Gait = Gaits.Get("grace"), Camera = CameraDef.Suit() });
            Add(new BodyPlan { Id = "basalt", Name = "Basalt", Weight = WeightClass.Heavy, Mass = 310, Fit = Fits.Of("basalt"), Move = MoveDef.Basalt(), Gait = Gaits.Get("heavy"), Camera = CameraDef.Heavy() });
        }
    }
}
