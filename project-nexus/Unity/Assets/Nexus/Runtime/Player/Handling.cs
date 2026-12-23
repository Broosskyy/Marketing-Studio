using UnityEngine;

namespace Nexus
{
    /// <summary>Fire selector of automatic guns.</summary>
    public enum Selector { Auto, Burst, Single }

    /// <summary>How a gun handles: recoil pattern, fire selector, reload that can be broken off, looking the weapon over.</summary>
    public sealed partial class Arsenal
    {
        Selector selector;
        int run, left;
        float runT, inspect;
        bool loaded;

        public Selector Mode => selector;
        public bool Inspecting => inspect > 0;
        public int ReloadsCancelled { get; private set; }

        void Handling(float dt)
        {
            if ((runT -= dt) < 0) run = 0;
            if (inspect > 0)
            {
                inspect -= dt;
                bool stop = hero.Busy || hero.Aiming || hero.Blade.Swinging || hero.Blade.Blocking || Controls.Held("fire") || hero.Flying;
                if (stop) EndInspect();
                else idle = Mathf.Min(idle, 1);
            }
            if (Controls.Down("inspect")) Inspect();
        }

        // ---- recoil
        /// <summary>The pattern repeats, so it can be learned. Aiming and Steady Hands shrink it.</summary>
        void Kickback(float k)
        {
            Gunplay.Recoil(G.Item, run++, out float x, out float y);
            runT = .32f;
            Cam.Punch(k*.55f*y);
            Cam.Pitch -= k*.16f*y;
            Cam.Yaw += x*k*.55f;
        }

        // ---- fire selector
        void NextSelector()
        {
            if (G.D.Mode != FireMode.Auto)
            {
                Hud.Note(Loc.T("This weapon has one fire mode"));
                return;
            }
            selector = (Selector)(((int)selector+1)%3);
            left = 0;
            Draw();
            hero.Rig.Do("fire_mode", 1.1f, true);
            Hud.Note(Loc.T(selector == Selector.Auto ? "Full auto" : selector == Selector.Burst ? "Burst of three" : "Single shots"));
        }
        /// <summary>Should the gun go off this frame? Burst keeps firing until its three rounds are out.</summary>
        bool Trigger(bool held, bool pressed)
        {
            if (selector == Selector.Auto) return held;
            if (pressed && left <= 0) left = selector == Selector.Burst ? 3 : 1;
            if (left <= 0) return false;
            if (cool <= 0) left--;
            return true;
        }

        // ---- reload
        /// <summary>Firing, sprinting, dashing or a blade breaks the reload off. Once the magazine is in, the rounds count.</summary>
        bool CancelReload()
        {
            bool rounds = G.Ammo > 0 && Controls.Down("fire");
            bool away = Controls.Down("dash") || Controls.Down("melee") || Controls.Held("boost") && hero.Speed > 8 && loaded;
            if (reload < .12f || !(rounds || away)) return false;
            reload = -1;
            loaded = false;
            ReloadsCancelled++;
            if (G.Mag) G.Mag.gameObject.SetActive(true);
            if (hero.Rig.Current == "reload") hero.Rig.Stop();
            return true;
        }

        // ---- inspection
        public void Inspect()
        {
            if (G == null || reload >= 0 || inspect > 0 || hero.Busy || hero.Flying || hero.Aiming) return;
            Draw();
            string clip = G.D.Aim == "aim_pistol" ? "inspect_pistol" : "inspect_long";
            inspect = AnimBank.Get(clip).Length;
            hero.Rig.Do(clip, 1, true);
        }
        void EndInspect()
        {
            inspect = 0;
            if (hero.Rig.Current != null && hero.Rig.Current.StartsWith("inspect")) hero.Rig.Stop();
        }
        void Check()
        {
            if (G == null) return;
            G.KickV -= 7;
            Sfx.Play("reload_rack", hero.Center, .45f, 1.15f);
        }
    }
}
