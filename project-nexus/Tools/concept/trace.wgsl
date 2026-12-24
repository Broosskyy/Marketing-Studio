// Path tracer for signed distance figures. gen: sd.py fills the @@ marks. One map() call site only: marching, normals and
// light tests share one loop, which keeps the shader compiler fast and lets all pixels of a tile do useful work.
struct Unif { eye:vec4f, right:vec4f, up:vec4f, fwd:vec4f, res:vec4u, tile:vec4u, lo:vec4f, hi:vec4f, bg0:vec4f, bg1:vec4f, floor:vec4f, misc:vec4f, sky0:vec4f, sky1:vec4f, light:array<vec4f,12> };
@group(0) @binding(0) var<uniform> U:Unif;
@group(0) @binding(1) var<storage,read_write> acc:array<vec4f>;
@group(0) @binding(2) var<storage,read_write> aov:array<vec4f>;
@group(0) @binding(3) var<storage,read> D:array<vec4f>;
@group(0) @binding(4) var smp:sampler;
//@@BIND
const PI=3.14159265; const INF=1e9;
var<private> rs:u32;
var<private> gM:u32; var<private> gQ:vec3f; var<private> gA:vec4f; var<private> gE:f32; var<private> gG:f32; var<private> gGm:u32;
struct Mt { col:vec3f, rough:f32, metal:f32, f0:f32, emi:vec3f, sss:f32, ssc:vec3f, coat:f32, sheen:f32, tl:f32, th:f32, ior:f32, abso:vec3f, bump:f32, n:vec3f };
var<private> M:Mt; var<private> gC:f32;   // gC: curvature, + on edges, - in grooves

fn rnd()->f32{ rs=rs*747796405u+2891336453u; var w=((rs>>((rs>>28u)+4u))^rs)*277803737u; w=(w>>22u)^w; return f32(w>>8u)/16777216.; }
fn h31(p:vec3f)->f32{ var q=fract(p*vec3f(.1031,.1030,.0973)); q+=dot(q,q.yxz+33.33); return fract((q.x+q.y)*q.z); }
fn h33(p:vec3f)->vec3f{ var q=fract(p*vec3f(.1031,.1030,.0973)); q+=dot(q,q.yxz+33.33); return fract((q.xxy+q.yxx)*q.zyx); }
fn h11(x:f32)->f32{ return fract(sin(x*127.1+11.7)*43758.5453); }
fn n3(x:vec3f)->f32{ let i=floor(x); let f=x-i; let u=f*f*f*(f*(f*6.-15.)+10.);          // smooth value noise, 0..1
 return mix(mix(mix(h31(i),h31(i+vec3f(1,0,0)),u.x),mix(h31(i+vec3f(0,1,0)),h31(i+vec3f(1,1,0)),u.x),u.y),mix(mix(h31(i+vec3f(0,0,1)),h31(i+vec3f(1,0,1)),u.x),mix(h31(i+vec3f(0,1,1)),h31(i+vec3f(1,1,1)),u.x),u.y),u.z); }
fn fbm(x:vec3f)->f32{ return .5*n3(x)+.26*n3(x*2.03+7.1)+.14*n3(x*4.1+3.7)+.1*n3(x*8.3+1.3); }
fn vor(x:vec3f)->vec3f{ let i=floor(x); let f=x-i; var a=9.; var b=9.; var id=0.;                    // F1, F2, cell value
 for(var k=0;k<27;k++){ let g=vec3f(f32(k%3)-1.,f32((k/3)%3)-1.,f32(k/9)-1.); let o=h33(i+g); let r=g+o-f; let d=dot(r,r); if(d<a){b=a;a=d;id=h31(i+g+.5);}else if(d<b){b=d;} } return vec3f(sqrt(a),sqrt(b),id); }
