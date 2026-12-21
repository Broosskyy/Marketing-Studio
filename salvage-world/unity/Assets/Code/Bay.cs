using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;
using static UnityEngine.Vector3;

namespace Kranich
{
    public sealed class Bay
    {
        public readonly Vector3 Dock=new Vector3(-2,0,-6), Shop=new Vector3(4.5f,0,-12);
        public readonly Vector3 Spawn=new Vector3(0,.1f,-12);
        readonly Color mint=new Color(.27f,1,.8f);
        readonly List<GameObject> meadow=new List<GameObject>();
        readonly Atelier art;
        Transform sails;
        Light sun;
        Material sky;
        ParticleSystem rain;
        float weatherTime;
        public Bay(Atelier art) { this.art=art; }
        // Flat wharf and haul roads meet terraced orchards. Sea outside the coast.
        static float Road(float x,float z) => Min(Abs(x-1.6f*Sin(.121f*z)),x>0 ? Abs(z-28-1.25f*Sin(x*.142f)):100);
        static float Coast(float x,float z) => Min(z+24+Sin(.15f*x)*3,Min(108-z+5*Sin(x*.18f),92-Abs(x)+7*Sin(.13f*z)));
        static float Height(float x,float z)
        {
            float ridge=PerlinNoise(.033f*x+20,.029f*z+5);
            float slope=Clamp01((Road(x,z)-4)/12);
            float wharf=Clamp01(Max(Abs(x)-18,Abs(z-7)-25)/8);
            float hill=slope*wharf*(1.3f+9*ridge+6*Sin(.074f*z)*Cos(.06f*x));
            return Lerp(-5,Max(0,hill),SmoothStep(0,1,Clamp01((Coast(x,z)+6)/8)));
        }
        static Color32 Tint(float x,float z)
        {
            float t=PerlinNoise(x*.19f+11,z*.19f+12);
            var c=Color.Lerp(new Color32(73,149,91,255),new Color32(186,206,81,255),t);
            float road=Road(x,z)-t*1.35f;
            float w=Max(Clamp01(3.35f-road),Clamp01(5-Coast(x,z)));
            if (z<0) w=Max(w,Clamp01(6-Abs(x)));
            return Color.Lerp(c,Color.Lerp(new Color32(190,122,75,255),new Color32(255,215,141,255),t),w);
        }
        public static Vector3 Point(float x,float z,float lift=0) => new Vector3(x,Height(x,z)+lift,z);
        public IEnumerator Build()
        {
            art.Grid("Kranichbucht",240,1,PointOnGround,Tint,true);
            art.Grid("Wasser",108,3,(x,z)=>new Vector3(x,-.57f,z),(x,z)=>Color.white,false);
            art.Ring(Dock+up*.08f,1.8f,mint);
            art.Ring(Dock+up*.08f,1.58f,mint);
            Atelier.Block(art.Put("Trade",Shop),up*.75f,new Vector3(.83f,1.5f,.83f));
            art.Put("Flags",forward*2,null,1);
            foreach(float x in new[]{-4f,4f})
                Atelier.Block(new GameObject("Mast").transform,new Vector3(x,2,2),new Vector3(.26f,4,.26f));
            House("Chandlery",-10,-10,-90);
            House("Inn",10,-5,90);
            House("Forge",-9,6,-76);
            House("Chandlery",11,12,104);
            House("Inn",-10,21,-114);
            House("Forge",13,21,160);
            var mill=art.Put("Mill",Point(-8,32));
            Atelier.Block(mill,up*4,new Vector3(4.5f,8,4.5f));
            sails=art.Put("Sails",new Vector3(0,6.6f,-2.76f),mill);
            yield return null;
            var dice=new System.Random(401);
            float Next(float a,float b)=>Lerp(a,b,(float)dice.NextDouble());
            for(int i=0;i<1090;i++) {
                float x=Next(-87,87),z=Next(-21,102);
                if(Road(x,z)<4.4f || Coast(x,z)<3 || (Abs(x)<17 && z<36)) continue;
                Vector3 p=Point(x,z);
                if(i<215) {
                    var t=art.Put("Rocks",p);
                    t.Rotate(0,Next(0,360),0);
                    t.localScale=one*Next(.75f,2.1f);
                    Atelier.Block(t,up*.32f,new Vector3(1.63f,1.04f,1.03f));
                } else if (i<420) Tree(p,Next(.55f,1.47f),i%4==0);
                else meadow.Add(art.Put("Meadow",p,null,1).gameObject);
                if(i%64==0) yield return null;
            }
            for(int i=0;i<14;i++) {
                float x=(i%2*2-1)*Next(5,6.6f), z=-17+3.8f*i;
                if(i%3==0 && z>0) Tree(Point(x,z),.89f,i%2==0);
                for(int j=0;j<4;j++) meadow.Add(art.Put("Meadow",Point(x+Next(-1,1),z+j*.46f),null,1).gameObject);
            }
            sun=new GameObject("Sonne").AddComponent<Light>();
            sun.type=LightType.Directional;
            sun.shadows=LightShadows.Soft;
            RenderSettings.sun=sun;
            sky=new Material(Resources.Load<Material>("Settings/Sky"));
            RenderSettings.skybox=sky;
            RenderSettings.ambientMode=AmbientMode.Trilight;
            RenderSettings.fog=true;
            RenderSettings.fogMode=FogMode.ExponentialSquared;
            rain=new GameObject("Schauer").AddComponent<ParticleSystem>();
            rain.Stop();
            var main=rain.main;
            main.duration=3; main.loop=true; main.startSize=.026f; main.startSpeed=13; main.startLifetime=1.1f;
            main.simulationSpace=ParticleSystemSimulationSpace.World;
            main.startColor=new Color(.61f,.85f,.97f,.65f);
            var shape=rain.shape;
            shape.shapeType=ParticleSystemShapeType.Box; shape.scale=new Vector3(17,17,.12f);
            rain.transform.rotation=Quaternion.Euler(87,0,0);
            var r=rain.GetComponent<ParticleSystemRenderer>();
            r.sharedMaterial=art.Light; r.renderMode=ParticleSystemRenderMode.Stretch; r.velocityScale=.025f;
        }
        static Vector3 PointOnGround(float x,float z)=>Point(x,z);
        void Tree(Vector3 p,float scale,bool red)
        {
            var group=new GameObject("Baum").AddComponent<LODGroup>();
            group.transform.position=p;
            group.transform.localScale=one*scale;
            group.transform.Rotate(0,p.z*51,0);
            var lods=new LOD[2];
            for(int i=0;i<2;i++) {
                var t=art.Put((red?"Maple":"Lime")+i,zero,group.transform,1);
                lods[i]=new LOD(i==0?.19f:.025f,new Renderer[]{t.GetComponent<MeshRenderer>()});
            }
            group.SetLODs(lods); group.RecalculateBounds();
            Atelier.Block(group.transform,up*1.3f,new Vector3(.59f,2.9f,.59f));
        }
        void House(string name,float x,float z,float yaw)
        {
            var h=art.Put(name,Point(x,z));
            h.Rotate(0,yaw,0);
            foreach(int s in new[]{-1,1}) {
                Atelier.Block(h,new Vector3(2.9f*s,1.7f,0),new Vector3(.25f,3.55f,5));
                Atelier.Block(h,new Vector3(2*s,1.7f,-2.38f),new Vector3(2,3.55f,.29f));
                Atelier.Block(h,new Vector3(1.55f*s,.38f,1.81f),new Vector3(1.92f,.72f,.79f));
            }
            Atelier.Block(h,new Vector3(0,1.7f,2.38f),new Vector3(6,3.55f,.25f));
            Atelier.Block(h,new Vector3(0,3.44f,0),new Vector3(6,.22f,5));
            Atelier.Block(h,new Vector3(0,2.94f,-2.38f),new Vector3(2,1.05f,.28f));
            Atelier.Block(h,new Vector3(0,.01f,0),new Vector3(6,.13f,5));
        }
        public void Quality(int q)
        {
            QualitySettings.renderPipeline=Resources.Load<RenderPipelineAsset>("Settings/Bay"+q);
            QualitySettings.lodBias=.65f+q*.44f;
            sun.shadows=q==0?LightShadows.None:LightShadows.Soft;
            var emit=rain.emission; emit.rateOverTime=120+q*190;
            for(int i=0;i<meadow.Count;i++) meadow[i].SetActive(i%(3-q)==0);
        }
        public void Tick(float dt,Camera cam)
        {
            weatherTime+=dt;
            sails.Rotate(0,0,dt*19);
            float angle=(weatherTime/540+.18f)*2*PI;
            float day=SmoothStep(0,1,Clamp01(Sin(angle)+.25f));
            float cloud=SmoothStep(0,1,Clamp01(4*(-Cos(weatherTime*.052f)-.58f)));
            sun.transform.rotation=Quaternion.Euler(20+49*Abs(Sin(angle)),angle*Rad2Deg-105,0);
            sun.color=Color.Lerp(new Color(.49f,.65f,1),new Color(1,.86f,.69f),day);
            sun.intensity=Lerp(.39f,1.39f,day)-.32f*cloud;
            RenderSettings.ambientSkyColor=Color.Lerp(new Color(.24f,.27f,.47f),new Color(.72f,.83f,.99f),day);
            RenderSettings.ambientEquatorColor=RenderSettings.ambientSkyColor*.84f;
            RenderSettings.ambientGroundColor=new Color(.38f,.31f,.42f);
            cam.backgroundColor=RenderSettings.fogColor=Color.Lerp(RenderSettings.ambientSkyColor,new Color(.47f,.6f,.68f),cloud);
            RenderSettings.fogDensity=.009f+.012f*cloud;
            sky.SetColor("_Horizon",cam.backgroundColor);
            sky.SetVector("_Weather",new Vector4(day,cloud,weatherTime,0));
            sky.SetVector("_Solar",-sun.transform.forward);
            rain.transform.position=cam.transform.position+up*8;
            if(cloud>.4f && !rain.isPlaying) rain.Play();
            if(cloud<=.4f && rain.isPlaying) rain.Stop();
        }
    }
}
