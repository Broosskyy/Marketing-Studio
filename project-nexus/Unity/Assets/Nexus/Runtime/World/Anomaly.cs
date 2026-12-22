using UnityEngine;

namespace Nexus
{
    /// <summary>Field in which the invading reality rules: materials snap to cells, gravity drops, loose cubes drift upwards.</summary>
    public sealed class Anomaly : MonoBehaviour
    {
        public static Anomaly I; public static Vector3 Center; public static float Radius; float want, rate = 6; bool was; float next; public static bool Inside(Vector3 p) => Radius > 1 && (p-Center).sqrMagnitude < Radius*Radius; Transform sky; MeshRenderer disc, rim; float size, sizeWant; public static bool Open => I && I.sizeWant > 0;
        public static void Create(Transform root) { I = new GameObject("Anomaly").AddComponent<Anomaly>(); I.transform.SetParent(root, false); Radius = 0; Push(); }
        static void Push() { Shader.SetGlobalVector("_NxAnomaly", new Vector4(Center.x, Center.y, Center.z, Radius)); Shader.SetGlobalVector("_NxAnomalyParams", new Vector4(1, .8f, Time.time, 0)); }
        public static void Grow(Vector3 c, float radius, float speed) { Center = c; I.want = radius; I.rate = speed; } public static void Shrink(float speed = 16) { I.want = 0; I.rate = speed; }
        /// <summary>The tear in the sky.</summary>
        public static void Tear(Vector3 at, float size)
        {
            if (!I.sky) { I.sky = Kit.Child(I.transform, "tear"); I.disc = Fx.Surface(I.sky, Fx.Quad, 7, Fx.Magenta*1.3f, Fx.Violet, new Vector4(.3f, 0, 0, 0), 1); I.rim = Fx.Surface(I.sky, Fx.Quad, 4, Fx.White, Fx.Magenta, new Vector4(.10f, 0, 0, 0), 1); I.rim.transform.localScale = Vector3.one*1.12f; } I.sky.position = at; I.sizeWant = size; Look.Rift = 0;
        }
        public static void Close() { if (I) I.sizeWant = 0; }
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0) return; Radius = Mathf.MoveTowards(Radius, want, rate*dt); if (Radius > 0 || was) Push(); was = Radius > 0; var h = Game.Hero; bool inside = h && Inside(h.Center); if (h) h.Gravity = Mathf.MoveTowards(h.Gravity, inside ? .5f : 1, dt*2); if (inside && !World.In("voxel", h.Center)) Game.Report("inside"); next -= dt; if (inside && next <= 0) { next = .06f; Vector3 p = h.Center+Random.insideUnitSphere*18; if (Kit.Ground(p, out var g, 8, 16)) Fx.Emit(Puff.Pixel, g.point, Vector3.up, .15f, 1, 1.4f, Kit.R(.1f, .42f), 4, Color.white); }
            size = Mathf.MoveTowards(size, sizeWant, dt*Mathf.Max(18, sizeWant*.4f)); Look.Rift = Mathf.MoveTowards(Look.Rift, sizeWant > 0 ? 1 : 0, dt*.4f); if (sky) { sky.gameObject.SetActive(size > .1f); if (size > .1f) { sky.localScale = Vector3.one*size*(1+.02f*Mathf.Sin(Time.time*3)); Vector3 to = Cam.Position-sky.position; sky.rotation = Quaternion.LookRotation(-to)*Quaternion.Euler(0, 0, Time.time*4); Look.RiftDir = (sky.position-Cam.Position).normalized; if (Kit.Chance(dt*5)) { Vector3 a = sky.position+sky.rotation*(Quaternion.Euler(0, 0, Kit.R(0, 360))*Vector3.up*size*.5f); Fx.Beam(a, a+Random.insideUnitSphere*size*.8f+Vector3.down*size*.4f, 1.6f, .22f, Fx.White, Fx.Magenta, true); if (Kit.Chance(.3f)) Sfx.Play("thunder", a, .7f, 1.3f, 80, .6f); } if (Kit.Chance(dt*14)) Fx.Emit(Puff.Pixel, sky.position+Random.insideUnitSphere*size*.4f, Vector3.down, .4f, 1, 12, Kit.R(.4f, 1.3f), 5, Color.white); } }
        }
    }
}
