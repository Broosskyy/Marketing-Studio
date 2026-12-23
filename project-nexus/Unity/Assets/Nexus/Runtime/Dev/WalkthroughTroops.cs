using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Nexus
{
    /// <summary>Checks of the Cinder Syndicate troops, the other new families and elites.</summary>
    public sealed partial class Walkthrough
    {
        IEnumerator Troops()
        {
            var h = Game.Hero;
            Vector3 at = World.On("plaza_center")+new Vector3(0, 0, 34);
            Game.God = true;
            yield return Stealth(at);
            yield return Hearing(at);
            yield return Roles(at);
            yield return Shieldless(at);
            yield return Nerve(at);
            yield return Firefight(at);
            yield return Beasts(at);
            yield return Elites(at);
            yield return CampFight();
            Game.God = false;
            h.Change(Form.Suit, true);
        }
        static void Gone()
        {
            foreach (var f in Foe.All.ToArray())
                if (f) Destroy(f.gameObject);
            foreach (var b in Bolt.Live.ToArray()) b.Life = 0;
            Squad.All.Clear();
        }

        IEnumerator Stealth(Vector3 at)
        {
            var h = Game.Hero;
            h.Change(Form.Civilian, true);
            Gone();
            yield return Place(at+Vector3.back*40, Vector3.back);
            Vector3 a = at+Vector3.left*3, b = at+new Vector3(-3, 0, 26);      // long enough that nobody turns round during the takedown
            var s = Squad.Spawn(a, 0, new[] { a, b }, Role.Trooper, Role.Trooper, Role.Engineer);
            bool raised = false;
            string why = "";
            s.Alerted += x =>
            {
                raised = true;
                var m = s.Members.OrderByDescending(o => o.Suspicion).First();
                why = $", raised by {m.name}, eyes {m.Eyes}, mood {m.Mood}, {Vector3.Distance(m.transform.position, h.transform.position):0.0} m, angle {Vector3.Angle(m.transform.forward, h.Center-m.Center):0}, low {h.Low}, {(m.transform.position-a).magnitude:0.0} m along, takedowns {h.Blade.Takedowns}, bodies {Fallen.All.Count(o => o.Found)}";
            };
            yield return Wait(3);
            var last = s.Members[2];
            Check($"the squad walks its route ({(last.transform.position-a).magnitude:0.0} m, {last.Mood})", s.Members.All(m => m.Mood == GuardMood.Patrol) && s.Members[0].transform.position.z > a.z+1.5f);
            yield return Shot("patrol");
            // Sneak up on the last one.
            int before = h.Blade.Takedowns;
            for (float t = 0; t < 12 && h.Blade.Takedowns == before; t += Time.deltaTime)
            {
                last = s.Members.Where(m => m).OrderBy(m => Vector3.Dot(m.transform.position, s.Leader.transform.forward)).First();
                Vector3 back = last.transform.position-last.transform.forward*2.1f;
                Vector3 d = Kit.Flat(back-h.transform.position);
                if (d.magnitude > 8)
                {
                    h.Teleport(last.transform.position-last.transform.forward*4+Vector3.up*.1f, last.transform.eulerAngles.y);
                    d = Kit.Flat(back-h.transform.position);
                }
                Controls.Keep("down", true);
                Aim(last.Center);
                Cam.Yaw = Angle(last.transform.position-h.transform.position);
                Controls.AutoMove = Vector2.up;
                if ((last.transform.position-h.transform.position).magnitude < 2.2f) Controls.Press("melee");
                if (h.Blade.Clip == "takedown" && h.Blade.Swinging)
                {
                    Controls.LetGo();
                    yield return Wait(.35f);
                    yield return Shot("takedown");
                    yield return Wait(.8f);
                }
                yield return null;
            }
            Controls.LetGo();
            Check($"takedown from behind while crouched, the others noticed nothing ({s.Members.Count} left{why})", h.Blade.Takedowns > before && s.Members.Count == 2 && !raised);
            // Walk into view, once the last scene is forgotten.
            yield return Place(at+Vector3.back*60, Vector3.back);
            yield return Until(() => s.Members.All(m => m.Suspicion < .02f && m.Mood == GuardMood.Patrol), 20);
            var lead = s.Leader;
            float shown = Time.time;   // he can already see while Place waits
            yield return Place(lead.transform.position+lead.transform.forward*13, -lead.transform.forward);
            bool doubt = false;
            float time = Time.time-shown;
            while (time < 6 && lead && lead.Mood != GuardMood.Fight)
            {
                time += Time.deltaTime;
                if (lead.Mood < GuardMood.Suspicious && Vector3.Dot(lead.transform.forward, h.transform.position-lead.transform.position) < 8) h.Teleport(lead.transform.position+lead.transform.forward*13+Vector3.up*.1f, lead.transform.eulerAngles.y+180);
                doubt |= lead.Mood == GuardMood.Suspicious || lead.Mood == GuardMood.Search;
                yield return null;
            }
            Check($"standing in view at 13 m: recognised after {time:0.0} s, suspicion first {doubt}, alarm raised {raised}", lead && lead.Mood == GuardMood.Fight && raised && time > .3f);
            yield return Wait(1.6f);
            Check("the whole squad joins", s.Members.All(m => m.Mood == GuardMood.Fight));
            // Get away.
            yield return Place(at+Vector3.back*140, Vector3.back);
            yield return Until(() => s.Members.All(m => m.Mood != GuardMood.Fight), 16);
            Check($"after losing sight they search ({string.Join(", ", s.Members.Select(m => m.Mood))})", s.Members.Count == 2 && s.Members.All(m => m.Mood == GuardMood.Search || m.Mood == GuardMood.Patrol));
            yield return Until(() => s.Members.All(m => m.Mood == GuardMood.Patrol), 24);
            Check("and return to the route", s.Members.All(m => m.Mood == GuardMood.Patrol) && !s.Alert);
            Gone();
        }

        IEnumerator Hearing(Vector3 at)
        {
            var h = Game.Hero;
            Gone();
            yield return Place(at+Vector3.back*10, Vector3.back);
            var s = Squad.Spawn(at+Vector3.forward*2, 0, null, Role.Trooper);
            var m = s.Members[0];
            yield return Wait(.5f);
            Controls.AutoMove = Vector2.up*.3f;
            yield return Wait(1.5f);
            Controls.LetGo();
            bool quiet = m.Mood == GuardMood.Idle;
            yield return Place(at+Vector3.back*9, Vector3.back);
            Controls.Keep("boost", true);
            Controls.AutoMove = Vector2.right;
            yield return Wait(1);
            Controls.LetGo();
            Check($"slow steps stay unheard, running is heard ({m.Mood})", quiet && m.Mood >= GuardMood.Suspicious);
            Gone();
        }

        /// <summary>Every role alone against a hero who only stands there: does it do what makes it special?</summary>
        IEnumerator Roles(Vector3 at)
        {
            var h = Game.Hero;
            h.Change(Form.Suit, true);
            foreach (Role r in System.Enum.GetValues(typeof(Role)))
            {
                Gone();
                yield return Place(at, Vector3.forward);
                var s = Squad.Spawn(at+Vector3.forward*(r == Role.Breacher ? 13 : 20), 180, null, r);
                s.Members[0].Awake = true;
                var seen = new HashSet<string>();
                int shots = 0, bolts = 0;
                bool sentry = false;
                bool shot = false;
                for (float t = 0; t < 14; t += Time.deltaTime)
                {
                    var m = s.Members.FirstOrDefault();
                    if (!m) break;
                    seen.Add(m.Clip);
                    int now = Bolt.Live.Count(b => !b.Hero);
                    if (now > bolts) shots += now-bolts;
                    bolts = now;
                    sentry |= Foe.All.Any(f => f is CinderTurret);
                    if (!shot && t > 2 && m.TakesAim)
                    {
                        shot = true;
                        yield return Shot("role_"+r);
                    }
                    Aim(m.Center);
                    yield return null;
                }
                bool ok = shots > 0 && (r != Role.Engineer || sentry) && (r != Role.Breacher || seen.Contains("shield_hold") || seen.Contains("shield_bash")) && (r != Role.Marksman || seen.Contains("aim_kneel"));
                Check($"{r}: {shots} shots, clips {string.Join(" ", seen.OrderBy(x => x))}", ok);
            }
            Gone();
        }

        /// <summary>A breacher whose shield is broken still rams at close range. The shield is gone from the world by then.</summary>
        IEnumerator Shieldless(Vector3 at)
        {
            var h = Game.Hero;
            Gone();
            yield return Place(at, Vector3.forward);
            var s = Squad.Spawn(at+Vector3.forward*6, 180, null, Role.Breacher);
            var m = s.Members[0];
            m.Awake = true;
            m.Health = m.Max = 9000;
            yield return Until(() => m.Mood == GuardMood.Fight && m.Clip == "shield_hold", 6);
            for (int i = 0; i < 6 && m.Clip == "shield_hold"; i++)
            {
                m.Take(new Hit { Damage = 40, Heavy = true, GuardBreak = true, FromHero = true, Kind = Element.Impact, Dir = -m.transform.forward, Point = m.Center+m.transform.forward*.6f });
                yield return Wait(.3f);
            }
            bool broken = m.Clip != "shield_hold";
            yield return Wait(8);                       // the pieces are removed after seven seconds
            bool rammed = false;
            for (float t = 0; t < 14 && !rammed; t += Time.deltaTime)
            {
                if (Vector3.Distance(h.transform.position, m.transform.position) > 2.4f) h.Teleport(m.transform.position+m.transform.forward*2, m.transform.eulerAngles.y+180);
                h.Health = h.MaxHealth;
                h.Shield = h.MaxShield;
                rammed = m.Clip == "shield_bash";
                yield return null;
            }
            yield return Wait(1);
            Check($"a breacher without a shield still rams (shield broken {broken}, now {m.Mood})", broken && rammed);
            Gone();
        }

        /// <summary>Hound and wraith against a vulnerable hero who stands still, then their special weaknesses.</summary>
        IEnumerator Beasts(Vector3 at)
        {
            var h = Game.Hero;
            Gone();
            yield return Place(at, Vector3.forward);
            Game.God = false;
            var hound = Foe.Spawn<BrassHound>(at+Vector3.forward*14, 180);
            hound.Awake = true;
            hound.Health = hound.Max = 6000;
            bool vented = false, shot = false;
            float hurt = 0;
            for (float t = 0; t < 40 && !vented; t += Time.deltaTime)
            {
                hurt += h.MaxShield+h.MaxHealth-h.Shield-h.Health;
                h.Health = h.MaxHealth;
                h.Shield = h.MaxShield;
                vented = hound.Venting;
                if (hound.Airborne && !shot)
                {
                    shot = true;
                    yield return Shot("hound_leap");
                }
                Aim(hound.Center);
                yield return null;
            }
            yield return Wait(.4f);
            yield return Shot("hound_vent");
            float hp = hound.Health;
            hound.Take(new Hit { Damage = 100, FromHero = true, Dir = Vector3.forward, Point = hound.Center });
            float open = hp-hound.Health;
            Check($"the hound attacks ({hurt:0} damage), overheats ({vented}, heat {hound.Heat:0.00}) and lies open ({open:0} from 100)", hurt > 20 && vented && open > 140);
            yield return Until(() => !hound.Venting, 5);
            yield return Until(() => hound.Heat > .2f, 20);
            hound.Chill(.5f);
            yield return null;
            yield return null;
            Check("frost quenches the furnace", hound.Heat == 0 && hound.Stunned);
            Gone();

            yield return Place(at, Vector3.forward);
            var w = Foe.Spawn<FoldWraith>(at+Vector3.forward*14, 180);
            w.Awake = true;
            w.Health = w.Max = 6000;
            yield return Wait(.8f);
            hp = w.Health;
            w.Take(new Hit { Damage = 100, FromHero = true, Kind = Element.Kinetic, Dir = Vector3.forward, Point = w.Center });
            float loose = hp-w.Health;
            hp = w.Health;
            w.Take(new Hit { Damage = 100, FromHero = true, Kind = Element.Shock, Dir = Vector3.forward, Point = w.Center });
            float pinned = hp-w.Health;
            hurt = 0;
            shot = false;
            var kinds = new HashSet<string>();
            for (float t = 0; t < 26; t += Time.deltaTime)
            {
                float d = h.MaxShield+h.MaxHealth-h.Shield-h.Health;
                if (d > 1) kinds.Add((w.Center-h.Center).magnitude < 4 ? "blades" : "squares");
                hurt += d;
                h.Health = h.MaxHealth;
                h.Shield = h.MaxShield;
                Aim(w.Center);
                if (!shot && t > 3)
                {
                    shot = true;
                    yield return Shot("wraith");
                }
                yield return null;
            }
            Check($"the wraith: bullet {loose:0} of 100, lightning {pinned:0}, hits with {string.Join(" and ", kinds)} for {hurt:0}", loose < 20 && pinned > 80 && kinds.Count == 2);
            Gone();
            Game.God = true;
        }

        IEnumerator Elites(Vector3 at)
        {
            var h = Game.Hero;
            var said = new List<string>();
            foreach (Elite k in System.Enum.GetValues(typeof(Elite)))
            {
                if (k == Elite.None) continue;
                Gone();
                yield return Place(at, Vector3.forward);
                Foe f = k == Elite.Volatile ? (Foe)Foe.Spawn<Skitter>(at+Vector3.forward*6, 180) : Foe.Spawn<Lancer>(at+Vector3.forward*6, 180);
                float plain = f.Max;
                f.Elevate(k);
                yield return Wait(.7f);
                if (k == Elite.Plated) yield return Shot("elite_plated");
                float hp = f.Health;
                f.Take(new Hit { Damage = 40, FromHero = true, Dir = Vector3.forward, Point = f.Center });
                said.Add($"{f.Name} {k}: health {plain:0} to {f.Max:0}, 40 became {hp-f.Health:0}");
                f.Take(new Hit { Damage = 5000, FromHero = true, Dir = Vector3.forward, Point = f.Center, Heavy = true });
                f.Take(new Hit { Damage = 5000, FromHero = true, Dir = Vector3.forward, Point = f.Center, Heavy = true });
                yield return Wait(.3f);
            }
            Check($"elite kinds: {string.Join("; ", said)}", said.Count == 5);
            Gone();
        }

        /// <summary>A camp in the wild as the player meets it, with a vulnerable hero.</summary>
        IEnumerator CampFight()
        {
            var h = Game.Hero;
            Gone();
            Vector3 c = World.On("wild_camp");
            h.Change(Form.Suit, true);
            yield return Place(c+new Vector3(0, 6, -34), Vector3.forward);
            var foes = new List<Foe>();
            var s = Reinforce.Camp(c, foes.Add);
            yield return Wait(2);
            Aim(c);
            yield return Shot("camp");
            Game.God = false;
            float began = Time.time;
            foreach (var f in foes) f.Awake = true;
            yield return Fight(() => foes.All(f => !f || !f.Alive), 120);
            Game.God = true;
            Check($"camp with {foes.Count} enemies cleared in {Time.time-began:0} s", foes.All(f => !f || !f.Alive));
            Gone();
        }

        IEnumerator Nerve(Vector3 at)
        {
            Gone();
            yield return Place(at, Vector3.forward);
            var s = Squad.Spawn(at+Vector3.forward*18, 180, null, Role.Trooper, Role.Trooper, Role.Trooper, Role.Trooper);
            bool cleared = false;
            s.Cleared += x => cleared = true;
            foreach (var m in s.Members) m.Awake = true;
            yield return Wait(1);
            s.Members[0].Take(new Hit { Damage = 5000, FromHero = true, Dir = Vector3.forward, Point = s.Members[0].Center, Push = 6 });
            yield return Wait(.4f);
            s.Members[0].Take(new Hit { Damage = 5000, FromHero = true, Dir = Vector3.forward, Point = s.Members[0].Center, Push = 6 });
            yield return Wait(.6f);
            int up = s.Members.Count(m => m.Mood == GuardMood.Surrender);
            yield return Shot("surrender");
            Check($"two leaders down breaks the nerve: {up} of {s.Members.Count} give up, morale {s.Morale.Value:0.00}", up > 0);
            foreach (var m in s.Members.ToArray())
                if (m.Mood != GuardMood.Surrender) m.Take(new Hit { Damage = 5000, FromHero = true, Dir = Vector3.forward, Point = m.Center });
            yield return Wait(.2f);
            Check("the squad reports that it is done", cleared);
            yield return Until(() => Foe.All.Count == 0, 14);
            Check("those who gave up are recalled", Foe.All.Count == 0);
        }

        /// <summary>A vulnerable hero with the normal bot against a full squad.</summary>
        IEnumerator Firefight(Vector3 at)
        {
            var h = Game.Hero;
            Gone();
            h.Change(Form.Suit, true);
            yield return Place(at, Vector3.forward);
            Game.God = false;
            h.Health = h.MaxHealth;
            var s = Squad.Spawn(at+Vector3.forward*26, 180, null, Role.Trooper, Role.Breacher, Role.Marksman, Role.Engineer, Role.Trooper);
            foreach (var m in s.Members) m.Awake = true;
            StartCoroutine(Later("firefight", 5));
            float began = Time.time, low = 1;
            int falls = 0;
            bool gone = false;
            IEnumerator Watch()
            {
                while (true)
                {
                    low = Mathf.Min(low, (h.Health+h.Shield)/(h.MaxHealth+h.MaxShield));
                    if (h.Dead != gone)
                    {
                        gone = h.Dead;
                        if (gone) falls++;
                    }
                    yield return null;
                }
            }
            var w = StartCoroutine(Watch());
            yield return Fight(() => s.Done, 120);
            StopCoroutine(w);
            Check($"a squad of five is beaten in {Time.time-began:0} s, {falls} defeats, lowest health and shield {low*100:0} %", s.Done);
            Gone();
        }
    }
}
