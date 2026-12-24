using System;
using System.Linq;
using NUnit.Framework;

namespace Nexus.Tests
{
    /// <summary>The numbers every weapon and every body needs before the hands can find their places.</summary>
    public class GripTests
    {
        static bool Zero(P3 p) => p.x == 0 && p.y == 0 && p.z == 0;

        [Test] public void EveryWeaponOfTheCatalogIsDescribed()
        {
            foreach (var d in Catalog.Items.Values.Where(i => i.Slot is Slot.Weapon or Slot.Melee))
            {
                var g = Grips.Get(d.Id);
                Assert.IsNotNull(g, d.Id+" has no grip");
                Assert.AreEqual(d.Id, g.Id);
                Assert.AreNotEqual(CarryAt.None, g.Carry, d.Id+" has no place on the body");
                if (d.Slot == Slot.Melee && d.Id != "bulwark") Assert.Greater(g.EdgeB.z-g.EdgeA.z+Math.Abs(g.EdgeB.y-g.EdgeA.y), .1f, d.Id+" has no visible edge");
                if (!g.Shoulder || d.Slot == Slot.Melee) continue;
                Assert.IsFalse(Zero(g.Butt), d.Id+" has no butt");
                Assert.IsFalse(Zero(g.Sight), d.Id+" has no sight");
                Assert.Less(g.Butt.z, g.Grip.z, d.Id+": the butt lies behind the grip");
                Assert.Greater((g.From.z+g.To.z)/2+(g.On == null ? 0 : 1), g.Grip.z, d.Id+": the second hand lies in front of the first");
            }
        }

        [Test] public void EveryKindHasItsPoses()
        {
            foreach (HoldClass c in Enum.GetValues(typeof(HoldClass)))
            {
                var h = Grips.Hold(c);
                Assert.AreEqual(c, h.Class);
                foreach (var s in new[] { h.Low, h.Run, h.Tuck, h.Load, h.LookA, h.LookB }) Assert.IsNotNull(s, c.ToString());
            }
        }

        [Test] public void EveryBodyIsMeasured()
        {
            foreach (var id in new[] { "juno", "halcyon", "basalt", "base_f1", "base_f2", "base_m1", "base_m2", "trooper_a", "trooper_b", "trooper_c", "cindermail" })
            {
                var f = Fits.Of(id);
                Assert.IsNotNull(f, id);
                Assert.That(f.Pocket.x, Is.InRange(.08f, .25f), id+" shoulder");
                Assert.That(f.Pocket.z, Is.InRange(.04f, .25f), id+" chest");
                Assert.That(f.Back, Is.InRange(.05f, .35f), id+" back");
            }
            Assert.AreSame(Fits.Of("trooper_a"), Fits.Of("trooper_a_lo"), "the coarse model has the same body");
        }

        /// <summary>The steps are called "move", "back" or "sneak" and not like a clip. Whoever walked dropped the weapon out of the hold.</summary>
        [Test] public void WalkingKeepsTheWeaponUp()
        {
            foreach (var b in new[] { null, "idle", "move", "back", "sneak", "crouch_walk", "hover", "hover_grace", "fall", "air_up", "air_leap", "slide", "aim_kneel", "a name nobody knows yet" }) Assert.IsTrue(Grips.Rests(b), b);
            foreach (var b in new[] { "climb", "fly", "fly_boost_heavy", "dive", "dance", "sit", "surrender", "boss_idle", "death" }) Assert.IsFalse(Grips.Rests(b), b);
            foreach (var a in new[] { "hit", "roll", "dash_l", "land_light", "reel_left", "reload", "point" }) Assert.IsTrue(Grips.Keeps(a), a);
            foreach (var a in new[] { "melee_1", "heavy_2", "throw", "cast_fan", "takedown", "launch_up", "wave" }) Assert.IsFalse(Grips.Keeps(a), a);
            Assert.IsTrue(Grips.Stows("fly_grace"));
            Assert.IsFalse(Grips.Stows("fly_brake"));
        }

        /// <summary>A body without hands needs the middle of a weapon and the end that acts. Nothing else may be missing without notice.</summary>
        [Test] public void EveryWeaponFitsAMount()
        {
            foreach (var g in Grips.All) Assert.IsTrue(g.Class == HoldClass.Shield || !Zero(g.Middle), g.Id+" has no middle");
            foreach (var d in Catalog.Items.Values.Where(i => i.Slot == Slot.Melee)) Assert.IsTrue(Grips.Get(d.Id).Strikes, d.Id+" has no end that strikes");
            Assert.AreEqual(2, Grips.Get("gavel").HandsWanted);
            Assert.AreEqual(1, Grips.Get("vesper").HandsWanted);
        }
    }
}
