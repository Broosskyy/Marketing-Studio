#pragma once
namespace DA {
// Normalized lofts. Each ring defines height, half-width, depth and longitudinal offset.
struct Point3 {float x,y,z;};
struct Profile {
 Point3 points[360]; int count;
 void triangle(Point3 a,Point3 b,Point3 c){
  points[count++]=a;points[count++]=b;points[count++]=c;
 }
 void build(int kind){
  count=0;
  if(kind==6){
   // Folded, tapered palm leaf with a central rib and slit edges.
   for(int side=-1;side<=1;side+=2)for(int j=0;j<12;j++){
    auto leaf=[&](int i,float edge){
     float t=i/12.f;
     float width=(1-t)*(.23f+1.23f*t);
     return Point3{side*width*edge,1.12f*t-1.6f*t*t-.14f*edge,t-.5f};
    };
    Point3 a=leaf(j,0),b=leaf(j+1,0),c=leaf(j,1),d=leaf(j+1,.84f);
    if(side==1){triangle(a,b,c);triangle(c,b,d);}
    else{triangle(a,c,b);triangle(c,d,b);}
   }
   return;
  }
  struct Ring{float y,w,d,z;};
  const Ring armor[]={{-.5,.29,.39,-.06},{-.27,.47,.48,0},{.21,.5,.49,0},{.43,.39,.41,.035},{.5,.24,.31,.06}};
  const Ring cabin[]={{-.5,.5,.5,0},{-.39,.495,.49,0},{.35,.39,.307,-.057},{.46,.355,.27,-.06},{.5,.30,.21,-.06}};
  const Ring* rings=kind==5?cabin:armor;
  auto point=[&](int level,int corner){
   const auto& r=rings[level];
   float a=corner*.5235987756f;
   auto curve=[](float v){return (v<0?-1.f:1.f)*sqrtf(absf(v));};
   return Point3{r.w*curve(sinf(a)),r.y,r.z+r.d*curve(cosf(a))};
  };
  for(int j=0;j<12;j++){
   for(int i=0;i<4;i++){
    Point3 a=point(i,j),b=point(i,j+1),c=point(i+1,j),d=point(i+1,j+1);
    triangle(a,b,c);triangle(c,b,d);
   }
   triangle({0,-.5f,0},point(0,j+1),point(0,j));
   triangle({0,.5f,0},point(4,j),point(4,j+1));
  }
 }
};
}
