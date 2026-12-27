shader_type spatial;
#include "common.gdshaderinc"
uniform sampler2D luft : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 org = vec3(0.);
varying vec4 vWin; varying vec3 vExt; varying vec3 vW; varying vec3 vWn;
void vertex() { vWin = CUSTOM0; vExt = CUSTOM1.xyz; vW = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; vWn = NORMAL; }
float bx(vec2 p, vec2 a, vec2 b, float e) { vec2 q = smoothstep(a - e, a + e, p) * (1. - smoothstep(b - e, b + e, p)); return q.x * q.y; }
      vec3 facade(vec3 base, vec3 vv, vec3 cam, inout float ro, inout float me, inout float gl, inout float bmp, inout vec3 em){
        float kd=floor(vWin.z+.5),sd=vWin.w;vec2 p=vWin.xy;float d=length(vv),e=clamp(d*.0012,.004,.12),nr=1.-smoothstep(25.,90.,d);
        float n=fbm(vec3(p*.7,sd)),f=mix(.5,fbm(vec3(p*7.,sd)),nr);float na=1.-smoothstep(6.,26.,d),nb=1.-smoothstep(12.,60.,d);vec3 c=base*(.86+.18*n+.14*(f-.5));bmp=f*.004*nr;
        if(kd==5.||kd==7.){ 
          vec2 q=p*vec2(2.3,4.4);q.x+=.5*mod(floor(q.y),2.)+.35*h21(vec2(floor(q.y),sd));vec2 id=floor(q),g=fract(q);float jo=min(min(g.x,1.-g.x)*.6,min(g.y,1.-g.y));float mo=smoothstep(.03,.09,jo);c=mix(base*1.3,base*(.8+.4*h21(id+sd))*(.85+.3*f),mix(.88,mo,nb));bmp=mo*.02*nb;}
        if(kd==8.){vec2 q=p*vec2(4.,13.);q.x+=.5*mod(floor(q.y),2.);vec2 g=fract(q);float mo=step(.05,g.x)*step(.12,g.y);c=mix(vec3(.55,.52,.48),base*mix(1.,.75+.5*h21(floor(q)),nb),mix(.84,mo,na));}
        if(kd==4.){float r=fract(p.x*3.4);bmp=smoothstep(.1,.25,r)*(1.-smoothstep(.55,.7,r))*.03*nr;c=base*(.9+.12*n);ro=.55;me=.25;}
        float pl=1.-smoothstep(.55-e,.55+e,p.y);if(kd<3.5||kd==8.)c=mix(c,vec3(.17,.165,.16)*(.8+.5*f),pl);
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
          vec3 g;if(door||gate){vec3 dc=mix(vec3(.24,.13,.08),mix(vec3(.12,.17,.14),vec3(.5,.5,.52),step(.7,h2)),step(.4,h2));vec2 q=(lc-a)/(b-a);float pn=gate?smoothstep(.0,.12,abs(fract(q.y*7.)-.5)):1.-.4*bx(fract(q*vec2(1.,3.)),vec2(.18,.12),vec2(.82,.88),.03);g=dc*pn;}
          else{ 
            vec3 vd=normalize(cam-vW);vec3 tx=normalize(vec3(-vWn.z,0.,vWn.x));vec2 sh=-vec2(dot(vd,tx),vd.y)/max(dot(vd,vWn),.18);vec2 q=lc+sh*.13;vec2 s=(lc-a)/(b-a);float wd=b.x-a.x;
            float mu=kd==7.?.05:.045;float bar=1.-smoothstep(mu,mu+e,abs(lc.x));if(wd>1.7&&!hall)bar=max(1.-smoothstep(mu,mu+e,abs(abs(lc.x)-.32)),0.);if(hall)bar=1.-smoothstep(.03,.03+e,abs(fract(lc.x/.9)-.5)*.9);float ed=1.-bx(lc,a+.065,b-.065,e);float fm=max(bar,ed);
            vec2 r=(lc+sh*.9-a)/(b-a);float lit=step(.55,h2*.6+h1*.4);vec3 inn=mix(vec3(.02,.022,.026),vec3(.055,.045,.035),smoothstep(0.,1.,r.y));float cu=step(.45,h1)*step(abs(abs(r.x-.5)-.42),.16);inn=mix(inn,vec3(.5,.47,.42)*(.6+.4*na*sin(lc.x*60.)),cu*.6);
            float ro_=step(.62,h21(vec2(cx+sd,fl+3.)))*(.25+.75*h21(vec2(fl,cx+sd)));float sht=hall||kd==7.?0.:step(1.-ro_*.9,s.y);vec3 ru=vec3(.62,.6,.56)*mix(.94,.75+.25*smoothstep(0.,.3,fract(lc.y*19.)),na);
            g=mix(inn,fr*1.02,fm);g=mix(g,ru,sht);float glass=(1.-fm)*(1.-sht);gl=glass*i;em+=glass*i*lit*night*mix(vec3(1.5,.82,.34),vec3(.8,.95,1.2),step(.88,h1))*(.35+.65*r.y)*(cu>.5?.75:1.)*(.5+.6*h1);
            g*=1.-.6*(1.-smoothstep(0.,.16,b.y-lc.y))-.3*(1.-smoothstep(0.,.1,lc.x-a.x));}
          c=mix(c,g,i);bmp=mix(bmp,-.02*(1.-gl),i);}
        return c;}
      vec3 roof(vec3 base, vec3 vv, inout float ro, inout float bmp){vec2 p=vWin.xy;float d=length(vv),nr=1.-smoothstep(12.,60.,d);vec3 c=base;if(org.z>.5){vec2 g=(vW.xz-org.xy)/256.;c=texture(luft,g).rgb;}c=photo(c);
        float sl=1.-vWn.y;if(sl>.04){vec2 q=p*vec2(3.3,3.);q.x+=.5*mod(floor(q.y),2.);vec2 g=fract(q);float t=smoothstep(0.,.25,g.y)*(.7+.3*smoothstep(0.,.15,min(g.x,1.-g.x)));c*=mix(1.,.62+.5*t*(.8+.4*h21(floor(q))),nr);bmp=t*.03*nr;ro=.7;}else{c*=mix(1.,.8+.4*fbm(vec3(p*5.,2.)),nr);ro=.93;}return c*1.05;}
      
void fragment() {
	float ro = .88, me = 0., gl = 0., bmp = 0.; vec3 em = vec3(0.), bc = lin(COLOR.rgb);
	ALBEDO = vWin.z > 90. ? roof(bc, VERTEX, ro, bmp) : vWin.z > 80. ? bc : facade(bc, VERTEX, CAMERA_POSITION_WORLD, ro, me, gl, bmp, em);
	ROUGHNESS = mix(ro, .06, gl); METALLIC = me; EMISSION = em; SPECULAR = mix(.35, .7, gl);
	if (gl < .5 && abs(bmp) > 0.) NORMAL = bump(NORMAL, VERTEX, bmp, .8 * (1. - smoothstep(8., 32., length(VERTEX)))); else if (gl > .5) NORMAL = normalize(NORMAL + .012 * (n3(vWin.xyz * 3.) - .5));
}
