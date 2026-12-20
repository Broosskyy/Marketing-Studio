// Two batches per layer. Static lights have the same lifetime as the architecture.
const plane=new T.PlaneGeometry()
function lightMaterial(billboard){
 return new T.ShaderMaterial({
  transparent:true,depthWrite:false,blending:T.AdditiveBlending,
  vertexShader:`varying vec2 p;varying vec3 tint;
   void main(){
    p=uv*2.-1.;tint=instanceColor;
    vec4 v=modelViewMatrix*instanceMatrix*vec4(position,1.);
    `+(billboard?`v=modelViewMatrix*instanceMatrix*vec4(0.,0.,0.,1.);
    v.xy+=position.xy*length(instanceMatrix[0].xyz)*vec2(1.7,1.);
    v.z+=.09;`:'')+`
    tint*=1.-smoothstep(12.,38.,-v.z);
    gl_Position=projectionMatrix*v;
   }`,
  fragmentShader:`varying vec2 p;varying vec3 tint;
   void main(){
    float a=max(0.,1.-dot(p,p));
    `+(billboard?`float r=length(p*vec2(1.7,1.));
     a=a*a*(.35*exp(-r*4.)+.7*exp(-r*14.)+.35*exp(-abs(p.y)*105.));`:'a=a*a*a;')+`
    gl_FragColor=vec4(tint,a);
   }`
 })
}
const shaft=lightMaterial(false),star=lightMaterial(true)
const pools=[null,batch(plane,shaft,192),batch(plane,shaft,192)]
const halos=[null,batch(plane,star,192),batch(plane,star,192)]
const shadowTex=bitmap(128,128,c=>{
 const g=c.createRadialGradient(64,64,10,64,64,64)
 g.addColorStop(0,'#000f');g.addColorStop(.52,'#000b');g.addColorStop(1,'#0000')
 c.fillStyle=g;c.fillRect(0,0,128,128)
})
const contacts=batch(plane,new T.MeshBasicMaterial({map:shadowTex,transparent:true,opacity:.91,depthWrite:false}),96)
function resetLighting(l){
 pools[l].count=halos[l].count=0
 if(l===2)contacts.count=0
}
function lightAt(m,x,y,z,w,d,r,g,b){
 if(m.count>=m.instanceMatrix.count)return
 tmp.position.set(x,y,z);tmp.rotation.set(-Math.PI*.5,0,0)
 tmp.scale.set(w,d,1);tmp.updateMatrix()
 m.setMatrixAt(m.count,tmp.matrix)
 m.setColorAt(m.count++,color.setRGB(r,g,b))
}
function collectLighting(l,i){
 const x=F[i],y=F[i+1],z=F[i+2],c=I[i+9],w=F[i+3]
 if(l===1){
  if(c===0xfff5dc&&Math.abs(w-.63)<.01){
   lightAt(halos[l],x,y-.08,z,3,1,.41,.76,1)
   lightAt(pools[l],x,.23,z,6,6,.035,.16,.29)
  }else if(c===0x542632){
   lightAt(pools[l],x,.23,z,10,10,.64,.008,.02)
   lightAt(halos[l],x,6.65,z,5,1,1,.045,.02)
  }
 }else if(I[i+10]===13){
  lightAt(halos[2],x,y,z,1.43,1,.028,.47,.86)
  lightAt(pools[2],x,.06,z,1.66,1.66,.018,.13,.28)
 }else if(c===0x0b121e){
  const f=Math.cos(F[i+6])
  lightAt(contacts,x,.045,z,3.8,7.3,1,1,1)
  for(const s of [-1,1]){
   const a=x+s*.73
   lightAt(pools[l],a,.052,z+f*3.1,2.1,5.1,.034,.32,.49)
   lightAt(pools[l],a,.049,z-f*2.35,1.9,3.4,.51,.008,.024)
   lightAt(halos[l],a,.91,z+f*2.27,1.7,1,.19,1,1.45)
   lightAt(halos[l],a,.83,z-f*2.25,1.8,1,1.1,.02,.025)
  }
 }else if(c===0xff483a&&Math.abs(w-.85)<.01){
  lightAt(halos[l],x,y,z,2.4,1,1.8,.028,.023)
  lightAt(pools[l],x,.05,z,3,3,.26,.004,.012)
 }
}
// Wind-driven drops in a repeating volume, evaluated entirely on the GPU.
let rainEnabled=true
const drops=new T.BufferGeometry(),seeds=[]
for(let j=0;j<3200;j++){
 const x=random(),y=random(),z=random()
 seeds.push(x,y,z,x,y,z)
}
drops.setAttribute('position',new T.Float32BufferAttribute(seeds,3))
const rain=new T.LineSegments(drops,new T.ShaderMaterial({
 uniforms:{clock:{value:0}},transparent:true,depthWrite:false,blending:T.AdditiveBlending,
 vertexShader:`uniform float clock;varying float alpha;
 void main(){
  vec3 size=vec3(34.,16.,34.);
  float tail=float(gl_VertexID%2);
  vec3 wind=vec3(2.,-17.,.65);
  vec3 v=mod(position*size+wind*clock-cameraPosition+size*.5,size)-size*.5-wind*.027*tail;
  float d=length(v);
  alpha=(1.-tail)*smoothstep(1.,5.,d)*(1.-smoothstep(10.,15.,d));
  gl_Position=projectionMatrix*viewMatrix*vec4(cameraPosition+v,1.);
 }`,
 fragmentShader:`varying float alpha;void main(){gl_FragColor=vec4(.19,.42,.71,alpha*.29);}`
}))
rain.frustumCulled=false;scene.add(rain)
const vent=new T.Vector3()
function updateNight(time){
 rain.visible=rainEnabled;rain.material.uniforms.clock.value=time
 drops.setDrawRange(0,economy?2300:seeds.length/3)
 body.localToWorld(vent.set(0,.92,-.94))
 lightAt(halos[2],vent.x,vent.y,vent.z,1.6,1,.04,.57,.97)
 lightAt(pools[2],S[0],.042,S[1],3.7,3.7,.008,.05,.077)
 if(core.flash()>0){
  const a=Math.min(1,core.flash()*22)
  for(const arm of limbs){
   arm.gun.localToWorld(vent.set(0,0,1.41))
   const type=S[12]
   lightAt(halos[2],vent.x,vent.y,vent.z,2.4,1,(type?1.5:.18)*a,(type===2?.1:type?.45:1.4)*a,(type===1?.06:2)*a)
  }
 }
 for(let i=core.blastCount()-1;i>=Math.max(0,core.blastCount()-20);i--){
  const k=i%48*6,age=S[9]-blastData[k+3],r=blastData[k+4]
  if(age>.78)break
  if(blastData[k+5]===2)continue
  const a=(1-age/.78)**2
  lightAt(pools[2],blastData[k],.24,blastData[k+1],r*3,r*3,2.5*a,.25*a,.023*a)
  lightAt(halos[2],blastData[k],blastData[k+2],blastData[k+1],r*2.4,1,3*a,.49*a,.055*a)
 }
 for(const m of [contacts,pools[1],pools[2],halos[1],halos[2]]){
  m.instanceMatrix.needsUpdate=m.instanceColor.needsUpdate=true
 }
}
