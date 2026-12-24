using System;
using System.Collections.Generic;
using UnityEngine;
using V3 = Nexus.Net.V3;

namespace Nexus
{
    /// <summary>
    /// Stage of the multiverse pilots, far above the coast. Beings of every kind stand on the same ground and use the same rules (Core/Beings, Core/Abilities).
    /// Reached from the Atelier or with -nexus-pilot, never on the way through the normal game. The hero waits hidden while it is open.
    /// </summary>
    [DefaultExecutionOrder(-20)]
    public sealed class PilotField : MonoBehaviour, ICastWorld
    {
        public static PilotField I; public static bool Inside => I;
        static readonly Vector3 Home = new Vector3(-900, 240, -1500);
        public CastBoard Board { get; private set; }
        public HexGround Ground { get; private set; }
        public PilotCam Eye { get; private set; }
        public Shows Shows { get; private set; }
        public Sent Sent { get; private set; }
        public readonly List<PilotBody> Bodies_ = new List<PilotBody>();
        readonly List<IActor> actors = new List<IActor>();
        public PilotBody Mine;
        public string Pilot = "a";
        /// <summary>Everything the abilities did, summed up per caster and ability. The numbers of the reports come from here.</summary>
        public readonly Dictionary<string, float> Done = new Dictionary<string, float>();
        public int Beats { get; private set; }
        /// <summary>Kilograms lifted out of the ground and not given back yet.</summary>
        public double Bag; readonly Dictionary<int, long> bags = new Dictionary<int, long>();
        /// <summary>Listeners for tests: every cue, before the picture sees it.</summary>
        public Action<Cue> Heard;
        int key; float hour; bool drift; Sky sky; Vector3 back; float backYaw; Form form; bool god; PilotPanel panel;

        // ---- in and out
        public static void Enter(string pilot)
        {
            if (I) { I.Setup(pilot); return; }
            Hud.Fade(() => { if (I) return; I = new GameObject("PilotField").AddComponent<PilotField>(); I.Begin(pilot); });
        }
        void Begin(string pilot)
        {
            transform.position = Home; Showroom.Inside = false;
            var h = Game.Hero; back = h.transform.position; backYaw = h.transform.eulerAngles.y; form = h.Form; god = Game.God; Game.God = true; Game.Preview();
            hour = Look.Hour; drift = Look.Drift; sky = Look.Weather;
            // The hero is out of the way but not gone: everything else in the game may go on asking for it.
            var shelf = Kit.Child(transform, "shelf", Vector3.down*60).gameObject.AddComponent<BoxCollider>(); shelf.size = new Vector3(6, 1, 6); Physics.SyncTransforms();
            h.Teleport(Home+Vector3.down*59.4f, 0); h.Fade(true); h.enabled = false; if (h.Pet) h.Pet.gameObject.SetActive(false);
            Play(false);
            Ground = HexGround.Create(transform);
            Board = new CastBoard(this); Shows = new Shows(this); Sent = new Sent(this);
            Eye = gameObject.AddComponent<PilotCam>(); Eye.Begin();
            panel = gameObject.AddComponent<PilotPanel>(); panel.Field = this;
            Look.Drift = false; Look.Hour = 16.6f; Look.Set(Sky.Clear, true);
            Setup(pilot);
        }
        static void Play(bool on) { var c = Hud.I ? Hud.I.transform.Find("Play") : null; if (c) c.GetComponent<Canvas>().enabled = on; }
        public void Leave() => Hud.Fade(() =>
        {
            if (!I) return; Clear(); Eye.End(); Shows.Clear(); var h = Game.Hero; h.enabled = true; h.Fade(false); if (h.Pet) h.Pet.gameObject.SetActive(true);
            Look.Drift = drift; Look.Hour = hour; Look.Set(sky, true); Game.EndPreview(); Game.God = god; h.Refit(); if (h.Form != form) h.Change(form, true); h.Teleport(back, backYaw); Play(true); Controls.Locked = false; I = null; Destroy(gameObject);
        });
        void OnDestroy() { if (I == this) I = null; }

