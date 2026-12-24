using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Measures how a figure moves: how far a foot slides while it touches the ground, how deep it goes in, steps per minute (from the time between landings, not from a count in a window),
    /// how fast joints and the heading turn. Used by the test bot and by the motion lab (Tools/motion).
    /// </summary>
    public sealed class FootMeter
    {
        /// <summary>A sole point closer to the ground than this touches it.</summary>
        readonly float Touch = .012f, Free = .017f, big;
        sealed class Foot { public Vector3 heel, ball, tip, ankle; public bool on; public float since, left = -9; public readonly List<float> lands = new List<float>(); public float ankleLow = 9; }
        readonly Rig rig;
        readonly Func<Vector3, float> level;
        readonly Foot[] feet;
        readonly Quaternion[] was;
        readonly float[] peak;
        float time, slid, held, headWas, bodyWas;
        bool first = true;
        int frames;

        public float Time => time;
        /// <summary>Metres per second a touching foot moves over the ground, on average.</summary>
        public float Slide => held > 0 ? slid/held : 0;
        /// <summary>Longest way a foot slid during one contact, metres.</summary>
        public float Longest { get; private set; }
        public float LongestTime { get; private set; }
        public float UnderTime { get; private set; }
        public string UnderWhat { get; private set; }
        /// <summary>What both legs did in the picture of the fastest joint and in the two before.</summary>
        public string PeakWhat { get; private set; } = "";
        string told, toldBefore;
        /// <summary>Set to collect PeakWhat. It writes text every frame, so only for a second look.</summary>
        public bool Curious;
        /// <summary>Times of all landings, for the log.</summary>
        public string Beats => string.Join(" | ", feet.Select(f => string.Join(" ", f.lands.Select(x => x.ToString("0.00")))));
        /// <summary>Deepest point under the ground and highest point of an ankle, metres.</summary>
        public float Under { get; private set; }
        public float High { get; private set; }
        /// <summary>Lowest sole point while a foot should stand: a positive number means it floats.</summary>
        public float Hover { get; private set; }
        /// <summary>Highest turning speed of the hips and of the chest around the vertical, degrees per second.</summary>
        public float Heading { get; private set; }
        /// <summary>The same for the body as a whole, without what the clip does with the trunk (a punch throws the chest around, that is no turn).</summary>
        public float Body { get; private set; }
        float rootWas;
        /// <summary>Highest turning speed of any joint and its name, without fingers and cloth.</summary>
        public float Peak { get; private set; }
        public string PeakBone { get; private set; } = "";
        public float PeakTime { get; private set; }
        /// <summary>Share of time without a foot on the ground.</summary>
        public float Air => frames > 0 ? (float)air/frames : 0;
        /// <summary>Range of the hips above the ground, metres.</summary>
        public float Bob => hipHigh-hipLow;
        public float HipMean => frames > 0 ? hipSum/frames : 0;
        int air, hoverN;
        float hipHigh = -9, hipLow = 9, hipSum, hoverSum;

        /// <param name="size">How many times larger than a person the body is: a giant may touch the ground a little less exactly.</param>
        public FootMeter(Rig r, Func<Vector3, float> ground, float size = 1)
        {
            big = size;
            Touch *= big;
            Free *= big;
            rig = r;
            level = ground;
            feet = new Foot[r.Legs];
            for (int i = 0; i < feet.Length; i++) feet[i] = new Foot();
            was = new Quaternion[r.T.Length];
            peak = new float[r.T.Length];
        }

        /// <summary>How deep a point is inside the ground: the shortest way out, up or sideways. Upwards alone would call a toe that touches the front of a step by a millimetre thirteen centimetres deep.</summary>
        float Depth(Vector3 p)
        {
            float up = level(p)-p.y;
            if (up <= .005f*big) return Mathf.Max(0, up);
            for (float r = .005f*big; r < up; r += .005f*big)
                for (int i = 0; i < 8; i++)
                    if (level(p+Quaternion.Euler(0, i*45, 0)*Vector3.forward*r) <= p.y+.0005f) return r;
            return up;
        }

        static float Yaw(Quaternion q) { Vector3 f = q*Vector3.forward; return Mathf.Atan2(f.x, f.z)*Mathf.Rad2Deg; }
        public void Sample(float dt)
        {
            time += dt;
            frames++;
            bool any = false;
            for (int i = 0; i < feet.Length; i++)
            {
                var f = feet[i];
                rig.Sole(i, out var heel, out var ball, out var tip);
                float ground = level(ball), h = heel.y-level(heel), b = ball.y-ground, t = tip.y-level(tip), low = Mathf.Min(h, Mathf.Min(b, t));
                bool on = low < (f.on ? Free : Touch);
                any |= on;
                if (low < 0)
                {
                    float deep = Mathf.Max(Depth(heel), Mathf.Max(Depth(ball), Depth(tip)));
                    if (deep > Under) { Under = deep; UnderTime = time; UnderWhat = FormattableString.Invariant($"foot {i} {(Depth(heel) == deep ? "heel" : Depth(ball) == deep ? "ball" : "tip")} {deep*100:0.0} cm at {time:0.00} s, ")+rig.Tell(i); }
                }
                Vector3 ankle = (i == 0 ? rig.FootR : rig.FootL).position;
                High = Mathf.Max(High, ankle.y-ground);
                if (!first && on && f.on)
                {
                    // The point that carries: the lower one of heel and ball.
                    Vector3 d = h < b ? heel-f.heel : ball-f.ball;
                    d.y = 0;
                    slid += d.magnitude;
                    held += dt;
                    f.since += d.magnitude;
                    if (f.since > Longest) { Longest = f.since; LongestTime = time; }
                }
                // A foot that already stood when the measuring began has not landed.
                // Nor has a toe that brushes the ground once more right after it has left it.
                if (!on && f.on) f.left = time;
                if (on && !f.on && !first) { f.since = 0; if (time-f.left > .10f && (f.lands.Count == 0 || time-f.lands[f.lands.Count-1] > .12f)) f.lands.Add(time); }
                if (rig.FeetPlaced && rig.FootDown(i)) { hoverSum += Mathf.Max(0, low); hoverN++; Hover = hoverSum/hoverN; }
                f.on = on;
                f.heel = heel;
                f.ball = ball;
                f.tip = tip;
            }
            if (!any) air++;
            float hip = rig.Hips.position.y-level(rig.Hips.position);
            hipHigh = Mathf.Max(hipHigh, hip);
            hipLow = Mathf.Min(hipLow, hip);
            hipSum += hip;
            float head = Yaw(rig.Chest.rotation), body = Yaw(rig.Hips.rotation);
            if (!first && Mathf.Abs(rig.Hips.up.y) > .6f) Heading = Mathf.Max(Heading, Mathf.Max(Mathf.Abs(Mathf.DeltaAngle(headWas, head)), Mathf.Abs(Mathf.DeltaAngle(bodyWas, body)))/dt);
            float root = rig.transform.eulerAngles.y;
            if (!first) Body = Mathf.Max(Body, Mathf.Abs(Mathf.DeltaAngle(rootWas, root))/dt);
            rootWas = root;
            headWas = head;
            bodyWas = body;
            for (int k = 0; k < was.Length; k++)
            {
                var q = rig.T[k].localRotation;
                string n = rig.Bank.Bones[k];
                if (!first && !n.StartsWith("scarf") && !n.StartsWith("fing") && !n.StartsWith("thumb") && !n.StartsWith("toe"))
                {
                    float v = Quaternion.Angle(q, was[k])/dt;
                    peak[k] = Mathf.Max(peak[k], v);
                    if (v > Peak) { Peak = v; PeakBone = n; PeakTime = time; if (Curious) PeakWhat = $"\n    {toldBefore}\n    {told}\n    {Told()}"; }
                }
                was[k] = q;
            }
            first = false;
            if (Curious) { toldBefore = told; told = Told(); }
        }
        string Told() => string.Join("\n    ", Enumerable.Range(0, feet.Length).Select(i => i+": "+rig.Tell(i)));
        public float PeakOf(string bone) => peak[Mathf.Max(0, rig.Bank.Bone(bone))];

        /// <summary>Steps per minute from the time between the landings of each foot.</summary>
        public float Steps
        {
            get
            {
                float sum = 0;
                int n = 0;
                foreach (var f in feet)
                {
                    if (f.lands.Count < 2) continue;
                    sum += (f.lands[f.lands.Count-1]-f.lands[0])/(f.lands.Count-1);
                    n++;
                }
                return n > 0 ? 120/(sum/n) : 0;
            }
        }
        public int Landings { get { int n = 0; foreach (var f in feet) n += f.lands.Count; return n; } }
    }
}
