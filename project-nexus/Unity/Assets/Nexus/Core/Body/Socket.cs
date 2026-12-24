using System;
using System.Collections.Generic;

namespace Nexus
{
    /// <summary>
    /// How a body holds something. Gear asks for a way, never for a species. The numbers go into messages and stay.
    /// Hand: gripped by something that closes. Mount: fixed to the surface. Orbit: floats beside the body. Manifest: appears only while it is used. Absorb: becomes part of the body.
    /// </summary>
    public enum Carry : byte { Hand, Mount, Orbit, Manifest, Absorb }

    /// <summary>What a place on a body is good for.</summary>
    [Flags]
    public enum SocketFor
    {
        None = 0,
        /// <summary>Can use a thing: aim it, swing it.</summary>
        Wield = 1,
        /// <summary>A thing rests here while it is not used.</summary>
        Store = 2,
        /// <summary>Where the senses are: helmets, visors, crowns.</summary>
        Crown = 4,
        /// <summary>The largest part of the body.</summary>
        Trunk = 8,
        /// <summary>What reaches out and what carries the body.</summary>
        Arm = 16, Leg = 32,
        /// <summary>Something can hang down or trail from here.</summary>
        Drape = 64,
        /// <summary>The innermost point: cores, artefacts, everything that is absorbed.</summary>
        Core = 128,
        /// <summary>Abilities leave the body here.</summary>
        Emit = 256,
    }

    /// <summary>One named place on a body. Lengths are shares of the body height, so that a body can be made at any size.</summary>
    public sealed class BodySocket
    {
        /// <summary>Fixed for ever: saves name it. grip_r, grip_l, back, hip_r, head, core, orbit_0 ...</summary>
        public string Id;
        /// <summary>Joint or part it follows, null for the body itself. The place below is the fallback when the model does not have it.</summary>
        public string Bone;
        public SocketFor For;
        /// <summary>Ways this place can hold something, best first.</summary>
        public Carry[] Ways;
        /// <summary>Place from the feet, z to the front, in body heights.</summary>
        public float X, Y, Z;
        /// <summary>Longest thing it can hold in body heights, and the heaviest as a share of the body mass.</summary>
        public float Reach = 1, Bear = .2f;

        public bool Has(SocketFor f) => (For & f) != 0;
        public bool Takes(Carry w) => Array.IndexOf(Ways, w) >= 0;
        public Nexus.Net.V3 At(float height) => new Nexus.Net.V3(X*height, Y*height, Z*height);
    }

    /// <summary>The sockets of every body. A body without an entry still has a middle and something that floats beside it, so nothing ever runs into null.</summary>
    public static class Sockets
    {
        // First of all, because the sockets below are made from them and fields are filled from top to bottom.
        static readonly Carry[] hand = { Carry.Hand, Carry.Mount, Carry.Manifest }, skin = { Carry.Mount, Carry.Manifest }, air = { Carry.Orbit, Carry.Manifest }, inner = { Carry.Absorb, Carry.Manifest };
        static readonly Dictionary<string, BodySocket[]> of = new Dictionary<string, BodySocket[]>();
        static readonly BodySocket[] human = Human(), bare = { Core(.55f), Orbit(0, .45f, .75f) };

        public static BodySocket[] Of(BodyPlan b)
        {
            if (b == null) return bare;
            if (of.TryGetValue(b.Id, out var s)) return s;
            return b.Skeleton == "human" ? human : bare;
        }
        public static void Set(string body, params BodySocket[] sockets)
        {
            var seen = new HashSet<string>();
            foreach (var s in sockets) if (!seen.Add(s.Id)) throw new ArgumentException("socket twice: "+body+" "+s.Id);
            if (!seen.Contains("core")) throw new ArgumentException("every body needs a core: "+body);
            of[body] = sockets;
        }
        public static BodySocket Get(BodyPlan b, string id)
        {
            foreach (var s in Of(b)) if (s.Id == id) return s;
            return null;
        }
        /// <summary>First place that is good for something, falling back to the core.</summary>
        public static BodySocket For(BodyPlan b, SocketFor f)
        {
            BodySocket core = null;
            foreach (var s in Of(b)) { if (s.Has(f)) return s; if (s.Id == "core") core = s; }
            return core;
        }

        // ---- building blocks
        public static BodySocket Grip(string id, string bone, float x, float y, float z = .04f, float reach = 1.1f, float bear = .22f) =>
            new BodySocket { Id = id, Bone = bone, For = SocketFor.Wield | SocketFor.Arm | SocketFor.Emit, Ways = hand, X = x, Y = y, Z = z, Reach = reach, Bear = bear };
        public static BodySocket On(string id, string bone, SocketFor f, float x, float y, float z, float reach = .8f, float bear = .2f) =>
            new BodySocket { Id = id, Bone = bone, For = f, Ways = skin, X = x, Y = y, Z = z, Reach = reach, Bear = bear };
        public static BodySocket Orbit(int k, float x, float y, float z = 0, float reach = 1.4f, float bear = .3f) =>
            new BodySocket { Id = "orbit_"+k, For = SocketFor.Wield | SocketFor.Store | SocketFor.Emit, Ways = air, X = x, Y = y, Z = z, Reach = reach, Bear = bear };
        public static BodySocket Core(float y, string bone = null) =>
            new BodySocket { Id = "core", Bone = bone, For = SocketFor.Core | SocketFor.Emit, Ways = inner, Y = y, Reach = 9, Bear = 9 };

        /// <summary>The 28 joints of heroes.bytes. Used by every body of that skeleton.</summary>
        static BodySocket[] Human() => new[]
        {
            Grip("grip_r", "hand_r", .22f, .46f), Grip("grip_l", "hand_l", -.22f, .46f),
            On("head", "head", SocketFor.Crown, 0, .93f, .02f, .35f, .08f),
            On("chest", "chest", SocketFor.Trunk, 0, .72f, .08f, .5f, .9f),
            On("back", "chest", SocketFor.Store | SocketFor.Drape, 0, .74f, -.10f, .95f, .35f),
            On("hip_r", "hips", SocketFor.Store, .11f, .52f, 0, .55f, .1f), On("hip_l", "hips", SocketFor.Store, -.11f, .52f, 0, .55f, .1f),
            On("arms", "forearm_r", SocketFor.Arm, .2f, .55f, 0, .3f, .2f), On("legs", "shin_r", SocketFor.Leg, .06f, .25f, 0, .45f, .3f),
            Core(.68f, "chest"), Orbit(0, .42f, 1.0f, -.1f, 1, .1f),
        };
    }
}
