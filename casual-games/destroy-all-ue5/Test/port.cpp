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
void* state(){return &city.s;}
void* data(){return city.shapes;}
int draw(int layer){if(!layer)city.terrain();else if(layer==1)city.buildings();else city.actors();return city.n;}
int version(){return city.version;}
}
