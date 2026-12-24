using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Coursing machine of the Syndicate. Circles, pounces, breathes fire. Every attack heats the furnace; when it runs over the hound
    /// has to vent and its regulator lies open. Frost quenches it at once.
    /// </summary>
    public sealed class BrassHound : Foe
    {
        enum Act { Circle, Crouch, Leap, Skid, Inhale, Breath, Vent }
        Act act;
        float t, side = 1, heat, breath, warn;
        bool bit;
        Vector3 line, home;
        Transform body, neck, head, jaw, core;
        readonly Transform[] thigh = new Transform[4], shin = new Transform[4], tail = new Transform[3];
        static readonly string[] Legs = { "fl", "fr", "rl", "rr" };

        /// <summary>0 to 1, at 1 it vents.</summary>
        public float Heat => heat;
        public bool Venting => act == Act.Vent;
        protected override void Setup()
        {
            Name = "Brass Hound";
            Pixel = false;
            Max = 190;
            Size = .6f;
            Height = 1.15f;
            Pace = 12.5f;
            Weight = 1.3f;
            Tier = 2;
            Sense = 75;
            M = Kit.Spawn("creatures/brass_hound", transform);
            body = M.Node("body");
            home = body.localPosition;
            neck = M.Node("neck");
            head = M.Node("head");
            jaw = M.Node("jaw");
            core = M.Node("core");
            for (int i = 0; i < 4; i++)
            {
                thigh[i] = M.Node("thigh_"+Legs[i]);
                shin[i] = M.Node("shin_"+Legs[i]);
            }
            for (int i = 0; i < 3; i++) tail[i] = M.Node("tail_"+(i+1));
            Weak(core, .2f);
            side = Kit.Chance(.5f) ? 1 : -1;
            t = Kit.R(0, 1);
        }
        void Enter(Act a)
        {
            act = a;
            t = 0;
        }

        protected override void Think(float dt)
        {
            t += dt;
            heat = Mathf.Max(0, heat-dt*.01f);
            if (act != Act.Vent && Chilled && heat > .15f)
            {
                Quench();
                return;
            }
            switch (act)
            {
                case Act.Circle: Circle(dt); break;
                case Act.Crouch: Crouch(dt); break;
                case Act.Leap: Leap(); break;
                case Act.Skid: Skid(dt); break;
                case Act.Inhale: Inhale(dt); break;
                case Act.Breath: Breathe(dt); break;
                default: Vent(dt); break;
            }
        }
        void Circle(float dt)
        {
            if (Kit.Chance(dt*.35f)) side = -side;
            float far = Far;
            Vector3 round = Quaternion.Euler(0, 90*side, 0)*Kit.Flat(To).normalized;
            Vector3 want = round+Kit.Flat(To).normalized*Mathf.Clamp((far-(heat > .25f ? 6 : 9))*.25f, -1, 1.6f);
            Walk(want*4, far > 22 ? 1 : .62f, dt);
            if (t < 1.1f || !grounded || To.y > 5) return;
            if (!Sees)
            {
                // Something in the way: go round it for a while, then over it.
                if (t > 3 && far < 16 && Token(2.6f)) Wind();
                return;
            }
            if (far < 7 && heat > .25f && Token(3.4f))
            {
                Enter(Act.Inhale);
                warn = Telegraph.Begin(this, "hound.breath", M.Node("mouth") ?? head);
                Telegraph.Lane(this, "hound.breath", transform.forward, 7.5f, 4.4f, warn);
                Sfx.Play("hound_growl", Center, .5f, .8f);
            }
            else if (far < 13 && far > 2.5f && Token(2.6f)) Wind();
        }
        void Wind()
        {
            Enter(Act.Crouch);
            warn = Telegraph.Begin(this, "hound.pounce", head);
            Sfx.Play("hound_growl", Center, .7f);
        }
        void Crouch(float dt)
        {
            Brake(dt);
            Face(To, 9, dt);
            if (t < warn) return;
            Telegraph.Strike(this, "hound.pounce");
            Vector3 d = To;
            float time = Mathf.Clamp(d.magnitude/19, .3f, .65f)*(Sees ? 1 : 1.4f);
            V = Kit.Flat(d)/time+Vector3.up*(13*time+Mathf.Max(0, d.y)/time*.7f);
            grounded = false;
            bit = false;
            Enter(Act.Leap);
            Sfx.Play("swing", Center, .7f, .8f);
        }
        void Leap()
        {
            if (!bit && Far < 1.7f)
            {
                bit = true;
                Strike(Center, "hound.pounce");
                Sfx.Play("boss_bite", Center, .6f, 1.3f);
                V = new Vector3(V.x*.3f, V.y, V.z*.3f);
            }
            if (!grounded || t < .15f) return;
            Hot(.28f);
            if (act == Act.Leap) Enter(Act.Skid);
        }
        void Skid(float dt)
        {
            Brake(dt*.5f);
            if (Kit.Flat(V).magnitude > 3) Fx.Emit(Puff.Spark, transform.position, -V.normalized+Vector3.up, .3f, 2, 4, .04f, .4f, Fx.Amber);
            if (t > (bit ? .5f : .95f)) Rest();
        }
        void Inhale(float dt)
        {
            Brake(dt);
            Face(To, 5, dt);
            Telegraph.Aim(this, transform.forward);
            if (Kit.Chance(dt*30)) Fx.Emit(Puff.Glow, M.At("mouth")+Random.insideUnitSphere*.8f, transform.position-M.At("mouth"), .3f, 1, 2, .2f, .3f, Fx.Coral);
            if (t < warn) return;
            Telegraph.Strike(this, "hound.breath");
            Enter(Act.Breath);
            breath = 0;
            Sfx.Play("beam_start", Center, .8f, .7f);
        }
        void Breathe(float dt)
        {
            Brake(dt);
            Face(To, 1.5f, dt);
            Vector3 m = M.At("mouth"), f = transform.forward;
            Fx.Emit(Puff.Fire, m, f, .22f, 3, 15, .5f, .5f, Color.white);
            if (Kit.Chance(dt*12)) Fx.Light(m+f*2, Fx.Amber, 14, 9, .1f);
            if ((breath -= dt) <= 0 && aim != null)
            {
                breath = .16f;
                Vector3 d = aim.Center-m;
                if (d.magnitude < 7.5f && Vector3.Angle(f, d) < 26 && Sees) Game.Hero.Take(new Hit { Damage = Attacks.Get("hound.breath").Damage*Settings.EnemyDamage, Dir = f, Point = aim.Center, Kind = Element.Energy, From = this, Attack = Attacks.Get("hound.breath") });
            }
            if (t < 1.5f) return;
            Hot(.6f);
            if (act == Act.Breath) Rest();
        }
        void Hot(float by)
        {
            heat += by;
            if (heat < 1) return;
            heat = 1;
            Enter(Act.Vent);
            Release();
            Sfx.Play("servo", Center, 1, .6f);
            Hud.Note(Loc.T("The hound vents: strike the regulator"));
        }
        void Vent(float dt)
        {
            Brake(dt);
            heat = Mathf.Max(0, 1-t/2.6f);
            Fx.Emit(Puff.Smoke, M.At("exhaust"), Vector3.up, .3f, 1, 4, .5f, 1, new Color(1, .75f, .6f, .5f));
            if (t > 2.6f) Rest();
        }
        void Quench()
        {
            heat = 0;
            Halt(2.2f);
            Fx.Emit(Puff.Smoke, Center, Vector3.up, .8f, 16, 4, .9f, 1.4f, new Color(.95f, .97f, 1, .7f));
            Sfx.Play("glass_break", Center, .7f, .6f);
            Hud.Note(Loc.T("Furnace quenched"));
        }
        void Rest()
        {
            Enter(Act.Circle);
            t = Kit.R(-.9f, .2f);
            Release();
        }
        protected override void Staggered()
        {
            Release();
            Enter(Act.Skid);
        }
        public override bool Take(Hit h)
        {
            if (act == Act.Vent) h.Damage *= 1.6f;
            return base.Take(h);
        }

        // ---- animation
        protected override void Motion(float dt)
        {
            float speed = Kit.Flat(V).magnitude, k = Mathf.Clamp01(speed/3), run = Mathf.InverseLerp(5, 9, speed);
            float ph = age*(4+speed*.95f);
            bool low = act == Act.Crouch, air = act == Act.Leap, limp = stun > 0 || act == Act.Vent;
            float bob = Mathf.Sin(ph*(run > .5f ? 1 : 2))*.05f*k;
            body.localPosition = Kit.Damp(body.localPosition, home+Vector3.up*(bob-(low ? .2f : limp ? .14f : 0)), 14, dt);
            Turn(body, air ? -Mathf.Clamp(V.y*3, -30, 26) : low ? 9 : Mathf.Sin(ph)*7*run, 0, 0, dt);
            for (int i = 0; i < 4; i++) Leg(i, ph, k, run, low, air, limp, dt);
            float pitch = aim != null && Awake ? Mathf.Clamp(-Mathf.Atan2(To.y, Kit.Flat(To).magnitude)*Mathf.Rad2Deg*.5f, -30, 25) : 6;
            Turn(neck, (low ? 22 : limp ? 34 : air ? -8 : Mathf.Sin(ph)*4*k)+pitch*.5f, limp ? 0 : Mathf.Sin(age*.9f)*7*(1-k), 0, dt);
            Turn(head, (limp ? 14 : low ? -16 : 0)+pitch*.5f, Mathf.Sin(age*1.3f+1)*6*(1-k), stun > 0 ? Mathf.Sin(age*30)*6 : 0, dt);
            Turn(jaw, act == Act.Breath ? 34 : air ? 30 : act == Act.Inhale ? 24*Mathf.Min(1, t/Mathf.Max(.1f, warn)) : low ? 12 : 3+Mathf.Sin(age*7)*3, 0, 0, dt);
            for (int i = 0; i < 3; i++) Turn(tail[i], (limp ? -16 : air ? 10 : 4)+Mathf.Sin(age*3-i*.7f)*5, Mathf.Sin(age*(2+speed*.5f)-i*.8f)*(9+5*k), 0, dt);
            core.localScale = Vector3.one*(1+(act == Act.Vent ? .16f+.06f*Mathf.Sin(age*20) : 0));
        }
        void Leg(int i, float ph, float k, float run, bool low, bool air, bool limp, float dt)
        {
            bool front = i < 2;
            // Trot: diagonal pairs. Gallop: fore and hind legs work as pairs.
            float trot = i == 0 || i == 3 ? 0 : Mathf.PI, gallop = front ? (i == 0 ? 0 : .5f) : Mathf.PI+(i == 2 ? 0 : .5f);
            float p = ph+Mathf.Lerp(trot, gallop, run), swing = Mathf.Sin(p), lift = Mathf.Max(0, Mathf.Cos(p));
            float amp = Mathf.Lerp(20, 38, run)*k;
            float up = air ? (front ? -52 : 46) : low ? (front ? -34 : -30) : limp ? (front ? -12 : -8) : -swing*amp;
            float down = air ? (front ? 40 : -34) : low ? (front ? 62 : 52) : limp ? 20 : lift*Mathf.Lerp(34, 58, run)*k;
            Turn(thigh[i], up, 0, 0, dt);
            Turn(shin[i], front ? down : down*.8f, 0, 0, dt);
        }
        static void Turn(Transform a, float x, float y, float z, float dt)
        {
            if (a) a.localRotation = Kit.Damp(a.localRotation, Quaternion.Euler(x, y, z), 18, dt);
        }
    }

    /// <summary>
    /// Judge of the Fold. Between attacks its slices drift apart and bullets pass through. Energy, lightning, frost, gravity or a heavy blow
    /// pins it into this world. It steps behind the hero to cut, and folds the ground open under a running target.
    /// </summary>
    public sealed class FoldWraith : Foe
    {
        enum Act { Drift, Vanish, Cut, Judge, Rest }
        Act act;
        float t, anchor, grip, side = 1, whole = 1, noteT, warn = .55f;
        bool cut;
        int marks;
        Vector3 home, to;
        Transform body, core, head, halo, armL, armR, bladeL, bladeR;
        readonly Transform[] rag = new Transform[4];

        /// <summary>Solid enough for bullets.</summary>
        public bool Anchored => anchor > 0 || act == Act.Cut || act == Act.Rest || Stunned;
        protected override void Setup()
        {
            Name = "Fold Wraith";
            Max = 260;
            Size = .7f;
            Height = 2.7f;
            Pace = 5;
            Weight = 1.4f;
            Tier = 3;
            Sense = 80;
            M = Kit.Spawn("creatures/fold_wraith", transform);
            body = M.Node("body");
            home = body.localPosition;
            core = M.Node("core");
            head = M.Node("head");
            halo = M.Node("halo");
            armL = M.Node("arm_l");
            armR = M.Node("arm_r");
            bladeL = M.Node("blade_l");
            bladeR = M.Node("blade_r");
            for (int i = 0; i < 4; i++) rag[i] = M.Node("rag_"+(i+1));
            Weak(core, .26f, Vector3.up*.04f);
            t = Kit.R(-1, .5f);
        }
        public string State => $"{act} {t:0.00}";
        void Enter(Act a)
        {
            act = a;
            t = 0;
        }

        protected override void Think(float dt)
        {
            t += dt;
            anchor -= dt;
            grip = Mathf.Max(0, grip-dt*14);
            noteT -= dt;
            switch (act)
            {
                case Act.Drift: Drift(dt); break;
                case Act.Vanish: Vanish(dt); break;
                case Act.Cut: Cut(dt); break;
                case Act.Judge: Judge(dt); break;
                default:
                    Brake(dt);
                    if (t > 1.3f) Again();
                    break;
            }
        }
        void Again()
        {
            Enter(Act.Drift);
            t = Kit.R(-1, .3f);
            Release();
        }
        void Drift(float dt)
        {
            if (Kit.Chance(dt*.4f)) side = -side;
            Vector3 d = Kit.Flat(To).normalized;
            Walk(Quaternion.Euler(0, 80*side, 0)*d*4+d*Mathf.Clamp(Far-12, -4, 6), .8f, dt, false);
            Face(To, 5, dt);
            if (t < 1.6f || Far > 45 || !Sees || !Token(3)) return;
            if (Mathf.Abs(To.y) < 4 && Kit.Chance(.55f))
            {
                Enter(Act.Vanish);
                Fx.Explode(Center, 1.6f, Boom.Pixel, false);
                Sfx.Play("teleport", Center, .7f, .8f);
            }
            else
            {
                Enter(Act.Judge);
                marks = 0;
                Sfx.Play("wraith_breath", Center, .8f);
            }
        }
        /// <summary>Gone for a moment. A light shows where it will come out.</summary>
        void Vanish(float dt)
        {
            Brake(dt);
            if (t < .25f || cut)
            {
                if (cut && t > .7f) Appear();
                return;
            }
            Vector3 back = Quaternion.Euler(0, Kit.R(-50, 50), 0)*-Game.Hero.transform.forward*2.6f;
            Vector3 p = Game.Hero.transform.position+back;
            to = Kit.Ground(p, out var g, 1.5f, 5) && !Physics.CheckSphere(g.point+Vector3.up*1.3f, .6f, L.Sight, QueryTriggerInteraction.Ignore) ? g.point : transform.position;
            cut = true;
            Fx.Beam(to, to+Vector3.up*3, .9f, .45f, Fx.White, Fx.Magenta);
            Fx.Ring(to, Vector3.up, 1.6f, .3f, .45f, Fx.Magenta, Fx.Cyan);
        }
        void Appear()
        {
            transform.position = to;
            V = Vector3.zero;
            cut = false;
            Face(To, 99, 1);
            Enter(Act.Cut);
            Fx.Explode(Center, 1.4f, Boom.Pixel, false);
            Sfx.Play("px_spawn", Center, .5f);
            warn = Telegraph.Begin(this, "wraith.cut");
        }
        void Cut(float dt)
        {
            Brake(dt);
            if (t < warn-.13f) Face(To, 6, dt);
            if (t > warn && !cut)
            {
                cut = true;
                Telegraph.Strike(this, "wraith.cut");
                Vector3 p = Center+transform.forward*1.4f, r = transform.right;
                Fx.Beam(p-r*1.8f+Vector3.up*.6f, p+r*1.8f-Vector3.up*.5f, .4f, .18f, Fx.White, Fx.Cyan);
                Sfx.Play("swing_heavy", Center, .8f, 1.2f);
                Strike(p, "wraith.cut");
            }
            if (t < warn+.4f) return;
            cut = false;
            Enter(Act.Rest);
        }
        /// <summary>Three squares under the hero that burst one after another. Keep moving.</summary>
        void Judge(float dt)
        {
            Brake(dt);
            Face(To, 5, dt);
            if (marks < 3 && t > .35f+marks*.42f)
            {
                marks++;
                Vector3 p = Game.Hero.transform.position+Kit.Flat(Game.Hero.Velocity)*.35f;
                if (Kit.Ground(p, out var g, 1, 14)) FoldMark.Open(g.point, this);
            }
            if (t > 2) Enter(Act.Rest);
        }
        protected override void Staggered()
        {
            cut = false;
            Enter(Act.Rest);
        }

        public override bool Take(Hit h)
        {
            if (dead) return false;
            bool pins = h.Heavy || h.Kind != Element.Kinetic && h.Kind != Element.Blade && h.Kind != Element.Impact && h.Kind != Element.Blast;
            if (act == Act.Vanish && !pins) return false;
            if (pins) grip += h.Heavy ? 30 : h.Damage;
            if (grip >= 20 && !Anchored) Pin();
            else if (!Anchored)
            {
                // Shown as "no effect": the little that gets through should not teach that bullets work here.
                h.Guard(.15f);
                h.Kept = .01f;
                h.Stagger = h.Push = 0;
                Fx.Emit(Puff.Pixel, h.Point == default ? Center : h.Point, h.Dir, .4f, 3, 5, .08f, .4f, Fx.Cyan);
                if (noteT <= 0)
                {
                    noteT = 9;
                    Hud.Note(Loc.T("Bullets pass through: use an element or a heavy blow"));
                }
            }
            return base.Take(h);
        }
        void Pin()
        {
            grip = 0;
            anchor = 4.5f;
            Fx.Ring(Center, Vector3.up, 1.9f, .5f, .3f, Fx.White*.7f, Fx.Magenta, .12f);
            Sfx.Play("hit_shield", Center, .7f, .6f);
        }

        // ---- animation
        protected override void Motion(float dt)
        {
            bool gone = act == Act.Vanish, limp = Stunned;
            whole = Kit.Damp(whole, gone ? .02f : 1, gone ? 18 : 12, dt);
            float drift = Anchored ? 0 : 1, step = Mathf.Floor(age*14)/14;
            body.localPosition = home+new Vector3(Mathf.Sin(step*23)*.05f*drift, .16f+Mathf.Sin(age*1.7f)*.09f-(limp ? .35f : 0), 0);
            body.localScale = new Vector3(whole*(1+.10f*drift*Mathf.Sin(step*31)), Mathf.Lerp(2.2f, 1, whole), whole);
            Turn(body, limp ? 22 : Mathf.Clamp(Vector3.Dot(V, transform.forward)*3, -14, 16), 0, limp ? Mathf.Sin(age*26)*5 : 0, dt);
            Turn(head, limp ? 26 : 0, Mathf.Sin(age*.7f)*12, act == Act.Judge ? 14 : 0, dt);
            float raise = act == Act.Cut ? t < warn-.05f ? -150 : 30 : act == Act.Judge ? -118 : limp ? 14 : -12+Mathf.Sin(age*1.4f)*7;
            Turn(armR, raise, act == Act.Cut && t > warn-.05f ? -40 : 0, limp ? 4 : 10, dt);
            Turn(armL, act == Act.Cut ? raise*.8f : raise, act == Act.Cut && t > warn-.05f ? 40 : 0, limp ? -4 : -10, dt);
            Turn(bladeR, act == Act.Cut ? -30 : act == Act.Judge ? -40 : -12, 0, 0, dt);
            Turn(bladeL, act == Act.Cut ? -30 : act == Act.Judge ? -40 : -12, 0, 0, dt);
            for (int i = 0; i < 4; i++) Turn(rag[i], 10+Mathf.Sin(age*2.2f+i*1.7f)*12+Kit.Flat(V).magnitude*4, 0, Mathf.Sin(age*1.6f+i)*12, dt);
            halo.localRotation = Quaternion.Euler(0, 0, age*(Anchored ? 14 : 60));
            core.localScale = new Vector3(1, 1, 1)*(Anchored ? 1.15f+.08f*Mathf.Sin(age*12) : .8f);
        }
        static void Turn(Transform a, float x, float y, float z, float dt)
        {
            if (a) a.localRotation = Kit.Damp(a.localRotation, Quaternion.Euler(x, y, z), 13, dt);
        }
    }

    /// <summary>A square of ground that folds open after a warning.</summary>
    public sealed class FoldMark : MonoBehaviour
    {
        const float Half = 2.3f;
        Foe owner;
        float t, wait;
        Transform plate;

        public static void Open(Vector3 p, Foe owner)
        {
            var m = new GameObject("fold mark").AddComponent<FoldMark>();
            m.transform.position = p+Vector3.up*.05f;
            m.owner = owner;
            var r = Fx.Surface(m.transform, Fx.Quad, 7, Fx.Magenta*.5f, Fx.Violet*.5f, new Vector4(.4f, 0, 0, 0), .1f);
            r.transform.localRotation = Quaternion.Euler(90, 45, 0);
            m.plate = r.transform;
            m.wait = Telegraph.Mark(owner, "wraith.marks", p);
        }
        void Update()
        {
            t += Time.deltaTime*TimeField.Rate(transform.position);
            plate.localScale = Vector3.one*Half*2*Mathf.Min(1, t*5)*(1-.08f*Mathf.Sin(t*40));
            if (t < wait) return;
            Telegraph.Strike(owner, "wraith.marks");
            Vector3 p = transform.position;
            Fx.Explode(p+Vector3.up, 2, Boom.Pixel, false);
            Fx.Beam(p, p+Vector3.up*6, 2.4f, .28f, Fx.White, Fx.Magenta);
            Fx.Emit(Puff.Pixel, p, Vector3.up, .4f, 18, 10, .2f, 1.1f, Color.white, 1.4f);
            Sfx.Play("px_spawn", p, .9f, .8f);
            var h = Game.Hero;
            Vector3 d = h.Center-p;
            if (h.Alive && Kit.Flat(d).magnitude < Half && d.y < 5)
                h.Take(new Hit { Damage = Attacks.Get("wraith.marks").Damage*Settings.EnemyDamage, Dir = Vector3.up, Point = h.Center, Kind = Element.Gravity, Push = 9, Attack = Attacks.Get("wraith.marks") });
            Destroy(gameObject);
        }
    }
}
