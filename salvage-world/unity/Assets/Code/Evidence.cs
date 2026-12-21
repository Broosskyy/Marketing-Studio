using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace Kranich
{
    public sealed partial class Harbour
    {
        string frameText="…";
        float elapsed;
        int frames,readyMs;
        bool benchmark,smoke=false;
        readonly List<Rigidbody> loadsForTest=new List<Rigidbody>();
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
#if UNITY_STANDALONE && !UNITY_EDITOR
            var args=Environment.GetCommandLineArgs();
            if(Array.IndexOf(args,"-baySmoke")>=0) {
                Open(Page.Play);
                smoke=true;
                return;
            }
            int i=Array.IndexOf(args,"-bayReport");
            if(i<0||i+1>=args.Length) return;
            int q=Array.IndexOf(args,"-bayProfile");
            if(q>=0 && q+1<args.Length && int.TryParse(args[q+1],out int value)) Quality(value);
            string scenario="wharf";
            int size=0;
            int j=Array.IndexOf(args,"-bayLoad");
            if(j>=0) {
                if(j+2>=args.Length || !int.TryParse(args[j+2],out size) ||
                   (size!=10 && size!=50 && size!=100) || (args[j+1]!="bots" && args[j+1]!="physics")) {
                    Application.Quit(2); return;
                }
                scenario=args[j+1];
            }
            StartCoroutine(Capture(args[i+1],scenario,size));
#endif
        }
        // Exercise the regular controls, CharacterController and trigger distances.
        // No teleport or inventory mutation by the test.
        int route;
        void FollowRoute()
        {
            if(clock>35) {
                Debug.LogError($"FAIL route {route} at {pilot.Pos} / {run.Credits} Cr");
                Application.Quit(1);return;
            }
            Vector3 p=pilot.Pos;
            Vector3 dest=route==0?Bay.Point(-1.48f,4):route==1?bay.Dock:bay.Shop;
            Vector3 delta=dest-p; delta.y=0;
            pad.Look=Vector2.zero;
            pad.Move=Vector2.ClampMagnitude(new Vector2(delta.x,delta.z)*1.6f,1);
            if(delta.magnitude<.8f) {
                pad.Move=Vector2.zero;
                pad.Pick=pad.Use=true;
            }
            if(route==0 && run.Pack.Count==1) route=1;
            if(route==1 && run.Runs==1) route=2;
            if(route==2 && page==Page.Shop) {pad.Next=true; pad.Accept=true; route=3;}
            if(route==3 && run.Credits==14 && !run.Loaded && run.Value==0) {
                Debug.Log("PASS pickup / extract / trade");
                Application.Quit(0);
            }
        }
        static Vector3 GridPoint(int i)=>new Vector3((i%10-4.5f)*1.32f,.82f,18+i/10*1.57f);
        void SetLoad(string scenario,int count)
        {
            benchmark=true;
            foreach(var u in units) {u.Body.gameObject.SetActive(false);Destroy(u.Body.gameObject);}
            units.Clear();
            cargo.gameObject.SetActive(false);
            pilot.Reset(new Vector3(0,.05f,12));
            pilot.Rig.gameObject.SetActive(false);
            lens.transform.SetPositionAndRotation(new Vector3(0,6.65f,3),Quaternion.Euler(.25f*Mathf.Rad2Deg,0,0));
            lens.fieldOfView=62;
            for(int i=0;i<count;i++) {
                var point=GridPoint(i);
                if(scenario=="bots") { AddUnit(point,i%2==1,false); continue; }
                var box=art.Put("Heart",point-Vector3.up*.39f,container);
                Atelier.Block(box,Vector3.up*.39f,new Vector3(.86f,.78f,.76f));
                var rb=box.gameObject.AddComponent<Rigidbody>();
                rb.mass=12;
                rb.sleepThreshold=0;
                rb.collisionDetectionMode=CollisionDetectionMode.ContinuousDynamic;
                loadsForTest.Add(rb);
            }
            Physics.SyncTransforms();
            readyMs=(int)(Time.realtimeSinceStartupAsDouble*1000);
        }
        void FixedUpdate()
        {
            for(int i=0;i<loadsForTest.Count;i++) {
                var box=loadsForTest[i];
                var anchor=GridPoint(i)+Vector3.up*.32f;
                var spring=(anchor-box.worldCenterOfMass)*92-box.linearVelocity*14;
                box.AddForce(spring+new Vector3(64*Mathf.Cos(3*clock+i),118+62*Mathf.Sin(3*clock+i),-54*Mathf.Sin(i-3*clock)));
            }
        }
        [Serializable] sealed class Report
        {
            public string device,gpu,engine,profile,scenario;
            public int width,height,setupMs,frames,count;
            public double fps,meanMs,p99Ms,low1,unityReservedMiB;
            public long peakRssBytes;
            public double[] intervalsMs;
        }
        IEnumerator Capture(string dir,string scenario,int count)
        {
            Directory.CreateDirectory(dir);
            QualitySettings.vSyncCount=0;
            Application.targetFrameRate=-1;
            Time.fixedDeltaTime=1f/60;
            bool headless=SystemInfo.graphicsDeviceType==UnityEngine.Rendering.GraphicsDeviceType.Null;
            if(!headless && scenario=="wharf") {
                yield return new WaitForEndOfFrame();
                ScreenCapture.CaptureScreenshot(Path.Combine(dir,"menu.png"));
                yield return new WaitForSeconds(.5f);
            }
            Open(Page.Play);
            if(count>0) SetLoad(scenario,count);
            yield return new WaitForSeconds(1);
            if(!headless) ScreenCapture.CaptureScreenshot(Path.Combine(dir,scenario+"-"+count+".png"));
            yield return new WaitForSeconds(5);
            var samples=new List<double>(16384);
            double total=0;
            long peak=0;
            while(total<30) {
                yield return null;
                if(page!=Page.Play) {Application.Quit(3); yield break;}
                double t=Time.unscaledDeltaTime;
                samples.Add(t*1000); total+=t;
                if(samples.Count%15==0 && Application.platform==RuntimePlatform.LinuxPlayer)
                    foreach(string line in File.ReadLines("/proc/self/status"))
                        if(line.StartsWith("VmRSS:",StringComparison.Ordinal)) {
                            if(long.TryParse(line.Substring(6).Replace("kB","").Trim(),out long kb)) peak=Math.Max(peak,kb*1024);
                            break;
                        }
            }
            var raw=samples.ToArray();
            samples.Sort();
            int n=samples.Count,k=(int)Math.Ceiling(n*.01);
            double slow=0;
            for(int i=n-k;i<n;i++) slow+=samples[i];
            var r=new Report {
                device=SystemInfo.processorType,gpu=headless?"headless":SystemInfo.graphicsDeviceName,
                engine=Application.unityVersion,profile=profiles[quality],scenario=scenario,count=count,
                width=headless?0:Screen.width,height=headless?0:Screen.height,setupMs=readyMs,frames=n,
                fps=headless?-1:n/total,meanMs=1000*total/n,p99Ms=samples[(int)Math.Ceiling(.99*n)-1],
                low1=headless?-1:1000*k/slow,unityReservedMiB=UnityEngine.Profiling.Profiler.GetTotalReservedMemoryLong()/1048576d,
                peakRssBytes=peak,intervalsMs=raw
            };
            File.WriteAllText(Path.Combine(dir,scenario+"-"+count+".json"),JsonUtility.ToJson(r,true));
            Application.Quit(0);
        }
    }
}