fn crk(p:vec3f,w:f32)->f32{ let c=vor(p); return sst(0.,w,c.y-c.x); }                 // 0 in the gaps between cells, 1 on the cells
fn sst(a:f32,b:f32,x:f32)->f32{ let t=clamp((x-a)/(b-a),0.,1.); return t*t*(3.-2.*t); }
fn smin(a:f32,b:f32,k:f32)->f32{ let h=max(k-abs(a-b),0.)/k; return min(a,b)-h*h*k*.25; }
fn smax(a:f32,b:f32,k:f32)->f32{ return -smin(-a,-b,k); }
fn bound(p:vec3f,h:vec3f)->f32{ let q=abs(p)-h; return length(max(q,vec3f(0)))+min(max(q.x,max(q.y,q.z)),0.); }
fn box(p:vec3f,h:vec3f,r:f32)->f32{ return bound(p,h-vec3f(r))-r; }
fn ell(p:vec3f,r:vec3f)->f32{ let k0=length(p/r); let k1=length(p/(r*r)); return k0*(k0-1.)/max(k1,1e-5); }
fn cone(p:vec3f,a:vec3f,b:vec3f,ra:f32,rb:f32)->f32{ let v=b-a; let t=clamp(dot(p-a,v)/dot(v,v),0.,1.); return length(p-a-t*v)-mix(ra,rb,t); }
fn frus(p:vec3f,a:vec3f,b:vec3f,ra:f32,rb:f32,r:f32)->f32{ let v=b-a; let L=length(v); let u=v/L; let q=p-a; let t=dot(q,u); let x=length(q-t*u)-mix(ra,rb,clamp(t/L,0.,1.))+r; let y=abs(t-L*.5)-L*.5+r; return min(max(x,y),0.)+length(max(vec2f(x,y),vec2f(0)))-r; }
fn torus(p:vec3f,R:f32,r:f32)->f32{ return length(vec2f(length(p.xy)-R,p.z))-r; }
fn tube(p:vec3f,o:i32,n:i32,k:f32)->f32{ var d=INF; for(var i=o;i<o+n-1;i++){ let a=D[i]; let b=D[i+1]; let e=cone(p,a.xyz,b.xyz,a.w,b.w); if(k>0.){d=smin(d,e,k);}else{d=min(d,e);} } return d; }
fn balls(p:vec3f,o:i32,n:i32,k:f32)->f32{ var d=INF; for(var i=o;i<o+n;i++){ let a=D[i]; let e=length(p-a.xyz)-a.w; if(k>0.){d=smin(d,e,k);}else{d=min(d,e);} } return d; }
fn segs(p:vec3f,o:i32,n:i32)->f32{ var d=INF; for(var i=o;i<o+2*n;i+=2){ let a=D[i]; let b=D[i+1]; d=min(d,cone(p,a.xyz,b.xyz,a.w,b.w)); } return d; }
fn poly(p:vec2f,o:i32,n:i32)->f32{ var d=INF; var s=1.; var j=o+n-1; for(var i=o;i<o+n;i++){ let a=D[i].xy; let b=D[j].xy; let e=b-a; let w=p-a; let c=w-e*clamp(dot(w,e)/dot(e,e),0.,1.); d=min(d,dot(c,c));
  let c1=p.y>=a.y; let c2=p.y<b.y; let c3=e.x*w.y>e.y*w.x; if((c1&&c2&&c3)||(!c1&&!c2&&!c3)){s=-s;} j=i; } return s*sqrt(d); }