        /// <summary>The cast of a pilot. The bot and the menu use the same one.</summary>
        public void Setup(string pilot)
        {
            Pilot = pilot; Clear(); Shows.Clear(); Sent.Clear(); Ground.Undo(true); bags.Clear(); Bag = 0; Done.Clear(); if (course) Destroy(course.gameObject); course = null; if (Guests) Destroy(Guests.gameObject); Guests = null;
            switch (pilot)
            {
                case "b":
                    Mine = Add(Being.Of("plant", "Sedge"), new Vector3(0, 0, -7), 0, 0); Add(Learn(Being.Of("geometric", "Tessel"), "small_eclipse"), new Vector3(-5, 0, -5), 20, 0, true); Add(Learn(Being.Of("construct", "Gimbal"), "seekers"), new Vector3(5, 0, -5), -20, 0, true);
                    Rival(new Vector3(0, 0, 9));
                    break;
                case "e": Guests = Gathering.Create(this); break;
                case "f":
                    Mine = Add(Being.Of("plant", "Sedge"), new Vector3(0, 0, -6), 0, 0); Learn(Mine.Being, Six);
                    // One body can do all six. Each of them also has somebody it belongs to, whose whole body takes part in it.
                    Add(Being.Of("construct", "Gimbal"), new Vector3(-9, 0, -14), 0, 0).Calm = true; Add(Being.Of("geometric", "Tessel"), new Vector3(-5, 0, -14), 0, 0).Calm = true; Add(Learn(Being.Of("human", "Juno"), "small_eclipse"), new Vector3(0, 0, -14), 0, 0).Calm = true; Add(Being.Of("giant", "Tor", null, .2f), new Vector3(8, 0, -16), 0, 0).Calm = true;
                    for (int i = 0; i < 3; i++) Add(Being.Of("construct", "Target"), new Vector3(-3+i*3, 0, 6+(i & 1)*1.5f), 180, 1).Calm = true;
                    break;
                case "g":
                    Mine = Add(Being.Of("smallfolk", "Thimble"), new Vector3(2, 0, -4), 0, 0); Add(Being.Of("human", "Juno"), new Vector3(-2, 0, -3), 0, 0).Calm = true;
                    Add(Being.Of("giant", "Tor", null, .2f), new Vector3(-9, 0, 4), 120, 0).Calm = true; Add(Being.Of("giant", "Tor"), new Vector3(4, 0, 20), 180, 0).Calm = true;
                    break;
                default:
                    Course(); int n = 0; foreach (var (kind, name) in Cast) { var b = Add(Being.Of(kind, name), new Vector3((n-2.5f)*2.6f, 0, 0), 180, 0); b.Calm = true; if (n++ == 0) { Mine = b; b.Calm = false; } } Learn(Bodies_[0].Being, "storm", "corona");
                    break;
            }
            Eye.Take(Mine);
        }
        static Being Learn(Being b, params string[] more) { foreach (var a in more) if (!b.Abilities.Contains(a)) b.Abilities.Add(a); return b; }
        Transform course;
        /// <summary>The shared scene of pilot E, null in the others.</summary>
        public Gathering Guests { get; private set; }
        /// <summary>Three questions to a body, one behind the other: a gate half a metre high, a wall of three metres, a trench of four. Nobody is told how to answer them.</summary>
        void Course()
        {
            course = Kit.Child(transform, "course"); var f = new Forge(); var r = new System.Random(2); var m = new[] { PilotMats.Chalk, PilotMats.Basalt };
            // Stones on stones: rows with joints, every one a little different.
            void Wall(string name, Vector3 at, Vector3 size)
            {
                int rows = Mathf.Max(1, Mathf.RoundToInt(size.y/.5f)); float h = size.y/rows; for (int y = 0; y < rows; y++) { int n = Mathf.Max(1, Mathf.RoundToInt(size.x/1.1f)); float w = size.x/n, off = (y & 1)*w*.5f; for (int i = -(y & 1); i < n; i++) { float a = Mathf.Max(-size.x*.5f, -size.x*.5f+i*w+off), b = Mathf.Min(size.x*.5f, -size.x*.5f+(i+1)*w+off); if (b-a < .1f) continue; f.Random = (float)r.NextDouble(); f.Slot = f.Random > .86f ? 1 : 0; f.At(new Vector3((a+b)*.5f, (y+.5f)*h, ((float)r.NextDouble()-.5f)*.05f)).Solid(Forge.Block(new Vector3((b-a)*.5f-.008f, h*.5f-.006f, size.z*.5f-(float)r.NextDouble()*.03f)), .028f); } }
                var t = f.Make(name, course, m); f.Clear(); Vector3 p = transform.position+at; p.y += Ground.Height(p)-p.y; if (at.y > 0) p.y += at.y; t.position = p; var c = t.gameObject.AddComponent<BoxCollider>(); c.center = Vector3.up*size.y*.5f; c.size = size; t.gameObject.layer = L.World;
            }
            foreach (int s in new[] { -1, 1 }) Wall("post", new Vector3(3.9f*s, 0, 7), new Vector3(1.8f, .55f, 1.1f)); Wall("lintel", new Vector3(0, .55f, 7), new Vector3(9.6f, 2.0f, 1.1f)); Wall("wall", new Vector3(0, 0, 13), new Vector3(9.6f, 3, 1.4f));
            for (int i = -2; i <= 2; i++) Ground.Take(transform.position+new Vector3(i*1.9f, 0, 20), 2.1f, 100, out _); Physics.SyncTransforms();
        }
        public static readonly (string kind, string name)[] Cast = { ("human", "Juno"), ("geometric", "Tessel"), ("swarm", "Murmur"), ("liquid", "Rill"), ("smallfolk", "Thimble"), ("plant", "Sedge") };
        public static readonly string[] Six = { "lantern_oath", "stitchline", "closing_figure", "rootrise", "small_eclipse", "borrowed_ground" };
        public PilotBody Rival(Vector3 at) { var t = Add(Being.Of("giant", "Tor", null, .2f), at, 180, 1, true); t.Max = t.Health = 2600; return t; }

