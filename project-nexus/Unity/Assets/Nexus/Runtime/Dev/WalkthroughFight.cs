#if !NEXUS_SIM
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Measures the fight: how long every attack is announced, what the first pictures of every kind of blow look like, and how fights end for a hero
    /// that can be hurt. Parts: signs, blows, mortal.
    /// </summary>
    public sealed partial class Walkthrough
    {
        static string Num(float v, string f = "0.00") => v.ToString(f, CultureInfo.InvariantCulture);
        static readonly string[] looks = { "white star", "amber eye that closes", "red ring that fills", "red split cross", "violet claw that closes" };
        static readonly string[] cues_ = { "warn_melee", "warn_ranged", "warn_area", "warn_heavy", "warn_grab" };

        // ---------------------------------------------------------------- signs
        /// <summary>Every enemy fights alone against a hero who stands still, until each of its attacks came several times.</summary>
        IEnumerator SignPart()
        {
            var h = Game.Hero;
            Game.God = true;
            Vector3 at = World.On("plaza_center")+new Vector3(0, 0, 34);
            var pictured = new HashSet<string>();
            Game.Profile.Unequip(Slot.Pet);
            Telegraph.Records.Clear();
            Telegraph.Mute.Clear();
            int signs = 0, covered = 0;
            IEnumerator Watch(string who, float max, Func<bool> alive, Func<Vector3> look, Action<float> stand, int times = 3)
            {
                var want = Attacks.All.Where(a => a.Who == who).Select(a => a.Id).ToList();
                int Seen(string id) => Telegraph.Records.Count(r => r.Def.Id == id);
                float t = 0, move = 0;
                while (t < max && alive() && want.Any(id => Seen(id) < times))
                {
                    t += Time.deltaTime;
                    if ((move -= Time.deltaTime) < 0) { move = 7; stand(t); }
                    Aim(look());
                    foreach (var s in Telegraph.Live)
                    {
                        if (!s.Flat && !s.Lane && s.Age > .05f && s.T.position != default)
                        {
                            signs++;
                            if (Physics.Linecast(Cam.Position, s.T.position, 1 << h.gameObject.layer, QueryTriggerInteraction.Ignore)) covered++;
                        }
                        if (s.Age < s.Span*.55f || !pictured.Add(s.Def.Id)) continue;
                        yield return Shot("sign_"+s.Def.Id.Replace('.', '_'));
                        break;
                    }
                    yield return null;
                }
                Controls.LetGo();
                Check($"{who}: every attack is announced ({string.Join(", ", want.Select(id => $"{id.Substring(id.IndexOf('.')+1)} {Seen(id)}x"))}, {t:0} s)", want.All(id => Seen(id) > 0));
                Gone();
                yield return Wait(.8f);
            }
            IEnumerator Alone<T>(string who, float far, float near, float up = 0, Elite kind = Elite.None, float max = 60) where T : Foe
            {
                Gone();
                yield return Place(at, Vector3.forward);
                var f = Foe.Spawn<T>(at+new Vector3(0, up, far), 180);
                f.Awake = true;
                f.Health = f.Max = 90000;
                if (kind != Elite.None) f.Elevate(kind);
                bool close = false;
                yield return Watch(who, max, () => f && f.Alive, () => f.Center, _ =>
                {
                    close = !close;
                    Vector3 p = f.transform.position+Kit.Flat(at-f.transform.position).normalized*(close && _ > .1f ? near : far);
                    if (Kit.Ground(p+Vector3.up*3, out var g, 2, 20)) p = g.point;
                    if (_ > .1f) h.Teleport(p+Vector3.up*.1f, Angle(f.transform.position-p));
                });
            }
            yield return Alone<Skitter>("skitter", 9, 5);
            yield return Alone<Lancer>("lancer", 15, 9);
            yield return Alone<Kite>("kite", 18, 12, 9, Elite.None, 90);
            yield return Alone<Brute>("brute", 17, 5, 0, Elite.None, 90);
            yield return Alone<Warden>("warden", 16, 10);
            yield return Alone<Hornet>("hornet", 18, 12, 6, Elite.None, 90);
            yield return Alone<Trooper>("trooper", 16, 10);
            yield return Alone<Breacher>("breacher", 10, 2.5f, 0, Elite.None, 90);
            yield return Alone<Marksman>("marksman", 30, 22);
            yield return Alone<Engineer>("engineer", 18, 7, 0, Elite.None, 90);
            yield return Alone<CinderTurret>("turret", 16, 10);
            yield return Alone<BrassHound>("hound", 13, 5, 0, Elite.None, 90);
            yield return Alone<FoldWraith>("wraith", 14, 5, 0, Elite.None, 90);
            // ---- elites: the ring of a charged one, the end of a volatile one
            Gone();
            yield return Place(at, Vector3.forward);
            var c = Foe.Spawn<Trooper>(at+Vector3.forward*4, 180);     // stays where it is; a lancer would run away in its charge
            c.Pace = 0;
            c.Awake = true;
            c.Elevate(Elite.Charged);
            c.Health = c.Max = 90000;
            var vol = Foe.Spawn<Skitter>(at+new Vector3(3, 0, 6), 180);
            vol.Pace = 0;
            vol.Elevate(Elite.Volatile);
            yield return Watch("elite", 20, () => true, () => at+Vector3.forward*5+Vector3.up, _ => { if (_ > 6 && vol) vol.Take(new Hit { Damage = 5000, Dir = Vector3.forward, Point = vol.Center }); }, 1);

            // ---- from behind: the arrow at the edge shows what the picture does not
            Gone();
            yield return Place(at, Vector3.forward);
            var b = Foe.Spawn<Trooper>(at+new Vector3(-4, 0, -14), 0);
            b.Awake = true;
            b.Health = b.Max = 90000;
            bool arrow = false, late = true;
            for (float t = 0; t < 25 && !arrow; t += Time.deltaTime)
            {
                Cam.Yaw = 0;
                Cam.Pitch = 6;
                if (Threats.Shown > 0)
                {
                    arrow = true;
                    late = Telegraph.Live.Any(s => s.By == b && s.Span < s.Def.Warn+.1f);
                    yield return Wait(.12f);
                    yield return Shot("sign_behind");
                }
                yield return null;
            }
            Check($"an attack from behind shows an arrow at the edge ({arrow}) and takes a little longer ({!late})", arrow && !late);

            // ---- a crowd: only a few may attack at the same time
            Gone();
            yield return Place(at, Vector3.forward);
            for (int i = 0; i < 9; i++)
            {
                Vector3 p = at+Quaternion.Euler(0, i*40, 0)*Vector3.forward*15;
                Foe f = i%3 == 0 ? (Foe)Foe.Spawn<Skitter>(p, i*40+180) : i%3 == 1 ? Foe.Spawn<Trooper>(p, i*40+180) : Foe.Spawn<Lancer>(p, i*40+180);
                f.Awake = true;
                f.Health = f.Max = 90000;
            }
            int most = 0, slots = Attacks.Slots(Settings.Difficulty, 1);
            for (float t = 0; t < 25; t += Time.deltaTime)
            {
                most = Mathf.Max(most, Foe.Attackers);
                Cam.Yaw += Time.deltaTime*20;
                if (t > 12 && pictured.Add("crowd")) yield return Shot("sign_crowd");
                yield return null;
            }
            Check($"nine enemies around the hero: at most {most} attack at once (allowed {slots})", most > 0 && most <= slots);
            Gone();

            yield return BossSigns(at, Watch);
            Check($"no sign hides behind the hero ({covered} of {signs} pictures)", signs > 200 && covered < signs*.02f);
            SignTable();
            Game.God = false;
        }

        IEnumerator BossSigns(Vector3 at, Func<string, float, Func<bool>, Func<Vector3>, Action<float>, int, IEnumerator> watch)
        {
            var h = Game.Hero;
            // ---- the Postmaster, until he has shown everything or has fallen
            Vector3 roof = World.On(Duel.Anchor);
            float yaw = World.Yaw(Duel.Anchor);
            yield return Place(roof+Quaternion.Euler(0, yaw, 0)*Vector3.forward*-10, Quaternion.Euler(0, yaw, 0)*Vector3.forward);
            bool over = false;
            Duel.Begin(roof, yaw, () => over = true);
            yield return Until(() => Postmaster.Now && Postmaster.Now.Awake, 10);
            var bot = new Duelist();
            float began = Time.time, move = 0;
            int duels = 1;
            IEnumerator Fence()
            {
                while (true)
                {
                    if (over || !Postmaster.Now)
                    {
                        // Which attack comes next is up to him, and now and then he falls before he has shown all eight. Then once more from the start.
                        if (++duels > 3) yield break;
                        Duel.Cancel();
                        yield return Wait(2);
                        h.Change(Form.Suit, true);
                        yield return Place(roof+Quaternion.Euler(0, yaw, 0)*Vector3.forward*-10, Quaternion.Euler(0, yaw, 0)*Vector3.forward);
                        over = false;
                        Duel.Begin(roof, yaw, () => over = true);
                        yield return Until(() => Postmaster.Now && Postmaster.Now.Awake, 10);
                        began = Time.time;
                        continue;
                    }
                    // In the air he may finish what he does there, otherwise the shots bring him down before the dive.
                    bool stand = Time.time-began > 45 && !Telegraph.Records.Any(r => r.Def.Id == "postmaster.lunge");
                    if (stand && Time.time > move)
                    {
                        // The lunge is for somebody who keeps away.
                        move = Time.time+4;
                        Vector3 away = Kit.Flat(roof-Postmaster.Now.transform.position);
                        h.Teleport(roof+(away.magnitude < 1 ? Vector3.forward : away.normalized)*8+Vector3.up*.2f, h.transform.eulerAngles.y);
                    }
                    if (stand || Postmaster.Now.Flier) { Controls.LetGo(); Aim(Postmaster.Now.Center); }
                    else bot.Play(h, Postmaster.Now);
                    yield return null;
                }
            }
            var arm = StartCoroutine(Fence());
            yield return watch("postmaster", 480, () => duels <= 3, () => Postmaster.Now ? Postmaster.Now.Center : roof, _ => { }, 2);
            StopCoroutine(arm);
            Duel.Cancel();
            Gone();
            yield return Wait(1.5f);

            // ---- Mawgrid: phases are pushed on, the attacks are its own
            Vector3 plaza = World.On("plaza_center");
            h.Change(Form.Suit, true);
            yield return Place(plaza+Vector3.back*24, Vector3.forward);
            var b = Mawgrid.Spawn(plaza, 180);
            yield return Until(() => b.Phase >= 1, 8);
            yield return Wait(4);
            string[] ground = { "mawgrid.charge", "mawgrid.bite", "mawgrid.stomp", "mawgrid.tail", "mawgrid.beam" };
            int k = 0;
            float pushed = 0;
            yield return watch("mawgrid", 260, () => b && b.Alive, () => b.Center, t =>
            {
                bool walked = ground.All(id => Telegraph.Records.Any(r => r.Def.Id == id));
                if (b.Phase == 1 && (walked || t > 110)) foreach (var n in b.Nodes.ToArray()) for (int i = 0; i < 400 && n.Alive; i++) n.Take(new Hit { Damage = 9000, FromHero = true, Dir = Vector3.up, Point = n.Center });
                else if (b.Phase == 2 && (pushed += 7) > 30) typeof(Mawgrid).GetMethod("Damage", BindingFlags.NonPublic | BindingFlags.Instance).Invoke(b, new object[] { 99999f, default(Hit) });
                if (b.Phase == 3) return;
                float[] angles = { 0, 20, 180, 150 }, far = { 33, 11, 13, 9 };
                Vector3 p = b.transform.position+Quaternion.Euler(0, b.transform.eulerAngles.y+angles[k%4], 0)*Vector3.forward*far[k%4];
                k++;
                if (Kit.Ground(p+Vector3.up*3, out var g, 2, 20)) p = g.point;
                h.Teleport(p+Vector3.up*.1f, Angle(b.transform.position-p));
            }, 1);
            if (b) Destroy(b.gameObject);
            Game.Music();
            yield return Wait(1);
        }

        void SignTable()
        {
            var t = new StringBuilder("attack;kind;sign;sound;times;planned s;shortest s;mean s;least fair s;damage;flies m/s;reach m;can be parried;can be blocked\n");
            var bad = new List<string>();
            // A picture of more than 50 ms is the machine and not the game. Those are counted and named, not judged.
            int hitches = Telegraph.Records.Count(x => x.Hitch > .05f);
            log.AppendLine($"  {Telegraph.Records.Count} announced attacks, {hitches} of them while the machine stuttered: not judged");
            foreach (var a in Attacks.All)
            {
                var r = Telegraph.Records.Where(x => x.Def.Id == a.Id && x.Hitch <= .05f).Select(x => x.Waited).ToList();
                float least = Attacks.Least(a);
                t.AppendLine(string.Join(";", a.Id, a.Kind, looks[(int)a.Kind], cues_[(int)a.Kind], Telegraph.Records.Count(x => x.Def.Id == a.Id), Num(a.Warn), r.Count > 0 ? Num(r.Min()) : "-", r.Count > 0 ? Num(r.Average()) : "-", Num(least), Num(a.Damage, "0"), Num(a.Speed, "0"), Num(a.Radius, "0.0"), a.Parry ? "yes" : "no", a.Block ? "yes" : "no"));
                // Planned longer than it was: the thing met something on its way, or Gone() of this very test took it out of the air. The latter is no mistake of the game.
                if (r.Count > 0 && r.Min() < least-.034f) bad.Add($"{a.Id} {r.Min():0.00} of {least:0.00}, planned {Telegraph.Records.Where(x => x.Def.Id == a.Id && x.Hitch <= .05f).OrderBy(x => x.Waited).First().Planned:0.00}");
            }
            Table("attacks", t);
            var open = Attacks.All.Where(a => Telegraph.Records.Any(x => x.Def.Id == a.Id) && !Telegraph.Records.Any(x => x.Def.Id == a.Id && x.Hitch <= .05f)).Select(a => a.Id).ToList();
            if (open.Count > 0) log.AppendLine("  seen only while the machine stuttered: "+string.Join(", ", open));
            Check($"every announced attack gives a fair warning ({(bad.Count == 0 ? "all" : string.Join(", ", bad))})", bad.Count == 0);
            Check($"no attack came without a sign ({(Telegraph.Mute.Count == 0 ? "none" : string.Join(", ", Telegraph.Mute.GroupBy(x => x).Select(g => g.Key+" "+g.Count()+"x")))})", Telegraph.Mute.Count == 0);
        }

        // ---------------------------------------------------------------- blows, picture by picture
        /// <summary>The next n pictures of the game as files, one sixtieth of a second apart.</summary>
        IEnumerator BlowStrip(string name, int n, int every = 1)
        {
            for (int i = 0; i < n*every; i++)
            {
                yield return new WaitForEndOfFrame();
                if (i%every == 0)
                {
                    var x = ScreenCapture.CaptureScreenshotAsTexture();
                    File.WriteAllBytes(Path.Combine(outDir, $"blow_{name}_{i/every:00}.jpg"), x.EncodeToJPG(88));
                    Destroy(x);
                }
                yield return null;
            }
        }
        IEnumerator BlowPart()
        {
            var h = Game.Hero;
            Vector3 at = World.On("plaza_center")+new Vector3(0, 0, 34);
            Game.God = true;
            Game.Profile.Unequip(Slot.Pet);     // the moth hits the same enemy and would mix with the blow that is looked at
            var graded = new List<string>();
            IEnumerator One<T>(string name, Blow want, float far, Func<T, Hit> hit, float health = 4000, int n = 8, Action<T> before = null) where T : Foe
            {
                Gone();
                h.Change(Form.Suit, true);
                yield return Place(at, Vector3.forward);
                var f = Dummy<T>(at+Vector3.forward*far, health);
                before?.Invoke(f);
                yield return Wait(.7f);
                Aim(f.Center);
                Controls.Keep("aim", far > 4);
                yield return Wait(1);       // the squares of its arrival are gone, a shield is up
                var x = hit(f);
                x.FromHero = true;
                if (x.Dir == default) x.Dir = (f.Center-h.Center).normalized;
                if (x.Point == default) x.Point = f.Center-x.Dir*f.Radius;
                x.Normal = -x.Dir;
                Time.captureFramerate = 60;
                yield return null;
                // Whoever has vanished for a moment cannot be hit, and what was read then was the blow before.
                bool landed = f.Take(x);
                for (float w = 0; !landed && f && w < 4; w += Time.deltaTime)
                {
                    yield return null;
                    x.Point = f.Center-x.Dir*f.Radius;
                    landed = f.Take(x);
                }
                var got = Impact.Last;
                graded.Add($"{name} {got}, pause {Impact.Held*1000:0} ms");
                yield return BlowStrip(name, n);
                Time.captureFramerate = 0;
                Controls.LetGo();
                Check($"{name}: {want} (was {got}{(landed ? "" : ", but nothing landed")})", landed && got == want);
            }
            yield return One<Lancer>("gun_light", Blow.Light, 7, f => new Hit { Damage = 14, Stagger = 6, Kind = Element.Kinetic, Via = Source.Gun });
            yield return One<Lancer>("gun_weakspot", Blow.Critical, 7, f => new Hit { Damage = 40, Stagger = 10, Kind = Element.Kinetic, Via = Source.Gun, Crit = true });
            yield return One<Trooper>("gun_person", Blow.Light, 7, f => new Hit { Damage = 14, Stagger = 6, Kind = Element.Kinetic, Via = Source.Gun });
            yield return One<Lancer>("blade_medium", Blow.Medium, 2.2f, f => new Hit { Damage = 60, Stagger = 30, Push = 4, Kind = Element.Blade });
            yield return One<Lancer>("blade_heavy", Blow.Heavy, 2.2f, f => new Hit { Damage = 160, Stagger = 90, Push = 12, Kind = Element.Blade, Heavy = true });
            yield return One<Skitter>("kill", Blow.Kill, 2.4f, f => new Hit { Damage = 400, Stagger = 60, Push = 9, Kind = Element.Blade }, 90, 12);
            yield return One<Trooper>("kill_person", Blow.Kill, 2.4f, f => new Hit { Damage = 400, Stagger = 60, Push = 9, Kind = Element.Blade }, 90, 12);
            yield return One<Breacher>("shield", Blow.Shield, 5, f => new Hit { Damage = 14, Stagger = 6, Kind = Element.Kinetic, Via = Source.Gun });
            yield return One<Brute>("shield_arm", Blow.Shield, 6, f => new Hit { Damage = 14, Stagger = 6, Kind = Element.Kinetic, Via = Source.Gun });
            yield return One<Lancer>("armour", Blow.Armour, 6, f => new Hit { Damage = 14, Stagger = 6, Kind = Element.Kinetic, Via = Source.Gun }, before: f => f.Elevate(Elite.Plated));
            yield return One<FoldWraith>("immune", Blow.Immune, 6, f => new Hit { Damage = 14, Stagger = 6, Kind = Element.Kinetic, Via = Source.Gun });
            foreach (Element e in (Element[])Enum.GetValues(typeof(Element)))
                if (e != Element.Kinetic && e != Element.Impact && e != Element.Blade) yield return One<Lancer>("power_"+e.ToString().ToLower(), Blow.Medium, 6, f => new Hit { Damage = 60, Stagger = 30, Push = 4, Kind = e, Via = Source.Power }, 4000, 6);

            // ---- the same heavy blow against different weights, seen from the side: who gives way, how far, and in which direction
            var way = new Dictionary<string, float>();
            IEnumerator Shove<T>(string name, float from) where T : Foe
            {
                Gone();
                yield return Place(at-Vector3.forward*3, Vector3.forward);
                var f = Dummy<T>(at+Vector3.forward*6, 9000);
                yield return Wait(1.7f);
                Vector3 dir = Vector3.right*from, a = f.transform.position, eye = a+new Vector3(from*1.5f, 1.9f, -7.5f), look = a+new Vector3(from*1.5f, 1.1f, 0);
                f.transform.rotation = Quaternion.LookRotation(dir);        // from behind, so that no shield is in between
                Cam.Direct(null, new Cam.Shot { A = eye, B = eye, LookA = look, LookB = look, Time = 2.4f, FovA = 50, FovB = 50 });
                yield return Wait(.3f);
                f.transform.rotation = Quaternion.LookRotation(dir);
                a = f.transform.position;
                Time.captureFramerate = 60;
                yield return null;
                f.Take(new Hit { Damage = 160, Stagger = 90, Push = 12, Heavy = true, Kind = Element.Blade, FromHero = true, Dir = dir, Point = f.Center-dir*f.Radius, Normal = -dir });
                // the way of the blow alone: half a second later the enemy walks or charges again, and that is its own way
                IEnumerator Gave() { yield return new WaitForSeconds(.4f); if (f) way[name] = Vector3.Dot(Kit.Flat(f.transform.position-a), dir); }
                StartCoroutine(Gave());
                yield return BlowStrip("shove_"+name, 12, 4);
                Time.captureFramerate = 0;
                Vector3 went = Kit.Flat(f.transform.position-a);
                graded.Add($"shove {name}: {way[name]:0.00} m from the blow, {Vector3.Dot(went, dir):0.00} m along and {Mathf.Abs(went.z):0.00} m aside at the end of the pictures, weight {f.Weight}");
                yield return Until(() => !Cam.Directing, 4);
            }
            yield return Shove<Skitter>("skitter", 1);
            yield return Shove<Lancer>("lancer", 1);
            yield return Shove<Lancer>("lancer_back", -1);
            yield return Shove<Trooper>("trooper", 1);
            yield return Shove<Brute>("brute", 1);
            Check("a heavy blow moves everybody away from it: "+string.Join(", ", way.Select(p => $"{p.Key} {p.Value:0.0} m")), way.Where(p => p.Key != "brute").All(p => p.Value > .5f) && way["brute"] > 0);
            Check("light ones fly further than heavy ones", way["skitter"] > way["lancer"] && way["lancer"] > way["brute"]);

            // ---- fast fire: one figure that grows beside the enemy, and none when they are switched off
            Gone();
            yield return Place(at, Vector3.forward);
            var many = Dummy<Lancer>(at+Vector3.forward*7, 9000);
            yield return Wait(1.7f);
            Aim(many.Center);
            IEnumerator Burst(int n) { for (int i = 0; i < n; i++) { many.Take(new Hit { Damage = 14, Stagger = 2, Kind = Element.Kinetic, Via = Source.Gun, FromHero = true, Dir = Vector3.forward, Point = many.Center-Vector3.forward*many.Radius, Normal = Vector3.back }); yield return new WaitForSeconds(.07f); } }
            yield return Burst(10);
            int figures = DamageNumbers.Shown;
            float sum = DamageNumbers.Largest;
            yield return Shot("numbers");
            Check($"ten fast hits make one figure ({figures} on screen, it says {sum:0} of 140)", figures == 1 && Mathf.Abs(sum-140) < 2);
            yield return Wait(1.2f);
            bool shown = Settings.Numbers;
            Settings.Numbers = false;
            yield return Burst(3);
            Check($"figures can be switched off ({DamageNumbers.Shown} on screen)", DamageNumbers.Shown == 0);
            Settings.Numbers = shown;

            // ---- real swings: the picture of contact belongs to the motion
            Gone();
            yield return Place(at, Vector3.forward);
            var d = Dummy<Lancer>(at+Vector3.forward*2.1f, 9000);
            yield return Wait(.4f);
            for (int i = 0; i < 3; i++)
            {
                Aim(d.Center);
                Controls.Press("melee");
                Time.captureFramerate = 60;
                yield return BlowStrip("swing"+(i+1), 10, 3);
                Time.captureFramerate = 0;
            }

            // ---- the hero is hit
            Game.God = false;
            IEnumerator Me(string name, Blow want, float raise, Action<Hero> before, string attack, float damage, Form form = Form.Suit, int n = 8, Action<Hero> late = null)
            {
                Gone();
                yield return Until(() => !h.Dead, 12);
                h.Change(form, true);
                yield return Place(at, Vector3.forward);
                h.Health = h.MaxHealth;
                h.Shield = h.MaxShield;
                h.Energy = h.MaxEnergy;
                before?.Invoke(h);
                var f = Dummy<Lancer>(at+Vector3.forward*2.6f, 9000);
                yield return Wait(1);
                h.Invulnerable = 0;
                if (raise > 0) { Controls.Keep("block", true); yield return new WaitForSeconds(raise); }
                late?.Invoke(h);
                Time.captureFramerate = 60;
                yield return null;
                var a = attack == null ? null : Attacks.Get(attack);
                h.Take(new Hit { Damage = damage, Dir = Vector3.back, Push = 5, Kind = a?.Element ?? Element.Impact, Point = h.Center+Vector3.forward*.5f, From = f, Attack = a });
                bool ok = Impact.Last == want;
                var was = Impact.Last;
                yield return BlowStrip("me_"+name, n);
                Time.captureFramerate = 0;
                Controls.LetGo();
                Check($"hero, {name}: {want} (was {was})", ok);
                yield return Wait(.4f);
            }
            yield return Me("parried", Blow.Parried, .06f, null, "lancer.charge", 26);
            yield return Me("blocked", Blow.Blocked, .7f, null, "lancer.charge", 26);
            yield return Me("ring_in_parry_window", Blow.Blocked, .06f, null, "brute.slam", 32);
            yield return Me("guard_broken", Blow.Broken, .7f, null, "mawgrid.tail", 28);
            yield return Me("guard_empty", Blow.Broken, .7f, null, "lancer.charge", 26, Form.Suit, 8, x => x.Energy = 3);
            yield return Me("shield_holds", Blow.Medium, 0, null, "lancer.charge", 26);
            yield return Me("shield_gone", Blow.Medium, 0, x => x.Shield = 6, "lancer.charge", 26);
            yield return Me("body", Blow.Medium, 0, null, "lancer.charge", 26, Form.Civilian);
            yield return Me("downed", Blow.Kill, 0, x => { x.Shield = 0; x.Health = 5; }, "lancer.charge", 40, Form.Suit, 12);
            yield return Until(() => !h.Dead, 12);
            Time.captureFramerate = 60;
            yield return BlowStrip("me_revived", 12, 2);
            Time.captureFramerate = 0;
            Debug.Log("BLOWS "+string.Join("; ", graded));
            Gone();
            h.Change(Form.Suit, true);
        }

        // ---------------------------------------------------------------- fights that can be lost
        IEnumerator MortalPart()
        {
            var h = Game.Hero;
            Game.God = false;
            Vector3 at = World.On("plaza_center")+new Vector3(0, 0, 34);
            var fights = new (string name, Action spawn)[]
            {
                ("pixel creatures", () => { Up<Skitter>(-5, 16); Up<Skitter>(0, 18); Up<Skitter>(5, 16); Up<Lancer>(-8, 22); Up<Lancer>(8, 22); Up<Kite>(0, 22, 8); Up<Brute>(3, 26); }),
                ("squad", () => { var s = Squad.Spawn(at+Vector3.forward*20, 180, null, Role.Trooper, Role.Trooper, Role.Breacher, Role.Engineer, Role.Marksman); foreach (var m in s.Members) m.Awake = true; }),
                ("everybody at once, hard", () => { Settings.Difficulty = 2; Up<Skitter>(-5, 14); Up<Skitter>(5, 14); Up<Lancer>(-9, 20); Up<Lancer>(9, 20); Up<Brute>(0, 26); Up<Kite>(-6, 20, 8); Up<Warden>(-14, 22); Up<Hornet>(8, 20, 6); Up<BrassHound>(0, 18); var s = Squad.Spawn(at+new Vector3(4, 0, 24), 180, null, Role.Trooper, Role.Breacher, Role.Marksman); foreach (var m in s.Members) m.Awake = true; }),
                ("machines and beasts", () => { Up<Warden>(-8, 20); Up<Hornet>(6, 20, 6); Up<BrassHound>(0, 24); Up<FoldWraith>(10, 24); }),
            };
            void Up<T>(float x, float z, float y = 0) where T : Foe
            {
                Vector3 p = at+new Vector3(x, y, z);
                if (y == 0 && Kit.Ground(p, out var g, 4, 8)) p = g.point;
                Foe.Spawn<T>(p, 180).Awake = true;
            }
            var by = new Dictionary<string, float>();
            int parried = 0, blocked = 0, broken = 0, won = 0;
            void Felt(AttackDef a, Blow b, float lost)
            {
                if (b == Blow.Parried) parried++;
                else if (b == Blow.Blocked) blocked++;
                else if (b == Blow.Broken) broken++;
                string id = a?.Id ?? "without a name";
                by[id] = (by.TryGetValue(id, out float v) ? v : 0)+lost;
            }
            Impact.Suffered += Felt;
            int normal = Settings.Difficulty;
            Game.Profile.Unequip(Slot.Pet);
            var lines = new List<string>();
            foreach (var (name, spawn) in fights)
            {
                Gone();
                yield return Until(() => !h.Dead, 12);
                h.Change(Form.Suit, true);
                yield return Place(at, Vector3.forward);
                h.Health = h.MaxHealth;
                h.Shield = h.MaxShield;
                h.Energy = h.MaxEnergy;
                spawn();
                int start = Foe.All.Count, falls = 0, most = 0;
                float t = 0, low = 1, k = 0;
                bool down = false;
                int key = 0;
                string[] keys = { "skill1", "melee", "skill2", "grenade" };
                var read = new HashSet<Telegraph.Sign>();
                var plan = new Dictionary<Telegraph.Sign, bool>();
                while (Foe.All.Count(f => f && f.Alive) > 0 && t < 200)
                {
                    float dt = Time.deltaTime;
                    t += dt;
                    if (h.Dead != down) { down = h.Dead; if (down) { falls++; Controls.LetGo(); } }
                    most = Mathf.Max(most, Foe.Attackers);
                    if (h.Dead) { yield return null; continue; }
                    low = Mathf.Min(low, (h.Health+h.Shield)/(h.MaxHealth+h.MaxShield));
                    var foe = Foe.All.Where(f => f && f.Alive).OrderBy(f => (f.Center-h.Center).sqrMagnitude).FirstOrDefault();
                    if (!foe) { yield return null; continue; }
                    float far = (foe.Center-h.Center).magnitude;
                    Aim(foe.Center);
                    // A player of middling skill: reads the signs, misses every third one, answers late in the sign.
                    bool guard = false;
                    foreach (var s in Telegraph.Live)
                    {
                        if (!plan.TryGetValue(s, out bool good) || s.Age < dt*2) plan[s] = good = Kit.Chance(.66f);
                        if (!good || s.Span-s.Age > .16f || s.Struck && s.Age > s.Span) continue;
                        bool near = s.Flat ? Kit.Flat(s.Place-h.transform.position).magnitude < s.Size*.5f+.5f : (s.From-h.Center).magnitude < (s.Def.Kind == Threat.Ranged ? 60 : 9);
                        if (!near) continue;
                        if (s.Def.Parry) guard = true;
                        else if (h.Energy > 20) Controls.Press("dash");
                    }
                    Controls.Keep("block", guard);
                    Controls.Keep("fire", !guard);
                    Controls.AutoMove = new Vector2(Mathf.Sin(t*1.1f) > 0 ? 1 : -1, far > 16 ? .8f : far < 6 ? -.7f : 0);
                    if ((k -= dt) < 0 && !guard)
                    {
                        k = 1.9f;
                        Controls.Press(h.Health < h.MaxHealth*.45f ? "heal" : keys[key++%keys.Length]);
                    }
                    if (t > 6 && read.Count == 0 && Telegraph.Live.Count > 0) { read.Add(Telegraph.Live[0]); yield return Shot("mortal_"+name.Split(' ')[0]); }
                    yield return null;
                }
                Controls.LetGo();
                int left = Foe.All.Count(f => f && f.Alive);
                if (left == 0) won++;
                Settings.Difficulty = normal;
                lines.Add($"{name}: {start} enemies, {left} left after {t:0} s, {falls} defeats, lowest {low*100:0} %, at most {most} attackers");
                yield return Wait(1);
            }
            Impact.Suffered -= Felt;
            Gone();
            foreach (var l in lines) Debug.Log("MORTAL "+l);
            var table = new StringBuilder("attack;damage taken\n");
            foreach (var q in by.OrderByDescending(q => q.Value)) table.AppendLine($"{q.Key};{Num(q.Value, "0")}");
            Table("mortal", table);
            Check($"a hero that can be hurt wins {won} of {fights.Length} fights: {string.Join("; ", lines)}", won >= 2);
            Check($"the hero was hurt ({by.Values.Sum():0}), parried {parried}, blocked {blocked}, guard broken {broken}", by.Values.Sum() > 20 && parried+blocked > 0);
            float nameless = by.TryGetValue("without a name", out float u) ? u : 0;
            Check($"nearly all damage belongs to an announced attack ({nameless:0} of {by.Values.Sum():0} does not)", nameless <= by.Values.Sum()*.1f);
        }
    }
}
#endif
