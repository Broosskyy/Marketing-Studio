#include "../Source/DestroyAll/City.h"
#include "../Source/DestroyAll/Profiles.h"
DA::Profile profileMesh;
DA::City city;
extern "C" {
void* profile(int kind){profileMesh.build(kind);return profileMesh.points;}
int profileSize(){return profileMesh.count*3;}
void init(){city.init();}
void step(float dt,float x,float z,float a,float b,int keys){city.step(dt,x,z,a,b,keys);}
void* orbit(float dt,float yaw,float pitch,float distance){city.camera(dt,yaw,pitch,distance);return &city.view;}
void control(float dt,float side,float forward,int keys,int freeLook,int steer){city.control(dt,side,forward,keys,freeLook,steer);}
float heading(){return city.aim;}
float stride(){return city.walk;}
float flash(){return city.beam;}
void* feedback(){return &city.feedback;}
void* enemies(){return city.units;}
int enemyCount(){return city.nu;}
void* blasts(){return city.blasts;}
int blastCount(){return city.blastIndex;}
int upgrade(int skill){return city.spend(skill);}
void* state(){return &city.s;}
void* data(){return city.shapes;}
int draw(int layer){if(!layer)city.terrain();else if(layer==1)city.buildings(true);else city.actors(true);return city.n;}
int version(){return city.version;}
}

extern "C" float* targets(){
 static float locations[12];
 for(float& v:locations)v=999;
 int n=0;
 for(int i=0;i<city.count&&n<12;i++){
  const auto& o=city.obj[i];
  if(o.type==DA::Core&&o.hp>0){
   locations[n++]=o.x;locations[n++]=o.z;
  }
 }
 return locations;
}
extern "C" void* sight(){return &city.sight;}
extern "C" void point(float x,float y,float z,float dx,float dy,float dz,float tolerance){
 city.point({x,y,z,dx,dy,dz},tolerance);
}
extern "C" void* special(){return &city.special;}
extern "C" void* arcs(){return city.arcs;}
extern "C" int equip(int slot){return city.equip(slot);}
