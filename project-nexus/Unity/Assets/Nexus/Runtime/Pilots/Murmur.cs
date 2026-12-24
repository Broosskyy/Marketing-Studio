using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Murmur, four hundred and twenty folded letters that have decided to be somebody. Every letter is a real piece of paper with a shadow, the outline breathes.
    /// It has no front and no limbs: a gesture is a new shape of the whole, a hit is a hole that closes again, death is paper on the floor.
    /// One mesh, moved on the processor, about 0.2 ms.
    /// </summary>
    public sealed class MurmurFigure : Figure
    {
        const int N = 420, Q = 12; const float W = .046f, H = .072f;
        readonly Vector3[] p = new Vector3[N], v = new Vector3[N], lay = new Vector3[N], vert = new Vector3[N*Q], norm = new Vector3[N*Q]; readonly float[] seed = new float[N], late = new float[N]; Mesh mesh; Transform o; float K, gather, time; Vector3 lead;
        // ---- A Thousand Errands
        bool out_; readonly PilotBody[] visit = new PilotBody[N];
        public override float Grip => 3.5f; public override float Turn => 900;

        public override void Build()
        {
            K = B.Height/1.9f; o = Kit.Child(Space, "letters"); mesh = new Mesh { name = "murmur" }; mesh.MarkDynamic(); var r = new System.Random(11); var c = new Color32[N*Q]; var u = new Vector2[N*Q]; var tan = new Vector4[N*Q];
            var tri = new System.Collections.Generic.List<int>[3]; for (int i = 0; i < 3; i++) tri[i] = new System.Collections.Generic.List<int>();
            for (int i = 0; i < N; i++)
            {
                seed[i] = (float)r.NextDouble(); late[i] = (float)r.NextDouble(); int paint = i%11 == 0 ? 2 : i%6 == 0 ? 1 : 0, a = i*Q; var l = tri[paint];
                // Two leaves around a fold, both sides.
                foreach (int side in new[] { 0, 6 }) { int b = a+side; if (side == 0) l.AddRange(new[] { b, b+2, b+1, b+1, b+2, b+3, b+2, b+4, b+3, b+3, b+4, b+5 }); else l.AddRange(new[] { b, b+1, b+2, b+1, b+3, b+2, b+2, b+3, b+4, b+3, b+5, b+4 }); }
                for (int k = 0; k < Q; k++) { int m = k%6; c[a+k] = new Color(m == 2 || m == 3 ? .7f : 1, 0, seed[i], 0); u[a+k] = new Vector2(m/2*.5f, m%2); tan[a+k] = new Vector4(1, 0, 0, 1); }
            }
            mesh.vertices = vert; mesh.normals = norm; mesh.colors32 = c; mesh.uv = u; mesh.tangents = tan; mesh.subMeshCount = 3; for (int i = 0; i < 3; i++) mesh.SetTriangles(tri[i], i);
            o.gameObject.AddComponent<MeshFilter>().sharedMesh = mesh; o.gameObject.AddComponent<MeshRenderer>().sharedMaterials = new[] { Mine(PilotMats.Paper), Mine(PilotMats.PaperBlue), Mine(PilotMats.PaperRed) }; Snap();
        }
        public override void Snap() { for (int i = 0; i < N; i++) { p[i] = T.position+Form(i, 0); v[i] = Vector3.zero; } lead = B.V; }

        /// <summary>The place of a letter in the shape of rest: a turning figure, narrow below, broad where shoulders would be, with a crest that trails behind.</summary>
        Vector3 Form(int i, float act)
        {
            float w = (i+.5f)/N, a = i*2.39996f+time*(1.1f+.5f*seed[i]), y, r;
            if (w > .86f) { float c = (w-.86f)/.14f; Vector3 back = -T.forward*(.10f+.52f*c)+Vector3.up*(1.62f+.30f*Mathf.Sin(c*2.6f)); return (back+T.right*(Mathf.Sin(c*7+time*2.2f)*.08f+(seed[i]-.5f)*.13f)+Vector3.up*(late[i]-.5f)*.1f)*K; }
            w /= .86f; y = .16f+1.5f*w; r = .07f+.15f*Mathf.Pow(w, .6f)+.17f*Mathf.Exp(-Mathf.Pow((w-.70f)/.17f, 2))-.10f*Mathf.Pow(Mathf.Clamp01((w-.86f)/.14f), 1.5f); r *= (.62f+.38f*Mathf.Sqrt(seed[i]))*(1+.05f*Mathf.Sin(time*1.8f+w*5));
            float flatten = .72f; Vector3 rest = T.right*Mathf.Cos(a)*r+T.forward*Mathf.Sin(a)*r*flatten+Vector3.up*y;
            if (act <= 0) return rest*K;
            // Drawn together for a gesture: a tight wheel in front of the breast.
            float b = i*2.39996f+time*7, q = .18f+.34f*Mathf.Sqrt(seed[i]); Vector3 aim = (B.Aim-T.position-Vector3.up*1.1f*K).normalized, x = Vector3.Cross(Vector3.up, aim).normalized, z = Vector3.Cross(aim, x);
            return Vector3.Lerp(rest, Vector3.up*1.1f+aim*.35f+(x*Mathf.Cos(b)+z*Mathf.Sin(b))*q, act*(.55f+.45f*late[i]))*K;
        }
        protected override void Move(float dt)
        {
            time += dt; dt = Mathf.Min(dt, .05f); gather = Kit.Damp(gather, Cast.Now != null && !out_ ? Lifted : 0, 10, dt); lead = Kit.Damp(lead, B.V, 7, dt); float s = lead.magnitude, low = B.Low ? .3f : 1; Vector3 root = T.position; bool dead = !B.Alive; var ground = B.Field.Ground;
            for (int i = 0; i < N; i++)
            {
                float w = i/(float)N; Vector3 want;
                if (dead)
                {
                    // Paper falls the way paper falls, and stays.
                    float g = ground.Height(p[i])+.012f+seed[i]*.02f; if (p[i].y > g) { v[i] = Kit.Damp(v[i], new Vector3(Mathf.Sin(time*3+seed[i]*20)*.7f, -.9f-.5f*late[i], Mathf.Cos(time*2.6f+late[i]*20)*.7f), 2.4f, dt); p[i] += v[i]*dt; } else { p[i].y = g; v[i] = Vector3.zero; } continue;
                }
                PilotBody host = visit[i];
                if (out_ && host && host.Alive) { float a = time*(6+3*seed[i])+i; want = host.Center+new Vector3(Mathf.Cos(a), Mathf.Sin(a*.7f)*.9f, Mathf.Sin(a))*(host.Radius*1.25f+.18f*seed[i]+.1f)*Mathf.Lerp(1, .8f, seed[i]); want.y = Mathf.Max(want.y, ground.Height(want)+.05f); }
                else
                {
                    want = Form(i, gather); if (low < 1) want.y *= low;
                    // In motion the shape is drawn out into a stream: whoever sits further back in it follows later.
                    float tail = late[i]*(.10f+.022f*s)+(1-w)*.05f; want += root-lead*tail+Vector3.Cross(Vector3.up, lead)*Mathf.Sin(time*5+late[i]*9)*.018f; want.y = Mathf.Max(want.y, root.y+.05f);
                }
                Vector3 d = want-p[i]; float pull = (out_ && host ? 60 : 95)*(.6f+.8f*seed[i]); v[i] += (d*pull-v[i]*(9+6*late[i])+B.V*(9+6*late[i])*(host ? 0 : .8f))*dt; float jitter = 1.4f+s*.5f; v[i] += new Vector3(Mathf.Sin(time*9+i), Mathf.Sin(time*11+i*1.7f), Mathf.Sin(time*8+i*2.3f))*jitter*dt*4;
                p[i] += v[i]*dt;
            }
            Draw(dt);
        }
        void Draw(float dt)
        {
            Vector3 zero = Space.position; Vector3 min = p[0], max = p[0]; float k = K; bool dead = !B.Alive;
            for (int i = 0; i < N; i++)
            {
                Vector3 c = p[i]-zero, dir = v[i]; float m = dir.magnitude; lay[i] = dir = m > .3f ? Vector3.Lerp(lay[i], dir/m, dt*9).normalized : lay[i].sqrMagnitude > .1f ? lay[i] : new Vector3(Mathf.Cos(i), .2f, Mathf.Sin(i)).normalized; if (dir.sqrMagnitude < .1f) dir = Vector3.forward;
                float beat = dead ? .1f : Mathf.Sin(time*(10+9*seed[i])+i)*.55f+.35f; Vector3 up = dead && v[i].sqrMagnitude < .01f ? Vector3.up : new Vector3(Mathf.Sin(i*1.3f)*.5f, 1, Mathf.Cos(i*2.1f)*.5f), x = Vector3.Cross(up, dir); x = x.sqrMagnitude < 1e-4f ? Vector3.right : x.normalized; Vector3 y = Vector3.Cross(dir, x); if (dead && v[i].sqrMagnitude < .01f) { dir = Vector3.ProjectOnPlane(dir, Vector3.up).normalized; x = Vector3.Cross(Vector3.up, dir); y = Vector3.up; }
                float co = Mathf.Cos(beat), si = Mathf.Sin(beat); Vector3 wr = (x*co+y*si)*W*k, wl = (-x*co+y*si)*W*k, h = dir*H*k, nr = (y*co-x*si), nl = (y*co+x*si); int a = i*Q;
                vert[a] = vert[a+6] = c+wl-h; vert[a+1] = vert[a+7] = c+wl+h; vert[a+2] = vert[a+8] = c-h; vert[a+3] = vert[a+9] = c+h; vert[a+4] = vert[a+10] = c+wr-h; vert[a+5] = vert[a+11] = c+wr+h;
                norm[a] = norm[a+1] = nl; norm[a+2] = norm[a+3] = y; norm[a+4] = norm[a+5] = nr; norm[a+6] = norm[a+7] = -nl; norm[a+8] = norm[a+9] = -y; norm[a+10] = norm[a+11] = -nr; min = Vector3.Min(min, p[i]); max = Vector3.Max(max, p[i]);
            }
            mesh.SetVertices(vert); mesh.SetNormals(norm); var b = new Bounds(); b.SetMinMax(min-zero-Vector3.one*.2f, max-zero+Vector3.one*.2f); mesh.bounds = b;
        }
        public override void Read(in Cue c)
        {
            if (c.Def.Id != "thousand_errands") return;
            if (c.Kind == CueKind.Act) out_ = true; else if (c.Kind == CueKind.End || c.Kind == CueKind.Broken) { out_ = false; for (int i = 0; i < N; i++) visit[i] = null; }
            // One in seven stays at home, the others are shared out among whoever has been visited.
            else if (c.Kind == CueKind.Hit && c.To is PilotBody b) for (int i = c.Index; i < N; i += 6) if (i%7 != 0 && visit[i] != b) { visit[i] = b; v[i] += Random.insideUnitSphere*5+Vector3.up*3; }
        }
        public override void Hit(Vector3 at, Vector3 way, float power)
        {
            Flash = 0; float r = (.32f+.3f*power)*K; for (int i = 0; i < N; i++) { Vector3 d = p[i]-at; float k = 1-d.magnitude/r; if (k > 0) v[i] += (d.normalized*4.5f+way*5)*k*(1+power); }
        }
        public override void Fall(Vector3 way) { base.Fall(way); out_ = false; for (int i = 0; i < N; i++) v[i] += way*2+Random.insideUnitSphere*2.5f+Vector3.up*1.5f; }
        public override void Rise() { base.Rise(); for (int i = 0; i < N; i++) visit[i] = null; }
    }
}
