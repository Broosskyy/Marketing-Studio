using System.Collections.Generic;
using System.Linq;

namespace Nexus
{
    /// <summary>How a choice or a deed changes what someone thinks of Juno.</summary>
    public sealed class Effect
    {
        public readonly string Id, Option, Who;
        public readonly int By;
        /// <summary>Without an option the id is a deed.</summary>
        public Effect(string id, string option, string who, int by)
        {
            Id = id;
            Option = option;
            Who = who;
            By = by;
        }
    }

    /// <summary>Act one, "Return to Sender", and the side quests of the city as data.</summary>
    public static class CampaignScript
    {
        public const string Act = "Return to Sender";

        public static readonly Mission[] Chapters =
        {
            new Mission
            {
                Id = "ch1", Chapter = 1, Title = "One Left", Place = "Concord Plaza",
                Summary = "The last parcel of the day opens itself.",
                Extras = new[] { new Bonus { Id = "unbroken", Text = "Defeat Mawgrid without going down", Credits = 200 } },
                Steps = new[]
                {
                    new MissionStep { Id = "opening", Title = "One Left", Check = true, Goals = new[] { new Objective("opening", "Save Concord Plaza", "ch1.opening") }, Log = "A parcel without a sender opened over Concord Plaza. What came out was called Mawgrid. What was left in the box is a warm token that fits nothing in this world." },
                },
            },
            new Mission
            {
                Id = "ch2", Chapter = 2, Needs = "ch1", Start = "npc_mission", Title = "Return Address", Place = "Parcel Garage and harbour road", Credits = 400, Xp = 260,
                Summary = "Someone slipped the parcel onto the belt. The label was printed by a friend.",
                Extras = new[] { new Bonus { Id = "dodge", Text = "Take no more than two crates on the hood" } },
                Steps = new[]
                {
                    new MissionStep { Id = "brief", Check = true, Title = "Ask the Dispatcher", Goals = new[] { new Objective("brief", "Talk to Ondra on Concord Plaza", "ch2.brief", "npc_mission") }, Log = "Ondra never had the parcel on her belt. Somebody put it there." },
                    new MissionStep { Id = "garage", Check = true, Title = "The Scanner Does Not Lie", Goals = new[] { new Objective("scan", "Read the scanner in the Parcel Garage", "ch2.scan", "ch2_scanner"), new Objective("locker", "Look into locker 44", "ch2.locker", "ch2_locker", 1, true) }, Log = "The label came from the printer of Teo Marsh, who quit two years ago. A white van waits at the harbour." },
                    new MissionStep { Id = "drive", Check = true, Title = "White Van, No Plates", Goals = new[] { new Objective("car", "Take the Kestrel", "ch2.car", "ch2_car"), new Objective("spot", "Drive up to the van", "ch2.spot", "ch2_van") } },
                    new MissionStep { Id = "chase", Check = true, Title = "Pull Over", Xp = 80, Goals = new[] { new Objective("caught", "Stop the van: ram it, shoot at it or use the EMP", "ch2.caught", "ch2_van") }, Log = "After a chase through half the city the van gave up. So did Teo." },
                    new MissionStep { Id = "teo", Check = true, Title = "Courier Forty-Four", Goals = new[] { new Objective("talk", "Talk to Teo", "ch2.talk", "ch2_van") }, Log = "The parcels go through the closed customs house at Saltgate. The Cinder Syndicate runs it, and it is holding three dockers." },
                },
            },
            new Mission
            {
                Id = "ch3", Chapter = 3, Needs = "ch2", Start = "ch3_start", Title = "Customs", Place = "Saltgate customs yard", Credits = 550, Xp = 340,
                Summary = "Three dockers, one sender, seven guards.",
                Extras = new[] { new Bonus { Id = "quiet", Text = "Raise no alarm", Credits = 300 } },
                Steps = new[]
                {
                    new MissionStep { Id = "gate", Check = true, Title = "Closed for Eleven Years", Goals = new[] { new Objective("in", "Get into the customs yard", "ch3.in", "customs_yard") } },
                    new MissionStep { Id = "yard", Check = true, Title = "Three Dockers", Xp = 80, Goals = new[] { new Objective("workers", "Free the dockers", "ch3.worker", "ch3_worker", 3), new Objective("office", "Read the freight list in the office", "ch3.office", "customs_office") }, Log = "Marisol, Dov and Pim are free. The freight list reads like a timetable." },
                    new MissionStep { Id = "vault", Check = true, Title = "The Sender", Goals = new[] { new Objective("vault", "Enter the vault", "ch3.vault", "customs_vault") }, Log = "Everything comes from a man they call the Postmaster, and it comes up from the old cistern under the city." },
                    new MissionStep { Id = "out", Check = true, Title = "Leave by the Front", Goals = new[] { new Objective("out", "Leave the customs yard", "ch3.out", "customs_exit") } },
                },
            },
            new Mission
            {
                Id = "ch4", Chapter = 4, Needs = "ch3", Start = "undercroft_door", Title = "Undercroft", Place = "The cistern under the old town", Credits = 600, Xp = 420,
                Summary = "Something under the city takes the suit away. Something else wakes up.",
                Extras = new[] { new Bonus { Id = "dry", Text = "Fall into the water no more than once" } },
                Steps = new[]
                {
                    new MissionStep { Id = "down", Check = true, Title = "The Hatch", Goals = new[] { new Objective("down", "Climb down to the cistern", "ch4.down", "undercroft_door") } },
                    new MissionStep { Id = "light", Check = true, Title = "The Light Comes In", Goals = new[] { new Objective("light", "Turn the mirrors until the light reaches the lens", "ch4.light", "undercroft_lens") }, Log = "The old engine room opens to light instead of keys." },
                    new MissionStep { Id = "valves", Check = true, Title = "Let the Water Climb", Goals = new[] { new Objective("valves", "Use valves and rafts to reach the high ledge on the right", "ch4.valves", "undercroft_tunnel") } },
                    new MissionStep { Id = "climb", Check = true, Title = "A Cellar with Ambitions", Goals = new[] { new Objective("climb", "Send the light on and cross the water", "ch4.climb", "undercroft_hall") } },
                    new MissionStep { Id = "engine", Check = true, Title = "The Engine", Goals = new[] { new Objective("near", "Take a look at the engine", "ch4.near", "undercroft_engine"), new Objective("wake", "Stay on your feet", "ch4.wake", "undercroft_engine") }, Log = "Without a suit, cornered by the Fold, something woke up in Juno that had been waiting for nineteen years." },
                    new MissionStep { Id = "clamps", Check = true, Title = "Let Go of It", Xp = 100, Goals = new[] { new Objective("clamps", "Break the four clamps", "ch4.clamp", "ch4_clamp", 4) } },
                    new MissionStep { Id = "choice", Check = true, Title = "A Stamp, Not a Weapon", Goals = new[] { new Objective("choice", "Decide about the engine", "ch4.choice", "undercroft_engine") }, Log = "The engine marks things so that the Fold knows where to bring them. Somebody has been posting parcels with it." },
                },
            },
            new Mission
            {
                Id = "ch5", Chapter = 5, Needs = "ch4", Start = "blocks_center", Title = "Falling Blocks", Place = "Old town", Credits = 650, Xp = 460,
                Summary = "Somebody has posted a street. It has to be tidied up.",
                Extras = new[] { new Bonus { Id = "gentle", Text = "Let nobody get stuck under a block" } },
                Steps = new[]
                {
                    new MissionStep { Id = "arrive", Check = true, Title = "It Is Raining Order", Goals = new[] { new Objective("arrive", "Reach the old town", "ch5.arrive", "blocks_center") } },
                    new MissionStep { Id = "first", Check = true, Title = "Tidy Up", Goals = new[] { new Objective("row1", "Fill one row from house to house", "ch5.row", "ch5_row") }, Log = "The blocks fall into a grid. A full row is accepted and vanishes." },
                    new MissionStep { Id = "call", Title = "Five People", Goals = new[] { new Objective("call", "Call for help", "ch5.call", "blocks_center") } },
                    new MissionStep { Id = "escort", Check = true, Title = "Behind the Bakery", Xp = 100, Goals = new[] { new Objective("safe", "Bring the people through", "ch5.safe", "ch5_civ", 5) }, Log = "Five people from behind the bakery are safe." },
                    new MissionStep { Id = "spell", Check = true, Title = "The Street Spells Something", Xp = 100, Goals = new[] { new Objective("rows", "Clear the rows and read what they spell", "ch5.row", "ch5_row", 3) }, Log = "The rows spelled an address: Old Post Office, roof." },
                    new MissionStep { Id = "out", Check = true, Title = "The Address", Goals = new[] { new Objective("out", "Catch your breath", "ch5.out", "blocks_center") } },
                },
            },
            new Mission
            {
                Id = "ch6", Chapter = 6, Needs = "ch5", Start = "post_door", Title = "The Postmaster", Place = "Roof of the Old Post Office", Credits = 1000, Xp = 700, Items = new[] { "trophy_post" },
                Summary = "He is expecting her. He has put out a chair.",
                Extras = new[] { new Bonus { Id = "punctual", Text = "Defeat Vane within four minutes", Credits = 300 } },
                Steps = new[]
                {
                    new MissionStep { Id = "climb", Check = true, Title = "Mind the Tiles", Goals = new[] { new Objective("roof", "Fly to the roof of the Old Post Office", "ch6.roof", "post_roof") } },
                    new MissionStep { Id = "seals", Check = true, Title = "Three Seals", Xp = 80, Goals = new[] { new Objective("seals", "Break the seals over the roof", "ch6.seal", "ch6_seal", 3) } },
                    new MissionStep { Id = "offer", Check = true, Title = "The Chair", Goals = new[] { new Objective("talk", "Talk to the Postmaster", "ch6.talk", "post_roof") }, Log = "Aurel Vane has followed letters from nowhere for nineteen years. Every one of them was right." },
                    new MissionStep { Id = "duel", Check = true, Title = "By the Book", Xp = 200, Goals = new[] { new Objective("boss", "Defeat the Postmaster", "ch6.boss", "ch6_vane") } },
                    new MissionStep { Id = "letter", Check = true, Title = "The Last Letter", Goals = new[] { new Objective("letter", "Read the letter", "ch6.letter", "post_roof") }, Log = "The last letter was for Juno. Nineteen years old, and in her own handwriting." },
                    new MissionStep { Id = "home", Check = true, Title = "Noodles", Goals = new[] { new Objective("home", "Go to Ondra on Concord Plaza", "ch6.home", "npc_mission") }, Log = "The sender is found. The postage is still open." },
                },
            },
        };

