using UnityEngine;

namespace Nexus
{
    /// <summary>Rifle. Moves from cover to cover, rises for a burst, keeps firing at the last known place so others can move.</summary>
    public sealed class Trooper : Human
    {
        enum Step { Move, Duck, Shoot }
        Step step;
        float t, plan;
        int burst, peeks;
        bool covered;

        protected override string Body => "heroes/trooper_a";
        protected override string Spare => "heroes/citizen_c";
        protected override string Weapon => "weapons/lark";
        public override string Call => "Trooper";
        protected override void Setup()
        {
            Person("Cinder Trooper", 150, 5.6f);
            Tier = 1;
        }

        protected override void Begin()
        {
            step = Step.Move;
            Choose();
        }
        void Choose()
        {
            t = 0;
            peeks = 0;
            low = false;
            aiming = Eyes;
            covered = Cover(13, 8, 34, out var p);
            if (!covered)
            {
                Vector3 side = Quaternion.Euler(0, Kit.Chance(.5f) ? 80 : -80, 0)*Kit.Flat(To).normalized;
                p = transform.position+side*Kit.R(3, 6)+Kit.Flat(To).normalized*(Far > 24 ? 6 : Far < 9 ? -5 : 0);
            }
            Spot = p;
            step = Step.Move;
        }

        protected override void Combat_(float dt)
        {
            t += dt;
            Face(To, 8, dt);
            switch (step)
            {
                case Step.Move: Run(dt); break;
                case Step.Duck: Wait(dt); break;
                case Step.Shoot: Rise(dt); break;
            }
        }
        void Run(float dt)
        {
            aiming = Eyes;
            if (aiming) Volley(dt, .06f);
            if (!Go(Spot, covered ? 1 : .6f, dt) && t < 5) return;
            step = covered && Hidden ? Step.Duck : Step.Shoot;
            t = 0;
            plan = Kit.R(.5f, 1.2f);
        }
        void Wait(float dt)
        {
            Brake(dt);
            low = true;
            aiming = false;
            if (!Hidden && t > .3f)
            {
                // Flanked.
                Choose();
                return;
            }
            if (t < plan) return;
            step = Step.Shoot;
            t = 0;
            burst = 0;
            shotT = 0;
        }
        void Rise(float dt)
        {
            Brake(dt);
            low = false;
            aiming = true;
            Volley(dt, .035f);
            if (t < 2.4f) return;
            Release();
            t = 0;
            plan = Kit.R(.8f, 1.8f);
            if (++peeks > 2 || !covered) Choose();
            else step = Step.Duck;
        }
        void Volley(float dt, float spread)
        {
            if (burst <= 0)
            {
                if (shotT < 1 || Far > 60 || !Token(1.8f)) return;
                burst = 6;
                shotT = .12f-Telegraph.Begin(this, "trooper.burst", muzzle);
                return;
            }
            if (shotT < .12f) return;
            shotT = 0;
            if (burst == 6) Telegraph.Strike(this, "trooper.burst");
            // Without a line of sight the burst goes to the last known place.
            Vector3 at = Eyes || Squad == null ? Lead(muzzle.position, 62) : Squad.Seen-muzzle.position;
            Fire("trooper.burst", muzzle, at+Random.insideUnitSphere*at.magnitude*spread, .13f, Fx.Amber, Fx.Coral, "enemy_shot", .5f);
            rig.Recoil(.5f);
            if (--burst > 0) return;
            shotT = Kit.R(-.6f, .1f);
            Release();
        }
        protected override string Stance() => Mood != GuardMood.Fight ? null : low ? "cover" : "guard";
        protected override void Finish()
        {
            burst = 0;
            Telegraph.Cancel(this);
            Release();
        }
    }

    /// <summary>Shield and scatter gun. Walks straight in, fires up close, then stands open for a second.</summary>
    public sealed class Breacher : Human
    {
        const float Guard = 190;
        float guard = Guard, t, open, warn;
        int state;
        NxModel shield;
        Grip.Item plate;
        bool bash;

