namespace Nexus
{
    public static partial class Roster
    {
        /// <summary>The star system: few hits, but everybody around at once. Weak against one, at its best in the middle of many.</summary>
        static void Orbit() => All.Add(new BeingDef
        {
            Id = "orbit", Name = "Orbit", Title = "A small system looking for its star", Tint = "#8FD8FF", Health = 105, Shield = 95,
            Text = "A clear core and five worlds that will not leave it alone. The light inside the core shows where it looks.",
            Hint = "Something still turns in the ruin of the academy.", Moves = "Floats, flies, and stretches into a comet when it is fast.",
            Chain = new[]
            {
                new BeingAct { Id = "sweep_r", Name = "Conjunction", Damage = 66, Stagger = 36, Push = 2, Reach = 5, Angle = 360, Length = .58f, Hit = .24f },
                new BeingAct { Id = "sweep_l", Name = "Conjunction", Damage = 66, Stagger = 36, Push = 2, Reach = 5, Angle = 360, Length = .58f, Hit = .24f },
                new BeingAct { Id = "fall", Name = "Impact", Kind = Element.Energy, Damage = 160, Stagger = 80, Push = 4, Reach = 3.4f, Angle = 360, Length = .86f, Hit = .46f, Heavy = true },
            },
            Far = new BeingAct { Id = "stray", Name = "Stray moon", Damage = 62, Stagger = 30, Push = 5, Reach = 40, Angle = 10, Length = .44f, Hit = .14f },
            Skills = new[]
            {
                new BeingAct { Id = "slingshot", Name = "Slingshot", Icon = "arrow", Text = "The ringed world swings around the core once and goes through everything in its way, there and back.", Damage = 125, Beats = 2, Stagger = 70, Push = 9, Reach = 30, Angle = 20, Length = .75f, Hit = .5f, Cost = 22, Wait = 7, Heavy = true },
                new BeingAct { Id = "capture", Name = "Capture", Icon = "well", Text = "Pulls enemies into an orbit of their own and then lets go of them.", Damage = 20, Beats = 5, Every = .36f, Last = 140, Stagger = 30, Push = 0, Reach = 9.5f, Angle = 360, Length = 2.5f, Hit = .4f, Cost = 28, Wait = 11 },
                new BeingAct { Id = "corona", Name = "Corona", Icon = "shield", Text = "The core flares up. Throws back whoever is near and fills the shield.", Kind = Element.Energy, Damage = 115, Stagger = 65, Push = 7, Reach = 5.6f, Angle = 360, Length = .7f, Hit = .28f, Cost = 20, Wait = 9 },
            },
            Ultimate = new BeingAct { Id = "eclipse", Name = "Eclipse", Icon = "ult", Kind = Element.Energy, Text = "The moon moves in front of the light. Everything loses its hold on the ground, then the light comes back.", Damage = 24, Beats = 9, Every = .3f, Last = 210, Stagger = 60, Push = 12, Reach = 14, Angle = 360, Length = 4.4f, Hit = .8f, Heavy = true },
        });
    }
}
