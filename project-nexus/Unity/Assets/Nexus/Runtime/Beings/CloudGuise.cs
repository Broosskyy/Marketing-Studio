using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// A friendly piece of weather: a hood of sunlit cloud, a small storm inside it and two warm eyes that look out. It floats, its hands are loose puffs, a tail of vapour runs after it.
    /// Every ball of it hangs on its own spring, so it wobbles, is torn by a hit and gathers again. The mood is in the colour: bright at rest, violet and flashing in a fight, thin and rainy when it is badly hurt.
    /// </summary>
    public sealed partial class CloudGuise : Guise
    {
        const int N = 10, Trunk = 0, Crown = 1, Left = 2, Right = 3, Curl = 4, HandR = 5, HandL = 6, TailA = 7, TailB = 8, TailC = 9; const float High = 1.28f;
        /// <summary>Places and sizes at rest, seen from its middle: right, up, ahead.</summary>
        static readonly Vector4[] Seat = { new Vector4(0, 0, 0, .56f), new Vector4(.06f, .50f, -.06f, .47f), new Vector4(-.50f, -.06f, -.02f, .37f), new Vector4(.50f, -.08f, -.02f, .37f), new Vector4(-.24f, 1.00f, -.04f, .25f), new Vector4(.92f, -.16f, .34f, .215f), new Vector4(-.92f, -.16f, .34f, .215f), new Vector4(0, -.56f, -.20f, .34f), new Vector4(.05f, -.84f, -.42f, .22f), new Vector4(-.02f, -1.04f, -.68f, .13f) };
        static readonly float[] Soft = { 15, 11, 10, 10, 6.5f, 13, 13, 8, 5.5f, 4 };
        readonly Vector3[] P = new Vector3[N], V = new Vector3[N], G = new Vector3[N]; readonly float[] own = new float[N], big = new float[N]; readonly Vector4[] ball = new Vector4[N]; readonly Transform[] cast = new Transform[N];
        Transform hull, eyeR, eyeL; Material vapour, eyes; Light lamp; Vector3 C, look; float bob, came = 1, blink, blinkIn = 2, storm, flash, tight, lift, swell = 1, squash; bool begun, gone; Quaternion turn = Quaternion.identity; MeshRenderer skin; readonly System.Collections.Generic.List<Renderer> bits = new System.Collections.Generic.List<Renderer>(); AudioSource wind;
        static readonly Color Bolt = new Color(1.5f, 1.9f, 4.2f), Sun = new Color(4.2f, 2.7f, 1.0f), Mist = new Color(.92f, .94f, 1, .42f), Rain = new Color(.55f, .75f, 1.5f); static readonly int BallId = Shader.PropertyToID("_Ball");
        public override bool Flies => true;

        protected override void Build()
        {
            var round = Turned.Make("puff", Turned.Ball, 24, 16, null, false); vapour = Mine(new Material(Kit.Sh("Cloud"))); bool deep = Shader.GetGlobalVector("_NxQuality").x > .5f; vapour.SetFloat("_Cull", deep ? 1 : 2); vapour.SetFloat("_Test", deep ? 8 : 4);
            MeshRenderer Form(Transform t, Mesh m, Material mat, UnityEngine.Rendering.ShadowCastingMode how) { t.gameObject.AddComponent<MeshFilter>().sharedMesh = m; var r = t.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = mat; r.shadowCastingMode = how; bits.Add(r); return r; }
            hull = Kit.Child(Space, "hull"); skin = Form(hull, Turned.Make("hull", v => Turned.Ball(v)*1.04f, 24, 16, null, false), vapour, UnityEngine.Rendering.ShadowCastingMode.Off);
            var dark = Mine(PilotMats.Of("cloud_cast", "#FFFFFF", null, 1, 0, .2f)); for (int i = 0; i < N; i++) { cast[i] = Kit.Child(Space, "cast_"+i); Form(cast[i], round, dark, UnityEngine.Rendering.ShadowCastingMode.ShadowsOnly); big[i] = 1; }
            eyes = Mine(PilotMats.Of("cloud_eye", "#FFF0C8", null, 1, 0, .4f, null, 0, 0, "surface", "#FFC860", 4)); eyeR = Kit.Child(Space, "eye_r"); eyeL = Kit.Child(Space, "eye_l"); foreach (var e in new[] { eyeR, eyeL }) Form(e, round, eyes, UnityEngine.Rendering.ShadowCastingMode.Off);
            lamp = Kit.Child(Space, "lamp").gameObject.AddComponent<Light>(); lamp.type = LightType.Point; lamp.range = 7; lamp.shadows = LightShadows.None; lamp.color = new Color(.62f, .72f, 1); lamp.intensity = 0; wind = Loop("cloud_wind"); if (!Stage) came = 0; Visible(!Hidden);
        }

        // ---- where everything belongs
        protected override void Move(float dt)
        {
            if (dt <= 0) return; dt = Mathf.Min(dt, .05f); Vector3 vel = Vel; float sp = vel.magnitude; bob += dt; tight = Kit.Damp(tight, Guarding ? 1 : 0, 12, dt); flash = Mathf.MoveTowards(flash, 0, dt*4.5f); lift = Kit.Damp(lift, 0, 3, dt); squash = Kit.Damp(squash, 0, 7, dt); bool angry = Now != null || Live && H.Aiming || Prey != null && Prey.Alive && (Prey.Center-C).sqrMagnitude < 200; storm = Kit.Damp(storm, now_ > 0 ? 1 : angry ? .55f : Weak*.6f, 3, dt);
            float high = High+Mathf.Sin(bob*1.7f)*.07f+lift-.25f*Weak-(Live && H.Low ? .4f : 0); Vector3 want = Pos+Vector3.up*high; if (!begun || (C-want).sqrMagnitude > 9) { Vector3 d = want-C; C = want; turn = Me.rotation; for (int i = 0; i < N; i++) { P[i] = begun ? P[i]+d : C+turn*(Vector3)Seat[i]; V[i] = Vector3.zero; } begun = true; } C = new Vector3(want.x, Kit.Damp(C.y, want.y, 13, dt), want.z);
            // It leans into the way like a kite, and the face follows the view.
            Vector3 to = Live && (H.Aiming || Now != null) ? Prey != null && Prey.Alive ? Prey.Center-C : Cam.Forward : Me.forward; look = Vector3.Slerp(look.sqrMagnitude < .1f ? to.normalized : look, to.normalized, 1-Mathf.Exp(-10*dt)); Vector3 flat = Kit.Flat(vel); Vector3 axis = Vector3.Cross(Vector3.up, flat); turn = Quaternion.Slerp(turn, Quaternion.AngleAxis(Mathf.Clamp(flat.magnitude*1.7f, 0, 48), axis.sqrMagnitude > .01f ? axis.normalized : Vector3.right)*Me.rotation, 1-Mathf.Exp(-9*dt));
            float quick = Mathf.InverseLerp(5, 24, sp); Vector3 behind = sp > 1 ? -vel/sp : Vector3.zero; float beat = Mathf.Sin(bob*1.7f);
            for (int i = 0; i < N; i++)
            {
                Vector3 s = Seat[i]; s *= swell; if (i is HandR or HandL) { float k = i == HandR ? 1 : -1; s += new Vector3(k*.04f*beat, .10f*Mathf.Sin(bob*1.7f+k), .06f*Mathf.Cos(bob*1.3f+k*2)); if (quick > .3f) s = Vector3.Lerp(s, new Vector3(k*.72f, -.12f, -.45f), quick); if (tight > .01f) s = Vector3.Lerp(s, new Vector3(k*.34f, .02f, .62f), tight); }
                else if (tight > .01f) s = Vector3.Lerp(s, s*.72f, tight); s.y *= 1-.35f*squash; s.x *= 1+.25f*squash; G[i] = C+turn*s; if (i >= TailA) G[i] += behind*quick*(.25f+.38f*(i-TailA))+Vector3.up*(i-TailA)*.22f*quick; else if (i == Curl) G[i] += behind*quick*.35f+turn*new Vector3(.07f*Mathf.Sin(bob*2.3f), 0, 0); own[i] = Soft[i]*(1+tight);
            }
            if (Now != null) Aimed(dt); if (now_ <= 0) Farther = K < 1 ? -1.3f*(1-K) : 0; if (K < 1) Change(dt); else came = Mathf.MoveTowards(came, 1, dt*4); if (gone) { came = Mathf.MoveTowards(came, 0, dt*.7f); for (int i = 0; i < N; i++) G[i] += Vector3.down*.7f+(P[i]-C)*.6f; }
            Vector3 carry = vel*dt; for (int i = 0; i < N; i++) { float w = own[i]; P[i] += carry*(i >= TailA ? .90f-.05f*(i-TailA) : .97f); V[i] = Vector3.ClampMagnitude(V[i]*Mathf.Exp(-w*1.15f*dt)+(G[i]-P[i])*w*w*dt, 60); P[i] += V[i]*dt; }
            Draw(dt); Weather(dt); Drive(wind, On && !gone ? .10f+.30f*Mathf.InverseLerp(4, 30, sp) : 0, .85f+.4f*Mathf.InverseLerp(0, 40, sp), dt);
        }
        void Draw(float dt)
        {
            float thin = 1-.22f*Weak; Vector3 lo = P[0], hi = P[0]; for (int i = 0; i < N; i++) { float r = Seat[i].w*big[i]*thin*swell*Mathf.Lerp(.35f, 1, came)*(1+.05f*Mathf.Sin(bob*2+i*1.7f)); ball[i] = new Vector4(P[i].x, P[i].y, P[i].z, r); lo = Vector3.Min(lo, P[i]-Vector3.one*r); hi = Vector3.Max(hi, P[i]+Vector3.one*r); cast[i].position = P[i]; cast[i].localScale = Vector3.one*Mathf.Max(.001f, r*.92f*came); }
            hull.position = (lo+hi)*.5f; hull.localScale = Vector3.one*((hi-lo).magnitude*.5f+.16f); vapour.SetVectorArray(BallId, ball);
            Vector3 mid = (P[Trunk]*.55f+P[Crown]*.45f), side = Vector3.Cross(Vector3.up, look).normalized, up = Vector3.Cross(look, side); float s = swell; Vector3 face = mid+look*.40f*s; vapour.SetVector("_Face", new Vector4(face.x, face.y, face.z, .40f*s*Mathf.Clamp01(came*2-1))); vapour.SetVector("_Heart", new Vector4(C.x, C.y+.1f, C.z, .8f*s));
            // Eyes: wide open at rest, half closed and slanted when it is angry, and they blink.
            blinkIn -= dt; if (blinkIn < 0) { blinkIn = Kit.R(1.6f, 5); blink = 1; } blink = Mathf.MoveTowards(blink, 0, dt*7); float open = (1-.92f*Mathf.Sin(Mathf.Clamp01(blink)*Mathf.PI))*(1-.42f*storm)*(gone ? 0 : 1); Quaternion q = Quaternion.LookRotation(look, up); for (int k = -1; k <= 1; k += 2) { var e = k > 0 ? eyeR : eyeL; e.SetPositionAndRotation(mid+(look*.470f+side*k*.122f+up*.045f)*s, q*Quaternion.Euler(0, k*10, k*(-14*storm-6*Weak*(1-storm)))); e.localScale = new Vector3(.054f, .104f*Mathf.Max(.08f, open), .045f)*s*Mathf.Clamp01(came*3-2); }
            float ready = Live && H.Ult >= 1 ? .35f+.3f*Mathf.Sin(Clock*5) : 0; Color light = Bolt*(flash*1.4f+storm*.10f+ready*.35f)+Sun*((.16f+.07f*Mathf.Sin(Clock*1.4f))*(1-storm)); vapour.SetColor("_Bolt", light); vapour.SetColor("_Lit", Color.Lerp(new Color(1.06f, 1.0f, .94f), new Color(.60f, .58f, .82f), storm*.75f+Weak*.2f)); vapour.SetColor("_Shade", Color.Lerp(new Color(.26f, .33f, .78f), new Color(.17f, .14f, .36f), storm)); vapour.SetColor("_Rim", Color.Lerp(new Color(.55f, .48f, .42f), Bolt*.32f, storm)); vapour.SetVector("_Puff", new Vector4(14*thin, .085f+.05f*storm+.10f*Weak, 3.3f/Mathf.Sqrt(swell), 0)); vapour.SetVector(Kit.StateId, new Vector4(came, Mathf.Min(1, Flash)*.5f, 0, 0));
            eyes.SetColor(Kit.EmissionId, Color.Lerp(Sun, new Color(2.4f, 3.2f, 5.5f), storm*.8f)*(1-.4f*Weak)*(1+flash)); lamp.transform.position = C; lamp.intensity = Hidden ? 0 : (flash*7+storm*.6f+ready)*came; lamp.enabled = lamp.intensity > .02f;
        }
        void Weather(float dt)
        {
            if (Hidden || !Live || K < 1) return; if (Weak > 0 && Random.value < dt*26*Weak) Fx.Emit(Puff.Spark, C+new Vector3(Kit.R(-.4f, .4f), -.4f, Kit.R(-.3f, .3f)), Vector3.down, .05f, 1, 5, .025f, .35f, Rain); if (storm > .5f && Random.value < dt*3.2f) { int a = Random.Range(0, 4), b = Random.Range(0, N); if (a != b) { Fx.Lightning(P[a], P[b], .035f, Fx.White, Bolt, .12f, 1); flash = Mathf.Max(flash, .45f); } } if (Fast > 9 && Random.value < dt*16) Fx.Smoke(P[TailC], .20f, Mist, 1, .8f);
        }

        // ---- becoming and leaving
        const float In0 = .40f/1.55f;
        void Change(float dt)
        {
            float p = K; if (Leaving) { came = 1-Kit.Ease(p*1.25f); for (int i = 0; i < N; i++) { G[i] += (P[i]-C).normalized*p*1.4f+Vector3.up*p*.5f; own[i] = 6; } return; }
            float u = Mathf.InverseLerp(In0, .86f, p); came = p < In0 ? .30f*Mathf.InverseLerp(.06f, In0, p) : Mathf.Lerp(.30f, 1, Kit.Ease(u)); if (p > .97f) came = 1;
            for (int i = 0; i < N; i++)
            {
                // From all sides along the ground, around her and up.
                float a = i*.628f+bob*3.2f, r = Mathf.Lerp(2.6f, .5f, Kit.Ease(p/In0)); Vector3 low = Pos+new Vector3(Mathf.Cos(a)*r, .25f+.16f*i*Mathf.Clamp01(p/In0), Mathf.Sin(a)*r); float k = Kit.OutBack(Mathf.InverseLerp(In0+i*.03f, In0+.36f+i*.03f, p)); G[i] = Vector3.LerpUnclamped(low, G[i], k); own[i] = 14; big[i] = Mathf.Lerp(1.25f, 1, k);
            }
            if (p < In0 && dt > 0) for (int i = 0; i < 2; i++) { float a = Random.value*6.283f; Vector3 q = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); Fx.Smoke(Pos+q*Kit.R(1.4f, 2.6f)+Vector3.up*.2f, .45f, Mist, 1, .5f); }
        }
        public override void Mark(string name)
        {
            Vector3 c = Pos+Vector3.up*High;
            switch (name)
            {
                case "gather": Sfx.Play("cloud_gather", Mid, 1, 1, 12); break;
                case "burst": Sfx.Play("cloud_burst", Mid, 1, 1, 18); flash = 2.4f; Fx.Shell(c, .3f, 3.8f, .4f, Bolt*.7f, Fx.White); Fx.Flare(c, 4.5f, .25f, Bolt, Fx.White); Fx.Light(c, new Color(.7f, .8f, 1), 8, 13, .4f); Fx.Lightning(c+Vector3.up*9, c, .22f, Fx.White, Bolt, .28f, 4); Fx.Shock(Pos, 3.6f, .45f, Bolt*.6f); if (Live) { Cam.Quake(Mid, .22f, 20); Cam.Punch(1); } break;
                case "eyes": Sfx.Play("cloud_rise", Mid, .9f, 1, 10); blink = 1; break;
                case "done": if (Leaving) { Sfx.Play("cloud_puff", Mid, .6f, .8f); break; } Sfx.Play("cloud_puff", Mid, 1, .7f, 12); Fx.Wave(Pos+Vector3.up*.15f, 6.5f, .7f, Mist, Fx.White); Fx.Shock(Pos, 6, .6f, Bolt*.5f); for (int i = 0; i < 12; i++) { float a = i*.5236f; Fx.Smoke(Pos+new Vector3(Mathf.Cos(a), .12f, Mathf.Sin(a))*1.5f, .8f, Mist, 1, 1.1f); } if (Live) Cam.Quake(Mid, .2f, 18); squash = 1; for (int i = 0; i < N; i++) { big[i] = 1; V[i] += (P[i]-C)*7; } break;
                case "open": Sfx.Play("cloud_open", Mid, .9f, 1, 10); flash = 1; Fx.Smoke(c, 1.3f, Mist, 8, 1); break;
            }
        }

        // ---- being hit, going down
        public override float Through(in Hit h, bool front) => (now_ > 0 ? .4f : Guarding ? .35f : 1)*(shelter > 0 ? .5f : 1);
        public override void Struck(in Hit h, float share)
        {
            base.Struck(h, share); float f = (Guarding ? 4 : 9)+share*40; for (int i = 0; i < N; i++) V[i] += (h.Dir+Random.insideUnitSphere*.8f)*f*(.4f+.07f*i); squash = Mathf.Min(1, squash+.4f); Sfx.Play(Guarding ? "cloud_block" : "cloud_hit", Mid, .9f, Kit.R(.92f, 1.08f), 7, .06f); Vector3 p = h.Point.sqrMagnitude > .1f ? h.Point : C; Fx.Smoke(p, .4f, Mist, 3, .7f); blink = 1; if (share > .04f) Fx.Emit(Puff.Spark, p, h.Dir+Vector3.up*.3f, .8f, 8, 5, .035f, .5f, Rain);
        }
        public override void Down() { base.Down(); gone = true; now_ = 0; Quiet(); Sfx.Play("cloud_fall", Mid, 1, 1, 14); Fx.Smoke(C, 1.6f, Mist, 10, 1.8f); Fx.Emit(Puff.Spark, C, Vector3.down, .4f, 40, 5, .035f, .8f, Rain, .5f); }
        public override void Moved(string what, float how = 0)
        {
            switch (what)
            {
                case "jump": case "takeoff": case "again": Sfx.Play("cloud_puff", Mid, .7f, what == "again" ? 1.3f : 1.1f, 6); Fx.Smoke(Pos+Vector3.up*(what == "again" ? .5f : .1f), .8f, Mist, 5, .9f); squash = .8f; for (int i = TailA; i < N; i++) V[i] += Vector3.down*7; break;
                case "dash": Sfx.Play("cloud_dash", Mid, .9f, 1, 7); Fx.Smoke(C, .9f, Mist, 5, .8f); flash = Mathf.Max(flash, .5f); break; case "boost": Sfx.Play("cloud_dash", Mid, 1, .8f, 9); Fx.Ring(C, Vel.normalized, .4f, 2.6f, .35f, Mist, Fx.White, .12f); break;
                case "land": squash = Mathf.Clamp01(how*.1f); Sfx.Play("cloud_puff", Mid, Mathf.Clamp(how*.05f, .15f, .8f), .9f, 6); if (how > 6) Fx.Smoke(Pos, .9f, Mist, 6, 1); break; case "guard": Sfx.Play("cloud_block", Mid, .5f, 1.2f, 5); break;
            }
        }
        protected override void Lit(Vector4 s) { } protected override void Visible(bool on) { foreach (var r in bits) if (r) r.enabled = on; if (lamp) lamp.enabled = false; if (!on) Quiet(); }
        public override void Drop() { Quiet(); base.Drop(); }
    }
}
