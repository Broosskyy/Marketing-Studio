using System.Collections;
using System.Linq;
using UnityEngine;

namespace Nexus
{
    /// <summary>The quick ways into the story: right to the rift, once with hints and once without. The slow way is the part "opening".</summary>
    public sealed partial class Walkthrough
    {
        IEnumerator Beginnings()
        {
            int was = Access.Hints;
            string Step() => Story.I.Quest?.Now?.Id ?? "none";
            foreach (bool hints in new[] { true, false })
            {
                string way = hints ? "with hints" : "without hints";
                // a player starts from the title, where nothing of an older story is left
                Story.I.Skip();
                Gone();
                yield return new WaitForSecondsRealtime(4);
                Access.Hints = hints ? 1 : 2;
                Story.Late = true;
                Game.NewGame();
                yield return Until(() => Game.Hero.Armored && !Game.Hero.Busy, 5);
                var h = Game.Hero;
                var steps = StoryQuests.Opening().Steps;
                int due = new Profile().Credits+steps.TakeWhile(s => s.Id != "rift").Sum(s => s.Credits)+100*(Game.Profile.Level-1);
                Check($"{way}: the story begins at the rift (step {Step()}), suit on, no cutscene, controls free", Step() == "rift" && h.Armored && !Cam.Directing && !Controls.Locked);
                Check($"{way}: the skipped steps are paid ({Game.Profile.Credits} credits, due {due})", Game.Profile.Credits == due);
                bool life = Story.Shown(Story.Part.Life), money = Story.Shown(Story.Part.Money);
                Check($"{way}: the display starts {(hints ? "small" : "complete")} (life {life}, credits {money}, powers {Story.Powers})", hints ? !life && !money && Story.Powers == 0 : life && money && Story.Powers == 5);
                yield return new WaitForSecondsRealtime(1);
                yield return Shot("begin_"+(hints ? "hints" : "plain"));
                Vector3 plaza = World.On("plaza_center");
                h.TakeOff();
                yield return Fly(plaza+new Vector3(-60, 50, -110), 20, 16);
                yield return Fly(plaza+Vector3.up*30, 14, 16);
                yield return Until(() => Step() == "swarm", 20);
                Check($"{way}: the rift opens and the first creatures come (step {Step()})", Step() == "swarm");
                Game.God = true;
                int most = 0;
                IEnumerator Watch() { while (Step() == "swarm") { most = Mathf.Max(most, Foe.All.Count(f => f && f.Alive)); yield return null; } }
                StartCoroutine(Watch());
                yield return Until(() => Foe.All.Any(f => f && f.Alive), 6);
                yield return Shot("swarm_"+(hints ? "hints" : "plain"));
                yield return Fight(() => Step() != "swarm", 120);
                Controls.LetGo();
                Check($"{way}: small groups, never more than five creatures at once ({most}), and the step ends (now {Step()})", most > 0 && most <= 5 && Step() == "slam");
                Game.God = false;
            }
            Access.Hints = was;
            Story.I.Skip();
            Gone();
        }
    }
}
