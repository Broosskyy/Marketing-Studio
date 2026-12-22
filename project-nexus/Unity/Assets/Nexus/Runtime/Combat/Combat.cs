using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    public enum Element { Kinetic, Blade, Energy, Blast, Shock, Impact }
    /// <summary>One damage event. Everything that hurts goes through this struct.</summary>
    public struct Hit { public float Damage, Stagger; public Vector3 Point, Dir, Normal; public Element Kind; public bool Crit, FromHero; public Collider Part; public float Push; }

    /// <summary>Anything that can be damaged. Side 0 is the player's side, 1 hostile, 2 neutral props.</summary>
    public interface ITarget { int Side { get; } bool Alive { get; } Vector3 Center { get; } float Radius { get; } int Surface { get; } bool Take(Hit h); }

    /// <summary>Registry of targets plus the shared rules for shots, blasts and lock-on.</summary>
    public static class Combat
    {
        public static readonly List<ITarget> Targets = new List<ITarget>(); static readonly RaycastHit[] hits = new RaycastHit[48];
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() => Targets.Clear();
        public static ITarget Of(Collider c) => c ? c.GetComponentInParent<ITarget>() : null;

        /// <summary>Best target near the aim ray, scored by angle and distance.</summary>
        public static ITarget Seek(Vector3 from, Vector3 dir, float range, float angle, int side = 1, bool sight = true)
        {
            ITarget best = null; float score = 1; foreach (var t in Targets) { if (t.Side != side || !t.Alive) continue; Vector3 d = t.Center-from; float m = d.magnitude; if (m > range+t.Radius || m < .01f) continue; float a = Mathf.Max(0, Vector3.Angle(dir, d)-Mathf.Atan2(t.Radius, m)*Mathf.Rad2Deg); if (a > angle) continue; float s = a/angle*.7f+m/range*.3f; if (s >= score) continue; if (sight && Physics.Raycast(from, d/m, m-t.Radius-.2f, L.Sight, QueryTriggerInteraction.Ignore)) continue; score = s; best = t; } return best;
        }
        public static int Around(Vector3 p, float r, int side, List<ITarget> o) { o.Clear(); foreach (var t in Targets) if (t.Alive && t.Side == side && (t.Center-p).sqrMagnitude < (r+t.Radius)*(r+t.Radius)) o.Add(t); o.Sort((a, b) => (a.Center-p).sqrMagnitude.CompareTo((b.Center-p).sqrMagnitude)); return o.Count; }

        /// <summary>Hitscan shot with pierce. Returns the end point.</summary>
        public static Vector3 Ray(Vector3 from, Vector3 dir, float range, Hit h, int mask, float pierce, int impactSkin, System.Action<ITarget, bool> onHit = null)
        {
            int n = Physics.SphereCastNonAlloc(from, .035f, dir, hits, range, mask, QueryTriggerInteraction.Ignore); System.Array.Sort(hits, 0, n, Order.I); var done = new HashSet<ITarget>(); Vector3 end = from+dir*range;
            for (int i = 0; i < n; i++)
            {
                var r = hits[i]; if (r.distance <= 0) continue; end = r.point; var t = Of(r.collider); if (t != null && (!t.Alive || !done.Add(t))) continue;
                h.Point = r.point; h.Normal = r.normal; h.Dir = dir; h.Part = r.collider; if (t != null && !(h.FromHero && t.Side == 0)) { bool crit = h.Crit; bool ok = t.Take(h); Fx.Impact(r.point, r.normal, t.Surface, impactSkin, crit); if (ok) onHit?.Invoke(t, crit); if (pierce-- >= 1) continue; }
                else if (t == null) { Fx.Impact(r.point, r.normal, 0, impactSkin, false); if (Kit.Chance(.35f)) Sfx.Play("ricochet", r.point, .5f, 1, 4, .06f); }
                return end;
            }
            return n > 0 && done.Count > 0 ? from+dir*range : end;
        }
        sealed class Order : IComparer<RaycastHit> { public static readonly Order I = new Order(); public int Compare(RaycastHit a, RaycastHit b) => a.distance.CompareTo(b.distance); }

        static readonly List<ITarget> found = new List<ITarget>(); static readonly Collider[] cols = new Collider[64];
        /// <summary>Area damage with falloff. Hostile blasts hurt the player's side, the hero's blasts hurt enemies and props.</summary>
        public static int Blast(Vector3 p, float radius, float damage, bool fromHero, Element kind = Element.Blast, float push = 14, float stagger = 40, System.Action<ITarget, bool> onHit = null)
        {
            int count = 0; found.Clear(); foreach (var t in Targets) if (t.Alive && (t.Side == 2 || t.Side == (fromHero ? 1 : 0)) && (t.Center-p).magnitude < radius+t.Radius) found.Add(t);
            foreach (var t in found.ToArray()) { Vector3 d = t.Center-p; float k = 1-Mathf.Clamp01((d.magnitude-t.Radius)/radius); var dir = (d.normalized+Vector3.up*.35f).normalized; if (t.Take(new Hit { Damage = damage*(.35f+.65f*k), Stagger = stagger*k, Point = t.Center-d.normalized*t.Radius*.8f, Dir = dir, Normal = -dir, Kind = kind, FromHero = fromHero, Push = push*k })) { count++; onHit?.Invoke(t, false); } }
            int n = Physics.OverlapSphereNonAlloc(p, radius, cols, 1 << L.Debris | 1 << L.Vehicle, QueryTriggerInteraction.Ignore); for (int i = 0; i < n; i++) if (cols[i].attachedRigidbody && !cols[i].attachedRigidbody.isKinematic) cols[i].attachedRigidbody.AddExplosionForce(push*(cols[i].gameObject.layer == L.Debris ? 1 : cols[i].attachedRigidbody.mass*.4f), p, radius*1.3f, .6f, ForceMode.Impulse); return count;
        }
    }

    /// <summary>Pooled projectile: plasma, missiles, thrown shield, grenades and enemy shots share the same flight code.</summary>
    public sealed class Bolt : MonoBehaviour
    {
        public float Damage, Blast, Gravity, Turn, Life, Radius = .12f; public Vector3 V; public bool Hero; public ITarget Aim; public Vector3 AimPoint; public bool HasPoint; public Boom Style; public System.Action<Bolt, ITarget> Done; public System.Action<ITarget, bool> OnHit; public string Sound; TrailRenderer trail; Transform body; float age; int bounces;
        public static Bolt Shoot(Vector3 p, Vector3 v, float damage, bool hero, Color a, Color b, float size = .35f, string model = null)
        {
            var go = new GameObject("bolt"); var o = go.AddComponent<Bolt>(); go.transform.position = p; go.transform.rotation = Quaternion.LookRotation(v); o.V = v; o.Damage = damage; o.Hero = hero; o.Life = 5; if (model != null) { o.body = Kit.Spawn(model, go.transform).transform; } var r = Fx.Surface(go.transform, Fx.Quad, 0, a, b, Vector4.zero, .1f); o.glow = r.transform; o.glow.localScale = Vector3.one*size*(model == null ? 2.6f : 1.4f); o.trail = Fx.Trail(go.transform, model == null ? .12f : .5f, size, a, b); return o;
        }
        Transform glow; public Bolt Bouncy(int n) { bounces = n; return this; }
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0) return; age += dt; if (age > Life) { End(null, transform.position, Vector3.up); return; } V += Vector3.down*Gravity*dt; if (Turn > 0) { Vector3? at = Aim != null && Aim.Alive ? Aim.Center : HasPoint ? AimPoint : (Vector3?)null; if (at.HasValue) V = Vector3.RotateTowards(V, (at.Value-transform.position).normalized*V.magnitude, Turn*Mathf.Deg2Rad*dt*Mathf.Clamp01(age*3), 0); }
            Vector3 p = transform.position, step = V*dt; float len = step.magnitude; if (Cam.View && glow) glow.rotation = Cam.View.transform.rotation;
            if (Physics.SphereCast(p, Radius, V.normalized, out var h, len, Hero ? L.Shot : L.Solid, QueryTriggerInteraction.Ignore))
            {
                var t = Combat.Of(h.collider); if (t != null && Hero && t.Side == 0) { transform.position = p+step; return; } if (bounces > 0 && t == null) { bounces--; V = Vector3.Reflect(V, h.normal)*.62f; transform.position = h.point+h.normal*(Radius+.02f); Sfx.Play("casing", h.point, .8f, .6f); return; } End(t, h.point, h.normal); return;
            }
            if (!Hero) foreach (var t in Combat.Targets) if (t.Side == 0 && t.Alive) { Vector3 d = t.Center-p; float along = Mathf.Clamp(Vector3.Dot(d, V.normalized), 0, len); if ((d-V.normalized*along).sqrMagnitude < (t.Radius+Radius)*(t.Radius+Radius)) { End(t, p+V.normalized*along, -V.normalized); return; } }
            transform.position = p+step; if (V.sqrMagnitude > .1f) transform.rotation = Quaternion.LookRotation(V); if (body && bounces > 0) body.Rotate(500*dt, 300*dt, 0);
        }
        void End(ITarget t, Vector3 p, Vector3 n)
        {
            if (Blast > 0) { Fx.Explode(p, Blast, Style); Combat.Blast(p, Blast, Damage, Hero, Element.Blast, 12, 45, OnHit); } else if (t != null) { bool ok = t.Take(new Hit { Damage = Damage, Point = p, Normal = n, Dir = V.normalized, Kind = Element.Energy, FromHero = Hero, Stagger = 8, Push = 3 }); Fx.Impact(p, n, Hero ? t.Surface : 0, 0, false); if (ok) OnHit?.Invoke(t, false); } else if (age < Life) Fx.Impact(p, n, 0, 0, false);
            Done?.Invoke(this, t); if (trail) { trail.transform.SetParent(null, true); } Destroy(gameObject);
        }
    }

    /// <summary>Rigid pieces that fall off things. Limited in number and cleaned up by age.</summary>
    public static class Debris
    {
        static readonly Queue<GameObject> all = new Queue<GameObject>(); [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() => all.Clear();
        public static Rigidbody Throw(Transform part, Vector3 v, float life = 9, float mass = 4)
        {
            part.SetParent(null, true); foreach (var c in part.GetComponentsInChildren<Collider>()) Object.Destroy(c); part.gameObject.layer = L.Debris; var r = part.GetComponentInChildren<Renderer>(); if (r) { var b = part.gameObject.AddComponent<BoxCollider>(); var lb = r.localBounds; b.center = part.InverseTransformPoint(r.transform.TransformPoint(lb.center)); b.size = Vector3.Max(Vector3.Scale(lb.size, r.transform.localScale)*.8f, Vector3.one*.04f); }
            var rb = part.gameObject.AddComponent<Rigidbody>(); rb.mass = mass; rb.linearVelocity = v; rb.angularVelocity = Random.insideUnitSphere*9; rb.interpolation = RigidbodyInterpolation.Interpolate; all.Enqueue(part.gameObject); Object.Destroy(part.gameObject, life); while (all.Count > 90) { var o = all.Dequeue(); if (o) Object.Destroy(o); } return rb;
        }
    }
}
