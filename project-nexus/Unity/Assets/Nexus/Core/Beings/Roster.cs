using System;
using System.Collections.Generic;

namespace Nexus
{
    /// <summary>
    /// One thing a playable being does in a fight, as numbers. The abilities of AbilityDef are for anybody who casts, seen by everybody and slow enough to be read by an
    /// opponent. These belong to one body and answer a button in the frame it is pressed in, so they are written the way a blade or a gun is: length, moment of contact, reach.
    /// </summary>
    public sealed class BeingAct
    {
        public string Id, Name, Text, Icon;
        public Element Kind = Element.Impact;
        /// <summary>Damage of one contact, before the power of the wearer.</summary>
        public float Damage, Stagger = 30, Push = 5;
        /// <summary>Metres from the middle of the body, and the whole angle in degrees. 360 is all around.</summary>
        public float Reach = 3, Angle = 120;
        /// <summary>Whole length in seconds, and the first moment of contact in it.</summary>
        public float Length = .5f, Hit = .25f;
        /// <summary>Contacts one target can get, and the seconds between them.</summary>
        public int Beats = 1;
        public float Every = .2f;
        /// <summary>Damage at the very end, once, for whatever is still held or near.</summary>
        public float Last;
        public float Cost, Wait;
        public bool Heavy;
        /// <summary>What was begun goes on after the motion is over, the body is free again.</summary>
        public bool Stays;
        /// <summary>What one target takes when everything lands.</summary>
        public float Whole => Damage*Beats+Last;
    }

    /// <summary>A being Juno can become: what it is called, where it is found and how it fights. Its body is in Bodies, its change in Forms and Shifts, its picture in Runtime/Beings.</summary>
    public sealed class BeingDef
    {
        /// <summary>The same id as its form and its body. Fixed for ever, stored in saves.</summary>
        public string Id;
        public string Name, Title, Text;
        /// <summary>Shown under the silhouette as long as it is locked.</summary>
        public string Hint;
        /// <summary>One line on how it moves.</summary>
        public string Moves;
        /// <summary>Colour of its light in menus, as text.</summary>
        public string Tint = "#FFB04A";
        public float Health = 130, Shield = 60;
        /// <summary>Blows of the fire button, one after the other. The last one is the strongest.</summary>
        public BeingAct[] Chain;
        /// <summary>The same button while aiming, or the second attack button, null when there is none.</summary>
        public BeingAct Far, Near;
        /// <summary>Three abilities and the ultimate.</summary>
        public BeingAct[] Skills;
        public BeingAct Ultimate;

        public FormDef Form => Forms.Get(Id);
        public BodyPlan Body => Bodies.Get(Id);
        /// <summary>Damage per second of the plain chain against one target that is always hit.</summary>
        public float Steady { get { float d = 0, t = 0; foreach (var c in Chain) { d += c.Whole; t += c.Length; } return d/t; } }
        /// <summary>The same with every ability used as soon as it is ready, without the ultimate.</summary>
        public float Burst
        {
            get
            {
                float busy = 0, d = 0;
                foreach (var s in Skills) if (s.Wait > 0 && s.Whole > 0) { float w = s.Wait+s.Length; d += s.Whole/w; busy += s.Length/w; }
                return d+Steady*Math.Max(0, 1-busy);
            }
        }
    }

    /// <summary>All beings that can be played, and who has found which. A found being is a flag in the save, so older saves load and simply have none.</summary>
    public static partial class Roster
    {
        public static readonly List<BeingDef> All = new List<BeingDef>();
        public static BeingDef Get(string id) => All.Find(b => b.Id == id);
        public static bool Has(string id) => Get(id) != null;
        public static string Flag(string id) => "being_"+id;
        public static bool Owned(Profile p, string id) => Has(id) && p.Flag(Flag(id));
        /// <summary>True when it is new.</summary>
        public static bool Unlock(Profile p, string id) => Has(id) && p.Raise(Flag(id));
        public static int Count(Profile p) { int n = 0; foreach (var b in All) if (Owned(p, b.Id)) n++; return n; }

        static Roster()
        {
            All.Add(new BeingDef
            {
                Id = "beads", Name = "String of Beads", Title = "Thirteen worlds on one cord", Tint = "#E8A23C", Health = 135, Shield = 55,
                Text = "Every bead comes from somewhere else: glass, amber, iron, moss. The one in front decides what a blow does.",
                Hint = "Something rattles behind the walls of Eichfurt.", Moves = "Winds itself up walls and posts, rolls as a wheel when it is fast.",
                Chain = new[]
                {
                    new BeingAct { Id = "crack_r", Name = "Crack", Damage = 57, Stagger = 34, Push = 3, Reach = 4.6f, Angle = 150, Length = .50f, Hit = .25f },
                    new BeingAct { Id = "crack_l", Name = "Crack", Damage = 57, Stagger = 34, Push = 3, Reach = 4.6f, Angle = 150, Length = .50f, Hit = .25f },
                    new BeingAct { Id = "crack_down", Name = "Crack", Damage = 122, Stagger = 75, Push = 5, Reach = 5, Angle = 46, Length = .78f, Hit = .40f, Heavy = true },
                },
                Far = new BeingAct { Id = "cast_bead", Name = "Cast a bead", Damage = 46, Stagger = 34, Push = 6, Reach = 34, Angle = 10, Length = .42f, Hit = .12f },
                Skills = new[]
                {
                    new BeingAct { Id = "sort", Name = "Sort", Icon = "swap", Text = "The next bead moves to the front. Amber jumps on, glass freezes, iron breaks guards, moss heals.", Damage = 0, Length = .25f, Hit = .1f, Wait = .5f },
                    new BeingAct { Id = "scatter", Name = "Scatter", Icon = "missile", Text = "Five beads leave the cord, look for enemies and come back.", Damage = 76, Beats = 2, Stagger = 40, Push = 8, Reach = 26, Angle = 360, Length = .55f, Hit = .2f, Cost = 24, Wait = 7 },
                    new BeingAct { Id = "coil", Name = "Coil", Icon = "trail", Text = "Winds itself around an enemy, holds it and draws tight.", Damage = 25, Beats = 5, Every = .22f, Last = 120, Stagger = 30, Push = 0, Reach = 9, Angle = 90, Length = 1.7f, Hit = .3f, Cost = 22, Wait = 9, Heavy = true },
                },
                Ultimate = new BeingAct { Id = "unstrung", Name = "Unstrung", Icon = "rift", Text = "The cord tears. Thirteen beads fly on their own until the cord has found them all again.", Damage = 30, Beats = 12, Every = .24f, Last = 130, Stagger = 45, Push = 6, Reach = 12, Angle = 360, Length = 3.9f, Hit = .5f, Heavy = true },
            });
            Orbit();
            Knight(); Ember(); Cloud();
        }
    }
}
