const mod=new WebAssembly.Module(Uint8Array.from(atob('WASM_DATA'),c=>c.charCodeAt(0)))
const core=new WebAssembly.Instance(mod,{env:{sinf:Math.sin,cosf:Math.cos,atan2f:Math.atan2,memset:(p,c,n)=>{new Uint8Array(core.memory.buffer,p,n).fill(c);return p}}}).exports
core.init()
const S=new Float32Array(core.memory.buffer,core.state(),27),F=new Float32Array(core.memory.buffer,core.data(),440000),I=new Int32Array(F.buffer,F.byteOffset,F.length)
const T=THREE,R=new T.WebGLRenderer({canvas:document.querySelector('canvas'),antialias:true,preserveDrawingBuffer:true}),scene=new T.Scene(),camera=new T.PerspectiveCamera(43,1,.25,210)
R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap
scene.background=new T.Color(0x9fe5ef);scene.fog=new T.Fog(0xadddea,47,85)
const sun=new T.DirectionalLight(0xffedd6,2.25)
scene.add(new T.HemisphereLight(0xfffaff,0xb6cceb,1.77),sun,sun.target)
sun.castShadow=true;sun.shadow.mapSize.set(1536,1536)
Object.assign(sun.shadow.camera,{left:-33,right:33,bottom:-33,top:33,near:.1,far:115});sun.shadow.camera.updateProjectionMatrix();sun.shadow.normalBias=.035;sun.shadow.bias=-.00015
const outline=new T.Shape()
outline.moveTo(-.36,-.46);for(const [x,y] of [[-.36,-.46],[.36,-.46],[.46,-.36],[.46,.36],[.36,.46],[-.36,.46],[-.46,.36],[-.46,-.36]])outline.lineTo(x,y)
outline.closePath()
const bevel=new T.ExtrudeGeometry(outline,{depth:.91,bevelSize:.04,bevelThickness:.045,bevelSegments:1}).center().rotateX(-Math.PI/2)
const geo=[new T.BoxGeometry(),bevel,new T.CylinderGeometry(.5,.5,1,12),new T.IcosahedronGeometry(.63,0)]
const mat=new T.MeshStandardMaterial({roughness:.78,flatShading:true}),tmp=new T.Object3D(),color=new T.Color()
const layers=[0,1,2].map((l)=>geo.map((g,k)=>{
 const m=new T.InstancedMesh(g,mat,l===1?15000:4000);m.castShadow=l!==0;m.receiveShadow=true;m.frustumCulled=false;scene.add(m);return m
}))
function paint(l){
 let ms=layers[l],n=core.draw(l)
 ms.forEach(m=>m.count=0)
 for(let i=0;i<n*11;i+=11){
 let x=F[i],z=F[i+2]
 if(l===1&&mode==="home"&&z>2.8)continue
 if(l&& (Math.abs(x-S[0])>29||Math.abs(z-S[1])>25))continue
 let m=ms[I[i+10]],j=m.count++
 tmp.position.set(x,F[i+1],z);tmp.rotation.set(F[i+7],F[i+6],F[i+8],'YXZ');tmp.scale.set(F[i+3],F[i+4],F[i+5]);tmp.updateMatrix()
 m.setMatrixAt(j,tmp.matrix);color.setHex(I[i+9]);if(I[i+9]===0x69edfa)color.multiplyScalar(1.7)
 m.setColorAt(j,color)
 }
 ms.forEach(m=>{m.instanceMatrix.needsUpdate=true;if(m.instanceColor)m.instanceColor.needsUpdate=true})
}
paint(0)
let W,H,mx=0,my=0,mode='home',volume=.38,zoom=1,shake=true,down=false,ac,last=0,stamp='',keys={}
onresize=()=>{W=innerWidth;H=innerHeight;camera.aspect=W/H;camera.updateProjectionMatrix();R.setSize(W,H);mx=W/2;my=H*.37};onresize()
function sound(id){
 if(!ac||!volume||!id)return
 let n=ac.createBufferSource(),d=id===3?.48:.12,b=ac.createBuffer(1,d*ac.sampleRate,ac.sampleRate),v=b.getChannelData(0),val=0
 for(let i=0;i<v.length;i++){let t=i/v.length;val=val*.91+.09*(Math.random()*2-1);v[i]=volume*(val*3+.4*Math.sin((id===3?170:270)*Math.sqrt(t)))*(1-t)**3}
 n.buffer=b;n.connect(ac.destination);n.start()
}
function play(reset){
 if(reset){core.init();stamp=''}
 if(!ac)ac=new AudioContext();ac.resume();mode='play';menu.style.display='none';hud.hidden=false;document.body.style.cursor='none'
}
function show(m){
 mode=m;keys={};down=false;document.body.style.cursor='auto';menu.style.display='flex';hud.hidden=true
 let home=m==='home',pause=m==='pause'
 menu.innerHTML='<small><b>///</b> &nbsp; PORT AZURE &nbsp; / &nbsp; SEKTOR 07</small><h1>'+(home?'DESTROY<br><b>ALL</b>':pause?'PAUSE':m==='won'?'STADT<br><b>BEFREIT</b>':'SYSTEM<br><b>OFFLINE</b>')+'</h1>'+
 (home||pause?'<p>Zerstöre alle drei Reaktoren und besiege den Wächter.<br>Sammle blaue Splitter für Reparaturen und Upgrades.</p>':'<p>'+S[6]+' Objekte zerstört &nbsp; / &nbsp; '+S[8]+' Gegner &nbsp; / &nbsp; '+Math.floor(S[9])+' s</p>')+
 '<button class=primary onclick="play('+!pause+')">'+(pause?'WEITER':home?'EINSATZ STARTEN':'NEUER EINSATZ')+' &nbsp; →</button><button onclick="settings()">EINSTELLUNGEN</button>'+
 (pause?'<button onclick="play(true)">NEUSTART</button>':'')+
 '<p><b>WASD</b> Bewegen &nbsp; <b>MAUS</b> Zielen &amp; feuern<br><b>LEER</b> Rammen &nbsp; <b>Q</b> Impuls &nbsp; <b>E</b> Upgrade<br><b>1 / 2</b> Waffen &nbsp; <b>ESC / P</b> Pause</p>'
}
function settings(){
 menu.innerHTML='<h2>EINSTELLUNGEN</h2><label>Effekte &nbsp;<input type=range value="'+volume+'" min=0 max=1 step=.01 oninput="volume=+this.value"></label><label>Kamera &nbsp;<input type=range min=.8 max=1.35 step=.05 value="'+zoom+'" oninput="zoom=+this.value"></label><label><input type=checkbox '+(shake?'checked':'')+' onchange="shake=this.checked"> Kamerabeben</label><label><input type=checkbox '+(sun.castShadow?'checked':'')+' onchange="sun.castShadow=this.checked"> Schatten</label><button onclick="show(mode)">ZURÜCK</button>'
}
show('home')
onmousemove=e=>{mx=e.clientX;my=e.clientY}
onmousedown=e=>{if(mode==='play'&&!e.button)down=true};onmouseup=()=>down=false
onkeydown=e=>{if(e.repeat)return;keys[e.code]=1
 if(e.code==='Escape'||e.code==='KeyP'){if(mode==='play')show('pause');else if(mode==='pause')play(false)}
 if(e.code==='Enter'&&mode!=='play')play(mode!=='pause')}
