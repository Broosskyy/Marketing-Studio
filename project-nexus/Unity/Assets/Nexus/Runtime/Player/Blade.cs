using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Melee: three-hit chain with lunge, spin and air variants, block, timed parry, thrown shield.</summary>
    public sealed class Blade : MonoBehaviour
    {
        Hero hero; ItemDef def; NxModel weapon, second; Transform hold, holdL; int step; float window, swing, show, blockT, broken, cd; bool queued, trailOn; TrailRenderer trail, trail2; public bool Swinging => swing > 0; public bool Blocking { get; private set; } public bool Parry => Blocking && blockT < .2f; public float? Dir; bool thrown; string clip; AudioSource hum; public bool Out => show > 0;
        static readonly List<ITarget> near = new List<ITarget>();
        public void Init(Hero h) { hero = h; hold = Kit.Child(h.Rig.HandR, "hilt"); holdL = Kit.Child(h.Rig.HandL, "hilt"); Vector3 fd = new Vector3(.150f, -.200f, .026f).normalized; hold.localPosition = fd*.06f; hold.localRotation = Quaternion.LookRotation(Vector3.forward, -fd); holdL.localPosition = new Vector3(-fd.x, fd.y, fd.z)*.06f; holdL.localRotation = Quaternion.LookRotation(Vector3.forward, new Vector3(fd.x, -fd.y, -fd.z)); }
        public void Load()
        {
            if (weapon) Destroy(weapon.gameObject); if (second) Destroy(second.gameObject); def = Catalog.Get(Game.Profile.Worn(Slot.Melee)); if (def == null) return; var paint = Looks.Suit((int)(Catalog.Get(Game.Profile.Worn(Slot.Paint))?.A ?? 0), (int)(Catalog.Get(Game.Profile.Worn(Slot.Shiny))?.A ?? 0)); weapon = Kit.Spawn(def.Model, hold, paint); weapon.Layer(L.Hero); foreach (var c in weapon.GetComponentsInChildren<Collider>()) Destroy(c); trail = Edge(weapon); trail2 = null; if (def.Id == "twinfangs") { second = Kit.Spawn(def.Model, holdL, paint); second.Layer(L.Hero); trail2 = Edge(second); } if (def.Id == "bulwark") { weapon.transform.localRotation = Quaternion.Euler(0, 90, 0); } weapon.gameObject.SetActive(false); if (second) second.gameObject.SetActive(false);
            if (hum) Destroy(hum.gameObject); hum = def.Id == "tideblade" || def.Id == "twinfangs" ? Sfx.Loop("blade_loop", hold, 3) : null; show = 0;
        }
        TrailRenderer Edge(NxModel m) { var t = m.Node("trail_b") ?? m.Node("muzzle") ?? m.transform; var r = Fx.Trail(Kit.Child(t, "edge"), .22f, .55f, Fx.White, def.Id == "gavel" ? Fx.Amber : Fx.Teal); r.emitting = false; r.minVertexDistance = .04f; return r; }

        public void Tick(float dt)
        {
            if (def == null) return; window -= dt; cd -= dt; broken -= dt; if (swing > 0) { swing -= dt; if (swing <= 0) { trailOn = false; Dir = null; if (queued) { queued = false; Swing(); } } } if (show > 0) { show -= dt; if (show <= 0) Show(false); }
            if (Controls.Down("melee") && !hero.Busy) { if (swing > .12f) queued = true; else if (swing <= 0) Swing(); }
            bool want = Controls.Held("block") && !hero.Busy && broken <= 0 && swing <= 0 && !hero.Flying; if (want && !Blocking) { blockT = 0; Show(true); } Blocking = want; if (want) { blockT += dt; show = 1.2f; } if (def.Id == "bulwark" && !thrown && Controls.Held("aim") && Controls.Down("melee")) { }
            if (hum) hum.volume = Mathf.MoveTowards(hum.volume, show > 0 ? .3f*Sfx.Effects : 0, dt*2); if (trail) trail.emitting = trailOn; if (trail2) trail2.emitting = trailOn;
        }
        void Show(bool on) { if (!weapon) return; bool was = weapon.gameObject.activeSelf; weapon.gameObject.SetActive(on && !thrown); if (second) second.gameObject.SetActive(on); if (on) { hero.Guns.Holster(); show = Mathf.Max(show, 2.4f); if (!was && hum) Sfx.Play("blade_on", hero.Center, .6f); } else show = 0; }

        void Swing()
        {
            Show(true); var t = Combat.Seek(hero.Center, Quaternion.Euler(0, Cam.Yaw, 0)*Vector3.forward, 9, 65, 1, false) ?? Combat.Seek(hero.Center, hero.transform.forward, 5, 100, 2, false); Dir = Cam.Yaw; if (t != null) { var d = t.Center-hero.Center; Dir = Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg; float gap = Kit.Flat(d).magnitude-t.Radius-def.B*.55f; if (hero.Flying || !hero.Grounded) hero.Velocity = d.normalized*Mathf.Clamp(gap*5, 0, hero.Armored ? 34 : 9); else if (gap > 0) hero.Velocity = Kit.Flat(d).normalized*Mathf.Min(gap*4.6f, hero.Armored ? 30 : 9); }
            if (def.Id == "bulwark" && hero.Aiming && !thrown) { Throw(t); return; } if (window <= 0) step = 0; clip = step == 0 ? "melee_1" : step == 1 ? "melee_2" : def.Id == "gavel" || !hero.Grounded ? "melee_3" : Kit.Chance(.5f) ? "melee_3" : "melee_spin"; float sp = def.C*(hero.Form == Form.Overdrive ? 1.25f : 1); hero.Rig.Do(clip, sp, false, .14f); swing = AnimBank.Get(clip).Length/sp*.80f; window = swing+.55f; step = (step+1)%3; trailOn = true;
        }
        public void OnAnim(string e)
        {
            if (def == null) return; if (e == "swing") { Sfx.Play(def.Id == "gavel" ? "swing_heavy" : "swing", hero.Center, .7f); return; } if (e != "hit" || clip == null) return; bool last = clip == "melee_3" || clip == "melee_spin"; float dmg = def.A*hero.Power*(last ? 1.7f : 1), reach = def.B; Vector3 f = hero.transform.forward, c = hero.Center; int n = 0; near.Clear(); foreach (var t in Combat.Targets.ToArray())
            {
                if (!t.Alive || t.Side == 0) continue; Vector3 d = t.Center-c; if (d.magnitude > reach+t.Radius) continue; if (clip != "melee_spin" && d.magnitude > t.Radius+.6f && Vector3.Dot(d.normalized, f) < .25f) continue; bool crit = last || Kit.Chance(.12f); Vector3 p = t.Center-d.normalized*t.Radius*.8f;
                if (t.Take(new Hit { Damage = dmg*(crit ? 1.35f : 1), Kind = def.Id == "gavel" ? Element.Impact : Element.Blade, Dir = d.normalized, Normal = -d.normalized, Point = p, FromHero = true, Crit = crit, Stagger = last ? 90 : 38, Push = last ? 13 : 5 })) { n++; near.Add(t); Fx.Impact(p, -d.normalized, t.Surface, 0, true); Fx.Beam(p-hero.transform.right*.7f+Vector3.up*.3f, p+hero.transform.right*.7f-Vector3.up*.3f, .16f, .14f, Fx.White*1.5f, Fx.Teal); hero.Guns.Hit(t, crit); }
            }
            if (n > 0) { Sfx.Play("blade_hit", c, .9f); Game.HitStop(last ? .085f : .05f); Cam.Quake(c, last ? .4f : .2f, 14); Controls.Rumble(.4f, .6f, .1f); if (Game.Profile.Has("lifeline")) hero.Heal(6*n); if (def.Id == "twinfangs" && last) hero.Powers.Chain(near[0], dmg*.6f, 4); }
            if (def.Id == "gavel" && last && Kit.Ground(c+f*1.4f, out var g, 1, 3)) { Fx.Explode(g.point, 3.2f, Boom.Gold); Combat.Blast(g.point, 4, dmg*.5f, true, Element.Impact, 14, 80, hero.Guns.Hit); } else if (last && Kit.Ground(c+f, out var h, 1, 2)) Fx.Scorch(h.point, h.normal, 1.6f, Fx.Teal, 7);
        }
        public void Parried() { window = 1; step = 2; cd = 0; } public void Break() { broken = 1.6f; Blocking = false; Sfx.Play("shield_down", hero.Center); hero.Rig.Do("hit", .7f); Hud.Note("Guard broken"); }
        void Throw(ITarget t)
        {
            thrown = true; hero.Rig.Do("throw", 1.3f, true); swing = .4f; Sfx.Play("shield_throw", hero.Center); weapon.gameObject.SetActive(false); var targets = new List<ITarget>(); int count = Combat.Around(hero.Center+Cam.Forward*12, 18, 1, targets); if (t != null) { targets.Remove(t); targets.Insert(0, t); } int hop = 0; float dmg = def.A*hero.Power*1.3f; Leg(hero.Center+hero.transform.forward*.8f+Vector3.up*.4f);
            void Leg(Vector3 from) { bool back = hop >= Mathf.Min(4, targets.Count) && hop > 0; ITarget next = back ? null : targets.Count > hop ? targets[hop] : null; Vector3 to = next != null ? next.Center : back ? hero.Center : hero.Guns.AimPoint; var b = Bolt.Shoot(from, (to-from).normalized*(back ? 48 : 54), dmg, true, Fx.White, Fx.Teal, .5f, def.Model); b.Life = back ? 1.6f : Mathf.Min(1.1f, Vector3.Distance(from, to)/50+.1f); b.Aim = next; b.Turn = 900; b.Radius = .05f; if (back) { b.HasPoint = true; b.AimPoint = hero.Center; } b.OnHit = hero.Guns.Hit; b.Done = (o, hit) => { hop++; if (back || !hero) { Catch(); return; } if (hop >= Mathf.Min(4, targets.Count)) hop = 99; Leg(o.transform.position); }; }
        }
        void Catch() { thrown = false; Sfx.Play("shield_catch", hero.Center); if (show > 0) weapon.gameObject.SetActive(true); }
        public void Late(float dt) { }
    }
}
