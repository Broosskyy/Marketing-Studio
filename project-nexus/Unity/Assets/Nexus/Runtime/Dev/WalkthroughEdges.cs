#if !NEXUS_SIM
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Part "edges": what is seen is what hits. Every melee weapon on every body strikes a target that stands still, one that stands in the back and one out of reach,
    /// and for every blow the way of the visible edge is noted. Damage must come from the edge and nowhere else.
    /// </summary>
    public sealed partial class Walkthrough
    {
        IEnumerator Edges()
        {
            Vector3 at = World.On("plaza_center")+new Vector3(0, 0, 34);
            yield return Bright(at, 12);
            var h = Game.Hero;
            var t = new StringBuilder("verdict;body;weapon;blow;moment s;struck;edge to body mm;turn of the hero to the target deg;both hands;left palm mm\n");
            foreach (var (name, form, armour) in wearers)
            {
                if (!Picked("body", "juno,halcyon,basalt").Contains(name)) continue;
                yield return Dress(form, armour);
                foreach (var b in Picked("gun", string.Join(",", blades)))
                {
                    if (!blades.Contains(b)) continue;
                    yield return Hand_(b, at);
                    Clear();
                    // In front, behind the back, and beside the path at a distance no blade reaches.
                    var front = Dummy<Lancer>(at+Vector3.forward*2.4f, 90000);
                    var behind = Dummy<Lancer>(at+Vector3.back*4.2f, 90000);
                    var far = Dummy<Lancer>(at+Vector3.right*9, 90000);
                    yield return Wait(.6f);
                    float a = behind.Health, c = far.Health;
                    int blows = 0, struck = 0;
                    float worst = 0, left = 0;
                    var seen = new List<string>();
                    string clip = null;
                    int hits = 0;
                    for (float time = 0; time < 9 && blows < 8; time += Time.deltaTime)
                    {
                        if (front) Aim(front.Center);
                        if (!h.Blade.Swinging) Controls.Press("melee");
                        yield return null;
                        var g = h.Rig.Grip;
                        if (h.Blade.Swinging && h.Blade.Clip != clip)
                        {
                            clip = h.Blade.Clip;
                            blows++;
                            hits = 0;
                            seen.Add(clip);
                        }
                        if (h.Blade.Struck <= hits || !front) continue;
                        hits = h.Blade.Struck;
                        struck++;
                        float gap = h.Blade.Closest*1000;
                        worst = Mathf.Max(worst, gap);
                        if (g.TwoHanded) left = Mathf.Max(left, g.LeftGap*1000);
                        Vector3 d = front.Center-h.Center;
                        t.AppendLine(string.Join(";", gap < 400 ? "ok" : "too far", name, b, clip, N(h.Blade.Late_), hits, N(gap), N(Vector3.Angle(Kit.Flat(d), h.transform.forward)), g.TwoHanded ? "yes" : "", N(g.LeftGap*1000)));
                    }
                    Controls.LetGo();
                    Check($"{b} on {name}: {struck} of {blows} blows ({string.Join(", ", seen.Distinct())}) land with the visible edge, furthest {worst:0} mm from the body", blows >= 6 && struck >= blows-1 && worst < 400);
                    Check($"{b} on {name}: nobody is struck behind the back or out of reach", behind.Health >= a && far.Health >= c);
                    if (b == "gavel") Check($"gavel on {name}: both hands stay on the handle, left palm at most {left:0} mm away", left <= MostLeft);
                }
                Clear();
            }
            Table("edges", t);
            Game.God = false;
        }
    }
}
#endif
