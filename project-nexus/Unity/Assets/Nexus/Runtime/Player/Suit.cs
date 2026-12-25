using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Nexus
{
    public enum Form { Civilian, Suit, Overdrive, Ascended }

    /// <summary>
    /// Body of the hero: civilian clothes, modular exosuit and energy form on one skeleton. Plates travel from the back pack to their
    /// place one after another, lock with a spark, and leave the same way.
    /// </summary>
    public sealed class Suit : MonoBehaviour
    {
        sealed class Plate { public Transform T; public Vector3 Home, From; public Quaternion Turn; public float Delay, K, Spin; public bool Locked, Weapon, Wing; public int Side, Row; }
        public Rig Rig { get; private set; } NxModel civ, armor; readonly List<Plate> plates = new List<Plate>(); string armorId; float t = -1, dir, dissolve, over, wing, hit, energy, aura; bool faded; public bool Busy => t >= 0; public bool Worn { get; private set; }
        public float Thrust, Fold = 1, Melt; readonly List<Transform> nozzles = new List<Transform>(), flames = new List<Transform>(); readonly List<TrailRenderer> trails = new List<TrailRenderer>(); GameObject shell, halo; Light glow; AudioSource thruster, hum; int auraKind; float auraNext; int trailStyle; Transform packCore; Looks.Paint paint; public Color Glow => paint?.Glow ?? Color.cyan;

        public static Suit Create(Transform hero)
        {
            var save = Game.Profile.Data; bool own = save.custom && Kit.Has("heroes/"+PersonLook.Body(save.person.body).Id); var civ = own ? Persona.Spawn(save.person, hero) : Kit.Spawn("heroes/juno", hero); var s = civ.gameObject.AddComponent<Suit>(); s.civ = civ; civ.Own(); s.Rig = Rig.On(civ); civ.Layer(L.Hero);
            s.glow = Kit.Child(s.Rig.Chest, "glow", new Vector3(0, .1f, .35f)).gameObject.AddComponent<Light>(); s.glow.type = LightType.Point; s.glow.range = 4; s.glow.intensity = 0; s.glow.shadows = LightShadows.None; s.thruster = Sfx.Loop("thruster_loop", s.Rig.Chest, 6); s.hum = Sfx.Loop("ascend_loop", s.Rig.Chest, 6); return s;
        }

        /// <summary>Build or rebuild the armour from the equipped items.</summary>
        public void Dress(Profile p)
        {
            string id = p.Worn(Slot.Armor) ?? "halcyon"; int pi = (int)(Catalog.Get(p.Worn(Slot.Paint))?.A ?? 0), fam = (int)(Catalog.Get(p.Worn(Slot.Shiny))?.A ?? 0); paint = Looks.Of(pi); auraKind = (int)(Catalog.Get(p.Worn(Slot.Aura))?.A ?? 0); trailStyle = (int)(Catalog.Get(p.Worn(Slot.Trail))?.A ?? 0); var resolve = Looks.Suit(pi, fam);
            if (armor && armorId == id) { armor.Paint(resolve); armor.Own(); } else
            {
                foreach (var pl in plates) if (pl.T) Destroy(pl.T.gameObject); plates.Clear(); foreach (var n in nozzles) if (n) Destroy(n.gameObject); nozzles.Clear(); flames.Clear(); trails.Clear(); if (armor) Destroy(armor.gameObject); if (shell) Destroy(shell);
                armorId = id; string path = Catalog.Get(id).Model; if (Settings.Quality == 0 && Kit.Has(path+"_lo")) path += "_lo"; armor = Kit.Spawn(path, transform, resolve); Rig.Adopt(armor); armor.Own(); Collect(); armor.Layer(L.Hero);
            }
            Looks.Trail(trailStyle, out var a, out var b); foreach (var tr in trails) { tr.sharedMaterial.SetColor("_ColorA", a); tr.sharedMaterial.SetColor("_ColorB", b); } glow.color = paint.Glow; Apply();
        }

        void Collect()
        {
            foreach (var n in armor.nodes)
            {
                int k = n.name.IndexOf("__", StringComparison.Ordinal); if (k < 0) continue; string bone = n.name.Substring(0, k), piece = n.name.Substring(k+2); var p = new Plate { T = n, Home = n.localPosition, Turn = n.localRotation, Side = piece.EndsWith("_l") ? -1 : 1, Weapon = piece.StartsWith("weapon"), Wing = piece.StartsWith("wing") }; if (p.Wing) p.Row = piece[5]-'0';
                // Order: pack, torso, shoulders and arms, hips and legs, boots, helmet last.
                float d = piece.StartsWith("back") ? .06f : piece.StartsWith("chest") ? .22f : piece.StartsWith("belt") ? .34f : piece.StartsWith("shoulder") ? .40f : piece.StartsWith("arm") ? .50f : piece.StartsWith("hand") ? .62f : piece.StartsWith("leg") ? .54f : piece.StartsWith("boot") ? .68f : piece.StartsWith("wing") ? .80f : piece.StartsWith("visor") ? .88f : .76f; p.Delay = d+UnityEngine.Random.value*.05f; p.Spin = UnityEngine.Random.Range(-160, 160); plates.Add(p);
                if (piece.StartsWith("back_nozzle")) Nozzle(n, bone, piece);
            }
            foreach (var f in new[] { Rig.FootR, Rig.FootL }) { var t = Kit.Child(f, "nozzle", new Vector3(0, -.10f, .03f)); t.localRotation = Quaternion.Euler(180, 0, 0); Flame(t, .13f, .5f); }
        }
        void Nozzle(Transform n, string bone, string piece)
        {
            int side = piece.EndsWith("_l") ? -1 : 1; var r = n.GetComponent<Renderer>(); var c = r ? n.InverseTransformPoint(r.bounds.center) : new Vector3(.12f*side, 0, -.2f); if (r is MeshRenderer) c = r.localBounds.center+Vector3.down*r.localBounds.extents.y*.7f; var t = Kit.Child(Rig.Chest, "nozzle", n.localPosition+c); t.localRotation = Quaternion.Euler(200, 0, 0); Flame(t, .20f, .85f); var tr = Fx.Trail(t, .55f, .34f, Color.white, Color.white); tr.sharedMaterial.SetVector("_P", new Vector4(2, 1, 1, 1)); tr.emitting = false; trails.Add(tr);
        }
        void Flame(Transform t, float w, float l) { nozzles.Add(t); var f = Fx.Surface(t, Fx.Cone, 16, Kit.Hex("#FFF0D0", 3.2f), Kit.Hex("#FF8A2E", 2.4f), Vector4.zero, .05f).transform; f.localScale = new Vector3(w, 0, w); f.name = l.ToString("0.00"); flames.Add(f); }

        // ---- states
        public void Wear(bool on, bool instant) { if (instant) { t = -1; Worn = on; foreach (var p in plates) { p.K = on ? 1 : 0; p.Locked = on; } dissolve = on ? 1 : 0; Apply(); return; } dir = on ? 1 : -1; t = 0; foreach (var p in plates) p.Locked = !on; if (on) { Worn = true; Fx.Ring(transform.position, Vector3.up, .2f, 2.4f, .8f, Fx.Teal, Fx.Amber, .2f); } }
        public void Set(float overdrive, float ascended) { over = overdrive; energy = ascended; }
        public void Flash(float v) => hit = Mathf.Max(hit, v);
        bool stowed; /// <summary>Wings fold into the back unit while a seat is taken.</summary>
        public void Stow(bool on) => stowed = on;
        public void Fade(bool f) { if (f == faded) return; faded = f; Apply(); }

        void Apply()
        {
            bool body = !faded; float stay = 1-Melt; civ.State(new Vector4((1-dissolve)*stay, hit, 0, 0), Melt > 0 ? new Color(3, 1.5f, .5f) : new Color(.6f, 2.6f, 2.2f)); foreach (var p in civ.parts) if (p.renderer) p.renderer.enabled = body && dissolve < .995f && Melt < .995f; if (!armor) return; armor.State(new Vector4(dissolve*stay, hit, energy, over*.35f), paint.Glow.linear*3); foreach (var p in armor.parts) if (p.renderer) { bool skin = p.renderer is SkinnedMeshRenderer; p.renderer.enabled = body && Melt < .995f && (skin ? dissolve > .005f : p.renderer.transform.localScale.x > .02f); }
        }

        static readonly Vector3 Pack = new Vector3(0, .06f, -.22f);
        public void Tick(float dt, Hero h)
        {
            if (t >= 0)
            {
                float len = dir > 0 ? 2.45f : 1.5f; t += dt/len; float u = dir > 0 ? t : 1-t; dissolve = Mathf.Clamp01((u-.10f)/.42f);
                foreach (var p in plates) { if (p.Weapon) continue; float k = Mathf.Clamp01((u-p.Delay)/.13f); p.K = k; if (dir > 0 && k >= 1 && !p.Locked) { p.Locked = true; bool heart = p.T.name.Contains("__chest"); Sfx.Play(heart ? "suit_chest" : "suit_plate", p.T.position, heart ? .9f : .6f, Mathf.Lerp(.8f, 1.35f, Mathf.InverseLerp(.2f, 1.9f, p.T.position.y-transform.position.y)), 4, heart ? .5f : .06f); if (Kit.Chance(.45f)) { Fx.Emit(Puff.Spark, p.T.position, transform.forward, .9f, 4, 3, .035f, .3f, Fx.Amber); Fx.Flare(p.T.position, .3f, .1f, Fx.Amber, Fx.Teal); } } }
                if (t >= 1) { t = -1; Worn = dir > 0; dissolve = Worn ? 1 : 0; foreach (var p in plates) if (!p.Weapon) { p.K = Worn ? 1 : 0; p.Locked = Worn; } if (Worn) { Fx.Shell(Rig.Chest.position, .4f, 2.1f, .5f, Fx.Teal, Fx.Amber); Fx.Ring(transform.position, Vector3.up, .3f, 4, .6f, Fx.Teal, Fx.White); } }
            }
            wing = Kit.Damp(wing, Fold, 7, dt); float flutter = h.Velocity.magnitude*.02f;
            foreach (var p in plates)
            {
                if (!p.T) continue; if (p.Weapon) p.K = Mathf.MoveTowards(p.K, Worn && over > .5f ? 1 : 0, dt*2.6f); if (p.Wing && t < 0) p.K = Mathf.MoveTowards(p.K, Worn && !stowed ? 1 : 0, dt*2.4f); float k = p.K; if (k <= 0) { p.T.localScale = Vector3.one*.001f; continue; } if (k >= 1 && !p.Wing) { p.T.localPosition = p.Home; p.T.localRotation = p.Turn; p.T.localScale = Vector3.one; continue; }
                float e = Kit.OutBack(k); Vector3 from = p.T.parent.InverseTransformPoint(Rig.Chest.TransformPoint(Pack)), mid = Vector3.Lerp(from, p.Home, .5f)+new Vector3(p.Side*.35f, .12f, -.12f), a = Vector3.LerpUnclamped(from, mid, e), b = Vector3.LerpUnclamped(mid, p.Home, e); if (k < 1) p.T.localPosition = Vector3.LerpUnclamped(a, b, e); else p.T.localPosition = p.Home;
                var q = p.Turn*Quaternion.Euler(p.Spin*(1-k), p.Spin*.7f*(1-k), 0); if (p.Wing) { float f = wing*(1-p.Row*.06f), w = Mathf.Sin(Time.time*(9+p.Row)+p.Row)*Mathf.Min(3, flutter*3); q = Quaternion.Euler(0, p.Side*(-38*f), p.Side*(-(46+p.Row*17)*f+w-h.Bank*.12f*p.Side))*p.Turn; } p.T.localRotation = q; p.T.localScale = Vector3.one*Mathf.Clamp01(k*2.2f);
            }
            hit = Kit.Damp(hit, 0, 9, dt); Apply();

            // Thrusters, trails, aura
            bool lit = Worn && !Busy && !faded; float th = lit ? Thrust : 0; for (int i = 0; i < flames.Count; i++) { var f = flames[i]; float.TryParse(f.name, System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.CurrentCulture, out float l); float s = th*(.85f+.15f*Mathf.Sin(Time.time*47+i*2)); f.localScale = Vector3.Lerp(f.localScale, new Vector3(l*.24f*(.6f+.4f*th), l*s*1.15f, l*.24f*(.6f+.4f*th)), 1-Mathf.Exp(-16*dt)); f.gameObject.SetActive(f.localScale.y > .02f); }
            foreach (var tr in trails) if (tr) { tr.emitting = lit && h.Flying && h.Velocity.sqrMagnitude > 90; tr.widthMultiplier = .5f+Mathf.InverseLerp(12, 70, h.Velocity.magnitude)*1.2f; } if (trailStyle == 3 && lit && h.Flying && h.Velocity.sqrMagnitude > 200 && Kit.Chance(dt*40)) Fx.Emit(Puff.Pixel, Rig.Chest.position-h.Velocity.normalized, -h.Velocity, .5f, 1, 2, .22f, 1.2f, Color.white);
            thruster.volume = Mathf.MoveTowards(thruster.volume, th*.5f*Sfx.Effects, dt*3); thruster.pitch = .75f+th*.55f; hum.volume = Mathf.MoveTowards(hum.volume, energy > .5f ? .45f*Sfx.Effects : 0, dt); glow.intensity = Mathf.MoveTowards(glow.intensity, (Worn ? .4f : 0)+energy*9+over*3, dt*14); glow.range = 4+energy*6; glow.enabled = !faded;
            Aura(dt, lit); Energy(dt);
        }
        void Aura(float dt, bool lit)
        {
            if (!lit && energy < .5f) return; auraNext -= dt; if (auraNext > 0) return; auraNext = .07f; Vector3 c = transform.position+Vector3.up*.9f, r = UnityEngine.Random.insideUnitSphere; r.y *= 1.4f; Vector3 p = c+r*.65f;
            switch (auraKind) { case 1: Fx.Emit(Puff.Spark, p, Vector3.up, .2f, 1, 1.6f, .045f, 1.1f, Fx.Amber); break; case 2: if (Kit.Chance(.12f)) Fx.Ring(transform.position+Vector3.up*Kit.R(.1f, 1.6f), Vector3.up, .35f, .95f, .9f, Fx.Teal*.6f, Fx.Cyan*.4f, .12f); break; case 3: if (Kit.Chance(.3f)) { var a = c+UnityEngine.Random.onUnitSphere*.7f; Fx.Beam(a, a+UnityEngine.Random.onUnitSphere*.7f, .12f, .09f, Fx.White, Fx.Violet, true); } break; case 4: if (Kit.Chance(.5f)) Fx.Emit(Puff.Pixel, p, Vector3.up, .6f, 1, .7f, .10f, .9f, Color.white); break; }
            if (energy > .5f) { Fx.Emit(Puff.Glow, p, Vector3.up, .15f, 1, 2.6f, .22f, .7f, Kit.Pick(Fx.Amber, Fx.White, Fx.Teal)); if (Kit.Chance(.10f)) { var a = c+UnityEngine.Random.onUnitSphere*.8f; Fx.Beam(a, a+UnityEngine.Random.onUnitSphere*.9f, .16f, .1f, Fx.White*1.5f, Fx.Amber, true); } }
        }
        void Energy(float dt)
        {
            aura = Mathf.MoveTowards(aura, energy, dt*1.6f); if (aura > .01f && !shell && armor)
            {
                shell = new GameObject("energy"); shell.transform.SetParent(transform, false); foreach (var p in armor.parts) if (p.renderer is SkinnedMeshRenderer s) { for (int i = 0; i < 2; i++) { var o = Kit.Child(shell.transform, "layer").gameObject.AddComponent<SkinnedMeshRenderer>(); o.sharedMesh = s.sharedMesh; o.bones = s.bones; o.rootBone = s.rootBone; o.localBounds = s.localBounds; o.sharedMaterial = Fx.Mat(6, i == 0 ? Kit.Hex("#FFE7B0", 3) : Fx.Teal, i == 0 ? Fx.Amber : Fx.Violet*.6f, new Vector4(.06f+.09f*i, 0, 0, 0), .05f); o.shadowCastingMode = ShadowCastingMode.Off; } }
                halo = Kit.Child(Rig.Chest, "halo", new Vector3(0, .32f, -.30f)).gameObject; for (int i = 0; i < 3; i++) { var r = Fx.Surface(halo.transform, Fx.Quad, 4, Fx.White, i == 1 ? Fx.Teal : Fx.Amber, new Vector4(.05f+.03f*i, 0, 0, 0), .05f); r.transform.localScale = Vector3.one*(.95f+.42f*i); r.transform.localPosition = Vector3.back*.05f*i; }
            }
            if (shell) { shell.SetActive(aura > .01f && !faded); halo.SetActive(aura > .01f && !faded); halo.transform.localScale = Vector3.one*Kit.OutBack(aura); halo.transform.localRotation = Quaternion.Euler(0, 0, Time.time*22); }
        }
    }
}
