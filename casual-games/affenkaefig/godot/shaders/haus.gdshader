shader_type spatial;
#include "common.gdshaderinc"
#include "stoff.gdshaderinc"
#include "laterne.gdshaderinc"
uniform sampler2D luft : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 org = vec3(0.);
uniform int hn = 0; uniform vec4 ha[8]; uniform vec4 hb[8]; uniform float hc[8];
varying flat float vH; varying vec4 vWin; varying flat vec2 vK; varying flat vec3 vExt; varying vec3 vW; varying vec3 vWn;
void vertex() { vWin = CUSTOM0; vK = CUSTOM0.zw; vExt = CUSTOM1.xyz; vW = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; vWn = NORMAL; vH = -1.; if (length(vW.xz - vec2(-1455., -704.)) < 12.5) vK.x = 10.;
	vec2 mi = CUSTOM0.z > 80. || CUSTOM0.w > 80. ? vW.xz : vW.xz - vec2(-NORMAL.z, NORMAL.x) * CUSTOM0.x; // Wandmitte: alle Ecken einer Wand entscheiden gleich
	for (int i = 0; i < hn; i++) { vec2 q = mi - ha[i].xy; if (abs(dot(q, ha[i].zw)) < hb[i].x + 2.6 && abs(dot(q, vec2(-ha[i].w, ha[i].z))) < hb[i].y + 2.6) vH = float(i); } }
float bx(vec2 p, vec2 a, vec2 b, float e) { vec2 q = smoothstep(a - e, a + e, p) * (1. - smoothstep(b - e, b + e, p)); return q.x * q.y; }
// Was sich in der Scheibe spiegelt: Himmel mit Wolken, unten die Haeuser gegenueber
vec3 spiegel(vec3 rf, float z, float d) { float az = atan(rf.z, rf.x) * 5. + z * 3., sk = mix(.04 + .2 * h21(vec2(floor(az), 3.)), .13, smoothstep(30., 70., d)), wo = fbm(vec3(rf.xz * 3. / max(rf.y + .35, .2), z));
	vec3 hi = mix(mix(vec3(.62, .70, .80), vec3(.24, .40, .64), smoothstep(.05, .7, rf.y)), vec3(.92, .94, .96), smoothstep(.45, .7, wo)), ha_ = mix(vec3(.10, .09, .08), vec3(.30, .27, .22), h21(vec2(floor(az), 5.))); return mix(ha_, hi, smoothstep(sk - .012, sk + .012, rf.y)); }
