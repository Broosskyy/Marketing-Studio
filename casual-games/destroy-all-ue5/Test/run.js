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
 act(400,0,0,0,0)
 if(s[14]!==1||s[21]!==0||s[7]!==3)throw Error('Replay failed '+s)
 return Array.from(s)
}
if(typeof require==='function'){
 const bytes=require('fs').readFileSync(__dirname+'/city.wasm')
 const c=new WebAssembly.Instance(new WebAssembly.Module(bytes),{env:{sinf:Math.sin,cosf:Math.cos,atan2f:Math.atan2,memset:(p,a,n)=>{new Uint8Array(c.memory.buffer,p,n).fill(a);return p}}}).exports
 console.log(replay(c))
}
