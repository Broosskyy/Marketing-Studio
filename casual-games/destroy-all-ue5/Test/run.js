// Fixed 60 Hz replay. All movement and combat go through the normal command interface.
function replay(c) {
 const s=new Float32Array(c.memory.buffer,c.state(),25)
 c.init()
 function act(frames,x,z,tx,tz,keys=13){
  for(let i=0;i<frames&&!s[14];i++)
   c.step(1/60,x,z,tx-s[0],tz-s[1],keys)
 }
 act(120,0,0,-8,-8,5)
 act(190,0,-1,16,-32)
 act(130,0,0,16,-32)
 act(190,0,1,0,0)
 act(285,1,0,40,16)
 act(135,0,0,40,16)
 function go(x,z){
  for(let i=0;i<1800&&!s[14]&&Math.hypot(x-s[0],z-s[1])>.13;i++){
   let dx=x-s[0],dz=z-s[1],d=Math.hypot(dx,dz)
   act(1,dx/d,dz/d,x,z)
  }
  if(Math.hypot(x-s[0],z-s[1])>.3)throw Error('Blocked at '+s)
 }
 go(48,0);go(48,84);act(220,0,0,40,88)
 go(48,24);go(-78,24);act(220,0,0,-80,16)
 go(24,24);go(24,-80);act(220,0,0,16,-80)
 for(let i=0;i<2100&&!s[14];i++)act(1,0,0,s[16],s[17])
 if(s[14]!==1||s[21]!==0||s[7]!==6)throw Error('Replay failed '+s)
 return Array.from(s)
}
if(typeof require==='function'){
 const bytes=require('fs').readFileSync(__dirname+'/city.wasm')
 const c=new WebAssembly.Instance(new WebAssembly.Module(bytes),{env:{sinf:Math.sin,cosf:Math.cos,atan2f:Math.atan2,memset:(p,a,n)=>{new Uint8Array(c.memory.buffer,p,n).fill(a);return p}}}).exports
 console.log(replay(c))
}