        protected override string Body => "heroes/trooper_b";
        protected override string Spare => "heroes/citizen_b";
        protected override string Weapon => "weapons/gravel";
        public override string Call => "Breacher";
        float swing;
        protected override void Setup()
        {
            Person("Cinder Breacher", 240, 4.6f);
            Weight = 1.7f;
            Tier = 2;
            shield = Kit.Spawn("weapons/bulwark", Kit.Child(rig.ForeL, "shield", new Vector3(-.06f, -.12f, .08f)));
            shield.transform.localScale = Vector3.one*1.25f;
            foreach (var c in shield.GetComponentsInChildren<Collider>()) Destroy(c);
            plate = hands.Add(shield, Grips.Get("bulwark"), true);
            plate.Want = true;
            plate.Out = 1;
            hands.OneHand = true;
        }
        bool Up => guard > 0 && open <= 0 && stun <= 0 && Mood == GuardMood.Fight;

        protected override void Begin()
        {
            state = 0;
            t = 0;
        }
        protected override void Combat_(float dt)
        {
            t += dt;
            open -= dt;
            Face(To, state == 0 ? 5 : 2.4f, dt);
            Spot = transform.position;
            switch (state)
            {
                case 0: Push(dt); break;
                case 1: Blast(dt); break;
                case 2: Bash(dt); break;
                default:
                    Brake(dt);
                    if (open <= 0) Begin();
                    break;
            }
        }
        void Push(float dt)
        {
            aiming = guard <= 0 || Eyes && Far < 18;            // the gun comes past the edge of the plate, so one sees whom he means
            if (Far > 4) Go(aim.Center, guard > 0 ? .8f : 1, dt);
            else Brake(dt);
            if (Far < 2.7f && t > .5f && Token(1.5f))
            {
                state = 2;
                t = 0;
                bash = true;
                // The arm draws back as long as the sign says: the motion itself is the clock for the parry.
                warn = Telegraph.Begin(this, "breacher.bash");
                rig.Do("shield_bash", Telegraph.Moment("shield_bash", "hit")/warn);
            }
            else if (Far < 11 && t > 1.6f && Eyes && Token(2))
            {
                state = 1;
                t = 0;
                warn = Telegraph.Begin(this, "breacher.blast", muzzle);
                Sfx.Play("pump_rack", Center, .8f, .9f);
            }
        }
        void Blast(float dt)
        {
            Brake(dt);
            aiming = true;
            open = Mathf.Max(open, .05f);
            if (t < warn) return;
            Telegraph.Strike(this, "breacher.blast");
            Vector3 d = To.normalized;
            for (int i = 0; i < 6; i++) Fire("breacher.blast", muzzle, d+Random.insideUnitSphere*.085f, .11f, Fx.Amber, Fx.Coral, i == 0 ? "shot_cannon" : "enemy_shot", i == 0 ? .7f : .1f);
            rig.Recoil(2);
            Rest(1.3f);
        }
        void Bash(float dt)
        {
            Brake(dt);
            if (t > warn+.5f) Rest(.8f);
        }
        void Rest(float seconds)
        {
            state = 3;
            open = seconds;
            aiming = false;
            Release();
        }
        protected override void OnAnim(string e)
        {
            base.OnAnim(e);
            if (e != "hit" || !bash) return;
            bash = false;
            Telegraph.Strike(this, "breacher.bash");
            Sfx.Play("swing_heavy", Center, .7f);
            Strike(Center+transform.forward*1.2f, "breacher.bash");
        }
        protected override string Stance() => Up ? "shield_hold" : null;
        /// <summary>The plate stays upright: square to the hero as cover, swung aside while the breacher fires.</summary>
        protected override void Carry(float dt)
        {
            hands.OneHand = guard > 0;
            bool up = guard > 0 && Mood == GuardMood.Fight && stun <= 0;
            hands.Guard = Mathf.MoveTowards(hands.Guard, up && state != 2 ? 1 : up ? .35f : 0, dt*4);
            swing = Kit.Damp(swing, state == 2 ? 0 : state == 1 ? -40 : aiming ? -20 : -6, 12, dt);
            hands.Facing = transform.rotation*Quaternion.Euler(0, swing, 0)*Vector3.forward;
        }

