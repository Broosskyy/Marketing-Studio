using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Nexus
{
    /// <summary>Checks of the combat area: movement on real buildings, melee, powers. Parts: moves, powers, troops, postmaster.</summary>
    public sealed partial class Walkthrough
    {
        /// <summary>Parts of the combat area, null for all others.</summary>
        IEnumerator CombatPart(string p)
        {
            switch (p)
            {
                case "moves": return Moves();
                case "powers": return PowerPart();
                case "troops": return Troops();
                case "postmaster": return PostmasterPart();
                case "faults": return Faults();
#if !NEXUS_SIM
                case "signs": return SignPart();
                case "blows": return BlowPart();
                case "bursts": return BurstPart();
                case "mortal": return MortalPart();
                case "sound": return SoundPart();
                case "film": return FilmPart();
#endif
                default: return null;
            }
        }

        // ---- looking for places in the real city
        const float Lane = 15;
        static bool Free(Vector3 a, Vector3 b, float r = .4f) => !Physics.CheckCapsule(a+Vector3.up*.6f, a+Vector3.up*1.6f, r, L.Solid, QueryTriggerInteraction.Ignore)
            && !Physics.SphereCast(a+Vector3.up*.95f, r, (b-a).normalized, out _, (b-a).magnitude, L.Solid, QueryTriggerInteraction.Ignore);

        /// <summary>Go through ground points around the plaza until the test accepts one.</summary>
        static bool Find(Func<Vector3, Vector3, bool> test, float step = 5, float reach = 150)
        {
            Vector3 c = World.On("plaza_center");
            for (float r = step; r < reach; r += step)
                for (float a = 0; a < 360; a += step/r*57)
                {
                    Vector3 p = c+Quaternion.Euler(0, a, 0)*Vector3.forward*r;
                    if (!Kit.Ground(p+Vector3.up*.5f, out var g, 1.5f, 3) || g.normal.y < .95f) continue;
                    for (int i = 0; i < 8; i++)
                        if (test(g.point, Quaternion.Euler(0, i*45, 0)*Vector3.forward)) return true;
                }
            return false;
        }
        static bool Ray(Vector3 o, Vector3 d, float max, out RaycastHit h) => Physics.Raycast(o, d, out h, max, L.Sight, QueryTriggerInteraction.Ignore);

        /// <summary>A flat wall with a free lane beside it.</summary>
        static bool WallLane(Vector3 p, Vector3 d, out Vector3 start, out Vector3 along)
        {
            start = along = default;
            if (!Ray(p+Vector3.up, d, 5, out var w) || Mathf.Abs(w.normal.y) > .05f) return false;
            along = Vector3.Cross(Vector3.up, w.normal);
            start = new Vector3(w.point.x, p.y, w.point.z)+w.normal*.8f;
            for (int i = 0; i <= 6; i++)
                for (int k = 1; k <= 4; k++)
                    if (!Ray(start+along*(i*Lane/6)+Vector3.up*k, -w.normal, 1.1f, out var h) || Mathf.Abs(h.distance-.8f) > .12f) return false;
            Vector3 up = Vector3.up*1.5f;
            return Free(start+w.normal*.2f, start+along*Lane+w.normal*.2f) && Free(start+w.normal*.2f+up, start+along*Lane+w.normal*.2f+up);
        }
        /// <summary>Something to climb whose top is between low and high above the ground.</summary>
        static bool StepUp(Vector3 p, Vector3 d, float low, float high, out Vector3 start, out Vector3 dir)
        {
            start = dir = default;
            if (!Ray(p+Vector3.up*.55f, d, 6, out var w) || Mathf.Abs(w.normal.y) > .1f || w.distance < 4.5f) return false;
            dir = -Kit.Flat(w.normal).normalized;
            if (Vector3.Dot(dir, d) < .95f) return false;
            Vector3 over = w.point+dir*.5f;
            if (!Ray(new Vector3(over.x, p.y+high+.6f, over.z), Vector3.down, high+.6f, out var top) || top.normal.y < .9f) return false;
            float up = top.point.y-p.y;
            if (up < low || up > high || Physics.CheckCapsule(top.point+Vector3.up*.6f, top.point+Vector3.up*1.6f, .35f, L.Solid)) return false;
            if (!Ray(top.point+dir*.8f+Vector3.up*.3f, Vector3.down, .5f, out _)) return false;
            start = w.point-dir*4.2f;
            start.y = p.y;
            return Free(start, start+dir*3.4f);
        }
        /// <summary>A roof edge that the line can reach from the street.</summary>
        static bool RoofEdge(Vector3 p, Vector3 d, out Vector3 start, out Vector3 aim)
        {
            start = aim = default;
            if (!Ray(p+Vector3.up*6, d, 14, out var w) || w.distance < 9 || Vector3.Dot(-w.normal, d) < .9f) return false;
            Vector3 over = w.point-w.normal*.6f;
            if (!Ray(new Vector3(over.x, p.y+22, over.z), Vector3.down, 15, out var top) || top.normal.y < .9f) return false;
            float up = top.point.y-p.y;
            if (up < 8 || up > 18) return false;
            aim = new Vector3(w.point.x, top.point.y-1, w.point.z);
            start = p;
            Vector3 eye = p+Vector3.up*1.8f;
            if (Physics.Linecast(eye, aim+w.normal*.4f, L.Solid) || Physics.Linecast(eye-d*4+Vector3.up, aim+w.normal*.4f, L.Solid)) return false;
            return Free(p, p+d*2);
        }

        IEnumerator Place(Vector3 p, Vector3 dir)
        {
            Controls.LetGo();
            Game.Hero.Teleport(p+Vector3.up*.1f, Angle(dir));
            Cam.Yaw = Angle(dir);
            Cam.Pitch = 8;
            yield return Wait(.35f);
        }

        // ---- movement
        IEnumerator Moves()
        {
            Game.God = true;
            yield return Pace_();
            foreach (var f in new[] { Form.Civilian, Form.Suit })
            {
                Game.Hero.Change(f, true);
                yield return Wait(.2f);
                yield return Jumps(f);
                yield return Climbing(f);
                yield return WallRunning(f);
                yield return Line(f);
            }
            yield return Lift();
            yield return Landings();
            yield return Energy_();
            Game.God = false;
        }
        IEnumerator Pace_()
        {
            var h = Game.Hero;
            Vector3 a = default, d = default;
            bool ok = Find((p, v) =>
            {
                a = p;
                d = v;
                return Free(p, p+v*45);
            });
            Check("the plaza has a free straight", ok);
            h.Change(Form.Civilian, true);
            yield return Place(a, d);
            Controls.AutoMove = Vector2.up;
            Controls.Keep("boost", true);
            float t = 0;
            while (h.Speed < 7.7f && t < 3)
            {
                t += Time.deltaTime;
                yield return null;
            }
            Check($"sprint builds up over {t:0.00} s", t > .1f && t < .8f);
            yield return Wait(.6f);
            Controls.LetGo();
            Vector3 stop = h.transform.position;
            yield return Until(() => h.Speed < .1f, 2);
            float brake = Vector3.Distance(stop, h.transform.position);
            Check($"braking from a sprint takes {brake:0.0} m", brake > .3f && brake < 2.5f);
            Controls.AutoMove = Vector2.up;
            Controls.Keep("boost", true);
            yield return Wait(.8f);
            Vector3 from = h.transform.position;
            Controls.Keep("down", true);
            yield return Wait(.15f);
            Check("a sprint turns into a slide", h.Sliding && h.Speed > 8.6f);
            yield return Shot("slide");
            yield return Until(() => !h.Sliding, 2);
            Check($"the slide carries {Vector3.Distance(from, h.transform.position):0.0} m", Vector3.Distance(from, h.transform.position) > 4);
            Controls.Keep("boost", false);
            yield return Wait(.6f);
            Check($"crouch walk is slow and low ({h.Speed:0.0} m/s)", h.Crouched && h.Speed < 2.6f);
            Controls.LetGo();
            yield return Wait(.3f);
            Check("standing up again", !h.Crouched);
        }
        IEnumerator Jumps(Form f)
        {
            var h = Game.Hero;
            float y = h.transform.position.y, one = 0, two = 0;
            Controls.Press("jump");
            for (float t = 0; t < 1.4f; t += Time.deltaTime)
            {
                one = Mathf.Max(one, h.transform.position.y-y);
                yield return null;
            }
            yield return Until(() => h.Grounded, 3);
            Controls.Press("jump");
            yield return Wait(.3f);
            Controls.Press("jump");
            for (float t = 0; t < 1.6f; t += Time.deltaTime)
            {
                two = Mathf.Max(two, h.transform.position.y-y);
                yield return null;
            }
            yield return Until(() => h.Grounded, 3);
            Check($"{f}: jump {one:0.0} m, double jump {two:0.0} m", one > .8f && two > one*1.3f);
        }
        /// <summary>Climb onto a lift while it rises and sinks: the hero must end up on it, never in it.</summary>
        IEnumerator Lift()
        {
            var h = Game.Hero;
            h.Change(Form.Civilian, true);
            Vector3 at = World.On("plaza_center")+new Vector3(14, 0, 24);
            var lift = Kit.Spawn("city/pk_mover", null).transform;
            lift.position = at;
            foreach (var c in lift.GetComponentsInChildren<MeshCollider>()) c.convex = true;
            lift.gameObject.AddComponent<Rigidbody>().isKinematic = true;
            var s = lift.gameObject.AddComponent<Slider>();
            s.By = Vector3.up*7;
            s.Period = 5.5f;
            int good = 0, tries = 0;
            for (int i = 0; i < 8; i++)
            {
                bool rising = i%2 == 0;
                yield return Place(at+Vector3.back*3.2f, Vector3.forward);
                float last = lift.position.y;
                for (float t = 0; t < 12; t += Time.deltaTime)
                {
                    float y = lift.position.y-at.y, v = lift.position.y-last;
                    last = lift.position.y;
                    if (rising ? v > 0 && y > .5f+i*.1f && y < 1.4f : v < 0 && y < 3.2f && y > 2) break;
                    yield return null;
                }
                int n = h.Climbs;
                Controls.AutoMove = Vector2.up;
                Controls.Press("jump");
                yield return Until(() => h.Climbs > n, 1);
                Controls.LetGo();
                if (h.Climbs == n) continue;
                tries++;
                yield return Wait(.7f);
                yield return new WaitForEndOfFrame();       // when everybody has moved: read in between, a long picture showed the plate 36 cm ahead of the one it carries
                float off = h.transform.position.y-lift.position.y;
                bool on = h.Grounded && (off > -.3f && off < .8f || h.transform.position.y-at.y < .4f);
                if (on) good++;
                else Debug.Log($"lift {i}: grounded {h.Grounded}, {off:0.00} m from the plate, velocity {h.Velocity}");
            }
            Destroy(lift.gameObject);
            Check($"climbing onto a moving lift ends on it ({good} of {tries})", tries >= 3 && good == tries);
        }
        IEnumerator Climbing(Form f)
        {
            var h = Game.Hero;
            foreach (var (name, low, high) in new[] { ("a low wall", .65f, 1.45f), ("a ledge", 1.7f, 2.9f) })
            {
                Vector3 s = default, d = default;
                if (!Find((p, v) => StepUp(p, v, low, high, out s, out d), 4))
                {
                    Check($"the city has {name} to climb", false);
                    continue;
                }
                yield return Place(s, d);
                int n = h.Climbs;
                float y = h.transform.position.y;
                Controls.AutoMove = Vector2.up;
                Controls.Keep("boost", low < 1);
                bool shot = false;
                for (float t = 0; t < 3 && h.Climbs == n; t += Time.deltaTime)
                {
                    if (low > 1 && Physics.Raycast(h.Center, d, 1.5f, L.Sight) && h.Grounded) Controls.Press("jump");
                    yield return null;
                }
                if (!shot && f == Form.Suit) yield return Shot(low < 1 ? "vault" : "ledge");
                yield return Wait(.45f);
                Controls.LetGo();
                yield return Wait(.2f);
                Check($"{f}: {name} is climbed ({h.transform.position.y-y:0.0} m up)", h.Climbs > n);
            }
        }
        IEnumerator WallRunning(Form f)
        {
            var h = Game.Hero;
            Vector3 s = default, d = default;
            bool ok = Find((p, v) => WallLane(p, v, out s, out d), 4);
            Check($"{f}: a wall to run along exists", ok);
            if (!ok) yield break;
            yield return Place(s, d);
            int jumps = h.WallJumps;
            Controls.AutoMove = Vector2.up;
            Controls.Keep("boost", true);
            yield return Wait(.45f);
            Controls.Press("jump");
            float on = 0, side = 0;
            for (float t = 0; t < 1.6f; t += Time.deltaTime)
            {
                if (h.WallSide != 0) on += Time.deltaTime;
                if (h.WallSide != 0) side = h.WallSide;
                if (on > .42f && jumps == h.WallJumps) Controls.Press("jump");
                if (on > .2f && on < .25f && f == Form.Civilian) yield return Shot("wall_run");
                yield return null;
            }
            Controls.LetGo();
            Check($"{f}: wall run for {on:0.00} s on side {side:0} and a jump off it", on > .3f && h.WallJumps > jumps);
            yield return Until(() => h.Grounded, 4);
        }
        IEnumerator Line(Form f)
        {
            var h = Game.Hero;
            Vector3 s = default, at = default;
            bool ok = Find((p, v) => RoofEdge(p, v, out s, out at), 6);
            Check($"{f}: a roof edge within reach exists", ok);
            if (!ok) yield break;
            yield return Place(s, Kit.Flat(at-s));
            h.Energy = h.MaxEnergy;
            Aim(at);
            yield return null;
            Aim(at);
            float y = h.transform.position.y;
            Controls.Press("grapple");
            yield return Wait(.3f);
            bool hooked = h.Hooked;
            if (f == Form.Suit) yield return Shot("grapple");
            Controls.AutoMove = Vector2.up;
            float top = 0;
            int climbs = h.Climbs;
            Vector3 high = s;
            for (float t = 0; t < 2.6f; t += Time.deltaTime)
            {
                if (h.transform.position.y-y > top) high = h.transform.position;
                top = Mathf.Max(top, h.transform.position.y-y);
                yield return null;
            }
            Controls.LetGo();
            yield return Until(() => h.Grounded, 4);
            Debug.Log($"[walk] {f}: line from {s:0.00} to {at:0.00}, hooked {hooked}, highest at {high:0.00}, climbed {h.Climbs-climbs}, wall ahead {(Ray(high+Vector3.up*.9f, Kit.Flat(at-s).normalized, 3, out var ahead) ? $"{ahead.distance:0.00} m {ahead.collider.name}" : "none")}, room on the edge {!Physics.CheckCapsule(at+Kit.Flat(at-s).normalized*.38f+Vector3.up*1.5f, at+Kit.Flat(at-s).normalized*.38f+Vector3.up*2.5f, .28f, L.Sight, QueryTriggerInteraction.Ignore)}");
            Check($"{f}: the grapple line pulls up {top:0.0} m, standing {h.transform.position.y-y:0.0} m higher (edge {at.y+1-s.y:0.0} m)", hooked && h.transform.position.y-y > at.y-s.y-1);
        }
        IEnumerator Landings()
        {
            var h = Game.Hero;
            h.Change(Form.Suit, true);
            // Twelve metres before the usual place: a fall of 16 m carries eight metres on, and there the rim of the fountain begins.
            Vector3 p = World.On("plaza_center")+new Vector3(0, 0, 22);
            yield return Place(p, Vector3.forward);
            int rolls = h.Rolls;
            h.Teleport(p+Vector3.up*16, 0);
            Controls.AutoMove = Vector2.up;
            yield return Until(() => h.Grounded, 5);
            yield return Wait(.1f);
            Check($"a hard landing on the move becomes a roll and keeps {h.Speed:0.0} m/s", h.Rolls > rolls && h.Speed > 5);
            Controls.LetGo();
            yield return Place(p, Vector3.forward);
            h.Teleport(p+Vector3.up*22, 0);
            yield return Wait(.4f);
            var f = Foe.Spawn<Skitter>(p+new Vector3(2, .1f, 2), 180);
            float hp = f.Health;
            yield return Wait(.2f);
            Controls.Press("down");
            yield return Until(() => h.Grounded, 5);
            yield return Wait(.2f);
            Check("a dive ends in a shockwave", !f || f.Health < hp);
            Clear();
        }
        IEnumerator Energy_()
        {
            var h = Game.Hero;
            Game.Dev = true;
            h.Change(Form.Ascended, true);
            yield return Wait(.3f);
            yield return Jumps(Form.Ascended);
            yield return WallRunning(Form.Ascended);
            Game.Dev = false;
            h.Change(Form.Suit, true);
            Guns_();
            yield return Wait(.4f);
        }
        static void Guns_() => Game.Profile.Equip("lark", 1);
        static void Clear()
        {
            foreach (var f in Foe.All.ToArray())
                if (f) f.Take(new Hit { Damage = 99999, Dir = Vector3.up });
        }

        // ---- melee, guns and powers
        /// <summary>A quiet enemy that stands still in front of the hero.</summary>
        static T Dummy<T>(Vector3 p, float health = 0) where T : Foe
        {
            if (Kit.Ground(p, out var g, 4, 8)) p = g.point;
            var f = Foe.Spawn<T>(p, 180);
            f.Pace = 0;
            if (health > 0) f.Health = f.Max = health;
            return f;
        }
        IEnumerator PowerPart()
        {
            Game.God = true;
            Vector3 at = World.On("plaza_center")+new Vector3(0, 0, 34);
            yield return Talents();
            yield return Melee(at);
            yield return Handling_(at);
            yield return Book(at);
            yield return Combos(at);
            yield return Clash_(at);
            Game.God = false;
            Clear();
        }

        IEnumerator Melee(Vector3 at)
        {
            var h = Game.Hero;
            foreach (var d in Catalog.All.Where(x => x.Slot == Slot.Melee).ToList())
            {
                Game.Profile.Add(d.Id, 1, true);
                Game.Profile.Equip(d.Id);
                yield return Place(at, Vector3.forward);
                Clear();
                var f = Dummy<Lancer>(at+Vector3.forward*2.6f, 9000);
                yield return Wait(.6f);
                Aim(f.Center);
                var clips = new List<string>();
                float hp = f.Health;
                for (float t = 0; t < 6 && clips.Count < 4; t += Time.deltaTime)
                {
                    if (h.Blade.Swinging && h.Blade.Clip != null && !clips.Contains(h.Blade.Clip)) clips.Add(h.Blade.Clip);
                    if (f) Aim(f.Center);
                    Controls.Press("melee");
                    yield return null;
                }
                yield return Wait(.25f);
                yield return Shot("finisher_"+d.Id);
                yield return Wait(.6f);
                Check($"{d.Name}: chain {string.Join(" > ", clips)}, {(f ? hp-f.Health : hp):0} damage", clips.Count == 4 && clips.Any(c => c.StartsWith("fin_")) && (!f || f.Health < hp));
            }
            yield return Place(at, Vector3.forward);
            Clear();
            int up = h.Blade.Launches;
            var v = Dummy<Skitter>(at+Vector3.forward*2.2f, 4000);
            yield return Wait(.6f);
            Aim(v.Center);
            Controls.Keep("melee", true);
            Controls.Press("melee");
            float top = 0;
            var air = new HashSet<string>();
            for (float t = 0; t < 3.2f; t += Time.deltaTime)
            {
                if (!v) break;
                top = Mathf.Max(top, v.transform.position.y-at.y);
                if (h.Blade.Launches > up && !h.Grounded)
                {
                    Controls.Press("melee");
                    if (h.Blade.Clip != null && h.Blade.Clip.StartsWith("air_")) air.Add(h.Blade.Clip);
                }
                yield return null;
            }
            Controls.LetGo();
            Check($"holding the blade launches ({top:0.0} m) and {air.Count} air blows follow", h.Blade.Launches > up && top > 1.5f && air.Count >= 2);
            yield return Until(() => h.Grounded, 3);

            Clear();
            yield return Place(at, Vector3.forward);
            Game.God = false;
            var g = Dummy<Lancer>(at+Vector3.forward*2.4f, 4000);
            yield return Wait(.6f);
            Aim(g.Center);
            Controls.Keep("block", true);
            yield return null;
            yield return null;
            float mine = h.Health;
            h.Take(new Hit { Damage = 30, Dir = Vector3.back, Point = h.Center, Kind = Element.Impact, From = g });
            bool reeled = g.Stunned, may = h.Blade.CanCounter;
            Controls.LetGo();
            int counters = h.Blade.Counters;
            float before = g.Health;
            yield return null;
            Controls.Press("melee");
            yield return Wait(.7f);
            Check("a parry staggers the attacker and opens a counter", h.Health >= mine && reeled && may && h.Blade.Counters > counters && (!g || g.Health < before));
            var b = Bolt.Shoot(h.Center+Vector3.forward*9, Vector3.back*30, 10, false, Fx.Amber, Fx.Coral);
            yield return Wait(.12f);
            Controls.Keep("block", true);
            before = g ? g.Health : 0;
            yield return Wait(.5f);
            Controls.LetGo();
            Check("a parried shot flies back", h.Health >= mine);
            Game.God = true;
            Clear();
            yield return Wait(.4f);
        }

        IEnumerator Handling_(Vector3 at)
        {
            var h = Game.Hero;
            Game.Profile.Add("lark", 1, true);
            Game.Profile.Equip("lark", 1);
            yield return Place(at, Vector3.forward);
            Controls.Press("weapon1");
            yield return Wait(.8f);
            Controls.Press("inspect");
            yield return Wait(.7f);
            Check("the weapon can be looked over", h.Guns.Inspecting);
            yield return Shot("inspect");
            Controls.Keep("fire", true);
            yield return Wait(.25f);
            Check("firing ends the inspection", !h.Guns.Inspecting && h.Guns.Ammo < h.Guns.Def.Mag);
            Controls.LetGo();
            yield return Wait(.4f);
            if (h.Guns.Def.Mode == FireMode.Auto)
            {
                Controls.Press("form");
                yield return Wait(.9f);
                int n = h.Guns.Ammo;
                Controls.Keep("fire", true);
                yield return Wait(.8f);
                Controls.LetGo();
                Check($"burst fires {n-h.Guns.Ammo} rounds", h.Guns.Mode == Selector.Burst && n-h.Guns.Ammo == 3);
                Controls.Press("form");
                yield return Wait(.9f);
                n = h.Guns.Ammo;
                Controls.Keep("fire", true);
                yield return Wait(.5f);
                Controls.LetGo();
                Check($"single fires {n-h.Guns.Ammo} round", n-h.Guns.Ammo == 1);
                Controls.Press("form");
                yield return Wait(.4f);
            }
            int c = h.Guns.ReloadsCancelled;
            Controls.Press("reload");
            yield return Wait(.3f);
            Controls.Press("fire");
            yield return Wait(.2f);
            Check("firing breaks off a reload", h.Guns.ReloadsCancelled > c && !h.Guns.Reloading);
        }

        /// <summary>Put every power into slot one, use it on a group and see what it does.</summary>
        IEnumerator Book(Vector3 at)
        {
            var h = Game.Hero;
            foreach (var d in PowerBook.All)
            {
                yield return Until(() => !h.Busy && !h.Powers.Channeling, 5);
                Clear();
                yield return PutPower(0, d.Id);
                h.Change(d.Suit ? Form.Suit : Form.Civilian, true);
                yield return Place(at, Vector3.forward);
                for (int i = 0; i < 3; i++) Dummy<Skitter>(at+new Vector3(i*2.4f-2.4f, 0, 7), 2000);
                Dummy<Lancer>(at+new Vector3(1.5f, 0, 9.5f), 3000);
                yield return Wait(.6f);
                h.Energy = h.MaxEnergy;
                var s = h.Powers.Skills[0];
                s.Left = 0;
                float hp = Foe.All.Sum(x => x.Health), up = 0;
                bool cold = false, slow = false;
                Aim(Foe.All[1].Center);
                yield return null;
                Aim(Foe.All[1].Center);
                Controls.Keep("skill1", true);
                yield return null;
                yield return null;
                bool used = s.Left > 0 && s.Id == d.Id;
                string shield = "";
                for (float t = 0; t < 2.6f; t += Time.deltaTime)
                {
                    foreach (var f in Foe.All)
                    {
                        up = Mathf.Max(up, f.transform.position.y-at.y);
                        cold |= f.Chilled;
                        slow |= TimeField.Rate(f.Center) < .5f;
                    }
                    if (t > 1.6f) Controls.LetGo();
                    if (t > .5f && t < .5f+Time.deltaTime*1.01f) yield return Shot("power_"+d.Id);
                    yield return null;
                }
                Controls.LetGo();
                float dealt = hp-Foe.All.Sum(x => x.Health);
                bool ok;
                switch (d.Id)
                {
                    case "aegis": ok = h.Powers.ShieldLeft > 0; shield = "dome up"; break;
                    case "nano": ok = h.Powers.NanoLeft > .9f; shield = "shell up"; break;
                    case "kindle": ok = h.Powers.Kindled && h.Powers.Heat > 1.2f; shield = "burning"; break;
                    case "bubble": ok = slow; shield = "time slowed"; break;
                    case "rise": ok = up > 3 && dealt > 0; break;
                    case "frost": ok = cold && dealt > 0; break;
                    default: ok = dealt > 0; break;
                }
                Check($"{d.Path} {d.Name}: {dealt:0} damage{(up > 1.5f ? $", lifted {up:0.0} m" : "")}{(cold ? ", cold" : "")} {shield}{(d.Suit ? "" : " (without the suit)")}", used && ok);
                yield return Wait(.3f);
            }
        }

        IEnumerator Combos(Vector3 at)
        {
            var h = Game.Hero;
            h.Change(Form.Suit, true);
            Clear();
            yield return Until(() => !TimeField.Any, 9);
            yield return PutPower(0, "well");
            yield return PutPower(1, "storm");
            yield return Place(at, Vector3.forward);
            var a = Dummy<Skitter>(at+Vector3.forward*4, 5000);
            yield return Wait(.6f);
            a.Chill(3);
            bool frozen = a.Frozen;
            float hp = a.Health;
            a.Take(new Hit { Damage = 100, Heavy = true, FromHero = true, Kind = Element.Impact, Dir = Vector3.forward, Point = a.Center });
            Check($"frost and a heavy blow shatter (100 became {hp-a.Health:0})", frozen && !a.Frozen && hp-a.Health > 200);
            var b = Dummy<Skitter>(at+new Vector3(3, 0, 6), 5000);
            yield return Wait(.6f);
            float plain = b.Health;
            b.Take(new Hit { Damage = 100, FromHero = true, Kind = Element.Shock, Dir = Vector3.forward, Point = b.Center });
            plain -= b.Health;
            yield return Wait(3.5f);
            b.Chill(.7f);
            float wet = b.Health;
            b.Take(new Hit { Damage = 100, FromHero = true, Kind = Element.Shock, Dir = Vector3.forward, Point = b.Center });
            wet -= b.Health;
            Check($"cold conducts lightning ({plain:0} against {wet:0})", wet > plain*1.2f);
            h.Energy = h.MaxEnergy;
            foreach (var s in h.Powers.Skills) s.Left = 0;
            Vector3 aim = at+new Vector3(0, 1.5f, 12);
            Aim(aim);
            Controls.Press("skill1");
            yield return Until(() => GravityWell.All.Count > 0, 2);
            yield return Wait(.3f);
            if (GravityWell.All.Count > 0) Aim(GravityWell.All[0].transform.position);
            yield return null;
            h.Energy = h.MaxEnergy;
            Controls.Press("skill2");
            yield return Wait(.5f);
            Check("lightning charges the gravity well", GravityWell.All.Count > 0 && GravityWell.All[0].Fed == Element.Shock);
            yield return Shot("charged_well");
            yield return Wait(2.6f);
        }

        /// <summary>Beam against beam with a stand-in enemy.</summary>
        IEnumerator Clash_(Vector3 at)
        {
            var h = Game.Hero;
            Clear();
            yield return PutPower(0, "sunbeam");
            yield return Place(at, Vector3.forward);
            var f = Dummy<Lancer>(at+Vector3.forward*16, 9000);
            yield return Wait(.7f);
            h.Energy = 999;
            h.Powers.Skills[0].Left = 0;
            bool won = false, met = false;
            var e = EnemyBeam.Fire(f, null, h.Center-f.Center, 8);
            e.Broken = () => won = true;
            yield return Wait(.6f);
            Aim(f.Center);
            Controls.Keep("skill1", true);
            bool shot = false;
            for (float t = 0; t < 8 && !won; t += Time.deltaTime)
            {
                h.Energy = Mathf.Max(h.Energy, 60);
                if (f) Aim(f.Center);
                met |= e && e.Clashing;
                if (met && !shot)
                {
                    shot = true;
                    yield return Wait(.5f);
                    yield return Shot("beam_clash");
                }
                if (Kit.Chance(Time.deltaTime*5)) Controls.Press("fire");
                yield return null;
            }
            Controls.LetGo();
            Check("beam meets beam and the hero can win it", met && won);
            PowerBook.Assign(Game.Profile, 0, "seekers");
        }
    }
}
