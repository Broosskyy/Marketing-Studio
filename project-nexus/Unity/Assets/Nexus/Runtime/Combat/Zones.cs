using UnityEngine;

namespace Nexus
{
    /// <summary>Works out which part of a body a shot met and what that part and the distance do to the damage.</summary>
    public static class Zones
    {
        /// <summary>
        /// The outer hull of a body is met first, so the hits behind it are searched for a head or weak spot of the same target.
        /// </summary>
        public static Hit Apply(Hit h, ITarget t, RaycastHit[] hits, int at, int count)
        {
            h.Zone = Of(hits[at].collider, t, hits[at].point);
            float reach = hits[at].distance+t.Radius*2.2f;
            for (int i = at+1; i < count && hits[i].distance < reach && h.Zone != HitZone.Head && h.Zone != HitZone.Weak; i++)
            {
                var z = Named(hits[i].collider);
                if (z == null || Combat.Of(hits[i].collider) != t) continue;
                h.Zone = z.Value;
                h.Part = hits[i].collider;
                if (hits[i].distance > 0) h.Point = hits[i].point;
            }
            if (h.Zone == HitZone.Head || h.Zone == HitZone.Weak) h.Crit = true;
            if (h.Gun == null) return h;
            if (h.Crit && Game.Profile.Has("breaker")) h.Damage *= 1.25f;
            h.Damage *= Gunplay.ZoneFactor(h.Gun, h.Zone, Rules.Now)*Gunplay.Falloff(h.Gun, hits[at].distance);
            return h;
        }

        static HitZone? Named(Collider c)
        {
            if (!c) return null;
            if (c.name.StartsWith("weak")) return HitZone.Weak;
            if (c.name.StartsWith("head")) return HitZone.Head;
            return null;
        }

        public static HitZone Of(Collider c, ITarget t, Vector3 point)
        {
            var named = Named(c);
            if (named != null) return named.Value;
            if (!(t is Foe f) || !f.Humanoid) return HitZone.Body;
            float k = (point.y-f.transform.position.y)/Mathf.Max(.1f, f.Height);
            return k > .86f ? HitZone.Head : k < .42f ? HitZone.Limb : HitZone.Body;
        }
    }
}
