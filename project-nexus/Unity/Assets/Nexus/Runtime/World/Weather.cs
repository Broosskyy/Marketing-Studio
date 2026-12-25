using System;
using System.IO;
using System.IO.Compression;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

namespace Nexus
{
    /// <summary>
    /// What falls and drifts through the air and what it does to the ground: rain with splashes and rings, leaves, pollen, fireflies, snow, mirrors in puddles, dry places under roofs.
    /// Look owns the state of the air (Look.Now) and calls Tick, the choice of the weather is in Climate.
    ///
    ///   Weather.Hold = true;     the weather no longer changes, for story scenes
    ///   Weather.Roofed           something is over the camera
    ///   Weather.Snow = 1;        snow instead of rain, for places and scenes that want it
    ///
    /// Cost on Ultra: at most five draws of one small mesh and 40 rays per frame while the map of the roofs is new.
    /// </summary>
    public sealed class Weather
    {
        public static bool Hold;
        public static float Snow;
        public static bool Roofed { get; private set; }
        /// <summary>Steps the wet ground looks for its mirror image on this level, for the tests.</summary>
        public static int MirrorSteps { get; private set; }
#if !NEXUS_SIM
        const int Rain = 0, Splash = 1, Leaf = 2, Dust = 3, Flake = 4, Fly = 5, Spark = 6, Kinds = 7;
        const int Many = 8192, Few = 1024, Side = 96;
        const float Cell = 1;
        static readonly int modeId = Shader.PropertyToID("_Mode"), boxId = Shader.PropertyToID("_Box"), wayId = Shader.PropertyToID("_Way"), slantId = Shader.PropertyToID("_Slant"), aId = Shader.PropertyToID("_TintA"), bId = Shader.PropertyToID("_TintB"), roofId = Shader.PropertyToID("_NxRoofAt"), stepsId = Shader.PropertyToID("_WetSteps");

        readonly Material drops, wet;
        readonly Mesh many, few, screen;
        readonly MaterialPropertyBlock block = new MaterialPropertyBlock();
        readonly Vector3[] ways = new Vector3[Kinds];
        readonly Texture2D roof;
        Texture2D drift;
        readonly float[] heights = new float[Side*Side];
        readonly Vector2Int[] known = new Vector2Int[Side*Side];
        readonly Vector2Int[] order = new Vector2Int[Side*Side];
        int again;
        bool changed;
        static readonly Color firefly = new Color(1.6f, 2.0f, .5f);

        Weather(Shader fall, Shader mirror)
        {
            drops = new Material(fall) { name = "weather" };
            wet = new Material(mirror) { name = "wet ground" };
            many = Quads(Many);
            few = Quads(Few);
            screen = new Mesh { name = "screen" };
            screen.SetVertices(new[] { new Vector3(-1, -1), new Vector3(-1, 1), new Vector3(1, 1), new Vector3(1, -1) });
            screen.SetTriangles(new[] { 0, 1, 2, 0, 2, 3 }, 0);
            roof = new Texture2D(Side, Side, TextureFormat.RFloat, false, true) { name = "roofs", filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Repeat };
            for (int i = 0; i < order.Length; i++) { order[i] = new Vector2Int(i%Side-Side/2, i/Side-Side/2); known[i] = new Vector2Int(int.MinValue, 0); heights[i] = -9999; }
            System.Array.Sort(order, (a, b) => a.sqrMagnitude.CompareTo(b.sqrMagnitude));
            roof.SetPixelData(heights, 0);
            roof.Apply(false);
            Shader.SetGlobalTexture("_NxRoof", roof);
            Shader.SetGlobalVector(roofId, Vector4.zero);
            Drifts();
        }

        /// <summary>Where petals and leaves gather in Meridian, computed by Tools/sky/drift.py from the trees and kerbs. Outside of it nothing lies on the ground.</summary>
        void Drifts()
        {
            Shader.SetGlobalVector("_NxDriftAt", Vector4.zero);
            var t = Resources.Load<TextAsset>("Data/meridian_drift");
            if (!t) { Kit.Lack("Data/meridian_drift"); return; }
            byte[] b = t.bytes;
            int n = BitConverter.ToInt32(b, 4);
            var raw = new byte[n*n*2];
            using (var s = new DeflateStream(new MemoryStream(b, 20, b.Length-20), CompressionMode.Decompress))
                for (int at = 0, got; at < raw.Length && (got = s.Read(raw, at, raw.Length-at)) > 0; at += got) { }
            drift = new Texture2D(n, n, TextureFormat.RG16, true, true) { name = "drifts", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Trilinear };
            drift.SetPixelData(raw, 0);
            drift.Apply(true, true);
            Shader.SetGlobalTexture("_NxDrift", drift);
            Shader.SetGlobalVector("_NxDriftAt", new Vector4(BitConverter.ToSingle(b, 8), BitConverter.ToSingle(b, 12), 1/BitConverter.ToSingle(b, 16), 1));
            Resources.UnloadAsset(t);
        }

