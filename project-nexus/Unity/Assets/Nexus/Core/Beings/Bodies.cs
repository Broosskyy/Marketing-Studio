using System;
using System.Collections.Generic;

namespace Nexus
{
    /// <summary>
    /// Bodies of every kind. BodyPlans holds the people whose movement is tuned by hand, this adds bodies that are no people and bodies made to a size.
    /// Kept apart on purpose until the hero controller can be anything: everything in BodyPlans has to master the walls and gaps of the city.
    /// </summary>
    public static partial class Bodies
    {
        static readonly Dictionary<string, BodyPlan> more = new Dictionary<string, BodyPlan>();
        static readonly Dictionary<(string, int), BodyPlan> grown = new Dictionary<(string, int), BodyPlan>();
        public static IEnumerable<BodyPlan> More => more.Values;
        public static IEnumerable<BodyPlan> All { get { foreach (var b in BodyPlans.All) yield return b; foreach (var b in more.Values) yield return b; } }

        static Bodies()
        {
            // Working titles. Every body is described by what it has, never by what it lacks.
            Add(new BodyPlan { Id = "tessel", Name = "Tessel", Skeleton = "parts", Weight = WeightClass.Floating, Height = 2.1f, Radius = .45f, Mass = 260, Move = Pace(4.6f, 9.5f, 8.4f), Camera = View(2.1f) },
                Sockets.On("face_0", null, SocketFor.Crown | SocketFor.Emit, 0, .80f, .16f, .7f, .2f), Sockets.On("face_1", null, SocketFor.Trunk | SocketFor.Store, 0, .52f, .2f, .7f, .6f),
                Sockets.On("face_2", null, SocketFor.Leg | SocketFor.Drape, 0, .22f, -.1f, .7f, .4f),
                Sockets.Orbit(0, .42f, .62f, .1f), Sockets.Orbit(1, -.42f, .62f, .1f), Sockets.Orbit(2, 0, 1.12f), Sockets.Core(.52f));

            Add(new BodyPlan { Id = "murmur", Name = "Murmur", Skeleton = "swarm", Weight = WeightClass.Floating, Height = 1.9f, Radius = .45f, Mass = 9, Move = Pace(6.2f, 13, 7.5f), Camera = View(1.9f) },
                new BodySocket { Id = "hold", For = SocketFor.Wield | SocketFor.Store | SocketFor.Arm | SocketFor.Emit, Ways = new[] { Carry.Orbit, Carry.Manifest }, X = .3f, Y = .55f, Z = .12f, Reach = .8f, Bear = .5f }, Sockets.Core(.55f));

            Add(new BodyPlan { Id = "rill", Name = "Rill", Skeleton = "blobs", Weight = WeightClass.Medium, Height = 1.7f, Radius = .45f, Mass = 190, Move = Pace(5.4f, 11, 7), Camera = View(1.7f) },
                new BodySocket { Id = "crest", Bone = "blob_0", For = SocketFor.Crown | SocketFor.Emit, Ways = new[] { Carry.Absorb, Carry.Manifest }, Y = .88f, Reach = .5f, Bear = .3f },
                new BodySocket { Id = "arm_r", Bone = "blob_3", For = SocketFor.Wield | SocketFor.Arm | SocketFor.Emit, Ways = new[] { Carry.Hand, Carry.Manifest }, X = .3f, Y = .55f, Z = .1f, Reach = 1, Bear = .15f },
                new BodySocket { Id = "arm_l", Bone = "blob_4", For = SocketFor.Wield | SocketFor.Arm | SocketFor.Emit, Ways = new[] { Carry.Hand, Carry.Manifest }, X = -.3f, Y = .55f, Z = .1f, Reach = 1, Bear = .15f }, Sockets.Core(.5f));

            Add(new BodyPlan { Id = "thimble", Name = "Thimble", Skeleton = "parts", Weight = WeightClass.Light, Height = .3f, Radius = .09f, Mass = .6f, Move = Pace(5.2f, 8.6f, 7.8f, .3f), Camera = View(.3f) },
                Sockets.Grip("grip_r", "arm_r", .30f, .42f, .1f), Sockets.Grip("grip_l", "arm_l", -.30f, .42f, .1f), Sockets.On("head", "lamp", SocketFor.Crown | SocketFor.Emit, 0, .86f, .06f, .5f, .2f),
                Sockets.On("back", "shell", SocketFor.Trunk | SocketFor.Store | SocketFor.Drape, 0, .55f, -.16f, 1, .5f), Sockets.On("legs", "leg_r", SocketFor.Leg, .1f, .12f, 0), Sockets.Core(.5f, "shell"));

            Add(new BodyPlan { Id = "sedge", Name = "Sedge", Skeleton = "parts", Weight = WeightClass.Medium, Height = 2.5f, Radius = .5f, Mass = 210, Move = Pace(4.8f, 9, 8.2f, 2.5f), Camera = View(2.5f) },
                Sockets.Grip("grip_r", "hand_r", .30f, .42f), Sockets.Grip("grip_l", "hand_l", -.30f, .42f), Sockets.On("head", "head", SocketFor.Crown, 0, .82f, .1f, .4f, .1f), Sockets.On("chest", "trunk", SocketFor.Trunk, 0, .6f, .1f, .5f, .6f),
                Sockets.On("back", "trunk", SocketFor.Store | SocketFor.Drape, 0, .62f, -.12f, .9f, .3f), Sockets.On("legs", "leg_0", SocketFor.Leg, .12f, .2f, 0), Sockets.Core(.6f, "trunk"));

            Add(new BodyPlan { Id = "gimbal", Name = "Gimbal", Skeleton = "parts", Weight = WeightClass.Heavy, Height = 1.9f, Radius = .5f, Mass = 420, Move = Pace(5.2f, 12, 7), Camera = View(1.9f) },
                Sockets.On("rail_r", "arm_0", SocketFor.Wield | SocketFor.Arm | SocketFor.Emit, .42f, .62f, .1f, 1.2f, .3f), Sockets.On("rail_l", "arm_1", SocketFor.Wield | SocketFor.Arm | SocketFor.Emit, -.42f, .62f, .1f, 1.2f, .3f),
                Sockets.On("rail_top", "arm_2", SocketFor.Wield | SocketFor.Store | SocketFor.Emit, 0, .98f, -.1f, 1.2f, .3f), Sockets.On("visor", "eye", SocketFor.Crown, 0, .7f, .22f, .5f, .1f),
                Sockets.On("hull", "ring_0", SocketFor.Trunk | SocketFor.Drape, 0, .5f, 0, .9f, .8f), Sockets.Core(.55f, "eye"));

            Add(new BodyPlan { Id = "tor", Name = "Tor", Skeleton = "parts", Weight = WeightClass.Giant, Height = 30, Radius = 5.5f, Mass = 160000, Move = Pace(4.2f, 6.4f, 5, 30), Camera = View(30) },
                Sockets.Grip("grip_r", "hand_r", .30f, .36f), Sockets.Grip("grip_l", "hand_l", -.30f, .36f), Sockets.On("head", "head", SocketFor.Crown | SocketFor.Emit, 0, .9f, .06f), Sockets.On("chest", "chest", SocketFor.Trunk, 0, .68f, .1f),
                Sockets.On("back", "chest", SocketFor.Store | SocketFor.Drape, 0, .74f, -.1f, .9f), Sockets.On("legs", "foot_r", SocketFor.Leg, .1f, .05f, 0), Sockets.Core(.66f, "chest"));
            Playable();
        }