fn ext(q:vec3f,o:i32,n:i32,h:f32,bev:f32,r:f32)->f32{ let a=poly(q.xy,o,n)+r; let b=abs(q.z)-h+r; var d=min(max(a,b),0.)+length(max(vec2f(a,b),vec2f(0)))-r; if(bev>0.){ d=max(d,(a+b+bev)*.7071); } return d; }
fn rev(q:vec3f,o:i32,n:i32,r:f32)->f32{ return poly(vec2f(length(q.xy),q.z),o,n)-r; }
// stacked elliptical sections along z with folds: D rows (z,cx,cy,rot) (rx,ry,foldAmp,sharp). th>0 makes a shell. cut: opening half angle around +y
fn loft(p:vec3f,o:i32,n:i32,nf:f32,seed:f32,th:f32,cut:f32)->f32{ var i=o; for(var k=1;k<n-1;k++){ if(p.z>D[o+2*k].x){i=o+2*k;} } let a=D[i]; let a2=D[i+1]; let b=D[i+2]; let b2=D[i+3]; let tt=clamp((p.z-a.x)/(b.x-a.x),0.,1.);
  let im=max(i-2,o); let ip=min(i+4,o+2*n-2); let t2=tt*tt; let t3=t2*tt; let w0=-.5*t3+t2-.5*tt; let w1=1.5*t3-2.5*t2+1.; let w2=-1.5*t3+2.*t2+.5*tt; let w3=.5*t3-.5*t2;
  let c=D[im]*w0+a*w1+b*w2+D[ip]*w3; let s=max(D[im+1]*w0+a2*w1+b2*w2+D[ip+1]*w3,vec4f(.002,.002,0.,0.)); let q0=p.xy-c.yz; let cr=cos(c.w); let sr=sin(c.w); let q=vec2f(q0.x*cr+q0.y*sr,-q0.x*sr+q0.y*cr);
  let an=atan2(q.x,q.y); let zz=p.z*1.7; var f=0.; if(nf>0.){ let w=an+.10*sin(zz*3.+seed)+.12*sin(an*2.+seed*1.7+zz); f=sin(w*nf+seed)*.6+sin(w*(nf*1.618)+seed*2.3+zz*1.2)*.4; f=sign(f)*pow(abs(f),.8); }
  let r=s.xy; let k0=length(q/r); let k1=length(q/(r*r)); var d=k0*(k0-1.)/max(k1,1e-4)-f*s.z; var e=d; if(th>0.){ e=abs(d)-th; }
  let zl=D[o].x; let zh=D[o+2*n-2].x; e=max(e,max(zl-p.z,p.z-zh)); if(cut>0.){ let rr=length(q); e=max(e,(cut-abs(an))*rr); } if(cut<0.){ let rr=length(q); e=max(e,(-cut-abs(abs(an)-PI))*rr); }
  gA=vec4f(an/PI,(p.z-zl)/(zh-zl),d,f); return e; }
fn brk(t:texture_3d<f32>,p:vec3f,lo:vec3f,sz:vec3f)->f32{ let u=(p-lo)/sz; let c=clamp(u,vec3f(.002),vec3f(.998)); let d=textureSampleLevel(t,smp,c,0.).x; let e=length((u-c)*sz); return select(d,max(d,0.)*.7+e,e>0.); }
fn brka(t:texture_3d<f32>,p:vec3f,lo:vec3f,sz:vec3f)->vec4f{ return textureSampleLevel(t,smp,clamp((p-lo)/sz,vec3f(.002),vec3f(.998)),0.); }
//@@PARTS
fn map(p:vec3f)->f32{ var d=INF; gG=INF;
//@@MAP
 return d; }
fn bump(id:u32,p:vec3f,q:vec3f,a:vec4f)->f32{ switch(id){
//@@BUMP
 default:{return 0.;} } }
fn mater(id:u32,p:vec3f,q:vec3f,a:vec4f,n:vec3f,v:vec3f){ let nv=abs(dot(n,v)); switch(id){
//@@MATER
 default:{} } }
