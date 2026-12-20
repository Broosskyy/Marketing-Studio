#include "../Source/DestroyAll/City.h"
DA::City city;
extern "C" {
void init(){city.init();}
void step(float dt,float x,float z,float a,float b,int keys){city.step(dt,x,z,a,b,keys);}
void* state(){return &city.s;}
void* data(){return city.shapes;}
int draw(int layer){if(!layer)city.terrain();else if(layer==1)city.buildings();else city.actors();return city.n;}
int version(){return city.version;}
}
