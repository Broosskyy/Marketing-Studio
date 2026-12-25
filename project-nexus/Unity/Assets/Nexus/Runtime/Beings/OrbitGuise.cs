using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// A small star system as a being: a clear core with a light in it, five worlds, two belts of dust. It has no face. The light inside the core leans to where it looks,
    /// worlds draw close when it guards, stretch out behind it when it is fast, and lose their paths when it is badly hurt.
    /// </summary>
    public sealed partial class OrbitGuise : Guise
    {
        const int N = 5, Lava = 0, Earth = 1, Moon = 2, Ringed = 3, Green = 4; const float High = 1.75f, CoreR = .50f, Disc = 2.75f;
        static readonly float[] Far_ = { .95f, 1.32f, 1.74f, 2.12f, 2.50f }, Size = { .24f, .32f, .44f, .36f, .25f }, Slant = { 6, -7, 4, -5, 9 }, Start_ = { 205, 38, 128, 318, 250 };
        readonly Transform[] world = new Transform[N]; readonly Vector3[] P = new Vector3[N], V = new Vector3[N], G = new Vector3[N]; readonly float[] ang = new float[N], grown = new float[N], own = new float[N]; readonly TrailRenderer[] tails = new TrailRenderer[N];
        Transform core, spark; readonly Transform[] dustOf = new Transform[N]; Transform disc; readonly Transform[] halo = new Transform[N]; Material nightDisc, blaze; readonly Material[] path = new Material[N], rim = new Material[N]; Light lamp; Material glass, fire, moonSkin; readonly List<Renderer> skins = new List<Renderer>(); AudioSource hum;
        Vector3 C, lookAt; float bob, comet, tight, wideK = 1, coreK = 1, gone, dust = 1, glowUp, wobble; Quaternion plane = Quaternion.identity; Vector3 lean; bool fallen, begun;
        static readonly Color Warm = new Color(3.2f, 2.35f, 1.35f), Cold = new Color(1.1f, 1.7f, 2.4f), Sore = new Color(2.6f, .5f, .22f);
        static readonly Color[] Tints = { new Color(2.6f, 1.0f, .3f, .9f), new Color(.5f, .95f, 1.5f, .55f), new Color(1.1f, 1.1f, 1.2f, .5f), new Color(1.5f, 1.15f, .7f, .55f), new Color(.7f, 1.2f, .5f, .5f) };

        protected override void Build()
        {
            Transform Form(Transform t, Mesh m, Material mat, bool shade = true) { t.gameObject.AddComponent<MeshFilter>().sharedMesh = m; var r = t.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = mat; if (!shade) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; skins.Add(r); return t; }
            var ball = Turned.Make("world", Turned.Ball, 40, 26, null, false); var rough = Turned.Make("moon", Turned.Ball, 48, 32, d => Turned.Rough(d, 2.4f)*.05f, false); string[] tex = { "lava", "earth", "moon", "ringed", "moss" };
            for (int i = 0; i < N; i++)
            {
                world[i] = Kit.Child(Space, "world_"+i); var mat = Mine(BeingMats.Of(tex[i], i == Earth ? .62f : .4f, 0, i == Earth ? .5f : 0, i == Lava ? 1.4f : 1.2f)); if (i == Moon) moonSkin = mat; Form(Kit.Child(world[i], "form"), i == Moon || i == Lava ? rough : ball, mat).localRotation = Quaternion.Euler(i*17, 0, i*9);
                tails[i] = Fx.Trail(world[i], .7f, Size[i]*1.9f, Tints[i]*.9f, Tints[i]*.08f); ang[i] = Start_[i]*Mathf.Deg2Rad; grown[i] = 1;
            }
            // The rings lie flat on their own axis: a disc with a hole, both sides, in the pale brown of the picture.
            var ring = Turned.Make("ring", v => { float a = v*Mathf.PI*2; return new Vector2(1.72f+.32f*Mathf.Cos(a), .022f*Mathf.Sin(a)); }, 64, 12, null, false); var band = Turned.Make("ring_in", v => { float a = v*Mathf.PI*2; return new Vector2(1.31f+.055f*Mathf.Cos(a), .016f*Mathf.Sin(a)); }, 64, 8, null, false);
            var hoop = Kit.Child(world[Ringed], "ring"); hoop.localRotation = Quaternion.Euler(24, 0, 10); Form(hoop, ring, Mine(PilotMats.Of("being_ring", "#C9A777", null, 1, 0, .35f, "#F0DDB8", .5f))); Form(Kit.Child(hoop, "in"), band, Mine(PilotMats.Of("being_ring_in", "#8E6C49", null, 1, 0, .35f)));
            // One tree on the green world, much too large for it.
            var trunk = Kit.Child(world[Green], "trunk"); trunk.localPosition = Vector3.up*1.25f; trunk.localScale = new Vector3(.13f, .5f, .13f); Form(trunk, ball, Mine(PilotMats.Of("being_trunk", "#6B4A2E", null, 1, 0, .2f))); foreach (var (o, s) in new[] { (new Vector3(0, 2.15f, 0), .62f), (new Vector3(.38f, 1.85f, .1f), .42f), (new Vector3(-.34f, 1.9f, -.16f), .45f) }) { var k = Kit.Child(world[Green], "crown"); k.localPosition = o; k.localScale = Vector3.one*s; Form(k, rough, Mine(PilotMats.Of("being_crown", "#6E9A3C", null, 1, 0, .2f))); }

            core = Kit.Child(Space, "core"); glass = Mine(BeingMats.Gem("core", new Vector3(.10f, .045f, .03f), new Color(.8f, .9f, 1), .012f, new Vector4(.70f, 1.1f, 1.2f, .10f))); Form(Kit.Child(core, "glass"), ball, glass, false).localScale = Vector3.one*CoreR;
            spark = Kit.Child(core, "spark"); fire = Mine(PilotMats.Of("being_spark", "#FFF0CC", null, 1, 0, .5f, null, 0, 0, "surface", "#FFC777", 6)); Form(spark, ball, fire, false).localScale = Vector3.one*.17f; lamp = Kit.Child(core, "lamp").gameObject.AddComponent<Light>(); lamp.type = LightType.Point; lamp.range = 8; lamp.color = new Color(1, .82f, .58f); lamp.shadows = LightShadows.None; lamp.intensity = 0;
            var grit = Mine(PilotMats.Of("being_grit", "#E8DCC0", null, 1, 0, .3f)); for (int i = 0; i < N; i++) dustOf[i] = Form(Kit.Child(Space, "dust_"+i), Wake(i == Moon ? 95 : 70, Size[i]/Far_[i], 3+i*7), grit, false);
            // What makes it one figure and not some loose balls: it carries its own piece of night, a wheel of dust and stars, with a path of light for every world and an edge of light on each.
            Material Aura(int mode, Color a, Color b, Color dark, float sharp, int cull = 2) { var m = Mine(new Material(Kit.Sh("Aura"))); m.SetFloat("_Mode", mode); m.SetColor("_A", a); m.SetColor("_B", b); m.SetColor("_Dark", dark); m.SetFloat("_Sharp", sharp); m.SetFloat("_Cull", cull); return m; }
            nightDisc = Aura(2, new Color(2.3f, 1.35f, .75f), new Color(.75f, .55f, 2.5f), new Color(.012f, .010f, .05f, .92f), 1, 0); nightDisc.renderQueue = 2985; disc = Form(Kit.Child(Space, "night"), Flat(56), nightDisc, false);
            var band_ = Band(96); for (int i = 0; i < N; i++) { path[i] = Aura(3, Tints[i]*1.45f, Color.Lerp(Tints[i], Color.white, .4f)*.85f, new Color(0, 0, 0, .35f), 3.2f, 0); path[i].renderQueue = 2990; Form(Kit.Child(dustOf[i], "path"), band_, path[i], false); rim[i] = Aura(0, Tints[i]*2.1f, Color.white, new Color(0, 0, 0, .4f), 2.2f); halo[i] = Form(Kit.Child(world[i], "halo"), ball, rim[i], false); halo[i].localScale = Vector3.one*1.07f; }
            blaze = Aura(1, Warm*.75f, new Color(1.25f, .42f, .12f), new Color(0, 0, 0, .2f), 2.4f); Form(Kit.Child(core, "blaze"), ball, blaze, false).localScale = Vector3.one*CoreR*1.75f;
            hum = Loop("orb_hum"); C = Pos+Vector3.up*High; plane = Tilt(0); for (int i = 0; i < N; i++) { P[i] = G[i] = Seat(i, 1); world[i].position = P[i]; tails[i].Clear(); } Visible(!Hidden);
        }
        /// <summary>A round disc of radius one that lies flat.</summary>
        internal static Mesh Flat(int n) { var v = new Vector3[n+1]; var t = new int[n*3]; var no = new Vector3[n+1]; no[n] = Vector3.up; for (int i = 0; i < n; i++) { float a = i*Mathf.PI*2/n; v[i] = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); no[i] = Vector3.up; t[i*3] = n; t[i*3+1] = (i+1)%n; t[i*3+2] = i; } return new Mesh { name = "night", vertices = v, normals = no, uv = new Vector2[n+1], triangles = t }; }
        /// <summary>The path as a narrow band of radius one, uv.x from the world backwards. Two crossed bands, so that it is seen from the side as well.</summary>
        static Mesh Band(int n)
        {
            var v = new Vector3[(n+1)*4]; var no = new Vector3[v.Length]; var uv = new Vector2[v.Length]; var t = new int[n*12]; const float w = .032f;
            for (int i = 0; i <= n; i++) { float u = (float)i/n, a = -u*Mathf.PI*2; Vector3 d = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); for (int k = 0; k < 4; k++) { int x = i*4+k; v[x] = k == 0 ? d*(1-w) : k == 1 ? d*(1+w) : k == 2 ? d+Vector3.down*w*.7f : d+Vector3.up*w*.7f; no[x] = k < 2 ? Vector3.up : d; uv[x] = new Vector2(u, k%2); } }
            for (int i = 0; i < n; i++) for (int k = 0; k < 2; k++) { int x = i*4+k*2, q = i*12+k*6; t[q] = x; t[q+1] = x+1; t[q+2] = x+4; t[q+3] = x+1; t[q+4] = x+5; t[q+5] = x+4; } var m = new Mesh { name = "path", vertices = v, normals = no, uv = uv, triangles = t }; m.RecalculateBounds(); return m;
        }
        /// <summary>The dust a world leaves on its path: dense right behind it, thin after most of a turn. It draws the path, so the figure reads as orbits and not as loose balls. One mesh, one call, no work.</summary>
        static Mesh Wake(int n, float ball, int seed)
        {
            var r = new System.Random(seed); float R(float a, float b) => a+(b-a)*(float)r.NextDouble(); var v = new Vector3[n*6]; var no = new Vector3[n*6]; var c = new Color32[n*6]; var tan = new Vector4[n*6]; var t = new int[n*24]; Vector3[] o = { Vector3.up, Vector3.right, Vector3.forward, Vector3.left, Vector3.back, Vector3.down }; int[] f = { 0, 2, 1, 0, 3, 2, 0, 4, 3, 0, 1, 4, 5, 1, 2, 5, 2, 3, 5, 3, 4, 5, 4, 1 };
            for (int i = 0; i < n; i++)
            {
                float u = Mathf.Pow((i+.5f)/n, 1.35f), a = -(ball*1.1f+u*4.7f), loose = .012f+.05f*u; float q = 1+(R(-1, 1)+R(-1, 1))*.5f*loose, s = R(.006f, .013f)*(1-.45f*u); s *= r.Next(8) == 0 ? 1.8f : 1; Vector3 p = new Vector3(Mathf.Cos(a)*q, (R(-1, 1)+R(-1, 1))*.5f*loose, Mathf.Sin(a)*q); var turn = Quaternion.Euler(R(0, 360), R(0, 360), 0); byte shade = (byte)r.Next(150, 255);
                for (int k = 0; k < 6; k++) { int x = i*6+k; no[x] = turn*o[k]; v[x] = p+no[x]*s*(k%2 == 0 ? 1.2f : .8f); c[x] = new Color32(shade, 0, 128, 0); tan[x] = new Vector4(1, 0, 0, 1); } for (int k = 0; k < 24; k++) t[i*24+k] = i*6+f[k];
            }
            var m = new Mesh { name = "wake", vertices = v, normals = no, uv = new Vector2[v.Length], colors32 = c, tangents = tan, triangles = t }; m.RecalculateBounds(); return m;
        }

        // ---- where everything belongs
        Quaternion Tilt(float t) => Quaternion.Euler(24+Mathf.Sin(t*.37f)*3, Me.eulerAngles.y, 0)*Quaternion.Euler(0, 0, 13+Mathf.Sin(t*.29f+1)*3);
        Vector3 Seat(int i, float wide) { float a = ang[i]; return C+plane*(Quaternion.Euler(Slant[i], 0, Slant[(i+2)%N])*new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)))*Far_[i]*wide; }
        protected override void Move(float dt)
        {
            if (dt <= 0) return; dt = Mathf.Min(dt, .05f); if (fallen) { Fall(dt); return; }
            Vector3 vel = Vel; float sp = vel.magnitude; bool quick = On && Now == null && !Guarding && sp > 7.5f; comet = Kit.Damp(comet, quick ? Mathf.InverseLerp(6, 22, sp) : 0, 4, dt); tight = Kit.Damp(tight, Guarding ? 1 : 0, 13, dt); wobble = Kit.Damp(wobble, Weak, 3, dt); glowUp = Kit.Damp(glowUp, 0, 5, dt);
            bob += dt; float high = High+Mathf.Sin(bob*1.5f)*.045f-(Live && H.Low ? .55f : 0)-.28f*Weak+(Weak > 0 ? Mathf.PerlinNoise(bob*2.4f, 3)*.16f*Weak : 0); Vector3 want = Pos+Vector3.up*(Mathf.Max(high, .5f)+lift); if (begun && (C-want).sqrMagnitude > 9) for (int i = 0; i < N; i++) { P[i] += want-C; tails[i].Clear(); } C = !begun || (C-want).sqrMagnitude > 9 ? want : new Vector3(want.x, Kit.Damp(C.y, want.y, 16, dt), want.z);
            if (!begun) { begun = true; for (int i = 0; i < N; i++) { P[i] = Seat(i, 1); tails[i].Clear(); } }
            lean = Kit.Damp(lean, Vector3.ClampMagnitude(vel, 26), 4, dt); Vector3 axis = Vector3.Cross(Vector3.up, lean); plane = Quaternion.AngleAxis(Mathf.Clamp(axis.magnitude*2.4f, 0, 58)*(1-tight), axis.sqrMagnitude > .01f ? axis.normalized : Vector3.right)*Tilt(bob);
            float hurry = 1+2.2f*tight+(Now != null ? .8f : 0)+.35f*comet; wideK = Kit.Damp(wideK, Mathf.Lerp(1, .78f, comet)*(1+.06f*Mathf.Sin(bob*.9f)), 6, dt); Vector3 behind = sp > 1 ? -vel/sp : Vector3.zero, front = Me.forward;
            for (int i = 0; i < N; i++)
            {
                ang[i] += dt*1.55f/Mathf.Pow(Far_[i], 1.5f)*hurry*(1-.35f*Weak); Vector3 g = Seat(i, wideK); g += behind*comet*(.25f+i*.42f);
                // Badly hurt: every path has a will of its own.
                if (wobble > .01f) g += new Vector3(Mathf.PerlinNoise(bob*1.7f, i*7)-.5f, (Mathf.PerlinNoise(i*5, bob*1.9f)-.62f)*1.3f, Mathf.PerlinNoise(bob*1.6f, i*3+40)-.5f)*wobble*.8f;
                // Guard: a turning wheel of worlds close in front.
                if (tight > .01f) { float a = bob*7+i*Mathf.PI*2/N; Vector3 x = Vector3.Cross(Vector3.up, front); g = Vector3.Lerp(g, C+front*.95f+(x*Mathf.Cos(a)+Vector3.up*Mathf.Sin(a))*(i == Moon ? .2f : .72f), tight); }
                G[i] = g; own[i] = 9;
            }
            if (Now != null) Aimed(dt); if (K < 1) Change(dt);
            Vector3 carry = vel*dt; for (int i = 0; i < N; i++)
            {
                if (off[i].On) { Free(i, dt); continue; }
                float w = own[i]; P[i] += carry*Mathf.Lerp(1, .93f, comet); V[i] = V[i]*Mathf.Exp(-w*1.55f*dt)+(G[i]-P[i])*w*w*dt; V[i] = Vector3.ClampMagnitude(V[i], 70); P[i] += V[i]*dt; float low = Pos.y+Size[i]*grown[i]; if (Firm && P[i].y < low) { P[i].y = low; V[i].y = Mathf.Abs(V[i].y)*.3f; }
            }
            Draw(dt); if (!On) { Drive(hum, 0, 1, dt); return; } Drive(hum, .20f+.14f*Mathf.InverseLerp(3, 30, sp)+.25f*glowUp, .92f+.35f*Mathf.InverseLerp(0, 40, sp)-.12f*Weak+.15f*tight, dt);
        }
        float lift, spun;
        void Draw(float dt)
        {
            for (int i = 0; i < N; i++) { Smooth(i); world[i].position = P[i]; world[i].localScale = Vector3.one*Mathf.Max(.0001f, Size[i]*grown[i]*(i == Moon ? 1+swell*1.9f : 1)); world[i].Rotate(0, (26-i*3)*dt*(1+3*tight), 0); bool draw = !Hidden && grown[i] > .3f; if (tails[i].emitting != draw) { tails[i].emitting = draw; } }
            // The light leans to where it looks: ahead, and to an enemy that is aimed at.
            Vector3 to = Live && (H.Aiming || Now != null) ? Prey != null && Prey.Alive ? Prey.Center-C : Cam.Forward : Me.forward; lookAt = Vector3.Slerp(lookAt.sqrMagnitude < .1f ? to.normalized : lookAt, to.normalized, 1-Mathf.Exp(-9*dt));
            core.position = C; core.localScale = Vector3.one*Mathf.Max(.0001f, coreK*(1+.12f*glowUp+Flash*.1f)); spark.localPosition = lookAt*CoreR*.36f*(1-gone); float beat = Weak > 0 ? .55f+.45f*Mathf.Sin(bob*(6+5*Weak)) : .92f+.08f*Mathf.Sin(bob*1.5f); float ready = Live && H.Ult >= 1 ? .35f+.2f*Mathf.Sin(bob*4) : 0; spark.localScale = Vector3.one*.17f*(1+.6f*glowUp+ready*.5f);
            Color light = Color.Lerp(Warm, Sore, Weak); glass.SetColor("_Inner", light*(.09f+.14f*ready+.55f*glowUp+Flash*.8f)*beat*coreK*(1-gone)); lamp.enabled = !Hidden && coreK > .1f; lamp.intensity = (3.2f+7*glowUp+ready*3)*beat*coreK*(1-gone); lamp.color = Color.Lerp(new Color(1, .82f, .58f), new Color(1, .35f, .2f), Weak);
            float open = Mathf.Lerp(1, .6f, Mathf.Max(tight, comet*.4f))*dust*wideK; spun += dt*(.55f+1.4f*tight+.8f*comet+1.6f*glowUp);
            disc.SetPositionAndRotation(C+Back_(.7f)-plane*Vector3.up*.05f, plane); disc.localScale = Vector3.one*Mathf.Max(.0001f, Disc*open); nightDisc.SetFloat("_Turn", spun); nightDisc.SetFloat("_Power", dust*(1-.35f*comet)*(1-gone)*(Weak > 0 ? .7f+.3f*beat : 1)); blaze.SetFloat("_Power", beat*coreK*(1-gone)*(.75f+.7f*glowUp+ready)); blaze.SetColor("_A", light*.72f);
            for (int i = 0; i < N; i++) { path[i].SetFloat("_Power", dust*(1-gone)*(off[i].On ? .3f : 1)*(1+.8f*glowUp)); rim[i].SetFloat("_Power", 1+1.2f*glowUp); }
            for (int i = 0; i < N; i++) { float r = Mathf.Max(.0001f, Far_[i]*open*(grown[i] > .5f ? 1 : grown[i]*2)); dustOf[i].SetPositionAndRotation(C+Back_(.4f+i*.2f), plane*Quaternion.Euler(Slant[i], 0, Slant[(i+2)%N])*Quaternion.Euler(0, -ang[i]*Mathf.Rad2Deg, 0)); dustOf[i].localScale = Vector3.one*r; }
        }
        /// <summary>A fast world turns many degrees from one picture to the next. The points in between lie on its path, otherwise its tail has corners.</summary>
        void Smooth(int i)
        {
#if !NEXUS_SIM
            Vector3 a = world[i].position-C, b = P[i]-C; float m = (b-a).magnitude; if (!tails[i].emitting || m < .3f || m > 6 || off[i].On) return; int n = Mathf.Min(6, (int)(m/.14f)); for (int k = 1; k < n; k++) tails[i].AddPosition(C+Vector3.Slerp(a, b, (float)k/n));
#endif
        }
        Vector3 Back_(float k) => Vector3.ClampMagnitude(-Vel*.02f*comet, .8f)*k;

        // ---- becoming and leaving
        void Change(float dt)
        {
            float p = K; Vector3 c = Pos;
            if (!Leaving)
            {
                // Five balls lie on the ground. The first one rises and becomes the light, glass closes around it, and one after the other is caught by it.
                const float a0 = .21f, a1 = .49f; coreK = p < a0 ? .0001f : Kit.OutBack(Mathf.InverseLerp(a0+.03f, a1, p)); dust = Kit.Ease(Mathf.InverseLerp(.62f, 1, p)); if (p > a0 && p < a1) glowUp = Mathf.Max(glowUp, Mathf.Sin(Mathf.InverseLerp(a0, a1, p)*Mathf.PI));
                for (int i = 0; i < N; i++)
                {
                    float a = i*Mathf.PI*2/N+bob*.4f, u = Mathf.InverseLerp(a1+i*.085f, a1+i*.085f+.17f, p); Vector3 lie = c+new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a))*1.15f+Vector3.up*(Size[i]+.9f*Mathf.Max(0, 1-p/a0*1.3f)); Vector3 arc = Vector3.Lerp(lie, G[i], Kit.Ease(u))+Vector3.up*Mathf.Sin(u*Mathf.PI)*.35f;
                    G[i] = arc; own[i] = 13; if (p < .05f) { P[i] = arc; V[i] = Vector3.zero; tails[i].Clear(); } grown[i] = Kit.OutBack(Mathf.Clamp01(p*8-i*.12f));
                }
                if (p > .985f) { coreK = dust = 1; for (int i = 0; i < N; i++) grown[i] = 1; }
            }
            else
            {
                float u = Kit.Ease(p*1.15f); coreK = 1-u; dust = 1-Kit.Ease(p*1.6f); for (int i = 0; i < N; i++) { float a = i*Mathf.PI*2/N+bob*.4f; G[i] = Vector3.Lerp(G[i], c+new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a))*(1.2f+.5f*p)+Vector3.up*Size[i], Mathf.Clamp01(p*3)); own[i] = 10; grown[i] = 1-Kit.Ease((p-.5f)*2.2f); }
            }
        }
        int caught;
        public override void Mark(string name)
        {
            switch (name)
            {
                case "scatter": caught = 0; Sfx.Play("orb_land", Mid, .9f, 1.2f, 8); Fx.Ring(Pos, Vector3.up, .4f, 2.6f, .5f, Cold, Fx.White, .1f); break;
                case "kindle": Sfx.Play("orb_kindle", Mid, 1, 1, 10); Fx.Flare(Pos+Vector3.up*High, 3.4f, .5f, Warm, Fx.White); Fx.Shell(Pos+Vector3.up*High, .1f, 3.4f, .4f, Warm*.7f, Fx.White); Fx.Beam(Pos, Pos+Vector3.up*10, .8f, .5f, Warm*.7f, Fx.White); Fx.Shock(Pos, 3.6f, .45f, Warm*.6f); if (Live) Cam.Quake(Mid, .2f, 20); Fx.Light(Pos+Vector3.up*High, new Color(1, .8f, .55f), 5, 9, .5f); break;
                case "catch": Sfx.Play("orb_chime", Mid, .8f, .75f+.13f*caught, 7); if (caught < N) Fx.Flare(P[caught], .9f, .16f, Tints[caught]*1.5f, Fx.White); caught++; break;
                case "done": if (Leaving) { Sfx.Play("orb_chime", Mid, .5f, .6f); break; } Fx.Ring(Pos+Vector3.up*High, Vector3.up, .6f, 5, .6f, Warm, Cold, .08f); Fx.Wave(Pos+Vector3.up*.15f, 6.5f, .7f, Cold*.7f, Warm); Fx.Smoke(Pos, 1, new Color(.7f, .7f, .8f, .4f), 6, 1.3f); if (Live) Cam.Quake(Mid, .25f, 22); glowUp = 1; Sfx.Play("orb_whole", Mid, .9f, 1, 9); break;
                case "release": Sfx.Play("orb_release", Mid, .8f, 1.1f, 8); Fx.Flare(C, 2.2f, .25f, Warm, Fx.White); break;
            }
        }

        // ---- being hit, going down
        public override float Through(in Hit h, bool front) => Guarding ? front ? .3f : .6f : Now == Def.Ultimate ? .4f : 1;
        public override void Struck(in Hit h, float share)
        {
            base.Struck(h, share); float f = (Guarding ? 3 : 6)+share*30; for (int i = 0; i < N; i++) if (!off[i].On) V[i] += (h.Dir+Random.insideUnitSphere*.6f)*f*(.5f+i*.15f); Sfx.Play(Guarding ? "orb_block" : "orb_hit", Mid, .85f, Kit.R(.94f, 1.06f), 6, .06f);
            if (!Guarding && share > .04f) { Fx.Emit(Puff.Chip, h.Point.sqrMagnitude > .1f ? h.Point : C, h.Dir+Vector3.up*.4f, .7f, 7, 5, .05f, .8f, Color.white); Fx.Emit(Puff.Spark, C, h.Dir, .8f, 5, 6, .04f, .3f, Cold); }
        }
        public override void Down()
        {
            base.Down(); fallen = true; for (int i = 0; i < N; i++) { off[i] = default; Vector3 way = Vector3.Cross(plane*Vector3.up, P[i]-C).normalized; V[i] = way*Random.Range(3, 6f)+Vector3.up*Random.Range(1, 3f); tails[i].emitting = false; }
            Sfx.Play("orb_break", Mid, 1, 1, 14); Fx.Shell(C, .2f, 2.4f, .4f, Cold, Fx.White); Fx.Flare(C, 3, .3f, Warm, Fx.White); Fx.Emit(Puff.Chip, C, Vector3.up, 1, 26, 6, .06f, 1.6f, Color.white, .2f); lift = swell = 0; Dim(0);
        }
        void Fall(float dt)
        {
            coreK = Mathf.MoveTowards(coreK, .0001f, dt*7); dust = Mathf.MoveTowards(dust, 0, dt*1.4f); gone = 1; bob += dt; for (int i = 0; i < N; i++) { V[i].y -= 20*dt; P[i] += V[i]*dt; float low = Pos.y+Size[i]; if (P[i].y < low) { P[i].y = low; if (V[i].y < -1.5f) Sfx.Play("orb_stone", P[i], Mathf.Clamp01(-V[i].y*.08f), Kit.R(.8f, 1.2f), 5, .04f); V[i] = new Vector3(V[i].x*.86f, -V[i].y*.42f, V[i].z*.86f); } } Draw(dt); Drive(hum, 0, .5f, dt);
        }
        public override void Moved(string what, float how = 0)
        {
            switch (what)
            {
                case "jump": case "takeoff": Sfx.Play("orb_rise", Mid, .7f, what == "jump" ? 1.1f : .9f, 6); Fx.Ring(Pos, Vector3.up, .3f, 2.4f, .45f, Cold*.8f, Warm*.5f, .07f); for (int i = 0; i < N; i++) V[i] += Vector3.down*(3+i); break;
                case "again": Sfx.Play("orb_rise", Mid, .7f, 1.3f, 6); Fx.Ring(Pos+Vector3.up*.6f, Vector3.up, .3f, 1.9f, .4f, Cold, Warm*.5f, .07f); glowUp = Mathf.Max(glowUp, .5f); break;
                case "dash": Sfx.Play("orb_dash", Mid, .9f, 1, 7); Fx.Flare(C, 1.8f, .16f, Cold, Fx.White); glowUp = Mathf.Max(glowUp, .6f); break;
                case "boost": Sfx.Play("orb_dash", Mid, .9f, .8f, 9); Fx.Shell(C, .4f, 2.2f, .3f, Cold*.7f, Warm*.4f); glowUp = 1; break;
                case "slam": Sfx.Play("orb_sweep", Mid, .8f, .7f, 7); break;
                case "land": for (int i = 0; i < N; i++) V[i] += Vector3.down*Mathf.Min(8, how*.5f)*(1-i*.1f); Sfx.Play("orb_land", Mid, Mathf.Clamp(how*.04f, .25f, .9f), 1, 6); if (how > 8) Fx.Ring(Pos, Vector3.up, .4f, 2.6f, .5f, Cold*.6f, Warm*.4f, .08f); break;
                case "guard": Sfx.Play("orb_sweep", Mid, .5f, 1.4f, 5); break;
            }
        }
        protected override void Lit(Vector4 s) => State(s);
        protected override void Visible(bool on) { foreach (var r in skins) if (r) r.enabled = on; if (lamp) lamp.enabled = on; for (int i = 0; i < N; i++) if (tails[i]) { tails[i].emitting = on; if (!on) tails[i].Clear(); } if (!on) Dim(0); }
        public override void Drop() { Dim(0); if (dark) Object.Destroy(dark.gameObject); if (crown) Object.Destroy(crown.gameObject); base.Drop(); }
    }
}
