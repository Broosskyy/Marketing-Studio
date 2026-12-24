using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Nexus
{
    /// <summary>
    /// Stage of pilot E: a lane of the city, a terrace of blocks and a shrine of the gorge stand next to each other on the basalt of the pilots, and beings of every
    /// kind stand between them under one sky. Nobody brings light of their own. Two picture languages can be laid over the same scene, A as built and B painted.
    /// </summary>
    public sealed class Gathering : MonoBehaviour
    {
        /// <summary>Somebody whose look can be judged against the rest.</summary>
        public sealed class Guest { public string Name, Style; public Transform T; public PilotBody Body; public Func<IEnumerable<Renderer>> Find; public float Height; }
        public readonly List<Guest> Guests = new List<Guest>();
        /// <summary>Everything that was put here with its size, for the report.</summary>
        public readonly List<(string name, Vector3 size, Vector3 at)> Placed = new List<(string, Vector3, Vector3)>();
        public bool Painted { get; private set; }
        /// <summary>Beings of the grid as fired clay instead of light: their colour stays, their glow goes.</summary>
        public bool Fired { get; private set; }

        PilotField field; readonly List<Rig> rigs = new List<Rig>(); readonly List<Material> own = new List<Material>(); readonly List<Mesh> meshes = new List<Mesh>(); Volume volume; VolumeProfile profile;
        readonly Dictionary<Renderer, Material[]> built = new Dictionary<Renderer, Material[]>(); readonly Dictionary<(Material, bool, bool), Material> other = new Dictionary<(Material, bool, bool), Material>();

        public static Gathering Create(PilotField f)
        {
            var g = Kit.Child(f.transform, "gathering").gameObject.AddComponent<Gathering>(); g.field = f; g.Places(); g.People(); return g;
        }
        void OnDestroy() { foreach (var m in own) if (m) Destroy(m); foreach (var m in meshes) if (m) Destroy(m); if (profile) Destroy(profile); }

        // ---- places of three worlds
        Transform Put(string model, float x, float z, float yaw, float scale = 1, float up = 0, Func<string, Material> paint = null)
        {
            var m = Kit.Spawn(model, transform, paint); var t = m.transform; t.localRotation = Quaternion.Euler(0, yaw, 0); t.localScale = Vector3.one*scale; Vector3 p = field.transform.position+new Vector3(x, 0, z); p.y = field.Ground.Height(p)+up; t.position = p;
            var b = Size(t.GetComponentsInChildren<Renderer>()); Placed.Add((model, b.size, new Vector3(x, 0, z))); return t;
        }
        public static Bounds Size(IEnumerable<Renderer> of) { var b = new Bounds(); bool any = false; foreach (var r in of) { if (!r || !r.enabled) continue; if (any) b.Encapsulate(r.bounds); else { b = r.bounds; any = true; } } return b; }

        void Places()
        {
            // The city: a paved corner with what stands in its lanes.
            var f = new Forge(); var r = new System.Random(5); for (int i = 0; i < 9; i++) for (int k = 0; k < 7; k++) { f.Random = (float)r.NextDouble(); f.At(new Vector3(-15.6f+i*1.2f, .05f, 1.6f+k*1.2f)).Solid(Forge.Block(new Vector3(.592f, .07f, .592f)), .018f); }
            f.Make("paving", transform, PilotMats.Chalk); f.Clear();
            Put("city/lane_arch", -11, 9.6f, 180); Put("city/market_stall", -14, 4.6f, 75); Put("city/lamp_lane", -7.4f, 7.4f, 180); Put("city/bench", -10.2f, 7.4f, 180); Put("city/crate", -12.6f, 7.6f, 24); Put("city/barrel_stack", -13.8f, 8, 10); Put("city/flower_bed", -7.6f, 3, 90);
            // The terraces: blocks of one metre, a step down towards the middle, one tree.
            Blocks(new Vector3(7.2f, -.02f, 4));
            // The gorge: grown stone.
            Put("city/gorge_shrine", 0, 15.5f, 180); Put("city/cairn", 4.4f, 11.4f, 40); Put("city/cairn", -4.6f, 12.2f, 200, .8f);
        }
        sealed class Step : IGround
        {
            public string Id => "gathering"; public int Version => 1; public (int x, int y, int z) Low => (0, 0, 0); public (int x, int y, int z) High => (1, 1, 1);
            public void Fill(int cx, int cy, int cz, byte[] id, byte[] fill)
            {
                void Set(int x, int y, int z, Block b) { if (x < 0 || y < 0 || z < 0 || x > 15 || y > 15 || z > 15) return; int i = MatterGrid.At(x, y, z); if (id[i] != 0) return; id[i] = (byte)b; fill[i] = 255; }
                for (int x = 0; x < 11; x++) for (int z = 0; z < 9; z++)
                {
                    int top = x < 2 ? 0 : z < 2 ? 0 : x < 4 || z < 4 ? 1 : z > 6 && x > 5 ? 3 : 2; if (x == 0 && z > 5 || x+z < 1) continue;
                    for (int y = 0; y <= top; y++) Set(x, y, z, y == top ? Block.Grass : y > top-2 ? Block.Dirt : Block.Stone);
                }
                Set(5, 3, 3, Block.Lamp); Set(9, 1, 1, Block.Plank); Set(9, 2, 1, Block.Plank); Set(10, 1, 1, Block.Plank);
                for (int i = 0; i < 5; i++) Set(8, 4+i, 7, Block.Timber); for (int a = -2; a <= 2; a++) for (int b = -2; b <= 3; b++) for (int c = -2; c <= 2; c++) if (a*a+b*b*.8f+c*c < 6.3f) Set(8+a, 9+b, 7+c, Block.Leaves);
            }
        }
        void Blocks(Vector3 at)
        {
            var grid = new MatterGrid(new Step()); var pad = new byte[MatterGrid.Padded]; var d = new MatterMesh(); grid.Get(0, 0, 0); grid.Padding(0, 0, 0, pad, null); d.Blocks(pad, 0, 0, 0);
            var p = new Vector3[d.Count]; var n = new Vector3[d.Count]; var u = new Vector2[d.Count]; var c = new Color32[d.Count]; for (int i = 0; i < d.Count; i++) { var k = d.Corners[i]; p[i] = new Vector3(k.X, k.Y, k.Z); n[i] = new Vector3(k.NX, k.NY, k.NZ); u[i] = new Vector2(k.U, k.V); c[i] = new Color32(k.R, k.G, k.B, k.Glow); }
            var m = new Mesh { name = "terrace", vertices = p, normals = n, uv = u, colors32 = c }; m.SetTriangles(d.Index, 0, d.Indices, 0); m.RecalculateTangents(); m.RecalculateBounds(); meshes.Add(m); var mat = new Material(Kit.Sh("Voxel")) { name = "voxel" }; own.Add(mat);
            var t = Kit.Child(transform, "terrace"); t.localPosition = at; t.gameObject.layer = L.World; t.gameObject.AddComponent<MeshFilter>().sharedMesh = m; t.gameObject.AddComponent<MeshRenderer>().sharedMaterial = mat; t.gameObject.AddComponent<MeshCollider>().sharedMesh = m; Placed.Add(("terrace", m.bounds.size, at));
        }

        // ---- everybody who came
        void People()
        {
            void Being_(PilotBody b, string style, bool calm = true) { b.Calm = calm; Guests.Add(new Guest { Name = b.Being.Name, Style = style, T = b.transform, Body = b, Height = b.Height, Find = () => b.GetComponentsInChildren<Renderer>().Concat(b.Figure.Space.GetComponentsInChildren<Renderer>()) }); }
            PilotBody Add(string kind, string name, float x, float z, float yaw, float size = 1) => field.Add(Being.Of(kind, name, null, size), new Vector3(x, 0, z), yaw, 0);
            var juno = Add("human", "Juno", -2.5f, -1.4f, 168); Being_(juno, "realistic", false); field.Mine = juno;
            Being_(Add("geometric", "Tessel", .3f, -.9f, 180), "geometric"); Being_(Add("plant", "Sedge", 3.3f, -.8f, 190), "folktale"); Being_(Add("liquid", "Rill", -5, -.9f, 160), "elemental"); Being_(Add("swarm", "Murmur", 5.9f, -1.2f, 200), "abstract"); Being_(Add("smallfolk", "Thimble", -1, -4.2f, 175), "folktale");
            Being_(Add("construct", "Gimbal", -7.3f, .4f, 150), "mechanical"); Being_(Add("giant", "Tor", .4f, 9.5f, 180, .2f), "monumental");
            Model("heroes/basalt", "Basalt", "technological", -4.1f, 3.2f, 165, "idle_hero", Looks.Suit(3, 0)); Model("heroes/citizen_c", "Citizen", "realistic", -8.7f, 4.1f, 140, "idle"); Model("creatures/brass_hound", "Brass hound", "mechanical", -1.6f, 2.6f, 170);
            Model("creatures/px_lancer", "Lancer", "pixel", 4.6f, 3, 200); Model("creatures/motte_pixel", "Motte", "pixel", 1.9f, -3.3f, 190); Model("creatures/px_brute", "Brute", "pixel", 11.6f, 8.2f, 205, up: 3);
            Model("vehicles/kestrel", "Kestrel", "technological", -10.6f, .2f, 128);
        }
        void Model(string model, string name, string style, float x, float z, float yaw, string clip = null, Func<string, Material> paint = null, float up = 0)
        {
            var t = Put(model, x, z, yaw, 1, up, paint); var m = t.GetComponent<NxModel>(); foreach (var c in t.GetComponentsInChildren<Collider>()) c.enabled = false; if (clip != null) { m.Own(); var g = Rig.On(m); g.Hang(m); g.Play(clip, 0); rigs.Add(g); }
            var b = Size(t.GetComponentsInChildren<Renderer>()); t.position += Vector3.up*(field.Ground.Height(t.position)+up-b.min.y); Guests.Add(new Guest { Name = name, Style = style, T = t, Height = b.size.y, Find = () => t.GetComponentsInChildren<Renderer>() });
        }
        void Update() { foreach (var g in rigs) if (g) g.Tick(Time.deltaTime); }

        // ---- picture languages
        /// <summary>
        /// B, painted: half the relief, nothing shines, metal is half metal, shadows carry a colour. The same bodies, the same light. A is what the game uses.
        /// </summary>
        public void Speak(bool painted, bool fired)
        {
            Painted = painted; Fired = fired; foreach (var k in built) if (k.Key) k.Key.sharedMaterials = k.Value; built.Clear();
            if (!volume) { volume = gameObject.AddComponent<Volume>(); volume.isGlobal = true; volume.priority = 60; profile = volume.profile = ScriptableObject.CreateInstance<VolumeProfile>(); var s = profile.Add<SplitToning>(); s.shadows.Override(new Color(.45f, .44f, .62f)); s.highlights.Override(new Color(.55f, .5f, .45f)); s.balance.Override(-12); }
            volume.weight = painted ? 1 : 0; if (!painted && !fired) return;
            foreach (var r in field.GetComponentsInChildren<Renderer>(true)) { if (r is ParticleSystemRenderer) continue; var a = r.sharedMaterials; bool any = false; var b = new Material[a.Length]; for (int i = 0; i < a.Length; i++) { b[i] = Turn(a[i]); any |= b[i] != a[i]; } if (!any) continue; built[r] = a; r.sharedMaterials = b; }
        }
        static readonly int surface = Shader.PropertyToID("_Surface"), detail = Shader.PropertyToID("_Detail");
        Material Turn(Material m)
        {
            if (!m || !m.HasProperty(surface)) return m; bool grid = m.shader == Kit.Sh("Pixel"); if (!Painted && !(Fired && grid)) return m; if (other.TryGetValue((m, Painted, Fired), out var x) && x) return x;
            if (Fired && grid) { x = new Material(Kit.Sh("Armor")) { name = m.name+"_fired" }; Color c = m.GetColor(Kit.ColorId), e = m.GetColor(Kit.EmissionId); bool eye = e.maxColorComponent > 5; Color.RGBToHSV(c, out float h, out float s, out float v); c = Color.HSVToRGB(h, s*.8f, Mathf.Clamp(v, .16f, .86f)); x.SetColor(Kit.ColorId, c); x.SetColor(Kit.EmissionId, eye ? e*.35f : Color.black); x.SetColor("_WearColor", Color.Lerp(c, new Color(.62f, .47f, .37f), .6f)); x.SetVector(surface, new Vector4(0, .62f, 0, 1)); x.SetVector(detail, new Vector4(.5f, .6f, 0, .4f)); x.SetVector("_Scroll", new Vector4(0, 0, 1, 0)); x.SetVector(Kit.StateId, new Vector4(1, 0, 0, 0)); }
            else x = new Material(m) { name = m.name+"_painted" };
            if (Painted) { var s = x.GetVector(surface); s.x *= .5f; s.y = Mathf.Lerp(.1f, .4f, s.y); s.z *= .45f; x.SetVector(surface, s); if (x.HasProperty(detail)) { var d = x.GetVector(detail); d.y *= .2f; x.SetVector(detail, d); } }
            own.Add(x); other[(m, Painted, Fired)] = x; return x;
        }
    }
}
