using System.Collections.Generic;

namespace Nexus
{
    /// <summary>Worlds an effect can come from. A new way of fighting picks one and has picture, motion and sound at once.</summary>
    public enum Family { Kinetic, Steel, Fire, Frost, Storm, Nature, Light, Shadow, Arcane, Tech, Cyber, Force, Heal }

    /// <summary>How an effect moves. Families are told apart by movement and form first, by colour second.</summary>
    public enum Motion { Burst, Slash, Rise, Grow, Arc, Wind, Line, Sink, Orbit, Click, Glitch, Push, Settle }

    /// <summary>Look, movement and sound of a family.</summary>
    public sealed class FamilyDef
    {
        public Family Family;
        public Motion Motion;
        /// <summary>Inner and outer colour, and how far above white the inner one may shine. Kept low: brightness is reserved for large moments.</summary>
        public string Core, Rim;
        public float Shine = 1.4f;
        /// <summary>Sound family in Audio/families.py, used as "fam_" plus this name.</summary>
        public string Sound;
        /// <summary>Seconds a small effect of this family lives.</summary>
        public float Life = .35f;
    }

    /// <summary>What a kind of damage does, for every weapon, power, vehicle and companion alike.</summary>
    public sealed class DamageDef
    {
        public Element Element;
        public Family Family;
        /// <summary>Factor on stagger, and against shields and plates.</summary>
        public float Stagger = 1, Shields = 1, Plates = 1;
        /// <summary>State that it leaves: "chill", "shock", "lift", "slow" or null.</summary>
        public string Leaves;
        /// <summary>A bullet hole, a cut, a burn: which mark stays on a surface.</summary>
        public bool Burns;
    }

    public static class Families
    {
        static readonly Dictionary<Family, FamilyDef> all = new Dictionary<Family, FamilyDef>();
        static readonly Dictionary<Element, DamageDef> kinds = new Dictionary<Element, DamageDef>();
        public static IEnumerable<FamilyDef> All => all.Values;
        public static IEnumerable<DamageDef> Kinds => kinds.Values;
        public static FamilyDef Of(Family f) => all[f];
        public static DamageDef Of(Element e) => kinds[e];

        static void F(Family f, Motion m, string core, string rim, float shine, float life, string sound) => all.Add(f, new FamilyDef { Family = f, Motion = m, Core = core, Rim = rim, Shine = shine, Life = life, Sound = sound });
        static void K(Element e, Family f, float shields = 1, float plates = 1, string leaves = null, bool burns = false, float stagger = 1) => kinds.Add(e, new DamageDef { Element = e, Family = f, Shields = shields, Plates = plates, Leaves = leaves, Burns = burns, Stagger = stagger });

        static Families()
        {
            F(Family.Kinetic, Motion.Burst, "#FFD9A0", "#8A7B66", 1.3f, .25f, "kinetic");
            F(Family.Steel, Motion.Slash, "#F4F1E8", "#9FB4C4", 1.2f, .22f, "steel");
            F(Family.Fire, Motion.Rise, "#FFC46A", "#E2521A", 1.8f, .55f, "fire");
            F(Family.Frost, Motion.Grow, "#E8FAFF", "#6FC4E8", 1.2f, .6f, "frost");
            F(Family.Storm, Motion.Arc, "#E6F6FF", "#5AA8FF", 2.0f, .16f, "storm");
            F(Family.Nature, Motion.Wind, "#D8EE9A", "#4E8A3C", 1.0f, .8f, "nature");
            F(Family.Light, Motion.Line, "#FFF6D8", "#FFD070", 1.8f, .4f, "light");
            F(Family.Shadow, Motion.Sink, "#7A5AA8", "#1E1430", .8f, .8f, "shadow");
            F(Family.Arcane, Motion.Orbit, "#E9C8FF", "#8A4CE0", 1.4f, .7f, "arcane");
            F(Family.Tech, Motion.Click, "#C8FFF4", "#2AA8A0", 1.3f, .3f, "tech");
            F(Family.Cyber, Motion.Glitch, "#8CF0FF", "#FF4FA0", 1.5f, .3f, "cyber");
            F(Family.Force, Motion.Push, "#FFFFFF", "#B8C8D8", 1.0f, .35f, "force");
            F(Family.Heal, Motion.Settle, "#DFFFE0", "#58C890", 1.1f, .9f, "heal");

            K(Element.Kinetic, Family.Kinetic);
            K(Element.Blade, Family.Steel);
            K(Element.Energy, Family.Light, shields: 1.2f, burns: true);
            K(Element.Blast, Family.Fire, plates: 1.6f, burns: true, stagger: 1.2f);
            K(Element.Shock, Family.Storm, shields: 1.6f, plates: 1.6f, leaves: "shock");
            K(Element.Impact, Family.Force, plates: 1.6f, stagger: 1.2f);
            K(Element.Frost, Family.Frost, leaves: "chill");
            K(Element.Gravity, Family.Arcane, leaves: "lift");
            K(Element.Time, Family.Cyber, leaves: "slow");
        }

        /// <summary>
        /// Effect budget: seven of ten effects are small, one in four medium, one in twenty large. The class of a radius in metres,
        /// used by the test that keeps the powers from all being explosions.
        /// </summary>
        public static int Size(float radius) => radius < 1.6f ? 0 : radius < 6 ? 1 : 2;

        /// <summary>
        /// Factor on brightness and size of an effect near the camera. In front of the lens a normal flash fills the picture and hides hero and enemy,
        /// so it shrinks there; calm is the player's setting for reduced effects.
        /// </summary>
        public static float Near(float distance, float size, bool calm)
        {
            float angle = size/System.Math.Max(.3f, distance);          // about the share of the picture's height
            float k = angle <= .5f ? 1 : System.Math.Max(.18f, .5f/angle);
            return calm ? k*.45f : k;
        }
    }
}