        public override bool Take(Hit h)
        {
            bool front = Vector3.Dot(Kit.Flat(-h.Dir).normalized, transform.forward) > .4f;
            if (Up && front && h.Zone != HitZone.Limb && h.Kind != Element.Gravity && h.Kind != Element.Frost) Block(ref h);
            return base.Take(h);
        }
        void Block(ref Hit h)
        {
            guard -= h.GuardBreak ? 200 : h.Heavy || h.Kind == Element.Shock || h.Kind == Element.Blast ? h.Damage*1.5f : h.Damage;
            h.Guard(.12f, true);
            h.Stagger *= .15f;
            h.Push *= .2f;
            if (guard > 0) return;
            h.Broken = true;
            Halt(2.2f);
            hands.Remove(plate);
            Debris.Throw(shield.transform, transform.forward*4+Vector3.up*5, 7);
            Hud.Note(Loc.T("Guard broken"));
        }
        protected override void Finish()
        {
            bash = false;
            if (state is 1 or 2) state = 0;
            t = 0;
        }
    }

    /// <summary>Long rifle. A thin line shows the aim, it stands still just before the shot. Changes place after two shots.</summary>
    public sealed class Marksman : Human
    {
        const float Locked = .28f;
        float t, aimed = 1.5f;
        int state, shots;
        bool there;
        Vector3 line;
        MeshRenderer ray;

        protected override string Body => "heroes/trooper_c";
        protected override string Spare => "heroes/citizen_d";
        protected override string Weapon => "weapons/longshore";
        protected override float Range => 60;
        protected override Vector3 AimAt => state is 1 or 2 ? line : base.AimAt;
        public override string Call => "Marksman";
        protected override void Setup()
        {
            Person("Cinder Marksman", 120, 5.2f);
            Tier = 2;
            ray = Fx.Surface(transform, Fx.Cross, 5, Fx.Coral, Fx.Coral, new Vector4(1, 0, 0, 0), .02f);
            ray.enabled = false;
        }
        protected override void Begin()
        {
            state = 0;
            t = 0;
            shots = 0;
            there = false;
            Spot = Choose();
        }
        /// <summary>Far away, with a free line, high if possible.</summary>
        Vector3 Choose()
        {
            Vector3 best = transform.position, h = aim.Center;
            float score = -99;
            for (int i = 0; i < 14; i++)
            {
                var o = Random.insideUnitCircle.normalized*Kit.R(5, 18);
                if (!Kit.Ground(transform.position+new Vector3(o.x, 2.5f, o.y), out var g, 1, 7) || g.normal.y < .85f) continue;
                float d = (g.point-h).magnitude;
                if (d < 14 || !Reach(g.point) || Physics.CheckSphere(g.point+Vector3.up, .4f, L.Sight) || Physics.Linecast(g.point+Vector3.up*1.5f, h, L.Sight)) continue;
                float s = 10-Mathf.Abs(d-32)*.4f+(g.point.y-transform.position.y);
                if (s <= score) continue;
                score = s;
                best = g.point;
            }
            return best;
        }

