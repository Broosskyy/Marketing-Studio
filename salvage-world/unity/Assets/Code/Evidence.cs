using System;
using System.Collections;
using System.IO;
using UnityEngine;

namespace Kranich
{
    public sealed partial class Harbour
    {
        string frameText="…";
        float elapsed;
        int frames,readyMs;
        void RecordFrame()
        {
            frames++;
            elapsed+=Time.unscaledDeltaTime;
            if(elapsed<1) return;
            frameText=$"{frames/elapsed:0} FPS     {elapsed*1000/frames:0.0} ms";
            elapsed=0; frames=0;
        }
        void BeginEvidence()
        {
            readyMs=(int)(Time.realtimeSinceStartupAsDouble*1000);
#if UNITY_STANDALONE || UNITY_EDITOR
            var args=Environment.GetCommandLineArgs();
            int i=Array.IndexOf(args,"-bayReport");
            if(i<0||i+1>=args.Length) return;
            int q=Array.IndexOf(args,"-bayProfile");
            if(q>=0 && q+1<args.Length && int.TryParse(args[q+1],out int value)) Quality(value);
            StartCoroutine(Capture(args[i+1]));
#endif
        }
        [Serializable] sealed class Report
        {
            public string device,gpu,engine,profile;
            public int width,height,setupMs,frames;
            public double fps,meanMs,p99Ms,low1,unityReservedMiB;
        }
        IEnumerator Capture(string dir)
        {
            Directory.CreateDirectory(dir);
            yield return new WaitForEndOfFrame();
            ScreenCapture.CaptureScreenshot(Path.Combine(dir,"menu.png"));
            yield return new WaitForSeconds(.5f);
            Open(Page.Play);
            yield return new WaitForSeconds(1);
            ScreenCapture.CaptureScreenshot(Path.Combine(dir,"wharf.png"));
            yield return new WaitForSeconds(5);
            var samples=new System.Collections.Generic.List<double>();
            double total=0;
            while(total<30) {
                yield return null;
                if(page!=Page.Play) yield break;
                double t=Time.unscaledDeltaTime;
                samples.Add(t); total+=t;
            }
            samples.Sort();
            int n=samples.Count,k=(int)Math.Ceiling(n*.01);
            double slow=0;
            for(int i=n-k;i<n;i++) slow+=samples[i];
            var r=new Report {
                device=SystemInfo.processorType,gpu=SystemInfo.graphicsDeviceName,engine=Application.unityVersion,
                profile=profiles[quality],width=Screen.width,height=Screen.height,setupMs=readyMs,frames=n,
                fps=n/total,meanMs=1000*total/n,p99Ms=1000*samples[(int)Math.Ceiling(.99*n)-1],
                low1=k/slow,unityReservedMiB=UnityEngine.Profiling.Profiler.GetTotalReservedMemoryLong()/1048576d
            };
            File.WriteAllText(Path.Combine(dir,"wharf.json"),JsonUtility.ToJson(r,true));
        }
    }
}
