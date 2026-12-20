// Screen coordinates in CSS pixels. Aiming owns its pointer until release, even over another button.
const sightLine=new Float32Array(core.memory.buffer,core.sight(),6)
const rayPicker=new T.Raycaster(),ndc=new T.Vector2(),feedbackPos=new T.Vector3()
let lastConfirmed=-1
let sensitivity=.92,targetTap=null,manualUntil=0,precision=true
function readAim(){
 try{
  const prefs=JSON.parse(localStorage.getItem('azure-touch-v1'))
  if(!prefs)return
  if(typeof prefs.assist==='boolean')assist=prefs.assist
  if(typeof prefs.precision==='boolean')precision=prefs.precision
  if(Number.isFinite(prefs.sensitivity))sensitivity=T.MathUtils.clamp(prefs.sensitivity,.35,1.65)
 }catch{}
}
function saveAim(){
 try{localStorage.setItem('azure-touch-v1',JSON.stringify({assist,precision,sensitivity}))}catch{}
}
if(mobile)readAim()
function pickAt(u,v){
 ndc.set(2*u-1,1-2*v)
 rayPicker.setFromCamera(ndc,camera)
 const {origin:o,direction:d}=rayPicker.ray
 core.point(o.x,o.y,o.z,d.x,d.y,d.z,precision?.24:0)
}
const aimY=.4
// Offset the player slightly so the helmet and antenna never sit in the sight.
function shoulderCamera(){
 const lateral=Math.min(1.05,view[2]*camera.aspect*.155)
 const x=S[0]+lateral*Math.cos(view[0]),z=S[1]+lateral*Math.sin(view[0])
 const lift=Math.max(.56,view[2]*.062)
 camera.position.set(x+view[3],view[4]+lift,z+view[5])
 camera.lookAt(x,view[6]+lift,z)
 camera.updateProjectionMatrix();camera.updateMatrixWorld()
}
function aimTouch(buttons){
 const now=performance.now()
 if(targetTap&&S[9]>targetTap.expires)targetTap=null
 // One stationary finger becomes a continuous world-space trigger. Movement
 // before the delay is an orbit. After it, dragging sweeps the weapon.
 let direct=null
 for(const f of fingers.values()){
  if(f.key||f.pinched||f.moved||now-f.since<275||buttons&1)continue
  direct=f
  f.firing=true
  break
 }
 const trigger=!!(buttons&1)||!!targetTap||!!direct
 if(trigger)manualUntil=now+650
 if(now<manualUntil)buttons&=~64
 if(targetTap?.ray){
  const r=targetTap.ray
  core.point(...r,precision?.24:0)
 }else if(trigger){
  shoulderCamera()
  if(direct)pickAt(direct.x/W,direct.y/H)
  else pickAt(.5,aimY)
 }
 shoot.classList.toggle('activeFire',trigger)
 return trigger?buttons|129:buttons
}
function showAim(){
 cross.hidden=false
 cross.classList.remove('locked','hit')
 cross.style.left='50%';cross.style.top=aimY*100+'%'
 const recent=S[9]-combat[5]<.155&&combat[5]===lastConfirmed
 const lock=!!combat[8]
 const aiming=!!targetTap||keys.KeyF||!lock
 pickAt(.5,aimY)
 cross.classList.toggle('onTarget',sightLine[3]>0)
 cross.classList.toggle('trigger',!!keys.KeyF)
 if(recent)feedbackPos.set(combat[2],sightLine[4],combat[3])
 else if(lock&&!aiming)feedbackPos.set(combat[6],2,combat[7])
 else feedbackPos.set(sightLine[0],sightLine[1],sightLine[2])
 feedbackPos.project(camera)
 const u=feedbackPos.x*W*.5,v=(1-feedbackPos.y)*H*.5
 hitMark.hidden=feedbackPos.z>1||(!recent&&!lock&&(!sightLine[3]||Math.hypot(u,v-aimY*H)<12))
 hitMark.className=recent?'confirm':lock?'tracked':'cover'
 hitMark.style.left=(W*.5+u)+'px';hitMark.style.top=v+'px'
}
function touchMove(f,x,y){
 const dx=x-f.x,dy=y-f.y
 if(!dx&&!dy)return
 const distance=Math.hypot(x-f.startX,y-f.startY)
 if(!f.moved&&distance<(f.key?3:6))return
 const gain=sensitivity*(f.key?.69:1)*Math.min(1.24,420/Math.min(W,H))
           *Math.min(1,.54+Math.hypot(dx,dy)*.066)
 turn+=(f.moved?dx:x-f.startX)*.007*gain
 tilt+=(f.moved?dy:y-f.startY)*.0046*gain
 f.moved=true
 manualUntil=performance.now()+360
}
