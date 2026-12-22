using System;
using System.Collections.Generic;
using System.Linq;

namespace Nexus
{
    /// <summary>Everything the campaign writes to disk. Part of <see cref="SaveData"/>.</summary>
    [Serializable]
    public class CampaignSave
    {
        /// <summary>0 means the save is older than the campaign and still has to be migrated.</summary>
        public int version;
        /// <summary>"mission/step" of the last checkpoint, empty when no main mission is under way.</summary>
        public string resume = "";
        public List<string> started = new List<string>();
        public List<string> done = new List<string>();
        /// <summary>Things the player did, for example "ch3.quiet". The part before the dot names the mission group.</summary>
        public List<string> deeds = new List<string>();
        public List<Pair> choices = new List<Pair>();
        public List<Num> best = new List<Num>();
        /// <summary>History for the quest log, oldest first: "mission/step".</summary>
        public List<string> log = new List<string>();
    }

    /// <summary>What a level of difficulty means in numbers. Read with <see cref="Of"/> and the value from the settings.</summary>
    public sealed class Challenge
    {
        public string Name;
        public float EnemyDamage = 1;
        public float EnemyHealth = 1;
        /// <summary>How fast guards notice Juno.</summary>
        public float Detection = 1;
        /// <summary>Top speed factor of whoever is being chased.</summary>
        public float Chase = 1;
        /// <summary>Metres after which a chase is lost.</summary>
        public float Leash = 190;
        /// <summary>Tempo of the falling blocks.</summary>
        public float BlockPace = 1;
        /// <summary>How many enemies may attack at the same moment.</summary>
        public int Attackers = 4;
        /// <summary>Factor on mission rewards.</summary>
        public float Pay = 1;

        public static readonly Challenge[] All =
        {
            new Challenge { Name = "Story", EnemyDamage = .55f, EnemyHealth = .75f, Detection = .6f, Chase = .9f, Leash = 240, BlockPace = .75f, Attackers = 3 },
            new Challenge { Name = "Normal" },
            new Challenge { Name = "Hard", EnemyDamage = 1.45f, EnemyHealth = 1.2f, Detection = 1.35f, Chase = 1.06f, Leash = 170, BlockPace = 1.2f, Attackers = 5, Pay = 1.15f },
            new Challenge { Name = "Fold", EnemyDamage = 2, EnemyHealth = 1.45f, Detection = 1.7f, Chase = 1.12f, Leash = 150, BlockPace = 1.4f, Attackers = 6, Pay = 1.35f },
        };
        public static Challenge Of(int level) => All[Math.Max(0, Math.Min(All.Length-1, level))];
    }

    /// <summary>One thing to do. Several objectives of a step can be open at the same time.</summary>
    public sealed class Objective
    {
        public string Id, Text, Event, Anchor;
        public int Need = 1;
        public bool Optional;
        public Objective(string id, string text, string ev, string anchor = null, int need = 1, bool optional = false)
        {
            Id = id;
            Text = text;
            Event = ev;
            Anchor = anchor;
            Need = need;
            Optional = optional;
        }
    }

    /// <summary>One part of a mission. Done when every objective that is not optional is done.</summary>
    public sealed class MissionStep
    {
        public string Id, Title;
        /// <summary>One sentence for the quest log, written once the step is done.</summary>
        public string Log;
        /// <summary>Failing later brings the player back to the start of this step.</summary>
        public bool Check;
        public Objective[] Goals = new Objective[0];
        public Func<Campaign, bool> If;
        public int Xp;
    }

    /// <summary>A goal that lasts for the whole mission and can be lost on the way.</summary>
    public sealed class Bonus
    {
        public string Id, Text;
        public int Credits = 150;
    }

    /// <summary>A chapter of the campaign (Chapter is 1 to 6) or a side quest (Chapter is 0).</summary>
    public sealed class Mission
    {
        /// <summary>Id is also the prefix of all choices and deeds that belong to the mission.</summary>
        public string Id, Title, Place, Summary, Needs, Start;
        public int Chapter, Credits, Xp;
        public string[] Items = new string[0];
        public Bonus[] Extras = new Bonus[0];
        public MissionStep[] Steps = new MissionStep[0];
        public int IndexOf(string step) => Math.Max(0, Array.FindIndex(Steps, s => s.Id == step));
    }

    public enum MissionState { Locked, Open, Running, Done }
    public enum BonusState { Open, Done, Failed }

    /// <summary>A line of the quest log.</summary>
    public struct LogEntry
    {
        public Mission Mission;
        public MissionState State;
        /// <summary>Sentences about what happened, oldest first.</summary>
        public List<string> History;
        /// <summary>Objectives that are open now, only for the running mission.</summary>
        public List<string> Open;
    }

