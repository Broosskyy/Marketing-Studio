using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Runs the campaign: starts missions, shows objectives, handles failure and retry, pays rewards and keeps the save file up to date.
    /// The UI reads <see cref="Chapters"/>, <see cref="Log"/> and <see cref="Choices"/> and calls <see cref="Play"/>, <see cref="Retry"/> and <see cref="Abandon"/>.
    /// </summary>
    public sealed class Director : MonoBehaviour
    {
        /// <summary>One row of the chapter list.</summary>
        public struct Entry
        {
            public Mission Mission;
            public MissionState State;
            /// <summary>Best time in seconds, 0 when never finished.</summary>
            public float Best;
            /// <summary>Ids of the bonus goals reached so far.</summary>
            public List<string> Extras;
        }

        public static Director I;
        static Campaign campaign;
        /// <summary>Raised when a mission, a step, a choice or a relation changes.</summary>
        public static event Action Changed;
        public static MissionRun Run { get; private set; }
        public static MissionScene Scene { get; private set; }

        float started;
        float failT;
        bool retrying;
        bool ending;
        string shown;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset()
        {
            I = null;
            campaign = null;
            Run = null;
            Scene = null;
            Changed = null;
        }

        public static void Create(Transform root)
        {
            I = new GameObject("Director").AddComponent<Director>();
            I.transform.SetParent(root, false);
            Run = null;
            Scene = null;
            Radio.Create(I.transform);
            Conversation.Create(I.transform);
            Aftermath.Create(I.transform);
            CityEvents.Create(I.transform);
        }

        // ---- for the UI and other areas
        public static Campaign C
        {
            get
            {
                if (campaign != null && campaign.P == Game.Profile) return campaign;
                campaign = new Campaign(Game.Profile);
                campaign.Changed += () => Changed?.Invoke();
                return campaign;
            }
        }
        /// <summary>Numbers of the chosen difficulty for combat, guards, chases and falling blocks.</summary>
        public static Challenge Level => Challenge.Of(Settings.Difficulty);
        /// <summary>The Fold difficulty opens after act one.</summary>
        public static bool FoldOpen => C.Done("ch6");
        /// <summary>True while a chapter or side quest is under way, including the opening.</summary>
        public static bool Busy => Run != null || Story.I && Story.I.Running;
        public static List<Entry> Chapters() => List(CampaignScript.Chapters);
        public static List<Entry> SideQuests() => List(CampaignScript.Side);
        static List<Entry> List(Mission[] all) => all.Select(m => new Entry
        {
            Mission = m, State = Run != null && Run.Mission == m ? MissionState.Running : C.State(m), Best = C.Best(m.Id),
            Extras = m.Extras.Where(b => C.Deed(m.Id+"."+b.Id)).Select(b => b.Id).ToList(),
        }).ToList();
        public static List<LogEntry> Log() => C.Log(Run);
        public static List<ChoiceEntry> Choices() => C.Choices();

        /// <summary>Starts a chapter or side quest, or repeats a finished one. Returns false when it is locked or something else is running.</summary>
        public static bool Play(string id)
        {
            var m = CampaignScript.Get(id);
            if (m == null || Busy || C.State(m) == MissionState.Locked) return false;
            I.Begin(m, null);
            return true;
        }
        /// <summary>Continues where the save file stopped.</summary>
        public static bool Resume()
        {
            var at = C.Resume.Split('/');
            var m = at.Length == 2 ? CampaignScript.Get(at[0]) : null;
            if (m == null || m.Id == "ch1" || Busy) return false;
            I.Begin(m, at[1]);
            return true;
        }
        /// <summary>Back to the last checkpoint.</summary>
        public static void Retry()
        {
            if (Run != null && !I.retrying && Scene) I.StartCoroutine(I.Again());
        }
        /// <summary>Leaves the running mission. A repeated chapter keeps its old result.</summary>
        public static void Abandon()
        {
            if (Run == null || I.ending) return;
            I.Drop();
            C.Abandon();
            Game.Hero.Teleport(World.On("plaza_center")+new Vector3(0, 0, 30), 180);
            Hud.Note(Loc.T("Mission left. You can start it again at any time"));
        }
        public static void Report(string ev, int n) => Run?.Report(ev, n);
        /// <summary>Where the objective marker points, or null.</summary>
        public static Vector3? Goal
        {
            get
            {
                if (Run == null) return I ? I.NextStart() : null;
                if (Run.Step == null || !Scene || Run.Failed) return null;
                foreach (var g in Run.Step.Goals)
                {
                    if (Run.Done(g) || g.Optional || g.Anchor == null) continue;
                    var p = Scene.Spot(g.Anchor);
                    if (p.HasValue) return p;
                }
                return null;
            }
        }

        // ---- running a mission
        void Begin(Mission m, string step)
        {
            if (m.Id == "ch1")
            {
                Game.Hero.Change(Form.Civilian, true);
                Game.Hero.Teleport(Game.Deck(), 180);
                Story.I.Opening();
                return;
            }
            if (Vehicle.Now) Vehicle.Now.Exit();
            C.Start(m, step != null);
            Run = new MissionRun(m, C);
            Run.Entered += Entered;
            Run.Left += s =>
            {
                C.Note(m, s);
                if (s.Xp > 0) Game.Profile.Learn(s.Xp);
                Sfx.Ui("ui_objective", .7f);
                Scene.Leave(s);
            };
            Run.Progress += g =>
            {
                if (!Run.Done(g)) Sfx.Ui("ui_click", .6f);
                Show();
            };
            Run.Checked += () =>
            {
                C.Checkpoint(m, Run.Step);
                Game.Save();
            };
            Run.Lost += why =>
            {
                failT = 0;
                Hud.Banner(Loc.T("NOT LIKE THIS"), why);
                Sfx.Ui("arc_lose", .5f);
            };
            Run.Completed += () => StartCoroutine(Finish());
            Scene = MissionScene.For(m.Id, transform);
            Scene.Run = Run;
            Scene.Fresh = true;
            started = Time.time;
            ending = false;
            Hud.Banner(m.Chapter > 0 ? Loc.F("CHAPTER {0}", m.Chapter) : Loc.T("SIDE STORY"), Loc.T(m.Title));
            Run.Begin(step);
            Changed?.Invoke();
        }

        /// <summary>The opening is told by <see cref="Story"/>. It only borrows the result handling.</summary>
        public static Reward Opened(bool unbroken, float seconds)
        {
            var m = CampaignScript.Get("ch1");
            C.Start(m, false);
            var r = new MissionRun(m, C);
            r.Begin();
            r.Extra("unbroken", unbroken);
            C.Note(m, m.Steps[0]);
            r.Report("ch1.opening");
            return C.Finish(r, Level, seconds);
        }

        void Entered(MissionStep s)
        {
            Scene.StepTime = 0;
            Show();
            Scene.Enter(s);
            Scene.Fresh = false;
            Changed?.Invoke();
        }

        /// <summary>Objective text for the HUD: one line per open objective.</summary>
        public static string Lines()
        {
            if (Run?.Step == null) return "";
            var l = new List<string>();
            foreach (var g in Run.Step.Goals)
            {
                if (Run.Done(g)) continue;
                string s = Loc.T(g.Text);
                if (g.Need > 1) s += $"  {Run.Count(g.Id)}/{g.Need}";
                if (g.Optional) s += "  ("+Loc.T("optional")+")";
                l.Add(s);
            }
            return string.Join("\n", l);
        }
        void Show()
        {
            if (Run?.Step == null) return;
            Hud.Objective(Loc.T(Run.Step.Title), Lines());
            shown = null;
        }

        void Update()
        {
            if (Game.State != Mode.Play || !Game.Hero) return;
            if (Run == null)
            {
                Offer();
                return;
            }
            if (!Scene || Run.Finished) return;
            float dt = Time.deltaTime;
            if (Run.Failed)
            {
                failT += dt;
                if (failT > 2.2f && !retrying && !Game.Hero.Dead) StartCoroutine(Again());
                return;
            }
            if (Game.Hero.Dead)
            {
                Run.Fail(Loc.T("Back to the last checkpoint"));
                return;
            }
            if (dt <= 0 || retrying) return;
            Scene.StepTime += dt;
            Scene.Tick(dt);
        }

        IEnumerator Again()
        {
            retrying = true;
            bool dark = false;
            Conversation.Cancel();
            Radio.Silence();
            Hud.Fade(() => dark = true);
            while (!dark) yield return null;
            Scene.Clean();
            if (Vehicle.Now) Vehicle.Now.Exit();
            Game.Hero.Heal(9999);
            Game.Hero.Invulnerable = 2;
            Scene.Fresh = true;
            retrying = false;
            Run.Retry();
            Hud.Note(Loc.T("Checkpoint"));
        }

        IEnumerator Finish()
        {
            ending = true;
            var run = Run;
            var m = run.Mission;
            var scene = Scene;
            Hud.Objective(null, null);
            Hud.Help("");
            Game.Status = null;
            yield return null;
            bool fold = FoldOpen;
            var r = C.Finish(run, Level, Time.time-started);
            scene.Done();
            yield return new WaitForSeconds(.4f);
            Run = null;
            Scene = null;
            Destroy(scene.gameObject);
            Radio.Silence();
            Game.Save();
            Game.Music();
            Sfx.Ui("stinger_victory", .8f);
            Hud.Summary(Loc.T(m.Title).ToUpper(), Rows(m, r), scene.Closing());
            if (FoldOpen && !fold) Hud.Note(Loc.T("New difficulty: Fold. Choose it in the settings."));
            ending = false;
            Changed?.Invoke();
        }

        /// <summary>Lines of the result screen: time, retries, bonus goals, choices and pay.</summary>
        public static (string, string)[] Rows(Mission m, Reward r)
        {
            var l = new List<(string, string)> { (Loc.T("Time"), RaceClock.Format(r.Seconds)) };
            if (r.Retries > 0) l.Add((Loc.T("New attempts"), r.Retries.ToString()));
            foreach (var b in m.Extras) l.Add((Loc.T(b.Text), r.Extras.Contains(b) ? Loc.T("Achieved") : Loc.T("Not this time")));
            foreach (var c in C.Choices()) if (c.Id.StartsWith(m.Id+".", StringComparison.Ordinal)) l.Add((Loc.T(c.Question), Short(Loc.T(c.Answer))));
            l.Add((Loc.T("Pay"), Loc.F("{0} credits, {1} XP", Loc.N(r.Credits), Loc.N(r.Xp))));
            return l.ToArray();
        }
        static string Short(string s) => s.Length < 46 ? s : s.Substring(0, s.LastIndexOf(' ', 44))+" …";

        /// <summary>Ends the mission without a result.</summary>
        void Drop()
        {
            StopAllCoroutines();
            retrying = false;
            Conversation.Cancel();
            Radio.Silence();
            if (Scene)
            {
                Scene.Clean();
                Destroy(Scene.gameObject);
            }
            if (Vehicle.Now) Vehicle.Now.Exit();
            Scene = null;
            Run = null;
            shown = null;
            Game.Status = null;
            Hud.Objective(null, null);
            Hud.Help("");
            Game.Music();
        }

        // ---- between missions
        readonly List<Offered> offers = new List<Offered>();
        sealed class Offered
        {
            public Mission M;
            public Use U;
            public Mark K;
            public GameObject Beam;
            public Vector3 P;
        }
        Vector3? NextStart()
        {
            if (Story.I.Running || Activities.I.HasJob || !Activities.I.Opened) return null;
            foreach (var o in offers) if (o.M.Chapter > 0) return o.P+Vector3.up;
            return null;
        }

        void Offer()
        {
            bool open = Activities.I.Opened && !Story.I.Running;
            for (int i = offers.Count-1; i >= 0; i--)
            {
                if (open && C.State(offers[i].M) == MissionState.Open) continue;
                Withdraw(offers[i]);
                offers.RemoveAt(i);
            }
            if (!open) return;
            foreach (var m in CampaignScript.All)
            {
                if (C.State(m) != MissionState.Open || offers.Any(o => o.M == m)) continue;
                Vector3 p = Places.Spot(m.Start);
                var o = new Offered { M = m, P = p };
                Color c = m.Chapter > 0 ? new Color(1, .75f, .3f) : new Color(.45f, .9f, .85f);
                o.K = Mark.Add("mission_"+m.Id, Loc.T(m.Title), m.Chapter > 0 ? "goal" : "letter", p, c);
                string label = m.Chapter > 0 ? Loc.F("Chapter {0}: {1}", m.Chapter, Loc.T(m.Title)) : Loc.T(m.Title);
                o.U = Use.Add(p+Vector3.up, 3.2f, label, () => Play(m.Id), () => !Busy);
                o.Beam = new GameObject("offer");
                o.Beam.transform.SetParent(transform, false);
                o.Beam.transform.position = p;
                var b = Fx.Surface(o.Beam.transform, Fx.Cross, 5, c*.5f, c*.25f, new Vector4(1, 0, 0, 0), .4f);
                b.transform.localRotation = Quaternion.Euler(-90, 0, 0);
                b.transform.localScale = new Vector3(.6f, .6f, 12);
                offers.Add(o);
            }
            if (Harren.Inside) { shown = null; return; }      // over there the country has its own goals
            if (Activities.I.HasJob || C.Next == null) return;
            string s = C.Next.Id;
            if (shown == s) return;
            shown = s;
            Hud.Objective(Loc.F("Chapter {0}: {1}", C.Next.Chapter, Loc.T(C.Next.Title)), Loc.T(C.Next.Place));
        }
        void Withdraw(Offered o)
        {
            o.U.Remove();
            Mark.All.Remove(o.K);
            Destroy(o.Beam);
        }
        /// <summary>Hides the starting points while a mission runs.</summary>
        void LateUpdate()
        {
            bool hide = Busy;
            foreach (var o in offers)
            {
                if (o.Beam && o.Beam.activeSelf == hide) o.Beam.SetActive(!hide);
                o.K.Show = () => !Busy;
            }
        }
    }

    /// <summary>The playable part of a mission. One subclass per chapter; everything it creates through these helpers disappears with <see cref="Clean"/>.</summary>
    public abstract class MissionScene : MonoBehaviour
    {
        public MissionRun Run;
        /// <summary>True when the step starts from a save, a retry or the beginning: the scene has to put Juno and the props in place.</summary>
        public bool Fresh;
        public float StepTime;
        protected Hero Hero => Game.Hero;
        protected Campaign C => Director.C;
        protected Challenge Level => Director.Level;
        protected Transform Stage { get; private set; }
        readonly List<Use> uses = new List<Use>();
        readonly List<Mark> marks = new List<Mark>();
        protected readonly Dictionary<string, Func<Vector3?>> Spots = new Dictionary<string, Func<Vector3?>>();
        protected readonly Dictionary<string, Actor> People = new Dictionary<string, Actor>();

        public static MissionScene For(string id, Transform root)
        {
            var go = new GameObject("Mission "+id);
            go.transform.SetParent(root, false);
            MissionScene s;
            switch (id)
            {
                case "ch2": s = go.AddComponent<ReturnAddress>(); break;
                case "ch3": s = go.AddComponent<Customs>(); break;
                case "ch4": s = go.AddComponent<Undercroft>(); break;
                case "ch5": s = go.AddComponent<FallingBlocks>(); break;
                case "ch6": s = go.AddComponent<PostRoof>(); break;
                case "sq1": s = go.AddComponent<DeadLetters>(); break;
                case "sq2": s = go.AddComponent<SoupRun>(); break;
                case "sq3": s = go.AddComponent<FirstPlace>(); break;
                default: s = go.AddComponent<UnitNine>(); break;
            }
            s.Stage = Kit.Child(go.transform, "stage");
            return s;
        }

        public abstract void Enter(MissionStep s);
        public virtual void Tick(float dt) { }
        public virtual void Leave(MissionStep s) { }
        /// <summary>Called once the mission is won, before the scene goes away.</summary>
        public virtual void Done() => Clean();
        /// <summary>Text under the result.</summary>
        public virtual string Closing() => "";

        public virtual void Clean()
        {
            StopAllCoroutines();
            foreach (var u in uses) u.Remove();
            uses.Clear();
            foreach (var m in marks) Mark.All.Remove(m);
            marks.Clear();
            Spots.Clear();
            People.Clear();
            Game.Status = null;
            Hud.Help("");
            if (Stage) Destroy(Stage.gameObject);
            Stage = Kit.Child(transform, "stage");
        }

        public Vector3? Spot(string anchor)
        {
            if (Spots.TryGetValue(anchor, out var f)) return f();
            return Places.Known(anchor) ? Places.Spot(anchor)+Vector3.up*1.2f : (Vector3?)null;
        }

        // ---- helpers
        protected bool At(string step) => Run.Step?.Id == step && !Run.Failed;
        protected void Report(string ev, int n = 1) => Run.Report(ev, n);
        protected Use Add(Vector3 p, float r, string label, Action act, Func<bool> when = null, Transform t = null)
        {
            var u = Use.Add(p, r, label, act, when, t);
            uses.Add(u);
            return u;
        }
        protected void Drop(Use u)
        {
            if (u == null) return;
            u.Remove();
            uses.Remove(u);
        }
        protected Mark Sign(string id, string name, string icon, Vector3 p, Color c, Transform follow = null)
        {
            var m = Mark.Add(id, name, icon, p, c);
            m.T = follow;
            marks.Add(m);
            return m;
        }
        protected Actor Person(string who, Vector3 p, float yaw)
        {
            if (People.TryGetValue(who, out var old) && old) Destroy(old.gameObject);
            return People[who] = Actor.Make(who, p, yaw, Stage);
        }
        protected NxModel Prop(string model, Vector3 p, float yaw = 0, float scale = 1, Transform parent = null)
        {
            var m = Kit.Spawn(model, parent ? parent : Stage);
            m.transform.SetPositionAndRotation(p, Quaternion.Euler(0, yaw, 0));
            m.transform.localScale = Vector3.one*scale;
            return m;
        }
        /// <summary>A staged conversation with camera. The people have to be on stage already.</summary>
        protected void Talk(string id, Action then) => Conversation.Play(CampaignTalks.Get(id), People.Values.Where(a => a).ToList(), then);
        /// <summary>Voices over the radio while the game goes on.</summary>
        protected void Call(string id, Action then = null) => Radio.Play(CampaignTalks.Get(id), then);
        protected void Later(float s, Action a) => StartCoroutine(Wait(s, a));
        IEnumerator Wait(float s, Action a)
        {
            yield return new WaitForSeconds(s);
            a();
        }
        /// <summary>Puts Juno somewhere. Only call it for a fresh start.</summary>
        protected void Put(Vector3 p, float yaw, Form form = Form.Suit)
        {
            if (Vehicle.Now) Vehicle.Now.Exit();
            if (Hero.Form != form) Hero.Change(form, true);
            Hero.Teleport(p+Vector3.up*.1f, yaw);
            Hero.Safe = p+Vector3.up*.1f;
        }
        protected float Distance(Vector3 p) => (Hero.transform.position-p).magnitude;
        protected static float Yaw(Vector3 d) => Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg;
        protected void ClearFoes()
        {
            foreach (var f in Foe.All.ToArray()) if (f && f.transform.IsChildOf(Stage)) Destroy(f.gameObject);
        }
        protected T Enemy<T>(Vector3 p, float yaw = 0, bool awake = false) where T : Foe
        {
            var f = Foe.Spawn<T>(p, yaw);
            Own(f, awake);
            return f;
        }
        protected Foe Own(Foe f, bool awake)
        {
            f.transform.SetParent(Stage, true);
            f.Health = f.Max *= Level.EnemyHealth;
            f.Awake = awake;
            if (awake) f.Sense = 250;
            return f;
        }
        protected int Foes => Foe.All.Count(f => f && f.Alive && f.Side == 1 && f.transform.IsChildOf(Stage));
    }
}
