using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;

namespace Nexus
{
    /// <summary>
    /// Test bench of the Atelier: figures walk on a moving floor, time can be slowed or stepped, bones, contacts and foot tracks are drawn over the picture,
    /// and series of pictures or films are written to the disk. It shows the same rigs and clips as the game, nothing is played specially for it.
    /// </summary>
    public sealed class Bench : MonoBehaviour
    {
        public static Bench I;

        // ---- time
        public static readonly string[] RateNames = { "100 %", "50 %", "25 %", "10 %", "Stop" };
        static readonly float[] rates = { 1, .5f, .25f, .1f, 0 };
        public int Rate;
        int steps;
        /// <summary>Single picture at 60 per second, only sensible while stopped.</summary>
        public void Step(int n = 1) { Rate = 4; steps += n; }
        /// <summary>Time the figures get for a picture that took dt.</summary>
        public float Clock(float dt)
        {
            if (Rate < 4) return dt*rates[Rate];
            float t = steps/60f; steps = 0; return t;
        }

        // ---- floor
        public static readonly string[] Ways = { "Stand", "Forward", "Forward right", "Right", "Back right", "Backward", "Back left", "Left", "Forward left" };
        public static readonly string[] Paces = { "Walk", "Run", "Sprint" };
        public int Way, Pace = 1;
        public bool Skeleton, Tracks = true;
        Vector3 floor;

