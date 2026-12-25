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
        public void Reward(string id)
        {
            if (!Game.Profile.Raise("hm_gift_"+id)) return;
            Sfx.Ui("stinger_victory"); Hud.Loot(Loc.T(id == "oathknight" ? "Three words kept: the Oath Knight" : id == "beads" ? "The string of beads knows you now" : "What the academy left behind"), Looks.Rarity(Rarity.Epic), true);
        }
        /// <summary>A broken word is a debt. Somebody with nobody inside comes for it, alone and in the open.</summary>
        public void Collect(Hero h) { }
    }
}
