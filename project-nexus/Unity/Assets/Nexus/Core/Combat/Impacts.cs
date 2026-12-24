using System;

namespace Nexus
{
    /// <summary>What a blow turned out to be. Decided once per blow; picture, sound, camera, vibration, number and hit marker all follow from it.</summary>
    public enum Blow { Light, Medium, Heavy, Critical, Kill, Blocked, Shield, Armour, Immune, Parried, Broken }

    /// <summary>Where a blow came from. Decides whether the picture may hold for a moment.</summary>
    public enum Source { Unknown, Gun, Melee, Power, Blast, Vehicle, World }

    /// <summary>What a body does when it is hit, from nothing to lying down.</summary>
    public enum Reaction { None, Flinch, Stagger, Knock, Launch, Fall }

    /// <summary>How one strength class feels. Times in seconds, camera and vibration from 0 to 1 at the point of impact.</summary>
    public sealed class ImpactDef
    {
        public Blow Blow;
        /// <summary>The picture holds this long, only for blows within arm's reach.</summary>
        public float Stop;
        public float Shake, Punch, Low, High, Buzz;
        /// <summary>Size of the particles. 1 is a rifle bullet, and it stays small on purpose: a blow is felt through the pose, the sound and the camera.</summary>
        public float Size = 1;
        /// <summary>Light on the body at the point of impact, 0 to 1. Never the whole body.</summary>
        public float Glow = .5f;
        /// <summary>Sound on top of the sound of the material. Null for none.</summary>
        public string Layer;
        public float Volume = .5f, Pitch = 1;
        /// <summary>Size of the damage number and time of the hit marker.</summary>
        public float Number = 1, Mark = .14f;
    }

    /// <summary>All that is known about a blow after the rules have been applied.</summary>
    public struct BlowFacts
    {
        public float Damage, Max, Stagger, Push;
        /// <summary>Share of the damage that got through, 1 without any protection.</summary>
        public float Kept;
        public bool Crit, Heavy, Kill, Shielded, Blocked, Parried, Broken;
    }

    /// <summary>
    /// The one place that turns a blow into strength, pause and reaction. No engine types, so that guns, blades, powers, vehicles, bosses,
    /// the server and the tests all use the same numbers.
    /// </summary>
    public static class Impacts
    {
        static readonly ImpactDef[] all =
        {
            new ImpactDef { Blow = Blow.Light, Shake = .02f, Low = 0, High = .15f, Buzz = .04f, Size = .7f, Glow = .25f, Number = .85f, Mark = .10f },
            new ImpactDef { Blow = Blow.Medium, Stop = .030f, Shake = .08f, Low = .15f, High = .3f, Buzz = .06f, Size = 1, Glow = .4f, Layer = "impact_medium", Volume = .4f, Number = 1, Mark = .14f },
            new ImpactDef { Blow = Blow.Heavy, Stop = .065f, Shake = .2f, Punch = .35f, Low = .55f, High = .4f, Buzz = .1f, Size = 1.5f, Glow = .6f, Layer = "impact_heavy", Volume = .7f, Number = 1.2f, Mark = .18f },
            new ImpactDef { Blow = Blow.Critical, Stop = .055f, Shake = .14f, Punch = .25f, Low = .35f, High = .7f, Buzz = .08f, Size = 1.4f, Glow = .75f, Layer = "impact_crit", Volume = .55f, Number = 1.4f, Mark = .2f },
            new ImpactDef { Blow = Blow.Kill, Stop = .085f, Shake = .16f, Punch = .3f, Low = .6f, High = .5f, Buzz = .12f, Size = 1.6f, Glow = .6f, Layer = "impact_kill", Volume = .55f, Number = 1.3f, Mark = .28f },
            new ImpactDef { Blow = Blow.Blocked, Stop = .035f, Shake = .1f, Low = .4f, High = .2f, Buzz = .08f, Size = .9f, Glow = 0, Layer = "block", Volume = .8f, Number = .7f, Mark = .1f },
            new ImpactDef { Blow = Blow.Shield, Stop = 0, Shake = .04f, Low = .1f, High = .35f, Buzz = .05f, Size = .8f, Glow = .1f, Layer = "hit_shield", Volume = .6f, Number = .8f, Mark = .1f },
            new ImpactDef { Blow = Blow.Armour, Stop = .02f, Shake = .06f, Low = .3f, High = .1f, Buzz = .05f, Size = .8f, Glow = .1f, Layer = "impact_armour", Volume = .6f, Number = .75f, Mark = .1f },
            new ImpactDef { Blow = Blow.Immune, Stop = 0, Shake = 0, Low = 0, High = .1f, Buzz = .03f, Size = .4f, Glow = 0, Layer = "impact_immune", Volume = .5f, Number = .7f, Mark = .08f },
            new ImpactDef { Blow = Blow.Parried, Stop = .1f, Shake = .18f, Punch = .5f, Low = .4f, High = .9f, Buzz = .12f, Size = 1.4f, Glow = 0, Layer = "parry", Volume = 1, Number = 1, Mark = .2f },
            new ImpactDef { Blow = Blow.Broken, Stop = .09f, Shake = .35f, Punch = .5f, Low = .8f, High = .5f, Buzz = .2f, Size = 1.6f, Glow = .5f, Layer = "guard_break", Volume = .9f, Number = 1.2f, Mark = .24f },
        };
        public static ImpactDef Of(Blow b) => all[(int)b];

