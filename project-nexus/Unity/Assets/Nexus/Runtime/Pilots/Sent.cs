using System.Collections.Generic;
using UnityEngine;
using V3 = Nexus.Net.V3;

namespace Nexus
{
    /// <summary>
    /// What an ability sends out and what then acts by itself: seekers, embers, a sentry, a companion. Enough to cast the old powers with every body of the pilots. In the
    /// real game the word Spawn leads to the shots and helpers that are there already; these here run in the picture and not in the rules, a server could not repeat them.
    /// </summary>
    public sealed class Sent
    {
        sealed class One { public string What; public Vector3 P, V, From; public float Left, Amount, Next, W; public PilotBody By, Prey; public Transform T; }
        readonly PilotField F; readonly List<One> all = new List<One>(); public int Count => all.Count;
        public Sent(PilotField f) => F = f;
        static bool Stands(string w) => w == "sentry" || w == "wasp";

        public bool Send(string what, Vector3 at, Vector3 way, float amount, float seconds, PilotBody by)
        {
            if (what != "seeker" && what != "ember" && !Stands(what)) return false; if (way.sqrMagnitude < .01f) way = by.transform.forward;
            var o = new One { What = what, By = by, W = Sizes.Width(by.Height), Amount = amount, Left = seconds, P = by.Figure.Out, From = at };
            if (Stands(what))
            {
                // One of a kind per owner: a new one takes the place of the old one.
                for (int i = all.Count-1; i >= 0; i--) if (all[i].By == by && all[i].What == what) End(i); o.T = Kit.Spawn("weapons/drone_turret", F.transform).transform; o.T.localScale = Vector3.one*o.W*(what == "wasp" ? .55f : 1);
                if (what == "sentry") { o.P = at; o.P.y = F.Ground.Height(at); } Sfx.Play("servo", o.P, .7f, 1, 10); Fx.Ring(o.P+Vector3.up*.1f, Vector3.up, .1f, 1.1f*o.W, .4f, Fx.Teal*.7f, Fx.Teal*.3f);
            }
            else if (what == "seeker")
            {
                o.V = (way.normalized+Vector3.up*Random.Range(.5f, 1.1f)+Vector3.Cross(Vector3.up, way).normalized*Random.Range(-.9f, .9f)).normalized*13*Mathf.Sqrt(o.W); o.T = Kit.Spawn("weapons/missile", F.transform).transform; o.T.localScale = Vector3.one*o.W*.8f; Sfx.Play("missiles", o.P, .5f, Random.Range(.95f, 1.1f), 10, .03f); Fx.Emit(Puff.Smoke, o.P, -way, .5f, 3, 2, .22f*o.W, .6f, new Color(.7f, .68f, .64f, .35f));
            }
            else { o.V = (way.normalized+Random.insideUnitSphere*.02f)*58; Sfx.Play("shot_lark", o.P, .35f, Random.Range(1, 1.15f), 10, .03f); Fx.Flare(o.P, .35f*o.W, .06f, Fx.Amber*2, Fx.Coral); }
            all.Add(o); return true;
        }
        void End(int i) { if (all[i].T) Object.Destroy(all[i].T.gameObject); all.RemoveAt(i); }
        public void Clear() { while (all.Count > 0) End(all.Count-1); }
        PilotBody Near(Vector3 p, int side, float far) { PilotBody best = null; foreach (var b in F.Bodies_) if (b.Alive && b.Side != side) { float d = (b.Aimable(p)-p).magnitude-b.Radius; if (d < far) { far = d; best = b; } } return best; }

