shader_type spatial;
#include "common.gdshaderinc"
#include "stoff.gdshaderinc"
uniform sampler2D luft : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 org = vec3(0.);
varying vec4 vWin; varying flat vec2 vK; varying flat vec3 vExt; varying vec3 vW; varying vec3 vWn;
void vertex() { vWin = CUSTOM0; vK = CUSTOM0.zw; vExt = CUSTOM1.xyz; vW = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; vWn = NORMAL; }
float bx(vec2 p, vec2 a, vec2 b, float e) { vec2 q = smoothstep(a - e, a + e, p) * (1. - smoothstep(b - e, b + e, p)); return q.x * q.y; }
      vec3 facade(vec3 base, vec3 vv, vec3 cam, inout float ro, inout float me, inout float gl, inout float bmp, inout vec3 em, inout vec2 re){
        float kd=floor(vK.x+.5),sd=vK.y;vec2 p=vWin.xy;float d=length(vv),e=clamp(d*.0012,.004,.12),nr=1.-smoothstep(25.,90.,d);
        float ly=kd==5.||kd==7.?STEIN:kd==8.?KLINKER:PUTZ;vec2 uw=p/(ly==STEIN?1.9:ly==KLINKER?1.35:2.4)+vec2(sd*.37,0.);vec3 ma=stoff(ly,uw),rr=rel(ly,uw);re=rr.xy;ro=clamp(rr.z,.6,.95);bmp=1.;
        float na=1.-smoothstep(6.,26.,d);
        float n=mix(.5,fbm(vec3(p*.7,sd)),1.-smoothstep(60.,160.,d)),f=clamp(ma.g*.5,0.,1.);if(ly==KLINKER)base=mix(base,vec3(dot(base,vec3(.33))),.45);vec3 c=base*(.92+.16*n)*(ly==PUTZ?mix(vec3(1.),ma,.75):ma*1.08);
        if(kd==4.){float r=fract(p.x*3.4);re=vec2((smoothstep(.0,.2,r)-smoothstep(.5,.7,r)-.5)*.5*nr,0.);c=base*(.9+.12*n);ro=.55;me=.25;}
        float pl=1.-smoothstep(.55-e,.55+e,p.y);if(kd<3.5||kd==8.)c=mix(c,vec3(.25,.24,.225)*(.8+.4*f),pl);
        c*=1.-.28*smoothstep(1.4,0.,p.y)*(.5+n); 
        c*=1.-.3*smoothstep(.5,0.,vExt.x-p.y)*step(p.y,vExt.x+.02);
        if(kd<.5||kd==6.)return c;
        bool hall=kd==4.;vec2 cs=hall?vec2(5.2,3.9):kd==7.?vec2(4.6,8.):vec2(2.75,2.85);float nx=max(1.,floor(vExt.z/cs.x));float w=vExt.z/nx;float u=p.x+vExt.z*.5;float cx=floor(u/w),fl=floor((p.y-.15)/cs.y);vec2 lc=vec2(u-(cx+.5)*w,p.y-.15-fl*cs.y);
        float h1=h21(vec2(cx+sd*7.,fl+sd)),h2=h21(vec2(cx*3.+sd,fl*5.+1.));vec2 a=hall?vec2(-1.8,2.3):kd==7.?vec2(-.62,2.2):vec2(-.56,.95),b=hall?vec2(1.8,3.3):kd==7.?vec2(.62,6.4):vec2(.56,2.3);
        if(kd!=7.&&!hall&&h2>.82){a.x=-.95;b.x=.95;}
        float topl=vExt.x;bool attic=(fl+1.)*cs.y>vExt.x+.35;float room=step(fl*cs.y+b.y+.15,vExt.x);if(attic){room=step(abs(p.x),.95)*step(fl*cs.y+b.y+.9,vExt.y);lc.x=p.x;}
        bool door=!hall&&fl<.5&&kd<3.5&&abs(cx-floor(nx*.5*(.4+fract(sd*3.7))))<.5&&fract(sd*9.1)<vExt.z*.11;if(door&&fl<.5){a=vec2(-.52,-.15);b=vec2(.52,2.1);}
        bool gate=hall&&fl<.5&&h1>.72;if(gate){a=vec2(-1.8,-.2);b=vec2(1.8,3.3);}
        if(vExt.z<1.6)room=0.;if(h1<.1&&!door)room=0.;
        if(room>.5){
          float o=bx(lc,a-.09,b+.09,e),i=bx(lc,a,b,e);vec3 fr=kd==7.?base*1.5:kd==5.?vec3(.42,.4,.38):vec3(.82,.81,.77);if(!hall)c=mix(c,fr*(.85+.2*n),o*.9);
          float sl=bx(lc,vec2(a.x-.16,a.y-.16),vec2(b.x+.16,a.y-.07),e);if(!door&&!hall)c=mix(c,vec3(.33,.32,.31),sl);c*=1.-.45*bx(lc,vec2(a.x-.1,a.y-.34),vec2(b.x+.1,a.y-.16),.06)*step(.5,float(!door));
          vec3 g;if(door||gate){vec3 dc=mix(vec3(.30,.17,.10),mix(vec3(.17,.24,.20),vec3(.55,.55,.56),step(.7,h2)),step(.4,h2));vec2 q=(lc-a)/(b-a);float pn=gate?smoothstep(.0,.12,abs(fract(q.y*7.)-.5)):1.-.4*bx(fract(q*vec2(1.,3.)),vec2(.18,.12),vec2(.82,.88),.03);g=dc*pn;}
          else{ 
            vec3 vd=normalize(cam-vW);vec3 tx=normalize(vec3(-vWn.z,0.,vWn.x));vec2 sh=-vec2(dot(vd,tx),vd.y)/max(dot(vd,vWn),.18);vec2 q=lc+sh*.13;vec2 s=(lc-a)/(b-a);float wd=b.x-a.x;
            float mu=kd==7.?.05:.045;float bar=1.-smoothstep(mu,mu+e,abs(lc.x));if(wd>1.7&&!hall)bar=max(1.-smoothstep(mu,mu+e,abs(abs(lc.x)-.32)),0.);if(hall)bar=1.-smoothstep(.03,.03+e,abs(fract(lc.x/.9)-.5)*.9);float ed=1.-bx(lc,a+.065,b-.065,e);float fm=max(bar,ed);
            vec2 r=(lc+sh*.9-a)/(b-a);float lit=step(.55,h2*.6+h1*.4);vec3 inn=mix(vec3(.03,.034,.04),vec3(.075,.066,.055),smoothstep(0.,1.,r.y));float cu=step(.45,h1)*step(abs(abs(r.x-.5)-.42),.16);inn=mix(inn,vec3(.5,.47,.42)*(.6+.4*na*sin(lc.x*60.)),cu*.6);
            float ro_=step(.62,h21(vec2(cx+sd,fl+3.)))*(.25+.75*h21(vec2(fl,cx+sd)));float sht=hall||kd==7.?0.:step(1.-ro_*.9,s.y);vec3 ru=vec3(.62,.6,.56)*mix(.94,.75+.25*smoothstep(0.,.3,fract(lc.y*19.)),na);
            g=mix(inn,fr*1.02,fm);g=mix(g,ru,sht);float glass=(1.-fm)*(1.-sht);gl=glass*i;{vec3 rf=reflect(-vd,normalize(vWn+.02*(vec3(h1,h2,h1*h2)-.4)));float fr2=.12+.75*pow(1.-clamp(dot(vd,vWn),0.,1.),3.);float wo=fbm(vec3(rf.xz*3./max(rf.y+.35,.2),sd));vec3 hi=mix(vec3(.10,.10,.09),mix(vec3(.30,.44,.62),vec3(.8,.84,.88),smoothstep(.45,.7,wo)),smoothstep(-.02,.12,rf.y+.06*wo));em+=hi*fr2*glass*i*max(0.,1.-night)*.75;}em+=glass*i*lit*night*mix(vec3(1.5,.82,.34),vec3(.8,.95,1.2),step(.88,h1))*(.35+.65*r.y)*(cu>.5?.75:1.)*(.5+.6*h1);
            g*=1.-.6*(1.-smoothstep(0.,.16,b.y-lc.y))-.3*(1.-smoothstep(0.,.1,lc.x-a.x));}
          c=mix(c,g,i);bmp*=1.-max(i,o);}
        return c;}
      vec3 roof(vec3 base, vec3 vv, inout float ro, inout float bmp, inout vec2 re){vec2 p=vWin.xy;float d=length(vv),nr=1.-smoothstep(12.,60.,d);vec3 c=base;float na=1.-smoothstep(30.,140.,d);if(org.z>.5){vec2 g=(vW.xz-org.xy)/256.;c=mix(texture(luft,g).rgb,textureLod(luft,g,3.5).rgb,na*.8);}c=photo(c);
        float ly=vWn.y>.96?SCHOTTER:c.r>c.b*1.9?ZIEGEL:SCHIEFER;vec2 u=p/(ly==SCHIEFER?1.7:2.4);vec3 ma=stoff(ly,u),rr=rel(ly,u);c*=mix(vec3(1.),vec3(dot(ma,vec3(.33))),ly==SCHOTTER?.5:1.);if(ly!=SCHOTTER)c=mix(c,mix(vec3(.16,.165,.175),vec3(.34,.12,.07),step(8.5,ly))*ma,na*.45);re=rr.xy;ro=clamp(rr.z,.5,.95);bmp=1.;return c*1.05;}
void fragment() {
	float ro = .88, me = 0., gl = 0., bmp = 0.; vec2 re = vec2(0.); vec3 em = vec3(0.), bc = lin(COLOR.rgb), T = normalize(vec3(-vWn.z, 0., vWn.x) + vec3(1e-4, 0., 0.)), B = normalize(cross(vWn, T)); if (B.y < 0.) B = -B;
	ALBEDO = vWin.z > 90. ? roof(bc, VERTEX, ro, bmp, re) : vWin.z > 80. ? bc : facade(bc, VERTEX, CAMERA_POSITION_WORLD, ro, me, gl, bmp, em, re);
	ROUGHNESS = mix(ro, .08, gl); METALLIC = me; EMISSION = em; SPECULAR = mix(.3, .5, gl);
	NORMAL = kipp(NORMAL, T, B, re * bmp * .9, VIEW_MATRIX);
}
