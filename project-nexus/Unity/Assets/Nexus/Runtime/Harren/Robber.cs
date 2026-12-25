using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// People of the road in Harrenmark. They see, hear, search and give up like everybody on the shared skeleton; they only fight with what a village has:
    /// a club, an old sword, a jar of bees. Their leaders have a name, manners of their own and end the fight on their knees, not in the grass.
    /// </summary>
    public sealed class Robber : Human
    {
        public enum Trade { Club, Sword, Jar, Leader }
        /// <summary>Leader of a camp: name, body, clothes, weapon, what they shout when it starts and when it ends.</summary>
        public sealed class Boss { public string Name, Garb, Arm, Start, End; public char Body; }
        public static readonly Boss[] Bosses =
        {
            new Boss { Name = "Kasimir the Polite", Body = 'd', Garb = "tabard:5 cape:0 belt hat:0", Arm = "sword", Start = "Forgive the inconvenience. This will hurt.", End = "I yield! With my compliments to your sword arm." },
            new Boss { Name = "Big Ilse", Body = 'e', Garb = "leather belt hooddown:0 cape:4", Arm = "club", Start = "Everyone behind me! No, further behind me!", End = "Fine! FINE! I never liked this camp anyway." },
            new Boss { Name = "The Toll-Free Duke", Body = 'b', Garb = "robe:5 cape:2 belt kettle", Arm = "axe", Start = "You stand on my road. I found it first.", End = "Take the road. It is full of holes in any case." },
        };
        static Trade next; static Boss nextBoss; static int seed;
        public static Robber Make(Trade t, Vector3 p, float yaw, Boss boss = null) { next = t; nextBoss = boss; seed++; return Spawn<Robber>(p, yaw); }

        public Trade Craft { get; private set; }
        public Boss Who { get; private set; }
        char body; Transform arm; float t, warn, side = 1, rest; int state, blow, blows; bool struck; string id; Vector3 goal; static float said;
        protected override string Body => "heroes/citizen_"+body;
        protected override string Spare => "heroes/citizen_b";
        protected override string Weapon => null;
        protected override string Way => Craft == Trade.Leader ? "heavy" : body == 'a' || body == 'c' ? "swift" : "human";
        protected override string Carries => Heavy ? "heavy_ready" : "melee_ready";
        protected override float Range => 34;
        public override string Call => Who != null ? Who.Name : "Robber";
        bool Heavy => Who != null && Who.Arm != "sword";
        static readonly string[] clothes = { "leather belt hood:6", "robe:4 belt collar:6", "tabard:6 belt hood:4", "cape:3 belt cap:4", "leather collar:3 hat:4", "hood:3 belt cape:6" };

        protected override void Setup()
        {
            Craft = next; Who = Craft == Trade.Leader ? nextBoss ?? Bosses[0] : null; body = Who != null ? Who.Body : (char)('a'+seed*3%8);
            Person(Who != null ? Who.Name : Craft == Trade.Jar ? "Beekeeper" : "Robber", Who != null ? 460 : Craft == Trade.Sword ? 150 : 120, Who != null ? 4.6f : 5.2f);
            Persona.Recolour(M, seed*7+3); Harren.Wear(M, Who != null ? Who.Garb : clothes[seed%clothes.Length]);
            if (Who != null) { M.transform.localScale = Vector3.one*1.1f; Weight = 2.2f; Tier = 3; Size = .52f; } else Tier = Craft == Trade.Sword ? 2 : 1;
            string what = Who != null ? Who.Arm : Craft == Trade.Sword ? "sword" : Craft == Trade.Club ? "club" : null; var hand = M.Bone("hand_r");
            arm = what != null ? Garb.Fit(Garb.Arm(what, hand, false)) : Jar(hand); if (what != null) arm.localRotation = Quaternion.Euler(90, 0, 0); if (what == "club" && Who != null) arm.localScale = Vector3.one*1.5f;
            side = Kit.Chance(.5f) ? 1 : -1;
        }
        static Material Clay => PilotMats.Of("hm_clay", "#A5623C", "limestone", .3f, 0, .3f, "#D09A6C", .4f);
        public static Transform Jar(Transform on)
        {
            var f = new Forge(); f.Turn(b => new Vector2(b < .12f ? Mathf.Lerp(.05f, .075f, b/.12f) : b < .75f ? .075f+.035f*Mathf.Sin((b-.12f)/.63f*Mathf.PI) : .06f, Mathf.Lerp(-.1f, .12f, b)), 16, 12); f.Slot = 1; f.At(new Vector3(0, .125f, 0)).Turn(b => new Vector2(.072f*Mathf.Cos(b*1.5f), .025f*Mathf.Sin(b*1.5f)), 14, 4);
            var j = f.Make("jar", on, Clay, Garb.Cloth(7)); j.localPosition = new Vector3(0, -.05f, .06f); return j;
        }

        // ---------------------------------------------------------------- what they say
        static readonly string[] noticed = { "Company! Somebody with shoes worth taking!", "Halt! This is a robbery! Mostly!", "There! The one who glows!" }, doubt = { "Was that a fox?", "Did you hear that? No? Then I didn't either.", "If that is you, Hannes, it is not funny." },
            lost = { "Where did they go? They were very visible.", "Gone. We say we chased them off." }, calm = { "Nothing. Back to the soup.", "The wind. A tall wind." }, down = { "One of us is down! Who has the good club now?", "Hey! That was my cousin!" }, done = { "Enough! I have a mother!", "I give up! I wasn't even here!" };
        protected override void Say(string line)
        {
            if (Time.time < said) return; said = Time.time+3.5f; string[] of = Mood == GuardMood.Surrender ? done : Mood == GuardMood.Fight ? noticed : Mood == GuardMood.Suspicious ? doubt : line.StartsWith("Man") || line.StartsWith("We lost") ? down : line.StartsWith("Nothing") ? calm : lost;
            string s = Who != null && Mood == GuardMood.Fight ? Who.Start : Who != null && Mood == GuardMood.Surrender ? Who.End : of[Random.Range(0, of.Length)]; Squad?.Say(Call, s);
        }

        // ---------------------------------------------------------------- how they fight
        protected override void Begin() { state = 0; t = Kit.R(-.6f, 0); goal = transform.position; }
        protected override void Combat_(float dt)
        {
            t += dt; Spot = transform.position; if (aim == null) return;
            switch (state) { case 0: Close(dt); break; case 1: Swing(dt); break; case 2: Throw(dt); break; default: Brake(dt); Face(To, 3, dt); if (t > rest) { state = 0; t = 0; if (Kit.Chance(.5f)) side = -side; } break; }
        }
        void Close(float dt)
        {
            Face(To, 7, dt); float far = Far; Vector3 to = Kit.Flat(To).normalized, round = Quaternion.Euler(0, 90*side, 0)*to; if (Kit.Chance(dt*.4f)) side = -side;
            if (Craft == Trade.Jar)
            {
                if (far < 7) Walk(-to*3+round, .9f, dt, false); else if (far > 17) Go(aim.Center, 1, dt); else Walk(round*3, .45f, dt, false);
                if (t > 1.7f && far < 21 && Eyes && Token(2.2f)) { state = 2; t = 0; struck = false; id = "robber.jar"; warn = Telegraph.Begin(this, id, arm); rig.Speed = Telegraph.Moment("throw", "release")/warn; rig.Do("throw", 1); }
                return;
            }
            float near = Who != null ? 3.2f : 2.6f; if (far > 6) Go(aim.Center, 1.1f, dt); else Walk((round*.7f+to*Mathf.Clamp(far-near, -1, 1))*3, .55f, dt, false);
            if (t < .8f || To.y > 3 || !grounded) return;
            if (Who != null && far < 5.5f && Kit.Chance(.35f) && Token(2.6f)) { Wind("leader.slam", "fin_gavel"); Telegraph.Mark(this, id, transform.position+transform.forward*2, -1, warn, false, true); }
            else if (far < near+1.1f && Token(3)) { blows = Who != null ? 3 : Craft == Trade.Sword ? 2 : 1; blow = 0; Wind(Who != null ? "leader.swing" : "robber.hit", Heavy ? "heavy_1" : "melee_1"); }
            else t = .4f;
        }
        void Wind(string attack, string clip) { id = attack; state = 1; t = 0; struck = false; warn = Telegraph.Begin(this, id, arm); rig.Speed = Mathf.Min(1, Telegraph.Moment(clip, "hit")/warn); rig.Do(clip, 1); }
        void Swing(float dt)
        {
            if (!struck) { Face(To, id == "leader.slam" && t > warn-.35f ? 0 : 7, dt); if (id == "leader.slam") Telegraph.Shift(this, id, transform.position+transform.forward*2); if (Far > 1.7f && t < warn-.08f) Walk(To, id == "leader.slam" ? .2f : .8f, dt, false); else Brake(dt); if (t > warn+.25f) Land(); return; }
            Brake(dt); if (t < warn+.28f) return;
            if (id != "leader.slam" && ++blow < blows && Far < 4.2f) { Wind(id, (Heavy ? "heavy_" : "melee_")+(blow+1)); return; }
            Rest(Who != null ? 1 : .8f);
        }
        void Land()
        {
            struck = true; t = warn; rig.Speed = 1; Telegraph.Strike(this, id); Sfx.Play(Who != null ? "swing_heavy" : "swing", Center, .6f);
            if (id != "leader.slam") { Strike(Center+transform.forward*1.05f, id); return; }
            Vector3 p = transform.position+transform.forward*2; Fx.Ring(p, Vector3.up, .5f, 5, .5f, Fx.White, Fx.Amber, .12f); Fx.Emit(Puff.Dust, p, Vector3.up, .8f, 16, 6, 1.1f, 1.1f, new Color(.62f, .54f, .42f, .6f)); Cam.Quake(p, .4f, 22); Sfx.Play("hammer_slam", p, .9f, .95f, 12); if (Game.Hero.Center.y < p.y+2) Strike(p+Vector3.up*.6f, id);
        }
        void Throw(float dt)
        {
            Brake(dt); Face(To, 7, dt); if (!struck) { if (t > warn+.2f) Release_(); return; } if (t > warn+.6f) { arm.gameObject.SetActive(true); Rest(1.3f); }
        }
        void Release_()
        {
            struck = true; t = warn; rig.Speed = 1; var d = Attacks.Get("robber.jar"); arm.gameObject.SetActive(false); Vector3 from = arm.position, to = Lead(from, d.Speed); float time = Mathf.Max(.55f, to.magnitude/d.Speed);
            var b = Bolt.Shoot(from, Vector3.up, d.Damage*Settings.EnemyDamage, false, Fx.Amber*.4f, Fx.Amber*.2f, .3f); b.Gravity = 14; b.V = to/time+Vector3.up*7*time; b.Blast = d.Radius; b.Radius = .2f; b.Attack = d; b.Life = time+.6f; Jar(b.transform).localScale = Vector3.one*1.3f;
            Telegraph.Strike(this, "robber.jar"); Telegraph.Mark(this, "robber.jar", from+to, -1, time, false); Bees.Send(from+to, time); Sfx.Play("swing", Center, .7f, 1.2f);
        }
        void Rest(float s) { state = 3; t = 0; rest = s; rig.Speed = 1; Release(); }
        protected override void OnAnim(string e) { base.OnAnim(e); if (struck || stun > 0) return; if (e == "hit" && state == 1) Land(); else if (e == "release" && state == 2) Release_(); }
        protected override void Finish() { rig.Speed = 1; if (state != 0) { state = 3; t = 0; rest = .5f; } struck = true; if (arm && !arm.gameObject.activeSelf) arm.gameObject.SetActive(true); }
        public override void Parried() { rig.Cancel(); base.Parried(); Finish(); Release(); }
        protected override string Stance() => Mood == GuardMood.Fight ? Heavy ? "heavy_ready" : "melee_ready" : null;
        protected override void Carry(float dt) { if (arm && Mood == GuardMood.Surrender) { Debris.Throw(arm, transform.forward*2+Vector3.up*3, 8, 2); arm = null; } }

        /// <summary>A leader knows when it is over, and says so for everybody.</summary>
        public override bool Take(Hit h)
        {
            bool hit = base.Take(h);
            if (hit && Alive && Who != null && Health < Max*.2f && Mood == GuardMood.Fight) { var all = Squad?.Members.ToArray(); Yield(); if (all != null) foreach (var m in all) if (m && m != this) m.Yield(); }
            return hit;
        }
        protected override bool Collapse(Hit h) { if (arm) Debris.Throw(arm, h.Dir*2+Vector3.up*3, 7, 2); return base.Collapse(h); }
    }

    /// <summary>What was in the jar. Follows for a while, slower than anybody runs, and loses interest in water, in smoke and in people who fly.</summary>
    public sealed class Bees : MonoBehaviour
    {
        float wait, age, bite; int left; const float Span = 4.2f, Speed = 3.1f;
        public static void Send(Vector3 at, float wait) { if (Kit.Ground(at, out var g, 2, 8)) at = g.point; var b = new GameObject("bees").AddComponent<Bees>(); b.transform.position = at+Vector3.up; b.wait = wait; b.left = Attacks.Get("robber.bees").Count; }
        void Update()
        {
            float dt = Time.deltaTime; if ((wait -= dt) > 0) return; var h = Game.Hero; if (age == 0) { Sfx.Play("glass_break", transform.position, .6f, .7f, 8); if (Game.Profile.Raise("hm_bees")) Hud.Say("Halcyon", Loc.T("Those are bees. That man threw bees."), 3); }
            age += dt; if (age > Span || !h || h.Dead) { Destroy(gameObject); return; }
            Vector3 d = h.Center-transform.position; bool near = d.magnitude < 14 && !h.Flying; if (near) transform.position += d.normalized*Mathf.Min(Speed*dt, d.magnitude);
            Fx.Emit(Puff.Chip, transform.position+Random.insideUnitSphere*.9f, Random.onUnitSphere, 1, 2, 2.4f, .045f, .5f, Kit.Chance(.5f) ? new Color(.95f, .7f, .15f, 1) : new Color(.12f, .09f, .05f, 1), .8f);
            if ((bite -= dt) > 0 || age < .7f || left <= 0 || d.magnitude > 1.5f) return; bite = .5f; left--; var a = Attacks.Get("robber.bees"); h.Take(new Hit { Damage = a.Damage*Settings.EnemyDamage, Dir = d.normalized, Point = h.Center, Kind = Element.Kinetic, Attack = a });
        }
    }
}