    /// <summary>A choice the player made, as text for the summary screens.</summary>
    public struct ChoiceEntry { public string Id, Question, Answer; }

    /// <summary>One attempt at a mission: current step, counters, checkpoints, failure and retry. No engine types.</summary>
    public sealed class MissionRun
    {
        public readonly Mission Mission;
        readonly Campaign state;
        readonly Dictionary<string, int> counts = new Dictionary<string, int>();
        readonly Dictionary<string, BonusState> extras = new Dictionary<string, BonusState>();
        int savedStep;
        Dictionary<string, int> savedCounts = new Dictionary<string, int>();
        Dictionary<string, BonusState> savedExtras = new Dictionary<string, BonusState>();

        public int Index { get; private set; } = -1;
        public int Retries { get; private set; }
        public string Failure { get; private set; }
        public bool Failed => Failure != null;
        public bool Finished { get; private set; }
        public int CheckIndex => savedStep;
        public MissionStep Step => !Finished && Index >= 0 && Index < Mission.Steps.Length ? Mission.Steps[Index] : null;

        public event Action<MissionStep> Entered, Left;
        public event Action<Objective> Progress;
        public event Action<string> Lost;
        public event Action Completed, Checked;

        public MissionRun(Mission mission, Campaign campaign)
        {
            Mission = mission;
            state = campaign;
            foreach (var b in mission.Extras) extras[b.Id] = BonusState.Open;
        }

        public void Begin(string step = null)
        {
            int at = step == null ? 0 : Mission.IndexOf(step);
            savedStep = at;
            Enter(at);
        }

        void Enter(int at)
        {
            while (at < Mission.Steps.Length && Mission.Steps[at].If != null && !Mission.Steps[at].If(state)) at++;
            if (at >= Mission.Steps.Length)
            {
                Finished = true;
                Completed?.Invoke();
                return;
            }
            Index = at;
            foreach (var g in Mission.Steps[at].Goals) if (!counts.ContainsKey(g.Id)) counts[g.Id] = 0;
            if (Mission.Steps[at].Check) Save();
            Entered?.Invoke(Mission.Steps[at]);
        }

        /// <summary>Remember this moment, including half-finished objectives.</summary>
        public void Save()
        {
            savedStep = Index;
            savedCounts = new Dictionary<string, int>(counts);
            savedExtras = new Dictionary<string, BonusState>(extras);
            Checked?.Invoke();
        }

        public int Count(string goal) => counts.TryGetValue(goal, out int n) ? n : 0;
        public bool Done(Objective o) => Count(o.Id) >= o.Need;
        public bool Done(string goal)
        {
            foreach (var s in Mission.Steps)
                foreach (var g in s.Goals)
                    if (g.Id == goal) return Done(g);
            return false;
        }

        /// <summary>Something happened. Returns true when it counted.</summary>
        public bool Report(string ev, int n = 1)
        {
            if (Finished || Failed || Step == null || n <= 0) return false;
            var step = Step;
            bool hit = false;
            foreach (var g in step.Goals)
            {
                if (g.Event != ev || Done(g)) continue;
                counts[g.Id] = Math.Min(g.Need, Count(g.Id)+n);
                hit = true;
                Progress?.Invoke(g);
            }
            if (hit && Step == step && step.Goals.All(g => g.Optional || Done(g))) Next();
            return hit;
        }

        /// <summary>Leave the current step whatever its objectives say. Used by scenes that end in several ways.</summary>
        public void Next()
        {
            if (Finished || Failed || Step == null) return;
            var s = Step;
            Left?.Invoke(s);
            Enter(Index+1);
        }

        public BonusState Extra(string id) => extras.TryGetValue(id, out var g) ? g : BonusState.Open;
        public void Extra(string id, bool ok)
        {
            if (!extras.ContainsKey(id) || extras[id] != BonusState.Open) return;
            extras[id] = ok ? BonusState.Done : BonusState.Failed;
        }
        /// <summary>Goals that were never lost count as reached at the end.</summary>
        public void CloseExtras()
        {
            foreach (var id in extras.Keys.ToList()) if (extras[id] == BonusState.Open) extras[id] = BonusState.Done;
        }

        public void Fail(string why)
        {
            if (Finished || Failed) return;
            Failure = why;
            Lost?.Invoke(why);
        }

