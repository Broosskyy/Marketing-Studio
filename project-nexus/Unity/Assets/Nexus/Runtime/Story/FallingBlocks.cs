using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Chapter five: blocks fall on a street of the old town and become ground. Blows shove them, full rows vanish and strike upward,
    /// raiders fly in formation above, and five people have to get through.
    /// </summary>
    public sealed class FallingBlocks : MissionScene
    {
        public const float Size = 3, Layer = 1.8f;
        public BlockField Field { get; private set; }
        Vector3 origin;
        readonly List<Falling> falling = new List<Falling>();
        readonly List<Walker> walkers = new List<Walker>();
        readonly List<Raider> raiders = new List<Raider>();
        readonly System.Random rng = new System.Random();
        float next, formation, stuck, help;
        int rows, waves;
        bool running;
        Cube hinted;
        /// <summary>The shove the arrow points at.</summary>
        public Advice Hint { get; private set; }
        Transform arrow;
        NxModel helper;
        float clearing;
        static readonly string[] words = { "OLD", "POST", "OFFICE", "ROOF" };
        static readonly string[] tints = { "px_magenta", "px_cyan", "px_lime", "px_yellow", "px_orange", "px_violet" };

        public Vector3 Center(int x, int y, int z) => origin+new Vector3((x+.5f)*Size, y*Layer, (z+.5f)*Size);
        public Cell CellOf(Vector3 p) => new Cell(Mathf.FloorToInt((p.x-origin.x)/Size), Mathf.FloorToInt((p.z-origin.z)/Size));
        public IReadOnlyList<Walker> People5 => walkers;
        Cell Goal => new Cell(Field.Width-1, C.Chose("ch5.help", "teo") ? 7 : 4);

        public override void Enter(MissionStep s)
        {
            Vector3 c = Places.Spot("blocks_center");
            if (Field == null) Set(c);
            Spots["ch5_row"] = () => hinted?.View is StreetBlock b && b ? b.Center+Vector3.up*1.6f : c+Vector3.up*2;
            Spots["ch5_civ"] = NextWalker;
            if (Fresh && s.Id != "arrive") Put(Places.Free(Center(4, 0, 3)), 0);
            switch (s.Id)
            {
                case "arrive":
                    if (Distance(c) > 70) Put(Places.Free(Places.Spot("undercroft_door")+Vector3.back*3), 0);
                    break;
                case "first": First(); break;
                case "call": Ask(); break;
                case "escort": Escort(); break;
                case "spell": Spell(); break;
                case "out": Out(); break;
            }
        }

        void Set(Vector3 c)
        {
            Field = new BlockField();
            origin = new Vector3(c.x-Field.Width*Size/2, c.y, c.z-Field.Length*Size/2);
            Anomaly.Grow(c, 34, 14);
            Life.Panic = true;
            // the raster on the road
            for (int x = 0; x <= Field.Width; x++) Rail(new Vector3(origin.x+x*Size, c.y+.04f, c.z), new Vector3(.06f, .03f, Field.Length*Size));
            for (int z = 0; z <= Field.Length; z++) Rail(new Vector3(c.x, c.y+.04f, origin.z+z*Size), new Vector3(Field.Width*Size, .03f, .06f));
        }
        void Rail(Vector3 p, Vector3 s) => Build.Box(Stage, "raster", p, s, "px_violet", false).gameObject.layer = L.World;

        // ---- steps
        void First()
        {
            running = true;
            next = 2.5f;
            rows = 0;
            // a row that only misses two cubes, so that the rule explains itself
            for (int x = 0; x < 8; x++) if (x != 2 && x != 5) Lay(x, 6, 1);
            Lay(2, 8, 3);
            Lay(5, 4, 4);
            Talk("ch5_start", () => Call("ch5_help"));
            Sfx.Song("combat_base", "combat_top");
        }
        void Ask() => Talk("ch5_call", () => Report("ch5.call"));

        void Escort()
        {
            running = true;
            if (Field.Cubes.Count < 8)
            {
                for (int x = 0; x < 7; x++) for (int k = 0; k < 2; k++) Lay(x, 9, x+k);
                for (int x = 1; x < 8; x++) for (int k = 0; k < 2; k++) Lay(x, 6, x+k+2);
            }
            walkers.Clear();
            string[] who = { "Baker", "Child", "Retiree", "Student", "Tourist" };
            for (int i = Run.Count("safe"); i < 5; i++)
            {
                Vector3 p = Places.Free(origin+new Vector3((1.5f+i*1.2f)*Size, 0, Field.Length*Size+1.4f), 3);
                var a = Person(who[i], p, 180);
                a.gameObject.AddComponent<Walker>().Begin(this, a, i, 3+(i-Run.Count("safe"))*13);
                walkers.Add(a.GetComponent<Walker>());
                Sign("civ"+i, Cast.Name(who[i]), "hand", p, new Color(.6f, .95f, .6f), a.transform);
            }
            formation = 6;
            Call("ch5_raiders");
            Help();
        }
        void Spell()
        {
            running = true;
            formation = Mathf.Min(formation, 5);
            Call("ch5_spell");
            Help();
        }
        void Out()
        {
            running = false;
            StopFalling();
            foreach (var r in raiders.ToArray()) if (r) r.Take(new Hit { Damage = 999, Dir = Vector3.up, Point = r.Center });
            Anomaly.Shrink(12);
            Sfx.Ui("stinger_victory", .8f);
            StartCoroutine(Sweep());
        }
        System.Collections.IEnumerator Sweep()
        {
            foreach (var c in Field.Cubes.OrderBy(c => c.Z).ToList())
            {
                Field.Remove(c);
                (c.View as StreetBlock)?.Vanish();
                yield return new WaitForSeconds(.03f);
            }
            yield return new WaitForSeconds(.6f);
            Life.Panic = false;
            Game.Music();
            Vector3 p = Places.Free(Center(4, 0, 6));
            string who = C.Chose("ch5.help", "rook") ? "Rook" : C.Chose("ch5.help", "teo") ? "Teo" : "Ondra";
            Person(who, p, 180);
            Put(Places.Free(p+Vector3.back*2.2f, 3), 0);
            Talk("ch5_out", () => Report("ch5.out"));
        }

        // ---- help: whoever was called shows up and does something
        void Help()
        {
            if (helper) return;
            help = 8;
            Vector3 side = Center(Field.Width, 0, Goal.Z)+Vector3.right*1.6f;
            if (C.Chose("ch5.help", "teo"))
            {
                helper = Prop("vehicles/traffic_van", side+Vector3.right*2.2f, 0);
                Person("Teo", Places.Free(side+Vector3.back*4.5f, 3), 270);
            }
            else if (C.Chose("ch5.help", "ondra")) helper = Prop("vehicles/traffic_van", Center(Field.Width-1, 0, -2), 0, 1.25f);
            else
            {
                helper = Prop("city/holo_terminal", side, 270);
                for (int i = 0; i < (C.Friend("rook") ? 2 : 1); i++) Person(i == 0 ? "Rook" : "Officer", Places.Free(side+Vector3.forward*(3+i*3), 3), 270);
            }
        }
        void Assist(float dt)
        {
            if (!helper) return;
            help -= dt;
            if (C.Chose("ch5.help", "ondra")) Truck(dt);
            else if (help <= 0 && C.Chose("ch5.help", "rook"))
            {
                help = C.Friend("rook") ? 2.2f : 4.5f;
                var r = raiders.FirstOrDefault(x => x && x.Alive);
                if (!r) return;
                foreach (var n in new[] { "Rook", "Officer" })
                {
                    if (!base.People.TryGetValue(n, out var a) || !a) continue;
                    a.Look(r.Center);
                    Fx.Beam(a.Head+Vector3.down*.25f, r.Center, .1f, .12f, Fx.White, Fx.Amber);
                }
                Sfx.Play("shot_vesper", helper.transform.position, .5f);
                r.Take(new Hit { Damage = 45, Dir = Vector3.up, Point = r.Center });
            }
        }
        /// <summary>Ondra's truck keeps the outer lane free.</summary>
        void Truck(float dt)
        {
            if (help > 0) return;
            var t = helper.transform;
            t.position += Vector3.forward*11*dt;
            int z = CellOf(t.position+Vector3.forward*2.5f).Z;
            for (int y = Field.Height-1; y >= 0; y--)
            {
                var c = Field.At(Field.Width-1, y, z);
                if (c == null) continue;
                Field.Remove(c);
                (c.View as StreetBlock)?.Vanish();
                Settle();
                Cam.Quake(t.position, .25f, 30);
            }
            if (z < Field.Length+2) return;
            help = 16;
            Sfx.Play("horn", t.position);
            t.position = Center(Field.Width-1, 0, -2);
        }

        // ---- blocks
        public StreetBlock Lay(int x, int z, int tint)
        {
            var l = Field.Drop(BlockField.Shapes[0], x, z, tint);
            if (l.Count == 0) return null;
            var b = StreetBlock.Make(this, Stage, l[0], tints[tint%tints.Length]);
            Check();
            return b;
        }
        void StopFalling()
        {
            foreach (var f in falling) if (f) Destroy(f.gameObject);
            falling.Clear();
        }
        void Rain(float dt)
        {
            next -= dt;
            if (next > 0) return;
            if (stuck > 24 && BlockHelp.Gap(Field, Threatened) is Cell gap)
            {
                // Nothing has moved for a while: a single stamp falls where it is missing.
                stuck -= 6;
                next = 4;
                falling.Add(Falling.Make(this, Stage, BlockField.Shapes[0], gap, rng.Next(tints.Length), 1.9f));
                return;
            }
            if (Field.Cubes.Count > 46) return;
            float pace = Level.BlockPace*(C.Chose("ch4.engine", "stop") ? .8f : 1.1f);
            next = (At("first") ? 4.2f : 3.1f)/pace;
            int from = At("escort") ? 2 : 1;
            if (!Field.Choose(rng, from, Field.Length-1, out var shape, out var at)) return;
            // Two pieces never aim at the same cells.
            if (falling.Any(f => f && f.Covers(shape, at))) return;
            falling.Add(Falling.Make(this, Stage, shape, at, rng.Next(tints.Length), 1.9f/Mathf.Sqrt(pace)));
        }
        public bool Threatened(int x, int z) => falling.Any(f => f && f.Covers(x, z));
        public void Land(Falling f)
        {
            falling.Remove(f);
            Vector3 h = Hero.transform.position;
            var under = CellOf(h);
            foreach (var c in Field.Drop(f.Shape, f.At.X, f.At.Z, f.Tint))
            {
                StreetBlock.Make(this, Stage, c, tints[f.Tint]);
                Vector3 p = Center(c.X, c.Y, c.Z);
                Fx.Emit(Puff.Dust, p, Vector3.up, 1, 6, 4, .7f, .8f, new Color(.8f, .75f, .7f, .5f));
                if (under.X == c.X && under.Z == c.Z && h.y < p.y+Layer) Squeeze(c);
                foreach (var w in walkers) if (w) w.Struck(c);
            }
            Sfx.Play("boom_small", Center(f.At.X, 0, f.At.Z), .7f, .8f);
            Cam.Quake(Center(f.At.X, 0, f.At.Z), .35f, 34);
            Check();
        }
        /// <summary>Juno was standing there: it hurts and throws her on top.</summary>
        void Squeeze(Cube c)
        {
            Hero.Take(new Hit { Damage = 26*Level.EnemyDamage, Dir = Vector3.up, Push = 4, Kind = Element.Impact, Point = Hero.Center });
            Hero.Teleport(Center(c.X, Field.Top(c.X, c.Z), c.Z)+Vector3.up*.1f, Cam.Yaw);
        }

        /// <summary>A blow against a block. Light ones move it one cell, heavy ones let it slide.</summary>
        public bool Push(Cube c, Vector3 dir, int steps)
        {
            dir = Kit.Flat(dir);
            if (dir.sqrMagnitude < .01f) return false;
            int dx = Mathf.Abs(dir.x) > Mathf.Abs(dir.z) ? (dir.x > 0 ? 1 : -1) : 0, dz = dx == 0 ? (dir.z > 0 ? 1 : -1) : 0;
            int n = Field.Shove(c, dx, dz, steps);
            if (n == 0) return false;
            Settle();
            foreach (var w in walkers) if (w) w.Free();
            Check();
            return true;
        }
        void Settle()
        {
            foreach (var c in Field.Cubes) (c.View as StreetBlock)?.Aim();
        }

        void Check()
        {
            if (clearing > 0 || Field.Full().Count == 0) return;
            clearing = .55f;
            foreach (int z in Field.Full())
                for (int x = 0; x < Field.Width; x++) (Field.At(x, 0, z).View as StreetBlock)?.Glow();
            Sfx.Ui("checkpoint");
        }
        void Resolve()
        {
            foreach (int z in Field.Full())
            {
                foreach (var c in Field.Clear(z)) (c.View as StreetBlock)?.Vanish();
                Settle();
                Vector3 mid = (Center(0, 0, z)+Center(Field.Width-1, 0, z))/2;
                for (int x = 0; x < Field.Width; x += 2) Fx.Beam(Center(x, 0, z), Center(x, 0, z)+Vector3.up*34, 2.2f, .6f, Fx.White, Fx.Amber);
                Fx.Ring(mid+Vector3.up*.2f, Vector3.up, 2, 18, .7f, Fx.White, Fx.Teal);
                Sfx.Play("shockwave", mid);
                foreach (var r in raiders.ToArray()) if (r && Mathf.Abs(r.Center.z-mid.z) < Size*2.2f) r.Take(new Hit { Damage = 200, Dir = Vector3.up, Point = r.Center, FromHero = true });
                foreach (var f in Foe.All.ToArray()) if (Mathf.Abs(f.Center.z-mid.z) < Size*1.6f && Mathf.Abs(f.Center.x-mid.x) < 14) f.Take(new Hit { Damage = 220, Dir = Vector3.up, Push = 12, Point = f.Center, FromHero = true });
                foreach (var w in walkers) if (w) w.Free();
                if (At("first") || At("spell")) Hud.Big(Loc.T(words[Mathf.Min(rows, words.Length-1)]));
                if (At("first")) Call("ch5_first");
                if (At("first") || At("spell")) rows++;
                stuck = 0;
                hinted = null;
                Report("ch5.row");
            }
        }

        // ---- raiders
        void Raid(float dt)
        {
            raiders.RemoveAll(r => !r || !r.Alive);
            if (raiders.Count > 0) return;
            formation -= dt;
            if (formation > 0) return;
            formation = 10/Level.BlockPace;
            int n = C.Chose("ch5.help", "rook") ? C.Friend("rook") ? 4 : 6 : 8;
            int pattern = waves++%3;
            for (int i = 0; i < n; i++) raiders.Add(Raider.Make(Stage, origin+new Vector3(Field.Width*Size/2, 0, Field.Length*Size/2), pattern, i, n));
            Sfx.Play("px_chirp", Center(4, 6, 6), 1, .8f, 40);
        }

        // ---- people
        Vector3? NextWalker()
        {
            var w = walkers.FirstOrDefault(x => x && x.Pinned) ?? walkers.FirstOrDefault(x => x && !x.Safe);
            return w ? w.transform.position+Vector3.up*2.2f : (Vector3?)null;
        }
        /// <summary>Next cell on the way to safety, or null when somebody has to wait.</summary>
        public Cell? Way(int x, int z)
        {
            var g = Goal;
            if (x == g.X && z == g.Z) return new Cell(Field.Width, z);
            var p = Field.Path(x, z, g, Threatened) ?? Field.Path(x, z, g);
            if (p == null || p.Count == 0 || Threatened(p[0].X, p[0].Z)) return null;
            return p[0];
        }
        public Vector3 SafeSpot => C.Chose("ch5.help", "teo") ? Center(Field.Width, 0, Goal.Z)+Vector3.right*3 : Places.Spot("blocks_safe");
        public void Arrived(Walker w)
        {
            Fx.Ring(w.transform.position+Vector3.up*.1f, Vector3.up, .3f, 3, .6f, Fx.Lime, Fx.Teal);
            Mark.All.RemoveAll(m => m.Id == "civ"+w.Index);
            Sfx.Ui("ui_objective");
            Report("ch5.safe");
            if (At("escort")) Run.Save();
        }
        public void Caught(Walker w)
        {
            Run.Extra("gentle", false);
            Call("ch5_pinned");
        }
        public void Speak(int i) => Call("ch5_civ"+(i+1));

        public override void Tick(float dt)
        {
            if (At("arrive") && Distance(Places.Spot("blocks_center")) < 34) Report("ch5.arrive");
            if (!running || Conversation.Active) return;
            if (clearing > 0)
            {
                clearing -= dt;
                if (clearing <= 0)
                {
                    Resolve();
                    if (Run.Step == null || !running) return;
                }
            }
            Rain(dt);
            Suggest(dt);
            if (At("escort") || At("spell"))
            {
                Raid(dt);
                Assist(dt);
            }
            foreach (var w in walkers) if (w && w.PinnedFor > 28)
            {
                Run.Fail(Loc.T("Somebody was stuck for too long"));
                return;
            }
            if (C.Chose("ch4.engine", "run")) Hero.Ult = Mathf.Min(1, Hero.Ult+dt*.006f);
            Game.Status = () => At("escort") ? Loc.F("Safe {0}/5     Raiders {1}", Run.Count("safe"), raiders.Count) : Loc.F("Rows {0}/4     Raiders {1}", rows, raiders.Count);
            if (Vehicle.Now) return;
            Near();
        }

        /// <summary>After a while without a full row an arrow shows a useful shove.</summary>
        void Suggest(float dt)
        {
            stuck += dt;
            Hint = BlockHelp.Move(Field, Hint.Row);
            hinted = Hint.Cube;
            bool on = stuck > 9 && hinted != null;
            if (!arrow)
            {
                arrow = Kit.Child(Stage, "hint");
                var s = Fx.Surface(arrow, Fx.Cone, 0, Fx.Lime, Fx.Teal, Vector4.zero, .2f);
                s.transform.localRotation = Quaternion.Euler(90, 0, 0);
                s.transform.localScale = Vector3.one*1.1f;
            }
            if (arrow.gameObject.activeSelf != on) arrow.gameObject.SetActive(on);
            if (!on) return;
            arrow.position = ((StreetBlock)hinted.View).Center+Vector3.up*(1.6f+.3f*Mathf.Sin(Time.time*4));
            arrow.rotation = Quaternion.LookRotation(new Vector3(Hint.Dx, 0, Hint.Dz));
        }

        Use push;
        StreetBlock near;
        /// <summary>The interact key shoves the block in front of Juno, so that nobody needs a weapon for it.</summary>
        void Near()
        {
            near = null;
            float best = 3.1f;
            foreach (var c in Field.Cubes)
            {
                if (!(c.View is StreetBlock b) || !b) continue;
                Vector3 d = b.Center-Hero.Center;
                if (Mathf.Abs(d.y) > 1.6f || Vector3.Angle(Kit.Flat(d), Hero.transform.forward) > 65) continue;
                float m = Kit.Flat(d).magnitude;
                if (m > best) continue;
                best = m;
                near = b;
            }
            if (push != null) return;
            push = Add(Vector3.up, 2, Loc.T("Shove"), () =>
            {
                if (!near) return;
                Hero.Rig.Do("cast_one", 1, true);
                near.Shove(Kit.Flat(near.Center-Hero.Center), 1);
            }, () => near, Hero.transform);
        }

        public override void Clean()
        {
            running = false;
            falling.Clear();
            walkers.Clear();
            raiders.Clear();
            Field = null;
            push = null;
            arrow = null;
            helper = null;
            hinted = null;
            clearing = 0;
            Hint = new Advice { Row = -1 };
            stuck = 0;
            formation = 6;
            Anomaly.Shrink(30);
            Life.Panic = false;
            base.Clean();
        }
        public override string Closing() => Loc.T("The blocks are gone, the street is swept. Somebody is waiting on the roof of the Old Post Office.");
    }

    /// <summary>A cube on the road: ground to stand on, and something to hit.</summary>
    public sealed class StreetBlock : MonoBehaviour, ITarget
    {
        FallingBlocks scene;
        public Cube Cube { get; private set; }
        Vector3 goal;
        float pushed, wait;
        bool gone;
        public int Side => 2;
        public bool Alive => this && !gone;
        public Vector3 Center => transform.position+Vector3.up*FallingBlocks.Layer*.5f;
        public float Radius => 1.4f;
        public int Surface => 1;
        public bool Moving => (transform.position-goal).sqrMagnitude > .01f;

        public static StreetBlock Make(FallingBlocks scene, Transform parent, Cube c, string material)
        {
            var t = Kit.Child(parent, "block");
            var b = t.gameObject.AddComponent<StreetBlock>();
            b.scene = scene;
            b.Cube = c;
            c.View = b;
            b.goal = t.position = scene.Center(c.X, c.Y, c.Z);
            Vector3 mid = t.position+Vector3.up*FallingBlocks.Layer*.5f;
            var body = Build.Box(t, "body", mid, new Vector3(2.92f, FallingBlocks.Layer-.03f, 2.92f), material);
            body.gameObject.AddComponent<Rigidbody>().isKinematic = true;
            Build.Box(t, "label", mid+Vector3.up*FallingBlocks.Layer*.5f, new Vector3(1.5f, .03f, 1), "px_white", false);
            Build.Box(t, "string", mid, new Vector3(2.96f, FallingBlocks.Layer, .16f), "px_black", false);
            Combat.Targets.Add(b);
            return b;
        }
        void OnDestroy() => Combat.Targets.Remove(this);
        public void Aim() => goal = scene.Center(Cube.X, Cube.Y, Cube.Z);

        void Update()
        {
            float dt = Time.deltaTime;
            wait -= dt;
            pushed = Mathf.MoveTowards(pushed, 0, dt*20);
            Vector3 p = transform.position;
            if (p == goal) return;
            Vector3 flat = Vector3.MoveTowards(new Vector3(p.x, 0, p.z), new Vector3(goal.x, 0, goal.z), dt*15);
            bool there = Mathf.Abs(flat.x-goal.x)+Mathf.Abs(flat.z-goal.z) < 1.4f;
            transform.position = new Vector3(flat.x, there ? Mathf.MoveTowards(p.y, goal.y, dt*14) : p.y, flat.z);
        }

        public void Shove(Vector3 dir, int steps)
        {
            if (gone || wait > 0) return;
            wait = .18f;
            bool ok = scene.Push(Cube, dir, steps);
            Sfx.Play(ok ? "block_place" : "hit_metal", Center, ok ? .9f : .4f, ok ? .8f : 1.3f);
            if (ok) Fx.Emit(Puff.Dust, transform.position, -dir, .6f, 8, 3, .5f, .7f, new Color(.8f, .75f, .7f, .5f));
        }
        public bool Take(Hit h)
        {
            if (gone) return false;
            Vector3 d = Kit.Flat(h.Dir);
            if (h.Kind == Element.Blast || h.Kind == Element.Impact || h.Damage > 90)
            {
                Shove(d.sqrMagnitude > .01f ? d : Kit.Flat(Center-h.Point), 8);
                return true;
            }
            pushed += h.Kind == Element.Blade ? 60 : h.Damage;
            if (pushed < 55) return true;
            pushed = 0;
            Shove(d, 1);
            return true;
        }

        public void Glow() => Fx.Flare(Center, 3, .5f, Fx.White, Fx.Amber);
        public void Vanish()
        {
            if (gone) return;
            gone = true;
            Fx.Emit(Puff.Pixel, Center, Vector3.up, .8f, 16, 7, .3f, 1, Color.white, 1);
            Fx.Shell(Center, .5f, 3, .4f, Fx.White, Fx.Magenta);
            Destroy(gameObject);
        }
    }

    /// <summary>A piece on its way down with its shadow on the road.</summary>
    public sealed class Falling : MonoBehaviour
    {
        public Cell[] Shape { get; private set; }
        public Cell At { get; private set; }
        public int Tint { get; private set; }
        FallingBlocks scene;
        float t, time;
        readonly List<Transform> shadows = new List<Transform>();
        Transform body;

        public static Falling Make(FallingBlocks scene, Transform parent, Cell[] shape, Cell at, int tint, float time)
        {
            var f = Kit.Child(parent, "falling").gameObject.AddComponent<Falling>();
            f.scene = scene;
            f.Shape = shape;
            f.At = at;
            f.Tint = tint;
            f.time = time;
            f.body = Kit.Child(f.transform, "body");
            f.body.position = Vector3.up*60;
            foreach (var c in shape)
            {
                int x = at.X+c.X, z = at.Z+c.Z;
                Vector3 p = scene.Center(x, scene.Field.Top(x, z), z);
                var s = Fx.Surface(f.transform, Fx.Quad, 0, Fx.Coral*.8f, Fx.Amber*.4f, Vector4.zero, .1f);
                s.transform.SetPositionAndRotation(p+Vector3.up*.08f, Quaternion.Euler(90, 0, 0));
                f.shadows.Add(s.transform);
                Build.Box(f.body, "cube", p+Vector3.up*(60+FallingBlocks.Layer*.5f), new Vector3(2.92f, FallingBlocks.Layer, 2.92f), "px_white", false);
            }
            Sfx.Play("swing_heavy", scene.Center(at.X, 2, at.Z), .5f);
            return f;
        }
        public bool Covers(int x, int z)
        {
            foreach (var c in Shape) if (At.X+c.X == x && At.Z+c.Z == z) return true;
            return false;
        }
        public bool Covers(Cell[] shape, Cell at)
        {
            foreach (var c in shape) if (Covers(at.X+c.X, at.Z+c.Z)) return true;
            return false;
        }
        void Update()
        {
            t += Time.deltaTime;
            float k = Mathf.Clamp01(t/time);
            foreach (var s in shadows) s.localScale = Vector3.one*Mathf.Lerp(.6f, 3, k);
            body.position = Vector3.up*60*(1-k*k);
            if (k < 1) return;
            scene.Land(this);
            Destroy(gameObject);
        }
    }

    /// <summary>Somebody who has to get through the street. Finds the way over the blocks, waits when there is none.</summary>
    public sealed class Walker : MonoBehaviour
    {
        FallingBlocks scene;
        Actor actor;
        public int Index { get; private set; }
        public bool Safe { get; private set; }
        public bool Pinned { get; private set; }
        public float PinnedFor { get; private set; }
        float wait;
        bool entered, spoke;
        Cell at;

        public void Begin(FallingBlocks s, Actor a, int index, float delay)
        {
            scene = s;
            actor = a;
            Index = index;
            wait = delay;
            a.Pose = "idle";
        }
        void Update()
        {
            float dt = Time.deltaTime;
            if (Safe || scene.Field == null) return;
            if (Pinned)
            {
                PinnedFor += dt;
                return;
            }
            wait -= dt;
            if (wait > 0 || actor.Walking) return;
            if (!spoke)
            {
                spoke = true;
                scene.Speak(Index);
            }
            if (!entered)
            {
                var c = scene.CellOf(transform.position);
                int x = Mathf.Clamp(c.X, 0, scene.Field.Width-1), z = scene.Field.Length-1;
                if (scene.Field.Top(x, z) > 1 || scene.Threatened(x, z))
                {
                    wait = .5f;
                    return;
                }
                entered = true;
                Go(new Cell(x, z));
                return;
            }
            var n = scene.Way(at.X, at.Z);
            if (n == null)
            {
                wait = .5f;
                actor.Look(Game.Hero.transform.position);
                return;
            }
            Go(n.Value);
        }
        void Go(Cell c)
        {
            if (c.X >= scene.Field.Width)
            {
                actor.Walk(scene.SafeSpot, 4.4f, () =>
                {
                    Safe = true;
                    actor.Act("cheer", 0);
                    scene.Arrived(this);
                });
                at = c;
                return;
            }
            at = c;
            actor.Walk(scene.Center(c.X, 0, c.Z), 3.4f);
        }
        /// <summary>A block landed. If it hit this person, they are stuck underneath until it is moved.</summary>
        public void Struck(Cube c)
        {
            if (Safe || !entered || Pinned || c.X != at.X || c.Z != at.Z) return;
            Pinned = true;
            PinnedFor = 0;
            block = c;
            actor.Halt();
            actor.Pose = "sit";
            scene.Caught(this);
        }
        Cube block;
        public void Free()
        {
            if (!Pinned || block.X == at.X && block.Z == at.Z && scene.Field.Cubes.Contains(block)) return;
            Pinned = false;
            actor.Pose = "idle";
            wait = .8f;
        }
    }

    /// <summary>One flyer of a formation. All of them follow the same pattern with their own place in it.</summary>
    public sealed class Raider : MonoBehaviour, ITarget
    {
        int pattern, index, count;
        float t, health = 70, shot;
        Vector3 center;
        NxModel m;
        public int Side => 1;
        public bool Alive => this && health > 0;
        public Vector3 Center => transform.position;
        public float Radius => .9f;
        public int Surface => 1;

        public static Raider Make(Transform parent, Vector3 center, int pattern, int index, int count)
        {
            var r = Kit.Child(parent, "raider").gameObject.AddComponent<Raider>();
            r.center = center;
            r.pattern = pattern;
            r.index = index;
            r.count = count;
            r.health *= Director.Level.EnemyHealth;
            r.shot = 3+index*.7f;
            r.m = Kit.Spawn("creatures/px_kite", r.transform);
            r.m.Layer(L.Foe);
            foreach (var c in r.m.GetComponentsInChildren<Collider>()) Destroy(c);
            var s = r.gameObject.AddComponent<SphereCollider>();
            s.radius = .8f;
            r.gameObject.layer = L.Foe;
            r.transform.position = r.Slot(0);
            Combat.Targets.Add(r);
            return r;
        }
        void OnDestroy() => Combat.Targets.Remove(this);

        /// <summary>Position in the formation. Time moves in steps: a beat of flight, a beat of rest.</summary>
        Vector3 Slot(float time)
        {
            float beat = Mathf.Floor(time/1.1f)+Mathf.SmoothStep(0, 1, Mathf.Repeat(time/1.1f, 1)*2);
            float down = Mathf.Max(7, 17-beat*.5f);
            if (pattern == 0)
            {
                // wedge that sweeps along the street
                int row = (index+1)/2, side = index%2 == 0 ? 1 : -1;
                float z = Mathf.PingPong(beat*3+18, 36)-18;
                return center+new Vector3(row*side*2.6f, down, z-row*2);
            }
            if (pattern == 1)
            {
                // ring that turns a notch with every beat
                float a = index*360f/count+beat*22;
                return center+Quaternion.Euler(0, a, 0)*Vector3.forward*(10+3*Mathf.Sin(beat*.5f))+Vector3.up*down;
            }
            // two ranks that change sides
            float x = (index%4-1.5f)*5, w = Mathf.PingPong(beat*2, 8)-4;
            return center+new Vector3(x+(index < 4 ? w : -w), down+(index < 4 ? 0 : 3), index < 4 ? -8 : 8);
        }
        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0) return;
            t += dt;
            Vector3 p = Slot(t);
            transform.position = Kit.Damp(transform.position, p, 9, dt);
            Vector3 aim = Game.Hero.Center-transform.position;
            if (aim.sqrMagnitude > .1f) transform.rotation = Kit.Damp(transform.rotation, Quaternion.LookRotation(aim), 5, dt);
            shot -= dt;
            if (shot > 0 || Cam.Directing) return;
            shot = Kit.R(4.5f, 7)/Director.Level.EnemyDamage;
            Bolt.Shoot(transform.position+aim.normalized, aim.normalized*24, 9, false, Fx.Magenta, Fx.Violet, .22f);
            Sfx.Play("px_chirp", transform.position, .5f, 1.4f);
        }
        public bool Take(Hit h)
        {
            if (health <= 0) return false;
            health -= h.Damage;
            if (Settings.Numbers && h.FromHero) Hud.Number(h.Point == default ? Center : h.Point, h.Damage, h.Crit);
            if (health > 0)
            {
                Sfx.Play("hit_pixel", Center, .6f);
                return true;
            }
            Fx.Explode(Center, 2, Boom.Pixel);
            if (Kit.Chance(.3f)) Pickup.Drop("heart", 15, Center);
            Destroy(gameObject);
            return true;
        }
    }
}
