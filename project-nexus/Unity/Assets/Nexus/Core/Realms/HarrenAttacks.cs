namespace Nexus
{
    /// <summary>What the enemies of Harrenmark do, in the same table as everybody else's attacks. Damage counts at level 1 on Normal.</summary>
    public static class HarrenAttacks
    {
        static bool done;
        static void A(string id, Threat kind, float warn, float damage, float radius = 0, float push = 0, float speed = 0, int count = 1, Element element = Element.Impact)
            => Attacks.Add(new AttackDef { Id = id, Kind = kind, Warn = warn, Damage = damage, Radius = radius, Push = push, Speed = speed, Count = count, Element = element });

        /// <summary>Safe to call more than once.</summary>
        public static void Add()
        {
            if (done) return;
            done = true;
            // suits of armour with nobody inside
            A("suit.cut", Threat.Melee, .52f, 16, 1.75f, 6, element: Element.Blade);
            A("suit.bash", Threat.Melee, .55f, 14, 1.6f, 15);
            A("suit.sweep", Threat.Melee, .62f, 23, 2.4f, 10, element: Element.Blade);
            A("suit.fell", Threat.Area, .95f, 30, 2.8f, 13);
            A("collector.debt", Threat.Heavy, 1, 34, 2.2f, 16, element: Element.Blade);
            // people who would rather not work
            A("robber.hit", Threat.Melee, .5f, 13, 1.65f, 6);
            A("robber.jar", Threat.Area, .85f, 12, 2.8f, 7, 15);
            A("robber.bees", Threat.Area, .7f, 3, 2.4f, 0, count: 6);
            A("leader.swing", Threat.Melee, .56f, 21, 2.2f, 10);
            A("leader.slam", Threat.Area, 1, 32, 4, 15);
            // wolves of the Rootwood
            A("wolf.bite", Threat.Melee, .5f, 14, 1.6f, 7);
            A("wolf.root", Threat.Area, .95f, 22, 2.4f, 13);
            // The Bridge Toll
            A("toll.fist", Threat.Area, 1.15f, 40, 4.4f, 16);
            A("toll.sweep", Threat.Heavy, 1.3f, 36, 4, 22);
            A("toll.stones", Threat.Area, 1.1f, 26, 3.4f, 12, 24, count: 5, element: Element.Blast);
            A("toll.pound", Threat.Area, 1.2f, 24, 3.2f, 14, count: 3);
            A("toll.bell", Threat.Area, 1.3f, 30, 6, 14, count: 3, element: Element.Shock);
            A("toll.spout", Threat.Area, 1, 20, 2.6f, 18);
        }
    }
}
