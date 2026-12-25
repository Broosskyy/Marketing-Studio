using System.Collections.Generic;

namespace Nexus
{
    /// <summary>What one situation makes of the camera of a body. Factors apply to the numbers of the body (CameraDef), so a mode fits a small and a giant one.</summary>
    public sealed class CameraMode
    {
        public string Id;
        /// <summary>Which distance of the body counts: on foot, aiming or in flight.</summary>
        public CameraBase Base;
        /// <summary>Factors on distance and shoulder offset, metres added to distance and height.</summary>
        public float Distance = 1, Side = 1, More, Height;
        /// <summary>Degrees added to the field of view, and tilt towards the wall.</summary>
        public float Fov, Roll;
        /// <summary>Seconds to change into this mode.</summary>
        public float Enter = .6f;
        /// <summary>Seconds the camera takes to follow the body sideways and up or down.</summary>
        public float Lag = .11f, Rise = .17f;
    }
    public enum CameraBase { Foot, Aim, Fly }

    /// <summary>All situations. The names are fixed, tests and other code ask for them.</summary>
    public static class CameraModes
    {
        static readonly Dictionary<string, CameraMode> all = new Dictionary<string, CameraMode>();
        public static IEnumerable<CameraMode> All => all.Values;
        public static CameraMode Of(string id) => all.TryGetValue(id, out var m) ? m : Explore;

        static CameraMode Add(CameraMode m) => all[m.Id] = m;

        // on foot
        public static readonly CameraMode Explore = Add(new CameraMode { Id = "explore", Enter = .75f });
        public static readonly CameraMode Sprint = Add(new CameraMode { Id = "sprint", Distance = 1.05f, Side = .85f, Fov = 5, Enter = .7f });
        public static readonly CameraMode Slide = Add(new CameraMode { Id = "slide", Distance = .95f, Height = -.5f, Fov = 4, Enter = .28f });
        public static readonly CameraMode Crouch = Add(new CameraMode { Id = "crouch", Distance = .9f, Height = -.4f, Enter = .35f });
        public static readonly CameraMode Fall = Add(new CameraMode { Id = "fall", Distance = 1.12f, Fov = 4, Enter = .6f, Rise = .12f });
        public static readonly CameraMode Climb = Add(new CameraMode { Id = "climb", Distance = 1.05f, Side = .7f, Enter = .4f, Lag = .16f, Rise = .3f });
        public static readonly CameraMode Wall = Add(new CameraMode { Id = "wall", Distance = 1.1f, Side = .55f, Fov = 4, Roll = 5, Enter = .4f });
        public static readonly CameraMode Line = Add(new CameraMode { Id = "line", Distance = 1.12f, Side = .6f, Fov = 5, Enter = .35f, Lag = .14f, Rise = .14f });
        // fights
        public static readonly CameraMode Fight = Add(new CameraMode { Id = "fight", Distance = 1.1f, Fov = 2, Enter = 1 });
        public static readonly CameraMode Melee = Add(new CameraMode { Id = "melee", Distance = 1.06f, Side = .6f, Enter = .45f });
        public static readonly CameraMode Lock = Add(new CameraMode { Id = "lock", Distance = 1.14f, Side = 1.15f, Fov = 2, Enter = .6f });
        public static readonly CameraMode Boss = Add(new CameraMode { Id = "boss", Distance = 1.2f, Height = .1f, Side = 1.1f, Fov = 3, Enter = 1 });
        public static readonly CameraMode Giant = Add(new CameraMode { Id = "giant", More = 4.4f, Height = .25f, Side = 1.9f, Fov = 3, Enter = 1.1f });
        /// <summary>A giant beside a narrow way with a wall: close enough to stay inside of the parapet, high enough to look over it.</summary>
        public static readonly CameraMode Deck = Add(new CameraMode { Id = "deck", Distance = 1.05f, More = .8f, Height = 1.1f, Side = 1.5f, Fov = 9, Enter = 1.1f });
        // aiming, by the size of the weapon
        public static readonly CameraMode AimLight = Add(new CameraMode { Id = "aim_light", Base = CameraBase.Aim, Distance = .95f, Side = .92f, Enter = .22f, Lag = .08f });
        public static readonly CameraMode Aim = Add(new CameraMode { Id = "aim", Base = CameraBase.Aim, Enter = .24f, Lag = .08f });
        public static readonly CameraMode AimHeavy = Add(new CameraMode { Id = "aim_heavy", Base = CameraBase.Aim, Distance = 1.2f, Side = 1.12f, Enter = .3f, Lag = .08f });
        public static readonly CameraMode Scope = Add(new CameraMode { Id = "scope", Base = CameraBase.Aim, Distance = .17f, Side = .18f, Enter = .2f, Lag = .05f, Rise = .08f });
        // in the air
        public static readonly CameraMode Fly = Add(new CameraMode { Id = "fly", Base = CameraBase.Fly, Height = -.37f, Side = .52f, Fov = 5, Enter = .7f, Lag = .19f, Rise = .19f });
        public static readonly CameraMode Fast = Add(new CameraMode { Id = "fast", Base = CameraBase.Fly, Height = -.37f, Side = .4f, Fov = 7, Enter = .6f, Lag = .15f, Rise = .15f });
        // the rest
        public static readonly CameraMode Change = Add(new CameraMode { Id = "change", Distance = 1.2f, Side = .2f, Fov = -4, Enter = .7f });
        public static readonly CameraMode Down = Add(new CameraMode { Id = "down", Distance = 1.3f, Height = -.8f, Side = 0, Fov = -5, Enter = 1.4f, Rise = .5f });
        public static readonly CameraMode Ride = Add(new CameraMode { Id = "ride", Side = 0, Enter = .8f, Lag = 0, Rise = .2f });
    }
}
