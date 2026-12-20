// RX-07. Each articulated section is batched once in local space.
const pilot=new T.Group()
scene.add(pilot)
const armor=new T.MeshStandardMaterial({vertexColors:true,roughness:.43,metalness:.39})
armor.onBeforeCompile=s=>{
 s.uniforms.abrasion={value:surfaces}
 s.vertexShader='varying vec3 part;\n'+s.vertexShader.replace('#include <project_vertex>','part=position;\n#include <project_vertex>')
 s.fragmentShader='varying vec3 part; uniform sampler2D abrasion;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
 vec2 faceUV=part.xy+vec2(.31,.17)*part.z;
 float grit=texture2D(abrasion,faceUV*.71).x;
 float rim=1.-abs(dot(normal,normalize(vViewPosition)));
 float scratches=texture2D(abrasion,faceUV*vec2(.07,1.2)).g;
 outgoingLight*=.83+.33*grit;
 outgoingLight+=smoothstep(.86,1.,scratches)*.17*rim;
 outgoingLight+=vec3(.86,.074,.22)*pow(rim,2.)*max(0.,-normal.x);
 outgoingLight+=vec3(.11,.42,.68)*pow(max(0.,reflect(-normalize(vViewPosition),normal).y),5.);
 outgoingLight+=pow(rim,3.)*vec3(.16,.42,.73);
 if(vColor.b>1.1)outgoingLight+=vColor;
 else outgoingLight+=vColor*vec3(.24,.25,.26);
 #include <opaque_fragment>`)
}
const night=0x141d2a,gunmetal=0x394454,steel=0x8795a1,shell=0xd0d5cd,lava=0xf3631b,ion=0x47fbff
const groupAt=(parent,x,y,z)=>{
 let o=new T.Group();o.position.set(x,y,z);parent.add(o);return o
}
function forge(parent,fn){
 const vertices=[],colors=[]
 function add(g,x,y,z,w,h,d,c,rx=0,ry=0,rz=0){
  const rgb=new T.Color(c)
  if(c===ion)rgb.multiplyScalar(3)
  const matrix=new T.Matrix4().compose(new T.Vector3(x,y,z),new T.Quaternion().setFromEuler(new T.Euler(rx,ry,rz,'YXZ')),new T.Vector3(w,h,d))
  const v=new T.Vector3()
  for(let i=0;i<(g.index||g.attributes.position).count;i++){
   v.fromBufferAttribute(g.attributes.position,g.index?g.index.getX(i):i).applyMatrix4(matrix)
   vertices.push(v.x,v.y,v.z);colors.push(rgb.r,rgb.g,rgb.b)
  }
 }
 const plate=(...p)=>add(geo[4],...p)
 const bar=(...p)=>add(geo[0],...p)
 const cylinder=(...p)=>add(geo[2],...p)
 const tube=(path,r,c)=>add(new T.TubeGeometry(new T.CatmullRomCurve3(path.map(p=>new T.Vector3(...p))),12,r,7,false),0,0,0,1,1,1,c)
 fn(plate,bar,cylinder,tube)
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(vertices,3))
 g.setAttribute('color',new T.Float32BufferAttribute(colors,3));g.computeVertexNormals()
 let m=new T.Mesh(g,armor);m.castShadow=true;m.receiveShadow=true;parent.add(m)
}
const body=groupAt(pilot,0,1.42,0),helmet=groupAt(body,0,1.31,.13)
forge(body,(p,b,c,t)=>{
 p(0,.01,0,.98,.44,.67,gunmetal)
 for(let i=0;i<5;i++)p(0,.18+i*.102,0,.69+i*.055,.08,.56+i*.05,i%2?steel:night)
 p(0,.79,0,1.36,.75,.91,night)
 p(0,.95,.25,1.29,.44,.68,shell,-.27)
 p(0,.8,.54,.56,.58,.24,gunmetal,.18)
 for(let i=0;i<4;i++)b(0,.68+i*.08,.674,.35,.035,.04,i===3?ion:night)
 c(0,1.16,.13,.61,.27,.54,gunmetal)
 p(0,.74,-.45,.96,1.02,.52,gunmetal)
 for(let i=0;i<6;i++)b(0,.23+i*.066,-.7,.45,.037,.13,steel,-.22)
 for(let i=0;i<6;i++)c(0,.92,-.65-i*.047,.78-i*.113,.09,.78-i*.113,[steel,night,lava,night,ion,steel][i],Math.PI/2)
 for(let i=0;i<12;i++){
  const a=i*Math.PI/6
  b(Math.sin(a)*.265,.92+Math.cos(a)*.265,-.78,.057,.091,.074,i%3===0?ion:steel,0,0,-a)
 }
 for(let s of [-1,1]){
  p(s*.55,.85,-.46,.32,1.21,.56,lava,-.27,0,s*.14)
  p(s*.55,.74,-.65,.23,.96,.29,night,-.27,0,s*.14)
  for(let i=0;i<5;i++)b(s*(.55-i*.016),.98-i*.1,-.855+i*.028,.146,.039,.083,i===4?ion:steel,-.31)
  c(s*.51,.32,-.57,.28,.3,.28,gunmetal,-.24)
  c(s*.51,.16,-.52,.23,.058,.23,ion,-.24)
  for(let i=0;i<3;i++)t([[s*.45,.68,-.58],[s*(.65+.045*i),.57,-.62],[s*(.57+i*.04),.13,-.54],[s*.23,.02,-.25]],.027,i===1?lava:night)
  p(s*.5,.92,.4,.46,.54,.28,lava,-.27,.37*s,-s*.31)
  b(s*.48,1.05,.566,.22,.038,.045,ion,-.28,.37*s,-s*.31)
  p(s*.44,-.06,.08,.28,.48,.55,shell,.07,0,s*.24)
 }
 c(-.55,1.69,-.54,.034,.89,.034,night)
 c(-.55,2.13,-.54,.047,.09,.047,lava)
})
forge(helmet,(p,b,c)=>{
 p(0,.15,0,.65,.66,.72,night)
 p(0,.33,-.03,.72,.37,.79,shell,.13)
 p(0,.34,-.03,.22,.39,.82,lava,.13)
 p(0,.145,.32,.6,.23,.3,night)
 b(0,.165,.469,.48,.057,.043,ion)
 p(0,-.02,.31,.38,.2,.26,steel,-.25)
 for(let i=0;i<3;i++)b(0,-.08+i*.045,.45,.23,.02,.025,night)
 for(let s of [-1,1]){
  c(s*.34,.145,-.03,.3,.11,.3,gunmetal,0,0,1.57)
  c(s*.4,.145,-.03,.19,.04,.19,lava,0,0,1.57)
  b(s*.15,.18,-.37,.17,.045,.055,ion)
 }
})
const limbs=[]
for(let s of [-1,1]){
 const thigh=groupAt(pilot,.31*s,1.41,0),shin=groupAt(thigh,0,-.65,.05),foot=groupAt(shin,0,-.58,-.06)
 const arm=groupAt(body,.79*s,.94,0),gun=groupAt(arm,.17*s,-.69,0)
 limbs.push({s,thigh,shin,foot,arm,gun})
 forge(thigh,(p,b,c)=>{
  c(0,-.29,0,.34,.62,.34,steel)
  p(0,-.28,.04,.48,.46,.53,gunmetal,-.15)
  p(s*.13,-.24,.04,.32,.43,.49,shell,-.14,0,.12*s)
  c(0,-.66,.05,.38,.53,.38,night,0,0,1.57)
  c(s*.28,-.66,.05,.22,.076,.22,lava,0,0,1.57)
 })
 forge(shin,(p,b,c)=>{
  p(0,-.34,-.05,.41,.58,.39,night)
  p(0,-.22,.13,.44,.66,.36,shell,-.16)
  p(0,-.05,.23,.49,.33,.32,lava,-.39)
  for(let j of [-1,1]){
   c(j*.152,-.3,-.188,.087,.52,.087,steel,.14)
   c(j*.152,-.18,-.169,.126,.26,.126,gunmetal,.14)
  }
  b(0,-.19,-.25,.24,.051,.056,ion)
 })
 forge(foot,(p,b)=>{
  p(0,-.069,.12,.55,.19,.81,night)
  p(0,.047,.15,.54,.2,.77,gunmetal,.12)
  p(0,.053,.37,.51,.21,.35,lava,.19)
  for(let i=0;i<4;i++)b(0,-.13,-.16+i*.18,.54,.08,.098,steel)
 })
 forge(arm,(p,b,c,t)=>{
  c(s*.06,-.31,0,.36,.68,.36,night,0,0,.19*s)
  p(s*.06,.035,0,.68,.56,.86,gunmetal,-.13,0,-s*.32)
  p(s*.07,.142,-.03,.75,.54,.94,s===1?lava:shell,-.19,0,-s*.33)
  p(s*.14,.25,-.01,.54,.39,.81,s===1?lava:shell,-.19,0,-s*.33)
  for(let j of [-1,1]){
   b(s*.06,.109,j*.445,.34,.14,.077,night,0,0,-s*.32)
   for(let q=-1;q<2;q++)b(s*.06+q*.087,.11-q*s*.029,j*.49,.043,.081,.02,q===0?ion:steel,0,0,-s*.32)
  }
  p(s*.17,-.37,0,.43,.42,.49,gunmetal)
  c(.17*s,-.652,0,.38,.53,.38,steel,0,0,1.57)
  t([[.23*s,.19,-.34],[.39*s,-.07,-.41],[.36*s,-.43,-.35],[.27*s,-.65,-.13]],.038,night)
 })
 forge(gun,(p,b,c)=>{
  p(0,0,.25,.58,.59,.85,gunmetal)
  p(.08*s,.09,.26,.53,.43,.76,s>0?shell:lava,.09)
  for(let j=0;j<4;j++)b(s*.343,.12,.04+j*.105,.05,.19,.063,night,.24)
  c(0,0,.79,.53,.43,.53,night,1.57)
  for(let i=0;i<6;i++){
   const a=i*Math.PI/3
   c(Math.sin(a)*.18,Math.cos(a)*.18,1.07,.103,.58,.103,steel,1.57)
  }
  for(let i=0;i<4;i++)c(0,0,1.16+i*.064,.52-i*.08,.068,.52-i*.08,[night,lava,night,ion][i],1.57)
 })
}
function animateRig(time){
 const phase=core.stride(),kick=Math.max(0,core.flash())*1.6
 const pacing=Math.min(1,Math.abs(phase-(animateRig.prev??phase))*4)
 animateRig.prev=phase
 const gait=animateRig.gait=(animateRig.gait||0)*.68+pacing*.32
 pilot.position.set(S[0],.035,S[1]);pilot.rotation.y=mobile&&core.flash()>0?Math.atan2(combat[2]-S[0],combat[3]-S[1]):core.heading()
 body.position.y=1.42+Math.sin(time*2.7)*.012+Math.cos(phase*2)*.042*gait
 body.rotation.x=.046+.116*gait-kick*.34
 helmet.rotation.y=mode==='home'?-.32+Math.sin(time*.6)*.09:0
 for(const {s,thigh,shin,foot,arm,gun} of limbs){
  const stride=s*Math.sin(phase)*gait,lift=Math.max(0,s*Math.cos(phase))*gait
  thigh.rotation.x=-.14-stride*.46-lift*.39
  shin.rotation.x=.26+lift*.69
  foot.rotation.x=-thigh.rotation.x-shin.rotation.x
  arm.rotation.x=stride*.21
  gun.position.z=-kick
  const elevation=mobile&&core.flash()>0?Math.atan2(1.73-sightLine[4],Math.hypot(combat[2]-S[0],combat[3]-S[1])):0
  gun.rotation.x=mode==='home'?.7:elevation+.06
 }
}
