using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Keeps the way between hero and camera free, in this order: from the body to the point over the shoulder, from there back along the view, and the same for
    /// the places where the view will be a moment later. Looking ahead is what makes the camera glide along a wall instead of jumping in front of it.
    /// The lens need not stand exactly behind the hero: beside a wall it swings to the free side, and it does the same when something cuts in too quickly.
    /// The direction of the view never changes by that, the hero only stands a little further from the middle of the picture.
    /// </summary>
    public sealed partial class Cam
    {
        const int Walls = L.Solid, Bodies = 1 << L.Foe;
        /// <summary>
        /// Size of the body compared with a person: height of the point looked at over 1.52 m. Every length in this file is one of a person and is multiplied by it,
        /// so a body of half a metre and one of six metres get the same picture. In a vehicle it is 1, there the vehicle gives the distances.
        /// </summary>
        static float unit = 1;
        /// <summary>Radius of the ball that stands for the camera: no smaller than the corners of the near plane, which comes closer for small bodies.</summary>
        static float Ball => .22f*Mathf.Min(1, unit);
        static float Slim => Ball*.55f;
        /// <summary>Enemies from this radius on are walls for the camera of a person. It looks over smaller ones and slides around them.</summary>
        const float Bulk = 1.3f;
        /// <summary>Most degrees the lens may stand beside and above the straight line.</summary>
        const float Aside = 32, Above = 18;
        static readonly RaycastHit[] hits = new RaycastHit[32];

        Follow boom, yawV, pitchV, swing, rise;
        /// <summary>Share of the shoulder offset in use, 0 behind the head, 1 all of it.</summary>
        Follow hand;
        /// <summary>Way the lens has given small enemies.</summary>
        Follow ex, ey, ez;
        float oldYaw, oldPitch, tight, sideT, clearT, pastT, half = 50;
        int over = 1, choice = -1;
        bool open;
        /// <summary>Speed the body wants to have, speed it has, and where it was.</summary>
        Vector3 pace, went, was;

        // ---- how far something is free
        /// <summary>Free way of a ball. Own is left out: the vehicle one sits in.</summary>
        static float Way(Vector3 from, Vector3 dir, float most, float ball, int mask, Transform own)
        {
            if (most <= 0) return 0;
            // A ball that touches something from the start tells nothing about the way ahead. A smaller one does, in the end one as thin as a ray.
            float least = ball*.1f;
            for (float r = ball; r > least; r *= .5f)
                if (Nearest(Physics.SphereCastNonAlloc(from, r, dir, hits, most, mask, QueryTriggerInteraction.Ignore), most, own, false, out float free)) return r < ball ? Fit(from, dir, free, ball, mask, own) : free;
            Nearest(Physics.SphereCastNonAlloc(from, least, dir, hits, most, mask, QueryTriggerInteraction.Ignore), most, own, true, out float thin);
            return Fit(from, dir, Mathf.Max(0, thin-ball*.2f), ball, mask, own);
        }
        /// <summary>
        /// A smaller ball gets to places where the whole one does not fit, and from there the next step would begin inside a wall. So the way ends where the whole
        /// ball has room, if there is such a place just before.
        /// </summary>
        static float Fit(Vector3 from, Vector3 dir, float free, float ball, int mask, Transform own)
        {
            float back = free;
            for (int i = 0; i < 6 && back > 0; i++, back -= ball*.5f)
                if (!Touches(from+dir*back, ball*.9f, mask, own)) return back;
            return free;
        }
        static readonly Collider[] close = new Collider[16];
        static bool Touches(Vector3 p, float ball, int mask, Transform own)
        {
            int n = Physics.OverlapSphereNonAlloc(p, ball, close, mask, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < n; i++)
            {
                var c = close[i];
                if (own && c.transform.IsChildOf(own) || c.gameObject.layer == L.Foe && !Large(c)) continue;
                return true;
            }
            return false;
        }
        static bool Nearest(int n, float most, Transform own, bool last, out float free)
        {
            free = most;
            for (int i = 0; i < n; i++)
            {
                var c = hits[i].collider;
                float d = hits[i].distance;
                if (own && c.transform.IsChildOf(own)) continue;
                if (c.gameObject.layer == L.Foe && !Large(c)) continue;
#if !NEXUS_SIM
                if (d <= 0 && hits[i].point == Vector3.zero)
                {
                    if (last) continue;                         // the middle of the ball is inside, there is no way out to look for
                    return false;
                }
#endif
                if (d >= free) continue;
                free = d;
                struck = c;
            }
            return true;
        }
        static Collider struck;
        /// <summary>
        /// Free way of the boom for a lens that stands so far out now. A post or a trunk between it and the hero is no wall as long as the lens stands beyond it
        /// with room around: coming in front of it would be a jump, and most of the time it leaves the picture again at once. The lens swings aside meanwhile.
        /// </summary>
        float Sight(Vector3 from, Vector3 back, float dist, float stand, Transform own)
        {
            gapFrom = gapTo = 0;
            float way = Way(from, back, dist, Ball, Walls | Bodies, own), room = Mathf.Min(stand, dist), girth = Girth;
            if (way >= dist-.01f*unit) return way;
            Collider first = struck;
            // Something right behind the lens as well: a little nearer will do.
            bool fits = false;
            for (int i = 0; i < 3 && !fits && room > way+.3f*unit; i++)
            {
                fits = !Touches(from+back*room, Ball*.95f, Walls | Bodies, own);
                if (!fits) room -= .25f*unit;
            }
            if (!fits) return way;
            Vector3 lens = from+back*room;
            float rest = Way(lens, -back, room, Ball, Walls | Bodies, own), thick = room-way-rest;
            // A wall without a back is the wall of a house, and the lens would stand inside of the house.
            // A broad one right in front of the body hides it for a long part of a turn, wider than 60 degrees. The lens comes in front of that, and early.
            // Not so with trunks and lamps: they are gone again after a moment, and coming in for them would be a jump of some metres.
            bool post = thick > .05f*unit && thick < 1.5f*girth && (Ride || thick < 1.2f*unit || way > .37f*thick) && Beyond(from, back, room, girth, own) && Beyond(from, back, room, -girth, own);
            struck = first;
            if (!post) return way;
            gapFrom = way;
            gapTo = room-rest;
            return room < dist-.01f*unit ? room+Way(lens, back, dist-room, Ball, Walls | Bodies, own) : dist;
        }
        /// <summary>
        /// A large enemy or a vehicle has come between lens and hero, or the hero has rushed past it. Coming in front of it at once would be a jump of some metres,
        /// so the lens stays where it is while it has room there, and swings aside meanwhile. Half a second at most, the giant longer: it is drawn open between
        /// lens and hero. When the lens itself meets an enemy on that way, it slides around it like around the small ones.
        /// </summary>
        bool Barred(Vector3 from, Vector3 back, float hard, Transform own)
        {
            brush = null;
            if (hard >= boom.X-.3f*unit || !blocker) return false;
            int layer = blocker.gameObject.layer;
            Vector3 lens = from+back*boom.X;
            // Rushing past a pillar or through a gate: gone again after some pictures. Not so when the wall is seen from one side only, then the lens is in a house.
            bool rush = layer != L.Foe && layer != L.Vehicle && went.sqrMagnitude > 400*unit*unit;
            if (rush) return barT < .2f && !Touches(lens, Ball*.95f, Walls | Bodies, own) && Physics.Linecast(lens, from, L.Sight, QueryTriggerInteraction.Ignore) && Physics.Linecast(from, lens, L.Sight, QueryTriggerInteraction.Ignore);
            if (layer != L.Foe && layer != L.Vehicle) return false;
            bool sheer = Mawgrid.Now && blocker.transform.IsChildOf(Mawgrid.Now.transform) || BridgeToll.Now && blocker.transform.IsChildOf(BridgeToll.Now.transform);
            if (!sheer && barT > .5f) return false;
            if (Way(from, back, boom.X, Ball, L.Sight, own) < boom.X-.01f*unit) return false;
            if (!Touches(lens, Ball*.95f, Walls | Bodies, own)) return true;
            brush = Ride ? null : blocker.GetComponentInParent<Foe>();
            return brush && !Touches(lens, Ball*.95f, Walls, own);
        }
        float barT;
        /// <summary>The large enemy the lens is sliding around.</summary>
        Foe brush;
        /// <summary>From where to where the post is in the way, both 0 if there is none.</summary>
        float gapFrom, gapTo;
        /// <summary>How wide something may be that the lens looks past, compared with a person: a large vehicle is seen on both sides of a larger thing.</summary>
        float Girth => Ride ? Mathf.Max(1, RideHeight*.4f) : unit;
        /// <summary>Speed of the lens on its way in, m/s: 24 for a person.</summary>
        float InSpeed => 24*Mathf.Min(1.2f, Girth);
        /// <summary>Is the view free on this side of the straight line?</summary>
        static bool Beyond(Vector3 from, Vector3 back, float room, float girth, Transform own)
        {
            Vector3 side = new Vector3(back.z, 0, -back.x);
            float l = side.magnitude, most = Mathf.Abs(girth), thin = .03f*most;
            if (l < .1f) return false;
            side *= Mathf.Sign(girth)/l;
            for (float w = .7f*most; w < 1.3f*most; w += .5f*most)
            {
                if (Way(from, side, w, thin, Walls | Bodies, own) < w-.01f) return false;
                if (Way(from+side*w, back, room, thin, Walls | Bodies, own) >= room-.01f) return true;
            }
            return false;
        }
        /// <summary>Some walls exist from one side only. Whoever stands behind such a one is not hidden from the hero, but the hero from them: asked the other way round.</summary>
        float Shut(Vector3 from, Vector3 back, float dist, Transform own)
        {
            float room = dist-.3f*unit, far = -1;
            if (room <= 0 || Ride) return dist;      // a large vehicle reaches into awnings and is still seen
            int n = Physics.SphereCastNonAlloc(from+back*dist, .03f*unit, -back, hits, room, Walls, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < n; i++)
            {
                float d = hits[i].distance, x = dist-d;
                // Only a sheet can have one side. Whoever stands inside of a closed body (at the foot of a turning mirror) sees out of it.
                if (!(hits[i].collider is MeshCollider m) || m.convex) continue;
                if (d <= 0 || own && hits[i].collider.transform.IsChildOf(own) || gapTo > 0 && x > gapFrom-.1f*unit && x < gapTo+.1f*unit) continue;     // the post has been judged
                far = Mathf.Max(far, d);
            }
            return far < 0 ? dist : Mathf.Max(.3f*unit, dist-far-Ball);
        }
        static bool Large(Collider c)
        {
            var f = c.GetComponentInParent<Foe>();
            return !f || Wide(f);       // no foe of its own: a part of the giant
        }
        static bool Wide(Foe f) => f.Radius >= Bulk*unit || f.Height > 3*unit;
        static Vector3 Reach(Vector3 from, Vector3 to, float ball, Transform own)
        {
            Vector3 d = to-from;
            float l = d.magnitude;
            return l < .001f ? to : from+d/l*Way(from, d/l, l, ball, Walls, own);
        }
        /// <summary>From the shoulder to the lens: straight back, so many degrees to the left and up.</summary>
        static Vector3 Back(Quaternion q, float left, float up) => q*(Quaternion.Euler(up, left, 0)*Vector3.back);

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

        // ---- one step
        void Boom(Hero h, Vector3 at, float dt)
        {
            // The physics hear of moved bodies only in their own step. In a slow picture a giant would be asked for where it was, and the lens end up inside of it.
            if (large != null) Physics.SyncTransforms();
            Transform own = Vessel(dt);
            Change(ref at, dt);
            var q = Quaternion.Euler(Pitch-kickP+leftPitch.X, Yaw+leftYaw.X, 0);
            // From the middle of the body, which is always in free space, to the place looked at.
            Vector3 mid = Ride ? Ride.position+Vector3.up*Mathf.Max(.6f, RideHeight*.45f) : h.transform.position+Vector3.up*(h.Body.Height*(h.Low ? .34f : .53f));
            at.y += Over(h, at, q, dt);
            Vector3 anchor = Ride ? Above_(mid, at, own, dt) : Reach(mid, at, Ball, own);

            // Over the shoulder. The other side is measured too, in case this one is blocked.
            float wide = side.X, sign = wide < 0 ? -1 : 1, off = Mathf.Abs(wide);
            Vector3 arm = q*new Vector3(sign*Mathf.Max(off, .01f*unit), .12f*unit, 0);
            float reach = arm.magnitude, free = Way(anchor, arm/reach, reach, Ball*1.1f, Walls, own);
            freeSide = free/reach;
            if (!Ride && dt > 0)
            {
                Vector3 other = q*new Vector3(-sign*Mathf.Max(off, .4f*unit), .12f*unit, 0);
                freeOther = Way(anchor, other.normalized, other.magnitude, Ball*1.1f, Walls, own)/other.magnitude;
            }
            float dist = far.X, soon = 1, later = dist, when = .2f;
            Turning(dt);
            if (dt <= 0) hand.Set(freeSide);
            else
            {
                // The free side is chosen for where the view will be in a moment, so the lens is on its way before it gets tight.
                const float T = .13f;
                float x = Mathf.Clamp(Pitch+leftPitch.X+pitchV.X*T, -86, 86);
                Quaternion next = Quaternion.Euler(x, Yaw+leftYaw.X+yawV.X*T, 0);
                Vector3 a = Place(anchor, T, own), d = next*(Quaternion.Inverse(q)*arm)/reach;
                Beside(a+d*Mathf.Min(reach*hand.X, Way(a, d, reach, Ball*1.1f, Walls, own)), next, dist, off, sign, x, Ride ? own : null, dt);   // past the vehicle just left as well
                later = Ahead(anchor, arm, dist, own, out soon, out when);
                soon = Mathf.Min(soon, freeSide);
                hand.To(soon, soon < hand.X ? .17f : .55f, dt);
                hand.Most(freeSide);
            }

            Vector3 from = anchor+arm*hand.X;
            if (dt <= 0) Beside(from, q, dist, off, sign, Pitch, own, 0);
            Vector3 back = Back(q, swing.X, rise.X);
            struck = null;
            float hard = Sight(from, back, dist, dt <= 0 ? dist : boom.X, own), gap0 = gapFrom, gap1 = gapTo;
            blocker = struck;
            // First of all the lens stays, only without room there it steps aside.
            bool barred = dt > 0 && Barred(from, back, hard, own);
            if (!barred && dt > 0 && hard < boom.X-.25f*unit)
            {
                hard = Hold(from, q, hard, own, ref back);
                gap0 = gapFrom;
                gap1 = gapTo;
            }
            barT = barred ? barT+dt : Mathf.Max(0, barT-dt*2);
            if (barred)
            {
                gap0 = hard;
                gap1 = boom.X-Way(from+back*boom.X, -back, boom.X, Ball, Walls | Bodies, own);
                hard = boom.X;
            }
            float shut = Shut(from, back, hard, own), goal = Mathf.Min(Mathf.Min(hard, later), Mathf.Min(shut, Behind(from, back, dist)));
            // Whoever stands still behind a post would stay hidden: then the lens does come in front of it.
            pastT = gap1 > 0 && Mathf.Abs(yawV.X) < 30 && pace.sqrMagnitude < 1 ? pastT+dt : 0;
            if (barred) goal = Mathf.Max(goal, gap1);
            else if (pastT > .5f) goal = Mathf.Min(goal, gap0);
            // A goal inside of the thing the lens looks past is none: it stays beyond it, otherwise it would have to come through to the front.
            else if (goal > gap0 && goal < gap1 && boom.X >= gap1-.02f*unit) goal = gap1;
            aimed = goal;
            hard = Mathf.Min(hard, Dry(from, back, dist));
            if (dt <= 0) boom.Set(Mathf.Min(hard, shut));
            else if (open && goal >= dist-.001f) boom.Set(dist);     // nothing in the way: the wanted distance has its own soft changes
            else
            {
                // In quickly when something comes, out again only after it has been free for a moment. Rows of posts would pump otherwise.
                // Right behind the head nobody wants to stay, from there it goes out at once and faster.
                float easy = Mathf.InverseLerp(.9f, 1.9f, boom.X/unit);
                clearT = goal > boom.X+.05f*unit ? clearT+dt : 0;
                // 24 m/s at most for a person: an alarm that is over in the next picture must not have moved the lens by a metre already.
                float was = boom.X;
                if (goal < boom.X) boom.To(goal, Mathf.Max(goal < later ? .2f : when, (boom.X-goal)*1.44f/InSpeed), dt);
                else if (clearT > .12f*easy || boom.V > .4f*unit) boom.To(goal, Mathf.Max(Mathf.Lerp(.16f, .75f, easy), (goal-boom.X)*.085f/unit), dt);
                else boom.V = 0;
                // The goal changes on the way, and what the lens has gathered for an old one must not make it quicker than that.
                float most = Mathf.Min(28, InSpeed*1.15f);
                if (boom.X < was-most*dt)
                {
                    boom.X = was-most*dt;
                    boom.V = -most;
                }
                // On the way in the lens does not stop inside the thin thing it has been looking past.
                if (boom.X > gap0 && boom.X < gap1)
                {
                    // Only pushed against its back by what speed was left: it stops there.
                    bool behind = goal >= gap1-.001f && was >= gap1-.02f*unit;
                    boom.X = behind ? gap1 : gap0;
                    if (behind) boom.V = 0;
                }
            }
            boom.Most(hard);
            boom.X = Mathf.Max(boom.X, Mathf.Min(hard, .3f*unit));
            open = boom.X >= dist-.02f*unit;
            hull = !Ride && own && Way(from, back, boom.X, Ball, Bodies, null) < boom.X-.01f*unit;
            float squeeze = Ride || dist < 2*unit ? 0 : Mathf.InverseLerp(2, .8f, boom.X/unit);
            tight = dt <= 0 ? squeeze : Kit.Damp(tight, squeeze, 4, dt);
            Vector3 p = Evade(from+back*boom.X, own, dt);
            Trace?.Invoke($"{dt*1000:0.0};{Yaw:0.0};{Pitch:0.0};{mid.x:0.00};{mid.y:0.00};{mid.z:0.00};{p.x:0.00};{p.y:0.00};{p.z:0.00};{pace.x:0.0};{pace.y:0.0};{pace.z:0.0};{dist:0.00};{hand.X:0.00};{freeSide:0.00};{soon:0.00};{boom.X:0.00};{hard:0.00};{later:0.00};{when:0.00};{shut:0.00};{goal:0.00};{choice};{swing.X:0};{rise.X:0};{lift.X:0.00};{(blocker ? blocker.name : "")};{Mode}");
            transform.SetPositionAndRotation(p, q*Quaternion.Euler(0, 0, Roll));
        }

        /// <summary>How fast the view turns, smoothed.</summary>
        void Turning(float dt)
        {
            if (dt > 0)
            {
                yawV.To(Mathf.Clamp(Mathf.DeltaAngle(oldYaw, Yaw)/dt, -420, 420), .11f, dt);
                pitchV.To(Mathf.Clamp((Pitch-oldPitch)/dt, -260, 260), .11f, dt);
            }
            oldYaw = Yaw;
            oldPitch = Pitch;
        }
        /// <summary>
        /// Place looked at after so many seconds. Whoever slides along a wall goes on along it for a moment, and then where they want to go: that way the corner of
        /// the house at the end of the wall does not come as a surprise.
        /// </summary>
        Vector3 Place(Vector3 anchor, float t, Transform own)
        {
            Vector3 v = Vector3.ClampMagnitude(pace, 45), w = Vector3.ClampMagnitude(went, 45);
            if (v.sqrMagnitude < 1 && w.sqrMagnitude < 1) return anchor;
            if ((v-w).sqrMagnitude < 1) return Reach(anchor, anchor+v*t, Ball, own);
            float on = Mathf.Min(t, .1f);
            Vector3 a = Reach(anchor, anchor+w*on, Ball, own);
            return t > on ? Reach(a, a+v*(t-on), Ball, own) : a;
        }
        /// <summary>
        /// Free way of the boom, and free share of the shoulder, where they will be in up to a quarter of a second if the view goes on turning and the body goes on
        /// moving like now, a long boom looks further ahead. Of all these places the one counts for which the boom has to hurry most. What it can follow at an easy
        /// pace needs no start ahead of time: it would only bring the lens closer than necessary.
        /// </summary>
        float Ahead(Vector3 anchor, Vector3 arm, float dist, Transform own, out float side, out float when)
        {
            side = 1;
            when = .2f;
            if (Mathf.Abs(yawV.X)+Mathf.Abs(pitchV.X) < 4 && pace.sqrMagnitude < 1) return dist;
            // A long boom takes longer on its way in, so it has to know earlier. At speed not: half a second later the street is another one.
            float early = Mathf.Lerp(Mathf.Clamp(dist/InSpeed/.155f, 1, 2.4f), 1, Mathf.InverseLerp(8, 16, pace.magnitude));
            float calm = 1.5f*unit, free = dist, haste = calm, urgent = dist, reach = arm.magnitude;
            float y = Yaw+leftYaw.X, x = Pitch+leftPitch.X;
            Quaternion back = Quaternion.Inverse(Quaternion.Euler(x, y, 0));
            for (int i = 1; i <= 4; i++)
            {
                float t = i*.065f*early, keep = Mathf.Max(0, i-2)*.07f;     // what is further ahead may still change, it counts a little less
                Quaternion turn = Quaternion.Euler(Mathf.Clamp(x+pitchV.X*t, -86, 86), y+yawV.X*t, 0);
                Vector3 a = Place(anchor, t, own), d = turn*(back*arm)/reach;
                Follow s = swing, r = rise;                         // the lens goes on swinging as well
                Vector3 straight = Back(turn, s.To(toSide, .25f, t), r.To(toTop, .25f, t));
                float share = Way(a, d, reach, Ball*1.1f, Walls, own)/reach, way = Seen(a+d*reach*share, straight, dist, own);
                if (way < dist*.95f && way < boom.X && share > .05f)
                {
                    // Tight at the shoulder only: behind the head there is a way through, a door for example.
                    float middle = Seen(a, straight, dist, own);
                    if (middle > way+.3f*unit)
                    {
                        way = middle;
                        share = .05f;
                    }
                }
                side = Mathf.Min(side, Mathf.Lerp(share, 1, keep));
                way = Mathf.Lerp(way, dist, keep);
                free = Mathf.Min(free, way);
                float hurry = (boom.X-way)/t;
                if (hurry <= haste) continue;
                haste = hurry;
                urgent = way;
                when = Mathf.Clamp(t*1.1f, .08f, .24f*early);
            }
            return haste > calm ? urgent : Mathf.Max(free, boom.X);
        }
        float Seen(Vector3 from, Vector3 back, float dist, Transform own)
        {
            float way = Sight(from, back, dist, boom.X, own);
            return Mathf.Min(way, Shut(from, back, way, own));
        }

        // ---- standing beside the straight line
        /// <summary>Places tried when it is tight straight behind: degrees towards the shoulder in use (minus: across to the other one), and up.</summary>
        static readonly Vector2[] places = { new Vector2(14, 0), new Vector2(28, 0), new Vector2(0, 15), new Vector2(-24, 0), new Vector2(-34, 0), new Vector2(18, 13), new Vector2(-28, 13) };
        /// <summary>Where the lens swings to, degrees.</summary>
        float toSide, toTop;
        /// <summary>Near a wall the lens swings to where most of the boom is free, and out of the line of small enemies it cannot look over.</summary>
        void Beside(Vector3 from, Quaternion q, float dist, float off, float sign, float pitch, Transform own, float dt)
        {
            float free = Way(from, Back(q, veer, 0), dist, Ball, Walls | Bodies, own), want = dist*.65f, left = veer, up = 0;
            int best = -1;
            if (free < want*.96f && mode != CameraModes.Scope)
            {
                // The hero has to stay in the picture: the narrower the view, the less room there is.
                // Counted for the distance the lens will have there, not for the present one: close behind the head there is no room for any swing.
                float room = half*.72f, a = Mathf.Atan2(off*hand.X, Mathf.Max(boom.X, want*.75f))*Mathf.Rad2Deg, most = Mathf.Min(free, want)+(choice < 0 ? .45f : .2f)*unit;
                for (int i = 0; i < places.Length; i++)
                {
                    float s = Mathf.Clamp(places[i].x, -Mathf.Min(Aside, room+a), Mathf.Clamp(room-a, 0, Aside)), r = pitch > 25 ? 0 : places[i].y;
                    if (Mathf.Abs(s)+r < 6) continue;
                    float way = Way(from, Back(q, -sign*s, r), want, Ball, Walls | Bodies, own), worth = way-(.008f*Mathf.Abs(s)+.012f*r-(i == choice ? .25f : 0))*unit;
                    if (worth <= most) continue;
                    most = worth;
                    best = i;
                    left = -sign*s;
                    up = r;
                }
                if (best < 0 && dt > 0)
                {
                    // Nothing better anywhere: stay, swinging back would lead through what is in the way.
                    left = swing.X;
                    up = rise.X;
                }
            }
            choice = best;
            toSide = left;
            toTop = up;
            if (dt <= 0) { swing.Set(left); rise.Set(up); }
            else
            {
                swing.To(left, .25f, dt);
                rise.To(up, .25f, dt);
            }
        }
        /// <summary>Degrees around the present place that are tried when something cuts in.</summary>
        static readonly Vector2[] around =
        {
            new Vector2(4, 0), new Vector2(-4, 0), new Vector2(8, 0), new Vector2(-8, 0), new Vector2(0, 6), new Vector2(14, 0), new Vector2(-14, 0), new Vector2(0, 13), new Vector2(22, 0), new Vector2(-22, 0), new Vector2(30, 0), new Vector2(-30, 0),
        };
        /// <summary>
        /// Something is in the way at once and the boom cannot come in that quickly. The lens stays beside it or above it for the moment if that is a shorter way
        /// than jumping in front of it, and comes in meanwhile.
        /// </summary>
        float Hold(Vector3 from, Quaternion q, float hard, Transform own, ref Vector3 back)
        {
            if (mode == CameraModes.Scope) return hard;
            // A long boom moves further with every degree: the same steps in metres.
            float fine = Mathf.Clamp(3.7f*Girth/Mathf.Max(.1f, boom.X), .5f, 1);
            float s0 = swing.X, r0 = rise.X, best = boom.X-hard, free = hard, g0 = gapFrom, g1 = gapTo;
            for (int i = 0; i < around.Length; i++)
            {
                float s = Mathf.Clamp(s0+around[i].x*fine, -Aside, Aside), r = Mathf.Clamp(r0+around[i].y*fine, 0, Above), move = boom.X*Mathf.Deg2Rad*Mathf.Sqrt((s-s0)*(s-s0)+(r-r0)*(r-r0));
                if (move < .02f*unit || move > best-.05f*unit) continue;
                Vector3 d = Back(q, s, r);
                float way = Sight(from, d, boom.X, boom.X, own), miss = boom.X-way, cost = Mathf.Sqrt(move*move+miss*miss);
                if (cost > best-.05f*unit) continue;
                best = cost;
                free = way;
                g0 = gapFrom;
                g1 = gapTo;
                back = d;
                swing.X = s;
                rise.X = r;
            }
            if (free > hard) { swing.V = rise.V = 0; Held++; }
            gapFrom = g0;
            gapTo = g1;
            return free;
        }

        // ---- enemies
        /// <summary>Something large walks up behind the camera: give way before it is there.</summary>
        float Behind(Vector3 from, Vector3 back, float dist)
        {
            if (large == null && foes == 0) return dist;
            float room = 1.6f*unit, way = Way(from, back, dist+room, .5f*unit, Bodies, null);
            return way >= dist+room-.01f ? dist : Mathf.Max(.3f*unit, way-room*.4f);
        }
        /// <summary>A smaller enemy between camera and hero: look over it instead of moving in, otherwise the view pumps in every fight.</summary>
        float Over(Hero h, Vector3 at, Quaternion q, float dt)
        {
            float want = 0, turn = 0, near = 99;
            if (!Ride && foes > 0 && mode.Base == CameraBase.Foot && Pitch < 45)
            {
                Vector3 back = q*Vector3.back;
                int n = Physics.SphereCastNonAlloc(at, .3f*unit, back, hits, far.X+.6f*unit, Bodies, QueryTriggerInteraction.Ignore);
                for (int i = 0; i < n; i++)
                {
                    var f = hits[i].collider.GetComponentInParent<Foe>();
                    if (!f || Wide(f)) continue;
                    float along = Vector3.Dot(f.transform.position-at, back);
                    if (along < .9f*unit) continue;                  // right beside the hero there is nothing to look over
                    // The line from the camera to the chest has to pass above its head.
                    float top = f.transform.position.y+f.Height+.15f*unit-(h.transform.position.y+h.Body.Height*.67f);
                    float high = top*far.X/along-(far.X*back.y+.3f*unit);
                    want = Mathf.Max(want, high);
                    // Too tall for that, or the view goes upwards: past it on the shorter side.
                    if (high < 1.2f*unit && Pitch > -8 || along > near || f.Flier) continue;
                    near = along;
                    float beside = Vector3.Dot(f.transform.position-at, q*Vector3.right), gap = f.Radius+.35f*unit-Mathf.Abs(beside);
                    turn = gap <= 0 ? 0 : Mathf.Min(26, Mathf.Atan2(gap, along)*Mathf.Rad2Deg)*(Mathf.Abs(beside) < .1f*unit && veer != 0 ? Mathf.Sign(veer) : beside < 0 ? -1 : 1);
                }
                // No higher than the hero stays in the picture, and not at all in tight places or when looking down anyway.
                want = Mathf.Clamp(want, 0, Mathf.Min(1.2f*unit, boom.X*.32f))*(1-Mathf.InverseLerp(20, 45, Pitch));
            }
            veer = turn;
            lift.To(want, want > lift.X ? .4f : 1.1f, dt);
            if (dt <= 0) lift.Set(want);
            return lift.X;
        }
        /// <summary>Degrees to the left past an enemy in the line of sight.</summary>
        float veer;
        /// <summary>Nobody walks or flies through the lens: it slides around smaller enemies that come too close, upwards rather than sideways.</summary>
        Vector3 Evade(Vector3 p, Transform own, float dt)
        {
            Vector3 want = Vector3.zero;
            float near = 25*unit*unit;
            foreach (var f in Foe.All)
            {
                if (!f || !f.Alive || Wide(f) && f != brush || (f.transform.position-p).sqrMagnitude > near) continue;
                Vector3 d = p-Middle(f, p);
                float l = d.magnitude, keep = f.Radius*.85f+(f.Flier ? 1.1f : .7f)*unit;
                if (l >= keep) continue;
                d = (d+Vector3.up*.3f*unit).normalized;
                want += d*(keep-l);
            }
            if (dt <= 0) { ex.Set(want.x); ey.Set(want.y); ez.Set(want.z); }
            Vector3 push = Vector3.ClampMagnitude(new Vector3(ex.To(want.x, .16f, dt), ey.To(want.y, .16f, dt), ez.To(want.z, .16f, dt)), 2*unit);
            p = Aside_(p, push, own);
            // What is too quick for that must not reach the lens either.
            foreach (var f in Foe.All)
            {
                if (!f || !f.Alive || Wide(f) && f != brush || (f.transform.position-p).sqrMagnitude > near) continue;
                Vector3 m = Middle(f, p), d = p-m;
                float l = d.magnitude, keep = f.Radius*.85f+Ball*.9f;
                if (l < keep) p = Aside_(p, (l > .01f ? d/l : Vector3.up)*(keep-l), own);
            }
            return p;
        }
        static Vector3 Aside_(Vector3 p, Vector3 push, Transform own)
        {
            float l = push.magnitude;
            return l < .005f*unit ? p : p+push/l*Way(p, push/l, l, Slim, Walls, own);
        }
        /// <summary>Point on the axis of its capsule that is nearest to p.</summary>
        static Vector3 Middle(Foe f, Vector3 p)
        {
            float r = f.Radius*.85f, tall = Mathf.Max(0, Mathf.Max(f.Height, r*2)*.5f-r);
            Vector3 c = f.transform.position+Vector3.up*f.Height*.5f;
            c.y += Mathf.Clamp(p.y-c.y, -tall, tall);
            return c;
        }

        // ---- vehicles and water
        /// <summary>
        /// Place over the middle of a vehicle. A tall one walks under awnings and balconies: the place gives way to them softly, because what matters is that the
        /// lens far behind is free. Only close behind the vehicle it has to be exact.
        /// </summary>
        Vector3 Above_(Vector3 mid, Vector3 at, Transform own, float dt)
        {
            Vector3 d = at-mid;
            float l = d.magnitude;
            if (l < .01f) return at;
            // Close behind it has to be exact, so on the way in it goes down early, also for what the vehicle walks under in a moment. At the end it would drop at once.
            bool close = Mathf.Min(boom.X, aimed) < Mathf.Max(2, far.X*.55f);
            float share = close || Touches(at, Ball, Walls, own) ? Way(mid, d/l, l, Ball, Walls, own)/l : 1, soon = share;
            if (close && pace.sqrMagnitude > 1) soon = Mathf.Min(share, Way(Reach(mid, mid+Vector3.ClampMagnitude(pace, 12)*.3f, Ball, own), d/l, l, Ball, Walls, own)/l);
            if (dt <= 0) rope.Set(share);
            else rope.To(soon, soon < rope.X ? .25f : .6f, dt);
            if (boom.X < 2) rope.Most(share);
            return mid+d*rope.X;
        }
        Follow rope;
        /// <summary>Where the boom was going to in the last picture.</summary>
        float aimed;
        /// <summary>
        /// The vehicle that is being driven. It never is in the way. After getting out it is not either until the lens has swung past it, which would be a jump of
        /// some metres otherwise: the lens comes from far behind a hull the hero now stands beside.
        /// </summary>
        Transform Vessel(float dt)
        {
            leaveT -= dt;
            if (vesselOf == Ride) return Ride || leaveT > 0 || hull && leaveT > -1.7f ? vessel : null;
            vesselOf = Ride;
            if (!Ride)
            {
                leaveT = .8f;
                return vessel;
            }
            var v = Ride.GetComponentInParent<Vehicle>();
            return vessel = v ? v.transform : Ride;
        }
        Transform vessel, vesselOf;
        float leaveT;
        /// <summary>The vehicle just left still is between lens and hero.</summary>
        bool hull;
        /// <summary>Getting in and out: place and direction of the view glide over to the new ones.</summary>
        void Change(ref Vector3 at, float dt)
        {
            if (dt <= 0)
            {
                ox.Set(0);
                oy.Set(0);
                oz.Set(0);
                leftYaw.Set(0);
                leftPitch.Set(0);
            }
            else if (rode != Ride)
            {
                Vector3 gap = seen-at;
                if (gap.sqrMagnitude < 200)
                {
                    ox.X += gap.x;
                    oy.X += gap.y;
                    oz.X += gap.z;
                    leftYaw.Set(Mathf.DeltaAngle(Yaw, oldYaw)+leftYaw.X);
                    leftPitch.Set(oldPitch-Pitch+leftPitch.X);
                    oldYaw = Yaw;                               // no turning of the player, nothing to look ahead for
                    oldPitch = Pitch;
                    glideT = .8f;
                }
                rope.Set(1);                                    // what was in the way of the last ride says nothing about this one
            }
            rode = Ride;
            at += new Vector3(ox.To(0, glideT, dt), oy.To(0, glideT, dt), oz.To(0, glideT, dt));
            leftYaw.To(0, .7f, dt);
            leftPitch.To(0, .7f, dt);
            glideT = Mathf.MoveTowards(glideT, .3f, dt*.5f);
            seen = at;
        }
        Follow leftYaw, leftPitch;
        Transform rode;
        Vector3 seen;
        float glideT = .3f;

        /// <summary>Above the water the view stays above it too.</summary>
        static float Dry(Vector3 from, Vector3 back, float dist)
        {
            float over = from.y-World.Water-.3f*unit;
            return back.y >= -.01f || over <= 0 ? dist : Mathf.Min(dist, over/-back.y);
        }

        // ---- for test reports
        /// <summary>One line for every picture, columns as in Traced. Nobody listens outside the tests.</summary>
        public static System.Action<string> Trace;
        public const string Traced = "ms;yaw;pitch;x;y;z;lens x;lens y;lens z;vx;vy;vz;wanted;hand;side free;side soon;boom;free;later;when;one-sided;goal;place;swing;rise;lift;in the way;mode";
        Collider blocker;
        /// <summary>How often the lens stood aside because something cut in.</summary>
        public static int Held;
        public static string Report()
        {
            var c = I;
            return $"boom {c.boom.X:0.00} of {c.far.X:0.00}, hand {c.hand.X:0.00}, swing {c.swing.X:0} {c.rise.X:0}, place {c.choice}, lift {c.lift.X:0.00}, given way {new Vector3(c.ex.X, c.ey.X, c.ez.X).magnitude:0.00}, in the way {(c.blocker ? c.blocker.name : "nothing")}, {Mode}";
        }
    }
}