        /// <summary>Strength class of a blow. Protection first, then the end of a life, then the good spot, then plain force.</summary>
        public static Blow Grade(in BlowFacts f)
        {
            if (f.Parried) return Blow.Parried;
            if (f.Broken) return Blow.Broken;
            if (f.Kill) return Blow.Kill;
            if (f.Blocked) return Blow.Blocked;
            if (f.Kept <= .02f) return Blow.Immune;
            if (f.Shielded) return Blow.Shield;
            if (f.Kept < .5f) return Blow.Armour;
            if (f.Crit) return Blow.Critical;
            float share = f.Damage/Math.Max(1, f.Max);
            if (f.Heavy || f.Stagger >= 60 || f.Push >= 14 || share >= .22f && f.Damage >= 40) return Blow.Heavy;
            if (f.Stagger >= 25 || share >= .08f && f.Damage >= 15 || f.Damage >= 60) return Blow.Medium;
            return Blow.Light;
        }

        /// <summary>Beyond this distance a blow never holds the picture.</summary>
        public const float Reach = 7;
        /// <summary>
        /// Seconds the picture holds. Bullets never stop time, because a burst would stutter; nothing does online, because every machine
        /// shares one clock there. The pause fades with distance, so that a fight on the other side of the street stays smooth.
        /// </summary>
        public static float Stop(Blow b, Source s, float distance, bool online)
        {
            if (online || s == Source.Unknown || s == Source.Gun || s == Source.World || distance >= Reach) return 0;
            float near = Math.Min(1, (Reach-distance)/(Reach-3));
            float share = s == Source.Melee ? 1 : s == Source.Vehicle ? .8f : b >= Blow.Heavy && b <= Blow.Kill ? .6f : 0;
            return Of(b).Stop*share*near;
        }

        /// <summary>What the body does. Force counts against weight: what throws a courier only makes a siege machine nod.</summary>
        public static Reaction React(float stagger, float push, float weight, bool airborne = false)
        {
            float w = Math.Max(.4f, weight), shove = push/w, jolt = stagger/w;
            if (shove > 16) return Reaction.Launch;
            if (shove > 11 || jolt > 100) return Reaction.Fall;
            if (shove > 6 || jolt >= 60) return airborne ? Reaction.Fall : Reaction.Knock;
            if (jolt >= 24 || shove > 3) return Reaction.Stagger;
            return jolt+shove*4 > 1.5f ? Reaction.Flinch : Reaction.None;
        }
        /// <summary>Weight number of enemies for a weight class, for bodies that only know their class.</summary>
        public static float Heft(WeightClass c) => c == WeightClass.Light ? .9f : c == WeightClass.Medium ? 1.5f : c == WeightClass.Heavy ? 3 : c == WeightClass.Giant ? 9 : .8f;

        /// <summary>
        /// Pose impulse of a blow, 0 to about 1.2: how far the upper body is thrown. Grows with force, shrinks with weight, never vanishes.
        /// </summary>
        public static float Jolt(float stagger, float push, float weight) => Math.Max(.05f, Math.Min(1.2f, stagger*.012f+push*.03f))/Math.Max(.7f, weight*.6f);
    }

    /// <summary>Damage numbers of fast weapons run together in one figure instead of covering the enemy.</summary>
    public static class Tally
    {
        /// <summary>Seconds without a hit after which a new figure starts, and the longest time one figure keeps growing.</summary>
        public const float Gap = .28f, Most = 1.6f;
        /// <summary>May this hit join a figure that was last fed "since" seconds ago and is "age" seconds old? Kills and critical hits on their own stay readable.</summary>
        public static bool Joins(float since, float age, Blow was, Blow now) => since < Gap && age < Most && was != Blow.Kill && was != Blow.Immune && now != Blow.Immune;
        /// <summary>The figure takes the stronger class of the two.</summary>
        public static Blow Merge(Blow was, Blow now)
        {
            int Rank(Blow b) => b == Blow.Kill ? 9 : b == Blow.Critical ? 8 : b == Blow.Broken ? 7 : b == Blow.Heavy ? 6 : b == Blow.Medium ? 5 : b == Blow.Light ? 4 : b == Blow.Armour ? 3 : b == Blow.Shield ? 2 : 1;
            return Rank(now) > Rank(was) ? now : was;
        }
        /// <summary>Text size in points: class, a little for the amount, and the player's own scale.</summary>
        public static int Size(Blow b, float amount, float scale) => (int)Math.Round(30*Impacts.Of(b).Number*(1+.12f*Math.Min(2, Math.Log10(Math.Max(1, amount/10))))*scale);
    }
}
