// Special attacks are reconstructed from the simulation clock, including pauses.
const ability=new Float32Array(core.memory.buffer,core.special(),13)
const lightning=new Float32Array(core.memory.buffer,core.arcs(),20)
let lastCast=0
const luminous={transparent:true,blending:T.AdditiveBlending,depthWrite:false,side:T.DoubleSide}
const filaments=batch(new T.CylinderGeometry(.42,.52,1,6),new T.MeshBasicMaterial(luminous),480)
const sigils=batch(new T.RingGeometry(.939,1,80),new T.MeshBasicMaterial(luminous),64)
const shellFX=batch(new T.SphereGeometry(1,36,22),new T.ShaderMaterial({
 ...luminous,uniforms:{time:{value:0}},
 vertexShader:`varying vec3 dir,n,shade,pt;
 void main(){
  vec4 v=modelViewMatrix*instanceMatrix*vec4(position,1.);
  dir=-v.xyz;n=normalMatrix*normal;pt=position;shade=instanceColor;
  gl_Position=projectionMatrix*v;
 }`,
 fragmentShader:`varying vec3 dir,n,shade,pt;uniform float time;
 void main(){
  float edge=pow(1.-abs(dot(normalize(dir),normalize(n))),3.);
  float wave=pow(.5+.5*cos(pt.y*87.-time*9.),8.);
  float grid=pow(.5+.5*cos(24.*atan(pt.z,pt.x)+time*2.),18.);
  gl_FragColor=vec4(shade,(edge*.68+.07*wave+.046*grid+.028));
 }`
}),32)
const mint=[.08,1.3,.81],cyan=[.028,.77,1.44],amber=[1.6,.29,.015],violet=[.83,.075,1.61],danger=[1.55,.026,.004]
const pA=new T.Vector3(),pB=new T.Vector3(),sweep=new T.Vector3()
const lensWave=new T.Vector3()
function ripple(x,y,z,age,radius){
 lensWave.set(x,y,z).project(camera)
 if(lensWave.z>1||lensWave.z<0||Math.max(Math.abs(lensWave.x),Math.abs(lensWave.y))>1.3)return
 const d=Math.hypot(camera.position.x-x,camera.position.y-y,camera.position.z-z)
 const projected=.5*radius/(Math.tan(camera.fov*Math.PI/360)*Math.max(1,d))
 grading.uniforms.ripple.value.set(.5+.5*lensWave.x,.5+.5*lensWave.y,projected,.012*(1-age))
}
function fxStamp(mesh,col,factor){
 if(mesh.count>=mesh.instanceMatrix.count)return
 tmp.updateMatrix();mesh.setMatrixAt(mesh.count,tmp.matrix)
 mesh.setColorAt(mesh.count++,color.setRGB(...col).multiplyScalar(factor))
}
function bolt(x,y,z,X,Y,Z,w,col,factor=1){
 sweep.set(X-x,Y-y,Z-z)
 tmp.position.set((x+X)*.5,(y+Y)*.5,(z+Z)*.5)
 tmp.scale.set(w,sweep.length(),w)
 tmp.quaternion.setFromUnitVectors(up,sweep.normalize())
 fxStamp(filaments,col,factor)
}
function rune(x,y,z,r,col,factor=1){
 tmp.position.set(x,y,z);tmp.rotation.set(-Math.PI*.5,0,0);tmp.scale.setScalar(r)
 fxStamp(sigils,col,factor)
}
function sphereFX(x,y,z,r,col,factor){
 tmp.position.set(x,y,z);tmp.rotation.set(0,0,0);tmp.scale.setScalar(r)
 fxStamp(shellFX,col,factor)
}
const escorts=[-1,1].map(()=>{
 const pod=new T.Group();scene.add(pod)
 forge(pod,(p,b,c)=>{
  p(0,0,0,.89,.53,.98,night);p(0,.22,0,.74,.24,.93,shell)
  b(0,0,.51,.48,.12,.08,ion)
  for(const j of [-1,1]){
   p(j*.47,.11,-.19,.24,.38,1.13,lava,.22,0,j*.36)
   c(j*.48,-.11,-.17,.23,.15,.23,ion)
  }
 })
 return pod
})
function surge(t){
 for(const m of [filaments,sigils,shellFX])m.count=0
 shellFX.material.uniforms.time.value=t
 const [x,z]=S,[,,active,start,ox,oz,vx,vz,,,warning,wx,wz]=ability
 const age=S[9]-start
 if(ability[9]!==lastCast){
  lastCast=ability[9];notice(powers[active-1][0],.85)
  voice('sine',82,1340,.55,.49);voice('noise',380,8300,.64,.41)
  for(let i=0;i<3;i++)voice('triangle',730,133,.48,.22,.35+i*.24,(i-1)*.52)
 }
 if(active===1)for(let q=0;q<3;q++){
  const a=age-.48-q*.24,X=ox+4*q*vx,Z=oz+4*q*vz
  if(a>.68)continue
  const k=a<0?.36:Math.max(0,1-a/.68)
  rune(X,.28,Z,4.35,violet,k);rune(X,.31,Z,a<0?1-a*3:1+a*6,amber,k)
  bolt(X,.21,Z,X,35,Z,a<0?.047:.58*k,violet,2.2*k)
  if(a>=0){
   bolt(X,.22,Z,X,35,Z,.26*k,[2,2,2],k)
   lightAt(halos[2],X,1.68,Z,9,1,1.7*k,.32*k,2.04*k)
   sphereFX(X,.42,Z,1+4*Math.sqrt(a),violet,k)
  }
  for(let j=0;j<12;j++){
   const angle=j*.5236+t*2,d=a<0?3.9:1.9*k
   const u=X+Math.sin(angle)*d,v=Z+Math.cos(angle)*d
   bolt(u,.24,v,u,a<0?.62:2+(j%4)*2*k,v,.073,q%2?amber:violet,k)
  }
 }
 if(active===2){
  const k=Math.min(1,age*7,(5.1-age)*3)
  sphereFX(x,.29,z,9,mint,k)
  rune(x,.24,z,9,mint,k);rune(x,.26,z,6,cyan,k)
  for(let i=0;i<46;i++){
   const a=i*2.399+t*.37,d=i%2?8.86:5.94,y=.3+((i*.43+t*.78)%2.9)
   bolt(x+d*Math.sin(a),y,z+d*Math.cos(a),x+d*Math.sin(a),y+.42,z+d*Math.cos(a),.04,mint,k)
  }
 }
 for(let j=0;j<2;j++){
  const pod=escorts[j];pod.visible=active===3
  if(!pod.visible)continue
  const a=age*3+j*Math.PI
  pod.position.set(x+2*Math.sin(a),2.6+.26*Math.cos(t*6+j),z+2*Math.cos(a))
  pod.rotation.set(.16,core.heading(),Math.sin(a)*.3)
  rune(pod.position.x,.14,pod.position.z,.48,mint)
 }
 if(warning>0){
  rune(wx,.27,wz,3,danger);rune(wx,.3,wz,warning*2.54,danger)
  sphereFX(wx,.1,wz,3,danger,.6)
  for(let i=0;i<12;i++){
   const a=i*.5236+t
   bolt(wx+2.55*Math.cos(a),.28,wz+2.55*Math.sin(a),wx+3.26*Math.cos(a),.29,wz+3.26*Math.sin(a),.08,danger)
  }
 }
 for(let i=0;i<20;i+=5){
  const life=lightning[i+4]
  if(life<=0)continue
  pA.set(lightning[i],i===15?2.54:1.76,lightning[i+1])
  for(let j=1;j<=12;j++){
   const f=j/12,d=.32*Math.sin(Math.PI*f)
   pB.set(lightning[i]*(1-f)+lightning[i+2]*f+d*Math.sin(j*21+t*97),1.96+d*Math.cos(j*16+t*81),lightning[i+1]*(1-f)+lightning[i+3]*f+d*Math.cos(j*4+t*75))
   bolt(pA.x,pA.y,pA.z,pB.x,pB.y,pB.z,.093,i===15?mint:cyan,life*13)
   pA.copy(pB)
  }
 }
 // Radial ejecta decelerate and fall back under gravity.
 grading.uniforms.ripple.value.w=0
 grading.uniforms.ratio.value=W/H
 const count=core.blastCount()
 for(let n=count-1;n>=Math.max(0,count-(economy?6:11));n--){
  const i=n%48*6,a=S[9]-blastData[i+3],r=blastData[i+4],X=blastData[i],Y=blastData[i+2],Z=blastData[i+1]
  if(a>.83)break
  if(blastData[i+5]===2)continue
  if(shake&&a<.32&&!grading.uniforms.ripple.value.w)ripple(X,Y,Z,a/.32,r*(.27+4*a))
  if(a<.3)sphereFX(X,Y,Z,r*(.18+2.73*a),amber,(1-a/.3)*1.3)
  for(let j=0;j<(economy?13:24);j++){
   const angle=n*47+j*2.4,v=r*(2.45+Math.sin(j*54)),h=r*(1.6+Math.cos(j*67)),dt=Math.max(0,a-.063)
   const f=Math.log1p(a*2)*.5,g=Math.log1p(dt*2)*.5
   const u=Math.cos(angle)*v,w=Math.sin(angle)*v
   bolt(X+u*g,Y+dt*(h-12*dt),Z+w*g,X+u*f,Y+a*(h-12*a),Z+w*f,.038,amber,1.9-a*2.24)
  }
 }
 if(shake&&S[11]>6.5)ripple(combat[9],1.3,combat[10],(7-S[11])*2,(7-S[11])*17)
 if(S[11]>6.5)sphereFX(combat[9],.14,combat[10],(7-S[11])*17,cyan,(S[11]-6.5)*1.24)
 if(S[26]>0)sphereFX(x,1.6,z,2.16,cyan,.32+.1*Math.sin(t*5))
 for(const m of [filaments,sigils,shellFX]){
  m.instanceMatrix.needsUpdate=m.instanceColor.needsUpdate=true
 }
}
