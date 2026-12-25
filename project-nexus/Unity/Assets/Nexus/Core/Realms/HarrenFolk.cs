using System.Linq;

namespace Nexus
{
    /// <summary>
    /// The people of Harrenmark who have a name: what they look like, what they wear and where they are at which hour. Pure numbers and words,
    /// so that the day of the whole town can be read, and tested, in one place.
    /// </summary>
    public static class HarrenFolk
    {
        /// <summary>From this hour on somebody is at a place: beside an anchor, in metres of its own direction.</summary>
        public sealed class Stay
        {
            public float From, X, Z, Yaw;
            public string Anchor, Pose;
            public Stay(float from, string anchor, float x, float z, float yaw, string pose = "idle") { From = from; Anchor = anchor; X = x; Z = z; Yaw = yaw; Pose = pose; }
        }
        public sealed class Person
        {
            /// <summary>Id is the name that is shown. Job is the small line below it on the first meeting.</summary>
            public string Id, Job;
            public string Body, Hair, Wear;
            public int Skin, HairColour, Eyes;
            public float Height = 1;
            /// <summary>Clothes made for this country, see Garb: one word per piece, with a colour behind the colon.</summary>
            public string Garb;
            public string Gait = "human";
            public Stay[] Day;
        }

        public static readonly Person[] All =
        {
            new Person { Id = "Edda", Job = "Post woman without post", Body = "base_f2", Hair = "bun", Wear = "c_worker", Skin = 2, HairColour = 8, Eyes = 4, Garb = "robe:1 belt collar:0 bag",
                Day = new[] { new Stay(6, "market", -1.6f, 3.4f, 160, "idle"), new Stay(12.5f, "well", 2.2f, 1.6f, 230, "talk"), new Stay(14, "market", -1.6f, 3.4f, 160, "idle"), new Stay(20.5f, "tavern", 1.5f, 3.2f, 200, "talk") } },
            new Person { Id = "Wendel", Job = "Miller", Body = "base_m2", Hair = "none", Wear = "c_worker", Skin = 1, HairColour = 8, Eyes = 0, Height = 1.03f, Garb = "apron:7 cap:7",
                Day = new[] { new Stay(5, "mill", .3f, 1.2f, 0, "inspect"), new Stay(20, "tavern", -1.8f, 3.6f, 160, "talk"), new Stay(23, "mill", 1.2f, 1.4f, 20, "idle") } },
            new Person { Id = "Ruprecht", Job = "Captain of a very small guard", Body = "base_m2", Hair = "swept", Wear = "c_worker", Skin = 3, HairColour = 7, Eyes = 5, Height = 1.05f, Garb = "tabard:0 cape:0 kettle", Gait = "fighter",
                Day = new[] { new Stay(6, "castle_gate", 1.8f, 7.5f, 10, "guard"), new Stay(12, "castle_yard", 0, 4, 0, "inspect"), new Stay(14, "castle_gate", 1.8f, 7.5f, 10, "guard"), new Stay(22, "castle_gate", -2.6f, 2.4f, -10, "guard") } },
            new Person { Id = "Jorin", Job = "Ferryman", Body = "base_m1", Hair = "crop", Wear = "mechanic", Skin = 5, HairColour = 0, Eyes = 1, Garb = "cloak:3 straw", 
                Day = new[] { new Stay(5, "ferry", 0, 2.2f, 180, "idle"), new Stay(21, "tavern", 3.4f, 2.4f, 250, "talk"), new Stay(23.5f, "ferry", 1, 3, 90, "sit") } },
            new Person { Id = "Berta", Job = "Smith", Body = "base_f2", Hair = "crop", Wear = "c_worker", Skin = 4, HairColour = 9, Eyes = 2, Height = 1.05f, Garb = "leather", Gait = "fighter",
                Day = new[] { new Stay(6, "smithy", 0, 2.6f, 0, "cast_one"), new Stay(19.5f, "tavern", -.6f, 2.4f, 120, "talk"), new Stay(22.5f, "smithy", 1.6f, 3, -30, "idle") } },
            new Person { Id = "Oswin", Job = "Innkeeper of the Drowned Bell", Body = "base_m2", Hair = "curls", Wear = "c_worker", Skin = 6, HairColour = 1, Eyes = 0, Garb = "apron:4",
                Day = new[] { new Stay(8, "tavern", .4f, 1.6f, 0, "idle"), new Stay(11, "market", 4.4f, 1, 250, "inspect"), new Stay(12.5f, "tavern", .4f, 1.6f, 0, "talk"), new Stay(2, "tavern", .4f, 1.6f, 0, "idle") } },
            new Person { Id = "Liesl", Job = "Student in her ninth year", Body = "base_f1", Hair = "long", Wear = "c_jogger", Skin = 2, HairColour = 4, Eyes = 3, Garb = "robe:5 pointed:2 belt", Gait = "mage",
                Day = new[] { new Stay(9, "academy_ruin", 2, 5, 0, "inspect"), new Stay(19, "tavern", 4.6f, 4, 220, "sit"), new Stay(23, "academy_ruin", 2, 5, 0, "cast_one") } },
            new Person { Id = "Mika", Job = "Knows everything, is eight", Body = "base_f1", Hair = "bob", Wear = "c_jogger", Skin = 3, HairColour = 9, Eyes = 2, Height = .72f, Garb = "robe:2 hooddown:3", Gait = "light",
                Day = new[] { new Stay(8, "well", -2.4f, 1.2f, 90, "idle"), new Stay(13, "church", 3, 4, 0, "idle"), new Stay(16, "well", -2.4f, 1.2f, 90, "cheer"), new Stay(20.5f, "tavern", -3.4f, 4.4f, 150, "sit") } },
            new Person { Id = "Anselm", Job = "Bell ringer, hard of hearing", Body = "base_m1", Hair = "none", Wear = "mechanic", Skin = 1, HairColour = 7, Eyes = 4, Height = .96f, Garb = "robe:4 belt hooddown:4", Gait = "mage",
                Day = new[] { new Stay(5, "church", 0, 5, 0, "idle"), new Stay(21, "church", -2, 4, 30, "sit") } },
        };
        public static Person Get(string id) => All.FirstOrDefault(p => p.Id == id);
        /// <summary>Where somebody is at an hour. Before the first entry of the day the last one of the night before counts.</summary>
        public static Stay At(Person p, float hour)
        {
            Stay best = null, last = p.Day[0];
            foreach (var s in p.Day) { if (s.From > last.From) last = s; if (s.From <= hour && (best == null || s.From > best.From)) best = s; }
            return best ?? last;
        }

