using System;
using System.Collections.Generic;

namespace Nexus
{
    /// <summary>
    /// The common language of attacks. The player learns five signs once and can read every enemy, also ones that come later:
    /// Melee white star, Ranged small amber eye that closes, Area red ring that fills, Heavy (cannot be blocked) red split star, Grab violet ring that closes.
    /// Every kind has its own shape and its own sound, so colour is never the only difference.
    /// </summary>
    public enum Threat { Melee, Ranged, Area, Heavy, Grab }

    /// <summary>One attack of one enemy as data: what it announces, how long, and what answers it.</summary>
    public sealed class AttackDef
    {
        public string Id;
        public Threat Kind;
        /// <summary>Seconds between the first sign and the first moment that can hurt.</summary>
        public float Warn;
        public float Damage, Radius, Push;
        /// <summary>Metres per second of what flies, 0 for a blow. The flight is part of the time to answer.</summary>
        public float Speed;
        /// <summary>How many hits belong to it, for bursts.</summary>
        public int Count = 1;
        /// <summary>Longest wait for a free attack slot. 0 for attacks that never need one.</summary>
        public float Hold = 1.6f;
        public Element Element = Element.Impact;

        public bool Parry => Kind == Threat.Melee || Kind == Threat.Ranged;
        public bool Block => Kind != Threat.Heavy && Kind != Threat.Grab;
        /// <summary>Share of the damage that a raised guard lets through.</summary>
        public float Through => Kind == Threat.Area ? .45f : .2f;
        /// <summary>Enemy this belongs to.</summary>
        public string Who => Id.Substring(0, Id.IndexOf('.'));
    }

    /// <summary>All attacks. The enemies read their times from here, so the table in the report and the game cannot drift apart.</summary>
    public static class Attacks
    {
        static readonly Dictionary<string, AttackDef> all = new Dictionary<string, AttackDef>();
        public static IEnumerable<AttackDef> All => all.Values;
        public static AttackDef Get(string id) => all.TryGetValue(id, out var a) ? a : throw new ArgumentException("no attack "+id);

        static void A(string id, Threat kind, float warn, float damage, float radius = 0, float push = 0, float speed = 0, int count = 1, Element element = Element.Impact)
            => all.Add(id, new AttackDef { Id = id, Kind = kind, Warn = warn, Damage = damage, Radius = radius, Push = push, Speed = speed, Count = count, Element = element });

