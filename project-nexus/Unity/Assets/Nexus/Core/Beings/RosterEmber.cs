namespace Nexus
{
    public static partial class Roster
    {
        /// <summary>The ember giant: slow, wide and hot. At rest the crust closes and holds, while it strikes it is open. Heat makes the steam stronger and calls columns out of the ground.</summary>
        static void Ember() => All.Add(new BeingDef
        {
            Id = "ember", Name = "Emberheart", Title = "Hard at rest, soft in the blow", Tint = "#FF7A26", Health = 260, Shield = 60,
            Text = "Broken basalt around a core that never went out. The pipes on its shoulders sound when it breathes in.",
            Hint = "Deep below Harrenmark something is still warm. Until it is found, the Atelier lets you try it.", Moves = "Slow and four metres tall. Standing still closes the crust and halves a blow, striking opens it. Blows heat it up, steam lets the heat out.",
            Chain = new[]
            {
                new BeingAct { Id = "fist_right", Name = "Fist", Kind = Element.Impact, Damage = 88, Stagger = 60, Push = 10, Reach = 3.9f, Angle = 150, Length = .80f, Hit = .38f },
                new BeingAct { Id = "fist_left", Name = "Fist", Kind = Element.Impact, Damage = 88, Stagger = 60, Push = 10, Reach = 3.9f, Angle = 150, Length = .82f, Hit = .38f },
                new BeingAct { Id = "hammer", Name = "Hammer blow", Kind = Element.Impact, Damage = 165, Stagger = 120, Push = 13, Reach = 4.6f, Angle = 130, Length = 1.20f, Hit = .58f, Heavy = true },
            },
            Skills = new[]
            {
                new BeingAct { Id = "fissure", Name = "Fissure", Icon = "rift", Kind = Element.Impact, Text = "Stamps the ground open. A row of basalt columns runs ahead and throws up whoever stands on it.", Damage = 110, Stagger = 110, Push = 8, Reach = 14, Angle = 40, Length = .95f, Hit = .46f, Cost = 22, Wait = 7, Heavy = true },
                new BeingAct { Id = "boulder", Name = "Boulder", Icon = "missile", Kind = Element.Impact, Text = "Tears a piece out of the ground and throws it.", Damage = 150, Stagger = 100, Push = 14, Reach = 30, Angle = 360, Length = 1.15f, Hit = .70f, Cost = 20, Wait = 6, Heavy = true },
                new BeingAct { Id = "vent", Name = "Steam", Icon = "wave", Kind = Element.Blast, Text = "Lets all its heat out at once: burns and pushes away everybody around, and gives back shield.", Damage = 85, Stagger = 80, Push = 18, Reach = 5.6f, Angle = 360, Length = .85f, Hit = .36f, Cost = 18, Wait = 9, Heavy = true },
            },
            Ultimate = new BeingAct { Id = "eruption", Name = "Eruption", Icon = "ult", Kind = Element.Blast, Text = "Columns break out all around, then the pipes on its shoulders throw glowing stone at everybody in sight.", Damage = 34, Beats = 12, Every = .22f, Last = 170, Stagger = 60, Push = 8, Reach = 18, Angle = 360, Length = 1.7f, Hit = .85f, Heavy = true, Stays = true },
        });
    }
}