        protected override void Combat_(float dt)
        {
            t += dt;
            Face(state == 2 ? line : To, 7, dt);
            switch (state)
            {
                case 0: Go(dt); break;
                case 1: Track(dt); break;
                case 2: Hold(dt); break;
                default:
                    Brake(dt);
                    if (t > 1.1f) Next();
                    break;
            }
        }
        void Go(float dt)
        {
            aiming = false;
            if (!there)
            {
                there = Go(Spot, 1, dt) || t > 5;
                if (there) t = 0;
                return;
            }
            Brake(dt);
            if (Eyes && t > .5f && Token(3))
            {
                state = 1;
                t = 0;
                aimed = Telegraph.Begin(this, "marksman.shot", muzzle)-Locked;
            }
            else if (t > 1.6f && !Eyes) Begin();
        }
        void Track(float dt)
        {
            Brake(dt);
            aiming = true;
            line = Lead(muzzle.position, 130);
            Draw(.02f+.03f*t);
            if (!Eyes && t > .4f)
            {
                Finish();
                Begin();
                return;
            }
            if (t < aimed) return;
            state = 2;
            t = 0;
        }
        void Hold(float dt)
        {
            Brake(dt);
            aiming = true;
            Draw(.1f);
            if (t < Locked) return;
            Telegraph.Strike(this, "marksman.shot");
            Fire("marksman.shot", muzzle, line, .2f, Fx.White, Fx.Coral, "shot_cannon", .8f);
            rig.Recoil(2.2f);
            Finish();
            shots++;
            state = 3;
            t = 0;
        }
        void Next()
        {
            if (shots >= 2 || Far < 12) Begin();
            else
            {
                state = 0;
                t = 0;
                Spot = transform.position;
            }
        }
        void Draw(float w)
        {
            Vector3 a = muzzle.position, d = line.normalized;
            float len = Physics.Raycast(a, d, out var h, 90, L.Sight, QueryTriggerInteraction.Ignore) ? h.distance : 90;
            ray.enabled = true;
            ray.transform.position = a;
            ray.transform.rotation = Quaternion.LookRotation(d);
            ray.transform.localScale = new Vector3(w, w, len);
        }
        protected override string Stance() => Mood == GuardMood.Fight && aiming ? "aim_kneel" : null;
        protected override void Staggered()
        {
            base.Staggered();
            if (Mood == GuardMood.Fight && aim != null) Begin();
        }
        protected override void Finish()
        {
            if (ray) ray.enabled = false;
            Telegraph.Cancel(this);
            aiming = false;
            Release();
        }
    }

    /// <summary>Sets up a sentry gun, throws grenades with a marked landing point, otherwise keeps away with a small gun.</summary>
    public sealed class Engineer : Human
    {
        float t, nade = 4, build = 1;
        int state, shots;
        CinderTurret turret;

        protected override string Body => "heroes/trooper_c";
        protected override string Spare => "heroes/citizen_a";
        protected override string Weapon => "weapons/vesper";
        protected override string AimClip => "aim_pistol";
        public override string Call => "Engineer";
        protected override void Setup()
        {
            Person("Cinder Engineer", 165, 5.2f);
            Tier = 2;
        }
        protected override void Begin()
        {
            state = 0;
            t = 0;
            if (Cover(12, 11, 34, out var p)) Spot = p;
            else Spot = transform.position-Kit.Flat(To).normalized*4;
        }
        protected override void Combat_(float dt)
        {
            t += dt;
            nade -= dt;
            build -= dt;
            Face(To, 7, dt);
            switch (state)
            {
                case 0: Go(dt); break;
                case 1: Stand(dt); break;
                default:
                    Brake(dt);
                    if (t > 1.2f) state = 1;
                    break;
            }
        }
        void Go(float dt)
        {
            aiming = Eyes && Far < 40;
            low = false;
            if (!Go(Spot, 1, dt) && t < 5) return;
            state = 1;
            t = 0;
        }
        void Stand(float dt)
        {
            Brake(dt);
            aiming = Eyes;
            if (build <= 0 && !turret && Eyes)
            {
                Act("deploy");
                build = 20;
                Say("Sentry going up. Keep them busy!");
            }
            else if (nade <= 0 && Far > 6 && Far < 32 && Token(1.5f))
            {
                Telegraph.Begin(this, "engineer.grenade", rig.HandR, Telegraph.Moment("throw", "release")/1.15f);
                Act("throw");
                nade = Kit.R(6, 9);
                Say("Grenade out!");
            }
            else if (Eyes && Far < 40) Pop();
            if (t > (Eyes ? 6 : 1.5f) || Far < 7 && t > 1.5f) Begin();
        }
        /// <summary>Four aimed shots after a sign, then a pause. Before, single shots came without end and without a sign.</summary>
        void Pop()
        {
            if (shots <= 0)
            {
                if (shotT < .7f) return;
                shots = 4;
                shotT = .28f-Telegraph.Begin(this, "engineer.pistol", muzzle);
                return;
            }
            if (shotT < .28f) return;
            if (shots == 4) Telegraph.Strike(this, "engineer.pistol");
            shotT = 0;
            shots--;
            Fire("engineer.pistol", muzzle, Lead(muzzle.position, 52)+Random.insideUnitSphere*Far*.05f, .12f, Fx.Amber, Fx.Coral, "enemy_shot", .4f);
            rig.Recoil(.4f);
        }
        void Act(string clip)
        {
            shots = 0;
            state = 2;
            t = 0;
            aiming = false;
            rig.Do(clip, 1.15f);
            doing = clip;
        }
        string doing;
        protected override void OnAnim(string e)
        {
            base.OnAnim(e);
            if (e != "release" && e != "throw" || doing == null) return;
            if (doing == "deploy") Build();
            else Throw();
            doing = null;
        }
        void Build()
        {
            Vector3 p = transform.position+transform.forward*1.4f;
            if (Kit.Ground(p, out var g, 1.5f, 4)) p = g.point;
            turret = Spawn<CinderTurret>(p, yaw);
            turret.Awake = true;
        }
        void Throw()
        {
            if (aim == null) return;
            Vector3 from = rig.HandR.position, at = Game.Hero.transform.position+Kit.Flat(Game.Hero.Velocity)*.5f;
            if (Kit.Ground(at, out var g, 1, 12)) at = g.point;
            Vector3 d = at-from;
            var a = Attacks.Get("engineer.grenade");
            float time = Mathf.Clamp(Kit.Flat(d).magnitude/a.Speed, a.Warn, 1.6f);
            var b = Bolt.Shoot(from, Vector3.up, a.Damage*Settings.EnemyDamage, false, Fx.Amber, Fx.Coral, .2f, "weapons/grenade");
            b.Gravity = 16;
            b.V = d/time+Vector3.up*8*time;
            b.Blast = a.Radius;
            b.Attack = a;
            b.Life = time+1;
            // The hand sign has ended with the throw; what counts for the player is the ring until it goes off.
            b.Done = (o, hit) => Telegraph.Strike(this, "engineer.grenade", o.transform.position);
            Telegraph.Mark(this, "engineer.grenade", at, -1, time, false);
            Release();
        }
        protected override string Stance() => Mood == GuardMood.Fight && low ? "cover" : null;
        protected override void Finish()
        {
            doing = null;
            shots = 0;
            Telegraph.Cancel(this);
            Release();
        }
    }

