#if NEXUS_SIM
using System;
using UnityEngine;

namespace Nexus
{
    /// <summary>The simulation has no graphics card, so nothing is ever measured.</summary>
    public sealed class Meter : IDisposable
    {
        public float Value;
        public bool Known;
        public int Count;
        public Camera View;
        public static Meter Create() => null;
        public void Tick() { }
        public void Dispose() { }
    }
}
#else
using System;
using Unity.Collections;
using UnityEngine;
using UnityEngine.Experimental.Rendering;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.Universal;

namespace Nexus
{
    /// <summary>
    /// Measures how bright the picture is before grading: 40 x 24 cells, read back some frames later without waiting for the graphics card.
    /// Look opens or closes the lens by a small amount from it. Without support for reading back the value simply stays unknown.
    /// </summary>
    public sealed class Meter : ScriptableRenderPass, IDisposable
    {
        const int W = 40, H = 24, Every = 5;
        sealed class Data { public TextureHandle From; public Material M; }

        readonly Material mat;
        readonly RTHandle into;
        readonly RenderTexture texture;
        readonly float[] cells = new float[W*H];
        readonly Action<AsyncGPUReadbackRequest> done;
        int drawn = -1, asked = -1, skip;
        bool waiting;
        /// <summary>Middle of the picture as logarithm (base 2) of the brightness before exposure. Only valid when Known.</summary>
        public float Value;
        public bool Known;
        /// <summary>Counts results, so the reader can tell a new one from an old one.</summary>
        public int Count;
        /// <summary>The camera that is measured.</summary>
        public Camera View;

        public static Meter Create()
        {
            var shader = Resources.Load<Shader>("Shaders/Meter");
            if (!shader || !shader.isSupported || !SystemInfo.supportsAsyncGPUReadback || !SystemInfo.IsFormatSupported(GraphicsFormat.R16_SFloat, GraphicsFormatUsage.Render)) return null;
            return new Meter(shader);
        }

        Meter(Shader shader)
        {
            mat = new Material(shader) { name = "meter", hideFlags = HideFlags.HideAndDontSave };
            mat.SetVector("_Cells", new Vector4(1f/W, 1f/H, 0, 0));
            texture = new RenderTexture(W, H, 0, GraphicsFormat.R16_SFloat) { name = "meter", hideFlags = HideFlags.HideAndDontSave };
            texture.Create();
            into = RTHandles.Alloc(texture);
            renderPassEvent = RenderPassEvent.BeforeRenderingPostProcessing;
            requiresIntermediateTexture = true;
            done = Read;
            RenderPipelineManager.beginCameraRendering += Add;
        }

        public void Dispose()
        {
            RenderPipelineManager.beginCameraRendering -= Add;
            into?.Release();
            if (texture) UnityEngine.Object.Destroy(texture);
            if (mat) UnityEngine.Object.Destroy(mat);
        }

        void Add(ScriptableRenderContext context, Camera camera)
        {
            if (camera != View || waiting || --skip > 0) return;
            var d = camera.GetUniversalAdditionalCameraData();
            if (!d || !d.renderPostProcessing) return;
            skip = Every;
            d.scriptableRenderer.EnqueuePass(this);
        }

        public override void RecordRenderGraph(RenderGraph graph, ContextContainer frame)
        {
            var r = frame.Get<UniversalResourceData>();
            if (r.isActiveTargetBackBuffer || !r.activeColorTexture.IsValid()) return;
            using (var b = graph.AddRasterRenderPass<Data>("Nexus light meter", out var d))
            {
                d.From = r.activeColorTexture;
                d.M = mat;
                b.UseTexture(d.From);
                b.SetRenderAttachment(graph.ImportTexture(into), 0, AccessFlags.WriteAll);
                b.AllowPassCulling(false);
                b.SetRenderFunc((Data x, RasterGraphContext c) => Blitter.BlitTexture(c.cmd, x.From, new Vector4(1, 1, 0, 0), x.M, 0));
            }
            drawn = Time.frameCount;
        }

        /// <summary>Once per frame: fetches the picture of an earlier frame.</summary>
        public void Tick()
        {
            if (waiting || drawn < 0 || drawn == asked || drawn == Time.frameCount) return;
            asked = drawn;
            waiting = true;
            AsyncGPUReadback.Request(texture, 0, done);
        }

        void Read(AsyncGPUReadbackRequest r)
        {
            waiting = false;
            if (r.hasError) return;
            NativeArray<ushort> px = r.GetData<ushort>();
            int n = Mathf.Min(px.Length, cells.Length);
            for (int i = 0; i < n; i++) cells[i] = Mathf.HalfToFloat(px[i]);
            // Lamps, muzzle flashes and a black corner must not move the picture, so the ends are left out.
            Array.Sort(cells, 0, n);
            int a = n/5, b = n*17/20;
            float sum = 0;
            for (int i = a; i < b; i++) sum += cells[i];
            Value = sum/Mathf.Max(1, b-a);
            Known = !float.IsNaN(Value) && !float.IsInfinity(Value);
            Count++;
        }
    }
}
#endif
