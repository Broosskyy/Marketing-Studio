using UnityEngine;
using UnityEngine.Rendering;

namespace Nexus
{
    /// <summary>
    /// The clouds as a picture of the dome, made strip by strip over some seconds and faded into the last one, so towers of cloud with light and shadow cost about 0.2 ms per frame.
    /// Between two pictures the sky shader moves them with the wind and the camera. Look owns one and calls Tick.
    /// </summary>
    public sealed class Clouds
    {
#if !NEXUS_SIM
        static readonly int sizeId = Shader.PropertyToID("_DomeSize"), shiftId = Shader.PropertyToID("_DomeShift"), fadeId = Shader.PropertyToID("_NxDome"), wayAId = Shader.PropertyToID("_NxDomeA"), wayBId = Shader.PropertyToID("_NxDomeB"), atId = Shader.PropertyToID("_DomeAt");
        readonly RenderTexture[] maps = new RenderTexture[3];
        readonly Vector2[] made = new Vector2[3], from = new Vector2[3];
        readonly Material material;
        readonly CommandBuffer cb = new CommandBuffer { name = "clouds" };
        readonly Texture3D noise;
        int old, now = 1, next = 2, strip = -1, strips, hurry, width, steps;
        float fade = 1, size;
        Vector2 way;
        bool ready;

        Clouds(Material m, Texture3D t) { material = m; noise = t; }

        public static Clouds Create()
        {
            var data = Resources.Load<TextAsset>("Data/clouds");
            var sh = Resources.Load<Shader>("Shaders/Clouds");
            if (!data || !sh || !SystemInfo.supports3DTextures) { if (!data || !sh) Kit.Lack("clouds"); return null; }
            const int n = 64;
            var t = new Texture3D(n, n, n, TextureFormat.RG16, false) { name = "cloud noise", wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Bilinear };
            t.SetPixelData(data.bytes, 0);
            t.Apply(false, true);
            Resources.UnloadAsset(data);
            Shader.SetGlobalTexture("_NxCloudVol", t);
            return new Clouds(new Material(sh), t);
        }

        void Build(int w)
        {
            Free();
            width = w;
            for (int i = 0; i < 3; i++)
            {
                maps[i] = new RenderTexture(w, w/4, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear) { name = "dome "+i, filterMode = FilterMode.Bilinear, wrapModeU = TextureWrapMode.Repeat, wrapModeV = TextureWrapMode.Clamp };
                maps[i].Create();
            }
            ready = false;
            strip = -1;
        }
        void Free() { foreach (var m in maps) if (m) { m.Release(); Object.Destroy(m); } }
        public void Dispose() { Free(); cb.Release(); Object.Destroy(material); Object.Destroy(noise); }

        /// <summary>The sky jumped to another hour, weather or place: the next picture is made in eight frames and shown at once.</summary>
        public void Hurry() { hurry = 2; strip = -1; }
        /// <summary>The clouds in the sky belong to the light of this moment. Pictures of a test wait for it.</summary>
        public bool Ready => ready && hurry == 0;

        /// <summary>Drift of the pattern in repeats, not wrapped; metres until it repeats; height of the towers.</summary>
        public void Tick(float dt, Vector3 eye, Vector2 drift, float metres, float tower)
        {
            var p = Profiles.Now;
            if (width != p.Clouds) Build(p.Clouds);
            steps = p.Clouds > 2048 ? 64 : p.Clouds == 2048 ? 48 : 36;
            for (int i = 0; i < 3; i++) if (!maps[i].IsCreated()) { Build(p.Clouds); break; }   // the graphics card was lost or changed
            way = drift;
            if (size != metres) { size = metres; hurry = 2; strip = -1; }
            bool fast = hurry > 0 || !ready;
            if (strip < 0)
            {
                if (fade < 1 && !fast) { Fade(dt); return; }
                strip = 0;
                strips = fast ? 8 : 60*width/1024;
                made[next] = way;
                from[next] = new Vector2(eye.x, eye.z);
            }
            // A strip is a few columns of the picture.
            int x0 = width*strip/strips, x1 = width*(strip+1)/strips;
            material.SetVector(sizeId, new Vector4(width, width/4, steps, 620*tower));
            material.SetVector(shiftId, new Vector4(Mathf.Repeat(made[next].x, 4), Mathf.Repeat(made[next].y, 4), 1/size, 0));
            material.SetVector(atId, from[next]);
            cb.Clear();
            cb.SetRenderTarget(maps[next], strip == 0 ? RenderBufferLoadAction.DontCare : RenderBufferLoadAction.Load, RenderBufferStoreAction.Store);
            cb.EnableScissorRect(new Rect(x0, 0, x1-x0, width/4));
            cb.DrawProcedural(Matrix4x4.identity, material, 0, MeshTopology.Triangles, 3);
            cb.DisableScissorRect();
            Graphics.ExecuteCommandBuffer(cb);
            if (++strip >= strips)
            {
                strip = -1;
                int free = old;
                old = now;
                now = next;
                next = free;
                fade = fast ? 1 : 0;
                if (fast) { ready = true; hurry = Mathf.Max(0, hurry-1); }
            }
            Fade(dt);
        }

        void Fade(float dt)
        {
            fade = Mathf.Min(1, fade+dt/1.5f);
            Shader.SetGlobalTexture("_NxDomeOld", maps[old]);
            Shader.SetGlobalTexture("_NxDomeNew", maps[now]);
            Shader.SetGlobalVector(fadeId, new Vector4(ready ? 1 : 0, fade, 0, 0));
            Vector2 a = (way-made[old])*size-from[old], b = (way-made[now])*size-from[now];
            Shader.SetGlobalVector(wayAId, a);
            Shader.SetGlobalVector(wayBId, b);
        }
#endif
    }
}