fn dens(p:vec3f)->vec4f{
//@@DENS
}
fn volcol(p:vec3f)->vec3f{
//@@VOLCOL
}
const SIGM=//@@SIGM
;
fn basis(n:vec3f)->mat3x3f{ let s=select(-1.,1.,n.z>=0.); let a=-1./(s+n.z); let b=n.x*n.y*a; return mat3x3f(vec3f(1.+s*n.x*n.x*a,s*b,-s*n.x),vec3f(b,s+n.y*n.y*a,-n.y),n); }
fn cosd(n:vec3f)->vec3f{ let u=rnd(); let a=6.2831853*rnd(); let r=sqrt(u); return normalize(basis(n)*vec3f(r*cos(a),r*sin(a),sqrt(max(0.,1.-u)))); }
fn ggx(n:vec3f,v:vec3f,a:f32)->vec3f{ let b=basis(n); let w=normalize(vec3f(dot(v,b[0])*a,dot(v,b[1])*a,max(dot(v,n),1e-3))); let l=w.x*w.x+w.y*w.y; let t1=select(vec3f(1,0,0),vec3f(-w.y,w.x,0.)/sqrt(l),l>1e-9); let t2=cross(w,t1);  // visible normals
 let u=rnd(); let r=sqrt(u); let ph=6.2831853*rnd(); let x=r*cos(ph); var y=r*sin(ph); let s=.5*(1.+w.z); y=(1.-s)*sqrt(max(0.,1.-x*x))+s*y; let h=x*t1+y*t2+sqrt(max(0.,1.-x*x-y*y))*w; return normalize(b*normalize(vec3f(a*h.x,a*h.y,max(1e-4,h.z)))); }
fn schl(f:f32,c:f32)->f32{ let x=1.-c; let x2=x*x; return f+(1.-f)*x2*x2*x; }
fn env(ro:vec3f,rd:vec3f,soft:bool)->vec3f{ let t=clamp(rd.z*.5+.5,0.,1.); var c=mix(U.sky0.rgb,U.sky1.rgb,sst(.35,1.,t)); if(soft){ c*=mix(.30,1.25,sst(.42,.95,t)); var best=INF; for(var i=0;i<3;i++){ let P=U.light[i*4].xyz; let a=U.light[i*4+1]; let b=U.light[i*4+2]; let E=U.light[i*4+3]; let nl=normalize(cross(a.xyz,b.xyz)); let dn=dot(rd,nl); if(dn<-1e-4){ let tt=dot(P-ro,nl)/dn; if(tt>0.&&tt<best){ let x=ro+rd*tt-P; let uu=dot(x,a.xyz)/dot(a.xyz,a.xyz); let vv=dot(x,b.xyz)/dot(b.xyz,b.xyz); let ed=max(abs(uu),abs(vv)); if(ed<1.){ best=tt; c=E.rgb*sst(1.,.86,ed)*E.w; } } } } } return c; }
fn boxhit(ro:vec3f,rd:vec3f)->vec2f{ let i=1./rd; let a=(U.lo.xyz-ro)*i; let b=(U.hi.xyz-ro)*i; let mn=min(a,b); let mx=max(a,b); return vec2f(max(max(mn.x,mn.y),max(mn.z,0.)),min(mx.x,min(mx.y,mx.z))); }