    /// <summary>The engineer's sentry gun: slow to turn, does not move, runs hot after a long burst.</summary>
    public sealed class CinderTurret : Foe
    {
        Transform head;
        int burst;
        float t, life = 40;

        protected override void Setup()
        {
            Name = "Cinder Sentry";
            Pixel = false;
            Max = 130;
            Size = .5f;
            Height = 1;
            Weight = 5;
            Pace = 0;
            Sense = 60;
            M = Kit.Spawn("weapons/drone_turret", transform);
            head = M.Node("head");
            Weak(head, .16f, new Vector3(0, .1f, -.16f));
            Sfx.Play("servo", transform.position, 1, .8f);
        }
        protected override void Drops() { }
        protected override void Think(float dt)
        {
            t += dt;
            if ((life -= dt) < 0)
            {
                Take(new Hit { Damage = 9999, Dir = Vector3.up, Point = Center });
                return;
            }
            Vector3 d = aim.Center-head.position;
            head.rotation = Quaternion.RotateTowards(head.rotation, Quaternion.LookRotation(d), 95*dt);
            bool on = Vector3.Angle(head.forward, d) < 9;
            if (burst > 0)
            {
                if (t < .09f) return;
                if (burst == 12) Telegraph.Strike(this, "turret.burst");
                t = 0;
                burst--;
                Fire("turret.burst", M.Node(burst%2 == 0 ? "muzzle" : "muzzle_l") ?? head, head.forward+Random.insideUnitSphere*.03f, .1f, Fx.Amber, Fx.Coral, "enemy_shot", .35f);
                if (burst == 0) t = -1.4f;
            }
            else if (on && Sees && t > .8f && Far < 50)
            {
                burst = 12;
                t = .09f-Telegraph.Begin(this, "turret.burst", head);
            }
        }
        protected override void Staggered()
        {
            burst = 0;
            t = 0;
        }
        protected override void Idle(float dt)
        {
            if (head) head.Rotate(0, 30*dt, 0, Space.World);
        }
    }
}
