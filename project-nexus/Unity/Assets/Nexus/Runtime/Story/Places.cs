using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Positions of the campaign. An anchor of the world always wins; the table holds the same positions for a build without the new districts,
    /// where <see cref="Backdrop"/> puts simple ground and buildings at those coordinates so that every chapter stays playable.
    /// </summary>
    public static class Places
    {
        static readonly Dictionary<string, Vector4> table = new Dictionary<string, Vector4>
        {
            ["customs_gate"] = new Vector4(-150, .12f, -312.4f, 180), ["customs_yard"] = new Vector4(-150, .12f, -338, 180), ["customs_exit"] = new Vector4(-208, .12f, -357, 270),
            ["customs_door"] = new Vector4(-153, .12f, -361.4f, 180), ["customs_office"] = new Vector4(-162, 5.12f, -379.5f, 0), ["customs_vault"] = new Vector4(-137.5f, .22f, -380, 0), ["customs_roof"] = new Vector4(-154, 9.92f, -372, 0),
            ["customs_worker_1"] = new Vector4(-135.2f, .22f, -382.6f, 270), ["customs_worker_2"] = new Vector4(-186, .12f, -380, 45), ["customs_worker_3"] = new Vector4(-110, .12f, -382, 315),
            ["customs_post_1"] = new Vector4(-158, .12f, -318, 0), ["customs_post_2"] = new Vector4(-142, .12f, -318, 0), ["customs_post_3"] = new Vector4(-184, .12f, -326, 20), ["customs_post_4"] = new Vector4(-116, .12f, -326, 340),
            ["customs_post_5"] = new Vector4(-172, .12f, -342, 0), ["customs_post_6"] = new Vector4(-128, .12f, -344, 0), ["customs_post_7"] = new Vector4(-150, .12f, -352, 0), ["customs_post_8"] = new Vector4(-190, .12f, -362, 60),
            ["customs_post_9"] = new Vector4(-110, .12f, -362, 300), ["customs_post_10"] = new Vector4(-164, .12f, -358, 0),
            ["rook_post"] = new Vector4(13, .12f, -292, 300), ["harbour_center"] = new Vector4(123, .12f, -349, 0), ["oldtown_center"] = new Vector4(-379, 18.12f, 112, 90),
            ["undercroft_door"] = new Vector4(-418, 5.13f, 31.6f, 180), ["undercroft_origin"] = new Vector4(-3000, 0, 0, 0), ["undercroft_start"] = new Vector4(-3003, 1, -46, 0),
            ["undercroft_valve_1"] = new Vector4(-3029, 1, -12, 270), ["undercroft_valve_2"] = new Vector4(-2971, 1, 2, 90), ["undercroft_valve_3"] = new Vector4(-3029, 4, 24, 270),
            ["undercroft_mirror_1"] = new Vector4(-3014, 1, -22, 45), ["undercroft_mirror_2"] = new Vector4(-2986, 1, -8, 315), ["undercroft_mirror_3"] = new Vector4(-3014, 1, 8, 135), ["undercroft_mirror_4"] = new Vector4(-2986, 4, 24, 225),
            ["undercroft_engine"] = new Vector4(-3000, 1, 27, 0), ["undercroft_exit"] = new Vector4(-3000, 4, 47, 180),
            ["blocks_center"] = new Vector4(-310, 2.72f, 93, 0), ["blocks_civ_1"] = new Vector4(-322, 2.72f, 74, 60), ["blocks_civ_2"] = new Vector4(-298, 2.72f, 76, 300), ["blocks_civ_3"] = new Vector4(-322, 2.72f, 112, 120),
            ["blocks_civ_4"] = new Vector4(-298, 2.72f, 108, 240), ["blocks_civ_5"] = new Vector4(-310, 2.72f, 114, 180), ["blocks_safe"] = new Vector4(-289.5f, 2.1f, 86, 270),
            ["post_door"] = new Vector4(-393.2f, 18.12f, 112, 270), ["post_roof"] = new Vector4(-415, 38.12f, 112, 90),
            ["chase_start"] = new Vector4(150, 0, -54, 180),
            // Places of this area. The world may take them over by giving an anchor the same name.
            ["ch2_scanner"] = new Vector4(170, .2f, -40.5f, 0), ["ch2_locker"] = new Vector4(179, .2f, -42, 270), ["ch3_start"] = new Vector4(-150, .12f, -309, 180),
            ["sq1_nela"] = new Vector4(59, .1f, -219, 200), ["sq1_box"] = new Vector4(63.5f, .1f, -209, 0), ["sq1_boy"] = new Vector4(-86, .1f, 43, 270), ["sq1_pile"] = new Vector4(-44, .1f, 88, 200), ["sq1_ledge"] = new Vector4(-59, .1f, -215, 0), ["sq1_nest"] = new Vector4(-8, 160, 138, 180),
            ["sq2_basri"] = new Vector4(-43, .1f, -226, 20), ["sq2_door_1"] = new Vector4(-112, .1f, -209, 0), ["sq2_door_2"] = new Vector4(-75, .1f, 100, 90), ["sq2_door_3"] = new Vector4(100, .1f, 92, 180),
            ["sq3_wim"] = new Vector4(-88, .2f, 50, 90), ["sq4_nine"] = new Vector4(148, .1f, -72, 90), ["teo_spot"] = new Vector4(166, .1f, -28, 200), ["docker_spot"] = new Vector4(20, .1f, -222, 200), ["vane_spot"] = new Vector4(-88, .1f, -209, 0),
        };
        public static bool Known(string name) => World.Has(name) || table.ContainsKey(name);
        /// <summary>Position of a place, on the ground where there is any.</summary>
        public static Vector3 Spot(string name)
        {
            if (World.Has(name)) return World.On(name);
            if (!table.TryGetValue(name, out var v))
            {
                Debug.LogError("Nexus: unknown place "+name);
                return World.On("plaza_center");
            }
            if (Backdrop.Needed(name)) Backdrop.Raise();
            Vector3 p = v;
            return Kit.Ground(p, out var h, 1.4f, 3) ? h.point : p;
        }
        public static float Yaw(string name) => World.Has(name) ? World.Yaw(name) : table.TryGetValue(name, out var v) ? v.w : 0;

        /// <summary>The closest spot around a point where someone can stand.</summary>
        public static Vector3 Free(Vector3 p, float reach = 8, float head = 1.9f)
        {
            for (float r = 0; r <= reach; r += 1)
                for (int i = 0; i < (r < .5f ? 1 : 10); i++)
                {
                    Vector3 q = p+Quaternion.Euler(0, i*36+r*17, 0)*Vector3.forward*r;
                    if (!Kit.Ground(q, out var h, 1.6f, 4) || h.normal.y < .8f) continue;
                    if (!Physics.CheckCapsule(h.point+Vector3.up*.65f, h.point+Vector3.up*(head-.4f), .42f, L.Sight, QueryTriggerInteraction.Ignore)) return h.point;
                }
            return p;
        }

        /// <summary>Closed route of the car chase.</summary>
        public static World.PathDef Chase => World.Path("chase") ?? World.Path("race_loop");
    }

    /// <summary>Boxes with textures that keep their scale.</summary>
    public static class Build
    {
        static readonly Dictionary<Vector4, Mesh> meshes = new Dictionary<Vector4, Mesh>();
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() => meshes.Clear();

        public static Transform Box(Transform parent, string name, Vector3 center, Vector3 size, string material, bool solid = true) => Box(parent, name, center, size, Kit.Mat(material), solid);
        public static Transform Box(Transform parent, string name, Vector3 center, Vector3 size, Material material, bool solid = true)
        {
            var t = Kit.Child(parent, name);
            t.position = center;
            t.gameObject.AddComponent<MeshFilter>().sharedMesh = Mesh(size);
            t.gameObject.AddComponent<MeshRenderer>().sharedMaterial = material;
            if (solid) t.gameObject.AddComponent<BoxCollider>().size = size;
            return t;
        }

        /// <summary>A box mesh whose texture coordinates are metres.</summary>
        static Mesh Mesh(Vector3 s)
        {
            Vector4 key = s;
            if (meshes.TryGetValue(key, out var old) && old) return old;
            var v = new List<Vector3>();
            var n = new List<Vector3>();
            var uv = new List<Vector2>();
            var tri = new List<int>();
            var col = new List<Color32>();
            Vector3 h = s*.5f;
            void Face(Vector3 normal, Vector3 right, Vector3 up)
            {
                float w = Mathf.Abs(Vector3.Dot(h, right)), t = Mathf.Abs(Vector3.Dot(h, up)), d = Mathf.Abs(Vector3.Dot(h, normal));
                int i = v.Count;
                foreach (var c in new[] { new Vector2(-1, -1), new Vector2(-1, 1), new Vector2(1, 1), new Vector2(1, -1) })
                {
                    v.Add(normal*d+right*w*c.x+up*t*c.y);
                    n.Add(normal);
                    uv.Add(new Vector2(w*c.x, t*c.y));
                    col.Add(new Color32(255, 255, 255, 255));
                }
                tri.AddRange(new[] { i, i+1, i+2, i, i+2, i+3 });
            }
            Face(Vector3.up, Vector3.right, Vector3.forward);
            Face(Vector3.down, Vector3.right, Vector3.back);
            Face(Vector3.back, Vector3.right, Vector3.up);
            Face(Vector3.forward, Vector3.left, Vector3.up);
            Face(Vector3.left, Vector3.back, Vector3.up);
            Face(Vector3.right, Vector3.forward, Vector3.up);
            var m = new Mesh { name = "box" };
            m.vertices = v.ToArray();
            m.normals = n.ToArray();
            m.uv = uv.ToArray();
            m.colors32 = col.ToArray();
            m.SetTriangles(tri, 0);
            m.RecalculateTangents();
            m.RecalculateBounds();
            meshes[key] = m;
            return m;
        }
    }

    /// <summary>Stand-in ground and buildings for the new districts. Only used when the layout has no anchors for them.</summary>
    public static class Backdrop
    {
        static Transform root;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() => root = null;
        static readonly string[] own = { "customs", "undercroft", "blocks", "post", "rook", "harbour_center", "oldtown", "ch3" };
        public static bool Needed(string anchor)
        {
            if (World.Has("customs_gate")) return false;
            foreach (var s in own) if (anchor.StartsWith(s)) return true;
            return false;
        }

        public static void Raise()
        {
            if (root) return;
            root = new GameObject("Backdrop").transform;
            root.SetParent(World.I.transform, false);
            // customs yard with the house, open towards the gate
            Slab(-205, -395, -100, -300, .12f, "asphalt");
            Slab(-215, -362, -205, -350, .12f, "asphalt");
            Wall(-205, -300, -160, -300, 3, "limestone_dark");
            Wall(-140, -300, -100, -300, 3, "limestone_dark");
            Wall(-100, -395, -100, -300, 3, "limestone_dark");
            Wall(-205, -395, -100, -395, 3, "limestone_dark");
            Wall(-205, -346, -205, -300, 3, "limestone_dark");
            Wall(-205, -395, -205, -366, 3, "limestone_dark");
            House();
            // bridge from the harbour road
            Slab(-156, -300, -144, -240, .12f, "asphalt");
            Slab(0, -310, 30, -280, .12f, "paving");
            Slab(100, -365, 140, -335, .12f, "paving");
            // old town: the block street, the post office and the cistern house
            Slab(-345, 55, -275, 130, 2.72f, "paving");
            for (int i = 0; i < 4; i++)
            {
                Slab(-338, 60+i*17, -326, 74+i*17, 12+i%2*2, i%2 == 0 ? "plaster_ochre" : "plaster_rose");
                if (i != 1) Slab(-294, 60+i*17, -282, 74+i*17, 11+i%3*2, i%2 == 0 ? "plaster_white" : "plaster_ochre");
            }
            Slab(-395, 84, -345, 140, 18.12f, "paving");
            Slab(-435, 90, -395, 134, 38.12f, "limestone");
            Slab(-430, 10, -406, 40, 5.13f, "paving");
            Kit.Spawn("city/portal_gate", new Vector3(-418, 5.13f, 27), Quaternion.Euler(0, 180, 0), root);
            Cistern();
        }
        /// <summary>Solid ground between two corners, from far below up to the given height.</summary>
        static void Slab(float x0, float z0, float x1, float z1, float top, string mat) => Build.Box(root, "slab", new Vector3((x0+x1)/2, top/2-4, (z0+z1)/2), new Vector3(x1-x0, top+8, z1-z0), mat);
        static void Wall(float x0, float z0, float x1, float z1, float h, string mat) => Build.Box(root, "wall", new Vector3((x0+x1)/2, h/2, (z0+z1)/2), new Vector3(Mathf.Max(.5f, Mathf.Abs(x1-x0)), h, Mathf.Max(.5f, Mathf.Abs(z1-z0))), mat);
        static void Part(float x0, float y0, float z0, float x1, float y1, float z1, string mat) => Build.Box(root, "part", new Vector3((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), new Vector3(x1-x0, y1-y0, z1-z0), mat);

        static void House()
        {
            // 36 by 22 metres, two floors, door in the front wall, open stairs at the east side
            Part(-168, 0, -385, -132, .22f, -363, "wood");
            Part(-168, 0, -363.4f, -154.6f, 10, -363, "limestone");
            Part(-151.4f, 0, -363.4f, -132, 10, -363, "limestone");
            Part(-154.6f, 3.2f, -363.4f, -151.4f, 10, -363, "limestone");
            Part(-168.4f, 0, -385, -168, 10, -363, "limestone");
            Part(-132, 0, -385, -131.6f, 10, -363, "limestone");
            Part(-168, 0, -385.4f, -132, 10, -385, "limestone");
            Part(-168, 4.8f, -385, -139.8f, 5.12f, -363, "wood");
            Part(-139.8f, 4.8f, -385, -132, 5.12f, -374, "wood");
            Part(-168, 9.6f, -385, -132, 9.92f, -363, "paving");
            for (int i = 0; i < 16; i++) Part(-137.5f, i*.31f, -364.2f-i*.58f, -133, .53f+i*.31f, -363.6f-i*.58f, "limestone");
        }

        // the same footprint as the finished cistern of the world area
        static readonly Vector4[] walks =
        {
            new Vector4(-5, -54, 5, -36), new Vector4(-34, -27, 34, -17), new Vector4(-34, -17, -24, 14), new Vector4(24, -17, 34, 14), new Vector4(-20, -17, -9, 14), new Vector4(9, -17, 20, 2), new Vector4(-12, 15, 12, 36),
        };
        static readonly Vector4[] high = { new Vector4(-35, 17, -20, 31), new Vector4(9.5f, 15.5f, 20, 31), new Vector4(-9, 41, 9, 56) };
        static void Cistern()
        {
            Vector3 o = table0;
            void Block(Vector4 r, float y0, float y1, string mat) => Build.Box(root, "walk", o+new Vector3((r.x+r.z)/2, (y0+y1)/2, (r.y+r.w)/2), new Vector3(r.z-r.x, y1-y0, r.w-r.y), mat);
            Block(new Vector4(-40, -58, 40, 58), -3.4f, -3, "concrete_dark");
            Block(new Vector4(-40, -58, 40, 58), 22, 23, "concrete_dark");
            foreach (var w in walks) Block(w, -3, 1, "limestone");
            foreach (var w in high) Block(w, -3, 4, "limestone");
            Block(new Vector4(-41, -58, -40, 58), -3, 22, "limestone_dark");
            Block(new Vector4(40, -58, 41, 58), -3, 22, "limestone_dark");
            Block(new Vector4(-40, -59, 40, -58), -3, 22, "limestone_dark");
            Block(new Vector4(-40, 58, 40, 59), -3, 22, "limestone_dark");
            // stairs: at the left, from the engine to the right, from the engine to the exit
            for (int i = 0; i < 12; i++)
            {
                float y = 1+(i+1)*.25f, k = i/12f, n = (i+1)/12f;
                Block(new Vector4(-29, 11.4f+5.6f*k, -25, 11.4f+5.6f*n), 1, y, "limestone");
                Block(new Vector4(5+4.5f*k, 26.3f, 5+4.5f*n, 29.7f), 1, y, "limestone");
                Block(new Vector4(-2, 35.8f+5.4f*k, 2, 35.8f+5.4f*n), 0, y, "limestone");
            }
            for (int x = -2; x <= 2; x++)
                for (int z = -3; z <= 3; z++)
                {
                    if (x == 0 && (z == 1 || z == 2)) continue;
                    Build.Box(root, "column", o+new Vector3(x*13.333f, 9.5f, z*14.5f), new Vector3(1.8f, 25, 1.8f), "limestone");
                }
        }
        static readonly Vector3 table0 = new Vector3(-3000, 0, 0);
    }
}
