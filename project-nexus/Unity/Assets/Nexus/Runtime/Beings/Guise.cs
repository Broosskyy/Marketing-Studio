using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// The shape Juno wears when she is no person: what is seen, what the buttons do and what a hit means. The movement stays with Hero, so walls, lifts, edges and
    /// falls behave the same for everybody; numbers come from the body plan and from Roster. The hero calls Fight before and Show after the movement of a frame.
    /// </summary>
    public abstract class Guise
    {
        /// <summary>With a stand it is only a figure in a menu: it breathes on that spot, makes no sound and nothing touches it.</summary>
        public static Guise For(Hero h, string id, Transform stand = null)
        {
            Guise g = id == "beads" ? new BeadsGuise() : id == "orbit" ? new OrbitGuise() : id == "oathknight" ? new KnightGuise() : id == "ember" ? new EmberGuise() : id == "cloud" ? new CloudGuise() : (Guise)null;
            if (g == null) return null;
            g.H = h; g.Stage = stand; g.Def = Roster.Get(id); g.Plan = Bodies.Get(id); g.Space = new GameObject("being_"+id).transform;
            for (int i = 0; i < 3; i++) { var a = g.Def.Skills[i]; g.Skills[i] = new Powers.Skill { Key = "skill"+(i+1), Id = a.Id, Name = a.Name, Icon = a.Icon, Cost = a.Cost, Wait = Mathf.Max(.01f, a.Wait) }; }
            g.Build();
            return g;
        }

        public string Id => Def.Id; public BeingDef Def { get; private set; } public BodyPlan Plan { get; private set; } protected Hero H { get; private set; } public Transform Space { get; private set; }
        public readonly Powers.Skill[] Skills = new Powers.Skill[3];
        /// <summary>The body has switched. Before and after that the shape is only a picture around Juno.</summary>
        public bool On;
        /// <summary>Progress of the change, 0..1, and its direction. At rest 1.</summary>
        public float K; public bool Leaving;
        /// <summary>Metres the camera steps back for something that needs room.</summary>
        public float Farther { get; protected set; }
        protected float Clock, Flash; protected Color Tint; protected bool Hidden { get; private set; }
        /// <summary>0 healthy, 1 nearly beaten. Every shape shows it in its own way.</summary>
        protected float Weak => Stage ? 0 : Mathf.InverseLerp(.42f, .08f, H.Health/Mathf.Max(1, H.MaxHealth));

        // ---- where it is and how it moves, on the stage of the menu as well
        protected Transform Stage { get; private set; } /** What the hero is doing may be asked. */ protected bool Live => !Stage;
        protected Transform Me => Stage ? Stage : H.transform; protected Vector3 Pos => Me.position; protected Vector3 Mid => Stage ? Stage.position+Vector3.up*.9f : H.Center; protected Vector3 Vel => Live ? H.Velocity : Vector3.zero; protected float Fast => Live ? H.Speed : 0; protected bool Firm => !Live || H.Grounded;

        /// <summary>What stands over the bars of the HUD.</summary>
        public virtual string Line => Loc.T(Def.Name);

        // ---- what this body can do
        public virtual bool Flies => false; public virtual bool Climbs => false; public virtual float ClimbSpeed => 5;
        /// <summary>Speed on the ground while something is done.</summary>
        public virtual float Pace => Now == null ? Guarding ? .5f : 1 : .4f;
        /// <summary>How much faster a heavy body gets while it runs straight at an enemy. Without it whoever only fights close by never catches a foe that backs away.</summary>
        /// <summary>Metres the first step of a blow carries it, on top of the reach.</summary>
        public virtual float Leap => 0;
        protected virtual float Hunter => 0; protected float Chase { get; private set; } = 1; float seek; bool hunting;
        void Hunt(float dt)
        {
            if (Hunter <= 0) return; if ((seek -= dt) < 0) { seek = .1f; Vector3 v = Kit.Flat(H.Velocity); var t = Now == null && !Guarding && v.sqrMagnitude > 6 ? Combat.Seek(H.Center, v.normalized, 26, 35) : null; hunting = t != null && Kit.Flat(t.Center-H.Center).magnitude-t.Radius > Def.Chain[0].Reach*.7f; }
            Chase = Mathf.MoveTowards(Chase, hunting ? 1+Hunter : 1, dt*(hunting ? 1.4f : 4));
        }
        /// <summary>The way it wants to look, in degrees, or null when the movement decides.</summary>
        public float? Facing;
        public bool Guarding { get; protected set; } protected float GuardT; public virtual bool Parrying => false;
        /// <summary>Share of a blow that goes through. Front is true when it comes from where the shape looks.</summary>
        public virtual float Through(in Hit h, bool front) => 1;

        // ---- doing something
        public BeingAct Now { get; private set; } protected float T; protected bool Struck_; int step; float chain; Press again;
        /// <summary>Damage dealt and blows landed since the shape was put on, for tests.</summary>
        public float Dealt; public int Landed; public int Acts;
        protected ITarget Prey;

        public virtual void Fight(float dt)
        {
            foreach (var s in Skills) s.Left = Mathf.Max(0, s.Left-dt);
            Hunt(dt); chain -= dt; again.Tick(dt); if (chain <= 0 && Now == null) step = 0;
            bool open = !H.Busy && !Controls.Locked;
            if (Controls.Down("fire") || Controls.Down("melee")) again.Hit(.28f);
            if (Now != null) Go(dt);
            bool guard = open && Now == null && Controls.Held("block"); GuardT = guard ? Guarding ? GuardT+dt : 0 : 0; if (guard && !Guarding) Moved("guard"); Guarding = guard;
            if (Now != null || !open) return;
            for (int i = 0; i < 3; i++) if (Controls.Down(Skills[i].Key) && Pay(i)) { Begin(Def.Skills[i]); return; }
            if (Controls.Down("ultimate")) { if (!Rules.Now.Ultimate) Refuse("No ultimate in this mode"); else if (H.Ult < 1) Refuse(Loc.F("Ultimate at {0}%", (int)(H.Ult*100))); else { if (!Game.Dev) H.Ult = 0; Begin(Def.Ultimate); Hud.Big(Def.Ultimate.Name); return; } }
            if (Guarding) return;
            if (H.Aiming && Def.Far != null) { if (Controls.Held("fire") || again.Waits) { again.Drop(); if (CanCast) Begin(Def.Far); } return; }
            if (again.Waits || Controls.Held("fire") || Controls.Held("melee")) { again.Drop(); var a = Def.Chain[step]; step = (step+1)%Def.Chain.Length; Begin(a); chain = a.Length+.6f; }
        }
        protected virtual bool CanCast => true;
        bool Pay(int i)
        {
            var s = Skills[i]; if (s.Left > 0) { Refuse(null); return false; } if (H.Energy < s.Cost) { Refuse("Energy low"); return false; } if (!Able(Def.Skills[i])) { Refuse("Nothing in reach"); return false; }
            H.Energy -= s.Cost; s.Left = Game.Dev ? .4f : s.Wait*H.Cooldown; return true;
        }
        protected virtual bool Able(BeingAct a) => true;
        protected static void Refuse(string why) { if (why != null) Hud.Note(Loc.T(why)); Sfx.Ui("ui_error", .5f); }
        protected void Begin(BeingAct a) { Now = a; T = 0; Struck_ = false; Acts++; Guarding = false; Prey = null; Start(a); }
        void Go(float dt)
        {
            var a = Now; T += dt*H.Haste; During(a, dt); if (Now != a) return;
            if (!Struck_ && T >= a.Hit) { Struck_ = true; Strike(a); }
            if (Now == a && T >= a.Length) { Now = null; Facing = null; Finish(a, false); }
        }
        /// <summary>A dash, a hard hit or the end of the shape cuts off what is being done.</summary>
        public void Break() { if (Now == null) return; var a = Now; Now = null; Facing = null; Finish(a, true); }
        protected abstract void Start(BeingAct a); protected virtual void During(BeingAct a, float dt) { } protected abstract void Strike(BeingAct a); protected virtual void Finish(BeingAct a, bool broken) { }

        // ---- hitting
        static readonly List<ITarget> found = new List<ITarget>(); /** Whoever the last sweep has hurt. */ protected static readonly List<ITarget> Hits = new List<ITarget>();
        protected Vector3 Ahead => Quaternion.Euler(0, Facing ?? H.transform.eulerAngles.y, 0)*Vector3.forward;
        /// <summary>Turns toward the enemy the player means and says how far away it is. Without one the blow goes where the view goes.</summary>
        protected float Turn(float range)
        {
            Prey = H.Lock != null && H.Lock.Alive ? H.Lock : Combat.Seek(H.Center, Kit.Flat(Cam.Forward).normalized, range, 75) ?? Combat.Seek(H.Center, H.transform.forward, range*.7f, 110);
            Vector3 d = Prey != null ? Kit.Flat(Prey.Center-H.Center) : Kit.Flat(Cam.Forward); if (d.sqrMagnitude > .01f) Facing = Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg; return Prey != null ? Mathf.Max(0, d.magnitude-Prey.Radius) : -1;
        }
        /// <summary>Everybody within the reach and the angle of an act, enemies first, then what stands around.</summary>
        protected int Arc(BeingAct a, Vector3 from, Vector3 way, Element kind, float share = 1, float tip = 0)
        {
            found.Clear(); foreach (var t in Combat.Targets) if (t.Alive && t.Side != 0) { Vector3 d = t.Center-from; float flat = Kit.Flat(d).magnitude-t.Radius; if (flat > a.Reach || Mathf.Abs(d.y) > 2.2f+t.Radius) continue; if (a.Angle < 359 && flat > .3f && Vector3.Angle(Kit.Flat(way), Kit.Flat(d))-Mathf.Atan2(t.Radius, Kit.Flat(d).magnitude)*Mathf.Rad2Deg > a.Angle*.5f) continue; if (Physics.Linecast(from, t.Center, out var w, L.Sight, QueryTriggerInteraction.Ignore) && Combat.Of(w.collider) != t) continue; found.Add(t); }
            int n = 0; Hits.Clear(); foreach (var t in found.ToArray()) { Vector3 d = Kit.Flat(t.Center-from); bool far = tip > 0 && d.magnitude-t.Radius > a.Reach*.62f; if (Hurt(t, a.Damage*share*(far ? 1+tip : 1), a, d.normalized, kind, far)) { n++; Hits.Add(t); } }
            return n;
        }
        /// <summary>What a blow against this one counts for.</summary>
        protected virtual float Worth(ITarget t) => 1;
        protected bool Hurt(ITarget t, float damage, BeingAct a, Vector3 way, Element kind, bool crit = false, float push = 1)
        {
            if (t == null || !t.Alive) return false; way = (way+Vector3.up*(a.Heavy ? .4f : .15f)).normalized; Vector3 p = t.Center-Kit.Flat(way).normalized*t.Radius*.8f;
            damage *= Worth(t); if (!t.Take(new Hit { Damage = damage*H.Power, Stagger = a.Stagger, Point = p, Dir = way, Normal = -way, Kind = kind, Crit = crit, FromHero = true, Push = a.Push*push, Heavy = a.Heavy, GuardBreak = a.Heavy || kind == Element.Impact, From = H, Via = Source.Melee })) return false;
            Dealt += damage*H.Power; Landed++; H.Guns.Hit(t, crit); H.Charge(damage*.6f); return true;
        }

        // ---- being hit, changing, being seen
        /// <summary>A blow has reached the shape. Share of its whole life, 0..1.</summary>
        public virtual void Struck(in Hit h, float share) { Flash = Mathf.Max(Flash, .35f+share*2); }
        public virtual void Parried(in Hit h) { }
        /// <summary>Something the movement does and the shape may answer: jump, again, dash, land, slam, takeoff, guard, climb.</summary>
        public virtual void Moved(string what, float how = 0) { }
        /// <summary>A mark of the change was passed.</summary>
        public virtual void Mark(string name) { }
        public virtual void Down() { Break(); }
        protected abstract void Build(); protected abstract void Move(float dt); protected abstract void Lit(Vector4 state); protected abstract void Visible(bool on);
        bool lit;
        public void Show(float dt)
        {
            Clock += dt; Flash = Mathf.MoveTowards(Flash, 0, dt*6); bool l = Flash > 0; if (l || lit) { lit = l; Lit(new Vector4(1, Mathf.Min(1, Flash)*.4f, 0, 0)); } Move(dt);
        }
        public void Fade(bool f) { if (f == Hidden) return; Hidden = f; Visible(!f); }
        readonly List<Material> own = new List<Material>();
        protected Material Mine(Material m) { var c = new Material(m); own.Add(c); return c; }
        protected void State(Vector4 s) { foreach (var m in own) if (m) m.SetVector(Kit.StateId, s); }
        protected AudioSource Loop(string name) { if (Stage) return null; var s = Sfx.Loop(name, H.transform, 5); s.volume = 0; loops.Add(s); return s; } readonly List<AudioSource> loops = new List<AudioSource>();
        protected static void Drive(AudioSource s, float want, float pitch, float dt) { if (!s) return; s.volume = Mathf.MoveTowards(s.volume, want*Sfx.Effects, dt*5); s.pitch = pitch; if (s.volume < .002f) { if (s.isPlaying) s.Pause(); } else if (!s.isPlaying) s.UnPause(); }
        public virtual void Drop() { foreach (var s in loops) if (s) Object.Destroy(s.gameObject); foreach (var m in own) Object.Destroy(m); own.Clear(); if (Space) Object.Destroy(Space.gameObject); }
    }

    /// <summary>Which beings may be worn, and how they are found. Unlock is what the world calls.</summary>
    public static class Beings
    {
        /// <summary>Raised when one was found, with its id.</summary>
        public static event System.Action<string> Found;
        /// <summary>All of them may be tried: from the Atelier and on the training ground.</summary>
        public static bool Free => Trial || Game.Dev || FreePlay.Now == FreePlay.Kind.Training;
        /// <summary>Taken along from the Atelier: may be worn until the game is left or another save is opened, and is never written into the save.</summary>
        public static bool Trial;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() { Found = null; Trial = false; }

        /// <summary>The world gives a being to the player. True when it is new. Says so on the screen by itself.</summary>
        public static bool Unlock(string id)
        {
            if (!Prototypes.On || !Roster.Unlock(Game.Profile, id)) return false;
            var d = Roster.Get(id); Hud.Banner(Loc.T(d.Name), Loc.T("New form")+"  ·  "+Prototypes.Tag+"  ·  "+Loc.T("hold [suit] to choose")); Sfx.Ui("ui_reward"); Found?.Invoke(id); return true;
        }
        public static bool Has(string id) => Prototypes.On && Roster.Has(id) && (Free || Roster.Owned(Game.Profile, id));
        public static bool Any { get { if (!Prototypes.On || NetPlay.Active) return false; if (Free) return true; foreach (var b in Roster.All) if (Roster.Owned(Game.Profile, b.Id)) return true; return false; } }
        /// <summary>Why not, in the words of the menu, or null when nothing is in the way.</summary>
        public static string Why(string id)
        {
            var h = Game.Hero;
            if (NetPlay.Active) return "Forms stay at home in online games for now";
            if (!Has(id)) return "Not found yet";
            if (!h || h.Dead || h.Riding || Away || !Rules.Now.Forms || !Game.Allow("suit")) return "Not here";
            return null;
        }
        /// <summary>Talks, scenes and places that need Juno herself.</summary>
        public static bool Away => Conversation.Active || Cam.Directing || Showroom.Inside || VoxelZone.Inside || MatterTool.Shaping || NetPlay.Active || !Prototypes.On;
    }
}
