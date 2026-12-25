namespace Nexus
{
    /// <summary>The main thread: a king who meant well, a bridge that took him at his word.</summary>
    public static partial class HarrenTalks
    {
        static Talk[] Toll() => new[]
        {
            new Talk("toll_letter")
                .Say("Juno", "One letter left in the box. Sealed. 'To Edda Korn, Eichfurt. Do not bend.'")
                .Say("Halcyon", "It has been waiting for eleven years, two months and nine days. That is our worst delivery time. By far.")
                .Say("Juno", "Then we'd better hurry."),
            new Talk("toll_edda")
                .Say("Juno", "Edda Korn? I have something for you. It's a little late.")
                .Say("Edda", "For me? Nobody writes to the post woman. That is the whole tragedy of the...", "talk", Framing.Close)
                .Say("Edda", "This is the old king's hand.", null, Framing.Close)
                .Say("Juno", "What does it say?")
                .Say("Edda", "'My bridge is counting. I gave it my word, and I was a fool. If anybody ever comes through the gate again, send them to the castle before the river does.'")
                .Say("Halcyon", "What kind of word does one give to a bridge?")
                .Say("Edda", "Here? Any kind. It is the keeping that is hard. Go up to Captain Stahl. He looks stricter than he is. He looks very strict.")
                .Ask("hm_edda", null, 0, "wait",
                    new Option("wait", "I'll come back and tell you how it ends.", new Talk().Say("Edda", "Careful, child. Did you hear what you just did? You said you will come back.").Say("Juno", "I know. I meant it.")),
                    new Option("careful", "I'll try. I won't promise.", new Talk().Say("Edda", "Clever. You learn faster than the king did."))),
            new Talk("toll_ruprecht")
                .Say("Ruprecht", "A letter from the king? He has been dead for thirty years. He was always slow with his post.")
                .Say("Juno", "He says the bridge is counting.")
                .Say("Ruprecht", "It is. Since autumn the empty suits walk out of my own armoury and collect. A door. A left boot. A wedding. Whatever somebody promised and did not give.", "talk")
                .Say("Juno", "They collected a wedding?")
                .Say("Ruprecht", "The groom was relieved. That is not the point! I will show you the king's stone. But first I must know that you can hold a word. Give one at an oath stone. There is one behind me in the court. It is older than the castle, and stricter.")
                .Say("Halcyon", "And if we break it?")
                .Say("Ruprecht", "Then somebody comes to collect. You will hear him. He clanks."),
            new Talk("toll_sworn")
                .Say("Halcyon", "Something has changed. You weigh the same, but the ground believes you more.")
                .Say("Juno", "Is that good?")
                .Say("Halcyon", "Look at your hands. They are glowing. And look at the mill: there is iron at the door."),
            new Talk("toll_wendel")
                .Say("Wendel", "In my pond! All four of them, in my pond!", "cheer")
                .Say("Juno", "What did they want?")
                .Say("Wendel", "My daughter. No, no, not like that. She went to your city, before the gate went dark. She said: back by harvest. That was eleven harvests ago.")
                .Say("Wendel", "She is well, I am sure she is well. But they stood at my door and said she is overdue. Every night: overdue.")
                .Say("Juno", "The gate was closed. She couldn't come back.")
                .Say("Wendel", "Tell that to a suit of armour. Go to the captain. You kept your word in my yard, I saw it shine. He will open the court for you."),
            new Talk("toll_stone")
                .Say("Ruprecht", "Here it stands. He had it cut the day the bridge was finished. He was so proud.")
                .Say("Juno", "'Bridge, carry us well, and I promise you: nobody who goes over you shall stay away for ever.'", "inspect")
                .Say("Halcyon", "He promised something for other people. For all of them. That cannot be kept by anyone.")
                .Say("Ruprecht", "When your gate went dark, a hundred and twelve people were on the other side. The bridge waited. Then it began to count. And when it had finished counting...")
                .Say("Juno", "It isn't angry. It thinks they're lost.")
                .Say("Ruprecht", "It will stand up tonight and go to look for them. It weighs nine hundred tons and there is a town in the way.")
                .Say("Juno", "Then I'll go and talk to it.")
                .Say("Halcyon", "By talk she means everything we have."),
            new Talk("toll_up")
                .Say("Halcyon", "The bridge is breathing. Juno, bridges should not do that.")
                .Say("Juno", "Hey! Big one! I'm here about the people you're missing!"),
            new Talk("toll_down")
                .Say("Halcyon", "It has stopped. The bell in its chest is still ringing, very softly. It is listening to you.")
                .Say("Juno", "They aren't lost. The door was shut, that's all. It's open again. You carried them well.")
                .Ask("hm_word", "What did you tell the bridge?", 0, "letters",
                    new Option("free", "The king's word is given back. You owe nobody and nobody owes you.", new Talk()
                        .Say("Halcyon", "A hundred and twelve small lights just went up from the river. I think that was the counting.")),
                    new Option("mine", "I'll carry his word now. I come back. Every time.", new Talk()
                        .Say("Halcyon", "Juno. That one is for ever.").Say("Juno", "I'm a courier. Coming back is half the job.")),
                    new Option("letters", "Let them write. A letter that arrives is a kind of coming home.", new Talk()
                        .Say("Halcyon", "I can carry a hundred and twelve letters. I counted my drawers."))),
            new Talk("toll_end")
                .Say("Edda", "You are back! You said it and you are back.", "cheer")
                .When(c => c.Chose("hm_edda", "careful"), t => t.Say("Juno", "I only said I'd try.").Say("Edda", "Yes. And here you are. Trying is the honest half of it."))
                .When(c => c.Chose("hm_word", "free"), t => t.Say("Edda", "The whole town felt it. Like taking off a wet coat. My neighbour told his wife he does not like her soup. After thirty years! They laughed until midnight."))
                .When(c => c.Chose("hm_word", "mine"), t => t.Say("Edda", "They say you took the king's word on yourself. Child. That is a large thing for such narrow shoulders. We will put a light in the window, every night."))
                .When(c => c.Chose("hm_word", "letters"), t => t.Say("Edda", "Forty people were at my table this morning. With paper! I have run out of ink, and I have never been so happy about running out of something."))
                .Say("Edda", "We are sending a cart through your gate. Honey, bread, and Gerlind, who can sell stones to a mountain. Is there room on that big square of yours?")
                .Say("Juno", "I'll make room."),
        };
    }
}
