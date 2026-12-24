using UnityEngine;

namespace Nexus
{
    /// <summary>What is added to the clips every frame: weight on a spring, lean, aim through the spine, gaze, recoil, cloth.</summary>
    public sealed partial class Rig
    {
        /// <summary>Degrees the figure wants to turn (right is positive): head and chest go ahead, the body follows.</summary>
        public float Look;
        Vector3 sag, sagV, jolt, joltV;
        float leanF, leanS, look;

        /// <summary>The body hits the ground with this speed (metres per second, downwards positive). The knees take it.</summary>
        public void Impact(float speed)
        {
            float v = Mathf.Clamp(speed, 0, 26);
            sagV.y -= Mathf.Min(1.1f+v*.16f, 4.4f)*Gait.Landing*Mathf.InverseLerp(1, 5, v);
            placed = false;
        }
        /// <summary>A blow. Direction in the world, force 0 to 1 (a push that makes a person stagger).</summary>
        public void Jolt(Vector3 dir, float force)
        {
            Vector3 l = Quaternion.Inverse(transform.rotation)*dir.normalized;
            force /= Mathf.Max(.5f, Gait.Lag*.5f+.5f);
            joltV += new Vector3(l.z, 0, -l.x)*(620*force);
            sagV += new Vector3(l.x, -.25f, l.z)*(1.5f*force);
        }

        /// <summary>Turns a heading towards a goal the way this body can: it gets going softly, never faster than its limit, and stops without swinging over.</summary>
        public static float Turn(float from, float to, ref float speed, GaitDef g, float dt, float hurry = 1)
        {
            float d = Mathf.DeltaAngle(from, to), most = Mathf.Min(620, g.Turn*hurry), want = Mathf.Clamp(d*g.Eager*hurry, -most, most);
            speed = Mathf.MoveTowards(speed, want, most*g.Eager*1.6f*hurry*dt);
            if (Mathf.Abs(speed*dt) > Mathf.Abs(d)) { speed = d/Mathf.Max(dt, .001f); return to; }
            return from+speed*dt;
        }

        void Procedural(float dt)
        {
            Vector3 upv = transform.up;
            Weigh(dt);
            Lean_(dt);
            float p = Mathf.Clamp(Aim.y, -70, 70)*AimWeight, y = Mathf.Clamp(Aim.x, -80, 80)*AimWeight;
            if (AimWeight > .01f && bent)
            {
                Vector3 right = transform.right;
                var q = Quaternion.AngleAxis(y*.5f, upv)*Quaternion.AngleAxis(-p*.5f, right);
                T[spine].rotation = q*T[spine].rotation;
                T[chest].rotation = q*T[chest].rotation;
            }
            Gaze(upv, dt);
            Kit.Spring(ref Kick, ref kickV, Vector3.zero, 4.2f, .62f, dt);
            if (Kick.sqrMagnitude > 1e-6f)
            {
                if (chest >= 0) T[chest].rotation = Quaternion.AngleAxis(Kick.z*9, transform.right)*Quaternion.AngleAxis(Kick.x*8, upv)*T[chest].rotation;
                if (handR >= 0) T[handR].position += transform.TransformVector(new Vector3(0, Kick.y*.02f, Kick.z*.03f));
            }
            Feet_(dt);
            if (armR >= 0 && armL >= 0 && HasHands) Hands_(dt);
            if (scarf >= 0) Cloth(dt);
        }

        /// <summary>The hips hang on a spring behind the movement of the body: they stay back at the start, run on when it stops, and sink when it lands.</summary>
        void Weigh(float dt)
        {
            var back = Quaternion.Inverse(transform.rotation);
            Vector3 a = back*accel;
            float w = Gait.Spring*Mathf.PI*2;
            int n = Mathf.Max(1, Mathf.CeilToInt(w*dt/.3f));
            float h = dt/n;
            Vector3 push = Carried ? new Vector3(-a.x, 0, -a.z)*(.42f*Gait.Lag) : Vector3.zero;
            for (int i = 0; i < n; i++)
            {
                sagV += (push-w*w*sag-2*Gait.Damp*w*sagV)*h;
                sag += sagV*h;
            }
            sag = new Vector3(Mathf.Clamp(sag.x, -.14f, .14f), Mathf.Clamp(sag.y, -.46f, .05f), Mathf.Clamp(sag.z, -.16f, .16f));
            // Stairs: the body goes up in steps, the hips in a line.
            step = Mathf.Clamp(step, -.38f*big, .38f*big);
            if (!onFeet) step = Kit.Damp(step, 0, 14, dt);
            float s = step;
            step = Kit.Damp(step, 0, Mathf.Lerp(7, 12, Mathf.InverseLerp(2, 9, plan.magnitude)), dt);
            Vector3 up = sag*build;
            up.y += s/Mathf.Max(.01f, scale);
            if (Gait.Float > 0) up.y += (Gait.Float+.035f*Mathf.Sin(Time.time*1.7f))*build;
            T[hips].localPosition += up;
        }

