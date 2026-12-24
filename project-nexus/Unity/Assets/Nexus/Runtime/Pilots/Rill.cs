using UnityEngine;
using UnityEngine.Rendering;

namespace Nexus
{
    /// <summary>
    /// Rill, water that has kept a lantern. Twelve drops that melt into each other are the whole body, drawn as one surface by the shader Blob. It flows instead of walking,
    /// lies flat under a gate, throws rings where it is hit, and what it has taken in floats inside it: the light of the lantern is its heart.
    /// </summary>
    public sealed class RillFigure : Figure
    {
        const int N = 12; static readonly int Blobs = Shader.PropertyToID("_Blobs"), Rings = Shader.PropertyToID("_Rings"), Melt = Shader.PropertyToID("_Melt"), Glow = Shader.PropertyToID("_Glow"), Low = Shader.PropertyToID("_Low"), High = Shader.PropertyToID("_High");
        readonly Vector3[] p = new Vector3[N], v = new Vector3[N]; readonly float[] r = new float[N]; readonly Vector4[] data = new Vector4[N], rings = new Vector4[3]; readonly Transform[] shade = new Transform[N]; int ring; Material m; Transform box, lantern; readonly Transform[] coins = new Transform[3]; float K, flow, wave, spill; Light glow; Vector3 swimV;
        public override float Grip => 3.2f; public override float Turn => 700;

        public override void Build()
        {
            K = B.Height/1.7f; box = Kit.Child(Space, "body"); box.gameObject.AddComponent<MeshFilter>().sharedMesh = Cube(); var mr = box.gameObject.AddComponent<MeshRenderer>(); m = Mine(new Material(Kit.Sh("Blob"))); mr.sharedMaterial = m; mr.shadowCastingMode = ShadowCastingMode.Off; mr.receiveShadows = false;
            // The surface is only calculated in the picture. Round stand-ins throw its shadow.
            for (int i = 0; i < N; i++) { shade[i] = Kit.Child(Space, "shade"); shade[i].gameObject.AddComponent<MeshFilter>().sharedMesh = Fx.Sphere; var s = shade[i].gameObject.AddComponent<MeshRenderer>(); s.sharedMaterial = PilotMats.Dark; s.shadowCastingMode = ShadowCastingMode.ShadowsOnly; }
            var f = new Forge(); lantern = Kit.Child(Space, "lantern"); LanternMesh(f, lantern, .95f); glow = Kit.Child(lantern, "light").gameObject.AddComponent<Light>(); glow.type = LightType.Point; glow.color = Kit.Hex("#FFE3BC"); glow.range = 2.4f*K; glow.intensity = .7f; glow.shadows = LightShadows.None;
            for (int i = 0; i < 3; i++) { f.Turn(b => new Vector2(b < .5f ? .034f*Mathf.Min(1, b*4) : .034f*Mathf.Min(1, (1-b)*4), b < .5f ? -.005f : .005f), 18, 8); coins[i] = Part(f, "coin", Space, PilotMats.Brass); }
            Snap();
        }
        /// <summary>The same little lantern hangs on Sedge's branch: brass cap, four bars, a warm core, a foot.</summary>
        public static void LanternMesh(Forge f, Transform t, float s)
        {
            Transform Make(string n, params Material[] mats) { var x = f.Make(n, t, mats); f.Clear(); return x; }
            f.At(Vector3.zero, default, s).Solid(Forge.Column(6, .062f, .058f, -.075f, -.055f), .005f); f.Solid(Forge.Column(6, .070f, .022f, .058f, .098f), .005f); f.Turn(b => new Vector2(.016f+.004f*Mathf.Cos(b*6.283f), .112f+.004f*Mathf.Sin(b*6.283f)), 14, 6); for (int i = 0; i < 6; i++) { float a = i*Mathf.PI/3; f.At(new Vector3(Mathf.Cos(a)*.054f, 0, Mathf.Sin(a)*.054f)*s, default, s).Solid(Forge.Column(4, .006f, .006f, -.058f, .062f), .001f); }
            f.Slot = 1; f.At(Vector3.zero, default, s).Turn(b => new Vector2(.036f*Mathf.Sin(Mathf.PI*Mathf.Pow(b, .8f)), -.045f+.095f*b), 14, 10); Make("lantern_body", PilotMats.Brass, PilotMats.Ember);
        }
        static Mesh cube_; static Mesh Cube() { if (cube_) return cube_; var f = new Forge(); f.Solid(Forge.Block(Vector3.one*.5f), 0); return cube_ = f.Build("unit"); }
        public override void Snap() { for (int i = 0; i < N; i++) { Rest(i, out p[i], out r[i]); v[i] = Vector3.zero; } lantern.position = T.position+Vector3.up*.9f*K; for (int i = 0; i < 3; i++) coins[i].position = T.position+Vector3.up*.5f*K; }

