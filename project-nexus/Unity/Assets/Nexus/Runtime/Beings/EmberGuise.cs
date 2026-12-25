using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// The ember giant: four metres of broken basalt around a core that never went out, organ pipes of stone on the shoulders. Hard while it stands, soft while it strikes: at rest the
    /// crust closes and takes most of a blow, every swing tears it open and shows the glow. The heat between the plates is its charge, its life and its mood.
    /// It has the capsule of a person. Under a low roof it pulls itself together until it fits.
    /// </summary>
    public sealed partial class EmberGuise : Guise
    {
        const float Tall = 4.1f;
        Transform root; NxModel body; Rig rig; Light lamp; readonly List<(Material M, int Kind)> skins = new List<(Material, int)>(); readonly List<Material> magma = new List<Material>(); Material eye;
        float size = 1, room = 1, roomT, came = 1, air, stagger, glow = 1, footR = 1, footL = 1; bool wasFirm = true, upR, upL; public Rig Rig => rig;
        static readonly Color Hot = new Color(3.1f, .56f, .045f), White = new Color(4.2f, 1.7f, .34f), Dull = new Color(.85f, .10f, .012f), Ash = new Color(.34f, .31f, .33f, .5f), Dust = new Color(.66f, .58f, .50f, .62f);

        public static Material Of(string slot)
        {
            switch (slot.Replace("ember_", ""))
            {
                case "crust": return PilotMats.Of("ember_crust", "#4A4654", "rock", .55f, .05f, .40f, "#A79AA0", .8f);
                case "column": return PilotMats.Of("ember_column", "#7C7788", "rock", .8f, .05f, .34f, "#C9BFC4", .8f);
                case "magma": return PilotMats.Of("ember_magma", "#1A0703", null, 1, 0, .35f, null, 0, 0, "surface", "#FF4408", 1.7f);
                case "eye": return PilotMats.Of("ember_eye", "#FFE9B0", null, 1, 0, .4f, null, 0, 0, "surface", "#FFE08A", 4.5f);
            }
            return PilotMats.Iron;
        }
        static int Order(string n) => n.Contains("magma") ? 0 : n.Contains("crust") ? 1 : n.Contains("column") ? 2 : 3;

        protected override void Build()
        {
            root = Kit.Child(Space, "ember"); root.SetPositionAndRotation(Pos, Me.rotation); body = Kit.Spawn("beings/ember", root, Of); body.Own(); foreach (var c in body.GetComponentsInChildren<Collider>()) Object.Destroy(c);
            foreach (var m in body.Mine) { skins.Add((m, Order(m.name))); if (m.name.Contains("magma")) magma.Add(m); else if (m.name.Contains("eye")) eye = m; }
            rig = Rig.On(body, Gaits.Get("golem")); lamp = Kit.Child(Space, "lamp").gameObject.AddComponent<Light>(); lamp.type = LightType.Point; lamp.range = 8; lamp.color = new Color(1, .45f, .14f); lamp.shadows = LightShadows.None; lamp.intensity = 0;
            footR = Foot(rig.FootR); footL = Foot(rig.FootL); if (Live) body.Layer(L.Hero); rig.Play("idle_golem", 0); Visible(!Hidden); Matter(Stage ? 1 : 0);
        }
        float Foot(Transform f) => root.InverseTransformPoint(f.position).y;

        // ---- every frame
        protected override void Move(float dt)
        {
            if (dt > 0) { Room(dt); Body_(Mathf.Min(dt, .05f)); } Farther = K < 1 ? -2.4f*(1-K) : erupt > 0 ? 1.6f : 0; if (K < 1) Change(dt); else if (came < 1) Matter(1);
            float s = size*(K < 1 ? grow : 1); root.SetPositionAndRotation(Pos, Me.rotation); root.localScale = Vector3.one*s; rig.Tick(dt); if (dt > 0) { Plough(dt); Rocks(dt); Pillars(dt); Shine(dt); if (Live && K >= 1) { Tread(rig.FootR, footR, ref upR); Tread(rig.FootL, footL, ref upL); } }
        }
        /// <summary>Nothing of it reaches through a ceiling: what is above decides how tall it stands.</summary>
        void Room(float dt)
        {
            if (!Live) return; roomT -= dt; if (roomT <= 0) { roomT = .12f; room = Physics.SphereCast(Pos+Vector3.up*.9f, .45f, Vector3.up, out var w, Tall, L.Sight, QueryTriggerInteraction.Ignore) ? Mathf.Clamp((w.distance+1.2f)/Tall, .46f, 1) : 1; } size = Mathf.MoveTowards(size, room, dt*(room < size ? 3.2f : .8f));
        }
        void Tread(Transform foot, float rest, ref bool up)
        {
            float y = root.InverseTransformPoint(foot.position).y-rest; if (y > .11f) { up = true; return; } if (!up || y > .055f || !Firm) return; up = false; Vector3 p = foot.position; p.y = Pos.y; float hard = Mathf.InverseLerp(1, 8, Fast);
            Stomp(p, .35f+.65f*hard);
        }
        /// <summary>How often a foot has come down with weight, for the tests.</summary>
        public int Stomps { get; private set; } float dashing; Vector3 dashAt;
        /// <summary>Nine hundred kilograms on one foot: dust that is pressed out sideways, chips, a crack that glows and goes out, a short shake. k 0..1.</summary>
        void Stomp(Vector3 p, float k)
        {
            Stomps++; Vector3 n = Vector3.up; if (Kit.Ground(p+Vector3.up*.5f, out var g, .2f, 2)) { p = g.point; n = g.normal; } Fx.Scorch(p, n, (1.1f+1.3f*k)*size, Hot*(.35f+.5f*k), 2.2f+1.6f*k);
            for (int i = 0; i < 5; i++) { float a = i*1.2566f+Clock*3; Fx.Smoke(p+new Vector3(Mathf.Cos(a), .12f, Mathf.Sin(a))*(.45f+.35f*k), .60f+.55f*k, Dust, 1, .9f+.6f*k); }
            Fx.Emit(Puff.Chip, p, n, .8f, 2+(int)(6*k), 3+2.5f*k, .055f, .9f, Color.white, .45f); if (k > .6f) Fx.Shock(p, 1.6f+1.4f*k, .3f, Ash*.8f); Cam.Quake(p, .10f+.16f*k, 26); glow = Mathf.Max(glow, 1+.35f*k);
        }
        /// <summary>A dash is a slide of rock: it tears the ground open as long as it lasts.</summary>
        void Plough(float dt)
        {
            if (dashing <= 0) return; dashing -= dt; if ((Pos-dashAt).sqrMagnitude > 1.2f && Firm) { dashAt = Pos; Stomp(Pos, .7f); } if (dashing <= 0 && Firm) Stomp(Pos+Me.forward*.7f, 1);
        }
        void Body_(float dt)
        {
            Vector3 v = Kit.Flat(Vel), local = Quaternion.Inverse(Me.rotation)*v; float sp = v.magnitude; bool firm = Firm; stagger = Mathf.MoveTowards(stagger, 0, dt); rig.LocalVelocity = local; rig.Feet = firm; rig.Speed = 1; rig.AimWeight = 0; rig.Lean = Kit.Damp(rig.Lean, 0, 5, dt); rig.LeanForward = Kit.Damp(rig.LeanForward, firm ? Mathf.Clamp(local.z*1.1f, -4, 9) : 0, 5, dt);
            // Crust: closed after a moment without moving, open while it strikes. Heat goes down slowly by itself.
            Crust = Mathf.MoveTowards(Crust, Guarding ? 1 : Now != null || sp > 2 ? 0 : .8f, dt*(Guarding ? 5 : Now != null ? 6 : 1.1f)); if (Now == null) Heat = Mathf.MoveTowards(Heat, 0, dt*.028f);
            if (K < 1 && On) { rig.Hold(null); rig.Play(K < .72f ? "boss_kneel" : "idle_golem", .3f); return; }
            rig.Hold(Guarding && Now == null ? "block" : null, 1, .18f);
            if (firm) { if (!wasFirm) { float hard = Mathf.Clamp01(-air/16); if (hard > .25f && Now == null) rig.Do("land_heavy", .95f); } if (sp > .3f) rig.Go(local, Guarding); else rig.Play(Weak > .3f ? "wary" : "idle_golem", .35f); air = 0; }
            else { air = Live ? H.Velocity.y : 0; rig.Play(air > 2.6f ? "air_up_heavy" : air > -4 ? "air_top_heavy" : "air_down_heavy", .25f); }
            wasFirm = firm;
        }
        /// <summary>What glows between the plates: darker behind a closed crust, white when it is full of heat, in fits and starts when it is nearly beaten.</summary>
        void Shine(float dt)
        {
            float beat = Weak > 0 ? Mathf.Lerp(1, .25f+.75f*Mathf.Pow(Mathf.Abs(Mathf.Sin(Clock*(2+3*Weak))), 2), Weak) : .88f+.12f*Mathf.Sin(Clock*1.3f); glow = Kit.Damp(glow, 1, 3.5f, dt); float ready = Live && H.Ult >= 1 ? .35f+.25f*Mathf.Sin(Clock*3) : 0, open = (1-.62f*Crust)*glow*beat+ready+.5f*Heat;
            Color c = Color.Lerp(Color.Lerp(Dull, Hot, .55f+.45f*open), White, Mathf.Clamp01(Heat*.7f+(glow-1)*.35f))*Mathf.Max(.12f, open)*fire; foreach (var m in magma) { m.SetColor(Kit.EmissionId, c); if (K >= 1 && Flash <= 0) { m.SetVector(Kit.StateId, new Vector4(1, 0, .55f+.45f*Heat, 0)); m.SetColor(Kit.RevealId, new Color(2.7f, .95f, .12f)*(.35f+open)*fire); } }
            if (eye) eye.SetColor(Kit.EmissionId, Color.Lerp(new Color(5, 3.4f, 1.3f), White, Heat)*(.35f+.65f*beat)*fire); lamp.transform.position = root.TransformPoint(new Vector3(0, 2.3f, 1.1f)); lamp.intensity = Hidden ? 0 : (1.0f+2.2f*Heat+1.4f*(glow-1))*(1-.5f*Crust)*fire*came*2; lamp.enabled = lamp.intensity > .02f;
            if (Hidden || K < 1 || !Live && Random.value > .3f) return; if (Random.value < dt*(4+30*Heat)) Fx.Emit(Puff.Spark, Pipe(), Vector3.up, .35f, 1, 1.6f+2*Heat, .05f, 1.2f, Hot, .3f); if (Random.value < dt*(1.2f+7*Heat)) Fx.Smoke(Pipe(), .28f+.3f*Heat, new Color(.30f, .28f, .32f, .28f), 1, 1.6f);
        }
        /// <summary>The open end of one of the pipes.</summary>
        Vector3 Pipe() { bool l = Random.value < .65f; var a = rig.Joint(l ? "arm_l" : "arm_r"); if (!a) a = rig.Chest; return a.position+root.TransformVector(new Vector3(Kit.R(-.2f, .5f)*(l ? -1 : 1), l ? 1.05f : .75f, Kit.R(-.55f, 0))); }

        // ---- becoming and leaving
        float grow = 1, fire = 1;
        /// <summary>First the core, then the plates close over it, then the pipes grow, last of all it opens its eyes.</summary>
        void Matter(float k)
        {
            came = k; foreach (var (m, o) in skins) { float a = o == 0 ? 0 : o == 1 ? .18f : o == 2 ? .52f : .86f, x = Mathf.Clamp01((k-a)/(o == 0 ? .2f : o == 3 ? .1f : .4f)); m.SetVector(Kit.StateId, new Vector4(x, 0, 0, 0)); m.SetColor(Kit.RevealId, Hot); }
        }
        const float In0 = .45f/1.95f, In1 = 1.40f/1.95f;
        void Change(float dt)
        {
            float p = K; if (Leaving) { float u = Kit.Ease(p*1.5f); Matter(1-u); grow = 1-.45f*u; fire = 1-u*.6f; return; }
            float g = Mathf.InverseLerp(0, In0, p), stones = Mathf.InverseLerp(In0, In1, p); Matter(p < In0 ? 0 : Mathf.Max(.02f, stones)); grow = Mathf.Lerp(.42f, 1, Kit.Ease(Mathf.InverseLerp(In0, .86f, p))); fire = 1; if (p > In0) glow = Mathf.Max(glow, 2.4f); if (dt <= 0) return;
            if (p < In0) { for (int i = 0; i < 2; i++) { float a = Random.value*6.283f, r = Kit.R(.4f, 3.2f); Vector3 q = Pos+new Vector3(Mathf.Cos(a)*r, .05f, Mathf.Sin(a)*r); Fx.Emit(Puff.Spark, q, Vector3.up, .3f, 1, 2.5f+3*g, .06f, .6f, Hot); } if (Random.value < dt*16) Fx.Smoke(Pos+Random.insideUnitSphere*1.8f, .5f, Ash, 2, 1); }
        }
        public override void Mark(string name)
        {
            Vector3 c = Pos+Vector3.up*1.4f;
            switch (name)
            {
                case "gather":
                    {
                        Sfx.Play("ember_gather", Mid, 1, 1, 16); Fx.Scorch(Pos, Vector3.up, 2.6f, Hot, 5); if (Live) Cam.Quake(Mid, .12f, 16); if (!Live) break;
                        for (int i = 0; i < 10; i++) { float a = i*.628f+Kit.R(-.2f, .2f); var r = Take(); if (r == null) break; r.T.position = Pos+new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a))*Kit.R(2, 3.3f)-Vector3.up*.2f; r.Kind = 2; r.Life = .5f+.055f*i; r.Age = -.02f*i; r.From = r.T.position; r.Size = Kit.R(.45f, .85f); r.At = new Vector3(Mathf.Cos(a)*.5f, .7f+.19f*i, Mathf.Sin(a)*.4f); } break;
                    }
                case "burst": Sfx.Play("ember_burst", Mid, 1, 1, 22); Fx.Shell(c, .4f, 4.4f, .4f, Hot*.8f, Fx.White); Fx.Flare(c, 6, .3f, Hot, Fx.White); Fx.Light(c, new Color(1, .5f, .18f), 10, 15, .55f); Fx.Beam(Pos, Pos+Vector3.up*10, 1.2f, .5f, Hot*.9f, Fx.White); Fx.Shock(Pos, 4, .5f, Hot); Fx.Emit(Puff.Fire, Pos, Vector3.up, .8f, 16, 5, .5f, .6f, Hot, .8f); if (Live) { Cam.Quake(Mid, .28f, 22); Cam.Punch(1); } rig.Cancel(); break;
                case "stone": Sfx.Play("ember_block", Mid, .9f, Kit.R(.8f, 1.1f), 10); Fx.Smoke(c+Random.insideUnitSphere, .6f, Ash, 3, .8f); if (Live) Cam.Quake(Mid, .10f, 14); break;
                case "pipes": Sfx.Play("ember_column", Mid, 1, .8f, 12); glow = 2.5f; break;
                case "eyes": Sfx.Play("ember_rise", Mid, 1, 1, 20); glow = 3; rig.Do("boss_call", 1.5f, true, .3f); for (int i = 0; i < 8; i++) Fx.Emit(Puff.Spark, Pipe(), Vector3.up, .3f, 5, 6, .07f, .9f, Hot, .2f); break;
                case "done": if (Leaving) { Sfx.Play("ember_block", Mid, .6f, .7f); break; } K = 1; Sfx.Play("ember_land", Mid, 1, .85f, 18); Fx.Wave(Pos+Vector3.up*.15f, 7.5f, .7f, Hot*.5f, Fx.White); Fx.Shock(Pos, 7.5f, .8f, Hot); Fx.Smoke(Pos, 1.7f, Ash, 9, 1.7f); Fx.Emit(Puff.Chip, Pos, Vector3.up, 1, 22, 8, .10f, 1.4f, Color.white, 1.2f); if (Live) Cam.Quake(Mid, .42f, 30); Heat = Mathf.Max(Heat, .35f); break;
                case "open": Sfx.Play("ember_open", Mid, 1, 1, 14); Fx.Flare(c, 3.4f, .3f, Hot, Fx.White); Fx.Smoke(Pos+Vector3.up, 1.5f, Ash, 9, 1.4f); Fx.Emit(Puff.Chip, c, Vector3.up, 1, 26, 5, .12f, 1.3f, Color.white, .8f); break;
            }
        }

        // ---- being hit, going down
        public override float Through(in Hit h, bool front) => Guarding ? front ? .16f : .5f : 1-.5f*Crust;
        public override void Struck(in Hit h, float share)
        {
            base.Struck(h, share); Vector3 p = h.Point.sqrMagnitude > .1f ? h.Point : Mid, n = -h.Dir; p += n*.45f+Vector3.up*.5f; Heat = Mathf.Min(1, Heat+share*.8f);
            if (Crust > .45f) { Sfx.Play("ember_block", p, .9f, Kit.R(.9f, 1.1f), 9, .05f); Fx.Emit(Puff.Chip, p, n, .7f, 6, 5, .06f, .8f, Color.white); Fx.Smoke(p, .3f, Ash, 2, .6f); rig.Jolt(h.Dir, .5f); return; }
            Sfx.Play("ember_hit", p, .95f, Kit.R(.92f, 1.08f), 9, .05f); Fx.Emit(Puff.Spark, p, n, .8f, 10, 6, .06f, .5f, Hot); Fx.Emit(Puff.Chip, p, n, .8f, 8, 6, .08f, 1, Color.white); rig.Jolt(h.Dir, .6f+share*5); if (h.Heavy && Now == null && stagger <= 0) { stagger = 1; rig.Do("hit", .8f, !Firm); }
        }
        public override void Down() { base.Down(); fire = .1f; Sfx.Play("ember_fall", Mid, 1, 1, 18); rig.Do("death", .8f, false, 99); Fx.Smoke(Pos, 1.8f, Ash, 10, 2); Fx.Emit(Puff.Chip, Pos+Vector3.up*2, Vector3.up, 1, 26, 5, .13f, 1.6f, Color.white, 1); if (Live) Cam.Quake(Mid, .3f, 20); Heat = 0; }
        public override void Moved(string what, float how = 0)
        {
            switch (what)
            {
                case "jump": rig.Play("air_up_heavy", .1f); Fx.Smoke(Pos, .9f, Ash, 5, 1); Fx.Emit(Puff.Chip, Pos, Vector3.up, .8f, 8, 5, .07f, .9f, Color.white, .5f); Cam.Quake(Mid, .1f, 12); break;
                case "dash": rig.Do("shield_bash", 1.5f, true); dashing = .42f; dashAt = Pos; Stomp(Pos-Me.forward*.5f, 1); Sfx.Play("ember_stamp", Mid, .7f, 1.15f, 14); glow = 1.8f; break;
                case "land": if (how > 6) { float k = Mathf.InverseLerp(6, 20, how); Fx.Smoke(Pos, .9f+k, Ash, 6, 1.2f); Fx.Shock(Pos, 2+3*k, .4f, Hot*k); Fx.Emit(Puff.Chip, Pos, Vector3.up, .9f, 12, 6, .08f, 1, Color.white, .8f); Cam.Quake(Mid, .2f+.3f*k, 20); } break;
                case "guard": Sfx.Play("ember_block", Mid, .6f, .8f, 8); break;
            }
        }
        protected override void Lit(Vector4 s) { foreach (var (m, k) in skins) if (k is 1 or 2) m.SetVector(Kit.StateId, s); }
        protected override void Visible(bool on) { if (body) body.Show(on); if (lamp) lamp.enabled = false; if (!on) foreach (var r in rocks) if (r.Kind == 1) r.Free(); }
        public override void Drop() { foreach (var r in rocks) r.Free(); base.Drop(); }
    }
}
