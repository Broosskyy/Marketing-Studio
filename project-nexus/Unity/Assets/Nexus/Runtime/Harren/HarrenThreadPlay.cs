using System;
using UnityEngine;

namespace Nexus
{
    /// <summary>Runs the main thread: what is next, the marker, the reward, the place where the letter lies.</summary>
    public sealed partial class Harren
    {
        /// <summary>How many steps of the thread are done.</summary>
        public static int Step => Records.Get("hm_step");
        public static bool Done(string deed) => Director.C.Deed("hm_"+deed);
        HarrenThread.Step shownStep;
        Transform letter;

        public Vector3? Goal
        {
            get
            {
                var s = HarrenThread.At(Step);
                if (s == null || !ready) return null;
                if (s.Who != null) { var a = Person(s.Who); if (a && a.gameObject.activeSelf) return a.Head; var f = Forced(s.Who); if (f != null) return Where(f)+Vector3.up*1.7f; }
                return At(s.Id == "oath" ? Stone(Game.Hero.transform.position) : s.Anchor)+Vector3.up*2;
            }
        }
        static string Stone(Vector3 p) { string best = "oath_stone_1"; float d = 9e9f; for (int i = 1; i <= 3; i++) { float x = (At(stones[i-1])-p).sqrMagnitude; if (x < d) { d = x; best = stones[i-1]; } } return best; }
        static readonly string[] stones = { "oath_stone_1", "oath_stone_2", "oath_stone_3" };

        /// <summary>Something happened: the game's own words (kill, talk) and those of the country.</summary>
        public void Report(string ev, int n)
        {
            if (!Inside) return;
            var s = HarrenThread.At(Step);
            if (s == null || s.Event != ev) return;
            Records.Set("hm_step", Step+1);
            Director.C.Do("hm_"+s.Id);
            if (s.Id == "bridge") Director.C.Do("hm_done");
            Game.Profile.Earn(s.Credits); Game.Profile.Learn(s.Xp);
            Hud.Gain(s.Credits); Sfx.Ui("ui_objective");
            Game.Save();
            Entered(HarrenThread.At(Step));
        }
        void Entered(HarrenThread.Step s)
        {
            if (s == null) { Hud.Banner("HARRENMARK REMEMBERS YOU", "The land and its people stay open to you"); return; }
            if (s.Id == "mill") Radio.Play(HarrenTalks.Get("toll_sworn"));
        }
        /// <summary>Keeps the display right, whatever else wrote into it.</summary>
        void Objective()
        {
            var s = HarrenThread.At(Step);
            if (s == shownStep) return;
            shownStep = s;
            Hud.Objective(s?.Title, s?.Hint);
        }

        /// <summary>The post station: an old desk, a dark lamp, and the one letter that nobody came for.</summary>
        void Desk()
        {
            Vector3 at = On("post_station")+Quaternion.Euler(0, Yaw("post_station"), 0)*new Vector3(0, 0, 2.2f); if (Kit.Ground(at, out var g, 3, 8)) at = g.point;
            var turn = Quaternion.Euler(0, Yaw("post_station")+180, 0); var f = new Forge();
            var wood = PilotMats.Of("hm_wood", "#6A4A30", "wood", .6f, 0, .22f, "#94704B", .5f); var paper = PilotMats.Of("hm_paper", "#E6D8B8", null, 1, 0, .1f); var wax = PilotMats.Of("hm_wax", "#8E1F1C", null, 1, 0, .55f);
            f.At(new Vector3(0, .86f, 0)).Solid(Forge.Block(new Vector3(.75f, .035f, .38f)), .012f); foreach (int x in new[] { -1, 1 }) f.At(new Vector3(.62f*x, .42f, 0)).Solid(Forge.Block(new Vector3(.05f, .42f, .32f)), .012f); f.At(new Vector3(0, .62f, -.05f)).Solid(Forge.Block(new Vector3(.58f, .13f, .28f)), .01f);
            // Empty pigeonholes behind it.
            for (int i = 0; i < 6; i++) f.At(new Vector3(-.62f+.248f*i, 1.22f, -.26f)).Solid(Forge.Block(new Vector3(.012f, .32f, .1f)), .004f); for (int i = 0; i < 4; i++) f.At(new Vector3(0, .92f+.2f*i, -.26f)).Solid(Forge.Block(new Vector3(.64f, .012f, .1f)), .004f);
            f.Slot = 1; f.At(new Vector3(-.3f, .915f, .06f), Quaternion.Euler(0, 9, 0)).Solid(Forge.Block(new Vector3(.17f, .022f, .12f)), .006f); f.Slot = 2; f.At(new Vector3(-.3f, .94f, .06f), Quaternion.Euler(0, 9, 0)).Solid(Forge.Block(new Vector3(.02f, .003f, .12f)), .001f);
            var desk = f.Make("desk", root, wood, paper, wax); desk.SetPositionAndRotation(at, turn); var box = desk.gameObject.AddComponent<BoxCollider>(); box.center = new Vector3(0, .6f, -.05f); box.size = new Vector3(1.5f, 1.2f, .7f);
            f.Clear(); f.Solid(Forge.Block(new Vector3(.11f, .004f, .075f)), .002f); f.Slot = 1; f.At(new Vector3(0, .006f, 0)).Turn(b => new Vector2(.02f*(1-b*.9f), .005f*b), 14, 3); letter = f.Make("letter", desk, paper, wax); letter.localPosition = new Vector3(.22f, .9f, .1f); letter.localRotation = Quaternion.Euler(0, -14, 0);
            Use.Add(at+Vector3.up, 2.6f, "Take the letter", () =>
            {
                Sfx.Ui("ui_click"); Fx.Emit(Puff.Glow, letter.position, Vector3.up, .5f, 14, 1.4f, .12f, 1.2f, Fx.Amber);
                Report("letter", 1); Radio.Play(HarrenTalks.Get("toll_letter"));
            }, () => Inside && Step == 0);
        }
    }
}
