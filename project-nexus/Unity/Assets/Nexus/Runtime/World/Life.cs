using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Everything that moves in the city by itself: cars, trams, air barges and people.</summary>
    public sealed class Life : MonoBehaviour
    {
        public static Life I; public static bool Panic; readonly List<Car> cars = new List<Car>(); readonly List<Citizen> people = new List<Citizen>(); readonly List<Flyer> flyers = new List<Flyer>(); static readonly string[] models = { "traffic_sedan", "traffic_sedan", "traffic_taxi", "traffic_van", "traffic_sedan", "traffic_bus" };
        sealed class Car { public Transform T; public Rigidbody B; public World.PathDef P; public float D, V, Max, Len, Horn, Wait; public Transform[] W; public NxModel M; }
        sealed class Flyer { public Transform T; public Rigidbody B; public World.PathDef P; public float D, V, Phase; public bool Tram; public float Stop; }
        public static void Create(Transform root) { I = new GameObject("Life").AddComponent<Life>(); I.transform.SetParent(root, false); Panic = false; I.Fill(); }
        void Fill()
        {
            int q = Settings.Quality; int per = new[] { 4, 6, 9, 12, 14 }[q], k = 0; foreach (var p in World.Paths("traffic")) { int n = Mathf.Clamp(Mathf.RoundToInt(p.Length/60), 2, per); for (int i = 0; i < n; i++) { string id = "vehicles/"+models[(k+++i)%models.Length]; if (!Kit.Has(id)) id = "vehicles/kestrel"; var m = Kit.Spawn(id, transform, Paint(k)); m.Layer(L.Vehicle); var c = new Car { T = m.transform, M = m, P = p, D = p.Length*i/n, Max = Kit.R(8, 11.5f), W = new[] { m.Node("wheel_fl"), m.Node("wheel_fr"), m.Node("wheel_rl"), m.Node("wheel_rr") } }; var b = m.Bounds; c.Len = Mathf.Max(b.size.x, b.size.z); c.B = Body(m.gameObject); cars.Add(c); } }
            foreach (var p in World.Paths("tram")) for (int i = 0; i < 2; i++) for (int j = 0; j < 2; j++) { var m = Kit.Spawn("city/monorail_car", transform); m.gameObject.AddComponent<Mover>(); flyers.Add(new Flyer { T = m.transform, B = Body(m.gameObject), P = p, D = p.Length*i/2-j*13.6f, V = 13, Tram = true }); }
            int f = 0; foreach (var p in World.Paths("flyer")) { int n = q == 0 ? 1 : 3; for (int i = 0; i < n; i++) { string id = f++%3 == 2 ? "vehicles/flyer_barge" : "vehicles/flyer_pod"; if (!Kit.Has(id)) continue; var m = Kit.Spawn(id, transform); m.Layer(L.Vehicle); m.gameObject.AddComponent<Mover>(); flyers.Add(new Flyer { T = m.transform, B = Body(m.gameObject), P = p, D = p.Length*i/n, V = Kit.R(9, 15), Phase = Kit.R(0, 9) }); } }
            int crowd = new[] { 8, 14, 24, 34, 40 }[q]; var walks = new List<World.PathDef>(World.Paths("walk")); for (int i = 0; i < crowd && walks.Count > 0; i++) people.Add(Citizen.Make(transform, walks[i%walks.Count], i)); if (Kit.Has("vehicles/skyship")) { var s = Kit.Spawn("vehicles/skyship", transform); s.transform.SetPositionAndRotation(new Vector3(-150, 150, -170), Quaternion.Euler(0, 50, 0)); s.gameObject.AddComponent<Drift>(); }
        }
        static System.Func<string, Material> Paint(int i) { string[] c = { "car_paint", "car_paint_b", "car_paint_c", "car_paint_d" }; string to = c[i%4]; return n => n == "car_paint" ? Kit.Mat(to) : null; }
        static Rigidbody Body(GameObject g) { var b = g.AddComponent<Rigidbody>(); b.isKinematic = true; b.interpolation = RigidbodyInterpolation.None; return b; }
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0 || !World.Ready || !World.I.City.gameObject.activeSelf) return; Vector3 cam = Cam.Position; var h = Game.Hero;
            foreach (var c in cars)
            {
                if (!c.T) continue; float want = Panic ? 0 : c.Max; Vector3 p = c.T.position, f = c.T.forward; foreach (var o in cars) if (o != c && o.T) { Vector3 d = o.T.position-p; float a = Vector3.Dot(d, f); if (a > 0 && a < 16 && Mathf.Abs(Vector3.Dot(d, c.T.right)) < 2.4f) want = Mathf.Min(want, Mathf.Max(0, (a-(c.Len+o.Len)*.5f-2.2f)*1.2f)); } bool blocked = false; void Avoid(Vector3 x, float r) { Vector3 d = x-p; float a = Vector3.Dot(d, f); if (a > -1 && a < 14 && Mathf.Abs(d.y) < 3 && Mathf.Abs(Vector3.Dot(d, c.T.right)) < r) { want = Mathf.Min(want, Mathf.Max(0, a-c.Len*.5f-3)); blocked = true; } }
                if (h && !h.Flying) Avoid(h.transform.position, 1.9f); foreach (var v in Vehicle.All) if (v) Avoid(v.transform.position, 2.6f); if (blocked && c.V < .4f) { c.Wait += dt; c.Horn -= dt; if (c.Horn <= 0) { c.Horn = Kit.R(2.5f, 6); Sfx.Play("horn", p, .35f, Kit.R(.85f, 1.15f), 8); } } else c.Wait = 0; c.V = Mathf.MoveTowards(c.V, want, (want < c.V ? 13 : 3.6f)*dt); c.D += c.V*dt; bool near = (p-cam).sqrMagnitude < 40000; if (!near && Time.frameCount%3 != 0) continue;
                Vector3 a1 = World.Along(c.P, c.D, out var d1), a2 = World.Along(c.P, c.D+c.Len*.32f, out _), a0 = World.Along(c.P, c.D-c.Len*.32f, out _); Vector3 dir = a2-a0; if (dir.sqrMagnitude < .01f) dir = d1; c.T.SetPositionAndRotation((a0+a2)*.5f, Kit.Damp(c.T.rotation, Quaternion.LookRotation(dir), 9, dt)); if (near) foreach (var w in c.W) if (w) w.Rotate(c.V/.34f*Mathf.Rad2Deg*dt, 0, 0, Space.Self);
            }
            foreach (var f in flyers)
            {
                float v = f.V; if (f.Tram) { Vector3 stop = new Vector3(-14, 11, -112); float d = Kit.Flat(f.T.position-stop).magnitude; if (d < 26 && f.Stop < 6) v = Mathf.Max(d < 7 ? 0 : 3, d*.35f); if (d < 7) f.Stop += dt; if (d > 60) f.Stop = 0; } else if (Panic) v *= 1.7f; f.D += v*dt; Vector3 p = World.Along(f.P, f.D, out _), q = World.Along(f.P, f.D+6, out _); Vector3 dir = q-p; if (dir.sqrMagnitude < .01f) continue; if (!f.Tram) p.y += Mathf.Sin(Time.time*.6f+f.Phase)*.7f; var r = Quaternion.LookRotation(dir); if (!f.Tram) { float turn = Vector3.SignedAngle(f.T.forward, dir, Vector3.up); r *= Quaternion.Euler(0, 0, -Mathf.Clamp(turn*2, -16, 16)); } f.T.SetPositionAndRotation(p, Kit.Damp(f.T.rotation, r, f.Tram ? 12 : 2, dt));
            }
            foreach (var c in people) c.Tick(dt, cam, h);
        }
    }
    /// <summary>Slow airship circle.</summary>
    public sealed class Drift : MonoBehaviour { Vector3 c; float a; void Start() => c = transform.position; void Update() { a += Time.deltaTime*.012f; Vector3 p = new Vector3(Mathf.Sin(a)*210, c.y+Mathf.Sin(Time.time*.2f)*3, Mathf.Cos(a)*210); transform.SetPositionAndRotation(p, Quaternion.Euler(0, a*Mathf.Rad2Deg+90, Mathf.Sin(Time.time*.17f)*1.5f)); } }

    /// <summary>Pedestrian on a path. Watches the hero, waves, flees when the sky opens.</summary>
    public sealed class Citizen
    {
        Transform t; Rig rig; NxModel m; World.PathDef p; float d, speed, dir, side, mood, skip, watch; bool shown = true, idle; string act, name; static readonly string[] Names = { "Mara", "Ilyas", "Bettina", "Tomo", "Osric", "Pim", "Halina", "Dev" }; public static readonly string[] Lines = { "You're the courier! My cousin still has the parcel you dropped from 200 metres.", "My grandmother remembers the first Fold. She still keeps a square loaf of bread from it.", "They say the arcade cabinets were built from what fell out of the sky.", "If you go up to Tamarind Heights, stay off the Syndicate's ridge.", "The tram is late. The tram has been late since the Fold.", "Nice suit. Is that brass real?", "Someone put portals in the plaza and nobody asked the district council.", "I sell fish. The fish are normal. That is my entire slogan." };
        public static Citizen Make(Transform root, World.PathDef path, int i)
        {
            int who = i%Names.Length; string id = "heroes/citizen_"+(char)('a'+who); if (!Kit.Has(id)) { who %= 4; id = "heroes/citizen_"+(char)('a'+who); } var c = new Citizen { p = path, d = Random.value*path.Length, speed = Kit.R(1.15f, 1.7f), dir = i%2 == 0 ? 1 : -1, side = Kit.R(-.5f, .5f)*path.width }; c.m = Kit.Spawn(id, root); c.name = Names[who]; if (i >= Names.Length) Persona.Recolour(c.m, i); c.t = c.m.transform; c.t.localScale = Vector3.one*Kit.R(.95f, 1.04f); c.rig = Rig.On(c.m); if (i%5 == 4) { c.idle = true; c.act = Kit.Pick("talk", "idle", "talk"); } Use.Add(Vector3.up, 2.2f, "Talk", c.Talk, () => c.shown && !Life.Panic, c.t); return c;
        }
        static int line; void Talk() { watch = 4; rig.Do("talk"); Hud.Say(name, Lines[line++%Lines.Length], 5); Game.Report("talk"); }
        public void Tick(float dt, Vector3 cam, Hero h)
        {
            Vector3 at = t.position; float far = (at-cam).magnitude; bool show = far < (Settings.Quality < 2 ? 55 : 110); if (show != shown) { shown = show; m.Show(show); } bool flee = Life.Panic; float v = 0; watch -= dt; mood -= dt; if (h && far < 40) { float dh = (h.transform.position-at).magnitude; if (!flee && mood <= 0 && dh < 14 && (h.Flying && h.Velocity.magnitude < 14 || h.Form == Form.Ascended || h.Rig.Base == "dance")) { mood = Kit.R(10, 20); watch = 3; rig.Do(Kit.Pick("wave", "cheer", "wave"), 1, false, .3f); } if (dh < 1.1f && !h.Flying) side = Mathf.MoveTowards(side, side+Mathf.Sign(Vector3.Dot(at-h.transform.position, t.right))*dir, dt*2); }
            if (flee) v = speed*3.4f; else if (!idle && watch <= 0) v = speed; d += v*dir*dt; if (!p.closed && (d <= 0 || d >= p.Length)) { dir = -dir; d = Mathf.Clamp(d, 0, p.Length); } side = Mathf.Clamp(side, -p.width, p.width); Vector3 q = World.Along(p, d, out var f)+Vector3.Cross(Vector3.up, f)*side; if ((q-at).sqrMagnitude > 100) at = q; if (shown && Physics.Raycast(q+Vector3.up*1.2f, Vector3.down, out var g, 3, L.Sight, QueryTriggerInteraction.Ignore)) q.y = g.point.y; t.position = new Vector3(q.x, Mathf.Lerp(at.y, q.y, 1-Mathf.Exp(-12*dt)), q.z); if (!shown) return; Vector3 look = watch > 0 && h ? Kit.Flat(h.transform.position-at) : f*dir; if (idle && watch <= 0) look = Quaternion.Euler(0, side*90, 0)*f; if (look.sqrMagnitude > .01f) t.rotation = Kit.Damp(t.rotation, Quaternion.LookRotation(look), 5, dt);
            skip += dt; float every = far > 60 ? .1f : far > 25 ? .045f : 0; if (skip < every) return; if (v > .1f) rig.Move(v); else rig.Play(idle && watch <= 0 ? act : "idle", .3f); rig.Tick(skip); skip = 0;
        }
    }
}
