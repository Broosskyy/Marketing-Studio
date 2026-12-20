const mod=new WebAssembly.Module(Uint8Array.from(atob('WASM_DATA'),c=>c.charCodeAt(0)))
const core=new WebAssembly.Instance(mod,{env:{sinf:Math.sin,cosf:Math.cos,atan2f:Math.atan2,memset:(p,c,n)=>{new Uint8Array(core.memory.buffer,p,n).fill(c);return p}}}).exports
core.init()
const mobile=navigator.maxTouchPoints>0
let career=1,canSave=true
try{career=Math.max(1,Math.min(16,Number(localStorage.getItem('azure-rank-v1'))||1))}
catch{canSave=false}
function saveRank(){
 if(S[4]<=career)return
 career=Math.min(16,S[4])
 if(canSave)try{localStorage.setItem('azure-rank-v1',String(career))}catch{canSave=false}
}
function startBonus(){return Math.min(12,4*Math.floor(career/4))}

let economy=mobile
document.body.classList.toggle('touch',mobile)
const S=new Float32Array(core.memory.buffer,core.state(),31),F=new Float32Array(core.memory.buffer,core.data(),440000),I=new Int32Array(F.buffer,F.byteOffset,F.length)
const T=THREE,R=new T.WebGLRenderer({canvas:document.querySelector('canvas'),antialias:!mobile,preserveDrawingBuffer:false}),scene=new T.Scene(),camera=new T.PerspectiveCamera(43,1,.25,210)
R.shadowMap.enabled=true;R.shadowMap.type=mobile?T.PCFShadowMap:T.PCFSoftShadowMap
scene.background=new T.Color(0x1a1b40);scene.fog=new T.Fog(0x28356b,10,60)
const sun=new T.DirectionalLight(0xff4583,3.25)
scene.add(new T.HemisphereLight(0x6da4ff,0x694594,.82),sun,sun.target)
sun.castShadow=true;sun.shadow.mapSize.setScalar(mobile?768:1536)
Object.assign(sun.shadow.camera,{left:-33,right:33,bottom:-33,top:33,near:.1,far:115});sun.shadow.camera.updateProjectionMatrix();sun.shadow.normalBias=.035;sun.shadow.bias=-.00015
const outline=new T.Shape()
outline.moveTo(-.36,-.46);for(const [x,y] of [[-.36,-.46],[.36,-.46],[.46,-.36],[.46,.36],[.36,.46],[-.36,.46],[-.46,.36],[-.46,-.36]])outline.lineTo(x,y)
outline.closePath()
const bevel=new T.ExtrudeGeometry(outline,{depth:.91,bevelSize:.04,bevelThickness:.045,bevelSegments:1}).center().rotateX(-Math.PI/2)
const geo=[new T.BoxGeometry(),bevel,new T.CylinderGeometry(.5,.5,1,12),new T.IcosahedronGeometry(.63,0)]
function loft(kind){
 const ptr=core.profile(kind)
 const vertices=new Float32Array(core.memory.buffer,ptr,core.profileSize()).slice()
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.BufferAttribute(vertices,3))
 g.computeVertexNormals()
 return g
}
geo.push(loft(4),loft(5),loft(6))
const fill=new T.DirectionalLight(0x52cfff,.88)
fill.position.set(6,5,9);scene.add(fill)
const sky=new T.Mesh(new T.SphereGeometry(160,32,20),new T.ShaderMaterial({
 side:T.BackSide,depthWrite:false,
 vertexShader:'varying vec3 dir;void main(){dir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying vec3 dir;
 void main(){
 vec3 d=normalize(dir);float h=max(0.,d.y);
 vec3 c=mix(vec3(.29,.057,.14),vec3(.009,.014,.1),smoothstep(.0,.32,h));
 float r=distance(d,normalize(vec3(.03,.116,-1.)));
 float band=step(.16,fract(h*105.))+.18;
 c+=vec3(.73,.071,.061)*exp(-r*9.);
 c+=vec3(1.7,.64,.27)*band*(1.-smoothstep(.067,.069,r));
 gl_FragColor=vec4(c,1.);
 #include <colorspace_fragment>
 }`
}))
scene.add(sky)
/*DISTRICT*/
geo.push(...Array.from({length:4},()=>new T.BoxGeometry()),new T.CylinderGeometry(.5,.5,1,24,1,true))
// Fractured concrete is a chipped angular hull. Salvage keeps a clean crystal silhouette.
const rubble=new T.IcosahedronGeometry(.66,0),pos=rubble.attributes.position
for(let j=0;j<pos.count;j++){
 const x=pos.getX(j),y=pos.getY(j),z=pos.getZ(j)
 pos.setXYZ(j,x+.27*y-.13*z,Math.max(-.29,y+.15*x),z+.23*x*y)
}
rubble.computeVertexNormals()
geo.push(rubble,new T.OctahedronGeometry(.58))
const shards=new T.MeshStandardMaterial({roughness:.89,metalness:.12})
const gems=new T.MeshStandardMaterial({emissive:0x00a3eb,emissiveIntensity:1.55,roughness:.2,metalness:.52})
const mat=new T.MeshStandardMaterial({roughness:.65,metalness:.13}),tmp=new T.Object3D(),color=new T.Color()
mat.onBeforeCompile=shader=>{
 shader.vertexShader='varying vec3 portPos;\n'+shader.vertexShader.replace('#include <project_vertex>',`
 portPos=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;
 #include <project_vertex>`)
 shader.fragmentShader='varying vec3 portPos;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
 #include <color_fragment>
 vec3 surf=diffuseColor.rgb;
 float grit=fract(52.982*fract(dot(floor(portPos.xz*73.+portPos.y*83.),vec2(.06711,.00584))));
 float road=1.-step(.008,abs(portPos.y+.05));
 float glass=1.-step(.01,length(surf-vec3(.0097,.1329,.2232)));
 vec3 rayDir=normalize(portPos-cameraPosition);
 float lane=abs(fract(portPos.x/24.+.5)-.5)*24.;
 float travel=abs(fract(portPos.z/24.+.5)-.5)*24.;
 float tracks=abs(fract(min(lane,travel)*.75+.5)-.5);
 float wear=smoothstep(.03,.24,tracks);
 float pool=smoothstep(.72,1.63,sin(portPos.x*1.52+sin(portPos.z*.8))+sin(portPos.z*2.7));
 diffuseColor.rgb*=.91+.16*grit;
 if(abs(portPos.y-.205)<.002||abs(portPos.y-.175)<.002){
  vec2 q=abs(fract(portPos.xz*.78)-.5);
  float tile=1.-smoothstep(.484,.496,max(q.x,q.y));
  diffuseColor.rgb*=.27+tile*(.27+.18*grit);
 }
 if(road>.5)diffuseColor.rgb*=.58+.34*wear+.44*grit-.28*pool;
 if(glass>.5)diffuseColor.rgb=mix(vec3(.015,.056,.09),vec3(.34,.62,.78),smoothstep(-.54,.34,rayDir.y));
 `).replace('#include <roughnessmap_fragment>',`
 #include <roughnessmap_fragment>
 roughnessFactor=mix(roughnessFactor,.24,glass);
 if(road>.5)roughnessFactor=.61-.39*pool;
 `).replace('#include <opaque_fragment>',`
 outgoingLight+=road*(.035+.13*pool)*vec3(.58,.73,1.)*pow(1.-abs(rayDir.y),2.);
 outgoingLight+=glass*.21*pow(1.-abs(dot(normal,normalize(vViewPosition))),2.);
 if(surf.r>1.2)outgoingLight+=surf*.92;
 if(surf.b>1.3)outgoingLight+=vec3(.065,1.29,1.7);
 #include <opaque_fragment>`)
}
const leafMat=new T.MeshStandardMaterial({side:T.DoubleSide,roughness:.88})
leafMat.onBeforeCompile=s=>{
 s.vertexShader='varying vec3 blade;\n'+s.vertexShader.replace('#include <project_vertex>','blade=position;\n#include <project_vertex>')
 s.fragmentShader='varying vec3 blade;\n'+s.fragmentShader.replace('#include <color_fragment>',`
 #include <color_fragment>
 float fiber=fract((blade.z-abs(blade.x)*.31)*24.);
 if(fiber<.16&&abs(blade.x)>.04)discard;
 diffuseColor.rgb*=.39+.6*fiber;
 if(abs(blade.x)<.009)diffuseColor.rgb*=2.0;
 `)
}
const layers=[0,1,2].map((l)=>geo.map((g,k)=>{
 const m=new T.InstancedMesh(g,k===13?gems:k===12?shards:k===11?curved:k>=9?boards:k>=7?facade:k===6?leafMat:mat,l===1?(k===0?16000:5400):6500);m.setColorAt(0,new T.Color());m.castShadow=l!==0;m.receiveShadow=true;m.frustumCulled=false;scene.add(m);return m
}))
// Billboards for hot gases. The solid debris still follows the shared collision simulation.
const flareMat=new T.ShaderMaterial({
 transparent:true,depthWrite:false,
 vertexShader:`varying vec2 p;varying float heat;
 void main(){
 p=uv*2.-1.;
 heat=instanceColor.r;
 vec4 center=modelViewMatrix*instanceMatrix*vec4(0.,0.,0.,1.);
 center.xy+=position.xy*length(instanceMatrix[0].xyz)*1.48;
 gl_Position=projectionMatrix*center;
 }`,
 fragmentShader:`varying vec2 p;varying float heat;
 float hash(vec2 v){vec3 a=fract(vec3(v.xyx)*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
 float noise(vec2 v){vec2 i=floor(v);vec2 f=fract(v);f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+1.),f.x),f.y);}
 void main(){
 float r=length(p);
 if(r>1.) discard;
 vec2 v=p*3.2+heat*29.;
 v+=vec2(noise(v+heat),noise(v-.31))*1.17;
 float a=noise(v)+noise(v*2.7)*.49+noise(v*7.)*.24;
 float t=clamp(1.05-r+a*.46-.55+heat*.39,0.,1.);
 vec3 col=mix(vec3(.048,.038,.045),vec3(.39,.038,.004),smoothstep(.26,.55,t));
 col=mix(col,vec3(2.4,.175,.002),smoothstep(.49,.74,t));
 col=mix(col,vec3(4.,1.77,.34),smoothstep(.72,1.,t));
 gl_FragColor=vec4(col,(1.-smoothstep(.44,1.,r+.22-.27*a))*.89);
 #include <colorspace_fragment>
 }`
})
const fireballs=new T.InstancedMesh(new T.PlaneGeometry(),flareMat,1400)
fireballs.setColorAt(0,new T.Color());fireballs.frustumCulled=false;fireballs.count=0;scene.add(fireballs)
function paint(l){
 if(l===2)fireballs.count=0
 if(l)resetLighting(l)
 let ms=layers[l],n=core.draw(l)
 ms.forEach(m=>m.count=0)
 for(let i=0;i<n*11;i+=11){
 let x=F[i],z=F[i+2]
 if(l===1&&mode==="home"&&z>2.8)continue
 if(l&& (Math.abs(x-S[0])>(economy?34:44)||Math.abs(z-S[1])>(economy?34:44)))continue
 if((l===1||l===2)&&mode!=="home"){
  const front=(x-camera.position.x)*Math.sin(view[0])-(z-camera.position.z)*Math.cos(view[0])
  const side=Math.abs((x-camera.position.x)*Math.cos(view[0])+(z-camera.position.z)*Math.sin(view[0]))
  if(front < -6||side>Math.max(0,front)*camera.aspect*.55+12)continue
  if(l===1&&front>(economy?19:29)&&Math.max(F[i+3],F[i+4],F[i+5])<.9)continue
 }
 if(l===0&&I[i+9]===0x415065)continue
 if(l)collectLighting(l,i)
 let m=ms[I[i+10]],j=m.count++
 tmp.position.set(x,F[i+1],z);tmp.rotation.set(F[i+7],F[i+6],F[i+8],'YXZ');tmp.scale.set(F[i+3],F[i+4],F[i+5]);tmp.updateMatrix()
 if(l===2&&I[i+10]===3&&(I[i+9]===0xff483a||I[i+9]===0xffb514)&&F[i+3]>.48){
  m.count--
  const index=fireballs.count++
  fireballs.setMatrixAt(index,tmp.matrix)
  fireballs.setColorAt(index,color.setRGB((I[i+9]===0xff483a?.05:.58)+F[i+3]*.08,0,0))
  continue
 }
 m.setMatrixAt(j,tmp.matrix);color.setHex(I[i+9]);if(I[i+9]===0x69edfa)color.multiplyScalar(1.7)
 if(I[i+10]===12)color.multiplyScalar(.67)
 else if(I[i+10]>=7&&I[i+10]<=11)color.setRGB((I[i+10]!==8&&I[i+10]!==11?I[i+9]%8:8+I[i+9]%16)/32,0,0)
 else if(l===0&&I[i+9]===0xfff5dc)color.multiplyScalar(.47)
 else if(I[i+9]===0xff483a||I[i+9]===0xffbe61)color.multiplyScalar(1.6)
 m.setColorAt(j,color)
 }
 if(l===2&&fireballs.count){fireballs.instanceMatrix.needsUpdate=true;fireballs.instanceColor.needsUpdate=true}
 for(const m of ms)if(m.count){
  for(const a of [m.instanceMatrix,m.instanceColor]){
   a.clearUpdateRanges();a.addUpdateRange(0,m.count*a.itemSize);a.needsUpdate=true
  }
 }
}
paint(0)
/*RIG*/
/*OPTICS*/
/*FEEDBACK*/
const view=new Float32Array(core.memory.buffer,core.orbit(0,0,0,11),8)
let right=false,drag=0,turn=0,tilt=0,tap=0
let W,H,mode='home',volume=.64,zoom=.86,shake=true,down=false,ac,last=0,stamp='',keys={}
onresize=()=>{W=innerWidth;H=innerHeight;camera.aspect=W/H;camera.updateProjectionMatrix();R.setPixelRatio(Math.min(1,Math.sqrt((economy?630000:2200000)/(W*H))));R.setSize(W,H)};onresize()
/*MIXER*/
/*EVENTS*/
/*WORKSHOP*/
/*TOUCH*/
/*NIGHT*/
/*SURGE*/
/*TRANSIT*/
function play(reset){
 if(reset){resetTouch();core.init();if(mobile)core.orbit(0,0,.12,zoom*11);S[5]=startBonus();lastBlast=lastBeat=lastCast=0;resetFX();camera.fov=W<H?61:51;stamp=''}
 mode='play';startAudio();if(reset)chime(220);menu.style.display='none';hud.hidden=false;document.body.style.cursor='none'
}
function show(m){
 resetTouch();document.exitPointerLock?.();mode=m;mix();keys={};down=right=false;turn=tilt=tap=0;document.body.style.cursor='auto';menu.style.display='flex';hud.hidden=true
 let home=m==='home',pause=m==='pause'
 menu.innerHTML='<small><b>///</b> &nbsp; PORT AZURE &nbsp; / &nbsp; 0.6</small><h1>'+(home?'DESTROY<br><b>ALL</b>':pause?'PAUSE':m==='won'?'STADT<br><b>BEFREIT</b>':'SYSTEM<br><b>OFFLINE</b>')+'</h1>'+
 (home||pause?'<p>Zerstöre alle sechs Reaktoren und besiege den Wächter.<br>Sammle blaue Splitter für Reparaturen und Upgrades.</p>':'<p>'+S[6]+' Objekte zerstört &nbsp; / &nbsp; '+S[8]+' Gegner &nbsp; / &nbsp; '+Math.floor(S[9])+' s</p>')+
 (career>=4?'<small><em>REKORD LV '+career+' · STARTBONUS ◆ '+startBonus()+'</em></small>':'')+
 '<button class=primary onclick="play('+!pause+')">'+(pause?'WEITER':home?'EINSATZ STARTEN':'NEUER EINSATZ')+' &nbsp; →</button><button onclick="settings()">EINSTELLUNGEN</button>'+
 (pause?'<button onclick="play(true)">NEUSTART</button>':'')+
 mobileHelp()
}
function mobileHelp(){
 return mobile?'<p>Links laufen · Ziel antippen oder für Dauerfeuer halten<br>FEUER ziehen zum Zielen · ORBIT für Luftschlag</p>':'<p><b>WASD</b> Bewegen &nbsp; <b>F / Klick</b> Feuer &nbsp; <b>RAD</b> Zoom &nbsp; <b>C</b> Zentrieren &nbsp; <b>M</b> Karte + Talente<br><b>LINKS</b> Umsehen &nbsp; <b>RECHTS</b> Drehen<br><b>LEER</b> Rammen &nbsp; <b>Q</b> Impuls &nbsp; <b>E</b> Upgrade<br><b>1 / 2 / 3</b> Waffen &nbsp; <b>R</b> Spezial &nbsp; <b>X</b> Automatik &nbsp; <b>ESC / P</b> Pause</p>'
}
function settings(){
 menu.innerHTML='<h2>EINSTELLUNGEN</h2>'+(mobile?'<label>Zieltempo <input type=range min=.35 max=1.65 step=.05 value="'+sensitivity+'" oninput="sensitivity=+this.value;saveAim()"></label><label><input type=checkbox '+(precision?'checked':'')+' onchange="precision=this.checked;saveAim()"> Größere Trefferfläche</label>':'')+'<label>Effekte &nbsp;<input type=range value="'+volume+'" min=0 max=1 step=.01 oninput="volume=+this.value;mix()" onchange="startAudio();chime(220)"></label><label>Musik &nbsp;<input type=range value="'+musicVolume+'" min=0 max=1 step=.01 oninput="musicVolume=+this.value;mix()"></label><label>Kamera &nbsp;<input type=range min=.46 max=2.18 step=.05 value="'+zoom+'" oninput="zoom=+this.value"></label><label><input type=checkbox '+(shake?'checked':'')+' onchange="shake=this.checked"> Kamerabeben</label><label><input type=checkbox '+(rainEnabled?'checked':'')+' onchange="rainEnabled=this.checked"> Regen</label><label><input type=checkbox '+(sun.castShadow?'checked':'')+' onchange="sun.castShadow=this.checked"> Schatten</label><label><input type=checkbox '+(economy?'checked':'')+' onchange="economy=this.checked;onresize()"> Leistung priorisieren</label><button onclick="show(mode)">ZURÜCK</button>'
}
const fingers=new Map(),pressed=new Set()
let stickX=0,stickY=0
function resetTouch(){
 targetTap=null;lastConfirmed=-1;manualUntil=0;pressed.clear();fingers.clear();stickX=stickY=0;nub.style.transform=''
}
function finger(e){
 if(e.pointerType==='mouse'||mode!=='play')return
 e.preventDefault()
 const id=e.pointerId,x=e.clientX,y=e.clientY
 if(e.type==='pointerdown'){
  let key=e.target.closest('[data-key]')?.dataset.key
  if(key==='work'){workshop();return}
  if(key==='assist'){assist=!assist;saveAim();return}
  if(key==='p'){show('pause');return}
  if(key==='weapon')key=S[12]===1&&S[4]>=3?'Digit3':S[12]?'Digit1':'Digit2'
  if(e.target.closest('#stick'))key='stick'
  e.target.setPointerCapture(id)
  fingers.set(id,{x,y,key,startX:x,startY:y,since:performance.now(),moved:false})
  if(!key){
   manualUntil=performance.now()+360
   const looks=[...fingers.values()].filter(point=>!point.key)
   if(looks.length>1)for(const point of looks)point.pinched=true
  }
  if(key==='KeyF')targetTap={expires:S[9]+.16}
  if(key&&key!=='stick'){keys[key]=1;pressed.add(key);if(key==='KeyF')tap=1}
 }
 let f=fingers.get(id)
 if(!f)return
 if(e.type==='pointerup'||e.type==='pointercancel'){
  if(f.key==='stick'){stickX=stickY=0;nub.style.transform=''}
  else if(f.key)keys[f.key]=0
  else if(e.type==='pointerup'&&!f.pinched&&!f.moved&&!f.firing&&Math.hypot(x-f.startX,y-f.startY)<9){
   rayPicker.setFromCamera(ndc.set(2*x/W-1,1-2*y/H),camera)
   const {origin:o,direction:d}=rayPicker.ray
   targetTap={ray:[o.x,o.y,o.z,d.x,d.y,d.z],expires:S[9]+.32}
  }
  fingers.delete(id);return
 }
 if(f.key==='stick'){
  const r=stick.getBoundingClientRect(),a=x-r.left-r.width/2,b=y-r.top-r.height/2
  const d=Math.max(36,Math.hypot(a,b))
  stickX=a/d;stickY=-b/d;nub.style.transform='translate('+stickX*34+'px,'+(-stickY*34)+'px)'
 }else if(f.key==="KeyF"){touchMove(f,x,y)
 }else if(!f.key){
  const other=[...fingers.values()].find(v=>v!==f&&!v.key)
  if(other)zoom=Math.max(5/11,Math.min(24/11,zoom*Math.hypot(f.x-other.x,f.y-other.y)/Math.max(1,Math.hypot(x-other.x,y-other.y))))
  else if(!f.pinched&&!f.firing)touchMove(f,x,y)
 }
 f.x=x;f.y=y
}
for(const type of ['pointerdown','pointermove','pointerup','pointercancel'])addEventListener(type,finger,{passive:false})
show('home')
oncontextmenu=e=>e.preventDefault()
onmousemove=e=>{
 if(mode==='play'&&(down||right)){
  turn+=e.movementX*.005;tilt+=e.movementY*.004
  drag+=Math.abs(e.movementX)+Math.abs(e.movementY)
 }
}
onmousedown=e=>{
 if(mode!=='play'||e.sourceCapabilities?.firesTouchEvents)return
 if(e.button===0){down=true;drag=0;heldAt=performance.now()}
 if(e.button===2){right=true;drag=99}
 if((down||right)&&!document.pointerLockElement)
  document.querySelector('canvas').requestPointerLock?.()?.catch(()=>{})
}
onmouseup=e=>{
 if(e.button===0){if(down&&!right&&drag<4&&performance.now()-heldAt<180)tap=1;down=false}
 if(e.button===2)right=false
 if(!right&&!down)document.exitPointerLock?.()
}
onwheel=e=>{if(mode==='play')zoom=Math.max(5/11,Math.min(24/11,zoom*Math.exp(.12*Math.sign(e.deltaY))))}
onkeydown=e=>{if(e.repeat)return;keys[e.code]=1
 if(mode==='play'&&['KeyR','Digit1','Digit2','Digit3'].includes(e.code))pressed.add(e.code)
 if(e.code==='KeyM'){if(mode==='play')workshop();else if(mode==='pause')play(false);return}
 if(e.code==='KeyC'&&mode==='play'){
  turn=Math.atan2(Math.sin(view[7]-view[0]),Math.cos(view[7]-view[0]))
  tilt=.34-view[1];zoom=.86
 }
 if(e.code==='KeyX'&&mode==='play')assist=!assist
 if(e.code==='Escape'||e.code==='KeyP'){if(mode==='play')show('pause');else if(mode==='pause')play(false)}
 if(e.code==='Enter'&&mode!=='play')play(mode!=='pause')}
document.addEventListener('visibilitychange',()=>{
 if(document.hidden&&mode==='play')show('pause')
 if(document.hidden&&ac)ac.suspend()
})
onkeyup=e=>keys[e.code]=0;onblur=()=>{if(mode==='play')show('pause')}
const V=new T.Vector3()
function ui(){
 const [x,z,hp,xp,lv,parts,destroyed,cores,kills,t,dash,pulse,gun,over,phase,wave,tx,tz,sh,so,dmg,boss,combo,chain,up,record,shield]=S
 if(mobile){
 workBtn.textContent=S[27]?('+'+S[27]+' LV'):'KARTE';workBtn.classList.toggle('active',!!S[27]);autoBtn.textContent=assist?'AUTO':'MANUELL';autoBtn.classList.toggle('active',assist)
 pulseBtn.textContent=pulse>0?Math.ceil(pulse)+'s':'IMPULS'
 dashBtn.textContent=dash>0?dash.toFixed(1):'RAMME'
 modBtn.textContent=up===5?'MAX':'◆ '+parts+'/12'
 weaponBtn.textContent=lv<2?'LV 2':weapons[gun]
 const ready=ability[0]>=100&&!ability[2]
 ultBtn.classList.toggle('ready',ready)
 ultBtn.textContent=ability[2]?'AKTIV':ready?powers[ability[1]][0]:ability[0]+'%'
 ultBtn.style.setProperty('--charge',ability[0]+'%')
 }
 life.innerHTML='<b>RX–07</b> &nbsp; // &nbsp; STUFE '+lv+'<span style="float:right">'+hp+' %</span><i><span style="width:'+hp+'%"></span></i><i style="height:4px"><span style="background:cyan;width:'+xp/lv+'%"></span></i><small>'+xp+' / '+lv*100+' XP &nbsp; <em>◆ '+parts+'</em></small>'
 job.innerHTML='<small><b>01</b> &nbsp; '+district(x,z)+'</small><div style="margin:8px 0">'+(boss?'WÄCHTER &nbsp; '+Math.ceil(boss)+' HP':'REAKTOREN &nbsp; '+cores+' / 6')+'</div><small>DROHNENWELLE &nbsp; '+Math.ceil(wave)+' s</small>'
 tools.innerHTML=['1　PULS','2　'+(lv>1?'RAKETE':'LV 2'),'3　'+(lv>2?'PRISMA':'LV 3'),'R　'+(ability[2]?'AKTIV':ability[0]<100?ability[0]+'%':powers[ability[1]][0]),'Q　'+(pulse>0?Math.ceil(pulse)+' s':'IMPULS'),'LEER　'+(dash>0?dash.toFixed(1):'RAMMEN'),'X　'+(assist?'AUTO':'MANUELL'),'E　'+(up===5?'MAX':(up?'BLITZ '+up:'BLITZ')+'　◆ 12'),'M　'+(S[27]?'+'+S[27]+' LV':'KARTE')].map((a,i)=>'<div class="'+([!gun,gun===1,gun===2,ability[0]>=100&&!ability[2],pulse<=0,dash<=0,assist,parts>=12,S[27]][i]?'on':'')+'">'+a+'</div>').join('')
 stats.innerHTML='<b>'+destroyed+'</b> ZERSTÖRT &nbsp; / &nbsp; '+kills+' ABSCHÜSSE<br><small>'+(record>=10?'<em>✓ KETTE ×10　 SCHILD '+shield+'</em>':'KETTE　'+record+' / 10　 +40 SCHILD')+'</small>'
 note.innerHTML=over>0?'<em>STUFE '+lv+' • TURBO '+Math.ceil(over)+' s</em>':combo>1?'<b>×'+combo+' KETTE</b>':wave>27?'DROHNEN IM ANFLUG':''
 if(S[27]&&over>4&&comboUntil<=t)note.innerHTML='<b>+'+S[27]+' TALENT　/　'+(mobile?'LV':'M')+'</b>'
 if(comboUntil>t)note.innerHTML='<b>'+comboText+'</b>'
 if(ability[10]>0&&Math.hypot(x-ability[11],z-ability[12])<3)note.innerHTML='<span style="color:#ff8268">AUSWEICHEN</span>'
 if(mobile)showAim()
 else{
 if(combat[8])V.set(combat[6],2,combat[7]).project(camera)
 else V.set(x+Math.sin(view[7])*13,1.35,z-Math.cos(view[7])*13).project(camera)
 cross.hidden=down&&!right&&drag>=4||V.z>1
 cross.style.left=(V.x+1)*W/2+'px';cross.style.top=(1-V.y)*H/2+'px'
 }
 V.set(tx,boss?4:6.5,tz).project(camera)
 if(V.z>1){V.x=V.x>0?-1:1;V.y=-.35}
 const px=Math.max(54,Math.min(W-54,(V.x+1)*W/2))
 const panelWidth=mobile?245:W*.03+325
 const belowPanels=px<panelWidth||px>W-panelWidth
 const limit=mobile?(px>W-126?172:px<112?158:105):(belowPanels?H*.05+162:96)
 pin.style.left=px+'px'
 let py=Math.max(limit,Math.min(H-99,(1-V.y)*H/2))
 if(mobile&&Math.abs(px-W*.5)<68&&Math.abs(py-aimY*H)<49)py=aimY*H-43
 pin.style.top=py+'px'
 pin.innerText=(boss?'BOSS':'ZIEL')+' '+Math.round(Math.hypot(tx-x,tz-z))+' m'
 hud.style.boxShadow=dmg>0?'inset 0 0 75px #ff3924':''
}
function frame(now){
 let dt=Math.min(.1,(now-last)/1000);last=now
 if(mode==='play'){
 if(stop>0){stop-=dt;requestAnimationFrame(frame);return}
 const weight=1-Math.exp(-dt*38)
 core.orbit(dt,turn*weight,tilt*weight,zoom*11);turn*=1-weight;tilt*=1-weight
 const holding=down&&!right&&drag<4&&now-heldAt>=180
 const k=c=>keys[c]||+pressed.has(c);let buttons=(tap||k('KeyF')||+holding)+64*Number(assist)+2*k('Space')+4*k('KeyQ')+8*k('Digit2')+16*k('Digit1')+32*k('KeyE')+256*k('KeyR')+512*k('Digit3')
 if(mobile)buttons=aimTouch(buttons)
 const before=[combat[4],S[4],S[5],S[10],S[11],S[2],S[8],S[26],S[20]];let remaining=dt
 while(remaining>0){let sub=Math.min(remaining,1/60);core.control(sub,stickX+k('KeyD')-k('KeyA'),stickY+(down&&right?1:k('KeyW'))-k('KeyS'),buttons&~(remaining<dt?288:0),+(down&&!holding),+(right||mobile));remaining-=sub}
 if(before[0]!==combat[4]){targetTap=null;lastConfirmed=combat[5]>=S[9]-dt?combat[5]:-1}
 pressed.clear();tap=0;keys.KeyE=keys.KeyR=0;soundEvents(before);saveRank();if(S[14])show(S[14]===1?'won':'lost')
 }
 let x=S[0],z=S[1],home=mode==='home'
 if(home){camera.position.set(-3.2+.65*Math.sin(now*.00032),2.48,5.1);camera.lookAt(W<H?-.5:-1.64,W<H?.18:1.63,-.83)}
 else follow(dt,now)
 if(home)camera.fov=43;camera.updateProjectionMatrix()
 camera.updateMatrixWorld();sky.position.copy(camera.position)
 sun.position.set(x-29,23,z-30);sun.target.position.set(x,0,z)
 let key=[economy,Math.round(camera.aspect*10),core.version(),Math.floor(x*2),Math.floor(z*2),...view.slice(3,6).map(v=>Math.round(v*4))].join()
 if(key!==stamp){paint(1);stamp=key}
 paint(2);animateRig(home?now*.001:S[9]);updateFX(mode==='play'?dt:0);aftermath()
 if(mode==='play'){ui();drawRadar()}
 const time=home?now*.001:S[9]
 updateNight(time);surge(time);transit(time);photograph();requestAnimationFrame(frame)
}
requestAnimationFrame(frame)
