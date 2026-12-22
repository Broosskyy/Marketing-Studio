namespace Nexus
{
    /// <summary>Conversations of chapters one to four.</summary>
    public static partial class CampaignTalks
    {
        static Talk[] ChaptersOneToFour() => new[]
        {
            new Talk("ch1_key")
                .Say("Juno", "Forty-two parcels. One of them tried to eat the district.", "talk")
                .Say("Halcyon", "The box is not empty.")
                .Say("Juno", "It had a monster in it. I'd call that emptied.")
                .Say("Halcyon", "Something fell out. Left boot.", null, Framing.Close)
                .Say("Juno", "A token. Like from an arcade. Except it's warm.", "cast_one", Framing.Close)
                .Say("Halcyon", "Thirty-seven degrees. It fits nothing in my catalogue, and my catalogue has a section for cursed cutlery.")
                .Say("Juno", "The lid was cut from the inside. Whoever sent this knew what was in it.")
                .Say("Halcyon", "There is a procedure for undeliverable goods.")
                .Say("Juno", "Yes. Return to sender.", null, Framing.Close),
            new Talk("ch2_brief")
                .Say("Ondra", "You broke a fountain, two trams and a monster. In that order.", "talk", Framing.Wide)
                .Say("Juno", "The monster started it.")
                .Say("Ondra", "Three hundred people walked home tonight. I've put that on the invoice too. Upper line, bold.")
                .Say("Juno", "This came out of the parcel. Ever seen one?", null, Framing.Close)
                .Say("Ondra", "No. And I don't like that it's warm.", null, Framing.Close)
                .Say("Juno", "Who sent it?")
                .Say("Ondra", "That's the pretty part. Sender: blank. Paid in cash. And it was never on my belt, Juno. Somebody put it there between two sorting runs.", "talk")
                .Say("Halcyon", "The garage scanner photographs every parcel twice. Even the ones nobody mentions.")
                .Say("Ondra", "Then go and ask the scanner. It's the only one down there who doesn't lie to me."),
            new Talk("ch2_scan")
                .Say("Halcyon", "Scan one, 06:12. The parcel weighs four kilos. Scan two, 06:14. Four kilos and three hundred grams.")
                .Say("Juno", "It gained weight on the belt.")
                .Say("Halcyon", "Something inside was waking up. The label was printed on machine nine. Machine nine left this house two years ago, in the bag of courier forty-four.")
                .Say("Juno", "Teo Marsh. Teo taught me to land on balconies.")
                .Say("Halcyon", "A white van without plates stood at the ramp at 06:10. It is standing at the harbour right now with the engine running.")
                .Say("Juno", "Then we'll take the Kestrel."),
            new Talk("ch2_locker")
                .Say("Halcyon", "Locker forty-four was never cleared out.")
                .Say("Juno", "One glove. Eleven parking tickets. A dentist's letter with three warnings on it.")
                .Say("Halcyon", "The last one is for a child. It was paid the week Teo left. In cash.")
                .Say("Juno", "So that's what it cost."),
            new Talk("ch2_spot")
                .Say("Halcyon", "White van, two hundred metres. The driver has seen your lights.")
                .Say("Juno", "Everyone sees my lights."),
            new Talk("ch2_run")
                .Say("Teo", "Varr? Oh no. No, no, no. Not you.")
                .Say("Juno", "Teo! Pull over!")
                .Say("Teo", "Can't! It's a rental!"),
            new Talk("ch2_crates")
                .Say("Halcyon", "The driver is shedding cargo. In your direction.")
                .Say("Juno", "That's not how you hand over a parcel, Teo!"),
            new Talk("ch2_drones")
                .Say("Teo", "Those drones aren't mine! They came with the job!"),
            new Talk("ch2_barrels")
                .Say("Halcyon", "Fuel drums. I would steer around them. That is not a technical opinion, only a wish."),
            new Talk("ch2_half")
                .Say("Teo", "You're scratching it! I put down a deposit!"),
            new Talk("ch2_gap")
                .Say("Halcyon", "We are losing the van."),
            new Talk("ch2_teo")
                .Say("Teo", "Okay. Okay! I'm out. Hands. Two of them. Look.", "hit", Framing.Wide)
                .Say("Juno", "You printed a label for a box with a monster in it.")
                .Say("Teo", "I print labels for boxes. They don't tell me what's in them, and I'm paid to not ask twice.", null, Framing.Close)
                .Say("Juno", "There were three hundred people on that plaza.")
                .Say("Teo", "I know. I watched it on the radio. You know what I mean.", null, Framing.Close)
                .Ask("ch2.teo", "How you talked to Teo", 0, "trust",
                    new Option("trust", "You taught me to land. Now let me help you down.", new Talk()
                        .When(c => c.Deed("ch2.locker"), t => t.Say("Juno", "I found the dentist's letter. I'd have lent you the money.", null, Framing.Close))
                        .When(c => c.Deed("ch2.locker"), t => t.Say("Teo", "You were nineteen and ate noodles out of a helmet.", null, Framing.Close))
                        .Say("Teo", "They call themselves the Cinder Syndicate. Grey coats, good manners. Everything goes through the old customs house at Saltgate.", "talk")
                        .Say("Teo", "And Juno, they're holding three dockers there. They'd asked twice.")),
                    new Option("press", "Address, Teo. I've had a very long lunch break.", new Talk()
                        .Say("Teo", "Saltgate! The customs house! The grey coats run it, the Cinder Syndicate!", "hit")
                        .Say("Juno", "What else?")
                        .Say("Teo", "Three dockers, locked up. They asked what was in the crates. You used to be nicer.", null, Framing.Close)
                        .Say("Juno", "You used to deliver mail.")))
                .Say("Rook", "Good evening. Captain Rook, city watch. I count one van, eleven broken bollards and two couriers.", null, Framing.Wide)
                .Say("Juno", "One courier. The other one resigned.")
                .Say("Rook", "I have a cell with a kettle in it. And I have a report due at six. Whose name goes in it?", null, Framing.Close)
                .Ask("ch2.fate", "What happened to Teo", 14, "watch",
                    new Option("free", "Nobody's. The van was empty when I got here.", new Talk()
                        .Say("Rook", "Empty. With the seat still warm.", null, Framing.Close)
                        .Say("Juno", "Heated seats.")
                        .Say("Rook", "I'm tired, Varr. Not blind. You owe me the truth once, and I choose the day.")
                        .Say("Teo", "There's a side door at Saltgate. Freight lift, west wall. I'll have it open when you get there.", null, Framing.Close)),
                    new Option("watch", "Teo Marsh. Go easy, Captain. Teo is going to help you.", new Talk()
                        .Say("Teo", "You're handing me over? You?", null, Framing.Close)
                        .Say("Juno", "With a kettle. It's the safest room in this city tonight.")
                        .Say("Rook", "Sensible. I can't enter Saltgate without a warrant. But I can park four loud cars at the front gate, if somebody should need the noise.", "salute")))
                .Say("Halcyon", "Saltgate customs house. Closed for eleven years. Its electricity bill disagrees."),
            new Talk("ch3_gate")
                .Say("Halcyon", "Seven guards. People this time, with pulses and opinions. I recommend quiet.")
                .When(c => c.Chose("ch2.fate", "free"), t => t.Say("Teo", "Juno? The freight door on the west wall is open. Don't thank me. Really, don't, the walls are thin."))
                .When(c => c.Chose("ch2.fate", "watch"), t => t.Say("Rook", "Four cars at the main gate, blue lights on. Two of the guards have gone to look. You have as long as my patience."))
                .Say("Juno", "Three dockers, one sender. In, out, home for noodles."),
            new Talk("ch3_help")
                .Say("Halcyon", "From behind they are remarkably unprepared. From the front they are remarkably armed."),
            new Talk("ch3_alarm")
                .Say("Halcyon", "They know. The whole yard knows.")
                .Say("Juno", "Fine. Loud, then."),
            new Talk("ch3_calm")
                .Say("Halcyon", "The alarm is off. So is everyone who switched it on."),
            new Talk("ch3_worker1")
                .Say("Marisol", "You're the parcel girl! You dropped my microwave off a roof!")
                .Say("Juno", "Did it work afterwards?")
                .Say("Marisol", "Better."),
            new Talk("ch3_worker2")
                .Say("Dov", "I only asked what was humming in the crate. Then it hummed back.")
                .Say("Juno", "Run along the wall. Don't hum."),
            new Talk("ch3_worker3")
                .Say("Pim", "Forty years on the dock. Been locked up in worse. Better coffee, though.")
                .Say("Juno", "Can you walk?")
                .Say("Pim", "I can complain and walk at the same time."),
            new Talk("ch3_office")
                .Say("Halcyon", "Freight list. Two hundred parcels in nineteen years. No invoices. No complaints. That is not a smuggling ring, that is a timetable.")
                .Say("Juno", "Somebody's delivering. For whom?")
                .Say("Halcyon", "The sender is stored in the vault, one floor down. I have just persuaded the door."),
            new Talk("ch3_vault")
                .Say("Clerk", "Please don't! I do the filing!", "hit", Framing.Wide)
                .Say("Juno", "Then file me an answer. Who sent the parcel to Concord Plaza?")
                .Say("Clerk", "The Postmaster. All of it comes from the Postmaster. The crates come up from the old cistern, under the city. There's a machine down there. It was there before the Fold.", "talk")
                .Say("Halcyon", "There is a ledger on the desk. Everyone the Syndicate ever paid. Including nine officers of the watch.", null, Framing.Close)
                .Say("Halcyon", "And sixty-one couriers, who mostly wanted to pay the rent.", null, Framing.Close)
                .Ask("ch3.ledger", "The Syndicate's ledger", 0, "torn",
                    new Option("rook", "Rook gets all of it.", new Talk()
                        .Say("Halcyon", "Complete and correct. Sixty-one doors will be knocked on tomorrow.")),
                    new Option("torn", "Rook gets the officers. The couriers' pages get lost in the mail.", new Talk()
                        .Say("Halcyon", "Things do get lost in the mail. I have seen you work.")),
                    new Option("burn", "Nobody gets it. Have you got a light?", new Talk()
                        .Say("Halcyon", "I am mostly light. It is ash. Nine officers will sleep well tonight.", null, Framing.Close)))
                .Say("Clerk", "Can I go home now?")
                .Say("Juno", "Use the front. Walk slowly. Keep your hands where they can be bored by them."),
            new Talk("ch3_out")
                .Say("Rook", "Varr. My people counted.", null, Framing.Wide)
                .When(c => c.Deed("ch3.quiet"), t => t.Say("Rook", "No shots, no alarm, and four guards tied up with parcel tape. I have officers who can't do that with a training manual.", null, Framing.Close))
                .When(c => !c.Deed("ch3.quiet"), t => t.Say("Rook", "I could hear it from the bridge. I could hear it over my own siren.", null, Framing.Close))
                .When(c => !c.Deed("ch3.quiet"), t => t.Say("Juno", "The dockers are alive."))
                .When(c => !c.Deed("ch3.quiet"), t => t.Say("Rook", "They are. That's why this is a conversation and not a form."))
                .When(c => c.Chose("ch3.ledger", "rook"), t => t.Say("Rook", "Nine of my own. Thank you. I think.", null, Framing.Close))
                .When(c => c.Chose("ch3.ledger", "torn"), t => t.Say("Rook", "There are pages missing from this book.", null, Framing.Close))
                .When(c => c.Chose("ch3.ledger", "torn"), t => t.Say("Juno", "It's an old book."))
                .When(c => c.Chose("ch3.ledger", "torn"), t => t.Say("Rook", "The tear is from today. But I asked for my nine, and I got my nine."))
                .When(c => c.Chose("ch3.ledger", "burn"), t => t.Say("Rook", "You smell of smoke, and there's an empty space on that desk the size of a ledger.", null, Framing.Close))
                .When(c => c.Chose("ch3.ledger", "burn"), t => t.Say("Rook", "I won't forget that, Varr."))
                .Say("Juno", "The parcels come from under the city. The old cistern.")
                .Say("Rook", "Then that's where my warrant ends and your bad habits begin."),
            new Talk("ch4_door")
                .Say("Ondra", "That hatch was bricked up when I was small. My mother said, there's an engine down there that keeps the wells warm.")
                .Say("Juno", "Did she say who built it?")
                .Say("Ondra", "She said eat your soup."),
            new Talk("ch4_down")
                .Say("Halcyon", "Juno. Something here is pulling at me.")
                .Say("Juno", "Halcyon?")
                .Say("Halcyon", "I have to fold the suit before it does. You will be in a jacket. I apologise for the ja—")
                .Say("Juno", "Halcyon.")
                .Say("Juno", "Right. A jacket, then."),
            new Talk("ch4_light")
                .Say("Juno", "Mirrors. Light comes in there, and that lens is waiting for it. Somebody down here really didn't like doors."),
            new Talk("ch4_lit")
                .Say("Juno", "And it still works. Better than the tram."),
            new Talk("ch4_valves")
                .Say("Juno", "Two rafts, three valves, and the way on is up there. So the water has to do the climbing."),
            new Talk("ch4_flood")
                .Say("Juno", "Half way. Both of them. They're sharing the pressure like siblings share a sofa."),
            new Talk("ch4_climb")
                .Say("Juno", "Moving floors. Of course. A cellar with ambitions."),
            new Talk("ch4_fall")
                .Say("Juno", "Wet. Cold. Again."),
            new Talk("ch4_engine")
                .Say("Juno", "Hello.", null, Framing.Wide)
                .Say("Juno", "It's got a slot. Round, thumb-sized. And the token in my pocket has just got hot.", null, Framing.Close)
                .Say("Juno", "No. I'm not putting a coin in that."),
            new Talk("ch4_swarm")
                .Say("Juno", "Halcyon, if you're napping, now would be a good time to stop!"),
            new Talk("ch4_wake")
                .Say("Juno", "Nineteen years of people telling me to stay on the ground.", "hit", Framing.Close)
                .Say("Juno", "No.", "ascend", Framing.Wide),
            new Talk("ch4_clamps")
                .Say("Juno", "Four clamps. They're squeezing it like a lemon. Let go of it!"),
            new Talk("ch4_choice")
                .Say("Halcyon", "—acket. Why are you glowing?", null, Framing.Wide)
                .Say("Juno", "I was hoping you'd know.", null, Framing.Close)
                .Say("Halcyon", "I leave you alone for twenty minutes.")
                .Say("Halcyon", "The engine is not a weapon. It is a stamp. It marks things so that the Fold knows where to bring them. Somebody has been posting parcels with it.", null, Framing.Close)
                .Say("Halcyon", "Without the clamps it runs quietly. I can shut it down. Or leave it on, and drink from it.")
                .Ask("ch4.engine", "The engine under the city", 16, "stop",
                    new Option("stop", "Turn it off. Nobody posts anything else with it.", new Talk()
                        .Say("Halcyon", "Done. Whatever is still in the post will arrive slower. The wells will be cold tomorrow.")),
                    new Option("run", "Leave it on. We'll need all the power we can get.", new Talk()
                        .Say("Halcyon", "Delicious. Whatever is still in the post will also arrive at full strength. I mention it for completeness.")))
                .Say("Ondra", "Juno, where are you? There are blocks falling on the old town. Big ones. In a very orderly fashion!"),
        };
    }
}
