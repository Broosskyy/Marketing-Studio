namespace Nexus
{
    /// <summary>The entries. Numbers that are not named keep the default of their class.</summary>
    public static partial class BodyPlans
    {
        static void People()
        {
            Add(new BodyPlan { Id = "juno", Name = "Juno", Weight = WeightClass.Light, Mass = 62, Gait = Gaits.Get("light") });
            Add(new BodyPlan { Id = "halcyon", Name = "Halcyon", Weight = WeightClass.Medium, Mass = 140, Move = MoveDef.Suit(), Gait = Gaits.Get("grace") });
            Add(new BodyPlan { Id = "basalt", Name = "Basalt", Weight = WeightClass.Heavy, Mass = 310, Move = MoveDef.Suit(), Gait = Gaits.Get("heavy") });
        }
    }
}
