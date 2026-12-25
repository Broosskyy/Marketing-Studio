using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Faults of fight, effects and sound that were found by reading, each as a check that fails on version 0.2.4. Looks only at what the engine
    /// plays and shows, so that the same check runs on old and new code. Part: faults.
    /// </summary>
    public sealed partial class Walkthrough
    {
        // ---- listening from outside
        static AudioSource[] Voices_() => Object.FindObjectsByType<AudioSource>(FindObjectsSortMode.None);
        static float LoudLoop(string name)
        {
            float v = 0;
            foreach (var s in Voices_()) if (s.isPlaying && s.loop && s.name == "loop_"+name) v = Mathf.Max(v, s.volume);
            return v;
        }
        static string SongNow()
        {
            string best = "none";
            float v = .02f;
            foreach (var s in Voices_()) if (s.isPlaying && s.name.StartsWith("music_") && s.volume > v) { v = s.volume; best = s.name.Substring(6); }
            return best;
        }
        /// <summary>Loops that can be heard, for the comparison before and after a fight.</summary>
        static Dictionary<string, int> Loops()
        {
            var d = new Dictionary<string, int>();
            foreach (var s in Voices_())
                if (s.isPlaying && s.loop && s.volume > .02f && !s.name.StartsWith("music_")) d[s.name] = d.TryGetValue(s.name, out int n) ? n+1 : 1;
            return d;
        }
        /// <summary>Collects the names of clips that start while it runs.</summary>
        sealed class Ear
        {
            readonly Dictionary<AudioSource, (AudioClip clip, int at)> was = new Dictionary<AudioSource, (AudioClip, int)>();
            public readonly List<string> Heard = new List<string>();
            AudioSource[] all;
            int age;
            public void Listen()
            {
                if (all == null || ++age%60 == 0) all = Voices_();
                foreach (var s in all)
                {
                    if (!s || s.loop || !s.isPlaying || !s.clip) { if (s) was.Remove(s); continue; }
                    int at = s.timeSamples;
                    if (!was.TryGetValue(s, out var w) || w.clip != s.clip || at < w.at) Heard.Add(s.clip.name);
                    was[s] = (s.clip, at);
                }
            }
        }
        static string Family_(string clip) { int k = clip.LastIndexOf('_'); return k > 0 && int.TryParse(clip.Substring(k+1), out _) ? clip.Substring(0, k) : clip; }
        static int Tokens() => (int)typeof(Foe).GetField("attackers", BindingFlags.NonPublic | BindingFlags.Static).GetValue(null);

        IEnumerator Faults()
        {
            var h = Game.Hero;
            Vector3 plaza = World.On("plaza_center");
            Game.God = false;
            yield return WindStops(h, plaza);
            yield return SameMoment(h);
            yield return Variants(h);
            yield return Floors(h);
            yield return HeldCharge(h, plaza);
            yield return LateShell(h, plaza);
            yield return BossSong(h);
            yield return Outside(h, plaza);
            yield return Leftovers(h, plaza);
        }

        /// <summary>The wind belongs to the speed. It must not blow on when the hero lies on the ground or sits in a car.</summary>
        IEnumerator WindStops(Hero h, Vector3 plaza)
        {
            IEnumerator Rush()
            {
                h.Teleport(plaza+new Vector3(-60, 70, -60), 45);
                h.TakeOff();
                Controls.AutoMove = Vector2.up;
                Controls.Keep("boost", true);
                Cam.Pitch = 0;
                yield return Until(() => LoudLoop("wind_loop") > .12f, 4);
            }
            yield return Rush();
            float before = LoudLoop("wind_loop");
            Controls.LetGo();
            h.Invulnerable = 0;
            h.Take(new Hit { Damage = 99999, Dir = Vector3.up });
            yield return Wait(1.6f);
            float dead = LoudLoop("wind_loop");
            Check($"wind stops when the hero is beaten in flight (volume {before:0.00} before, {dead:0.00} after 1.6 s)", before > .1f && dead < .03f);
            yield return Until(() => !h.Dead, 12);
            h.Change(Form.Suit, true);
            yield return Rush();
            before = LoudLoop("wind_loop");
            Controls.LetGo();
            if (Game.Car)
            {
                Game.Car.Enter();
                yield return Wait(1.6f);
                float sat = LoudLoop("wind_loop");
                Check($"wind of the flight stops in a parked car (volume {before:0.00} before, {sat:0.00} after 1.6 s)", before > .1f && sat < .03f);
                Game.Car.Exit();
                yield return Wait(.5f);
            }
        }

        /// <summary>Two enemies that call at the same moment from two places are two sounds.</summary>
        IEnumerator SameMoment(Hero h)
        {
            yield return Wait(.5f);
            var a = Sfx.Play("bot_alert", h.Center+Vector3.right*8);
            var b = Sfx.Play("bot_alert", h.Center+Vector3.left*8);
            Check("two warnings at the same moment from two sides are both heard", a && b);
            yield return Wait(1);
        }

        /// <summary>Four recordings of a step are worth nothing when the same one comes twice in a row.</summary>
        IEnumerator Variants(Hero h)
        {
            string last = null;
            int twice = 0, n = 0;
            for (int i = 0; i < 40; i++)
            {
                var s = Sfx.Play("step_stone", h.Center, .2f, 1, 3, 0);
                if (s) { n++; if (s.clip.name == last) twice++; last = s.clip.name; }
                yield return Wait(.05f);
            }
            Check($"no variant of a step comes twice in a row ({twice} of {n})", n > 30 && twice == 0);
        }

        /// <summary>In armour the ground can still be heard: the same walk on stone and on metal differs.</summary>
        IEnumerator Floors(Hero h)
        {
            h.Change(Form.Suit, true);
            var heard = new List<string>();
            foreach (string where in new[] { "plaza_center", "wild_start" })
            {
                h.Teleport(World.On(where)+Vector3.back*4, 0);
                yield return Wait(.6f);
                var ear = new Ear();
                Controls.AutoMove = Vector2.up;
                for (float t = 0; t < 2.4f; t += Time.unscaledDeltaTime) { ear.Listen(); yield return null; }
                Controls.LetGo();
                var steps = ear.Heard.Where(x => x.StartsWith("step_")).Select(Family_).Distinct().OrderBy(x => x).ToArray();
                heard.Add(string.Join("+", steps));
            }
            Check($"armoured steps let the ground be heard (stone: {heard[0]}, grass: {heard[1]})", heard[0] != heard[1] && heard[0] != "");
        }

        /// <summary>Raising the guard ends a charged shot, with its light and its sound.</summary>
        IEnumerator HeldCharge(Hero h, Vector3 plaza)
        {
            h.Teleport(plaza+Vector3.back*30, 0);
            Game.Profile.Add("arclight", 1, true);
            Game.Profile.Equip("arclight", 1);
            yield return Wait(.6f);
            Controls.Press("weapon1");
            yield return Wait(.8f);
            Controls.Keep("fire", true);
            yield return Wait(.6f);
            float level = h.Guns.ChargeLevel;
            Controls.Keep("fire", false);
            Controls.Keep("block", true);
            yield return Wait(.5f);
            float left = h.Guns.ChargeLevel;
            Controls.LetGo();
            yield return Wait(.3f);
            Check($"a raised guard ends the charged shot (charge {level:0.00}, half a second later {left:0.00})", level > .1f && left <= 0);
        }

        /// <summary>Two rings side by side: a shell that comes a picture too late must not take the ring of the next one away.</summary>
        IEnumerator LateShell(Hero h, Vector3 plaza)
        {
            Gone();
            var by = Dummy<Lancer>(plaza+Vector3.forward*30, 900);
            yield return Wait(.5f);
            Vector3 a = plaza+Vector3.left*3, b = plaza+Vector3.right*3;
            Telegraph.Mark(by, "mawgrid.rain", a, -1, .4f, false);
            yield return Wait(.2f);
            Telegraph.Mark(by, "mawgrid.rain", b, -1, 1.2f, false);
            yield return Until(() => Telegraph.Live.Count(s => s.By == by) < 2, 2);
            Telegraph.Strike(by, "mawgrid.rain", a);
            yield return null;
            Check($"a late shell leaves the ring of the next one alone ({Telegraph.Live.Count(s => s.By == by && !s.Struck)} of 1 left)", Telegraph.Live.Count(s => s.By == by && !s.Struck) == 1);
            // Staggered in the middle of an attack: what he was about to do is over, what he has thrown still comes down and keeps its ring.
            Telegraph.Cancel(by, true);
            Telegraph.Mark(by, "mawgrid.rain", a, -1, 1.2f, false);
            Telegraph.Mark(by, "mawgrid.stomp", b, -1, 1.2f, false, true);
            Telegraph.Cancel(by);
            int air = Telegraph.Live.Count(s => s.By == by && s.Def.Id == "mawgrid.rain"), body = Telegraph.Live.Count(s => s.By == by && s.Def.Id == "mawgrid.stomp");
            Check($"a staggered enemy keeps the ring of what is in the air and loses the sign of the blow ({air} of 1, {body} of 0)", air == 1 && body == 0);
            Telegraph.Cancel(by, true);
            Gone();
        }

        IEnumerator BossSong(Hero h)
        {
            Game.God = true;
            Vector3 at = World.On(Duel.Anchor);
            float yaw = World.Yaw(Duel.Anchor);
            yield return Place(at+Quaternion.Euler(0, yaw, 0)*Vector3.forward*-10, Quaternion.Euler(0, yaw, 0)*Vector3.forward);
            Duel.Begin(at, yaw, () => { });
            yield return Until(() => Postmaster.Now && Postmaster.Now.Awake, 8);
            yield return Wait(5);
            string song = SongNow();
            Check($"the duel keeps its own music (after 5 s: {song})", Postmaster.Now && song.StartsWith("boss"));

            // ---- a blow that does not stop him must not take his warning away either
            var pm = Postmaster.Now;
            int shown = 0, kept = 0;
            for (float t = 0, next = 0; t < 40 && shown < 3 && pm && pm.Alive; t += Time.deltaTime)
            {
                yield return null;
                var s = Telegraph.Live.FirstOrDefault(x => x.By == pm && !x.Struck && x.Span-x.Age > .25f);
                if (s == null || t < next) continue;
                next = t+3;
                shown++;
                pm.Take(new Hit { Damage = 5, Kind = Element.Shock, FromHero = true, Dir = Vector3.forward, Point = pm.Center });
                if (Telegraph.Live.Contains(s) && s.By == pm) kept++;
            }
            Check($"a shock that does not stop the Postmaster leaves his warning up ({kept} of {shown})", shown > 0 && kept == shown);
            Gone();
            yield return Wait(1);
            Game.God = false;
        }

        /// <summary>Enemies thrown against walls stay outside of them and inside the world.</summary>
        IEnumerator Outside(Hero h, Vector3 plaza)
        {
            Game.God = true;
            Gone();
            int inWall = 0, lost = 0, all = 0, sea = 0;
            var how = new List<string>();
            for (int round = 0; round < 7; round++)
            {
                h.Teleport(plaza+Vector3.back*8, 0);
                yield return Wait(.4f);
                var list = new List<Foe>();
                var names = new List<string>();
                var last = new List<Vector3>();
                for (int i = 0; i < 10; i++)
                {
                    Vector3 p = plaza+Quaternion.Euler(0, i*36, 0)*Vector3.forward*(8+round*7);
                    // From the fourth round on right in front of the houses, where two walls can meet.
                    if (round > 2)
                    {
                        Vector3 way = Quaternion.Euler(0, i*36+(round-3)*9, 0)*Vector3.forward;
                        if (!Physics.Raycast(plaza+Vector3.up*1.2f, way, out var wall, 170, L.Solid, QueryTriggerInteraction.Ignore)) continue;
                        p = wall.point-way*2.2f;
                    }
                    if (!Kit.Ground(p, out var g, 3, 8)) continue;
                    list.Add(i%3 == 0 ? Foe.Spawn<Lancer>(g.point) : i%3 == 1 ? Foe.Spawn<Skitter>(g.point) : (Foe)Foe.Spawn<Warden>(g.point));
                    names.Add($"{list[list.Count-1].Name} from ({g.point.x:0}, {g.point.y:0}, {g.point.z:0})");
                    last.Add(g.point);
                }
                yield return Wait(1);
                int turn = 0;       // in front of a house also slanting along it, that is how one gets into a corner
                foreach (var f in list) if (f) { f.Max = f.Health = 9000; f.Take(new Hit { Damage = 1, Push = 60, Stagger = 90, Dir = (Quaternion.Euler(0, round > 2 ? (turn++%3-1)*50 : 0, 0)*Kit.Flat(f.Center-plaza).normalized+Vector3.up*.35f).normalized, Point = f.Center, FromHero = true, Kind = Element.Impact }); }
                for (float t = 0; t < 4; t += Time.deltaTime)
                {
                    yield return null;
                    for (int i = 0; i < list.Count; i++) if (list[i]) last[i] = list[i].transform.position;
                }
                for (int i = 0; i < list.Count; i++)
                {
                    var f = list[i];
                    all++;
                    if (!f || f.transform.position.y < World.Water-1 || !Kit.Ground(f.transform.position+Vector3.up*.6f, out _, 1, 60))
                    {
                        // Over the quay into the open sea is a fair end. With a floor or a roof above the last place it fell through the world.
                        Vector3 p = last[i];
                        bool under = Physics.Raycast(new Vector3(p.x, 300, p.z), Vector3.down, out var above, 300-p.y, L.Sight, QueryTriggerInteraction.Ignore);
                        if (under) lost++; else sea++;
                        how.Add($"{names[i]} ended at ({p.x:0.0}, {p.y:0.0}, {p.z:0.0})"+(under ? $" below {above.collider.name}" : " in the sea"));
                        continue;
                    }
                    var into = Physics.OverlapSphere(f.Center, f.Size*.3f, L.Solid, QueryTriggerInteraction.Ignore);
                    if (into.Length > 0) { inWall++; how.Add($"{names[i]} stands at {f.transform.position:0.0} inside {into[0].name} ({into[0].GetType().Name}), alive {f.Alive}"); }
                }
                Gone();
                yield return Wait(.3f);
            }
            foreach (var s in how) log.AppendLine("  "+s);
            Check($"thrown enemies stay in the world ({all} thrown, {lost} fell through it, {inWall} inside walls, {sea} into the sea)", all >= 40 && lost == 0 && inWall == 0);
            Game.God = false;
        }

        /// <summary>After a fight nothing goes on: no loop, no slow time, no attack slot, no light that nobody owns.</summary>
        IEnumerator Leftovers(Hero h, Vector3 plaza)
        {
            Gone();
            h.Teleport(plaza+Vector3.back*8, 0);
            yield return Wait(2.5f);
            var before = Loops();
            int lights = Object.FindObjectsByType<Light>(FindObjectsSortMode.None).Count(x => x.enabled && x.intensity > .05f);
            Game.God = true;
            for (int i = 0; i < 8; i++)
            {
                Vector3 p = plaza+Quaternion.Euler(0, i*45, 0)*Vector3.forward*12;
                if (Kit.Ground(p, out var g, 3, 8)) p = g.point;
                if (i%4 == 0) Foe.Spawn<Hornet>(p+Vector3.up*5); else if (i%4 == 1) Foe.Spawn<Brute>(p); else if (i%4 == 2) Foe.Spawn<Lancer>(p); else Foe.Spawn<Warden>(p);
            }
            foreach (var f in Foe.All) f.Awake = true;
            yield return Fight(() => false, 14);
            foreach (var f in Foe.All.ToArray()) if (f) f.Take(new Hit { Damage = 99999, Dir = Vector3.up });
            Controls.LetGo();
            yield return Wait(8);
            h.Teleport(plaza+Vector3.back*8, 0);
            yield return Wait(2.5f);
            var after = Loops();
            string extra = string.Join(", ", after.Where(x => !before.TryGetValue(x.Key, out int n) || n < x.Value).Select(x => $"{x.Key} x{x.Value}"));
            int glow = Object.FindObjectsByType<Light>(FindObjectsSortMode.None).Count(x => x.enabled && x.intensity > .05f);
            Check($"no loop is left over after a fight ({(extra == "" ? "none" : extra)})", extra == "");
            Check($"time and attack slots are free again (scale {Time.timeScale:0.00}, slots {Tokens()})", Mathf.Approximately(Time.timeScale, 1) && Tokens() == 0);
            Check($"no light is left over ({lights} before, {glow} after)", glow <= lights+1);
            Game.God = false;
        }
    }
}
