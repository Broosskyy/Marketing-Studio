// Port Azure • deterministic tiles for shops, offices and the distant skyline
let seed=80413
function random(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
function bitmap(w,h,paint){
 const c=document.createElement('canvas');c.width=w;c.height=h
 paint(c.getContext('2d'),w,h)
 const t=new T.CanvasTexture(c);t.anisotropy=4;return t
}
const surfaces=bitmap(512,512,(c,w,h)=>{
 const im=c.createImageData(w,h),p=im.data
 for(let i=0;i<w*h;i++){p[4*i]=random()*255;p[4*i+1]=random()*255;p[4*i+2]=random()*255;p[4*i+3]=255}
 c.putImageData(im,0,0)
})
surfaces.wrapS=surfaces.wrapT=T.RepeatWrapping
const names=['NORTH   //   09','A Z U R E','D  E  L  T  A','KAI   MOTOR','N I T R O','VECTOR +','R A D I O','J U N O']
const signs=['#ff495c','#58faff','#f15bff','#f23b24','#ff406b','#29cfc7','#82bcff','#ff4e8d']
const atlas=bitmap(2048,1536,c=>{
 const rect=(x,y,w,h,col)=>{c.fillStyle=col;c.fillRect(x,y,w,h)}
 for(let i=0;i<24;i++){
  c.save();c.translate((i%4)*512,Math.floor(i/4)*256)
  let v=i%8,accent=signs[v]
  rect(0,0,512,256,['#364657','#262c35','#735950','#555452','#394253'][i%5])
  for(let j=0;j<16;j++){
   rect(j*32,0,1,256,'#17202b88')
   rect(j*32+2,0,1,256,'#c9eeff29')
   for(let y of [15,233])rect(j*32+4,y,2,2,'#121721')
  }
  const shop=i<8,n=shop?6:3+i%4,size=444/n,y=shop?66:34,h=shop?161:165
  for(let j=0;j<n;j++){
   let x=34+j*size,w=size-6,lit=shop?j!==0:random()>.56
   rect(x-3,y-3,w+6,h+9,'#0d1620')
   let base=lit?(v%3===0?'#00cffa':random()<.58?'#ffaf56':'#fb3980'):'#37506a'
   let g=c.createLinearGradient(0,y,0,y+h)
   g.addColorStop(0,'#101722');g.addColorStop(.17,base);g.addColorStop(.8,lit?'#564039':'#1d3345');g.addColorStop(1,'#0b1524')
   rect(x,y,w,h,g)
   rect(x+2,y+7,w-4,4,lit?'#ffebc1':'#6090a0')
   if(shop){
    for(let b=0;b<4;b++){
     for(let q=0;q<7;q++){
      let m=3+17*random()
      rect(x+2+q*9,y+52+b*28-m,7,m,random()>.7?accent:'#182735ad')
     }
     rect(x,y+53+b*28,w,4,'#122028')
    }
    rect(x,y+61,w,6,'#151820')
    rect(x+11,y+70,3,45,'#f3d9ac')
   }else{
    for(let b=0;b<7;b++)rect(x+random()*(w-20),y+h*(.48+random()*.4),17,35,'#0a1a2888')
    let end=random()*115
    for(let b=0;b<end;b+=6)rect(x,y+b,w,4,'#101c26a0')
    rect(x+w*.6,y,4,h,'#101820')
    rect(x,y+h*.63,w,5,'#12212a')
   }
   rect(x+1,y+1,3,h,'#c0e0ff37')
   rect(x-2,y+h+4,w+4,3,'#b5c3c68a')
  }
  if(shop){
   rect(22,0,468,58,'#090f19')
   rect(26,3,460,2,accent)
   c.fillStyle='#ffebdc';c.shadowBlur=10;c.shadowColor=accent;c.font='italic 1000 35px Arial';c.textAlign='center'
   c.fillText(names[v],256,43,370)
   c.shadowBlur=0
   for(let x of [44,440])for(let q=0;q<3;q++)rect(x+q*10,19,6,25,accent)
   rect(22,234,468,11,'#17222f')
  }else{
   rect(24,213,464,14,'#121923')
   if(i%3===0)rect(24,218,464,3,accent)
   for(let q=0;q<8;q++)rect(29+q*56,233,49,6,'#1d2b37')
  }
  for(let j=0;j<155;j++)rect(random()*512,0,random()*2,random()*98,'#070e1e25')
  c.restore()
 }
})
atlas.colorSpace=T.SRGBColorSpace
const facade=new T.ShaderMaterial({
 uniforms:{tiles:{value:atlas},grain:{value:surfaces}},
 vertexShader:`varying vec3 wp;varying vec2 tile;varying vec3 norm;
 void main(){
 float id=floor(instanceColor.r*32.+.5);
 vec2 panel=uv;
 tile=(vec2(mod(id,4.),5.-floor(id/4.))+.006+panel*.988)/vec2(4.,6.);
 vec4 w=modelMatrix*instanceMatrix*vec4(position,1.);
 wp=w.xyz;norm=normal;
 gl_Position=projectionMatrix*viewMatrix*w;
 }`,
 fragmentShader:`uniform sampler2D tiles,grain;varying vec3 wp,norm;varying vec2 tile;
 void main(){
 vec2 cell=tile;
 #ifdef CURVED
 cell.x=(floor(tile.x*4.)+.01+.98*fract((fract(tile.x*4.)-.006)*4./.988))*.25;
 #endif
 vec3 col=texture2D(tiles,cell).rgb;
 float l=max(col.r,max(col.g,col.b));
 vec3 base=col*vec3(.28,.39,.61);
 float d=distance(wp,cameraPosition);
 float dirty=texture2D(grain,wp.xz*.08+wp.y*.061).g;
 base*=.69+.55*dirty;
 base+=col*smoothstep(.22,.86,l)*1.95;
 base+=vec3(.003,.006,.02)*(.65+.4*norm.x);
 base*=.67+.33*smoothstep(.0,.45,mod(wp.y-.2,3.));
 base=mix(base,vec3(.019,.032,.126),smoothstep(10.,68.,d)*.86);
 gl_FragColor=vec4(base,1.);
 #include <colorspace_fragment>
 }`
})
const skyline=new T.InstancedMesh(new T.BoxGeometry(),new T.ShaderMaterial({
 vertexShader:`varying vec3 w;varying vec2 coord;
 void main(){
 vec4 p=modelMatrix*instanceMatrix*vec4(position,1.);
 coord=uv*vec2(length(instanceMatrix[0].xyz)*.6,length(instanceMatrix[1].xyz)*.35);
 w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;
 }`,
 fragmentShader:`varying vec3 w;varying vec2 coord;
 void main(){
 float r=fract(sin(dot(floor(coord),vec2(12.96,32.87)))*8567.);
 vec2 window=abs(fract(coord)-.5);
 float lamps=step(max(window.x,window.y),.29)*step(.7,r);
 vec3 c=vec3(.006,.009,.038)+lamps*mix(vec3(.85,.21,.06),vec3(.1,.53,1.),step(.83,r));
 c=mix(c,vec3(.077,.048,.161),clamp(distance(cameraPosition,w)/230.-w.y*.007,.08,.78));
 gl_FragColor=vec4(c,1.);
 #include <colorspace_fragment>
 }`
}),380)
const distant=new T.Object3D()
for(let i=0;i<190;i++){
 let a=i*2.39996,r=146+random()*38,h=7+random()**3*66
 for(let q=0;q<2;q++){
  distant.position.set(r*Math.sin(a),q?h+1:h/2-2,r*Math.cos(a))
  distant.scale.set(q?3:6+random()*11,q?6:h,q?4:7+random()*10)
  distant.updateMatrix();skyline.setMatrixAt(i*2+q,distant.matrix)
 }
}
scene.add(skyline)
const reflected=new T.WebGLRenderTarget(512,288,{depthBuffer:true})
const asphalt=new T.ShaderMaterial({
 uniforms:{roadNoise:{value:surfaces},wetScene:{value:reflected.texture},pixelSize:{value:new T.Vector2()},heroPos:{value:new T.Vector2()}},
 vertexShader:`varying vec3 wp;
 void main(){vec4 w=modelMatrix*vec4(position,1.);wp=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
 fragmentShader:`varying vec3 wp;
 uniform sampler2D roadNoise,wetScene;
 uniform vec2 pixelSize,heroPos;
 void main(){
 vec2 uv=wp.xz;
 vec3 micro=texture2D(roadNoise,uv*.29).rgb;
 vec3 grain=texture2D(roadNoise,uv*.064).rgb;
 vec3 coarse=texture2D(roadNoise,uv*.006).rgb;
 float depth=distance(wp,cameraPosition);
 float track=min(abs(mod(uv.x+12.,24.)-12.),abs(mod(uv.y+12.,24.)-12.));
 float rubber=smoothstep(.04,.22,abs(fract(track*.75)-.45));
 float wet=smoothstep(.21,.76,coarse.r*.78+grain.r*.18+micro.r*.04);
 vec2 ripples=texture2D(roadNoise,uv*vec2(.014,.066)).gb;
 vec2 p=gl_FragCoord.xy/pixelSize;
 p+=((ripples-.5)*vec2(.009,.062)+(.5-micro.rg)*vec2(.006,.035))*(1.17-wet*.94);
 vec3 refl=texture2D(wetScene,p).rgb;
 refl+=texture2D(wetScene,p+vec2(.0004,.007)).rgb+texture2D(wetScene,p-vec2(.0004,.007)).rgb;
 refl/=3.;
 vec3 view=normalize(cameraPosition-wp);
 float fres=pow(1.-abs(view.y),2.);
 vec3 col=vec3(.009,.016,.034)*(.36+micro.b*.85+rubber*.36);
 col+=refl*(.18+wet*.82)*(.39+fres);
 col*=.24+.76*smoothstep(.25,1.75,length(heroPos-uv));
 col*=1.-.52*smoothstep(1.95,3.12,track);
 col=mix(col,vec3(.019,.035,.109),smoothstep(20.,59.,depth));
 gl_FragColor=vec4(col,1.);
 #include <colorspace_fragment>
 }`
})
const street=new T.Mesh(new T.PlaneGeometry(197.95,197.95),asphalt)
street.rotation.x=-Math.PI*.5;street.position.y=-.018;scene.add(street)
const posters=bitmap(2048,1024,c=>{
 for(let i=0;i<8;i++){
  c.save();c.translate(i%4*512,Math.floor(i/4)*512)
  const tint=signs[i],g=c.createLinearGradient(0,0,512,512)
  g.addColorStop(0,'#02091c');g.addColorStop(.66,'#192044');g.addColorStop(1,tint)
  c.fillStyle=g;c.fillRect(0,0,512,512)
  c.save();c.beginPath();c.arc(256,165,116,0,Math.PI*2);c.clip()
  c.fillStyle=tint;c.fillRect(0,0,512,300)
  for(let k=0;k<8;k++){c.fillStyle='#192042';c.fillRect(0,139+18*k,512,k*1.7)}
  c.restore()
  c.fillStyle=tint;c.lineWidth=7;c.strokeStyle=tint;c.strokeRect(14,14,484,484)
  c.font='900 italic 92px Arial';c.fillStyle='#ffffff';c.textAlign='center'
  c.fillText(names[i].replaceAll(' ',''),256,385,432)
  c.font='bold 34px monospace';c.fillText('S E C T O R   /   0'+(i+1),256,449,431)
  c.restore()
 }
})
posters.colorSpace=T.SRGBColorSpace
const boards=new T.ShaderMaterial({
 uniforms:{posters:{value:posters}},
 vertexShader:`varying vec2 tile;varying float distanceToSign;
 void main(){
  float i=floor(instanceColor.r*32.+.5);
  tile=(vec2(mod(i,4.),1.-floor(i/4.))+.01+uv*.98)/vec2(4.,2.);
  vec4 p=modelViewMatrix*instanceMatrix*vec4(position,1.);
  distanceToSign=-p.z;gl_Position=projectionMatrix*p;
 }`,
 fragmentShader:`varying vec2 tile;varying float distanceToSign;uniform sampler2D posters;
 void main(){
  vec3 c=texture2D(posters,tile).rgb;
  gl_FragColor=vec4(mix(c*2.35,vec3(.025,.051,.154),smoothstep(8.,53.,distanceToSign)),1.);
  #include <colorspace_fragment>
 }`
})

const curved=facade.clone();curved.defines={CURVED:1};curved.uniforms=facade.uniforms
