using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;
using V3 = Nexus.Net.V3;

namespace Nexus.Tests
{
    public class AbilityTests
    {
        /// <summary>A body that is only numbers. Player, enemy and somebody online are the same class here on purpose: the rules must not notice a difference.</summary>
        sealed class Dummy : IActor
        {
            public int Key { get; set; }
            public int Side { get; set; }
            public bool Alive => Health > 0;
            public V3 Feet { get; set; }
            public V3 Centre => new V3(Feet.X, Feet.Y+Height*.5f, Feet.Z);
            public V3 View { get; set; } = new V3(0, 0, 1);
            public float Height { get; set; } = 1.8f;
            public float Radius { get; set; } = .4f;
            public float Mass { get; set; } = 75;
            public bool Grounded { get; set; } = true;
            public Stuff Stuff { get; set; }
            public Can Can { get; set; } = Can.Jump;
            public float Power { get; set; } = 1;
            public float Armour { get; set; }
            public float Open { get; set; }
            public IReadOnlyList<BodySocket> Sockets { get; set; } = Nexus.Sockets.Of(BodyPlans.Get("juno"));
            public float Health = 1000, Energy = 100, Shield, Weight = 1;
            public V3 Pushed;
            public readonly List<(Ailment, float, float)> Ails = new List<(Ailment, float, float)>();
            public float Pool(string id) => Energy;
            public void Pay(string id, float amount) => Energy -= amount;
            public float Hurt(in Harm h) { Health -= h.Amount; return h.Amount; }
            public void Mend(float a) => Health += a;
            public void Guard(float a, float s) => Shield = Math.Max(Shield, a);
            public void Shove(V3 v) => Pushed += v;
            public void Weigh(float s, float t) => Weight = s;
            public void Ail(Ailment a, float s, float t) => Ails.Add((a, s, t));
            public void Place(V3 f) => Feet = f;
            public static Dummy Of(string body, int key, int side, V3 at)
            {
                var b = Bodies.Get(body); var k = BeingKinds.All.Find(x => x.Body == body) ?? BeingKinds.Get("human");
                return new Dummy { Key = key, Side = side, Feet = at, Height = b.Height, Radius = b.Radius, Mass = b.Mass, Stuff = k.Stuff, Can = k.Can, Sockets = Nexus.Sockets.Of(b) };
            }
        }
        sealed class Ground : ICastWorld
        {
            public readonly List<Dummy> All = new List<Dummy>();
            public IReadOnlyList<IActor> Actors => All;
            public bool Open = true, Free = true, Loose = true;
            public float Strength = 1;
            public long Bag;
            public readonly List<(string what, V3 at)> Made = new List<(string, V3)>();
            public bool Sight(V3 a, V3 b) => Open;
            public V3 Floor(V3 p) => new V3(p.X, 0, p.Z);
            public bool Room(V3 f, float r, float h) => Free;
            public float Law(string family) => Strength;
            public MatterReply Matter(IActor by, in MatterCall c)
            {
                if (!Loose) return new MatterReply { No = 4 };
                if (c.Do == MatterWork.Take) { long g = (long)(c.Radius*c.Radius*c.Radius*4.19f*1400*1000); Bag += g; return new MatterReply { Grams = g, Cells = 9, Deed = 1 }; }
                long give = Bag; Bag = 0; Made.Add(("matter "+c.Shape, c.At));
                return new MatterReply { Grams = give, Cells = 9, Deed = 2 };
            }
            public void Spawn(string what, V3 p, V3 way, float r, float a, float s, IActor by) => Made.Add((what, p));
        }
        static (Ground, CastBoard, Dummy, Caster) Scene(string body = "juno", int side = 0, params V3[] foes)
        {
            var w = new Ground(); var b = new CastBoard(w);
            var me = Dummy.Of(body, 1, side, default); w.All.Add(me);
            for (int i = 0; i < foes.Length; i++) w.All.Add(new Dummy { Key = 10+i, Side = 1-side, Feet = foes[i] });
            return (w, b, me, new Caster(me, b));
        }
        static void Run(CastBoard b, Caster c, float seconds, float dt = 1/60f) { for (float t = 0; t < seconds-1e-4f; t += dt) c.Tick(b.Tick(dt)); }
        static CastAim At(V3 p, int target = 0) => new CastAim { Point = p, Target = target };
        static IEnumerable<AbilityDef> Fresh => Abilities.All.Where(a => a.Old == null);

