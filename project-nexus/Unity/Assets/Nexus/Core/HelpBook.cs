namespace Nexus
{
    /// <summary>The help pages of the pause menu: everything the hints tell once can be read again here. [jump] stands for the key of an action.</summary>
    public static class HelpBook
    {
        public sealed class Page { public string Id, Icon, Title; public string[] Lines; }
        public static readonly Page[] Pages =
        {
            new Page { Id = "move", Icon = "run", Title = "On foot", Lines = new[]
            {
                "[move] Walk and run.",
                "[boost] Sprint.",
                "[jump] Jump. Press it again in the air for a second jump.",
                "[dash] Dash. Nothing can hit you while you dash.",
                "[down] Crouch. While sprinting you slide.",
                "[grapple] Grapple line: pulls you to ledges and light enemies to you.",
                "[use] Talk, open, get in, pick up.",
            } },
            new Page { Id = "fly", Icon = "wing", Title = "Flying", Lines = new[]
            {
                "[suit] Put the exosuit on or take it off.",
                "[jump] Starts flight when pressed in the air. Hold it to rise.",
                "[fly] Turns flight on or off at any time.",
                "[boost] Boost. It costs energy, which returns on its own.",
                "[down] Descend. Together with [boost] you dive.",
                "A dive into the ground sends out a shockwave.",
            } },
            new Page { Id = "fight", Icon = "sword", Title = "Fighting", Lines = new[]
            {
                "[fire] Fire. [aim] Aim: shots are more precise.",
                "[melee] Tap for a chain of blows, hold after a hit to launch the enemy.",
                "[lock] Keeps your view on one enemy.",
                "[swap] Next weapon. [reload] Reload.",
                "[form] Changes the form of the Triad or the fire mode.",
                "Weak points take more damage. Look for glowing cores and open backs.",
            } },
            new Page { Id = "guard", Icon = "shield", Title = "Defence", Lines = new[]
            {
                "[block] Hold it to block from the front.",
                "Block at the last moment and you parry: the attacker reels and shots fly back.",
                "[melee] Right after a parry: a counter.",
                "[dash] Dash through blows that are too heavy to block.",
                "[heal] Med gel restores 90 health.",
                "The shield above your health returns when nothing hits you for a while.",
            } },
            new Page { Id = "power", Icon = "ult", Title = "Powers and forms", Lines = new[]
            {
                "[skill1] [skill2] [skill3] [skill4] Your four powers. They cost energy and need time to recharge.",
                "[ultimate] Ultimate, once the ring in the middle is full.",
                "[grenade] Grenade.",
                "[slow] Slows time around you.",
                "[overdrive] Overdrive: stronger for a short time. Needs 60% energy.",
                "[ascend] Ascended form: needs 35% ultimate charge. The story leads you to it.",
            } },
            new Page { Id = "gear", Icon = "bag", Title = "Skills and gear", Lines = new[]
            {
                "[inventory] Inventory and skills.",
                "Every level brings a skill point. Some skills open a new power.",
                "Put new powers into one of the four slots, or you cannot use them.",
                "The workbench in the Parcel Garage turns materials into gear.",
                "The Harbour Market buys and sells. What you sell often gets cheaper.",
                "Paint, auras and trails change only the look, never the strength.",
            } },
            new Page { Id = "drive", Icon = "car", Title = "Vehicles", Lines = new[]
            {
                "[use] Get in and out.",
                "[move] Steer. [brake] Brake and drift. [boost] Boost.",
                "[reload] Puts the vehicle back on its wheels.",
                "[fly] Switches the Kestrel between wheels and hovering.",
                "[fire] [aim] Weapons of the tank and the mech.",
                "A broken vehicle is towed back to its place.",
            } },
            new Page { Id = "city", Icon = "map", Title = "The city", Lines = new[]
            {
                "[map] Map. Choose a place to travel there.",
                "The amber mark shows your goal and how far away it is.",
                "The journal in the pause menu keeps chapters, side stories and your choices.",
                "Finished chapters can be played again there.",
                "Race, Kite Line, arcade and the Terraces are marked on the map.",
                "Lost on the way? The pause menu brings you back to a safe place.",
            } },
            new Page { Id = "foes", Icon = "skull", Title = "Enemies", Lines = new[]
            {
                "Skitters leap at you. Step aside, then strike.",
                "Lancers draw a line on the ground before they charge. Leave the line.",
                "Brutes hold a shield in front of them. Break it or go around.",
                "Kites shoot while they fly past. Bring them down from afar.",
                "Syndicate squads call to each other and come from the side. Keep moving.",
                "Enemies with a mark on the ground are stronger and leave better loot.",
            } },
        };
    }
}
