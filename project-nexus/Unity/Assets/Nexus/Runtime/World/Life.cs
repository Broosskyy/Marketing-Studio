using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Everything that moves in the city by itself. Trams and air barges here; cars, people, birds and boats in their own classes.</summary>
    public sealed class Life : MonoBehaviour
    {
        public static Life I; public static bool Panic; readonly List<Flyer> flyers = new List<Flyer>();
        public Traffic Traffic { get; private set; }
        public Crowd Crowd { get; private set; }
        Birds birds;
        Boats boats;
        readonly List<Vector3> stops = new List<Vector3>();
        sealed class Flyer { public Transform T; public Rigidbody B; public World.PathDef P; public float D, V, Phase; public bool Tram; public float Stop; }
        public static void Create(Transform root) { I = new GameObject("Life").AddComponent<Life>(); I.transform.SetParent(root, false); Panic = false; I.Fill(); }
        void Fill()
        {
            int q = Settings.Quality; Traffic = new Traffic(transform);
            Crowd = new Crowd(transform);
            birds = new Birds(transform);
            boats = new Boats(transform);
            SunderGorge.Create(transform);
            stops.Add(new Vector3(-14, 11, -112));
            var second = World.Path("tram_2");
            if (second != null && World.Has("station_platform")) stops.Add(World.Along(second, World.Nearest(second, World.At("station_platform")), out _));
            foreach (var p in World.Paths("tram")) for (int i = 0; i < 2; i++) for (int j = 0; j < 2; j++) { var m = Kit.Spawn("city/monorail_car", transform); m.gameObject.AddComponent<Mover>(); flyers.Add(new Flyer { T = m.transform, B = Body(m.gameObject), P = p, D = p.Length*i/2-j*13.6f, V = 13, Tram = true }); }
            int f = 0; foreach (var p in World.Paths("flyer")) { int n = q == 0 ? 1 : 3; for (int i = 0; i < n; i++) { string id = f++%3 == 2 ? "vehicles/flyer_barge" : "vehicles/flyer_pod"; if (!Kit.Has(id)) continue; var m = Kit.Spawn(id, transform); m.Layer(L.Vehicle); m.gameObject.AddComponent<Mover>(); flyers.Add(new Flyer { T = m.transform, B = Body(m.gameObject), P = p, D = p.Length*i/n, V = Kit.R(9, 15), Phase = Kit.R(0, 9) }); } }
            if (Kit.Has("vehicles/skyship")) { var s = Kit.Spawn("vehicles/skyship", transform); s.transform.SetPositionAndRotation(new Vector3(-150, 150, -170), Quaternion.Euler(0, 50, 0)); s.gameObject.AddComponent<Drift>(); }
        }
        static Rigidbody Body(GameObject g) { var b = g.AddComponent<Rigidbody>(); b.isKinematic = true; b.interpolation = RigidbodyInterpolation.None; return b; }
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0 || !World.Ready || !World.I.City.gameObject.activeSelf) return; Vector3 cam = Cam.Position; var h = Game.Hero;
            Traffic.Tick(dt, cam, h);
            Crowd.Tick(dt, cam, h);
            birds.Tick(dt, cam, h);
            boats.Tick(dt);
            foreach (var f in flyers)
            {
                float v = f.V; if (f.Tram) { float d = 999; foreach (var stop in stops) d = Mathf.Min(d, Kit.Flat(f.T.position-stop).magnitude); if (d < 26 && f.Stop < 6) v = Mathf.Max(d < 7 ? 0 : 3, d*.35f); if (d < 7) f.Stop += dt; if (d > 60) f.Stop = 0; } else if (Panic) v *= 1.7f; f.D += v*dt; Vector3 p = World.Along(f.P, f.D, out _), q = World.Along(f.P, f.D+6, out _); Vector3 dir = q-p; if (dir.sqrMagnitude < .01f) continue; if (!f.Tram) p.y += Mathf.Sin(Time.time*.6f+f.Phase)*.7f; var r = Quaternion.LookRotation(dir); if (!f.Tram) { float turn = Vector3.SignedAngle(f.T.forward, dir, Vector3.up); r *= Quaternion.Euler(0, 0, -Mathf.Clamp(turn*2, -16, 16)); } f.T.SetPositionAndRotation(p, Kit.Damp(f.T.rotation, r, f.Tram ? 12 : 2, dt));
            }
        }
    }
    /// <summary>Slow airship circle.</summary>
    public sealed class Drift : MonoBehaviour { Vector3 c; float a; void Start() => c = transform.position; void Update() { a += Time.deltaTime*.012f; Vector3 p = new Vector3(Mathf.Sin(a)*210, c.y+Mathf.Sin(Time.time*.2f)*3, Mathf.Cos(a)*210); transform.SetPositionAndRotation(p, Quaternion.Euler(0, a*Mathf.Rad2Deg+90, Mathf.Sin(Time.time*.17f)*1.5f)); } }
}