        /// <summary>Back to the last checkpoint with the counters of that moment.</summary>
        public void Retry()
        {
            Failure = null;
            Retries++;
            counts.Clear();
            foreach (var c in savedCounts) counts[c.Key] = c.Value;
            foreach (var e in savedExtras) extras[e.Key] = e.Value;
            Finished = false;
            Enter(savedStep);
        }
    }

    /// <summary>Persistent story state on top of a profile: finished missions, choices, deeds, relations, log, replay.</summary>
    public sealed class Campaign
    {
        public const int Version = 1;
        /// <summary>Flag that allows the energy form.</summary>
        public const string Ascend = "ascend_unlocked";
        /// <summary>Flag for the token that fell out of the parcel.</summary>
        public const string SeamKey = "seam_key";

        public readonly Profile P;
        public event Action Changed;
        CampaignSave before;
        CampaignSave D => P.Data.campaign;

        public Campaign(Profile profile) => P = profile;

        /// <summary>Repairs missing lists and brings saves from before the campaign up to date. Called by the profile.</summary>
        public static void Migrate(SaveData d)
        {
            var c = d.campaign = d.campaign ?? new CampaignSave();
            d.flags = d.flags ?? new List<string>();
            c.resume = c.resume ?? "";
            c.started = c.started ?? new List<string>();
            c.done = c.done ?? new List<string>();
            c.deeds = c.deeds ?? new List<string>();
            c.choices = c.choices ?? new List<Pair>();
            c.best = c.best ?? new List<Num>();
            c.log = c.log ?? new List<string>();
            c.choices.RemoveAll(x => x == null || string.IsNullOrEmpty(x.k));
            if (c.version >= Version) return;
            c.version = Version;
            if (!d.flags.Contains("opening_done")) return;
            // The first version of the game had no campaign: chapter one is done and nothing the player had is taken away.
            if (!c.done.Contains("ch1")) c.done.Add("ch1");
            foreach (var f in new[] { Ascend, SeamKey }) if (!d.flags.Contains(f)) d.flags.Add(f);
        }

        // ---- state of missions
        public bool Done(string id) => D.done.Contains(id);
        public bool Running(string id) => D.resume.StartsWith(id+"/", StringComparison.Ordinal);
        public string Resume => D.resume;
        public MissionState State(Mission m)
        {
            if (Running(m.Id)) return MissionState.Running;
            if (Done(m.Id)) return MissionState.Done;
            return m.Needs == null || Done(m.Needs) ? MissionState.Open : MissionState.Locked;
        }
        /// <summary>The first chapter that is not done, or null after the last.</summary>
        public Mission Next => CampaignScript.Chapters.FirstOrDefault(m => !Done(m.Id));
        public bool Replaying { get; private set; }

        /// <summary>Begin or repeat a mission. A repeat forgets the choices of that mission, but keeps a copy until it is finished.</summary>
        public void Start(Mission m, bool resume)
        {
            Replaying = Done(m.Id);
            before = Replaying ? Copy(D) : null;
            if (!resume) Forget(m.Id);
            if (!D.started.Contains(m.Id)) D.started.Add(m.Id);
            D.resume = m.Id+"/"+m.Steps[0].Id;
            Changed?.Invoke();
        }

        void Forget(string id)
        {
            D.deeds.RemoveAll(x => x.StartsWith(id+".", StringComparison.Ordinal));
            D.choices.RemoveAll(x => x.k.StartsWith(id+".", StringComparison.Ordinal));
            D.log.RemoveAll(x => x.StartsWith(id+"/", StringComparison.Ordinal));
        }

        public void Checkpoint(Mission m, MissionStep s) => D.resume = m.Id+"/"+s.Id;

        public void Note(Mission m, MissionStep s)
        {
            string e = m.Id+"/"+s.Id;
            if (s.Log != null && !D.log.Contains(e)) D.log.Add(e);
        }

        /// <summary>Counts a mission as done without playing or paying it, for a skipped opening.</summary>
        public void Pass(string id)
        {
            if (!Done(id)) D.done.Add(id);
            if (Running(id)) D.resume = "";
            P.Raise(SeamKey);
            Changed?.Invoke();
        }

        /// <summary>Leave without finishing. A repeat is undone completely.</summary>
        public void Abandon()
        {
            if (before != null) P.Data.campaign = before;
            else D.resume = "";
            before = null;
            Replaying = false;
            Changed?.Invoke();
        }