        /// <summary>Velocity in the space of a figure. Backwards and sideways nobody sprints.</summary>
        Vector3 Velocity(BodyPlan b)
        {
            if (Way == 0) return Vector3.zero;
            float a = (Way-1)*45*Mathf.Deg2Rad; bool ahead = Way == 1 || Way == 2 || Way == 8;
            float s = Pace == 0 ? 1.4f : Pace == 1 || !ahead ? b.Move.Run : b.Move.Sprint;
            return new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a))*s;
        }

        /// <summary>Walks a figure on the spot. False when the bench stands still and clips may play.</summary>
        public bool Drive(Rig r, string body)
        {
            if (Way == 0) return false;
            var v = Velocity(BodyPlans.Get(body));
            r.LocalVelocity = v;
            r.Move(v.magnitude, v.z < -.1f);
            return true;
        }

        // ---- drawing
        sealed class Track { public readonly List<Vector3> P = new List<Vector3>(); public readonly List<bool> Down = new List<bool>(); public float Low = 9; }
        readonly Dictionary<Transform, Track> tracks = new Dictionary<Transform, Track>();
        readonly List<Vector3> v = new List<Vector3>(); readonly List<Color> c = new List<Color>(); readonly List<int> n = new List<int>();
        Mesh mesh; MeshRenderer view;
        static readonly Color bone = new Color(1, .82f, .4f, .95f), good = new Color(.35f, 1, .55f, 1), air = new Color(.5f, .7f, 1, .5f), line = new Color(.8f, .9f, 1, .3f);

        public static void Create(Transform parent)
        {
            I = Kit.Child(parent, "Bench").gameObject.AddComponent<Bench>();
            var g = I.gameObject; I.mesh = new Mesh { name = "bench", indexFormat = IndexFormat.UInt32 }; I.mesh.MarkDynamic();
            g.AddComponent<MeshFilter>().sharedMesh = I.mesh;
            I.view = g.AddComponent<MeshRenderer>(); I.view.sharedMaterial = new Material(Kit.Sh("Overlay")); I.view.shadowCastingMode = ShadowCastingMode.Off; I.view.enabled = false;
        }

        /// <summary>A strip that faces the camera, w metres wide. Plain lines are one pixel and vanish on large screens.</summary>
        public void Line(Vector3 a, Vector3 b, Color k, float w = .006f)
        {
            Vector3 s = Vector3.Cross(b-a, Cam.Position-a).normalized*w*.5f; int i = v.Count;
            v.Add(a-s); v.Add(a+s); v.Add(b+s); v.Add(b-s); for (int q = 0; q < 4; q++) { c.Add(k); n.Add(i+q); }
        }
        public void Cross(Vector3 p, float s, Color k) { Line(p-Vector3.right*s, p+Vector3.right*s, k); Line(p-Vector3.up*s, p+Vector3.up*s, k); Line(p-Vector3.forward*s, p+Vector3.forward*s, k); }

        public void Clear() { tracks.Clear(); floor = Vector3.zero; Way = 0; Rate = 0; steps = 0; }

        /// <summary>After the figures have moved. Rigs with the body each one stands for, dt as Clock gave it.</summary>
        public void Draw(List<(Rig rig, string body)> all, float ground, float dt)
        {
            v.Clear(); c.Clear(); n.Clear();
            bool on = Skeleton || Way > 0;
            view.enabled = on;
            if (!on) return;
            for (int i = 0; i < all.Count; i++)
            {
                var (r, body) = all[i];
                if (!r) continue;
                if (Skeleton) foreach (var t in r.T) if (t && t.parent && Array.IndexOf(r.T, t.parent) >= 0) Line(t.parent.position, t.position, bone, .012f);
                if (Way == 0) continue;
                var world = r.transform.TransformDirection(Velocity(BodyPlans.Get(body)));
                if (i == 0) floor += world*dt;
                if (Tracks) { Foot(r.FootR, world, ground, dt); Foot(r.FootL, world, ground, dt); }
            }
            if (Way > 0) Grid(all.Count > 0 && all[0].rig ? all[0].rig.transform.position : transform.position, ground);
#if !NEXUS_SIM   // the simulation draws nothing
            mesh.Clear(); mesh.SetVertices(v); mesh.SetColors(c); mesh.SetIndices(n, MeshTopology.Quads, 0); mesh.bounds = new Bounds(transform.InverseTransformPoint(all.Count > 0 && all[0].rig ? all[0].rig.transform.position : Vector3.zero), Vector3.one*60);
#endif
            transform.position = Vector3.zero;
        }

        /// <summary>One metre squares that run under the figure at its speed. A planted foot must stay on its place in them.</summary>
        void Grid(Vector3 at, float y)
        {
            float ox = Mathf.Repeat(-floor.x, 1), oz = Mathf.Repeat(-floor.z, 1); const int R = 6;
            for (int i = -R; i <= R; i++)
            {
                Line(new Vector3(at.x+i+ox, y+.004f, at.z-R), new Vector3(at.x+i+ox, y+.004f, at.z+R), line);
                Line(new Vector3(at.x-R, y+.004f, at.z+i+oz), new Vector3(at.x+R, y+.004f, at.z+i+oz), line);
            }
        }

        /// <summary>Track of a foot on the moving floor: green where it stands still, red where it slides, pale in the air.</summary>
        void Foot(Transform f, Vector3 world, float ground, float dt)
        {
            if (!tracks.TryGetValue(f, out var k)) tracks[f] = k = new Track();
            for (int i = 0; i < k.P.Count; i++) k.P[i] -= world*dt;
            float h = f.position.y-ground; k.Low = Mathf.Min(k.Low+dt*.02f, h);
            if (dt > 0) { k.P.Add(f.position); k.Down.Add(h < k.Low+.025f); if (k.P.Count > 90) { k.P.RemoveAt(0); k.Down.RemoveAt(0); } }
            for (int i = 1; i < k.P.Count; i++)
            {
                bool down = k.Down[i] && k.Down[i-1]; float slip = down && dt > 0 ? Vector3.ProjectOnPlane(k.P[i]-k.P[i-1], Vector3.up).magnitude/Mathf.Max(dt, .002f) : 0;
                Line(k.P[i-1], k.P[i], !down ? air : Color.Lerp(good, Color.red, Mathf.Clamp01(slip/Mathf.Max(.4f, world.magnitude*.25f))));
            }
        }

        // ---- pictures and films
        public static string Folder => Path.Combine(Application.persistentDataPath, "Atelier");
        public bool Working { get; private set; }
        public string Last = "";

        /// <summary>Eight sides of what stands on the stage, controls hidden by the caller.</summary>
        public void Series(string name, Action done)
        {
            if (!Working) StartCoroutine(Series_(name, done));
        }
        IEnumerator Series_(string name, Action done)
        {
            Working = true; string dir = Fresh(name); float yaw = Cam.OrbitYaw, pitch = Cam.OrbitPitch;
            for (int i = 0; i < 8; i++)
            {
                Cam.OrbitYaw = yaw+i*45; Cam.OrbitPitch = 8;
                yield return new WaitForSecondsRealtime(.4f);
                yield return Save(Path.Combine(dir, $"{i*45:000}.png"));
            }
            Cam.OrbitYaw = yaw; Cam.OrbitPitch = pitch; Last = dir; Working = false; done?.Invoke();
        }

        /// <summary>Every picture of the next seconds at 60 per second, however long the PC needs for it. Joined to a film with one ffmpeg line that lies next to them.</summary>
        public void Film(string name, float seconds, Action done)
        {
            if (!Working) StartCoroutine(Film_(name, seconds, done));
        }
        public bool Filming { get; private set; }
        IEnumerator Film_(string name, float seconds, Action done)
        {
            Working = Filming = true; string dir = Fresh(name+"_film"); int all = Mathf.RoundToInt(seconds*60);
            for (int i = 0; i < all; i++) yield return Save(Path.Combine(dir, $"{i:00000}.jpg"));
            File.WriteAllText(Path.Combine(dir, "film.cmd"), "ffmpeg -y -framerate 60 -i %%05d.jpg -c:v libx264 -crf 18 -pix_fmt yuv420p film.mp4\r\n");
            Last = dir; Working = Filming = false; done?.Invoke();
        }

        static string Fresh(string name)
        {
            foreach (char x in Path.GetInvalidFileNameChars()) name = name.Replace(x, '_');
            string dir = Path.Combine(Folder, name.Replace(' ', '_').ToLowerInvariant()+"_"+DateTime.Now.ToString("yyyyMMdd_HHmmss"));
            Directory.CreateDirectory(dir); return dir;
        }
        static readonly WaitForEndOfFrame end = new WaitForEndOfFrame();
        static IEnumerator Save(string path)
        {
            yield return end;
#if !NEXUS_SIM
            var t = new Texture2D(Screen.width, Screen.height, TextureFormat.RGB24, false);
            t.ReadPixels(new Rect(0, 0, Screen.width, Screen.height), 0, 0); t.Apply(false);
            File.WriteAllBytes(path, path.EndsWith(".jpg") ? t.EncodeToJPG(92) : t.EncodeToPNG());
            Destroy(t);
#endif
        }
    }
}
