// Port Azure transit line. Geometry is merged per moving assembly.
const rail=new T.Group(),express=new T.Group(),quay=new T.Group()
scene.add(rail,quay);rail.add(express)
rail.position.set(0,7.45,-24)
function structure(parent,build){
 forge(parent,build)
 const model=parent.children[parent.children.length-1]
 model.castShadow=false
 model.material=infrastructure
}
const infrastructure=new T.MeshStandardMaterial({vertexColors:true,metalness:.27,roughness:.48})
infrastructure.onBeforeCompile=s=>{
 s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
  if(vColor.b>1.1||vColor.r>.96)outgoingLight+=vColor*1.27;
  else outgoingLight+=vColor*.113;
  #include <opaque_fragment>`)
}
structure(rail,(p,b,c)=>{
 b(0,0,0,201,.38,2.1,gunmetal)
 for(const s of [-1,1]){
  b(0,-.26,s*.99,201,.15,.18,night)
  b(0,.14,s*1.04,201,.066,.094,ion)
  for(let i=-48;i<48;i++)b(i*2,-.33,1.05*s,1.43,.092,.08,i%4?steel:0xff990c)
 }
 for(let x=-84;x<90;x+=24){
  b(x,-1.03,0,1.15,1.88,2.4,gunmetal)
  for(const s of [-1,1]){
   b(x+s*1.26,-1.15,0,3.54,.22,1.65,steel,0,0,s*.63)
   b(x+s*1.26,-1.21,.86,3.48,.08,.08,0xff950f,0,0,s*.63)
   b(x,-4.66,s*3.18,.61,6.45,.52,gunmetal)
   b(x,-2.14,s*1.67,.66,.46,3.61,steel,-s*.39)
   b(x,-4.62,s*3.45,.12,4.71,.075,ion)
  }
 }
})
structure(express,(p,b,c)=>{
 for(let j=-2;j<=2;j++){
  const x=j*7.54
  p(x,1.37,0,7.36,2.02,2.21,0xcacdd9)
  p(x,2.33,0,6.38,.22,1.9,gunmetal)
  b(x,.57,0,7.47,.36,2.08,night)
  for(const s of [-1,1]){
   b(x,1.7,s*1.09,6.92,.86,.066,night)
   b(x,1.03,s*1.12,6.92,.18,.056,0xff6025)
   for(let q=-3;q<=3;q++){
    b(x+q*.956,1.73,s*1.13,.77,.57,.046,q%3?0x167487:0x4794b6)
    b(x+q*.956,1.96,s*1.17,.73,.064,.04,ion)
   }
   for(let q of [-1,1])b(x+q*2.35,.5,s*1.07,1.24,.146,.17,ion)
  }
 }
 for(const s of [-1,1]){
  p(s*18.52,1.18,0,1.84,1.62,2.12,0xb7c9dc,0,0,-s*.48)
  b(s*19.28,1.36,0,.2,.77,1.78,night,0,0,-s*.48)
  b(s*19.63,.88,0,.15,.14,1.56,ion)
 }
})
// Ship-to-shore cranes have a truss above the quay and paired lifting cables.
structure(quay,(p,b,c)=>{
 for(let x=-84;x<90;x+=24){
  const orange=0xe45118
  for(const s of [-1,1]){
   b(x+3.45*s,5.32,99,.63,11.3,.96,orange,0,0,s*.16)
   b(x+3.45*s,5.32,104,.63,11.3,.96,orange,0,0,s*.16)
   b(x+2.6*s,10.76,101.5,.85,.86,8,gunmetal)
   b(x+1.38*s,11.5,99,.38,.52,24,orange)
   b(x+1.38*s,12.93,99,.32,.38,24,orange)
   for(let j=0;j<16;j++)b(x+1.38*s,12.22,87.7+1.5*j,.17,.18,2.08,steel,j%2?.76:-.76)
   b(x+1.38*s,15,101,.41,7,.41,orange)
   b(x+1.38*s,15.46,94,.086,.093,14.57,steel,-.38)
   b(x+1.38*s,18.64,101,.3,.28,.3,0xff2411)
   c(x+1.1*s,8.88,93,.054,5.6,.054,steel)
  }
  b(x,10.62,101,7.1,1.1,3.4,orange)
  b(x,10,99,4,.21,.23,ion)
  b(x,6,93,3.38,.44,1.16,0xffbe61)
  p(x,12.8,108,4,3.8,4,gunmetal)
 }
})
const carrier=new T.Group();scene.add(carrier)
structure(carrier,(p,b,c)=>{
 p(0,.72,0,42,3.5,10,0x762d3d)
 p(0,2.24,0,41,1.66,9.96,night)
 for(let j=-2;j<=2;j++)for(let q=-1;q<=1;q++){
  const h=1+Math.abs(j-q)%3
  for(let i=0;i<h;i++)b(j*6,4.35+i*2.68,q*2.83,5.94,2.61,2.7,[0x008296,0xc84a31,0xcda868][(i+j+q+6)%3])
 }
 b(-16.9,6.1,0,4.7,7.6,7.4,shell);b(-16.9,9.06,0,4.93,.79,7.6,night)
 b(-16.9,9.27,0,5,.16,7.7,ion)
})
// A manta light sculpture. Vertices follow a tapered wing profile. The outer
// wing flexes while the head and paired horns keep their original shape.
const mantaGeo=new T.PlaneGeometry(2,2,68,34)
const mantaMaterial=new T.ShaderMaterial({
 ...luminous,uniforms:{clock:{value:0}},
 vertexShader:`varying vec2 coord;uniform float clock;
 void main(){
  coord=position.xy;float a=abs(coord.x),v=coord.y;
  float span=sqrt(max(.0,1.-a))*(.58+.42*exp(-a*6.));
  float bend=sin(clock*2.18-3.*a+v*.54);
  vec3 p=vec3(coord.x*4.5,.38*(1.-v*v)*span+1.29*a*a*bend,
              v*2.15*span-a*a*1.21+.53*exp(-pow(abs(a-.128)*18.,2.))*max(0.,v));
  gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
 }`,
 fragmentShader:`varying vec2 coord;uniform float clock;
 void main(){
  vec2 grid=abs(fract(coord*vec2(34.,17.))-.5);
  float line=smoothstep(.419,.498,max(grid.x,grid.y));
  float rim=smoothstep(.87,.99,abs(coord.y));
  float spine=exp(-abs(coord.x)*16.);
  float wave=.5+.5*sin(abs(coord.x)*26.-clock*4.-coord.y*4.);
  vec3 col=mix(vec3(.015,.66,1.),vec3(.69,.06,1.3),abs(coord.x));
  gl_FragColor=vec4(col,(.11+.45*line+.54*rim+.31*spine)*(.46+wave*.54));
 }`
})
const manta=new T.Mesh(mantaGeo,mantaMaterial)
manta.frustumCulled=false;scene.add(manta)
const tailGeo=new T.BufferGeometry(),tailPoints=new Float32Array(40*3)
tailGeo.setAttribute('position',new T.BufferAttribute(tailPoints,3))
const tailLight=new T.Line(tailGeo,new T.LineBasicMaterial({...luminous,color:0x49f7ff}))
tailLight.frustumCulled=false;manta.add(tailLight)
// A west-coast observation wheel. Cabins are kept level by a separate transform.
const wheel=new T.Group();scene.add(wheel)
wheel.position.set(-80,10,3);wheel.rotation.y=Math.PI/2
const axle=new T.Group();wheel.add(axle)
structure(wheel,(p,b,c)=>{
 for(const s of [-1,1]){
  b(s*3,-5,0,.58,11.65,.62,steel,0,0,s*.54)
  b(s*3,-5,.34,.11,11.65,.12,0xff4488,0,0,s*.54)
 }
 c(0,0,0,3,.94,3,gunmetal,1.57)
 c(0,0,.52,2.15,.85,2.15,ion,1.57)
})
structure(axle,(p,b,c)=>{
 for(let j=0;j<48;j++){
  const a=j*Math.PI/24
  for(const r of [7.6,8.55])b(Math.cos(a)*r,Math.sin(a)*r,0,.17,1.16,.19,j%4?ion:0xff46a1,0,0,a)
  if(j%3===0)b(Math.cos(a)*4.3,Math.sin(a)*4.3,0,8.68,.125,.11,steel,0,0,a)
 }
})
const cabins=Array.from({length:16},()=>{
 const cab=new T.Group();wheel.add(cab)
 structure(cab,(p,b,c)=>{
  p(0,-.3,0,1.65,1.45,1.31,0xca3662)
  p(0,-.11,0,1.71,.73,1.4,0x153156)
  b(0,.25,0,1.68,.09,1.43,0xff7daf)
 })
 return cab
})
const atmosphere=[0x28356b,0x62465d,0x175960,0x263e83,0x613445].map(c=>new T.Color(c))
function transit(t){
 const x=S[0],z=S[1]
 const zone=districts.indexOf(district(x,z))
 scene.fog.color.lerp(atmosphere[zone],.12)
 const left=Math.abs(camera.position.z+24)
 rail.visible=left<62&&(left>3||camera.position.y<5.4)
 express.position.x=(t*12+111)%248-124
 quay.visible=z>31
 carrier.position.set(10+Math.sin(t*.078)*26,-.21+.18*Math.cos(t*1.42),114)
 carrier.visible=z>34
 wheel.visible=Math.abs(x+80)<52&&Math.abs(z-3)<49&&Math.abs(camera.position.x+80)>3
 axle.rotation.z=t*.16
 cabins.forEach((cab,i)=>{
  const a=i*Math.PI/8+axle.rotation.z
  cab.position.set(8.42*Math.cos(a),8.42*Math.sin(a),0)
 })
 manta.position.set(Math.sin(t*.43)*1.39,6.48+Math.sin(t*.73)*.44,-13.6+Math.sin(t*.35)*5.5)
 manta.rotation.set(.21,.41*Math.cos(t*.56),.22*Math.sin(t*.77)+.12)
 manta.visible=manta.position.distanceTo(camera.position)>6&&manta.position.distanceTo(camera.position)<38
 mantaMaterial.uniforms.clock.value=t
 for(let j=0;j<40;j++){
  const f=j/39
  tailPoints[j*3]=f*.78*Math.sin(t*2.4-f*5)
  tailPoints[j*3+1]=f*.72*Math.cos(t*2.36-f*5)
  tailPoints[j*3+2]=-2.1-f*4.6
 }
 tailGeo.attributes.position.needsUpdate=true
}