// Zimmer hinter der Scheibe: r.z zeigt hinein. Waende, Boden, Decke mit Lampe, Schrank und Bild
vec3 zimmer(vec2 p, vec3 r, vec2 a, vec2 b, vec2 h, float tief, out float t) {
	vec3 g0 = vec3(a.x - .9, a.y - .85, 0.), g1 = vec3(b.x + .9, b.y + .32, tief), q = vec3(p, 0.); r += vec3(1e-4); vec3 k = (mix(g0, g1, step(0., r)) - q) / r; t = min(k.z, min(k.x, k.y)); vec3 o = q + r * t;
	vec3 wa = mix(mix(vec3(.72, .66, .55), vec3(.55, .62, .60), step(.35, h.x)), mix(vec3(.74, .72, .68), vec3(.66, .46, .34), step(.85, h.x)), step(.6, h.x)), c = wa;
	if (t == k.z) { float s = fract(h.y * 7.3) * 1.6 - .8; if (abs(o.x - s) < .55 && o.y < g0.y + 1.95) c = mix(vec3(.26, .16, .09), vec3(.55, .52, .47), step(.6, h.y)) * (.75 + .25 * step(.03, abs(o.x - s))); vec2 bi = abs(vec2(o.x + s, o.y - g0.y - 1.5)); if (abs(s) > .25 && all(lessThan(bi, vec2(.34, .26)))) c = all(lessThan(bi, vec2(.29, .21))) ? .5 + .4 * cos(h.x * 40. + vec3(0., 2., 4.) + o.y * 3.) : vec3(.08); }
	else if (t == k.y) c = r.y > 0. ? vec3(.82, .81, .78) + 2.5 * (1. - smoothstep(.16, .2, length(o.xz - vec2((g0.x + g1.x) * .5, tief * .45)))) * night : mix(vec3(.34, .22, .13), vec3(.40, .38, .35), step(.7, h.y)) * (.85 + .15 * step(.5, fract(o.x * 3.5)));
	else c *= .82;
	return c * mix(1., .4, smoothstep(0., tief, o.z)); }
      vec3 facade(vec3 base, vec3 vv, vec3 cam, inout float ro, inout float me, inout float gl, inout float bmp, inout vec3 em, inout vec2 re){
        float kd=floor(vK.x+.5),sd=vK.y;vec2 p=vWin.xy;float d=length(vv),e=clamp(d*.0012,.004,.12),nr=1.-smoothstep(25.,90.,d);
        if(vH>-.5){vec2 q=p;float r=fract(q.x*3.);re=vec2((smoothstep(.0,.2,r)-smoothstep(.5,.7,r)-.5)*.55*nr,0.);bmp=1.;me=.2;ro=.5;float sch=fbm(vec3(q*vec2(.9,.12),sd*3.));vec3 c=mix(vec3(.40,.42,.40),vec3(.30,.35,.36),fract(sd*5.3))*(.8+.35*sch);c=mix(c,c*vec3(.75,.6,.48),smoothstep(.62,.85,sch)*.6);c=mix(c,vec3(.24,.235,.22)*(.8+.4*fbm(vec3(q*2.,1.))),1.-smoothstep(.9-e,.9+e,q.y));float o=vExt.x-q.y;float bd=smoothstep(.75-e,.75+e,o)*(1.-smoothstep(1.9-e,1.9+e,o));if(vExt.z>14.&&vExt.x>4.5){float m=1.-smoothstep(.03,.03+e,abs(fract(q.x/1.2)-.5)*1.2);c=mix(c,mix(vec3(.05,.065,.07),vec3(.28,.30,.29),m),bd);re*=1.-bd;gl=bd*(1.-m);ro=mix(ro,.12,bd);vec3 v1=normalize(cam-vW);em+=gl*(vec3(.9,.8,.55)*min(night,1.)*.5+max(0.,1.-night)*(vec3(.09,.10,.10)+spiegel(reflect(-v1,vWn),sd,d)*(.16+.75*pow(max(1.-clamp(dot(v1,vWn),0.,1.), 0.),3.))*.7));}c=mix(c,vec3(.12,.13,.13),1.-smoothstep(.1,.1+e,abs(o-.1)));return c;}
        if(kd==10.){vec2 q=p;float hw=vExt.z*.5;vec2 us=q/1.7+vec2(sd,0.);vec3 ma=stoff(STEIN,us),rr=rel(STEIN,us);re=rr.xy*.7;ro=.85;bmp=1.;vec3 c=vec3(.42,.36,.27)*mix(vec3(1.),ma,.55)*(.85+.3*fbm(vec3(q*.5,sd)));
          float fh=3.9,f=floor(q.y/fh),y=q.y-f*fh;vec3 hell=vec3(.60,.55,.45)*(.85+.25*fbm(vec3(q*3.,2.)));
          float eck=step(hw-.42-.2*step(.5,fract(q.y*1.1)),abs(q.x));c=mix(c,hell*(1.-.45*(1.-smoothstep(.0,.05,abs(fract(q.y*2.2)-.5)*.4545))*nr),eck*step(1.5,vExt.z));re*=1.-eck;
          float ge=smoothstep(.0,.03,y)*(1.-smoothstep(.28,.28+e,y))*step(.5,f);c=mix(c,hell*(.7+.5*smoothstep(0.,.28,y)),ge);c*=1.-.35*smoothstep(-.22,0.,y-fh)*step(y,fh);c=mix(c,vec3(.13,.125,.12)*(.8+.4*ma.g),1.-smoothstep(1.-e,1.+e,q.y));
          float nx2=max(1.,floor(vExt.z/2.7)),w2=vExt.z/nx2,cx2=floor((q.x+hw)/w2);vec2 l=vec2(q.x+hw-(cx2+.5)*w2,y-1.1);if(vExt.z>2.2&&(f+.9)*fh<max(vExt.x,vExt.y-1.5)){float b=.52,h=1.35,R=1.04;vec2 a=vec2(abs(l.x),l.y);float dd=l.y<h?max(a.x-b,-l.y):length(vec2(a.x+R-b,l.y-h))-R;
            float o=1.-smoothstep(.17-e,.17+e,dd),i2=1.-smoothstep(-e,e,dd);c=mix(c,hell,o);c*=1.-.4*o*(1.-i2)*step(a.x,b)*step(l.y,0.);float m=min(1.,(1.-smoothstep(.03,.03+e,abs(l.x)))+(1.-smoothstep(.03,.03+e,abs(l.y-h+.05)))+(1.-smoothstep(.05,.05+e,-dd)));float lit=step(.6,h21(vec2(cx2+sd,f)));vec3 g=mix(vec3(.02,.025,.03),vec3(.16,.09,.05),m);c=mix(c,g,i2);re*=1.-o;gl=i2*(1.-m);vec3 v1=normalize(cam-vW);float f1=.16+.75*pow(max(1.-clamp(dot(v1,vWn),0.,1.), 0.),3.);em+=gl*(lit*night*vec3(1.5,.85,.38)+max(0.,1.-night)*(vec3(.10,.085,.06)*(.5+.5*l.y)+spiegel(reflect(-v1,vWn),sd,d)*f1*.8));}
          return c;}
        float ly=kd==5.||kd==7.?STEIN:kd==8.?KLINKER:PUTZ;vec2 uw=vec2(p.x,-p.y)/(ly==STEIN?1.9:ly==KLINKER?1.35:2.4)+vec2(sd*.37,0.);float tk=1.-smoothstep(10.,22.,d);if(tk>0.&&ly!=PUTZ){vec3 v0=normalize(cam-vW);uw=tiefer(ly,uw,vec3(dot(v0,normalize(vec3(-vWn.z,0.,vWn.x))),-v0.y,dot(v0,vWn)),tk);}vec3 ma=stoff(ly,uw),rr=rel(ly,uw);re=rr.xy;ro=clamp(rr.z,.6,.95);bmp=1.;
        float na=1.-smoothstep(6.,26.,d);
        float n=mix(.5,fbm(vec3(p*.7,sd)),1.-smoothstep(60.,160.,d)),f=clamp(ma.g*.5,0.,1.);if(ly!=PUTZ)ma=mix(vec3(1.),ma,ly==KLINKER?.62:.8)*mulde(ly,uw,tk);if(ly==KLINKER)base=mix(base,vec3(dot(base,vec3(.33))),.58)*1.3;vec3 c=base*(.92+.16*n)*(ly==PUTZ?mix(vec3(1.),ma,.75):ma*1.08);
        if(kd==4.){float r=fract(p.x*3.4);re=vec2((smoothstep(.0,.2,r)-smoothstep(.5,.7,r)-.5)*.5*nr,0.);c=base*(.9+.12*n);ro=.55;me=.25;}
        float pl=1.-smoothstep(.55-e,.55+e,p.y);if(kd<3.5||kd==8.)c=mix(c,vec3(.25,.24,.225)*(.8+.4*f),pl);
        c*=1.-.28*smoothstep(1.4,0.,p.y)*(.5+n); 
        c*=1.-.3*smoothstep(.5,0.,vExt.x-p.y)*step(p.y,vExt.x+.02);
        if(kd==6.)return c;
        bool blind=kd<.5;
        bool hall=kd==4.;vec2 cs=hall?vec2(5.2,3.9):kd==7.?vec2(4.6,8.):vec2(2.75,2.85);float nx=max(1.,floor(vExt.z/cs.x));float w=vExt.z/nx;float u=p.x+vExt.z*.5;float cx=floor(u/w),fl=floor((p.y-.15)/cs.y);vec2 lc=vec2(u-(cx+.5)*w,p.y-.15-fl*cs.y);
        float h1=h21(vec2(cx+sd*7.,fl+sd)),h2=h21(vec2(cx*3.+sd,fl*5.+1.));vec2 a=hall?vec2(-1.8,2.3):kd==7.?vec2(-.62,2.2):vec2(-.56,.95),b=hall?vec2(1.8,3.3):kd==7.?vec2(.62,6.4):vec2(.56,2.3);
        if(kd!=7.&&!hall&&h2>.82){a.x=-.95;b.x=.95;}
        float topl=vExt.x;bool attic=(fl+1.)*cs.y>vExt.x+.35;float room=step(fl*cs.y+b.y+.15,vExt.x);if(attic){room=step(abs(p.x),.95)*step(fl*cs.y+b.y+.9,vExt.y);lc.x=p.x;}
        bool door=!hall&&fl<.5&&kd<3.5&&abs(cx-floor(nx*.5*(.4+fract(sd*3.7))))<.5&&fract(sd*9.1)<min(vExt.z*.07,.5)&&!blind;if(door){vec3 wt=normalize(vec3(-vWn.z,0.,vWn.x));float dz=vW.y-p.y-hgt(vW.xz-wt.xz*lc.x+vWn.xz*.3);door=abs(dz)<.45;}if(door&&fl<.5){a=vec2(-.52,-.15);b=vec2(.52,2.1);}
        bool gate=hall&&fl<.5&&h1>.72;if(gate){a=vec2(-1.8,-.2);b=vec2(1.8,3.3);}
        if(vExt.z<1.6)room=0.;if(h1<(blind?.45:.1)&&!door)room=0.;
        if(room>.5){
          float o=bx(lc,a-.09,b+.09,e),i=bx(lc,a,b,e);vec3 fr=kd==7.?base*1.5:kd==5.?vec3(.42,.4,.38):vec3(.82,.81,.77);if(!hall)c=mix(c,fr*(.85+.2*n),o*.9);
          float sl=bx(lc,vec2(a.x-.16,a.y-.16),vec2(b.x+.16,a.y-.07),e);if(!door&&!hall)c=mix(c,vec3(.33,.32,.31),sl);c*=1.-.45*bx(lc,vec2(a.x-.1,a.y-.34),vec2(b.x+.1,a.y-.16),.06)*step(.5,float(!door));
          // Laibung: das Fenster sitzt zurueck, der Blick trifft je nach Winkel Sturz, Bank oder Seiten
          vec3 vd=normalize(cam-vW);vec3 tx=normalize(vec3(-vWn.z,0.,vWn.x));vec2 sh=-vec2(dot(vd,tx),vd.y)/max(dot(vd,vWn),.18);float ti=(hall?.07:kd==7.?.34:door?.2:.15)*(1.-smoothstep(45.,75.,d));vec2 l0=lc;lc+=sh*ti;float in2=bx(lc,a,b,e);vec3 lai=(hall?vec3(.3):kd==7.||kd==5.?fr:mix(fr,base,.5))*(lc.y>b.y?.42:lc.y<a.y?1.05:.72)*(.75+.25*smoothstep(0.,.1,min(min(l0.x-a.x,b.x-l0.x),b.y-l0.y)));lc=clamp(lc,a,b);
          vec3 g;if(door||gate){vec3 dc=mix(vec3(.30,.17,.10),mix(vec3(.17,.24,.20),vec3(.55,.55,.56),step(.7,h2)),step(.4,h2));vec2 q=(lc-a)/(b-a);float pn=gate?smoothstep(.0,.12,abs(fract(q.y*7.)-.5)):1.-.4*bx(fract(q*vec2(1.,3.)),vec2(.18,.12),vec2(.82,.88),.03);g=dc*pn;}
          else{ 
            vec2 q=lc+sh*.13;vec2 s=(lc-a)/(b-a);float wd=b.x-a.x;
            float mu=kd==7.?.05:.045;float bar=1.-smoothstep(mu,mu+e,abs(lc.x));if(wd>1.7&&!hall)bar=max(1.-smoothstep(mu,mu+e,abs(abs(lc.x)-.32)),0.);if(hall)bar=1.-smoothstep(.03,.03+e,abs(fract(lc.x/.9)-.5)*.9);float ed=1.-bx(lc,a+.065,b-.065,e);float fm=max(bar,ed);
            float lit=step(.55,h2*.6+h1*.4),nz=1.-smoothstep(40.,75.,d),tz=1.;vec3 zi=vec3(.3,.27,.23);if(nz>0.)zi=mix(zi,zimmer(lc,vec3(-dot(vd,tx),-vd.y,max(dot(vd,vWn),.05)),a,b,vec2(h1,h2),hall?8.:3.4,tz),nz);
            float h3=fract(h1*13.7+h2*5.3),cu=0.;vec3 vo=vec3(0.);if(!hall&&kd!=7.){float fa=.8+.2*na*sin(q.x*46.+sin(q.x*11.)*2.),rx=abs(q.x-(a.x+b.x)*.5)/wd*2.;if(h3<.4)cu=smoothstep(.55,.57,rx+.08*(q.y-a.y));else if(h3<.68)cu=.72;else if(h3<.78)cu=step(q.y,mix(a.y,b.y,.52));vo=mix(vec3(.78,.76,.71),mix(vec3(.50,.20,.16),vec3(.34,.40,.36),step(.5,h2)),h3<.4?step(.5,h1):0.)*fa;}
            float ro_=step(.62,h21(vec2(cx+sd,fl+3.)))*(.25+.75*h21(vec2(fl,cx+sd)));float sht=hall||kd==7.?0.:step(1.-ro_*.9,s.y);vec3 ru=vec3(.62,.6,.56)*mix(.94,.75+.25*smoothstep(0.,.3,fract(lc.y*19.)),na);
            g=mix(vec3(.02),fr*1.02,fm);g=mix(g,ru,sht);float glass=(1.-fm)*(1.-sht)*in2;gl=glass*i;zi=mix(zi,vo,cu);float tag=max(0.,1.-night);if(!hall&&kd!=7.&&h3>.55&&h3<.9&&na>0.){vec2 pf=vec2(q.x-(h1-.5)*wd*.5,q.y-a.y-.2);float bl=length(pf*vec2(1.,.9))-.17-.07*sin(atan(pf.y,pf.x)*7.+h1*9.);zi=mix(zi,vec3(.10,.20,.06)*(1.+pf.y*2.),(1.-smoothstep(0.,.02,bl))*na);}
              float fr2=.16+.75*pow(max(1.-clamp(dot(vd,vWn),0.,1.), 0.),3.);em+=glass*i*(zi*tag*(cu>0.?.34:.24)*(1.-fr2)+spiegel(reflect(-vd,normalize(vWn+.03*(vec3(h1,h2,h1*h2)-.4))),h1,d)*fr2*tag*.8);
              em+=glass*i*lit*night*zi*1.7*mix(vec3(1.5,.82,.34),vec3(.62,.70,.82),step(.88,h1))*(.5+.6*h1);
            g*=1.-.6*(1.-smoothstep(0.,.16,b.y-lc.y))-.3*(1.-smoothstep(0.,.1,lc.x-a.x));}
          g*=mix(1.,.55+.45*smoothstep(0.,.14,min(min(lc.x-a.x,b.x-lc.x),b.y-lc.y)),step(.01,ti));c=mix(c,mix(lai,g,in2),i);bmp*=1.-max(i,o);}
        return c;}
      vec3 roof(vec3 base, vec3 vv, vec3 cam, inout float ro, inout float bmp, inout vec2 re){vec2 p=vWin.xy;float d=length(vv),nr=1.-smoothstep(12.,60.,d);vec3 c=base;float na=1.-smoothstep(30.,140.,d);if(org.z>.5){vec2 g=(vW.xz-org.xy)/256.;c=mix(texture(luft,g).rgb,textureLod(luft,g,3.5).rgb,na*.8);}c=photo(c);
        float ly=vWn.y>.96?SCHOTTER:c.r>c.b*1.9?ZIEGEL:SCHIEFER;vec2 u=vec2(p.x,-p.y)/(ly==SCHIEFER?1.7:2.4);float tk=1.-smoothstep(16.,34.,d);if(tk>0.){vec3 v0=normalize(cam-vW),tt=normalize(vec3(-vWn.z,0.,vWn.x)+vec3(1e-4,0.,0.)),bb=normalize(cross(vWn,tt));if(bb.y<0.)bb=-bb;u=tiefer(ly,u,vec3(dot(v0,tt),-dot(v0,bb),dot(v0,vWn)),tk);}vec3 ma=stoff(ly,u)*mulde(ly,u,tk),rr=rel(ly,u);c*=mix(vec3(1.),vec3(dot(ma,vec3(.33))),ly==SCHOTTER?.5:1.);if(ly!=SCHOTTER)c=mix(c,mix(vec3(.16,.165,.175),vec3(.34,.12,.07),step(8.5,ly))*ma*mix(.75,1.15,smoothstep(.03,.25,dot(c,vec3(.33)))),.35+.35*na);re=rr.xy;ro=clamp(rr.z,.5,.95);bmp=1.;return c*1.05;}
