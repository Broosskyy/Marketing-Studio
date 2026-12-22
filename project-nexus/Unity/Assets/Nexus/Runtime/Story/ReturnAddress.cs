using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Chapter two: Ondra, the scanner that does not lie, a car chase after a white van, and what to do with Teo.</summary>
    public sealed class ReturnAddress : MissionScene
    {
        Van van;
        ChasePace pace;
        World.PathDef road;
        int crateHits;
        float throwT;
        float pulse;
        float hintT;
        float home;
        int drones;
        Vector3 carAt;
        readonly HashSet<string> said = new HashSet<string>();
        readonly List<Cargo> cargo = new List<Cargo>();
        public Van Target => van;
        public ChasePace Pace => pace;
        public float Gap => van ? Distance(van.transform.position) : 0;

        public override void Enter(MissionStep s)
        {
            road = Places.Chase;
            home = World.Nearest(road, new Vector3(-30, 0, -205));
            switch (s.Id)
            {
                case "brief": Brief(); break;
                case "garage": Garage(); break;
                case "drive": Drive(); break;
                case "chase": Chase(); break;
                case "teo": Stop(); break;
            }
        }

        // ---- Ondra
        void Brief()
        {
            Vector3 p = World.On("npc_mission");
            if (Distance(p) > 12) Put(Places.Free(p+Quaternion.Euler(0, World.Yaw("npc_mission"), 0)*Vector3.forward*2.2f), World.Yaw("npc_mission")+180, Hero.Form == Form.Civilian ? Form.Civilian : Form.Suit);
            People["Ondra"] = Aftermath.Borrow("Ondra");
            Talk("ch2_brief", () => Report("ch2.brief"));
        }

        void Garage()
        {
            if (Fresh) Put(Places.Free(World.On("garage_door")+Vector3.left*3), World.Yaw("garage_door")+180);
            Vector3 p = Places.Spot("ch2_scanner");
            var post = Prop("city/holo_terminal", p, Places.Yaw("ch2_scanner"));
            Spots["ch2_scanner"] = () => p+Vector3.up*1.6f;
            Use read = null;
            read = Add(p+Vector3.up, 3, Loc.T("Read the scanner"), () =>
            {
                Drop(read);
                Sfx.Play("ui_open", p);
                Fx.Ring(p+Vector3.up*1.4f, Vector3.up, .2f, 2, .6f, Fx.Teal, Fx.White);
                Talk("ch2_scan", () => Report("ch2.scan"));
            });
            Vector3 q = Places.Spot("ch2_locker");
            float yaw = Places.Yaw("ch2_locker");
            var box = Kit.Child(Stage, "locker");
            box.SetPositionAndRotation(q, Quaternion.Euler(0, yaw, 0));
            var body = Build.Box(box, "body", q+Vector3.up*1.05f, new Vector3(1.2f, 2.1f, .5f), "steel_dark");
            body.rotation = box.rotation;
            for (int i = -1; i < 2; i += 2)
            {
                var door = Build.Box(box, "door", q+box.right*i*.3f+box.forward*.27f+Vector3.up*1.05f, new Vector3(.56f, 1.9f, .04f), i < 0 ? "patina" : "steel", false);
                door.rotation = box.rotation;
            }
            Sign("locker", Loc.T("Locker 44"), "eye", q, new Color(.6f, .85f, .9f));
            Use open = null;
            open = Add(q+Vector3.up+box.forward*.4f, 2.6f, Loc.T("Look into locker 44"), () =>
            {
                Drop(open);
                Sfx.Play("door_car", q, .6f);
                Report("ch2.locker");
                C.Do("ch2.locker");
                Talk("ch2_locker", null);
            }, () => !C.Deed("ch2.locker"));
        }

        // ---- to the harbour
        void Park()
        {
            Vector3 p = World.Along(road, home, out var d);
            Traffic.Closed = road;
            var go = new GameObject("van");
            go.transform.SetParent(Stage, false);
            van = go.AddComponent<Van>();
            van.Place(road, home);
            Spots["ch2_van"] = () => van ? van.Center+Vector3.up*1.8f : (Vector3?)null;
            Spots["ch2_car"] = () => Game.Car.Center+Vector3.up*1.4f;
            Sign("van", Loc.T("White van"), "car", p, new Color(1, .4f, .35f), van.transform);
        }

        void Drive()
        {
            if (Fresh) Put(Places.Free(World.On("garage_door")+Vector3.left*2), World.Yaw("garage_door")+180);
            if ((Game.Car.transform.position-World.On("car_spawn")).magnitude > 90) Game.Car.Recover();
            Park();
            Hud.Help(Loc.F("{0} board the car", Controls.Key("use")));
        }

        // ---- the chase
        void Chase()
        {
            bool far = !van || Gap > 80;
            if (Fresh || far)
            {
                if (!van) Park();
                van.Place(road, home);
                Vector3 p = World.Along(road, home-34, out var d);
                Put(p+Vector3.up*.2f, Yaw(d));
                Game.Car.Place(p, Yaw(d));
                Game.Car.Enter();
            }
            crateHits = 0;
            drones = 0;
            Game.Car.Armor = Game.Car.MaxArmor;
            carAt = Game.Car.transform.position;
            pulse = 0;
            throwT = 5;
            said.Clear();
            Life.Panic = false;
            pace = new ChasePace(Level, 62);
            Traffic.Closed = road;
            van.Run();
            Call("ch2_run");
            Sfx.Song("race_loop");
            Hud.Banner(Loc.T("PULL OVER"), Loc.T("Ram, shoot or stun the van"));
            Hud.Help(Loc.F("{0} boost  ·  {1} EMP  ·  ram the van", Controls.Key("boost"), Controls.Key("skill3")));
            Game.Status = () => Loc.F("Distance {0} m     Van {1}%     EMP {2}", Mathf.RoundToInt(Gap), Mathf.CeilToInt(van ? van.Ratio*100 : 0), pulse > 0 ? Mathf.CeilToInt(pulse).ToString() : Loc.T("ready"));
        }
        void Once(string talk)
        {
            if (said.Add(talk)) Call(talk);
        }

        public override void Tick(float dt)
        {
            if (At("drive"))
            {
                if (Vehicle.Now == Game.Car) Report("ch2.car");
                if (Gap < 46 && Run.Count("car") > 0) Report("ch2.spot");
                else if (Gap < 40 && !Vehicle.Now)
                {
                    Report("ch2.car");
                    Report("ch2.spot");
                }
                if (Gap < 110) Once("ch2_spot");
                return;
            }
            if (!At("chase") || !van) return;
            float gap = Gap;
            Vector3 mine = Game.Car.transform.position;
            if (!Vehicle.Now && (mine-carAt).magnitude > 25)
            {
                Run.Fail(Loc.T("The Kestrel is wrecked"));
                return;
            }
            carAt = mine;
            van.Drive(pace.Speed(gap, van.Bend, van.Ratio), dt);
            hintT -= dt;
            if (gap > Level.Leash*.62f && hintT <= 0)
            {
                hintT = 14;
                Call("ch2_gap");
            }
            if (pace.Tick(gap, dt))
            {
                Run.Fail(Loc.T("The van got away"));
                return;
            }
            Throw(dt, gap);
            Pulse(dt, gap);
            if (van.Ratio < .7f && drones == 0) Wave();
            if (van.Ratio < .36f && drones == 1) Wave();
            if (van.Ratio < .5f) Once("ch2_half");
            if (van.Ratio > 0) return;
            van.Halt();
            Traffic.Closed = null;
            Hero.Invulnerable = 2;
            Run.Extra("dodge", crateHits <= 2);
            foreach (var c in cargo) if (c) Destroy(c.gameObject);
            cargo.Clear();
            ClearFoes();
            Game.Status = null;
            Hud.Help("");
            Report("ch2.caught");
        }

        void Throw(float dt, float gap)
        {
            throwT -= dt;
            if (throwT > 0 || gap > 75 || gap < 7) return;
            bool barrel = van.Ratio < .55f && Kit.Chance(.5f);
            throwT = Kit.R(1.7f, 2.8f)/Mathf.Lerp(1, Level.EnemyDamage, .5f);
            Once(barrel ? "ch2_barrels" : "ch2_crates");
            var c = Cargo.Throw(Stage, van.transform.TransformPoint(new Vector3(0, 1.3f, -2.9f)), -van.transform.forward*9+van.transform.right*Kit.R(-4.5f, 4.5f)+Vector3.up*4.5f+van.Velocity*.35f, barrel);
            c.Struck = power =>
            {
                crateHits++;
                Hud.Note(Loc.F("Crate on the hood: {0}", crateHits));
            };
            cargo.Add(c);
        }

        void Wave()
        {
            drones++;
            Once("ch2_drones");
            for (int i = 0; i < 1+drones; i++)
            {
                var f = Troops.Spawn(Troop.Scout, van.transform.position+van.transform.right*(i*5-3)+Vector3.up*3, 0);
                Own(f, true);
            }
        }

        /// <summary>The Kestrel carries a pulse that stalls engines ahead of it.</summary>
        void Pulse(float dt, float gap)
        {
            pulse -= dt;
            if (pulse > 0 || !Vehicle.Now || !Controls.Down("skill3")) return;
            pulse = 9;
            Vector3 p = Vehicle.Now.Center;
            Sfx.Play("emp", p);
            Fx.Shell(p, 1, 24, .5f, Fx.Cyan, Fx.White);
            foreach (var f in Foe.All.ToArray()) if ((f.Center-p).magnitude < 24) f.Take(new Hit { Damage = 40, Kind = Element.Shock, FromHero = true, Dir = (f.Center-p).normalized, Point = f.Center });
            if (gap < 26) van.Take(new Hit { Damage = 150, Kind = Element.Shock, FromHero = true, Dir = van.transform.forward, Point = van.Center });
            else Hud.Note(Loc.T("Too far for the EMP"));
        }

        // ---- Teo
        void Stop()
        {
            Life.Panic = true;
            Game.Music();
            if (!van) Park();
            if (Fresh) van.Wreck(road, home+30);
            Later(Fresh ? .2f : 1.6f, () =>
            {
                Vector3 v = van.transform.position, r = van.transform.right;
                Vector3 p = Places.Free(v+r*3.4f, 4);
                var teo = Person("Teo", p, Yaw(r));
                var rook = Person("Rook", Places.Free(p+r*2.6f-van.transform.forward*3.4f, 3), Yaw(-r));
                Put(Places.Free(p+r*2.4f+van.transform.forward*.6f, 3), Yaw(-r));
                teo.Look(Hero.transform.position);
                rook.Look(p);
                Talk("ch2_teo", () =>
                {
                    Life.Panic = false;
                    Report("ch2.talk");
                });
            });
        }

        public override void Clean()
        {
            Life.Panic = false;
            Traffic.Closed = null;
            cargo.Clear();
            van = null;
            base.Clean();
        }
        public override string Closing() => C.Chose("ch2.fate", "free")
            ? Loc.T("Teo is hiding behind the Parcel Garage and says thank you by not saying anything. Saltgate is marked on your map.")
            : Loc.T("Teo is sitting in Rook's cell and asks for milk. Saltgate is marked on your map.");
    }

    /// <summary>The getaway van. Follows the road by itself, can be rammed, shot at and stalled.</summary>
    public sealed class Van : MonoBehaviour, ITarget
    {
        const float Max = 1000;
        float health = Max;
        float d, speed, stall, hurt, swerve;
        bool running;
        World.PathDef road;
        Rigidbody body;
        AudioSource engine;
        NxModel model;

        public int Side => 1;
        public bool Alive => this && running && health > 0;
        public Vector3 Center => transform.position+Vector3.up*1.2f;
        public float Radius => 1.9f;
        public int Surface => 2;
        public float Ratio => Mathf.Clamp01(health/Max);
        public Vector3 Velocity => transform.forward*speed;
        /// <summary>Metres along the road.</summary>
        public float Along => d;
        public float Bend { get; private set; }
        public float Speed => speed;

        void Awake()
        {
            model = Kit.Spawn("vehicles/traffic_van", transform, s => s == "car_paint" ? Kit.Mat("ceramic_white") : null);
            foreach (var c in model.GetComponentsInChildren<Collider>()) Destroy(c);
            var b = gameObject.AddComponent<BoxCollider>();
            b.center = new Vector3(0, 1.25f, 0);
            b.size = new Vector3(2.1f, 2.1f, 5);
            body = gameObject.AddComponent<Rigidbody>();
            body.isKinematic = true;
            body.interpolation = RigidbodyInterpolation.Interpolate;
            foreach (var t in GetComponentsInChildren<Transform>()) t.gameObject.layer = L.Vehicle;
            engine = Sfx.Loop("engine_low", transform, 9);
            Combat.Targets.Add(this);
        }
        void OnDestroy() => Combat.Targets.Remove(this);

        public void Place(World.PathDef path, float at)
        {
            road = path;
            d = at;
            speed = 0;
            health = Max;
            running = false;
            Pose(true);
        }
        public void Run() => running = true;
        public void Halt()
        {
            running = false;
            speed = 0;
            engine.volume = 0;
            Fx.Explode(Center+transform.forward*2, 2.5f, Boom.Fire);
            Sfx.Play("crash", Center);
            Cam.Quake(Center, .5f, 50);
            transform.rotation *= Quaternion.Euler(0, 24, 0);
            body.rotation = transform.rotation;
            engine.volume = 0;
        }
        public void Wreck(World.PathDef path, float at)
        {
            Place(path, at);
            health = 0;
            transform.rotation *= Quaternion.Euler(0, 24, 0);
            body.rotation = transform.rotation;
        }

        public void Drive(float want, float dt)
        {
            if (!running || dt <= 0) return;
            World.Along(road, d+6, out var near);
            World.Along(road, d+14+speed*.9f, out var far);
            Bend = Vector3.Angle(near, far);
            stall -= dt;
            if (stall > 0) want = 6;
            speed = Mathf.MoveTowards(speed, want, (speed < want ? 13 : 24)*dt);
            d = Mathf.Repeat(d+speed*dt, road.Length);
            swerve = Mathf.MoveTowards(swerve, 0, dt*2);
            engine.volume = .6f*Sfx.Effects;
            engine.pitch = .7f+speed/50;
            Pose(false);
            if (Ratio < .5f && Kit.Chance(dt*14)) Fx.Emit(Puff.Smoke, Center+transform.forward*2.2f, Vector3.up, .4f, 1, 1.5f, 1, 1.4f, new Color(.25f, .24f, .23f, .6f));
        }

        void Pose(bool jump)
        {
            Vector3 p = World.Along(road, d, out var f);
            Vector3 r = Vector3.Cross(Vector3.up, f);
            p += r*(Mathf.Sin(d*.021f)*1.6f+Mathf.Sin(Time.time*9)*swerve);
            if (Kit.Ground(p, out var h, 2.5f, 5) && !h.collider.GetComponentInParent<Van>()) p.y = h.point.y;
            Vector3 up = Kit.Ground(p, out h, 2, 4) ? h.normal : Vector3.up;
            var q = Quaternion.LookRotation(Vector3.ProjectOnPlane(f, up), up)*Quaternion.Euler(0, Mathf.Sin(Time.time*8)*swerve*6, 0);
            transform.SetPositionAndRotation(p, jump ? q : Kit.Damp(transform.rotation, q, 8, Time.deltaTime));
            body.position = transform.position;
            body.rotation = transform.rotation;
        }

        public bool Take(Hit h)
        {
            if (!Alive || Time.time < hurt) return false;
            float dmg = h.Damage;
            if (h.Kind == Element.Shock)
            {
                stall = 2.6f;
                Fx.Beam(Center, Center+Vector3.up*3, .2f, .3f, Fx.Cyan, Fx.White, true);
                hurt = Time.time+.25f;
            }
            else if (h.Kind == Element.Impact)
            {
                dmg = Mathf.Clamp(dmg, 60, 190);
                hurt = Time.time+.7f;
                Hud.Note(Loc.F("Rammed: -{0}%", Mathf.RoundToInt(dmg/Max*100)));
            }
            else dmg *= .3f;
            health = Mathf.Max(0, health-dmg/Director.Level.EnemyHealth);
            swerve = Mathf.Min(1, swerve+.4f);
            Sfx.Play("hit_metal", h.Point == default ? Center : h.Point, .7f);
            return true;
        }
    }

    /// <summary>A crate or fuel drum on the road. Slows whoever drives into it.</summary>
    public sealed class Cargo : MonoBehaviour
    {
        public System.Action<float> Struck;
        Vector3 v;
        bool barrel, down;
        float age;
        public static Cargo Throw(Transform parent, Vector3 p, Vector3 v, bool barrel)
        {
            var t = Kit.Child(parent, "cargo");
            t.position = p;
            var m = Kit.Spawn(barrel ? "city/canister" : "city/crate", t);
            foreach (var x in m.GetComponentsInChildren<Collider>()) Destroy(x);
            m.transform.localScale = Vector3.one*(barrel ? 1.3f : 1.15f);
            var c = t.gameObject.AddComponent<Cargo>();
            c.v = v;
            c.barrel = barrel;
            return c;
        }
        void Update()
        {
            float dt = Time.deltaTime;
            age += dt;
            if (age > 9)
            {
                Destroy(gameObject);
                return;
            }
            if (!down)
            {
                v.y -= 18*dt;
                transform.position += v*dt;
                transform.Rotate(260*dt, 90*dt, 0);
                if (v.y < 0 && Kit.Ground(transform.position, out var g, .8f, .6f))
                {
                    transform.position = g.point;
                    transform.rotation = Quaternion.Euler(0, Kit.R(0, 360), barrel ? 90 : 0);
                    down = true;
                    Sfx.Play("crate_break", g.point, .5f);
                    if (barrel) Fx.Ring(g.point+Vector3.up*.1f, Vector3.up, .5f, 4, 1, Fx.Coral, Fx.Amber);
                }
            }
            var car = Vehicle.Now;
            Vector3 at = car ? car.Center : Game.Hero.Center;
            if ((at-transform.position).magnitude > (barrel ? 3.4f : 2.4f)) return;
            if (barrel) Fx.Explode(transform.position+Vector3.up*.5f, 4);
            else
            {
                Fx.Emit(Puff.Chip, transform.position+Vector3.up*.5f, Vector3.up, .7f, 26, 7, .16f, 1.4f, new Color(.75f, .55f, .34f), .4f);
                Sfx.Play("crate_break", transform.position);
            }
            Cam.Quake(transform.position, .4f, 20);
            if (car && car.B) car.B.linearVelocity *= barrel ? .6f : .78f;
            if (car) car.Take(new Hit { Damage = (barrel ? 70 : 30)*Director.Level.EnemyDamage, Dir = v.normalized, Point = transform.position });
            Struck?.Invoke(barrel ? 2 : 1);
            Destroy(gameObject);
        }
    }
}
