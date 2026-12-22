using System;
using System.Linq;
using NUnit.Framework;

namespace Nexus.Tests
{
    public class PersonTests
    {
        [Test] public void BrokenDataBecomesAValidPerson()
        {
            var p = new PersonLook { body = "nobody", hair = "x", wear = null, skin = 99, hairColour = -4, eyes = 77, height = float.NaN, colourA = 500, name = "<b>a|b</b>\n", sliders = null }.Clean();
            Assert.AreEqual("base_f1", p.body); Assert.AreEqual("bob", p.hair); Assert.AreEqual(0, p.skin); Assert.AreEqual(1f, p.height); Assert.AreEqual(-1, p.colourA); Assert.AreEqual("babb", p.name); Assert.IsNotNull(p.sliders);
        }
        [Test] public void SlidersAreClampedAndUnknownOnesDropped()
        {
            var p = new PersonLook(); p.Slider("jaw", 5); p.Slider("wings", 1); p.Slider("lips", float.NaN); Assert.AreEqual(1f, p.Slider("jaw")); Assert.AreEqual(0f, p.Slider("wings")); Assert.AreEqual(1, p.sliders.Count); p.Slider("jaw", 0); Assert.AreEqual(0, p.sliders.Count);
        }
        [Test] public void EveryBodyOffersNamedHairAndClothes()
        {
            foreach (var b in PersonLook.Bodies) { Assert.IsTrue(b.Hair.All(PersonLook.HairNames.ContainsKey), b.Id); Assert.IsTrue(b.Wear.All(PersonLook.WearNames.ContainsKey), b.Id); } Assert.AreEqual(2, PersonLook.Bodies.Count(b => b.Female));
        }
        [Test] public void TextFormRoundTrips()
        {
            var r = new Random(4); for (int i = 0; i < 200; i++) { var p = PersonLook.Random(r); p.name = "Ada "+i; var q = PersonLook.Unpack(p.Pack()); Assert.AreEqual(p.Pack(), q.Pack()); Assert.AreEqual(p.name, q.name); }
        }
        [Test] public void DamagedTextNeverThrows()
        {
            var r = new Random(9); string good = PersonLook.Random(r).Pack(); for (int i = 0; i < 400; i++) { var c = good.ToCharArray(); for (int k = 0; k < 3; k++) c[r.Next(c.Length)] = (char)r.Next(32, 127); var p = PersonLook.Unpack(new string(c)); Assert.IsTrue(PersonLook.Body(p.body).Hair.Contains(p.hair)); Assert.LessOrEqual(p.name.Length, 20); }
            PersonLook.Unpack(null); PersonLook.Unpack(""); PersonLook.Unpack("1||||||||||||");
        }
        [Test] public void CopyIsIndependent() { var a = new PersonLook(); a.Slider("ears", .5f); var b = a.Copy(); b.Slider("ears", -.5f); Assert.AreEqual(.5f, a.Slider("ears")); }
    }
}
