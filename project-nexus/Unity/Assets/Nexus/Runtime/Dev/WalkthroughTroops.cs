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
            yield return Nerve(at);
            yield return Firefight(at);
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
            Vector3 a = at+Vector3.left*3, b = at+new Vector3(-3, 0, 14);
            var s = Squad.Spawn(a, 0, new[] { a, b }, Role.Trooper, Role.Trooper, Role.Engineer);
            bool raised = false;
            s.Alerted += x => raised = true;
            yield return Wait(3);
            var last = s.Members[2];
            Check($"the squad walks its route ({(last.transform.position-a).magnitude:0.0} m, {last.Mood})", s.Members.All(m => m.Mood == Mood.Patrol) && s.Members[0].transform.position.z > a.z+1.5f);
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
            Check($"takedown from behind while crouched, the others noticed nothing ({s.Members.Count} left)", h.Blade.Takedowns > before && s.Members.Count == 2 && !raised);
            // Walk into view.
            var lead = s.Leader;
            yield return Place(lead.transform.position+lead.transform.forward*13, -lead.transform.forward);
            bool doubt = false;
            float time = 0;
            while (time < 6 && lead && lead.Mood != Mood.Fight)
            {
                time += Time.deltaTime;
                if (lead.Mood < Mood.Suspicious && Vector3.Dot(lead.transform.forward, h.transform.position-lead.transform.position) < 8) h.Teleport(lead.transform.position+lead.transform.forward*13+Vector3.up*.1f, lead.transform.eulerAngles.y+180);
                doubt |= lead.Mood == Mood.Suspicious || lead.Mood == Mood.Search;
                yield return null;
            }
            Check($"standing in view at 13 m: recognised after {time:0.0} s, suspicion first {doubt}, alarm raised {raised}", lead && lead.Mood == Mood.Fight && raised && time > .3f);
            yield return Wait(1.6f);
            Check("the whole squad joins", s.Members.All(m => m.Mood == Mood.Fight));
            // Get away.
            yield return Place(at+Vector3.back*140, Vector3.back);
            yield return Until(() => s.Members.All(m => m.Mood != Mood.Fight), 16);
            Check($"after losing sight they search ({string.Join(", ", s.Members.Select(m => m.Mood))})", s.Members.Count == 2 && s.Members.All(m => m.Mood == Mood.Search || m.Mood == Mood.Patrol));
            yield return Until(() => s.Members.All(m => m.Mood == Mood.Patrol), 24);
            Check("and return to the route", s.Members.All(m => m.Mood == Mood.Patrol) && !s.Alert);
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
            bool quiet = m.Mood == Mood.Idle;
            yield return Place(at+Vector3.back*9, Vector3.back);
            Controls.Keep("boost", true);
            Controls.AutoMove = Vector2.right;
            yield return Wait(1);
            Controls.LetGo();
            Check($"slow steps stay unheard, running is heard ({m.Mood})", quiet && m.Mood >= Mood.Suspicious);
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
                    if (!shot && t > (r == Role.Marksman ? 2.2f : r == Role.Engineer ? 3 : 4))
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
            int up = s.Members.Count(m => m.Mood == Mood.Surrender);
            yield return Shot("surrender");
            Check($"two leaders down breaks the nerve: {up} of {s.Members.Count} give up, morale {s.Morale.Value:0.00}", up > 0);
            foreach (var m in s.Members.ToArray())
                if (m.Mood != Mood.Surrender) m.Take(new Hit { Damage = 5000, FromHero = true, Dir = Vector3.forward, Point = m.Center });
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