        /// <summary>Foot, body, crest and two arms, in the order from below to above.</summary>
        void Rest(int i, out Vector3 at, out float radius)
        {
            float t = Time_, breathe = Mathf.Sin(t*1.6f), s = Mathf.Clamp01(flow), low = B.Low ? 1 : 0, up = Lifted; Vector3 o; radius = .2f;
            switch (i)
            {
                case 0: o = new Vector3(0, .10f, 0); radius = .25f+.02f*breathe; break;
                case 1: o = new Vector3(.18f, .05f, .14f); radius = .17f; break;
                case 2: o = new Vector3(-.19f, .05f, .10f); radius = .16f; break;
                case 3: o = new Vector3(.02f, .05f, -.24f); radius = .18f; break;
                case 4: o = new Vector3(0, .42f, .0f); radius = .22f; break;
                case 5: o = new Vector3(0, .74f, .02f); radius = .245f-.01f*breathe; break;
                case 6: o = new Vector3(0, 1.04f, .03f); radius = .235f+.012f*breathe; break;
                case 7: o = new Vector3(.02f*breathe, 1.30f, .06f); radius = .15f; break;
                case 8: o = new Vector3(.02f*Mathf.Sin(t*1.1f), 1.49f, -.04f); radius = .085f; break;
                case 9: o = new Vector3(.34f, .82f+.03f*Mathf.Sin(t*1.3f), .12f); radius = .105f; break;
                case 10: o = new Vector3(-.34f, .84f+.03f*Mathf.Sin(t*1.5f+1), .12f); radius = .105f; break;
                default: o = new Vector3(.42f, .60f, .22f); radius = .07f; break;
            }
            // Flowing: the body leans into a wave, the foot runs ahead below, the crest follows later.
            if (s > 0) { float h = o.y; o.z += (h-.35f)*.62f*s+(h < .2f ? .10f*s : 0); o.y *= 1-.26f*s; if (i == 3) o.z -= .30f*s; o.y += .05f*s*Mathf.Sin(t*11-o.z*5); if (i >= 9) { o.x *= 1-.35f*s; o.z -= .28f*s; } }
            if (up > 0 && i >= 9) { o = Vector3.Lerp(o, new Vector3(o.x*.72f, 1.18f, .46f), up); } if (up > 0 && i >= 5 && i < 9) o.z -= .08f*up;
            // Wave of its own ability: everything goes forward and down into one breaker.
            if (wave > 0) { float w = i/(N-1f); o = Vector3.Lerp(o, new Vector3((w-.5f)*1.9f, .28f+.22f*Mathf.Sin(w*Mathf.PI), .25f*Mathf.Sin(w*Mathf.PI)), wave); radius = Mathf.Lerp(radius, .27f, wave); }
            if (low > 0) { o = new Vector3(o.x*2.1f, .10f+.02f*Mathf.Sin(t*6+i), o.z*2.4f+(i-6)*.05f); radius = Mathf.Min(radius, .15f); }
            if (spill > 0) { float a = i*2.4f; o = Vector3.Lerp(o, new Vector3(Mathf.Cos(a)*(.18f+.07f*i), .015f, Mathf.Sin(a)*(.18f+.07f*i)), spill); radius = Mathf.Lerp(radius, .11f, spill); }
            at = T.TransformPoint(o*K); radius *= K;
        }
        protected override void Move(float dt)
        {
            dt = Mathf.Min(dt, .05f); flow = Kit.Damp(flow, B.Alive ? Pace : 0, 6, dt); wave = Kit.Damp(wave, Casting("undertow") && Cast.Stage != CastStage.After ? 1 : 0, 9, dt); spill = Mathf.MoveTowards(spill, B.Alive ? 0 : 1, dt*1.6f); var ground = B.Field.Ground; Vector3 min = Vector3.one*9e9f, max = -min;
            for (int i = 0; i < N; i++)
            {
                Rest(i, out var want, out float rad); r[i] = Kit.Damp(r[i], rad, 8, dt); float stiff = i < 4 ? 130 : 90-i*3, damp = i < 4 ? 14 : 9.5f; v[i] += ((want-p[i])*stiff-(v[i]-B.V)*damp)*dt; p[i] += v[i]*dt; float g = ground.Height(p[i]); if (p[i].y < g+r[i]*.35f) p[i].y = g+r[i]*.35f;
                data[i] = new Vector4(p[i].x, p[i].y, p[i].z, r[i]); min = Vector3.Min(min, p[i]-Vector3.one*r[i]*1.35f); max = Vector3.Max(max, p[i]+Vector3.one*r[i]*1.35f); shade[i].position = p[i]; shade[i].localScale = Vector3.one*r[i]*1.9f;
            }
            for (int i = 0; i < 3; i++) rings[i].w = Mathf.Max(0, rings[i].w-dt*.8f); min -= Vector3.one*.05f*K; max += Vector3.one*.05f*K; box.position = (min+max)*.5f; box.localScale = max-min;
            m.SetVectorArray(Blobs, data); m.SetVectorArray(Rings, rings); m.SetFloat(Melt, .17f*K); m.SetVector(Low, min); m.SetVector(High, max); m.SetVector(Glow, new Vector4(lantern.position.x, lantern.position.y, lantern.position.z, .55f+.75f*Lifted+Flash*.4f)); glow.intensity = 1.2f+2.2f*Lifted;
            // What floats inside lags behind and bobs.
            Vector3 heart = Vector3.Lerp(p[5], p[6], .55f); if (!B.Alive) heart = p[0]+Vector3.up*.02f; Vector3 h = lantern.position; Kit.Spring(ref h, ref swimV, heart, 1.7f, .35f, dt); Vector3 off = Vector3.ClampMagnitude(h-heart, .09f*K); lantern.position = heart+off; lantern.localScale = Vector3.one*K; lantern.rotation = Kit.Damp(lantern.rotation, Quaternion.Euler(off.z*260/K+6*Mathf.Sin(Time_), B.Yaw+Time_*14, -off.x*260/K+(B.Alive ? 7 : 80)), 5, dt);
            for (int i = 0; i < 3; i++) { float a = Time_*(.35f+.1f*i)+i*2.1f; Vector3 c = p[4]+new Vector3(Mathf.Cos(a)*.10f, .05f+.12f*Mathf.Sin(a*1.3f+i), Mathf.Sin(a)*.10f)*K; coins[i].position = Kit.Damp(coins[i].position, c, 7, dt); coins[i].rotation = Quaternion.Euler(a*50, a*90, 40*i); coins[i].localScale = Vector3.one*K; }
            if (B.Alive && B.Grounded && Pace > .7f && Kit.Chance(dt*14)) Fx.Emit(Puff.Glow, T.position+Vector3.up*.06f-T.forward*.3f*K, Vector3.up-T.forward*.4f, .5f, 1, 1.1f*K, .05f*K, .5f, new Color(.55f, .75f, .74f, .5f), .2f*K);
        }
        public override void Hit(Vector3 at, Vector3 way, float power)
        {
            base.Hit(at, way, power); Flash = Mathf.Min(Flash, .3f); rings[ring] = new Vector4(at.x, at.y, at.z, 1); ring = (ring+1)%3; for (int i = 0; i < N; i++) { float k = 1-(p[i]-at).magnitude/(.8f*K); if (k > 0) v[i] += way*k*5.5f*power*K; }
            Fx.Emit(Puff.Glow, at, -way+Vector3.up*.6f, .6f, 5+(int)(8*power), 3.2f, .06f*K, .55f, new Color(.5f, .72f, .72f, .6f), .08f);
        }
        public override void Land(float speed) { for (int i = 4; i < N; i++) v[i] += Vector3.down*speed*.35f; for (int i = 1; i < 4; i++) v[i] += (p[i]-p[0]).normalized*speed*.3f; }
        public override void Leap() { for (int i = 0; i < 4; i++) v[i] += Vector3.down*3; }
        public override Vector3 Place(string s) => s == "crest" ? p[8] : s == "arm_r" ? p[9] : s == "arm_l" ? p[10] : p[6];
    }
}
