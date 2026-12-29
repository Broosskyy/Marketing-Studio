shader_type spatial;
render_mode unshaded, cull_front, depth_draw_never, fog_disabled, shadows_disabled;
#include "common.gdshaderinc"
uniform vec4 top : source_color; uniform vec4 hor : source_color; uniform vec4 sc; uniform vec3 sd = vec3(0., 1., 0.);
uniform float stars = 0.; uniform float moon = 0.; uniform float storm = 0.; uniform float wolken = 0.; uniform float blitz = 0.;
varying vec3 dn;
void vertex() { dn = VERTEX; }
void fragment() { vec3 n = normalize(dn); float y = max(n.y, 0.); vec3 c;
	float sa=max(dot(n,normalize(sd)),0.);c=mix(hor.rgb,top.rgb,1.-exp(-y*3.4));c+=sc.rgb*(pow(max(sa, 0.),900.)*14.+pow(max(sa, 0.),40.)*.22+pow(max(sa, 0.),6.)*.1);
      vec2 w=n.xz/(y+.09);float a1=fbm(vec3(w*.55+TIME*.004,3.)),a2=fbm(vec3(w*1.9-TIME*.006,TIME*.004));float cv=smoothstep(.5,.78,a1*.72+a2*.4)*smoothstep(.015,.16,y);float sh=fbm(vec3(w*.55+normalize(sd.xz+1e-4)*.13+TIME*.004,3.));vec3 lc=hor.rgb*.75+sc.rgb*(.34+.5*smoothstep(.1,-.12,sh-a1))+top.rgb*.25;c=mix(c,lc*mix(1.25,.9,smoothstep(-.1,.1,sh-a1)),cv*.86);c.g=mix(c.g,max(c.g,(c.r+c.b)*.49),clamp(1.2-night,0.,1.)*.8*smoothstep(.45,.8,c.r/max(c.b,.001)));
      if(wolken>0.){float b=fbm(vec3(w*.4+TIME*.012,8.))*.6+a2*.4;vec3 gr=mix(hor.rgb*.42+top.rgb*.12,hor.rgb*.85+vec3(.02),b);gr=mix(vec3(dot(gr,vec3(.33))),gr,.4);gr+=min(night,1.)*(vec3(.075,.045,.05)*(.35+b)*exp(-y*1.3)+vec3(.02,.022,.035)*b);c=mix(c,gr+blitz*vec3(.5,.55,.8)*(.3+b),wolken);cv=mix(cv,1.,wolken);}
      vec3 q=n*95.;float s=h31(floor(q));c+=(1.-cv)*stars*step(.985,s)*smoothstep(.3,.05,length(fract(q)-.5))*(1.5+sin(TIME*3.+s*900.))*smoothstep(.08,.4,y);vec3 m=normalize(vec3(-.42,.5,-1.));float a=dot(n,m);c+=(1.-cv*.8)*(1.-wolken)*moon*(smoothstep(.9992,.9994,a)*vec3(2.2,2.,1.7)*(.7+.5*n3(n*60.))+pow(max(a,0.),90.)*vec3(.16,.16,.22));
      if(stars>.05&&wolken<.9){vec3 g=normalize(vec3(.55,.42,.72));float e=dot(n,g),f=fbm(n*7.),z=fbm(n*19.+4.);float ba=exp(-e*e*26.)*(.35+f);c+=(1.-cv)*(1.-wolken)*stars*smoothstep(.04,.45,y)*(vec3(.13,.11,.2)*ba*(.5+z)+vec3(.12,.05,.09)*ba*ba*smoothstep(.5,.8,z));c+=(1.-cv)*(1.-wolken)*stars*step(.955,h31(floor(n*170.)))*smoothstep(.42,.08,length(fract(n*170.)-.5))*ba*1.3;}
      if(storm>0.){float b=fbm(vec3(n.xz/(y+.2)*2.,TIME*.3));c+=storm*vec3(.3,.06,.6)*pow(max(b, 0.),2.)*2.;}c=mix(c,hor.rgb,smoothstep(.012,-.02,n.y));
	ALBEDO = c; }
