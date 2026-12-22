using System;

namespace Nexus
{
    /// <summary>Weapon arithmetic without engine types: falloff, hit zones, recoil patterns, bloom. Shared by the game, the bots and the tests.</summary>
    public static class Gunplay
    {
        /// <summary>Full damage up to 35% of the range (pellets 18%), then down to 55% (pellets 25%) at the end of it.</summary>
        public static float Falloff(WeaponDef d, float distance)
        {
            if (d.Mode == FireMode.Charge || d.Mode == FireMode.Projectile || d.Pierce >= 2) return 1;
            bool pellets = d.Pellets > 1;
            float near = d.Range*(pellets ? .18f : .35f), low = pellets ? .25f : .55f;
            float k = Math.Max(0, Math.Min(1, (distance-near)/Math.Max(1, d.Range-near)));
            return 1+(low-1)*k;
        }

        /// <summary>Damage factor of a hit zone. Head and weak spots use the weapon's own critical factor.</summary>
        public static float ZoneFactor(WeaponDef d, HitZone z, RuleProfile rules)
        {
            switch (z)
            {
                case HitZone.Head: return d.Crit*rules.HeadShot;
                case HitZone.Weak: return d.Crit;
                case HitZone.Limb: return .8f;
                default: return 1;
            }
        }

        /// <summary>
        /// Repeatable recoil: x is the sideways kick in degrees per unit of weapon kick, y the upward one.
        /// The first shots climb, then the pattern sways left and right. Learnable because it never changes.
        /// </summary>
        public static void Recoil(string weapon, int shot, out float x, out float y)
        {
            int seed = 0;
            foreach (char c in weapon) seed = seed*31+c & 0xffff;
            float side = (seed & 1) == 0 ? 1 : -1, period = 7+seed%5;
            float ramp = Math.Min(1, shot/4f);
            x = side*(float)Math.Sin(shot*2*Math.PI/period)*(.12f+.5f*ramp);
            y = shot < 8 ? 1 : .55f;
        }

        /// <summary>Spread in degrees. Aiming takes the first shot almost to the point of aim.</summary>
        public static float Spread(WeaponDef d, float bloom, bool aiming, bool moving, bool airborne, bool crouched)
        {
            float s = d.Spread*(aiming ? d.Pellets > 1 ? .7f : .18f : 1.25f)+bloom*(aiming ? .7f : 1);
            if (moving) s *= aiming ? 1.25f : 1.35f;
            if (airborne) s *= 1.4f;
            if (crouched) s *= .7f;
            return s;
        }
        public static float BloomAfter(WeaponDef d, float bloom) => Math.Min(bloom+d.Spread*.35f+.05f, 5);
    }

    /// <summary>What a guard notices. Pure numbers so that stealth can be tested without a scene.</summary>
    public static class Senses
    {
        public const float Cone = 58, Near = 2.2f;

        /// <summary>
        /// Growth of suspicion per second for something at this distance and angle off the line of sight.
        /// Low is crouched or sliding. Zero outside the cone or out of range.
        /// </summary>
        public static float Sight(float distance, float angle, float range, bool low, bool moving, float light = 1)
        {
            float reach = range*(low ? .55f : 1)*light;
            if (distance > reach || angle > (distance < Near ? 80 : Cone)) return 0;
            float near = 1-distance/reach, centre = 1-angle/90;
            return (.35f+2.6f*near*near)*centre*(moving ? 1.25f : .8f)*(low ? .6f : 1);
        }

        /// <summary>Is a noise of this radius heard at this distance? Walls swallow two thirds.</summary>
        public static bool Hears(float distance, float loudness, bool blocked) => distance < loudness*(blocked ? .34f : 1);

        /// <summary>Radius in metres of a hero's steps.</summary>
        public static float Steps(float speed, bool low, bool armored)
        {
            if (low || speed < 2.2f) return 0;
            return (speed < 5.4f ? 5 : 13)*(armored ? 1.3f : 1);
        }
    }

    /// <summary>Order in which a squad breaks: every loss and every wound costs nerve, a living leader steadies it.</summary>
    public sealed class Morale
    {
        public float Value { get; private set; } = 1;
        public void Lost(bool leader, int left) => Value = Math.Max(0, Value-(leader ? .45f : .2f)-(left <= 1 ? .15f : 0));
        public void Hurt(float share) => Value = Math.Max(0, Value-share*.12f);
        public void Rest(float dt) => Value = Math.Min(1, Value+dt*.015f);
        public bool Broken => Value < .22f;
    }
}