        /// <summary>First names of those who only pass by, and what they say.</summary>
        public static readonly string[] Names = { "Gerlind", "Hannes", "Ottilie", "Veit", "Marthe", "Kunz", "Irmel", "Lenz", "Hedda", "Till", "Rosine", "Bruno", "Agnes", "Wolf", "Trude", "Emmerich" };
        public static readonly string[] Lines =
        {
            "You came through the gate? Then wipe your feet. We just swept the century.",
            "My brother promised to fix the fence. Now he cannot walk past it. He really cannot.",
            "Never say 'see you tomorrow' here unless you mean it.",
            "The bridge hums at night. My grandmother hummed back. They got along.",
            "I once swore off cake. Longest afternoon of my life.",
            "Is it true that people in your city sign things without reading them? How are you all still alive?",
            "The empty ones don't hurt you if you owe nothing. Who owes nothing?",
            "Wendel's flour is good. Wendel's jokes are not.",
            "If a light on the moor looks friendly, it is after something.",
            "The castle has forty rooms and one captain. He dusts.",
            "Hold your word and it holds you. Drop it, and mind your toes.",
            "That thing on your back, does it eat hay?",
        };
        public static readonly string[] Trade =
        {
            "Apples, twine, honey! The honey is a year old, the honey does not mind.",
            "I promise nothing about the cheese. I have learned.",
            "One bread, two breads. Three breads is a festival.",
            "You pay with light from a little box? No. Coins. Or a good story.",
        };
        /// <summary>Two people talk to each other when somebody comes close: speaker, line, speaker, line.</summary>
        public static readonly string[][] Scenes =
        {
            new[] { "Oswin", "Wendel, you still owe me for Tuesday.", "Wendel", "I said I would pay when the mill stops.", "Oswin", "The mill has not stopped in sixty years!", "Wendel", "I am a man of my word." },
            new[] { "Berta", "One sword, one ploughshare, one hinge. Guess which one is urgent.", "Edda", "The hinge?", "Berta", "The hinge. It is for the tavern door." },
            new[] { "Mika", "Can the bell hear us?", "Anselm", "What?", "Mika", "CAN THE BELL HEAR US?", "Anselm", "No, no. It is a bell. It never listens. It only talks." },
            new[] { "Jorin", "The river was humming again.", "Edda", "The river does not hum, Jorin.", "Jorin", "Then the bridge does. I am telling you what I hear, not what I like." },
            new[] { "Liesl", "If a promise has weight, then one could weigh a liar.", "Oswin", "Do it outside. I just mopped." },
        };
    }
}