        // ---- the data
        [Test] public void EveryAbilityIsSound()
        {
            foreach (var a in Abilities.All)
            {
                Assert.AreSame(a, Abilities.Get(a.Net)); Assert.IsNotEmpty(a.Parts, a.Id); Assert.IsNotEmpty(a.Text, a.Id);
                CollectionAssert.Contains(AbilityFamily.All, a.Family, a.Id);
                foreach (var p in a.Parts)
                {
                    if (p.When == When.Beat) Assert.Greater(a.Every, 0, a.Id+" has beats but no time between them");
                    if (p.Do == Do.Field) { Assert.Greater(p.Seconds, 0, a.Id); Assert.IsNotEmpty(p.Parts, a.Id); foreach (var x in p.Parts) Assert.AreNotEqual(Do.Field, x.Do, a.Id+": a field in a field never ends"); }
                    if (p.Do == Do.Spawn) Assert.IsNotNull(p.What, a.Id);
                    if (p.Do == Do.Ail) Assert.Greater(p.Seconds, 0, a.Id);
                    if (p.Do == Do.Damage || p.Do == Do.Heal || p.Do == Do.Push || p.Do == Do.Pull) Assert.Greater(p.Amount, 0, a.Id);
                }
            }
            foreach (var a in Fresh) { Assert.GreaterOrEqual(a.Ready, .28f, a.Id+" cannot be seen coming"); Assert.GreaterOrEqual(a.After, .3f, a.Id+" has no price"); }
            Assert.GreaterOrEqual(Fresh.Select(a => a.Family).Distinct().Count(), 6);
            Assert.IsNull(Abilities.Get("of a later version"));
        }
        [Test] public void TheBookSpeaksTheSameWords()
        {
            foreach (var p in PowerBook.All)
            {
                var a = Abilities.Get(p.Id);
                Assert.IsNotNull(a, p.Id);
                Assert.AreEqual((p.Name, p.Wait, p.Mode == CastMode.Hold, p.Kind), (a.Name, a.Rest, a.Held, a.Kind), p.Id);
                Assert.AreEqual(p.Cost, a.Held ? a.Upkeep : a.Cost, p.Id);
                if (p.Damage > 0) Assert.IsTrue(a.Parts.Concat(a.Parts.Where(x => x.Parts != null).SelectMany(x => x.Parts)).Any(x => x.Amount == p.Damage) || p.Id == "aegis", p.Id+" lost its damage");
            }
        }

