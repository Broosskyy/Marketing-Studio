using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// A suit of armour with nobody inside. Holds a shield until it breaks, strikes in short honest combinations that one can parry, and when it is beaten
    /// it falls to pieces and puts itself together again, once: unless somebody hits the light between the pieces first.
    /// </summary>
    public sealed class EmptySuit : Foe
    {
        public enum Kind_ { Sword, Axe, Collector }
        enum Act { Stalk, Blow, Bash, Fell, Debt, Rest, Apart, Join }
        /// <summary>One piece while it is loose.</summary>
        struct Loose { public Vector3 P, V, Axis; public float Spin, Delay; public Quaternion Q, Q0; public Vector3 P0; }

        static Kind_ next;
        public static EmptySuit Make(Kind_ kind, Vector3 p, float yaw) { next = kind; return Spawn<EmptySuit>(p, yaw); }

        public Kind_ Make_ { get; private set; }
        /// <summary>Lies in pieces and waits for its own hands.</summary>
        public bool Apart => act == Act.Apart || act == Act.Join;
        /// <summary>Has already risen once, or was not given the time to.</summary>
        public bool Risen { get; private set; }
        public bool Shielded => shield;
        /// <summary>The cold light of those with nobody inside. The warm one belongs to people.</summary>
        /// <summary>Lighter than what hangs on the walls: it has to stand out under trees.</summary>
        static Material Steel => PilotMats.Of("hm_suitsteel", "#5A6B88", "brushed", .5f, .55f, .55f, "#A9BCDA", 1);
        public static Color Soul => Kit.Hex("#7C6BFF", 2.6f);
        /// <summary>One of many in a battle: does not rise a second time and leaves nothing behind.</summary>
        public bool Common;
        Act act; float t, warn, side = 1, guard, floor, waited, cover; int blow, blows; bool struck;
        Rig rig; List<Garb.Piece> suit; Loose[] loose; Transform weapon, shield, ember; Vector3 line;

        public override bool Humanoid => true;
        public override Vector3 Center => transform.position+Vector3.up*(Apart ? .55f : 1.1f);
        public const float Mend = 3.6f, Joining = .8f;

        protected override void Setup()
        {
            Make_ = next; bool axe = Make_ == Kind_.Axe, debt = Make_ == Kind_.Collector;
            Name = debt ? "The Collector" : axe ? "Empty Axeman" : "Empty Guard"; Pixel = false; Max = debt ? 680 : axe ? 380 : 270; Size = .48f; Height = 1.9f; Pace = debt ? 5 : axe ? 3.6f : 4.3f; Weight = axe || debt ? 2 : 1.5f; Tier = debt ? 3 : 2; Sense = 34;
            M = Kit.Spawn("heroes/base_m1", transform); Harren.Bare(M); rig = Rig.On(M, Gaits.Get("knight").Vary(GetInstanceID() & 15)); rig.Event += OnAnim;
            suit = Garb.Armour(M, debt ? Garb.Iron : Steel, Garb.Brass, Harren.Ember, debt || axe); if (debt) Garb.Cape(M, Garb.Cloth(0), .95f);
            weapon = Garb.Fit(Garb.Arm(axe ? "axe" : "sword", M.Bone("hand_r"), !debt));
            if (!axe) { shield = Garb.Fit(Garb.Arm("kite", M.Bone("fore_l"), !debt)); guard = debt ? 150 : 85; Shield(); }
            weapon.localRotation = Quaternion.Euler(90, 0, 0);
            // The cold edge is the mark of this side, as the warm one is of the village.
            { var e = new Forge(); Garb.Pipe(e, new[] { new Vector3(0, .22f, 0), new Vector3(0, .55f, 0), new Vector3(0, .92f, 0) }, k => .024f-.010f*k, 6, 6); e.Make("edge", weapon, Harren.Ember).localPosition = Vector3.zero; }
            // The pieces belong to the model from here on: hits light them up, the picture of the last moment includes them.
            var own = new List<NxModel.Part>(suit.Count+2); foreach (var p in suit) own.Add(Part(p.R)); own.Add(Part(weapon.GetComponent<Renderer>())); if (shield) own.Add(Part(shield.GetComponent<Renderer>())); M.parts = own.ToArray();
            loose = new Loose[suit.Count]; side = Kit.Chance(.5f) ? 1 : -1; t = Kit.R(-.4f, .4f); if (debt) transform.localScale = Vector3.one*1.14f;
            var f = new Forge(); f.Skin((a, b) => { float w = a*Mathf.PI*2, v = (b-.5f)*Mathf.PI; return new Vector3(Mathf.Sin(w)*Mathf.Cos(v), Mathf.Sin(v), Mathf.Cos(w)*Mathf.Cos(v))*.13f; }, 14, 9, inside: Vector3.zero); ember = f.Make("ember", transform, Harren.Ember); ember.gameObject.SetActive(false);
            rig.Play("guard", 0);
        }
        static NxModel.Part Part(Renderer r) { var n = new string[r.sharedMaterials.Length]; for (int i = 0; i < n.Length; i++) n[i] = "dark"; return new NxModel.Part { renderer = r, slots = n }; }
        /// <summary>The shield hangs on the arm but looks where the suit means it: ahead while it guards, to the side otherwise.</summary>
        void Shield() { Vector3 arm = Vector3.Lerp(rig.ForeL.position, rig.HandL.position, .45f), face = Vector3.Slerp(-transform.right, transform.forward, .15f+.75f*cover); shield.SetPositionAndRotation(arm+face*.075f, Quaternion.LookRotation(face, Vector3.up)); }

        void Enter(Act a) { act = a; t = 0; struck = false; }
        void Done(float rest) { Enter(Act.Rest); warn = rest; rig.Speed = 1; Release(); }

        // ---------------------------------------------------------------- what it wants
        protected override void Think(float dt)
        {
            t += dt; waited += dt; if (aim != null && !(aim is Hero)) { Scuffle(dt); return; }
            switch (act)
            {
                case Act.Stalk: Stalk(dt); break;
                case Act.Blow: Swing(dt, Make_ == Kind_.Axe ? "suit.sweep" : "suit.cut"); break;
                case Act.Bash: Swing(dt, "suit.bash"); break;
                case Act.Fell: Swing(dt, "suit.fell"); break;
                case Act.Debt: Debt(dt); break;
                case Act.Rest: Brake(dt); Face(To, 2, dt); if (t > warn) { Enter(Act.Stalk); waited = Kit.R(0, .5f); if (Kit.Chance(.5f)) side = -side; } break;
                default: Brake(dt); break;
            }
        }
        /// <summary>Against somebody from the line: plain blows without signs, so that every sign on the field is meant for the hero.</summary>
        void Scuffle(float dt)
        {
            if (act != Act.Stalk && act != Act.Apart && act != Act.Join) { Telegraph.Cancel(this); Done(0); act = Act.Stalk; }
            float far = Kit.Flat(To).magnitude; Face(To, 7, dt); if (far > 1.9f) { Walk(To, far > 7 ? 1.1f : .8f, dt, false); return; } Brake(dt); if (waited < 0 || rig.Acting) return; waited = -Kit.R(1.4f, 2.6f); rig.Speed = 1; rig.Do(Make_ == Kind_.Axe ? "heavy_1" : Kit.Chance(.5f) ? "melee_1" : "melee_2", .85f);
        }
        void Stalk(float dt)
        {
            float far = Far, want = Make_ == Kind_.Axe ? 3.4f : 3.8f; Vector3 to = Kit.Flat(To).normalized, round = Quaternion.Euler(0, 90*side, 0)*to;
            if (far > 8) Walk(to*4, far > 14 ? 1.15f : .85f, dt, false); else Walk((round*.8f+to*Mathf.Clamp(far-want, -1, 1))*3, .42f, dt, false);
            Face(To, 6, dt); if (Kit.Chance(dt*.3f)) side = -side;
            if (!grounded || To.y > 3 || waited < .7f) return;
            if (Make_ == Kind_.Collector && far > 5 && far < 12 && Kit.Chance(dt*1.4f) && Token(2.6f)) { Enter(Act.Debt); line = to; warn = Telegraph.Begin(this, "collector.debt", rig.HeadBone); Telegraph.Lane(this, "collector.debt", to, 9, 2.2f, warn); rig.Do("heavy_ready", 1); Sfx.Play("servo_heavy", Center, .6f, .7f); return; }
            if (far > 4.4f) return;
            if (Make_ == Kind_.Axe) { if (Kit.Chance(.45f) && Token(2.4f)) { Enter(Act.Fell); Begin("suit.fell", "fin_gavel"); Telegraph.Mark(this, "suit.fell", Ahead(2.1f), -1, warn, false, true); } else if (Token(3)) { blows = Kit.Chance(.5f) ? 2 : 1; blow = 0; Enter(Act.Blow); Begin("suit.sweep", "heavy_1"); } }
            else if (shield && far < 2.9f && Kit.Chance(.4f) && Token(2)) { Enter(Act.Bash); Begin("suit.bash", "shield_bash"); }
            else if (Token(3.2f)) { blows = Make_ == Kind_.Collector || !shield ? 3 : 2; blow = 0; Enter(Act.Blow); Begin("suit.cut", "melee_1"); }
        }
        Vector3 Ahead(float m) => transform.position+transform.forward*m;
        /// <summary>The arm draws back exactly as long as the sign says; after the blow the motion runs at its own speed again.</summary>
        void Begin(string id, string clip)
        {
            warn = Telegraph.Begin(this, id, weapon); rig.Speed = Mathf.Min(1, Telegraph.Moment(clip, "hit")/warn); rig.Do(clip, 1); struck = false; t = 0;
            Sfx.Play("suit_plate", Center, .45f, Kit.R(.8f, .95f), 6, .1f);
        }
        void Swing(float dt, string id)
        {
            if (!struck) { Face(To, id == "suit.fell" && t > warn-.35f ? 0 : 7, dt); if (id == "suit.fell") Telegraph.Shift(this, id, Ahead(2.1f)); if (Far > 1.9f && t < warn-.1f) Walk(To, id == "suit.fell" ? .25f : .75f, dt, false); else Brake(dt); if (t > warn+.25f) Blow(id); return; }
            Brake(dt); if (t < warn+.26f) return;
            if (act == Act.Blow && ++blow < blows && Far < 4.6f) { Begin(id, Make_ == Kind_.Axe ? "heavy_2" : blow == 1 ? "melee_2" : "melee_3"); return; }
            Done(act == Act.Fell ? 1.25f : .85f);
        }
        void OnAnim(string e)
        {
            if (e == "step_r" || e == "step_l") { if ((Cam.Position-transform.position).sqrMagnitude < 700 && !Apart) Sfx.Play("body_heavy", transform.position, .32f, Kit.R(1.1f, 1.25f), 5, .05f); return; }
            if (e == "swing") { Sfx.Play(Make_ == Kind_.Axe ? "swing_heavy" : "swing", Center, .6f, .9f); return; }
            if (e == "hit" && aim is Defender d) { if (stun <= 0 && (d.transform.position-transform.position).sqrMagnitude < 8) { Vector3 to = Kit.Flat(d.transform.position-transform.position).normalized; d.Take(new Hit { Damage = Make_ == Kind_.Sword ? 13 : 22, Dir = to, Point = d.Center-to*.3f }); } return; }
            if (e != "hit" || struck || stun > 0) return;
            if (act == Act.Blow) Blow(Make_ == Kind_.Axe ? "suit.sweep" : "suit.cut"); else if (act == Act.Bash) Blow("suit.bash"); else if (act == Act.Fell) Blow("suit.fell");
        }
        void Blow(string id)
        {
            struck = true; t = warn; rig.Speed = 1; Telegraph.Strike(this, id);
            if (id == "suit.fell")
            {
                Vector3 p = Ahead(2.1f); if (Kit.Ground(p, out var g, 2, 4)) p = g.point; Fx.Ring(p, Vector3.up, .4f, 3.4f, .45f, Fx.White, Soul, .12f); Fx.Emit(Puff.Dust, p, Vector3.up, .8f, 14, 5, 1, 1.1f, new Color(.62f, .54f, .42f, .6f)); Fx.Emit(Puff.Chip, p, Vector3.up, .7f, 12, 7, .1f, 1, new Color(.4f, .33f, .25f, 1)); Fx.Scorch(p, Vector3.up, 2.2f, Color.black, 9); Cam.Quake(p, .32f, 18); Sfx.Play("hammer_slam", p, .8f, 1.1f, 10);
                if (Game.Hero && Game.Hero.Center.y < p.y+2) Strike(p+Vector3.up*.6f, id); return;
            }
            Strike(Center+transform.forward*(id == "suit.sweep" ? 1.1f : .95f), id);
        }
        void Debt(float dt)
        {
            if (t < warn) { Brake(dt); if (t < warn-.3f) { line = Kit.Flat(To).normalized; Face(line, 8, dt); Telegraph.Aim(this, line); } return; }
            if (!struck) { struck = true; Telegraph.Strike(this, "collector.debt"); rig.Do("melee_3", 1); Sfx.Play("swing_heavy", Center, .9f, .8f); blow = 0; }
            if (t < warn+.42f) { V = new Vector3(line.x*21, V.y, line.z*21); Fx.Emit(Puff.Dust, transform.position, -line, .5f, 1, 3, .8f, .7f, new Color(.6f, .54f, .45f, .5f)); if (blow == 0 && Strike(Center+line*.8f, "collector.debt")) blow = 1; return; }
            Brake(dt); if (t > warn+.75f) Done(1.2f);
        }

        // ---------------------------------------------------------------- what it takes
        public override bool Take(Hit h)
        {
            // The moment of falling apart belongs to the eye: nothing counts until the pieces lie.
            if (act == Act.Join || act == Act.Apart && t < .7f) return false;
            bool front = Vector3.Dot(Kit.Flat(-h.Dir).normalized, transform.forward) > .35f;
            if (shield && front && stun <= 0 && !Apart && (act == Act.Stalk || act == Act.Rest) && h.Kind != Element.Gravity)
            {
                guard -= h.GuardBreak ? 200 : h.Heavy || h.Kind == Element.Shock || h.Kind == Element.Blast ? h.Damage*1.4f : h.Damage*.8f; h.Guard(.15f, true); h.Stagger *= .2f; h.Push *= .3f;
                if (guard <= 0) { h.Broken = true; Halt(1.5f); Unshield(); } else rig.Do("block_hit", 1.2f, true);
            }
            if (Apart) { h.Push = 0; h.Damage *= 1.5f; }
            return base.Take(h);
        }
        void Unshield() { var s = shield; shield = null; Debris.Throw(s, transform.forward*3+Vector3.up*5+Random.insideUnitSphere, 6); Sfx.Play("shield_break", Center, .7f, .8f); Hud.Note("Guard broken"); }
        protected override void Struck(Hit h, Vector3 l)
        {
            if (Apart) { Fx.Emit(Puff.Spark, ember.position, Vector3.up, 1, 8, 6, .05f, .5f, Soul); return; }
            rig.Jolt(h.Dir, Mathf.Clamp(h.Stagger/80+h.Push*.03f, .06f, .9f)); if (h.Stagger < 14 || act == Act.Blow || act == Act.Fell || act == Act.Bash) return;
            rig.Do(Mathf.Abs(l.x) > Mathf.Abs(l.z) ? l.x < 0 ? "reel_right" : "reel_left" : l.z < 0 ? "reel_front" : "reel_back", 1.1f, h.Stagger < 40);
        }
        protected override void Staggered() { rig.Speed = 1; if (!Apart) { rig.Do("reel_front", .8f); Enter(Act.Rest); warn = .5f; } }
        public override void Parried() { rig.Cancel(); base.Parried(); Staggered(); Release(); Sfx.Play("suit_plate", Center, .8f, .7f); }

        /// <summary>The first defeat is only an argument.</summary>
        protected override void Fall(Hit h)
        {
            if (!Risen && !Apart && h.Damage < 9000 && !Common) { Scatter(h); return; }
            base.Fall(h);
        }
        void Scatter(Hit h)
        {
            Risen = true; Health = Max*.26f; Release(); Telegraph.Cancel(this); rig.Cancel(); rig.Speed = 1; V = Vector3.zero; stagger = stun = 0; if (shield) Unshield();
            floor = Kit.Ground(transform.position+Vector3.up*.6f, out var g, .6f, 6) ? g.point.y : transform.position.y;
            for (int i = 0; i < suit.Count; i++)
            {
                var p = suit[i]; Vector3 at = p.T.position; Quaternion q = p.T.rotation; p.T.SetParent(transform.parent, true); Vector3 out_ = Kit.Flat(p.R.bounds.center-Center).normalized;
                loose[i] = new Loose { P = at, Q = q, V = out_*Kit.R(.8f, 2.6f)+Kit.Flat(h.Dir)*Kit.R(.6f, 2.2f)+Vector3.up*Kit.R(1.5f, 4.2f), Axis = Random.onUnitSphere, Spin = Kit.R(120, 420), Delay = Kit.R(0, .35f) };
            }
            Enter(Act.Apart); ember.gameObject.SetActive(true); ember.position = Center; weapon.gameObject.SetActive(false); Sfx.Play("suit_plate", Center, 1, .7f, 10, 0); Sfx.Play("crash", Center, .5f, 1.4f, 10); Fx.Emit(Puff.Dust, transform.position, Vector3.up, .9f, 10, 3, .8f, 1, new Color(.7f, .64f, .54f, .5f));
            if (Game.Profile.Raise("hm_ember")) Hud.Note("It is putting itself together. Hit the light!");
        }
        /// <summary>Pieces fly, roll a little and lie still; later each one finds the way back to its own place.</summary>
        void Pieces(float dt)
        {
            if (act == Act.Apart)
            {
                for (int i = 0; i < suit.Count; i++)
                {
                    ref var l = ref loose[i]; var p = suit[i]; Vector3 mid = p.R.bounds.center; float half = Mathf.Min(p.R.bounds.extents.y, .12f);
                    l.V.y -= 18*dt; if (mid.y-half < floor && l.V.y < 0) { l.V = new Vector3(l.V.x*.4f, l.V.y < -2 ? -l.V.y*.25f : 0, l.V.z*.4f); l.Spin *= .35f; if (l.V.y < .3f && mid.y-half < floor) l.P.y += (floor-(mid.y-half))*Mathf.Min(1, dt*12); }
                    l.P += l.V*dt; var turn = Quaternion.AngleAxis(l.Spin*dt, l.Axis); l.P = mid+l.V*dt+turn*(l.P-l.V*dt-mid); l.Q = turn*l.Q; p.T.SetPositionAndRotation(l.P, l.Q);
                }
                float beat = .85f+.25f*Mathf.Sin(age*(6+t*3)); ember.position = transform.position+Vector3.up*(.55f+.1f*Mathf.Sin(age*2.4f)); ember.localScale = Vector3.one*beat; if (Kit.Chance(dt*14)) Fx.Emit(Puff.Glow, ember.position, Vector3.up, .6f, 1, 1.4f, .14f, .9f, Soul, .2f);
                if (t < Mend) return;
                Enter(Act.Join); for (int i = 0; i < suit.Count; i++) { loose[i].P0 = suit[i].T.position; loose[i].Q0 = suit[i].T.rotation; } Sfx.Play("servo_heavy", Center, .7f, .6f); Fx.Light(Center, Soul, 18, 8, .8f); return;
            }
            bool all = true;
            for (int i = 0; i < suit.Count; i++)
            {
                var p = suit[i]; if (p.T.parent == p.Bone) continue; float k = Mathf.Clamp01((t-loose[i].Delay)/(Joining-.35f)); Vector3 to = p.Bone.TransformPoint(p.P); Quaternion q = p.Bone.rotation*p.Q; float e = Kit.Ease(k);
                p.T.SetPositionAndRotation(Vector3.Lerp(loose[i].P0, to, e)+Vector3.up*.5f*Mathf.Sin(e*Mathf.PI), Quaternion.Slerp(loose[i].Q0, q, e)); if (k < 1) { all = false; continue; }
                p.T.SetParent(p.Bone, false); p.T.localPosition = p.P; p.T.localRotation = p.Q; Fx.Emit(Puff.Spark, p.R.bounds.center, Vector3.up, 1, 3, 3, .04f, .3f, Soul); if (i%4 == 0) Sfx.Play("suit_plate", Center, .5f, Kit.R(.9f, 1.2f), 8, .02f);
            }
            if (!all) return;
            ember.gameObject.SetActive(false); weapon.gameObject.SetActive(true); Health = Max*.42f; Enter(Act.Rest); warn = .5f; Fx.Ring(transform.position, Vector3.up, .4f, 4, .5f, Fx.White, Soul, .1f);
        }

        // ---------------------------------------------------------------- how it moves
        protected override void Motion(float dt)
        {
            if (Apart) { t += Awake && aim != null && stun <= 0 ? 0 : dt; Pieces(dt); rig.Play("guard", .1f); rig.Tick(dt); return; }
            if ((Cam.Position-transform.position).sqrMagnitude > 14400) return;
            Vector3 l = transform.InverseTransformDirection(Kit.Flat(V)); float speed = l.magnitude; bool act_ = stun <= 0;
            if (lifted > 0 || !grounded && stun > 0) rig.Play("lifted", .15f); else if (speed > .3f) rig.Go(l, true); else rig.Play(!Awake ? "guard" : Make_ == Kind_.Axe ? "heavy_ready" : "melee_ready", .25f);
            rig.Hold(act_ && Awake && !rig.Acting ? shield ? "shield_hold" : Make_ == Kind_.Axe ? "heavy_ready" : "melee_ready" : null, 1, .18f); rig.LocalVelocity = l; rig.Tick(dt); if (!shield) return;
            cover = Mathf.MoveTowards(cover, Awake && act_ && (act == Act.Stalk || act == Act.Bash || act == Act.Rest) ? 1 : 0, dt*4); Shield();
        }
        protected override void Arrive() { Fx.Emit(Puff.Glow, Center, Vector3.up, .8f, 12, 2, .16f, 1, Soul, .5f); }
        protected override void Alert() => Sfx.Play("suit_plate", Center, .8f, .7f);

        protected override void Drops() { if (!Common || Kit.Chance(.12f)) base.Drops(); }
        protected override bool Collapse(Hit h)
        {
            Fx.Emit(Puff.Glow, Center, Vector3.up, .5f, 26, 3.4f, .2f, 2, Soul, .4f); Fx.Light(Center, Soul, 16, 9, .5f); Sfx.Play("crash", Center, .6f, 1.2f, 12); Sfx.Play("suit_plate", Center, .9f, .6f, 9, 0);
            // The large pieces stay for a moment, the small ones go out with the light.
            foreach (var p in suit) if (p.T.name == "helmet" || p.T.name == "breast" || p.T.name == "greave" || p.T.name == "bracer") Debris.Throw(p.T, Kit.Flat(p.T.position-Center)*2+h.Dir*Kit.R(1, 3.5f)+Vector3.up*Kit.R(2, 5), 7, 3); else if (p.T.parent != p.Bone) Destroy(p.T.gameObject);
            if (weapon && weapon.gameObject.activeSelf) Debris.Throw(weapon, h.Dir*2+Vector3.up*4, 7, 2); return true;
        }
        void OnDisable() { if (suit != null) foreach (var p in suit) if (p.T && Apart && p.T.parent != p.Bone && !p.T.GetComponent<Rigidbody>()) Destroy(p.T.gameObject); }
    }
}