        public PilotBody Add(Being being, Vector3 at, float yaw, int side, bool mind = false)
        {
            var o = Kit.Child(transform, being.Name).gameObject; o.transform.localPosition = at; var p = o.transform.position; p.y = Ground.Height(p)+.02f; o.transform.position = p;
            var b = o.AddComponent<PilotBody>(); b.Begin(this, being, ++key, side, yaw); if (mind) o.AddComponent<PilotMind>().B = b;
            Bodies_.Add(b); actors.Add(b); return b;
        }
        public void Remove(PilotBody b) { b.Caster.Drop(); Board.Forget(b); Shows.Forget(b); Bodies_.Remove(b); actors.Remove(b); if (Mine == b) Mine = null; Destroy(b.gameObject); }
        void Clear() { while (Bodies_.Count > 0) Remove(Bodies_[0]); }
        /// <summary>Become another of the bodies on the field.</summary>
        public void Next() { var l = Bodies_.FindAll(b => b.Side == 0 && b.Alive); if (l.Count == 0) return; Be(l[(l.IndexOf(Mine)+1)%l.Count]); }
        public void Be(PilotBody b)
        {
            if (Mine && Mine != b) { Mine.Want = Vector3.zero; if (Pilot == "b") { var m = Mine.GetComponent<PilotMind>(); if (!m) (m = Mine.gameObject.AddComponent<PilotMind>()).B = Mine; m.enabled = true; } else Mine.Calm = true; }
            Mine = b; b.Calm = false; var own = b.GetComponent<PilotMind>(); if (own) own.enabled = false; Eye.Take(b);
        }

        // ---- time
        void Update()
        {
            if (Board == null) return;
            float dt = Time.deltaTime; int n = Board.Tick(dt); Beats += n;
            foreach (var b in Bodies_) b.Caster.Tick(n);
            foreach (var c in Board.Cues)
            {
                if (c.Kind == CueKind.Hit) Count(c.By as PilotBody, c.Def.Id, c.Amount);
                Heard?.Invoke(c); if (c.By is PilotBody p && p) p.Figure.Read(c); Shows.Read(c);
            }
            Board.Cues.Clear(); Shows.Tick(dt); Sent.Tick(dt); Apart(dt);
        }
        /// <summary>Bodies of about the same size push each other apart by mass, a much larger one shoves the smaller aside. Ground is dealt with by the colliders of the giants.</summary>
        void Apart(float dt)
        {
            for (int i = 0; i < Bodies_.Count; i++) for (int k = i+1; k < Bodies_.Count; k++)
            {
                var a = Bodies_[i]; var b = Bodies_[k]; if (!a.Alive || !b.Alive || Sizes.Meet(a.Height, b.Height) == Meeting.Terrain) continue;
                Vector3 d = Kit.Flat(b.transform.position-a.transform.position); float need = a.Radius+b.Radius, m = d.magnitude; if (m >= need || Mathf.Abs(a.transform.position.y-b.transform.position.y) > Mathf.Max(a.Height, b.Height)) continue;
                Vector3 dir = m > .01f ? d/m : Vector3.right; float push = Mathf.Min(need-m, 4*dt), share = a.Mass/(a.Mass+b.Mass); b.Nudge(dir*push*share); a.Nudge(-dir*push*(1-share));
            }
        }

