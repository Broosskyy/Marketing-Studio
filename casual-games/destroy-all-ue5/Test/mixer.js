// Offline synthesis. Music and effects have separate gain stages ahead of the limiter.
let musicVolume=.32,fxBus,musicBus,masterMeter,noiseWave,track,lastBeat=0
function mix(){
 if(!ac)return
 fxBus.gain.setTargetAtTime(volume,ac.currentTime,.018)
 musicBus.gain.setTargetAtTime(mode==='play'?musicVolume:0,ac.currentTime,.045)
}
function startAudio(){
 if(!window.AudioContext)return
 if(ac){ac.resume();mix();return}
 ac=new AudioContext()
 ac.resume()
 const limiter=ac.createDynamicsCompressor()
 limiter.threshold.value=-12;limiter.ratio.value=7;limiter.attack.value=.004
 masterMeter=ac.createAnalyser()
 limiter.connect(masterMeter).connect(ac.destination)
 fxBus=ac.createGain();musicBus=ac.createGain()
 fxBus.connect(limiter);musicBus.connect(limiter)
 noiseWave=ac.createBuffer(1,ac.sampleRate*2,ac.sampleRate)
 const noise=noiseWave.getChannelData(0)
 for(let i=0;i<noise.length;i++)noise[i]=Math.random()*2-1
 const bpm=114,unit=60/bpm/4,hz=22050
 const song=ac.createBuffer(2,Math.round(hz*unit*128),hz)
 for(let ch=0;ch<2;ch++){
  const out=song.getChannelData(ch)
  for(let n=0;n<128;n++){
   const root=[55,55,41.203,41.203,49,49,36.708,41.203][n>>4]
   const f=root*[4,6,8,4.756,4,8,6,9.513][n%8]
   const len=unit*hz
   for(let j=0;j<len*3;j++){
    const t=j/hz,k=2*Math.PI*t,env=Math.min(1,t*120)
    let v=0
    if(n%4===0)v+=.43*Math.sin(315*t+10*(1-Math.exp(-60*t)))*Math.exp(-15*t)
    if(n%4===2||n%8===7)v+=.22*Math.sin(k*root)*Math.exp(-10*t)*env
    if(n%2===0)v+=.14*(Math.random()-.5)*Math.exp(-55*t)
    if(n%8===4)v+=.13*noise[j]*Math.exp(-24*t)
    const phase=k*f*(1+.0018*ch)
    v+=.069*Math.sin(phase+.73*Math.sin(phase*2))*Math.exp(-11*t)*env*(n%2?.28:1)
    if(n%4===0)v+=.075*(Math.sin(k*root*2)+Math.sin(k*root*3))*env*Math.exp(-7*t)
    out[(Math.round(n*len)+j)%out.length]+=v
   }
  }
 }
 track=ac.createBufferSource();track.buffer=song;track.loop=true;track.connect(musicBus)
 mix();track.start()
}
function voice(type,from,to,seconds,level,delay=0,pan=0){
 if(!ac||!volume)return
 const t=ac.currentTime+delay,amp=ac.createGain(),panner=ac.createStereoPanner()
 const source=type==='noise'?ac.createBufferSource():ac.createOscillator()
 let control
 if(type==='noise'){
  source.buffer=noiseWave
  const filter=ac.createBiquadFilter();filter.type='lowpass';control=filter.frequency
  source.connect(filter).connect(amp)
 }else{source.type=type;control=source.frequency;source.connect(amp)}
 control.setValueAtTime(from,t);control.exponentialRampToValueAtTime(to,t+seconds)
 amp.gain.setValueAtTime(.0001,t);amp.gain.linearRampToValueAtTime(level,t+.006)
 amp.gain.exponentialRampToValueAtTime(.0001,t+seconds)
 panner.pan.value=Math.max(-1,Math.min(1,pan))
 amp.connect(panner).connect(fxBus)
 source.start(t);source.stop(t+seconds+.01)
}
function chime(base){
 for(let j=0;j<4;j++)voice('sine',base*[1,1.26,1.5,2][j],base*[1,1.26,1.5,2][j],.48,.21,.076*j)
}
function explosion(pan,size){
 voice('sine',132,27,.88,.84,0,pan)
 voice('noise',3700,130,Math.min(1.86,.74+.16*size),.9,.005,pan)
 voice('triangle',83,31,.54,.42,.045,pan)
 for(let j=0;j<4;j++)voice('noise',6200,850,.24,.18,.11+j*.063,pan+j*.14-.2)
}
function soundEvents(before){
 const [shots,level,parts,dash,pulse,health,kills,shield,damage]=before
 if(shots!==combat[4]){
  if(S[12]===2){
   for(const pan of [-.6,.6])voice('sawtooth',230+pan*15,1140,.25,.085,0,pan)
   voice('sine',710,82,.31,.34)
  }else if(S[12]){voice('noise',1400,3200,.39,.39);voice('triangle',240,45,.28,.45)}
  else{voice('sawtooth',890,117,.115,.115);voice('sine',1330,235,.154,.28);voice('noise',5500,700,.091,.14)}
 }
 if(S[10]>dash){voice('noise',330,5000,.46,.54);voice('sine',120,375,.29,.26)}
 if(S[11]>pulse){voice('sine',610,39,.8,.61);voice('noise',8100,200,.65,.49)}
 if(S[4]>level)chime(392)
 else if(S[5]>parts)voice('sine',740,1490,.16,.17)
 if(S[8]>kills)voice('triangle',1080,330,.3,.22,.07)
 if(S[20]>damage&&(S[2]<health||S[26]<shield))voice('square',165,69,.19,.15)
 const beat=Math.floor(core.stride()/Math.PI)
 if(beat!==lastBeat){voice('noise',650,120,.165,.22);voice('sine',97,43,.13,.22);lastBeat=beat}
}