        public static Weather Create()
        {
            Hold = Roofed = false;
            Snow = 0;
            Shader a = Resources.Load<Shader>("Shaders/Weather"), b = Resources.Load<Shader>("Shaders/Wet");
            if (a && b) return new Weather(a, b);
            Kit.Lack("shader Weather");
            return null;
        }
        public void Dispose()
        {
            foreach (var o in new Object[] { drops, wet, many, few, screen, roof, drift }) Object.Destroy(o);
            Shader.SetGlobalVector(roofId, Vector4.zero);
        }

        static Mesh Quads(int n)
        {
            var at = new Vector3[n*4];
            var index = new int[n*6];
            for (int i = 0; i < n; i++)
            {
                for (int k = 0; k < 4; k++) at[i*4+k] = new Vector3(k == 0 || k == 3 ? -1 : 1, k < 2 ? -1 : 1, i);
                int o = i*6, v = i*4;
                index[o] = v; index[o+1] = v+2; index[o+2] = v+1; index[o+3] = v; index[o+4] = v+3; index[o+5] = v+2;
            }
            var m = new Mesh { name = "drops "+n, indexFormat = IndexFormat.UInt32 };
            m.SetVertices(at);
            m.SetIndices(index, MeshTopology.Triangles, 0, false);
            m.bounds = new Bounds(Vector3.zero, Vector3.one*200);
            m.UploadMeshData(true);
            return m;
        }

        /// <summary>Called by Look after the air of this frame is known.</summary>
        public void Tick(float dt, Vector3 cam, in Air air, float night, bool off)
        {
            var p = Profiles.Now;
            MirrorSteps = p.Mirror;
            if (off) { Shader.SetGlobalVector(roofId, Vector4.zero); Shader.SetGlobalVector("_NxLeafA", Vector4.zero); Roofed = false; return; }
            var place = Climate.Now;
            float amount = Mathf.Min(1.6f, Fx.Density), rain = air.Rain*(1-Snow), snow = Mathf.Max(Snow*Mathf.Max(air.Rain, .5f), 0)*(Snow > 0 ? 1 : 0), wind = (.25f+air.Wind)*place.Wind;
            bool sky = air.Rain > .01f || air.Wet > .02f || Snow > 0;
            bool litter = place.Leaves > .01f && p.Surfaces >= 60;
            Roofs(cam, sky ? p.Tier == 0 ? 16 : 40 : litter ? 24 : 0, sky || litter);
            Vector4 one = place.Leaf, two = place.Leaf2;
            one.w = litter ? place.Leaves : 0;
            Shader.SetGlobalVector("_NxLeafA", one);
            Shader.SetGlobalVector("_NxLeafB", two);
            var blow = new Vector3(.89f, 0, .45f)*wind;
            if (rain > .01f)
            {
                Move(Rain, dt, blow*6+Vector3.down*24);
                Draw(many, Rain, rain*amount*.62f, .0065f, new Vector3(34, 22, 34), 5, blow*6+Vector3.down*24, Color.white, Color.white, cam);
                if (p.Tier > 0) Draw(few, Splash, rain*amount*.8f, .055f, new Vector3(26, 20, 26), 0, Vector3.up, Color.white, Color.white, cam);
            }
            if (snow > .01f)
            {
                Move(Flake, dt, blow*2.2f+Vector3.down*1.4f);
                Draw(many, Flake, snow*amount*.5f, .022f, new Vector3(36, 20, 36), 3, Vector3.up, Color.white, Color.white, cam);
            }
            float dry = 1-Mathf.Clamp01(air.Rain*2);
            float leaves = place.Leaves*dry*Mathf.Lerp(.35f, 1, air.Wind*2)*amount*.5f;
            if (leaves > .004f)
            {
                Move(Leaf, dt, blow*2.6f+Vector3.down*.55f);
                Draw(few, Leaf, leaves, .055f, new Vector3(38, 14, 38), 2, Vector3.up, place.Leaf, place.Leaf2, cam);
            }
            float dust = place.Pollen*dry*(1-night*.6f)*amount*.9f;
            if (dust > .01f && p.Tier > 0)
            {
                Move(Dust, dt, blow*.8f+Vector3.up*.05f);
                Draw(few, Dust, dust, .012f, new Vector3(20, 8, 20), 0, Vector3.up, new Color(1, .93f, .72f), Color.black, cam);
            }
            // Fireflies stand over the open land on dry warm nights.
            bool land = Climate.Mood.Length > 0 || cam.z > 238;
            float flies = land ? dry*Mathf.InverseLerp(.7f, 1, night)*.10f*amount : 0;
            if (flies > .004f)
            {
                Move(Fly, dt, blow*.25f);
                Draw(few, Fly, flies, .022f, new Vector3(44, 4.5f, 44), -.4f, Vector3.up, Color.black, firefly, cam);
            }
            // Around the gates sparks of the other side climb into the air, by day and by night.
            float near = place.Spark.w > 0 ? Mathf.Clamp01(1.6f-Vector3.Distance(cam, place.Spark)/place.Spark.w)*amount*.55f : 0;
            if (near > .01f)
            {
                Move(Spark, dt, blow*.4f+Vector3.up*.7f);
                Draw(few, Spark, near, .024f, new Vector3(46, 16, 46), 5, Vector3.up, Color.black, place.WhirlColour*3.2f, cam);
            }
            if (air.Wet < .04f || p.Mirror == 0) return;
            wet.SetVector(stepsId, new Vector4(p.Mirror, 60, 0, 0));
            Graphics.RenderMesh(new RenderParams(wet) { layer = 1, worldBounds = new Bounds(cam, Vector3.one*4000), shadowCastingMode = ShadowCastingMode.Off }, screen, 0, Matrix4x4.identity);
        }

