using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>The attacks of the Postmaster. Each has a warning, a moment and a rest; the hits come from the events in the clips.</summary>
    public sealed partial class Postmaster
    {
        int stage, volleys;
        bool again;
        float side = 1, hoverY, due;
        Vector3 line;
        EnemyBeam beam;

        /// <summary>Strength of letters, rings and fire. Blows go through Strike, which knows the difficulty itself.</summary>
        public static float Force => 1.35f*Settings.EnemyDamage;
        float Haste => Phase == 1 ? 1 : Phase == 2 ? 1.08f : 1.18f;

        void Begin()
        {
            side = -side;
            switch (act)
            {
                case Act.Stamp:
                    rig.Do("boss_stamp", Haste);
                    Telegraph.Begin(this, "postmaster.stamp", trailAt, .92f/Haste);
                    break;
                case Act.Sweep: Swing(Haste); break;
                case Act.Cards:
                    volleys = Phase+1;
                    Deal(Haste, Flier);
                    break;
                case Act.Beam: Shine(1.9f); break;
                case Act.Call: rig.Do("boss_call"); break;
                case Act.Rise: Lift(); break;
            }
        }
        // Every sign ends with the event of its clip, so the hammer itself shows when to parry.
        void Swing(float rate)
        {
            rate = Telegraph.Fair("postmaster.sweep", "boss_sweep", "hit", rate);
            rig.Do("boss_sweep", rate);
            Telegraph.Begin(this, "postmaster.sweep", trailAt, Telegraph.Moment("boss_sweep", "hit")/rate);
        }
        void Deal(float rate, bool upper)
        {
            rate = Telegraph.Fair("postmaster.cards", "boss_cards", "release", rate);
            rig.Do("boss_cards", rate, upper);
            Telegraph.Begin(this, "postmaster.cards", rig.HandL, Telegraph.Moment("boss_cards", "release")/rate);
        }
        void Attack(float dt)
        {
            switch (act)
            {
                case Act.Stamp: Stamp(dt); break;
                case Act.Sweep: Sweep(dt); break;
                case Act.Lunge: Lunge(dt); break;
                case Act.Cards: Cards(dt); break;
                case Act.Beam: Beaming(dt); break;
                case Act.Call: Call(dt); break;
                case Act.Rise: Rise_(dt); break;
                case Act.Hover: Hover(dt); break;
                case Act.Dive: Dive(dt); break;
            }
        }
        void OnAnim(string e)
        {
            if (dead)
            {
                if (e == "drop" && hammer) hands.Remove(held);
                if (e == "drop" && hammer) Debris.Throw(hammer.transform, transform.forward*2+Vector3.up*2, 12);
                return;
            }
            if (e == "swing")
            {
                trail.emitting = true;
                Sfx.Play("swing_heavy", Center, .9f, .85f);
            }
            if (e == "hit" && act == Act.Stamp)
            {
                stage = 2;
                Telegraph.Strike(this, "postmaster.stamp");
                Slammed("postmaster.stamp", 9.5f);
                Frank(transform.position+transform.forward*1.4f);
            }
            if (e == "hit" && act == Act.Sweep)
            {
                Telegraph.Strike(this, "postmaster.sweep");
                Strike(Center+transform.forward*1.7f, "postmaster.sweep");
            }
            if (e == "dash" && act == Act.Lunge) Dash();
            if (e == "release" && (act == Act.Cards || act == Act.Hover)) Volley();
            if (e == "release" && act == Act.Call) stage = 1;
        }

        // ---- hammer
        /// <summary>Jumps to where the hero stands at take-off; the ring that follows can be jumped.</summary>
        void Stamp(float dt)
        {
            float hit = .92f/Haste, off = .42f/Haste;
            if (stage == 0)
            {
                Brake(dt);
                Face(To, 7, dt);
                if (t < off) return;
                stage = 1;
                Vector3 to = Game.Hero.transform.position+Kit.Flat(Game.Hero.Velocity)*(.2f+Phase*.08f), d = Kit.Flat(to-transform.position);
                d = Vector3.ClampMagnitude(d-d.normalized*1.3f, 13);
                float time = hit-off;
                V = d/time+Vector3.up*(13*time);
                grounded = false;
                line = transform.position+d+transform.forward*1.4f;
                Telegraph.Mark(this, "postmaster.stamp", line, -1, time, false, true);
                return;
            }
            if (grounded) Brake(dt*2);
            if (Phase == 3 && !again && t > hit+.3f && Far > 3)
            {
                // Final phase: a second leap follows the first at once.
                Enter(Act.Stamp);
                again = true;
                Begin();
                return;
            }
            if (t < hit+(Phase == 3 ? .85f : 1.15f)) return;
            again = false;
            Rest(Phase == 3 ? .25f : .5f);
        }
        void Sweep(float dt)
        {
            Brake(dt);
            if (t < .36f)
            {
                Face(To, 7, dt);
                if (Far > 2.6f) V = Kit.Flat(To).normalized*6.5f;
            }
            float end = 1.15f/Haste;
            if (t < end) return;
            if (stage < Phase-1 && Far < 6)
            {
                // Later phases chain further swings, never more than three.
                stage++;
                t = 0;
                trail.emitting = false;
                Swing(Haste*1.05f);
                V = Kit.Flat(To).normalized*5;
                return;
            }
            Rest(.75f);
        }
        void Lunge(float dt)
        {
            if (stage == 0)
            {
                Brake(dt);
                Face(To, 8, dt);
                if (t < .28f) return;
                stage = 1;
                line = Lead(Center, 34).normalized;
                rig.Do("boss_lunge");
                float span = Telegraph.Moment("boss_lunge", "dash")+Mathf.Clamp((Far-2)/30, .05f, .5f);
                Telegraph.Begin(this, "postmaster.lunge", trailAt, span);
                if (line.y < .3f) Telegraph.Lane(this, "postmaster.lunge", line, 17, 1.8f, span);
                else Fx.Beam(Center, Center+line*17, .1f, .5f, Fx.White, Fx.Coral);
                return;
            }
            if (stage == 1)
            {
                Brake(dt);
                if (t > 1.4f) Rest(.4f);
                return;
            }
            // under way
            if (stage == 2)
            {
                V = line*30;
                if (Kit.Chance(dt*40)) Fx.Emit(Puff.Fire, Center, -line, .2f, 2, 8, .3f, .35f, Color.white);
                if (Far < 2.1f)
                {
                    stage = 3;
                    Telegraph.Strike(this, "postmaster.lunge");
                    Strike(Center+line, "postmaster.lunge");
                    if (act != Act.Lunge) return;   // parried
                    V *= .3f;
                    t = .9f;
                }
                else if (t > 1.25f)
                {
                    stage = 3;
                    t = .9f;
                }
                return;
            }
            Flier = false;
            Brake(dt);
            if (t > 1.9f && grounded) Rest(.4f);
        }
        void Dash()
        {
            stage = 2;
            t = .72f;
            if (line.y > .12f) Flier = true;
            else line = Kit.Flat(line).normalized;
            Sfx.Play("dash", Center, 1, .8f);
        }
        void Slammed(string id, float ring)
        {
            float r = Attacks.Get(id).Radius;
            Vector3 p = transform.position;
            Fx.Explode(p+Vector3.up*.3f, r*.8f, Boom.Impact, false);
            Fx.Emit(Puff.Dust, p, Vector3.up, .7f, 16, 7, .9f, 1.2f, new Color(.8f, .75f, .67f, .6f), 1);
            Sfx.Play("hammer_slam", p, 1, .9f, 40);
            Cam.Quake(p, .5f, 34);
            Strike(p+transform.forward*1.2f+Vector3.up, id);
            if (ring > 0) ShockRing.Open(p, ring+Phase, 17*Postmaster.Force, this);
        }
        void Frank(Vector3 p)
        {
            if (Phase > 1 && Kit.Ground(p, out var g, 1.5f, 3)) FrankMark.Burn(g.point, 2.3f, Phase == 3 ? 9 : 6, this);
        }

        // ---- letters and beam
        void Cards(float dt)
        {
            Brake(dt);
            Face(To, 7, dt);
            if (t < 1.05f/Haste) return;
            if (--volleys > 0)
            {
                t = .2f;
                Deal(Haste*1.15f, Flier);
            }
            else if (Flier) t = 99;
            else Rest(.9f);
        }
        /// <summary>A fan of burning letters: one straight at the hero, the others bend in from the sides.</summary>
        void Volley()
        {
            Vector3 p = rig.HandL.position, d = Lead(p, 24).normalized;
            int n = 5+Phase;
            var c = Attacks.Get("postmaster.cards");
            Telegraph.Strike(this, "postmaster.cards");
            for (int i = 0; i < n; i++)
            {
                float a = (i-(n-1)*.5f)*11;
                var b = Bolt.Shoot(p, Quaternion.Euler(0, a, 0)*d*c.Speed, c.Damage*Postmaster.Force, false, Fx.White, Fx.Coral, .2f);
                b.Life = 2.6f;
                b.Aim = Game.Hero;
                b.Turn = 26;
                b.Attack = c;
            }
            Sfx.Play("missiles", p, .7f, 1.2f);
        }
        void Shine(float seconds)
        {
            Kill(ref beam);
            beam = EnemyBeam.Fire(this, core, To, seconds);
            beam.Dps = 58;
            beam.Attack = "postmaster.beam";
            beam.Follow = 30+Phase*5;
            beam.Width = .55f;
            beam.Strength = 1+Phase*.1f;
            beam.Broken = () =>
            {
                Hud.Note(Loc.T("He falls!"));
                Expose(3.6f);
            };
            Sfx.Play("beam_start", Center, 1, .7f, 30);
            Say(Loc.T("Sign here."), 1.6f);
        }
        void Beaming(float dt)
        {
            Brake(dt);
            Face(beam ? beam.Dir : To, 6, dt);
            if (!beam) Rest(1);
        }
        static void Kill(ref EnemyBeam b)
        {
            if (b) b.End();
            b = null;
        }

        // ---- sky
        void Lift()
        {
            Flier = true;
            V = Vector3.up*9;
            hoverY = Home.y+7.5f;
            Fx.Ring(transform.position, Vector3.up, .4f, 4, .4f, Fx.White, Fx.Amber);
            Sfx.Play("boss_step", Center, .8f, 1.4f);
            volleys = 0;
        }
        void Rise_(float dt)
        {
            Face(To, 6, dt);
            V = Kit.Damp(V, Vector3.up*Mathf.Clamp((hoverY-transform.position.y)*3, -4, 9), 5, dt);
            if (t > .8f) Enter(Act.Hover);
        }
        /// <summary>In the air: letters, beam, letters, then down with the hammer. Shots and a won beam bring him down early.</summary>
        void Hover(float dt)
        {
            Vector3 round = Quaternion.Euler(0, 90*side, 0)*Kit.Flat(To).normalized;
            Vector3 want = (beam ? round*1.5f : round*5+Kit.Flat(To).normalized*Mathf.Clamp(Far-11, -3, 3))+Vector3.up*(hoverY+Mathf.Sin(age*1.4f)*.5f-transform.position.y)*2;
            V = Kit.Damp(V, want, 4, dt);
            Face(beam ? beam.Dir : To, 6, dt);
            if (stage == 0 && t > .5f || stage == 2 && t > .7f && !beam)
            {
                stage++;
                t = 0;
                Deal(Haste, true);      // the letters come with the hand, not before it
                Post(Phase);
            }
            else if (stage == 1 && t > 1.3f)
            {
                stage++;
                t = 0;
                Shine(2.2f);
            }
            else if (stage == 3 && t > 1.2f)
            {
                Enter(Act.Dive);
                Telegraph.Begin(this, "postmaster.dive", trailAt);
            }
        }
        void Dive(float dt)
        {
            if (stage == 0)
            {
                V = Kit.Damp(V, Vector3.up*2, 6, dt);
                Face(To, 9, dt);
                if (t < .5f) return;
                stage = 1;
                Vector3 to = Game.Hero.transform.position;
                if (!Kit.Ground(to, out var g, 1, 40)) to = Home;
                else to = g.point;
                Vector3 d = Vector3.ClampMagnitude(Kit.Flat(to-Home), Arena-1);
                line = new Vector3(Home.x+d.x, to.y, Home.z+d.z);
                float span = .22f+Mathf.Max(0, (line-transform.position).magnitude-1.2f)/32;
                due = t+span;
                Telegraph.Mark(this, "postmaster.dive", line, -1, span, false, true);
                rig.Do("boss_stamp", 1.9f);
                return;
            }
            if (stage == 1)
            {
                Vector3 d = line-transform.position;
                if (t < .72f) V = Kit.Damp(V, Vector3.up, 6, dt);
                else V = d.normalized*32;
                if (d.magnitude > 1.2f && t < due+.06f) return;       // held up on the way he strikes where he is, but never later than the ring says
                stage = 2;
                t = 0;
                Flier = false;
                V = Vector3.zero;
                transform.position = new Vector3(transform.position.x, Mathf.Max(line.y, transform.position.y-1.2f), transform.position.z);
                Telegraph.Strike(this, "postmaster.dive");
                Slammed("postmaster.dive", 10);
                Frank(transform.position);
                return;
            }
            Brake(dt);
            if (t > 1.3f) Rest(.4f);
        }

        // ---- support
        void Call(float dt)
        {
            Brake(dt);
            Face(To, 5, dt);
            if (stage == 1)
            {
                stage = 2;
                Post(Phase == 3 ? 7 : 4);
                Sfx.Play("boss_roar", Center, .6f, 1.4f);
                int have = 0;
                foreach (var f in All)
                    if (f is Hornet) have++;
                if (Support && Phase == 3 && have == 0) Foe.Spawn<Hornet>(Home+Quaternion.Euler(0, Kit.R(0, 360), 0)*Vector3.forward*Arena+Vector3.up*7, 0).Awake = true;
            }
            if (t > 1.7f) Rest(.5f);
        }
        /// <summary>Letters fall on marked places, one of them always where the hero stands.</summary>
        void Post(int n)
        {
            Vector3 h = Game.Hero.transform.position;
            for (int i = 0; i < n; i++)
            {
                var o = Random.insideUnitCircle*6;
                Vector3 p = i == 0 ? h : h+new Vector3(o.x, 0, o.y);
                if (Kit.Ground(p, out var g, 1.5f, 30)) Posting.Drop(g.point, Attacks.Get("postmaster.post").Warn+i*.16f, this, i == 0);
            }
        }
        void Clean()
        {
            Kill(ref beam);
            FrankMark.Clear();
            Posting.Clear();
            Telegraph.Cancel(this, true);
            trail.emitting = false;
        }
    }

    /// <summary>A shockwave that runs over the ground. Off the ground it passes underneath.</summary>
    public sealed class ShockRing : MonoBehaviour
    {
        const float Speed = 13;
        /// <summary>The newest ring, null when there is none.</summary>
        public static ShockRing Last { get; private set; }
        public float Reach => r;
        Foe owner;
        float r = 1.5f, max, damage;
        bool done;
        Transform face;

        public static void Open(Vector3 p, float max, float damage, Foe owner)
        {
            var o = new GameObject("shock ring").AddComponent<ShockRing>();
            o.transform.position = p+Vector3.up*.12f;
            o.max = max;
            o.damage = damage;
            o.owner = owner;
            Last = o;
            var s = Fx.Surface(o.transform, Fx.Quad, 4, Fx.White, Fx.Coral, new Vector4(.08f, 0, 0, 0), .2f);
            s.transform.localRotation = Quaternion.Euler(90, 0, 0);
            o.face = s.transform;
        }
        void Update()
        {
            float dt = Time.deltaTime*TimeField.Rate(transform.position);
            r += Speed*dt;
            face.localScale = Vector3.one*r*2;
            Vector3 p = transform.position;
            for (int i = 0; i < 3; i++)
            {
                Vector3 d = Quaternion.Euler(0, Kit.R(0, 360), 0)*Vector3.forward;
                if (Kit.Chance(dt*40)) Fx.Emit(Puff.Dust, p+d*r, d+Vector3.up, .3f, 1, 3, .5f, .5f, new Color(.85f, .78f, .68f, .5f));
            }
            Touch(p);
            if (r > max) Destroy(gameObject);
        }
        void Touch(Vector3 p)
        {
            var h = Game.Hero;
            if (done || !h.Alive) return;
            Vector3 d = h.transform.position-p;
            if (Mathf.Abs(Kit.Flat(d).magnitude-r) > .7f || d.y > .55f || d.y < -1.5f) return;
            done = true;
            h.Take(new Hit { Damage = damage, Dir = Kit.Flat(d).normalized, Point = h.Center, Kind = Element.Impact, Push = 8, From = owner, Attack = Attacks.Get("postmaster.stamp") });
        }
    }

    /// <summary>A burning postmark left by the hammer. The arena gets smaller until it dies down.</summary>
    public sealed class FrankMark : MonoBehaviour
    {
        static readonly List<FrankMark> all = new List<FrankMark>();
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() => all.Clear();
        Foe owner;
        float r, life, age, tick;

        public static void Burn(Vector3 p, float r, float life, Foe owner)
        {
            var m = new GameObject("frank mark").AddComponent<FrankMark>();
            m.transform.position = p;
            m.r = r;
            m.life = life;
            m.owner = owner;
            for (int i = 0; i < 2; i++)
            {
                var s = Fx.Surface(m.transform, Fx.Quad, 4, Fx.Coral, Fx.Amber, new Vector4(i == 0 ? .1f : .05f, 0, 0, 0), .15f);
                s.transform.localPosition = Vector3.up*.07f;
                s.transform.localRotation = Quaternion.Euler(90, 0, 0);
                s.transform.localScale = Vector3.one*r*(i == 0 ? 2 : 1.45f);
            }
            Fx.Scorch(p, Vector3.up, r*1.6f, Fx.Coral, life);
            all.Add(m);
            if (all.Count > 4) Destroy(all[0].gameObject);
        }
        public static void Clear()
        {
            foreach (var m in all.ToArray()) Destroy(m.gameObject);
        }
        void OnDestroy() => all.Remove(this);
        void Update()
        {
            float dt = Time.deltaTime;
            age += dt;
            if (age > life)
            {
                Destroy(gameObject);
                return;
            }
            if (Kit.Chance(dt*26))
            {
                var o = Random.insideUnitCircle*r;
                Fx.Emit(Puff.Fire, transform.position+new Vector3(o.x, .1f, o.y), Vector3.up, .15f, 1, 2, .35f, .55f, Color.white);
            }
            var h = Game.Hero;
            Vector3 d = h.transform.position-transform.position;
            if ((tick -= dt) > 0 || age < .5f || !h.Alive || d.y > 1.2f || Kit.Flat(d).magnitude > r) return;
            tick = .3f;
            h.Take(new Hit { Damage = 5*Postmaster.Force, Dir = Vector3.up, Point = h.Center, Kind = Element.Energy, From = owner });
        }
    }

    /// <summary>A letter on its way down. The ring closes until it lands.</summary>
    public sealed class Posting : MonoBehaviour
    {
        const float R = 1.9f;
        static readonly List<Posting> all = new List<Posting>();
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() => all.Clear();
        public static int Count => all.Count;
        /// <summary>Is this place about to be hit?</summary>
        public static bool Marks(Vector3 p)
        {
            foreach (var m in all)
                if (Kit.Flat(p-m.transform.position).magnitude < R+.4f) return true;
            return false;
        }
        Foe owner;
        float wait, age;

        public static void Drop(Vector3 p, float wait, Foe owner, bool sound)
        {
            var m = new GameObject("posting").AddComponent<Posting>();
            m.transform.position = p;
            m.wait = wait;
            m.owner = owner;
            Telegraph.Mark(owner, "postmaster.post", p, R, wait, sound);
            all.Add(m);
        }
        public static void Clear()
        {
            foreach (var m in all.ToArray()) Destroy(m.gameObject);
        }
        void OnDestroy() => all.Remove(this);
        void Update()
        {
            age += Time.deltaTime*TimeField.Rate(transform.position);
            Vector3 p = transform.position;
            if (age < wait) return;
            Telegraph.Strike(owner, "postmaster.post");
            Fx.Beam(p+Vector3.up*14, p, .3f, .18f, Fx.White, Fx.Coral);
            Fx.Explode(p+Vector3.up*.4f, R, Boom.Fire, false);
            Sfx.Play("shot_cannon", p, .5f, 1.4f, 20, .05f);
            var h = Game.Hero;
            Vector3 d = h.transform.position-p;
            if (h.Alive && d.y < 2.5f && Kit.Flat(d).magnitude < R)
                h.Take(new Hit { Damage = Attacks.Get("postmaster.post").Damage*Postmaster.Force, Dir = Vector3.up, Point = h.Center, Kind = Element.Blast, Push = 7, Attack = Attacks.Get("postmaster.post") });
            Destroy(gameObject);
        }
    }
}
