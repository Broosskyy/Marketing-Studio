#include "../Source/DestroyAll/City.h"
#include <cassert>
#include <cstdio>
static DA::City game;
int main(){
 auto& c=game;
 auto& s=c.s;
 c.init();
 c.terrain();assert(c.n>100);
 c.buildings();assert(c.n>1000&&c.n<40000);
 for(int i=0;i<4800&&!s.phase;i++)c.step(1.f/60,0,0,0,1,0);
 assert(s.phase==2);
 c.init();assert(s.hp==100&&s.phase==0&&s.xp==0);
 for(int i=0;i<105;i++)c.step(1.f/60,0,0,-1,-1,5);
 assert(s.cores==1&&s.record>=10&&s.shield>0);
 for(int i=0;i<120;i++)c.step(1.f/60,0,-1,0,-1,11);
 assert(s.gun&&s.parts>=12);
 float parts=s.parts;
 c.step(1.f/60,0,0,0,1,32);
 assert(s.upgrade==1&&s.parts<=parts-10);
 int frames=0;
 for(int j=0;j<20;j++){
  c.init();
  for(int i=0;i<4500&&!s.phase;i++){
   float a=i*.005f+j;
   c.step(1.f/60,sinf(a),cosf(a),sinf(a*2),cosf(a*2),47);
   assert(std::isfinite(s.x)&&std::isfinite(s.z)&&s.cores<=3&&s.level>=1);
   c.actors();assert(c.n<4000);
   if(i%30==0){c.buildings();assert(c.n<40000);}
   frames++;
  }
 }
 std::printf("Passed. %d simulation steps plus restart, death, combo, shield, upgrade and weapon checks.\n",frames);
}
