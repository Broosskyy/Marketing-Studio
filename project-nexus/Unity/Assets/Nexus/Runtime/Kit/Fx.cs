using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Nexus
{
    public enum Puff { Spark, Glow, Smoke, Fire, Pixel, Dust, Chip }
    public enum Boom { Fire, Plasma, Pixel, Gold, Void }

    /// <summary>
    /// All visual effects: shared particle systems, pooled surfaces (rings, beams, shells, decals), lights and trails. Everything runs inside the
    /// budgets of the quality profile (particles, surfaces, flashes), so callers never have to count.
    ///
    /// Basic calls (this file)
    ///   Emit(kind, pos, dir, spread, count, speed, size, life, colour)   sparks, pixels and chips bounce once or twice off the floor
    ///   Ring, Flare, Warp, Shell, Beam, Scorch, Light                    single surfaces
    ///   Explode(pos, radius, style)                                      full explosion, Impact(pos, normal, 0..2, skin, crit), Muzzle(at, colour, size), Trail, Surface, Mat
    /// Composed calls (FxMore.cs)
    ///   Ray(a, b, width, colours, life)                 beam with core, wound sheath and impact at the end
    ///   Lightning(a, b, width, colours, life, forks)    jagged bolt with branches
    ///   Shock(pos, radius, life, colour)                pressure wave that bends the picture, plus ground ring and dust
    ///   Plasma(pos, size, life, colours, follow)        ball of plasma
    ///   Frost(pos, normal, size, life)                  ice that grows on a surface, with cold mist
    ///   Lens(pos, size, life, power)                    gravity lens that pulls motes inward
    ///   Tear(pos, facing, size, life, colours)          rip into the other dimension, opens and closes
    ///   Smoke(pos, size, colour, count, life)           smoke lit by sun and sky
    ///   Muzzle(at, MuzzleKind, colour, size)            flash by weapon family
    ///   Hit(pos, normal, Ground, power, crit)           impact by surface, On(RaycastHit) tells which surface it is
    /// </summary>
    public sealed partial class Fx : MonoBehaviour
    {
        static Fx me; static Mesh quad, sphere, cross, cone, cube; static readonly int A = Shader.PropertyToID("_ColorA"), B = Shader.PropertyToID("_ColorB"), P = Shader.PropertyToID("_P"), Life = Shader.PropertyToID("_Life"); static readonly Dictionary<int, Material> modes = new Dictionary<int, Material>();
        ParticleSystem[] sys; readonly List<Item> live = new List<Item>(); readonly Stack<Item> free = new Stack<Item>(); readonly Queue<Item> decals = new Queue<Item>(); MaterialPropertyBlock block;
        sealed class Item { public Transform T, Follow; public MeshFilter F; public MeshRenderer R; public float Age, Span; public Vector3 S0, S1, Offset, Va, Vb; public Color A, B; public Vector4 P; public bool Face, Beam, Fade, Open; public float Spin; public AnimationCurve Curve; }
        sealed class Flash { public Light L; public float Age, Span, Power; } readonly List<Flash> flashes = new List<Flash>(); public static float Density = 1;

        public static Color Teal => Kit.Hex("#5BF0D0", 2.2f); public static Color Amber => Kit.Hex("#FFB04A", 2.4f); public static Color Coral => Kit.Hex("#FF5A3A", 2.2f); public static Color Violet => Kit.Hex("#8A5BFF", 2.4f); public static Color White => Color.white*2.4f; public static Color Magenta => Kit.Hex("#FF2E88", 2.4f); public static Color Cyan => Kit.Hex("#2ED8F0", 2.4f); public static Color Lime => Kit.Hex("#A6F03A", 2.2f);

        public static Material Mat(int mode, Color a, Color b, Vector4 p, float soft = .6f, bool behind = false)
        {
            var m = new Material(Kit.Sh("Fx")) { name = "fx_"+mode, enableInstancing = true }; m.SetFloat("_Mode", mode); a.a = 1; b.a = 1; m.SetColor(A, a); m.SetColor(B, b); m.SetVector(P, p); m.SetFloat("_Soft", soft); m.SetFloat("_Cull", 0); m.SetFloat("_ZTest", 4); m.renderQueue = 3000+(behind ? -20 : 0); return m;
        }
        static Material Shared(int mode) { if (!modes.TryGetValue(mode, out var m) || !m) modes[mode] = m = Mat(mode, Color.white, Color.white, new Vector4(.3f, 0, 0, 0), mode == 10 || mode == 15 || mode == 19 || mode == 25 ? .01f : .6f, mode == 10 || mode == 15 || mode == 19 || mode == 25); return m; }

        public static void Create(Transform root)
        {
            modes.Clear(); me = Kit.Child(root, "Effects").gameObject.AddComponent<Fx>(); me.block = new MaterialPropertyBlock(); Meshes();
            me.sys = new ParticleSystem[7]; me.sys[0] = me.System("sparks", 3, 1400, 1.1f, 0, true); me.sys[1] = me.System("glow", 0, 700, 0, 1.5f, false); me.sys[2] = me.System("smoke", 1, 500, -.03f, 1.6f, false); me.sys[3] = me.System("fire", 2, 500, -.12f, 2.2f, false); me.sys[4] = me.System("pixels", 12, 900, .9f, 0, false); me.sys[5] = me.System("dust", 1, 400, .02f, 2.4f, false); me.sys[6] = me.System("chips", -1, 500, 1.6f, 0, false);
            for (int i = 0; i < 14; i++) { var l = Kit.Child(me.transform, "flash").gameObject.AddComponent<Light>(); l.type = LightType.Point; l.shadows = LightShadows.None; l.enabled = false; me.flashes.Add(new Flash { L = l }); }
        }

        static void Meshes()
        {
            quad = new Mesh { name = "fx_quad" }; quad.SetVertices(new List<Vector3> { new Vector3(-.5f, -.5f), new Vector3(-.5f, .5f), new Vector3(.5f, .5f), new Vector3(.5f, -.5f) }); quad.SetUVs(0, new List<Vector4> { new Vector4(0, 0), new Vector4(0, 1), new Vector4(1, 1), new Vector4(1, 0) }); quad.SetNormals(new List<Vector3> { Vector3.back, Vector3.back, Vector3.back, Vector3.back }); quad.SetColors(new List<Color> { Color.white, Color.white, Color.white, Color.white }); quad.SetTriangles(new[] { 0, 1, 2, 0, 2, 3 }, 0); quad.RecalculateBounds();
            cross = new Mesh { name = "fx_cross" }; var v = new List<Vector3>(); var u = new List<Vector4>(); var c = new List<Color>(); var n = new List<Vector3>(); var t = new List<int>(); for (int k = 0; k < 3; k++) { float a = k*Mathf.PI/3; var d = new Vector3(Mathf.Cos(a), Mathf.Sin(a))*.5f; int o = v.Count; v.Add(-d); v.Add(d); v.Add(d+Vector3.forward); v.Add(-d+Vector3.forward); u.Add(new Vector4(0, 0)); u.Add(new Vector4(0, 1)); u.Add(new Vector4(1, 1)); u.Add(new Vector4(1, 0)); for (int q = 0; q < 4; q++) { c.Add(Color.white); n.Add(Vector3.Cross(d, Vector3.forward).normalized); } t.AddRange(new[] { o, o+1, o+2, o, o+2, o+3 }); } cross.SetVertices(v); cross.SetUVs(0, u); cross.SetColors(c); cross.SetNormals(n); cross.SetTriangles(t, 0); cross.RecalculateBounds();
            sphere = Lathe("fx_sphere", 32, 20, y => { float a = (y-.5f)*Mathf.PI; return new Vector2(Mathf.Cos(a), Mathf.Sin(a)); }); cone = Lathe("fx_cone", 18, 10, y => new Vector2(.35f+.65f*Mathf.Sin(y*2.4f+.35f)*(1-y*.75f), y)); cube = new Mesh { name = "fx_chip" }; Chip(cube);
        }
        static Mesh Lathe(string name, int nu, int nv, System.Func<float, Vector2> f)
        {
            var m = new Mesh { name = name }; var v = new List<Vector3>(); var u = new List<Vector4>(); var c = new List<Color>(); var t = new List<int>(); for (int j = 0; j <= nv; j++) for (int i = 0; i <= nu; i++) { float a = i*Mathf.PI*2/nu; var r = f(j/(float)nv); v.Add(new Vector3(Mathf.Cos(a)*r.x, r.y, Mathf.Sin(a)*r.x)); u.Add(new Vector4(i/(float)nu, j/(float)nv)); c.Add(Color.white); }
            for (int j = 0; j < nv; j++) for (int i = 0; i < nu; i++) { int o = j*(nu+1)+i; t.AddRange(new[] { o, o+nu+1, o+1, o+1, o+nu+1, o+nu+2 }); } m.SetVertices(v); m.SetUVs(0, u); m.SetColors(c); m.SetTriangles(t, 0); m.RecalculateNormals(); m.RecalculateBounds(); return m;
        }
        static void Chip(Mesh m) { var v = new List<Vector3>(); var t = new List<int>(); var n = new List<Vector3>(); foreach (var d in new[] { Vector3.up, Vector3.down, Vector3.left, Vector3.right, Vector3.forward, Vector3.back }) { var a = Mathf.Abs(d.y) > .5f ? Vector3.right : Vector3.up; var b = Vector3.Cross(d, a); int o = v.Count; v.Add((d*.7f-a-b)*.5f); v.Add((d*.7f+a-b)*.5f); v.Add((d*.7f+a+b)*.5f); v.Add((d*.7f-a+b)*.5f); for (int i = 0; i < 4; i++) n.Add(d); t.AddRange(new[] { o, o+1, o+2, o, o+2, o+3 }); } m.SetVertices(v); m.SetNormals(n); m.SetTriangles(t, 0); m.RecalculateBounds(); m.RecalculateTangents(); }
        public static Mesh Quad { get { if (!quad) Meshes(); return quad; } } public static Mesh Sphere { get { if (!sphere) Meshes(); return sphere; } } public static Mesh Cone { get { if (!cone) Meshes(); return cone; } } public static Mesh Cross { get { if (!cross) Meshes(); return cross; } }

        ParticleSystem System(string n, int mode, int max, float gravity, float drag, bool stretch)
        {
            var go = Kit.Child(transform, n).gameObject; var p = go.AddComponent<ParticleSystem>(); p.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear); var m = p.main; m.playOnAwake = false; m.loop = true; m.simulationSpace = ParticleSystemSimulationSpace.World; m.maxParticles = max; m.gravityModifier = gravity; m.startLifetime = 1; m.startSpeed = 0; m.useUnscaledTime = false; var e = p.emission; e.enabled = false; var s = p.shape; s.enabled = false;
            var l = p.limitVelocityOverLifetime; l.enabled = true; l.drag = drag; l.dampen = 0; l.limit = 9999; var col = p.colorOverLifetime; col.enabled = true; var g = new Gradient(); g.SetKeys(new[] { new GradientColorKey(Color.white, 0), new GradientColorKey(Color.white, 1) }, new[] { new GradientAlphaKey(1, 0), new GradientAlphaKey(1, .55f), new GradientAlphaKey(0, 1) }); col.color = g; bool bounces = mode == 3 || mode == 12 || mode < 0; col.enabled = !bounces; l.enabled = !bounces;
            var sz = p.sizeOverLifetime; sz.enabled = true; sz.size = new ParticleSystem.MinMaxCurve(1, mode == 1 || mode == 2 ? new AnimationCurve(new Keyframe(0, .35f), new Keyframe(.25f, .8f), new Keyframe(1, 1.25f)) : new AnimationCurve(new Keyframe(0, 1), new Keyframe(1, Shrink))); if (!stretch) { var rot = p.rotationOverLifetime; rot.enabled = true; rot.z = new ParticleSystem.MinMaxCurve(-1.2f, 1.2f); }
            var r = go.GetComponent<ParticleSystemRenderer>(); r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; if (mode >= 0) { r.sharedMaterial = Mat(mode, mode == 2 ? new Color(1.7f, .95f, .32f) : Color.white, mode == 1 ? new Color(.35f, .35f, .38f) : mode == 2 ? new Color(1, .22f, .04f)*2 : Color.white*.6f, new Vector4(mode == 1 && n == "smoke" ? .8f : 0, 0, 0, 0), mode == 1 ? 1.4f : .25f); r.SetActiveVertexStreams(new List<ParticleSystemVertexStream> { ParticleSystemVertexStream.Position, ParticleSystemVertexStream.Normal, ParticleSystemVertexStream.Color, ParticleSystemVertexStream.UV, ParticleSystemVertexStream.StableRandomX, ParticleSystemVertexStream.AgePercent }); } else { r.renderMode = ParticleSystemRenderMode.Mesh; r.mesh = cube; r.sharedMaterial = Kit.Mat("concrete"); m.startRotation3D = true; }
            if (stretch) { r.renderMode = ParticleSystemRenderMode.Stretch; r.velocityScale = .045f; r.lengthScale = 1.4f; } p.Play(); return p;
        }

        /// <summary>Emit particles of one kind. Spread 0 is a jet along dir, 1 is a full sphere.</summary>
        public static void Emit(Puff kind, Vector3 pos, Vector3 dir, float spread, int count, float speed, float size, float life, Color color, float radius = 0)
        {
            if (!me) return;
            float share = Bounce.Share(me.alive, Profiles.Now.ParticleLimit);
            count = Mathf.Min(Mathf.CeilToInt(count*Density*share*(Access.Calm ? .6f : 1)), 160);
            if (count <= 0) return;
            me.alive += count;
            float peak = Mathf.Max(1, color.maxColorComponent);
            var cg = new Color(color.r/peak, color.g/peak, color.b/peak).gamma;
            cg.a = color.a <= 0 ? 1 : Mathf.Min(1, color.a);
            bool matter = kind == Puff.Pixel && color == Color.white;
            float floor = float.NegativeInfinity;
            bool heavy = kind == Puff.Spark || kind == Puff.Pixel || kind == Puff.Chip;
            if (heavy && life > .25f && Profiles.Now.Tier > 0 && Kit.Ground(pos+Vector3.up*.2f, out var ground, .3f, 6)) floor = ground.point.y+size*.4f;
            for (int i = 0; i < count; i++)
            {
                Vector3 at = pos+Random.insideUnitSphere*radius, v = Vector3.Lerp(dir, Random.onUnitSphere, spread).normalized*speed*Kit.R(.35f, 1.15f);
                me.Throw(new Piece { Kind = kind, At = at, V = v, Size = size*Kit.R(.6f, 1.35f), Life = life*Kit.R(.6f, 1.25f), Colour = matter ? Matter[Random.Range(0, Matter.Length)] : cg, Floor = floor, Left = heavy ? 2 : 0 });
            }
        }

        // What pixel creatures are made of. Plain white cubes looked like paper at night and covered what was behind them.
        static readonly Color[] Matter = { new Color(.24f, .13f, .47f), new Color(.24f, .13f, .47f), new Color(.17f, .10f, .33f), new Color(.17f, .10f, .33f), new Color(.10f, .09f, .15f), new Color(.38f, .85f, .92f), new Color(.38f, .85f, .92f), new Color(.93f, .28f, .62f), new Color(.72f, .93f, .30f), new Color(.95f, .55f, .22f), new Color(.92f, .92f, .95f) };

        Item Get(Mesh mesh, int mode) { Room(); var it = free.Count > 0 ? free.Pop() : null; if (it == null) { var t = Kit.Child(transform, "fx"); it = new Item { T = t, F = t.gameObject.AddComponent<MeshFilter>(), R = t.gameObject.AddComponent<MeshRenderer>() }; it.R.shadowCastingMode = ShadowCastingMode.Off; it.R.receiveShadows = false; } it.T.gameObject.SetActive(true); it.T.SetParent(transform, false); it.T.localRotation = Quaternion.identity; it.F.sharedMesh = mesh; it.R.sharedMaterial = Shared(mode); it.Age = 0; it.Follow = null; it.Face = it.Beam = false; it.Fade = true; it.Spin = 0; it.P = new Vector4(.3f, 0, 0, 0); it.Open = false; live.Add(it); return it; }
        void Drop(Item i) { i.T.gameObject.SetActive(false); free.Push(i); }

        /// <summary>Close to the lens a normal flash fills the picture and hides hero and enemy, so it shrinks there. The setting for reduced effects takes off more.</summary>
        static float Lens(Vector3 pos, float size) => Families.Near(Cam.View ? (Cam.Position-pos).magnitude : 10, size, Access.Calm);

        public static void Ring(Vector3 pos, Vector3 normal, float from, float to, float life, Color a, Color b, float width = .25f) { if (!me) return; var i = me.Get(quad, 4); i.T.position = pos+normal*.06f; i.T.rotation = Quaternion.LookRotation(-normal, Mathf.Abs(normal.y) > .9f ? Vector3.forward : Vector3.up); i.S0 = Vector3.one*from*2; i.S1 = Vector3.one*to*2; i.Span = life; i.A = a; i.B = b; i.P.x = width; }
        public static void Flare(Vector3 pos, float size, float life, Color a, Color b, Transform follow = null) { if (!me) return; float k = Lens(pos, size); if (k < 1) { size *= Mathf.Sqrt(k); a *= k; b *= k; } var i = me.Get(quad, 0); i.T.position = pos; i.Face = true; i.S0 = Vector3.one*size; i.S1 = Vector3.one*size*.35f; i.Span = life; i.A = a; i.B = b; i.Follow = follow; if (follow) i.Offset = follow.InverseTransformPoint(pos); }
        public static void Warp(Vector3 pos, float size, float life, float power = .05f) { if (!me) return; var i = me.Get(quad, 14); i.T.position = pos; i.Face = true; i.S0 = Vector3.one*size*.25f; i.S1 = Vector3.one*size; i.Span = life; i.A = Color.white; i.B = Color.white; i.P.x = power; }
        public static void Shell(Vector3 pos, float from, float to, float life, Color a, Color b) { if (!me) return; float k = Lens(pos, to*.5f); a *= k; b *= k; var i = me.Get(sphere, 6); i.T.position = pos; i.S0 = Vector3.one*from; i.S1 = Vector3.one*to; i.Span = life; i.A = a; i.B = b; i.P.x = 0; }
        public static void Beam(Vector3 a, Vector3 b, float width, float life, Color ca, Color cb, bool bolt = false) { if (!me) return; var i = me.Get(cross, bolt ? 13 : 5); i.Beam = true; i.Va = a; i.Vb = b; i.S0 = new Vector3(width, width, 1); i.S1 = new Vector3(width*.15f, width*.15f, 1); i.Span = life; i.A = ca; i.B = cb; i.P.x = Mathf.Max(1, Vector3.Distance(a, b)*.15f); }
        public static void Scorch(Vector3 pos, Vector3 normal, float size, Color glow, float life = 14) { if (!me) return; var i = me.Get(quad, 15); i.T.position = pos+normal*.03f; i.T.rotation = Quaternion.LookRotation(-normal)*Quaternion.Euler(0, 0, Kit.R(0, 360)); i.S0 = i.S1 = Vector3.one*size; i.Span = life; i.A = glow; i.B = glow; i.Fade = false; me.decals.Enqueue(i); if (me.decals.Count > Profiles.Now.Surfaces/2) { var o = me.decals.Dequeue(); if (live_(o)) o.Age = o.Span; } }
        static bool live_(Item i) => me.live.Contains(i);
        public static void Light(Vector3 pos, Color c, float power, float range, float life) { if (!me) return; Flash best = null; int n = 0; foreach (var f in me.flashes) if (n++ < Profiles.Now.Flashes) if (best == null || !f.L.enabled || (best.L.enabled && f.Age/f.Span > best.Age/best.Span)) { best = f; if (!f.L.enabled) break; } best.L.enabled = true; best.L.transform.position = pos; best.L.color = c/Mathf.Max(1, c.maxColorComponent); best.L.range = range; best.Power = power; best.Age = 0; best.Span = life; best.L.intensity = power; }

        static void Style(Boom s, out Color a, out Color b) { switch (s) { case Boom.Plasma: a = Teal; b = Kit.Hex("#1A9C9A", 1.6f); break; case Boom.Pixel: a = Cyan; b = Magenta; break; case Boom.Gold: a = Kit.Hex("#FFE9B0", 3); b = Amber; break; case Boom.Void: a = Violet; b = Kit.Hex("#3A1C9C", 1.6f); break; default: a = Kit.Hex("#FFD08A", 3); b = Kit.Hex("#FF6A1E", 2.2f); break; } }
        /// <summary>Layered explosion: flash, fire or plasma, smoke, sparks, chips, ground ring, air distortion, scorch mark, light, shake, sound.</summary>
        public static void Explode(Vector3 pos, float radius, Boom style = Boom.Fire, bool sound = true)
        {
            if (!me) return;
            Style(style, out var a, out var b);
            float r = radius;
            bool rich = Profiles.Now.Tier > 0;
            // 1 flash and light
            Flare(pos, r*2.6f, .14f, a*1.5f, b);
            Light(pos+Vector3.up*.6f, b, 26*r, r*7, .42f);
            Shell(pos, r*.25f, r*1.05f, .30f, a, b);
            // 2 pressure
            if (rich) Pressure(pos, r*2.3f, .38f, b*.35f, .10f);
            else Warp(pos, r*3.2f, .42f, .06f);
            // 3 body
            if (style == Boom.Fire || style == Boom.Gold)
            {
                Emit(Puff.Fire, pos, Vector3.up, .85f, 8+(int)(r*2), 1.2f+r*.7f, r*.85f, .45f, Color.white, r*.3f);
                Emit(Puff.Fire, pos+Vector3.up*r*.25f, Vector3.up, .6f, 5+(int)r, 2+r*.8f, r*.55f, .75f, Color.white, r*.35f);
            }
            if (style == Boom.Pixel) Emit(Puff.Pixel, pos, Vector3.up, .85f, 26+(int)(r*8), 5+r*2.2f, .2f+.045f*r, 1.1f, Color.white, r*.25f);
            if (style == Boom.Plasma || style == Boom.Void) Plasma(pos, r*1.1f, .5f, a, b);
            if (style == Boom.Plasma && rich) for (int i = 0; i < 3; i++) Lightning(pos, pos+(Random.onUnitSphere+Vector3.up*.4f).normalized*r*1.5f, .16f+r*.03f, a, b, .16f+.05f*i, 0);
            if (style == Boom.Void) Lens(pos, r*2.2f, .55f, .8f);
            // 4 smoke that stays after the light has gone
            if (style != Boom.Pixel)
            {
                Color smoke = style == Boom.Fire || style == Boom.Gold ? new Color(.40f, .37f, .35f) : Color.Lerp(b/b.maxColorComponent, Color.gray, .55f);
                Emit(Puff.Smoke, pos+Vector3.up*r*.2f, Vector3.up, .6f, 6+(int)(r*1.6f), 1+r*.5f, r*.95f, 1.9f, smoke, r*.4f);
                if (rich && r > 2.5f) Emit(Puff.Smoke, pos+Vector3.up*r*.5f, Vector3.up, .15f, 4+(int)r, 2.4f+r*.35f, r*.8f, 3.2f, smoke*.8f, r*.25f);
            }
            // 5 sparks in two speeds: a fast ring of streaks and slow embers
            Emit(Puff.Spark, pos, Vector3.up, .85f, 16+(int)(r*5), 11+r*3.4f, .08f+.011f*r, .55f, a);
            Emit(Puff.Spark, pos, Vector3.up, .7f, 8+(int)(r*2), 4+r*1.5f, .07f+.008f*r, 1.5f, b, r*.2f);
            Emit(Puff.Glow, pos, Vector3.up, .9f, 6, 2+r, .5f+r*.16f, .5f, b, r*.3f);
            // 6 what the ground answers
            if (Kit.Ground(pos, out var h, .5f, r))
            {
                Ring(h.point, h.normal, r*.2f, r*2.1f, .5f, a, b, .22f);
                Scorch(h.point, h.normal, r*2.2f, b);
                Emit(Puff.Dust, h.point, h.normal, .75f, 8+(int)(r*2), 4+r*1.6f, r*.6f, 1.4f, new Color(.78f, .72f, .62f, .55f), r*.4f);
                Emit(Puff.Chip, h.point, h.normal, .5f, 6+(int)(r*2), 5+r*1.4f, .10f+.025f*r, 1.8f, Color.white);
            }
            Cam.Quake(pos, .25f+.14f*r, 14+r*7);
            if (sound) Sfx.Play(r > 4.5f ? "boom_big" : "boom_small", pos, 1, 1, 10+r*3);
        }
        /// <summary>Bullet or blade impact by surface.</summary>
        /// <summary>Sparks of a hit for code that draws its own. Silent when the blow itself (Combat/Impact.cs) has already been drawn here.</summary>
        public static void Impact(Vector3 pos, Vector3 normal, int surface, int skin, bool crit)
        {
            if (!me || Nexus.Impact.Covers(pos)) return;
            Skinned(pos, normal, surface, skin, crit);
        }
        public static void Muzzle(Transform at, Color a, float size) { if (!at) return; Flare(at.position+at.forward*.08f, size, .055f, a*1.5f, a*.6f, at); Emit(Puff.Spark, at.position, at.forward, .16f, 4, 14, .04f, .14f, a); Emit(Puff.Smoke, at.position, at.forward, .25f, 1, 2.2f, .28f*size, .55f, new Color(.8f, .78f, .74f, .35f)); Light(at.position, a, 5*size, 7, .06f); }

        public static TrailRenderer Trail(Transform at, float time, float width, Color a, Color b, int mode = 11)
        {
            var t = at.gameObject.AddComponent<TrailRenderer>(); t.time = time; t.minVertexDistance = .12f; t.widthCurve = new AnimationCurve(new Keyframe(0, width), new Keyframe(1, width*.1f)); t.sharedMaterial = Mat(mode, a, b, Vector4.one); t.shadowCastingMode = ShadowCastingMode.Off; t.receiveShadows = false; t.alignment = LineAlignment.View; t.textureMode = LineTextureMode.Stretch; var g = new Gradient(); g.SetKeys(new[] { new GradientColorKey(Color.white, 0), new GradientColorKey(Color.white, 1) }, new[] { new GradientAlphaKey(1, 0), new GradientAlphaKey(.6f, .4f), new GradientAlphaKey(0, 1) }); t.colorGradient = g; return t;
        }
        /// <summary>A persistent surface with its own material, for shields, flames and portals.</summary>
        public static MeshRenderer Surface(Transform parent, Mesh mesh, int mode, Color a, Color b, Vector4 p, float soft = .4f) { var t = Kit.Child(parent, "surface"); t.gameObject.AddComponent<MeshFilter>().sharedMesh = mesh; var r = t.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = Mat(mode, a, b, p, soft); r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; return r; }

        void LateUpdate()
        {
            float dt = Time.deltaTime; Count(); Bounces(); var cam = Cam.View ? Cam.View.transform : null; for (int k = live.Count-1; k >= 0; k--)
            {
                var i = live[k]; i.Age += dt; if (i.Age >= i.Span) { live.RemoveAt(k); Drop(i); continue; } float t = i.Age/i.Span, e = 1-(1-t)*(1-t)*(1-t);
                if (i.Beam) { Vector3 d = i.Vb-i.Va; float len = d.magnitude; if (len < .01f) continue; i.T.position = i.Va; i.T.rotation = Quaternion.LookRotation(d/len); var s = Vector3.Lerp(i.S0, i.S1, t); i.T.localScale = new Vector3(s.x, s.y, len); }
                else { if (i.Follow) i.T.position = i.Follow.TransformPoint(i.Offset); if (i.Face && cam) i.T.rotation = cam.rotation; i.T.localScale = Vector3.Lerp(i.S0, i.S1, e); }
                float f = i.Open ? 1 : i.Fade ? (1-t)*(1-t) : 1; block.Clear(); var ca = i.A; ca.a = i.Fade ? f : 1; block.SetVector(A, ca); block.SetVector(B, i.B); if (i.Open) i.P.x = Mathf.Clamp01(Mathf.Min(t*7, (1-t)*5)); block.SetVector(P, i.P); block.SetFloat(Life, i.Fade ? 0 : t); i.R.SetPropertyBlock(block);
            }
            foreach (var f in flashes) if (f.L.enabled) { f.Age += dt; float k = 1-f.Age/f.Span; if (k <= 0) f.L.enabled = false; else f.L.intensity = f.Power*k*k; }
        }
    }
}
