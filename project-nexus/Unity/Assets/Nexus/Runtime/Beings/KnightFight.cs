using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>How the knight fights: three heavy cuts, a charge behind the shield, a leap that ends in the ground, a promise that names enemies, and the circle. Light in the blade is earned by blows and parries.</summary>
    public sealed partial class KnightGuise
    {
        /// <summary>0..1, light in the blade. Full, the last blow of the chain sends it out.</summary>
        public float Charge { get; private set; }
        bool ramming; readonly List<ITarget> run = new List<ITarget>(); static readonly List<ITarget> near = new List<ITarget>(); float circle; int beat; Vector3 heart; Vector3 aim;
        public override float Pace => Now == null ? Guarding ? .5f : Chase : Now.Id == "ram" || Now.Id == "verdict" ? 0 : Now == Def.Ultimate ? 0 : Now.Heavy ? .22f : .38f;

        public override float Leap => 2.4f; protected override float Hunter => .45f;
        /// <summary>A clip runs as fast as its blow has to land.</summary>
        void Swing(string clip, float hit, string mark = "hit") => rig.Do(clip, Mathf.Clamp(Telegraph.Moment(clip, mark)/Mathf.Max(.05f, hit), .45f, 2.2f));
        void Close_In(float reach, float push) { float gap = Turn(reach+4); if (gap > reach-1.5f) H.Velocity += Ahead*Mathf.Min((gap-reach+1.9f)*4, push); else if (gap < 0) H.Velocity += Ahead*2.5f; }

        protected override void Start(BeingAct a)
        {
            cutting = false; ramming = false;
            switch (a.Id)
            {
                case "cut_down": Close_In(a.Reach, 14); Swing("melee_1", a.Hit); Sfx.Play("oath_swing", Mid, .9f, 1, 8); break;
                case "cut_back": Close_In(a.Reach, 14); Swing("melee_2", a.Hit); Sfx.Play("oath_swing", Mid, .9f, 1.1f, 8); break;
                case "cut_over": Close_In(a.Reach, 15); Swing("melee_3", a.Hit); Sfx.Play("oath_heavy", Mid, 1, 1, 10); break;
                case "ram": Facing = Cam.Yaw; Turn(a.Reach+3); run.Clear(); ramming = true; Swing("shield_bash", .5f); Sfx.Play("oath_ram", Mid, 1, 1, 14); lightK = 2.4f; cape.Lift = .5f; break;
                case "verdict":
                    {
                        float gap = Turn(10); Vector3 to = Prey != null ? Prey.Center-Ahead*1.3f : H.Center+Ahead*5; Vector3 d = Kit.Flat(to-H.Center); aim = d.sqrMagnitude > .01f ? d : Ahead; H.Leap(Vector3.ClampMagnitude(aim/(a.Hit*.92f), 15)+Vector3.up*8.4f); Swing("melee_3", a.Hit); Sfx.Play("oath_heavy", Mid, 1, .8f, 12); Fx.Smoke(Pos, .8f, new Color(.7f, .66f, .6f, .45f), 5, .9f); cape.Lift = .8f; H.Invulnerable = Mathf.Max(H.Invulnerable, .25f); break;
                    }
                case "promise": rig.Do("salute", 1.5f, true); Sfx.Play("oath_vow", Mid, 1, 1, 14); lightK = 3; break;
                case "circle": Facing = Cam.Yaw; Swing("melee_3", a.Hit); Sfx.Play("oath_circle", Mid, 1, 1, 24); H.Invulnerable = Mathf.Max(H.Invulnerable, 1.1f); Cam.Quake(Mid, .2f, 24); lightK = 4; break;
            }
        }
        protected override void During(BeingAct a, float dt)
        {
            if (a.Kind == Element.Blade && a.Beats <= 1) cutting = T > a.Hit-.15f && T < a.Hit+.14f;
            if (a.Id == "ram") Ram(a, dt); else if (a.Id == "verdict") { if (T > .30f) H.Velocity += Vector3.down*42*dt; }
            else if (a == Def.Ultimate) { H.Velocity = new Vector3(0, Mathf.Min(0, H.Velocity.y), 0); if (T < a.Hit) for (int i = 0; i < 2; i++) { float q = Random.value*6.283f; Vector3 o = Pos+new Vector3(Mathf.Cos(q), 0, Mathf.Sin(q))*Kit.R(2, 6)+Vector3.up*.2f; Fx.Emit(Puff.Spark, o, (tip.position-o).normalized, .05f, 1, 13, .06f, .35f, Gold); } }
        }
        void Ram(BeingAct a, float dt)
        {
            bool go = T > .10f && T < a.Length-.16f; ramming = T < a.Length-.10f; if (!go) { H.Velocity *= Mathf.Exp(-8*dt); return; } Vector3 f = Ahead; H.Velocity = f*17+Vector3.up*Mathf.Min(0, H.Velocity.y);
            if (Random.value < dt*45) Fx.Emit(Puff.Spark, shield.transform.position+f*.3f+Random.insideUnitSphere*.4f, -f+Vector3.up*.3f, .3f, 2, 6, .05f, .3f, Gold); near.Clear(); Combat.Around(Mid+f*.9f, 1.5f, 1, near);
            foreach (var t in near.ToArray())
            {
                if (!t.Alive) continue; if (run.Contains(t)) { if (t is Foe g) g.Steer(f*17, 60*dt, .12f); continue; } run.Add(t); bool first = run.Count == 1; Hurt(t, a.Damage, a, f, Element.Impact, first, .4f); Sfx.Play("oath_crash", t.Center, 1, Kit.R(.93f, 1.07f), 12, .04f); Fx.Strike(t.Center-f*.4f, -f, f, 0, 0, Element.Impact, 1.4f, 1, true); Fx.Flare(t.Center-f*.4f, 2.2f, .14f, Gold, Fx.White); Cam.Punch(.9f); Cam.Quake(Mid, .2f, 12); Game.HitStop(first ? .06f : .02f); Charge = Mathf.Min(1, Charge+.2f);
            }
            if (Physics.SphereCast(Mid, .3f, f, out var w, .6f, L.Sight, QueryTriggerInteraction.Ignore) && w.normal.y < .5f)
            {
                // Whoever is between the shield and a wall has it worst.
                foreach (var t in run) if (t.Alive && (t.Center-Mid).sqrMagnitude < 7) Hurt(t, a.Damage*.6f, a, f, Element.Impact, true); Fx.Hit(w.point, w.normal, Fx.On(w), 2); Fx.Smoke(w.point, .9f, new Color(.7f, .66f, .6f, .5f), 6, 1); Sfx.Play("oath_crash", w.point, 1, .8f, 16); Cam.Quake(Mid, .4f, 20); Break(); rig.Do("block_hit", 1); H.Velocity = -f*4;
            }
        }
        protected override void Strike(BeingAct a)
        {
            switch (a.Id)
            {
                case "cut_down": case "cut_back": case "cut_over":
                    {
                        bool last = a.Id == "cut_over", full = last && Charge >= 1; int n = Arc(a, Mid, Ahead, Element.Blade, full ? 1.25f : 1); if (n > 0) { Charge = Mathf.Min(1, Charge+.17f*Mathf.Min(n, 2)); Cam.Punch(last ? 1.1f : .55f); Game.HitStop(last ? .07f : .035f); foreach (var t in Hits) { Vector3 d = Kit.Flat(t.Center-Mid).normalized; Sfx.Play(last ? "oath_cleave" : "oath_cut", t.Center, .95f, Kit.R(.94f, 1.07f), 9, .03f); Fx.Emit(Puff.Spark, t.Center-d*.3f, d+Vector3.up*.4f, .7f, last ? 18 : 9, 8, .05f, .35f, Gold); } }
                        if (last) { Vector3 p = Pos+Ahead*2.1f; if (Kit.Ground(p+Vector3.up, out var g, 1, 3)) { Fx.Hit(g.point, g.normal, Fx.On(g), 1.6f); Fx.Smoke(g.point, .6f, new Color(.7f, .66f, .6f, .45f), 4, .8f); } Cam.Quake(p, .22f, 12); } if (full) Release(a); break;
                    }
                case "ram": break;
                case "verdict":
                    {
                        Vector3 p = Pos+Ahead*1.2f; if (Kit.Ground(p+Vector3.up, out var g, 1, 4)) p = g.point; int n = Arc(a, Mid, Ahead, Element.Blade); foreach (var t in Hits) (t as Foe)?.Lift(.35f, 1.2f); bool full = Charge >= 1; Sfx.Play("oath_verdict", p, 1, 1, 20); Fx.Shock(p, 5.2f, .5f, Gold); Fx.Wave(p+Vector3.up*.1f, 5, .45f, Gold*.5f, Fx.White); Fx.Flare(p+Vector3.up*.5f, 4, .2f, Gold, Fx.White); Fx.Scorch(p, Vector3.up, 2.2f, Gold, 9); Fx.Smoke(p, 1.2f, new Color(.7f, .66f, .6f, .55f), 9, 1.3f); Fx.Emit(Puff.Chip, p, Vector3.up, .8f, 16, 8, .09f, 1.3f, Color.white, .5f); Fx.Light(p+Vector3.up, new Color(1, .78f, .4f), 7, 11, .35f); Cam.Quake(p, .5f, 26); Cam.Punch(1.6f); Game.HitStop(n > 0 ? .08f : .03f); Foe.MakeNoise(p, 30); if (n > 0) Charge = Mathf.Min(1, Charge+.34f); break;
                    }
                case "promise": Name_(a); break;
                case "circle": Open(a); break;
            }
        }
        protected override void Finish(BeingAct a, bool broken) { cutting = ramming = false; if (broken && K >= 1) rig.Stop(); }

        /// <summary>The light leaves the blade: a crescent that runs ahead over the ground and through everybody.</summary>
        void Release(BeingAct a)
        {
            Charge = 0; Vector3 f = Ahead, from = Mid+f*.8f; Sfx.Play("oath_release", from, 1, 1, 18); float far = 11; if (Physics.SphereCast(Mid, .25f, f, out var w, far, L.Sight, QueryTriggerInteraction.Ignore)) far = w.distance; for (int i = 0; i < 5; i++) { Vector3 p = Pos+f*(1.6f+far*i/5f)+Vector3.up*.7f; Fx.Ring(p, (f+Vector3.up*.18f).normalized, .5f, 1.5f+i*.16f, .20f+i*.055f, Gold*1.2f, Pale, .22f); Fx.Emit(Puff.Spark, p, f+Vector3.up*.3f, .5f, 7, 9, .06f, .4f, Gold, .6f); }
            Fx.Ray(from, from+f*far, .55f, Pale, Gold, .22f, false); Fx.Light(from+f*3, new Color(1, .78f, .4f), 8, 12, .35f); Cam.Quake(Mid, .35f, 18); Cam.Punch(1.4f); near.Clear(); Combat.Around(Mid+f*far*.5f, far*.5f+1.5f, 1, near);
            foreach (var t in near.ToArray()) { if (!t.Alive || Hits.Contains(t)) continue; Vector3 d = t.Center-Mid; float on = Vector3.Dot(d, f); if (on < 0 || on > far+1 || (d-f*on).magnitude > 1.5f+t.Radius || Physics.Linecast(Mid, t.Center, L.Sight, QueryTriggerInteraction.Ignore)) continue; Hurt(t, a.Damage*.7f, a, f, Element.Energy, true); Fx.Flare(t.Center, 1.8f, .14f, Gold, Fx.White); }
        }

        // ---- promise: enemies that are named
        sealed class Vow { public ITarget T; public float Left; public Transform Sign; public MeshRenderer R; }
        readonly Vow[] vows = { new Vow(), new Vow(), new Vow(), new Vow() }; Material vowSkin;
        protected override float Worth(ITarget t) { foreach (var v in vows) if (v.T == t && v.Left > 0) return 1.35f; return 1; }
        void Name_(BeingAct a)
        {
            near.Clear(); Combat.Around(Mid, a.Reach, 1, near); near.RemoveAll(t => !t.Alive || Physics.Linecast(Mid, t.Center, L.Sight, QueryTriggerInteraction.Ignore)); near.Sort((x, y) => (x.Center-Mid).sqrMagnitude.CompareTo((y.Center-Mid).sqrMagnitude)); Fx.Ring(Pos+Vector3.up*.2f, Vector3.up, .6f, a.Reach, .5f, Gold, Pale, .05f);
            if (!vowSkin) { vowSkin = Mine(new Material(Kit.Sh("Aura"))); vowSkin.SetFloat("_Mode", 4); vowSkin.SetFloat("_Cull", 0); vowSkin.SetColor("_A", Gold*1.6f); vowSkin.SetColor("_B", Gold*.4f); vowSkin.SetColor("_Dark", new Color(0, 0, 0, .4f)); }
            for (int i = 0; i < 4; i++) { var v = vows[i]; if (!v.Sign) { v.Sign = Kit.Child(Space, "vow_"+i); v.Sign.gameObject.AddComponent<MeshFilter>().sharedMesh = OrbitGuise.Flat(48); v.R = v.Sign.gameObject.AddComponent<MeshRenderer>(); v.R.sharedMaterial = vowSkin; v.R.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; } bool on = i < near.Count; v.T = on ? near[i] : null; v.Left = on ? 9 : 0; v.R.enabled = on; if (!on) continue; /* A named one cannot keep its distance. */ float gap = Kit.Flat(Mid-v.T.Center).magnitude; if (v.T is Foe g && gap > 3.5f) g.Steer(Kit.Flat(Mid-v.T.Center).normalized*Mathf.Min(17, gap*1.9f)+Vector3.up*3, 1, .45f); Fx.Ray(tip.position, v.T.Center, .10f, Pale, Gold, .25f); Fx.Flare(v.T.Center, 1.4f, .2f, Gold, Fx.White); }
            Charge = Mathf.Min(1, Charge+.25f*Mathf.Min(4, near.Count)); if (near.Count == 0) Hud.Note(Loc.T("Nothing in reach"));
        }
        void Promise(float dt)
        {
            for (int i = 0; i < 4; i++)
            {
                var v = vows[i]; if (v.Left <= 0) continue; v.Left -= dt; if (v.T == null || !v.T.Alive) { v.Left = 0; v.R.enabled = false; H.Shield = Mathf.Min(H.MaxShield, H.Shield+24); Sfx.Play("oath_kept", Mid, .9f, 1+.06f*i, 10); lightK = 3; Fx.Flare(Pos+Vector3.up*1.35f, 2, .25f, Gold, Fx.White); continue; }
                if (v.Left <= 0) { v.R.enabled = false; continue; } v.R.enabled = !Hidden; v.Sign.position = v.T.Center+Vector3.up*(v.T.Radius+1.05f); v.Sign.rotation = Quaternion.LookRotation(Cam.View.transform.up, -Cam.Forward); v.Sign.localScale = Vector3.one*.42f*Mathf.Clamp01(v.Left*3);
            }
            if (circle > 0) Hold(dt);
        }

        // ---- the circle
        void Open(BeingAct a)
        {
            heart = Pos; if (Kit.Ground(Pos+Vector3.up*.5f, out var g, .5f, 3)) heart = g.point; circle = a.Beats*a.Every; beat = 0; Charge = 1; Sfx.Play("oath_burst", Mid, 1, .8f, 26); Fx.Beam(heart, heart+Vector3.up*16, 1.6f, .8f, Gold, Fx.White); Fx.Shock(heart, a.Reach, .7f, Gold); Fx.Wave(heart+Vector3.up*.1f, a.Reach, .7f, Gold*.7f, Fx.White); Fx.Flare(heart+Vector3.up, 9, .35f, Gold, Fx.White); Fx.Light(heart+Vector3.up*2, new Color(1, .78f, .42f), 11, 20, .7f); Cam.Quake(heart, .6f, 34); Cam.Punch(2); Game.HitStop(.08f); cape.Lift = 1; near.Clear(); Combat.Around(heart, a.Reach, 1, near); foreach (var t in near) { Hurt(t, a.Damage, a, Kit.Flat(t.Center-heart).normalized, Element.Energy, false, 2); }
        }
        void Close() { if (field) field.gameObject.SetActive(false); }
        Transform field; Material fieldSkin; MeshRenderer wall; Material wallSkin;
        void Hold(float dt)
        {
            var a = Def.Ultimate; float all = a.Beats*a.Every, was = circle; circle -= dt; float t = all-circle, open = Kit.Ease(t/.5f)*Mathf.Clamp01(circle/.25f);
            if (!field)
            {
                field = Kit.Child(Space, "field"); field.gameObject.AddComponent<MeshFilter>().sharedMesh = OrbitGuise.Flat(96); var r = field.gameObject.AddComponent<MeshRenderer>(); r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; fieldSkin = Mine(new Material(Kit.Sh("Aura"))); fieldSkin.SetFloat("_Mode", 4); fieldSkin.SetFloat("_Cull", 0); fieldSkin.SetColor("_A", Gold*1.6f); fieldSkin.SetColor("_B", new Color(1.6f, .75f, .16f)); fieldSkin.SetColor("_Dark", new Color(0, 0, 0, .5f)); fieldSkin.renderQueue = 2980; r.sharedMaterial = fieldSkin;
            }
            field.gameObject.SetActive(!Hidden && circle > 0); field.position = heart+Vector3.up*.05f; field.localScale = Vector3.one*a.Reach; fieldSkin.SetFloat("_Power", open); fieldSkin.SetFloat("_Turn", t*.35f); if (Random.value < dt*40) { float q = Random.value*6.283f; Fx.Emit(Puff.Spark, heart+new Vector3(Mathf.Cos(q), 0, Mathf.Sin(q))*a.Reach*.955f, Vector3.up, .1f, 1, 2.6f, .06f, .9f, Gold); }
            if (beat < a.Beats && t >= beat*a.Every+.2f)
            {
                beat++; near.Clear(); Combat.Around(heart, a.Reach, 1, near); near.RemoveAll(x => !x.Alive); int n = Mathf.Min(3, near.Count); for (int i = 0; i < n; i++) { var x = near[(i+beat)%near.Count]; if (!x.Alive) continue; Vector3 p = x.Center, high = p+Vector3.up*7+Random.insideUnitSphere*1.4f; Fx.Ray(high, p, .26f, Pale, Gold, .16f); Fx.Flare(p, 1.7f, .12f, Gold, Fx.White); Fx.Emit(Puff.Spark, p, Vector3.up, .8f, 7, 7, .05f, .35f, Gold); Hurt(x, a.Damage, a, Vector3.down*.6f+Kit.Flat(p-heart).normalized*.2f, Element.Energy, false, .1f); } if (n > 0) Sfx.Play("oath_blade", near[0].Center, .8f, Kit.R(.95f, 1.1f), 8, .04f);
            }
            if (circle > 0 || was <= 0) return; circle = 0; Close(); Sfx.Play("oath_verdict", heart, 1, .8f, 26); Fx.Shell(heart+Vector3.up, 1, a.Reach*2, .5f, Gold, Fx.White); Fx.Shock(heart, a.Reach*1.1f, .6f, Gold); Fx.Beam(heart, heart+Vector3.up*18, 2, .5f, Pale, Fx.White); Fx.Light(heart+Vector3.up*2, new Color(1, .8f, .45f), 12, 22, .5f); Cam.Quake(heart, .5f, 30); near.Clear(); Combat.Around(heart, a.Reach, 1, near); foreach (var x in near.ToArray()) if (x.Alive) Hurt(x, a.Last, a, Kit.Flat(x.Center-heart).normalized, Element.Energy, true, 1.6f);
        }
    }
}
