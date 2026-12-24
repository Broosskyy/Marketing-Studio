#if !NEXUS_SIM
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Part "edges": what is seen is what hits. Every melee weapon on every body strikes a target that stands still two and a half metres ahead, with a second one behind the back
    /// and a third out of reach. Each blow is judged by itself: did it land, how near was the visible edge, was it in time, did it hurt anybody it did not pass.
    /// </summary>
    public sealed partial class Walkthrough
    {
        const string EdgeHead = "verdict;body;weapon;blow;struck;edge to body mm;moment against the clip s;from the start of the blow m;hero to target when it lands m;behind the back hurt;left palm at most mm\n";
        /// <summary>Blows that go round or shake the ground: whoever stands behind may be hurt.</summary>
        static bool Round(string clip) => clip == "melee_spin" || clip == "fin_gavel" || clip == "fin_twin";

        IEnumerator Edges()
        {
            Vector3 at = World.On("plaza_center")+new Vector3(0, 0, 34);
            yield return Bright(at, 12);
            Game.Profile.Unequip(Slot.Pet);     // the moth shoots at everybody near and its hits would be taken for blows behind the back
            var t = new StringBuilder(EdgeHead);
            foreach (var (name, form, armour) in wearers)
            {
                if (!Picked("body", "juno,halcyon,basalt").Contains(name)) continue;
                yield return Dress(form, armour);
                foreach (var b in Picked("gun", string.Join(",", blades)))
                    if (blades.Contains(b)) yield return Blows(name, b, at, 8, t);
            }
            yield return Slow(at, t);
            yield return Handless(at, t);
            AllKnown();
            Table("edges", t);
            Game.God = false;
        }

        /// <summary>Targets that do not think, walk or fall. They only take damage, and that only after the moment in which every enemy forms and is safe.</summary>
        IEnumerator Posts(params Vector3[] at)
        {
            Away();
            posts = at.Select(p => (Foe)Dummy<Lancer>(p, 900000)).ToArray();
            yield return Wait(.6f);
            for (int i = 0; i < posts.Length; i++)
            {
                posts[i].enabled = false;
                posts[i].transform.position = new Vector3(at[i].x, posts[i].transform.position.y, at[i].z);
            }
        }
        Foe[] posts;
        /// <summary>What does not think does not die either: the old targets have to be taken away, or the next weapon finds them first.</summary>
        void Away()
        {
            Clear();
            if (posts != null) foreach (var f in posts) if (f) Destroy(f.gameObject);
            posts = null;
        }
        IEnumerator Blows(string body, string blade, Vector3 at, int count, StringBuilder t)
        {
            var h = Game.Hero;
            yield return Hand_(blade, at);
            Known(h.Rig, body == "no hands" ? "juno" : body.Split(',')[0], blade);
            yield return Posts(at+Vector3.forward*2.4f, at+Vector3.back*1.7f, at+Vector3.right*9);
            Foe front = posts[0], behind = posts[1], far = posts[2];
            int landed = 0, wrong = 0, done = 0, seen = h.Blade.Blows;
            float worst = 0, left = 0, out_ = far.Health;
            var names = new List<string>();
            var trace = new StringBuilder();
            while (done < count)
            {
                // a chain ends with a leap: let it run out. The next blow starts from the same distance as the one before
                if (done%4 == 0 && done > 0) { yield return Until(() => h.Velocity.magnitude < .3f, 2); yield return Place(at, Vector3.forward); yield return Wait(.5f); }
                Vector3 p = h.transform.position, f = Vector3.forward;
                front.transform.position = p+f*2.4f;
                behind.transform.position = p-f*1.7f;
                float a = front.Health, c = behind.Health, gap = -1, when = 0, near = 0, palm = 0;
                Aim(front.Center);
                yield return null;
                Aim(front.Center);
                Controls.Press("melee");
                yield return Until(() => h.Blade.Blows > seen, 1.5f);
                if (h.Blade.Blows == seen) { names.Add("none"); break; }
                seen = h.Blade.Blows;
                string clip = h.Blade.Clip;
                Vector3 from = h.transform.position;
                float moved = 0;
                var way = new StringBuilder();
                while (h.Blade.Swinging)
                {
                    var g = h.Rig.Grip;
                    var e = h.Blade.Gap(front);
                    way.Append($" {h.Blade.Late_*1000:0}ms {e.x*1000:0}/{e.y*1000:0} {Kit.Flat(front.Center-h.Center).magnitude*100:0}cm behind {h.Blade.Gap(behind).x*1000:0} {(behind.Health < c ? "hurt" : "")} {h.Rig.Act?.name} s{h.Blade.Struck};");
                    if (g.TwoHanded) palm = Mathf.Max(palm, g.LeftGap*1000);
                    if (gap < 0 && h.Blade.Struck > 0)
                    {
                        gap = h.Blade.Closest*1000;
                        when = h.Blade.Late_;
                        near = Kit.Flat(front.Center-h.Center).magnitude;
                        moved = Kit.Flat(h.transform.position-from).magnitude;
                    }
                    if (hitch) Time.captureDeltaTime = Mathf.Max(.0005f, Pace(h.Blade.Late_+Time.deltaTime));
                    yield return null;
                }
                if (hitch) Time.captureDeltaTime = 1/60f;
                done++;
                names.Add(clip);
                bool hit = gap >= 0 && front.Health < a, hurt = behind.Health < c, bad = hurt && !Round(clip);
                if (!hit || bad) trace.AppendLine($"{body} {blade} {clip} took {a-front.Health:0}:{way}");
                // the lightning of the twin blades jumps from body to body, that is no blow
                if (clip == "fin_twin") out_ = far.Health; else if (far.Health < out_) wrong++;
                if (hit) landed++;
                if (bad) wrong++;
                worst = Mathf.Max(worst, gap);
                left = Mathf.Max(left, palm);
                t.AppendLine(string.Join(";", !hit ? "missed" : gap > 400 ? "too far" : bad ? "hurts behind" : "ok", body, blade, clip, hit ? "yes" : "no", hit ? N(gap) : "", hit ? when.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture) : "", hit ? N(moved) : "", hit ? near.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture) : "", hurt ? "yes" : "", N(palm)));
            }
            Controls.LetGo();
            Check($"{blade} on {body}: {landed} of {done} blows ({string.Join(", ", names.Distinct())}) land with the visible edge, furthest {worst:0} mm from the body", done == count && landed == done && worst < 400);
            Check($"{blade} on {body}: nobody is struck behind the back or out of reach", wrong == 0);
            if (trace.Length > 0) Debug.Log("[edges] missed or behind\n"+trace);
            if (blade == "gavel") Check($"gavel on {body}: both hands stay on the handle through every blow, left palm at most {left:0} mm away", left <= MostLeft);
            Away();
        }

        /// <summary>A picture that takes a tenth of a second just before the blow lands: the wind-up over the shoulder is still no blow. The worst moment for it, every time.</summary>
        bool hitch;
        static float Pace(float late) => late < -.1741f ? Mathf.Min(1/60f, -.174f-late) : late < -.0741f ? -.074f-late : late < 0 ? .0005f-late : 1/60f;
        IEnumerator Slow(Vector3 at, StringBuilder t)
        {
            if (!Picked("body", "juno,halcyon,basalt").Contains("basalt")) yield break;
            yield return Dress(Form.Suit, "basalt");
            hitch = true;
            Time.captureDeltaTime = 1/60f;
            foreach (var b in new[] { "tideblade", "bulwark" }) yield return Blows("basalt, a hitch before every blow", b, at, 8, t);
            Time.captureDeltaTime = 0;
            hitch = false;
        }

        /// <summary>The same weapons at a body that says it has no hands: a mount carries them, shots go where the aim is, blows land.</summary>
        IEnumerator Handless(Vector3 at, StringBuilder t)
        {
            var h = Game.Hero;
            yield return Dress(Form.Civilian, "halcyon");
            yield return Hand_("lark", at);
            var g = h.Rig.Grip;
            var own = g.Fit;
            g.Fit = new FitDef { Hands = false };
            yield return Posts(at+Vector3.forward*14);
            var post = posts[0];
            Controls.Keep("aim", true);
            for (float s = 0; s < .9f; s += Time.deltaTime) { Aim(post.Center); yield return null; }
            float off = g.Read(h.Guns.AimPoint).Muzzle, a = post.Health;
            Controls.Keep("fire", true);
            yield return Wait(.4f);
            Controls.LetGo();
            yield return Wait(.3f);
            Check($"without hands: a mount holds the rifle, muzzle {off:0.0} degrees off the target, the shots hit", !g.Hands && off < MostMuzzle && post.Health < a);
            Away();
            yield return Blows("no hands", "tideblade", at, 4, t);
            yield return Blows("no hands", "gavel", at, 4, t);
            g.Fit = own;
        }
    }
}
#endif
