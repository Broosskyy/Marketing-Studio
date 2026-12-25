using System;
using System.Collections.Generic;
using System.Linq;

namespace Nexus
{
    /// <summary>What a kept word gives. Every value is a factor or an amount per second at full strength.</summary>
    public struct Gift
    {
        public float Shot, Blade, Guard, Speed, Flight, Energy, Heal;
        public static readonly Gift None = new Gift { Shot = 1, Blade = 1, Guard = 1, Speed = 1, Flight = 1 };
        static float L(float b, float k) => 1+(b-1)*k;
        /// <summary>A word that is young gives only a part.</summary>
        public Gift At(float k) => new Gift { Shot = L(Shot, k), Blade = L(Blade, k), Guard = L(Guard, k), Speed = L(Speed, k), Flight = L(Flight, k), Energy = Energy*k, Heal = Heal*k };
    }

    /// <summary>An oath of Harrenmark: a sentence one says at a stone and what the land gives for it.</summary>
    public sealed class Oath
    {
        /// <summary>Vow is the sentence itself, Gives and Rule one short line each.</summary>
        public string Id, Name, Vow, Gives, Rule;
        public Gift Gift;
        /// <summary>Seconds until the word counts as kept for good, and how many foes have to fall meanwhile.</summary>
        public float Keep = 90; public int Foes = 3;
        /// <summary>Colour as RGB, for the light around the figure and the display.</summary>
        public int Colour;
    }

    /// <summary>What the game saw during one frame.</summary>
    public struct Conduct
    {
        /// <summary>A swing of the blade began. A shot or blow landed on a foe this many metres away, 0 for none.</summary>
        public bool Swing; public float Reach;
        public bool Grounded, Armored, Fight;
        /// <summary>Metres per second away from the closest foe.</summary>
        public float Retreat;
        /// <summary>Metres between the hero and who walks along, and whether that one still stands.</summary>
        public float Behind; public bool Lost;
    }

    public enum OathNews { None, Strained, Broken, Kept }

    /// <summary>
    /// The law of Harrenmark. One word at a time. It grows stronger while it is kept. Breaking it takes some doing: strain fills up first and everybody can see it.
    /// A broken word is not a punishment but a debt, and somebody comes to collect it. No engine types, no clock of its own.
    /// </summary>
    public sealed class OathBook
    {
        public const float Young = .35f, Grow = 45, Ease = .22f;
        public static readonly Oath[] All =
        {
            new Oath { Id = "sheathed", Name = "The Sheathed Blade", Vow = "I draw no blade.", Rule = "Shoot, throw, cast. The blade stays where it is.", Gives = "Shots hit much harder and leap to a second foe.", Colour = 0xF2B544, Gift = new Gift { Shot = 1.7f, Blade = 1, Guard = 1, Speed = 1, Flight = 1, Energy = 4 } },
            new Oath { Id = "aloft", Name = "The Bird's Word", Vow = "I touch no ground.", Rule = "Stay in the air. A short touch is forgiven, standing is not.", Gives = "Faster flight that costs nothing, and a landing that shakes the land.", Colour = 0x7CC7F2, Keep = 60, Foes = 0, Gift = new Gift { Shot = 1.25f, Blade = 1.25f, Guard = .85f, Speed = 1, Flight = 1.35f, Energy = 22 } },
            new Oath { Id = "forward", Name = "The Standing Oak", Vow = "I do not step back.", Rule = "While you fight, go sideways or forward, never away.", Gives = "Blows barely move you, and your blade cuts deep.", Colour = 0xD8573C, Gift = new Gift { Shot = 1.15f, Blade = 1.6f, Guard = .55f, Speed = 1, Flight = 1 } },
            new Oath { Id = "together", Name = "The Shepherd's Word", Vow = "I leave no one behind.", Rule = "A lamb comes along. Do not let it fall behind.", Gives = "It heals you, and once it will not let you fall.", Colour = 0xEDE6D2, Gift = new Gift { Shot = 1.15f, Blade = 1.15f, Guard = .85f, Speed = 1, Flight = 1, Heal = 7 } },
            new Oath { Id = "bare", Name = "The Open Hand", Vow = "I wear no steel.", Rule = "Face them without the suit.", Gives = "Your own strength doubles, and you run like the wind.", Colour = 0x8FD694, Keep = 75, Foes = 2, Gift = new Gift { Shot = 2.1f, Blade = 2.3f, Guard = .4f, Speed = 1.35f, Flight = 1, Heal = 4 } },
            new Oath { Id = "near", Name = "Eye to Eye", Vow = "I strike no one from afar.", Rule = "Nobody further away than ten steps may be hit by you.", Gives = "Every hit close by gives back life and shield.", Colour = 0xC88BE0, Gift = new Gift { Shot = 1.35f, Blade = 1.35f, Guard = .8f, Speed = 1.12f, Flight = 1 } },
        };
        public static Oath Get(string id) => All.FirstOrDefault(o => o.Id == id);
        /// <summary>Ten steps.</summary>
        public const float Near = 9;

