using System;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Feet. A foot that has landed is held at its place in the world until it leaves the ground, everything else gives way: the heel lifts, the hips sink, the knee bends.
    /// In the air it swings to the spot where the body will need it next. While walking the phase of the cycle decides when a foot lands, a standing figure
    /// takes single steps as soon as a foot is too far from where the pose wants it. So starting, stopping and turning on the spot need no clips of their own.
    /// </summary>
    public sealed partial class Rig
    {
        sealed class Leg
        {
            public int thigh, shin, foot, toe;
            /// <summary>1 right, -1 left. Shift: when it lands, as a share of the cycle.</summary>
            public float side, shift;
            /// <summary>Lengths of the bones and measures of the foot in the space of the model.</summary>
            public float l1, l2, ankle, ball, ballUp, heel;
            public Quaternion upper, lower, foot0 = Quaternion.identity;
            /// <summary>Only for bodies that are no people: number of the pair, how far the leg sits ahead of the middle and beside it, and the side to which its knee is bent at rest (zero: ahead).</summary>
            public int pair;
            public float fore, apart;
            /// <summary>From the hip joint to the foot at rest, flat, and how far from it the foot can stand at that height.</summary>
            public Vector3 stand;
            public float room;
            public Vector3 fold;
            public float Reach => l1+l2;

            // Where it stands or where it goes. "at" is the footprint: the point on the ground below the ankle of a flat foot.
            public bool down = true, armed = true, struck;
            /// <summary>In the air for a single step when the walking began. It ends that step by its own clock, the cycle belongs to the other foot.</summary>
            public bool own;
            public float k, lifted, rate, rest;
            /// <summary>At a sprint the foot leaves the ground with speed, otherwise the body would run away from it.</summary>
            public float push;
            public Vector3 at, from, land, normal = Vector3.up, normalFrom = Vector3.up, target = Vector3.up;
            public Collider under;
            public float yaw, yawFrom, yawLand, pitch, heelUp;
            /// <summary>The goal of the last frame. When it moves, the way already covered is kept as slack that runs out until the foot lands, so a new goal never moves a foot in one frame.</summary>
            public bool fresh, walked;
            public float kWas, yawWas, twist, twistSlack, hump;
            /// <summary>How far the foot is lifted because its sole would be inside of the ground.</summary>
            public float raised;
            public Vector3 landWas, slack;
            /// <summary>How far the footprint was moved to fit on a step of a staircase.</summary>
            public Vector3 fit;
            /// <summary>How far the leg was too short in the last frame. How much the knee trusts the pose of the clip.</summary>
            public float miss, sure = .8f;
            /// <summary>1 while the clip itself moves this foot through the air.</summary>
            public float free;
            public Transform on;
            public Vector3 onAt;
            public float onYaw;
            public bool probed;
            public Vector3 goal;
            public Quaternion turn;
            // What the pose of the clip has.
            public Vector3 fk, want, bow, kneeAt;
            public Quaternion fkTurn;
            public float wantYaw, wantPitch;
        }
        Leg[] legs = new Leg[0];
        /// <summary>World size of the model, and its leg compared to the common skeleton (scales the hip movement of the clips).</summary>
        float scale = 1, size = 1;
        /// <summary>Lengths in this code are those of a person. Build: how many times larger the model is, 1 for people. Big: the same in the world.</summary>
        float build = 1, big = 1;
        /// <summary>How much later each further pair of legs steps: a quarter of the cycle walking, half of it (diagonal legs together) when it is fast.</summary>
        float follow = .25f;
        float wasPhase;
        /// <summary>0 the clip moves the legs, 1 the feet are placed.</summary>
        float planted;
        bool onFeet, placed;
        Vector3 rootWas, plan, moved, accel, planWas;
        /// <summary>Climb of the way: metres up per metre ahead.</summary>
        float grade;
        /// <summary>On a slope a step has its middle where the leg is shortest: uphill in front of the hips, downhill below and behind them. Metres along the way.</summary>
        float ShiftBySlope => legs.Length == 0 ? 0 : .5f*grade/(1+grade*grade)*legs[0].Reach*scale;
        float yawWas, spin, drop, step, stepV;

        /// <summary>How much work a figure is worth: 2 nearby or the hero (looks at the ground under every step), 1 middle (feet are held, one look per step), 0 far (clips only).</summary>
        public int Detail { get; private set; } = 2;
        /// <summary>Always full detail: the hero, a boss, an exhibit.</summary>
        public bool Close;

        /// <summary>For tests and sounds: the sole point under the ankle, whether the foot stands, and how hard it was put down (0 to 1).</summary>
        public Vector3 Footprint(int i) => legs[i].at;
        public bool FootDown(int i) => legs[i].down;
        public bool FeetPlaced => onFeet && planted > .99f;
        public float StepForce { get; private set; }
        public int Legs => legs.Length;
        /// <summary>State of a leg in words, for the log of a test that found something odd.</summary>
        public string Tell(int i)
        {
            var l = legs[i];
            Vector3 o = transform.position, f = T[l.foot].position-o, g = l.goal-T[l.thigh].position;
            return FormattableString.Invariant($"{(l.down ? "stands" : "swings")} k {l.k:0.00} phase {phase:0.00} duty {pace.Duty:0.00} foot {f.x:0.00} {f.y:0.00} {f.z:0.00} yaw {Mathf.DeltaAngle(transform.eulerAngles.y, l.yaw):0} pitch {l.pitch:0} heel up {l.heelUp:0} leg {g.magnitude/(l.Reach*scale):0.00} from hip {g.x:0.00} {g.y:0.00} {g.z:0.00} knee {l.kneeAt.x:0.00} {l.kneeAt.y:0.00} {l.kneeAt.z:0.00} trust {l.sure:0.00} free {l.free:0.00} placed {planted:0.00} drop {drop:0.00} hump {l.hump:0.00} rise {l.land.y-l.from.y:0.00} hips turned {hipTurn:0} {(moving ? cur : "stands: "+cur)}");
        }
        /// <summary>Three points under the shown foot: heel, ball, tip of the toes.</summary>
        public void Sole(int i, out Vector3 heel, out Vector3 ball, out Vector3 tip)
        {
            var l = legs[i];
            var f = T[l.foot];
            var q = person ? f.rotation : f.rotation*Quaternion.Inverse(l.foot0);
            heel = f.position+q*new Vector3(0, -l.ankle, l.heel)*scale;
            ball = f.position+q*new Vector3(0, -l.ankle, l.ball)*scale;
            if (l.toe < 0) { tip = ball; return; }
            var t = T[l.toe];
            if (!person) { tip = f.position+f.rotation*Quaternion.Inverse(l.foot0)*new Vector3(0, -l.ankle, l.ball+.06f*build)*scale; return; }
            tip = t.position+t.rotation*new Vector3(0, -l.ballUp, .062f*build)*scale;
            ball = t.position+t.rotation*new Vector3(0, -l.ballUp, 0)*scale;
        }

        void BindLegs()
        {
            var found = new System.Collections.Generic.List<Leg>();
            // Human families have one pair. Other skeletons name further pairs thigh2_r, thigh2_l and so on and step half a cycle later.
            for (int pair = 1; pair < 5; pair++)
                foreach (int s in new[] { 1, -1 })
                {
                    string e = (pair > 1 ? pair.ToString() : "")+(s > 0 ? "_r" : "_l");
                    int J(string s) { int i = Bank.Bone(s+e); return i >= 0 && T[i] ? i : -1; }
                    int a = J("thigh"), b = J("shin"), c = J("foot"), d = J("toe");
                    if (a < 0 || b < 0 || c < 0) continue;
                    Vector3 P(int i) => transform.InverseTransformPoint(T[i].position);
                    Vector3 pa = P(a), pb = P(b), pc = P(c), pd = d >= 0 ? P(d) : pc+new Vector3(0, -pc.y*.7f, person ? .127f : ((pb-pa).magnitude+(pc-pb).magnitude)*.147f);
                    var l = new Leg { thigh = a, shin = b, foot = c, toe = d, side = s, pair = pair-1, shift = (s > 0 ? 0 : .5f)+(pair-1)*follow, fore = pa.z, apart = Mathf.Abs(pc.x), l1 = (pb-pa).magnitude, l2 = (pc-pb).magnitude, ankle = pc.y, ball = pd.z-pc.z, ballUp = pd.y, heel = -.05f, stand = Kit.Flat(pc-pa) };
                    // A foot without a toe joint is stiff and rolls over the edge of its sole. Rolled over the height where people have the joint, the sole slid: a giant lost ten percent of his way.
                    if (!person || d < 0) l.ballUp = 0;
                    // Whoever stands with straight legs goes down a little to walk, as people do.
                    float tall = Mathf.Min(pa.y-pc.y, l.Reach*.85f);
                    l.room = Mathf.Sqrt(Mathf.Max(0, l.Reach*l.Reach*.94f-tall*tall));
                    if (l.l1 < .01f || l.l2 < .01f) continue;
                    if (!person)
                    {
                        // Other bodies are bent the way they were built, a spider upwards, a hind leg backwards.
                        l.heel = -l.Reach*.058f;
                        Vector3 bow = Vector3.ProjectOnPlane(pb-pa, (pc-pa).normalized);
                        if (bow.magnitude > .03f*l.Reach) l.fold = bow.normalized;
                    }
                    Vector3 back = l.fold == Vector3.zero ? Vector3.back : -l.fold;
                    l.upper = Quaternion.Inverse(Quaternion.LookRotation(pb-pa, Vector3.Cross(pb-pa, back)));
                    l.lower = Quaternion.Inverse(Quaternion.LookRotation(pc-pb, Vector3.Cross(pc-pb, back)));
                    if (!person)
                    {
                        Quaternion Q(int i) => Quaternion.Inverse(transform.rotation)*T[i].rotation;
                        l.upper *= Q(a);
                        l.lower *= Q(b);
                        l.foot0 = Q(c);
                    }
                    found.Add(l);
                }
            legs = found.ToArray();
            size = legs.Length == 0 ? 1 : person ? legs[0].Reach/Stride.Leg : Bank.Leg > 0 ? legs[0].Reach/Bank.Leg : 1;
            if (person)
            {
                // The measures below were found on people of 1.5 to 2.2 metres. A giant or a gnome with the same skeleton has its own.
                build = size > .75f && size < 1.35f ? 1 : size;
                foreach (var l in legs) l.heel = -.05f*build;
                big = build*transform.lossyScale.y;
                return;
            }
            // Without legs the height of what is seen says how large the body is.
            var seen = GetComponent<NxModel>();
            build = Mathf.Max(.02f, legs.Length > 0 ? legs[0].Reach/Stride.Leg : seen && seen.parts.Length > 0 ? seen.Bounds.size.y/1.8f/Mathf.Max(.001f, transform.lossyScale.y) : 1);
            big = build*transform.lossyScale.y;
        }
        /// <summary>More than one pair of legs: which leg follows which depends on the pace. Six legs at full speed stand on three at a time.</summary>
        void Pairs(float dt)
        {
            if (legs.Length < 3) return;
            follow = Kit.Damp(follow, Mathf.Lerp(.5f, .25f, Mathf.InverseLerp(.46f, .58f, pace.Duty)), 3, dt);
            foreach (var l in legs) l.shift = (l.side > 0 ? 0 : .5f)+l.pair*follow;
        }
        /// <summary>Legs that stand far out cannot step far to the side: then the steps become shorter and more. In the direction of the steps, seen from the hips.</summary>
        void Short(Vector3 d)
        {
            if (person || legs.Length == 0) return;
            float most = pace.Travel;
            foreach (var l in legs)
            {
                float b = Mathf.Abs(Vector3.Dot(l.stand, d)), q = l.room*l.room-l.stand.sqrMagnitude+b*b;
                most = Mathf.Min(most, 2*scale*(Mathf.Sqrt(Mathf.Max(0, q))-b));
            }
            if (most >= pace.Travel) return;
            // Shorter steps, but no foot swings faster than a leg of this size can. What is still too far is covered in the air.
            float v = pace.Travel/Mathf.Max(.001f, pace.Cycle*pace.Duty), quick = Mathf.Min(pace.Cycle, .18f*Mathf.Sqrt(Mathf.Max(.05f, big))/(1-pace.Duty));
            pace.Cycle = Mathf.Max(quick, pace.Cycle*most/pace.Travel);
            pace.Duty = Mathf.Clamp(most/Mathf.Max(.001f, v*pace.Cycle), .14f, pace.Duty);
            pace.Travel = v*pace.Cycle*pace.Duty;
        }
        /// <summary>How many times larger than a person this body is built, measured by its legs, without legs by its height.</summary>
        public float Build => big;
        /// <summary>From the middle of the body to the place under the hip joint of a leg, before it is turned.</summary>
        Vector3 Beside(Leg l, float wide) => new Vector3(l.side*wide, 0, legs.Length > 2 ? l.fore*scale : 0);

        // ---------------------------------------------------------------- what the body really does
        /// <summary>Reads how the model has moved since the last frame, before anything is posed.</summary>
        void Watch(float dt)
        {
            Vector3 p = transform.position;
            float yaw = transform.eulerAngles.y;
            scale = transform.lossyScale.y;
            big = scale*build;
            float far = Close || !Cam.View ? 0 : (Cam.Position-p).sqrMagnitude;
            // A giant is near for longer.
            far /= Mathf.Max(1, big*big);
            Detail = far < 18*18 ? 2 : far < 42*42 ? 1 : 0;
            Vector3 d = p-rootWas;
            bool jump = !shown || d.sqrMagnitude > 4*Mathf.Max(1, big*big);
            if (jump) { placed = false; d = Vector3.zero; yawWas = yaw; moved = plan = planWas = moving ? transform.rotation*go : Vector3.zero; accel = Vector3.zero; step = stepV = 0; }
            rootWas = p;
            float turn = Mathf.DeltaAngle(yawWas, yaw);
            yawWas = yaw;
            // What the ground does (a lift, a tram) is not a step.
            foreach (var l in legs)
                if (placed && l.down && l.on)
                {
                    Vector3 now = l.on.TransformPoint(l.onAt);
                    float by = Mathf.DeltaAngle(l.onYaw, l.on.eulerAngles.y);
                    d -= now-l.at;
                    turn -= by;
                    l.at = now;
                    l.yaw += by;
                    l.onYaw += by;
                    break;
                }
            foreach (var l in legs) if (placed && l.on && l.down) { l.at = l.on.TransformPoint(l.onAt); l.onYaw = l.on.eulerAngles.y; }
            step += -d.y;
            Vector3 level = new Vector3(d.x, 0, d.z);
            grade = Kit.Damp(grade, plan.sqrMagnitude > .3f ? Mathf.Clamp(d.y/dt/Mathf.Max(1, plan.magnitude), -.7f, .7f) : 0, 5, dt);
            d = level;
            spin = Kit.Damp(spin, turn/dt, 20, dt);
            moved = Kit.Damp(moved, d/dt, 30, dt);
            // Steps follow the wanted speed, unless a wall keeps the body from going there.
            Vector3 want = moving ? transform.rotation*go : Vector3.zero;
            float w = want.sqrMagnitude, blocked = w > .05f ? Mathf.Clamp01(Vector3.Dot(moved, want)/w*1.4f+.15f) : 1;
            plan = Kit.Damp(plan, want*blocked, 28, dt);
            if (moving && want.magnitude > plan.magnitude) plan = Vector3.MoveTowards(plan, want*blocked, 60*dt);
            accel = Kit.Damp(accel, Vector3.ClampMagnitude((plan-planWas)/dt, 45), 14, dt);
            planWas = plan;
        }

        // ---------------------------------------------------------------- choosing steps
        /// <summary>First step of a walk: the foot that is further behind goes first.</summary>
        void Begin(Vector3 v)
        {
            if (legs.Length < 2) return;
            Vector3 d = transform.rotation*v.normalized;
            int first = 0;
            if (placed)
            {
                float a = Vector3.Dot(legs[0].at, d), b = Vector3.Dot(legs[1].at, d);
                // A foot in the air goes on with its step. Of two the one that lands first: the cycle can only be matched to one of them.
                first = legs[0].down && legs[1].down ? a <= b ? 0 : 1 : legs[0].down ? 1 : legs[1].down || legs[0].k >= legs[1].k ? 0 : 1;
            }
            pace = Stride.Of(Gait, Mathf.Max(1.2f, v.magnitude), legs[0].Reach*scale);
            float at = legs[first].down ? pace.Duty : Mathf.Lerp(pace.Duty, 1, legs[first].k);
            phase = Mathf.Repeat(at-legs[first].shift, 1);
            wasPhase = phase;
            for (int i = 0; i < legs.Length; i++)
            {
                var l = legs[i];
                l.armed = i == first;
                l.own = false;
                if (l.down) continue;
                l.lifted = pace.Duty;
                if (i == first) continue;
                // Either it reaches the ground when the cycle wants it, from where it is now, or it has nothing to do with the cycle yet.
                float ph = Mathf.Repeat(phase+l.shift, 1);
                if (ph > pace.Duty && l.k < .95f) l.lifted = (ph-l.k)/(1-l.k); else l.own = true;
            }
        }

        float Read(int at, int n, float k)
        {
            // Mixture of the foot paths of the clips that make the current step.
            float f = Mathf.Clamp01(k)*(n-1), r = 0, sum = 0;
            int i = Mathf.Min((int)f, n-2);
            f -= i;
            for (int p = 0; p < parts; p++)
            {
                var c = part[p];
                if (c.foot == null || c.foot.Length < at+n) continue;
                r += (c.foot[at+i]+(c.foot[at+i+1]-c.foot[at+i])*f)*share[p];
                sum += share[p];
            }
            return sum > 0 ? r/sum : 0;
        }
        const int OnGround = 17, InAir = 25;
        float PitchDown(float k) => Read(0, OnGround, k);
        float PitchAir(float k) => Read(OnGround, InAir, k);
        float Lift(float k) => (parts > 0 ? Read(OnGround+InAir, InAir, k) : Mathf.Sin(Mathf.PI*k)*.11f*build)*Gait.Lift;
        float Bow(float k) => Read(OnGround+InAir*2, InAir, k);

        /// <summary>From the footprint to the ankle, along and up: the foot rolls over the heel (toes up) or over the ball (heel up).</summary>
        static void Roll(Leg l, float pitch, out float along, out float up)
        {
            float a = Mathf.Abs(pitch)*Mathf.Deg2Rad, c = Mathf.Cos(a), s = Mathf.Sin(a);
            if (pitch < 0) { float h = l.ankle-l.ballUp; along = l.ball-l.ball*c+h*s; up = l.ballUp+l.ball*s+h*c; }
            else { along = l.heel-l.heel*c-l.ankle*s; up = l.ankle*c-l.heel*s; }
        }

        /// <summary>The ground near a point. Without a look at the world it is the level of the figure.</summary>
        void Probe(Leg l, ref Vector3 p, bool look)
        {
            float y = transform.position.y;
            if (!look) { p.y = l.probed ? l.land.y : y; return; }
            float far = Mathf.Min(1.2f*big, new Vector2(p.x-transform.position.x, p.z-transform.position.z).magnitude*.8f), high = .55f*big+far*.5f;
            l.probed = true;
            if (Physics.Raycast(new Vector3(p.x, y+high, p.z), Vector3.down, out var h, high*2+.35f*big, L.Solid, QueryTriggerInteraction.Ignore) && h.normal.y > .5f)
            {
                p.y = h.point.y;
                l.normalFrom = l.k <= 0 ? l.normal : l.normalFrom;
                l.target = h.normal;
                l.under = h.collider;
                if (Kit.Flat(p-l.land).sqrMagnitude > 1e-6f) l.fit = Vector3.zero;
                if (Detail == 2) Fit(l, ref p);
            }
            else { p.y = y; l.target = Vector3.up; l.under = null; }
        }
        /// <summary>What a foot stands on, if that can move away: a lift, a tram, a loose crate.</summary>
        static Transform Carrier(Leg l) => l.under && (l.under.attachedRigidbody || l.under.GetComponentInParent<Mover>()) ? l.under.transform : null;

        void Strike(Leg l)
        {
            l.down = true;
            l.armed = true;
            l.k = 0;
            l.rest = 0;
            l.on = Carrier(l);
            if (l.on) { l.onAt = l.on.InverseTransformPoint(l.at); l.onYaw = l.on.eulerAngles.y; }
            StepForce = Mathf.Clamp01(.25f+plan.magnitude*.08f)*Mathf.Lerp(.7f, 1.3f, Mathf.InverseLerp(.8f, 1.6f, Gait.Landing));
            if (moving) Event?.Invoke((sneak ? "soft_" : "step_")+(l.side > 0 ? "r" : "l"));
            else if (l.struck) Event?.Invoke(l.side > 0 ? "soft_r" : "soft_l");
        }
        void Raise(Leg l, float at)
        {
            l.down = false;
            l.from = l.at;
            l.yawFrom = l.yaw;
            l.normalFrom = l.normal;
            l.lifted = at;
            l.own = false;
            l.push = moving ? .28f*Mathf.InverseLerp(6, 11, plan.magnitude/Mathf.Sqrt(Mathf.Max(.05f, big))) : 0;
            l.k = 0;
            l.on = null;
            l.struck = true;
            l.probed = false;
            l.fresh = true;
            l.fit = Vector3.zero;
        }

        /// <summary>Walking: the phase decides.</summary>
        void Walk(Leg l, Vector3 root, float yaw, float dt)
        {
            float ph = Mathf.Repeat(phase+l.shift, 1), was = Mathf.Repeat(wasPhase+l.shift, 1), duty = pace.Duty;
            float v = plan.magnitude;
            Vector3 way = v > .01f ? plan/v : transform.forward;
            float wide = 0, lead = 0, sum = 0;
            for (int i = 0; i < parts; i++) { wide += part[i].wide*share[i]; lead += part[i].lead*share[i]; sum += share[i]; }
            lead = sum > 0 ? lead/sum : .5f;
            // A family that has drawn no steps walks as wide as it was built.
            wide = (sum > 0 && legs.Length < 3 ? wide/sum*Gait.Width/Family*(person ? size : 1) : l.apart*(person ? 1 : Gait.Width))*scale;
            // Sideways the feet stay further apart, so that they do not run into each other.
            float across = Mathf.Abs(Mathf.Sin((Mathf.Atan2(go.x, go.z)*Mathf.Rad2Deg-hipTurn)*Mathf.Deg2Rad));
            wide += across*.03f*big;
            if (l.down)
            {
                if (ph < duty) l.armed = true;
                l.k = l.armed && ph < duty ? ph/duty : l.armed ? 1 : l.k;
                Vector3 hip = root+Quaternion.Euler(0, yaw+hipTurn, 0)*Beside(l, wide), d = Kit.Flat(l.at-hip);
                float behind = -Vector3.Dot(d, way), left = (1-ph)*pace.Cycle, most = Mathf.Max(pace.Travel*(1-lead)+.06f*big, .42f*big)+Mathf.Max(0, -ShiftBySlope), gone = d.magnitude;
                // Left behind by a turn or a brake: it lets go early instead of pulling the body into a split.
                bool over = left > .05f && ((gone > most && behind > 0 || l.miss > .026f*big) && (pace.Duty < .5f || OthersDown(l)) || gone > most+.18f*big);
                if (l.armed && ph >= duty && left > .06f || over) { Raise(l, Mathf.Min(ph, .93f)); }
                if (l.down) return;
            }
            else if (l.own)
            {
                float rate = Mathf.Max(l.rate, 4/Mathf.Sqrt(Mathf.Max(.05f, big)));
                l.k += rate*dt;
                if (l.k >= 1 && Kit.Flat(l.slack).sqrMagnitude > .0009f*big*big) l.k = .995f;
                if (l.k >= 1) { l.at = l.land; l.yaw = l.yawLand; l.normal = l.target; l.own = false; Strike(l); l.armed = ph < duty; l.k = l.armed ? ph/duty : 0; return; }
            }
            else if (ph < was && was > l.lifted-.001f && Kit.Flat(l.at-l.land).magnitude > .10f*big+Fast*dt) { l.own = true; l.k = .995f; }   // The goal moved at the last moment: it lands as soon as it is there.
            else if (ph < was && was > l.lifted-.001f) { l.at = l.land; l.yaw = l.yawLand; l.normal = l.target; Strike(l); l.k = ph/duty; return; }
            if (!l.own) l.k = Mathf.Max(l.k, Mathf.Clamp01((ph-l.lifted)/Mathf.Max(.02f, 1-l.lifted)));
            float rem = l.own ? (1-l.k)/Mathf.Max(l.rate, 4/Mathf.Sqrt(Mathf.Max(.05f, big))) : Mathf.Max(0, 1-ph)*pace.Cycle, ahead = yaw+Mathf.Clamp(spin*rem*.5f, -40, 40);
            // Where the body will be when this foot lands, and the footprint it needs there. Gaining speed the foot lands further back, braking further ahead.
            Vector3 land = root+plan*rem+Quaternion.Euler(0, ahead+hipTurn, 0)*Beside(l, wide)+way*(pace.Travel*lead+ShiftBySlope)-Vector3.ClampMagnitude(Kit.Flat(accel)*.010f, .24f)*big;
            bool look = Detail == 2 || Detail == 1 && (!l.probed || l.k > .6f && l.rest < .5f);
            if (look && l.k > .6f) l.rest = 1;
            Commit(l, ref land);
            Probe(l, ref land, look);
            l.land = land;
            if (!l.own) l.rate = 1/Mathf.Max(.05f, (1-duty)*pace.Cycle);
            float toe = 0;
            for (int i = 0; i < parts; i++) toe += part[i].toe*share[i];
            l.yawLand = ahead+hipTurn*.9f+(sum > 0 ? l.side*toe/sum : 0);
            Fly(l, Lift(l.k)*scale, Quaternion.Euler(0, ahead+hipTurn, 0)*new Vector3(l.side*Bow(l.k)*4*l.k*(1-l.k), 0, 0));
        }
        /// <summary>Shortly before it lands a foot keeps its goal, otherwise it would be dragged along the ground when the body brakes or turns. Only a big mistake is still put right.</summary>
        void Commit(Leg l, ref Vector3 land)
        {
            if (l.k > .7f && Kit.Flat(land-l.land).sqrMagnitude < .16f*big*big) land = l.land;
        }
        /// <summary>A foot that let go late, after a turn or a brake, still gets the time of a quick step. Until it has landed the whole cycle waits for it.</summary>
        float Hurry()
        {
            float most = 1, least = .16f*Mathf.Sqrt(Mathf.Max(.05f, big)), fast = Fast;
            if (placed && onFeet) foreach (var l in legs)
                if (!l.down && !l.own)
                {
                    // Also when the way turns while the foot is nearly down: it cannot be faster than a leg.
                    float left = (1-Mathf.Repeat(phase+l.shift, 1))*pace.Cycle, way = Kit.Flat(l.land-l.at).magnitude;
                    most = Mathf.Min(most, Mathf.Min((1-l.lifted)*pace.Cycle/least, left*fast/Mathf.Max(.01f, way)));
                }
            return Mathf.Max(.04f, most);
        }
        /// <summary>Fastest way of a foot through the air, metres per second.</summary>
        float Fast => 6*Mathf.Sqrt(Mathf.Max(.05f, big))+plan.magnitude*2.5f;
        float tick;
        bool OthersDown(Leg l) { foreach (var o in legs) if (o != l && !o.down) return false; return true; }
        /// <summary>The clips of a family already carry its width. This is the family's own factor, so that a personal variation counts on top.</summary>
        float Family => Gaits.Get(Gait.Id).Width;

        /// <summary>Share of the heel lift that the toes take back: all of it when the foot leaves and when it arrives, none in between.</summary>
        static float Toes(float k) => Mathf.Clamp01(Mathf.Max(1-k*4, k*4-3));
        /// <summary>Height a swinging foot needs so that the tip of the toes does not touch the ground.</summary>
        float Clear(Leg l)
        {
            float a = Mathf.Max(0, -l.pitch)*(1-Toes(l.k))*Mathf.Deg2Rad;
            return (.066f*build*Mathf.Sin(a)-l.ballUp*(1-Mathf.Cos(a))+.022f*build*Mathf.Clamp01(Mathf.Min(l.k*14, (1-l.k)*7)))*scale;
        }

        /// <summary>Place between two footprints, without the lift of the step.</summary>
        Vector3 Way(Leg l, Vector3 land, float k)
        {
            // Along a slope the foot follows the ground. Upstairs it goes up first and then ahead, downstairs ahead first and then down, so it clears the edges.
            float rise = land.y-l.from.y, steep = Mathf.InverseLerp(.04f*big, .12f*big, Mathf.Abs(rise)), f = Mathf.Clamp01(rise > 0 ? (k-.11f*steep)/(1-.11f*steep) : k/(1-.11f*steep));
            Vector3 p = Vector3.Lerp(l.from, land, f*f*(3-2*f)+l.push*f*(1-f)*(1-f));
            float h = Mathf.Clamp01(rise > 0 ? k*(1.22f+.13f*steep) : (k-.18f-.08f*steep)*(1.22f+.13f*steep));
            p.y = Mathf.Lerp(l.from.y, land.y, h*h*(3-2*h));
            return p;
        }

        /// <summary>A swinging foot: its way, the lift of the clip and what the edges in between need.</summary>
        void Fly(Leg l, float up, Vector3 aside)
        {
            float k = l.k, s = k*k*(3-2*k), rise = Mathf.Abs(l.land.y-l.from.y);
            if (l.fresh) { l.landWas = l.land; l.yawWas = l.yawLand; l.kWas = k; l.slack = Vector3.zero; l.twist = Mathf.DeltaAngle(l.yawFrom, l.yawLand); l.twistSlack = 0; l.hump = -1; l.walked = moving; }
            if (l.hump < 0 && k > .06f) Hump(l, rise);
            up = Mathf.Max(up, Clear(l))+Mathf.Max(Mathf.Min(.05f*big, rise*.25f), l.hump)*4*k*(1-k);
            if (l.walked != moving && !l.fresh) { l.slack = l.at-Way(l, l.land, l.kWas)-Vector3.up*up-aside; l.slack.y -= Mathf.Min(.09f*big, Kit.Flat(l.slack).magnitude*.12f); }
            else l.slack += Way(l, l.landWas, l.kWas)-Way(l, l.land, l.kWas);
            float s0 = l.kWas*l.kWas*(3-2*l.kWas), fade = k > .99f ? 0 : Mathf.Clamp01((1-k)/Mathf.Max(.001f, 1-l.kWas)), by = Mathf.DeltaAngle(l.yawWas, l.yawLand);
            l.twist += by;
            // What is left of an earlier goal fades until the foot lands, but no faster than a leg can move. The cycle waits for it (see Hurry).
            l.twistSlack -= by*s0;
            l.twistSlack = Mathf.MoveTowards(l.twistSlack, l.twistSlack*fade, 1100*tick);
            l.slack = Vector3.MoveTowards(l.slack, l.slack*fade, Fast*tick);
            l.at = Way(l, l.land, k)+aside+l.slack+Vector3.up*(up+Mathf.Min(.09f*big, Kit.Flat(l.slack).magnitude*.12f));
            l.yaw = l.yawFrom+l.twist*s+l.twistSlack;
            l.normal = Vector3.Slerp(l.normalFrom, l.target, s);
            l.landWas = l.land;
            l.yawWas = l.yawLand;
            l.kWas = k;
            l.walked = moving;
            l.fresh = false;
        }
        /// <summary>Once per step and only where the ground changes its height: how much higher the foot has to go to clear the edges on its way.</summary>
        void Hump(Leg l, float rise)
        {
            l.hump = 0;
            if (Detail < 2) return;
            Vector3 toe = Kit.Flat(l.land-l.from).normalized*(.17f*big);
            for (int i = 0; i < 6; i++)
            {
                float k = .2f+.14f*i;
                Vector3 p = Way(l, l.land, k);
                if (Height(p+toe, out float y) && y-p.y > (rise < .05f*big ? .008f : -.03f)*big) l.hump = Mathf.Max(l.hump, (y+.03f*big-p.y)/(4*k*(1-k)));
            }
            l.hump = Mathf.Min(l.hump, .30f*big);
        }
        bool Height(Vector3 p, out float y)
        {
            // The leaning side of a stone counts too: what matters is how high something is, not whether one could stand on it.
            bool hit = Physics.Raycast(new Vector3(p.x, p.y+.5f*big, p.z), Vector3.down, out var h, 1.1f*big, L.Solid, QueryTriggerInteraction.Ignore);
            y = hit ? h.point.y : p.y;
            return hit;
        }
        /// <summary>A sole is longer than a point. If the edge of a step runs below it, the footprint moves forward or back until the foot stands on one side.</summary>
        void Fit(Leg l, ref Vector3 p)
        {
            Vector3 ahead = Quaternion.Euler(0, l.fresh || l.down ? l.yaw : l.yawLand, 0)*Vector3.forward, n = l.target;
            float tip = (l.ball+.07f*build)*scale, edge = .035f*big, slope = -(n.x*ahead.x+n.z*ahead.z)/n.y;
            Vector3 o = p;
            if (!Height(o+ahead*tip, out float y)) { Rest(l, ref p, ahead, tip); return; }
            float d = y-(o.y+slope*tip), move = 0;
            if (d < -edge || d > edge)
            {
                float a = 0, b = tip;
                for (int i = 0; i < 4; i++)
                {
                    float m = (a+b)*.5f;
                    if (Height(o+ahead*m, out float ym) && Mathf.Abs(ym-(o.y+slope*m)) > edge) b = m; else a = m;
                }
                if (d > 0) move = tip-b < .6f*tip ? b-tip-.008f*big : b-l.heel*scale+.008f*big;
                else if (b < l.ball*scale) move = b > .04f*big ? b-l.ball*scale-.01f*big : b-l.heel*scale+.008f*big;
            }
            else if (Mathf.Abs(p.y-l.from.y) > edge && Height(o+ahead*(l.heel*scale), out float yh) && yh-(o.y+slope*l.heel*scale) > edge) move = -l.heel*scale;
            if (move != 0)
            {
                l.fit = ahead*move;
                p += l.fit;
                if (Height(p, out float yn)) p.y = yn;
            }
            Rest(l, ref p, ahead, tip);
        }
        /// <summary>
        /// Stones, kerbs, broken floor: the sole is stiff and lies on the two highest points below it, one behind and one ahead of its middle.
        /// Looks at the ground below heel, ankle, ball and tip. The height of the footprint and its slope along the foot follow from that.
        /// </summary>
        void Rest(Leg l, ref Vector3 p, Vector3 ahead, float tip)
        {
            Vector3 n = l.target;
            float x0 = l.heel*scale, x2 = l.ball*scale, was = -(n.x*ahead.x+n.z*ahead.z)/n.y;
            Height(p+ahead*x0, out float h0);
            Height(p+ahead*x2, out float h2);
            Height(p+ahead*tip, out float h3);
            h0 -= p.y; h2 -= p.y; h3 -= p.y;
            // The usual case: one even piece of ground.
            float flat = .004f*big;
            if (Mathf.Abs(h0-was*x0) < flat && Mathf.Abs(h2-was*x2) < flat && Mathf.Abs(h3-was*tip) < flat) return;
            // Points behind the middle: heel and ankle. Points ahead: ball and tip. The flattest line over all of them.
            float s = Mathf.Min(Mathf.Max(Slope(x0, h0, x2, h2), Slope(x0, h0, tip, h3)), Mathf.Max(Slope(0, 0, x2, h2), Slope(0, 0, tip, h3)));
            s = Mathf.Clamp(s, -.42f, .42f);
            float up = Mathf.Max(Mathf.Max(0, h0-s*x0), Mathf.Max(h2-s*x2, h3-s*tip));
            p.y += Mathf.Min(up, .07f*big);
            l.target = (n/n.y-ahead*(s-was)).normalized;
        }
        static float Slope(float xa, float ya, float xb, float yb) => (yb-ya)/Mathf.Max(.001f, xb-xa);

        /// <summary>Standing: a foot steps when it is too far from its place in the pose. One after the other.</summary>
        void Stand(Leg l, Vector3 want, float yaw, float dt)
        {
            if (l.down)
            {
                l.rest += dt;
                l.k = 0;
                Vector3 e = Kit.Flat(want+l.fit-l.at);
                float off = e.magnitude/big, twist = Mathf.Abs(Mathf.DeltaAngle(l.yaw, yaw));
                // Shortly after stopping small errors count too, later the figure stands still.
                float room = l.rest < .8f ? .045f : .10f, bend = steadyFor > 0 ? 38 : 24;
                if (off < room && twist < bend || !OthersDown(l)) return;
                foreach (var o in legs) if (o != l && o.free < .5f && Kit.Flat(o.want-o.at).magnitude/big+Mathf.Abs(Mathf.DeltaAngle(o.yaw, o.wantYaw))*.004f > off+twist*.004f+.001f) return;
                Raise(l, 0);
                l.rate = 1/(Gait.Settle*Mathf.Lerp(.8f, 1.25f, Mathf.InverseLerp(.05f, .5f, off+twist*.004f)));
            }
            l.k = Mathf.Min(1, l.k+dt*Mathf.Max(l.rate, 2.5f));
            Vector3 land = want+moved*((1-l.k)/Mathf.Max(l.rate, 2.5f));
            Commit(l, ref land);
            Probe(l, ref land, Detail > 0 && (Detail == 2 || !l.probed));
            l.land = land;
            l.yawLand = yaw+Mathf.Clamp(spin*(1-l.k)/Mathf.Max(l.rate, 2.5f), -30, 30);
            float far = Kit.Flat(l.land-l.from).magnitude/big;
            Fly(l, Mathf.Sin(Mathf.PI*l.k)*Mathf.Clamp(.035f+far*.16f, .03f, .12f)*Gait.Lift*big, Vector3.zero);
            if (l.k < 1) return;
            l.normal = l.target;
            Strike(l);
        }
        float steadyFor;

        // ---------------------------------------------------------------- pose
        void Feet_(float dt)
        {
            bool can = Feet && legs.Length > 0 && Detail > 0 && Gait.Float <= 0 && (moving || clip == null || clip.plant) && (act == null || act.plant || actLegs < .5f || actWeight < .3f);
            tick = dt;
            planted = Mathf.MoveTowards(planted, can ? 1 : 0, dt/(can ? .09f : .07f));
            onFeet = can || planted > 0;
            lift = Kit.Damp(lift, 0, 10, dt);
            if (lift > .0005f*big) T[hips].position += Vector3.up*lift;
            steadyFor = AimWeight > .3f ? .5f : steadyFor-dt;
            if (!onFeet)
            {
                placed = false;
                drop = Kit.Damp(drop, 0, 12, dt);
                Above();
                return;
            }
            Vector3 root = transform.position;
            float yaw = transform.eulerAngles.y;
            var level = Quaternion.Euler(0, yaw, 0);
            bool standing = !moving;
            // 1. Where the pose has the feet.
            foreach (var l in legs)
            {
                l.fkTurn = person ? T[l.foot].rotation : T[l.foot].rotation*Quaternion.Inverse(l.foot0);
                Vector3 p = T[l.foot].position, f = Quaternion.Inverse(level)*(l.fkTurn*Vector3.forward);
                l.fk = p;
                l.wantPitch = Mathf.Asin(Mathf.Clamp(f.y, -1, 1))*Mathf.Rad2Deg;
                l.wantYaw = yaw+Mathf.Atan2(f.x, f.z)*Mathf.Rad2Deg;
                Roll(l, l.wantPitch, out float a, out float u);
                l.want = p-Quaternion.Euler(0, l.wantYaw, 0)*Vector3.forward*(a*scale);
                float lift = p.y-root.y-u*scale;
                l.want.y = root.y;
                bool air = standing && (act != null && actLegs > .5f || clip != null) && lift > .045f*big;
                l.free = Mathf.MoveTowards(l.free, air ? 1 : 0, dt/.08f);
                if (!placed) { l.at = l.want; l.yaw = l.wantYaw; l.k = 0; l.down = true; l.armed = true; l.rest = 9; l.pitch = l.wantPitch; l.probed = false; l.struck = false; l.under = null; l.target = Vector3.up; Vector3 q = l.at; Probe(l, ref q, true); l.at = q; l.normal = l.target; l.on = Carrier(l); if (l.on) { l.onAt = l.on.InverseTransformPoint(q); l.onYaw = l.on.eulerAngles.y; } }
                else if (l.free > .9f) { l.at = l.want; l.yaw = l.wantYaw; l.down = true; l.rest = 9; l.on = null; }
            }
            placed = true;
            // 2. Steps.
            foreach (var l in legs)
            {
                if (l.free > .9f) continue;
                if (moving) Walk(l, root, yaw, dt);
                else Stand(l, l.want, l.wantYaw, dt);
            }
            // 3. Ankles from footprints.
            foreach (var l in legs)
            {
                float p = moving ? l.down ? PitchDown(l.k) : PitchAir(l.k) : l.down ? l.wantPitch : Mathf.Lerp(l.wantPitch, -26, Mathf.Sin(Mathf.PI*l.k)*.8f);
                l.pitch = Mathf.MoveTowards(l.pitch, p, (moving ? 1500 : 420)*dt);
                Ankle(l);
            }
            // 4. Hips: as low as the feet need, never as a jolt.
            float need = 0;
            foreach (var l in legs)
            {
                float w = (l.down ? 1 : moving ? Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.72f, 1, l.k)) : .6f)*(1-l.free)*planted, over = Over(l, 0);
                if (over > 0 && l.down && w > .5f)
                {
                    // First the heel comes off the ground, only the rest is taken from the hips.
                    l.heelUp = Mathf.MoveTowards(l.heelUp, Mathf.Clamp(over*520/big, 0, 34), 600*dt);
                    if (l.pitch < 8) { l.pitch = Mathf.Max(-72, l.pitch-l.heelUp); Ankle(l); over = Over(l, 0); }
                }
                else l.heelUp = Mathf.MoveTowards(l.heelUp, 0, 240*dt);
                need = Mathf.Max(need, over*w);
            }
            need = Mathf.Min(need, .26f*big);
            // Legs with bones of different length cannot fold to nothing: sinking onto them would press the foot into the ground.
            if (!person) foreach (var l in legs)
            {
                Vector3 d = l.goal-T[l.thigh].position;
                float least = Mathf.Abs(l.l1-l.l2)*scale+.03f*big;
                need = Mathf.Min(need, Mathf.Max(0, -d.y-Mathf.Sqrt(Mathf.Max(0, least*least-d.x*d.x-d.z*d.z))));
            }
            drop = need > drop ? Mathf.Max(Kit.Damp(drop, need, 26, dt), need-.03f*big) : Kit.Damp(drop, need, 9, dt);
            T[hips].position += Vector3.down*drop;
            // What the hips do not give, the foot gives upwards. Pulled along the leg it would go into the step in front of it.
            foreach (var l in legs) { float over = Over(l, 0); l.miss = over; l.goal.y += Mathf.Clamp(over-.006f*big, 0, .10f*big); }
            // 5. Legs.
            foreach (var l in legs)
            {
                Vector3 pose = T[l.shin].position-T[l.thigh].position, line = (T[l.foot].position-T[l.thigh].position).normalized;
                l.bow = Vector3.ProjectOnPlane(pose, line);
                // Never in one frame: a change of direction passes through standing for a moment.
                l.sure = Mathf.MoveTowards(l.sure, moving ? .15f : Mathf.InverseLerp(.02f, .10f, l.bow.magnitude/Mathf.Max(.001f, big))*.8f, 4*dt);
                Bend(l, level);
                Unsink(l, level, dt);
            }
            bool loose = planted < 1;
            foreach (var l in legs) loose |= l.free > 0;
            if (loose) Above();
        }

        /// <summary>Height of the ground for a figure that is not on its feet, if somebody knows it (the hero just before landing).</summary>
        public float Floor = float.NegativeInfinity;
        float lift;
        /// <summary>A clip that moves the legs itself (a skid, a landing) was drawn for one pair of legs. Longer ones would go through the floor: then the whole body gives way upwards.</summary>
        void Above()
        {
            float floor = Feet ? transform.position.y : Floor, deep = 0;
            if (Detail == 0 || floor < -1e6f) return;
            for (int i = 0; i < legs.Length; i++) { Sole(i, out var a, out var b, out var c); deep = Mathf.Max(deep, floor-Mathf.Min(a.y, Mathf.Min(b.y, c.y))); }
            if (deep <= 0) return;
            deep = Mathf.Min(deep, .25f*big);
            T[hips].position += Vector3.up*deep;
            lift = Mathf.Min(lift+deep, .3f*big);
        }

        /// <summary>The last look: on stones and steps heel, ball or toes can still end up in the ground, then the foot comes up by just that much and the knee gives way.</summary>
        void Unsink(Leg l, Quaternion level, float dt)
        {
            if (Detail < 2) { l.raised = 0; return; }
            Sole(System.Array.IndexOf(legs, l), out var heel, out var ball, out var tip);
            float deep = Mathf.Max(Sunk(heel), Mathf.Max(Sunk(ball), Sunk(tip)));
            // Up at once, down again slowly: the foot must not tremble on the edge of a stone.
            l.raised = Mathf.Max(deep, Mathf.MoveTowards(l.raised, 0, .6f*big*dt));
            if (l.raised < .001f*big) return;
            l.goal.y += l.raised;
            Bend(l, level);
        }
        /// <summary>Depth of a point below the ground. Much deeper than a stone is high it is the step beside the foot, not the ground below it.</summary>
        float Sunk(Vector3 p) => Height(p, out float y) && y > p.y && y-p.y < .08f*big ? y-p.y : 0;

        void Ankle(Leg l)
        {
            Roll(l, l.pitch, out float a, out float u);
            var flat = Quaternion.Euler(0, l.yaw, 0);
            var tilt = Quaternion.FromToRotation(Vector3.up, l.normal);
            l.goal = l.at+tilt*(flat*new Vector3(0, u*scale, a*scale));
            l.turn = tilt*flat*Quaternion.Euler(-l.pitch, 0, 0);
            float w = planted*(1-l.free);
            if (w >= 1) return;
            float low = l.goal.y;
            l.goal = Vector3.Lerp(l.fk, l.goal, w);
            if (l.free < .5f && l.down) l.goal.y = Mathf.Max(l.goal.y, low);
            l.turn = Quaternion.Slerp(l.fkTurn, l.turn, w);
        }
        /// <summary>How far the hips have to come down so that the leg reaches its goal.</summary>
        float Over(Leg l, float sunk)
        {
            Vector3 j = T[l.thigh].position, d = l.goal-j;
            float most = l.Reach*scale*.994f, flat = d.x*d.x+d.z*d.z, r = most*most-flat;
            return r <= 0 ? .4f*big : Mathf.Max(0, j.y-sunk-(l.goal.y+Mathf.Sqrt(r)));
        }

        /// <summary>Two bone leg with the knee in the plane between hips and foot. The bones are built from their bind frames, so a knee never twists.</summary>
        void Bend(Leg l, Quaternion level)
        {
            var a = T[l.thigh];
            var b = T[l.shin];
            var c = T[l.foot];
            float w = planted*(1-l.free);
            Vector3 pa = a.position, v = l.goal-pa;
            float l1 = l.l1*scale, l2 = l.l2*scale, d = Mathf.Clamp(v.magnitude, Mathf.Abs(l1-l2)+.02f*big, (l1+l2)*.9995f);
            Vector3 u = v.normalized, knee = Knee(l, level, w);
            knee = Vector3.ProjectOnPlane(knee, u);
            knee = knee.sqrMagnitude < 1e-5f ? Vector3.ProjectOnPlane(level*Vector3.up, u).normalized : knee.normalized;
            l.kneeAt = knee;
            float x = Mathf.Clamp((l1*l1+d*d-l2*l2)/(2*l1*d), -1, 1);
            Vector3 e = pa+u*(l1*x)+knee*(l1*Mathf.Sqrt(1-x*x)), end = pa+u*d, n = Vector3.Cross(u, -knee);
            a.rotation = Quaternion.LookRotation(e-pa, n)*l.upper;
            b.rotation = Quaternion.LookRotation(end-e, n)*l.lower;
            c.rotation = person ? l.turn : l.turn*l.foot0;
            l.miss = Mathf.Max(l.miss, v.magnitude-d);
            if (l.toe < 0 || !person) return;
            // While the heel is up, the toes stay flat on the ground.
            float bend = l.pitch < 0 ? -l.pitch*(l.down ? 1 : Toes(l.k)) : 0;
            T[l.toe].localRotation = Quaternion.Slerp(T[l.toe].localRotation, Quaternion.Euler(-bend, 0, 0), w);
        }
        Vector3 Knee(Leg l, Quaternion level, float w)
        {
            // Between the direction of the pelvis and that of the foot, a little outwards. When the body turns over a standing foot until both point against each other,
            // the pelvis wins again: a plain mean of two opposite directions would throw the knee to the other side within two frames.
            Vector3 hip = Vector3.ProjectOnPlane(T[hips].rotation*Vector3.forward, Vector3.up).normalized;
            float toFoot = Mathf.DeltaAngle(Mathf.Atan2(hip.x, hip.z)*Mathf.Rad2Deg, l.yaw)*Mathf.Deg2Rad;
            Vector3 want = (Quaternion.AngleAxis(38*Mathf.Sin(toFoot), Vector3.up)*hip+level*new Vector3(l.side*.05f*Gait.Width, 0, 0)).normalized;
            // The knee opens around the side axis of the hips. So it points ahead below a hanging leg and up on a raised one, without turning over in between.
            Vector3 down = (l.goal-T[l.thigh].position).normalized, open = Vector3.Cross(down, Vector3.Cross(Vector3.up, want));
            if (open.sqrMagnitude > .01f) want = open.normalized;
            if (l.fold != Vector3.zero) want = Quaternion.LookRotation(hip.sqrMagnitude > .1f ? hip : level*Vector3.forward)*l.fold;
            // Lying, kneeling or tipped over the pose knows better.
            float sure = Mathf.Max(l.sure, 1-w);
            Vector3 pose = l.bow.sqrMagnitude > 1e-6f ? l.bow.normalized : want;
            // A knee of the clip that points the other way would leave the direction to chance: then the pose only counts when it decides alone.
            sure *= Mathf.Lerp(Mathf.InverseLerp(-.5f, .3f, Vector3.Dot(want, pose)), 1, Mathf.InverseLerp(.7f, 1, sure));
            return Vector3.Slerp(want, pose, sure);
        }
    }
}
