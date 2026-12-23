using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>One damage event. Everything that hurts goes through this struct.</summary>
    public struct Hit { public float Damage, Stagger; public Vector3 Point, Dir, Normal; public Element Kind; public bool Crit, FromHero; public Collider Part; public float Push; public WeaponDef Gun; public HitZone Zone; public bool Heavy, GuardBreak; public ITarget From;
        /// <summary>The announced attack this belongs to. Decides whether a guard helps. Null behaves like a plain blow.</summary>
        public AttackDef Attack;
        /// <summary>Where it came from. Unknown is worked out from the kind of damage.</summary>
        public Source Via;
        /// <summary>Protection it met on the way: share that is left (0 means none was met), whether that was a shield, and whether the guard broke.</summary>
        public float Kept; public bool Shielded, Broken;
        /// <summary>A shield, plate or guard takes most of it. Keeps count, so that the blow is shown as what it was.</summary>
        public void Guard(float share, bool shield = false) { Damage *= share; Kept = (Kept <= 0 ? 1 : Kept)*share; Shielded |= shield; }
    }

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
                h.Point = r.point; h.Normal = r.normal; h.Dir = dir; h.Part = r.collider; if (t != null && !(h.FromHero && t.Side == 0)) { var shot = Zones.Apply(h, t, hits, i, n); bool crit = shot.Crit; Impact.Skin = impactSkin; bool ok = t.Take(shot); Fx.Impact(r.point, r.normal, t.Surface, impactSkin, crit); if (ok) onHit?.Invoke(t, crit); if (pierce-- >= 1) continue; }
                else if (t == null) { if (impactSkin == 0) Fx.Hit(r.point, r.normal, Fx.On(r), Mathf.Clamp(h.Damage/25, .4f, 3)); else Fx.Impact(r.point, r.normal, 0, impactSkin, false); if (Kit.Chance(.35f)) Sfx.Play("ricochet", r.point, .5f, 1, 4, .06f); }
                return end;
            }
            return n > 0 && done.Count > 0 ? from+dir*range : end;
        }
        sealed class Order : IComparer<RaycastHit> { public static readonly Order I = new Order(); public int Compare(RaycastHit a, RaycastHit b) => a.distance.CompareTo(b.distance); }

        static readonly List<ITarget> found = new List<ITarget>(); static readonly Collider[] cols = new Collider[64];
        /// <summary>Area damage with falloff. Hostile blasts hurt the player's side, the hero's blasts hurt enemies and props.</summary>
        public static int Blast(Vector3 p, float radius, float damage, bool fromHero, Element kind = Element.Blast, float push = 14, float stagger = 40, System.Action<ITarget, bool> onHit = null, AttackDef attack = null)
        {
            int count = 0; found.Clear(); foreach (var t in Targets) if (t.Alive && (t.Side == 2 || t.Side == (fromHero ? 1 : 0)) && (t.Center-p).magnitude < radius+t.Radius) found.Add(t);
            foreach (var t in found.ToArray()) { Vector3 d = t.Center-p; float k = 1-Mathf.Clamp01((d.magnitude-t.Radius)/radius); var dir = (d.normalized+Vector3.up*.35f).normalized; if (t.Take(new Hit { Damage = damage*(.35f+.65f*k), Stagger = stagger*k, Point = t.Center-d.normalized*t.Radius*.8f, Dir = dir, Normal = -dir, Kind = kind, FromHero = fromHero, Push = push*k, Via = Source.Blast, Attack = attack })) { count++; onHit?.Invoke(t, false); } }
            int n = Physics.OverlapSphereNonAlloc(p, radius, cols, 1 << L.Debris | 1 << L.Vehicle, QueryTriggerInteraction.Ignore); for (int i = 0; i < n; i++) if (cols[i].attachedRigidbody && !cols[i].attachedRigidbody.isKinematic) cols[i].attachedRigidbody.AddExplosionForce(push*(cols[i].gameObject.layer == L.Debris ? 1 : cols[i].attachedRigidbody.mass*.4f), p, radius*1.3f, .6f, ForceMode.Impulse); return count;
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
