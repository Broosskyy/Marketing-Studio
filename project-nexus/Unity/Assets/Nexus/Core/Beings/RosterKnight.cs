namespace Nexus
{
    public static partial class Roster
    {
        /// <summary>The knight: one enemy at a time and always in front. She wins by standing where others have to run: guard, parry, answer. Blows and parries fill the blade with light, a full blade sends it out with the last blow of the chain.</summary>
        static void Knight() => All.Add(new BeingDef
        {
            Id = "oathknight", Name = "Oath Knight", Title = "Three promises, all of them kept", Tint = "#FFC24A", Health = 185, Shield = 70,
            Text = "Plate, a tall shield and a sword that was never drawn in anger. Every knot in the golden cord on her arm is a promise.",
            Hint = "Whoever keeps three oaths in Harrenmark is given armour for it.", Moves = "Heavy and sure on her feet. Blocks from the front, a guard raised at the last moment turns the blow around and fills the blade with light.",
            Chain = new[]
            {
                new BeingAct { Id = "cut_down", Name = "Cut", Kind = Element.Blade, Damage = 78, Stagger = 42, Push = 2.5f, Reach = 3.0f, Angle = 140, Length = .60f, Hit = .27f },
                new BeingAct { Id = "cut_back", Name = "Cut", Kind = Element.Blade, Damage = 78, Stagger = 42, Push = 2.5f, Reach = 3.0f, Angle = 140, Length = .62f, Hit = .28f },
                new BeingAct { Id = "cut_over", Name = "Cleave", Kind = Element.Blade, Damage = 160, Stagger = 95, Push = 5, Reach = 3.3f, Angle = 80, Length = .92f, Hit = .42f, Heavy = true },
            },
            Skills = new[]
            {
                new BeingAct { Id = "ram", Name = "Shield charge", Icon = "shield", Text = "Runs behind the shield and takes along whoever stands in the way.", Damage = 135, Stagger = 90, Push = 8, Reach = 9, Angle = 60, Length = .82f, Hit = .14f, Cost = 18, Wait = 6, Heavy = true },
                new BeingAct { Id = "verdict", Name = "Verdict", Icon = "sword", Text = "Leaps at the enemy and brings the sword down with her whole weight.", Damage = 190, Stagger = 95, Push = 5, Reach = 4.2f, Angle = 360, Length = 1.05f, Hit = .62f, Cost = 24, Wait = 9, Heavy = true },
                new BeingAct { Id = "promise", Name = "Promise", Icon = "goal", Text = "Up to four enemies are named and pulled closer. They take more damage, and every one of them that falls gives back shield.", Damage = 0, Reach = 14, Angle = 360, Length = .62f, Hit = .30f, Cost = 20, Wait = 12 },
            },
            Ultimate = new BeingAct { Id = "circle", Name = "Circle of oaths", Icon = "ult", Kind = Element.Energy, Text = "The sword goes into the ground. Inside the golden circle she takes half the damage, and blades of light answer for every promise.", Damage = 30, Beats = 12, Every = .45f, Last = 170, Stagger = 45, Push = 6, Reach = 9, Angle = 360, Length = 1.15f, Hit = .55f, Heavy = true, Stays = true },
        });
    }
}
