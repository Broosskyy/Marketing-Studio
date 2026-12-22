using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Nexus
{
    /// <summary>The duel with the Postmaster, played by a bot that can be hurt and that reacts late and not always.</summary>
    public sealed partial class Walkthrough
    {
        IEnumerator PostmasterPart()
        {
            var h = Game.Hero;
            Vector3 at = World.On(Duel.Anchor);
            float yaw = World.Yaw(Duel.Anchor);
            Game.God = false;
            int won = 0, rounds = 3;
            var done = new List<string>();
            var seen = new HashSet<string>();
            var pictures = new HashSet<string>();
            for (int i = 0; i < rounds; i++)
            {
                Gone();
                h.Health = h.MaxHealth;
                h.Shield = h.MaxShield;
                yield return Place(at+Quaternion.Euler(0, yaw, 0)*Vector3.forward*-10, Quaternion.Euler(0, yaw, 0)*Vector3.forward);
                bool over = false;
                Duel.Begin(at, yaw, () => over = true);
                float began = Time.time, low = 1;
                int opened = 0, tries = 1, parries = 0, clashes = 0;
                string was = "";
                float had = h.Health+h.Shield;
                var hurt = new Dictionary<string, float>();
                var bot = new Duelist();
                var dealt = new Dictionary<string, float>();
                float air = 0, gap = 0, all = 0, ratio = 1, quiet = 0;
                while (!over && Time.time-began < 240)
                {
                    var b = Postmaster.Now;
                    if (h.Dead || Duel.Tries > tries)
                    {
                        Controls.LetGo();
                        tries = Mathf.Max(tries, Duel.Tries);
                        if (h.Dead) break;
                    }
                    if (b)
                    {
                        if (b.Doing != was)
                        {
                            was = b.Doing;
                            seen.Add(was);
                            if (b.Exposed) opened++;
                        }
                        if (i == 0 && b.DoingFor > .55f && pictures.Add(was)) yield return Shot("post_"+was.ToLower());
                        bot.Play(h, b);
                        all += Time.deltaTime;
                        if (h.Flying) air += Time.deltaTime;
                        gap += Kit.Flat(b.Center-h.Center).magnitude*Time.deltaTime;
                        if (b.Ratio < ratio) dealt[was] = (dealt.TryGetValue(was, out float y) ? y : 0)+ratio-b.Ratio;
                        quiet = b.Ratio < ratio ? 0 : quiet+Time.deltaTime;
                        ratio = b.Ratio;
                        if (quiet > 12)
                        {
                            quiet = -20;
                            Debug.Log($"DUEL {i+1} quiet: boss {b.Doing} at {b.transform.position}, camera {Cam.Position}, form {h.Form}, health {h.Health:0}, energy {h.Energy:0}, move {Controls.Move}, hero {h.Motion}");
                            yield return Shot("post_quiet");
                        }
                        if (b && b.LastBeam && b.LastBeam.Clashing) clashes++;
                    }
                    float now = h.Health+h.Shield;
                    if (now < had-1) hurt[was] = (hurt.TryGetValue(was, out float x) ? x : 0)+had-now;
                    had = now;
                    if (!h.Dead) low = Mathf.Min(low, (h.Health+h.Shield)/(h.MaxHealth+h.MaxShield));
                    yield return null;
                }
                parries = bot.Parries;
                Controls.LetGo();
                if (over) won++;
                float left = Postmaster.Now ? Postmaster.Now.Ratio : 0;
                done.Add($"{(over ? "won" : "lost")} in {Time.time-began:0} s, lowest {low*100:0} %, {opened} openings, {parries} parries, {hurt.Values.Sum():0} damage taken ({string.Join(" ", hurt.Select(q => $"{q.Key} {q.Value:0}"))})"+(clashes > 0 ? ", beam met" : "")+(bot.Falls > 0 ? $", fell off the roof {bot.Falls}x and flew back {bot.Returns}x" : "")+$", flying {air/Mathf.Max(all, .1f)*100:0} % of the time, {gap/Mathf.Max(all, .1f):0.0} m away, dealt in % ({string.Join(" ", dealt.Select(q => $"{q.Key} {q.Value*100:0}"))})"+(over ? "" : $", boss at {left*100:0} %"));
                Duel.Cancel();
                yield return Until(() => !h.Dead, 12);
                yield return Wait(1);
            }
            Game.God = true;
            foreach (var d in done) Debug.Log("DUEL "+d);
            Check($"the vulnerable bot wins {won} of {rounds} duels: {string.Join("; ", done)}", won*2 > rounds);
            Check($"attacks seen: {string.Join(" ", seen)}", seen.Count >= 9);
            Check("the duel can be repeated", !Duel.Running && !Postmaster.Now);
        }

        /// <summary>A player of middling skill: 0.2 s late, reads two attacks out of three.</summary>
        sealed class Duelist
        {
            public int Parries, Falls, Returns;
            bool below;
            float skill, act;
            int k;
            string doing;
            bool reads;
            static readonly string[] Keys = { "skill1", "skill2", "melee", "skill4", "grenade", "skill3" };

            public void Play(Hero h, Postmaster b)
            {
                if (h.Dead) return;
                if (Back(h, b.Home)) return;
                float dt = Time.deltaTime;
                act -= dt;
                if (b.Doing != doing)
                {
                    doing = b.Doing;
                    reads = Kit.Chance(.66f);
                    act = 0;
                }
                Vector3 d = b.Center-h.Center;
                float far = Kit.Flat(d).magnitude, t = b.DoingFor;
                Vector3 aim = b.Center-Cam.Position;
                Cam.Face(aim);
                Controls.Keep("fire", !b.Exposed || far > 3);
                bool close = b.Exposed;
                Controls.AutoMove = close ? new Vector2(0, far > 1.8f ? 1 : 0) : new Vector2(Mathf.Sin(Time.time*1.1f) > 0 ? 1 : -1, far > 13 ? .7f : far < 7 ? -.7f : 0);
                Controls.Keep("boost", close && far > 4);
                Defend(h, b, far, t);
                if ((skill -= dt) > 0) return;
                skill = close ? .45f : 1.6f;
                if (h.Ult >= 1 && close) Controls.Press("ultimate");
                else if (h.Health < h.MaxHealth*.45f) Controls.Press("heal");
                else if (close && far < 3.5f && k%2 == 0) Controls.Press("melee");
                else Controls.Press(Keys[k%Keys.Length]);
                k++;
            }
            /// <summary>Whoever drops off the roof flies up again: first straight up and away from the wall, then in over the edge.</summary>
            bool Back(Hero h, Vector3 home)
            {
                float y = h.transform.position.y-home.y;
                if (!below && y > -4) return false;
                if (!below)
                {
                    below = true;
                    Falls++;
                    Controls.LetGo();
                }
                if (!h.Flying) h.TakeOff();
                Vector3 d = Kit.Flat(home-h.transform.position);
                Cam.Face(d);
                bool over = y > 3;
                Controls.Keep("jump", !over);
                Controls.AutoMove = new Vector2(0, over ? 1 : -.4f);
                if (!over || d.magnitude > 9) return true;
                below = false;
                Returns++;
                Controls.LetGo();
                Controls.Press("fly");
                return true;
            }
            void Defend(Hero h, Postmaster b, float far, float t)
            {
                Controls.Keep("block", false);
                if (act > 0) return;
                var ring = ShockRing.Last;
                if (ring && reads && h.Grounded)
                {
                    float gap = Kit.Flat(h.transform.position-ring.transform.position).magnitude-ring.Reach;
                    if (gap > 0 && gap < 2.4f)
                    {
                        Controls.Press("jump");
                        act = .5f;
                        return;
                    }
                }
                if (reads && (b.Doing == "Sweep" && far < 4 && t > .34f && t < .6f || b.Doing == "Lunge" && far < 5.5f && t > .9f && t < 1.3f))
                {
                    if (!blocking) Parries++;
                    blocking = true;
                    Controls.Keep("block", true);
                    return;
                }
                blocking = false;
                bool leave = Posting.Marks(h.transform.position) || b.Doing == "Stamp" && t > .5f && t < .8f && far < 6 || b.Doing == "Dive" && t > .5f && t < .8f || b.Doing == "Lunge" && !reads && t > .9f && t < 1.1f;
                if (!leave || !Kit.Chance(.5f))
                {
                    if (leave) act = .3f;
                    return;
                }
                Controls.Press("dash");
                act = .7f;
            }
            bool blocking;
        }
    }
}
