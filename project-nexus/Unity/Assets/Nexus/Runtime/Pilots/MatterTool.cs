#if !NEXUS_SIM
using System.Collections.Generic;
using System.Linq;
using Nexus.Net;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Pilot D: the ability to break, gather, build, turn and forge. Active in every realm whose law lets matter be shaped. All decisions are made by
    /// MatterWorld; this class only points, asks and shows.
    ///   fire breaks, aim (held) gathers, reload builds the shape, scroll changes it, swap changes the matter, inspect heats or cools, form forges or puts away
    /// </summary>
    [DefaultExecutionOrder(45)]
    public sealed class MatterTool : MonoBehaviour
    {
        public static MatterTool I { get; private set; }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Forget() { I = null; Shaping = false; }
        /// <summary>The hands are busy with matter, guns rest. Asked by Arsenal.</summary>
        public static bool Shaping { get; private set; }
        /// <summary>A forged thing is in the hand.</summary>
        public static bool Holding => I && I.held != null;
        public static readonly string[] Forms = { "block", "wall", "bridge", "stairs", "pillar", "shelter" };
        public static readonly string[] Things = { "maul", "blade", "shield" };
        public string Shape { get => Forms[shape]; set => shape = System.Array.IndexOf(Forms, value); }
        public byte Matter;
        public MatterAnswer Last { get; private set; }
        public Made Held => held;
        int shape = 1; float wait, swing = -1, pull; bool struck; Made held; Transform hand; Mesh handMesh; Material handMat; Transform ghost; string ghostOf; MeshRenderer ghostLook; bool ghostFits; float ghostT, quiet;
        static readonly List<ITarget> near = new List<ITarget>();

        public static void Create(Transform parent) => I = Kit.Child(parent, "MatterTool").gameObject.AddComponent<MatterTool>();
        void OnDestroy() { if (handMesh) Destroy(handMesh); if (handMat) Destroy(handMat); if (I == this) { I = null; Shaping = false; } }

        /// <summary>The point the camera looks at, in the picture, and the cell in front of it.</summary>
        public bool Aim(MatterStage s, out Vector3 hit, out Vector3 normal)
        {
            var h = Game.Hero; Vector3 from = Cam.Position+Cam.Forward*Mathf.Max(0, Vector3.Dot(h.Center-Cam.Position, Cam.Forward)); hit = from+Cam.Forward*30; normal = Vector3.up;
            if (!Physics.Raycast(from, Cam.Forward, out var r, 34, L.Sight, QueryTriggerInteraction.Ignore)) return false; hit = r.point; normal = r.normal; return r.collider.transform.IsChildOf(s.Root);
        }

        void Update()
        {
            var R = RealmStage.I; bool on = R && RealmStage.Away && R.Now.Stage && R.Now.Realm.Laws.Shapes && Game.Hero && !Game.Hero.Dead && Game.State == Mode.Play; if (on != Shaping) { Shaping = on; if (on) Game.Hero.Guns.Holster(); else { Hud.Help(""); Show(null); if (ghost) ghost.gameObject.SetActive(false); } }
            if (!on || Hud.Blocking) return; var h = Game.Hero; var s = R.Now.Stage; float dt = Time.deltaTime; wait -= dt; Swing(h, s, dt);
            bool aim = Aim(s, out var hit, out var normal);
            if (Controls.Down("scroll_up")) { shape = (shape+1)%Forms.Length; Sfx.Ui("ui_move"); } if (Controls.Down("scroll_down")) { shape = (shape+Forms.Length-1)%Forms.Length; Sfx.Ui("ui_move"); } if (Controls.Down("swap")) Next(R.Doer.Bag);
            if (R.Doer.Bag[Matter] == 0) Matter = R.Doer.Bag.Most;
            if ((Controls.Held("fire") || Controls.Down("fire")) && wait <= 0 && !h.Busy) { if (held != null) { wait = 1/held.Speed; swing = 0; struck = false; h.Rig.Do(held.Kilos > 60 ? "melee_3" : "melee_1", Mathf.Lerp(1.1f, 2.2f, held.Speed/1.7f), true); Sfx.Play("swing", h.Center, .8f, held.Kilos > 60 ? .7f : 1.1f); } else { wait = .34f; Break(R, s, hit); } }
            if (Controls.Held("aim")) { pull -= dt; if (pull <= 0) { pull = .15f; Gather(R, s, hit); } }
            if (Controls.Down("reload")) Build(R, s, hit, normal);
            if (Controls.Down("inspect")) Turn(R, s, hit);
            if (Controls.Down("form")) Forge(R, Things[0]);
            Ghost(R, s, hit, normal, aim);
            if (Time.frameCount%15 == 0) Hud.Help(Line(R));
        }
        void Next(Stock bag) { var l = bag.All.Where(g => !Matters.Get(g.Key).Loose || g.Key == Grounds_Sand).Select(g => g.Key).ToList(); if (l.Count == 0) return; Matter = l[(l.IndexOf(Matter)+1)%l.Count]; Sfx.Ui("ui_move"); }
        static readonly byte Grounds_Sand = Matters.Get("sand").Net;
        string Line(RealmStage R) { var m = Matters.Get(Matter); return Loc.F("{0}  {1} t   {2}   Total {3} t", Loc.T(m.Solid ? m.Name : "Empty bag"), Loc.N(R.Doer.Bag[Matter]/1e6f, "0.0"), Loc.T(Shapes.Get(Shape).Name), Loc.N(R.Doer.Bag.Total/1e6f, "0.0")); }

        // ---- the requests, also called by the test bot and later by abilities
        public MatterAnswer Ask(RealmStage R, MatterStage s, MatterAsk a) => Last = s.World.Do(R.Ready(), MatterWire.Rounded(a));

        public MatterAnswer Break(RealmStage R, MatterStage s, Vector3 at, float radius = 2.2f)
        {
            var h = Game.Hero; Vector3 hand = h.Rig.HandR.position; h.Rig.Do("cast", 1.6f, true); Fx.Beam(hand, at, .22f, .16f, Fx.Teal, Fx.White, true); Fx.Flare(at, 1.6f, .14f, Fx.Teal, Fx.White);
            var r = Ask(R, s, new MatterAsk { Do = MatterDo.Break, At = s.In(at-Dir(at, hand)*.3f), Radius = radius, Force = 200 }); if (r.Ok) { Fx.Shock(at, radius*1.4f, .4f, Fx.Teal); Sfx.Play("boom_small", at, .6f, 1.15f); } else Refused(r, at); return r;
        }
        static Vector3 Dir(Vector3 at, Vector3 hand) => (hand-at).normalized;
        public MatterAnswer Gather(RealmStage R, MatterStage s, Vector3 at, float radius = 5)
        {
            var h = Game.Hero; var r = Ask(R, s, new MatterAsk { Do = MatterDo.Gather, At = s.In(at), Radius = radius }); if (!r.Ok) { r = Ask(R, s, new MatterAsk { Do = MatterDo.Gather, At = s.In(h.transform.position), Radius = radius }); at = h.transform.position; }
            if (r.Ok) { var c = Matters.Get(R.Doer.Bag.Most); Vector3 hand = h.Rig.HandR.position; Fx.Beam(at, hand, .3f, .3f, Fx.Amber, Fx.White, true); Fx.Emit(Puff.Glow, at, (hand-at).normalized, .3f, 22, (hand-at).magnitude*1.6f, .16f, .6f, new Color(c.R, c.G, c.B)*1.6f, 1.2f); Sfx.Play("pickup", h.Center, .7f, .8f); Hud.Loot(Loc.F("{0} t", Loc.N(r.Grams/1e6f, "0.0")), Looks.Rarity(Rarity.Common)); } return r;
        }
        public MatterAsk Plan(MatterStage s, Vector3 hit, Vector3 normal)
        {
            // Shapes stand on the ground and point away from the eye, both in the space of the realm. The body may still be turning and does not count.
            Vector3 q = s.Root.InverseTransformPoint(hit+normal*.35f), f = s.Root.InverseTransformDirection(Quaternion.Euler(0, Cam.Yaw, 0)*Vector3.forward); int turns = Mathf.Abs(f.x) > Mathf.Abs(f.z) ? f.x > 0 ? 1 : 3 : f.z > 0 ? 0 : 2; if (Shape == "bridge" || Shape == "stairs") q = s.Root.InverseTransformPoint(hit-normal*.35f);
            return new MatterAsk { Do = MatterDo.Put, At = new V3(q.x, q.y, q.z), Shape = Shape, Matter = Matter, Turns = (byte)turns };
        }
        public MatterAnswer Build(RealmStage R, MatterStage s, Vector3 hit, Vector3 normal)
        {
            var h = Game.Hero; h.Rig.Do("cast", 1.3f, true); var a = Plan(s, hit, normal); var r = Ask(R, s, a); if (!r.Ok) { Refused(r, hit); return r; }
            var d = Matters.Get(a.Matter); foreach (var c0 in Shapes.Get(a.Shape).Cells) { var c = Shapes.Turn(c0, a.Turns); Vector3 p = s.Out(Mathf.Floor(a.At.X)+c.x+.5f, Mathf.Floor(a.At.Y)+c.y+.5f, Mathf.Floor(a.At.Z)+c.z+.5f); if ((c.x+c.y+c.z&1) == 0) Fx.Emit(Puff.Glow, p, Vector3.up, .5f, 2, 1.5f, .3f, .7f, new Color(d.R, d.G, d.B).linear*2.4f, .5f); } quiet = Time.time+1.2f; Sfx.Play("block_place", hit, .9f); Fx.Shell(hit, .4f, 3, .4f, Fx.Amber, Fx.Teal); return r;
        }
        public MatterAnswer Turn(RealmStage R, MatterStage s, Vector3 hit, Treat? how = null)
        {
            var m = s.World.At(s.In(hit+Cam.Forward*.4f)); var t = how ?? (m.Heated != null ? Treat.Heat : m.Cooled != null ? Treat.Cool : Treat.Press); Game.Hero.Rig.Do("cast", 1.3f, true); var c = t == Treat.Heat ? Fx.Coral : t == Treat.Cool ? Fx.Cyan : Fx.Violet; Fx.Beam(Game.Hero.Rig.HandR.position, hit, .3f, .4f, c, Fx.White);
            var r = Ask(R, s, new MatterAsk { Do = MatterDo.Turn, At = s.In(hit), Radius = 2, Force = 200, Treat = t }); if (r.Ok) { Fx.Light(hit, c, 30, 12, .8f); Sfx.Play(t == Treat.Heat ? "beam_start" : "glass_break", hit, .8f); } else Refused(r, hit); return r;
        }
        public bool Forge(RealmStage R, string what)
        {
            if (held != null) { Show(null); return true; } var r = Last = R.Now.Stage.World.Do(R.Ready(), new MatterAsk { Do = MatterDo.Make, At = R.Doer.At, Shape = what, Matter = Matter }); var t = r.Ok ? r.Made : R.Doer.Things.LastOrDefault(q => q.Shape == what);
            if (t == null) { Refused(r, Game.Hero.Center); return false; } Show(t); Fx.Shell(Game.Hero.Rig.HandR.position, .1f, 1.2f, .5f, Fx.Amber, Fx.White); Sfx.Play("craft", Game.Hero.Center); Hud.Note(Loc.F("{0}: {1}, {2} kg", Loc.T(t.Def.Name), Loc.T(Shapes.Get(t.Shape).Name), Loc.N(t.Kilos, "0"))); return true;
        }
        static float told; static void Refused(MatterAnswer r, Vector3 at)
        {
            Fx.Emit(Puff.Spark, at, Vector3.up, .8f, 10, 5, .05f, .4f, Fx.Amber); Sfx.Play("hit_metal", at, .5f, .8f); if (Time.unscaledTime < told) return; told = Time.unscaledTime+1.2f;
            Hud.Note(r.No == MatterNo.Hard ? "Too hard for this strength" : r.No == MatterNo.Guarded ? "This place is protected" : r.No == MatterNo.Forbidden ? "This belongs to somebody else" : r.No == MatterNo.Short ? "Not enough matter in the bag" : r.No == MatterNo.Hanging ? "It needs something to hold on to" : r.No == MatterNo.Blocked ? "Something is in the way" : r.No == MatterNo.Full ? "The bag is full" : r.No == MatterNo.Fast ? "Slow down" : "Nothing to do here");
        }

        // ---- the forged thing
        public void Show(Made t)
        {
            held = t; if (hand) { Destroy(hand.gameObject); hand = null; if (handMesh) Destroy(handMesh); } if (t == null || !Game.Hero) return; Game.Hero.Blade.enabled = true;
            hand = Kit.Child(Game.Hero.Rig.HandR, "made"); Vector3 fd = new Vector3(.150f, -.200f, .026f).normalized; hand.localRotation = Quaternion.LookRotation(Vector3.Cross(fd, Vector3.forward), Vector3.forward); hand.localPosition = fd*.055f+new Vector3(-.018f, 0, .012f); hand.gameObject.AddComponent<MeshFilter>().sharedMesh = handMesh = MatterStage.ThingMesh(t); if (!handMat) handMat = new Material(Kit.Sh("Voxel")) { name = "made" }; hand.gameObject.AddComponent<MeshRenderer>().sharedMaterial = handMat;
        }
        /// <summary>A blow lands in the middle of the swing: it breaks ground and hurts whoever stands there, by weight and hardness of the matter.</summary>
        void Swing(Hero h, MatterStage s, float dt)
        {
            if (swing < 0 || held == null) { swing = -1; return; } swing += dt; float hit = .42f/held.Speed; if (!struck && swing > hit)
            {
                struck = true; Vector3 from = h.Center+Vector3.up*.2f, at = Physics.Raycast(from, Cam.Forward, out var r, 4.2f, L.Sight, QueryTriggerInteraction.Ignore) ? r.point : from+Cam.Forward*2.4f; float wide = 1.4f+Mathf.Min(1.4f, held.Kilos/140); var a = Ask(RealmStage.I, s, new MatterAsk { Do = MatterDo.Break, At = s.In(at), Radius = wide, Force = 255 }); if (a.Ok) Fx.Shock(at, wide*1.5f, .4f, Fx.Amber);
                foreach (var t in Combat.Targets.ToArray()) if (t.Alive && t.Side == 1 && (t.Center-at).magnitude < wide+t.Radius) t.Take(new Hit { Damage = held.Damage, FromHero = true, Stagger = held.Kilos, Dir = Cam.Forward, Normal = -Cam.Forward, Point = t.Center }); Cam.Quake(at, Mathf.Min(.6f, held.Kilos/300), 20);
            }
            if (swing > .9f/held.Speed) swing = -1;
        }

        // ---- the outline of what would be built
        void Ghost(RealmStage R, MatterStage s, Vector3 hit, Vector3 normal, bool aim)
        {
            bool show = aim && R.Doer.Bag[Matter] > 0 && held == null && Time.time > quiet; if (!show) { if (ghost) ghost.gameObject.SetActive(false); return; }
            var a = MatterWire.Rounded(Plan(s, hit, normal)); string k = a.Shape+a.Turns; if (!ghost) { ghost = new GameObject("ghost").transform; ghost.gameObject.AddComponent<MeshFilter>(); ghostLook = ghost.gameObject.AddComponent<MeshRenderer>(); ghostLook.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; } if (ghost.parent != s.Root) ghost.SetParent(s.Root, false);
            if (ghostOf != k) { ghostOf = k; var f = ghost.GetComponent<MeshFilter>(); if (f.sharedMesh) Destroy(f.sharedMesh); f.sharedMesh = Outline(Shapes.Get(a.Shape), a.Turns); }
            ghost.localPosition = new Vector3(Mathf.Floor(a.At.X), Mathf.Floor(a.At.Y), Mathf.Floor(a.At.Z)); ghost.localRotation = Quaternion.identity; ghost.gameObject.SetActive(true); if ((ghostT -= Time.deltaTime) > 0) return; ghostT = .1f; bool fits = s.World.Try(R.Ready(), a).Ok; if (fits != ghostFits || !ghostLook.sharedMaterial) { ghostFits = fits; ghostLook.sharedMaterial = fits ? good ? good : good = Fx.Mat(12, new Color(.5f, 1, .9f), new Color(.5f, 1, .9f), Vector4.zero, .02f) : bad ? bad : bad = Fx.Mat(12, new Color(1, .45f, .3f), new Color(1, .45f, .3f), Vector4.zero, .02f); }
        }
        static Material good, bad;
        static Mesh Outline(Shape s, int turns)
        {
            var v = new List<Vector3>(); var n = new List<Vector3>(); var uv = new List<Vector2>(); var ix = new List<int>(); var set = new HashSet<(int, int, int)>(s.Cells.Select(c => Shapes.Turn(c, turns)));
            // Only the edges where the surface turns, so that the place itself can still be seen.
            foreach (var (x, y, z) in set) for (int f = 0; f < 6; f++)
            {
                var d = Vector3Int.zero; d[f >> 1] = (f&1) == 0 ? 1 : -1; if (set.Contains((x+d.x, y+d.y, z+d.z))) continue;
                for (int e = 0; e < 4; e++)
                {
                    var a = Vector3Int.zero; a[((f >> 1)+1+(e >> 1))%3] = (e&1) == 0 ? 1 : -1; bool flat = set.Contains((x+a.x, y+a.y, z+a.z)) && !set.Contains((x+a.x+d.x, y+a.y+d.y, z+a.z+d.z)); if (flat) continue;
                    Vector3 mid = new Vector3(x+.5f, y+.5f, z+.5f)+((Vector3)d+(Vector3)a)*.5f, along = Vector3.Cross(d, a); int o = v.Count; v.Add(mid-along*.5f); v.Add(mid+along*.5f); n.Add(d); n.Add(d); uv.Add(Vector2.one*.5f); uv.Add(Vector2.one*.5f); ix.Add(o); ix.Add(o+1);
                }
            }
            var m = new Mesh { name = "outline" }; m.SetVertices(v); m.SetNormals(n); m.SetUVs(0, uv); m.SetIndices(ix, MeshTopology.Lines, 0); m.RecalculateBounds(); return m;
        }
    }
}
#else
namespace Nexus
{
    // The simulation of the balance runs without the pilots.
    public static class RealmStage { public static void Create(UnityEngine.Transform parent) { } }
    public static class MatterTool { public const bool Shaping = false; }
}
#endif