        void Move(int kind, float dt, Vector3 speed)
        {
            // Rain falls at three speeds in the shader (.85, 1, 1.15). After twenty boxes all of them have come around.
            ways[kind] += speed*dt;
        }

        void Draw(Mesh mesh, int kind, float share, float size, Vector3 box, float lift, Vector3 slant, Color a, Color b, Vector3 cam)
        {
            var w = ways[kind];
            block.SetVector(modeId, new Vector4(kind, Mathf.Min(1, share), size, 0));
            block.SetVector(boxId, new Vector4(box.x, box.y, box.z, lift));
            block.SetVector(wayId, new Vector3(Mathf.Repeat(w.x, box.x*20), Mathf.Repeat(w.y, box.y*20), Mathf.Repeat(w.z, box.z*20)));
            block.SetVector(slantId, slant);
            block.SetVector(aId, a);
            block.SetVector(bId, b);
            Graphics.RenderMesh(new RenderParams(drops) { matProps = block, layer = 1, worldBounds = new Bounds(cam, Vector3.one*120), shadowCastingMode = ShadowCastingMode.Off }, mesh, 0, Matrix4x4.identity);
        }

        /// <summary>Height of whatever lies on top, one ray per metre around the camera, the closest first. Rain stops there and the ground below stays dry.</summary>
        void Roofs(Vector3 cam, int budget, bool on)
        {
            Shader.SetGlobalVector(roofId, on ? new Vector4(Cell, Side, 1, 0) : Vector4.zero);
            Shader.SetGlobalVector("_NxRoofEye", cam);
            if (!on) { Roofed = false; return; }
            int cx = Mathf.FloorToInt(cam.x/Cell), cz = Mathf.FloorToInt(cam.z/Cell);
            for (int i = 0; i < order.Length && budget > 0; i++)
            {
                int x = cx+order[i].x, z = cz+order[i].y, k = Wrap(x)+Wrap(z)*Side;
                if (known[k].x == x && known[k].y == z) continue;
                Look(x, z, k, cam.y);
                budget--;
            }
            // Houses may have come since: when nothing is new, old places are asked again one by one.
            for (; budget > 36; budget--)
            {
                var o = order[again = (again+1)%order.Length];
                int x = cx+o.x, z = cz+o.y;
                Look(x, z, Wrap(x)+Wrap(z)*Side, cam.y);
            }
            Roofed = heights[Wrap(cx)+Wrap(cz)*Side] > cam.y;
            if (!changed) return;
            changed = false;
            roof.SetPixelData(heights, 0);
            roof.Apply(false);
        }
        static int Wrap(int v) => ((v%Side)+Side)%Side;
        void Look(int x, int z, int k, float y)
        {
            known[k] = new Vector2Int(x, z);
            float h = Physics.Raycast(new Vector3((x+.5f)*Cell, y+90, (z+.5f)*Cell), Vector3.down, out var hit, 220, L.Sight, QueryTriggerInteraction.Ignore) ? hit.point.y : World.Water;
            if (Mathf.Abs(heights[k]-h) < .01f) return;
            heights[k] = h;
            changed = true;
        }
#endif
    }
}