        // ---- the same for everybody
        [Test] public void EveryBodyCanCastEveryAbility()
        {
            // Without hands, without a head, thirty metres tall: what a body lacks is replaced, nothing is refused because of what somebody is.
            foreach (var body in Bodies.All)
                foreach (var a in Fresh)
                {
                    var (w, b, me, c) = Scene(body.Id, 0, new V3(0, 0, body.Radius+1.5f));
                    me.Can |= a.Need.Can;
                    var no = c.Cast(a, At(w.All[1].Feet, 10));
                    Assert.AreEqual(CastNo.None, no, body.Id+" "+a.Id);
                    Assert.IsNotNull(me.Sockets.FirstOrDefault(s => s.Id == c.From), body.Id+" "+a.Id+" from "+c.From);
                    Run(b, c, 9);
                    Assert.IsNull(c.Now, body.Id+" "+a.Id);
                    Assert.AreEqual(0, b.Fields, a.Id);
                    Assert.AreEqual(1, b.Cues.Count(q => q.Kind == CueKind.Idle), a.Id);
                    if (a.Parts.Any(p => p.Do == Do.Damage || p.Do == Do.Field)) Assert.Less(w.All[1].Health, 1000, body.Id+" "+a.Id);
                }
        }
        [Test] public void PlayerEnemyAndSomebodyOnlineAreTheSame()
        {
            foreach (var a in Fresh)
            {
                float Lost(int side)
                {
                    var (w, b, me, c) = Scene("juno", side, new V3(0, 0, 3.4f), new V3(1, 0, 5));
                    Assert.AreEqual(CastNo.None, c.Cast(a, At(w.All[1].Feet, 10)), a.Id);
                    Run(b, c, 9);
                    return w.All.Skip(1).Sum(x => 1000-x.Health);
                }
                Assert.AreEqual(Lost(0), Lost(1), a.Id);
                Assert.Greater(Lost(0), 0, a.Id);
            }
        }
        [Test] public void WhoeverLeavesTakesTheirFieldsAlong()
        {
            // The first pilot fight stopped here: the owner was gone, the field went on working for them. Without a word to the board it still would, that is the other half of this test.
            float Lost(bool said)
            {
                var (w, b, me, c) = Scene("sedge", 0, new V3(2, 0, 10));
                var foe = w.All[1];
                Assert.AreEqual(CastNo.None, c.Cast(Abilities.Get("small_eclipse"), At(new V3(0, 0, 10))));
                for (int i = 0; i < 300 && b.Fields == 0; i++) c.Tick(b.Tick(1/60f));
                Assert.AreEqual(1, b.Fields);
                c.Drop(); w.All.Remove(me);
                if (said)
                {
                    b.Forget(me);
                    Assert.AreEqual(0, b.Fields);
                    Assert.IsFalse(b.Cues.Any(q => ReferenceEquals(q.By, me) || ReferenceEquals(q.To, me)));
                }
                float was = foe.Health; int told = b.Cues.Count;
                for (int i = 0; i < 300; i++) b.Tick(1/60f);
                if (said) Assert.AreEqual(told, b.Cues.Count);
                return was-foe.Health;
            }
            Assert.AreEqual(0, Lost(true));
            Assert.Greater(Lost(false), 0);
        }
        [Test] public void TheFrameRateDoesNotMatter()
        {
            foreach (var a in Fresh)
            {
                string Story(float dt)
                {
                    var (w, b, me, c) = Scene("juno", 0, new V3(0, 0, 4), new V3(1.5f, 0, 5), new V3(-1, 0, 6));
                    c.Cast(a, At(w.All[1].Feet, 10));
                    Run(b, c, 9, dt);
                    return string.Join(" ", b.Cues.Select(q => q.Kind+":"+q.To?.Key))+" | "+string.Join(" ", w.All.Select(x => x.Health.ToString("R")));
                }
                string s = Story(1/60f);
                Assert.AreEqual(s, Story(1/20f), a.Id); Assert.AreEqual(s, Story(1/144f), a.Id); Assert.AreEqual(s, Story(1/60f), a.Id);
            }
        }

        // ---- may I
        [Test] public void EveryRefusalHasItsReason()
        {
            var (w, b, me, c) = Scene("juno", 0, new V3(0, 0, 4));
            var stitch = Abilities.Get("stitchline"); var roots = Abilities.Get("rootrise");
            Assert.AreEqual(CastNo.NoTarget, c.Check(stitch, At(default, 99)));
            w.All[1].Feet = new V3(0, 0, 400); Assert.AreEqual(CastNo.TooFar, c.Check(stitch, At(default, 10)));
            w.All[1].Feet = new V3(0, 0, 4); w.Open = false; Assert.AreEqual(CastNo.Hidden, c.Check(stitch, At(default, 10))); w.Open = true;
            Assert.AreEqual(CastNo.TooFar, c.Check(roots, At(new V3(0, 0, 90))));
            me.Grounded = false; Assert.AreEqual(CastNo.NeedsGround, c.Check(roots, At(new V3(0, 0, 5)))); me.Grounded = true;
            me.Energy = 3; Assert.AreEqual(CastNo.Poor, c.Check(roots, At(new V3(0, 0, 5)))); me.Energy = 100;
            var strict = new AbilityDef { Id = "test_strict", Name = "", Text = "", Need = new AbilityNeed { From = SocketFor.Crown, Strict = true, Can = Can.Fly }, Aim = Targeting.Self };
            Assert.AreEqual(CastNo.NotAble, c.Check(strict, default)); me.Can |= Can.Fly; Assert.AreEqual(CastNo.None, c.Check(strict, default));
            me.Sockets = Nexus.Sockets.Of(Bodies.Get("murmur")); Assert.AreEqual(CastNo.NoPlace, c.Check(strict, default));
            Assert.AreEqual(CastNo.None, c.Cast(roots, At(new V3(0, 0, 5)))); Assert.AreEqual(CastNo.Busy, c.Cast(roots, At(new V3(0, 0, 5))));
            Run(b, c, 3); Assert.AreEqual(CastNo.Resting, c.Check(roots, At(new V3(0, 0, 5))));
            Run(b, c, 8); Assert.AreEqual(CastNo.None, c.Check(roots, At(new V3(0, 0, 5))));
            me.Health = 0; Assert.AreEqual(CastNo.Dead, c.Check(roots, default));
        }
        [Test] public void OnlyThePreparationCanBeBroken()
        {
            var (w, b, me, c) = Scene("juno", 0, new V3(0, 0, 4));
            var a = Abilities.Get("rootrise");
            c.Cast(a, At(new V3(0, 0, 4))); Assert.AreEqual(100-a.Cost, me.Energy, .01f);
            Run(b, c, .2f); Assert.IsTrue(c.Break());
            Assert.AreEqual(100, me.Energy, .01f); Run(b, c, 2); Assert.AreEqual(1000, w.All[1].Health);
            c.Cast(a, At(new V3(0, 0, 4))); Run(b, c, .7f);
            Assert.AreEqual(CastStage.Act, c.Stage); Assert.IsFalse(c.Break()); Run(b, c, 2); Assert.Less(w.All[1].Health, 1000);
        }

