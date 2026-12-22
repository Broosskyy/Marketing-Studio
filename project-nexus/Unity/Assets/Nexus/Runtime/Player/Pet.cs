using UnityEngine;

namespace Nexus
{
    /// <summary>Motte, the brass moth: follows, points at objectives, fetches loot, stings enemies and mends the suit.</summary>
    public sealed class Pet : MonoBehaviour
    {
        Hero hero; ItemDef def; NxModel m; Vector3 v; float shot, chirp = 4, mend, roll; Transform w1l, w1r, w2l, w2r, head, tail; public Pickup Fetch; ITarget target; Light glow; Vector3 look;
        public static Pet Create(Hero h, string id) { var d = Catalog.Get(id); if (d == null) return null; var go = new GameObject("Pet"); var p = go.AddComponent<Pet>(); p.hero = h; p.def = d; p.m = Kit.Spawn(d.Model, go.transform, Looks.Suit(0, (int)(Catalog.Get(Game.Profile.Worn(Slot.Shiny))?.A ?? 0))); foreach (var c in go.GetComponentsInChildren<Collider>()) Destroy(c); p.w1l = p.m.Node("wing_l1"); p.w1r = p.m.Node("wing_r1"); p.w2l = p.m.Node("wing_l2"); p.w2r = p.m.Node("wing_r2"); p.head = p.m.Node("head"); p.glow = Kit.Child(go.transform, "glow", new Vector3(0, 0, -.12f)).gameObject.AddComponent<Light>(); p.glow.type = LightType.Point; p.glow.range = 2.4f; p.glow.intensity = 1.2f; p.glow.color = new Color(1, .75f, .4f); p.Home(); return p; }
        public void Home() => transform.position = hero.transform.position+hero.transform.right*.9f+Vector3.up*1.9f;
        void Update()
        {
            float dt = Time.deltaTime; if (!hero || dt <= 0) return; if (hero.Riding) { m.Show(false); glow.enabled = false; Home(); return; } m.Show(true); glow.enabled = true; float t = Time.time; Vector3 goal = hero.transform.position+Quaternion.Euler(0, Cam.Yaw, 0)*new Vector3(.95f, 1.95f+.12f*Mathf.Sin(t*1.7f), .1f)+new Vector3(Mathf.Sin(t*.9f), 0, Mathf.Cos(t*.7f))*.2f; look = hero.transform.forward;
            if (Fetch) { goal = Fetch.transform.position; look = goal-transform.position; if ((goal-transform.position).sqrMagnitude < .5f) { Fetch.Collect(hero); Fetch = null; } } else if (hero.Speed < 3) foreach (var p in Pickup.All) if (p && p.Age > 1.2f && (p.transform.position-hero.transform.position).sqrMagnitude < 500) { Fetch = p; break; }
            Vector3 d = goal-transform.position; if (d.sqrMagnitude > 2500) Home(); v = Kit.Damp(v, Vector3.ClampMagnitude(d*4.5f, 12+hero.Velocity.magnitude*1.15f), 7, dt); transform.position += v*dt;
            shot -= dt; if (target == null || !target.Alive || Kit.Chance(dt)) target = Combat.Seek(transform.position, hero.transform.forward, 28, 180);
            if (target is Foe calm && calm.Unaware) target = null;   // the pet does not spoil an ambush
            if (target != null) { look = target.Center-transform.position; if (shot <= 0 && !Fetch && !Guard.Hush) { shot = .55f; var b = Bolt.Shoot(transform.position+look.normalized*.3f, look.normalized*55, def.A*hero.Power, true, Fx.Amber, Fx.Amber, .13f); b.Aim = target; b.Turn = 200; Sfx.Play("shot_vesper", transform.position, .12f, 1.9f, 3); } }
            else { mend -= dt; if (mend <= 0 && hero.Health < hero.MaxHealth && !hero.Dead) { mend = 1; hero.Heal(def.B); Fx.Beam(transform.position, hero.Center, .08f, .3f, Fx.Lime*.6f, Fx.Teal*.5f); } }
            if (v.magnitude > 2) look = Vector3.Lerp(look.normalized, v.normalized, .5f); if (look.sqrMagnitude > .01f) transform.rotation = Kit.Damp(transform.rotation, Quaternion.LookRotation(look)*Quaternion.Euler(0, 0, -transform.InverseTransformDirection(v).x*3), 8, dt); float f = Mathf.Sin(t*(26+v.magnitude))*48, g = Mathf.Sin(t*(26+v.magnitude)-.7f)*38; if (w1l) w1l.localRotation = Quaternion.Euler(0, 0, -f); if (w1r) w1r.localRotation = Quaternion.Euler(0, 0, f); if (w2l) w2l.localRotation = Quaternion.Euler(0, 0, -g); if (w2r) w2r.localRotation = Quaternion.Euler(0, 0, g); if (head) head.localRotation = Quaternion.Euler(Mathf.Sin(t*2.3f)*8, Mathf.Sin(t*1.1f)*18, 0);
            chirp -= dt; if (chirp <= 0) { chirp = Kit.R(9, 22); Sfx.Play("motte_chirp", transform.position, .4f); }
        }
    }
}
