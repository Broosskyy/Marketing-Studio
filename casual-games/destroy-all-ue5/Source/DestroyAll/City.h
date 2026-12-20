#pragma once
#ifndef __wasm__
#include <cmath>
#endif
// Horizontal plane X,Z in metres. Only step() advances gameplay.
namespace DA {
#ifdef __wasm__
inline float sqrtf(float x){return __builtin_sqrtf(x);}
extern "C" float sinf(float),cosf(float),atan2f(float,float);
#else
using ::sinf; using ::cosf; using ::atan2f;
#endif
inline float absf(float a){return a<0?-a:a;}
inline float maxf(float a,float b){return a>b?a:b;}
inline float minf(float a,float b){return a<b?a:b;}
inline float len(float a,float b){return sqrtf(a*a+b*b);}
struct Shape{float x,y,z,w,h,d,yaw,pitch,roll; int color,kind;};
struct Thing{float x,z,w,d,h,hp,wait;int type,col;};
struct Unit{float x,z,hp,t,a; int type;};
struct Particle{float x,y,z,u,v,w,size,t;int color,kind;};
enum {Tower=1,Car,Drum,Palm,Core,Crate,Lamp};
enum {Ink=0x172535,Slate=0x364958,Glass=0x196682,Ice=0x69edfa,Sun=0xffb514,Red=0xff483a,Milk=0xfff5dc,Teal=0x20c3ae,Pink=0xff6487};
struct City {
 Shape shapes[40000];Thing obj[1000];Unit units[128];Particle fx[1400];
 int n,count,nu,cursor,seed,version;
 struct Status{
 float x,z,hp,xp,level,parts,broken,cores,kills,time,dash,pulse,gun,over,phase,wave,targetX,targetZ,shake,sound,damage,boss,combo,chain,upgrade,record,shield,points,power,guard,drive;
 } s;
 // Slot is a loadout choice. Active casts retain their original variant until expiry.
 struct Special {
  float charge,slot,active,start,x,z,vx,vz,stage,serial;
  float warning,warningX,warningZ;
 } special;
 bool equip(int slot){
  if(slot<0||slot>2||s.phase||s.level<(slot==2?4:slot==1?2:1))return false;
  special.slot=float(slot);return true;
 }
 static constexpr int Ultimate=256,Prism=512;
 struct Blast { float x,z,y,time,size,style; } blasts[48];
 int blastIndex,carCount,carIds[256];
 void detonate(float x,float z,float y,float size,float style){
  blasts[blastIndex++%48]={x,z,y,s.time,size,style};
 }
 bool spend(int skill){
  if(s.points<1||s.phase||skill<0||skill>2)return false;
  float& rank=skill==0?s.power:skill==1?s.guard:s.drive;
  if(rank>=5)return false;
  rank++;s.points--;
  if(skill==1)s.shield+=25;
  return true;
 }
 unsigned rng;
 // Camera angles in radians. Horizontal forward is (sin(yaw), -cos(yaw)).
 struct Orbit {
  float yaw, pitch, radius, x, y, z, focus, facing;
 } view;
 void camera(float dt,float turn,float tilt,float distance){
  view.yaw+=turn;
  view.pitch=maxf(.08f,minf(1.19f,view.pitch+tilt));
  const float pullback=minf(2.4f,s.upgrade*.35f+(s.boss>0?1.2f:0.f)+maxf(0,burst)*9);
  view.radius+=(maxf(5,minf(24,distance+pullback))-view.radius)*minf(1,dt*8);
  const float arm=view.radius*cosf(view.pitch);
  view.x=-sinf(view.yaw)*arm;
  view.z=cosf(view.yaw)*arm;
  view.focus=1.69f+view.radius*.137f;
  view.y=view.focus+view.radius*sinf(view.pitch);
 }
 bool obscures(const Thing& o) const{
  float arm=len(view.x,view.z);
  if(arm<.1f)return false;
  float x=o.x-s.x,z=o.z-s.z;
  float nearT=0,farT=1;
  auto clip=[&](float delta,float center,float half){
   if(absf(delta)<.0001f)return absf(center)<=half;
   float t1=(center-half)/delta,t2=(center+half)/delta;
   nearT=maxf(nearT,minf(t1,t2));farT=minf(farT,maxf(t1,t2));
   return nearT<=farT;
  };
  float pad=o.type==Palm?1.8f:.65f;
  return clip(view.x,x,o.w*.5f+pad)&&clip(view.z,z,o.d*.5f+pad)
      &&o.h+1.1f>nearT*view.y;
 }
 struct Feedback {
  float muzzleX,muzzleZ,impactX,impactZ,serial,hitTime,targetX,targetZ,locked,shockX,shockZ;
 } feedback;
 struct Arc { float x,z,endX,endZ,time; };
 Arc arcs[4];
 void discharge(float x,float z){
  bool visited[128]={};
  for(int i=0;i<nu;i++)visited[i]=len(units[i].x-x,units[i].z-z)<=1.8f;
  for(int j=0;j<3&&j<s.upgrade;j++){
   int pick=-1;
   float best=8;
   for(int i=0;i<nu;i++){
    const auto& u=units[i];
    float d=len(u.x-x,u.z-z);
    if(u.hp>0&&u.type&&!visited[i]&&d>1.8f&&d<best){best=d;pick=i;}
   }
   if(pick<0)return;
   visited[pick]=true;
   float tx=units[pick].x,tz=units[pick].z;
   arcs[j]={x,z,tx,tz,.125f};
   hit(tx,tz,.45f,12+4*s.upgrade);
   x=tx;z=tz;
  }
 }
 // Touch cursor and muzzle trace share the same 3D collision volumes.
 struct Sight {float x,y,z,kind,impactY,valid;};
 Sight sight;
 struct Ray {float x,y,z,dx,dy,dz;};
 static bool slab(float start,float dir,float half,float& enter,float& leave){
  if(absf(dir)<.00001f)return absf(start)<=half;
  float a=(-half-start)/dir,b=(half-start)/dir;
  enter=maxf(enter,minf(a,b));leave=minf(leave,maxf(a,b));
  return enter<=leave;
 }
 float trace(Ray r,float first,float limit,float padding,int& kind)const{
  float best=limit;kind=0;
  auto box=[&](float x,float y,float z,float w,float h,float d,int type){
   float t=first,tmax=best;
   if(slab(r.x-x,r.dx,w+padding,t,tmax)&&slab(r.z-z,r.dz,d+padding,t,tmax)
      &&slab(r.y-y,r.dy,h+padding,t,tmax)&&t<best){
    best=t;kind=type;
   }
  };
  for(int j=0;j<count;j++){
   const auto& o=obj[j];
   if(o.hp<=0||absf(o.x-s.x)>28||absf(o.z-s.z)>28)continue;
   box(o.x,.1f+o.h*.5f,o.z,o.w*.5f,o.h*.5f+.1f,o.d*.5f,o.type);
  }
  for(int j=0;j<nu;j++){
   const auto& u=units[j];if(!u.type||u.hp<=0)continue;
   float k=u.type==2?1.85f:1.f;
   box(u.x,2+.25f*sinf(s.time*4+j),u.z,1.14f*k,.59f*k,.86f*k,10+u.type);
  }
  return best;
 }
 void point(Ray r,float tolerance){
  int kind=0;
  float start=maxf(0,(s.x-r.x)*r.dx+(s.z-r.z)*r.dz+(1.6f-r.y)*r.dy-2.4f);
  float limit=r.dy<-.001f?minf(60,-r.y/r.dy):60;
  float t=trace(r,start,limit,0,kind);
  if(!kind&&tolerance>0)t=trace(r,start,limit,tolerance,kind);
  float x=r.x+t*r.dx,y=r.y+t*r.dy,z=r.z+t*r.dz;
  float dist=len(x-s.x,z-s.z);
  if(dist<.1f){x=s.x+sinf(view.yaw);z=s.z-cosf(view.yaw);dist=1;}
  Ray muzzle={s.x,1.73f,s.z,(x-s.x)/dist,(y-1.73f)/dist,(z-s.z)/dist};
  int block=0;
  float travel=trace(muzzle,.08f,minf(dist,23),.02f,block);
  sight.x=s.x+travel*muzzle.dx;sight.z=s.z+travel*muzzle.dz;
  sight.y=1.73f+travel*muzzle.dy;sight.kind=block?block:(dist<=23?kind:0);
  sight.valid=1;
 }
 float aim,walk,fire,beam,range,burst,dx,dz;
 int randn(int k){rng=1664525u*rng+1013904223u;return int((rng>>8)%unsigned(k));}
 float rnd(){return randn(1000)*.001f;}
 void add(int type,float x,float z,float w,float d,float h,float hp,int col){
 if(type==Car&&carCount<256)carIds[carCount++]=count;
 obj[count++]={x,z,w,d,h,hp,0,type,col};}
 void unit(int type,float x,float z){
 for(int i=0;i<128;i++)if(i>=nu||units[i].hp<=0){
 units[i]={x,z,type==2?420.f:type==3?82.f:48.f,1+rnd()*2,0,type};if(i==nu)nu++;return;}}
 void init(){
 special={};special.charge=100;carCount=blastIndex=0;for(auto& b:blasts)b={};
 rng=4711;count=nu=cursor=0;version=1;s={};s.hp=100;s.level=1;s.wave=26;
 for(auto& arc:arcs)arc={};
 sight={};feedback={};feedback.hitTime=-1;view={};view.pitch=.34f;camera(1,0,0,11);aim=0;walk=fire=beam=range=burst=dx=dz=0;
 for(auto &p:fx)p.t=0;
 int cols[]={0xed7958,0x33b8ae,0xffbb39,0xf5dfbe,0x83a5bf,0xe98194};
 for(int a=-2;a<2;a++)for(int b=-2;b<2;b++){
 float x=a*24+12,z=b*24+12;
 bool park=(a==-1&&b==0)||(a==1&&b==-1);
 bool core=(a==-1&&b==-1)||(a==1&&b==0)||(a==0&&b==-2);
 for(int i=-1;i<=1;i+=2)for(int j=-1;j<=1;j+=2){
 float u=x+i*4,v=z+j*4;
 if(core&&i==1&&j==1)add(Core,u,v,4,4,6,155,Red);
 else if(park||(i==1&&j==-1&&randn(3)==0)||(u==8&&v==8)){
 add(Palm,u,v,1,1,4+rnd()*2,18,Teal);add(Crate,u-2,v+2,1.7,1.7,1.6,22,Sun);}
 else add(Tower,u,v,6.6,6.5,3*(1+randn(z>20?2:4)),95,cols[randn(6)]);
 }
 add(Lamp,x-8,z+7,.45,.45,4,12,Ink);add(Palm,x+7,z-6,1,1,4+rnd(),16,Teal);
 for(int i=0;i<3;i++)add(Drum,x+7,z+3-i*1.35,1,1,1.55,10,Red);
 add(Car,x-9.9,z-2,2.1,4.1,1.65,33,cols[randn(6)]);
 add(Car,x+9.9,z+5,2.1,4.1,1.65,33,cols[randn(6)]);
 unit(0,x-12,z);unit(1,x,z-12);
 }
 add(Drum,3,-4,1,1,1.5,10,Red);add(Drum,3,-5.5,1,1,1.5,10,Red);
 unit(1,-2,-9);
 // Outer districts. Keep the central blocks on the same initial generation seed.
 for(int a=-4;a<4;a++)for(int b=-4;b<4;b++){
  if(a>=-2&&a<2&&b>=-2&&b<2)continue;
  const float x=a*24+12,z=b*24+12;
  for(int i=-1;i<=1;i+=2)for(int j=-1;j<=1;j+=2){
   const float u=x+i*4,v=z+j*4;
   if((u==16&&v==-80)||(u==-80&&v==16)||(u==40&&v==88))
    add(Core,u,v,4,4,6,240,Red);
   else if(x<-48&&(i!=j||b%2==0)){
    add(Palm,u,v,1,1,6+rnd()*3,24,Teal);
    add(Crate,u-2,v+2,1.7,1.7,1.6,25,Sun);
   }else if(z>48){
    add(Crate,u,v,5.6,2.9,2.8,55,cols[randn(6)]);
    add(Drum,u+1,v+2.5,1,1,1.55,10,Red);
   }else add(Tower,u,v,6.6,6.5,3*(x>48?4+randn(5):1+randn(4)),100,cols[randn(6)]);
  }
  add(Lamp,x-8,z+7,.45,.45,4,12,Ink);
  for(int i=0;i<3;i++)add(Drum,x+7,z+3-i*1.35,1,1,1.55,10,Red);
  add(Car,x-9.9,z-2,2.1,4.1,1.65,33,cols[randn(6)]);
  add(Car,x+9.9,z+5,2.1,4.1,1.65,33,cols[randn(6)]);
  unit(1,x,z-12);
 }
 }
 bool blocked(float x,float z,float r){
 if(maxf(absf(x),absf(z))>98-r)return true;
 for(int i=0;i<count;i++){auto&o=obj[i];if(o.hp>0&&absf(x-o.x)<o.w*.5f+r&&absf(z-o.z)<o.d*.5f+r)return true;}return false;}
 void spark(float x,float y,float z,int color,int kind,float size,float speed,float t){
 auto&p=fx[cursor++%1400];p={x,y,z,(rnd()-.5f)*speed,rnd()*speed,(rnd()-.5f)*speed,size,t,color,kind};}
 void hit(float x,float z,float radius,float power){
 for(int i=0;i<count;i++){auto&o=obj[i];if(o.hp<=0)continue;
 if(len(maxf(0,absf(x-o.x)-o.w/2),maxf(0,absf(z-o.z)-o.d/2))>radius)continue;
 damageObject(o,power);
 }
 for(int i=0;i<nu;i++){auto&u=units[i];if(u.type&&u.hp>0&&len(u.x-x,u.z-z)<radius+(u.type==2?2.45f:1.f)){
 damageUnit(u,power);
 }}
 }
 void damageObject(Thing& o,float power){
 o.hp-=power;
 if(o.hp<=0&&o.type==Tower&&o.h>3){o.h-=3;o.hp=45;detonate(o.x,o.z,o.h+1,3,2);version++;
 for(int j=0;j<20;j++)spark(o.x,o.h,o.z,j%2?Glass:o.col,0,.7,12,2);}
 if(o.hp<=0){
 if(o.type==Tower)detonate(o.x,o.z,2,4,2);
 o.wait=(o.type==Drum||o.type==Car||o.type==Core)?.14f:0;
 special.charge=minf(100,special.charge+3);version++;s.broken++;s.combo+=1;s.chain=2;
 if(s.combo>=10&&s.record<10){s.shield=40;s.xp+=60;}
 s.record=maxf(s.record,s.combo);s.xp+=10+minf(10,s.combo)*2;s.shake=.22;s.sound=3;
 if(o.type==Core){s.cores++;s.xp+=80;}
 for(int j=0;j<(o.type==Tower?50:16);j++)spark(o.x,rnd()*o.h,o.z,j%3?o.col:Slate,0,.15f+rnd()*o.w*.18f,11,2+rnd());
 for(int j=0;j<(o.type==Crate?6:2);j++)spark(o.x,1,o.z,Ice,2,.48,5,45);
 }
 }
 void damageUnit(Unit& u,float power){
 u.hp-=power;for(int j=0;j<8;j++)spark(u.x,2,u.z,Sun,1,.25,7,.35);
 if(u.hp<=0){special.charge=minf(100,special.charge+8);s.kills++;s.xp+=40;if(u.type==2){s.boss=0;s.phase=1;}for(int j=0;j<16;j++)spark(u.x,2,u.z,Red,0,.5,10,2);}
 }
 // A prism shot hits each intersected volume once, even through multiple floors.
 bool pierce(float vx,float vz,float slope){
  bool contact=false;
  auto intersects=[&](float x,float z,float y,float w,float d,float h){
   float nearT=.18f,farT=23;
   return slab(s.x-x,vx,w+.21f,nearT,farT)&&slab(s.z-z,vz,d+.21f,nearT,farT)
          &&slab(1.73f-y,slope,h+.21f,nearT,farT);
  };
  const float power=(38+s.upgrade*4)*(1+.18f*s.power);
  for(int j=0;j<count;j++){
   auto& o=obj[j];
   if(o.hp<=0||!intersects(o.x,o.z,o.h*.5f,o.w*.5f,o.d*.5f,o.h*.5f))continue;
   damageObject(o,power);
   contact=true;
  }
  for(int j=0;j<nu;j++){
   auto& u=units[j];float k=u.type==2?2.f:1.f;
   if(!u.type||u.hp<=0||!intersects(u.x,u.z,2+.25f*sinf(s.time*4+j),1.14f*k,.86f*k,.59f*k))continue;
   damageUnit(u,power);contact=true;
  }
  return contact;
 }
 void cast(int keys,float vx,float vz){
  auto& a=special;
  if((keys&Ultimate)&&a.charge>=100&&!a.active){
   a.charge=0;a.active=1+a.slot;a.start=s.time;a.serial++;
   a.vx=vx;a.vz=vz;a.x=s.x+vx*7;a.z=s.z+vz*7;a.stage=0;
   if(a.active==2)s.shield+=25;
  }
  float age=s.time-a.start;
  if(a.active==1){
   if(a.stage<3&&age>=.48f+.24f*a.stage){
    float x=a.x+4*a.stage*a.vx,z=a.z+4*a.stage*a.vz;
    hit(x,z,4.4f,98);detonate(x,z,1.3,4.6,3);s.shake=.21f;
    for(int q=0;q<28;q++)spark(x,1,z,q%3?Sun:Red,1,1.6f,11,.48f);
    a.stage++;
   }
   if(age>1.68f)a.active=0;
  }else if(a.active==2){
   if(age>=a.stage*.6f){hit(s.x,s.z,6,9);a.stage++;}
   if(age>5)a.active=0;
  }else if(a.active==3){
   // Two orbiting sentries take turns shooting the closest hostile.
   if(age>=a.stage*.25f){
    int best=-1;float rangeToTarget=16;
    for(int j=0;j<nu;j++){
     auto& u=units[j];float d=len(u.x-s.x,u.z-s.z);
     if(u.type&&u.hp>0&&d<rangeToTarget){best=j;rangeToTarget=d;}
    }
    if(best>=0){
     auto& u=units[best];
     float angle=age*3+int(a.stage)%2*3.141593f;
     arcs[3]={s.x+2*sinf(angle),s.z+2*cosf(angle),u.x,u.z,.16f};
     damageUnit(u,24);
    }
    a.stage++;
   }
   if(age>7)a.active=0;
  }
 }
 void step(float dt,float mx,float mz,float ax,float az,int keys){
 if(s.phase)return;
 s.time+=dt;s.sound=0;
 for(int ci=0;ci<carCount;ci++){
  int i=carIds[ci];
  auto& car=obj[i];if(car.type!=Car||car.hp<=0)continue;
  const float dir=car.x>0?1.f:-1.f;
  float next=car.z+dt*dir*(4+(int(absf(car.x)+.5f)/24)%3);
  if(next>97)next-=192;
  if(next<-97)next+=192;
  if(absf(car.x-s.x)<1.9f&&absf(next-s.z)<2.95f)continue;
  bool queued=false;
  for(int cj=0;cj<carCount;cj++){
   int j=carIds[cj];
   const auto& other=obj[j];
   if(i!=j&&other.type==Car&&other.hp>0&&absf(car.x-other.x)<.1f&&absf(other.z-next)<5){queued=true;break;}
  }
  if(!queued)car.z=next;
 }
 s.dash-=dt;s.pulse-=dt;s.over-=dt;s.damage-=dt;s.shake-=dt;s.wave-=dt;s.chain-=dt;
 if(s.chain<=0)s.combo=0;
 for(auto& arc:arcs)arc.time-=dt;
 fire-=dt;beam-=dt;burst-=dt;
 float l=maxf(1,len(mx,mz));mx/=l;mz/=l;
 if(len(ax,az)>.01f)aim=atan2f(ax,az);
 float vx=sinf(aim),vz=cosf(aim);
 if((keys&2)&&s.dash<=0){s.dash=2-.19f*s.drive;burst=.19;dx=mx||mz?mx:vx;dz=mx||mz?mz:vz;s.sound=2;}
 if(burst>0){mx=4*dx;mz=4*dz;hit(s.x,s.z,2,12);spark(s.x,1,s.z,Ice,1,.6,3,.3);}
 float move=dt*(8+s.upgrade*.6f+s.drive*.7f);
 if(!blocked(s.x+mx*move,s.z,.8))s.x+=mx*move;
 if(!blocked(s.x,s.z+mz*move,.8))s.z+=mz*move;
 walk+=len(mx,mz)*dt*11;
 if((keys&4)&&s.pulse<=0){s.pulse=7;feedback.shockX=s.x;feedback.shockZ=s.z;hit(s.x,s.z,8,105);s.shake=.4;s.sound=3;
 for(int j=0;j<90;j++)spark(s.x+sinf(j*.07f)*7,.5,s.z+cosf(j*.07f)*7,Ice,1,.45,5,.6);}
 cast(keys,vx,vz);
 if((keys&8)&&s.level>=2)s.gun=1;
 if((keys&Prism)&&s.level>=3)s.gun=2;
 if(keys&16)s.gun=0;
 if((keys&32)&&s.parts>=12&&s.upgrade<5){s.parts-=12;s.upgrade++;s.hp=100;}
 if((keys&1)&&fire<=0){
 fire=(s.gun==2?.295f:s.gun?.68f:.135f)*(s.over>0?.55f:1.f);beam=s.gun==2?.228f:.12f;s.sound=1;
 const bool direct=(keys&128)&&sight.valid;
 if(direct)range=len(sight.x-s.x,sight.z-s.z);
 else for(range=1;range<23;range+=.35f){
 float x=s.x+vx*range,z=s.z+vz*range;
 bool stop=blocked(x,z,.22);
 for(int i=0;i<nu;i++){auto&u=units[i];if(u.hp>0&&u.type&&len(x-u.x,z-u.z)<1.1)stop=true;}
 if(stop)break;}
 float x=s.x+vx*range,z=s.z+vz*range;
 if(direct){x=sight.x;z=sight.z;}
 sight.impactY=direct?sight.y:(feedback.locked?1.95f:1.35f);
 feedback.muzzleX=s.x;feedback.muzzleZ=s.z;feedback.impactX=x;feedback.impactZ=z;
 feedback.serial++;
 if(s.gun==2){
  float slope=(sight.impactY-1.73f)/maxf(.1f,range);
  if(pierce(vx,vz,slope))feedback.hitTime=s.time;
 }else{
 if(direct?sight.kind>0:range<23)feedback.hitTime=s.time;
 if(!direct||sight.kind>0||s.gun){
 hit(x,z,s.gun?4.7f:.72f,((s.gun?82:18)+s.upgrade*4)*(1+.18f*s.power));
 if(s.gun)detonate(x,z,sight.impactY,2.5,1);
 if(s.upgrade>0&&!s.gun&&range<23)discharge(x,z);
 for(int j=0;j<(s.gun?34:7);j++)spark(x,sight.impactY,z,j%2?Sun:Milk,1,.38,9,.42);
 }
 }
 }
 if(special.warning>0&&(special.warning-=dt)<=0){
  detonate(special.warningX,special.warningZ,.6,3.2,4);
  if(burst<=0&&len(s.x-special.warningX,s.z-special.warningZ)<3){
   float power=18-s.guard;s.hp-=maxf(0,power-s.shield);s.shield=maxf(0,s.shield-power);
   s.damage=.46;s.shake=.2;
  }
 }
 for(int i=0;i<count;i++){auto&o=obj[i];if(o.wait>0&&(o.wait-=dt)<=0){
 detonate(o.x,o.z,1.3,o.type==Core?6:o.type==Car?4:2.7f,1);hit(o.x,o.z,5.3,112);s.shake=.36;s.sound=3;
 for(int j=0;j<40;j++)spark(o.x,1,o.z,j%2?Red:Sun,1,1+rnd()*2,10,.65);
 }}
 for(auto&p:fx)if(p.t>0){
 p.t-=dt;p.x+=p.u*dt;p.z+=p.w*dt;p.y+=p.v*dt;p.v-=19*dt;
 if(p.y<p.size*.5){p.y=p.size*.5f;p.v=absf(p.v)*.37f;p.u*=.68;p.w*=.68;}
 if(p.kind==2){float d=len(s.x-p.x,s.z-p.z);if(d<7){p.x+=(s.x-p.x)*dt*7;p.z+=(s.z-p.z)*dt*7;
 if(d<1){p.t=0;s.parts++;s.xp+=3;s.hp=minf(100,s.hp+2);}}}
 }
 if(s.xp>=100*s.level){s.xp-=100*s.level;s.level++;if(s.level<=16)s.points++;s.shield+=s.guard*5;s.hp=100;s.over=8;}
 if(s.wave<=0){s.wave=30;for(int j=-2;j<=2;j++)unit(j==0?3:1,s.x+j*3,s.z-14);}
 if(!s.phase&&s.cores==6&&!s.boss){unit(2,0,0);s.boss=420;}
 float best=999;
 for(int i=0;i<count;i++){auto&o=obj[i];if(o.type==Core&&o.hp>0){
 float d=len(s.x-o.x,s.z-o.z);if(d<best){best=d;s.targetX=o.x;s.targetZ=o.z;}}}
 for(int i=0;i<nu;i++){auto&u=units[i];if(u.hp<=0)continue;
 float x=s.x-u.x,z=s.z-u.z,d=maxf(.01,len(x,z));u.a=atan2f(x,z);u.t-=dt;
 if(u.type==2){s.targetX=u.x;s.targetZ=u.z;s.boss=u.hp;}
 if(!u.type){if(d<8&&!blocked(u.x-x/d*dt*4,u.z-z/d*dt*4,.3)){u.x-=x/d*dt*4;u.z-=z/d*dt*4;}continue;}
 if(d>22&&u.type!=2)continue;
 if(special.active==2&&d<9){u.t+=dt;continue;}
 if((u.type==3||u.type==2)&&d>3&&d<17){
  if(u.t<=0&&special.warning<=0){
   special.warning=1.18f;special.warningX=s.x;special.warningZ=s.z;u.t=3.4f;
  }
  if(u.type==3&&d<11)continue;
 }
 if(d>2){float speed=dt*(u.type==2?4:2.6f);u.x+=x/d*speed;u.z+=z/d*speed;}
 if(d<3&&u.t<=0){u.t=1.5;if(burst<=0&&s.damage<=0){float damage=(u.type==2?22:8)-s.guard;s.hp-=maxf(0,damage-s.shield);s.shield=maxf(0,s.shield-damage);s.damage=.48;s.shake=.16;}}
 }
 if(!s.phase&&s.hp<=0)s.phase=2;
 }
 void put(float x,float y,float z,float w,float h,float d,int col,int kind=0,float a=0,float p=0,float r=0){
 if(n<40000)shapes[n++]={x,y,z,w,h,d,a,p,r,col,kind};}
 // The left drag orbits independently. Right drag steers the character.
 void control(float dt,float side,float forward,int keys,bool freeLook,bool steer){
  if(steer||(!freeLook&&(side||forward||(keys&(1|Ultimate)))))view.facing=view.yaw;
  const float a=freeLook&&!steer?view.facing:view.yaw;
  float ax=sinf(view.facing),az=-cosf(view.facing);
 feedback.locked=0;
 // Manual fire takes priority. Assist only tracks drones within the sightline.
 if((keys&64)&&!(keys&(1|Ultimate))&&!freeLook){
  float best=1e6f;
  for(int i=0;i<nu;i++){
   const auto& u=units[i];
   if(!u.type||u.hp<=0)continue;
   float x=u.x-s.x,z=u.z-s.z,d=len(x,z);
   if(d<.001f||d>19)continue;
   const float dot=(x*sinf(a)-z*cosf(a))/d;
   if(d>3.1f&&dot<.36f)continue;
   float cost=d+(1-dot)*4;
   if(cost>=best)continue;
   bool visible=true;
   for(float r=.6f;r<d-.7f;r+=.4f)
    if(blocked(s.x+x*r/d,s.z+z*r/d,.18f)){visible=false;break;}
   if(!visible)continue;
   best=cost;ax=x/d;az=z/d;
   feedback.targetX=u.x;feedback.targetZ=u.z;feedback.locked=1;
  }
  if(feedback.locked)keys|=1;
 }
 if((keys&128)&&sight.valid){ax=sight.x-s.x;az=sight.z-s.z;feedback.locked=0;}
 step(dt,side*cosf(a)+forward*sinf(a),side*sinf(a)-forward*cosf(a),ax,az,keys);
 }
 void terrain(){
 n=0;
 put(0,-1.45,0,500,.2,500,0x24b8c2);
 put(0,-.7,0,198,1.3,198,0x415065);
 for(int i=-4;i<=4;i++){
 float a=i*24;
 for(int j=-24;j<=24;j++){
 put(a,.012,j*4,.14,.02,1.7,Milk);put(j*4,.012,a,1.7,.02,.14,Milk);}
 for(int j=-4;j<4;j++){
 float b=j*24+12;
 for(int k=-1;k<=1;k+=2){
 put(a+2.7*k,.01,b,.11,.025,17,Sun);put(b,.01,a+2.7*k,17,.025,.11,Sun);
 for(int q=-3;q<=3;q++){
 put(a+.73*q,.02,b+8*k,.39,.03,1.45,Milk);put(b+8*k,.02,a+.73*q,1.45,.03,.39,Milk);}
 }}}
 for(int a=-4;a<4;a++)for(int b=-4;b<4;b++){
 float x=a*24+12,z=b*24+12;
 put(x,.065,z,17.8,.22,17.8,0xc0cbd0,1);
 put(x,.18,z,16.9,.05,16.9,((a==-1&&b==0)||(a==1&&b==-1))?0x87c968:0x96a6b0,1);
 for(int j=-3;j<=3;j++)for(int k=-1;k<=1;k+=2)
 put(x+j*2,.21,z+k*8.6,1.8,.04,.45,j%2?Milk:Red);
 }
 for(int j=0;j<320;j++)put((j*41)%270-135,-1.32,(j*73)%251-125,1+j%5,.05,.22,j%2?0x66e0d9:0x139fab);
 for(int i=-3;i<=3;i++){
 float x=i*18;
 put(x,-.45,-106,11,1.4,18,Slate);
 for(int j=-1;j<=1;j+=2){put(x+j*3,5,-106,.7,10,.7,Sun);put(x+j*3,7,-106,.4,10,.4,Sun,0,0,0,j*.57);}
 put(x,11,-106,19,.9,1,Sun);put(x+8,8,-106,.12,6,.12,Ink);put(x+8,5,-106,1,1,1,Red);
 }
 }
 void buildings(bool detailed=false){
 n=0;
 for(int idx=0;idx<count;idx++){
 auto&o=obj[idx];if(o.hp<=0||o.type==Car||absf(o.x-s.x)>47||absf(o.z-s.z)>47)continue;
 float x=o.x,z=o.z,h=o.h;int c=o.col;
 if((o.type==Tower||o.type==Core||o.type==Palm||o.type==Lamp)&&obscures(o)){
  put(x,.32,z,o.w,.25,o.d,c,1);continue;
 }
 if(o.type==Tower&&detailed){
  // The refinery replaces office floors with tanks, heat exchangers and walkways.
  if(z<-48&&absf(x)<48){
   put(x,.76,z,6.6,1.3,6.5,Ink,1);
   for(int side=-1;side<=1;side+=2){
    float cx=x+side*1.52f;
    put(cx,h*.5f+.45f,z,2.9,h,2.9,0x8293a4,2);
    put(cx,h+.64,z,2.36,.63,2.36,Slate,2);
    for(int q=1;q<=h;q++){
     put(cx,q+.18,z,3.05,.14,3.05,q%3?Slate:0xffbe61,2);
    }
    put(cx,h+1.55,z,.85,1.56,.85,Ink,2);
    put(cx,h+2.36,z,1.02,.16,1.02,Red,2);
    for(int j=-1;j<=1;j+=2){
     put(cx,h*.5,z+2*j,.35,h,.35,0xdb7a31,2);
     put(cx+side*.61f,h*.5,z+2*j,.21,h,.21,Slate,2);
     put(cx,h-.12,z+j*1.52,.38,1.3,.38,0xdb7a31,2,0,1.57);
    }
   }
   for(int q=0;q<h;q+=3){
    put(x,q+1.1,z,6.65,.18,6.56,Slate);
    for(int j=-1;j<=1;j+=2){
     put(x,q+1.85,z+j*3.23,6.56,.08,.08,Sun);
     for(int k=-3;k<=3;k++)put(x+k,q+1.52,z+j*3.23,.075,.82,.075,Sun);
    }
   }
   continue;
  }
  // Curved glass towers with helical strips along the eastern avenue.
  if(x>48&&idx%3){
   put(x,1.71,z,6.6,3.05,6.6,idx%8,7);
   for(int j=3;j<h;j+=3){
    put(x,j+1.71,z,6.76,3.03,6.76,idx%16,11,idx*.71f);
    put(x,j+.25,z,7,.22,7,Slate,2);
    put(x,j+.43,z,6.94,.085,6.94,idx%2?Ice:0xffbe61,2);
    for(int q=0;q<8;q++){
     float a=q*.785398f+j*.076f;
     put(x+3.38*sinf(a),j+1.75,z+3.38*cosf(a),.28,3.19,.25,Ink,0,a,0,-.25);
    }
   }
   put(x,h+.23,z,7.08,.24,7.08,Ice,2);
   put(x,h+.96,z,5.8,1.37,5.8,Slate,2);
   put(x,h+1.75,z,4.87,.17,4.87,Ice,2);
   put(x,h+3.75,z,.26,6,.26,Slate,2);
   put(x,h+6.78,z,.42,.42,.42,Red,3);
   continue;
  }
  // Surface indices 7 and 8 select the storefront and upper-floor atlas.
  int skin=(idx*31+int(x*7+z*13)+2048)%8;
  const int style=(idx+int(absf(z)*.25f))%4;
  const int strip=skin%3==0?0xffbe61:skin%3==1?Ice:0xff483a;
  // The footprint stays solid at street level. Upper floors step back into terraces.
  const bool stepped=(style==1||x>48)&&h>=9;
  float width=6.54f;
  put(x,1.71,z,6.54,3.04,6.54,skin,7);
  for(int j=3;j<h;j+=3){
   if(stepped&&j%6==0)width-=.78f;
   put(x,j+1.71,z,width,3.04,width,(skin+j/3*8)%32,8);
   put(x,j+.19,z,width+.21,.16,width+.21,Ink);
   if(style==0){
    for(int side=-1;side<=1;side+=2){
     const float offset=side*(width*.5f+.31f);
     put(x,j+.53,z+offset,4.7,.19,.95,0x435369);
     put(x+offset,j+.53,z,.95,.19,4.7,0x435369);
     put(x,j+1.27,z+offset+side*.4,4.7,.067,.067,strip);
     put(x+offset+side*.4,j+1.27,z,.067,.067,4.7,strip);
     for(int q=-2;q<=2;q++){
      put(x+q*1.1,j+.9,z+offset+side*.4,.057,.78,.057,Slate);
      put(x+offset+side*.4,j+.9,z+q*1.1,.057,.78,.057,Slate);
     }
    }
   }else if(stepped||style==2)put(x,j+.42,z,width+.23,.09,width+.23,strip);
  }
  if(style==3&&h>3){
   for(int q=-2;q<=2;q++)for(int k=-1;k<=1;k+=2){
    put(x+q*1.23,h*.5+1.55,z+k*3.39,.14,h-2.6,.46,Slate);
    put(x+k*3.39,h*.5+1.55,z+q*1.23,.46,h-2.6,.14,Slate);
   }
  }
  if(!stepped&&h>3){
   float side=x>0?-1.f:1.f;
   put(x+side*3.31,4.78,z-1.6,.24,3.97,1.57,Ink);
   put(x+side*3.46,4.78,z-1.6,.045,3.83,1.42,skin,9);
  }
  if(style==2||h<=3){
   put(x,h+1.16,z+2.9,5.63,1.78,.2,Ink);
   put(x,h+1.16,z+3.03,5.42,1.61,.062,skin,10);
  }
  for(int side=-1;side<=1;side+=2){
   put(x,2.38,z+side*3.43,6.54,.12,.8,Ink);
   put(x+side*3.43,2.38,z,.8,.12,6.54,Ink);
   put(x,2.31,z+side*3.65,5.75,.042,.058,skin%2?0xffbe61:Ice);
   put(x+side*3.65,2.31,z,.058,.042,5.75,skin%2?0xffbe61:Ice);
   if(!stepped)for(int sign=-1;sign<=1;sign+=2){
    put(x+side*3.22,h*.5+.17,z+sign*3.22,.23,h,.23,0x354152);
    put(x+side*2.88,h*.5+.22,z+sign*3.31,.1,h,.11,Slate,2);
    put(x+side*3.31,h*.5+.22,z+sign*2.88,.11,h,.1,Slate,2);
   }
   if(h>=6){
    put(x+side*3.49,4.59,z+1.91,.54,1.1,1.76,Slate);
    put(x-1.91,4.59,z+side*3.49,1.76,1.1,.54,Slate);
    for(int q=0;q<7;q++){
     put(x-1.91,4.23+q*.12,z+side*3.78,1.56,.075,.05,Ink);
     put(x+side*3.78,4.23+q*.12,z+1.91,.05,.075,1.56,Ink);
    }
   }
  }
  put(x,h+.26,z,width+.24,.22,width+.24,0x425369);
  put(x,h+.41,z,width,.085,width,Ink);
  if(stepped){put(x,h+1.5,z,2.95,2.2,2.95,Slate);put(x,h+2.62,z,3.1,.16,3.1,strip);put(x,h+4.49,z,.13,4,.13,Slate,2);put(x,h+6.5,z,.24,.25,.24,Red,3);continue;}
  put(x+1.32,h+1.12,z-1.4,2.84,1.42,2.5,Slate);
  for(int j=0;j<8;j++)put(x+1.32,h+.65+j*.14,z-.12,2.42,.09,.08,Ink);
  for(int j=0;j<3;j++){
   put(x-2,h+.72,z-2+j*1.76,1.3,.74,1.51,Slate);
   put(x-2,h+1.14,z-2+j*1.76,1.13,.14,1.13,Ink,2);
  }
  put(x+2,h+2.03,z+2,.072,3.3,.072,Slate);
  put(x+2,h+3.68,z+2,.14,.16,.14,Red,3);
  continue;
 }
 if(o.type==Tower){
 put(x,h/2+.18,z,6.45,h,6.35,c,1);
 for(int y=0;y<h;y+=3){
 put(x,y+1.68,z,6.56,1.52,6.48,Glass,1);
 put(x,y+2.43,z,6.72,.17,6.64,Ink,1);
 put(x,y+.91,z,6.72,.18,6.64,Milk,1);
 for(int k=-1;k<=1;k+=2){
 for(int j=-2;j<=2;j++){
 put(x+1.22*j,y+1.7,z+k*3.25,.126,1.57,.14,Slate);
 put(x+k*3.29,y+1.7,z+j*1.22,.13,1.57,.12,Slate);}
 put(x,y+2.19,z+k*3.25,5.87,.08,.04,0x62bed1);
 put(x+k*3.3,y+2.19,z,.04,.08,5.87,0x62bed1);
 }}
 put(x,h+.23,z,6.87,.37,6.8,Milk,1);
 put(x,h+.43,z,5.96,.14,5.93,0x72828c,1);
 for(int j=0;j<2;j++){
 put(x-1.6+j*1.9,h+.87,z-1,1.65,.83,1.7,0xd1dad6,1);
 put(x-1.6+j*1.9,h+1.32,z-1,1.18,.09,1.18,Slate,2);
 for(int k=-1;k<=1;k++)put(x-1.6+j*1.9,h+1.38,z-1+k*.26,1,.05,.09,Ink);}
 put(x+2,h+1.52,z+1,.12,2.1,.12,Slate);put(x+2,h+2.6,z+1,.24,.25,.24,Red,3);
 for(int j=-3;j<=3;j++)put(x+j*.75,2.53,z+3.68,.74,.19,1.18,j%2?Milk:c,0,0,.26);
 for(int j=-1;j<=1;j+=2){
 put(x+j*2.85,h*.5,z+3.27,.26,h,.23,0x405566);
 put(x+j*2.85,h*.5,z-3.27,.26,h,.23,0x405566);
 put(x+j*1.81,1.51,z+3.35,1.75,1.97,.16,0x163146);
 put(x+j*1.81,2.29,z+3.46,1.5,.075,.09,0xffcb7a);
 put(x+j*.84,1.21,z+3.35,.17,2.44,.22,Slate);}
 put(x,.87,z+3.29,1.58,1.52,.12,Ink);
 put(x+2.82,3,z+3.45,.74,3.55,.48,Ink,1);
 for(int j=-2;j<=2;j++)put(x+2.82,3+j*.58,z+3.71,.48,.28,.05,idx%2?Ice:Pink);
 }else if(o.type==Palm){
 for(int j=0;j<13;j++)put(x+.036*j,h*(j+.5)/13,z,.44-j*.011,h/13+.08,.44-j*.011,j%2?0x795442:0x986952,2);
 for(int j=0;j<15;j++){
  float a=j*2.4f,p=(j%5-2)*.31f,r=1.55f*cosf(p);
  put(x+.45+sinf(a)*r,h-.01-1.55*sinf(p),z+cosf(a)*r,1.38,1.72,3.1,
      j%3==0?0x207955:j%3==1?0x4c9f49:0x79ab41,6,a,p);}
 }else if(o.type==Lamp){
 put(x,2,z,.17,4,.17,Slate);put(x-.5,4,z,1.25,.18,.42,Ink);put(x-.8,3.88,z,.63,.12,.34,Milk);
 }else if(o.type==Core){
 for(int q=0;q<12;q++){
 float angle=q*.5236f;
 put(x+1.97*sinf(angle),.77,z+1.97*cosf(angle),.6,1.33,.65,Slate,4,angle);
 put(x+1.87*sinf(angle),4.15,z+1.87*cosf(angle),.26,1.63,.24,0xffac36,2);
 }
 put(x,2.6,z,3.52,5,3.52,0x542632,2);
 for(int j=0;j<12;j++){
  float a=j*.523599f,vx=sinf(a),vz=cosf(a);
  put(x+vx*1.77,2.72,z+vz*1.77,.44,4.85,.19,Red,0,a);
  put(x+vx*2.08,1.97,z+vz*2.08,.32,2.83,.21,Slate,4,a,.12);
  put(x+vx*1.81,5.55,z+vz*1.81,.61,.8,.48,Slate,4,a,-.26);
  put(x+vx*2,5.57,z+vz*2,.24,.28,.21,0xffbe61,0,a);
 }
 for(int j=0;j<6;j++)put(x,j+.55,z,3.87,.072,3.87,Red,2);
 for(int j=0;j<=5;j++)put(x,j+.28,z,4,.34,4,Ink,2);
 for(int j=0;j<8;j++)put(x+1.8*sinf(j*.785),2.6,z+1.8*cosf(j*.785),.26,5,.26,Sun);
 put(x,5.6,z,2.9,.5,2.9,Ink,2);put(x,6,z,2,.66,2,Red,2);
 put(x,6.32,z,2.25,.13,2.25,Slate,2);
 put(x,6.4,z,1.7,.09,1.7,Ink,2);
 put(x,6.51,z,1.22,.19,1.22,Red,2);
 }else if(o.type==Crate&&o.w>4){
  put(x,1.6,z,5.6,2.8,2.9,c);
  for(int j=-1;j<=1;j+=2){
   for(int r=-8;r<=8;r++)put(x+r*.31,1.6,z+1.46*j,.16,2.61,.11,c);
   for(int k=-1;k<=1;k++)put(x+2.81*j,1.6,z+k*.78,.09,2.65,.08,Slate);
   put(x,2.99,z+1.4*j,5.72,.14,.16,Ink);
  }
 }else if(o.type==Drum){
 put(x,.84,z,.95,1.43,.95,0xb02a18,2);
 for(int i=0;i<4;i++)put(x,.17+i*.46,z,1,.083,1,Ink,2);
 put(x,1.57,z,.87,.04,.87,Slate,2);
 put(x+.2,1.62,z+.14,.22,.077,.22,Ink,2);
 put(x,.87,z,.967,.24,.967,Sun,2);
 for(int k=0;k<8;k++){
  float a=k*.7854f;
  put(x+.48*sinf(a),.87,z+.48*cosf(a),.15,.24,.02,Ink,0,a,0,.43);
 }
 }else{
 put(x,h/2+.13,z,o.w,h,o.d,c,o.type==Drum?2:1);
 for(int j=1;j<=3;j++)put(x,j*.38+.13,z,o.w+.04,.16,o.d+.04,j==2?Milk:Ink,o.type==Drum?2:1);
 }}
 }
 void actors(bool detailed=false){
 n=0;
 for(int idx=0;idx<count;idx++){
  const auto& o=obj[idx];if(o.type!=Car||o.hp<=0||absf(o.x-s.x)>33||absf(o.z-s.z)>33)continue;
  float x=o.x,z=o.z;int c=o.col,first=n;

 put(x,.31,z,1.88,.21,4.1,0x0b121e,1);
 put(x,.46,z,2.02,.37,4.36,Ink,4);
 put(x,.75,z,2.14,.68,4.4,c,4);
 if(idx%3==0){
  put(x,1.44,z-.71,2.08,1.81,2.83,c,1);
  put(x,1.44,z-2.14,1.78,1.44,.07,Slate);
  for(int j=-1;j<=1;j+=2){
   put(x+j*1.046,1.69,z-.69,.04,.3,2.66,Milk);
   put(x+j*.68,1.38,z-2.2,.09,1.3,.09,Milk);
  }
  put(x,1.35,z+1.23,1.91,1.21,1.48,Glass,5);
  put(x,1.93,z+1.17,1.77,.14,1.29,c,1);
 }else{
 put(x,1.21,z-.12,1.91,.73,3.28,0x243b51,5);
 put(x,1.56,z-.32,1.48,.10,1.97,c,4);
 put(x,1.62,z-.38,1.18,.025,1.25,Ink,1);
 if(idx%3==1){
  for(int j=-1;j<=1;j+=2)put(x+j*.73,1.14,z-1.9,.08,.51,.19,Ink);
  put(x,1.39,z-1.92,2.16,.11,.44,Ink,1,0,-.18);
  put(x,.37,z+2.08,2.2,.1,.36,Slate);
 }
 }
 put(x,.65,z+2.17,1.33,.29,.08,Ink,1);
 put(x,.71,z-2.18,.54,.17,.052,0xf2e5b3);
 for(int i=-3;i<=3;i++)put(x+i*.135,.65,z+2.223,.047,.22,.047,Slate);
 for(int j=-1;j<=1;j+=2){
  put(x+j*.76,.44,z-2.07,.42,.18,.21,Ink,1);
  put(x+j*.76,.43,z-2.21,.23,.17,.23,Slate,2,0,1.57);
  put(x+j*.76,.43,z-2.3,.16,.04,.16,Ink,2,0,1.57);
  put(x+j*.98,.72,z,.075,.49,1.72,c,1);
  put(x+j*1.02,.91,z-.47,.073,.04,.22,Milk);
  for(int q=-1;q<=1;q+=2)put(x+j*.91,.89,z+q*1.34,.33,.23,1,c,4);
 }
 put(x,.88,z-2.15,1.73,.11,.08,Red,1);
 for(int j=-1;j<=1;j+=2){
 put(x+j*.72,.87,z+2.09,.58,.21,.23,Ink,4);
 put(x+j*.72,.91,z+2.2,.45,.07,.07,Ice,1);
 put(x+j*.91,.84,z+2.18,.06,.17,.08,Ice,1);
 put(x+j*.74,.8,z-2.15,.42,.16,.12,Red,1);
 put(x+j*.88,1.21,z-.41,.12,.62,.12,c,1);
 put(x+j*1.04,1.12,z+.67,.25,.16,.29,c,4);
 put(x+j*1.04,.47,z,.11,.18,2.33,Slate,1);
 for(int k=-1;k<=1;k+=2){
 put(x+j*.935,.48,z+k*1.34,.9,.29,.9,0x111820,2,0,0,1.571);
 put(x+j*1.09,.48,z+k*1.34,.65,.04,.65,0x8199ab,2,0,0,1.571);
 put(x+j*1.112,.48,z+k*1.34,.5,.03,.5,Ink,2,0,0,1.571);
 for(int q=0;q<3;q++)put(x+j*1.14,.48,z+k*1.34,.04,.55,.067,0xb6ccd6,0,0,q*1.047f);}}

  if(x<0)for(int j=first;j<n;j++){
   shapes[j].x=2*x-shapes[j].x;shapes[j].z=2*z-shapes[j].z;shapes[j].yaw+=3.14159265f;
  }
 }
 float a=aim,f=sinf(a),g=cosf(a),bob=.085f*sinf(walk*2);
 auto mech=[&](float x,float y,float z,float w,float h,float d,int c,int k=1,float p=0){
 put(s.x+x*g+z*f,y+bob,s.z+z*g-x*f,w,h,d,c,k,a,p);};
 if(!detailed){
 const int alloy=0x9caab3,ceramic=0xe6e1d4,carbon=0x111c29,orange=0xff7117;
 // Armored spine, floating collar and helmet.
 mech(0,1.1,0,1.04,.47,.75,carbon,4);
 mech(0,1.72,0,1.43,1.11,1.03,Slate,4);
 mech(0,1.88,.18,1.62,.75,1.04,ceramic,4);
 mech(0,1.81,.68,.74,.56,.14,carbon,4);
 mech(0,1.86,.76,.53,.27,.12,Slate,4);
 mech(0,1.87,.831,.38,.076,.05,Ice);
 for(int j=-1;j<=1;j+=2){
  mech(j*.51,1.92,.645,.19,.4,.06,orange);
  for(int q=0;q<3;q++)mech(j*1.03,2.04+q*.079,.555,.33,.041,.046,Ink);
  mech(j*1.04,2.19,.552,.37,.11,.08,carbon);
  mech(j*1.04,2.19,.604,.22,.043,.036,Ice);
  mech(j*.5,2.57,.14,.12,.38,.36,Slate,2,1.571);
 }
 mech(0,2.28,0,.93,.21,.86,carbon,2);
 mech(0,2.57,.14,.95,.77,.94,orange,4);
 mech(0,2.57,.39,.99,.42,.71,carbon,4);
 mech(0,2.59,.738,.72,.096,.06,Ice);
 mech(0,2.92,.1,.22,.11,.72,ceramic,4);
 mech(0,2.54,-.307,.46,.12,.07,Ink);
 mech(0,2.54,-.354,.29,.048,.045,Ice);
 mech(0,1.8,-.52,1.12,1.14,.52,carbon,4);
 for(int i=0;i<5;i++)mech(0,1.26+i*.091,-.79,.61,.039,.08,alloy,0,.24);
 for(int i=0;i<4;i++){
  float r=.79f-i*.145f;
  mech(0,1.97,-.78-i*.04,r,.11,r,i==1||i==3?Ice:i?carbon:alloy,2,1.571);}
 for(int j=-1;j<=1;j+=2){
  float stepPhase=j*sinf(walk),z=.28f*stepPhase,lift=.13f*maxf(0,j*cosf(walk));
  mech(j*.43,.89,z*.52,.49,.59,.56,carbon,4,stepPhase*.28);
  mech(j*.45,.68+lift,z,.58,.52,.63,alloy,4);
  mech(j*.45,.48+lift,z,.62,.64,.71,orange,4);
  mech(j*.45,.48+lift,z-.31,.36,.48,.18,Ink,4);
  mech(j*.45,.46+lift,z-.41,.22,.074,.04,Ice);
  mech(j*.45,.24+lift,z+.08,.68,.39,1,Slate,4);
  mech(j*.45,.12+lift,z+.08,.71,.18,1.04,carbon);
  mech(j*.45,.29+lift,z+.42,.65,.21,.41,ceramic,4);
  mech(j*.72,1.23,0,.37,.45,.73,orange,4);
  mech(j*.95,1.94,0,.74,.72,.84,carbon,4);
  mech(j*1.07,2.13,-.04,.94,.79,1.21,orange,4);
  mech(j*1.08,2.25,-.08,.96,.17,1.24,ceramic,4);
  mech(j*1.08,2.52,0,.45,.08,.56,Slate,4);
  for(int i=0;i<3;i++)mech(j*1.08,1.96+i*.071,-.63,.43,.042,.08,carbon);
  mech(j*1.15,1.52,0,.56,.63,.63,alloy,2);
  mech(j*1.15,1.38,.36,.69,.76,1.31,carbon,4);
  mech(j*1.15,1.44,.32,.76,.61,1.03,ceramic,4);
  mech(j*1.15,1.41,.94,.56,.59,.56,Slate,2,1.571);
  mech(j*1.15,1.41,1.25,.48,.12,.48,carbon,2,1.571);
  mech(j*1.15,1.41,1.33,.29,.07,.29,s.gun?Red:Ice,2,1.571);
  mech(j*.6,1.79,-.56,.36,1.15,.59,orange,4);
  mech(j*.6,1.45,-.66,.35,.51,.4,Slate,2);
  mech(j*.6,1.22,-.66,.29,.086,.34,Ice,2);
  mech(j*.6,2.34,-.6,.19,.3,.28,alloy,2);
 }
 mech(-.64,2.72,-.57,.044,.85,.044,carbon,2);
 mech(-.64,3.15,-.57,.07,.1,.07,Red,2);
 }
 for(auto& arc:arcs)if(arc.time>0){
  float x=arc.x,z=arc.z,angle=atan2f(arc.endX-x,arc.endZ-z);
  for(int k=1;k<=10;k++){
   float jitter=k==10?0:.28f*sinf(k*13.8f+arc.time*190);
   float tx=arc.x+(arc.endX-arc.x)*k*.1f+jitter*cosf(angle);
   float tz=arc.z+(arc.endZ-arc.z)*k*.1f-jitter*sinf(angle);
   put((x+tx)*.5,1.8,(z+tz)*.5,.049,.058,len(x-tx,z-tz)+.035,Ice,0,atan2f(tx-x,tz-z));
   x=tx;z=tz;
  }
 }
 if(s.pulse>6.48f){
 float radius=(7-s.pulse)*17;
 for(int i=0;i<48;i++){float ang=i*.1309f;
 put(feedback.shockX+sinf(ang)*radius,.39,feedback.shockZ+cosf(ang)*radius,.14*radius,.11,.21,Ice,0,ang);}}
 if(s.shield>0)for(int j=0;j<12;j++){float ang=j*.524f+s.time;
 put(s.x+sinf(ang)*1.84,.32,s.z+cosf(ang)*1.84,.6,.11,.15,Ice,1,ang);}
 if(!detailed&&special.warning>0)for(int j=0;j<20;j++){
  float a=j*.314159f;put(special.warningX+3*sinf(a),.28,special.warningZ+3*cosf(a),.8,.09,.18,Red,0,a);
 }
 if(!detailed&&special.active==1)for(int j=0;j<3;j++){
  put(special.x+special.vx*4*j,6,special.z+special.vz*4*j,special.stage>j?.95:.14,12,special.stage>j?.95:.14,Sun,2);
 }
 if(beam>0&&!detailed){for(int j=-1;j<=1;j+=2)mech(j*.58,1.36,range*.5,.12,.14,range,s.gun?Sun:Ice,0);
 put(s.x+range*f,1.4,s.z+range*g,1,1,1,Milk,3);}
 for(int i=0;i<nu;i++){auto&u=units[i];if(u.hp<=0)continue;
 float x=u.x,z=u.z,y=2+.25*sinf(s.time*4+i),k=u.type==2?2:1;
 if(!u.type){for(int j=-1;j<=1;j+=2){
 put(x+j*.139,.34,z,.22,.64,.29,Ink,4);
 put(x+j*.3,.88,z,.17,.6,.23,Slate,4,0,.2*j);}
 put(x,.92,z,.59,.78,.47,i%2?Pink:Teal,4);
 put(x,1.51,z,.49,.5,.5,0xb77959,4);put(x,1.68,z,.55,.29,.54,Ink,4);continue;}
 if(u.type==3){
  for(int j=-1;j<=1;j+=2){
   put(x+.62*j,y+.48,z,.43,.48,1.72,Slate,4);
   put(x+.62*j,y+.76,z,.27,.12,1.29,Sun,1);
   put(x+.62*j,y+.48,z+.88,.37,.31,.14,Red,2,0,1.57);
  }
  put(x,y+.85,z,.83,.14,.83,Sun,2);
 }
 put(x,y,z,1.42*k,.92*k,1.27*k,Ink,4,u.a);
 put(x,y-.34*k,z,.62*k,.36*k,.62*k,Slate,2);
 put(x,y-.55*k,z,.37*k,.11*k,.37*k,Red,2);
 put(x,y+.42*k,z,1.33*k,.38*k,1.24*k,0xae3020,4,u.a);
 put(x,y+.44*k,z,.23*k,.42*k,1.27*k,Slate,4,u.a);
 if(u.type==2){
  // The Warden carries an articulated radial rack and a suspended power core.
  put(x,y+1.24,z,2.38,.29,2.38,Slate,2);
  put(x,y+1.57,z,1.67,.43,1.67,Sun,2);
  put(x,y+1.95,z,1.21,.38,1.21,Ink,2);
  for(int q=0;q<12;q++){
   float b=q*.523599f-s.time*.42f;
   put(x+1.68*sinf(b),y+1.27,z+1.68*cosf(b),.56,1.38,.36,Slate,4,b,-.35f);
   put(x+1.81*sinf(b),y+1.76,z+1.81*cosf(b),.31,.45,.28,Red,1,b,-.35f);
  }
  for(int q=0;q<8;q++){
   float turn=q*.7854f+s.time;
   put(x+2.6*sinf(turn),y+.65,z+2.6*cosf(turn),.65,.83,1.56,Ink,4,turn,.28);
   put(x+3.1*sinf(turn),y+.49,z+3.1*cosf(turn),.36,.34,.72,Red,2,turn);
  }
  for(int q=0;q<40;q++){
   float angle=q*.15708f;
   put(x+3*sinf(angle),.32,z+3*cosf(angle),.35,.04,.11,Red,0,angle);
  }
 }
 put(x+.67*k*sinf(u.a),y,z+.67*k*cosf(u.a),.85*k,.26*k,.16*k,Red,1,u.a);
 for(int j=-1;j<=1;j+=2){
 float px=x+j*k*cosf(u.a),pz=z-j*k*sinf(u.a);
 put(px,y,pz,.97*k,.36*k,.97*k,Red,2);
 put(px,y-.15*k,pz,.76*k,.28*k,.76*k,Ink,2);
 put(px,y-.31*k,pz,.55*k,.06*k,.55*k,Ice,2);
 put(px,y+.23*k,pz,.76*k,.1,.76*k,Ink,2);
 put(px,y+.32*k,pz,.88*k,.05,.14,Milk,0,s.time*24);
 put(px,y+.32*k,pz,.88*k,.05,.14,Milk,0,s.time*24+1.57);
 put(px,y+.38*k,pz,.22*k,.13*k,.22*k,Slate,2);
 put(px,y-.44*k,pz,.18*k,.25*k,.18*k,Ink,2);}
 }
 for(auto&p:fx)if(p.t>0){float k=p.size*minf(1,p.t*3);
 if(detailed&&p.kind==0){
   const float f=absf(p.u)*.12f;
   put(p.x,p.y,p.z,k*(.61f+f),k*(.26f+.36f*f),k*(1.22f-f*.32f),p.color,12,p.t*4,p.t*3,p.u);
  }else if(detailed&&p.kind==2){
   put(p.x,p.y+.6f+.12f*sinf(s.time*4+p.x),p.z,k*.82f,k*1.63f,k*.82f,Ice,13,p.t*3,.17f);
  }else put(p.x,p.y+(p.kind==2?.55:0),p.z,k,k,k,p.color,p.kind?3:0,p.t*4,p.t*3);}
 }
};
}