        public void Tick(float dt)
        {
            for (int i = all.Count-1; i >= 0; i--)
            {
                var o = all[i]; o.Left -= dt; if (o.Left <= 0 || !o.By) { End(i); continue; }
                if (Stands(o.What))
                {
                    if (o.What == "wasp") { float a = Time.time*1.5f; Vector3 goal = o.By.Center+new Vector3(Mathf.Cos(a)*1.5f*o.W, o.By.Height*.35f+.5f*o.W, Mathf.Sin(a)*1.5f*o.W); o.P = Kit.Damp(o.P, goal, 5, dt); }
                    var prey = Near(o.P, o.By.Side, 24*Sizes.Reach(o.By.Height)); Vector3 to = prey ? prey.Aimable(o.P)-o.P : o.By.transform.forward; o.T.SetPositionAndRotation(o.P, Kit.Damp(o.T.rotation, Quaternion.LookRotation(o.What == "sentry" ? Kit.Flat(to) : to), 9, dt));
                    if (prey && (o.Next -= dt) < 0) { o.Next = .45f; Vector3 m = o.P+Vector3.up*.5f*o.W*(o.What == "wasp" ? .4f : 1); Fx.Beam(m, m+to.normalized*Mathf.Max(.5f, to.magnitude-prey.Radius), .02f*o.W, .07f, Fx.Amber*1.6f, Fx.Coral); Sfx.Play("shot_vesper", m, .3f, 1.2f, 10, .03f); Strike(o, prey, prey.Aimable(m)-to.normalized*prey.Radius, to.normalized, Element.Kinetic); }
                    continue;
                }
                if (o.What == "seeker")
                {
                    if (!o.Prey || !o.Prey.Alive) o.Prey = Near(o.P, o.By.Side, 60); if (o.Prey) { Vector3 want = (o.Prey.Aimable(o.P)-o.P).normalized; float v = Mathf.Min(30, o.V.magnitude+34*dt); o.V = Vector3.RotateTowards(o.V, want*v, 5.5f*dt, 40*dt); } o.T.SetPositionAndRotation(o.P, Quaternion.LookRotation(o.V)); if (Kit.Chance(dt*30)) Fx.Emit(Puff.Smoke, o.P, -o.V, .2f, 1, .6f, .14f*o.W, .6f, new Color(.72f, .70f, .66f, .28f));
                }
                Vector3 next = o.P+o.V*dt; if (o.What == "ember") Fx.Beam(o.P, next, .035f*o.W, .05f, Fx.Amber*2, Fx.Coral);
                foreach (var b in F.Bodies_)
                {
                    if (!b.Alive || b.Side == o.By.Side) continue; float r = b.Radius*.9f+.12f*o.W; Vector3 near = Near(o.P, next, b); if ((near-Axis(b, near)).magnitude > r) continue;
                    Strike(o, b, near, o.V.normalized, o.What == "seeker" ? Element.Blast : Element.Energy); if (o.What == "seeker") Fx.Explode(near, 1.1f*o.W, Boom.Fire); else Fx.Emit(Puff.Spark, near, -o.V, .6f, 4, 5, .03f, .25f, Fx.Amber*2); o.Left = 0; break;
                }
                o.P = next; if (o.Left > 0 && o.P.y < F.Ground.Height(o.P)) { if (o.What == "seeker") Fx.Explode(o.P, .8f*o.W, Boom.Fire); o.Left = 0; } if (o.Left <= 0) End(i);
            }
        }
        static Vector3 Axis(PilotBody b, Vector3 p) { Vector3 f = b.transform.position; float low = Mathf.Min(b.Radius, b.Height*.5f); return new Vector3(f.x, f.y+Mathf.Clamp(p.y-f.y, low, Mathf.Max(low, b.Height-low)), f.z); }
        static Vector3 Near(Vector3 a, Vector3 b, PilotBody x) { Vector3 d = b-a, q = Axis(x, a); float m = d.sqrMagnitude; return m < 1e-6f ? a : a+d*Mathf.Clamp01(Vector3.Dot(q-a, d)/m); }
        void Strike(One o, PilotBody b, Vector3 at, Vector3 way, Element kind)
        {
            float a = b.Hurt(new Harm { Amount = Damage.Of(o.Amount, o.By.Power, Toughness.Of(b.Stuff, kind), 1, b.Armour, b.Open), Kind = kind, At = PilotField.N(at), Way = PilotField.N(way), By = o.By.Key }); F.Count(o.By, o.What, a);
        }
    }
}