onkeyup=e=>keys[e.code]=0;onblur=()=>{if(mode==='play')show('pause')}
const V=new T.Vector3(),ray=new T.Raycaster(),plane=new T.Plane(new T.Vector3(0,1,0),-1.35)
function ui(){
 const [x,z,hp,xp,lv,parts,destroyed,cores,kills,t,dash,pulse,gun,over,phase,wave,tx,tz,sh,so,dmg,boss,combo,chain,up,record,shield]=S
 life.innerHTML='<b>RX–07</b> &nbsp; // &nbsp; STUFE '+lv+'<span style="float:right">'+hp+' %</span><i><span style="width:'+hp+'%"></span></i><i style="height:4px"><span style="background:cyan;width:'+xp/lv+'%"></span></i><small>'+xp+' / '+lv*100+' XP &nbsp; <em>◆ '+parts+'</em></small>'
 job.innerHTML='<small><b>01</b> &nbsp; NETZAUSFALL</small><div style="margin:8px 0">'+(boss?'WÄCHTER &nbsp; '+Math.ceil(boss)+' HP':'REAKTOREN &nbsp; '+cores+' / 3')+'</div><small>DROHNENWELLE &nbsp; '+Math.ceil(wave)+' s</small>'
 tools.innerHTML=['1　PULS','2　'+(lv>1?'RAKETE':'AB LV 2'),'Q　'+(pulse>0?Math.ceil(pulse)+' s':'IMPULS'),'LEER　'+(dash>0?dash.toFixed(1):'RAMMEN'),'E　'+(up===5?'MAX':'MOD '+up+'　◆ 12')].map((a,i)=>'<div class="'+([!gun,gun,pulse<=0,dash<=0,parts>=12][i]?'on':'')+'">'+a+'</div>').join('')
 stats.innerHTML='<b>'+destroyed+'</b> ZERSTÖRT &nbsp; / &nbsp; '+kills+' ABSCHÜSSE<br><small>'+(record>=10?'<em>✓ KETTE ×10　 SCHILD '+shield+'</em>':'KETTE　'+record+' / 10　 +40 SCHILD')+'</small>'
 note.innerHTML=over>0?'<em>STUFE '+lv+' • TURBO '+Math.ceil(over)+' s</em>':combo>1?'<b>×'+combo+' KETTE</b>':wave>27?'DROHNEN IM ANFLUG':''
 cross.style.left=mx+'px';cross.style.top=my+'px'
 V.set(tx,boss?4:6.5,tz).project(camera)
 pin.style.left=Math.max(54,Math.min(W-54,(V.x+1)*W/2))+'px';pin.style.top=Math.max(52,Math.min(H-99,(1-V.y)*H/2))+'px'
 pin.innerText=(boss?'BOSS':'ZIEL')+' '+Math.round(Math.hypot(tx-x,tz-z))+' m'
 hud.style.boxShadow=dmg>0?'inset 0 0 75px #ff3924':''
}
function frame(now){
 let dt=Math.min(.1,(now-last)/1000);last=now
 if(mode==='play'){
 ray.setFromCamera({x:2*mx/W-1,y:1-2*my/H},camera);ray.ray.intersectPlane(plane,V)
 const k=c=>keys[c]||0,buttons=+down+2*k('Space')+4*k('KeyQ')+8*k('Digit2')+16*k('Digit1')+32*k('KeyE')
 let audio=0
 while(dt>0){let sub=Math.min(dt,1/60);core.step(sub,k('KeyD')-k('KeyA'),k('KeyS')-k('KeyW'),V.x-S[0],V.z-S[1],buttons);dt-=sub;audio=Math.max(audio,S[19])}
 keys.KeyE=0;sound(audio);if(S[14])show(S[14]===1?'won':'lost')
 }
 let x=S[0],z=S[1],home=mode==='home',j=shake&&mode==='play'?Math.max(0,S[18])*.65:0
 if(home){camera.position.set(-2.4,3.8,6.1);camera.lookAt(-2.05,1.38,-.55)}
 else{camera.position.set(x+j*(Math.random()-.5),20*zoom,z+16*zoom);camera.lookAt(x,1,z-1)}
 camera.updateMatrixWorld()
 sun.position.set(x-23,40,z+16);sun.target.position.set(x,0,z)
 let key=[core.version(),Math.floor(x*2),Math.floor(z*2)].join()
 if(key!==stamp){paint(1);stamp=key}
 paint(2);if(mode==='play')ui()
 R.render(scene,camera);requestAnimationFrame(frame)
}
requestAnimationFrame(frame)
