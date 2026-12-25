using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>The three oath stones, what they ask, and who comes when a word breaks.</summary>
    public sealed partial class Harren
    {
        static readonly List<Actor> nobody = new List<Actor>();
        void Stones()
        {
            for (int i = 0; i < stones.Length; i++)
            {
                int n = i+1; Vector3 p = On(stones[i]); Runes(stones[i], p);
                Use.Add(p+Vector3.up*1.2f, 3.2f, () => Loc.T(Law.Book.Now == null ? "Give your word" : "Change your word"), () => Give("stone_"+n), () => Inside && Step >= HarrenThread.Index("oath") && !Conversation.Active);
                Mark.Add("hm_"+stones[i], "Oath stone", "star", p, new Color(1, .86f, .55f), () => Inside && Step >= HarrenThread.Index("oath"));
            }
        }
        /// <summary>A ring of slow light in the grass around the stone, so that one finds it at dusk.</summary>
        void Runes(string anchor, Vector3 p)
        {
            var ring = Fx.Surface(root, Fx.Quad, 4, Fx.Amber*.6f, Fx.Coral*.3f, new Vector4(1, .05f, 0, 0), .5f); ring.transform.SetPositionAndRotation(p+Vector3.up*.08f, Quaternion.Euler(90, 0, 0)); ring.transform.localScale = Vector3.one*5.2f;
        }
        void Give(string id)
        {
            Conversation.Play(HarrenTalks.Get(id), nobody, () =>
            {
                Director.C.Do("hm_"+id); string word = Director.C.Choice("hm_"+id);
                if (OathBook.Get(word) == null) return;
                Law.Swear(word);
            });
        }
        /// <summary>A being or a title that somebody earned here.</summary>
        /// <summary>What was earned before the form existed is handed over on the next visit.</summary>
        static void Owed() { foreach (var id in gifts) if (Game.Profile.Flag("hm_gift_"+id) && !Beings.Has(id)) Beings.Unlock(id); }
        static readonly string[] gifts = { "oathknight", "beads", "orbit" };
        public void Reward(string id)
        {
            if (!Game.Profile.Raise("hm_gift_"+id)) return;
            if (Beings.Unlock(id)) return;
            Sfx.Ui("stinger_victory"); string what = "What the academy left behind"; if (id == "oathknight") what = "Three words kept: the Oath Knight"; if (id == "beads") what = "The string of beads knows you now"; Hud.Loot(Loc.T(what), Looks.Rarity(Rarity.Epic), true);
        }
    }
}
