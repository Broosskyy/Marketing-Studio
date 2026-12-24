using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Things that happen in the city while nobody has a mission: someone needs help, a drone flies off with a parcel, a small tear opens.
    /// Only one at a time, never during a mission, a race, the arcade or a job, and gone when Juno walks away.
    /// </summary>
    public sealed class CityEvents : MonoBehaviour
    {
        public static CityEvents I;
        public enum Kind { Rescue, Pursuit, Rift }
        public static Kind? Now { get; private set; }
        /// <summary>Number of events solved in this session.</summary>
        public static int Solved { get; private set; }
        public static Vector3 At { get; private set; }

        Transform stage;
        readonly List<Foe> foes = new List<Foe>();
        readonly System.Random rng = new System.Random();
        float wait = 70;
        float t;
        int turn;
        Mark mark;
        Actor citizen;
        Hornet thief;
        /// <summary>The drone with the parcel while a pursuit is on, for tests.</summary>
        public Foe Thief => thief;
        Vector3 heading;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset()
        {
            I = null;
            Now = null;
            Solved = 0;
        }
        public static void Create(Transform root)
        {
            I = new GameObject("City events").AddComponent<CityEvents>();
            I.transform.SetParent(root, false);
            Now = null;
        }

        /// <summary>Free roam on foot or in the air, nothing else going on.</summary>
        static bool Quiet
        {
            get
            {
                var h = Game.Hero;
                if (Director.Busy || !Activities.I.Opened || Activities.I.Fighting || Conversation.Active || Cam.Directing) return false;
                if (Race.I.Active || Arcade.I.Playing || Parkour.I.Active || VoxelZone.Inside || Showroom.Inside || Mawgrid.Now) return false;
                return h && !h.Dead && Mathf.Abs(h.transform.position.x) < 260 && Mathf.Abs(h.transform.position.z) < 260;
            }
        }

        void Update()
        {
            if (Game.State != Mode.Play || Time.deltaTime <= 0) return;
            if (Now == null)
            {
                if (!Quiet) return;
                wait -= Time.deltaTime;
                if (wait > 0) return;
                wait = 20;
                Begin((Kind)(turn%3));
                return;
            }
            if (!Quiet)
            {
                End(false, null);
                return;
            }
            Tick(Time.deltaTime);
        }

        /// <summary>Starts an event near Juno. Returns false when there is no room or something else is running.</summary>
        public bool Begin(Kind k)
        {
            if (Now != null || !Quiet) return false;
            Vector3 h = Game.Hero.transform.position;
            Vector3? spot = null;
            for (int i = 0; i < 24 && spot == null; i++)
            {
                Vector3 p = h+Quaternion.Euler(0, (float)rng.NextDouble()*360, 0)*Vector3.forward*(55+(float)rng.NextDouble()*60);
                p.y = 0;
                if (Mathf.Abs(p.x) > 230 || Mathf.Abs(p.z) > 230 || !Kit.Ground(p, out var g, 1.5f, 3)) continue;
                if (Physics.CheckSphere(g.point+Vector3.up*3, 2.2f, L.Sight, QueryTriggerInteraction.Ignore)) continue;
                spot = g.point;
            }
            if (spot == null) return false;
            turn++;
            At = spot.Value;
            Now = k;
            t = 0;
            stage = Kit.Child(transform, "event");
            string name = k == Kind.Rescue ? Loc.T("Cry for help") : k == Kind.Pursuit ? Loc.T("Stolen parcel") : Loc.T("Small tear");
            mark = Mark.Add("event", name, k == Kind.Rescue ? "hand" : k == Kind.Pursuit ? "run" : "rift", At, new Color(1, .6f, .5f));
            if (k == Kind.Rescue)
            {
                citizen = Actor.Make("Citizen", At, 0, stage);
                citizen.Pose = "sit";
                for (int i = 0; i < 3; i++) Add(Foe.Spawn<Skitter>(Around(i*120, 4), i*120+180));
                Radio.Play(CampaignTalks.Get("ev_rescue"));
            }
            else if (k == Kind.Pursuit)
            {
                thief = Foe.Spawn<Hornet>(At+Vector3.up*14, 0);
                Add(thief);
                thief.enabled = false;
                thief.Health = thief.Max = 160*Director.Level.EnemyHealth;
                var c = Kit.Spawn("city/crate", thief.transform);
                foreach (var x in c.GetComponentsInChildren<Collider>()) Destroy(x);
                c.transform.localPosition = Vector3.down*.9f;
                c.transform.localScale = Vector3.one*.4f;
                mark.T = thief.transform;
                heading = Kit.Flat(At-h).normalized;
                Radio.Play(CampaignTalks.Get("ev_chase"));
            }
            else
            {
                Anomaly.Grow(At, 16, 10);
                var q = Fx.Surface(Kit.Child(stage, "tear", At+Vector3.up*5), Fx.Quad, 7, Fx.Magenta, Fx.Violet, Vector4.one, .5f);
                q.transform.localScale = Vector3.one*5;
                q.gameObject.AddComponent<Facing>();
                for (int i = 0; i < 4; i++) Add(Foe.Spawn<Skitter>(Around(i*90, 5), i*90));
                Add(Foe.Spawn<Kite>(At+Vector3.up*9, 0));
                Radio.Play(CampaignTalks.Get("ev_rift"));
            }
            return true;
        }
        Vector3 Around(float a, float r)
        {
            Vector3 p = At+Quaternion.Euler(0, a, 0)*Vector3.forward*r;
            return Kit.Ground(p, out var g, 2, 4) ? g.point : At;
        }
        void Add(Foe f)
        {
            f.transform.SetParent(stage, true);
            f.Home = At;
            f.Leash = 40;
            foes.Add(f);
        }

        void Tick(float dt)
        {
            t += dt;
            foes.RemoveAll(f => !f || !f.Alive);
            float d = (Game.Hero.Center-(thief ? thief.Center : At)).magnitude;
            if (foes.Count == 0)
            {
                End(true, Now == Kind.Rescue ? "ev_rescue_done" : Now == Kind.Pursuit ? "ev_chase_done" : "ev_rift_done");
                return;
            }
            if (Now == Kind.Pursuit && thief) Flee(dt, d);
            if (d > 260 || t > 150) End(false, Now == Kind.Pursuit ? "ev_chase_lost" : null);
        }
        /// <summary>The thief keeps to the open sky and bends away from Juno. It is slower than flight with boost.</summary>
        void Flee(float dt, float d)
        {
            Vector3 p = thief.transform.position, h = Game.Hero.Center;
            Vector3 away = Kit.Flat(p-h).normalized;
            if (new Vector2(p.x, p.z).magnitude > 210) heading = Vector3.Lerp(heading, Kit.Flat(-p).normalized, dt*2);
            else if (d < 40) heading = Vector3.Lerp(heading, Vector3.Lerp(heading, away, .5f), dt);
            if (Physics.Raycast(p, heading, 24, L.Solid, QueryTriggerInteraction.Ignore)) heading = Quaternion.Euler(0, 110*dt, 0)*heading;
            heading = Kit.Flat(heading).normalized;
            float y = Mathf.Max(14+6*Mathf.Sin(t*.6f), p.y-6*dt);
            Vector3 q = p+heading*(d < 60 ? 23 : 15)*dt;
            q.y = Mathf.MoveTowards(p.y, y, 6*dt);
            thief.transform.SetPositionAndRotation(q, Kit.Damp(thief.transform.rotation, Quaternion.LookRotation(heading), 4, dt));
        }

        void End(bool won, string talk)
        {
            var k = Now;
            Now = null;
            wait = 120+(float)rng.NextDouble()*90;
            Mark.All.Remove(mark);
            if (k == Kind.Rift) Anomaly.Shrink(12);
            foreach (var f in foes) if (f) Destroy(f.gameObject);
            foes.Clear();
            thief = null;
            if (talk != null) Radio.Play(CampaignTalks.Get(talk));
            if (won)
            {
                Solved++;
                int pay = k == Kind.Rift ? 90 : 70;
                Game.Profile.Earn(pay);
                Game.Profile.Learn(35);
                Hud.Note(Loc.F("Done: +{0} credits", Loc.N(pay)));
                if (citizen)
                {
                    citizen.Pose = "idle";
                    citizen.Act("cheer", 0);
                }
            }
            Destroy(stage.gameObject, won ? 8 : 0);
            citizen = null;
        }
    }

    /// <summary>What the choices left behind in the city: people in new places, a mailbox, a cake.</summary>
    public sealed class Aftermath : MonoBehaviour
    {
        static Aftermath me;
        readonly Dictionary<string, Actor> people = new Dictionary<string, Actor>();
        readonly Dictionary<string, Use> uses = new Dictionary<string, Use>();
        readonly Dictionary<string, string> state = new Dictionary<string, string>();
        Transform stage;
        bool hidden;
        float t;

        public static void Create(Transform root)
        {
            me = new GameObject("Aftermath").AddComponent<Aftermath>();
            me.transform.SetParent(root, false);
            me.stage = Kit.Child(me.transform, "people");
        }
        /// <summary>The permanent person at a place, for a scene that needs them. Ondra always stands at the dispatch table.</summary>
        public static Actor Borrow(string who)
        {
            if (who == "Ondra") return Activities.I.Ondra;
            return me.people.TryGetValue(who, out var a) ? a : null;
        }
        /// <summary>Takes everybody but Ondra off stage while a scene uses them itself.</summary>
        public static void Hide(bool on)
        {
            me.hidden = on;
            me.Refresh();
        }
        /// <summary>Who is out in the city right now, for tests.</summary>
        public static bool Present(string who) => me.people.TryGetValue(who, out var a) && a;

        void Update()
        {
            t -= Time.deltaTime;
            if (t > 0 || Game.State != Mode.Play) return;
            t = 1;
            Refresh();
        }

        void Refresh()
        {
            var c = Director.C;
            bool open = Activities.I.Opened && !hidden && Director.Run == null;
            bool teo = open && c.Done("ch2");
            Set("Teo", teo, c.Chose("ch2.fate", "watch") && !c.Done("ch6") ? "rook_post" : "teo_spot", c.Chose("ch2.fate", "watch") ? Loc.T("The milk here is good. That's the only thing. How are you?") : Loc.T("I'm sorting screws. Ondra says it's a probation period. I say it's paradise."));
            Set("Rook", open && c.Done("ch3"), "rook_post", c.Chose("ch3.ledger", "burn") ? Loc.T("I am still looking for that ledger, Varr. I am looking in your direction.") : c.Friend("rook") ? Loc.T("Four warrants, one coffee. Best week of the year.") : Loc.T("Mind the speed limit. I say that to birds as well."));
            Set("Marisol", open && c.Done("ch3"), "docker_spot", c.Deed("ch3.quiet") ? Loc.T("Nobody noticed a thing. I tell everybody anyway.") : Loc.T("My ears are still ringing. Worth it."));
            Set("Vane", open && c.Done("ch6") && c.Chose("ch6.vane", "work"), "vane_spot", Loc.T("Round fourteen. Somebody gave me cake. I did not know where to file it."));
            Set("Nine", open && c.Done("sq4"), "sq4_nine", c.Chose("sq4.nine", "job") ? Loc.T("FORTY-ONE PARCELS. FORTY-ONE. I CHECKED. TWICE.") : Loc.T("CIRCLE FOUR HUNDRED. STILL. NO PURPOSE. WONDERFUL."));
            Set("Nela", open && c.Done("sq1"), "sq1_nela", Loc.T("Another letter! He has bought a boat. He gets seasick."));
            Set("Basri", open && c.Done("sq2"), "sq2_basri", Loc.T("Sit down. Eat. Then save the world."));
            Set("Wim", open && c.Done("sq3"), "sq3_wim", c.Chose("sq3.ila", "keep") ? Loc.T("Please don't lean on the left side.") : Loc.T("Seventy thousand today, some schoolgirl. Ila would be getting nervous."));
        }
        void Set(string who, bool on, string place, string line)
        {
            string want = on ? place+"|"+line : null;
            state.TryGetValue(who, out var have);
            if (want == have) return;
            state[who] = want;
            if (people.TryGetValue(who, out var old) && old) Destroy(old.gameObject);
            people.Remove(who);
            if (uses.TryGetValue(who, out var u)) u.Remove();
            uses.Remove(who);
            if (!on) return;
            Vector3 p = Places.Free(Places.Spot(place), 4);
            var a = people[who] = Actor.Make(who, p, Places.Yaw(place), stage);
            uses[who] = Use.Add(p+Vector3.up, 2.6f, Loc.F("Talk to {0}", Cast.Name(who)), () =>
            {
                a.Look(Game.Hero.transform.position);
                float s = Reading.Seconds(line);
                a.Act("talk", s);
                a.gameObject.SendMessage("Speak", s, SendMessageOptions.DontRequireReceiver);
                Hud.Say(Cast.Name(who), line, s);
            }, () => !Director.Busy);
        }
    }
}