        public Oath Now { get; private set; }
        /// <summary>Seconds the word has been held, foes that fell meanwhile, how close it is to breaking (0 to 1).</summary>
        public float Held { get; private set; }
        public int Fallen { get; private set; }
        public float Strain { get; private set; }
        public bool Kept { get; private set; }
        public float Strength => Now == null ? 0 : Young+(1-Young)*Math.Min(1, Held/Grow);
        public Gift Gift => Now == null ? Gift.None : Now.Gift.At(Strength);
        bool warned, off;

        public bool Swear(string id)
        {
            var o = Get(id);
            if (o == null || o == Now) return false;
            Now = o; Held = 0; Fallen = 0; Strain = 0; Kept = warned = off = false;
            return true;
        }
        /// <summary>Given back at a stone. Nobody owes anything.</summary>
        public void Release() { Now = null; Held = Strain = 0; Fallen = 0; Kept = false; }
        public void Foe() { if (Now != null) Fallen++; }
        /// <summary>How far on the way to being kept for good, 0 to 1.</summary>
        public float Way => Now == null ? 0 : Kept ? 1 : Math.Min(Held/Now.Keep, Now.Foes == 0 ? 1 : (Math.Min(1, Held/Now.Keep)+Math.Min(1, Fallen/(float)Now.Foes))*.5f);

        /// <summary>How much this moment strains the word: an amount at once and an amount per second.</summary>
        static (float at, float rate) Weigh(Oath o, in Conduct d)
        {
            switch (o.Id)
            {
                case "sheathed": return (d.Swing ? .55f : 0, 0);
                case "aloft": return (0, d.Grounded ? 1/1.2f : 0);
                case "forward": return (0, d.Fight && d.Retreat > 1.5f ? 1/1.4f : 0);
                case "together": return (d.Lost ? 1 : 0, d.Behind > 45 ? 1/7f : 0);
                case "bare": return (0, d.Armored ? 1/1.5f : 0);
                case "near": return (d.Reach > Near ? .34f : 0, 0);
                default: return (0, 0);
            }
        }
        public OathNews Tick(float dt, in Conduct d)
        {
            if (Now == null || dt <= 0) return OathNews.None;
            // The words about air and steel begin with the first moment they are true: one says them standing on the ground, in the suit.
            if (!off) { off = Now.Id == "aloft" ? !d.Grounded : Now.Id == "bare" ? !d.Armored : true; if (!off) return OathNews.None; }
            Held += dt;
            var (at, rate) = Weigh(Now, d);
            Strain = at > 0 || rate > 0 ? Strain+at+rate*dt : Math.Max(0, Strain-Ease*dt);
            if (Strain >= 1) { Now = null; Strain = 0; Held = 0; Fallen = 0; return OathNews.Broken; }
            if (Strain > .3f && !warned) { warned = true; return OathNews.Strained; }
            if (Strain < .1f) warned = false;
            if (Kept || Held < Now.Keep || Fallen < Now.Foes) return OathNews.None;
            Kept = true;
            return OathNews.Kept;
        }
    }
}
