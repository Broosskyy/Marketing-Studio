using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    public enum Role { Trooper, Breacher, Marksman, Engineer }

    /// <summary>
    /// A group that shares what it sees. Walks a route in file, raises the alarm, splits roles, loses nerve.
    /// Usage: Squad.Spawn(at, yaw, route, Role.Trooper, Role.Breacher, ...). The first one leads.
    /// </summary>
    public sealed class Squad
    {
        public static readonly List<Squad> All = new List<Squad>();
        static float quietUntil;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset()
        {
            All.Clear();
            quietUntil = 0;
        }

        public readonly List<Human> Members = new List<Human>();
        public readonly Morale Morale = new Morale();
        public Vector3[] Route;
        /// <summary>The hero was recognised and the search is not over.</summary>
        public bool Alert { get; private set; }
        /// <summary>Last place where somebody saw the hero.</summary>
        public Vector3 Seen { get; private set; }
        public float SeenAt { get; private set; } = -99;
        public Human Leader { get; private set; }
        /// <summary>Everybody is down or has given up.</summary>
        public bool Done { get; private set; }
        public event Action<Squad> Alerted, Cleared;

        int leg, dir = 1;
        float rest;

        public static Squad Spawn(Vector3 at, float yaw, Vector3[] route, params Role[] roles)
        {
            var s = new Squad { Route = route };
            All.Add(s);
            Quaternion q = Quaternion.Euler(0, yaw, 0);
            for (int i = 0; i < roles.Length; i++)
            {
                Vector3 p = at+q*new Vector3((i%2 == 0 ? -.9f : .9f)*(i > 0 ? 1 : 0), 0, -1.7f*((i+1)/2));
                if (Kit.Ground(p+Vector3.up, out var g, 3, 6)) p = g.point;
                s.Add(Make(roles[i], p, yaw));
            }
            return s;
        }
        static Human Make(Role r, Vector3 p, float yaw)
        {
            switch (r)
            {
                case Role.Breacher: return Foe.Spawn<Breacher>(p, yaw);
                case Role.Marksman: return Foe.Spawn<Marksman>(p, yaw);
                case Role.Engineer: return Foe.Spawn<Engineer>(p, yaw);
                default: return Foe.Spawn<Trooper>(p, yaw);
            }
        }
        public void Add(Human h)
        {
            h.Squad = this;
            Members.Add(h);
            if (!Leader) Leader = h;
            h.Died += Lost;
        }
        void Lost(Foe f)
        {
            var h = (Human)f;
            bool gaveUp = h.Mood == GuardMood.Surrender, led = h == Leader;
            Members.Remove(h);
            if (led) Leader = Members.Find(m => m.Mood != GuardMood.Surrender);
            int left = Members.FindAll(m => m.Mood != GuardMood.Surrender).Count;
            if (!gaveUp)
            {
                Morale.Lost(led, left);
                if (Alert && left > 0 && Leader) Say(Leader.Call, led ? "The lead is down! I have command." : "We lost one. Close the gap!");
                if (Morale.Broken) Break();
            }
            Check();
        }
        /// <summary>Nerves gone: whoever is not leading gives up.</summary>
        void Break()
        {
            foreach (var m in Members.ToArray())
                if (m.Mood == GuardMood.Fight && (m != Leader || Members.Count == 1) && m.Kind == Elite.None) m.Yield();
            Check();
        }
        void Check()
        {
            if (Done || Members.Exists(m => m && m.Mood != GuardMood.Surrender)) return;
            Done = true;
            All.Remove(this);
            Cleared?.Invoke(this);
        }

        // ---- alarm
        public void Report(Vector3 at)
        {
            Seen = at;
            SeenAt = Time.time;
        }
        public void Raise(Human by)
        {
            if (Alert) return;
            Alert = true;
            Report(Game.Hero ? Game.Hero.Center : by.Center);
            float delay = .35f;
            foreach (var m in Members)
                if (m != by) m.Warn(delay += Kit.R(.15f, .45f));
            Alerted?.Invoke(this);
        }
        public void Check(Human by, Vector3 at)
        {
            foreach (var m in Members)
                if (m != by && m.Mood < GuardMood.Search) m.Assist(at);
        }
        public void Calm() => Alert = false;

        /// <summary>Subtitles, sparingly: one line in five seconds from all squads together, and only from nearby.</summary>
        public void Say(string who, string line)
        {
            if (Time.time < quietUntil || !Game.Hero || !Leader || (Leader.Center-Game.Hero.Center).sqrMagnitude > 2500) return;
            quietUntil = Time.time+5;
            Hud.Say(Loc.T(who), Loc.T(line), 2.4f);
        }

        // ---- patrol
        public bool Moving => Route != null && Route.Length > 1;
        /// <summary>Where this one should walk now. The leader follows the route, the others their places behind the leader.</summary>
        public bool Place(Human h, out Vector3 at, out Vector3 ahead)
        {
            at = ahead = default;
            if (!Moving || !Leader) return false;
            ahead = Leader.transform.forward;
            if (h != Leader)
            {
                int i = Mathf.Max(1, Members.IndexOf(h));
                at = Leader.transform.position+Leader.transform.rotation*new Vector3(i%2 == 0 ? -1.1f : 1.1f, 0, -1.9f*((i+1)/2));
                return true;
            }
            at = Route[leg];
            if (Kit.Flat(at-h.transform.position).magnitude > 1.2f)
            {
                rest = 2.5f;
                return true;
            }
            if ((rest -= Time.deltaTime) > 0) return true;
            if (leg+dir < 0 || leg+dir >= Route.Length) dir = -dir;
            leg += dir;
            at = Route[leg];
            return true;
        }
        /// <summary>A round trip of points on the ground around a place.</summary>
        public static Vector3[] Circle(Vector3 c, float r, int n = 5)
        {
            var o = new List<Vector3>();
            for (int i = 0; i < n; i++)
            {
                Vector3 p = c+Quaternion.Euler(0, i*360f/n, 0)*Vector3.forward*r;
                if (Kit.Ground(p, out var g, 4, 8) && !Physics.CheckSphere(g.point+Vector3.up, .5f, L.Sight, QueryTriggerInteraction.Ignore)) o.Add(g.point);
            }
            return o.ToArray();
        }
    }
}
