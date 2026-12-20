#include "../Source/DestroyAll/City.h"
#include "../Source/DestroyAll/Profiles.h"
#include <cassert>
#include <cstdio>
static DA::City game;
int main(){
 auto& c=game;
 auto& s=c.s;
 c.init();
 for(int kind=4;kind<=6;kind++){
  DA::Profile profile;
  profile.build(kind);
  assert(profile.count>0&&profile.count<=360&&profile.count%3==0);
  for(int i=0;i<profile.count;i++)assert(std::isfinite(profile.points[i].x));
 }
 c.camera(1,1.57079633f,-4,1);
 assert(c.view.pitch>=.079&&c.view.radius==5);
 c.control(.016f,0,0,0,true,false);
 assert(c.view.facing==0);
 c.control(.016f,0,1,0,false,true);
 assert(s.x>0&&std::abs(s.z)<.001f&&c.view.facing==c.view.yaw);
 c.camera(1,0,5,50);
 assert(c.view.radius==24&&c.view.pitch<1.2);
 c.init();
 c.nu=0;
 c.carCount=c.count=0;
 // A high camera can see over a car even when it obstructs the actual gun.
 c.add(DA::Tower,0,-10,3,2,6,100,DA::Slate);
 c.add(DA::Car,0,-4,2,2,1.9f,40,DA::Red);
 c.point({0,5,2,0,-.35f,-.93675f},0);
 assert(int(c.sight.kind)==DA::Car&&c.sight.z>-3.1f);
 c.point({0,5,2,0,0,-1},0);
 assert(int(c.sight.kind)==DA::Tower&&c.sight.y>4.9f);
 c.control(.016f,0,0,129,false,true);
 assert(c.obj[0].hp==82&&c.obj[1].hp==40&&c.sight.impactY>4.9f);
 s.x=1.65f; // Align camera and gun horizontally for the near-miss test.
 c.point({1.65f,5,2,0,0,-1},0);
 assert(!c.sight.kind);
 c.point({1.65f,5,2,0,0,-1},.24f);
 assert(int(c.sight.kind)==DA::Tower);
 c.init();c.nu=c.carCount=c.count=0;
 c.unit(1,1,-7);
 c.control(.016f,0,0,64,false,false);
 assert(c.feedback.locked==1&&c.units[0].hp<48);
 c.add(DA::Tower,0,-4,4,1,5,100,DA::Slate);
 c.control(.016f,0,0,64,false,false);
 assert(c.feedback.locked==0);
 c.unit(1,5,-7);c.unit(1,10,-7);
 s.upgrade=2;
 c.discharge(1,-7);
 assert(c.arcs[1].time>0&&c.units[1].hp<48&&c.units[2].hp<48);
 c.init();
 assert(c.carCount==128&&c.count<1000&&c.nu<128);
 int reactors=0;
 for(int i=0;i<c.count;i++)if(c.obj[i].type==DA::Core)reactors++;
 assert(reactors==6);
 auto& car=c.obj[c.carIds[0]];
 float previous=car.z;
 c.step(.01f,0,0,0,-1,0);
 assert(car.z!=previous);
 for(int x=-96;x<=96;x+=24)for(int z=-96;z<=96;z+=24){
  s.x=x;s.z=z;
  c.buildings(true);assert(c.n>0&&c.n<40000);
  c.buildings();assert(c.n>0&&c.n<40000);
 }
 // Skills must be gated and the flight path of the orbital salvo must
 // stay fixed if the user turns or changes the loadout during a cast.
 c.init();c.count=c.nu=c.carCount=0;
 assert(!c.equip(1)&&!c.equip(2)&&!c.equip(3));
 c.add(DA::Drum,0,-15,1,1,1.5,10,DA::Red);
 c.step(.01,0,0,0,-1,c.Ultimate);
 assert(c.special.active==1&&c.special.charge==0&&s.broken==0);
 s.level=2;assert(c.equip(1));
 for(int i=0;i<66;i++)c.step(1.f/60,0,0,1,0,c.Ultimate);
 assert(c.special.stage==3&&s.broken==1&&c.special.charge==3);
 c.init();c.count=c.nu=c.carCount=0;
 c.add(DA::Tower,0,-5,2,2,3,80,DA::Ink);
 c.add(DA::Tower,0,-11,2,2,3,80,DA::Ink);
 c.add(DA::Tower,4,-11,2,2,3,80,DA::Ink);
 c.step(.01,0,0,0,-1,c.Prism);assert(s.gun==0);
 s.level=3;c.step(.01,0,0,0,-1,c.Prism|1);
 assert(s.gun==2&&c.obj[0].hp==42&&c.obj[1].hp==42&&c.obj[2].hp==80);
 c.init();c.count=c.nu=c.carCount=0;
 s.level=2;assert(c.equip(1));c.unit(1,0,-7);
 c.step(.01,0,0,0,-1,c.Ultimate);
 assert(s.shield==25&&c.units[0].z==-7);
 c.init();c.count=c.nu=c.carCount=0;
 s.level=4;assert(c.equip(2));c.unit(1,0,-8);
 for(int i=0;i<25;i++)c.step(1.f/60,0,0,1,0,c.Ultimate);
 assert(s.kills==1&&c.special.charge==8);
 for(int dodge=0;dodge<2;dodge++){
  c.init();c.count=c.nu=c.carCount=0;c.unit(3,0,-10);c.units[0].t=0;
  c.step(.01,0,0,0,-1,0);assert(c.special.warning>1);
  for(int i=0;i<74;i++)c.step(1.f/60,dodge,0,1,0,0);
  assert(s.hp==(dodge?100:82));
 }
 c.init();s.points=16;
 for(int i=0;i<3;i++){
  for(int j=0;j<5;j++)assert(c.spend(i));
  assert(!c.spend(i));
 }
 assert(s.points==1&&s.shield==125);
 c.init();
 c.buildings(true);assert(c.n>1000&&c.n<40000);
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
   assert(std::isfinite(s.x)&&std::isfinite(s.z)&&s.cores<=6&&s.level>=1);
   c.actors();assert(c.n<4000);
   if(i%30==0){c.buildings();assert(c.n<40000);}
   frames++;
  }
 }
 std::printf("Passed. %d simulation steps plus restart, death, combo, shield, upgrade and weapon checks.\n",frames);
}
