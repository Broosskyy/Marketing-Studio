using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Suit abilities: seeker missiles, held beam, shield that discharges as EMP, gravity well, grenade, slow time and the ultimate "Daybreak".</summary>
    public sealed class Powers : MonoBehaviour
    {
        Hero hero; public sealed class Skill { public string Key, Name; public float Cost, Wait, Left; public string Icon; } public readonly Skill[] Skills = { new Skill { Key = "skill1", Name = "Seekers", Cost = 28, Wait = 7, Icon = "missile" }, new Skill { Key = "skill2", Name = "Sunbeam", Cost = 6, Wait = 1.2f, Icon = "beam" }, new Skill { Key = "skill3", Name = "Aegis / EMP", Cost = 30, Wait = 11, Icon = "shield" }, new Skill { Key = "skill4", Name = "Gravity Well", Cost = 38, Wait = 15, Icon = "well" } };
        float beam = -1, beamTick, shield, shieldMax = 260, shieldHp, shieldHit, grenadeWait, slow, ult = -1; MeshRenderer dome, beamA, beamB, beamGlow; AudioSource beamSound; public bool Channeling => beam >= 0 || ult >= 0; public bool Slowing => slow > 0; public float ShieldLeft => shield; Material domeMat; bool ultFired; Vector3 ultAt; MeshRenderer ultOrb; static readonly List<ITarget> list = new List<ITarget>();
        public void Init(Hero h) { hero = h; dome = Fx.Surface(transform, Fx.Sphere, 17, Fx.Teal, Kit.Hex("#1A9C9A"), Vector4.zero, .4f); dome.transform.localPosition = Vector3.up; domeMat = dome.sharedMaterial; dome.enabled = false; beamA = Fx.Surface(transform, Fx.Cross, 5, Fx.White*2, Fx.Amber*1.4f, new Vector4(6, 0, 0, 0), .05f); beamB = Fx.Surface(transform, Fx.Cross, 13, Fx.White, Fx.Teal, Vector4.one, .05f); beamA.enabled = beamB.enabled = false; beamSound = Sfx.Loop("beam_loop", transform, 9); }
        bool Pay(Skill s) { if (hero.Busy || Channeling) return false; if (!hero.Armored) { Hud.Note("Suit up to use abilities"); Sfx.Ui("ui_error"); return false; } if (s.Left > 0) { Sfx.Ui("ui_error", .5f); return false; } if (hero.Energy < s.Cost) { Hud.Note("Energy low"); Sfx.Ui("ui_error"); return false; } hero.Energy -= s.Cost; s.Left = Game.Dev ? .4f : s.Wait*hero.Cooldown; return true; }

        public void Tick(float dt)
        {
            foreach (var s in Skills) s.Left = Mathf.Max(0, s.Left-dt); grenadeWait -= dt; if (Controls.Down("skill1") && Pay(Skills[0])) Missiles(); if (Controls.Down("skill2") && beam < 0 && Pay(Skills[1])) StartBeam(); if (Controls.Down("skill3")) { if (shield > 0) Emp(); else if (Pay(Skills[2])) Shield(); } if (Controls.Down("skill4") && Pay(Skills[3])) Well(); if (Controls.Down("ultimate") && ult < 0 && !hero.Busy) { if (!hero.Armored) Hud.Note("Suit up to use abilities"); else if (hero.Ult < 1) { Hud.Note($"Ultimate at {hero.Ult*100:0}%"); Sfx.Ui("ui_error"); } else Ultimate(); }
            if (Controls.Down("grenade") && grenadeWait <= 0 && !hero.Busy) Grenade(); if (Controls.Down("slow")) { if (slow > 0) EndSlow(); else if (hero.Armored && hero.Energy > 25) { slow = 5; Game.TimeWarp = .32f; Sfx.Ui("time_slow_in"); } } if (slow > 0) { slow -= Time.unscaledDeltaTime; hero.Energy -= 9*Time.unscaledDeltaTime; if (slow <= 0 || hero.Energy <= 0) EndSlow(); }
            if (beam >= 0) Beam(dt); if (shield > 0) Dome(dt); if (ult >= 0) Ult(dt); beamSound.volume = Mathf.MoveTowards(beamSound.volume, beam >= 0 ? .8f*Sfx.Effects : 0, dt*5);
        }
        void EndSlow() { slow = 0; Game.TimeWarp = 1; Sfx.Ui("time_slow_out"); }

        void Missiles()
        {
            int n = (Game.Profile.Has("salvo") ? 18 : 12); hero.Rig.Do("cast_one", 1, true); list.Clear(); foreach (var t in Combat.Targets) if (t.Side == 1 && t.Alive && (t.Center-hero.Center).sqrMagnitude < 8100) list.Add(t); list.Sort((a, b) => Score(a).CompareTo(Score(b))); var targets = list.ToArray(); StartCoroutine(Run()); float Score(ITarget t) => Vector3.Angle(Cam.Forward, t.Center-hero.Center)+(t.Center-hero.Center).magnitude*.4f;
            System.Collections.IEnumerator Run() { for (int i = 0; i < n; i++) { Vector3 side = hero.transform.right*(i%2 == 0 ? 1 : -1), p = hero.Rig.Chest.position+side*.25f-hero.transform.forward*.1f+Vector3.up*.15f; var b = Bolt.Shoot(p, (side*Kit.R(.5f, 1.1f)+Vector3.up*Kit.R(.7f, 1.3f)-hero.transform.forward*.2f).normalized*26+hero.Velocity*.5f, 38*hero.Power, true, Fx.White, Fx.Amber, .26f, "weapons/missile"); b.Blast = 2.3f; b.Turn = 420; b.Life = 4; b.OnHit = hero.Guns.Hit; if (targets.Length > 0) b.Aim = targets[i%Mathf.Min(targets.Length, 6)]; else { b.HasPoint = true; b.AimPoint = hero.Guns.AimPoint+Random.insideUnitSphere*4; } Sfx.Play("missiles", p, .6f, 1, 8, .04f); Fx.Emit(Puff.Smoke, p, -b.V, .4f, 2, 3, .4f, .7f, new Color(.9f, .9f, .9f, .6f)); yield return new WaitForSeconds(.05f); } }
        }
        void StartBeam() { beam = 0; beamTick = 0; beamA.enabled = beamB.enabled = true; hero.Guns.Holster(); hero.Rig.Hold("cast", 1, .1f); Sfx.Play("beam_start", hero.Center); }
        void Beam(float dt)
        {
            beam += dt; hero.Energy -= 17*dt; hero.Rig.Hold("cast", 1, .1f); Vector3 a = (hero.Rig.HandR.position+hero.Rig.HandL.position)*.5f+hero.transform.forward*.25f, d = (hero.Guns.AimPoint-a).normalized, b = a+d*120; if (Physics.SphereCast(a, .35f, d, out var h, 120, L.Shot, QueryTriggerInteraction.Ignore)) { b = h.point; if (Kit.Chance(dt*40)) { Fx.Explode(b, .9f, Boom.Gold, false); if (Combat.Of(h.collider) == null) Fx.Scorch(b, h.normal, 1.2f, Fx.Amber, 6); } }
            float w = .55f+.08f*Mathf.Sin(Time.time*60)+(hero.Form == Form.Ascended ? .5f : 0); foreach (var r in new[] { beamA, beamB }) { r.transform.position = a; r.transform.rotation = Quaternion.LookRotation(b-a); r.transform.localScale = new Vector3(w, w, Vector3.Distance(a, b)); } Fx.Light(a, Fx.Amber, 14, 12, .06f); beamTick -= dt; if (beamTick <= 0) { beamTick = .1f; Combat.Ray(a, d, 120, new Hit { Damage = 17*hero.Power, Kind = Element.Energy, FromHero = true, Stagger = 9, Push = 2 }, L.Shot, 3, 0, hero.Guns.Hit); Cam.Quake(a, .1f, 10); } if (hero.Grounded) hero.Velocity *= .9f;
            if (beam > .25f && !Controls.Held("skill2") || beam > 4.5f || hero.Energy <= 0) { beam = -1; beamA.enabled = beamB.enabled = false; hero.Rig.Hold(null); Sfx.Play("beam_end", hero.Center); }
        }
        void Shield() { shield = 7; shieldHp = shieldMax; dome.enabled = true; dome.transform.localScale = Vector3.one*.2f; Sfx.Play("shield_up", hero.Center); hero.Rig.Do("parry", 1, true); }
        void Dome(float dt) { shield -= dt; shieldHit = Mathf.MoveTowards(shieldHit, 0, dt*2.5f); dome.transform.localScale = Kit.Damp(dome.transform.localScale, Vector3.one*1.75f, 12, dt); domeMat.SetVector("_P", new Vector4(0, shieldHit, (1-shieldHit)*2, 0)); if (shield <= 0) { shield = 0; dome.enabled = false; Sfx.Play("shield_down", hero.Center, .7f); } }
        public bool Absorb(Hit h) { if (shield <= 0) return false; shieldHp -= h.Damage; shieldHit = 1; Sfx.Play("hit_shield", hero.Center, .7f); Fx.Ring(hero.Center-h.Dir*1.6f, -h.Dir, .1f, .9f, .3f, Fx.White, Fx.Teal); if (shieldHp <= 0) Emp(); return true; }
        void Emp() { shield = 0; dome.enabled = false; Vector3 c = hero.Center; Sfx.Play("emp", c, 1, 1, 16); Fx.Shell(c, 1, 11, .5f, Fx.Cyan, Fx.Teal); Fx.Warp(c, 18, .5f, .1f); Fx.Light(c, Fx.Cyan, 50, 26, .4f); for (int i = 0; i < 12; i++) { var d = Random.onUnitSphere; d.y *= .4f; Fx.Beam(c, c+d*Kit.R(5, 10), .4f, .2f, Fx.White, Fx.Cyan, true); } Combat.Blast(c, 11, (70+(shieldMax-Mathf.Max(0, shieldHp))*.6f)*hero.Power, true, Element.Shock, 8, 200, hero.Guns.Hit); }
        void Well()
        {
            hero.Rig.Do("cast_one", 1, true); Vector3 at = hero.Guns.AimPoint, from = hero.Rig.HandL.position; if ((at-from).magnitude > 45) at = from+(at-from).normalized*45; at += Vector3.up*2.2f; var b = Bolt.Shoot(from, (at-from).normalized*46, 5, true, Fx.Violet, Fx.Violet, .6f); b.Life = Mathf.Min(1.1f, Vector3.Distance(from, at)/46); b.Done = (o, t) => new GameObject("well").AddComponent<GravityWell>().Begin(o.transform.position, hero);
        }
        void Grenade() { grenadeWait = 2.6f; hero.Rig.Do("throw", 1.35f, true); Vector3 f = hero.Rig.HandR.position+hero.transform.forward*.4f+Vector3.up*.4f; var b = Bolt.Shoot(f, Cam.Forward*24+Vector3.up*5+hero.Velocity*.5f, 125*hero.Power, true, Fx.Amber, Fx.Coral, .16f, "weapons/grenade"); b.Gravity = 18; b.Life = 1.9f; b.Blast = 5.2f; b.Bouncy(3); b.OnHit = hero.Guns.Hit; Sfx.Play("swing", f, .6f); }
        public void Chain(ITarget from, float dmg, int hops) { var done = new HashSet<ITarget> { from }; var at = from; for (int i = 0; i < hops; i++) { ITarget n = null; Combat.Around(at.Center, 11, 1, list); foreach (var t in list) if (done.Add(t)) { n = t; break; } if (n == null) break; Fx.Beam(at.Center, n.Center, .5f, .26f, Fx.White, Fx.Violet, true); n.Take(new Hit { Damage = dmg, Kind = Element.Shock, FromHero = true, Dir = (n.Center-at.Center).normalized, Point = n.Center, Stagger = 60 }); Sfx.Play("chain", n.Center); at = n; } }

        // ---- ultimate: rise, gather a small sun, let it go
        void Ultimate() { ult = 0; ultFired = false; hero.Ult = 0; hero.Invulnerable = 5; if (!hero.Flying) hero.TakeOff(); hero.Rig.Do("ultimate_charge"); Sfx.Play("ultimate_charge", hero.Center, 1, 1, 30); Sfx.Duck(3); Game.Slow(.55f, 1.4f); ultOrb = Fx.Surface(transform, Fx.Sphere, 6, Fx.White*2, Fx.Amber*1.6f, new Vector4(.15f, 0, 0, 0), .05f); Hud.Banner("DAYBREAK", ""); }
        void Ult(float dt)
        {
            ult += dt; hero.Velocity = Vector3.up*Mathf.Lerp(9, 0, ult/1.6f); Vector3 c = hero.Center+Vector3.up*2.6f; if (!ultFired) { float k = Mathf.Clamp01(ult/2.1f); ultOrb.transform.position = c; ultOrb.transform.localScale = Vector3.one*(.2f+k*1.9f)*(1+.05f*Mathf.Sin(Time.time*50)); Vector3 r = Random.onUnitSphere*Kit.R(4, 9); Fx.Emit(Puff.Glow, c+r, -r, 0, 2, 9, .5f, .7f, Kit.Pick(Fx.Amber, Fx.White, Fx.Teal)); if (Kit.Chance(dt*18)) Fx.Beam(c, c+r*.6f, .4f, .14f, Fx.White, Fx.Amber, true); Fx.Light(c, Fx.Amber, 20+k*50, 40, .08f); Cam.Quake(c, dt*1.2f*k, 40); }
            if (!ultFired && ult > 2.1f)
            {
                ultFired = true; hero.Rig.Do("ultimate_release"); Destroy(ultOrb.gameObject); Look.Exposure = 2.2f; Sfx.Play("ultimate_blast", c, 1, 1, 80); Game.HitStop(.12f); Fx.Shell(c, 2, 46, 1.1f, Fx.White*2, Fx.Amber); Fx.Shell(c, 1, 34, .8f, Fx.Amber, Fx.Coral); Fx.Warp(c, 70, .9f, .16f); Fx.Light(c, Fx.Amber, 240, 120, 1.2f); for (int i = 0; i < 3; i++) Fx.Ring(c, Quaternion.Euler(i*60, i*35, 0)*Vector3.up, 2, 42, 1.1f, Fx.White, i == 1 ? Fx.Teal : Fx.Amber, .08f); if (Kit.Ground(c, out var g, 0, 60)) { Fx.Ring(g.point, g.normal, 1, 45, 1.2f, Fx.White, Fx.Amber, .12f); Fx.Emit(Puff.Dust, g.point, Vector3.up, .9f, 60, 22, 4, 2.4f, new Color(.85f, .78f, .66f, .7f), 6); } Fx.Emit(Puff.Spark, c, Vector3.up, 1, 160, 40, .14f, 1.6f, Fx.Amber); Cam.Quake(c, 1, 120);
                Combat.Around(c, 60, 1, list); StartCoroutine(Rays(list.ToArray(), c)); Combat.Blast(c, 44, 900*hero.Power, true, Element.Energy, 26, 400, hero.Guns.Hit); Game.Report("ultimate");
            }
            if (ult > 3.4f) ult = -1;
        }
        System.Collections.IEnumerator Rays(ITarget[] t, Vector3 c) { for (int i = 0; i < 16; i++) { var tg = t.Length > 0 ? t[i%t.Length] : null; Vector3 p = tg != null && tg.Alive ? tg.Center+Random.insideUnitSphere*2 : c+Kit.Flat(Random.onUnitSphere)*20+Vector3.down*10; Fx.Beam(c, p, 1.1f, .3f, Fx.White*2, Fx.Amber); Fx.Explode(p, 3.4f, Boom.Gold, i%3 == 0); Combat.Blast(p, 4, 90*hero.Power, true, Element.Energy, 8, 40, hero.Guns.Hit); yield return new WaitForSeconds(.06f); } }
        void OnDisable() { if (slow > 0) { slow = 0; Game.TimeWarp = 1; } }
    }

    /// <summary>Pulls enemies and loose things together, then collapses.</summary>
    public sealed class GravityWell : MonoBehaviour
    {
        Hero hero; float age; Transform core; static readonly Collider[] cols = new Collider[40];
        public void Begin(Vector3 p, Hero h) { hero = h; transform.position = p; core = Fx.Surface(transform, Fx.Quad, 7, Fx.White, Fx.Violet, new Vector4(.3f, 0, 0, 0), .4f).transform; for (int i = 0; i < 3; i++) { var r = Fx.Surface(transform, Fx.Quad, 4, Fx.Violet, Fx.Cyan, new Vector4(.08f, 0, 0, 0)); r.transform.localRotation = Quaternion.Euler(70+i*20, i*55, 0); r.transform.localScale = Vector3.one*(5+i*2); } Sfx.Play("gravity_well", p, 1, 1, 14); }
        void Update()
        {
            float dt = Time.deltaTime; age += dt; float k = Kit.OutBack(age*3); if (core) { core.rotation = Cam.View.transform.rotation; core.localScale = Vector3.one*3.2f*k*(1+.06f*Mathf.Sin(age*30)); } transform.Rotate(0, 220*dt, 0); if (Kit.Chance(dt*50)) { var r = Random.onUnitSphere*Kit.R(5, 10); Fx.Emit(Puff.Glow, transform.position+r, -r, .1f, 1, 11, .3f, .8f, Fx.Violet); } if (Kit.Chance(dt*6)) Fx.Warp(transform.position, 12, .4f, -.05f);
            foreach (var t in Combat.Targets.ToArray()) if (t is Foe f && f.Alive) { Vector3 d = transform.position-f.Center; if (d.magnitude < 14) f.Pull(d.normalized*Mathf.Lerp(26, 9, d.magnitude/14)*dt/Mathf.Max(.4f, f.Weight)); } int n = Physics.OverlapSphereNonAlloc(transform.position, 13, cols, 1 << L.Debris); for (int i = 0; i < n; i++) if (cols[i].attachedRigidbody) cols[i].attachedRigidbody.AddForce((transform.position-cols[i].transform.position)*5, ForceMode.Acceleration);
            if (age > 3.6f) { Fx.Explode(transform.position, 7, Boom.Void); Combat.Blast(transform.position, 9, 190*hero.Power, true, Element.Blast, 18, 120, hero.Guns.Hit); Destroy(gameObject); }
        }
    }
}
