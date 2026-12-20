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
 float x,z,hp,xp,level,parts,broken,cores,kills,time,dash,pulse,gun,over,phase,wave,targetX,targetZ,shake,sound,damage,boss,combo,chain,upgrade,record,shield;
 } s;
 unsigned rng;
 float aim,walk,fire,beam,range,burst,dx,dz;
 int randn(int k){rng=1664525u*rng+1013904223u;return int((rng>>8)%unsigned(k));}
 float rnd(){return randn(1000)*.001f;}
 void add(int type,float x,float z,float w,float d,float h,float hp,int col){
 obj[count++]={x,z,w,d,h,hp,0,type,col};}
 void unit(int type,float x,float z){
 for(int i=0;i<128;i++)if(i>=nu||units[i].hp<=0){
 units[i]={x,z,type==2?420.f:48.f,1+rnd()*2,0,type};if(i==nu)nu++;return;}}
 void init(){
 rng=4711;count=nu=cursor=0;version=1;s={};s.hp=100;s.level=1;s.wave=26;
 aim=0;walk=fire=beam=range=burst=dx=dz=0;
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
 add(Lamp,x-8,z+7,.45,.45,4,12,Ink);add(Palm,x+8,z-7,1,1,4+rnd(),16,Teal);
 for(int i=0;i<3;i++)add(Drum,x+7,z+3-i*1.35,1,1,1.55,10,Red);
 add(Car,x-9.9,z-2,2.1,4.1,1.65,33,cols[randn(6)]);
 add(Car,x+9.9,z+5,2.1,4.1,1.65,33,cols[randn(6)]);
 unit(0,x-12,z);unit(1,x,z-12);
 }
 add(Drum,3,-4,1,1,1.5,10,Red);add(Drum,3,-5.5,1,1,1.5,10,Red);
 unit(1,-2,-9);
 }
 bool blocked(float x,float z,float r){
 if(maxf(absf(x),absf(z))>50-r)return true;
 for(int i=0;i<count;i++){auto&o=obj[i];if(o.hp>0&&absf(x-o.x)<o.w*.5f+r&&absf(z-o.z)<o.d*.5f+r)return true;}return false;}
 void spark(float x,float y,float z,int color,int kind,float size,float speed,float t){
 auto&p=fx[cursor++%1400];p={x,y,z,(rnd()-.5f)*speed,rnd()*speed,(rnd()-.5f)*speed,size,t,color,kind};}
 void hit(float x,float z,float radius,float power){
 for(int i=0;i<count;i++){auto&o=obj[i];if(o.hp<=0)continue;
 if(len(maxf(0,absf(x-o.x)-o.w/2),maxf(0,absf(z-o.z)-o.d/2))>radius)continue;
 o.hp-=power;
 if(o.hp<=0&&o.type==Tower&&o.h>3){o.h-=3;o.hp=45;version++;
 for(int j=0;j<20;j++)spark(o.x,o.h,o.z,j%2?Glass:o.col,0,.7,12,2);}
 if(o.hp<=0){
 o.wait=(o.type==Drum||o.type==Car||o.type==Core)?.14f:0;
 version++;s.broken++;s.combo+=1;s.chain=2;
 if(s.combo>=10&&s.record<10){s.shield=40;s.xp+=60;}
 s.record=maxf(s.record,s.combo);s.xp+=10+minf(10,s.combo)*2;s.shake=.22;s.sound=3;
 if(o.type==Core){s.cores++;s.xp+=80;}
 for(int j=0;j<(o.type==Tower?50:16);j++)spark(o.x,rnd()*o.h,o.z,j%3?o.col:Slate,0,.15f+rnd()*o.w*.18f,11,2+rnd());
 for(int j=0;j<(o.type==Crate?6:2);j++)spark(o.x,1,o.z,Ice,2,.48,5,45);
 }}
 for(int i=0;i<nu;i++){auto&u=units[i];if(u.type&&u.hp>0&&len(u.x-x,u.z-z)<radius+1){
 u.hp-=power;for(int j=0;j<8;j++)spark(u.x,2,u.z,Sun,1,.25,7,.35);
 if(u.hp<=0){s.kills++;s.xp+=40;if(u.type==2){s.boss=0;s.phase=1;}for(int j=0;j<16;j++)spark(u.x,2,u.z,Red,0,.5,10,2);}
 }}
 }
 void step(float dt,float mx,float mz,float ax,float az,int keys){
 if(s.phase)return;
 s.time+=dt;s.sound=0;s.dash-=dt;s.pulse-=dt;s.over-=dt;s.damage-=dt;s.shake-=dt;s.wave-=dt;s.chain-=dt;
 if(s.chain<=0)s.combo=0;
 fire-=dt;beam-=dt;burst-=dt;
 float l=maxf(1,len(mx,mz));mx/=l;mz/=l;
 if(len(ax,az)>.01f)aim=atan2f(ax,az);
 float vx=sinf(aim),vz=cosf(aim);
 if((keys&2)&&s.dash<=0){s.dash=2;burst=.19;dx=mx||mz?mx:vx;dz=mx||mz?mz:vz;s.sound=2;}
 if(burst>0){mx=4*dx;mz=4*dz;hit(s.x,s.z,2,12);spark(s.x,1,s.z,Ice,1,.6,3,.3);}
 float move=dt*(8+s.upgrade*.6f);
 if(!blocked(s.x+mx*move,s.z,.8))s.x+=mx*move;
 if(!blocked(s.x,s.z+mz*move,.8))s.z+=mz*move;
 walk+=len(mx,mz)*dt*11;
 if((keys&4)&&s.pulse<=0){s.pulse=7;hit(s.x,s.z,8,105);s.shake=.4;s.sound=3;
 for(int j=0;j<90;j++)spark(s.x+sinf(j*.07f)*7,.5,s.z+cosf(j*.07f)*7,Ice,1,.45,5,.6);}
 if((keys&8)&&s.level>=2&&s.gun<=0)s.gun=1;
 if(keys&16)s.gun=0;
 if((keys&32)&&s.parts>=12&&s.upgrade<5){s.parts-=12;s.upgrade++;s.hp=100;}
 if((keys&1)&&fire<=0){
 fire=(s.gun?.68f:.135f)*(s.over>0?.55f:1.f);beam=.095;s.sound=1;
 for(range=1;range<23;range+=.35f){
 float x=s.x+vx*range,z=s.z+vz*range;
 bool stop=blocked(x,z,.22);
 for(int i=0;i<nu;i++){auto&u=units[i];if(u.hp>0&&u.type&&len(x-u.x,z-u.z)<1.1)stop=true;}
 if(stop)break;}
 float x=s.x+vx*range,z=s.z+vz*range;
 hit(x,z,s.gun?4.7f:.72f,(s.gun?82:18)+s.upgrade*4);
 for(int j=0;j<(s.gun?34:7);j++)spark(x,1.4,z,j%2?Sun:Milk,1,.38,9,.42);
 }
 for(int i=0;i<count;i++){auto&o=obj[i];if(o.wait>0&&(o.wait-=dt)<=0){
 hit(o.x,o.z,5.3,112);s.shake=.36;s.sound=3;
 for(int j=0;j<40;j++)spark(o.x,1,o.z,j%2?Red:Sun,1,1+rnd()*2,10,.65);
 }}
 for(auto&p:fx)if(p.t>0){
 p.t-=dt;p.x+=p.u*dt;p.z+=p.w*dt;p.y+=p.v*dt;p.v-=19*dt;
 if(p.y<p.size*.5){p.y=p.size*.5f;p.v=absf(p.v)*.37f;p.u*=.68;p.w*=.68;}
 if(p.kind==2){float d=len(s.x-p.x,s.z-p.z);if(d<7){p.x+=(s.x-p.x)*dt*7;p.z+=(s.z-p.z)*dt*7;
 if(d<1){p.t=0;s.parts++;s.xp+=3;s.hp=minf(100,s.hp+2);}}}
 }
 if(s.xp>=100*s.level){s.xp-=100*s.level;s.level++;s.hp=100;s.over=8;}
 if(s.wave<=0){s.wave=30;for(int j=-2;j<=2;j++)unit(1,s.x+j*3,s.z-14);}
 if(!s.phase&&s.cores==3&&!s.boss){unit(2,0,0);s.boss=420;}
 float best=999;
 for(int i=0;i<count;i++){auto&o=obj[i];if(o.type==Core&&o.hp>0){
 float d=len(s.x-o.x,s.z-o.z);if(d<best){best=d;s.targetX=o.x;s.targetZ=o.z;}}}
 for(int i=0;i<nu;i++){auto&u=units[i];if(u.hp<=0)continue;
 float x=s.x-u.x,z=s.z-u.z,d=maxf(.01,len(x,z));u.a=atan2f(x,z);u.t-=dt;
 if(u.type==2){s.targetX=u.x;s.targetZ=u.z;s.boss=u.hp;}
 if(!u.type){if(d<8&&!blocked(u.x-x/d*dt*4,u.z-z/d*dt*4,.3)){u.x-=x/d*dt*4;u.z-=z/d*dt*4;}continue;}
 if(d>22&&u.type==1)continue;
 if(d>2){float speed=dt*(u.type==2?4:2.6f);u.x+=x/d*speed;u.z+=z/d*speed;}
 if(d<3&&u.t<=0){u.t=1.5;if(burst<=0&&s.damage<=0){float damage=u.type==2?22:8;s.hp-=maxf(0,damage-s.shield);s.shield=maxf(0,s.shield-damage);s.damage=.48;s.shake=.16;}}
 }
 if(!s.phase&&s.hp<=0)s.phase=2;
 }
 void put(float x,float y,float z,float w,float h,float d,int col,int kind=0,float a=0,float p=0,float r=0){
 if(n<40000)shapes[n++]={x,y,z,w,h,d,a,p,r,col,kind};}
 void terrain(){
 n=0;
 put(0,-1.45,0,500,.2,500,0x24b8c2);
 put(0,-.7,0,102,1.3,102,0x415065);
 for(int i=-2;i<=2;i++){
 float a=i*24;
 for(int j=-12;j<=12;j++){
 put(a,.012,j*4,.14,.02,1.7,Milk);put(j*4,.012,a,1.7,.02,.14,Milk);}
 for(int j=-2;j<2;j++){
 float b=j*24+12;
 for(int k=-1;k<=1;k+=2){
 put(a+2.7*k,.01,b,.11,.025,17,Sun);put(b,.01,a+2.7*k,17,.025,.11,Sun);
 for(int q=-3;q<=3;q++){
 put(a+.73*q,.02,b+8*k,.39,.03,1.45,Milk);put(b+8*k,.02,a+.73*q,1.45,.03,.39,Milk);}
 }}}
 for(int a=-2;a<2;a++)for(int b=-2;b<2;b++){
 float x=a*24+12,z=b*24+12;
 put(x,.065,z,17.8,.22,17.8,0xc0cbd0,1);
 put(x,.18,z,16.9,.05,16.9,((a==-1&&b==0)||(a==1&&b==-1))?0x87c968:0x96a6b0,1);
 for(int j=-3;j<=3;j++)for(int k=-1;k<=1;k+=2)
 put(x+j*2,.21,z+k*8.6,1.8,.04,.45,j%2?Milk:Red);
 }
 for(int j=0;j<320;j++)put((j*41)%170-85,-1.32,(j*73)%151-75,1+j%5,.05,.22,j%2?0x66e0d9:0x139fab);
 for(int i=-3;i<=3;i++){
 float x=i*18;
 put(x,-.45,-58,11,1.4,18,Slate);
 for(int j=-1;j<=1;j+=2){put(x+j*3,5,-58,.7,10,.7,Sun);put(x+j*3,7,-58,.4,10,.4,Sun,0,0,0,j*.57);}
 put(x,11,-58,19,.9,1,Sun);put(x+8,8,-58,.12,6,.12,Ink);put(x+8,5,-58,1,1,1,Red);
 }
 }
 void buildings(){
 n=0;
 for(int idx=0;idx<count;idx++){
 auto&o=obj[idx];if(o.hp<=0)continue;
 float x=o.x,z=o.z,h=o.h;int c=o.col;
 if(o.type==Tower){
 if(z>s.z&&z-s.z<.91*h+4&&absf(x-s.x)<4.7) {put(x,.32,z,6.6,.25,6.5,c,1);continue;}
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
 put(x,.87,z+3.29,1.58,1.52,.12,Ink);
 put(x+2.82,3,z+3.45,.74,3.55,.48,Ink,1);
 for(int j=-2;j<=2;j++)put(x+2.82,3+j*.58,z+3.71,.48,.28,.05,idx%2?Ice:Pink);
 }else if(o.type==Car){
 put(x,.67,z,2.1,.86,4.2,c,1);put(x,1.21,z,1.93,.74,2.51,Ink,1);
 put(x,1.63,z,1.86,.19,2.18,c,1);
 for(int j=-1;j<=1;j+=2){
 put(x+j*.59,.8,z+2.09,.6,.24,.1,Milk);
 put(x+j*.6,.8,z-2.09,.55,.21,.1,Red);
 for(int k=-1;k<=1;k+=2){put(x+j*1.01,.46,z+k*1.21,.85,.23,.85,Ink,2,0,0,1.571);put(x+j*1.14,.46,z+k*1.21,.46,.05,.46,Milk,2,0,0,1.571);}}
 }else if(o.type==Palm){
 for(int j=0;j<8;j++)put(x+.06*j,h*(j+.5)/8,z,.51-j*.026,h/8+.08,.51-j*.026,j%2?0x925439:0xab7045,2);
 for(int j=0;j<10;j++){float a=j*2.4f;
 for(int k=0;k<3;k++){float r=.48f+.72f*k;
 put(x+.45+sinf(a)*r,h+.35+(j%3)*.26-.26*k*k,z+cosf(a)*r,1.07-.25*k,.25,1.29,j%2?0x50bd61:0x118d63,1,a,.61*k-.35);}}
 }else if(o.type==Lamp){
 put(x,2,z,.17,4,.17,Slate);put(x-.5,4,z,1.25,.18,.42,Ink);put(x-.8,3.88,z,.63,.12,.34,Milk);
 }else if(o.type==Core){
 put(x,2.6,z,3.7,5,3.7,Red,2);
 for(int j=0;j<=5;j++)put(x,j+.28,z,4,.34,4,Ink,2);
 for(int j=0;j<8;j++)put(x+1.8*sinf(j*.785),2.6,z+1.8*cosf(j*.785),.26,5,.26,Sun);
 put(x,5.6,z,2.9,.5,2.9,Milk,2);put(x,6,z,2,.66,2,Red,2);
 }else{
 put(x,h/2+.13,z,o.w,h,o.d,c,o.type==Drum?2:1);
 for(int j=1;j<=3;j++)put(x,j*.38+.13,z,o.w+.04,.16,o.d+.04,j==2?Milk:Ink,o.type==Drum?2:1);
 }}
 }
 void actors(){
 n=0;
 float a=aim,f=sinf(a),g=cosf(a),bob=.085f*sinf(walk*2);
 auto mech=[&](float x,float y,float z,float w,float h,float d,int c,int k=1,float p=0){
 put(s.x+x*g+z*f,y+bob,s.z+z*g-x*f,w,h,d,c,k,a,p);};
 mech(0,1.33,0,1.44,1.42,1.11,Ink);
 mech(0,1.62,.13,1.61,.91,1.22,Sun);
 mech(0,2.31,0,1.33,.99,1.12,Sun);
 mech(0,2.29,.34,1.39,.51,.62,Ink);
 mech(0,2.32,.66,.97,.15,.07,Ice);
 mech(0,2.84,0,.23,.05,.99,Milk);
 mech(0,1.52,.77,.56,.37,.11,Ink);mech(0,1.55,.84,.35,.17,.07,Ice);
 for(int j=-1;j<=1;j+=2){
 float z=j*.33f*sinf(walk);
 mech(j*.5,.57,z,.65,.82,.77,Slate);mech(j*.5,.31,z+.1,.82,.48,1.09,Sun);
 mech(j*.5,.19,z+.1,.85,.19,1.1,Ink);mech(j*1.1,1.93,0,.78,.85,1.12,Sun);
 mech(j*1.12,1.94,.04,.82,.21,1.18,Milk);mech(j*1.13,1.28,.45,.69,.79,1,Slate);
 mech(j*1.14,1.3,.96,.58,.63,.23,Ink);mech(j*1.14,1.3,1.09,.36,.34,.06,s.gun?Red:Ice);
 mech(j*.54,1.66,-.66,.48,1.12,.53,Slate);mech(j*.54,1.55,-.94,.28,.63,.09,Ice);}
 if(s.pulse>6.48f){
 float radius=(7-s.pulse)*17;
 for(int i=0;i<48;i++){float ang=i*.1309f;
 put(s.x+sinf(ang)*radius,.39,s.z+cosf(ang)*radius,.14*radius,.11,.21,Ice,0,ang);}}
 if(s.shield>0)for(int j=0;j<12;j++){float ang=j*.524f+s.time;
 put(s.x+sinf(ang)*1.84,.32,s.z+cosf(ang)*1.84,.6,.11,.15,Ice,1,ang);}
 if(beam>0){for(int j=-1;j<=1;j+=2)mech(j*.58,1.36,range*.5,.12,.14,range,s.gun?Sun:Ice,0);
 put(s.x+range*f,1.4,s.z+range*g,1,1,1,Milk,3);}
 for(int i=0;i<nu;i++){auto&u=units[i];if(u.hp<=0)continue;
 float x=u.x,z=u.z,y=2+.25*sinf(s.time*4+i),k=u.type==2?2:1;
 if(!u.type){put(x,.58,z,.42,1,.44,i%2?Pink:Teal,1);put(x,1.29,z,.5,.5,.5,0xe7ad84,3);put(x,1.5,z,.55,.27,.54,Ink,1);continue;}
 put(x,y,z,1.42*k,.92*k,1.27*k,Ink,1,u.a);
 put(x,y+.42*k,z,1.33*k,.38*k,1.24*k,Red,1,u.a);
 put(x+.67*k*sinf(u.a),y,z+.67*k*cosf(u.a),.85*k,.26*k,.16*k,Red,1,u.a);
 for(int j=-1;j<=1;j+=2){
 float px=x+j*k*cosf(u.a),pz=z-j*k*sinf(u.a);
 put(px,y,pz,.97*k,.36*k,.97*k,Red,2);
 put(px,y+.23*k,pz,.76*k,.1,.76*k,Ink,2);
 put(px,y+.32*k,pz,.88*k,.05,.14,Milk,0,s.time*24);}
 }
 for(auto&p:fx)if(p.t>0){float k=p.size*minf(1,p.t*3);
 put(p.x,p.y+(p.kind==2?.55:0),p.z,k,k,k,p.color,p.kind?3:0,p.t*4,p.t*3);}
 }
};
}
