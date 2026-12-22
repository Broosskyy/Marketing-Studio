using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Side story one: four clues, a wrong guess or two, and a brass moth that wanted to deliver mail.</summary>
    public sealed class DeadLetters : MissionScene
    {
        static readonly string[] clues = { "box", "boy", "pile", "ledge" };

        public override void Enter(MissionStep s)
        {
            switch (s.Id)
            {
                case "ask":
                    Nela();
                    if (Fresh) Near("sq1_nela");
                    Talk("sq1_start", () => Report("sq1.ask"));
                    break;
                case "clues": Clues(); break;
                case "guess": Guess(); break;
                case "nest": Nest(); break;
                case "back": Back(); break;
            }
        }
        void Nela()
        {
            if (!People.TryGetValue("Nela", out var a) || !a) Person("Nela", Places.Spot("sq1_nela"), Places.Yaw("sq1_nela"));
        }
        void Near(string spot)
        {
            Vector3 p = Places.Spot(spot);
            if (Distance(p) > 5) Put(Places.Free(p+Quaternion.Euler(0, Places.Yaw(spot), 0)*Vector3.forward*2.2f, 4), Places.Yaw(spot)+180, Hero.Form == Form.Civilian ? Form.Civilian : Form.Suit);
        }

        void Clues()
        {
            Vector3 box = Places.Spot("sq1_box"), pile = Places.Spot("sq1_pile"), ledge = Ledge();
            var post = Build.Box(Stage, "mailbox", box+Vector3.up*1.35f, new Vector3(.8f, 1.5f, .5f), "car_paint_b");
            Build.Box(post, "slot", box+new Vector3(0, 1.85f, .26f), new Vector3(.5f, .06f, .02f), "iron_black", false);
            Build.Box(Stage, "leg", box+Vector3.up*.3f, new Vector3(.16f, .6f, .16f), "iron_black", false);
            for (int i = 0; i < 9; i++) Build.Box(Stage, "letter", pile+new Vector3(i%3*.34f-.34f, .03f+i/3*.03f, i/3*.05f), new Vector3(.3f, .02f, .2f), "plaster_white", false).rotation = Quaternion.Euler(0, i*3-9, 0);
            Person("Tomo", Places.Spot("sq1_boy"), Places.Yaw("sq1_boy"));
            Spots["sq1_ledge"] = () => ledge+Vector3.up;
            Fx.Surface(Kit.Child(Stage, "oil", ledge+Vector3.up*.03f), Fx.Quad, 0, Fx.Amber*.4f, Fx.Coral*.2f, Vector4.zero, .1f).transform.localRotation = Quaternion.Euler(90, 0, 0);
            Clue(0, box+Vector3.up, Loc.T("Look at the mailbox"));
            Clue(1, Places.Spot("sq1_boy")+Vector3.up, Loc.T("Ask the boy"));
            Clue(2, pile+Vector3.up*.5f, Loc.T("Look at the envelopes"));
            Clue(3, ledge+Vector3.up*.6f, Loc.T("Look at the oil stain"));
        }
        void Clue(int i, Vector3 p, string label)
        {
            if (C.Deed("sq1.clue"+i)) return;
            Sign("clue"+i, Loc.T("Clue"), "eye", p, new Color(.45f, .9f, .85f));
            Use u = null;
            u = Add(p, 2.8f, label, () =>
            {
                Drop(u);
                C.Do("sq1.clue"+i);
                Mark.All.RemoveAll(m => m.Id == "clue"+i);
                Fx.Ring(p, Vector3.up, .2f, 1.6f, .5f, Fx.Teal, Fx.White);
                Sfx.Ui("ui_objective", .6f);
                if (i == 1) Talk("sq1_clue2", () => Report("sq1.boy"));
                else
                {
                    Call("sq1_clue"+(i+1));
                    Report("sq1."+clues[i]);
                }
            });
        }
        /// <summary>The edge of the roof above the mailbox street.</summary>
        static Vector3 Ledge()
        {
            Vector3 p = Places.Spot("sq1_ledge");
            return Physics.Raycast(p+Vector3.up*120, Vector3.down, out var h, 140, L.Solid, QueryTriggerInteraction.Ignore) && h.normal.y > .8f ? h.point : p;
        }

        void Guess() => Later(Fresh ? .5f : 4.5f, Ask);
        void Ask() => Talk("sq1_guess", () =>
        {
            if (C.Chose("sq1.who", "motte")) Report("sq1.guess");
            else Later(1.5f, Ask);
        });

        void Nest()
        {
            Vector3 p = Places.Spot("sq1_nest");
            if (Physics.Raycast(p+Vector3.up*60, Vector3.down, out var h, 300, L.Solid, QueryTriggerInteraction.Ignore)) p = h.point;
            Spots["sq1_nest"] = () => p+Vector3.up;
            Sign("nest", Loc.T("Motte's nest"), "letter", p, new Color(1, .8f, .4f));
            for (int i = 0; i < 23; i++) Build.Box(Stage, "letter", p+Quaternion.Euler(0, i*47, 0)*Vector3.forward*(.3f+i*.03f)+Vector3.up*(.04f+i%4*.03f), new Vector3(.3f, .02f, .2f), "plaster_white", false).rotation = Quaternion.Euler(0, i*31, 0);
            var m = Prop("creatures/motte", p+Vector3.up*.35f, 200, 1.4f);
            foreach (var c in m.GetComponentsInChildren<Collider>()) Destroy(c);
            Use u = null;
            u = Add(p+Vector3.up, 3.5f, Loc.T("Look into the nest"), () =>
            {
                Drop(u);
                Talk("sq1_nest", () =>
                {
                    Sfx.Play("motte_chirp", p);
                    Report("sq1.nest");
                });
            });
        }
        void Back()
        {
            Nela();
            Use u = null;
            u = Add(Places.Spot("sq1_nela")+Vector3.up, 3, Loc.T("Give Nela her letter"), () =>
            {
                Drop(u);
                Talk("sq1_end", () => Report("sq1.back"));
            });
        }
        public override string Closing() => C.Chose("sq1.nest", "job")
            ? Loc.T("Motte now flies a round every night. Some letters smell faintly of machine oil.")
            : Loc.T("All twenty-three letters have arrived. Motte has started collecting receipts.");
    }

    /// <summary>Side story two: soup that has to stay hot and in the pot, and a door that stays shut.</summary>
    public sealed class SoupRun : MissionScene
    {
        /// <summary>Warmth of the pot, 1 to 0. Falls with time and with hard stops.</summary>
        public float Warm { get; private set; } = 1;
        Vector3 speed;
        bool hot = true;
        static readonly string[] who = { "Greta", "Haas", "Neighbour" };
        static readonly string[] talks = { "sq2_one", "sq2_two", "sq2_three" };
        int Door => Run.Count("doors");

        public override void Enter(MissionStep s)
        {
            if (s.Id != "run") Person("Basri", Places.Spot("sq2_basri"), Places.Yaw("sq2_basri"));
            switch (s.Id)
            {
                case "ask":
                    if (Fresh && Distance(Places.Spot("sq2_basri")) > 5) Put(Places.Free(Places.Spot("sq2_basri")+Vector3.forward*2.2f, 4), 180);
                    Talk("sq2_start", () => Report("sq2.ask"));
                    break;
                case "run":
                    Spots["sq2_door"] = () => Places.Spot("sq2_door_"+Mathf.Min(3, Door+1))+Vector3.up*1.4f;
                    if (Fresh) Put(Places.Free(Door == 0 ? Places.Spot("sq2_basri")+Vector3.forward*2.2f : Places.Spot("sq2_door_"+Door), 4), 0);
                    Fill();
                    Next();
                    break;
                case "tell":
                    Run.Extra("hot", hot);
                    Game.Status = null;
                    Use u = null;
                    u = Add(Places.Spot("sq2_basri")+Vector3.up, 3, Loc.T("Talk to Basri"), () =>
                    {
                        Drop(u);
                        Talk("sq2_end", () => Report("sq2.tell"));
                    });
                    break;
            }
        }
        void Fill()
        {
            Warm = 1;
            speed = Hero.Velocity;
        }
        void Next()
        {
            int i = Door;
            if (i >= 3) return;
            Vector3 p = Places.Spot("sq2_door_"+(i+1));
            Sign("soup"+i, Loc.T("Soup"), "bag", p, new Color(1, .8f, .4f));
            var a = Person(who[i], p, Places.Yaw("sq2_door_"+(i+1)));
            Hud.Help(Loc.T("Fly smoothly. Hard stops spill the soup"));
            Use u = null;
            u = Add(p+Vector3.up, 3, Loc.T("Hand over the soup"), () =>
            {
                Drop(u);
                Mark.All.RemoveAll(m => m.Id == "soup"+i);
                if (Warm < .5f) hot = false;
                Talk(talks[i], () =>
                {
                    Report("sq2.door");
                    if (!At("run")) return;
                    Run.Save();
                    Fill();
                    Next();
                });
            });
            Game.Status = () => Loc.F("Pot {0}/3     Warmth {1}%", Mathf.Min(3, Door+1), Mathf.RoundToInt(Warm*100));
        }
        public override void Tick(float dt)
        {
            if (!At("run") || Conversation.Active || Door >= 3) return;
            Vector3 v = Hero.Velocity;
            float jolt = (v-speed).magnitude/dt;
            speed = v;
            Warm -= dt/75;
            // Braking within about a second is fine, a wall is not.
            if (jolt > 95) Warm -= Mathf.Min(.12f, jolt*.0006f);
            if (Warm > 0) return;
            hot = false;
            Run.Fail(Loc.T("The soup is cold, or on your boots"));
        }
        public override string Closing() => Loc.T("Basri now cooks two pots. The third is for whoever happens to be sitting there.");
    }

    /// <summary>Side story three: three battery cells from the roofs, each losing charge on the way, for a high score nobody wants to lose.</summary>
    public sealed class FirstPlace : MissionScene
    {
        const float Life = 34;
        float left;
        bool carrying;
        readonly List<Vector3> roofs = new List<Vector3>();
        Transform cell;
        public bool Carrying => carrying;
        int Got => Run.Count("cells");

        public override void Enter(MissionStep s)
        {
            Vector3 w = Places.Spot("sq3_wim");
            Person("Wim", w, Places.Yaw("sq3_wim"));
            switch (s.Id)
            {
                case "ask":
                    if (Fresh && Distance(w) > 5) Put(Places.Free(w+Vector3.right*2.2f, 4), 270);
                    Talk("sq3_start", () => Report("sq3.ask"));
                    break;
                case "cells":
                    if (Fresh) Put(Places.Free(w+Vector3.right*4, 5), 90);
                    Roofs(w);
                    Spots["sq3_cell"] = () => carrying ? w+Vector3.up*1.4f : roofs[Mathf.Min(2, Got)]+Vector3.up*1.2f;
                    Add(w+Vector3.up, 4, Loc.T("Put the cell in"), Insert, () => carrying);
                    Next();
                    Game.Status = () => carrying ? Loc.F("Cell {0}/3     Charge {1}%", Got+1, Mathf.CeilToInt(left/Life*100)) : Loc.F("Cell {0}/3", Got+1);
                    break;
                case "end":
                    Game.Status = null;
                    Use u = null;
                    u = Add(w+Vector3.up, 3.5f, Loc.T("Talk to Wim"), () =>
                    {
                        Drop(u);
                        Talk("sq3_end", () => Report("sq3.end"));
                    });
                    break;
            }
        }
        /// <summary>Three roofs around the arcade, apart from each other. The same ones every time.</summary>
        void Roofs(Vector3 w)
        {
            roofs.Clear();
            for (float r = 55; r < 190 && roofs.Count < 3; r += 15)
                for (int a = 0; a < 360 && roofs.Count < 3; a += 25)
                {
                    Vector3 p = w+Quaternion.Euler(0, a, 0)*Vector3.forward*r;
                    if (!Physics.Raycast(p+Vector3.up*220, Vector3.down, out var h, 260, L.Solid, QueryTriggerInteraction.Ignore)) continue;
                    if (h.normal.y < .9f || h.point.y < 16 || h.point.y > 95) continue;
                    if (!Physics.Raycast(h.point+new Vector3(1.5f, 3, 1.5f), Vector3.down, 3.4f, L.Solid, QueryTriggerInteraction.Ignore)) continue;
                    if (roofs.Exists(q => Kit.Flat(q-h.point).magnitude < 60)) continue;
                    roofs.Add(h.point);
                }
            while (roofs.Count < 3) roofs.Add(Places.Free(w+Vector3.right*(20+roofs.Count*20)));
        }
        void Next()
        {
            carrying = false;
            if (cell) Destroy(cell.gameObject);
            int i = Got;
            if (i >= 3) return;
            Vector3 p = roofs[i];
            cell = Kit.Child(Stage, "cell");
            cell.position = p;
            Build.Box(cell, "board", p+Vector3.up*2.4f, new Vector3(4.2f, 2.2f, .2f), "sign_a", false);
            Build.Box(cell, "post", p+Vector3.up*.7f, new Vector3(.2f, 1.4f, .2f), "iron_black", false);
            var g = Fx.Surface(cell, Fx.Sphere, 0, Fx.Lime, Fx.Teal, Vector4.zero, .3f);
            g.transform.position = p+Vector3.up*1.1f+Vector3.back*.6f;
            g.transform.localScale = Vector3.one*.5f;
            Sign("cell"+i, Loc.T("Old battery cell"), "wrench", p, new Color(.6f, 1, .5f), cell);
            Use u = null;
            u = Add(p+Vector3.up, 3, Loc.T("Take out the cell"), () =>
            {
                Drop(u);
                carrying = true;
                left = Life/Mathf.Lerp(1, Level.Chase, .5f);
                Destroy(cell.gameObject);
                Mark.All.RemoveAll(m => m.Id == "cell"+i);
                Sfx.Play("servo", p);
            });
        }
        void Insert()
        {
            carrying = false;
            Sfx.Ui("ui_reward", .7f);
            Fx.Ring(Places.Spot("sq3_wim")+Vector3.up, Vector3.up, .3f, 3, .6f, Fx.Lime, Fx.Teal);
            Report("sq3.cell");
            if (!At("cells")) return;
            Run.Save();
            Next();
        }
        public override void Tick(float dt)
        {
            if (!carrying) return;
            left -= dt;
            if (left > 0) return;
            Call("sq3_cold");
            Next();
        }
        public override string Closing() => C.Chose("sq3.ila", "keep")
            ? Loc.T("The old cabinet hums again. Nobody is allowed to lean on the left side.")
            : Loc.T("ILA leads the new list as well. The queue goes out of the door.");
    }

    /// <summary>Side story four: a drone that does not want to shoot, and the ones that come to take it back.</summary>
    public sealed class UnitNine : MissionScene
    {
        float health = 100;
        float zap;
        int wave;
        bool coming;
        public float Health => health;

        public override void Enter(MissionStep s)
        {
            Vector3 p = Places.Spot("sq4_nine");
            if (!People.TryGetValue("Nine", out var a) || !a) Person("Nine", p, Places.Yaw("sq4_nine"));
            switch (s.Id)
            {
                case "find":
                    if (Fresh && Distance(p) > 6) Put(Places.Free(p+Vector3.right*2.6f, 5), 270);
                    Talk("sq4_start", () => Report("sq4.find"));
                    break;
                case "guard":
                    if (Fresh) Put(Places.Free(p+Vector3.right*3, 5), 90);
                    health = 100;
                    wave = Run.Count("guard");
                    coming = false;
                    Hud.Help(Loc.T("The drones shoot at Unit Nine. Bring them down"));
                    Game.Status = () => Loc.F("Unit Nine {0}%     Drones {1}", Mathf.CeilToInt(health), Foes);
                    Send();
                    break;
                case "end":
                    Game.Status = null;
                    ClearFoes();
                    Later(1.2f, () =>
                    {
                        if (Distance(p) > 6) Put(Places.Free(p+Vector3.right*2.6f, 5), 270);
                        Talk("sq4_end", () => Report("sq4.end"));
                    });
                    break;
            }
        }
        void Send()
        {
            if (coming) return;
            coming = true;
            Later(2.2f, () =>
            {
                coming = false;
                if (wave > 0) Call("sq4_wave");
                Vector3 p = Places.Spot("sq4_nine");
                for (int i = 0; i < 3+wave; i++) Own(Troops.Spawn(Troop.Scout, p+Quaternion.Euler(0, i*70+20, 0)*Vector3.forward*26+Vector3.up*12, 0), true);
                wave++;
                running = true;
                zap = 5;
            });
        }
        bool running;
        public override void Tick(float dt)
        {
            if (!At("guard") || !running) return;
            if (Foes == 0)
            {
                running = false;
                Report("sq4.wave");
                if (!At("guard")) return;
                Run.Save();
                Send();
                return;
            }
            zap -= dt;
            if (zap > 0) return;
            zap = 2.4f;
            Vector3 n = People["Nine"].Head;
            foreach (var f in Foe.All)
            {
                if (!f || !f.Alive || !f.transform.IsChildOf(Stage) || (f.Center-n).magnitude > 60) continue;
                Fx.Beam(f.Center, n, .08f, .2f, Fx.Coral, Fx.Amber);
                health -= 3.2f*Level.EnemyDamage;
            }
            Sfx.Play("enemy_shot", n, .5f);
            if (health > 0) return;
            Fx.Explode(n, 2);
            Run.Fail(Loc.T("Unit Nine has been taken back"));
        }
        public override string Closing() => C.Chose("sq4.nine", "job")
            ? Loc.T("Unit Nine counts parcels at Ondra's table. It has never been wrong and always says so.")
            : Loc.T("Unit Nine flies in circles over the garage. Purpose: none. It has asked for more of it.");
    }
}
