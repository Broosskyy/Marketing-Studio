const combat=new Float32Array(core.memory.buffer,core.feedback(),11)
let assist=mobile,heldAt=0,stop=0,pull=0,comboText='',comboUntil=0,previousShot=0
let offset=0,aimTime=-1
let cameraX=0,cameraZ=0,lastX=0,lastZ=0,oldCombo=0,oldCores=0,oldLevel=1,heading=0
const effects=new T.Group();scene.add(effects)
const glow=new T.ShaderMaterial({
 uniforms:{hot:{value:0},fade:{value:1},clock:{value:0}},
 transparent:true,depthWrite:false,blending:T.AdditiveBlending,side:T.DoubleSide,
 vertexShader:`varying vec2 tex;
 void main(){
 vec4 a=modelViewMatrix*instanceMatrix*vec4(0.,-.5,0.,1.);
 vec4 b=modelViewMatrix*instanceMatrix*vec4(0.,.5,0.,1.);
 vec4 p=mix(a,b,uv.y);
 vec2 axis=b.xy-a.xy;
 p.xy+=normalize(vec2(-axis.y,axis.x)+.0001)*position.x*length(instanceMatrix[0].xyz)*2.;
 gl_Position=projectionMatrix*p;tex=uv;
 }`,
 fragmentShader:`varying vec2 tex;uniform float hot,fade,clock;
 void main(){
 float x=2.*tex.x-1.,t=tex.y;
 float phase=t*39.-clock*58.;
 float wave=sin(phase)*.36*(.4+.6*sin(3.14159*t));
 float r=abs(x);
 float core=exp(-r*20.);
 float helix=exp(-abs(x-wave)*52.)+exp(-abs(x+wave)*52.);
 float dash=pow(.5+.5*cos(t*62.-clock*135.),7.);
 vec3 edge=hot>1.5?vec3(.69,.018,1.3):hot>.5?vec3(1.,.21,.008):vec3(.014,.54,1.1);
 vec3 light=edge*(exp(-r*4.)*(.96+dash)+helix*(.65+.55*dash))+vec3(2.4)*core;
 gl_FragColor=vec4(light,fade);
 }`
})
const impact=new T.PointLight(0xff8234,0,9,1.8)
effects.add(impact)
const barrelLight=new T.PointLight(0x47dfff,0,5,1.7)
effects.add(barrelLight)
const tracer=new T.InstancedMesh(new T.PlaneGeometry(),glow,4)
tracer.frustumCulled=false;effects.add(tracer)
const up=new T.Vector3(0,1,0),path=new T.Vector3()
function streak(src,to,width){
 path.subVectors(to,src)
 tmp.position.lerpVectors(src,to,.5)
 tmp.scale.set(width,path.length(),width)
 tmp.quaternion.setFromUnitVectors(up,path.normalize());tmp.updateMatrix()
 tracer.setMatrixAt(tracer.count++,tmp.matrix)
}
const ring=new T.Mesh(new T.RingGeometry(.936,1,96),new T.MeshBasicMaterial({color:0x74fdff,transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.AdditiveBlending}))
ring.rotation.x=-Math.PI*.5;effects.add(ring)
const shower=new T.InstancedMesh(new T.BoxGeometry(),new T.MeshBasicMaterial({color:0xffb451,transparent:true,depthWrite:false,blending:T.AdditiveBlending}),192)
shower.frustumCulled=false;effects.add(shower)
const sparks=[]
function scatter(x,y,z,amount){
 for(let q=0;q<amount;q++){
  const a=6.28*random(),speed=random()*10+2
  sparks.push({x,y,z,t:S[9],vx:Math.sin(a)*speed,vy:random()*9,vz:Math.cos(a)*speed,d:.17+random()*.46})
 }
 if(sparks.length>192)sparks.splice(0,sparks.length-192)
}
function resetFX(){
 offset=0;aimTime=-1
 cameraX=cameraZ=lastX=lastZ=stop=pull=previousShot=oldCombo=oldCores=comboUntil=heading=0
 oldLevel=1;sparks.length=0;impact.intensity=0;barrelLight.intensity=0
}
function notice(text,duration){
 comboText=text;comboUntil=S[9]+duration
}
function updateFX(dt){
 const [x,z,,,lv,,,cores,,t,dash,pulse,gun]=S
 const [,,tx,tz,shot,hit,lx,lz,lock,sx,sz]=combat
 const tSince=t-hit
 impact.intensity*=Math.exp(-dt*12)
 barrelLight.intensity*=Math.exp(-dt*24)
 if(shot!==previousShot){
  previousShot=shot
  barrelLight.position.set(x+Math.sin(core.heading())*1.6,1.65,z+Math.cos(core.heading())*1.6)
  barrelLight.color.setHex(gun===2?0xa73aff:gun?0xff691c:0x45eaff);barrelLight.intensity=gun?14:6
  if(tSince<.105){
   scatter(tx,sightLine[4],tz,gun?42:12)
   impact.position.set(tx,sightLine[4],tz);impact.intensity=gun?36:9
  }
 }
 if(cores!==oldCores||lv>oldLevel||Math.floor(S[22]/10)>Math.floor(oldCombo/10)){
  notice(cores!==oldCores?(cores===6?'WÄCHTER AKTIV':'REAKTOR '+cores+' / 6'):(lv>oldLevel?'STUFE '+lv+'   //   TURBO':'KETTE ×'+Math.floor(S[22]/10)*10),1.25)
  if(shake)stop=.052
  scatter(x,1.65,z,35);impact.position.set(x,3,z);impact.intensity=38
 }
 oldCores=cores;oldLevel=lv;oldCombo=S[22]
 ring.visible=pulse>6.36
 if(ring.visible){
  const u=(7-pulse)/.64
  ring.position.set(sx,.36,sz)
  ring.scale.setScalar(8.7*(1-(1-u)**2));ring.material.opacity=1-u*u
 }
 tracer.count=0
 if(core.flash()>0){
  const to=new T.Vector3(tx,sightLine[4],tz)
  if(gun===2){
   const dx=tx-x,dz=tz-z
   to.sub(new T.Vector3(x,1.73,z)).multiplyScalar(23/Math.max(.1,Math.hypot(dx,dz))).add(new T.Vector3(x,1.73,z))
  }
  for(const arm of limbs){
   const src=arm.gun.localToWorld(new T.Vector3(0,0,1.37))
   streak(src,to,gun===2?.86:gun?.52:.35)
  }
  glow.uniforms.hot.value=gun;glow.uniforms.fade.value=Math.min(1,core.flash()*21);glow.uniforms.clock.value=t
  tracer.instanceMatrix.needsUpdate=true
 }
 shower.count=0
 for(let j=sparks.length-1;j>=0;j--){
  const p=sparks[j],a=t-p.t
  if(a>=p.d){sparks.splice(j,1);continue}
  tmp.position.set(p.x+a*p.vx,Math.max(.22,p.y+a*(p.vy-10*a)),p.z+a*p.vz)
  tmp.quaternion.setFromUnitVectors(up,path.set(p.vx,p.vy-a*20,p.vz).normalize())
  tmp.scale.set(.026,(1-a/p.d)*.48,.026)
  tmp.updateMatrix();shower.setMatrixAt(shower.count++,tmp.matrix)
 }
 shower.instanceMatrix.needsUpdate=true
 cross.classList.toggle('locked',!!lock)
 cross.classList.toggle('hit',tSince<.11)
}
function follow(dt,now){
 if(mobile){
  camera.fov=W<H?61:51
  shoulderCamera()
  return
 }
 const x=S[0],z=S[1],t=now*.001
 const k=1-Math.exp(-dt*(mobile?26:13)),kick=shake?Math.max(0,S[18])*(mobile?.34:1):0
 const dx=x-lastX,dz=z-lastZ
 lastX=x;lastZ=z
 cameraX+=(x-cameraX)*k;cameraZ+=(z-cameraZ)*k
 cameraX=x+T.MathUtils.clamp(cameraX-x,-.66,.66)
 cameraZ=z+T.MathUtils.clamp(cameraZ-z,-.66,.66)
 const speed=Math.hypot(dx,dz)/Math.max(.001,dt)
 pull+=(Math.min(1,speed/17)-pull)*(1-Math.exp(-dt*6))
 if(core.flash()>0||S[12]===2)aimTime=S[9]+.72
 const shoulder=S[9]<aimTime?Math.min(view[2]*camera.aspect*.22,2.52):0
 offset+=(shoulder-offset)*(1-Math.exp(-dt*(shoulder?14:4)))
 const sx=offset*Math.cos(view[0]),sz=offset*Math.sin(view[0])
 camera.position.set(cameraX+sx+view[3]+Math.sin(t*84)*kick*.39,view[4]+kick*.28*Math.cos(t*92),cameraZ+sz+view[5])
 camera.lookAt(x+sx*.56,view[6],z+sz*.56)
 const targetFov=(W<H?61:51)+pull*6+(shake&&S[11]>6.8?(S[11]-6.8)*16:0)
 camera.fov+=(targetFov-camera.fov)*Math.min(1,dt*11)
}
const radarCtx=document.querySelector('#scope').getContext('2d')
const units=new Float32Array(core.memory.buffer,core.enemies(),128*6)
const kinds=new Int32Array(units.buffer,units.byteOffset,units.length)
function drawRadar(){
 const c=radarCtx,a=view[0],sn=Math.sin(a),cs=Math.cos(a)
 c.clearRect(0,0,240,240)
 c.save();c.translate(120,120)
 const disk=(r,fill,stroke)=>{
  c.beginPath();c.arc(0,0,r,0,Math.PI*2);c.fillStyle=fill;c.strokeStyle=stroke;c.fill();c.stroke()
 }
 c.lineWidth=2;disk(116,'#051324d9','#92b6cd99');c.clip()
 c.save();c.rotate(-a)
 c.translate(-S[0]*4,-S[1]*4)
 c.strokeStyle='#5576856b';c.lineWidth=19
 for(let q=-4;q<=4;q++){
  c.beginPath();c.moveTo(q*96,-396);c.lineTo(q*96,396);c.moveTo(-396,q*96);c.lineTo(396,q*96);c.stroke()
 }
 c.restore()
 c.lineWidth=1;disk(60,'transparent','#9cd1ea55')
 c.fillStyle='#73f7ff23';c.beginPath();c.moveTo(0,0);c.lineTo(-113,-147);c.lineTo(113,-147);c.fill()
 function mark(x,z,type){
  let dx=x-S[0],dz=z-S[1],d=Math.hypot(dx,dz)
  if(d>27&&type!==3)return
  let factor=Math.min(4,103/Math.max(.01,d))
  c.save();c.translate((cs*dx+sn*dz)*factor,(cs*dz-sn*dx)*factor)
  if(type===3){c.rotate(.7854);c.lineWidth=3;c.strokeStyle='#ffcb26';c.strokeRect(-7,-7,14,14)}
  else disk(type===2?10:5,type===4?'#ffc42f':'#ff5538','#ff9273')
  c.restore()
 }
 for(let i=0;i<core.enemyCount()*6;i+=6)if(kinds[i+5]&&units[i+2]>0)mark(units[i],units[i+1],kinds[i+5]===3?4:kinds[i+5])
 mark(S[16],S[17],3)
 c.rotate(Math.PI-core.heading()-a)
 c.fillStyle='#fff';c.beginPath();c.moveTo(0,-15);c.lineTo(11,10);c.lineTo(0,6);c.lineTo(-11,10);c.fill()
 c.restore()
}
