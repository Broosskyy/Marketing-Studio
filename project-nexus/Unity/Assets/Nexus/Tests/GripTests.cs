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
    }
}
