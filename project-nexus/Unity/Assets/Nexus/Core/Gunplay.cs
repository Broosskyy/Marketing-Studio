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
            var r = Catalog.Weapons.TryGetValue(weapon, out var d) ? Feel(d) : feels[(int)GunClass.Rifle];
            x = side*(float)Math.Sin(shot*2*Math.PI/period)*(.12f+.5f*ramp)*r.Side;
            y = (shot < r.Climb ? 1 : r.Settled)*r.Rise;
        }

        static readonly RecoilDef[] feels =
        {
            // One hand, light: snaps up and is back at once.
            new RecoilDef { Class = GunClass.Pistol, Rise = 1.15f, Side = .8f, Climb = 3, Settled = .8f, Back = .030f, Twist = 1.2f, Snap = 7.5f, Damp = .55f, Shake = .05f, Punch = .15f, Low = .15f, High = .35f, Buzz = .06f },
            // Short and fast: hardly climbs, wanders to the side.
            new RecoilDef { Class = GunClass.Smg, Rise = .8f, Side = 1.35f, Climb = 6, Settled = .5f, Back = .014f, Twist = .8f, Snap = 10, Damp = .5f, Shake = .03f, Punch = .05f, Low = .05f, High = .3f, Buzz = .04f },
            new RecoilDef { Class = GunClass.Rifle, Rise = 1, Side = 1, Climb = 8, Settled = .55f, Back = .022f, Twist = .6f, Snap = 8, Damp = .55f, Shake = .045f, Punch = .08f, Low = .12f, High = .35f, Buzz = .05f },
            // One heavy push into the shoulder, slow way back.
            new RecoilDef { Class = GunClass.Shotgun, Rise = 1.25f, Side = .5f, Climb = 20, Settled = 1, Back = .070f, Twist = 2.4f, Snap = 4.2f, Damp = .6f, Shake = .14f, Punch = .8f, Low = .7f, High = .3f, Buzz = .12f },
            new RecoilDef { Class = GunClass.Precision, Rise = 1.3f, Side = .4f, Climb = 20, Settled = 1, Back = .060f, Twist = 1.4f, Snap = 3.6f, Damp = .65f, Shake = .12f, Punch = .7f, Low = .6f, High = .25f, Buzz = .1f },
            // Thumps low, the barrel hardly rises.
            new RecoilDef { Class = GunClass.Launcher, Rise = .8f, Side = .5f, Climb = 20, Settled = 1, Back = .085f, Twist = .8f, Snap = 3.2f, Damp = .7f, Shake = .13f, Punch = .5f, Low = .8f, High = .1f, Buzz = .14f },
            // No powder: a single hard jolt after the charge, then a long settling.
            new RecoilDef { Class = GunClass.Rail, Rise = 1.4f, Side = .3f, Climb = 20, Settled = 1, Back = .110f, Twist = .5f, Snap = 2.6f, Damp = .75f, Shake = .2f, Punch = 1.1f, Low = .9f, High = .6f, Buzz = .18f },
        };
        /// <summary>How the recoil of a weapon feels. Read from what the weapon is, so that a new one has a class without an entry of its own.</summary>
        public static RecoilDef Feel(WeaponDef d) => feels[(int)Class(d)];
        public static GunClass Class(WeaponDef d)
        {
            if (d.Mode == FireMode.Charge) return GunClass.Rail;
            if (d.Mode == FireMode.Projectile) return GunClass.Launcher;
            if (d.Pellets > 1) return GunClass.Shotgun;
            if (d.Mode == FireMode.Semi) return d.Zoom >= 3 ? GunClass.Precision : GunClass.Pistol;
            return d.Aim == "aim_pistol" ? GunClass.Smg : GunClass.Rifle;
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

    public enum GunClass { Pistol, Smg, Rifle, Shotgun, Precision, Launcher, Rail }

    /// <summary>Recoil of a weapon class. The pose (Back, Twist, Snap, Damp) belongs to the arms, the rest to camera and controller. Kick of the weapon scales all of it.</summary>
    public sealed class RecoilDef
    {
        public GunClass Class;
        /// <summary>Climb of the first shots, share of it once the arms have settled, and after how many shots that is.</summary>
        public float Rise = 1, Side = 1, Settled = .55f;
        public int Climb = 8;
        /// <summary>Metres into the shoulder, degrees of roll, and the spring that brings the weapon back.</summary>
        public float Back, Twist, Snap, Damp;
        public float Shake, Punch, Low, High, Buzz;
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