        // ---- what they do
        [Test] public void AChainGoesFromOneToTheNext()
        {
            var (w, b, me, c) = Scene("juno", 0, new V3(0, 0, 5), new V3(0, 0, 12), new V3(0, 0, 19), new V3(60, 0, 0));
            c.Cast(Abilities.Get("stitchline"), At(default, 10));
            Run(b, c, .5f);
            CollectionAssert.AreEqual(new[] { 10, 11, 12 }, b.Cues.Where(q => q.Kind == CueKind.Hit).Take(3).Select(q => q.To.Key));
            Assert.AreEqual(1000, w.All[4].Health, "too far from the last one");
        }
        [Test] public void AFieldTakesTheWeightAndEnds()
        {
            var (w, b, me, c) = Scene("juno", 0, new V3(2, 0, 10));
            c.Cast(Abilities.Get("small_eclipse"), At(new V3(0, 0, 10)));
            Run(b, c, 1.4f);
            Assert.AreEqual(.08f, w.All[1].Weight, .001f); Assert.AreEqual(1, b.Fields); Assert.Less(w.All[1].Pushed.X, 0, "towards the middle");
            Run(b, c, 4);
            Assert.AreEqual(0, b.Fields); Assert.AreEqual(1, b.Cues.Count(q => q.Kind == CueKind.FieldOff));
            Assert.AreEqual(1, me.Weight, "the caster stands outside");
        }
        [Test] public void MatterIsBorrowedAndNeverMadeFromNothing()
        {
            float Hit(bool loose, out Ground g)
            {
                var (w, b, me, c) = Scene("juno", 0, new V3(0, 0, 8)); g = w; w.Loose = loose;
                Assert.AreEqual(CastNo.None, c.Cast(Abilities.Get("borrowed_ground"), At(new V3(0, 0, 8))));
                Run(b, c, 4);
                return 1000-w.All[1].Health;
            }
            float full = Hit(true, out var open), half = Hit(false, out var shut);
            Assert.AreEqual(1, open.Made.Count); Assert.AreEqual(0, open.Bag, "the whole load lies where it landed");
            Assert.AreEqual(0, shut.Made.Count); Assert.AreEqual(full*.5f, half, .01f, "where matter is fixed the ability still works, at half strength");
        }
        [Test] public void ARealmChangesTheHowAndNeverTheWhether()
        {
            float Lost(float law)
            {
                var (w, b, me, c) = Scene("juno", 0, new V3(0, 0, 4)); w.Strength = law;
                Assert.AreEqual(CastNo.None, c.Cast(Abilities.Get("rootrise"), At(new V3(0, 0, 4)))); Run(b, c, 3); return 1000-w.All[1].Health;
            }
            float home = Lost(1); Assert.Greater(home, 0);
            Assert.AreEqual(1.1f, Lost(1.1f)/home, .001f);
            // Whatever a realm says, it stays within fifteen percent: also a realm that says nothing at all may pass.
            Assert.AreEqual(1+Damage.Foreign, Lost(5)/home, .001f); Assert.AreEqual(1-Damage.Foreign, Lost(0)/home, .001f);
        }
        [Test] public void EverySourceOfDamageHasItsLimit()
        {
            Assert.AreEqual(100, Damage.Of(100, 1, 1), .001f);
            Assert.AreEqual(200, Damage.Of(100, 9, 1), .001f); Assert.AreEqual(50, Damage.Of(100, 0, 1), .001f);
            Assert.AreEqual(200, Damage.Of(100, 1, 1, 7), .001f); Assert.AreEqual(100, Damage.Of(100, 1, 1, .2f), .001f, "a bad spot never saves anybody");
            Assert.AreEqual(40, Damage.Of(100, 1, 1, 1, 1), .001f, "nobody is untouchable"); Assert.AreEqual(130, Damage.Of(100, 1, 1, 1, 0, 9), .001f);
        }
        [Test] public void ArmourAndOpenBelongToTheTarget()
        {
            float Lost(float armour, float open)
            {
                var (w, b, me, c) = Scene("juno", 0, new V3(0, 0, 4)); w.All[1].Armour = armour; w.All[1].Open = open;
                c.Cast(Abilities.Get("rootrise"), At(new V3(0, 0, 4))); Run(b, c, 3); return 1000-w.All[1].Health;
            }
            Assert.AreEqual(.7f, Lost(.3f, 0)/Lost(0, 0), .001f); Assert.AreEqual(1.3f, Lost(0, 1)/Lost(0, 0), .001f);
        }
        [Test] public void ASuitIsAPlaceAndNoPermission()
        {
            foreach (var p in PowerBook.All) if (p.Suit) Assert.AreNotEqual(SocketFor.Emit, Abilities.Get(p.Id).Need.From, p.Id+" names the place it needs");
            // No back, no missiles: the reason is the place and not the species. A body without arms still gets the dome, out of its core.
            var rill = Scene("rill", 0, new V3(0, 0, 9)); Assert.AreEqual(CastNo.NoPlace, rill.Item4.Check(Abilities.Get("seekers"), new CastAim { Way = new V3(0, 0, 1) }));
            foreach (var body in new[] { "tessel", "sedge", "gimbal", "tor", "juno" }) Assert.AreEqual(CastNo.None, Scene(body, 0, new V3(0, 0, 9)).Item4.Check(Abilities.Get("seekers"), new CastAim { Way = new V3(0, 0, 1) }), body);
            foreach (var body in new[] { "tessel", "rill", "murmur" }) Assert.AreEqual(CastNo.None, Scene(body, 0, new V3(0, 0, 9)).Item4.Check(Abilities.Get("aegis"), default), body);
        }
        [Test] public void SizeChangesReachAndNotStrength()
        {
            var a = Abilities.Get("strike"); var lost = new Dictionary<string, float>();
            foreach (var body in new[] { "thimble", "juno", "tor" })
            {
                var p = Bodies.Get(body);
                var (w, b, me, c) = Scene(body, 0, new V3(0, 0, p.Radius+.5f), new V3(0, 0, p.Radius+3.5f));
                Assert.AreEqual(CastNo.None, c.Cast(a, new CastAim { Way = new V3(0, 0, 1) })); Run(b, c, 3);
                lost[body] = 1000-w.All[1].Health;
                Assert.AreEqual(body == "tor", w.All[2].Health < 1000, body);
            }
            Assert.AreEqual(lost["juno"], lost["thimble"], .01f); Assert.AreEqual(lost["juno"], lost["tor"], .01f);
        }
        [Test] public void AGiantIsHitAndDoesNotFly()
        {
            var w = new Ground(); var b = new CastBoard(w);
            var me = Dummy.Of("juno", 1, 0, default); var big = Dummy.Of("tor", 2, 1, new V3(0, 0, 12)); var small = Dummy.Of("thimble", 3, 1, new V3(1, 0, 5)); w.All.AddRange(new[] { me, big, small });
            var c = new Caster(me, b); c.Cast(Abilities.Get("lantern_oath"), default); Run(b, c, 5);
            Assert.Less(big.Health, 1000, "the ring reaches the foot, not only the middle fifteen metres up");
            Assert.AreEqual(0, big.Pushed.Length); Assert.Greater(small.Pushed.Length, 13);
        }
        [Test] public void WhoeverHasNoRoomStaysWhereTheyAre()
        {
            var (w, b, me, c) = Scene("rill", 0, new V3(0, 0, 4)); w.Free = false;
            c.Cast(Abilities.Get("undertow"), At(new V3(0, 0, 9))); Run(b, c, 3); Assert.AreEqual(0, me.Feet.Z);
            (w, b, me, c) = Scene("rill", 0, new V3(0, 0, 4));
            c.Cast(Abilities.Get("undertow"), At(new V3(0, 0, 9))); Run(b, c, 3); Assert.AreEqual(9, me.Feet.Z, .01f);
            Assert.Greater(w.All[1].Pushed.Z, 3);
        }
    }
}
