using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Keeps the way between hero and camera free. Three steps: from the body to the point over the shoulder, from there back along the view, and the same for the
    /// place where the view will be a moment later. The last one is what makes the camera glide along a wall instead of jumping in front of it.
    /// </summary>
    public sealed partial class Cam
    {
        const int Walls = L.Solid, Bodies = 1 << L.Foe;
        /// <summary>Radius of the ball that stands for the camera: no smaller than the corners of the near plane.</summary>
        const float Ball = .22f, Slim = .12f;
        /// <summary>Enemies from this radius on are walls for the camera. It looks over smaller ones.</summary>
        const float Bulk = 1.3f;
        static readonly RaycastHit[] hits = new RaycastHit[16];

        Follow boom, yawV, pitchV;
        /// <summary>Share of the shoulder offset in use, 0 behind the head, 1 all of it.</summary>
        Follow hand;
        float oldYaw, oldPitch, tight, sideT, clearT;
        int over = 1;
        bool open;

        /// <summary>Free way of a ball. Own is left out: the vehicle one sits in.</summary>
        static float Way(Vector3 from, Vector3 dir, float most, float ball, int mask, Transform own)
        {
            if (most <= 0) return 0;
            int n = Physics.SphereCastNonAlloc(from, ball, dir, hits, most, mask, QueryTriggerInteraction.Ignore);
            float free = most;
            for (int i = 0; i < n; i++)
            {
                var c = hits[i].collider;
                float d = hits[i].distance;
                if (d >= free) continue;
                if (own && c.transform.IsChildOf(own)) continue;
                if (c.gameObject.layer == L.Foe && !Large(c)) continue;
                // The ball already touches it. A thin ray tells whether it is in the way or only beside it.
                if (d <= 0 && hits[i].point == Vector3.zero)
                {
#if !NEXUS_SIM
                    if (!c.Raycast(new Ray(from, dir), out var r, most+ball)) continue;
                    d = Mathf.Max(0, r.distance-ball);
#endif
                }
                free = Mathf.Min(free, d);
            }
            return free;
        }
        static bool Large(Collider c)
        {
            var f = c.GetComponentInParent<Foe>();
            return !f || f.Radius >= Bulk || f.Height > 3;       // no foe of its own: a part of the giant
        }

        /// <summary>Side the camera stands on, -1 to 1. Changes over by itself while the chosen shoulder is against a wall and the other one is free.</summary>
        float Side(float dt)
        {
            int want = Shoulder < 0 ? -1 : 1;
            if (dt <= 0) { over = want; sideT = 0; return over; }
            bool blocked = over == want && freeSide < .5f && freeOther > .92f, back = over != want && freeOther > .97f;
            sideT = blocked || back ? sideT+dt : 0;
            if (want != lastWant) { over = want; lastWant = want; sideT = 0; }
            else if (blocked && sideT > .3f || back && sideT > .9f) { over = -over; sideT = 0; }
            return over;
        }
        int lastWant = 1;
        /// <summary>Share of the shoulder offset that is free on the side in use and on the other one.</summary>
        float freeSide = 1, freeOther = 1;

        void Boom(Hero h, Vector3 at, float dt)
        {
            Transform own = Vessel();
            var q = Quaternion.Euler(Pitch-kickP, Yaw, 0);
            // From the middle of the body, which is always in free space, to the place looked at.
            Vector3 mid = Ride ? Ride.position+Vector3.up*.6f : h.transform.position+Vector3.up*(h.Low ? .6f : .95f);
            at.y += Over(h, at, q, dt);
            Vector3 anchor = Reach(mid, at, Ball, own);

            // Over the shoulder. The other side is measured too, in case this one is blocked.
            float wide = side.X, sign = wide < 0 ? -1 : 1, off = Mathf.Abs(wide);
            Vector3 arm = q*new Vector3(sign*Mathf.Max(off, .01f), .12f, 0);
            float reach = arm.magnitude, free = Way(anchor, arm/reach, reach, Ball+.02f, Walls, own);
            freeSide = free/reach;
            if (!Ride && dt > 0)
            {
                Vector3 other = q*new Vector3(-sign*Mathf.Max(off, .4f), .12f, 0);
                freeOther = Way(anchor, other.normalized, other.magnitude, Ball+.02f, Walls, own)/other.magnitude;
            }
            float dist = far.X, soon = 1, later = dist;
            if (dt <= 0) hand.Set(freeSide);
            else
            {
                later = Ahead(h, anchor, arm, dist, own, dt, out soon);
                soon = Mathf.Min(soon, freeSide);
                hand.To(soon, soon < hand.X ? .17f : .55f, dt);
                hand.Most(freeSide);
            }
            Vector3 from = anchor+arm*hand.X, back = q*Vector3.back;
            float hard = Way(from, back, dist, Ball, Walls | Bodies, own), goal = Mathf.Min(hard, later);
            goal = Mathf.Min(goal, Behind(from, back, dist, dt));
            hard = Mathf.Min(hard, Dry(from, back, dist));
            if (dt <= 0) boom.Set(hard);
            else if (open && goal >= dist-.001f) boom.Set(dist);     // nothing in the way: the wanted distance has its own soft changes
            else
            {
                // In at once when something comes, out again only after it has been free for a moment. Rows of posts would pump otherwise.
                clearT = goal > boom.X+.05f ? clearT+dt : 0;
                if (goal < boom.X) boom.To(goal, .2f, dt);
                else if (clearT > .12f) boom.To(goal, .75f, dt);
                else boom.V = 0;
            }
            boom.Most(hard);
            boom.X = Mathf.Max(boom.X, Mathf.Min(hard, .3f));
            open = boom.X >= dist-.02f;
            float squeeze = Ride || dist < 2 ? 0 : Mathf.InverseLerp(2, .8f, boom.X);
            tight = dt <= 0 ? squeeze : Kit.Damp(tight, squeeze, 4, dt);
            transform.SetPositionAndRotation(from+back*boom.X, q*Quaternion.Euler(0, 0, Roll));
        }
        static Vector3 Reach(Vector3 from, Vector3 to, float ball, Transform own)
        {
            Vector3 d = to-from;
            float l = d.magnitude;
            return l < .01f ? to : from+d/l*Way(from, d/l, l, ball, Walls, own);
        }

        /// <summary>
        /// Free way of the boom, and free share of the shoulder, where they will be in up to a quarter of a second, if the view goes on turning and the body goes
        /// on moving like now.
        /// </summary>
        float Ahead(Hero h, Vector3 anchor, Vector3 arm, float dist, Transform own, float dt, out float side)
        {
            side = 1;
            yawV.To(Mathf.Clamp(Mathf.DeltaAngle(oldYaw, Yaw)/dt, -420, 420), .14f, dt);
            pitchV.To(Mathf.Clamp((Pitch-oldPitch)/dt, -260, 260), .14f, dt);
            oldYaw = Yaw;
            oldPitch = Pitch;
            Vector3 v = Ride ? Vector3.zero : Vector3.ClampMagnitude(h.Velocity, 24);
            if (Mathf.Abs(yawV.X)+Mathf.Abs(pitchV.X) < 4 && v.sqrMagnitude < 1) return dist;
            float free = dist, reach = arm.magnitude;
            Quaternion back = Quaternion.Inverse(Quaternion.Euler(Pitch, Yaw, 0));
            for (int i = 1; i <= 2; i++)
            {
                float t = i*.13f, keep = i == 1 ? 0 : .15f;     // what is further ahead may still change, it counts a little less
                Quaternion turn = Quaternion.Euler(Mathf.Clamp(Pitch+pitchV.X*t, -86, 86), Yaw+yawV.X*t, 0);
                Vector3 a = Reach(anchor, anchor+v*t, Slim, own), d = turn*(back*arm)/reach;
                float share = Way(a, d, reach, Slim, Walls, own)/reach;
                side = Mathf.Min(side, Mathf.Lerp(share, 1, keep));
                free = Mathf.Min(free, Mathf.Lerp(Way(a+d*reach*share, turn*Vector3.back, dist, Ball, Walls, own), dist, keep));
            }
            return free;
        }
        /// <summary>The vehicle that is being driven. It never is in the way.</summary>
        Transform Vessel()
        {
            if (vesselOf == Ride) return vessel;
            vesselOf = Ride;
            var v = Ride ? Ride.GetComponentInParent<Vehicle>() : null;
            return vessel = v ? v.transform : Ride;
        }
        Transform vessel, vesselOf;
        /// <summary>Above the water the view stays above it too.</summary>
        static float Dry(Vector3 from, Vector3 back, float dist)
        {
            float over = from.y-World.Water-.3f;
            return back.y >= -.01f || over <= 0 ? dist : Mathf.Min(dist, over/-back.y);
        }
        /// <summary>Something large walks up behind the camera: give way before it is there.</summary>
        float Behind(Vector3 from, Vector3 back, float dist, float dt)
        {
            if (large == null && foes == 0) return dist;
            const float Room = 1.6f;
            float way = Way(from, back, dist+Room, .5f, Bodies, null);
            return way >= dist+Room-.01f ? dist : Mathf.Max(.3f, way-Room*.4f);
        }

        /// <summary>A smaller enemy between camera and hero: look over it instead of moving in, otherwise the view pumps in every fight.</summary>
        float Over(Hero h, Vector3 at, Quaternion q, float dt)
        {
            float want = 0;
            if (!Ride && foes > 0 && mode.Base == CameraBase.Foot)
            {
                Vector3 back = q*Vector3.back;
                int n = Physics.SphereCastNonAlloc(at, .3f, back, hits, far.X+.6f, Bodies, QueryTriggerInteraction.Ignore);
                for (int i = 0; i < n; i++)
                {
                    var f = hits[i].collider.GetComponentInParent<Foe>();
                    if (!f || f.Radius >= Bulk || f.Height > 3) continue;
                    // The line from the camera to the chest has to pass above its head.
                    float along = Mathf.Max(.4f, Vector3.Dot(f.transform.position-at, back)), top = f.transform.position.y+f.Height+.15f-(h.transform.position.y+1.2f);
                    want = Mathf.Max(want, Mathf.Clamp(top*far.X/along-(far.X*back.y+.3f), 0, 1.5f));
                }
            }
            lift.To(want, want > lift.X ? .4f : 1.1f, dt);
            if (dt <= 0) lift.Set(want);
            return lift.X;
        }
    }
}
