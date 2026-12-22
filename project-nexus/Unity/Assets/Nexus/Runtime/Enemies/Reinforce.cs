using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Puts the newer families into the open world and the arena. The callers only pass a place and collect the enemies.</summary>
    public static class Reinforce
    {
        /// <summary>A Syndicate camp: a squad on its round, sometimes hounds.</summary>
        public static Squad Camp(Vector3 at, Action<Foe> add)
        {
            var route = Squad.Circle(at, 13);
            Vector3 p = route.Length > 0 ? route[0] : at;
            int level = Game.Profile.Level;
            var roles = new List<Role> { Role.Trooper, Role.Trooper, Role.Breacher };
            if (level > 2) roles.Add(Role.Engineer);
            if (level > 4) roles.Add(Role.Marksman);
            var s = Squad.Spawn(p, Kit.R(0, 360), route, roles.ToArray());
            foreach (var m in s.Members) add(m);
            if (Kit.Chance(.3f+level*.05f)) s.Leader.Elevate(Foe.AnyElite());
            for (int i = 0; i < (level > 3 ? 2 : 1); i++) add(Foe.Spawn<BrassHound>(Near(at, 7), Kit.R(0, 360)));
            return s;
        }
        /// <summary>An open rift: something looks out of it.</summary>
        public static void Rift(Vector3 at, Action<Foe> add)
        {
            var w = Foe.Spawn<FoldWraith>(Near(at, 5), Kit.R(0, 360));
            if (Game.Profile.Level > 5 && Kit.Chance(.3f)) w.Elevate(Foe.AnyElite());
            add(w);
        }
        /// <summary>Extra enemies for a wave of the Fold Ring.</summary>
        public static void Wave(int wave, Vector3 at, Action<Foe> add)
        {
            void Come(Foe f)
            {
                f.Awake = true;
                f.Sense = 120;
                add(f);
            }
            if (wave >= 3) for (int i = 0; i < wave/3+1; i++) Come(Foe.Spawn<BrassHound>(Near(at, 14), 0));
            if (wave >= 4) for (int i = 0; i < wave-3; i++) Come(Foe.Spawn<FoldWraith>(Near(at, 12), 0));
            if (wave < 5) return;
            var s = Squad.Spawn(Near(at, 15), 0, null, wave == 5 ? new[] { Role.Trooper, Role.Breacher } : new[] { Role.Trooper, Role.Breacher, Role.Engineer });
            foreach (var m in s.Members) Come(m);
            s.Leader.Elevate(Foe.AnyElite());
        }
        static Vector3 Near(Vector3 at, float r)
        {
            for (int i = 0; i < 10; i++)
            {
                var o = UnityEngine.Random.insideUnitCircle.normalized*Kit.R(r*.5f, r);
                if (Kit.Ground(at+new Vector3(o.x, 1, o.y), out var g, 4, 9) && !Physics.CheckSphere(g.point+Vector3.up*1.3f, .7f, L.Sight, QueryTriggerInteraction.Ignore)) return g.point;
            }
            return at;
        }
    }
}
