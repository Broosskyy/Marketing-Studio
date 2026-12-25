using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace Nexus
{
    /// <summary>
    /// Training, creative mode and arcade straight from the title. They run on a copy of the profile with everything unlocked,
    /// so nothing earned or spent here reaches the story save. The creative island has a file of its own.
    /// </summary>
    public sealed class FreePlay : MonoBehaviour
    {
        public enum Kind { None, Training, Creative, Arcade, Harren }

        public static FreePlay I;
        public static Kind Now => I ? I.kind : Kind.None;
        /// <summary>Training options.</summary>
        public bool Endless = true, Safe = true, Hostile = true;
        public int Count = 1, Opponent;
        /// <summary>Opponents are asked to stand still.</summary>
        public static bool Calm => I && I.kind == Kind.Training && !I.Hostile;
        /// <summary>Damage dealt in the current exchange, its duration and the best burst of this session.</summary>
        public float Dealt, Span, Best;

        Kind kind;
        Vector3 ring;
        float quiet, again;
        readonly Dictionary<Foe, float> seen = new Dictionary<Foe, float>();
        static readonly List<Foe> gone = new List<Foe>();
        static string IslandPath => Path.Combine(Application.persistentDataPath, Game.Auto ? $"nexus_creative_auto_{Walkthrough.Tag}.txt" : "nexus_creative.txt");

        /// <summary>Everything that can be called into the ring.</summary>
        public static readonly List<(string Name, Action<Vector3, float> Make)> Opponents = new List<(string, Action<Vector3, float>)>
        {
            ("Skitter", (p, y) => Foe.Spawn<Skitter>(p, y)),
            ("Lancer", (p, y) => Foe.Spawn<Lancer>(p, y)),
            ("Kite", (p, y) => Foe.Spawn<Kite>(p+Vector3.up*7, y)),
            ("Brute", (p, y) => Foe.Spawn<Brute>(p, y)),
            ("Trooper", (p, y) => Foe.Spawn<Trooper>(p, y)),
            ("Breacher", (p, y) => Foe.Spawn<Breacher>(p, y)),
            ("Marksman", (p, y) => Foe.Spawn<Marksman>(p, y)),
            ("Engineer", (p, y) => Foe.Spawn<Engineer>(p, y)),
            ("Warden", (p, y) => Foe.Spawn<Warden>(p, y)),
            ("Hornet", (p, y) => Foe.Spawn<Hornet>(p+Vector3.up*5, y)),
            ("Brass hound", (p, y) => Foe.Spawn<BrassHound>(p, y)),
            ("Fold wraith", (p, y) => Foe.Spawn<FoldWraith>(p, y)),
        };

        public static void Begin(Kind kind)
        {
            var g = new GameObject("FreePlay");
            g.transform.SetParent(Game.I.transform, false);
            I = g.AddComponent<FreePlay>();
            I.kind = kind;
            Game.State = Mode.Play;
            Look.Weather = Sky.Clear;
            Game.Preview();
            Story.I.Loose();
            Hud.Fade(I.Arrive);
        }

        void Arrive()
        {
            var h = Game.Hero;
            h.Change(Form.Suit, true);
            if (kind == Kind.Training) Ring(h);
            else if (kind == Kind.Creative) Island();
            else if (kind == Kind.Harren) Harren.Fresh();
            else Hall(h);
        }

        void Ring(Hero h)
        {
            ring = World.On("ruin_ring");
            h.Teleport(ring+new Vector3(0, .1f, -9), 0);
            h.Safe = ring;
            Sfx.Song("explore_base", "explore_top");
            Hud.Banner(Loc.T("TRAINING"), Loc.T("Choose opponents, try every power, nothing is lost"));
            Hud.Open("training", null);
        }

        void Island()
        {
            var p = Game.Profile;
            foreach (var d in Catalog.All) if (d.Slot == Slot.Material) p.Add(d.Id, 9000, true);
            p.Data.voxels = "";
            try
            {
                if (File.Exists(IslandPath)) p.Data.voxels = File.ReadAllText(IslandPath);
            }
            catch (IOException e)
            {
                Debug.LogWarning("Nexus: creative island is not readable ("+e.Message+")");
            }
            VoxelZone.I.Enter();
        }

        void Hall(Hero h)
        {
            h.Teleport(World.On("arcade_door"), World.Yaw("arcade_door")+180);
            Arcade.I.Start_();
        }

        /// <summary>Called by the voxel zone when it saves.</summary>
        public static void KeepIsland(string voxels)
        {
            if (Now != Kind.Creative) return;
            try { File.WriteAllText(IslandPath, voxels); }
            catch (IOException e) { Debug.LogWarning("Nexus: could not save the creative island ("+e.Message+")"); }
        }

        /// <summary>Back to the title. The scene is loaded again, which also drops the copy of the profile.</summary>
        public static void End()
        {
            if (VoxelZone.Inside) VoxelZone.I.Save();
            Rules.Use(Rules.Superhero);
            Hud.Fade(() =>
            {
                Time.timeScale = 1;
                SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex);
            });
        }

        public void Call()
        {
            Clear();
            again = 0;
            for (int i = 0; i < Count; i++)
            {
                float a = (i-(Count-1)*.5f)*.45f;
                Vector3 p = ring+new Vector3(Mathf.Sin(a)*12, 2, Mathf.Cos(a)*12);
                if (Kit.Ground(p, out var hit, 3, 12)) p = hit.point;
                Opponents[Opponent].Make(p, 180+a*Mathf.Rad2Deg);
            }
        }

        public void Clear()
        {
            foreach (var f in Foe.All.ToArray()) if (f) Destroy(f.gameObject);
            Foe.All.Clear();                       // removed on purpose, not defeated
            seen.Clear();
        }

        void Update()
        {
            if (kind != Kind.Training || !Game.Hero) return;
            var h = Game.Hero;
            Game.Dev = Endless;
            Game.God = Safe;
            Measure(Time.deltaTime);
            if (!Hostile)
                foreach (var f in Foe.All)
                {
                    f.Sense = 0;
                    f.Awake = false;
                }
            if (Foe.All.Count == 0 && seen.Count > 0 && (again += Time.deltaTime) > 2) Call();
            if ((h.transform.position-ring).magnitude > 140)
            {
                h.Teleport(ring+Vector3.up*.1f, 0);
                Hud.Note(Loc.T("Training stays near the ring"));
            }
        }

        void Measure(float dt)
        {
            float hit = 0;
            foreach (var f in Foe.All)
            {
                if (seen.TryGetValue(f, out float before) && f.Health < before) hit += before-Mathf.Max(0, f.Health);
                seen[f] = f.Health;
            }
            gone.Clear();
            foreach (var k in seen) if (!k.Key && k.Value > 0) gone.Add(k.Key);
            foreach (var f in gone)
            {
                hit += seen[f];
                seen[f] = 0;
            }
            if (hit > 0)
            {
                if (quiet > 3) { Dealt = 0; Span = 0; }
                quiet = 0;
                Dealt += hit;
            }
            quiet += dt;
            if (quiet < 3) Span += dt;
            float rate = Span > .5f ? Dealt/Span : 0;
            if (Span > 3) Best = Mathf.Max(Best, rate);
            if (Dealt > 0) Hud.Objective(Loc.T("Training"), Loc.F("Damage {0}   per second {1}   best {2}", Dealt.ToString("0"), rate.ToString("0"), Best.ToString("0")));
        }
    }
}
