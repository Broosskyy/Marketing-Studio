using System;
using System.Collections;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// The duel with the Postmaster as a complete run: set-up, defeat with a second try, victory with reward. The story starts it with
    /// <see cref="Begin"/>; after that it can be repeated at the roof, or on the plaza as long as the roof is not built.
    /// </summary>
    public sealed class Duel : MonoBehaviour
    {
        public static bool Running { get; private set; }
        public static int Tries { get; private set; }
        /// <summary>Anchor of the arena, a flat place of about 30 m.</summary>
        public static string Anchor => World.Has("post_roof") ? "post_roof" : "boss_spawn";
        static Duel me;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset()
        {
            Running = false;
            Tries = 0;
        }
        /// <summary>Adds the place in the world where the duel can be started or repeated.</summary>
        public static void Place(Transform root)
        {
            Vector3 p = World.On(Anchor)+(Anchor == "post_roof" ? Vector3.zero : Vector3.forward*7);
            Use.Add(p+Vector3.up, 3, Loc.T("Duel: the Postmaster"), () => Begin(World.On(Anchor), World.Yaw(Anchor), null), Free);
            Mark.Add("duel", "Duel: the Postmaster", "skull", p, new Color(1, .42f, .28f), Free);
        }
        /// <summary>Start the fight at a place. Won is called after the last words.</summary>
        public static void Begin(Vector3 at, float yaw, Action won)
        {
            if (Running) return;
            if (!me) me = new GameObject("Duel").AddComponent<Duel>();
            Running = true;
            Tries = 1;
            me.StartCoroutine(me.Run(at, yaw, won));
        }
        /// <summary>Stop without a result, for the story and for tests.</summary>
        public static void Cancel()
        {
            if (!me || !Running) return;
            me.StopAllCoroutines();
            Remove();
            Running = Life.Panic = false;
        }
        static void Remove()
        {
            foreach (var f in Foe.All.ToArray())
                if (f && Postmaster.Now && (f.transform.position-Postmaster.Now.Home).sqrMagnitude < 2500) Destroy(f.gameObject);
            FrankMark.Clear();
            Posting.Clear();
        }
        /// <summary>At the roof only after the story fight, otherwise at any quiet moment.</summary>
        static bool Free()
        {
            if (Running || Director.Busy || !Activities.I || !Activities.I.Opened) return false;
            if (World.Has("post_roof") && !Game.Profile.Flag("postmaster_down")) return false;
            foreach (var f in Foe.All)
                if (f.Awake) return false;
            return true;
        }

        IEnumerator Run(Vector3 at, float yaw, Action won)
        {
            var h = Game.Hero;
            Life.Panic = Anchor != "post_roof";
            Vector3 start = at+Quaternion.Euler(0, yaw, 0)*Vector3.forward*-10;
            while (true)
            {
                h.Safe = start;
                bool over = false;
                var boss = Postmaster.Spawn(at+Quaternion.Euler(0, yaw, 0)*Vector3.forward*5, yaw+180);
                boss.Home = at;
                boss.Fallen = () => over = true;
                while (!over && boss && !h.Dead && (h.Center-at).magnitude < 120) yield return null;
                if (over) break;
                Remove();
                if (!h.Dead)
                {
                    Hud.Banner(Loc.T("DUEL ABANDONED"), Loc.T("He keeps the roof"));
                    Running = Life.Panic = false;
                    yield break;
                }
                while (h.Dead) yield return null;
                Tries++;
                Hud.Note(Loc.F("Try {0}: watch for the open core", Tries));
                yield return new WaitForSeconds(2.5f);
            }
            Running = Life.Panic = false;
            bool first = Game.Profile.Raise("postmaster_down");
            Game.Profile.Learn(first ? 900 : 300);
            Hud.Banner(Loc.T("POSTMASTER DEFEATED"), Tries == 1 ? Loc.T("At the first attempt") : Loc.F("After {0} attempts", Tries));
            Sfx.Ui("stinger_victory");
            Game.Report("postmaster");
            won?.Invoke();
        }
    }
}
