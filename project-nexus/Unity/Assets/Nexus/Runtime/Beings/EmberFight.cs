using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>How the ember giant fights: two swings with fists like boulders and a hammer blow, columns of basalt out of the ground, a piece of the ground thrown, steam, and at last an eruption. Every blow heats it, steam lets the heat out again.</summary>
    public sealed partial class EmberGuise
    {
        /// <summary>0..1 how hot it is, and how far the crust is closed.</summary>
        public float Heat { get; private set; } public float Crust { get; private set; }
        static readonly List<ITarget> near = new List<ITarget>(); readonly List<ITarget> split = new List<ITarget>();
        public override float Pace => Now == null ? Guarding ? .4f : Chase : Now == Def.Ultimate || Now.Id == "fissure" || Now.Id == "boulder" ? 0 : Now.Heavy ? .15f : .35f;

        /// <summary>A loose stone: in the hand, on its way, or flying to its place when the giant puts itself together.</summary>
        sealed class Rock { public Transform T; public NxModel M; public TrailRenderer Trail; public int Kind; public float Life, Age, Size; public Vector3 V, From, At; public BeingAct Act; public float Damage; public void Free() { Kind = 0; if (T) T.gameObject.SetActive(false); } }
        readonly List<Rock> rocks = new List<Rock>();
        Rock Take()
        {
            foreach (var q in rocks) if (q.Kind == 0) { q.T.gameObject.SetActive(true); q.Age = 0; q.Trail.Clear(); return q; } if (rocks.Count >= 14) return null;
            var r = new Rock { M = Kit.Spawn("beings/ember_rock", Space, Of) }; r.T = r.M.transform; foreach (var c in r.M.GetComponentsInChildren<Collider>()) Object.Destroy(c); r.Trail = Fx.Trail(r.T, .35f, .55f, Hot, Dull); rocks.Add(r); return r;
        }

        void Swing(string clip, float hit) => rig.Do(clip, Mathf.Clamp(Telegraph.Moment(clip, "hit")/Mathf.Max(.05f, hit), .4f, 2));
        public override float Leap => 2; protected override float Hunter => .55f;
        void Step_(float reach, float push) { float gap = Turn(reach+3.6f); if (gap > reach-1.6f) H.Velocity += Ahead*Mathf.Min((gap-reach+2)*3.5f, push); }
        protected override void Start(BeingAct a)
        {
            glow = Mathf.Max(glow, a.Heavy ? 1.9f : 1.4f);
            switch (a.Id)
            {
                case "fist_right": Step_(a.Reach, 10); Swing("heavy_1", a.Hit); Sfx.Play("ember_swing", Mid, .9f, 1, 9); break;
                case "fist_left": Step_(a.Reach, 10); Swing("heavy_2", a.Hit); Sfx.Play("ember_swing", Mid, .9f, .92f, 9); break;
                case "hammer": Step_(a.Reach, 11); Swing("heavy_3", a.Hit); Sfx.Play("ember_swing", Mid, 1, .75f, 11); break;
                case "fissure": Turn(a.Reach); Swing("boss_stamp", a.Hit); Sfx.Play("ember_swing", Mid, .9f, .7f, 10); break;
                case "boulder":
                    {
                        Turn(a.Reach); rig.Do("throw", Mathf.Clamp(Telegraph.Moment("throw", "hit")/a.Hit, .35f, 1.6f)); Sfx.Play("ember_tear", Mid, 1, 1, 12); Vector3 p = Pos+Ahead*1.4f; Fx.Smoke(p, .9f, Ash, 5, 1); Fx.Emit(Puff.Chip, p, Vector3.up, .8f, 12, 6, .09f, 1.1f, Color.white, .4f); Cam.Quake(p, .15f, 14);
                        held = Take(); if (held != null) { held.Kind = 1; held.Size = .2f; held.T.position = p; } break;
                    }
                case "vent": rig.Do("boss_call", 1.6f, false, .25f); Sfx.Play("ember_gather", Mid, .8f, 1.3f, 12); break;
                case "eruption": Facing = Cam.Yaw; rig.Do("ultimate_charge", .9f); Sfx.Play("ember_gather", Mid, 1, .8f, 26); H.Invulnerable = Mathf.Max(H.Invulnerable, 1.4f); Cam.Quake(Mid, .3f, 30); glow = 4; Heat = 1; break;
            }
        }
        Rock held;
        protected override void During(BeingAct a, float dt)
        {
            if (a == Def.Ultimate) { H.Velocity = new Vector3(0, Mathf.Min(0, H.Velocity.y), 0); if (T < a.Hit && Random.value < dt*50) { float q = Random.value*6.283f, r = Kit.R(1, 7); Fx.Emit(Puff.Fire, Pos+new Vector3(Mathf.Cos(q)*r, .1f, Mathf.Sin(q)*r), Vector3.up, .2f, 2, 3, .4f, .6f, Hot); } }
            if (held != null) { held.Size = Mathf.MoveTowards(held.Size, 1.15f, dt*4); held.T.position = Vector3.Lerp(held.T.position, rig.HandR.position+root.up*.55f*size+Ahead*.2f, Mathf.Clamp01(dt*16)); held.T.localScale = Vector3.one*held.Size; held.Trail.Clear(); }
        }
        protected override void Strike(BeingAct a)
        {
            switch (a.Id)
            {
                case "fist_right": case "fist_left":
                    {
                        int n = Arc(a, Mid, Ahead, Element.Impact); Heat = Mathf.Min(1, Heat+.09f+.05f*Mathf.Min(n, 3)); if (n == 0) break; Cam.Punch(.9f); Cam.Quake(Mid, .16f, 12); Game.HitStop(.05f); foreach (var t in Hits) Bump(t, 1); break;
                    }
                case "hammer":
                    {
                        Vector3 p = Floor(Pos+Ahead*2.6f); int n = Arc(a, Mid, Ahead, Element.Impact); Heat = Mathf.Min(1, Heat+.2f); foreach (var t in Hits) { Bump(t, 1.5f); (t as Foe)?.Lift(.25f, .9f); } Sfx.Play("ember_slam", p, 1, 1, 20); Fx.Shock(p, 4.6f, .45f, Hot); Fx.Wave(p+Vector3.up*.1f, 4, .4f, Hot*.35f, Fx.White); Fx.Scorch(p, Vector3.up, 2.4f, Hot, 9); Fx.Smoke(p, 1.4f, Ash, 8, 1.3f); Fx.Emit(Puff.Chip, p, Vector3.up, .8f, 20, 9, .11f, 1.4f, Color.white, .7f); Fx.Light(p+Vector3.up, new Color(1, .5f, .18f), 6, 10, .3f); Cam.Quake(p, .45f, 24); Cam.Punch(1.6f); Game.HitStop(n > 0 ? .08f : .03f); Foe.MakeNoise(p, 30);
                        if (Heat >= 1) Raise(p+Ahead*.6f, 1.3f, .9f); break;
                    }
                case "fissure": { Vector3 p = Floor(Pos+Ahead*1.6f); march = 0; marchAct = a; marchWay = Ahead; marchAt = p; marchT = 0; split.Clear(); Sfx.Play("ember_stamp", p, 1, 1, 20); Fx.Shock(p, 3.4f, .4f, Hot); Fx.Smoke(p, 1.2f, Ash, 6, 1.1f); Cam.Quake(p, .4f, 20); Cam.Punch(1.2f); Game.HitStop(.03f); Foe.MakeNoise(p, 30); break; }
                case "boulder": Throw(a); break;
                case "vent":
                    {
                        float k = .75f+.75f*Heat; Vector3 c = Pos+Vector3.up*2; int n = Arc(a, Mid, Ahead, Element.Blast, k); foreach (var t in Hits) Fx.Flare(t.Center, 1.4f, .14f, Hot, Fx.White); Sfx.Play("ember_vent", c, 1, 1.1f-.2f*Heat, 18); for (int i = 0; i < 14; i++) { float q = i*.449f; Vector3 d = new Vector3(Mathf.Cos(q), .1f, Mathf.Sin(q)); Fx.Smoke(Pos+d*(1.4f+a.Reach*.3f)+Vector3.up*.9f, 1.3f, new Color(.92f, .90f, .92f, .5f), 2, 1.3f); Fx.Emit(Puff.Smoke, Pos+d+Vector3.up*1.2f, d, .15f, 3, 11, .9f, .7f, new Color(.95f, .92f, .92f, .5f)); }
                        for (int i = 0; i < 6; i++) Fx.Emit(Puff.Smoke, Pipe(), Vector3.up, .2f, 3, 9, .6f, 1, new Color(.95f, .93f, .93f, .5f)); Fx.Wave(Pos+Vector3.up*.5f, a.Reach, .4f, new Color(1, .7f, .5f)*.8f, Fx.White); Fx.Shell(c, 1, a.Reach*1.7f, .35f, Hot*(.3f+.5f*Heat), Fx.White); Fx.Warp(c, a.Reach*1.4f, .4f, .06f); Cam.Quake(Mid, .3f, 18); if (n > 0) Game.HitStop(.05f); H.Shield = Mathf.Min(H.MaxShield, H.Shield+30*Heat); Heat = 0; break;
                    }
                case "eruption": Open(a); break;
            }
        }
        protected override void Finish(BeingAct a, bool broken) { if (held != null) { held.Free(); held = null; } if (broken && K >= 1) rig.Stop(); }
        void Bump(ITarget t, float k) { Vector3 d = Kit.Flat(t.Center-Mid).normalized, p = t.Center-d*t.Radius; Sfx.Play("ember_fist", p, 1, Kit.R(.92f, 1.06f), 12, .03f); Fx.Strike(p, -d, d, 0, 0, Element.Impact, 1.3f*k, 1, true); Fx.Emit(Puff.Spark, p, d+Vector3.up*.4f, .7f, (int)(10*k), 8, .07f, .5f, Hot); Fx.Emit(Puff.Chip, p, d, .8f, 6, 7, .08f, .9f, Color.white); }
        Vector3 Floor(Vector3 p) => Kit.Ground(p+Vector3.up*1.2f, out var g, 1.2f, 5) ? g.point : p;

        // ---- a piece of the ground
        void Throw(BeingAct a)
        {
            var r = held ?? Take(); held = null; if (r == null) return; Vector3 from = rig.HandR.position+Ahead*.6f+Vector3.up*.4f; r.T.position = from; r.Kind = 3; r.Life = 3; r.Age = 0; r.Size = 1.15f; r.Act = a; r.Damage = a.Damage; r.Trail.Clear();
            Vector3 to = Prey != null && Prey.Alive ? Prey.Center : H.Center+Kit.Flat(Cam.Forward).normalized*14; Vector3 d = to-from; float t = Mathf.Clamp(Kit.Flat(d).magnitude/26, .25f, 1.1f); r.V = d/t+Vector3.up*(.5f*Fall*t); Sfx.Play("ember_throw", from, 1, 1, 14); Fx.Flare(from, 2, .15f, Hot, Fx.White); Cam.Quake(Mid, .2f, 14); Cam.Punch(1);
        }
        const float Fall = 17;
        void Rocks(float dt)
        {
            foreach (var r in rocks)
            {
                if (r.Kind == 0 || r.Kind == 1) continue; r.Age += dt;
                if (r.Kind == 2)
                {
                    float u = Mathf.Clamp01(r.Age/r.Life), e = u*u*(3-2*u); if (u >= 1 || !Live) { if (u >= 1) Fx.Emit(Puff.Chip, r.T.position, Vector3.up, 1, 3, 3, .06f, .6f, Color.white); r.Free(); continue; } r.T.position = Vector3.Lerp(r.From, Pos+r.At, e)+Vector3.up*Mathf.Sin(u*Mathf.PI)*1.3f; r.T.Rotate(200*dt, 260*dt, 90*dt); r.T.localScale = Vector3.one*r.Size*Mathf.Clamp01(u*6)*(1-.4f*u); continue;
                }
                Vector3 p = r.T.position; r.V += Vector3.down*Fall*dt; Vector3 step = r.V*dt; r.T.Rotate(240*dt, 150*dt, 0); r.T.localScale = Vector3.one*r.Size; bool hit = Physics.SphereCast(p, .3f, step.normalized, out var w, step.magnitude, L.Sight, QueryTriggerInteraction.Ignore); if (hit) p = w.point; else { p += step; foreach (var t in Combat.Targets) if (t.Alive && t.Side != 0 && (t.Center-p).sqrMagnitude < (t.Radius+.75f)*(t.Radius+.75f)) { hit = true; break; } }
                r.T.position = p; if (Random.value < dt*40) Fx.Smoke(p, .35f, Ash, 1, .7f); if (hit || r.Age > r.Life) { Burst(r, p); r.Free(); }
            }
        }
        void Burst(Rock r, Vector3 p)
        {
            bool big = r.Act != Def.Ultimate; float reach = big ? 3.2f : 2.4f; near.Clear(); Combat.Around(p, reach, 1, near); int n = 0; foreach (var t in near.ToArray()) { float share = Mathf.Lerp(1, .55f, Mathf.InverseLerp(.8f, reach, (t.Center-p).magnitude-t.Radius)); if (Hurt(t, r.Damage*share, r.Act, Kit.Flat(t.Center-p).normalized, big ? Element.Impact : Element.Blast, big && share > .95f)) n++; }
            Sfx.Play(big ? "ember_slam" : "ember_bomb", p, 1, big ? 1.15f : Kit.R(.9f, 1.15f), 16, .03f); Fx.Shock(p, reach*1.1f, .4f, Hot); Fx.Flare(p, 3, .18f, Hot, Fx.White); Fx.Emit(Puff.Chip, p, Vector3.up, .9f, big ? 22 : 12, 9, .13f, 1.4f, Color.white, .5f); Fx.Emit(Puff.Fire, p, Vector3.up, .9f, big ? 12 : 9, 4, .5f, .5f, Hot, .4f); Fx.Smoke(p, big ? 1.2f : .8f, Ash, 5, 1.1f); Fx.Scorch(Floor(p), Vector3.up, 1.7f, Hot, 8); Fx.Light(p+Vector3.up*.5f, new Color(1, .5f, .18f), 6, 9, .3f); Cam.Quake(p, big ? .35f : .2f, 20); if (big && n > 0) Game.HitStop(.05f);
        }

        // ---- columns out of the ground
        sealed class Pillar { public Transform T; public float Age, Life, High; }
        readonly Pillar[] pillars = new Pillar[36]; int nextPillar, march; float marchT; BeingAct marchAct; Vector3 marchWay, marchAt; static Mesh prism;
        static Mesh Prism()
        {
            if (prism) return prism; var v = new List<Vector3>(); var n = new List<Vector3>(); var uv = new List<Vector2>(); var c = new List<Color32>(); var side = new List<int>(); var top = new List<int>();
            for (int i = 0; i < 6; i++) { float a = i*Mathf.PI/3, b = (i+1)*Mathf.PI/3; Vector3 p = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)), q = new Vector3(Mathf.Cos(b), 0, Mathf.Sin(b)), m = (p+q).normalized; int k = v.Count; void P(Vector3 x, float y, float s, Vector3 nn, float u, byte ao, byte wear) { v.Add(new Vector3(x.x*s, y, x.z*s)); n.Add(nn); uv.Add(new Vector2(u, y)); c.Add(new Color32(ao, wear, (byte)(i*40), 0)); } float h = i*.17f; P(p, 0, 1, m, h, 60, 0); P(q, 0, 1, m, h+.17f, 60, 0); P(p, .95f, .93f, m, h, 255, 60); P(q, .95f, .93f, m, h+.17f, 255, 60); Vector3 sl = (m+Vector3.up).normalized; P(p, .95f, .93f, sl, h, 255, 255); P(q, .95f, .93f, sl, h+.17f, 255, 255); P(p, 1, .80f, sl, h, 255, 255); P(q, 1, .80f, sl, h+.17f, 255, 255); side.AddRange(new[] { k, k+2, k+1, k+1, k+2, k+3, k+4, k+6, k+5, k+5, k+6, k+7 }); int j = v.Count; P(p, 1, .80f, Vector3.up, h, 255, 0); P(q, 1, .80f, Vector3.up, h, 255, 0); P(Vector3.zero, 1, 1, Vector3.up, h, 255, 0); top.AddRange(new[] { j, j+2, j+1 }); }
            prism = new Mesh { name = "basalt" }; prism.SetVertices(v); prism.SetNormals(n); prism.SetUVs(0, uv); prism.SetColors(c); prism.subMeshCount = 2; prism.SetTriangles(side, 0); prism.SetTriangles(top, 1); prism.RecalculateTangents(); prism.RecalculateBounds(); return prism;
        }
        /// <summary>A bundle of columns breaks out, the middle one tallest.</summary>
        void Raise(Vector3 at, float high, float life)
        {
            int n = 4; for (int i = 0; i < n; i++)
            {
                ref var p = ref pillars[nextPillar]; nextPillar = (nextPillar+1)%pillars.Length; if (p == null) { p = new Pillar { T = Kit.Child(Space, "column") }; p.T.gameObject.AddComponent<MeshFilter>().sharedMesh = Prism(); p.T.gameObject.AddComponent<MeshRenderer>().sharedMaterials = new[] { Of("column"), Of("magma") }; }
                float a = i*2.1f+at.x, r = i == 0 ? 0 : .42f; Vector3 q = at+new Vector3(Mathf.Cos(a)*r, 0, Mathf.Sin(a)*r); p.T.SetPositionAndRotation(q, Quaternion.Euler(Kit.R(-9, 9)+marchWay.z*10, Kit.R(0, 60), Kit.R(-9, 9)-marchWay.x*10)); p.High = high*(i == 0 ? 1 : Kit.R(.45f, .8f)); p.Age = -.03f*i; p.Life = life; p.T.localScale = new Vector3(.3f, .01f, .3f); p.T.gameObject.SetActive(true);
            }
            Sfx.Play("ember_column", at, .9f, Kit.R(.9f, 1.15f), 12, .03f); Fx.Smoke(at, .7f, Ash, 3, .9f); Fx.Emit(Puff.Chip, at, Vector3.up, .6f, 7, 7, .08f, 1, Color.white, .3f); Fx.Emit(Puff.Spark, at, Vector3.up, .5f, 6, 7, .06f, .6f, Hot, .3f); Fx.Scorch(at, Vector3.up, 1.1f, Hot, 7); Cam.Quake(at, .14f, 14);
        }
        void Pillars(float dt)
        {
            foreach (var p in pillars) { if (p == null || p.Age > 90) continue; p.Age += dt; if (p.Age < 0) continue; float up = Mathf.Clamp01(p.Age/.09f), down = Mathf.Clamp01((p.Age-p.Life)/.35f); if (down >= 1) { p.Age = 99; p.T.gameObject.SetActive(false); continue; } p.T.localScale = new Vector3(.3f, Mathf.Max(.01f, p.High*up*(1-down*down)), .3f); }
            if (marchAct == null) return; marchT -= dt; if (marchT > 0) return; marchT = .055f; march++; Vector3 at = marchAt+marchWay*1.25f*march;
            // The row follows the ground over steps, and ends at a wall or an edge.
            if (march*1.25f > marchAct.Reach || !Kit.Ground(at+Vector3.up*1.6f, out var g, 1.6f, 3.2f) || Physics.Linecast(marchAt+Vector3.up*1.2f, g.point+Vector3.up*1.2f, L.Sight, QueryTriggerInteraction.Ignore)) { marchAct = null; return; }
            Raise(g.point, 1.1f+.09f*march, 1.1f); near.Clear(); Combat.Around(g.point+Vector3.up*.7f, 1.7f, 1, near); foreach (var t in near.ToArray()) { if (split.Contains(t)) continue; split.Add(t); if (Hurt(t, marchAct.Damage, marchAct, (marchWay*.4f+Vector3.up).normalized, Element.Impact, false, .4f)) { (t as Foe)?.Lift(.45f, 1.6f); Bump(t, 1); Game.HitStop(.03f); Heat = Mathf.Min(1, Heat+.08f); } }
        }

        // ---- the eruption
        float erupt; int bomb;
        void Open(BeingAct a)
        {
            erupt = a.Beats*a.Every; bomb = 0; Vector3 p = Floor(Pos); Sfx.Play("ember_erupt", Mid, 1, 1, 34); rig.Do("ultimate_release", .9f); Fx.Beam(p, p+Vector3.up*18, 2.2f, .9f, Hot, Fx.White); Fx.Shock(p, 9, .8f, Hot); Fx.Wave(p+Vector3.up*.1f, 9, .7f, Hot*.6f, Fx.White); Fx.Flare(p+Vector3.up*3, 10, .4f, Hot, Fx.White); Fx.Light(p+Vector3.up*3, new Color(1, .5f, .18f), 13, 24, .9f); Fx.Smoke(p+Vector3.up*3, 2.6f, Ash, 12, 2.6f); Fx.Emit(Puff.Fire, p+Vector3.up*3, Vector3.up, .4f, 30, 12, .8f, 1, Hot, .8f); Cam.Quake(p, .7f, 40); Cam.Punch(2); Game.HitStop(.09f);
            for (int i = 0; i < 7; i++) { float q = i*.898f; marchWay = new Vector3(Mathf.Cos(q), 0, Mathf.Sin(q)); Raise(Floor(Pos+marchWay*3.6f), 1.9f, 1.6f); } near.Clear(); Combat.Around(p+Vector3.up, 6, 1, near); foreach (var t in near.ToArray()) if (Hurt(t, a.Last, a, Kit.Flat(t.Center-Pos).normalized, Element.Blast, true, 1.4f)) (t as Foe)?.Lift(.4f, 1.6f);
        }
        public override void Fight(float dt)
        {
            base.Fight(dt); if (erupt <= 0) return; var a = Def.Ultimate; float was = a.Beats*a.Every-erupt; erupt -= dt; glow = Mathf.Max(glow, 2.4f); if (bomb >= a.Beats || was < bomb*a.Every) return; bomb++; var r = Take(); if (r == null) return; near.Clear(); Combat.Around(Mid, a.Reach, 1, near); near.RemoveAll(t => !t.Alive);
            Vector3 from = Pipe()+Vector3.up*.4f, to = near.Count > 0 ? near[bomb%near.Count].Center : Pos+Quaternion.Euler(0, bomb*137, 0)*Vector3.forward*Kit.R(4, 9); r.Kind = 3; r.Life = 4; r.Age = 0; r.Size = .7f; r.Act = a; r.Damage = a.Damage; r.T.position = from; r.Trail.Clear(); float t = 1.05f; r.V = (to-from)/t+Vector3.up*(.5f*Fall*t); Sfx.Play("ember_throw", from, .8f, Kit.R(1.1f, 1.3f), 12); Fx.Emit(Puff.Fire, from, Vector3.up, .3f, 6, 7, .4f, .4f, Hot); Cam.Quake(Mid, .12f, 14);
        }
    }
}
