using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// How the opening teaches: one new thing at a time. The display grows with what the player needs, creatures come in small groups,
    /// and whoever is stuck gets a word from Halcyon and then a light on the way.
    /// </summary>
    public sealed partial class Story
    {
        public enum Part { Life, Gun, Ways, Money }
        const float Word = 25, Light = 60;

        /// <summary>The next new story begins with the suit on, when the sky opens.</summary>
        public static bool Late;
        /// <summary>False for players who want no hints: they see everything at once.</summary>
        public static bool Gentle => Access.Hints < 2;

        int shown, powers;
        float still, glow;
        int counted;
        bool told;

        /// <summary>May the display show this part yet? Always, except in the opening before it is needed.</summary>
        public static bool Shown(Part p) => !I || !I.Running || !Gentle || (I.shown & 1 << (int)p) != 0;
        /// <summary>How many buttons for powers the display shows, five with the ultimate.</summary>
        public static int Powers => !I || !I.Running || !Gentle ? 5 : I.powers;

        /// <summary>From the first step to the end of the boss nothing is counted, named or listed that nobody needs right now.</summary>
        public static bool Calm => I && I.Running && Gentle && !Shown(Part.Money);

        void Reveal(params Part[] parts) { foreach (var p in parts) shown |= 1 << (int)p; }
        void Fresh() { shown = powers = counted = 0; still = glow = 0; told = false; }

        /// <summary>What a step needs on the screen. Steps can be skipped, so each one names everything up to it.</summary>
        void Stage(string step)
        {
            still = glow = 0;
            counted = 0;
            told = false;
            int at = 0;
            for (int i = 0; i < quest.Steps.Count; i++) if (quest.Steps[i].Id == step) at = i;
            bool From(string id) { for (int i = 0; i <= at; i++) if (quest.Steps[i].Id == id) return true; return false; }
            if (From("rift")) Reveal(Part.Ways);
            if (From("swarm")) Reveal(Part.Life, Part.Gun);
            if (From("maw")) powers = 5;
            if (From("loot")) Reveal(Part.Money);
        }

        /// <summary>Who already uses something, sees it.</summary>
        void Used(Hero h)
        {
            if (h.Health < h.MaxHealth-1) Reveal(Part.Life);
            if (h.Aiming || h.Guns.Drawn) Reveal(Part.Gun);
            foreach (var k in keys) if (Controls.Down(k)) powers = 5;
        }
        static readonly string[] keys = { "skill1", "skill2", "skill3", "skill4", "ultimate" };

        // ---- four small groups instead of ten creatures at once
        IEnumerator Swarm()
        {
            yield return Group("[aim] aim  ·  [fire] fire", () => { Three<Skitter>(0, 13); });
            yield return Group("[melee] melee", () => { Three<Skitter>(180, 13); });
            powers = Mathf.Max(powers, 1);
            yield return Group("[skill1] first power", () => { At<Kite>(30, 20, 16); At<Kite>(150, 20, 16); At<Lancer>(270, 17); });
            Hud.Say("Halcyon", "Heavy unit. It guards its front. Break the shield or go around.", 4.5f);
            yield return Group("[lock] lock on", () => { At<Brute>(180, 19); At<Skitter>(100, 15); At<Skitter>(260, 15); });
            // somebody fell out of the world or was swallowed: the count must still be reachable
            while (Step("swarm")) { if (Alive < 2) At<Skitter>(Kit.R(0, 360), 15); yield return new WaitForSeconds(1.2f); }
        }
        static int Alive => Foe.All.Count(f => f && f.Alive);
        /// <summary>One group with one hint. Done when at most one of them is left.</summary>
        IEnumerator Group(string hint, System.Action come)
        {
            if (!Step("swarm")) yield break;
            Hud.Help(hint);
            come();
            yield return new WaitForSeconds(1);
            while (Step("swarm") && Alive > 1) yield return new WaitForSeconds(.25f);
            if (Step("swarm")) yield return new WaitForSeconds(1.1f);
        }
        void Three<T>(float turn, float far) where T : Foe { for (int i = -1; i < 2; i++) At<T>(turn+i*34, far); }
        void At<T>(float turn, float far, float high = 0) where T : Foe
        {
            Vector3 p = Plaza+Quaternion.Euler(0, turn, 0)*Vector3.forward*far;
            if (high <= 0 && Kit.Ground(p, out var g, 8, 20)) p = g.point;
            else p += Vector3.up*high;
            var f = Foe.Spawn<T>(p, turn+180);
            f.Awake = true;
            f.Sense = 200;
        }

        // ---- help for whoever is stuck
        static readonly Dictionary<string, string> words = new Dictionary<string, string>
        {
            ["deck"] = "Straight ahead, up to the edge. I will do the rest.",
            ["suit"] = "[suit] closes the suit. Ready when you are.",
            ["jump"] = "One step over the edge. Then [jump], and I open the wings.",
            ["fly"] = "Hold [boost]. That is what the wings are for.",
            ["rift"] = "The tear is right above the plaza. Follow the marker.",
            ["swarm"] = "Keep moving and pick one at a time.",
            ["slam"] = "Up first, then straight down: [down] and [boost] together.",
            ["maw"] = "Fly over it and aim at the lights.",
            ["loot"] = "The box on the plaza will not open itself.",
            ["upgrade"] = "The workbench is in the Parcel Garage. Follow the marker.",
        };
        void Help(Step s, Hero h, float dt)
        {
            if (!Gentle || Cam.Directing || h.Dead || Hud.Blocking) return;
            int now = s.Id == "maw" ? Mawgrid.Now ? Mawgrid.Now.Nodes.Count(n => n.Health <= 0)+Mawgrid.Now.Phase : -1 : quest.Count;
            if (now != counted) { counted = now; still = 0; told = false; }
            still += dt;
            if (!told && still > Word) { told = true; if (words.TryGetValue(s.Id, out var line)) Hud.Say("Halcyon", line, 5); }
            if (still < Light || s.Id == "maw" || !Goal.HasValue || (glow -= dt) > 0) return;
            glow = 1.5f;
            Vector3 p = Safe(Goal.Value);
            Fx.Beam(p, p+Vector3.up*60, 1.6f, 1.7f, Fx.White, Fx.Amber);
        }
    }
}
