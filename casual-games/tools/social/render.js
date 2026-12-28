// Pictures for the social media profiles of both games: node tools/social/render.js RAW_FOLDER OUT_FOLDER
// RAW_FOLDER comes from block-city/tools/brand/pictures.gd. The pictures never go into the repository.
const {chromium}=require('playwright'),path=require('path'),fs=require('fs');
const raw=path.resolve(process.argv[2]),out=path.resolve(process.argv[3]);
const J=[];for(const g of ['de','bc']){for(const v of ['profile','logo','logo_line'])J.push([g,v,'']);for(const v of ['banner','header'])for(const l of ['de','en'])J.push([g,v,l])}
for(const v of ['play','bosses','skins','tower','arena'])J.push(['de',v,'']);
const N={profile:'Profilbild_1080',logo:'Logo_transparent',logo_line:'Logo_quer_transparent',banner:'YouTube_Banner_2560x1440',header:'Titelbild_1500x500',play:'Highlight_Spielen',bosses:'Highlight_Bosse',skins:'Highlight_Skins',tower:'Highlight_Tower_Defense',arena:'Highlight_3D_Arena'};
(async()=>{const b=await chromium.launch();await Promise.all(J.map(async([g,v,l])=>{const p=await b.newPage({viewport:{width:2600,height:1950}});
 await p.goto('file://'+path.join(__dirname,'art.html')+`?game=${g}&view=${v}&lang=${l}&raw=${raw}`);await p.waitForSelector('body[data-ready]');
 const d=path.join(out,g==='de'?'Destroy_Everything':'Block_City');fs.mkdirSync(d,{recursive:true});
 await p.locator('#stage').screenshot({path:path.join(d,N[v]+(l?'_'+(l==='de'?'deutsch':'englisch'):'')+'.png'),omitBackground:v.startsWith('logo')});await p.close()}));await b.close()})();