        /// <summary>Store the result and pay. A repeat pays a quarter.</summary>
        public Reward Finish(MissionRun run, Challenge c, float seconds)
        {
            var m = run.Mission;
            run.CloseExtras();
            bool first = !Done(m.Id);
            float k = (first ? 1 : .25f)*c.Pay;
            var r = new Reward { Credits = (int)(m.Credits*k), Xp = (int)(m.Xp*k), First = first, Seconds = seconds, Retries = run.Retries };
            foreach (var b in m.Extras)
            {
                if (run.Extra(b.Id) != BonusState.Done) continue;
                r.Extras.Add(b);
                r.Credits += (int)(b.Credits*k);
                if (!Deed(m.Id+"."+b.Id)) D.deeds.Add(m.Id+"."+b.Id);
            }
            if (first) D.done.Add(m.Id);
            D.resume = "";
            before = null;
            Replaying = false;
            var t = D.best.Find(x => x.k == m.Id);
            if (t == null) D.best.Add(new Num { k = m.Id, v = seconds });
            else t.v = Math.Min(t.v, seconds);
            P.Earn(r.Credits);
            P.Learn(r.Xp);
            if (first) foreach (var i in m.Items) P.Add(i);
            Changed?.Invoke();
            return r;
        }
        public float Best(string id) => D.best.Find(x => x.k == id)?.v ?? 0;

        // ---- choices, deeds, relations
        public string Choice(string id) => D.choices.Find(x => x.k == id)?.v;
        public bool Chose(string id, string option) => Choice(id) == option;
        public void Choose(string id, string option)
        {
            var c = D.choices.Find(x => x.k == id);
            if (c == null) D.choices.Add(new Pair { k = id, v = option });
            else c.v = option;
            Changed?.Invoke();
        }
        public bool Deed(string id) => D.deeds.Contains(id);
        public void Do(string id)
        {
            if (Deed(id)) return;
            D.deeds.Add(id);
            Changed?.Invoke();
        }

        /// <summary>
        /// Standing with "ondra", "teo" or "rook", usually between -4 and 6. It is added up from choices and deeds every time,
        /// so repeating a chapter can never collect it twice.
        /// </summary>
        public int Relation(string who)
        {
            int n = 0;
            foreach (var e in CampaignScript.Effects)
                if (e.Who == who && (e.Option == null ? Deed(e.Id) : Chose(e.Id, e.Option))) n += e.By;
            return n;
        }
        public bool Friend(string who) => Relation(who) >= 2;
        public string Standing(string who)
        {
            int n = Relation(who);
            return n >= 4 ? "Would lie to a judge for you" : n >= 2 ? "Trusts you" : n <= -2 ? "Keeps a careful distance" : n < 0 ? "Has not forgotten" : "Has not decided yet";
        }

        public List<ChoiceEntry> Choices()
        {
            var l = new List<ChoiceEntry>();
            foreach (var c in D.choices)
            {
                var q = CampaignTalks.Question(c.k);
                var o = q?.Options.FirstOrDefault(x => x.Id == c.v);
                if (q != null && q.Label != null) l.Add(new ChoiceEntry { Id = c.k, Question = q.Label, Answer = o?.Text ?? "Nothing" });
            }
            return l;
        }

        /// <summary>Quest log: the running mission first, then open ones, then the history.</summary>
        public List<LogEntry> Log(MissionRun run)
        {
            var l = new List<LogEntry>();
            foreach (var m in CampaignScript.All)
            {
                var s = run != null && run.Mission == m ? MissionState.Running : State(m);
                if (s == MissionState.Locked) continue;
                var e = new LogEntry { Mission = m, State = s, History = new List<string>(), Open = new List<string>() };
                foreach (var step in m.Steps) if (step.Log != null && D.log.Contains(m.Id+"/"+step.Id)) e.History.Add(step.Log);
                if (run != null && run.Mission == m && run.Step != null)
                    foreach (var g in run.Step.Goals) if (!run.Done(g)) e.Open.Add(g.Text);
                l.Add(e);
            }
            return l.OrderBy(e => e.State == MissionState.Running ? 0 : e.State == MissionState.Open ? 1 : 2).ToList();
        }

        static CampaignSave Copy(CampaignSave c) => new CampaignSave
        {
            version = c.version, resume = "", started = new List<string>(c.started), done = new List<string>(c.done), deeds = new List<string>(c.deeds),
            choices = c.choices.Select(p => new Pair { k = p.k, v = p.v }).ToList(), best = c.best.Select(p => new Num { k = p.k, v = p.v }).ToList(), log = new List<string>(c.log),
        };
    }

    /// <summary>What a finished mission paid.</summary>
    public sealed class Reward
    {
        public int Credits, Xp, Retries;
        public float Seconds;
        public bool First;
        public readonly List<Bonus> Extras = new List<Bonus>();
    }
}
