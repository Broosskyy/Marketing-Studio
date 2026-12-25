#if !NEXUS_SIM
using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Text;
using Unity.Collections;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Measures the sound of the real build: which sound follows which action and how long after it, loudness of what was played, repeated variants,
    /// voices that were refused, walls. Part "sound". Part "film" records a minute of play with its sound, frame by frame and sample by sample.
    /// Nobody listens here: the numbers say that a sound came, when and how loud, never that it sounds good.
    /// </summary>
    public sealed partial class Walkthrough
    {
        /// <summary>Sits on a voice and notes when its first sample passes through the mixer.</summary>
        sealed class Probe : MonoBehaviour
        {
            public readonly List<long> Starts = new List<long>();
            long last;
            int rate;
            void Awake() => rate = AudioSettings.outputSampleRate;
            void OnAudioFilterRead(float[] data, int channels)
            {
                long now = Stopwatch.GetTimestamp(), block = Stopwatch.Frequency*data.Length/Mathf.Max(1, channels)/Mathf.Max(8000, rate);
                bool silent = true;
                int first = 0;
                for (int i = 0; i < data.Length; i++) if (data[i] > .0005f || data[i] < -.0005f) { silent = false; first = i; break; }
                if (silent) return;
                // A gap of more than two blocks since the last audible one: this is the beginning of a sound.
                if (now-last > block*3) lock (Starts) Starts.Add(now+block*first/data.Length);
                last = now;
            }
        }
        readonly StringBuilder actions = new StringBuilder("body;action;expected sound;heard;event to call ms;call to first sample ms;loudness at the ear;other sounds\n");
        readonly List<float> syncs = new List<float>();
        readonly List<string> silentActions = new List<string>();
        Probe[] probes;

        static double Ms(long ticks) => ticks*1000.0/Stopwatch.Frequency;

        /// <summary>Do something and look which sound answers. Expected holds beginnings of names, separated by |.</summary>
        /// <summary>since: the moment to count from, when it is not the call itself (feet on the ground, hand on the edge).</summary>
        IEnumerator Answer(string body, string action, string expected, Action go, float window = .5f, Func<bool> since = null)
        {
            var want = expected.Split('|');
            int from = Sfx.Log.Count;
            long t0 = Stopwatch.GetTimestamp();
            go();
            float left = window;
            int at = -1;
            while (left > 0)
            {
                yield return null;
                left -= Time.unscaledDeltaTime;
                if (since != null && since()) { t0 = Stopwatch.GetTimestamp(); since = null; }
                if (at < 0) for (int i = from; i < Sfx.Log.Count; i++) if (want.Any(w => Sfx.Log[i].Name.StartsWith(w))) { at = i; break; }
            }
            var others = string.Join(" ", Sfx.Log.Skip(from).Select(x => x.Name).Distinct().Where(x => !want.Any(w => x.StartsWith(w))).Take(8));
            if (at < 0)
            {
                silentActions.Add(body+" "+action);
                actions.AppendLine($"{body};{action};{expected};NOTHING;-;-;-;{others}");
                yield break;
            }
            var p = Sfx.Log[at];
            double mix = FirstSample(p);
            actions.AppendLine(string.Join(";", body, action, expected, p.Name, Num((float)Math.Max(0, Ms(p.Ticks-t0)), "0"), mix < 0 ? "-" : Num((float)mix, "0.0"), Num(p.Loud), others));
        }
        /// <summary>Milliseconds from the call to the first sample in the mixer, or -1.</summary>
        double FirstSample(Sfx.Played p)
        {
            var v = p.Voice ? p.Voice.GetComponent<Probe>() : null;
            if (!v) return -1;
            lock (v.Starts)
                foreach (long s in v.Starts)
                {
                    double ms = Ms(s-p.Ticks);
                    if (ms > -1 && ms < 120) return Math.Max(0, ms);
                }
            return -1;
        }

        IEnumerator SoundPart()
        {
            var h = Game.Hero;
            Game.God = true;
            Gone();
            Game.Profile.Unequip(Slot.Pet);     // the moth shoots on its own and would answer for the hero
            foreach (var v in Sfx.Pool) v.gameObject.AddComponent<Probe>();
            AudioSettings.GetDSPBufferSize(out int buffer, out int count);
            int rate = AudioSettings.outputSampleRate;
            log.AppendLine($"  audio {rate} Hz, buffer {buffer} samples x {count} ({buffer*1000f/rate:0.0} ms per block), {AudioSettings.GetConfiguration().numRealVoices} real voices, {Sfx.Pool.Length} in the pool");
            Vector3 a = default, d = default;
            Find((p, v) =>
            {
                a = p;
                d = v;
                return Free(p, p+v*42) && Free(p, p+Quaternion.Euler(0, 90, 0)*v*12) && Free(p, p+Quaternion.Euler(0, -90, 0)*v*12);
            });
            bool wall = false, edge = false, roof = false;
            Vector3 w0 = default, w1 = default, s0 = default, s1 = default, r0 = default, r1 = default;
            Find((p, v) => wall = WallLane(p, v, out w0, out w1));
            Find((p, v) => edge = StepUp(p, v, 1.7f, 2.9f, out s0, out s1), 4);
            Find((p, v) => roof = RoofEdge(p, v, out r0, out r1));

            log.AppendLine($"  found: a wall to run along {wall}, a ledge {edge}, a roof {roof}");
            int climbs = 0, air = 0;
            bool Landed() { if (!h.Grounded) air++; return air > 2 && h.Grounded; }

            // ---- steps: every foot that touches down in the clip has exactly one step in the ear
            var feet = new StringBuilder("body;movement;feet down;steps heard;twice;late frames;mean volume of the ground;ground;body layer\n");
            foreach (var (name, form, armour) in wearers)
            {
                yield return Dress(form, armour);
                foreach (var (gait, move, keep) in new[] { ("walk", Vector2.up*.35f, ""), ("run", Vector2.up, ""), ("sprint", Vector2.up, "boost"), ("crouch", Vector2.up, "down") })
                {
                    yield return Place(a+d*2, d);
                    if (keep != "") Controls.Keep(keep, true);
                    Controls.AutoMove = move;
                    yield return new WaitForSeconds(1.2f);
                    var down = new List<(int frame, long tick, char side)>();
                    void Foot(string e) { if (e.StartsWith("step_") || e.StartsWith("soft_")) down.Add((Time.frameCount, Stopwatch.GetTimestamp(), e[5])); }
                    h.Rig.Event += Foot;
                    int from = Sfx.Log.Count;
                    for (float t = 0; t < (gait == "walk" ? 5 : 2.5f); t += Time.deltaTime)
                    {
                        yield return null;
                    }
                    h.Rig.Event -= Foot;
                    int upto = Sfx.Log.Count-from;
                    yield return Wait(.15f);
                    var grounds = Sfx.Log.Skip(from).Take(upto).Where(x => x.Name.StartsWith("step_") && x.Name != "step_water").ToList();
                    var layer = Sfx.Log.Skip(from).Take(upto).Where(x => x.Name.StartsWith("body_")).ToList();
                    int twice = 0, late = 0;
                    for (int i = 1; i < grounds.Count; i++) if (grounds[i].Time-grounds[i-1].Time < .09f) twice++;
                    foreach (var x in grounds) if (!down.Any(q => q.frame == x.Frame)) late++;
                    // The clip can name a foot twice when two clips are blended. That is one foot.
                    int real = 0;
                    char side = ' ';
                    float at = -9;
                    foreach (var q in down)
                    {
                        float s = (float)(q.tick/(double)Stopwatch.Frequency-down[0].tick/(double)Stopwatch.Frequency);
                        if (q.side != side || s-at > .16f) real++;
                        side = q.side;
                        at = s;
                    }
                    foreach (var x in grounds) { double ms = FirstSample(x); if (ms >= 0) syncs.Add((float)ms); }
                    feet.AppendLine(string.Join(";", name, gait, real, grounds.Count, twice, late, grounds.Count > 0 ? Num(grounds.Average(x => x.Volume)) : "-", grounds.Count > 0 ? grounds[0].Name : "-", layer.Count > 0 ? layer[0].Name : "-"));
                    Check($"{name}, {gait}: {real} feet down, {grounds.Count} steps heard, {twice} doubled, {late} without a foot, body layer {layer.Count}", real > 2 && Mathf.Abs(real-grounds.Count) <= 1 && twice == 0 && late == 0 && layer.Count >= grounds.Count-1);
                    Controls.LetGo();
                }

                // ---- single movements
                yield return Place(a+d*2, d);
                yield return Answer(name, "jump and land", "land_", () => { air = 0; Controls.Press("jump"); }, 1.4f, Landed);
                yield return Place(a+d*2, d);
                yield return Answer(name, "fall from 9 m", "land_", () => { air = 0; h.Teleport(a+d*2+Vector3.up*9, Angle(d)); }, 2.4f, Landed);
                yield return Place(a+d*2, d);
                Controls.AutoMove = Vector2.up;
                yield return Wait(.6f);
                yield return Answer(name, "dash", h.Voice.Dash, () => Controls.Press("dash"), .5f);
                yield return Place(a+d*2, d);
                Controls.AutoMove = Vector2.up;
                Controls.Keep("boost", true);
                yield return Wait(1);
                Controls.Keep("down", true);
                float loud = 0;
                for (float t = 0; t < .6f; t += Time.deltaTime) { yield return null; loud = Mathf.Max(loud, LoudLoop(h.Voice.Slide)); }
                Controls.LetGo();
                yield return Wait(1.2f);
                float after = LoudLoop(h.Voice.Slide);
                Check($"{name}: sliding is heard ({loud:0.00}) and ends ({after:0.00})", loud > .05f && after < .01f);
                if (edge)
                {
                    yield return Place(s0, s1);
                    Controls.AutoMove = Vector2.up;
                    Vector3 foot = h.transform.position;
                    yield return Until(() => Kit.Flat(h.transform.position-foot).magnitude > 2.7f, 3);     // the edge begins 4.2 m from here, the jump belongs right before it
                    yield return Answer(name, "climb", "climb_grab", () => { climbs = h.Climbs; Controls.Press("jump"); }, 1.8f, () => h.Climbs > climbs);
                    Controls.LetGo();
                }
                if (wall)
                {
                    yield return Place(w0, w1);
                    Controls.AutoMove = Vector2.up;
                    Controls.Keep("boost", true);
                    yield return Wait(.5f);
                    int from = Sfx.Log.Count, side = 0;
                    Controls.Press("jump");
                    for (float t = 0; t < 1.6f; t += Time.deltaTime) { yield return null; if (h.WallSide != 0) side++; }
                    Controls.LetGo();
                    int steps = Sfx.Log.Skip(from).Count(x => x.Name.StartsWith("step_"));
                    if (side > 10) Check($"{name}: running along a wall has steps ({steps})", steps >= 2);
                    else log.AppendLine($"  {name}: no wall run came about here, steps not checked");
                }
                if (roof)
                {
                    yield return Place(r0, Kit.Flat(r1-r0).normalized);
                    Aim(r1);
                    yield return Wait(.3f);
                    yield return Answer(name, "grapple", "grapple_fire", () => { Aim(r1); Controls.Press("grapple"); }, .8f);
                    yield return Wait(1.4f);
                }
            }

            // ---- suit: flight and change of form
            yield return Dress(Form.Suit, "halcyon");
            yield return Place(a+d*2, d);
            yield return Answer("halcyon", "take off", "thruster|flight_|dash|sonic", () => h.TakeOff(), .8f);
            Controls.AutoMove = Vector2.up;
            Controls.Keep("boost", true);
            Cam.Pitch = -20;
            yield return Wait(2.2f);
            float wind_ = LoudLoop("wind_loop"), jet = LoudLoop("thruster_loop");
            yield return Answer("halcyon", "brake in flight", "flight_brake", () => Controls.LetGo(), .8f);
            yield return Wait(1.5f);
            Check($"flight: wind {wind_:0.00} and engines {jet:0.00} at speed, wind {LoudLoop("wind_loop"):0.00} when hovering", wind_ > .1f && LoudLoop("wind_loop") < wind_*.5f);
            yield return Place(a+d*2, d);
            h.Change(Form.Civilian, true);
            yield return Wait(.5f);
            int suit = Sfx.Log.Count;
            var stages = new List<string>();
            void Stage(string e) { if (e == "core" || e == "helmet" || e == "ignite" || e == "chest") stages.Add($"{e} {Time.time:0.00}"); }
            h.Rig.Event += Stage;
            yield return Answer("juno", "put on the suit", "suit_", () => h.Change(Form.Suit), 4.5f);
            h.Rig.Event -= Stage;
            yield return Until(() => !h.Suit.Busy, 6);
            log.AppendLine($"  stages of the change: {string.Join(", ", stages)}; sounds {string.Join(", ", Sfx.Log.Skip(suit).Select(x => $"{x.Name} {x.Time-Sfx.Log[suit].Time:0.00}"))}");
            Game.Dev = true;
            h.Ult = 1;
            yield return Answer("halcyon", "overdrive", "form_burst_over", () => h.Change(Form.Overdrive), 3);
            yield return Until(() => !h.Busy, 6);
            yield return Answer("halcyon", "ascended form", "form_burst_sun", () => h.Change(Form.Ascended), 4);
            yield return Until(() => !h.Busy, 6);
            Game.Dev = false;
            h.Change(Form.Suit, true);

            // ---- weapons: every gun shoots, loads, runs dry; every blade cuts air and metal
            Vector3 square = World.On("plaza_center")+new Vector3(0, 0, 34);
            foreach (var g in Catalog.All.Where(x => x.Slot == Slot.Weapon).ToList())
            {
                Game.Profile.Add(g.Id, 1, true);
                Game.Profile.Equip(g.Id, 1);
                yield return Place(square, Vector3.forward);
                yield return Wait(.3f);
                yield return Answer("halcyon", g.Id+" draw", "draw_gun|weapon_swap", () => { h.Guns.Holster(); Controls.Press("weapon1"); Controls.Keep("aim", true); }, .6f);
                if (Catalog.Gun(g.Id).Mode == FireMode.Charge)
                {
                    // Held, it hums and shoots nothing; the shot comes when the finger lifts.
                    Controls.Keep("fire", true);
                    yield return Wait(.5f);
                    var hum = h.GetComponentsInChildren<AudioSource>().FirstOrDefault(q => q.isPlaying && q.clip && q.clip.name.StartsWith("charge_"));
                    Check($"{g.Id}: charging is heard ({(hum ? hum.clip.name : "nothing")})", hum);
                    yield return Wait(1.1f);
                    yield return Answer("halcyon", g.Id+" fire", "shot_", () => Controls.Keep("fire", false), .5f);
                }
                else yield return Answer("halcyon", g.Id+" fire", "shot_", () => Controls.Keep("fire", true), 1);
                Controls.Keep("fire", false);
                yield return Wait(.3f);
                yield return Answer("halcyon", g.Id+" reload", "reload_", () => Controls.Press("reload"), 1.2f);
                Controls.LetGo();
                yield return Until(() => !h.Guns.Reloading, 5);
            }
            Game.Profile.Equip("lark", 1);
            foreach (var m in Catalog.All.Where(x => x.Slot == Slot.Melee).ToList())
            {
                Game.Profile.Add(m.Id, 1, true);
                Game.Profile.Equip(m.Id);
                Gone();
                yield return Place(square, Vector3.forward);
                yield return Answer("halcyon", m.Id+" cuts air", "swing", () => Controls.Press("melee"), .9f);
                yield return Wait(.8f);
                var f = Dummy<Lancer>(square+Vector3.forward*2.1f, 9000);
                yield return Wait(.9f);     // it builds itself up first
                Aim(f.Center);
                yield return Answer("halcyon", m.Id+" cuts metal", "blade_hit|hit_metal", () => Controls.Press("melee"), .9f);
                yield return Wait(.6f);
            }
            Gone();

            // ---- defence, in the order of getting worse
            Game.God = false;
            Hit Blow_(string id) => new Hit { Damage = 20, Dir = Vector3.back, Push = 4, Kind = Element.Impact, Point = h.Center, Attack = Attacks.Get(id) };
            IEnumerator Ready()
            {
                Controls.LetGo();
                yield return Place(square, Vector3.forward);
                h.Health = h.MaxHealth;
                h.Shield = h.MaxShield;
                h.Energy = h.MaxEnergy;
                yield return Wait(1.1f);
                h.Invulnerable = 0;
            }
            yield return Ready();
            Controls.Keep("block", true);
            yield return Wait(.6f);
            yield return Answer("halcyon", "blocked", "block", () => h.Take(Blow_("lancer.charge")));
            yield return Ready();
            Controls.Keep("block", true);
            yield return null;
            yield return null;
            yield return Answer("halcyon", "parried", "parry", () => h.Take(Blow_("lancer.charge")));
            yield return Ready();
            Controls.Keep("block", true);
            yield return Wait(.6f);
            yield return Answer("halcyon", "guard broken", "guard_break", () => h.Take(Blow_("mawgrid.tail")));
            yield return Ready();
            yield return Answer("halcyon", "hit on the shield", "hit_shield", () => h.Take(Blow_("lancer.charge")));
            yield return Ready();
            h.Shield = 5;
            yield return null;
            yield return Answer("halcyon", "shield gone", "shield_break", () => h.Take(Blow_("lancer.charge")));
            yield return Answer("halcyon", "shield back", "shield_back", () => { }, 14);
            yield return Ready();
            h.Shield = 0;
            yield return null;
            yield return Answer("halcyon", "hit on the armour", "hurt_suit", () => h.Take(Blow_("lancer.charge")));
            yield return Ready();
            h.Shield = 0;
            h.Health = 3;
            yield return Answer("halcyon", "beaten", "downed", () => h.Take(Blow_("lancer.charge")));
            yield return Answer("halcyon", "back on the feet", "revive", () => { }, 12);
            Game.God = true;

            // ---- enemies
            Gone();
            yield return Place(square, Vector3.forward);
            foreach (var (id, cue) in new[] { ("trooper.burst", "warn_ranged"), ("skitter.leap", "warn_melee"), ("brute.slam", "warn_area"), ("mawgrid.charge", "warn_heavy"), ("mawgrid.bite", "warn_grab") })
            {
                var f = Dummy<Lancer>(square+Vector3.forward*8, 9000);
                yield return Wait(.3f);
                yield return Answer("enemy", id, cue, () => Telegraph.Begin(f, id));
                Gone();
                yield return Wait(.2f);
            }

            // ---- the place: water where there is water, wind where it is high
            Vector3 shore = default;
            if (Find((p, v) => { shore = p; return AmbientSound.Wet(p+v*9+Vector3.up*3) && AmbientSound.Wet(p+v*17+Vector3.up*3) && AmbientSound.Wet(p+Quaternion.Euler(0, 45, 0)*v*17+Vector3.up*3); }, 12, 400))
            {
                yield return Place(shore, Vector3.forward);
                yield return Wait(3);
                float sea = LoudLoop("water_loop");
                yield return Place(square, Vector3.forward);
                yield return Wait(3);
                Check($"water is heard at the shore ({sea:0.00}) and not on the square ({LoudLoop("water_loop"):0.00})", sea > .1f && LoudLoop("water_loop") < .01f);
            }
            else Check("the city has a shore", false);
            Vector3 top = default;
            for (int x = -180; x <= 180; x += 12)
                for (int z = -180; z <= 180; z += 12)
                    if (Physics.Raycast(new Vector3(x, 260, z), Vector3.down, out var g, 250, L.Solid, QueryTriggerInteraction.Ignore) && g.normal.y > .95f && g.point.y > top.y && g.point.y < 90) top = g.point;
            yield return Place(top, Vector3.forward);
            yield return Wait(2);
            float blow = LoudLoop("height"), high = h.transform.position.y;
            yield return Place(square, Vector3.forward);
            yield return Wait(2);
            Check($"it blows on a roof {high:0} m up ({blow:0.00}) and not on the square ({LoudLoop("height"):0.00})", blow > .06f && LoudLoop("height") < .01f);

            // ---- walls: the same sound in the open and behind a house
            yield return Place(square, Vector3.forward);
            yield return Wait(.5f);
            RaycastHit house = default;
            Vector3 ear = Cam.Position;
            for (int i = 0; i < 48 && !house.collider; i++)
            {
                Vector3 look = Quaternion.Euler(-6, i*7.5f, 0)*Vector3.forward;
                if (Physics.Raycast(ear, look, out var q, 70, L.Sight, QueryTriggerInteraction.Ignore) && q.distance > 12 && Mathf.Abs(q.normal.y) < .1f && q.collider.bounds.size.y > 8) house = q;
            }
            if (house.collider)
            {
                Vector3 n = (house.point-ear).normalized;
                float gap = house.distance+7;
                Sfx.Play("impact_heavy", house.point-n*2, 1, 1, 6);
                var open = Sfx.Log[Sfx.Log.Count-1];
                yield return Wait(.6f);
                Sfx.Play("impact_heavy", ear+n*gap, 1, 1, 6);
                var shut = Sfx.Log[Sfx.Log.Count-1];
                log.AppendLine($"  walls: open {open.Walls} walls, loudness {open.Loud:0.00}; behind the house {shut.Walls} walls, loudness {shut.Loud:0.00}");
                Check($"a house swallows sound ({shut.Walls} walls, {open.Loud:0.00} in front of it, {shut.Loud:0.00} behind)", shut.Walls > 0 && open.Walls == 0 && shut.Loud < open.Loud*.7f);
            }

            // ---- crowded: warnings keep their voice
            yield return Wait(1);
            int refused = Sfx.Refused[(int)Bus.Warn], given = 0;
            string[] crowd = { "step_stone", "hit_metal", "shot_lark", "impact_heavy", "boom_small", "casing", "px_chirp", "cloth" };
            for (int i = 0; i < 40; i++)
            {
                for (int k = 0; k < 6; k++) Sfx.Play(crowd[(i+k)%crowd.Length], h.Center+UnityEngine.Random.insideUnitSphere*12+Vector3.up*4, 1, 1, 6, 0);
                if (i%5 == 4 && Sfx.Play("warn_melee", h.Center+Quaternion.Euler(0, i*50, 0)*Vector3.forward*9, 1, 1, 11)) given++;
                yield return null;
            }
            int busy = Sfx.Pool.Count(v => v.isPlaying);
            Check($"in a crowd of sounds ({busy} of {Sfx.Pool.Length} voices busy) every warning gets a voice ({given} of 8, refused {Sfx.Refused[(int)Bus.Warn]-refused})", given == 8 && Sfx.Refused[(int)Bus.Warn] == refused);

            // ---- results
            Table("sounds", actions);
            Table("steps", feet);
            var played = new StringBuilder("sound;class;times;variants used;same variant twice in a row;mean volume;loudest at the ear\n");
            int again = 0;
            foreach (var g in Sfx.Log.GroupBy(x => x.Name).OrderBy(g => g.First().Bus).ThenBy(g => g.Key))
            {
                var l = g.ToList();
                int same = 0, kinds = l.Select(x => x.Clip).Distinct().Count();
                for (int i = 1; i < l.Count; i++) if (l[i].Clip == l[i-1].Clip) same++;
                if (kinds > 1) again += same;
                played.AppendLine(string.Join(";", g.Key, l[0].Bus, l.Count, kinds, kinds > 1 ? same.ToString() : "-", Num(l.Average(x => x.Volume)), Num(l.Max(x => x.Loud))));
            }
            Table("played", played);
            Check($"every action has its sound ({(silentActions.Count == 0 ? "none is silent" : "silent: "+string.Join(", ", silentActions))})", silentActions.Count == 0);
            Check($"no sound name without a file ({(Sfx.Missing.Count == 0 ? "none" : string.Join(", ", Sfx.Missing))})", Sfx.Missing.Count == 0);
            Check($"no variant twice in a row ({again} of {Sfx.Log.Count})", again == 0);
            syncs.Sort();
            if (syncs.Count > 10)
            {
                // The event lies somewhere in the last frame: half a frame on average, a whole one at worst.
                float dt = 1000f/60, mid = syncs[syncs.Count/2], most = syncs[(int)(syncs.Count*.95f)];
                // Every measured delay with every place the event can have had in its frame.
                var all = new List<float>();
                foreach (float x in syncs) for (int i = 0; i < 16; i++) all.Add(x+dt*(i+.5f)/16);
                all.Sort();
                float mean = all.Average(), slow = all[(int)(all.Count*.95f)];
                Check($"step to first sample in the mixer: {mean:0} ms on average, {slow:0} ms in the worst twentieth ({syncs.Count} steps; the call alone {mid:0.0} and {most:0.0} ms; the way through the sound card is not measured)", mean < 35 && slow < 35);
            }
            else Check($"steps could be timed ({syncs.Count})", false);
            string rest = string.Join(", ", Loops().Select(q => $"{q.Key} {q.Value}"));
            log.AppendLine($"  loops at the end: {rest}; refused voices {string.Join(" ", Enum.GetNames(typeof(Bus)).Select((n, i) => n+" "+Sfx.Refused[i]))}");
            foreach (var p in Sfx.Pool) if (p.GetComponent<Probe>() is Probe q) Destroy(q);
            Game.God = false;
            Gone();
        }

        // ---------------------------------------------------------------- film with sound
        bool rolling, held;
        int pictured, topped;
        /// <summary>One picture and its samples per frame. The engine runs in steps of a thirtieth of a second and renders the sound for exactly that time.</summary>
        IEnumerator FilmCrew()
        {
            const int W = 1280, H = 720;
            int rate = AudioSettings.outputSampleRate, channels = AudioSettings.speakerMode == AudioSpeakerMode.Mono ? 1 : 2;
            var full = new RenderTexture(Screen.width, Screen.height, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
            var small = new RenderTexture(W, H, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
            var x = new Texture2D(W, H, TextureFormat.RGB24, false);
            using var file = new BinaryWriter(File.Create(Path.Combine(outDir, "film.wav")));
            void Head(int bytes)
            {
                file.Seek(0, SeekOrigin.Begin);
                file.Write(Encoding.ASCII.GetBytes("RIFF"));
                file.Write(36+bytes);
                file.Write(Encoding.ASCII.GetBytes("WAVEfmt "));
                file.Write(16);
                file.Write((short)1);
                file.Write((short)channels);
                file.Write(rate);
                file.Write(rate*channels*2);
                file.Write((short)(channels*2));
                file.Write((short)16);
                file.Write(Encoding.ASCII.GetBytes("data"));
                file.Write(bytes);
            }
            Head(0);
            int written = 0;
            Time.captureFramerate = 30;
            AudioRenderer.Start();
            while (rolling)
            {
                yield return new WaitForEndOfFrame();
                int n = AudioRenderer.GetSampleCountForCaptureFrame()*channels;
                using (var b = new NativeArray<float>(n, Allocator.Temp))
                {
                    AudioRenderer.Render(b);
                    for (int i = 0; i < n; i++)
                    {
                        if (held) break;
                        if (Mathf.Abs(b[i]) >= .999f) topped++;
                        file.Write((short)(Mathf.Clamp(b[i], -1, 1)*32767));
                    }
                    if (!held) written += n*2;
                }
                // Between two scenes: the game goes on, nothing is kept.
                if (held) { yield return null; continue; }
                ScreenCapture.CaptureScreenshotIntoRenderTexture(full);
                // The picture comes upside down on Direct3D.
                Graphics.Blit(full, small, new Vector2(1, SystemInfo.graphicsUVStartsAtTop ? -1 : 1), new Vector2(0, SystemInfo.graphicsUVStartsAtTop ? 1 : 0));
                var old = RenderTexture.active;
                RenderTexture.active = small;
                x.ReadPixels(new Rect(0, 0, W, H), 0, 0, false);
                x.Apply(false);
                RenderTexture.active = old;
                File.WriteAllBytes(Path.Combine(outDir, $"film_{pictured++:0000}.jpg"), x.EncodeToJPG(88));
                yield return null;
            }
            AudioRenderer.Stop();
            Time.captureFramerate = 0;
            Head(written);
            full.Release();
            small.Release();
            Destroy(x);
        }

        IEnumerator FilmPart()
        {
            var h = Game.Hero;
            Vector3 a = default, d = default;
            Find((p, v) =>
            {
                a = p;
                d = v;
                return Free(p, p+v*42) && Free(p, p+Quaternion.Euler(0, 90, 0)*v*12) && Free(p, p+Quaternion.Euler(0, -90, 0)*v*12);
            });
            var cuts = new StringBuilder("scene;first picture\n");
            void Scene(string n) => cuts.AppendLine($"{n};{pictured}");
            IEnumerator For(float s) { yield return new WaitForSeconds(s); }
            IEnumerator Go(string n, float s, Vector2 move, string keep = null, string press = null)
            {
                Scene(n);
                Controls.LetGo();
                Controls.AutoMove = move;
                if (keep != null) foreach (var k in keep.Split(',')) Controls.Keep(k, true);
                if (press != null) Controls.Press(press);
                yield return For(s);
            }
            Gone();
            h.Change(Form.Civilian, true);
            yield return Place(a+d*2, d);
            Cam.Pitch = 8;
            yield return Wait(1.5f);
            rolling = true;
            var crew = StartCoroutine(FilmCrew());
            yield return null;
            yield return Go("juno walks", 1.6f, Vector2.up*.35f);
            yield return Go("juno runs", 1.2f, Vector2.up);
            yield return Go("juno sprints", 1, Vector2.up, "boost");
            yield return Go("juno slides", .9f, Vector2.up, "boost,down");
            yield return Go("juno jumps", 1.4f, Vector2.up, null, "jump");
            yield return Go("juno sneaks", 1.6f, Vector2.up, "down");
            Scene("suit up");
            Controls.LetGo();
            h.Change(Form.Suit);
            for (float t = 0; t < 5 && (t < .5f || h.Suit.Busy || h.Busy); t += Time.deltaTime) yield return null;
            h.Teleport(a+d*2+Vector3.up*.1f, Angle(d));
            Cam.Yaw = Angle(d);
            yield return Go("halcyon runs", 1.4f, Vector2.up);
            yield return Go("halcyon dashes", .7f, Vector2.up, null, "dash");
            Scene("guns");
            Controls.LetGo();
            Vector3 at = h.transform.position;
            for (int i = 0; i < 3; i++) { var f = Foe.Spawn<Skitter>(at+d*(13+i)+Vector3.Cross(Vector3.up, d)*(i*4-4), Angle(-d)); f.Awake = true; }
            Foe.Spawn<Lancer>(at+d*20, Angle(-d)).Awake = true;
            for (float t = 0; t < 8 && Foe.All.Any(f => f && f.Alive); t += Time.deltaTime)
            {
                var f = Foe.All.Where(q => q && q.Alive).OrderBy(q => (q.Center-h.Center).sqrMagnitude).First();
                Aim(f.Center);
                Controls.Keep("aim", true);
                Controls.Keep("fire", !Guarding(h, out _));
                Controls.Keep("block", Guarding(h, out bool _));
                yield return null;
            }
            Gone();
            Scene("blade");
            Controls.LetGo();
            var s2 = Squad.Spawn(h.transform.position+d*7, Angle(-d), null, Role.Trooper, Role.Breacher);
            foreach (var m in s2.Members) m.Awake = true;
            for (float t = 0, k = 0; t < 9 && s2.Members.Any(m => m && m.Alive); t += Time.deltaTime)
            {
                var m = s2.Members.Where(q => q && q.Alive).OrderBy(q => (q.Center-h.Center).sqrMagnitude).First();
                float far = Kit.Flat(m.Center-h.Center).magnitude;
                Aim(m.Center);
                bool guard = Guarding(h, out _);
                Controls.Keep("block", guard);
                Controls.AutoMove = far > 2 ? Vector2.up : Vector2.zero;
                if ((k -= Time.deltaTime) < 0 && far < 3.2f && !guard) { k = .42f; Controls.Press("melee"); }
                yield return null;
            }
            Gone();
            // The blade fight may end inside the ring of the gate, and there is no flying in there: cut.
            h.Teleport(a+d*2+Vector3.up*.1f, Angle(d));
            Cam.Yaw = Angle(d);
            Scene("flight");
            Controls.LetGo();
            h.TakeOff();
            yield return For(.8f);
            Cam.Pitch = -24;
            Controls.AutoMove = Vector2.up;
            Controls.Keep("boost", true);
            yield return For(2.6f);
            Controls.Keep("boost", false);
            Cam.Pitch = 4;
            yield return For(1.4f);
            Controls.LetGo();
            yield return For(.8f);
            Scene("dive to the ground");
            Cam.Face(Vector3.down+d*.3f);
            Controls.Keep("down", true);
            Controls.Keep("boost", true);
            for (float t = 0; t < 4 && !h.Grounded; t += Time.deltaTime) yield return null;
            Controls.LetGo();
            yield return For(1);
            rolling = false;
            yield return crew;
            // The boss stands somewhere else: cut.
            Vector3 roof = World.On(Duel.Anchor);
            float yaw = World.Yaw(Duel.Anchor);
            yield return Place(roof+Quaternion.Euler(0, yaw, 0)*Vector3.forward*-10, Quaternion.Euler(0, yaw, 0)*Vector3.forward);
            bool over = false;
            Duel.Begin(roof, yaw, () => over = true);
            yield return Until(() => Postmaster.Now && Postmaster.Now.Awake, 10);
            yield return null;
            Check($"first half of the film: {pictured} pictures", pictured > 600);
            string first = Path.Combine(outDir, "film.wav");
            if (File.Exists(first)) { File.Delete(Path.Combine(outDir, "film_a.wav")); File.Move(first, Path.Combine(outDir, "film_a.wav")); }
            Scene("boss");
            rolling = true;
            crew = StartCoroutine(FilmCrew());
            var bot = new Duelist();
            for (float t = 0; t < 26 && !over && Postmaster.Now; t += Time.deltaTime)
            {
                bot.Play(h, Postmaster.Now);
                yield return null;
            }
            Controls.LetGo();
            rolling = false;
            yield return crew;
            Duel.Cancel();
            File.WriteAllText(Path.Combine(outDir, "cuts.csv"), cuts.ToString());
            Check($"film with sound: {pictured} pictures, {pictured/30f:0} s", pictured > 1500);
            Check($"the sum of all sounds is never cut off ({topped} samples at the top, deepest cut of the ceiling {20*Mathf.Log10(Ceiling.Deepest):0.0} dB)", topped == 0);
        }
        /// <summary>A sign that can be parried is about to end.</summary>
        static bool Guarding(Hero h, out bool near)
        {
            near = false;
            foreach (var s in Telegraph.Live)
                if (s.Def.Parry && s.Span-s.Age < .16f && (s.From-h.Center).magnitude < (s.Def.Kind == Threat.Ranged ? 60 : 9)) near = true;
            return near;
        }
    }
}
#endif