        public static readonly Mission[] Side =
        {
            new Mission
            {
                Id = "sq1", Needs = "ch1", Start = "sq1_nela", Title = "Dead Letters", Place = "Market", Credits = 260, Xp = 160,
                Summary = "Old letters vanish from a mailbox. The bills all arrive.",
                Steps = new[]
                {
                    new MissionStep { Id = "ask", Check = true, Title = "Nela's Mailbox", Goals = new[] { new Objective("ask", "Talk to Nela", "sq1.ask", "sq1_nela") } },
                    new MissionStep { Id = "clues", Check = true, Title = "Four Small Things", Goals = new[] { new Objective("box", "Look at the mailbox", "sq1.box", "sq1_box"), new Objective("boy", "Ask the boy at the arcade", "sq1.boy", "sq1_boy"), new Objective("pile", "Look at the torn envelopes", "sq1.pile", "sq1_pile"), new Objective("ledge", "Search the ledge above the street", "sq1.ledge", "sq1_ledge") }, Log = "Scratches in threes, brass dust, a ticking bird, and oil that smells familiar." },
                    new MissionStep { Id = "guess", Check = true, Title = "Who Was It?", Goals = new[] { new Objective("guess", "Work out who took the letters", "sq1.guess", "sq1_ledge") } },
                    new MissionStep { Id = "nest", Check = true, Title = "Twenty-Three Letters", Goals = new[] { new Objective("nest", "Follow Motte to the nest", "sq1.nest", "sq1_nest") }, Log = "Motte sorted twenty-three letters by smell." },
                    new MissionStep { Id = "back", Check = true, Title = "Mail", Goals = new[] { new Objective("back", "Bring Nela her letter", "sq1.back", "sq1_nela") }, Log = "Nela's brother finds the sea too loud." },
                },
            },
            new Mission
            {
                Id = "sq2", Needs = "ch1", Start = "sq2_basri", Title = "Three Pots of Soup", Place = "Market and terraces", Credits = 240, Xp = 150,
                Summary = "Basri's hip is on strike. The soup is not.",
                Extras = new[] { new Bonus { Id = "hot", Text = "Deliver every pot hot" } },
                Steps = new[]
                {
                    new MissionStep { Id = "ask", Check = true, Title = "Can You Carry Soup?", Goals = new[] { new Objective("ask", "Talk to Basri", "sq2.ask", "sq2_basri") } },
                    new MissionStep { Id = "run", Check = true, Title = "Do Not Spill", Goals = new[] { new Objective("doors", "Deliver the soup before it gets cold", "sq2.door", "sq2_door", 3) }, Log = "Greta says perfect. Haas says too thin. Olm's door stays shut." },
                    new MissionStep { Id = "tell", Check = true, Title = "And Olm?", Goals = new[] { new Objective("tell", "Go back to Basri", "sq2.tell", "sq2_basri") }, Log = "Basri had known. There was one pot left." },
                },
            },
            new Mission
            {
                Id = "sq3", Needs = "ch1", Start = "sq3_wim", Title = "First Place: ILA", Place = "Arcade", Credits = 260, Xp = 160,
                Summary = "An old cabinet remembers someone. Its battery is dying.",
                Steps = new[]
                {
                    new MissionStep { Id = "ask", Check = true, Title = "Do Not Touch", Goals = new[] { new Objective("ask", "Talk to Wim", "sq3.ask", "sq3_wim") } },
                    new MissionStep { Id = "cells", Check = true, Title = "Three Cells", Goals = new[] { new Objective("cells", "Carry the cells to the cabinet before they run flat", "sq3.cell", "sq3_cell", 3) } },
                    new MissionStep { Id = "end", Check = true, Title = "Just a Number", Goals = new[] { new Objective("end", "Talk to Wim", "sq3.end", "sq3_wim") }, Log = "Ila Renn, eighty-one thousand two hundred, is still in first place." },
                },
            },
            new Mission
            {
                Id = "sq4", Needs = "ch3", Start = "sq4_nine", Title = "Unit Nine Declines", Place = "Behind the Parcel Garage", Credits = 280, Xp = 180,
                Summary = "A Syndicate drone does not want to shoot any more.",
                Steps = new[]
                {
                    new MissionStep { Id = "find", Check = true, Title = "Sorry", Goals = new[] { new Objective("find", "Talk to the drone", "sq4.find", "sq4_nine") } },
                    new MissionStep { Id = "guard", Check = true, Title = "The Others Are Coming", Goals = new[] { new Objective("guard", "Protect Unit Nine", "sq4.wave", "sq4_nine", 2) }, Log = "Two flights came for Unit Nine. None went back." },
                    new MissionStep { Id = "end", Check = true, Title = "What Does One Do Without", Goals = new[] { new Objective("end", "Talk to Unit Nine", "sq4.end", "sq4_nine") }, Log = "Unit Nine has no orders any more and is getting used to it." },
                },
            },
        };

