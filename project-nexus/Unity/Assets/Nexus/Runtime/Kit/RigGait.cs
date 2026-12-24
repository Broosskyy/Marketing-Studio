using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Steps in any direction. The clips are cycles of one common phase (0: the right foot lands), mixed by speed and by the direction seen from the hips.
    /// How long a cycle lasts comes from the real speed and the length of the leg (Stride), so the figure takes longer steps and not faster ones.
    /// </summary>
    public sealed partial class Rig
    {
        /// <summary>Way of the steps in the space of the model, metres per second.</summary>
        Vector3 go;
        bool steady, sneak;
        Pace pace = new Pace { Cycle = 1, Duty = .62f, Travel = .8f };
        /// <summary>Current turn of the hips towards the way, and how quickly it changes.</summary>
        float hipTurn, hipTurnV;
        float still;
        /// <summary>Clips and shares that make the current step. The feet read their path from the same mixture.</summary>
        readonly RigClip[] part = new RigClip[8];
        readonly float[] share = new float[8];
        /// <summary>Speed and directions (ahead, back, left, right) the pose shows. They run after the real ones, so the trunk and the arms never change over in one frame. The feet use the real speed.</summary>
        float shows;
        readonly float[] toward = new float[4];
        bool begun;
        int parts;

        /// <summary>True while the legs take steps.</summary>
        public bool Walking => moving;
        /// <summary>Steps per minute at this moment, for tests.</summary>
        public float Cadence => moving ? Stride.StepsPerMinute(pace) : 0;
        public float Phase => phase;

        /// <summary>
        /// Walk, run or sneak. The velocity is in the space of the model, so any direction works without turning the figure.
        /// Steady: the chest keeps facing ahead (aiming, blocking), the hips turn below it and the body moves less up and down.
        /// </summary>
        public void Go(Vector3 v, bool steady = false, bool low = false, float blend = .22f)
        {
            v.y = 0;
            if (!moving || sneak != low) Soften(blend);
            if (!moving) { moving = true; clip = other = null; shows = placed ? Mathf.Min(v.magnitude, 1.2f) : v.magnitude; begun = false; Begin(v); }
            go = v;
            this.steady = steady;
            sneak = low;
            cur = low ? "sneak" : v.z < -.35f*v.magnitude ? "back" : "move";
        }
        RigClip other;
        float otherK;
        /// <summary>Two base clips at once, for poses that depend on a speed: k 0 shows the first, 1 the second. Call it every frame with the new share.</summary>
        public void Between(string a, string b, float k, float blend = .3f)
        {
            RigClip x = Bank.Get(a, Gait.Set), y = Bank.Get(b, Gait.Set);
            if (x == null || y == null) { Play(x != null ? a : b, blend); return; }
            if (moving || clip != x || other != y) Soften(blend);
            moving = false;
            clip = x;
            other = y;
            otherK = k;
            cur = k > .5f ? b : a;
        }
        /// <summary>Straight ahead or straight back.</summary>
        public void Move(float speed, bool backwards = false, float blend = .22f) => Go(new Vector3(0, 0, backwards ? -speed : speed), false, false, blend);

        static readonly string[,] names =
        {
            { "go_walk_f", "go_walk_b", "go_walk_l", "go_walk_r" }, { "go_run_f", "go_run_b", "go_run_l", "go_run_r" },
            { "go_sprint_f", "go_run_b", "go_run_l", "go_run_r" }, { "go_crouch_f", "go_crouch_b", "go_crouch_l", "go_crouch_r" },
        };
        void Part(int gait, int dir, float w)
        {
            if (w < .02f) return;
            // A family may have drawn only some of them: then ahead stands for every direction and walking for every speed.
            var c = Bank.Get(names[gait, dir], Gait.Set) ?? Bank.Get(names[gait, 0], Gait.Set) ?? Bank.Get(names[0, 0], Gait.Set);
            if (c == null) return;
            for (int i = 0; i < parts; i++) if (part[i] == c) { share[i] += w; return; }
            if (parts == part.Length) return;
            part[parts] = c;
            share[parts++] = w;
        }

        void SampleBase(float dt)
        {
            still += dt;
            float want = 0;
            if (moving)
            {
                float angle = Mathf.Atan2(go.x, go.z)*Mathf.Rad2Deg, v = plan.magnitude;
                want = !bent ? 0 : Stride.Hips(angle)*(steady ? 1 : .8f)*Mathf.InverseLerp(.15f, .9f, v);
                Steps(dt, angle, v);
            }
            else if (other != null)
            {
                float sum = 0;
                Bank.Add(clip, still, basePose, ref sum, 1.0001f-otherK);
                Bank.Add(other, still, basePose, ref sum, otherK);
                ClipBank.Norm(basePose, sum);
            }
            else
            {
                float o = time;
                time += dt;
                Fire(clip, o, time);
                if (clip != null && clip.loop && time > clip.Length) time -= clip.Length;
                if (clip != null) Bank.Sample(clip, time, basePose); else basePose.Rest();
            }
            Draw?.Invoke(basePose);
            // The hips follow with limited speed: never a snap when the direction flips.
            // Body and hips together stay below what a person can do, the swing of the clip comes on top.
            float speed = Mathf.Clamp(Mathf.Clamp((want-hipTurn)*9, -420, 420), Mathf.Min(0, -430-spin), Mathf.Max(0, 430-spin));
            hipTurnV = Mathf.MoveTowards(hipTurnV, speed, 5200*dt);
            hipTurn += hipTurnV*dt;
            if (!moving && Mathf.Abs(hipTurn) < .05f) hipTurn = hipTurnV = 0;
        }

        void Steps(float dt, float angle, float v)
        {
            float rel = (angle-hipTurn)*Mathf.Deg2Rad, ahead = Mathf.Cos(rel), side = Mathf.Sin(rel), wf = ahead*ahead, ws = side*side;
            float want = Mathf.Max(v, Stride.Slowest);
            pace = Stride.Of(Gait, want, legs.Length > 0 ? legs[0].Reach*scale : Stride.Leg, Mathf.Abs(side), Mathf.Clamp01(-ahead*1.5f), sneak, onFeet ? grade : 0);
            Short(new Vector3(side, 0, ahead));
            float old = phase;
            phase += dt/pace.Cycle*Hurry();
            if (phase >= 1) phase -= Mathf.Floor(phase);
            wasPhase = old;
            Pairs(dt);

            // Which clips. Speeds count relative to the leg, so a giant walks where a person would have to run.
            parts = 0;
            shows = Kit.Damp(shows, v, v > shows ? 9 : 12, dt);
            float like = shows/Mathf.Sqrt(Mathf.Max(.2f, legs.Length > 0 ? legs[0].Reach*scale/Stride.Leg : 1));
            float all4 = 0, swing = 1;
            for (int i = 0; i < 4; i++)
            {
                float to = i < 2 ? ahead > 0 == (i == 0) ? wf : 0 : side < 0 == (i == 2) ? ws : 0;
                toward[i] = begun ? Kit.Damp(toward[i], to, 15, dt) : to;
                all4 += toward[i];
            }
            begun = true;
            for (int i = 0; i < 4; i++) toward[i] /= Mathf.Max(.001f, all4);
            if (Gait.Float > 0)
            {
                // No legs to put down: the body leans into the way and the cloth of the pose does the rest.
                float fast = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.4f, 4, v)), all = 0;
                Bank.Add(Bank.Get("float_idle"), still, basePose, ref all, 1.0001f-fast);
                Bank.Add(Bank.Get("float_move"), still, basePose, ref all, fast);
                ClipBank.Norm(basePose, all);
                return;
            }
            if (sneak)
            {
                for (int i = 0; i < 4; i++) Part(3, i, toward[i]);
            }
            else
            {
                float walk = Bank.Get("go_walk_f", Gait.Set)?.speed ?? 1.4f, run = Bank.Get("go_run_f", Gait.Set)?.speed ?? 5.2f, sprint = Bank.Get("go_sprint_f", Gait.Set)?.speed ?? 8.6f;
                float k = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(walk*1.25f, 2.75f, like)), top = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(run, sprint, like));
                for (int i = 0; i < 4; i++)
                {
                    Part(0, i, (1-k)*toward[i]);
                    Part(1, i, k*(1-top)*toward[i]);
                    Part(2, i, k*top*toward[i]);
                }
                // Slower or faster than drawn: the same movement, smaller or larger.
                swing = Mathf.Lerp(Mathf.Clamp(.45f+.55f*like/walk, .5f, 1.25f), Mathf.Lerp(.62f, 1, Mathf.InverseLerp(2, run, like)), k);
            }
            float sum = 0;
            for (int i = 0; i < parts; i++) Bank.Add(part[i], phase*part[i].Length, basePose, ref sum, share[i]);
            // Hardly moving: mostly the standing pose.
            float stand = 1-Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.1f, .75f, shows));
            if (stand > .01f || sum <= 0) Bank.Add(Bank.Get(sneak ? "crouch" : Gait.Idle, Gait.Set) ?? Bank.Get("idle"), still, basePose, ref sum, sum <= 0 ? 1 : sum*stand/(1.0001f-stand));
            ClipBank.Norm(basePose, sum);
            Shape(swing*(steady ? .6f : 1));
            if (!onFeet) Beat(old);
        }

        /// <summary>Scales the swing of a cycle around its middle: bounce of the hips, turn of the trunk, arms.</summary>
        void Shape(float swing)
        {
            float bounce = swing*Gait.Bounce, arms = swing*Gait.Arms;
            Vector3 mid = Vector3.zero;
            float sum = 0;
            for (int i = 0; i < parts; i++) { mid += Bank.Mean(part[i]).Root*share[i]; sum += share[i]; }
            if (sum <= 0) return;
            mid /= sum;
            if (Mathf.Abs(bounce-1) > .02f) basePose.Root = mid+(basePose.Root-mid)*bounce;
            basePose.Root.y -= Gait.Sink+(steady && !sneak ? .035f : 0);
            if (Mathf.Abs(arms-1) < .03f && Mathf.Abs(swing-1) < .03f) return;
            int main = 0;
            for (int i = 1; i < parts; i++) if (share[i] > share[main]) main = i;
            var m = Bank.Mean(part[main]).Q;
            var q = basePose.Q;
            void Turn(int b, float k) { if (b >= 0) q[b] = Quaternion.SlerpUnclamped(m[b], q[b], k); }
            Turn(hips, swing);
            Turn(spine, swing);
            Turn(chest, swing);
            Turn(armR, arms);
            Turn(armL, arms);
            Turn(foreR, arms);
            Turn(foreL, arms);
        }

        /// <summary>Step sounds for figures whose feet are not placed (far away).</summary>
        void Beat(float old)
        {
            if (Event == null || legs.Length == 0) return;
            bool wrap = phase < old;
            if (wrap) Event(sneak ? "soft_r" : "step_r");
            if (old < .5f && (phase >= .5f || wrap)) Event(sneak ? "soft_l" : "step_l");
        }
    }
}