        // ---- what the rules ask
        public static Vector3 U(V3 v) => new Vector3(v.X, v.Y, v.Z);
        public static V3 N(Vector3 v) => new V3(v.x, v.y, v.z);
        IReadOnlyList<IActor> ICastWorld.Actors => actors;
        public bool Sight(V3 from, V3 to) => !Physics.Linecast(U(from), U(to), 1 << L.Glass, QueryTriggerInteraction.Ignore) && Clear(U(from), U(to));
        /// <summary>Limbs of a giant do not hide the giant.</summary>
        static bool Clear(Vector3 a, Vector3 b) => !Physics.Linecast(a, b, out var h, L.Sight, QueryTriggerInteraction.Ignore) || PilotBody.Of(h.collider) || (h.point-b).sqrMagnitude < .1f;
        public V3 Floor(V3 p)
        {
            Vector3 q = U(p); int n = Physics.RaycastNonAlloc(q+Vector3.up*3, Vector3.down, down, 60, L.Solid, QueryTriggerInteraction.Ignore); float best = -9e9f;
            for (int i = 0; i < n; i++) if (down[i].point.y > best && !PilotBody.Of(down[i].collider)) best = down[i].point.y;
            return best > -9e8f ? new V3(q.x, best, q.z) : p;
        }
        static readonly RaycastHit[] down = new RaycastHit[16]; static readonly Collider[] over = new Collider[16];
        public bool Room(V3 feet, float radius, float height)
        {
            Vector3 f = U(feet); float r = radius*.9f, low = Mathf.Max(r, height*.12f)+r;
#if NEXUS_SIM
            return true;
#else
            return Physics.OverlapCapsuleNonAlloc(f+Vector3.up*low, f+Vector3.up*Mathf.Max(low, height-r), r, over, L.Solid, QueryTriggerInteraction.Ignore) == 0 && new Vector2(f.x-Home.x, f.z-Home.z).magnitude < HexGround.Radius-2;
#endif
        }
        public float Law(string family) => 1;
        public MatterReply Matter(IActor by, in MatterCall c)
        {
            var r = new MatterReply(); bags.TryGetValue(by.Key, out long held); Vector3 at = U(c.At); float radius = Mathf.Min(c.Radius, 4);
            switch (c.Do)
            {
                case MatterWork.Take: r.Grams = Ground.Take(at, radius, c.Force, out r.Cells); bags[by.Key] = held+r.Grams; Bag += r.Grams*.001; r.Deed = Ground.Deeds; if (r.Grams == 0) r.No = 1; break;
                case MatterWork.Put: r.Grams = Ground.Put(at, radius, held, out r.Cells); bags[by.Key] = held-r.Grams; Bag -= r.Grams*.001; r.Deed = Ground.Deeds; if (r.Grams == 0) r.No = 1; break;
                default: r.No = 1; break;
            }
            return r;
        }
        public void Spawn(string what, V3 p, V3 way, float radius, float amount, float seconds, IActor by) { if (!Sent.Send(what, U(p), U(way), amount, seconds, by as PilotBody)) Debug.Log("[pilot] nothing is built for "+what); }
        public void Count(PilotBody by, string what, float amount) { string k = by.Key+" "+what; Done.TryGetValue(k, out float v); Done[k] = v+amount; }
        public PilotBody Of(IActor a) => a as PilotBody;
    }

    /// <summary>A plain opponent: it walks up, chooses among its own abilities by distance and rest, and casts through the same door as the player.</summary>
    public sealed class PilotMind : MonoBehaviour
    {
        public PilotBody B; float wait; int turn;
        /// <summary>Only these, for a fight in which one ability is measured.</summary>
        public string Only;
        void Update()
        {
            if (!B || !B.Alive) return;
            PilotBody foe = null; float best = 9e9f; foreach (var x in B.Field.Bodies_) if (x.Alive && x.Side != B.Side) { float d = (x.transform.position-B.transform.position).sqrMagnitude; if (d < best) { best = d; foe = x; } }
            if (!foe) { B.Want = Vector3.zero; return; }
            Vector3 to = foe.transform.position-B.transform.position; float gap = Kit.Flat(to).magnitude-foe.Radius-B.Radius, like = Mathf.Max(2.2f, B.Height*.9f); B.AimAt(foe);
            // Everybody keeps to its own side of the opponent, otherwise three helpers stand in one place.
            Vector3 side = Vector3.Cross(Vector3.up, to.normalized)*Mathf.Sin(Time.time*.5f+B.Key*2.1f)*.7f;
            B.Want = B.Caster.Now != null ? Vector3.zero : gap > like+3 ? to.normalized : gap < like ? -to.normalized*.5f : side; B.Run = gap > 12;
            if ((wait -= Time.deltaTime) > 0 || B.Caster.Now != null) return;
            var l = B.Being.Abilities;
            for (int i = 0; i < l.Count; i++) { string id = l[(turn+i)%l.Count]; if (Only != null && id != Only) continue; if (Try(id, foe)) { turn = (turn+i+1)%l.Count; wait = B.Side == 0 ? .35f : .8f; return; } }
            if (Only == null && gap < 3*Sizes.Reach(B.Height)*.8f && Try("strike", foe)) wait = .5f; else wait = .1f;
        }
        bool Try(string id, PilotBody foe)
        {
            var d = Abilities.Get(id); if (d == null) return false; var a = B.Aiming(d, foe);
            if (d.Aim == Targeting.Around && (foe.transform.position-B.transform.position).magnitude > d.Radius*Sizes.Width(B.Height)*1.3f+foe.Radius) return false;
            if (d.Aim == Targeting.Way && (foe.Center-B.Center).magnitude > d.Range*Sizes.Reach(B.Height)+foe.Radius) return false;
            return B.Caster.Cast(d, a) == CastNo.None;
        }
    }
}
