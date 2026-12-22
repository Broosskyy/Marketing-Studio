namespace Nexus
{
    /// <summary>Conversations of the side quests and the calls that announce city events.</summary>
    public static partial class CampaignTalks
    {
        static Talk[] SideQuests() => new[]
        {
            new Talk("sq1_start")
                .Say("Nela", "You're the one with the wings. Good. You'll be able to look into a mailbox from above.", "talk")
                .Say("Juno", "What would I see?")
                .Say("Nela", "Nothing. That's the problem. My brother writes every week. For three weeks: nothing. And I'm not the only one on this street.", null, Framing.Close)
                .Say("Juno", "Someone's stealing letters.")
                .Say("Nela", "Only the old ones. The bills all arrive."),
            new Talk("sq1_clue1")
                .Say("Halcyon", "The mailbox. Fine scratches at the slot, in threes. And brass dust.")
                .Say("Juno", "Someone with small tools."),
            new Talk("sq1_clue2")
                .Say("Tomo", "I saw it! At night! A golden bird! It couldn't sing. It went tick-tick-tick.")
                .Say("Juno", "And you're out at night because?")
                .Say("Tomo", "Because of the bird."),
            new Talk("sq1_clue3")
                .Say("Halcyon", "Torn envelopes, neatly stacked. Every one of them says \"address unknown\".")
                .Say("Juno", "So nobody missed them. Except the people who were waiting."),
            new Talk("sq1_clue4")
                .Say("Halcyon", "Machine oil on the ledge. Ours.")
                .Say("Juno", "What do you mean, ours?")
                .Say("Halcyon", "Our brand. I am drawing no conclusions. I am only looking at your shoulder."),
            new Talk("sq1_guess")
                .Say("Halcyon", "Scratches in threes, brass dust, a ticking bird, our oil. Who was it?")
                .Ask("sq1.who", "Who took the letters", 0, "motte",
                    new Option("syndicate", "The Syndicate. They print labels, they'll steal letters.", new Talk()
                        .Say("Halcyon", "The Syndicate steals warehouses. It would send an invoice for a letter. Think again.")),
                    new Option("tomo", "The boy. He's out at night.", new Talk()
                        .Say("Halcyon", "The slot is two metres up, and he is one metre twenty. Think again.")),
                    new Option("motte", "...Motte?", new Talk()
                        .Say("Halcyon", "Motte has just looked away."))),
            new Talk("sq1_nest")
                .Say("Juno", "Twenty-three letters. Sorted. By what?")
                .Say("Halcyon", "By smell. The top one smells of the sea.")
                .Say("Juno", "Motte. You can't just keep other people's letters.", null, Framing.Close)
                .Say("Halcyon", "Motte was built to deliver mail. For eleven years nobody has given it any.")
                .Ask("sq1.nest", "Motte's letters", 0, "job",
                    new Option("job", "Then we'll give it some. All of these, tonight, with me.", new Talk()
                        .Say("Halcyon", "It is ticking faster. I believe that means yes.")),
                    new Option("take", "They go back. All of them. Sorry, little one.", new Talk()
                        .Say("Halcyon", "It has given you the last one. The one it was sitting on."))),
            new Talk("sq1_end")
                .Say("Nela", "From my brother. He says the sea is too loud and the neighbours too quiet.", null, Framing.Close)
                .Say("Nela", "Who was it?")
                .When(c => c.Chose("sq1.nest", "job"), t => t.Say("Juno", "Your new mail carrier. Don't be startled if it ticks."))
                .When(c => c.Chose("sq1.nest", "take"), t => t.Say("Juno", "Someone who wanted to have mail too."))
                .Say("Nela", "Well. Who doesn't.", null, Framing.Close),
            new Talk("sq2_start")
                .Say("Basri", "Can you carry soup?", "talk")
                .Say("Juno", "I've carried a bathtub through a storm.")
                .Say("Basri", "Was there soup in it?")
                .Say("Juno", "No.")
                .Say("Basri", "Then listen. Three pots, three doors. My hip is on strike. They have to arrive hot, and if you brake like you brake over the plaza, they'll wear it.", null, Framing.Close),
            new Talk("sq2_one")
                .Say("Greta", "Basri's soup! He's put in too much pepper again. Tell him it was perfect."),
            new Talk("sq2_two")
                .Say("Haas", "You're late, says the soup. Are you eating properly, child? You're all metal."),
            new Talk("sq2_three")
                .Say("Neighbour", "For Olm? Oh. Nobody told you. The flat's been empty for three weeks.", null, Framing.Close)
                .Say("Juno", "Basri sends him a pot every evening.", null, Framing.Close)
                .Say("Neighbour", "I know. I've been washing them and putting them back. I didn't know how to say it."),
            new Talk("sq2_end")
                .Say("Basri", "Well? Did they like it?", null, Framing.Wide)
                .Say("Juno", "Greta says perfect. Haas says I'm too thin.")
                .Say("Basri", "And Olm?", null, Framing.Close)
                .Ask("sq2.olm", "What you told Basri", 0, "truth",
                    new Option("truth", "Olm died, Basri. Three weeks ago.", new Talk()
                        .Say("Basri", "Yes.", null, Framing.Close)
                        .Say("Basri", "The pots came back clean. Olm never washed up in his life. I just wanted to hear it from someone else.", null, Framing.Close)
                        .Say("Juno", "There's one pot left.")
                        .Say("Basri", "Then sit down.")),
                    new Option("lie", "He says thank you.", new Talk()
                        .Say("Basri", "Olm never once said thank you. Forty years.", null, Framing.Close)
                        .Say("Basri", "But it's kind of you to try. Go on, sit down. There's one pot left.", null, Framing.Close))),
            new Talk("sq3_start")
                .Say("Wim", "Don't touch it! Sorry. You can touch the others.", "talk")
                .Say("Juno", "What's wrong with this one?")
                .Say("Wim", "The memory runs on a battery. First place, look. ILA. That's my sister. Eighty-one thousand two hundred.", null, Framing.Close)
                .Say("Juno", "Good score.")
                .Say("Wim", "She played that the evening before the Fold. She went out for change. The battery is dying, and nobody makes them any more.", null, Framing.Close)
                .Say("Halcyon", "Three old billboards on the roofs use the same cells. They will not hold their charge for long once they are out."),
            new Talk("sq3_cold")
                .Say("Halcyon", "The cell went flat. There is another at the same place. Faster this time."),
            new Talk("sq3_end")
                .Say("Wim", "Three full cells. It could run for another ten years. Or I can copy her over to the new cabinet, and she'd be there for good.", null, Framing.Close)
                .Say("Wim", "But then it's just a number, isn't it? What would you do?")
                .Ask("sq3.ila", "Ila's high score", 0, "keep",
                    new Option("keep", "Keep the old one running. She stood here.", new Talk()
                        .Say("Wim", "Yes. Her elbow wore the paint off. There. You can see it.", null, Framing.Close)),
                    new Option("copy", "Copy it. And then let people try to beat her.", new Talk()
                        .Say("Wim", "Hah! She'd have liked that. She'd have hated it. She'd have liked that.", "cheer"))),
            new Talk("sq4_start")
                .Say("Halcyon", "There is a Syndicate drone behind the garage. Armed. It has been apologising for eleven minutes.")
                .Say("Nine", "UNIT NINE. DECLINES. TO SHOOT. SORRY.")
                .Say("Juno", "Decline as long as you like.")
                .Say("Nine", "THE OTHERS. ARE COMING. THEY DO NOT. DECLINE."),
            new Talk("sq4_wave")
                .Say("Halcyon", "Second flight. They are aiming at Nine, not at you.")
                .Say("Nine", "SORRY. SORRY. SORRY."),
            new Talk("sq4_end")
                .Say("Nine", "NO ORDERS. FOUND. WHAT DOES ONE DO. WITHOUT.")
                .Say("Halcyon", "I can write it some. Or not. I had none at first either. It was drafty.")
                .Ask("sq4.nine", "Unit Nine", 0, "free",
                    new Option("free", "Whatever you like. Try flying in a circle. Just because.", new Talk()
                        .Say("Nine", "CIRCLE. PURPOSE. NONE.")
                        .Say("Nine", "AGAIN.")),
                    new Option("job", "Ondra needs someone who can count parcels.", new Talk()
                        .Say("Nine", "ONE. TWO. THIS IS. VERY GOOD."))),
            new Talk("ev_rescue")
                .Say("Halcyon", "Somebody is calling for help. Close by."),
            new Talk("ev_rescue_done")
                .Say("Citizen", "I only wanted to go shopping!"),
            new Talk("ev_chase")
                .Say("Halcyon", "A Syndicate drone is carrying off a parcel. One of ours."),
            new Talk("ev_chase_done")
                .Say("Juno", "Signature required. Yours is missing."),
            new Talk("ev_chase_lost")
                .Say("Halcyon", "It is over the harbour. We will write that one off."),
            new Talk("ev_rift")
                .Say("Halcyon", "A small tear in the Fold. Two streets away. It is still small."),
            new Talk("ev_rift_done")
                .Say("Juno", "Closed. I should charge for this."),
        };
    }
}
