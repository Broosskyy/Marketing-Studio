namespace Nexus
{
    /// <summary>Conversations of chapters five and six and what people say afterwards.</summary>
    public static partial class CampaignTalks
    {
        static Talk[] ChaptersFiveAndSix() => new[]
        {
            new Talk("ch5_start")
                .Say("Juno", "Those are parcels. Somebody posted a street.", null, Framing.Wide)
                .Say("Halcyon", "They fall into a grid. Eight wide. When a row is full, it is accepted and vanishes.")
                .Say("Juno", "So if we tidy up, it goes away.")
                .Say("Halcyon", "You have never tidied up in your life."),
            new Talk("ch5_help")
                .Say("Halcyon", "Shadow means block. A blow moves one a step, a harder one sends it sliding."),
            new Talk("ch5_first")
                .Say("Halcyon", "Accepted. And there was writing on it. For a moment."),
            new Talk("ch5_call")
                .Say("Ondra", "Five people are stuck behind the bakery! I can send for help, but only one lot will get through in time!")
                .Ask("ch5.help", "Who you called for help", 12, "ondra",
                    new Option("rook", "Rook. The watch has shields.", new Talk()
                        .When(c => c.Friend("rook"), t => t.Say("Rook", "Already on my way. Six officers, six shields. We'll take the roofs off your hands."))
                        .When(c => !c.Friend("rook"), t => t.Say("Rook", "For the people, not for you. Two officers. I don't have more who still trust you."))),
                    new Option("teo", "Teo. Teo can get a van through anything.", new Talk()
                        .When(c => c.Chose("ch2.fate", "free"), t => t.Say("Teo", "I'm in the next street. Don't ask why. I'll park sideways, that thing keeps out more than you'd think."))
                        .When(c => c.Chose("ch2.fate", "watch"), t => t.Say("Teo", "From a cell? With a kettle? Hang on. Rook is holding the door open. Rook says it's an exercise."))),
                    new Option("ondra", "You, Ondra. You've got the big truck.", new Talk()
                        .Say("Ondra", "Me? I haven't driven since the Fold! Hah! Get those people ready!"))),
            new Talk("ch5_civ1")
                .Say("Baker", "My bread's still in the oven!"),
            new Talk("ch5_civ2")
                .Say("Child", "Is that real? Can I have one?"),
            new Talk("ch5_civ3")
                .Say("Retiree", "Nineteen years ago they were round."),
            new Talk("ch5_civ4")
                .Say("Student", "I have an exam in an hour. Tell me it's cancelled."),
            new Talk("ch5_civ5")
                .Say("Tourist", "The guidebook says this quarter is quiet."),
            new Talk("ch5_pinned")
                .Say("Halcyon", "Somebody is stuck under a block. Push it away."),
            new Talk("ch5_raiders")
                .Say("Halcyon", "Flyers in formation. They come down in step. A full row strikes upward: it hits everything above it."),
            new Talk("ch5_spell")
                .Say("Halcyon", "The rows leave letters behind. That was the first. Keep clearing.")
                .Say("Juno", "The invoice for this is going to be read very slowly."),
            new Talk("ch5_out")
                .Say("Halcyon", "The rows make a sentence. An address, to be exact.", null, Framing.Wide)
                .Say("Juno", "Old Post Office. Roof.")
                .When(c => c.Chose("ch5.help", "rook") && c.Friend("rook"), t => t.Say("Rook", "Everyone accounted for. I'll hold the street. You go up. And Varr: come down again.", null, Framing.Close))
                .When(c => c.Chose("ch5.help", "rook") && !c.Friend("rook"), t => t.Say("Rook", "Everyone accounted for. We still have to talk about you. Later. Go up.", null, Framing.Close))
                .When(c => c.Chose("ch5.help", "teo"), t => t.Say("Teo", "The van's done for. The deposit too. Best trip I've made in two years.", null, Framing.Close))
                .When(c => c.Chose("ch5.help", "ondra"), t => t.Say("Ondra", "Did you see that? Did you see me drive? I'm never doing it again.", null, Framing.Close))
                .Say("Juno", "Nineteen years nobody sorted mail up there.", null, Framing.Close)
                .Say("Halcyon", "Somebody did."),
            new Talk("ch6_climb")
                .Say("Vane", "Miss Varr. You are four minutes early. Please mind the roof tiles, they were relaid on Tuesday.")
                .Say("Juno", "He's expecting me?")
                .Say("Halcyon", "He has put out a chair."),
            new Talk("ch6_locks")
                .Say("Halcyon", "Three seals hold the barrier over the roof. Break them."),
            new Talk("ch6_offer")
                .Say("Vane", "Aurel Vane, Postmaster. Forgive the chair, it's the only one that survived the Fold.", "salute", Framing.Wide)
                .Say("Juno", "You posted a monster to a public square.")
                .Say("Vane", "On time, and with the correct postage. Three hundred people were frightened and none of them died, because you were there. That was in the instructions too.", null, Framing.Close)
                .Say("Juno", "Whose instructions?")
                .Say("Vane", "The night of the Fold I sorted letters here. One fell through the ceiling. It told me the next one would come in nine days. It came in nine days. I have never been late since.", null, Framing.Close)
                .When(c => c.Deed("ch3.quiet"), t => t.Say("Vane", "You were considerate with my people at Saltgate. I noticed that."))
                .When(c => !c.Deed("ch3.quiet"), t => t.Say("Vane", "You were loud at Saltgate. I have had to write a great many get-well cards."))
                .When(c => c.Chose("ch3.ledger", "burn"), t => t.Say("Vane", "And you burned my ledger. Nineteen years of tidy handwriting. That was unkind.", null, Framing.Close))
                .When(c => c.Chose("ch4.engine", "stop"), t => t.Say("Vane", "You switched off the engine. That is not in any letter. It worries me more than you do."))
                .When(c => c.Chose("ch4.engine", "run"), t => t.Say("Vane", "And you left the engine running. Thank you. So it was in the letter."))
                .Say("Vane", "One parcel is left. Yours. Give me the token, go home, and nobody else needs to be frightened.", null, Framing.Close)
                .Ask("ch6.offer", "Vane's offer on the roof", 15, "refuse",
                    new Option("refuse", "I don't hand anything over without a signature.", new Talk()
                        .Say("Vane", "Then we do it by the book.")),
                    new Option("ask", "What happens if you're late? Just once?", new Talk()
                        .Say("Vane", "I don't know.", null, Framing.Close)
                        .Say("Juno", "You've never asked yourself that? In nineteen years?", null, Framing.Close)
                        .Say("Vane", "Every night, Miss Varr. Please defend yourself.", null, Framing.Close)),
                    new Option("bluff", "Here. Catch.", new Talk()
                        .Say("Halcyon", "That was a bottle cap.")
                        .Say("Vane", "A bottle cap. That is not in the letter. That is NOT in the letter.", null, Framing.Close)
                        .Say("Juno", "He looked so sure of himself."))),
            new Talk("ch6_phase2")
                .Say("Vane", "Express delivery."),
            new Talk("ch6_phase3")
                .Say("Vane", "You are behind schedule, Miss Varr. We both are.")
                .When(c => c.Chose("ch6.offer", "ask"), t => t.Say("Vane", "Just once. What if. No. No!")),
            new Talk("ch6_fall")
                .Say("Vane", "So it is late now.", "hit", Framing.Wide)
                .Say("Juno", "And?")
                .Say("Vane", "Nothing. The clock keeps going. I had imagined that differently.", null, Framing.Close)
                .Say("Vane", "The last letter. For you. I never opened it. One does not open other people's mail.", null, Framing.Close)
                .Ask("ch6.vane", "What happened to Aurel Vane", 0, "arrest",
                    new Option("arrest", "Rook has a cell with a kettle.", new Talk()
                        .Say("Vane", "Does it have a clock?")
                        .Say("Juno", "I'll ask them to take it down.", null, Framing.Close)
                        .Say("Vane", "Thank you.", null, Framing.Close)),
                    new Option("work", "Three hundred people walked home because of you. You're going to apologise. In person. Door by door.", new Talk()
                        .Say("Vane", "Three hundred deliveries. Without a letter to tell me how.", null, Framing.Close)
                        .Say("Juno", "You ring the bell. The rest you make up."))),
            new Talk("ch6_letter")
                .Say("Juno", "No stamp. It's got my name on it.", null, Framing.Close)
                .Say("Halcyon", "The ink is nineteen years old.")
                .Say("Juno", "\"Return to sender. You'll know the place when the key gets warm. Don't be late. And say sorry to Aurel for me.\"", null, Framing.Close)
                .Say("Halcyon", "I have compared the handwriting.")
                .Say("Juno", "You don't need to.", null, Framing.Close)
                .Say("Juno", "That's how I write a seven. Nobody else writes a seven like that.", null, Framing.Close)
                .Say("Halcyon", "Nineteen years ago you were eight.")
                .Say("Juno", "Yes.", null, Framing.Wide),
            new Talk("ch6_epilogue")
                .Say("Ondra", "So. Who sent it?", null, Framing.Wide)
                .Say("Juno", "Me.", null, Framing.Close)
                .Say("Ondra", "Then you're paying the postage.", null, Framing.Close)
                .When(c => c.Chose("ch2.fate", "free"), t => t.Say("Teo", "I've handed in my notice at the grey coats. By running."))
                .When(c => c.Chose("ch2.fate", "free"), t => t.Say("Ondra", "Locker forty-four is still free. The parking tickets are yours."))
                .When(c => c.Chose("ch2.fate", "watch") && c.Chose("ch5.help", "teo"), t => t.Say("Teo", "Rook let me go. For good behaviour during an exercise."))
                .When(c => c.Chose("ch2.fate", "watch") && !c.Chose("ch5.help", "teo"), t => t.Say("Ondra", "Teo rang. From the cell. Says the kettle is fine and asks if you're still angry."))
                .When(c => c.Chose("ch3.ledger", "rook"), t => t.Say("Rook", "Nine officers suspended. Sixty-one couriers summoned. I'll be asked which of those I'm proud of.", null, Framing.Close))
                .When(c => c.Chose("ch3.ledger", "torn"), t => t.Say("Rook", "Nine officers suspended. As for the missing pages, I've filed them under weather.", null, Framing.Close))
                .When(c => c.Chose("ch3.ledger", "burn"), t => t.Say("Rook", "Nine of my people are smiling this week, and I don't know which nine.", null, Framing.Close))
                .When(c => c.Chose("ch6.vane", "arrest"), t => t.Say("Rook", "Vane asks every hour what time it is. Then he laughs. I've never seen a prisoner recover like that."))
                .When(c => c.Chose("ch6.vane", "work"), t => t.Say("Ondra", "There's a man in a grey coat ringing doorbells in the harbour. He's brought cake. It's terrible."))
                .When(c => c.Chose("ch4.engine", "stop"), t => t.Say("Ondra", "The wells are cold, by the way. The whole old town is complaining. That's how you know it's alive."))
                .When(c => c.Chose("ch4.engine", "run"), t => t.Say("Ondra", "The wells are glowing at night now. The children think it's lovely. I sleep with the curtains shut."))
                .Say("Halcyon", "The token is getting warm again.", null, Framing.Close)
                .Say("Juno", "Tomorrow. Today there's noodles.", null, Framing.Close),
            new Talk("after_ondra")
                .When(c => c.Chose("ch6.vane", "work"), t => t.Say("Ondra", "Vane did the whole harbour road today. Two people shut the door on him. One kept him for dinner."))
                .When(c => c.Chose("ch6.vane", "arrest"), t => t.Say("Ondra", "I sent Vane a postcard. No date on it. As a joke. He wrote back.")),
            new Talk("after_teo")
                .When(c => c.Done("ch6"), t => t.Say("Teo", "Forty-one parcels today. One of them ticked. It was a clock. I still ran."))
                .When(c => !c.Done("ch6"), t => t.Say("Teo", "I'm not here. If anyone asks, I'm a plant.")),
            new Talk("after_teo_cell")
                .Say("Teo", "The kettle whistles in F. I've got time, I've checked."),
            new Talk("after_rook")
                .When(c => c.Friend("rook"), t => t.Say("Rook", "Varr. Coffee? It's awful, but it's official."))
                .When(c => !c.Friend("rook"), t => t.Say("Rook", "Varr. Is this a confession or a visit?"))
                .When(c => !c.Friend("rook"), t => t.Say("Juno", "A visit."))
                .When(c => !c.Friend("rook"), t => t.Say("Rook", "Then keep it short.")),
            new Talk("after_docker")
                .When(c => c.Deed("ch3.quiet"), t => t.Say("Marisol", "You were so quiet that night, Pim slept through his own rescue."))
                .When(c => !c.Deed("ch3.quiet"), t => t.Say("Marisol", "My ears are still ringing. No complaints. Better ringing than Saltgate.")),
        };
    }
}