        public static readonly Mission[] All = Chapters.Concat(Side).ToArray();
        public static Mission Get(string id) => All.FirstOrDefault(m => m.Id == id);

        public static readonly Effect[] Effects =
        {
            new Effect("ch2.locker", null, "teo", 1),
            new Effect("ch2.teo", "trust", "teo", 1),
            new Effect("ch2.teo", "press", "teo", -1),
            new Effect("ch2.fate", "free", "teo", 2),
            new Effect("ch2.fate", "free", "rook", -1),
            new Effect("ch2.fate", "watch", "teo", -2),
            new Effect("ch2.fate", "watch", "rook", 2),
            new Effect("ch3.quiet", null, "rook", 1),
            new Effect("ch3.ledger", "rook", "rook", 2),
            new Effect("ch3.ledger", "rook", "teo", -1),
            new Effect("ch3.ledger", "rook", "ondra", -1),
            new Effect("ch3.ledger", "torn", "rook", 1),
            new Effect("ch3.ledger", "torn", "teo", 1),
            new Effect("ch3.ledger", "torn", "ondra", 1),
            new Effect("ch3.ledger", "burn", "rook", -2),
            new Effect("ch3.ledger", "burn", "teo", 1),
            new Effect("ch4.engine", "stop", "ondra", 1),
            new Effect("ch5.help", "rook", "rook", 2),
            new Effect("ch5.help", "teo", "teo", 2),
            new Effect("ch5.help", "ondra", "ondra", 2),
            new Effect("ch6.vane", "work", "ondra", 1),
            new Effect("ch6.vane", "arrest", "rook", 1),
            new Effect("sq1.nest", "job", "ondra", 1),
            new Effect("sq4.nine", "job", "ondra", 1),
        };
    }

    /// <summary>All conversations, found by id.</summary>
    public static partial class CampaignTalks
    {
        static Dictionary<string, Talk> all;
        static Dictionary<string, Question> questions;

        static void Load()
        {
            if (all != null) return;
            all = new Dictionary<string, Talk>();
            questions = new Dictionary<string, Question>();
            foreach (var t in ChaptersOneToFour().Concat(ChaptersFiveAndSix()).Concat(SideQuests()))
            {
                all.Add(t.Id, t.Number());
                foreach (var l in t.Every()) if (l.Ask != null) questions[l.Ask.Id] = l.Ask;
            }
        }

        public static IEnumerable<Talk> All { get { Load(); return all.Values; } }
        public static Talk Get(string id) { Load(); return all.TryGetValue(id, out var t) ? t : null; }
        public static Question Question(string id) { Load(); return questions.TryGetValue(id, out var q) ? q : null; }
    }
}
