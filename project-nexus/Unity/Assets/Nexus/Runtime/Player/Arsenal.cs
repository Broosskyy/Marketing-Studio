using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Three carried guns: aiming, fire modes, recoil, heat, reload with a real magazine, moving parts and the transforming Triad.</summary>
    public sealed partial class Arsenal : MonoBehaviour
    {
        sealed class Gun { public string Item; public WeaponDef D; public NxModel M; public int Ammo; public Transform Muzzle, Bolt, Mag, Hand, Eject; public Vector3 BoltHome; public float Kick, KickV, Heat; public List<Transform> Coils = new List<Transform>(); public Grip.Item Held; public int Form; public Dictionary<Transform, (Vector3 p, Quaternion q)> Rest; }
        Hero hero; readonly Gun[] guns = new Gun[3]; int cur; float cool, reload = -1, idle, charge, bloom, swapT; bool drawn, semi, visible = true, faded; Transform hold; Grip grip; string worn; AudioSource chargeSound; MeshRenderer chargeOrb; Vector3 aimPoint; ITarget aimTarget; int impact;
        [Serializable] class NodePose { public string n; public float[] p, e; } [Serializable] class FormPose { public string name; public float[] muzzle; public NodePose[] nodes; } [Serializable] class TriadFile { public FormPose[] forms; } TriadFile triad;
        Gun G => guns[cur]; public WeaponDef Def => G?.D; public int Ammo => G?.Ammo ?? 0; public string Name => G == null ? "" : Catalog.Get(G.Item).Name+(G.Item == "triad" ? " / "+Loc.T(new[] { "Rifle", "Precision", "Cannon" }[G.Form]) : ""); public string ItemId => G?.Item; public int Slot_ => cur; public bool Reloading => reload >= 0; public float ReloadProgress => reload < 0 ? 0 : reload/G.D.Reload; public bool Drawn => drawn && G != null; public bool Firing => idle < .35f && drawn; public bool CanAim => G != null && !VoxelZone.Inside; public float Zoom => hero.Shaped ? hero.Aiming ? 1.3f : 1 : G?.D.Zoom ?? 1.3f; public string AimClip => G?.Held.H.Aim ?? "aim"; public Transform Support => drawn && !hero.Blade.Swinging ? G?.Hand : null; public float Spread => G == null ? 0 : Gunplay.Spread(G.D, bloom, hero.Aiming, hero.Speed > 1.5f, !hero.Grounded && !hero.Flying, hero.Low)*(selector == Selector.Auto ? 1 : .8f)*(Game.Profile.Has("steady") ? .65f : 1); public float ChargeLevel => charge; public ITarget Target => aimTarget; public Vector3 AimPoint => aimPoint; public float Heat => G?.Heat ?? 0;

        public void Init(Hero h)
        {
            hero = h; hold = Kit.Child(h.Rig.HandR, "grip"); grip = h.Rig.Arm(h.Rig.GetComponent<NxModel>(), Fits.Of("juno")); grip.Dropped = Shed; var t = Resources.Load<TextAsset>("Data/triad"); if (t) triad = JsonUtility.FromJson<TriadFile>(t.text); h.Rig.Event += OnAnim; chargeSound = gameObject.AddComponent<AudioSource>(); chargeSound.playOnAwake = false; chargeSound.spatialBlend = 0;
        }
        public void Load()
        {
            impact = (int)(Catalog.Get(Game.Profile.Worn(Slot.Impact))?.A ?? 0); int pi = (int)(Catalog.Get(Game.Profile.Worn(Slot.Paint))?.A ?? 0), fam = (int)(Catalog.Get(Game.Profile.Worn(Slot.Shiny))?.A ?? 0); var paint = Looks.Suit(pi, fam);
            for (int i = 0; i < 3; i++)
            {
                string id = Game.Profile.Get("weapon"+(i+1)); int keep = -1; if (guns[i] != null) { if (guns[i].Item == id) keep = guns[i].Ammo; grip.Remove(guns[i].Held); Destroy(guns[i].M.gameObject); guns[i] = null; } if (id == null) continue; var d = Catalog.Gun(id); var m = Kit.Spawn(d.Model, hold, paint); m.Layer(L.Hero); foreach (var c in m.GetComponentsInChildren<Collider>()) Destroy(c); var g = new Gun { Item = id, D = d, M = m, Ammo = keep >= 0 ? keep : d.Mag, Muzzle = m.Node("muzzle"), Bolt = m.Node("bolt") ?? m.Node("slide") ?? m.Node("pump"), Mag = m.Node("mag"), Hand = m.Node("hand_l"), Eject = m.Node("eject") }; if (id == "vesper") g.Bolt = m.Node("slide"); if (id == "gravel") { g.Bolt = m.Node("pump"); g.Hand = g.Hand ?? g.Bolt; }
                if (g.Bolt) g.BoltHome = g.Bolt.localPosition; foreach (var n in new[] { "coil_1", "coil_2", "coil_3" }) if (m.Node(n)) g.Coils.Add(m.Node(n)); var l = m.Node("barrel_long"); bool evo = id == "lark_evo" || id == "arclight" || id == "longshore"; if (l) l.gameObject.SetActive(evo); var s = m.Node("barrel_std"); if (s) s.gameObject.SetActive(!evo || !l); if (evo && m.Node("muzzle_long")) g.Muzzle = m.Node("muzzle_long");
                if (id == "triad") { g.Rest = new Dictionary<Transform, (Vector3, Quaternion)>(); foreach (var n in m.nodes) g.Rest[n] = (n.localPosition, n.localRotation); } g.Held = grip.Add(m, Nexus.Grips.Get(id)); g.Held.Muzzle = g.Muzzle; guns[i] = g;
            }
            if (G == null) for (int i = 0; i < 3; i++) if (guns[i] != null) cur = i; Refresh();
        }
        /// <summary>The gun in use is in the hand, the others ride on the body. Grip moves them, here is only decided which.</summary>
        void Refresh() { for (int i = 0; i < 3; i++) if (guns[i] != null) { var g = guns[i]; g.Held.Want = i == cur && drawn; g.M.gameObject.SetActive(visible && (g.Held.Want || !faded)); } if (G != null && drawn) grip.Main = G.Held; }
        /// <summary>The camera is inside the hero: what hangs on the body disappears with it, the gun in the hand stays.</summary>
        public void Fade(bool on) { if (on == faded) return; faded = on; Refresh(); }
        /// <summary>The body under the straps changes with the armour, and while the plates fly nothing is held.</summary>
        void Dress() { bool on = hero.Suit.Worn; string id = on ? Game.Profile.Worn(Slot.Armor) ?? "halcyon" : "juno"; grip.Stow = hero.Suit.Busy && !hero.Aiming && !Firing; if (id == worn) return; worn = id; var d = Game.Profile.Data; grip.Fit = Fits.Of(on || !d.custom ? id : PersonLook.Body(d.person.body).Id); }
        void Shed(Transform mag) { var c = Instantiate(mag.gameObject, mag.position, mag.rotation).transform; c.gameObject.SetActive(true); Debris.Throw(c, hero.Velocity*.5f+Vector3.down*1.2f-hero.transform.right*.4f, 5, .4f); }
        public void Show(bool on) { visible = on; hero.Blade.Carried(on); Refresh(); } public void Holster() { if (!drawn) return; drawn = false; inspect = 0; reload = -1; charge = 0; chargeSound.Stop(); Refresh(); } public void Draw() { idle = 0; if (drawn || G == null) return; drawn = true; swapT = .16f; hero.Blade.Sheathe(); Refresh(); Sfx.Play("weapon_swap", hero.Center, .5f); }
        public void Swap(int to) { if (to == cur && drawn || guns[to] == null) return; cur = to; reload = -1; inspect = 0; selector = Selector.Auto; charge = 0; chargeSound.Stop(); drawn = false; Draw(); cool = .22f; }

        public void Tick(float dt)
        {
            Dress(); if (G == null || VoxelZone.Inside || MatterTool.Shaping) return; cool -= dt; idle += dt; swapT -= dt; bloom = Kit.Damp(bloom, 0, 7, dt); G.Heat = Mathf.MoveTowards(G.Heat, 0, dt*.35f); Target_(); grip.At = aimPoint; Handling(dt); if (hero.Busy || hero.Blade.Swinging || hero.Blade.Blocking || hero.Powers.Channeling) { if (charge > 0) { charge = 0; chargeSound.Stop(); Orb(); } return; }
            if (Controls.Down("swap") || Controls.Down("scroll_down")) for (int i = 1; i < 3; i++) if (guns[(cur+i)%3] != null) { Swap((cur+i)%3); break; } if (Controls.Down("scroll_up")) for (int i = 2; i > 0; i--) if (guns[(cur+i)%3] != null) { Swap((cur+i)%3); break; }
            if (Controls.Down("form")) { if (G.Item == "triad") Morph((G.Form+1)%3); else NextSelector(); } if (hero.Aiming) Draw(); if (Controls.Down("reload")) { if (G.Ammo >= G.D.Mag) Inspect(); else Reload(); } if (reload >= 0 && !CancelReload()) { reload += dt; if (reload >= G.D.Reload) { reload = -1; G.Ammo = G.D.Mag; loaded = false; } idle = Mathf.Min(idle, 1); return; }
            bool held = Controls.Held("fire"), down = Controls.Down("fire") || held && !semi; semi = held; if (held && !drawn) Draw(); if (!drawn || swapT > 0) return;
            if (G.D.Mode == FireMode.Charge) { if (held && G.Ammo > 0 && cool <= 0) { if (charge == 0) { chargeSound.clip = Resources.Load<AudioClip>("Audio/charge_arclight"); chargeSound.volume = .6f*Sfx.Effects; chargeSound.Play(); } charge = Mathf.Min(1, charge+dt/G.D.Charge); idle = 0; Orb(); if (charge >= 1 && Kit.Chance(dt*30)) Fx.Beam(G.Muzzle.position, G.Muzzle.position-G.Muzzle.forward*.5f+UnityEngine.Random.insideUnitSphere*.1f, .08f, .06f, Fx.White, Fx.Teal, true); } else if (charge > 0) { if (charge >= .98f) Fire(); charge = 0; chargeSound.Stop(); Orb(); } if (down && G.Ammo <= 0) Dry(); }
            else { bool go = G.D.Mode == FireMode.Auto ? Trigger(held, Controls.Down("fire")) : down || held && cool <= -.06f; if (go) { if (G.Ammo <= 0) Dry(); else if (cool <= 0) Fire(); idle = 0; } } if (idle > 7 && !hero.Aiming) Holster();
        }
        void Orb() { if (!chargeOrb) chargeOrb = Fx.Surface(G.Muzzle, Fx.Quad, 0, Fx.White, Fx.Teal, Vector4.zero, .02f); chargeOrb.enabled = charge > 0; chargeOrb.transform.localScale = Vector3.one*charge*.5f; chargeOrb.transform.rotation = Cam.View.transform.rotation; }
        void Dry() { if (cool > 0) return; cool = .3f; Sfx.Play("dry", hero.Center, .7f); Reload(); }
        public void Reload() { if (G == null || reload >= 0 || G.Ammo >= G.D.Mag) return; if (!drawn) Draw(); reload = 0; loaded = false; inspect = 0; charge = 0; chargeSound.Stop(); hero.Rig.Do("reload", AnimBank.Get("reload").Length/G.D.Reload, true); }
        void OnAnim(string e)
        {
            if (e == "check") Check(); if (G == null || reload < 0) return; if (e == "mag_out") { Sfx.Play("reload_out", hero.Center, .7f); } else if (e == "mag_in") { Sfx.Play("reload_in", hero.Center, .8f); loaded = true; G.Ammo = G.D.Mag; } else if (e == "rack") { Sfx.Play("reload_rack", hero.Center, .8f); }
        }
        void Morph(int f) { G.Form = f; G.D = Catalog.Gun(f == 0 ? "triad" : f == 1 ? "triad_precision" : "triad_cannon"); G.Ammo = G.D.Mag; cool = .5f; Draw(); var mz = G.M.Node(f == 0 ? "muzzle" : f == 1 ? "muzzle_precision" : "muzzle_cannon"); if (mz) G.Muzzle = G.Held.Muzzle = mz; Sfx.Play("weapon_form", hero.Center); hero.Rig.Do("inspect", 2.2f, true); inspect = 0; Fx.Emit(Puff.Spark, G.M.transform.position, Vector3.up, .9f, 10, 3, .03f, .3f, Fx.Teal); }

        void Target_()
        {
            Vector3 o = Cam.Position, d = Cam.Forward; float skip = Vector3.Dot(hero.Center-o, d)+.4f; o += d*Mathf.Max(0, skip); aimPoint = o+d*G.D.Range; aimTarget = null; if (Physics.SphereCast(o, .05f, d, out var h, 900, L.Shot, QueryTriggerInteraction.Ignore)) { aimPoint = h.point; aimTarget = Combat.Of(h.collider); if (aimTarget != null && (aimTarget.Side == 0 || !aimTarget.Alive)) aimTarget = null; }
            // Gentle aim help for sticks and touch only.
            if ((Controls.Pad || Controls.Touch) && aimTarget == null) { var t = Combat.Seek(o, d, G.D.Range, hero.Aiming ? 3.2f : 2.2f); if (t != null) { aimTarget = t; aimPoint = t.Center; } } if (hero.Lock != null && hero.Lock.Alive) { aimPoint = hero.Lock.Center; aimTarget = hero.Lock; }
        }
        public void Hit(ITarget t, bool crit) { hero.Charge(crit ? 90 : 45); Hud.Hitmark(crit, !t.Alive); if (crit) Sfx.Ui("hit_crit", .5f); else Sfx.Ui("hit_confirm", .35f); }

        void Fire()
        {
            var d = G.D; cool = 60f/d.Rpm*(hero.Form == Form.Overdrive ? .72f : 1); G.Ammo--; Draw(); idle = 0; Vector3 from = G.Muzzle ? G.Muzzle.position : hero.Center, eye = hero.Center+Vector3.up*.4f; if (Physics.Linecast(eye, from, L.Sight, QueryTriggerInteraction.Ignore)) from = eye; var close = Close(); if (close != null) { aimTarget = close; aimPoint = close.Center; from = hero.Center-Kit.Flat(close.Center-hero.Center).normalized*.5f+Vector3.up*.1f; } Vector3 dir = (aimPoint-from).normalized; if (close == null && Vector3.Dot(dir, Cam.Forward) < .3f) dir = Cam.Forward; Color c = d.Mode == FireMode.Projectile || d.Mode == FireMode.Charge ? Fx.Teal : hero.Form == Form.Ascended ? Fx.White : Fx.Amber; float dmg = d.Damage*hero.Power;
            Fx.Muzzle(G.Muzzle, d, c); Sfx.Play(d.Sound, from, .85f, 1, 9, .01f); if (d.Mode == FireMode.Projectile) { var b = Bolt.Shoot(from, Spreaded(dir, Spread)*d.Speed, dmg, true, Fx.White, Fx.Teal, .55f); b.Blast = d.Blast; b.Style = Boom.Plasma; b.OnHit = Hit; b.Radius = .2f; if (aimTarget != null) { b.Aim = aimTarget; b.Turn = 50; } }
            else for (int i = 0; i < d.Pellets; i++)
            {
                Vector3 v = Spreaded(dir, Spread); var h = new Hit { Damage = dmg, Gun = d, Kind = d.Mode == FireMode.Charge ? Element.Energy : Element.Kinetic, FromHero = true, Stagger = d.Damage*.35f, Push = d.Kick*1.6f }; Vector3 end = Combat.Ray(from, v, d.Range, h, L.Shot, d.Pierce, impact, Hit);
                if (d.Mode == FireMode.Charge) { Fx.Beam(from, end, .5f, .45f, Fx.White*2, Fx.Teal); Fx.Beam(from, end, .9f, .28f, Fx.White, Fx.Violet, true); Fx.Explode(end, 1.4f, Boom.Plasma, false); Fx.Warp(from, 2.4f, .25f, .06f); } else if (i%3 == 0) Fx.Beam(from+v*.4f, end, d.Pellets > 1 ? .025f : .045f, .07f, c*1.4f, c*.6f);
            }
            float k = d.Kick*(Game.Profile.Has("steady") ? .65f : 1)*(hero.Aiming ? .7f : 1); hero.Rig.Recoil(k*1.1f); grip.Shot(k); Kickback(k); Cam.Quake(from, .03f+k*.045f, 10); bloom = Gunplay.BloomAfter(d, bloom); Foe.MakeNoise(from, 26+d.Kick*16); G.KickV -= 16; G.Heat = Mathf.Min(1, G.Heat+.05f+d.Kick*.05f); Controls.Rumble(.1f+k*.15f, .2f+k*.2f, .07f);
            if (G.Eject && d.Mode != FireMode.Charge && d.Mode != FireMode.Projectile && Kit.Chance(d.Rpm > 500 ? .5f : 1)) { Fx.Emit(Puff.Chip, G.Eject.position, G.Eject.right+Vector3.up*.6f, .15f, 1, 3.2f, .022f, 1.4f, Color.white); Sfx.Play("casing", hero.transform.position, .22f, 1, 3, .12f); }
        }
        /// <summary>An enemy touching the player. The muzzle is already past it then, so the shot has to start at the body.</summary>
        ITarget Close()
        {
            ITarget best = null; float near = 1.7f; Vector3 f = Kit.Flat(Cam.Forward).normalized; foreach (var t in Combat.Targets) { if (t.Side != 1 || !t.Alive) continue; Vector3 d = t.Center-hero.Center; float m = d.magnitude; if (m < near && Vector3.Dot(Kit.Flat(d), f) > -.2f) { near = m; best = t; } } return best;
        }
        static Vector3 Spreaded(Vector3 d, float deg) { if (deg <= 0) return d; var r = UnityEngine.Random.insideUnitCircle*Mathf.Tan(deg*Mathf.Deg2Rad); var q = Quaternion.LookRotation(d); return (d+q*new Vector3(r.x, r.y, 0)).normalized; }

        public void Late(float dt)
        {
            if (G == null) return; var g = G; Kit.Spring(ref g.Kick, ref g.KickV, 0, 9, .55f, dt); g.Held.Slide = Mathf.Clamp(g.Kick*.055f, -.06f, .02f); for (int i = 0; i < g.Coils.Count; i++) g.Coils[i].Rotate(0, 0, (120+g.Heat*1400)*(i%2 == 0 ? 1 : -1)*dt, Space.Self);
            if (g.Rest != null && triad != null && triad.forms.Length > g.Form) foreach (var n in triad.forms[g.Form].nodes) { var t = g.M.Node(n.n); if (!t || !g.Rest.TryGetValue(t, out var r)) continue; /* the long stock slides in while the gun is loaded or looked at, there is no room for it between arm and chest */ t.localPosition = Kit.Damp(t.localPosition, t == g.Held.Stock && grip.Handled ? r.p : r.p+new Vector3(n.p[0], n.p[1], n.p[2]), 9, dt); t.localRotation = Kit.Damp(t.localRotation, r.q*Quaternion.Euler(n.e[0], n.e[1], n.e[2]), 9, dt); }
        }
    }
}
