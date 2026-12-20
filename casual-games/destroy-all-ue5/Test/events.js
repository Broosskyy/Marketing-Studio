// Blast plumes, falling slabs and persistent scorch marks from the C++ event ring.
const blastData=new Float32Array(core.memory.buffer,core.blasts(),48*6)
const cloudTex=bitmap(128,128,c=>{
 for(let j=0;j<210;j++){
  const a=random()*6.283,r=random()**.65*43,x=64+Math.sin(a)*r,y=64+Math.cos(a)*r
  const g=c.createRadialGradient(x,y,0,x,y,19)
  g.addColorStop(0,'rgba(255,255,255,.29)');g.addColorStop(1,'rgba(255,255,255,0)')
  c.fillStyle=g;c.fillRect(x-19,y-19,38,38)
 }
})
const plumeMat=new T.ShaderMaterial({
 uniforms:{cloud:{value:cloudTex}},transparent:true,depthWrite:false,
 vertexShader:`varying vec2 coord;varying vec3 tint;
 void main(){
  coord=uv;tint=instanceColor;
  vec4 p=modelViewMatrix*instanceMatrix*vec4(0.,0.,0.,1.);
  p.xy+=position.xy*length(instanceMatrix[0].xyz);
  gl_Position=projectionMatrix*p;
 }`,
 fragmentShader:`uniform sampler2D cloud;varying vec2 coord;varying vec3 tint;
 void main(){
  vec3 c=mix(vec3(.021,.029,.045),vec3(.27,.225,.166),tint.g);
  c+=vec3(.87,.175,.014)*tint.b;
  gl_FragColor=vec4(c*(.6+coord.y),texture2D(cloud,coord).a*tint.r);
  #include <colorspace_fragment>
 }`
})
function batch(g,m,n){
 const b=new T.InstancedMesh(g,m,n)
 b.count=0;b.frustumCulled=false;b.setColorAt(0,new T.Color());effects.add(b);return b
}
const clouds=batch(new T.PlaneGeometry(),plumeMat,192)
const slabs=batch(new T.BoxGeometry(),new T.MeshStandardMaterial({roughness:.89}),480)
const burns=batch(new T.PlaneGeometry(),new T.MeshBasicMaterial({map:cloudTex,transparent:true,opacity:.84,depthWrite:false}),48)
const blastRings=batch(new T.RingGeometry(.947,1,48),new T.MeshBasicMaterial({transparent:true,blending:T.AdditiveBlending,depthWrite:false}),48)
let lastBlast=0
function aftermath(){
 const meshes=[clouds,slabs,burns,blastRings]
 for(const m of meshes)m.count=0
 const high=core.blastCount()
 let sounded=0
 function place(m,r,g,b){
  tmp.updateMatrix();m.setMatrixAt(m.count,tmp.matrix);m.setColorAt(m.count++,color.setRGB(r,g,b))
 }
 for(let i=Math.max(0,high-48);i<high;i++){
  const k=i%48*6,x=blastData[k],z=blastData[k+1],y=blastData[k+2],a=S[9]-blastData[k+3],size=blastData[k+4],dust=blastData[k+5]===2
  if(a<0||a>18)continue
  if(i>=lastBlast){
   if(sounded++<2)explosion(((x-S[0])*Math.cos(view[0])+(z-S[1])*Math.sin(view[0]))/12,size)
   scatter(x,y,z,26)
   impact.position.set(x,y+1,z);impact.intensity=dust?13:68
  }
  tmp.rotation.set(-1.571,0,0)
  tmp.position.set(x,.225,z);tmp.scale.setScalar(size*1.52)
  place(burns,.012,.008,.006)
  if(a<.44){
   tmp.position.y=.32
   tmp.scale.setScalar(.25+size*1.6*(1-(1-a/.44)**2))
   let power=1-a/.44
   place(blastRings,power,power*.46,power*.18)
  }
  if(a<2.8){
   for(let j=0;j<4;j++){
    const q=i*37+j*4.62,r=Math.min(1,a*3)*size*.38
    tmp.position.set(x+Math.cos(q)*r-a*.53,y+(.5+j*.35)*a+.4*j,z+Math.sin(q)*r)
    tmp.scale.setScalar(size*(.42+.74*Math.sqrt(a)))
    place(clouds,(1-a/2.8)*.55,dust?.4:.012,dust?0:Math.max(0,.8-a*1.7))
   }
  }
  if(dust&&a<7){
   for(let j=0;j<10;j++){
    const q=i*6.37+j*2.4,t=Math.min(a,1.4)
    const h=Math.max(.31,y+(.44+j*.51)*a-9*a*a)
    tmp.position.set(x+Math.sin(q)*(1.2+t*1.66),h,z+Math.cos(q)*(1.65+t*1.1))
    tmp.rotation.set(h>.32?t*3:.07,q,h>.32?j+t*2:j*.022)
    tmp.scale.set(1.68,.22,.94).multiplyScalar(Math.min(1,7-a))
    place(slabs,.085,.12,.17)
   }
  }
 }
 lastBlast=high
 for(const m of meshes){m.instanceMatrix.needsUpdate=true;m.instanceColor.needsUpdate=true}
}