        /// <summary>The ground bears the body: it stands on feet, floats just above, or lies on it without any legs.</summary>
        bool Carried => onFeet || Gait.Float > 0 || legs.Length == 0 && Feet;

        void Lean_(float dt)
        {
            bool carried = Carried;
            Vector3 a = Quaternion.Inverse(transform.rotation)*accel;
            float speed = Mathf.InverseLerp(.5f, 5, plan.magnitude+moved.magnitude*.5f), calm = steady || AimWeight > .5f ? .55f : 1;
            float f = carried ? Gait.Lean*Tanh(a.z/16)*calm : 0, s = carried ? Gait.Bank*Tanh(a.x/15)*Mathf.Lerp(.5f, 1, speed)*calm : 0;
            if (Gait.Float > 0) f += Mathf.Clamp(go.z*3, -14, 22)*(moving ? 1 : 0);
            // Uphill into the slope, downhill a little back over the heels.
            if (carried && Gait.Float <= 0 && plan.sqrMagnitude > .3f) f += Mathf.Clamp(grade*(grade > 0 ? 24 : 13), -8, 13)*Vector3.Dot(plan.normalized, transform.forward);
            leanF = Kit.Damp(leanF, f, Mathf.Min(16, Gait.Eager), dt);
            leanS = Kit.Damp(leanS, s, Mathf.Min(14, Gait.Eager*.9f), dt);
            float fwd = leanF+LeanForward, roll = leanS+Lean;
            if (Mathf.Abs(fwd) > .05f || Mathf.Abs(roll) > .05f)
            {
                // On the ground the whole figure tips over its feet, in the air around the hips.
                var q = Quaternion.AngleAxis(-roll, transform.forward)*Quaternion.AngleAxis(fwd, transform.right);
                var h = T[hips];
                Vector3 arm = h.position-transform.position;
                if (carried) h.position = transform.position+Vector3.Lerp(arm, Quaternion.AngleAxis(-leanS, transform.forward)*Quaternion.AngleAxis(leanF, transform.right)*arm, .55f);
                h.rotation = q*h.rotation;
                // The eyes stay on the horizon.
                if (neck >= 0) T[neck].rotation = Quaternion.Slerp(Quaternion.identity, Quaternion.Inverse(q), onFeet ? .5f : .2f)*T[neck].rotation;
            }
            Kit.Spring(ref jolt, ref joltV, Vector3.zero, 2.6f, .5f, dt);
            if (jolt.sqrMagnitude < .02f) return;
            Vector3 j = Vector3.ClampMagnitude(jolt, 32);
            var k = Quaternion.AngleAxis(j.x*.4f, transform.right)*Quaternion.AngleAxis(j.z*.4f, transform.forward);
            // Without a trunk that bends the whole body staggers.
            if (!bent) { T[hips].rotation = k*T[hips].rotation; return; }
            T[spine].rotation = k*T[spine].rotation;
            T[chest].rotation = k*T[chest].rotation;
            if (headB >= 0) T[headB].rotation = Quaternion.Inverse(k)*T[headB].rotation;
        }
        static float Tanh(float x) { float e = Mathf.Exp(2*Mathf.Clamp(x, -4, 4)); return (e-1)/(e+1); }

        void Gaze(Vector3 up, float dt)
        {
            float want = act != null && !actUpper ? 0 : Mathf.Clamp(Look, -75, 75);
            look = Kit.Damp(look, want, 9, dt);
            if (Mathf.Abs(look) < .2f) return;
            if (bent) T[chest].rotation = Quaternion.AngleAxis(look*.18f*(1-AimWeight), up)*T[chest].rotation;
            if (neck >= 0) T[neck].rotation = Quaternion.AngleAxis(look*.27f, up)*T[neck].rotation;
            if (headB >= 0) T[headB].rotation = Quaternion.AngleAxis(look*.30f, up)*T[headB].rotation;
        }

        void Cloth(float dt)
        {
            for (int i = 0; i < 3; i++)
            {
                var t = T[scarf+i]; Vector3 flow = Vector3.down*2.4f-LocalWorld()*.35f+new Vector3(Mathf.Sin(Time.time*2.1f+i), 0, Mathf.Cos(Time.time*1.7f+i))*.35f; Vector3 rest = i < 2 ? T[scarf+i+1].localPosition : T[scarf+2].localPosition; if (rest.sqrMagnitude < 1e-6f) continue;
                Vector3 want = Vector3.ClampMagnitude(flow, 6).normalized; Kit.Spring(ref scarfX[i], ref scarfV[i], want, 2.4f-i*.4f, .45f, dt); if (scarfX[i].sqrMagnitude < .01f) continue; Vector3 d = scarfX[i].normalized; float behind = Vector3.Dot(d, transform.forward); if (behind > -.12f) d = (d-transform.forward*(behind+.12f)).normalized;
                Vector3 now = t.parent.rotation*rest; t.rotation = Quaternion.FromToRotation(now, d)*t.parent.rotation;
            }
        }
        Vector3 LocalWorld() => transform.TransformDirection(LocalVelocity);
    }
}