        static void Add(BodyPlan b, params BodySocket[] s)
        {
            if (BodyPlans.Has(b.Id) || more.ContainsKey(b.Id)) throw new ArgumentException("body exists: "+b.Id);
            more[b.Id] = b;
            Sockets.Set(b.Id, s);
        }
        public static bool Has(string id) => id != null && (more.ContainsKey(id) || BodyPlans.Has(id));
        public static BodyPlan Get(string id) => id != null && more.TryGetValue(id, out var b) ? b : BodyPlans.Get(id);

        /// <summary>
        /// A body at another size, in steps of a hundredth. Heights and lengths grow with it, speeds with the root, mass with the cube.
        /// The sockets stay those of the original, their numbers are shares of the height.
        /// </summary>
        public static BodyPlan Grown(string id, float size)
        {
            var b = Get(id);
            int key = (int)MathF.Round(size*100);
            if (key == 100) return b;
            if (grown.TryGetValue((b.Id, key), out var g)) return g;
            float k = Math.Min(Sizes.Most/b.Height, Math.Max(Sizes.Least/b.Height, key*.01f)), v = MathF.Sqrt(k), cam = Sizes.View(b.Height*k)/Sizes.View(b.Height);
            var m = b.Move;
            g = new BodyPlan
            {
                Id = b.Id, Name = b.Name, Skeleton = b.Skeleton, Height = b.Height*k, Radius = b.Radius*k, Mass = Sizes.Mass(b.Mass, k), Weight = b.Height*k > 8 ? WeightClass.Giant : b.Weight, Fit = b.Fit, Gait = b.Gait, Voice = b.Voice,
                Move = new MoveDef { Run = m.Run*v, Sprint = m.Sprint*v, Crouch = m.Crouch*v, Aim = m.Aim*v, Jump = m.Jump*v, AirJump = m.AirJump*v, AirSpeed = m.AirSpeed*v, Slide = m.Slide*v, Gravity = m.Gravity },
                Camera = new CameraDef { Height = b.Camera.Height*k, Distance = b.Camera.Distance*cam, Side = b.Camera.Side*cam },
            };
            return grown[(b.Id, key)] = g;
        }

        /// <summary>Speeds as a person of the usual height would have them, turned into those of this height.</summary>
        static MoveDef Pace(float run, float sprint, float jump, float height = Sizes.Person)
        {
            float v = Sizes.Pace(height);
            return new MoveDef { Run = run*v, Sprint = sprint*v, Crouch = run*.45f*v, Aim = run*.65f*v, Jump = jump*v, AirJump = jump*.92f*v, AirSpeed = 6*v, Slide = 11*v };
        }
        static CameraDef View(float height)
        {
            float d = Sizes.View(height);
            return new CameraDef { Height = .84f*height, Distance = 3.3f*d, Side = .48f*d };
        }
    }
}
