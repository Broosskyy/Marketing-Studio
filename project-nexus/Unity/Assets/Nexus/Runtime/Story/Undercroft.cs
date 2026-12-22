using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Chapter four: a flooded cistern without the suit. Light over mirrors, water under rafts, a jump course, and the engine that wakes something up.</summary>
    public sealed class Undercroft : MissionScene
    {
        /// <summary>Hero height below which she is in the water.</summary>
        const float Wet = -.6f;
        const float Walk = 1, High = 4;
        public LightPath Mirrors { get; private set; }
        public WaterWorks Water { get; private set; }
        readonly List<Transform> stands = new List<Transform>();
        readonly List<Transform> beams = new List<Transform>();
        readonly Raft[] rafts = new Raft[2];
        Transform lens, relay, last;
        Vector3 o;
        Vector3 safe;
        float safeT;
        int falls;
        bool inside;
        bool power;
        bool awake;
        float swarm;
        int wave;
        Transform rings;
        readonly List<Clamp> clamps = new List<Clamp>();
        int lastFacing;

        /// <summary>True while the engine keeps the suit folded.</summary>
        public static bool NoSuit { get; private set; }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() => NoSuit = false;

        Vector3 At3(float x, float y, float z) => o+new Vector3(x, y, z);
        public Vector3 Origin => o;
        public float RaftHeight(int i) => rafts[i].transform.position.y;
        public bool Lit { get; private set; }

        public override void Enter(MissionStep s)
        {
            o = Places.Spot("undercroft_origin");
            o.y = 0;
            if (World.Has("undercroft_origin")) o = World.At("undercroft_origin");
            if (s.Id == "down")
            {
                Door();
                return;
            }
            if (!inside) Make(s.Id);
            Spots["undercroft_lens"] = () => lens.position;
            Spots["undercroft_tunnel"] = () => At3(15, High+1.5f, 22);
            Spots["undercroft_hall"] = () => At3(0, High+1.5f, 44);
            Spots["undercroft_engine"] = () => At3(0, 4, 27);
            Spots["ch4_clamp"] = NextClamp;
            switch (s.Id)
            {
                case "light": Call("ch4_light"); break;
                case "valves": Call("ch4_valves"); break;
                case "climb": Call("ch4_climb"); break;
                case "engine": Barrier(false); break;
                case "clamps": Clamps(); break;
                case "choice": Choice(); break;
            }
        }

        // ---- outside
        void Door()
        {
            inside = false;
            NoSuit = false;
            Vector3 p = Places.Spot("undercroft_door");
            if (Fresh && Distance(p) > 8) Put(Places.Free(p+Quaternion.Euler(0, Places.Yaw("undercroft_door"), 0)*Vector3.back*2), 0);
            Call("ch4_door");
            Use u = null;
            u = Add(p+Vector3.up, 4, Loc.T("Climb down"), () =>
            {
                Drop(u);
                Radio.Silence();
                Hud.Fade(() =>
                {
                    Make("light");
                    Hero.Change(Form.Suit, true);
                    NoSuit = false;
                    Talk("ch4_down", () =>
                    {
                        Sfx.Play("suit_off", Hero.Center);
                        Hero.Change(Form.Civilian, true);
                        NoSuit = true;
                        Report("ch4.down");
                    });
                });
            });
        }

        // ---- the space
        void Make(string step)
        {
            inside = true;
            falls = Fresh ? falls : 0;
            Mirrors = null;
            Lit = false;
            awake = step == "clamps" || step == "choice";
            NoSuit = !awake;
            Vector3 p = step == "light" ? At3(-3.2f, Walk, -46) : step == "valves" ? At3(-16, Walk, -2) : step == "climb" ? At3(17, High, 20) : step == "engine" ? At3(4, High, 46) : At3(0, Walk, 18);
            Put(p, step == "engine" ? 180 : 0, awake ? Form.Suit : Form.Civilian);
            safe = p;
            machine = Own("fold_engine", At3(0, Walk, 27));
            if (!machine) Lights();
            if (!Own("uc_water", o)) Build.Box(Stage, "water", At3(0, -1.25f, 0), new Vector3(80, .1f, 116), "water", false).gameObject.layer = L.World;
            Lend();
            Quay();
            // the way from the landing to the first walkway
            var s = Platform("city/pk_platform_c", At3(-3.5f, Walk, -34.7f));
            var m = s.gameObject.AddComponent<Slider>();
            m.By = new Vector3(0, 0, 7.1f);
            m.Period = 7;
            bool lit = step != "light";
            MakeMirrors(lit);
            MakeWater(step);
            MakeCourse();
            MakeEngine();
            if (step == "light" || step == "valves" || step == "climb") Barrier(true);
        }
        // ---- parts the world brings along
        NxModel machine;
        readonly List<GameObject> lent = new List<GameObject>();
        /// <summary>A movable part of the finished cistern, or null as long as there is only the stand-in room.</summary>
        static NxModel Own(string name, Vector3 near)
        {
            foreach (var m in World.Named) if (m && m.gameObject.activeSelf && m.name.EndsWith(name) && (m.transform.position-near).magnitude < 5) return m;
            return null;
        }
        /// <summary>The mirrors of the room step aside for those of the mission, which stand where the columns leave a way for the light.</summary>
        void Lend()
        {
            foreach (var m in World.Named)
            {
                if (!m || !m.name.EndsWith("uc_mirror") || !m.gameObject.activeSelf || (m.transform.position-o).magnitude > 80) continue;
                m.gameObject.SetActive(false);
                lent.Add(m.gameObject);
            }
        }
        /// <summary>A landing in front of the right shaft, and a curtain of light over the stairs so that the water is the way up.</summary>
        void Quay()
        {
            Build.Box(Stage, "quay", At3(29, -1, 21), new Vector3(10, 4, 14), "limestone_dark");
            Build.Box(Stage, "curtain", At3(-26.5f, 4.5f, 11.2f), new Vector3(5.4f, 7, .2f), "hologram");
            Build.Box(Stage, "curtain", At3(-29.15f, 4.5f, 14.2f), new Vector3(.2f, 7, 6), "hologram");
        }
        void Lights()
        {
            foreach (var p in new[] { At3(0, 9, -44), At3(-24, 9, -20), At3(24, 9, -20), At3(-28, 8, 2), At3(28, 8, 8), At3(-27, 11, 25), At3(15, 11, 22), At3(0, 12, 46) })
            {
                var l = Kit.Child(Stage, "lamp").gameObject.AddComponent<Light>();
                l.transform.position = p;
                l.type = LightType.Point;
                l.range = 26;
                l.intensity = 7;
                l.color = new Color(1, .82f, .58f);
                l.shadows = LightShadows.None;
            }
        }
        /// <summary>A platform that carries whoever stands on it.</summary>
        NxModel Platform(string model, Vector3 p)
        {
            // The stone platform of the finished cistern measures 4.4 m.
            var m = Kit.Has("city/uc_platform") ? Prop("city/uc_platform", p, 0, (model.EndsWith("_a") ? 4 : 3)/4.4f) : Prop(model, p);
            foreach (var c in m.GetComponentsInChildren<MeshCollider>()) c.convex = true;
            var b = m.gameObject.AddComponent<Rigidbody>();
            b.isKinematic = true;
            return m;
        }

        // ---- mirrors
        void MakeMirrors(bool solved)
        {
            stands.Clear();
            beams.Clear();
            var at = Stands;
            lens = Lens(At3(-29, Walk+1.6f, 3));
            for (int i = 0; i < 3; i++)
            {
                int k = i;
                stands.Add(Stand(at[i]));
                Add(at[i]+Vector3.up, 2.6f, Loc.T("Turn the mirror"), () => Turn(k), () => !Lit);
            }
            Physics.SyncTransforms();
            Mirrors = new LightPath(3, Clear);
            int[] first = { 1, 0, 0 };
            for (int i = 0; i < 3; i++) Mirrors.Facing[i] = first[i];
            if (solved)
            {
                int[] goal = { 1, 2, LightPath.Lens };
                for (int i = 0; i < 3; i++) while (Mirrors.Target(i) != goal[i]) Mirrors.Turn(i);
                Lit = true;
            }
            if (Mirrors.Solution() == 0) Debug.LogError("Nexus: the mirrors of the Undercroft cannot reach the lens");
            Shine();
        }
        /// <summary>Between the columns: from each mirror the light reaches exactly the next one.</summary>
        public Vector3[] Stands => new[] { At3(-14, Walk, -22), At3(11.5f, Walk, -4), At3(-14.5f, Walk, 10) };
        Vector3 Eye(int i) => i == LightPath.Lens ? lens.position : stands[i].position+Vector3.up*1.6f;
        bool Clear(int a, int b)
        {
            Vector3 p = Eye(a), q = Eye(b), d = (q-p).normalized;
            return !Physics.Linecast(p+d*.6f, q-d*.6f, 1 << L.World, QueryTriggerInteraction.Ignore);
        }
        Transform Stand(Vector3 p)
        {
            var t = Kit.Child(Stage, "mirror");
            t.position = p;
            if (Kit.Has("city/uc_mirror"))
            {
                Prop("city/uc_mirror", p, 0, .85f, t);
                return t;
            }
            var foot = Build.Box(t, "foot", p+Vector3.up*.45f, new Vector3(.5f, .9f, .5f), "limestone_dark", false);
            foot.gameObject.layer = L.World;
            Build.Box(t, "frame", p+Vector3.up*1.6f, new Vector3(1.5f, 1.3f, .1f), "brass", false);
            Build.Box(t, "glass", p+Vector3.up*1.6f+Vector3.forward*.06f, new Vector3(1.3f, 1.1f, .04f), "steel", false);
            return t;
        }
        Transform Lens(Vector3 p)
        {
            var t = Kit.Child(Stage, "lens");
            t.position = p;
            Build.Box(t, "stem", p+Vector3.down*1.1f, new Vector3(.4f, 1.2f, .4f), "brass", false);
            var s = Fx.Surface(t, Fx.Sphere, 0, Fx.Amber*.5f, Fx.Teal*.5f, Vector4.zero, .3f);
            s.transform.localScale = Vector3.one*1.1f;
            return t;
        }
        void Turn(int i)
        {
            Mirrors.Turn(i);
            Sfx.Play("servo", stands[i].position, .8f, .8f);
            Shine();
            if (!Lit || !At("light")) return;
            Sfx.Ui("ui_reward");
            Fx.Shell(lens.position, .5f, 5, .8f, Fx.White, Fx.Amber);
            Call("ch4_lit");
            Later(1.2f, () => Report("ch4.light"));
        }
        /// <summary>Draws the light along the mirrors.</summary>
        void Shine()
        {
            foreach (var b in beams) Destroy(b.gameObject);
            beams.Clear();
            for (int i = 0; i < 3; i++)
            {
                Vector3 d = Kit.Flat(Eye(Mirrors.Target(i))-Eye(i));
                if (d.sqrMagnitude > .01f) stands[i].rotation = Quaternion.LookRotation(d);
            }
            Beam(Eye(0)+Vector3.up*18, Eye(0));
            var way = Mirrors.Trace(out bool lit, out int blocked);
            for (int i = 0; i+1 < way.Count; i++) Beam(Eye(way[i]), Eye(way[i+1]));
            int end = way[way.Count-1];
            if (lit) Beam(Eye(end), lens.position);
            else if (blocked != -1)
            {
                Vector3 p = Eye(end), d = (Eye(blocked)-p).normalized;
                Vector3 q = Physics.Raycast(p+d*.6f, d, out var h, 90, 1 << L.World, QueryTriggerInteraction.Ignore) ? h.point : Eye(blocked);
                Beam(p, q);
                Fx.Flare(q, 1.2f, .4f, Fx.Amber, Fx.White);
            }
            if (lit) Lit = true;
            if (Lit && relay) Beam(lens.position, relay.position+Vector3.up*1.6f);
            if (power) Beam(relay.position+Vector3.up*1.6f, last.position);
        }
        void Beam(Vector3 a, Vector3 b)
        {
            var t = Build.Box(Stage, "light", (a+b)/2, Vector3.one, "lamp_warm", false);
            t.rotation = Quaternion.LookRotation(b-a);
            t.localScale = new Vector3(.09f, .09f, (b-a).magnitude);
            t.GetComponent<MeshRenderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            beams.Add(t);
        }

        // ---- valves and rafts
        void MakeWater(string step)
        {
            Water = new WaterWorks();
            rafts[0] = Raft.Make(Platform("city/pk_platform_a", At3(-31.7f, Walk, 15.5f)), new Vector3(1.15f, 1, .72f));
            rafts[1] = Raft.Make(Platform("city/pk_platform_a", At3(22, Walk, 22)), new Vector3(.96f, 1, 1.5f));
            Valve(0, Places.Spot("undercroft_valve_1"), Loc.T("main valve"));
            Valve(1, Places.Spot("undercroft_valve_2"), Loc.T("right shaft"));
            Valve(2, Places.Spot("undercroft_valve_3"), Loc.T("reservoir"));
        }
        void Valve(int i, Vector3 p, string name)
        {
            var own = Own("uc_valve", p);
            Transform wheel = own ? own.Node("wheel") : null;
            if (!wheel)
            {
                Build.Box(Stage, "valve", p+Vector3.up*.6f, new Vector3(.35f, 1.2f, .35f), "iron_black", false);
                var ring = Prop("city/pk_ring", p+Vector3.up*1.3f, Places.Yaw("undercroft_valve_"+(i+1)), .16f);
                foreach (var c in ring.GetComponentsInChildren<Collider>()) Destroy(c);
                wheel = ring.transform;
            }
            var u = Add(p+Vector3.up, 2.8f, "", () =>
            {
                Water.Turn(i);
                Sfx.Play("servo", p, 1, .7f);
                Fx.Emit(Puff.Smoke, p+Vector3.up*1.3f, Vector3.up, .6f, 8, 2, .5f, .8f, new Color(.8f, .9f, .95f, .5f));
                wheel.localRotation *= Quaternion.Euler(0, 0, 45);
                if (Water.Shared) Once();
            }, () => At("valves"));
            u.Label = () => (Water.Open(i) ? Loc.T("Close:") : Loc.T("Open:"))+" "+name;
        }
        bool toldShared;
        void Once()
        {
            if (toldShared) return;
            toldShared = true;
            Call("ch4_flood");
        }

        // ---- the last mirror and the jump course
        void MakeCourse()
        {
            Vector3 p = Places.Spot("undercroft_mirror_4");
            relay = Stand(p);
            last = Lens(At3(0, High+2.4f, 41));
            power = false;
            lastFacing = 0;
            relay.rotation = Quaternion.Euler(0, 90, 0);
            Add(p+Vector3.up, 2.6f, Loc.T("Turn the mirror"), () =>
            {
                lastFacing = (lastFacing+1)%4;
                relay.rotation = Quaternion.Euler(0, 90, 0);
                Sfx.Play("servo", p, .8f, .8f);
                if (lastFacing < 3)
                {
                    relay.rotation = Quaternion.Euler(0, 90+lastFacing*70, 0);
                    return;
                }
                relay.rotation = Quaternion.LookRotation(Kit.Flat(last.position-relay.position));
                power = true;
                var s = ferry.gameObject.AddComponent<Slider>();
                s.By = new Vector3(-9, 0, .9f);
                s.Period = 7;
                Fx.Shell(last.position, .5f, 5, .8f, Fx.White, Fx.Teal);
                Sfx.Ui("ui_reward");
                Shine();
            }, () => At("climb") && !power);
            var a = Platform("city/pk_platform_c", At3(15, High, 33.6f));
            a.gameObject.AddComponent<Crumble>();
            var b = Platform("city/pk_platform_c", At3(14.5f, High, 37.9f));
            ferry = b.transform;
            Shine();
        }
        /// <summary>The platform that only moves with light.</summary>
        Transform ferry;
        public Transform Ferry => ferry;
        public bool Powered => power;

        // ---- engine
        readonly List<GameObject> barrier = new List<GameObject>();
        void Barrier(bool on)
        {
            foreach (var b in barrier) if (b) Destroy(b);
            if (barrier.Count > 0 && !on)
            {
                Sfx.Play("glass_break", At3(0, 3, 34));
                Fx.Shell(At3(0, 3, 24), 6, 16, .8f, Fx.Teal, Fx.White);
            }
            barrier.Clear();
            if (!on) return;
            void Side(float x, float z, float w, float d) => barrier.Add(Build.Box(Stage, "barrier", At3(x, 6, z), new Vector3(w, 14, d), "hologram").gameObject);
            Side(0, 14.8f, 24.4f, .2f);
            Side(0, 36.2f, 24.4f, .2f);
            Side(-12.2f, 25.5f, .2f, 21.4f);
            Side(12.2f, 25.5f, .2f, 21.4f);
        }
        void MakeEngine()
        {
            Vector3 p = At3(0, Walk, 27);
            rings = Kit.Child(Stage, "rings");
            rings.position = p+Vector3.up*(machine ? 5.2f : 3.6f);
            if (!machine)
            {
                Build.Box(Stage, "base", p+Vector3.up*.4f, new Vector3(5, .8f, 5), "iron_black");
                Build.Box(Stage, "core", p+Vector3.up*3, new Vector3(1.4f, 4.6f, 1.4f), "brass");
            }
            for (int i = 0; i < 3 && !machine; i++)
            {
                var r = Prop("city/pk_ring", rings.position, 0, .55f+i*.17f, rings);
                foreach (var c in r.GetComponentsInChildren<Collider>()) Destroy(c);
                r.transform.localRotation = Quaternion.Euler(i*60, i*40, 0);
            }
            var s = Fx.Surface(rings, Fx.Sphere, 0, Fx.Amber*.9f, Fx.Violet*.6f, Vector4.zero, .3f);
            s.transform.localScale = Vector3.one*3;
            var l = Kit.Child(rings, "glow").gameObject.AddComponent<Light>();
            l.type = LightType.Point;
            l.range = 24;
            l.intensity = 14;
            l.color = Fx.Amber;
        }

        Vector3? NextClamp()
        {
            foreach (var c in clamps) if (c && c.Alive) return c.Center;
            return null;
        }

        void Swarm()
        {
            wave++;
            for (int i = 0; i < 2+wave; i++)
            {
                Vector3 p = At3(0, Walk, 24)+Quaternion.Euler(0, i*360f/(2+wave)+wave*30, 0)*Vector3.forward*7.5f;
                if (wave%2 == 0 && i == 0) Enemy<Lancer>(p, 0, true);
                else Enemy<Skitter>(p, 0, true);
            }
        }
        void Wake()
        {
            awake = true;
            Hero.Invulnerable = 6;
            Hero.Heal(999);
            Game.Slow(.3f, .8f);
            Talk("ch4_wake", () =>
            {
                Game.Profile.Raise(Campaign.Ascend);
                NoSuit = false;
                Hero.Change(Form.Suit, true);
                Hero.Ult = 1;
                Hero.Change(Form.Ascended);
                Hero.Invulnerable = 5;
                foreach (var f in Foe.All.ToArray()) if (f.transform.IsChildOf(Stage)) f.Take(new Hit { Damage = 2000, FromHero = true, Kind = Element.Energy, Dir = (f.Center-Hero.Center).normalized, Push = 20, Point = f.Center });
                Sfx.Ui("stinger_suit");
                Look.Exposure = .9f;
                Hud.Banner(Loc.T("ASCENDED"), Loc.F("{0} calls the energy form once the ultimate charge is high enough", Controls.Key("ascend")));
                Report("ch4.wake");
            });
        }
        void Clamps()
        {
            if (Fresh)
            {
                Barrier(false);
                Hero.Ult = 1;
                Hero.Change(Form.Ascended);
            }
            Call("ch4_clamps");
            clamps.Clear();
            for (int i = 0; i < 4; i++)
            {
                Vector3 p = At3((i%2 == 0 ? -1 : 1)*7.5f, 7.5f+i, 27+(i < 2 ? -6 : 5));
                var c = Clamp.Make(Stage, p, rings.position, 420*Level.EnemyHealth);
                c.Broken = () => Report("ch4.clamp");
                clamps.Add(c);
            }
            // Clamps that were already broken before a retry stay broken.
            for (int i = 0; i < Run.Count("clamps") && i < 4; i++) Destroy(clamps[i].gameObject);
            swarm = 4;
        }
        void Choice()
        {
            ClearFoes();
            if (Fresh) Barrier(false);
            Later(1.2f, () => Talk("ch4_choice", () =>
            {
                bool stop = C.Chose("ch4.engine", "stop");
                if (stop)
                {
                    foreach (var l in rings.GetComponentsInChildren<Light>()) l.intensity = 1;
                    Sfx.Play("time_slow_out", rings.position);
                }
                else Hero.Ult = 1;
                Report("ch4.choice");
            }));
        }

        public override void Tick(float dt)
        {
            if (!inside) return;
            Spin(dt);
            Vector3 h = Hero.transform.position-o;
            for (int i = 0; i < 2; i++) rafts[i].Want = o.y+1+1.5f*Water.Lift(i);
            if (Hero.Grounded && h.y > .8f)
            {
                safeT += dt;
                if (safeT > .25f && Kit.Ground(Hero.transform.position, out var g, .6f, 1) && !g.collider.GetComponentInParent<Rigidbody>() && !g.collider.GetComponentInParent<Crumble>()) safe = Hero.transform.position;
            }
            else safeT = 0;
            if (h.y < Wet && !Hero.Flying) Splash();
            if (At("valves") && h.y > High-.3f && h.x > 10.3f && h.z > 15 && Hero.Grounded) Report("ch4.valves");
            if (At("climb") && h.y > High-.3f && h.z > 40 && Hero.Grounded) Report("ch4.climb");
            if (At("engine")) Fight(dt, h);
            if (At("clamps"))
            {
                swarm -= dt;
                if (swarm <= 0 && Foes < 3)
                {
                    swarm = 7;
                    Enemy<Kite>(At3(Kit.R(-9, 9), 11, 20), 0, true);
                }
            }
        }
        void Spin(float dt)
        {
            rings.Rotate(12*dt, 34*dt, 5*dt);
            if (!machine) return;
            Turn("ring_a", new Vector3(0, 22, 0));
            Turn("ring_b", new Vector3(31, 0, 0));
            Turn("ring_c", new Vector3(0, 0, 44));
            void Turn(string node, Vector3 speed)
            {
                var n = machine.Node(node);
                if (n) n.Rotate(speed*dt);
            }
        }
        void Fight(float dt, Vector3 h)
        {
            if (Run.Count("near") == 0)
            {
                if (Kit.Flat(h-new Vector3(0, 0, 27)).magnitude < 9.5f && h.y < 3 && !Conversation.Active)
                    Talk("ch4_engine", () =>
                    {
                        Report("ch4.near");
                        wave = 0;
                        Swarm();
                        Call("ch4_swarm");
                        Sfx.Song("combat_base", "combat_top");
                        swarm = 9;
                    });
                return;
            }
            if (awake) return;
            swarm -= dt;
            if (swarm <= 0 || Foes == 0)
            {
                swarm = 9;
                Swarm();
            }
            if (Hero.Health < Hero.MaxHealth*.45f || wave > 3) Wake();
        }
        void Splash()
        {
            falls++;
            Sfx.Play("land_soft", Hero.Center, 1, .6f);
            Fx.Ring(new Vector3(Hero.transform.position.x, o.y-1.1f, Hero.transform.position.z), Vector3.up, .5f, 5, .7f, Fx.White, Fx.Teal);
            Hero.Teleport(safe+Vector3.up*.1f, Cam.Yaw);
            if (falls == 1) Call("ch4_fall");
            if (falls > 1) Run.Extra("dry", false);
        }

        public override void Clean()
        {
            NoSuit = false;
            inside = false;
            toldShared = false;
            clamps.Clear();
            barrier.Clear();
            foreach (var g in lent) if (g) g.SetActive(true);
            lent.Clear();
            relay = null;
            power = false;
            Lit = false;
            stands.Clear();
            beams.Clear();
            base.Clean();
        }
        public override void Done()
        {
            Vector3 p = Places.Spot("undercroft_door");
            Put(Places.Free(p+Quaternion.Euler(0, Places.Yaw("undercroft_door"), 0)*Vector3.back*2), 0);
            base.Done();
        }
        public override string Closing() => Loc.F("The energy form is yours now: {0}. Something large and square is falling on the old town.", Controls.Key("ascend"));
    }

    /// <summary>A raft in a shaft. Rises with the pressure and carries whoever stands on it.</summary>
    public sealed class Raft : Mover
    {
        /// <summary>The water needs a moment, then rises slowly: enough time to run from the valve to the raft.</summary>
        const float Delay = 2.4f, Pace = .5f;
        public float Want = 1;
        float goal = -999, wait;
        public static Raft Make(NxModel m, Vector3 scale)
        {
            m.transform.localScale = Vector3.Scale(m.transform.localScale, scale);
            var r = m.gameObject.AddComponent<Raft>();
            r.Want = m.transform.position.y;
            return r;
        }
        void Update()
        {
            Vector3 p = transform.position;
            if (Mathf.Abs(goal-Want) > .01f)
            {
                goal = Want;
                wait = Delay;
            }
            wait -= Time.deltaTime;
            if (wait > 0 || Mathf.Abs(p.y-Want) < .001f) return;
            p.y = Mathf.MoveTowards(p.y, Want, Time.deltaTime*Pace);
            transform.position = p;
        }
    }

    /// <summary>A machine clamp on the engine. Breaks under fire.</summary>
    public sealed class Clamp : MonoBehaviour, ITarget
    {
        public System.Action Broken;
        float health, max;
        NxModel m;
        public int Side => 1;
        public bool Alive => this && health > 0;
        public Vector3 Center => transform.position;
        public float Radius => 1.2f;
        public int Surface => 2;
        public static Clamp Make(Transform parent, Vector3 p, Vector3 engine, float health)
        {
            var t = Kit.Child(parent, "clamp");
            t.position = p;
            var c = t.gameObject.AddComponent<Clamp>();
            c.health = c.max = health;
            Vector3 d = engine-p;
            t.rotation = Quaternion.LookRotation(d);
            Build.Box(t, "arm", p+d*.35f, new Vector3(.5f, .5f, d.magnitude*.7f), "steel_dark", false).rotation = t.rotation;
            var body = Build.Box(t, "body", p, new Vector3(1.8f, 1.8f, 1.8f), "iron_black");
            body.rotation = t.rotation;
            body.gameObject.layer = L.Foe;
            var s = Fx.Surface(t, Fx.Sphere, 0, Fx.Coral, Fx.Amber, Vector4.zero, .3f);
            s.transform.localScale = Vector3.one*2.3f;
            Combat.Targets.Add(c);
            return c;
        }
        void OnDestroy() => Combat.Targets.Remove(this);
        public bool Take(Hit h)
        {
            if (health <= 0) return false;
            health -= h.Damage;
            if (Settings.Numbers && h.FromHero) Hud.Number(h.Point == default ? Center : h.Point, h.Damage, h.Crit);
            Sfx.Play("hit_metal", Center, .6f);
            if (health > 0) return true;
            Fx.Explode(Center, 3.5f);
            Cam.Quake(Center, .4f, 40);
            Broken?.Invoke();
            Destroy(gameObject);
            return true;
        }
    }
}
