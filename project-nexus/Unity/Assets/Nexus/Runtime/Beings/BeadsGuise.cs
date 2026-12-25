using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// String of Beads: thirteen beads of different matter on a red cord. The body has no pose, only a line: every frame each bead gets a place on a curve (raised neck and
    /// a trail that follows the way it really went, a wheel, a helix around a post, a shield, a whip), springs pull it there, the cord keeps the distances and the ground
    /// holds it up. So it can go from any of these into any other. The bead in front decides the element of everything it does.
    /// </summary>
    public sealed partial class BeadsGuise : Guise
    {
        const int N = 13; const float Gap = .02f;
        // From the head to the tail: gold wire, bone, painted wood, iron, amber, rope, marble, moss, felt, celadon, glass, bronze, wood.
        static readonly float[] Size = { .092f, .115f, .135f, .160f, .185f, .205f, .225f, .235f, .215f, .185f, .165f, .120f, .092f };
        public const int Iron = 3, Amber = 4, Moss = 7, Glass = 10; static readonly int[] leads = { Amber, Glass, Iron, Moss }; static readonly string[] names = { "Amber", "Glass", "Iron", "Moss" };
        int lead; public int Lead => leads[lead]; Element Kind => Lead == Amber ? Element.Shock : Lead == Glass ? Element.Frost : Element.Impact;
        Color Light => Lead == Amber ? Fx.Amber : Lead == Glass ? Fx.Cyan : Lead == Moss ? Fx.Lime : Fx.Coral;

        // Places are counted from the head. at[place] is the bead that sits there.
        readonly int[] at = new int[N]; readonly Transform[] bead = new Transform[N]; readonly Vector3[] P = new Vector3[N], V = new Vector3[N], G = new Vector3[N], cord = new Vector3[N+2], swap = new Vector3[N]; readonly Quaternion[] R = new Quaternion[N]; readonly float[] dist = new float[N], arc = new float[N], floor = new float[N], grown = new float[N], room = new float[N];
        float all; Cord line; Tassel tassel; Transform knot; AudioSource roll; TrailRenderer trail; Transform tip;

        // ---- the beads
        protected override void Build()
        {
            for (int i = 0; i < N; i++) { bead[i] = Kit.Child(Space, "bead_"+i); at[i] = i; R[i] = Quaternion.identity; grown[i] = room[i] = 1; }
            void Add(int i, Mesh m, Material mat) { var t = Kit.Child(bead[i], "form"); t.gameObject.AddComponent<MeshFilter>().sharedMesh = m; t.gameObject.AddComponent<MeshRenderer>().sharedMaterial = Mine(mat); skins.Add(t.GetComponent<Renderer>()); }
            var ball = Turned.Make("bead", Turned.Ball); V2 p(float x, float y) => new V2(x, y);
            Add(0, Wire(), BeingMats.Gold); Add(1, ball, BeingMats.Of("bone", .5f));
            Add(2, Turned.Make("barrel", Turned.Line(p(0, -.94f), p(.55f, -.92f), p(.80f, -.62f), p(.96f, -.2f), p(.96f, .2f), p(.80f, .62f), p(.55f, .92f), p(0, .94f))), BeingMats.Of("painted", .55f, 0, .6f));
            Add(3, Turned.Make("ribbed", Turned.Line(p(0, -.95f), p(.4f, -.93f), p(.72f, -.6f), p(1, -.25f), p(1, .25f), p(.72f, .6f), p(.4f, .93f), p(0, .95f)), 72, 26, d => .06f*Mathf.Sin(9*Mathf.Atan2(d.z, d.x))), BeingMats.Of("iron", .62f, 1));
            Add(4, ball, BeingMats.Amber); Add(5, Turned.Make("rope", Turned.Ball, 40, 26, d => .02f*Mathf.Sin(d.y*26)), BeingMats.Of("rope", .25f, 0, 0, 1.4f)); Add(6, ball, BeingMats.Of("marble", .86f, 0, .7f));
            Add(7, Turned.Make("rock", Turned.Ball, 48, 32, d => Turned.Rough(d, 1.6f)*.34f+Turned.Rough(d, 4.5f, 40)*.12f), BeingMats.Of("moss", .3f, 0, 0, 1.5f)); Add(8, ball, BeingMats.Of("felt", .12f, 0, 0, 1.2f));
            Add(9, Turned.Make("celadon", Turned.Line(p(0, -.98f), p(.52f, -.96f), p(.76f, -.8f), p(.92f, -.45f), p(.98f, 0), p(.92f, .45f), p(.76f, .8f), p(.52f, .96f), p(0, .98f))), BeingMats.Of("celadon", .82f, 0, .8f, .6f));
            Add(10, ball, BeingMats.Clear); Add(11, Turned.Make("disc", Turned.Line(p(0, -.85f), p(.32f, -.82f), p(.52f, -.46f), p(1.02f, -.17f), p(1.10f, 0), p(1.02f, .17f), p(.52f, .46f), p(.32f, .82f), p(0, .85f))), BeingMats.Of("bronze", .66f, 1)); Add(12, ball, BeingMats.Of("wood", .5f, 0, .5f));
            Insect(bead[Amber]); line = new Cord(Space, BeingMats.Silk, N+2, 4, 6); tassel = new Tassel(Space, BeingMats.Silk); knot = Kit.Child(Space, "knot"); knot.gameObject.AddComponent<MeshFilter>().sharedMesh = Fx.Sphere; knot.gameObject.AddComponent<MeshRenderer>().sharedMaterial = BeingMats.Silk; knot.localScale = Vector3.one*.07f;
            skins.Add(line.Renderer); skins.Add(tassel.Renderer); skins.Add(knot.GetComponent<Renderer>());
            tip = Kit.Child(Space, "tip"); trail = Fx.Trail(tip, .16f, .42f, Fx.Amber, Fx.White); trail.emitting = false; roll = Loop("bead_roll_loop");
            Order(); var c = Pos; for (int i = 0; i < N; i++) { float a = i/(float)N*Mathf.PI*2; P[i] = c+new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a))*1.05f+Vector3.up*Size[at[i]]; V[i] = Vector3.zero; } for (int i = 0; i < path.Length; i++) path[i] = c-Me.forward*i*Step; Visible(!Hidden);
        }
        readonly struct V2 { readonly float x, y; public V2(float x, float y) { this.x = x; this.y = y; } public static implicit operator Vector2(V2 v) => new Vector2(v.x, v.y); }
        readonly List<Renderer> skins = new List<Renderer>();
        /// <summary>The head: a cage of gold wire, light enough to be thrown about.</summary>
        static Mesh Wire()
        {
            const int A = 28, B = 6; var v = new List<Vector3>(); var n = new List<Vector3>(); var u = new List<Vector2>(); var tan = new List<Vector4>(); var c = new List<Color32>(); var t = new List<int>();
            void Hoop(Quaternion q, float r, float y, float thick)
            {
                int o0 = v.Count; for (int a = 0; a <= A; a++) for (int b = 0; b <= B; b++)
                {
                    float f = a/(float)A*Mathf.PI*2, g = b/(float)B*Mathf.PI*2; Vector3 o = new Vector3(Mathf.Cos(f), 0, Mathf.Sin(f)), k = o*Mathf.Cos(g)+Vector3.up*Mathf.Sin(g), l = q*new Vector3(-o.z, 0, o.x); int x = v.Count;
                    v.Add(q*(o*r+Vector3.up*y+k*thick)); n.Add(q*k); u.Add(new Vector2(a/(float)A, b/(float)B)); tan.Add(new Vector4(l.x, l.y, l.z, 1)); c.Add(new Color(1, .3f, .5f, 0)); if (a < A && b < B) { t.Add(x); t.Add(x+1); t.Add(x+B+1); t.Add(x+1); t.Add(x+B+2); t.Add(x+B+1); }
                }
            }
            for (int i = 0; i < 6; i++) Hoop(Quaternion.Euler(0, i*30, 0)*Quaternion.Euler(90, 0, 0), .97f, 0, .055f); Hoop(Quaternion.identity, .97f, 0, .08f); Hoop(Quaternion.identity, .72f, .66f, .06f); Hoop(Quaternion.identity, .72f, -.66f, .06f); Hoop(Quaternion.identity, .24f, .95f, .09f); Hoop(Quaternion.identity, .24f, -.95f, .09f);
            var w = new Mesh { name = "wire", vertices = v.ToArray(), normals = n.ToArray(), uv = u.ToArray(), tangents = tan.ToArray(), colors32 = c.ToArray(), triangles = t.ToArray() }; w.RecalculateBounds(); return w;
        }
        /// <summary>What has been sitting in the amber for forty million years. Bent by the ball in front of it, so it is only right from one side.</summary>
        void Insect(Transform b)
        {
            var root = Kit.Child(b, "insect"); root.localRotation = Quaternion.Euler(24, 30, 12); void S(Vector3 p, Vector3 s, Quaternion q) { var t = Kit.Child(root, "part", p); t.localScale = s; t.localRotation = q; t.gameObject.AddComponent<MeshFilter>().sharedMesh = Fx.Sphere; var r = t.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = BeingMats.Dark; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; skins.Add(r); }
            S(new Vector3(0, 0, -.22f), new Vector3(.24f, .22f, .52f), Quaternion.identity); S(new Vector3(0, .02f, .14f), new Vector3(.20f, .20f, .26f), Quaternion.identity); S(new Vector3(0, .02f, .34f), new Vector3(.17f, .15f, .16f), Quaternion.identity);
            for (int s = -1; s <= 1; s += 2) for (int i = 0; i < 3; i++) { var q = Quaternion.Euler(0, s*(60+i*30), -s*24); S(new Vector3(s*.20f, -.04f, .20f-i*.12f)+q*Vector3.forward*.10f, new Vector3(.028f, .028f, .36f), q); }
        }
        protected override void Lit(Vector4 state) => State(state);
        protected override void Visible(bool on) { foreach (var r in skins) if (r) r.enabled = on; }
        public override void Drop() { line.Drop(); tassel.Drop(); base.Drop(); }

        /// <summary>The gold cage stays the head, the chosen bead sits behind it, the others keep their order. What moves keeps its place in the world and glides over.</summary>
        void Order()
        {
            for (int i = 0; i < N; i++) swap[at[i]] = P[i]; at[0] = 0; at[1] = Lead; int k = 2; for (int i = 1; i < N; i++) if (i != Lead) at[k++] = i;
            for (int i = 0; i < N; i++) P[i] = swap[at[i]]; Measure();
        }
        void Measure()
        {
            // A bead that is away leaves its place to the others: the cord closes up.
            arc[0] = 0; for (int i = 1; i < N; i++) { dist[i] = Size[at[i-1]]*Mathf.Max(.12f, grown[at[i-1]]*room[at[i-1]])+Size[at[i]]*Mathf.Max(.12f, grown[at[i]]*room[at[i]])+Gap*(1+Weak*3); arc[i] = arc[i-1]+dist[i]; } all = arc[N-1]+Size[at[N-1]]+Size[at[0]];
        }

        // ---- the line it follows
        const float Step = .1f; readonly Vector3[] path = new Vector3[72]; readonly Vector3[] table = new Vector3[25]; readonly float[] tableAt = new float[25];
        float ran, wheel, coil, whip, run, spin, thrown, wound, crouch; Vector3 rollAxis = Vector3.right; float lean, yawWas;
        Vector3 Trail_(float a) { float f = a/Step; int i = Mathf.Clamp((int)f, 0, path.Length-2); return Vector3.LerpUnclamped(path[i], path[i+1], Mathf.Min(f-i, 1)); }
        void Follow()
        {
            Vector3 p = Pos; if ((p-path[0]).sqrMagnitude > 16) { for (int i = 0; i < path.Length; i++) path[i] = p-Me.forward*i*Step; for (int i = 0; i < N; i++) { P[i] += p-lastPos; } }
            lastPos = p; int guard = 0; while ((p-path[1]).sqrMagnitude > Step*Step && guard++ < 40) { for (int i = path.Length-1; i > 1; i--) path[i] = path[i-1]; path[1] = path[2]+(p-path[2]).normalized*Step; if ((path[1]-path[2]).sqrMagnitude < 1e-6f) break; } path[0] = p;
        }
        Vector3 lastPos;

        void Stand(float dt)
        {
            // Neck: from the ground in front, back and up, then the head comes forward again. Sinks with speed, with a lowered stance and when it is badly hurt.
            var t = Me; float sway = Mathf.Sin(Clock*1.3f)*.07f*(1-run), nod = Mathf.Sin(Clock*2.1f+1)*.025f, h = Mathf.Lerp(1.56f, 1.02f, run)-.62f*crouch-.42f*Weak+nod+((Live && H.Aiming) ? .12f : 0); float look = Live ? Mathf.DeltaAngle(t.eulerAngles.y, Cam.Yaw) : 0; look = Mathf.Abs(look) < 100 && run < .5f ? Mathf.Clamp(look, -50, 50) : 0;
            Vector3 hd = Quaternion.Euler(0, look*.6f, 0)*new Vector3(sway, h, .46f+run*.42f), b1 = new Vector3(sway*.6f, h+.30f, -.62f+run*.3f), b2 = new Vector3(-sway, h*.30f, .62f+run*.35f), b3 = new Vector3(0, .1f, -.18f);
            tableAt[0] = 0; for (int i = 0; i < table.Length; i++) { float u = i/(float)(table.Length-1), o = 1-u; table[i] = o*o*o*hd+3*o*o*u*b1+3*o*u*u*b2+u*u*u*b3; if (i > 0) tableAt[i] = tableAt[i-1]+(table[i]-table[i-1]).magnitude; }
            float neck = tableAt[table.Length-1]; Matrix4x4 m = t.localToWorldMatrix; int q = 0;
            for (int i = 0; i < N; i++)
            {
                float a = arc[i], r = Size[at[i]];
                if (a < neck) { while (q < table.Length-2 && tableAt[q+1] < a) q++; float f = Mathf.InverseLerp(tableAt[q], tableAt[q+1], a); G[i] = m.MultiplyPoint3x4(Vector3.Lerp(table[q], table[q+1], f)); G[i].y = Mathf.Max(G[i].y, Pos.y+r); continue; }
                // The rest lies on the ground: at rest in a ring around the neck, on the way where the body has been, in waves that stay where they are while it passes.
                float b = a-neck, ang = -1.75f-b/.60f; Vector3 ring = m.MultiplyPoint3x4(new Vector3(Mathf.Cos(ang)*.60f, r, Mathf.Sin(ang)*.60f)), c = Trail_(b+.18f), way = (Trail_(b)-Trail_(b+.3f)).normalized;
                Vector3 line_ = c+Vector3.Cross(Vector3.up, way)*Mathf.Sin((ran-b)*2.5f)*.27f*Mathf.Clamp01(b*2)+Vector3.up*r; G[i] = Vector3.Lerp(ring, line_, run);
            }
        }
        void Wheel(float w)
        {
            // Head and tail meet. The ring turns exactly as fast as the ground goes by, and stands a little askew: seen straight from behind it would be a stack.
            float radius = all/(Mathf.PI*2); Vector3 mid = Pos+Vector3.up*(radius+.20f), ahead = Quaternion.Euler(0, 24, 0)*Forward_, f = Quaternion.AngleAxis(lean-9, Forward_)*Vector3.up; for (int i = 0; i < N; i++) { float a = spin-arc[i]/radius; G[i] = Vector3.Lerp(G[i], mid+(ahead*Mathf.Sin(a)+f*Mathf.Cos(a))*radius, w); }
        }
        Vector3 Forward_ => Fast > 1 ? Kit.Flat(Vel).normalized : Me.forward;
        void Hang(float w)
        {
            // In the air the head leads and the rest is pulled along behind.
            Vector3 v = Vel, back = (-v*.09f+Vector3.down*(v.y > 0 ? .9f : -.35f)-Me.forward*.4f).normalized, top = Pos+Vector3.up*(1.35f+Mathf.Clamp(v.y*.02f, -.3f, .3f))+Me.forward*.3f, side = Me.right;
            for (int i = 0; i < N; i++) { float a = arc[i]; G[i] = Vector3.Lerp(G[i], top+back*a*.62f+side*Mathf.Sin(a*2.4f+Clock*5)*.34f*Mathf.Clamp01(a), w); }
        }
        void Climb()
        {
            var on = H.CrawlOn; Vector3 n = H.CrawlNormal, side = Vector3.Cross(Vector3.up, n), c = Mid; bool thin = false; Vector3 axis = c; float round = 0;
            if (on.collider) { var b = on.collider.bounds; thin = Mathf.Max(b.size.x, b.size.z) < 1.3f; axis = new Vector3(b.center.x, 0, b.center.z); round = Mathf.Min(b.extents.x, b.extents.z); }
            for (int i = 0; i < N; i++)
            {
                float a = arc[i], r = Size[at[i]];
                if (thin) { float rad = round+r+.02f, turn = wound*1.7f-a*1.55f; G[i] = new Vector3(axis.x+Mathf.Cos(turn)*rad, Pos.y+1.95f-a*.40f, axis.z+Mathf.Sin(turn)*rad); }
                else { float y = Pos.y+1.85f-a*.55f; G[i] = new Vector3(c.x, y, c.z)-n*(on.distance+.20f-r-.13f)+side*Mathf.Sin((wound-a)*3.1f)*.46f; }
            }
        }
        void Shield_()
        {
            // A disc of beads in front, turning. The big ones sit outside, where the blows come in.
            var t = Me; Vector3 c = Pos+t.forward*(.82f-knock*.35f)+Vector3.up*1.0f, x = t.right, y = Vector3.up; float ang = 0, rad = .10f;
            for (int i = 0; i < N; i++) { if (i > 0) { ang += dist[i]/Mathf.Max(.16f, rad); rad += dist[i]*.165f; } float a = ang+Clock*3.2f; G[i] = c+(x*Mathf.Cos(a)+y*Mathf.Sin(a))*rad-t.forward*rad*rad*.35f; }
        }
        float knock;

        // ---- every frame
        protected override void Move(float dt)
        {
            if (dt <= 0) return; dt = Mathf.Min(dt, .05f); Follow(); if (Weak > 0 || moving) Measure(); knock = Mathf.MoveTowards(knock, 0, dt*4); Free(dt); if (fallen) { Lie(dt); Draw(dt); return; }
            float sp = Fast; bool ground = Firm, climbs = Live && (H.Crawling || H.Climbing); ran += sp*dt; wound += Mathf.Abs(Vel.y)*dt*(Vel.y < 0 ? -1 : 1); spin += sp*dt/(all/(Mathf.PI*2)); if (spin > 6.2832f) spin -= 6.2832f;
            run = Kit.Damp(run, Mathf.InverseLerp(.4f, 3.4f, sp), 7, dt); crouch = Kit.Damp(crouch, Live && H.Low ? 1 : 0, 10, dt); float turn = Mathf.DeltaAngle(yawWas, Me.eulerAngles.y)/dt; yawWas = Me.eulerAngles.y; lean = Kit.Damp(lean, Mathf.Clamp(-turn*.12f, -32, 32), 6, dt);
            bool rolls = On && Now == null && !Guarding && !climbs && sp > Plan.Move.Run*1.18f && !(Live && H.Aiming) || Live && H.Dashing; wheel = Kit.Damp(wheel, rolls ? 1 : 0, rolls ? 9 : 12, dt); coil = Kit.Damp(coil, Guarding ? 1 : 0, 16, dt); thrown = Kit.Damp(thrown, !ground && !climbs && !rolls ? 1 : 0, 10, dt);
            float hard = 9;
            if (whipping) { Whip(); hard = 30; }
            else if (binding != null && binding.Alive) { Bound(); hard = 14; }
            else if (climbs) { Climb(); hard = 13; }
            else { Stand(dt); if (thrown > .01f) Hang(thrown*(1-wheel)); if (wheel > .01f) Wheel(wheel); if (coil > .01f) { for (int i = 0; i < N; i++) swap[i] = G[i]; Shield_(); for (int i = 0; i < N; i++) G[i] = Vector3.Lerp(swap[i], G[i], coil); } hard = Mathf.Lerp(Mathf.Lerp(9, 8, run), 26, Mathf.Max(wheel, coil)); }
            if (K < 1) Change(ref hard);
            // Springs to the line, carried along by the movement of the body so that speed alone never tears it apart.
            Vector3 carry = Vel*dt; float keep = Mathf.Exp(-hard*1.5f*dt), pull = hard*hard;
            for (int i = 0; i < N; i++) { float lag = whipping || wheel > .5f || coil > .5f ? 1 : Mathf.Lerp(1, .55f, i/(float)N*run); P[i] += carry*lag; V[i] = V[i]*keep+(G[i]-P[i])*pull*dt; float most = 60; if (V[i].sqrMagnitude > most*most) V[i] = V[i].normalized*most; P[i] += V[i]*dt; }
            if (K >= 1 || !Leaving && cordOn >= N) Hold(whipping ? 1 : 3); Ground(dt); Draw(dt);
            float loud = !On ? 0 : ground || climbs ? Mathf.InverseLerp(.5f, 11, climbs ? Vel.magnitude : sp) : 0; Drive(roll, loud*.5f, .75f+.5f*Mathf.InverseLerp(0, 13, sp), dt);
            if (On && ground && rolls && Kit.Chance(dt*22)) Fx.Emit(Puff.Dust, Pos, -Forward_+Vector3.up*.6f, .4f, 1, 2.5f, .4f, .6f, new Color(.8f, .75f, .67f, .4f)); if (On && rolls && sp > 11 && Firm && Live) Ram(dt);
        }
        /// <summary>The cord: neighbours keep their distance, softly where a spring still works on them.</summary>
        void Hold(int times)
        {
            for (int k = 0; k < times; k++) for (int i = 1; i < N; i++) { Vector3 d = P[i]-P[i-1]; float m = d.magnitude; if (m < 1e-4f) { d = Vector3.up; m = 1; } float w = m-dist[i]; if (Mathf.Abs(w) < .002f) continue; d *= w/m*.5f; P[i-1] += d; P[i] -= d; }
        }
        int look_;
        void Ground(float dt)
        {
            // Half of the beads ask for their ground in each frame, the others remember it.
            look_ ^= 1; for (int i = 0; i < N; i++)
            {
                if ((i & 1) == look_) floor[i] = !Live ? Pos.y : Physics.Raycast(new Vector3(P[i].x, Mathf.Max(P[i].y, Pos.y)+.45f, P[i].z), Vector3.down, out var h, 1.5f, L.Solid, QueryTriggerInteraction.Ignore) && h.normal.y > .4f ? h.point.y : -9999;
                float y = floor[i]+Size[at[i]]*Mathf.Max(.3f, grown[at[i]]); if (P[i].y < y) { P[i].y = Mathf.Lerp(P[i].y, y, 1-Mathf.Exp(-40*dt)); if (V[i].y < 0) V[i].y = 0; }
            }
        }
        void Draw(float dt)
        {
            for (int i = 0; i < N; i++)
            {
                int b = at[i]; cord[i+1] = P[i]; if (off[b].On) continue;
                Vector3 way = P[Mathf.Max(0, i-1)]-P[Mathf.Min(N-1, i+1)]; if (way.sqrMagnitude > 1e-6f) R[b] = Quaternion.FromToRotation(R[b]*Vector3.up, way)*R[b]; if (run > .1f && wheel < .5f && i > 4) R[b] = R[b]*Quaternion.Euler(0, Mathf.Cos((ran-arc[i])*2.5f)*Fast*50*dt, 0);
                bead[b].SetPositionAndRotation(P[i], R[b]); bead[b].localScale = Vector3.one*Size[b]*grown[b];
            }
            Vector3 nose = P[0]+R[at[0]]*Vector3.up*(Size[at[0]]+.05f), end = P[N-1]-R[at[N-1]]*Vector3.up*(Size[at[N-1]]+.045f); cord[0] = nose; cord[N+1] = end; bool tied = !fallen && !loose;
            if (Hidden) { line.On = false; tassel.On = false; return; } line.On = tied && cordOn > 1; if (tied && cordOn > 1) line.Draw(cord, cordOn >= N ? N+2 : cordOn+1, .019f); tassel.On = tied && cordOn >= N; if (tied && cordOn >= N) tassel.Tick(nose, R[at[0]]*Vector3.up, .40f, dt); knot.position = end; knot.gameObject.SetActive(tied && cordOn >= N);
            tip.position = P[0]; bool swish = whipping && T > .06f; if (trail.emitting != swish) { trail.startColor = Light; trail.emitting = swish; }
        }

        // ---- becoming and leaving
        int cordOn = N; bool loose;
        void Change(ref float hard)
        {
            Vector3 c = Pos; float p = K;
            if (!Leaving)
            {
                // They lie around her, roll in, and the cord finds one after the other, tail first in the picture and head last.
                cordOn = Mathf.Clamp(Mathf.FloorToInt(Mathf.InverseLerp(.27f, .74f, p)*(N+1)), 0, N); float rise = Kit.Ease(Mathf.InverseLerp(.62f, .98f, p));
                for (int i = 0; i < N; i++) { float a = i/(float)N*Mathf.PI*2+Clock*2.6f, r = Mathf.Lerp(1.25f, .62f, Kit.Ease(p*2.2f)); Vector3 lie = c+new Vector3(Mathf.Cos(a)*r, Size[at[i]]+.75f*Mathf.Sin(Mathf.Clamp01(p*2.4f-i*.03f)*Mathf.PI)*(.4f+.6f*(i%3)/2f), Mathf.Sin(a)*r); G[i] = Vector3.Lerp(lie, G[i], i < cordOn ? rise : 0); grown[at[i]] = Kit.OutBack(Mathf.Clamp01(p*7-i*.09f)); }
                hard = Mathf.Lerp(8, 12, rise); if (p > .98f) for (int i = 0; i < N; i++) grown[i] = 1; Measure();
            }
            else
            {
                cordOn = 0; for (int i = 0; i < N; i++) { float a = i*2.4f+Clock*3, q = Mathf.Clamp01(p*2.3f), r = Mathf.Lerp(.5f, 1.15f, Mathf.Sin(q*Mathf.PI*.5f))*(1-Kit.Ease((p-.5f)*2)); G[i] = c+new Vector3(Mathf.Cos(a)*r, .35f+i*.11f, Mathf.Sin(a)*r); grown[at[i]] = 1-Kit.Ease((p-.55f)*2.4f); }
                hard = 10;
            }
        }
        public override void Mark(string name)
        {
            switch (name)
            {
                case "loosen": Sfx.Play("bead_spill", Mid, .9f, 1, 8); Fx.Ring(Pos, Vector3.up, .3f, 2.4f, .5f, Fx.Amber, Fx.Coral, .12f); break;
                case "bead": if (cordOn < 4) { Fx.Shell(Mid, .2f, 3.2f, .4f, Fx.Amber*.8f, Fx.White); Fx.Beam(Pos, Pos+Vector3.up*9, .7f, .45f, Fx.Amber*.8f, Fx.White); Fx.Shock(Pos, 3.4f, .45f, Fx.Amber); if (Live) Cam.Quake(Mid, .2f, 18); } Sfx.Play("bead_thread", Mid, .8f, .9f+.12f*cordOn/4, 6); if (cordOn > 0) Fx.Flare(P[cordOn-1], .8f, .14f, Fx.Amber, Fx.White); break;
                case "done": if (Leaving) { Sfx.Play("bead_click", Mid, .7f); break; } Sfx.Play("bead_rise", Mid, 1, 1, 8); Fx.Wave(Pos+Vector3.up*.15f, 6, .6f, Fx.Amber*.6f, Fx.White); Fx.Shock(Pos, 6, .7f, Fx.Amber); if (Live) Cam.Quake(Mid, .26f, 22); Fx.Emit(Puff.Dust, Pos, Vector3.up, .9f, 12, 3, .6f, .9f, new Color(.85f, .75f, .6f, .5f)); break;
                case "tear": Sfx.Play("bead_snap", Mid, .9f, 1, 8); break;
            }
        }

        // ---- being hit, going down
        public override float Through(in Hit h, bool front) => Guarding && front ? .35f : binding != null ? .5f : 1;
        public override void Struck(in Hit h, float share)
        {
            base.Struck(h, share); float f = (Guarding ? 2 : 5)+share*26; for (int i = 0; i < N; i++) V[i] += (h.Dir+Random.insideUnitSphere*.5f)*f*(1-i/(float)N*.6f); knock = 1; Sfx.Play(Guarding ? "bead_block" : "bead_hit", Mid, .8f, 1, 5, .06f);
            if (!Guarding && share > .05f) Fx.Emit(Puff.Chip, h.Point.sqrMagnitude > .1f ? h.Point : Mid, h.Dir+Vector3.up*.5f, .6f, 5, 5, .06f, .9f, Color.white);
        }
        bool fallen; float lain;
        public override void Down()
        {
            base.Down(); fallen = true; lain = 0; for (int i = 0; i < N; i++) V[i] = V[i]*.4f+Random.insideUnitSphere*2.6f+Vector3.up*Random.Range(1.5f, 4f); Sfx.Play("bead_spill", Mid, 1, .8f, 8); Sfx.Play("bead_snap", Mid, 1, .8f, 8);
        }
        /// <summary>The cord has torn: thirteen balls that fall, bounce and roll to rest.</summary>
        void Lie(float dt)
        {
            lain += dt; for (int i = 0; i < N; i++) { V[i].y -= 19*dt; P[i] += V[i]*dt; }
            look_ ^= 1; for (int i = 0; i < N; i++) { if ((i & 1) == look_) floor[i] = !Live ? Pos.y : Physics.Raycast(P[i]+Vector3.up*.5f, Vector3.down, out var h, 6, L.Solid, QueryTriggerInteraction.Ignore) ? h.point.y : -9999; float r = Size[at[i]], y = floor[i]+r; if (P[i].y < y) { P[i].y = y; if (V[i].y < -1.4f) { if (V[i].y < -2.5f) Sfx.Play("bead_click", P[i], .5f, Kit.R(.8f, 1.2f), 3, .03f); V[i].y *= -.42f; } else V[i].y = 0; float slow = Mathf.Exp(-1.3f*dt); V[i].x *= slow; V[i].z *= slow; R[at[i]] = Quaternion.AngleAxis(Kit.Flat(V[i]).magnitude/r*dt*Mathf.Rad2Deg, Vector3.Cross(Vector3.up, V[i]))*R[at[i]]; } }
            for (int i = 0; i < N; i++) for (int j = i+1; j < N; j++) { Vector3 d = P[j]-P[i]; float m = d.magnitude, w = Size[at[i]]+Size[at[j]]; if (m >= w || m < 1e-4f) continue; d /= m; float k = (w-m)*.5f; P[i] -= d*k; P[j] += d*k; float into = Vector3.Dot(V[i]-V[j], d); if (into > 0) { V[i] -= d*into*.7f; V[j] += d*into*.7f; } }
            for (int i = 0; i < N; i++) { bead[at[i]].SetPositionAndRotation(P[i], R[at[i]]); bead[at[i]].localScale = Vector3.one*Size[at[i]]*grown[at[i]]; }
        }
    }
}
