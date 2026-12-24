using System;
using System.Collections.Generic;

namespace Nexus
{
    /// <summary>All abilities. Get returns null for an unknown one: a save of a later version may name it, then the slot stays empty.</summary>
    public static class Abilities
    {
        public static readonly List<AbilityDef> All = new List<AbilityDef>();
        static readonly Dictionary<string, AbilityDef> byId = new Dictionary<string, AbilityDef>();
        static readonly AbilityDef[] byNet = new AbilityDef[256];

        public static AbilityDef Get(string id) => id != null && byId.TryGetValue(id, out var a) ? a : null;
        public static AbilityDef Get(byte net) => byNet[net];
        public static void Add(AbilityDef a)
        {
            if (a.Net == 0 || byId.ContainsKey(a.Id) || byNet[a.Net] != null) throw new ArgumentException("ability exists or has no number: "+a.Id+" "+a.Net);
            All.Add(a); byId[a.Id] = a; byNet[a.Net] = a;
        }

        static Abilities()
        {
            Pilots();
            Book();
        }

        // ---- new ones, working titles. Numbers from 100 on, the first hundred belongs to the powers of the book.
        static void Pilots()
        {
            // Magic. Five lamps are lit one after the other and swear: friends inside are mended and kept, at the end the oath goes out as a ring.
            Add(new AbilityDef { Id = "lantern_oath", Net = 100, Name = "Lantern Oath", Text = "Five lamps protect who stands between them. When they go out, their light throws everybody else back.", Family = AbilityFamily.Magic, Kind = Element.Energy,
                Aim = Targeting.Around, Radius = 5, Ready = .7f, Act = 2.5f, After = .35f, Every = .5f, Cost = 34, Rest = 14, Moving = .5f, Need = new AbilityNeed { From = SocketFor.Arm, Ground = true },
                Parts = new[]
                {
                    new AbilityPart { Do = Do.Guard, Whom = Whom.Friends, Amount = 60, Seconds = 3, Radius = 5 },
                    new AbilityPart { Do = Do.Heal, When = When.Beat, Whom = Whom.Friends, Amount = 9, Radius = 5 },
                    new AbilityPart { Do = Do.Damage, When = When.End, Amount = 70, Radius = 7, Rim = .6f },
                    new AbilityPart { Do = Do.Push, When = When.End, Amount = 13, Radius = 7 },
                } });
            // Growth. Roots run along the ground to the aim and hold what stands there.
            Add(new AbilityDef { Id = "rootrise", Net = 101, Name = "Rootrise", Text = "Roots run through the ground, break out under the target and do not let go.", Family = AbilityFamily.Organic, Kind = Element.Impact,
                Aim = Targeting.Point, Range = 22, Radius = 3.2f, Ready = .55f, Act = .9f, After = .4f, Every = .3f, Cost = 24, Rest = 8, Moving = .2f, Need = new AbilityNeed { From = SocketFor.Leg, Ground = true },
                Parts = new[]
                {
                    new AbilityPart { Do = Do.Damage, When = When.Beat, Amount = 26, Radius = 3.2f, Kind = Element.Impact },
                    new AbilityPart { Do = Do.Ail, When = When.Beat, Ail = Ailment.Hold, Amount = 1, Seconds = 1.6f, Radius = 3.2f },
                    new AbilityPart { Do = Do.Lift, When = When.End, Amount = 7, Radius = 3.2f },
                } });
            // Technology. Three needles, a line between them, everything on the line is sewn together.
            Add(new AbilityDef { Id = "stitchline", Net = 102, Name = "Stitchline", Text = "A needle pulls a live line through up to five targets, then the line is drawn tight.", Family = AbilityFamily.Technology, Kind = Element.Shock,
                Aim = Targeting.One, Range = 28, Radius = 9, Ready = .35f, Act = .8f, After = .5f, Every = .2f, Cost = 26, Rest = 7, Moving = .7f, Need = new AbilityNeed { From = SocketFor.Wield },
                Parts = new[]
                {
                    new AbilityPart { Do = Do.Damage, Spread = Spread.Chain, Count = 5, Amount = 32, Radius = 9 },
                    new AbilityPart { Do = Do.Damage, When = When.Beat, Spread = Spread.Chain, Count = 5, Amount = 9, Radius = 9 },
                    new AbilityPart { Do = Do.Ail, When = When.End, Spread = Spread.Chain, Count = 5, Ail = Ailment.Hold, Amount = Ailments.Full, Seconds = .9f, Radius = 9 },
                    new AbilityPart { Do = Do.Pull, When = When.End, Amount = 9, Radius = 9 },
                } });
            // Geometry. The body becomes the edges of a solid around the target, then the solid closes.
            Add(new AbilityDef { Id = "closing_figure", Net = 103, Name = "Closing Figure", Text = "The edges of a solid stand around the target. Then the figure closes.", Family = AbilityFamily.Shape, Kind = Element.Blade,
                Aim = Targeting.One, Range = 20, Radius = 3.4f, Ready = .45f, Act = 1.1f, After = .45f, Every = .275f, Cost = 28, Rest = 9, Moving = .1f, Need = new AbilityNeed { From = SocketFor.Core },
                Parts = new[]
                {
                    new AbilityPart { Do = Do.Ail, Ail = Ailment.Slow, Amount = .7f, Seconds = 1.2f, Radius = 3.4f },
                    new AbilityPart { Do = Do.Pull, When = When.Beat, Amount = 6, Radius = 3.4f },
                    new AbilityPart { Do = Do.Damage, When = When.Beat, Amount = 14, Radius = 3.4f },
                    new AbilityPart { Do = Do.Damage, When = When.End, Amount = 95, Radius = 2.4f, Rim = .5f },
                } });
            // Cosmos. A disc covers the light, weight goes, everything falls towards it, then the light comes back at once.
            Add(new AbilityDef { Id = "small_eclipse", Net = 104, Name = "Small Eclipse", Text = "A dark disc takes the weight from everything around it. When the light returns, it returns all at once.", Family = AbilityFamily.Gravity, Kind = Element.Gravity,
                Aim = Targeting.Point, Range = 30, Radius = 6, Ready = .8f, Act = .2f, After = .5f, Cost = 42, Rest = 18, Moving = .3f, Need = new AbilityNeed { From = SocketFor.Crown },
                Parts = new[]
                {
                    new AbilityPart { Do = Do.Field, Radius = 6, Seconds = 2.6f, Every = .1f, Parts = new[]
                    {
                        new AbilityPart { Do = Do.Gravity, When = When.Beat, Whom = Whom.Everybody, Amount = .08f, Every = .1f },
                        new AbilityPart { Do = Do.Pull, When = When.Beat, Amount = 1.6f },
                        new AbilityPart { Do = Do.Damage, When = When.Beat, Amount = 3 },
                        new AbilityPart { Do = Do.Damage, When = When.End, Amount = 150, Radius = 7, Rim = .4f, Kind = Element.Energy },
                        new AbilityPart { Do = Do.Push, When = When.End, Amount = 15, Radius = 7 },
                    } },
                } });
            // Creation and destruction. The ground is only lent: it is lifted out, thrown, and stays as a wall where it lands.
            Add(new AbilityDef { Id = "borrowed_ground", Net = 105, Name = "Borrowed Ground", Text = "Lifts a piece out of the ground and throws it. It stays where it lands, the hole stays where it was.", Family = AbilityFamily.Matter, Kind = Element.Impact,
                Aim = Targeting.Point, Range = 26, Radius = 3, Ready = .6f, Act = .9f, After = .5f, Cost = 30, Rest = 10, Moving = 0, Load = 3000, Need = new AbilityNeed { From = SocketFor.Arm, Ground = true },
                Parts = new[]
                {
                    new AbilityPart { Do = Do.Take, Where = Where.Begin, Amount = 60, Radius = 1.6f },
                    new AbilityPart { Do = Do.Damage, When = When.End, Amount = 130, Radius = 3, Rim = .5f, Weighs = true },
                    new AbilityPart { Do = Do.Push, When = When.End, Amount = 14, Radius = 3.4f, Weighs = true },
                    new AbilityPart { Do = Do.Give, When = When.End, Radius = 1.6f, What = "ball" },
                } });
            // Water. A wave that carries its owner along.
            Add(new AbilityDef { Id = "undertow", Net = 106, Name = "Undertow", Text = "A wave runs ahead, takes everything with it and leaves its owner where it broke.", Family = AbilityFamily.Elemental, Kind = Element.Impact,
                Aim = Targeting.Point, Range = 12, Radius = 2.6f, Ready = .3f, Act = .5f, After = .3f, Every = .125f, Cost = 18, Rest = 5, Moving = 0, Need = new AbilityNeed { From = SocketFor.Core, Ground = true },
                Parts = new[]
                {
                    new AbilityPart { Do = Do.Damage, When = When.Beat, Where = Where.Begin, Spread = Spread.Line, Amount = 14, Radius = 1.6f },
                    new AbilityPart { Do = Do.Push, When = When.Beat, Where = Where.Begin, Spread = Spread.Line, Amount = 3.5f, Radius = 1.6f },
                    new AbilityPart { Do = Do.Shift, When = When.End, Whom = Whom.Self, Radius = 0 },
                } });
            // Many. Everybody is visited once, and what is brought back feeds the swarm.
            Add(new AbilityDef { Id = "thousand_errands", Net = 107, Name = "A Thousand Errands", Text = "The swarm leaves in all directions, visits everybody and brings something back.", Family = AbilityFamily.Super, Kind = Element.Kinetic,
                Aim = Targeting.Around, Radius = 11, Ready = .3f, Act = 1.8f, After = .4f, Every = .2f, Cost = 22, Rest = 8, Moving = .8f, Need = new AbilityNeed { From = SocketFor.Core },
                Parts = new[]
                {
                    new AbilityPart { Do = Do.Damage, When = When.Beat, Amount = 11, Radius = 11, Count = 6 },
                    new AbilityPart { Do = Do.Heal, When = When.Beat, Whom = Whom.Self, Amount = 4 },
                } });
            // Small and loud.
            Add(new AbilityDef { Id = "loud_little", Net = 108, Name = "Loud Little", Text = "The smallest bell in the house rings, and everything in front of it takes a step back.", Family = AbilityFamily.Mechanic, Kind = Element.Impact,
                Aim = Targeting.Way, Range = 9, Radius = 9, Ready = .4f, Act = .3f, After = .3f, Every = .1f, Cost = 16, Rest = 4, Need = new AbilityNeed { From = SocketFor.Crown },
                Parts = new[]
                {
                    new AbilityPart { Do = Do.Damage, When = When.Beat, Spread = Spread.Cone, Angle = 70, Amount = 18, Radius = 9 },
                    new AbilityPart { Do = Do.Push, When = When.End, Spread = Spread.Cone, Angle = 70, Amount = 12, Radius = 9 },
                } });
            // Every body can strike with what it has. The fallback of every slot.
            Add(new AbilityDef { Id = "strike", Net = 109, Name = "Strike", Text = "A blow with whatever this body has.", Family = AbilityFamily.Melee, Kind = Element.Impact,
                Aim = Targeting.Way, Range = 3, Radius = 3, Ready = .28f, Act = .12f, After = .3f, Rest = .2f, Moving = .6f, Need = new AbilityNeed { From = SocketFor.Arm },
                Parts = new[]
                {
                    new AbilityPart { Do = Do.Damage, Spread = Spread.Cone, Angle = 100, Amount = 34, Radius = 3 },
                    new AbilityPart { Do = Do.Push, Spread = Spread.Cone, Angle = 100, Amount = 6, Radius = 3 },
                } });
        }

