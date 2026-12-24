using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Materials of the pilot bodies. All go through the shaders of the game, so sun, shadow, fog and wetness treat them like everything else.</summary>
    public static class PilotMats
    {
        static readonly Dictionary<string, Material> all = new Dictionary<string, Material>();
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() => all.Clear();
        public static Material Of(string name, string hex, string tex = null, float tile = 1, float metallic = 0, float smooth = .35f, string wear = null, float wearing = 0, float coat = 0, string shader = "surface", string glow = null, float power = 1, float wind = 0)
        {
            if (all.TryGetValue(name, out var m) && m) return m;
            float[] C(string h) { ColorUtility.TryParseHtmlString(h, out var c); return new[] { c.r, c.g, c.b }; }
            m = Kit.Make(new Kit.MatDef { name = "pilot_"+name, shader = shader, tex = tex, color = C(hex), wearColor = C(wear ?? hex), tile = tile, metallic = metallic, smoothness = smooth, wear = wearing, coat = coat, emission = C(glow ?? "#000000"), glow = glow == null ? 0 : power, wind = wind });
            return all[name] = m;
        }
        public static Material Chalk => Of("chalk", "#D9CFBC", "limestone", .9f, 0, .34f, "#F1EADB", .5f);
        public static Material Basalt => Of("basalt", "#5D6670", "slate", 1.6f, 0, .38f, "#8E979E", .5f);
        public static Material Brass => Of("brass", "#C39A4E", "brushed", .5f, 1, .7f, "#F0D59A", 1);
        public static Material Iron => Of("iron", "#565C62", "brushed", .5f, 1, .48f, "#A9B0B4", 1);
        public static Material Dark => Of("dark", "#24272B", null, 1, 0, .3f);
        public static Material Enamel => Of("enamel", "#B4533A", "paint", .8f, .1f, .74f, "#7E8488", 1, .7f, "armor");
        public static Material Reed => Of("reed", "#A08A5C", "bark", .7f, 0, .22f, "#C8B684", .4f);
        public static Material Root => Of("root", "#5C4836", "bark", .8f, 0, .2f, "#8B7050", .5f);
        public static Material Grass => Of("grass", "#7C8D47", null, 1, 0, .22f, null, 0, 0, "foliage", null, 1, .6f);
        public static Material Straw => Of("straw", "#B8A465", null, 1, 0, .25f, null, 0, 0, "foliage", null, 1, .5f);
        public static Material Cloth => Of("cloth", "#3E5A66", "fabric", .25f, 0, .16f);
        public static Material Scarf => Of("scarf", "#C9603C", "fabric", .2f, 0, .18f);
        public static Material Paper => Of("paper", "#E6DBC2", null, 1, 0, .22f);
        public static Material PaperBlue => Of("paper_blue", "#5B8EA6", null, 1, 0, .22f);
        public static Material PaperRed => Of("paper_red", "#B9553F", null, 1, 0, .22f);
        /// <summary>Warm light behind something. Small areas only: no body is its own lamp.</summary>
        public static Material Ember => Of("ember", "#3A2A16", null, 1, 0, .4f, null, 0, 0, "surface", "#FFB765", 5);
        public static Material Heart => Of("heart", "#2C3A3A", null, 1, 0, .8f, null, 0, 0, "surface", "#7FE3CF", 3.4f);
    }

    /// <summary>
    /// A tube that is drawn anew every frame along a curve of four points: root, limb, thread, cable. No joints and no weights are needed, and no memory is asked for
    /// after the start. About 0.02 ms for one of 200 points.
    /// </summary>
    /// <summary>Limbs hang under the field and not under the walker, because they do not turn with it. This leads from a limb back to whose it is.</summary>
    public sealed class LimbOf : MonoBehaviour { public PilotBody Of; }

    public sealed class Vine
    {
        readonly int around, along; readonly Vector3[] v, n; readonly Mesh mesh; public readonly Transform T; readonly MeshRenderer r; readonly float strands, twist; Bounds bounds;
        public Vine(Transform space, Material m, int along = 14, int around = 9, float strands = 0, float twist = 0, float random = .5f)
        {
            this.around = around; this.along = along; this.strands = strands; this.twist = twist; int k = (along+1)*(around+1); v = new Vector3[k]; n = new Vector3[k]; var u = new Vector2[k]; var t = new Vector4[k]; var c = new Color32[k]; var i = new int[along*around*6]; int q = 0;
            for (int b = 0; b <= along; b++) for (int a = 0; a <= around; a++)
            {
                int x = b*(around+1)+a; float groove = strands > 0 ? Mathf.Abs(Mathf.Sin(a/(float)around*Mathf.PI*strands)) : 1; u[x] = new Vector2(a/(float)around*.5f, b/(float)along*2); t[x] = new Vector4(1, 0, 0, 1); c[x] = new Color(.55f+.45f*groove, strands > 0 ? groove*groove*.7f : .2f, random, 0);
                if (a < around && b < along) { i[q++] = x; i[q++] = x+around+1; i[q++] = x+1; i[q++] = x+1; i[q++] = x+around+1; i[q++] = x+around+2; }
            }
            T = Kit.Child(space, "vine"); mesh = new Mesh { name = "vine" }; mesh.MarkDynamic(); mesh.vertices = v; mesh.normals = n; mesh.uv = u; mesh.tangents = t; mesh.colors32 = c; mesh.triangles = i; T.gameObject.AddComponent<MeshFilter>().sharedMesh = mesh; r = T.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = m;
        }
        public bool On { set { if (r.enabled != value) r.enabled = value; } get => r.enabled; }
        public Material Mat { set => r.sharedMaterial = value; }
        /// <summary>World points of a Bézier curve, radius at start and end, and how much of it has grown.</summary>
        public void Draw(Vector3 a, Vector3 b, Vector3 c, Vector3 d, float r0, float r1, float grown = 1, float wave = 0, float time = 0)
        {
            if (grown <= .001f) { On = false; return; } On = true; var m = T.worldToLocalMatrix; a = m.MultiplyPoint3x4(a); b = m.MultiplyPoint3x4(b); c = m.MultiplyPoint3x4(c); d = m.MultiplyPoint3x4(d);
            Vector3 whole = (d-a).normalized, up = Mathf.Abs(whole.y) > .8f ? Vector3.right : Vector3.up; Vector3 min = a, max = a; int k = 0;
            for (int j = 0; j <= along; j++)
            {
                float w = j/(float)along, s = w*grown, o = 1-s; Vector3 p = o*o*o*a+3*o*o*s*b+3*o*s*s*c+s*s*s*d, dir = 3*o*o*(b-a)+6*o*s*(c-b)+3*s*s*(d-c); if (dir.sqrMagnitude < 1e-10f) dir = whole; dir.Normalize(); Vector3 x = Vector3.Cross(up, dir).normalized, y = Vector3.Cross(dir, x);
                if (wave != 0) p += (x*Mathf.Sin(s*9+time)+y*Mathf.Cos(s*7+time*1.3f))*wave*s*(1-w*.3f);
                float radius = Mathf.Lerp(r0, r1, s); if (grown < 1) radius *= Mathf.Min(1, (1-w)*4+.02f); min = Vector3.Min(min, p); max = Vector3.Max(max, p);
                for (int i = 0; i <= around; i++)
                {
                    float phi = i/(float)around*Mathf.PI*2+s*twist, cos = Mathf.Cos(phi), sin = Mathf.Sin(phi); Vector3 rad = x*cos+y*sin;
                    if (strands > 0)
                    {
                        float g = i/(float)around*Mathf.PI*strands, bulge = Mathf.Abs(Mathf.Sin(g)), slope = Mathf.Cos(g)*Mathf.Sign(Mathf.Sin(g))*strands*.5f*.32f; v[k] = p+rad*radius*(.68f+.32f*bulge); n[k] = (rad-(y*cos-x*sin)*slope).normalized;
                    }
                    else { v[k] = p+rad*radius; n[k] = rad; }
                    k++;
                }
            }
            mesh.SetVertices(v); mesh.SetNormals(n); bounds.SetMinMax(min-Vector3.one*Mathf.Max(r0, r1)*1.5f, max+Vector3.one*Mathf.Max(r0, r1)*1.5f); mesh.bounds = bounds;
        }
        public void Drop() { if (T) UnityEngine.Object.Destroy(T.gameObject); UnityEngine.Object.Destroy(mesh); }
    }

    /// <summary>
    /// What one body looks like and how it moves, reads and falls. It only looks at the body and the cues. It never decides anything: taking all figures away would not
    /// change a fight. A new kind of body is a new class here and an entry in the table, no other place has to know it.
    /// </summary>
    public abstract class Figure
    {
        static readonly Dictionary<string, Func<Figure>> made = new Dictionary<string, Func<Figure>>
        {
            { "juno", () => new JunoFigure() }, { "tessel", () => new TesselFigure() }, { "murmur", () => new MurmurFigure() }, { "rill", () => new RillFigure() }, { "thimble", () => new ThimbleFigure() },
            { "sedge", () => new SedgeFigure() }, { "gimbal", () => new GimbalFigure() }, { "tor", () => new TorFigure() },
        };
        public static Figure For(PilotBody b) { var f = made.TryGetValue(b.Plan.Id, out var x) ? x() : new TesselFigure(); f.B = b; f.T = b.transform; f.Space = Kit.Child(b.Field.transform, b.Being.Name+"_parts"); return f; }
        /// <summary>Takes everything away that does not hang on the body itself.</summary>
        public virtual void Drop() { if (Space) UnityEngine.Object.Destroy(Space.gameObject); foreach (var m in own) UnityEngine.Object.Destroy(m); own.Clear(); }

        protected PilotBody B; protected Transform T; public Transform Space { get; private set; } protected float Time_, Flash, Walked, Fallen; protected Vector3 Knock, knockV;
        /// <summary>How fast it reaches the speed it wants, in units of its running speed per second, and how fast it turns in degrees.</summary>
        public virtual float Grip => 9; public virtual float Turn => 620;
        readonly List<Material> own = new List<Material>();

        public abstract void Build();
        protected abstract void Move(float dt);
        public void Tick(float dt)
        {
            Time_ += dt; Flash = Mathf.MoveTowards(Flash, 0, dt*7); Kit.Spring(ref Knock, ref knockV, Vector3.zero, 2.6f, .42f, dt); if (!B.Alive) Fallen += dt; Walked += Kit.Flat(B.V).magnitude*dt;
            if (Flash > 0 || lit) { lit = Flash > 0; foreach (var m in own) if (m) m.SetVector(Kit.StateId, new Vector4(1, Flash*.38f, 0, 0)); }
            Move(dt);
        }
        bool lit;
        /// <summary>A hit from the direction it came. Everybody is pushed, what that means is up to the body.</summary>
        public virtual void Hit(Vector3 at, Vector3 way, float power) { Flash = Mathf.Min(1, .35f+power*.5f); knockV += way*power*5*Mathf.Sqrt(B.Height); }
        public virtual void Fall(Vector3 way) { Fallen = 0; }
        public virtual void Rise() { Fallen = 0; Flash = 0; }
        public virtual void Leap() { } public virtual void Land(float speed) { } public virtual void Snap() { }
        public virtual void Read(in Cue c) { }
        /// <summary>World position a socket has right now. Without an own answer it is the share of the height the socket names.</summary>
        public virtual Vector3 Place(string socket) { var s = Nexus.Sockets.Get(B.Plan, socket) ?? Nexus.Sockets.For(B.Plan, SocketFor.Core); var p = s.At(B.Height); return T.TransformPoint(p.X, p.Y, p.Z); }
        public Vector3 Out => Place(B.Caster.From ?? "core");

        // ---- helpers of all figures
        protected Caster Cast => B.Caster; protected bool Casting(string id) => Cast.Now != null && Cast.Now.Id == id;
        /// <summary>0..1 through the preparation, 1..2 through the act, 2..3 through the end, 0 without an ability.</summary>
        protected float Phase => Cast.Now == null ? 0 : (int)Cast.Stage-1+Cast.Done;
        /// <summary>How far a gesture is lifted: rises in the preparation, holds, sinks at the end.</summary>
        protected float Lifted => Cast.Now == null ? 0 : Cast.Stage == CastStage.Ready ? Kit.Ease(Cast.Done) : Cast.Stage == CastStage.Act ? 1 : 1-Kit.Ease(Cast.Done);
        protected float Speed => Kit.Flat(B.V).magnitude; protected float Pace => Speed/Mathf.Max(.1f, B.Plan.Move.Run);
        protected Material Mine(Material m) { var c = new Material(m); own.Add(c); return c; }
        protected Transform Part(Forge f, string name, Transform parent, params Material[] mats) { var t = f.Make(name, parent, mats); f.Clear(); return t; }
        protected static void Collide(Transform t, Vector3 centre, Vector3 size, PilotBody owner)
        {
            t.gameObject.layer = L.World; t.gameObject.AddComponent<LimbOf>().Of = owner; var c = t.gameObject.AddComponent<BoxCollider>(); c.center = centre; c.size = size; var r = t.gameObject.AddComponent<Rigidbody>(); r.isKinematic = true; Physics.IgnoreCollision(owner.C, c);
        }
        /// <summary>Knee or elbow between two ends, bent towards a hint.</summary>
        protected static Vector3 Joint(Vector3 a, ref Vector3 end, float l1, float l2, Vector3 hint)
        {
            Vector3 d = end-a; float m = d.magnitude, most = (l1+l2)*.999f; if (m > most) { d *= most/m; m = most; end = a+d; } if (m < 1e-4f) return a+hint*l1; float x = (m*m+l1*l1-l2*l2)/(2*m), y = Mathf.Sqrt(Mathf.Max(0, l1*l1-x*x)); Vector3 dir = d/m, side = Vector3.ProjectOnPlane(hint, dir).normalized; return a+dir*x+side*y;
        }
        protected static float Smooth(float a, float b, float v) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(a, b, v));
    }

    /// <summary>The human of the pilots: Juno's model with the clips of the game.</summary>
    public sealed class JunoFigure : Figure
    {
        NxModel m; Rig rig; bool cast;
        public override void Build() { m = Kit.Spawn("heroes/juno", T); m.Own(); rig = Rig.On(m); rig.Hang(m); rig.Play("idle", 0); foreach (var c in m.GetComponentsInChildren<Collider>()) c.enabled = false; }
        protected override void Move(float dt)
        {
            m.State(new Vector4(1, Flash*.38f, 0, 0)); if (!B.Alive) { rig.Tick(dt); return; } float s = Speed;
            if (B.Climbing) rig.Play("jump", .2f); else if (!B.Grounded) rig.Play(B.V.y > 1 ? "jump" : "fall", .15f); else if (s < .4f) rig.Play("idle", .2f); else rig.Move(s, Vector3.Dot(B.V, T.forward) < -.3f);
            if (Cast.Now != null && !cast) rig.Do(Cast.Now.Id == "strike" ? "melee_1" : Cast.Now.Aim == Targeting.Around ? "cast_up" : "cast_bolt", 1, true); cast = Cast.Now != null; rig.LocalVelocity = T.InverseTransformDirection(B.V); rig.Tick(dt);
        }
        public override void Hit(Vector3 at, Vector3 way, float power) { base.Hit(at, way, power); if (power > .3f) rig.Do(power > 1.2f ? "knockdown" : "hit", 1.2f, power < 1.2f); }
        public override void Fall(Vector3 way) { base.Fall(way); rig.Cancel(); rig.Do("death", 1.1f, false, .01f); }
        public override void Rise() { base.Rise(); rig.Cancel(); rig.Play("idle", 0); }
        public override void Land(float speed) { if (speed > 5) rig.Do("land", 1.3f); }
        public override Vector3 Place(string socket) => socket == "grip_r" ? rig.HandR.position : socket == "grip_l" ? rig.HandL.position : socket == "head" ? rig.HeadBone.position+Vector3.up*.1f : base.Place(socket);
    }
}
