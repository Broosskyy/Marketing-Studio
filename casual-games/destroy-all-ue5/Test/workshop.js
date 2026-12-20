const districts=['PORT AZURE','HAFEN','PALMENHAIN','SKYLINE','NORDWERK']
function district(x,z){return districts[z>48?1:x<-48?2:x>48?3:z<-48?4:0]}
const powers=[['ORBIT',1,'Drei Luftschläge in Blickrichtung'],['STASIS',2,'5 s Gegner einfrieren und +25 Schild'],['SCHWARM',4,'Zwei Begleitdrohnen für 7 s']]
const weapons=['PULS','RAKETE','PRISMA']
function workshop(){
 show('pause')
 menu.innerHTML='<section id="work"><div><small>RX–07　 /　 STUFE '+S[4]+'</small><h2>WERKSTATT　<b>+ '+S[27]+'</b></h2>'+
 [['REAKTOR','+18 % Waffenschaden'],['PANZERUNG','+25 Schild, −1 Schaden pro Treffer'],['ANTRIEB','Mehr Tempo, schneller wieder rammen']].map(([title,hint],i)=>
 '<button '+(!S[27]||S[28+i]>=5?'disabled':'')+' onclick="if(core.upgrade('+i+'))chime(330);workshop()">'+title+'　<b>'+S[28+i]+' / 5</b><br><span>'+hint+'</span></button>').join('')+
 '<div id=loadout>'+powers.map(([name,min],i)=>'<button class="'+(ability[1]===i?'chosen':'')+'" '+(S[4]<min?'disabled':'')+' onclick="core.equip('+i+');workshop()">'+name+(S[4]<min?' · LV '+min:'')+'</button>').join('')+'</div><p id=description>'+powers[ability[1]][2]+'</p>'+
 '<button class="primary"  onclick="play(false)">WEITER　→</button></div><div><small>'+district(S[0],S[1])+'　/　'+S[7]+' VON 6</small><canvas id="cityMap" width="520" height="520"></canvas><small><em>▲ MECH</em>　<b>◆ ZIEL</b></small></div></section>'
 const c=cityMap.getContext('2d')
 c.translate(260,260)
 c.fillStyle='#061521';c.fillRect(-260,-260,520,520)
 for(let i=-4;i<4;i++)for(let j=-4;j<4;j++){
  const x=i*24+12,z=j*24+12
  c.fillStyle=['#294459','#6d5039','#235140','#304672','#503861'][districts.indexOf(district(x,z))]
  c.fillRect(x*2.5-23,z*2.5-23,46,46)
 }
 c.font='bold 15px Arial';c.fillStyle='#ffffffad';c.textAlign='center'
 c.fillText('NORDWERK',0,-182);c.fillText('PORT AZURE',0,42)
 c.fillText('SKYLINE',174,-55);c.fillText('HAFEN',0,185);c.fillText('PALMENHAIN',-183,0)
 const targets=new Float32Array(core.memory.buffer,core.targets(),12)
 for(let j=0;j<12;j+=2){
  if(targets[j]===999)continue
  c.save();c.translate(targets[j]*2.5,targets[j+1]*2.5);c.rotate(Math.PI*.25)
  c.fillStyle='#ffbe24';c.fillRect(-8,-8,16,16);c.restore()
 }
 if(S[21]){c.fillStyle='#ff614a';c.fillRect(S[16]*2.5-10,S[17]*2.5-10,20,20)}
 c.translate(S[0]*2.5,S[1]*2.5);c.rotate(view[0]);c.fillStyle='#65ffff'
 c.beginPath();c.moveTo(0,-17);c.lineTo(11,10);c.lineTo(0,5);c.lineTo(-11,10);c.fill()
}
