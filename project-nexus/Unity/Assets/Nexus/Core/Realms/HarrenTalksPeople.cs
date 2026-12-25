namespace Nexus
{
    /// <summary>What the people of Eichfurt say: a first meeting, a second talk that remembers, and small things for later.</summary>
    public static partial class HarrenTalks
    {
        static bool Did(Campaign c, string deed) => c.Deed("hm_"+deed);

        static Talk[] People() => new[]
        {
            // ---- the post woman
            new Talk("edda_meet")
                .Say("Edda", "Stop. That is a courier's bag. That is a real courier's bag!", "wave")
                .Say("Juno", "It's a real courier too. Mostly.")
                .Say("Edda", "Eleven years I have stood at this table. Eleven years, and the only thing that comes through that gate is weather.")
                .Say("Juno", "You waited the whole time?")
                .Say("Edda", "I said I would. You will notice that people here are careful with that sentence."),
            new Talk("edda_more")
                .When(c => !Did(c, "done"), t => t
                    .Say("Edda", "I sort the letters every morning. There are none, so it goes quickly.")
                    .Say("Juno", "What do you do with the rest of the day?")
                    .Say("Edda", "I check whether I made a mistake."))
                .When(c => Did(c, "done"), t => t
                    .Say("Edda", "Seven letters today. Seven! Somebody wrote only to ask how tall our church is.")
                    .Say("Juno", "How tall is it?")
                    .Say("Edda", "I have no idea. I am going to measure it myself, and I am going to enjoy it.")),
            // ---- the miller
            new Talk("wendel_meet")
                .Say("Wendel", "Mind the wheel. It takes sleeves. It took a bishop's sleeve once.", "talk")
                .Say("Juno", "Did he get it back?")
                .Say("Wendel", "He got a sack of flour. He seemed happier with the flour."),
            new Talk("wendel_more")
                .When(c => !Did(c, "mill"), t => t
                    .Say("Wendel", "At night there is iron walking around my mill. I count the steps. Iron does not get tired, you know. I do."))
                .When(c => Did(c, "mill") && !Did(c, "done"), t => t
                    .Say("Wendel", "You put four suits of armour in my mill pond. The ducks have moved in. I am charging them rent."))
                .When(c => Did(c, "done"), t => t
                    .Say("Wendel", "The wheel turns lighter since that night. As if the river had put something down.")
                    .Say("Juno", "Maybe it did.")
                    .Say("Wendel", "Then I hope it does not pick it up again. Here, a bread. No, you owe me nothing. Listen to me: nothing.")),
            // ---- the captain
            new Talk("ruprecht_meet")
                .Say("Ruprecht", "Halt! State your name, your business, and whether you intend to touch the banisters.", "guard")
                .Say("Juno", "Juno. Courier. I'm not planning anything with banisters.")
                .Say("Ruprecht", "Good. I am the guard.")
                .Say("Juno", "All of it?")
                .Say("Ruprecht", "On Sundays there are two of us. My sister helps."),
            new Talk("ruprecht_more")
                .When(c => !Did(c, "done"), t => t
                    .Say("Ruprecht", "Forty rooms. I know every one of them by its draught."))
                .When(c => Did(c, "done"), t => t
                    .Say("Ruprecht", "I have been thinking. When you stood on that bridge I had promised to hold the gate. So I held the gate.")
                    .Say("Ruprecht", "It was the hardest thing I ever did, holding a gate that nobody wanted.")
                    .Say("Juno", "Somebody had to be there if I came back.")
                    .Say("Ruprecht", "Yes. That is what my sister said. With more words.")),
            // ---- the ferryman
            new Talk("jorin_meet")
                .Say("Jorin", "Across?")
                .Say("Juno", "I can fly, actually.")
                .Say("Jorin", "So can ducks. They still sit in my boat.", "sit"),
            new Talk("jorin_more")
                .Say("Jorin", "Look over the side under the bridge, on the evening side. Something down there has been shining since spring. I would dive for it, but I promised my wife I would die dry.")
                .When(c => Did(c, "done"), t => t
                    .Say("Jorin", "The bridge does not hum any more. It snores. Big difference. Snoring means somebody is asleep and means to wake up again.")),
            // ---- the smith
            new Talk("berta_meet")
                .Say("Berta", "Hold this.", "cast_one")
                .Say("Juno", "It's hot!")
                .Say("Berta", "Yes. Now I know you hold things when somebody asks. That is worth more than a passport here."),
            new Talk("berta_more")
                .Say("Berta", "The empty suits? Good work, old work. My grandmother's work, some of it. She would be so angry.")
                .Say("Juno", "Because they attack people?")
                .Say("Berta", "Because nobody oils them. When one falls apart, hit the glowing bit before it remembers how it goes together.")
                .When(c => Did(c, "done"), t => t
                    .Say("Berta", "I am making a hinge for the bridge. It has no door. But after sixty years of tavern doors I wanted to do something nice.")),
            // ---- the innkeeper
            new Talk("oswin_meet")
                .Say("Oswin", "Welcome to the Drowned Bell! We have soup.", "wave")
                .Say("Juno", "What else?")
                .Say("Oswin", "A second soup.")
                .Say("Halcyon", "I recommend the first soup. The second soup is looking at me."),
            new Talk("oswin_more")
                .Say("Oswin", "Rules of the house. No fighting, no singing after midnight, and nobody promises anything after the third cup. That last one is painted on the wall. In red.")
                .When(c => Did(c, "camp"), t => t
                    .Say("Oswin", "The toll cutters are gone from the road, I hear. Two of them asked me for work. They peel turnips now, and they are frighteningly good with knives.")),
            // ---- the student
            new Talk("liesl_meet")
                .Say("Liesl", "Don't step there! That stone is mid-sentence.", "inspect")
                .Say("Juno", "The academy fell down. Shouldn't you be studying somewhere with a roof?")
                .Say("Liesl", "I promised to finish my studies here. Then the here fell on the studies. I am in my ninth year."),
            new Talk("liesl_more")
                .Say("Liesl", "I have a theory. In your city light carries messages. Here a given word carries weight. Real weight. I once swore silence for a week and put on six pounds.")
                .Say("Halcyon", "That is not physics.")
                .Say("Liesl", "No. It is manners. Very old, very heavy manners.")
                .When(c => Did(c, "done"), t => t
                    .Say("Liesl", "I can graduate! The bridge released everybody whose word cannot be kept. I am free to go anywhere. I think I will stay one more year.")),
            // ---- the child
            new Talk("mika_meet")
                .Say("Mika", "Your owl is broken. It has no feathers.", "wave")
                .Say("Halcyon", "I am not an owl.")
                .Say("Mika", "That's what a broken owl would say.")
                .Say("Juno", "I like this one."),
            new Talk("mika_more")
                .Say("Mika", "I know a rhyme for the bells. Grandfather Anselm forgot it, but he forgot that he forgot, so he's not sad.")
                .Say("Mika", "Small one first, she wakes the sun. Big one next, the bread is done. Small again, the cows come home. Middle last, and no one's alone.")
                .Say("Halcyon", "Small, big, small, middle. I have it.")
                .When(c => Did(c, "bells"), t => t
                    .Say("Mika", "You rang it right! The whole church went gold. Grandfather cried and then said it was the onions. There were no onions.")),
            // ---- the bell ringer
            new Talk("anselm_meet")
                .Say("Anselm", "You need not shout, child.")
                .Say("Juno", "I didn't say anything.")
                .Say("Anselm", "What?", null),
            new Talk("anselm_more")
                .When(c => !Did(c, "bells"), t => t
                    .Say("Anselm", "Three bells. There was an order to them once, for the evening. When they ring in that order, the church opens its hand. My father's words. I have only the ringing left, not the order.")
                    .Say("Anselm", "The little one by the well sings something. Children keep what old people lose."))
                .When(c => Did(c, "bells"), t => t
                    .Say("Anselm", "I heard it. Do you understand? I have not heard a bell in nine years. That one I heard.")),
        };

        // ---- the stones: which words are cut into them
        static Talk[] Stones() => new[]
        {
            Stone("stone_1", "forward", "sheathed", "Two sentences, worn smooth by hands. Whoever says one of them and means it gets something for it. Whoever breaks it gets a visitor."),
            Stone("stone_2", "together", "aloft", "Somebody left wool on this one. And a feather. I believe the stone takes both sorts."),
            Stone("stone_3", "bare", "near", "This one is for the brave, or for the foolish. The stone does not seem to keep separate lists."),
        };
        static Talk Stone(string id, string a, string b, string words)
        {
            Option O(string oath) { var o = OathBook.Get(oath); return new Option(oath, o.Vow+" "+o.Gives); }
            return new Talk(id).When(c => !Did(c, id), t => t.Say("Halcyon", words)).Ask("hm_"+id, null, 0, "none", O(a), O(b), new Option("none", "I give no word today."));
        }
    }
}
