using UnityEngine;
using static UnityEngine.Mathf;
using static UnityEngine.Vector3;

namespace Kranich
{
    public sealed class Pilot
    {
        readonly CharacterController motor;
        public readonly Transform Rig;
        readonly Transform jacket,head,gun,hook;
        readonly Transform[] legs=new Transform[2],feet=new Transform[2],arms=new Transform[2],hands=new Transform[2];
        Vector3 velocity,boost;
        float fall,grace,buffer,dodge,slide,crouch,cycle,land,reach;
        float yaw,pitch=11,side=1,zoom=4.35f,distance=4.35f,offset=.49f;
        bool shoulder,exhausted;
        public float Stamina {get;private set;}
        public bool Dodging=>dodge>0;
        public Vector3 Pos=>motor.transform.position;
        public float Yaw=>yaw;
        public Pilot(Atelier art)
        {
            motor=new GameObject("Nela").AddComponent<CharacterController>();
            motor.gameObject.layer=2;
            motor.radius=.316f; motor.skinWidth=.035f;
            motor.height=1.8f; motor.center=.9f*up; motor.stepOffset=.32f;
            Rig=new GameObject("Rig").transform;
            Rig.SetParent(motor.transform,false);
            jacket=art.Put("Jacket",zero,Rig);
            head=art.Put("Head",up*.498f,jacket);
            for(int i=0;i<2;++i) {
                float s=i*2-1;
                legs[i]=art.Put("Thigh",s*.103f*right,Rig);
                feet[i]=art.Put("Boot",down*.415f,legs[i]);
                arms[i]=art.Put("Sleeve",new Vector3(.217f*s,.414f,0),jacket);
                hands[i]=art.Put("Glove",down*.292f,arms[i]);
            }
            gun=art.Put("Carbine",down*.26f,hands[1]);
            hook=art.Put("Hook",down*.26f,hands[1]);
        }
        public void Reset(Vector3 p)
        {
            motor.enabled=false;
            motor.transform.position=p;
            motor.enabled=true;
            Rig.localRotation=Quaternion.identity;
            velocity=zero;
            yaw=grace=buffer=dodge=slide=fall=crouch=reach=land=0;
            pitch=11;
            Stamina=100;
        }
        public void Take() { reach=.38f; }
        public void Tick(float dt,Controls c,Camera cam,Expedition game,Transform target)
        {
            bool carrying=game.Carrying;
            bool aim=!carrying && (c.Aim||target||(!game.Blade && (game.Shot>0||c.Fire)));
            yaw+=c.Look.x; pitch=Clamp(pitch-c.Look.y,-55,69);
            if(c.Side) side=-side;
            if(c.Shoulder) shoulder=!shoulder;
            zoom=Clamp(zoom+c.Zoom,1.15f,10);
            if(target) {
                Vector3 look=target.position-(Pos+up*1.45f);
                yaw=LerpAngle(yaw,Atan2(look.x,look.z)*Rad2Deg,1-Exp(-18*dt));
                pitch=-Asin(Clamp(look.normalized.y,-1,1))*Rad2Deg;
            }
            var facing=Quaternion.Euler(0,yaw,0);
            var dir=facing*new Vector3(c.Move.x,0,c.Move.y);
            bool ground=motor.isGrounded;
            grace=ground?.11f:Max(0,grace-dt);
            buffer=c.Jump?.14f:Max(0,buffer-dt);
            dodge=Max(0,dodge-dt); slide=Max(0,slide-dt);
            if(ground && fall<0) {
                if(fall< -6) land=.19f;
                fall=-2;
            }
            if(!carrying && buffer>0 && grace>0 && Stamina>=10) {
                buffer=grace=slide=0; Stamina-=10; fall=7.65f;
            } else if(!carrying && ground && Stamina>=20 && dodge+slide<=0 && (c.Dodge||c.Slide)) {
                boost=dir.magnitude>.1f?dir.normalized:Rig.forward;
                if(c.Dodge) dodge=.29f; else slide=.62f;
                Stamina-=20;
            }
            if(Stamina<=0) exhausted=true;
            if(Stamina>=22) exhausted=false;
            bool run=c.Sprint && !exhausted && !aim && !carrying && dir.magnitude>.1f;
            float speed=run?9:aim||carrying?3.4f:5.5f;
            Stamina=Clamp(Stamina+dt*(run?-13:dodge+slide>0?0:17),0,100);
            velocity=Vector3.MoveTowards(velocity,dir*speed,dt*(ground?44:16));
            if(slide>0) velocity=boost*(3+slide*14);
            if(dodge>0) velocity=boost*13;
            crouch=Lerp(crouch,dodge+slide>0?1:0,1-Exp(-21*dt));
            motor.height=1.8f-.59f*crouch;
            motor.center=up*motor.height*.5f;
            fall-=22*dt;
            motor.Move((velocity+up*fall)*dt);
            if(aim||dir.magnitude>.05f)
                Rig.rotation=Quaternion.Slerp(Rig.rotation,aim?facing:Quaternion.LookRotation(dir),1-Exp(-18*dt));
            Pose(dt,game,aim);
            float blend=1-Exp(-13*dt);
            distance=Lerp(distance,aim?2.04f:zoom,blend);
            offset=Lerp(offset,side*(aim||shoulder?.63f:.49f),blend);
            cam.fieldOfView=Lerp(cam.fieldOfView,aim?48:62,blend);
            var pivot=Pos+up*(1.46f-.36f*crouch);
            var rot=Quaternion.Euler(pitch,yaw,0);
            var arm=rot*new Vector3(offset,0,-distance);
            if(Physics.SphereCast(pivot,.18f,arm.normalized,out var hit,arm.magnitude,1))
                arm=arm.normalized*Max(.07f,hit.distance-.03f);
            cam.transform.SetPositionAndRotation(pivot+arm,rot);
            if(target) cam.transform.LookAt(target);
            Rig.gameObject.SetActive(arm.magnitude>.52f);
        }
        void Pose(float dt,Expedition game,bool aim)
        {
            float stride=Clamp01(velocity.magnitude/5.5f),air=motor.isGrounded?0:1;
            cycle+=dt*(2+velocity.magnitude*1.85f);
            land=Max(0,land-dt); reach=Max(0,reach-dt);
            float dip=crouch*.31f+.104f*Sin(land*PI/.19f)+.106f*Sin(reach*PI/.38f);
            Rig.localPosition=up*(.912f-dip+.038f*stride*Abs(Sin(cycle))+.006f*Sin(cycle));
            float swing=game.Blade?Sin(PI*game.Shot/.49f):0;
            float twist=Sin(cycle)*stride*8+swing*47;
            jacket.localRotation=Quaternion.Euler(6*stride+dip*61,twist,0);
            head.localRotation=Quaternion.Euler(pitch*.38f,-twist*.7f,0);
            for(int i=0;i<2;i++) {
                int s=i*2-1;
                float phase=Sin(cycle)*s*stride;
                float step=air>0?(-23+s*19):phase*38;
                legs[i].localRotation=Quaternion.Euler(step-dip*148,0,s*5);
                feet[i].localRotation=Quaternion.Euler(Max(0,-Cos(cycle)*s)*stride*51+dip*240+air*33,0,0);
                float lift=game.Carrying?57:aim?78-pitch:15+phase*29+air*19;
                if(i==1) lift+=59*swing+38*Sin(reach*PI/.38f);
                arms[i].localRotation=Quaternion.Slerp(arms[i].localRotation,
                    Quaternion.Euler(-lift,aim&&i==0?31:0,s*(aim?1:12)),1-Exp(-20*dt));
                hands[i].localRotation=Quaternion.Euler(aim?-12:-29,0,0);
            }
            gun.gameObject.SetActive(!game.Carrying&&!game.Blade);
            gun.localRotation=Quaternion.Euler(aim?90-game.Shot*34:15,0,0);
            hook.gameObject.SetActive(!game.Carrying&&game.Blade);
            hook.localRotation=Quaternion.Euler(44+swing*63,0,0);
        }
    }
}
