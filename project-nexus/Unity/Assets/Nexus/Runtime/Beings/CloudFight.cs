using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>How the cloud fights: small lightning from both hands that jumps on, a gust, a rain of its own that hangs over enemies and makes them good conductors, a shelter around itself, and a real storm.</summary>
    public sealed partial class CloudGuise
    {
        static readonly List<ITarget> near = new List<ITarget>(); readonly Dictionary<ITarget, float> wet = new Dictionary<ITarget, float>(); static readonly List<ITarget> dry = new List<ITarget>();
        public override float Pace => Now == null ? Guarding ? .55f : 1 : Now == Def.Ultimate ? .25f : .72f;
        /// <summary>Wet enemies conduct.</summary>
        protected override float Worth(ITarget t) => wet.TryGetValue(t, out float s) && s > 0 ? 1.3f : 1;
        int hand; float rain, shelter, now_; int drops, strike; Vector3 rainAt; Transform dome; Material domeSkin;

        protected override void Start(BeingAct a)
        {
            switch (a.Id)
            {
                case "zap_right": case "zap_left": Turn(a.Reach); hand = a.Id == "zap_right" ? HandR : HandL; Sfx.Play("cloud_charge", P[hand], .5f, Kit.R(1, 1.2f), 5); break;
                case "thunder": Turn(a.Reach); Sfx.Play("cloud_charge", Mid, .8f, .8f, 8); break;
                case "gust": Facing = Cam.Yaw; Turn(a.Reach); Sfx.Play("cloud_inhale", Mid, .9f, 1, 9); break;
                case "rain": Turn(a.Reach); Sfx.Play("cloud_rise", Mid, .8f, .8f, 9); break;
                case "shelter": Sfx.Play("cloud_rise", Mid, .9f, 1.1f, 9); break;
                case "storm": Facing = Cam.Yaw; Sfx.Play("cloud_storm", Mid, 1, 1, 36); H.Invulnerable = Mathf.Max(H.Invulnerable, 1); Cam.Quake(Mid, .2f, 26); break;
            }
        }
        void Aimed(float dt)
        {
            var a = Now; Vector3 f = Ahead, r = Vector3.Cross(Vector3.up, f); float u = T/a.Hit, e = Mathf.Clamp01(u), after = Mathf.Clamp01((T-a.Hit)/Mathf.Max(.05f, a.Length-a.Hit));
            switch (a.Id)
            {
                case "zap_right": case "zap_left": { float k = hand == HandR ? 1 : -1; G[hand] = u < 1 ? C+f*(-.2f*Mathf.Sin(e*Mathf.PI))+r*k*.8f+Vector3.up*(.1f+.3f*e) : Vector3.Lerp(C+f*1.25f+r*k*.25f+Vector3.up*.2f, C+f*.4f+r*k*.8f, after); own[hand] = 30; big[hand] = 1+.5f*(1-after)*e; break; }
                case "thunder": case "rain": foreach (int i in new[] { HandR, HandL }) { float k = i == HandR ? 1 : -1; G[i] = u < 1 ? C+Vector3.up*(.9f*e)+r*k*Mathf.Lerp(.8f, .28f, e)+f*.3f : Vector3.Lerp(C+f*1.1f-Vector3.up*.25f+r*k*.5f, C+f*.4f+r*k*.8f, after); own[i] = 26; big[i] = 1+.6f*(1-after)*e; } break;
                case "gust": swell = u < 1 ? 1+.30f*e : Mathf.Lerp(1.30f*.8f, 1, after); for (int i = 0; i < N; i++) if (u >= 1 && i < HandR) G[i] += f*.25f*(1-after); break;
                case "shelter": case "storm": foreach (int i in new[] { HandR, HandL }) { float k = i == HandR ? 1 : -1; G[i] = C+r*k*Mathf.Lerp(.5f, 1.35f, e)+Vector3.up*(.2f+.45f*e); own[i] = 18; } break;
            }
        }
        protected override void During(BeingAct a, float dt) { if (a == Def.Ultimate) H.Velocity *= Mathf.Exp(-4*dt); }
        protected override void Finish(BeingAct a, bool broken) { if (now_ <= 0) swell = 1; big[HandR] = big[HandL] = 1; }

        void Arc_(Vector3 from, ITarget t, float damage, BeingAct a, float width) { Vector3 p = t.Center; Fx.Lightning(from, p, width, Fx.White, Bolt, .2f, 2); Fx.Flare(p, 1.1f+width*4, .12f, Bolt, Fx.White); Fx.Emit(Puff.Spark, p, (from-p).normalized+Vector3.up*.4f, .8f, 8, 6, .04f, .4f, Bolt); Hurt(t, damage, a, (p-from).normalized, Element.Shock, wet.ContainsKey(t)); }
        /// <summary>From one to the next, a little weaker each time.</summary>
        void Zap(Vector3 from, BeingAct a, int jumps, float width)
        {
            var t = Prey != null && Prey.Alive ? Prey : null; float reach = a.Reach; if (t != null && (Kit.Flat(t.Center-C).magnitude-t.Radius > reach || Physics.Linecast(C, t.Center, out var w, L.Sight, QueryTriggerInteraction.Ignore) && Combat.Of(w.collider) != t)) t = null;
            if (t == null) { Vector3 way = Cam.Forward, end = C+way*reach*.8f; if (Physics.Raycast(C, way, out var g, reach*.8f, L.Sight, QueryTriggerInteraction.Ignore)) { end = g.point; Fx.Hit(g.point, g.normal, Fx.On(g), .8f); } Fx.Lightning(from, end, width, Fx.White, Bolt, .16f, 2); return; }
            Arc_(from, t, a.Damage, a, width); dry.Clear(); dry.Add(t); float left = a.Damage; for (int j = 0; j < jumps; j++) { near.Clear(); Combat.Around(t.Center, 5.5f, 1, near); ITarget next = null; float best = 99; foreach (var x in near) { if (!x.Alive || dry.Contains(x)) continue; float m = (x.Center-t.Center).sqrMagnitude; if (m < best) { best = m; next = x; } } if (next == null) break; left *= .62f; Arc_(t.Center, next, left, a, width*.7f); dry.Add(next); t = next; } Game.HitStop(.025f);
        }
        protected override void Strike(BeingAct a)
        {
            switch (a.Id)
            {
                case "zap_right": case "zap_left": flash = Mathf.Max(flash, .9f); Zap(P[hand], a, 1, .09f); Sfx.Play("cloud_zap", P[hand], .9f, Kit.R(.93f, 1.1f), 10); Cam.Punch(.4f); break;
                case "thunder": { flash = 1.8f; Vector3 p = Prey != null && Prey.Alive ? Prey.Center : C+Ahead*6; if (Kit.Ground(p+Vector3.up, out var g, 1, 4)) p = g.point; Zap(P[HandR], a, 2, .16f); Fx.Lightning(p+Vector3.up*9, p, .24f, Fx.White, Bolt, .26f, 4); Fx.Shock(p, 3, .35f, Bolt*.7f); Fx.Scorch(p, Vector3.up, 1.2f, Bolt, 5); Fx.Light(p+Vector3.up, new Color(.7f, .8f, 1), 9, 13, .3f); Sfx.Play("cloud_thunder", p, 1, Kit.R(.95f, 1.05f), 18); Cam.Quake(p, .25f, 18); Cam.Punch(1); break; }
                case "gust":
                    {
                        Vector3 f = Ahead; int n = Arc(a, Mid, f, Element.Impact); foreach (var t in Hits) if (t is Foe x) x.Steer(f*21+Vector3.up*5.5f, 1, .7f); Sfx.Play("cloud_gust", Mid, 1, 1, 16); for (int i = 0; i < 9; i++) { Vector3 d = Quaternion.Euler(0, (i-4)*9, 0)*f; Fx.Emit(Puff.Smoke, C+d*.8f, d, .06f, 4, 22, .7f, .55f, Mist); } for (int i = 0; i < 3; i++) Fx.Ring(C+f*(1.2f+i*2), f, .5f, 1.5f+i*.8f, .3f+.08f*i, Mist, Fx.White, .10f); Fx.Warp(C+f*4, 6, .35f, .07f); H.Velocity -= f*6; Cam.Punch(1); Cam.Quake(Mid, .2f, 14); if (n > 0) Game.HitStop(.03f); break;
                    }
                case "rain": { rainAt = (Prey != null && Prey.Alive ? Prey.Center : C+Ahead*7); if (Kit.Ground(rainAt+Vector3.up, out var g, 1, 6)) rainAt = g.point; rain = a.Beats*a.Every+.2f; drops = 0; Sfx.Play("cloud_rain", rainAt, 1, 1, 16); Fx.Smoke(rainAt+Vector3.up*4.4f, 2.2f, new Color(.42f, .42f, .60f, .75f), 14, a.Beats*a.Every); break; }
                case "shelter": shelter = 4.5f; H.Shield = Mathf.Min(H.MaxShield, H.Shield+55); Sfx.Play("cloud_shelter", Mid, 1, 1, 12); Fx.Shell(C, .4f, 3.6f, .4f, Mist, Fx.White); Arc(a, Mid, Ahead, Element.Shock); flash = 1; break;
                case "storm": now_ = a.Beats*a.Every+.3f; strike = 0; flash = 3; Sfx.Play("cloud_thunder", Mid, 1, .7f, 30); Fx.Shock(Pos, a.Reach*.7f, .7f, Bolt); Fx.Shell(C, .5f, 9, .5f, Bolt*.6f, Fx.White); Fx.Smoke(C+Vector3.up*3, 3.4f, new Color(.20f, .18f, .34f, .8f), 20, a.Beats*a.Every+.6f); Fx.Light(C, new Color(.7f, .8f, 1), 12, 22, .6f); Cam.Quake(Mid, .5f, 30); Cam.Punch(1.6f); break;
            }
        }
        public override void Fight(float dt)
        {
            base.Fight(dt); if (wet.Count > 0) { dry.Clear(); foreach (var t in wet.Keys) dry.Add(t); foreach (var t in dry) { float s = wet[t]-dt; if (s <= 0 || !t.Alive) wet.Remove(t); else wet[t] = s; } }
            if (rain > 0)
            {
                var a = Def.Skills[1]; rain -= dt; for (int i = 0; i < 3; i++) { Vector2 q = Random.insideUnitCircle*a.Reach*.36f; Fx.Emit(Puff.Spark, rainAt+new Vector3(q.x, 4.2f, q.y), Vector3.down, .01f, 1, 15, .03f, .28f, Rain); }
                if (a.Beats*a.Every+.2f-rain > drops*a.Every+.2f && drops < a.Beats) { drops++; near.Clear(); Combat.Around(rainAt+Vector3.up*.8f, a.Reach*.36f+.4f, 1, near); foreach (var t in near.ToArray()) { wet[t] = 4; Hurt(t, a.Damage, a, Vector3.down*.3f, Element.Shock, false, 0); Fx.Emit(Puff.Spark, t.Center+Vector3.up*.5f, Vector3.up, .9f, 4, 2.5f, .03f, .35f, Rain); } if (near.Count > 0 && drops%3 == 0) { var t = near[Random.Range(0, near.Count)]; Fx.Lightning(rainAt+Vector3.up*4.2f, t.Center, .07f, Fx.White, Bolt, .16f, 2); Sfx.Play("cloud_zap", t.Center, .5f, 1.2f, 7); } Fx.Ring(rainAt+Vector3.up*.06f, Vector3.up, .2f, a.Reach*.36f, .45f, Rain*.5f, Rain*.2f, .03f); }
            }
            Shelter(dt); if (now_ > 0) Storm(dt);
        }
        /// <summary>A shell of turning vapour: it takes most of what flies in, and gives a small shock to whoever comes too close.</summary>
        void Shelter(float dt)
        {
            if (shelter <= 0) { if (dome && dome.gameObject.activeSelf) dome.gameObject.SetActive(false); return; } shelter -= dt; if (!dome) { dome = Kit.Child(Space, "dome"); dome.gameObject.AddComponent<MeshFilter>().sharedMesh = Turned.Make("puff", Turned.Ball, 24, 16, null, false); var r = dome.gameObject.AddComponent<MeshRenderer>(); domeSkin = Mine(new Material(Kit.Sh("Aura"))); domeSkin.SetFloat("_Mode", 0); domeSkin.SetColor("_A", new Color(.9f, 1.15f, 2)); domeSkin.SetColor("_Dark", new Color(0, 0, 0, .15f)); domeSkin.SetFloat("_Sharp", 2.2f); r.sharedMaterial = domeSkin; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; }
            dome.gameObject.SetActive(!Hidden); dome.position = C; dome.localScale = Vector3.one*1.75f*Kit.OutBack(Mathf.Clamp01((4.5f-shelter)*4)); domeSkin.SetFloat("_Power", Mathf.Clamp01(shelter*2)*(.8f+.2f*Mathf.Sin(Clock*6))); H.Shield = Mathf.Min(H.MaxShield, H.Shield+dt*5); if (Random.value < dt*14) { float q = Clock*4+Random.value; Fx.Smoke(C+new Vector3(Mathf.Cos(q), Kit.R(-.4f, .5f), Mathf.Sin(q))*1.5f, .25f, Mist, 1, .5f); }
        }
        void Storm(float dt)
        {
            var a = Def.Ultimate; now_ -= dt; swell = Kit.Damp(swell, now_ > .3f ? 1.6f : 1, 5, dt); lift = Mathf.Max(lift, .9f); flash = Mathf.Max(flash, .3f); Farther = 2; if (Random.value < dt*22) { float q = Random.value*6.283f, r = Kit.R(2, a.Reach*.8f); Fx.Emit(Puff.Spark, C+new Vector3(Mathf.Cos(q)*r, 4.5f, Mathf.Sin(q)*r), Vector3.down, .02f, 2, 16, .03f, .35f, Rain); }
            float t = a.Beats*a.Every+.3f-now_; if (strike < a.Beats && t > strike*a.Every)
            {
                strike++; near.Clear(); Combat.Around(Mid, a.Reach, 1, near); near.RemoveAll(x => !x.Alive); bool last = strike == a.Beats; int n = last ? near.Count : Mathf.Min(2, near.Count); for (int i = 0; i < n; i++) { var x = near[(i*3+strike)%near.Count]; if (!x.Alive) continue; Vector3 p = x.Center; Fx.Lightning(p+new Vector3(Kit.R(-2, 2), 9, Kit.R(-2, 2)), p, last ? .30f : .18f, Fx.White, Bolt, .24f, 4); Arc_(P[i%2 == 0 ? HandR : HandL], x, last ? a.Last : a.Damage, a, .08f); Fx.Shock(p-Vector3.up*.8f, 2, .3f, Bolt*.7f); }
                if (n == 0) { float q = strike*2.4f; Vector3 p = Pos+new Vector3(Mathf.Cos(q), 0, Mathf.Sin(q))*5; Fx.Lightning(p+Vector3.up*9, p, .16f, Fx.White, Bolt, .22f, 3); } flash = last ? 3 : 1.6f; Fx.Light(C+Vector3.up, new Color(.7f, .8f, 1), last ? 12 : 7, 18, .2f); Sfx.Play(last ? "cloud_thunder" : "cloud_zap", Mid, 1, last ? .75f : Kit.R(.8f, 1), 16); Cam.Quake(Mid, last ? .5f : .16f, 20); if (last) Game.HitStop(.06f);
            }
            if (now_ <= 0) { now_ = 0; swell = 1; Farther = 0; }
        }
        void Quiet() { rain = shelter = 0; Farther = 0; if (dome) dome.gameObject.SetActive(false); }
    }
}