        // ---- the powers of the book in the same words. Cost, rest, damage and texts are read from there, so there is one truth. The game still runs Powers.cs:
        // these entries show that the words are enough and are what the powers move to, one by one. What is missing is said at each one.
        static void Book()
        {
            AbilityDef Of(string id, byte net, string family, Targeting aim, float range, float radius, float ready, float act, float after, params AbilityPart[] parts)
            {
                var p = PowerBook.Get(id);
                var a = new AbilityDef
                {
                    Id = id, Old = id, Net = net, Name = p.Name, Text = p.Text, Family = family, Kind = p.Kind, Aim = aim, Range = range, Radius = radius, Ready = ready, Act = act, After = after, Rest = p.Wait, Held = p.Mode == CastMode.Hold,
                    Cost = p.Mode == CastMode.Hold ? 0 : p.Cost, Upkeep = p.Mode == CastMode.Hold ? p.Cost : 0, Parts = parts,
                };
                Add(a);
                return a;
            }
            float D(string id) => PowerBook.Get(id).Damage;
            // PowerDef.Suit on these two asks for a suit. What they really need is a place: Seekers one that holds the missiles, or it does not work, the dome of Aegis an arm,
            // or it comes from the core. A suit has both, and so has everybody else with such a place. The flag goes away with the changeover.
            var seekers = Of("seekers", 1, AbilityFamily.Technology, Targeting.Way, 60, 3, .15f, .5f, .2f, new AbilityPart { Do = Do.Spawn, When = When.Beat, What = "seeker", Amount = D("seekers"), Seconds = 6 });
            seekers.Every = .05f; seekers.Need = new AbilityNeed { From = SocketFor.Store, Strict = true };
            // Missing: the dome keeps count of what it soaked up and gives it back. That needs a memory between two casts.
            Of("aegis", 2, AbilityFamily.Protection, Targeting.Self, 0, 3, .1f, .1f, .1f, new AbilityPart { Do = Do.Guard, Whom = Whom.Self, Amount = 160, Seconds = 6 }).Need = new AbilityNeed { From = SocketFor.Arm };
            Of("drone", 3, AbilityFamily.Summoning, Targeting.Self, 0, 1, .2f, .1f, .2f, new AbilityPart { Do = Do.Spawn, What = "wasp", Amount = D("drone"), Seconds = 18 });
            Of("nano", 4, AbilityFamily.Technology, Targeting.Self, 0, 1, .15f, 4, 0, new AbilityPart { Do = Do.Guard, Whom = Whom.Self, Amount = 140, Seconds = 12 }, new AbilityPart { Do = Do.Heal, When = When.Beat, Whom = Whom.Self, Amount = 6 }).Every = .5f;
            Of("turret", 5, AbilityFamily.Mechanic, Targeting.Point, 8, 1, .3f, .1f, .2f, new AbilityPart { Do = Do.Spawn, What = "sentry", Amount = D("turret"), Seconds = 20 });
            // Missing: two beams that meet push each other. That is a rule between two casters and belongs to the board.
            Of("sunbeam", 6, AbilityFamily.Super, Targeting.Way, 120, .5f, .3f, 12, .2f, new AbilityPart { Do = Do.Damage, When = When.Beat, Spread = Spread.Line, Amount = D("sunbeam"), Radius = .5f, Count = 3 }).Every = .1f;
            Of("blink", 7, AbilityFamily.Teleport, Targeting.One, 24, 2, .08f, .1f, .25f, new AbilityPart { Do = Do.Shift, Whom = Whom.Self, Radius = 1.4f }, new AbilityPart { Do = Do.Damage, When = When.End, Amount = D("blink"), Radius = 1, Count = 1 });
            Of("volley", 8, AbilityFamily.Ranged, Targeting.Way, 90, 1, .15f, 10, .2f, new AbilityPart { Do = Do.Spawn, When = When.Beat, What = "ember", Amount = D("volley"), Seconds = 3 }).Every = .11f;
            // Missing: shots that are under way turn around. Shots are no actors.
            Of("corona", 9, AbilityFamily.Super, Targeting.Around, 0, 9, .35f, .1f, .3f, new AbilityPart { Do = Do.Damage, Amount = D("corona"), Radius = 9, Rim = .5f }, new AbilityPart { Do = Do.Push, Amount = 24, Radius = 9 });
            Of("kindle", 10, AbilityFamily.Transformation, Targeting.Self, 0, 1, .3f, 9, 0, new AbilityPart { Do = Do.Ail, Whom = Whom.Self, Ail = Ailment.Slow, Amount = -.25f, Seconds = 9 }, new AbilityPart { Do = Do.Ail, Whom = Whom.Self, Ail = Ailment.Burn, Amount = 2, Seconds = 9 }).Moving = 1;
            Of("well", 11, AbilityFamily.Gravity, Targeting.Point, 45, 9, .25f, .1f, .25f, new AbilityPart { Do = Do.Field, Radius = 9, Seconds = 3, Every = .1f, Parts = new[]
                { new AbilityPart { Do = Do.Pull, When = When.Beat, Amount = 2.2f }, new AbilityPart { Do = Do.Damage, When = When.End, Amount = D("well"), Radius = 9, Rim = .5f, Kind = Element.Blast }, new AbilityPart { Do = Do.Push, When = When.End, Amount = 18, Radius = 9 } } });
            // Missing: the second hit freezes. States would have to add up.
            Of("frost", 12, AbilityFamily.Elemental, Targeting.Way, 12, 12, .2f, .1f, .25f, new AbilityPart { Do = Do.Damage, Spread = Spread.Cone, Angle = 60, Amount = D("frost"), Radius = 12 }, new AbilityPart { Do = Do.Ail, Spread = Spread.Cone, Angle = 60, Ail = Ailment.Slow, Amount = .5f, Seconds = 4, Radius = 12 });
            Of("storm", 13, AbilityFamily.Elemental, Targeting.One, 40, 11, .2f, .1f, .25f, new AbilityPart { Do = Do.Damage, Spread = Spread.Chain, Count = 5, Amount = D("storm"), Radius = 11 });
            Of("rise", 14, AbilityFamily.Gravity, Targeting.Point, 35, 6.5f, .3f, 1.4f, .2f, new AbilityPart { Do = Do.Lift, Amount = 9, Radius = 6.5f }, new AbilityPart { Do = Do.Gravity, Amount = .2f, Seconds = 1.3f, Radius = 6.5f }, new AbilityPart { Do = Do.Damage, When = When.End, Amount = D("rise"), Radius = 7.5f });
            // Missing: shots crawl as well.
            Of("bubble", 15, AbilityFamily.Time, Targeting.Point, 30, 6, .3f, .1f, .25f, new AbilityPart { Do = Do.Field, Radius = 6, Seconds = 6, Every = .2f, Parts = new[] { new AbilityPart { Do = Do.Ail, When = When.Beat, Ail = Ailment.Slow, Amount = .9f, Seconds = .4f } } });
        }
    }
}