        static Attacks()
        {
            // pixel creatures
            A("skitter.leap", Threat.Melee, .5f, 13, 1.3f, 5);
            A("lancer.charge", Threat.Melee, 1, 26, 1.9f, 14);
            A("kite.volley", Threat.Ranged, .45f, 8, speed: 30, count: 9, element: Element.Energy);
            A("kite.dive", Threat.Melee, .7f, 15, 2.2f, 8);
            A("brute.slam", Threat.Area, .95f, 32, 7, 16);
            A("brute.throw", Threat.Area, .8f, 30, 4, 14, 26);
            // cinder syndicate
            A("warden.burst", Threat.Ranged, .46f, 9, speed: 58, count: 7, element: Element.Kinetic);
            A("hornet.burst", Threat.Ranged, .45f, 6, speed: 52, count: 6, element: Element.Kinetic);
            A("hornet.missile", Threat.Area, .7f, 22, 3, 14, 17, element: Element.Blast);
            A("trooper.burst", Threat.Ranged, .45f, 8, speed: 60, count: 4, element: Element.Kinetic);
            A("breacher.blast", Threat.Ranged, .65f, 7, speed: 46, count: 7, element: Element.Kinetic);
            A("breacher.bash", Threat.Melee, .45f, 22, 2, 14);
            A("marksman.shot", Threat.Ranged, 1.78f, 44, speed: 150, element: Element.Kinetic);
            A("engineer.grenade", Threat.Area, .9f, 30, 4.2f, 14, 14, element: Element.Blast);
            A("engineer.pistol", Threat.Ranged, .4f, 7, speed: 50, element: Element.Kinetic);
            A("turret.burst", Threat.Ranged, .45f, 6, speed: 60, count: 5, element: Element.Kinetic);
            A("hound.pounce", Threat.Melee, .5f, 24, 2, 12);
            A("hound.breath", Threat.Area, .75f, 9, 6, 1, count: 8, element: Element.Energy);
            A("wraith.cut", Threat.Melee, .55f, 22, 2.6f, 8, element: Element.Blade);
            A("wraith.marks", Threat.Area, .85f, 24, 2, 10, element: Element.Energy);
            // elites
            A("elite.nova", Threat.Area, .9f, 16, 5.2f, 4, element: Element.Shock);
            A("elite.burst", Threat.Area, .8f, 34, 5, 14, element: Element.Blast);
            // the Postmaster
            A("postmaster.stamp", Threat.Area, .8f, 24, 4, 12);
            A("postmaster.sweep", Threat.Melee, .5f, 18, 3.4f, 12);
            A("postmaster.lunge", Threat.Melee, .55f, 22, 2.8f, 14);
            A("postmaster.cards", Threat.Ranged, .5f, 9, speed: 34, count: 5, element: Element.Blade);
            A("postmaster.beam", Threat.Heavy, .9f, 9, count: 12, element: Element.Energy);
            A("postmaster.dive", Threat.Area, 1.2f, 30, 6, 16);
            A("postmaster.post", Threat.Area, .95f, 26, 3, 12, element: Element.Blast);
            A("postmaster.vent", Threat.Area, .55f, 6, 3.4f, 13, element: Element.Blast);
            // Mawgrid
            A("mawgrid.charge", Threat.Heavy, 1.1f, 34, 5, 24);
            A("mawgrid.bite", Threat.Grab, 1, 34, 5, 18);
            A("mawgrid.stomp", Threat.Area, .9f, 30, 9, 16);
            A("mawgrid.tail", Threat.Heavy, .95f, 28, 8, 20);
            A("mawgrid.beam", Threat.Heavy, .9f, 14, count: 10, element: Element.Energy);
            A("mawgrid.volley", Threat.Ranged, .5f, 10, speed: 34, count: 12, element: Element.Energy);
            A("mawgrid.rain", Threat.Area, 1, 24, 4, 12, 30, element: Element.Blast);
            A("mawgrid.dive", Threat.Heavy, 1.1f, 40, 9, 22);
        }

        /// <summary>
        /// Shortest fair warning. Seeing a sign and choosing an answer takes a person about a quarter of a second, the parry window opens after that;
        /// leaving a circle takes longer the wider it is, and what cannot be blocked needs time for the only answer left.
        /// </summary>
        public static float Least(AttackDef a)
        {
            float need = a.Kind == Threat.Melee ? .45f : a.Kind == Threat.Ranged ? .4f : a.Kind == Threat.Area ? .5f+a.Radius*.05f : a.Kind == Threat.Heavy ? .85f : .95f;
            if (a.Kind == Threat.Ranged) need += Math.Max(0, a.Damage-20)*.01f;
            return need;
        }

        /// <summary>
        /// Warning in play. Easier difficulties give more of it, never less than the table on any, and somebody who strikes from outside the picture waits a little longer.
        /// </summary>
        public static float Wait(AttackDef a, int difficulty, bool inView)
        {
            float slack = difficulty <= 0 ? 1.25f : 1;
            return a.Warn*slack+(inView ? 0 : .18f);
        }

        /// <summary>
        /// How many may attack at once: four on Normal, one less when the hero is nearly beaten. Those outside the picture count double, so that a crowd behind
        /// the back cannot fire together.
        /// </summary>
        public static int Slots(int difficulty, float health) => Math.Max(2, 3+Math.Max(0, difficulty)+(health < .25f ? -1 : 0));
        public static int Price(bool inView) => inView ? 1 : 2;
    }
}