@compute @workgroup_size(8,8) fn main(@builtin(global_invocation_id) gi:vec3u){
 if(gi.x>=U.tile.z||gi.y>=U.tile.w){return;}
 let px=vec2u(U.tile.x+gi.x,U.tile.y+gi.y); if(px.x>=U.res.x||px.y>=U.res.y){return;}
 let k=px.x+px.y*U.res.x; rs=(px.x*1973u+px.y*9277u+U.res.z*26699u)|1u; rs=rs*747796405u+U.res.z*2891336453u; rnd();
 _=&D; _=smp; let N=i32(U.res.w); var sum=vec3f(0); var A0=vec4f(0); var A1=vec4f(0); var alpha=0.;
 for(var sp=0;sp<N;sp++){
  let jx=(rnd()+rnd()-1.)*.75+.5; let jy=(rnd()+rnd()-1.)*.75+.5;
  let s=vec2f((f32(px.x)+jx)/f32(U.res.x)*2.-1.,1.-(f32(px.y)+jy)/f32(U.res.y)*2.);
  var ro=U.eye.xyz; var rd=normalize(U.fwd.xyz+U.right.xyz*s.x*U.right.w+U.up.xyz*s.y*U.up.w);
  var L=vec3f(0); var T=vec3f(1); var t=0.; var tmax=INF; var tg=INF; var st=0; var shadow=false; var pend=vec3f(0); var nro=vec3f(0); var nrd=vec3f(0);
  var soft=false; var depth=0; var kk=0; var n=vec3f(0); var hp=vec3f(0); var hid=0u; var hq=vec3f(0); var ha=vec4f(0); var he=.0006; var onG=false; var inside=false; var tin=0.; var first=true; var fresh=true; var ssd=false; var tv=INF; var dl=INF; var ig=0u; var gn=1.; var sn=vec3f(0); var eps=.0003; var path0=0.; var d0=0.; var dif=false; var rg=0.;
  for(var it=0;it<ITMAX;it++){
   if(fresh){ fresh=false; let b=boxhit(ro,rd); tg=INF; if(rd.z<-1e-5&&ro.z>0.){ tg=-ro.z/rd.z; } if(b.x<b.y){ t=b.x; tmax=min(b.y,min(tg,dl)); }else{ t=INF; tmax=-1.; } tv=INF; if(SIGM>0.&&t<INF){ tv=t-log(1.-rnd()*.99999)/SIGM; } st=0; }
   var P=ro+rd*t; if(st==1){ let e=vec3f(f32(((kk+3)>>1)&1)*2.-1.,f32((kk>>1)&1)*2.-1.,f32(kk&1)*2.-1.); P=hp+e*select(U.misc.w,he,kk<4)*.5774; } else if(st==2){ P=hp; } else if(tmax<0.){ P=vec3f(0,0,-50.); }
   var d=INF; if(P.z>-40.){ d=map(P); }
   var shade=false; var diff=false; var ground=false; var vol=false;
   if(st==0){
    var ds=d; if(GLASS&&!shadow){ ds=min(d,abs(gG)); }
    if(tmax<0.||t>tmax){                                                    // left the figure: light test passed, ground or sky
     if(shadow){ L+=min(pend,vec3f(CLAMP)); shadow=false; dl=INF; ro=nro; rd=nrd; fresh=true; if(depth>DEPTH){break;} continue; }
     if(tg<INF){ hp=ro+rd*tg; let rr=length(hp.xy-U.misc.xy); if(first){ let fw=sst(U.floor.w*.55,U.floor.w*2.3,rr); L+=T*bgc(px)*fw; T*=1.-fw; if(fw>.995){break;} } n=vec3f(0,0,1); ground=true; shade=true; onG=false; }
     else{ if(first){ L+=T*bgc(px); }else{ L+=min(T*env(ro,rd,soft),vec3f(select(mix(CLAMP*2.,2.6,sst(.015,.14,rg)),1.1,dif))); } break; }
    } else if(SIGM>0.&&t>=tv){
     let v=dens(P); if(rnd()*SIGM<v.x){ if(shadow){ shadow=false; dl=INF; ro=nro; rd=nrd; fresh=true; if(depth>DEPTH){break;} continue; } vol=true; hp=P; T*=v.yzw; L+=min(T*volcol(P),vec3f(CLAMP)); diff=true; if(first){ first=false; A0+=vec4f(v.yzw,0); A1+=vec4f(0,0,0,length(P-U.eye.xyz)); alpha+=1.; } }
     else{ tv=t-log(1.-rnd()*.99999)/SIGM; t=min(t+max(ds*STEP,.0004),tv); }
    } else {
     eps=select(.0007,max(.00025,t*U.misc.z),first);
     if(ds<eps){ if(shadow){ shadow=false; dl=INF; ro=nro; rd=nrd; fresh=true; if(depth>DEPTH){break;} }
      else{ onG=GLASS&&abs(gG)<d; hp=P; hid=select(gM,gGm,onG); hq=gQ; ha=gA; he=max(gE,eps); d0=select(d,gG,onG); n=vec3f(0); kk=0; st=1; } }
     else{ t+=max(ds*STEP,eps*.7); if(t>tv){t=tv;} }
    }
   } else if(st==2){ hp-=n*d; n=vec3f(0); kk=0; st=1; ssd=true; }
   else { let e=vec3f(f32(((kk+3)>>1)&1)*2.-1.,f32((kk>>1)&1)*2.-1.,f32(kk&1)*2.-1.); if(kk==4){gC=0.;} if(kk<4){n+=e*select(d,gG,onG);}else{gC+=select(d,gG,onG);} kk++; if((kk==4&&(ssd||onG||depth>1))||kk==8){ if(kk==4){gC=0.;} if(kk==8){gC-=4.*d0;} gC=clamp(gC/U.misc.w*1.6,-1.,1.); gn=clamp(2.309*he/max(length(n),1e-9),1.,5.); n=normalize(n+vec3f(1e-9,0,0)); if(ssd){ ssd=false; diff=true; M.n=n; }else{ shade=true; } } }

   if(shade){
    M=Mt(vec3f(.5),.6,0.,.04,vec3f(0),0.,vec3f(1),0.,0.,0.,0.,0.,vec3f(0),0.,n); let v=-rd;
    if(ground){ gn=1.; M.col=U.floor.rgb*(.97+.06*fbm(hp*7.)); M.rough=.42; M.f0=.03; hid=0u; }
    else{ if(inside&&onG){ n=-n; } M.n=n; mater(hid,hp,hq,ha,n,v); if(M.bump>0.){ var g=vec3f(0); let h=max(.0004,eps); for(var i=0;i<4;i++){ let e=vec3f(f32(((i+3)>>1)&1)*2.-1.,f32((i>>1)&1)*2.-1.,f32(i&1)*2.-1.); g+=e*bump(hid,hp+e*h,hq+e*h,ha); } g/=4.*h; g-=n*dot(g,n); M.n=normalize(n-g*M.bump); if(dot(M.n,v)<.02){ M.n=normalize(M.n+v*(.03-dot(M.n,v))); } } }
    if(first){ first=false; A0+=vec4f(select(M.col,vec3f(1),onG||M.emi.x+M.emi.y>.5),select(0.,1.,hid==HUMAN)); A1+=vec4f(M.n,length(hp-U.eye.xyz)); if(!ground&&hid!=HUMAN){alpha+=1.;} path0=1.; }
    if(dif){ M.rough=max(M.rough,.35); M.coat*=.0; } L+=min(T*M.emi,vec3f(select(CLAMP*3.,1.6,dif)));
    if(onG){ // clear body: reflect or refract
     if(inside){ T*=exp(-M.abso*t); } let a=max(M.rough*M.rough,.0008); let m=ggx(M.n,v,a); let c=max(dot(v,m),0.); let eta=select(1./M.ior,M.ior,inside); let f0=pow((M.ior-1.)/(M.ior+1.),2.); let c2=1.-eta*eta*(1.-c*c); var F=1.; if(c2>0.){ F=schl(f0,select(c,sqrt(c2),inside)); }
     if(rnd()<F){ rd=normalize(reflect(rd,m)); ro=hp+n*eps*3.*gn; }else{ rd=normalize(eta*rd+(eta*c-sqrt(max(c2,0.)))*m); ro=hp-n*eps*3.; inside=!inside; if(!inside){T*=mix(vec3f(1),M.col,.5);} else {T*=mix(vec3f(1),M.col,.5);} } if(depth==0){soft=true;} fresh=true; depth++; ig++; if(ig>18u){break;} depth=max(0,depth-1); continue; }
    if(depth>DEPTH){ break; }
    let nvs=max(dot(M.n,v),0.); var spec=false; var a=M.rough*M.rough; var tint=vec3f(1);
    if(M.coat>0.&&rnd()<M.coat*schl(.04,nvs)){ spec=true; a=.004; }
    else { let m=ggx(M.n,v,max(a,.001)); let c=max(dot(v,m),0.); if(ground){}else if(rnd()<M.metal){ let x=1.-c; let x5=x*x*x*x*x; tint=M.col+(vec3f(1)-M.col)*x5; spec=true; } else if(!ground&&rnd()<schl(M.f0,c)*(1.-.5*M.rough)){ spec=true; } if(spec){ rg=a; rd=normalize(reflect(rd,m)); T*=tint; if(dot(rd,n)<=0.){break;} ro=hp+n*eps*3.*gn; soft=true; fresh=true; depth++; continue; } }
    if(spec){ rd=normalize(reflect(rd,ggx(M.n,v,a))); if(dot(rd,n)<=0.){break;} ro=hp+n*eps*3.*gn; soft=true; fresh=true; depth++; continue; }
    T*=M.col*(1.+M.sheen*pow(1.-nvs,3.)*2.5);
    if(M.sss>0.&&depth<2){ let l=M.sss*M.ssc; let u=rnd(); let ll=select(select(l.z,l.y,u<.66),l.x,u<.33); let r=-log(1.-rnd()*.98)*ll; let pd=exp(-vec3f(r)/l)/l; T*=pd*3./(pd.x+pd.y+pd.z); let ph=6.2831853*rnd(); let b=basis(n); hp+=(b[0]*cos(ph)+b[1]*sin(ph))*r; sn=n; st=2; continue; }
    diff=true;
   }
   if(diff){ dif=true; // light sample, then a random bounce
    var nn=M.n; var back=false; if(vol){ nn=vec3f(0); }else if(M.tl>0.&&rnd()<M.tl){ back=true; nn=-M.n; n=-n; hp+=n*M.th; }
    var pick=rnd(); var li=0; var pr=U.light[0].w; for(var i=0;i<3;i++){ let w=U.light[i*4].w; if(pick<w||i==2){ li=i; pr=w; break; } pick-=w; }
    let a=U.light[li*4+1].xyz; let b=U.light[li*4+2].xyz; let E=U.light[li*4+3]; let q=U.light[li*4].xyz+a*(rnd()*2.-1.)+b*(rnd()*2.-1.); let o=hp+n*eps*4.*select(gn,0.,vol); let w=q-o; let r2=dot(w,w); let ld=w/sqrt(r2); let cr=cross(a,b); let nl=normalize(cr);
    let cl=max(-dot(ld,nl),0.); let cs=select(max(dot(ld,nn),0.)*select(1.,step(0.,dot(ld,n)),!ground)/PI,.0795775,vol); let G=cl*cs*4.*length(cr)/r2/max(pr,1e-4);
    if(vol){ let z=rnd()*2.-1.; let ph=6.2831853*rnd(); let r=sqrt(1.-z*z); nrd=vec3f(r*cos(ph),r*sin(ph),z); nro=hp; }else{ nrd=cosd(nn); if(dot(nrd,n)<0.){ nrd=reflect(nrd,n); } nro=o; }
    depth++; let mxT=max(T.x,max(T.y,T.z)); if(depth>2){ let ps=clamp(mxT,.05,.95); if(rnd()>ps){ if(G<=0.){break;} depth=99; } else { T/=ps; } }
    soft=false; let c=T*E.rgb*G*1.; if(G>0.){ pend=c; shadow=true; dl=sqrt(r2)*.999; ro=o; rd=ld; fresh=true; } else { ro=nro; rd=nrd; fresh=true; if(depth>DEPTH){break;} }
   }
  }
  sum+=clamp(L,vec3f(0),vec3f(60)); }
 acc[k]+=vec4f(sum,alpha); aov[k*2u]+=A0; aov[k*2u+1u]+=A1; }
fn bgc(px:vec2u)->vec3f{ let y=f32(px.y)/f32(U.res.y); let x=f32(px.x)/f32(U.res.x)-.5; return mix(U.bg0.rgb,U.bg1.rgb,sst(0.,1.,y))*(1.-.22*x*x); }
