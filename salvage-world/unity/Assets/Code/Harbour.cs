using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Vector3;

namespace Kranich
{
    public sealed partial class Harbour : MonoBehaviour
    {
        enum Page { Loading, Title, Play, Pause, Bag, Shop, Settings }
        Page page=Page.Loading,back;
        readonly Expedition run=new Expedition();
        readonly Controls pad=new Controls();
        Atelier art;
        Pilot pilot;
        Bay bay;
        Camera lens;
        AudioSource audioOut;
        AudioClip bell,hit,shot;
        int quality;
        string prompt="",notice="";
        float msg,hurt,clock,loading;
        bool stats;
        Transform cargo,focus,container;
        readonly Dictionary<Transform,int> finds=new Dictionary<Transform,int>();
        sealed class Unit
        {
            public Transform Body;
            public Vector3 Home;
            public bool Gun,Alert,Crate;
            public float Cool=1.1f,Stun,Flash;
            public int HP;
        }
        readonly List<Unit> units=new List<Unit>();
        readonly Color mint=new Color(.27f,1,.84f);
        bool Safe=>Distance(pilot.Pos,bay.Spawn)<12;
        IEnumerator Start()
        {
            InitUI();
            lens=new GameObject("Schulterkamera",typeof(Camera),typeof(AudioListener)).GetComponent<Camera>();
            lens.tag="MainCamera";
            lens.clearFlags=CameraClearFlags.Skybox;
            lens.nearClipPlane=.055f;
            lens.farClipPlane=245;
            lens.fieldOfView=62;
            audioOut=lens.gameObject.AddComponent<AudioSource>();
            bell=Sound(780,1.56f,.29f);
            hit=Sound(190,.31f,.18f);
            shot=Sound(350,.12f,.117f);
            art=new Atelier();
            string[] names={"Boot","Chandlery","Crab","Crate","Flags","Forge","Glove","Head","Heart","Hook",
                "Inn","Jacket","Lime0","Lime1","Maple0","Maple1","Meadow","Mill","Rocks","Sails","Sleeve",
                "Thigh","Token","Trade","Wasp","Carbine"};
            var loads=new List<ResourceRequest>();
            foreach(string name in names) loads.Add(Resources.LoadAsync<TextAsset>("Art/"+name));
            for(int i=0;i<loads.Count;i++) {
                yield return loads[i];
                art.Read((TextAsset)loads[i].asset);
                loading=(i+1)*.84f/loads.Count;
            }
            bay=new Bay(art);
            yield return bay.Build();
            pilot=new Pilot(art);
            int initial=Application.platform==RuntimePlatform.WebGLPlayer?0:Application.isMobilePlatform?1:2;
            Quality(PlayerPrefs.GetInt("Profile",initial));
            ResetWorld();
            bay.Tick(0,lens);
            lens.transform.SetPositionAndRotation(new Vector3(-3.2f,2.1f,-15.5f),Quaternion.Euler(8,21,0));
            loading=1;
            Open(Page.Title);
            BeginEvidence();
        }
        static AudioClip Sound(float hz,float ratio,float time)
        {
            float[] data=new float[(int)(22050*time)];
            float phase=0;
            for(int i=0;i<data.Length;i++) {
                float t=(float)i/data.Length;
                phase+=Mathf.Lerp(hz,hz*ratio,t)*Mathf.PI*2/22050;
                data[i]=Mathf.Sin(phase)*.22f*(1-t)*(1-t);
            }
            var clip=AudioClip.Create("Signal",data.Length,1,22050,false);
            clip.SetData(data,0);
            return clip;
        }
        void Quality(int q)
        {
            quality=Mathf.Clamp(q,0,2);
            bay.Quality(quality);
            PlayerPrefs.SetInt("Profile",quality);
            Application.targetFrameRate=quality==0 && Application.isMobilePlatform?30:60;
        }
        void Open(Page next)
        {
            page=next; selected=0;
            bool capture=page==Page.Play && !pad.Touch && !Application.isMobilePlatform;
            Cursor.lockState=capture?CursorLockMode.Locked:CursorLockMode.None;
            Cursor.visible=!capture;
            Time.timeScale=next==Page.Play||next==Page.Title?1:0;
        }
        void ResetWorld()
        {
            if(container) {container.gameObject.SetActive(false); Destroy(container.gameObject);}
            container=new GameObject("Expedition").transform;
            finds.Clear(); units.Clear(); focus=null; prompt=""; hurt=0;
            pilot.Reset(bay.Spawn);
            for(int i=0;i<26;i++) {
                var point=Bay.Point(1.48f*(i%2*2-1),4+i*3.93f);
                if(i==7) point=Bay.Point(-4,31);
                if(i>=19) point=Bay.Point(13+(i-19)*11,28);
                Drop(point,i%10);
            }
            foreach(var p in new[]{Bay.Point(-11,43),Bay.Point(12,43),Bay.Point(40,38),Bay.Point(-9,75)}) Drop(p,4);
            Drop(Bay.Point(-10,-10),5); Drop(Bay.Point(10,-5),6);
            cargo=art.Put("Heart",Bay.Point(1,33,.05f),container);
            for(int i=0;i<12;i++)
                AddUnit(i<8?Bay.Point(1.8f*(i%2*2-1),20+i*8):Bay.Point(14*(i-7),28),i%2==1,false);
            for(int i=0;i<11;i++) AddUnit(Bay.Point((i%2*2-1)*3.2f,7+i*6),false,true);
            Physics.SyncTransforms();
        }
        void AddUnit(Vector3 p,bool gun,bool crate)
        {
            var t=art.Put(crate?"Crate":gun?"Wasp":"Crab",p+up*(crate?0:gun?1.14f:.68f),container);
            t.gameObject.layer=8;
            Atelier.Block(t,crate?up*.47f:zero,crate?one:new Vector3(1.24f,.91f,1));
            units.Add(new Unit{Body=t,Home=p,Gun=gun,Crate=crate,HP=crate?40:gun?45:65});
        }
        void Drop(Vector3 p,int id) { finds.Add(art.Put("Token",p+up*.16f,container),id); }
        void Message(string text) { notice=text; msg=2.4f; }
        void Update()
        {
            if(page==Page.Loading) return;
            float dt=Mathf.Min(.055f,Time.unscaledDeltaTime);
            if(benchmark) {
                clock+=dt;
                bay.Tick(dt,lens);
                for(int i=0;i<units.Count;i++) Think(units[i],dt,i);
                return;
            }
            pad.Read(page==Page.Play,dt);
            if(smoke) FollowRoute();
            if(pad.Stats) stats=!stats;
            if(page==Page.Title) bay.Tick(dt,lens);
            if(page!=Page.Play) { MenuInput(); return; }
            if(pad.Pause || pad.Bag) { Open(pad.Bag?Page.Bag:Page.Pause); return; }
            msg-=dt; hurt-=dt; clock+=dt;
            RecordFrame();
            bay.Tick(dt,lens);
            run.Tick(dt,Safe);
            if(pad.Lock) focus=focus?null:Nearest();
            if(focus && (Distance(pilot.Pos,focus.position)>32 || !Visible(focus.position))) focus=null;
            pilot.Tick(dt,pad,lens,run,focus);
            if(!run.Carrying) Combat();
            for(int i=0;i<units.Count;i++) Think(units[i],dt,i);
            if(run.Health<=0 || pilot.Pos.y< -1.6f) {
                run.Reset(); ResetWorld(); Message("Signal verloren   /   Ungesicherte Beute verloren"); return;
            }
            Interact(dt);
        }
        bool Visible(Vector3 p)=>!Physics.Linecast(pilot.Pos+up,p,1);
        Transform Nearest()
        {
            float best=27;
            Transform target=null;
            foreach(var u in units) {
                float d=Distance(pilot.Pos,u.Body.position);
                if(u.Crate || d>=best || !Visible(u.Body.position)) continue;
                best=d; target=u.Body;
            }
            return target;
        }
        void Think(Unit u,float dt,int index)
        {
            u.Flash=Mathf.Max(0,u.Flash-dt);
            u.Body.localScale=one*(1+u.Flash);
            if(u.Crate) return;
            var p=u.Body.position;
            float d=Distance(pilot.Pos,p);
            if(d>52) return;
            u.Cool-=dt; u.Stun-=dt;
            if(u.Stun>0) return;
            u.Alert=benchmark || !Safe && d<(u.Alert?28:18);
            var delta=(u.Alert?pilot.Pos:u.Home+right*Mathf.Sin(clock*.47f+index)*2.5f)-p;
            delta.y=0;
            var dir=delta.normalized;
            bool attack=u.Alert && d<(u.Gun?12:1.83f) && Visible(p);
            if(delta.magnitude>.12f) u.Body.rotation=Quaternion.Slerp(u.Body.rotation,Quaternion.LookRotation(dir),dt*8);
            if(attack && u.Cool<=0 && !benchmark) {
                u.Cool=u.Gun?2.2f:1.28f;
                if(u.Gun) art.Line(p,pilot.Pos+up,new Color(1,.27f,.09f),.044f,.105f);
                if(run.Damage(u.Gun,Safe,pilot.Dodging)) {hurt=.31f; audioOut.PlayOneShot(hit);}
            } else if(!attack && delta.magnitude>.21f) {
                float step=dt*(u.Alert?(u.Gun?2.65f:3.92f):1.05f);
                if(Physics.SphereCast(p,.31f,dir,out var wall,step+.03f,1)) dir=Vector3.ProjectOnPlane(dir,wall.normal);
                p+=dir*step;
            }
            u.Body.position=Bay.Point(p.x,p.z,(u.Gun?1.14f:.68f)+Mathf.Sin(clock*4+index)*(u.Gun?.145f:.05f));
        }
        void Damage(int i,int amount)
        {
            var u=units[i];
            u.Flash=.12f; u.Alert=true;
            u.HP-=amount;
            if(u.HP>0) return;
            var p=u.Body.position;
            if(u.Body==focus) focus=null;
            Drop(Bay.Point(p.x,p.z),u.Crate?7:3);
            for(int j=0;j<7;j++) art.Line(p,p+Quaternion.Euler(0,51*j,0)*right*.52f+up*.46f,
                new Color(1,.66f,.18f),.05f,.16f);
            u.Body.gameObject.SetActive(false);
            Destroy(u.Body.gameObject);
            units.RemoveAt(i);
        }
        void Combat()
        {
            if(pad.Equip) run.Equip();
            if(pad.Repair && run.Heal()) {Message("+45   /   Reparatur"); audioOut.PlayOneShot(bell);}
            if(pad.Pulse && run.Blast()) {
                art.Ring(pilot.Pos+up*.32f,8,mint,.32f);
                audioOut.PlayOneShot(hit);
                for(int i=units.Count-1;i>=0;i--)
                    if(Distance(units[i].Body.position,pilot.Pos)<8) {
                        units[i].Stun=2.7f; Damage(i,28);
                    }
            }
            int power=pad.Fire?run.Attack():0;
            if(power==0) return;
            audioOut.PlayOneShot(run.Blade?hit:shot);
            if(run.Blade) {
                for(int i=units.Count-1;i>=0;i--) {
                    var p=units[i].Body.position;
                    var diff=p-pilot.Pos;
                    if(diff.magnitude<2.78f && Dot(diff.normalized,pilot.Rig.forward)>-.12f && Visible(p+up*.2f))
                        Damage(i,power);
                }
                return;
            }
            const int mask=1|(1<<8);
            var ray=lens.ViewportPointToRay(new Vector3(.5f,.5f,0));
            var goal=Physics.Raycast(ray,out var point,90,mask)?point.point:ray.GetPoint(90);
            var muzzle=pilot.Pos+up*1.37f+pilot.Rig.right*.29f;
            var dir=goal-muzzle;
            if(Physics.Raycast(muzzle,dir.normalized,out var direct,dir.magnitude+.15f,mask)) {
                goal=direct.point;
                for(int i=0;i<units.Count;i++)
                    if(units[i].Body==direct.transform) {Damage(i,power);break;}
            }
            art.Line(muzzle,goal,mint,.035f,.083f);
        }
        void Interact(float dt)
        {
            prompt="";
            var p=pilot.Pos;
            if(run.Carrying) {
                var toward=pilot.Rig.forward;
                var pivot=p+up*1.04f;
                bool blocked=Physics.SphereCast(pivot,.39f,toward,out var wall,.87f,1);
                var position=pivot+toward*(blocked?Mathf.Max(.12f,wall.distance-.035f):.87f);
                cargo.position=position-up*.39f;
                cargo.rotation=pilot.Rig.rotation;
                if(pad.Drop) {
                    var ground=cargo.position;
                    if(Physics.Raycast(ground+up,down,out var floor,4,1)) ground=floor.point;
                    cargo.position=ground+up*.04f;
                    run.Release();
                    return;
                }
            }
            bool atExit=Distance(p,bay.Dock)<1.9f && run.Loaded;
            if(run.Secure(atExit && pad.Use,dt)) {
                audioOut.PlayOneShot(bell); ResetWorld(); Message("Bergung gesichert   /   Verkauf am Handelsterminal");
                return;
            }
            if(atExit) { prompt="E halten   /   Beute sichern"; return; }
            if(run.Carrying) { prompt="G   /   Kern absetzen"; return; }
            if(Distance(p,bay.Shop)<2) {
                prompt="E   /   Handelsstation";
                if(pad.Pick) Open(Page.Shop);
                return;
            }
            float best=2.25f;
            Transform near=null;
            int item=Expedition.Core;
            foreach(var pair in finds) {
                var pos=pair.Key.position;
                float d=Distance(p,pos);
                if(d<best && Visible(pos+up*.25f)) {near=pair.Key; item=pair.Value; best=d;}
            }
            if(Distance(p,cargo.position)<2.25f && Visible(cargo.position+up*.3f)) {
                near=cargo; item=Expedition.Core;
            }
            if(!near) return;
            prompt="E   /   "+Expedition.Names[item];
            if(!pad.Pick) return;
            if(!run.Take(item)) {Message("Rucksack voll"); return;}
            audioOut.PlayOneShot(bell);
            pilot.Take();
            if(near==cargo) focus=null;
            else {finds.Remove(near); Destroy(near.gameObject);}
            Message("+   "+Expedition.Names[item]);
        }
    }
}
