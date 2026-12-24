using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Meridian Loop: one lap against the clock and three drivers.</summary>
    public sealed class Race : MonoBehaviour
    {
        public static Race I; public RaceClock Clock; World.PathDef path; readonly List<Transform> gates = new List<Transform>(); readonly List<float> at = new List<float>(); readonly List<Rival> rivals = new List<Rival>(); Car car; float count; public bool Active { get; private set; } int said; const int Gates = 16; const float Gold = 50; public int Place { get { float me = Clock.Progress*path.Length+Part(); int p = 1; foreach (var r in rivals) if (r.Total > me) p++; return p; } }
        sealed class Rival { public Car C; public float Total, Last, Skill, Stuck; public string Name; }
        public static void Create(Transform root) { I = new GameObject("Race").AddComponent<Race>(); I.transform.SetParent(root, false); I.path = World.Path("race_loop"); Vector3 p = World.On("race_start"); Mark.Add("race", "Meridian Loop", "flag", p, new Color(1, .55f, .35f)); var post = Kit.Spawn("city/holo_terminal", I.transform); post.transform.SetPositionAndRotation(p+new Vector3(-9.5f, 0, 3), Quaternion.Euler(0, 90, 0)); Use.Add(post.transform.position+Vector3.up, 3.2f, "Start time trial: Meridian Loop", I.Begin, () => !I.Active); }
        float Part() { int prev = (Clock.Next+Gates-1)%Gates; float d = World.Nearest(path, car.transform.position)-at[prev]; return Mathf.Clamp(Mathf.Repeat(d+path.Length*.5f, path.Length)-path.Length*.5f, -20, path.Length/Gates+20); }
        /// <summary>True once the car is well past a gate it did not drive through.</summary>
        public bool Missed => Active && count <= 0 && Clock.Next > 0 && Part() > path.Length/Gates+16; public float GateAt => at[Clock.Next]; float missNote;
        public void Begin()
        {
            if (Active || path == null) return; if (Vehicle.Now) Vehicle.Now.Exit(); Active = true; Clock = new RaceClock(Gates, 1); float s = World.Nearest(path, World.At("race_start")); at.Clear(); for (int i = 0; i < Gates; i++) at.Add(Mathf.Repeat(s+12+path.Length*i/Gates, path.Length)); for (int i = 0; i < Gates; i++) { var g = Kit.Spawn("city/pk_ring", transform).transform; Vector3 p = World.Along(path, at[i], out var d); g.SetPositionAndRotation(p+Vector3.up*2.6f, Quaternion.LookRotation(d)); g.localScale = new Vector3(1.8f, 1.15f, 1.6f); g.gameObject.SetActive(false); gates.Add(g); } Vector3 a = World.Along(path, s, out var dir); float yaw = Mathf.Atan2(dir.x, dir.z)*Mathf.Rad2Deg; Vector3 side = Vector3.Cross(Vector3.up, dir);
            car = Game.Car; car.Place(a-side*2.6f, yaw); car.Enter(); car.Frozen = true; string[] names = { "Oda", "Piet", "Ximena" }; for (int i = 0; i < 3; i++) { var c = Vehicle.Make<Car>("Rival "+names[i], World.Along(path, s-7*(i+1)+4, out _)+side*(i%2 == 0 ? 2.6f : -2.6f)+Vector3.up*.4f, yaw); c.M.Paint(n => n == "car_paint" ? Kit.Mat(new[] { "car_paint_b", "car_paint_c", "car_paint_d" }[i]) : null); c.Auto = true; c.CanHover = false; c.Frozen = true; rivals.Add(new Rival { C = c, Skill = .84f+i*.055f, Name = names[i], Last = World.Nearest(path, c.transform.position) }); }
            count = 3.99f; said = 4; Sfx.Song("race_loop"); Hud.Banner("MERIDIAN LOOP", "One lap, sixteen gates"); foreach (var u in Mark.All) if (u.Name.StartsWith("Rival")) u.Show = () => false; Game.Status = Line;
        }
        string Line() => count > 0 ? Loc.T("Get ready") : Loc.F("{0}     Gate {1}/{2}     Place {3}/{4}     Gold {5}", RaceClock.Format(Clock.Time), Clock.Next == 0 ? Gates : Clock.Next, Gates, Place, rivals.Count+1, RaceClock.Format(Gold));
        void Update()
        {
            if (!Active) return; float dt = Time.deltaTime; if (dt <= 0) return; if (count > 0) { count -= dt; int c = Mathf.CeilToInt(count); if (c < said) { said = c; if (c > 0) { Hud.Big(c.ToString()); Sfx.Ui("race_tick"); } } if (count <= 0) { Hud.Big("GO"); Sfx.Ui("race_go"); Clock.Start(); car.Frozen = false; foreach (var r in rivals) r.C.Frozen = false; } return; }
            Clock.Tick(dt); for (int i = 0; i < Gates; i++) { bool on = i == Clock.Next || i == (Clock.Next+1)%Gates; if (gates[i].gameObject.activeSelf != on) gates[i].gameObject.SetActive(on); } Vector3 local = Quaternion.Inverse(gates[Clock.Next].rotation)*(car.transform.position-gates[Clock.Next].position); if (Mathf.Abs(local.x) < 10 && Mathf.Abs(local.z) < 3.5f && Mathf.Abs(local.y) < 7) { var g = gates[Clock.Next]; Fx.Ring(g.position, g.forward, 3, 9, .5f, Fx.White, Fx.Amber); Sfx.Ui("checkpoint"); car.Boost = Mathf.Min(1, car.Boost+.08f); Clock.Cross(Clock.Next); if (Clock.Done) { Finish(); return; } }
            missNote -= dt; if (Missed && missNote <= 0) { missNote = 4; Hud.Note($"Gate {Clock.Next} missed. Turn back"); Sfx.Ui("ui_error"); }
            foreach (var r in rivals) Drive(r, dt); if (!car.Driven) Stop("Race left"); else if (Clock.Time > 300) Stop("Out of time");
        }
        void Drive(Rival r, float dt)
        {
            var c = r.C; float d = World.Nearest(path, c.transform.position), delta = Mathf.Repeat(d-r.Last+path.Length*.5f, path.Length)-path.Length*.5f; r.Total += delta; r.Last = d; float v = c.B.linearVelocity.magnitude; Vector3 aim = World.Along(path, d+8+v*.55f, out var dir); aim += Vector3.Cross(Vector3.up, dir)*Mathf.Sin(d*.013f+r.Skill*40)*2.4f; Vector3 l = c.transform.InverseTransformPoint(aim); c.SteerIn = Mathf.Clamp(Mathf.Atan2(l.x, l.z)*2.4f, -1, 1); World.Along(path, d+18+v*1.1f, out var ahead); float bend = Vector3.Angle(c.transform.forward, ahead), want = Mathf.Lerp(46, 13, Mathf.InverseLerp(6, 60, bend))*r.Skill; float gap = r.Total-(Clock.Progress*path.Length); want *= gap > 60 ? .88f : gap < -60 ? 1.12f : 1; c.Throttle = v < want ? 1 : 0; c.BrakeIn = v > want+5 ? .8f : 0; c.Hand = false; r.Stuck = v < 2 ? r.Stuck+dt : 0; if (r.Stuck > 2.5f || c.transform.up.y < .3f) { r.Stuck = 0; Vector3 p = World.Along(path, d+2, out var f); c.Place(p, Mathf.Atan2(f.x, f.z)*Mathf.Rad2Deg); }
        }
        void Finish()
        {
            float t = Clock.Time; int place = Place, medal = RaceClock.Medal(t, Gold); bool best = Game.Profile.Beat("race", t, true); int pay = 120+medal*140+(place == 1 ? 200 : 0); Game.Profile.Earn(pay); Game.Profile.Learn(90+medal*50); if (medal == 3 && place == 1) Game.Profile.Add("trophy_race"); Hud.Banner(Loc.T(new[] { "FINISHED", "BRONZE", "SILVER", "GOLD" }[medal])+"  "+RaceClock.Format(t), Loc.F(best ? "Place {0}  ·  personal best  ·  +{1} credits" : "Place {0}  ·  +{1} credits", place, pay)); Sfx.Ui("stinger_victory", .8f); Game.Report("race"); End();
        }
        void Stop(string why) { Hud.Note(why); End(); } void End() { Active = false; car.Frozen = false; foreach (var r in rivals) if (r.C) Destroy(r.C.gameObject); rivals.Clear(); foreach (var g in gates) Destroy(g.gameObject); gates.Clear(); Mark.All.RemoveAll(x => x.Name == "" || x.T == null && x.Id.StartsWith("Rival")); Game.Status = null; Game.Music(); }
    }
}
