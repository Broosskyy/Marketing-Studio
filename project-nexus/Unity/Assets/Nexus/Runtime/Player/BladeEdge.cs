using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// What is seen is what hits: around the moment of contact the way of the visible edge through the air is tested, frame by frame and in between.
    /// Every target is struck once per blow. The edge is a little wider than the steel, as wide as its trail.
    /// </summary>
    public sealed partial class Blade
    {
        /// <summary>Extra width around the edge in metres. The light trail is that wide.</summary>
        public const float Tolerance = .30f;
        const float Before = .075f, After = .11f; const int Kept = 12;
        struct Line { public Vector3 A, B; public float T; public bool Ok; }
        readonly Line[] right = new Line[Kept], left = new Line[Kept];
        readonly List<ITarget> struck = new List<ITarget>(), touched = new List<ITarget>();
        int at;
        float open, clock, hitAt, blow;
        bool fresh, lastBlow;
        ITarget prey;

        /// <summary>Of the last blow, for tests: how near the visible weapon came to the target that was struck.</summary>
        public float Closest { get; private set; }
        public int Struck => struck.Count; public float Late_ => clock-hitAt; public int Blows { get; private set; }

        /// <summary>How far the middle of the hero stands from the surface of the target when the blow lands. Follows from arm and weapon.</summary>
        float Near => move == Move.Kick ? .55f : def.Id == "gavel" ? .95f : def.Id == "tideblade" ? .90f : def.Id == "bulwark" ? .50f : .30f;

        /// <summary>For tests: how far the visible weapon is from a target in this moment, right and left hand. Below zero it is inside.</summary>
        public Vector2 Gap(ITarget t)
        {
            float Of(Line l) => l.Ok ? Away(t.Center, l.A, l.B)-t.Radius-held.D.Edge : 99;
            return held == null ? new Vector2(99, 99) : new Vector2(Of(right[at]), Of(left[at]));
        }
        void Edge(Line[] l, bool ok, Vector3 a, Vector3 b) => l[at] = new Line { A = a, B = b, T = clock, Ok = ok };
        void Record(float dt)
        {
            clock += dt;
            at = (at+1)%Kept;
            var r = hero.Rig;
            if (move == Move.Kick && clip != null) Edge(right, true, r.FootR.position, Vector3.Lerp(r.FootR.position, r.ThighR.position, .4f));
            else Edge(right, grip.Edge(held, out var a, out var b), a, b);
            Edge(left, grip.Edge(heldL, out var c, out var d), c, d);
        }

        public void Late(float dt)
        {
            if (def == null || !weapon) return;
            if (swing <= 0 && open <= 0) { right[at].Ok = left[at].Ok = false; return; }
            Record(dt);
            if (open <= 0) return;
            touched.Clear();
            float back = fresh ? Before : dt+.001f;
            foreach (var t in Combat.Targets)
                if (t.Alive && t.Side != 0 && !struck.Contains(t) && (Touches(right, t, back) || Touches(left, t, back) || Pressed(t))) touched.Add(t);
            near.Clear();
            Vector3 centre = hero.Center;
            foreach (var t in touched)
            {
                struck.Add(t);
                if (Cut(t, centre, blow, lastBlow)) near.Add(t);
            }
            bool first = hitsInSwing == 0;
            hitsInSwing += near.Count;
            if (near.Count > 0 && (fresh || first)) Contact(centre, lastBlow, blow);
            if (fresh && move == Move.Finisher) FinisherEffect(centre, hero.transform.forward, blow);
            if (move == Move.Launch && near.Count > 0 && first && Controls.Held("melee")) Follow();
            fresh = false;
            open -= dt;
        }
        /// <summary>Somebody who stands so close that the edge passes behind them.</summary>
        bool Pressed(ITarget t)
        {
            Vector3 d = t.Center-hero.Center;
            return d.magnitude < t.Radius+.55f && Vector3.Dot(d, hero.transform.forward) > -.1f;
        }
        bool Touches(Line[] l, ITarget t, float back)
        {
            float wide = t.Radius+held.D.Edge+Tolerance;
            Vector3 c = t.Center;
            // 70 ms before contact the edge is still over the shoulder: until the blow lands it hurts nobody behind the hero, unless it goes all the way round
            bool behind = clip != "melee_spin" && clip != "fin_twin" && Vector3.Dot(c-hero.Center, hero.transform.forward) < 0;
            for (int i = 0; i < Kept-1; i++)
            {
                int now = (at-i+Kept*2)%Kept, old = (now-1+Kept)%Kept;
                if (!l[now].Ok || clock-l[now].T > back) return false;
                int steps = l[old].Ok && l[now].T-l[old].T < .1f ? 4 : 1;
                for (int s = 0; s < steps; s++)
                {
                    float k = steps == 1 ? 1 : (s+1)/(float)steps;
                    float when = Mathf.Lerp(l[old].T, l[now].T, k);
                    if (clock-when > back || behind && when < hitAt) continue;
                    float m = Away(c, Vector3.Lerp(l[old].A, l[now].A, k), Vector3.Lerp(l[old].B, l[now].B, k));
                    if (m > wide) continue;
                    Closest = Mathf.Max(0, m-t.Radius-held.D.Edge);
                    return true;
                }
            }
            return false;
        }
        /// <summary>Distance of a point from the edge. Height counts less, because bodies are taller than wide.</summary>
        static float Away(Vector3 p, Vector3 a, Vector3 b)
        {
            const float Tall = .6f;
            p.y *= Tall;
            a.y *= Tall;
            b.y *= Tall;
            Vector3 d = b-a;
            float k = Mathf.Clamp01(Vector3.Dot(p-a, d)/Mathf.Max(1e-6f, d.sqrMagnitude));
            return Vector3.Distance(p, a+d*k);
        }

        /// <summary>The step towards the target lasts until the blow lands, so that the edge arrives where the target stands.</summary>
        void Chase()
        {
            if (prey == null || swing <= 0) return;
            if (clock > hitAt || !prey.Alive)
            {
                // arrived: the blow stops the leap, or the hero runs on through the body
                prey = null;
                if (hero.Grounded && !hero.Flying) hero.Velocity = Kit.Flat(hero.Velocity)*.15f+Vector3.up*hero.Velocity.y;
                return;
            }
            float left_ = hitAt-clock;
            Vector3 d = prey.Center-hero.Center;
            Dir = Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg;
            float gap = Kit.Flat(d).magnitude-prey.Radius-Near, most = hero.Armored ? 34 : 12;
            if (hero.Flying || !hero.Grounded)
            {
                float far = d.magnitude-prey.Radius-Near;
                Vector3 v = d.normalized*Mathf.Clamp(far/Mathf.Max(.05f, left_), 0, most);
                hero.Velocity = hero.Flying ? v : new Vector3(v.x, hero.Velocity.y, v.z);
            }
            else hero.Velocity = gap > .02f ? Kit.Flat(d).normalized*Mathf.Min(gap/Mathf.Max(.05f, left_), most) : Kit.Flat(hero.Velocity)*.5f;
        }
    }
}
