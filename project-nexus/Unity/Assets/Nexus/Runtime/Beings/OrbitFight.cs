using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>What the star system does to others: all worlds in one line sweep around it, the burning one falls, worlds are flung out and return, enemies get an orbit of their own, and an eclipse.</summary>
    public sealed partial class OrbitGuise
    {
        public override bool Flies => true;
        protected override float Hunter => .4f;
        public override float Pace => Now == null ? Guarding ? .5f : Chase : Now == Def.Far ? .85f : Now.Id == "capture" ? .35f : Now == Def.Ultimate ? .25f : .55f;

        /// <summary>A world away from its orbit.</summary>
        struct Off { public bool On, Back; public Vector3 V; public ITarget Aim, Last; public float T, Out; public int Hits, Most; public BeingAct Act; }
        readonly Off[] off = new Off[N]; static readonly int[] casts = { Moon, Earth, Green, Lava }; int cast, beat; float swell; Vector3 mark; readonly List<ITarget> held = new List<ITarget>();
        protected override bool CanCast => Spare() >= 0;
        int Spare() { for (int k = 0; k < casts.Length; k++) { int i = casts[(cast+k)%casts.Length]; if (!off[i].On) return i; } return -1; }
        protected override bool Able(BeingAct a) => a.Id != "slingshot" || !off[Ringed].On;

        protected override void Start(BeingAct a)
        {
            switch (a.Id)
            {
                case "sweep_r": case "sweep_l":
                    float gap = Turn(a.Reach+2.5f); if (gap > a.Reach-1.4f) H.Velocity += Ahead*Mathf.Min((gap-a.Reach+2)*3.4f, 9); Sfx.Play("orb_sweep", Mid, .85f, a.Id == "sweep_r" ? 1 : 1.12f, 7); glowUp = Mathf.Max(glowUp, .3f); break;
                case "fall": Turn(11); mark = Prey != null ? Prey.Center : Mid+Ahead*4.5f; Sfx.Play("orb_fall", Mid, .9f, 1, 9); glowUp = Mathf.Max(glowUp, .4f); break;
                case "stray": Facing = Cam.Yaw; break;
                case "slingshot": Facing = Cam.Yaw; Sfx.Play("orb_sling", Mid, 1, 1, 9); break;
                case "capture": beat = 0; Turn(a.Reach); held.Clear(); Combat.Around(Mid, a.Reach, 1, held); held.RemoveAll(t => Physics.Linecast(C, t.Center, L.Sight, QueryTriggerInteraction.Ignore)); Sfx.Play("orb_capture", Mid, 1, 1, 12); Fx.Warp(C, 9, .6f, -.09f); Fx.Ring(Pos+Vector3.up*.3f, Vector3.up, a.Reach, .8f, .55f, Cold, Warm, .1f); break;
                case "corona": Sfx.Play("orb_corona", Mid, 1, 1, 12); glowUp = 1; break;
                case "eclipse": beat = 0; H.Invulnerable = Mathf.Max(H.Invulnerable, .9f); Sfx.Play("orb_eclipse", Mid, 1, 1, 24); Cam.Quake(Mid, .25f, 30); break;
            }
        }
        /// <summary>Where the worlds go while something is done.</summary>
        void Aimed(float dt)
        {
            var a = Now; float yaw = Facing ?? Me.eulerAngles.y;
            switch (a.Id)
            {
                case "sweep_r": case "sweep_l":
                    {
                        // Conjunction: all of them in one line, and the line goes around once. The outer ones trail, so it is a scythe and no stick.
                        float s = a.Id == "sweep_r" ? 1 : -1, u = Mathf.Clamp01((T-.05f)/(a.Length-.14f)), e = u*u*(3-2*u), open = Mathf.Sin(Mathf.Clamp01(u*1.12f)*Mathf.PI); for (int i = 0; i < N; i++) { float q = (yaw+s*(-150+390*e-i*9*open))*Mathf.Deg2Rad, r = Mathf.Lerp(Far_[i], .9f+i*.93f, open); G[i] = C+new Vector3(Mathf.Sin(q), 0, Mathf.Cos(q))*r+Vector3.up*(-.35f*open); own[i] = 27; } break;
                    }
                case "fall":
                    {
                        if (Prey != null && Prey.Alive && T < a.Hit-.12f) mark = Prey.Center; Vector3 top = Vector3.Lerp(C, mark, .55f)+Vector3.up*4.4f; float up = Kit.Ease(T/.26f), down = Mathf.Clamp01((T-.30f)/(a.Hit-.30f)); if (T < a.Hit+.04f) { G[Lava] = down <= 0 ? Vector3.Lerp(C+Vector3.up*.6f, top, up) : Vector3.Lerp(top, mark, down*down); own[Lava] = down > 0 ? 60 : 24; } grown[Lava] = T < a.Hit+.05f ? 1+2.6f*up : Mathf.Max(1, grown[Lava]-dt*9);
                        if (down > 0 && T < a.Hit) Fx.Emit(Puff.Fire, P[Lava], Vector3.up, .5f, 2, 2, .5f, .3f, Fx.White); break;
                    }
                case "slingshot": { float u = Mathf.Clamp01(T/a.Hit), q = (yaw-200+u*u*380)*Mathf.Deg2Rad; if (T < a.Hit) { G[Ringed] = C+new Vector3(Mathf.Sin(q), .15f, Mathf.Cos(q))*Mathf.Lerp(1.36f, 1.05f, u); own[Ringed] = 34; } break; }
                case "capture": for (int i = 0; i < N; i++) { G[i] = Seat(i, 1.25f); own[i] = 12; ang[i] += dt*3; } break;
                case "corona": { float u = T/a.Length, o = Mathf.Sin(Mathf.Clamp01(u*1.3f)*Mathf.PI); for (int i = 0; i < N; i++) { G[i] = Seat(i, u < .35f ? 1-.5f*u/.35f : 1+1.1f*o); own[i] = 16; } break; }
                case "eclipse": Dark(a, dt); break;
            }
        }
        protected override void During(BeingAct a, float dt)
        {
            if (a.Id == "capture") Hold(a, dt); else if (a == Def.Ultimate) { H.Velocity *= Mathf.Exp(-3*dt); Lifted(a); }
        }
        protected override void Strike(BeingAct a)
        {
            switch (a.Id)
            {
                case "sweep_r": case "sweep_l": if (Arc(a, Mid, Ahead, Element.Gravity) > 0) { Cam.Punch(.5f); foreach (var t in Hits) { Sfx.Play("orb_stone", t.Center, .9f, Kit.R(.9f, 1.15f), 8, .03f); Fx.Flare(t.Center, 1, .1f, Fx.White, Cold); } } Fx.Ring(C+Vector3.down*.3f, Vector3.up, 1.4f, 4.9f, .32f, Cold*.9f, Warm*.5f, .06f); break;
                case "fall":
                    Vector3 p = Kit.Ground(mark, out var g, 1, 3) ? g.point : mark; foreach (var t in Combat.Targets.ToArray()) { if (!t.Alive || t.Side == 0) continue; Vector3 d = t.Center-mark; if (d.magnitude-t.Radius > a.Reach) continue; Hurt(t, a.Damage*(d.magnitude-t.Radius < 1.2f ? 1 : .7f), a, Kit.Flat(d).sqrMagnitude > .04f ? Kit.Flat(d).normalized : Ahead, a.Kind, t == Prey); }
                    Fx.Explode(p+Vector3.up*.4f, 2.6f, Boom.Fire); Fx.Scorch(p, Vector3.up, 2.6f, Fx.Amber, 8); Fx.Emit(Puff.Chip, p, Vector3.up, .6f, 12, 8, .10f, 1.4f, Color.white); Cam.Quake(p, .35f, 22); Cam.Punch(1.3f); Foe.MakeNoise(p, 30); V[Lava] = Vector3.up*9; break;
                case "stray": { int i = Spare(); if (i < 0) break; cast++; Fling(i, a, H.Guns.AimPoint, H.Guns.Target, 36, 7); Sfx.Play("orb_throw", P[i], .8f, Kit.R(.94f, 1.1f), 7); break; }
                case "slingshot": { Turn(a.Reach); Vector3 to = Prey != null ? Prey.Center : H.Guns.AimPoint; Fling(Ringed, a, to, null, 50, 0); Cam.Punch(1.2f); Cam.Quake(C, .2f, 12); Fx.Warp(C, 5, .3f, .06f); Fx.Ring(C, (to-C).normalized, .3f, 2.6f, .3f, Warm, Fx.White, .1f); break; }
                case "corona":
                    Arc(a, Mid, Ahead, a.Kind); H.Shield = Mathf.Min(H.MaxShield, H.Shield+38); Fx.Shell(C, .5f, a.Reach*1.9f, .5f, Warm, Fx.White); Fx.Flare(C, 7, .3f, Warm, Fx.White); Fx.Ring(Pos, Vector3.up, .6f, a.Reach*1.1f, .5f, Warm, Fx.Coral, .16f); Fx.Emit(Puff.Spark, C, Vector3.up, 1, 26, 13, .07f, .5f, Fx.Amber, .4f); Fx.Light(C, new Color(1, .8f, .5f), 8, 14, .4f); Cam.Punch(1.4f); Cam.Quake(C, .3f, 18); break;
            }
        }
        protected override void Finish(BeingAct a, bool broken)
        {
            if (a.Id == "fall") grown[Lava] = 1;
            if (a.Id == "capture") { if (!broken || beat > 1) Release(a); held.Clear(); }
            if (a == Def.Ultimate) { swell = lift = Farther = 0; Dim(0); held.Clear(); }
        }

        // ---- worlds on their way
        void Fling(int i, BeingAct a, Vector3 to, ITarget aim, float speed, float bend)
        {
            Vector3 d = (to-P[i]).normalized, x = Vector3.Cross(Vector3.up, d); float side = Vector3.Dot(P[i]-C, x) >= 0 ? 1 : -1; off[i] = new Off { On = true, V = d*speed+x*side*bend+Vector3.up*bend*.35f, Aim = aim, Act = a, Most = a.Beats > 1 ? 99 : 1, Out = a.Beats > 1 ? .62f : .95f };
        }
        void Free(int i, float dt)
        {
            ref var o = ref off[i]; o.T += dt; Vector3 was = P[i];
            if (o.Back)
            {
                Vector3 d = G[i]-P[i]; float m = d.magnitude, sp = 20+o.T*48; if (m < sp*dt+.3f || o.T > 1.7f) { o.On = false; V[i] = o.V*.25f; Sfx.Play("orb_chime", G[i], .35f, .9f+.1f*i, 4, .05f); return; }
                Vector3 way = Quaternion.AngleAxis(Mathf.Max(0, 50-o.T*110), Vector3.up)*(d/m); o.V = Vector3.Lerp(o.V, way*sp, 1-Mathf.Exp(-(6+o.T*13)*dt));
            }
            else { if (o.Aim != null && o.Aim.Alive) o.V = Vector3.Slerp(o.V.normalized, (o.Aim.Center-P[i]).normalized, 1-Mathf.Exp(-9*dt))*Mathf.Lerp(o.V.magnitude, 42, dt*5); if (o.T > o.Out) { o.Back = true; o.T = 0; o.Last = null; } }
            P[i] += o.V*dt; Pass(i, ref o, was);
        }
        void Pass(int i, ref Off o, Vector3 was)
        {
            Vector3 d = P[i]-was; float m = d.magnitude; if (m < 1e-4f) return; d /= m; bool big = o.Most > 1; float wide = big ? .75f : .34f; ITarget best = null; float at = m; if (o.Back && !big) return;
            foreach (var t in Combat.Targets) { if (!t.Alive || t.Side == 0 || t == o.Last) continue; Vector3 c = t.Center-was; float s = Mathf.Clamp(Vector3.Dot(c, d), 0, m); if ((c-d*s).sqrMagnitude < (t.Radius+wide)*(t.Radius+wide) && s <= at) { best = t; at = s; } }
            if (best != null)
            {
                o.Last = best; Vector3 p = was+d*at; Hurt(best, o.Act.Damage, o.Act, d, i == Lava ? Element.Energy : Element.Gravity); Sfx.Play("orb_stone", p, big ? 1 : .8f, big ? .75f : Kit.R(.95f, 1.15f), 8, .03f); Fx.Flare(p, big ? 2 : 1.1f, .1f, Fx.White, Tints[i]*1.6f); Fx.Emit(Puff.Chip, p, -d, .7f, big ? 9 : 5, 6, .06f, .9f, Color.white); if (big) { Cam.Punch(.6f); return; } o.Back = true; o.T = 0; o.V = -d*9+Vector3.up*6; return;
            }
            if (Physics.SphereCast(was, .14f, d, out var w, m, L.Sight, QueryTriggerInteraction.Ignore)) { P[i] = w.point+w.normal*.2f; o.V = Vector3.Reflect(o.V, w.normal)*.3f; if (!o.Back) { o.Back = true; o.T = 0; o.Last = null; Sfx.Play("orb_stone", P[i], .8f, .85f, 6); Fx.Hit(w.point, w.normal, Fx.On(w), big ? 2 : 1.2f); } }
        }

        // ---- enemies in orbit
        void Hold(BeingAct a, float dt)
        {
            for (int k = held.Count-1; k >= 0; k--)
            {
                var t = held[k]; if (!t.Alive) { held.RemoveAt(k); continue; } if (!(t is Foe f)) continue;
                Vector3 r = f.Center-C, flat = Kit.Flat(r); float m = Mathf.Max(.3f, flat.magnitude), want = 2.3f+f.Radius+k%3*.55f; Vector3 out_ = flat/m, round = Vector3.Cross(Vector3.up, out_); f.Steer(round*Mathf.Lerp(3, 8.5f, T/.8f)-out_*Mathf.Clamp((m-want)*5, -6, 14)+Vector3.up*Mathf.Clamp((C.y+Mathf.Sin(T*3+k*2)*.5f-f.Center.y)*4, -5, 7), 7*dt, .25f);
            }
            if (T < a.Hit+beat*a.Every || beat >= a.Beats) return; beat++; Sfx.Play("orb_stone", C, .4f, 1.2f+beat*.08f, 6); for (int k = 0; k < held.Count; k++) { var t = held[k]; if (!t.Alive) continue; Vector3 d = Kit.Flat(t.Center-C); if (d.magnitude > a.Reach+1) continue; Hurt(t, a.Damage, a, d.normalized, Element.Gravity, false, 0); Fx.Flare(t.Center, .9f, .12f, Cold, Fx.White); }
        }
        void Release(BeingAct a)
        {
            Sfx.Play("orb_release", Mid, 1, .85f, 12); Fx.Ring(C, Vector3.up, 1, 8, .5f, Cold, Warm, .12f); Fx.Warp(C, 8, .4f, .08f); Cam.Punch(1.2f); Cam.Quake(C, .28f, 20); foreach (var t in held.ToArray()) { if (!t.Alive) continue; Vector3 d = Kit.Flat(t.Center-C).normalized, way = (d+Vector3.Cross(Vector3.up, d)*.7f).normalized; Hurt(t, a.Last, a, way, Element.Gravity, true); if (t is Foe f) f.Steer(way*17+Vector3.up*6, 1, .6f); }
        }

        // ---- the eclipse
        MeshRenderer dark, crown; Material night, corona; float dim;
        void Dim(float k) { dim = k; if (dark) dark.enabled = k > .001f; if (crown) crown.enabled = k > .001f; if (night) { night.SetFloat("_Power", k); corona.SetFloat("_Power", k); } if (moonSkin) moonSkin.SetColor(Kit.ColorId, Color.Lerp(Color.white, new Color(.012f, .012f, .018f), k)); }
        void Dark(BeingAct a, float dt)
        {
            if (!dark)
            {
                MeshRenderer M(string n, Mesh m) { var t = Kit.Child(null, n); t.gameObject.AddComponent<MeshFilter>().sharedMesh = m; var r = t.gameObject.AddComponent<MeshRenderer>(); r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false; return r; }
                night = Mine(new Material(Kit.Sh("Eclipse"))); corona = Mine(new Material(night)); corona.SetFloat("_Mode", 1); corona.SetFloat("_Src", 1); corona.SetFloat("_Dst", 1); corona.SetFloat("_Test", 4); corona.SetFloat("_Cull", 0); corona.renderQueue = 2990; dark = M("being_night", Fx.Sphere); dark.sharedMaterial = night; dark.transform.localScale = Vector3.one*60; crown = M("being_corona", Fx.Quad); crown.sharedMaterial = corona;
            }
            float end = a.Hit+a.Beats*a.Every, come = Kit.Ease(T/a.Hit), go = 1-Mathf.Clamp01((T-end)/.18f); swell = come*go; lift = 1.5f*come*go; Dim(come*go*(Access.Calm ? .6f : 1)); glowUp = Mathf.Max(glowUp, .5f*come);
            Vector3 eye = Cam.Position, view = (eye-C).normalized, sun = C+view*1.7f; Farther = 6.5f*come*go; G[Moon] = Vector3.Lerp(Seat(Moon, 1), sun, come*go); own[Moon] = 16; for (int i = 0; i < N; i++) if (i != Moon) { G[i] = Seat(i, 1+1.6f*come*go); ang[i] += dt*2.5f; own[i] = 9; }
            dark.transform.position = eye; float r = Size[Moon]*(1+swell*1.9f); crown.transform.SetPositionAndRotation(P[Moon]-view*r*.2f, Quaternion.LookRotation(-view)); crown.transform.localScale = Vector3.one*r*2/.60f;
        }
        void Lifted(BeingAct a)
        {
            if (T >= a.Hit && beat < a.Beats && T >= a.Hit+beat*a.Every)
            {
                if (beat == 0) { held.Clear(); Combat.Around(Mid, a.Reach, 1, held); Fx.Ring(Pos, Vector3.up, 1, a.Reach, .8f, Warm, Cold, .06f); foreach (var t in held) (t as Foe)?.Lift((a.Beats-1)*a.Every+.5f, 2.6f); }
                foreach (var t in held) { if (!t.Alive) continue; Hurt(t, a.Damage, a, Kit.Flat(t.Center-C).normalized, Element.Gravity, false, 0); if (beat%2 == 0) Fx.Beam(P[Moon], t.Center, .06f, .2f, Warm, Fx.White); } beat++; Sfx.Play("orb_stone", C, .4f, .6f+beat*.05f, 8); return;
            }
            if (beat != a.Beats || T < a.Hit+a.Beats*a.Every+.12f) return; beat++;
            // The light comes back all at once.
            Sfx.Play("orb_burst", Mid, 1, 1, 30); Vector3 s = P[Moon]; Fx.Shell(s, 1, a.Reach*2, .7f, Warm*1.4f, Fx.White); Fx.Flare(s, 16, .4f, Warm, Fx.White); Fx.Light(s, new Color(1, .85f, .6f), 12, 30, .6f); Fx.Warp(s, 20, .6f, .12f); Fx.Ring(Pos, Vector3.up, 1, a.Reach*1.1f, .7f, Warm, Fx.Coral, .2f); Cam.Quake(Mid, .6f, 40); Game.HitStop(.07f); Foe.MakeNoise(Mid, 50);
            held.Clear(); Combat.Around(Mid, a.Reach, 1, held); foreach (var t in held.ToArray()) { if (!t.Alive) continue; Vector3 d = Kit.Flat(t.Center-Mid).normalized; Hurt(t, a.Last, a, d, Element.Energy, true); (t as Foe)?.Slam(20*H.Power); }
        }
    }
}
