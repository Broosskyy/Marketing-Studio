namespace Nexus
{
    public static partial class Roster
    {
        /// <summary>The cloud: keeps its distance, touches many a little, and prepares: whoever stands in its rain takes a third more from every bolt.</summary>
        static void Cloud() => All.Add(new BeingDef
        {
            Id = "cloud", Name = "Fairweather", Title = "Sun outside, storm inside", Tint = "#8FB4FF", Health = 135, Shield = 90,
            Text = "A small cloud that got curious. When somebody is unfair, the weather in its hood changes.",
            Hint = "It follows people who look up often. Until it is found, the Atelier lets you try it.", Moves = "Floats and flies. Its lightning jumps from one enemy to the next, its rain makes them conduct better, its shelter halves what flies in.",
            Chain = new[]
            {
                new BeingAct { Id = "zap_right", Name = "Spark", Kind = Element.Shock, Damage = 44, Stagger = 22, Push = 2, Reach = 9, Angle = 60, Length = .44f, Hit = .18f },
                new BeingAct { Id = "zap_left", Name = "Spark", Kind = Element.Shock, Damage = 44, Stagger = 22, Push = 2, Reach = 9, Angle = 60, Length = .44f, Hit = .18f },
                new BeingAct { Id = "thunder", Name = "Thunderclap", Kind = Element.Shock, Damage = 100, Stagger = 80, Push = 6, Reach = 10, Angle = 60, Length = .82f, Hit = .40f, Heavy = true },
            },
            Skills = new[]
            {
                new BeingAct { Id = "gust", Name = "Gust", Icon = "wave", Kind = Element.Impact, Text = "Takes a deep breath and blows everybody in front of it away.", Damage = 60, Stagger = 70, Push = 20, Reach = 9, Angle = 80, Length = .80f, Hit = .36f, Cost = 16, Wait = 6, Heavy = true },
                new BeingAct { Id = "rain", Name = "Rain", Icon = "missile", Kind = Element.Shock, Text = "Hangs a rain cloud over the enemy. Whoever gets wet conducts lightning better.", Damage = 14, Beats = 10, Every = .45f, Stagger = 8, Push = 0, Reach = 9, Angle = 360, Length = .75f, Hit = .38f, Cost = 20, Wait = 10, Stays = true },
                new BeingAct { Id = "shelter", Name = "Shelter", Icon = "shield", Kind = Element.Shock, Text = "Wraps itself in turning vapour: shield back at once, half the damage for a while.", Damage = 40, Stagger = 60, Push = 11, Reach = 3.2f, Angle = 360, Length = .65f, Hit = .28f, Cost = 18, Wait = 11 },
            },
            Ultimate = new BeingAct { Id = "storm", Name = "Thunderstorm", Icon = "ult", Kind = Element.Shock, Text = "Grows into a real storm. Lightning looks for everybody around, the last bolt finds them all.", Damage = 40, Beats = 11, Every = .30f, Last = 150, Stagger = 50, Push = 5, Reach = 14, Angle = 360, Length = 1.35f, Hit = .80f, Heavy = true, Stays = true },
        });
    }
}