void fragment() {
	if (vH > -.5) { int i = int(vH + .5); vec2 q = vW.xz - ha[i].xy; if (hb[i].z > 0. && dot(q, ha[i].zw) > hb[i].x - 3. && abs(dot(q, vec2(-ha[i].w, ha[i].z))) < hb[i].z && vW.y < hc[i] + hb[i].w) discard;
		if (hb[i].z > 0. && abs(dot(q, ha[i].zw)) < hb[i].x - .9 && abs(dot(q, vec2(-ha[i].w, ha[i].z))) < hb[i].y - .9 && vW.y < hc[i] + hb[i].w + .9) discard; } // Nachbarbauten, die in die offene Halle ragen
	float ro = .88, me = 0., gl = 0., bmp = 0.; vec2 re = vec2(0.); vec3 em = vec3(0.), bc = lin(COLOR.rgb), T = normalize(vec3(-vWn.z, 0., vWn.x) + vec3(1e-4, 0., 0.)), B = normalize(cross(vWn, T)); if (B.y < 0.) B = -B;
	ALBEDO = vWin.z > 90. ? roof(bc, VERTEX, CAMERA_POSITION_WORLD, ro, bmp, re) : vWin.z > 80. ? bc : facade(bc * (1. - .3 * smoothstep(.35, .8, dot(bc, vec3(.333)))), VERTEX, CAMERA_POSITION_WORLD, ro, me, gl, bmp, em, re);
	ROUGHNESS = mix(ro, .08, gl); METALLIC = me; EMISSION = em + ALBEDO * laterne(vW, vWn) + scannen(vW, vWn); SPECULAR = mix(.3, .5, gl);
	NORMAL = kipp(NORMAL, T, B, re * bmp * .9, VIEW_MATRIX);
}
