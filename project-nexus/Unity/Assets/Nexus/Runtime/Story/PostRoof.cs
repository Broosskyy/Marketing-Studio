using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Chapter six: up to the roof of the Old Post Office, three seals, a chair, the Postmaster, and a letter in a familiar hand.</summary>
    public sealed class PostRoof : MissionScene
    {
        public Postmaster Boss { get; private set; }
        readonly List<Clamp> seals = new List<Clamp>();
        Transform dome;
        float fight;
        bool helped;
        Vector3 Roof => Places.Spot("post_roof");
        Quaternion Facing => Quaternion.Euler(0, Places.Yaw("post_roof"), 0);
        Vector3 On(float x, float z)
        {
            Vector3 p = Roof+Facing*new Vector3(x, 0, z);
            return Kit.Ground(p, out var h, 3, 6) ? h.point : p;
        }

        public override void Enter(MissionStep s)
        {
            Spots["ch6_seal"] = () =>
            {
                foreach (var c in seals) if (c && c.Alive) return c.Center;
                return null;
            };
            Spots["ch6_vane"] = () => Boss ? Boss.Center+Vector3.up*2 : Roof+Vector3.up*3;
            if (Fresh) Setup(s.Id);
            switch (s.Id)
            {
                case "climb":
                    Call("ch6_climb");
                    break;
                case "seals": Seals(); break;
                case "offer": Offer(); break;
                case "duel": Duel(); break;
                case "letter": Letter(); break;
                case "home": Home(); break;
            }
        }
        void Setup(string step)
        {
            if (step == "home") return;
            if (step == "climb")
            {
                Vector3 d = Places.Spot("post_door");
                if (Distance(d) > 14) Put(Places.Free(d+Quaternion.Euler(0, Places.Yaw("post_door"), 0)*Vector3.back*3), Places.Yaw("post_door")+180);
            }
            else Put(On(0, -10), Places.Yaw("post_roof"));
            Look.Weather = Sky.Overcast;
            Prop("city/bench", On(0, 5), Places.Yaw("post_roof")+180);
            for (int i = 0; i < 4; i++) Prop("city/crate", On(i < 2 ? -11 : 11, i%2*3+7), i*20, 1.4f);
        }

        // ---- the barrier
        void Seals()
        {
            if (!dome)
            {
                dome = Kit.Child(Stage, "dome");
                dome.position = Roof;
                var s = Fx.Surface(dome, Fx.Sphere, 1, Fx.Amber*.35f, Fx.Coral*.3f, Vector4.one, .3f);
                s.transform.localScale = Vector3.one*18;
                Add(Roof+Vector3.up*2, 7, Loc.T("Sealed. Break the seals above the roof"), () => Sfx.Ui("ui_error"), () => dome);
            }
            Call("ch6_locks");
            seals.Clear();
            for (int i = 0; i < 3; i++)
            {
                Vector3 p = Roof+Facing*Quaternion.Euler(0, i*120, 0)*Vector3.forward*15+Vector3.up*(7+i*4);
                var c = Clamp.Make(Stage, p, Roof+Vector3.up*9, 380*Level.EnemyHealth);
                c.Broken = () =>
                {
                    Report("ch6.seal");
                    if (At("seals")) Drones(1);
                };
                seals.Add(c);
            }
            for (int i = 0; i < Run.Count("seals") && i < 3; i++) Destroy(seals[i].gameObject);
            Own(Troops.Spawn(Troop.Rifle, On(-7, -6), 180), true);
            Own(Troops.Spawn(Troop.Shield, On(7, -6), 180), true);
            Drones(1+Level.Attackers/3);
        }
        void Drones(int n)
        {
            for (int i = 0; i < n; i++) Own(Troops.Spawn(Troop.Scout, Roof+Quaternion.Euler(0, Kit.R(0, 360), 0)*Vector3.forward*13+Vector3.up*5, 0), true);
        }

        // ---- Vane
        void Offer()
        {
            if (dome)
            {
                Fx.Shell(Roof+Vector3.up*2, 3, 20, .9f, Fx.Amber, Fx.White);
                Sfx.Play("glass_break", Roof);
                Destroy(dome.gameObject);
            }
            ClearFoes();
            Later(1.4f, () =>
            {
                Person("Vane", On(0, 2.5f), Places.Yaw("post_roof")+180);
                Put(On(0, 0), Places.Yaw("post_roof"));
                Talk("ch6_offer", () => Report("ch6.talk"));
            });
        }

        void Duel()
        {
            if (People.TryGetValue("Vane", out var v) && v) Destroy(v.gameObject);
            People.Remove("Vane");
            fight = 0;
            helped = false;
            Vector3 p = On(0, 8);
            if ((Hero.transform.position-p).magnitude < 9) Put(On(0, -7), Places.Yaw("post_roof"));
            Fx.Beam(p, p+Vector3.up*40, 1.4f, 1, Fx.White, Fx.Coral);
            Fx.Shell(p+Vector3.up, 1, 9, .8f, Fx.Coral, Fx.Amber);
            Boss = Postmaster.Spawn(p, Places.Yaw("post_roof")+180);
            Boss.transform.SetParent(Stage, true);
            Boss.Home = On(0, 0);
            Boss.OwnWords = false;
            Boss.Max *= Director.Level.EnemyHealth;
            Boss.Health = Boss.Max;
            Boss.Fallen = Fallen;
            Boss.PhaseBegan = n =>
            {
                Call(n == 2 ? "ch6_phase2" : "ch6_phase3");
                Aid();
            };
            Hero.Invulnerable = 3;
            Cam.Direct(() => { Controls.Locked = false; Cam.Face(p-Hero.Center); Cam.Snap(); }, new Cam.Shot { A = p+Facing*new Vector3(3.5f, 1.2f, -7), B = p+Facing*new Vector3(1.6f, 1.6f, -5), LookA = p+Vector3.up*1.6f, LookB = p+Vector3.up*1.9f, Time = 2.6f, FovA = 50, FovB = 40 });
            Hud.Banner("CINDERMAIL", Loc.T("Aurel Vane, Postmaster"));
            Sfx.Song("boss_base", "boss_top");
            Sfx.Intensity(.6f);
            // What was said and done before decides how he starts.
            if (C.Chose("ch6.offer", "bluff")) Boss.Health = Boss.Max*.88f;
            if (C.Chose("ch6.offer", "ask")) Boss.Stun(7);
            if (C.Chose("ch4.engine", "run")) Hero.Ult = 1;
            else Boss.Support = false;
            Game.Status = () => Boss ? Loc.F("CINDERMAIL {0}%     Phase {1}/3     {2}", Mathf.CeilToInt(Boss.Ratio*100), Boss.Phase, RaceClock.Format(fight)) : "";
        }
        /// <summary>Whoever still likes Juno helps from below.</summary>
        void Aid()
        {
            if (helped || !Boss) return;
            helped = true;
            if (C.Friend("rook"))
            {
                Vector3 b = Boss.Center;
                for (int i = 0; i < 3; i++) Fx.Beam(b+Quaternion.Euler(0, i*120, 0)*new Vector3(0, -20, 34), b, .7f, 1.6f, Fx.White, Fx.Cyan);
                Boss.Stun(5);
                Hud.Say("Rook", Loc.T("Searchlights on. That's all I can do from down here, Varr."), 4);
            }
            else if (C.Friend("teo"))
            {
                for (int i = 0; i < 4; i++) Pickup.Drop("heart", 40, Hero.Center+Vector3.up*2+Random.insideUnitSphere);
                Hud.Say("Teo", Loc.T("Express delivery! Bandages! Don't sign, just catch!"), 4);
            }
        }
        void Fallen()
        {
            Run.Extra("punctual", fight < 240);
            Game.Profile.Raise("postmaster_down");   // the duel may be repeated from now on
            Game.Status = null;
            Hero.Invulnerable = 5;
            Sfx.Ui("stinger_victory");
            Game.Slow(.25f, 1.2f);
            Later(2.2f, () =>
            {
                ClearFoes();
                Report("ch6.boss");
            });
        }

        void Letter()
        {
            ClearFoes();
            Look.Weather = Sky.Clear;
            Game.Music();
            var v = Person("Vane", On(0, 3), Places.Yaw("post_roof")+180);
            v.Pose = "sit";
            Put(On(0, .8f), Places.Yaw("post_roof"));
            Talk("ch6_fall", () =>
            {
                v.Pose = "idle";
                if (C.Chose("ch6.vane", "work")) v.Walk(On(0, 16), 1.3f);
                Destroy(v.gameObject, 9);
                People.Remove("Vane");
                Later(.6f, () => Talk("ch6_letter", () => Report("ch6.letter")));
            });
        }

        void Home()
        {
            Vector3 p = World.On("npc_mission");
            Quaternion f = Quaternion.Euler(0, World.Yaw("npc_mission"), 0);
            Aftermath.Hide(true);
            People["Ondra"] = Aftermath.Borrow("Ondra");
            Person("Rook", Places.Free(p+f*new Vector3(1.9f, 0, 1.1f), 2), World.Yaw("npc_mission")-40);
            if (C.Chose("ch2.fate", "free") || C.Chose("ch5.help", "teo")) Person("Teo", Places.Free(p+f*new Vector3(-1.9f, 0, 1.1f), 2), World.Yaw("npc_mission")+40);
        }

        public override void Tick(float dt)
        {
            if (At("climb") && Hero.transform.position.y > Roof.y-2 && Kit.Flat(Hero.transform.position-Roof).magnitude < 26) Report("ch6.roof");
            if (At("duel") && Boss && Boss.Alive)
            {
                fight += dt;
                if (Hero.transform.position.y < Roof.y-14 && StepTime > 6)
                {
                    Hud.Note(Loc.T("Back to the roof"));
                    Put(On(0, -8), Places.Yaw("post_roof"));
                }
            }
            if (At("home") && Distance(World.On("npc_mission")) < 6 && !Conversation.Active) Talk("ch6_epilogue", () => Report("ch6.home"));
        }

        public override void Clean()
        {
            seals.Clear();
            if (Boss) Hud.Boss(false);
            FrankMark.Clear();
            Posting.Clear();
            Boss = null;
            dome = null;
            Aftermath.Hide(false);
            Look.Weather = Sky.Clear;
            base.Clean();
        }
        public override string Closing() => Loc.T("End of act one. The city is yours, the token is warm, and somebody has to write that letter one day.");
    }
}
