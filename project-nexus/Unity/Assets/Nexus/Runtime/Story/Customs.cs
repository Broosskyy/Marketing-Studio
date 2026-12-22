using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Nexus
{
    /// <summary>Chapter three: into the customs yard, quietly or not, three dockers, two terminals and a ledger.</summary>
    public sealed class Customs : MissionScene
    {
        readonly List<Guard> guards = new List<Guard>();
        public bool Alarm { get; private set; }
        public IReadOnlyList<Guard> Guards => guards;
        bool backup;
        float siren;
        Transform vaultDoor;
        readonly string[] workers = { "Marisol", "Dov", "Pim" };

        static Vector3 P(string n) => Places.Spot(n);

        public override void Enter(MissionStep s)
        {
            Spots["ch3_worker"] = NextWorker;
            if (Fresh) Setup(s.Id);
            switch (s.Id)
            {
                case "gate":
                    Call("ch3_gate");
                    Call("ch3_help");
                    break;
                case "yard": Yard(); break;
                case "vault": Vault(); break;
                case "out": Out(); break;
            }
        }

        void Setup(string step)
        {
            Alarm = false;
            backup = false;
            guards.Clear();
            Vector3 gate = P("customs_gate");
            if (step == "gate") Put(Places.Free(P("ch3_start")), 180);
            else if (step == "yard") Put(Places.Free(gate+Vector3.back*4), 180);
            else if (step == "vault") Put(Places.Free(P("customs_door")+Vector3.forward*2.5f), 180);
            else Put(Places.Free(P("customs_yard")), 180);
            Cover();
            if (step != "out") Watch();
            if (!C.Deed("ch3.office")) VaultDoor();
        }

        /// <summary>Stacks of crates between the posts, so that there is something to hide behind.</summary>
        void Cover()
        {
            var spots = new[] { new Vector2(-14, -13), new Vector2(15, -15), new Vector2(0, -20), new Vector2(-28, -22), new Vector2(29, -25), new Vector2(-8, -36), new Vector2(10, -38), new Vector2(-34, -42), new Vector2(33, -44), new Vector2(-46, -46) };
            Vector3 g = P("customs_gate");
            for (int i = 0; i < spots.Length; i++)
            {
                Vector3 p = g+new Vector3(spots[i].x, 0, spots[i].y);
                if (!Kit.Ground(p, out var h, 3, 5) || Physics.CheckSphere(h.point+Vector3.up*2, 1.6f, L.Sight, QueryTriggerInteraction.Ignore)) continue;
                for (int k = 0; k < 4; k++)
                {
                    var c = Prop("city/crate", h.point+Quaternion.Euler(0, i*31, 0)*new Vector3(k%2*1.95f-1, k/2*1.9f, 0), i*31, 1.9f);
                    foreach (var x in c.GetComponentsInChildren<Collider>()) x.gameObject.layer = L.World;
                }
            }
        }

        void Watch()
        {
            var routes = new List<(Troop kind, string[] posts)>
            {
                (Troop.Rifle, new[] { "customs_post_1", "customs_post_5" }), (Troop.Rifle, new[] { "customs_post_2", "customs_post_6" }), (Troop.Rifle, new[] { "customs_post_3", "customs_post_8" }), (Troop.Shield, new[] { "customs_post_4", "customs_post_9" }),
                (Troop.Officer, new[] { "customs_post_7", "customs_post_10" }), (Troop.Rifle, new[] { "customs_worker_2" }), (Troop.Rifle, new[] { "customs_worker_3" }),
            };
            // Rook's four loud cars draw two guards to the gate, Teo's open door makes the west side quiet.
            if (C.Chose("ch2.fate", "watch")) routes.RemoveRange(0, 2);
            else routes.RemoveAt(2);
            var squad = new Squad();
            foreach (var r in routes)
            {
                var way = r.posts.Select(P).ToArray();
                if (way.Length == 1) way[0] = Places.Free(way[0]+(P("customs_yard")-way[0]).normalized*6);
                Vector3 look = way.Length > 1 ? way[1]-way[0] : P("customs_yard")-way[0];
                var f = Troops.Spawn(r.kind, way[0], Yaw(look));
                Own(f, false);
                if (f is Human person) squad.Add(person);
                var g = Guard.On(f, way);
                g.Alarm = Raise;
                g.Down = Fell;
                guards.Add(g);
            }
        }

        void Raise(Guard by)
        {
            if (Alarm) return;
            Alarm = true;
            siren = 0;
            Run.Extra("quiet", false);
            C.Do("ch3.loud");
            Radio.Silence();
            Call("ch3_alarm");
            Hud.Banner(Loc.T("ALARM"), Loc.T("The whole yard is awake"));
            Sfx.Ui("stinger_anomaly", .7f);
            foreach (var g in guards) if (g && g.Foe.Alive) g.Wake();
            Later(5, () =>
            {
                if (!Alarm || backup || At("out")) return;
                backup = true;
                for (int i = 0; i < Level.Attackers-2; i++) Own(Troops.Spawn(Troop.Scout, P("customs_roof")+new Vector3(i*4-4, 3, 0), 0), true);
            });
        }
        void Fell(Guard g)
        {
            guards.Remove(g);
            if (!Alarm && !g.Tied)
            {
                // Shot without anybody noticing still makes noise.
                foreach (var o in guards) if (o && (o.transform.position-g.transform.position).magnitude < 26)
                {
                    Raise(o);
                    break;
                }
            }
        }

        public override void Tick(float dt)
        {
            if (Alarm)
            {
                siren -= dt;
                if (siren <= 0)
                {
                    siren = 1.6f;
                    Sfx.Play("bot_alert", P("customs_roof"), 1, .7f, 60);
                }
                if (Foes == 0 && StepTime > 1)
                {
                    Alarm = false;
                    Call("ch3_calm");
                }
            }
            Game.Status = Line;
            Vector3 yard = P("customs_yard"), h = Hero.transform.position;
            if (At("gate") && Mathf.Abs(h.x-yard.x) < 60 && h.z < P("customs_gate").z-5 && h.z > yard.z-60) Report("ch3.in");
        }
        string Line()
        {
            if (Alarm) return Loc.F("ALARM     Guards {0}", Foes);
            float n = 0;
            foreach (var g in guards) if (g) n = Mathf.Max(n, g.Notice);
            return n > .05f ? Loc.F("Unseen     Suspicion {0}%", Mathf.RoundToInt(n*100)) : Loc.T("Unseen");
        }
        bool Danger(Vector3 p)
        {
            foreach (var f in Foe.All) if (f.Alive && f.Awake && (f.Center-p).magnitude < 16) return true;
            return false;
        }

        // ---- workers and office
        Vector3? NextWorker()
        {
            Vector3? best = null;
            float d = 9e9f;
            for (int i = 1; i <= 3; i++)
            {
                if (C.Deed("ch3.w"+i)) continue;
                Vector3 p = P("customs_worker_"+i);
                if (Distance(p) > d) continue;
                d = Distance(p);
                best = p+Vector3.up*1.6f;
            }
            return best;
        }
        void Yard()
        {
            for (int i = 1; i <= 3; i++) if (!C.Deed("ch3.w"+i)) Worker(i);
            if (C.Deed("ch3.office")) return;
            Vector3 p = P("customs_office");
            Prop("city/holo_terminal", p, Places.Yaw("customs_office"));
            Use u = null;
            u = Add(p+Vector3.up, 2.8f, () => Danger(p) ? Loc.T("Not while they are shooting") : Loc.T("Read the freight list"), () =>
            {
                if (Danger(p)) return;
                Drop(u);
                C.Do("ch3.office");
                Sfx.Play("ui_open", p);
                Fx.Ring(p+Vector3.up*1.4f, Vector3.up, .2f, 2, .6f, Fx.Teal, Fx.White);
                Call("ch3_office");
                Open();
                Keep("ch3.office");
            });
        }
        /// <summary>Counts and remembers the progress, so that a failure does not lock anybody up again.</summary>
        void Keep(string ev)
        {
            Report(ev);
            if (At("yard")) Run.Save();
        }

        protected Use Add(Vector3 p, float r, System.Func<string> label, System.Action act)
        {
            var u = Add(p, r, "", act);
            u.Label = label;
            return u;
        }

        void Worker(int i)
        {
            Vector3 p = P("customs_worker_"+i);
            var a = Person(workers[i-1], p, Places.Yaw("customs_worker_"+i));
            a.Pose = "sit";
            Sign("worker"+i, Loc.T("Docker"), "hand", p, new Color(.6f, .95f, .6f));
            Use u = null;
            u = Add(p+Vector3.up, 2.6f, () => Danger(p) ? Loc.T("Not while they are shooting") : Loc.T("Cut the ropes"), () =>
            {
                if (Danger(p)) return;
                Drop(u);
                C.Do("ch3.w"+i);
                Mark.All.RemoveAll(m => m.Id == "worker"+i);
                a.Pose = "idle";
                Sfx.Play("cloth", p);
                Call("ch3_worker"+i);
                var way = new List<Vector3>();
                if (i == 1)
                {
                    way.Add(P("customs_door")+Vector3.back*4);
                    way.Add(P("customs_door")+Vector3.forward*3);
                }
                way.Add(P("customs_exit"));
                Later(4, () =>
                {
                    if (a) a.Walk(way, 4.6f, () => a.gameObject.SetActive(false));
                });
                Keep("ch3.worker");
            });
        }

        // ---- vault
        void VaultDoor()
        {
            Vector3 p = P("customs_vault");
            vaultDoor = Kit.Child(Stage, "vault");
            vaultDoor.position = p;
            var s = Fx.Surface(vaultDoor, Fx.Sphere, 1, Fx.Coral*.5f, Fx.Amber*.4f, Vector4.one, .3f);
            s.transform.localPosition = Vector3.up*1.2f;
            s.transform.localScale = Vector3.one*3.2f;
        }
        void Open()
        {
            if (vaultDoor) Destroy(vaultDoor.gameObject);
            Sfx.Play("servo", P("customs_vault"));
        }
        void Vault()
        {
            Vector3 p = P("customs_vault");
            Use u = null;
            u = Add(p+Vector3.up, 3, Loc.T("Open the vault"), () =>
            {
                Drop(u);
                Person("Clerk", Places.Free(p, 3), Yaw(Kit.Flat(Hero.transform.position-p)));
                Prop("city/cafe_table", Places.Free(p+Vector3.right*1.4f, 2));
                Talk("ch3_vault", () =>
                {
                    if (People.TryGetValue("Clerk", out var c) && c) c.Walk(new[] { P("customs_door")+Vector3.back*4, P("customs_door")+Vector3.forward*3, P("customs_gate") }, 1.5f, () => c.gameObject.SetActive(false));
                    Report("ch3.vault");
                });
            });
        }

        // ---- out
        void Out()
        {
            if (Run.Extra("quiet") != BonusState.Failed) C.Do("ch3.quiet");
            else if (!Alarm)
            {
                Vector3 e = Vector3.Lerp(P("customs_yard"), P("customs_exit"), .6f);
                for (int i = 0; i < 2; i++) Own(Troops.Spawn(i == 0 ? Troop.Shield : Troop.Rifle, Places.Free(e+Vector3.back*(i*4)), 90), true);
                Alarm = true;
            }
            Vector3 p = P("customs_exit");
            StartCoroutine(Leaving(p));
        }
        System.Collections.IEnumerator Leaving(Vector3 p)
        {
            while (Kit.Flat(Hero.transform.position-p).magnitude > 7 || Mathf.Abs(Hero.transform.position.y-p.y) > 12) yield return null;
            Alarm = false;
            ClearFoes();
            guards.Clear();
            Game.Status = null;
            Vector3 q = Places.Free(p, 4);
            Person("Rook", q, 90);
            Put(Places.Free(q+Vector3.right*2.3f, 3), 270);
            Talk("ch3_out", () => Report("ch3.out"));
        }

        public override void Clean()
        {
            Alarm = false;
            guards.Clear();
            base.Clean();
        }
        public override string Closing() => C.Deed("ch3.quiet")
            ? Loc.T("The guards are still untying each other. The old cistern lies under the old town.")
            : Loc.T("Saltgate will need new windows. The old cistern lies under the old town.");
    }
}
