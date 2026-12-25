// Art layers for the end card and the profile picture, from the boot picture and the app icon.
const { chromium } = require('playwright');
const R=process.env.REEL_WORK || '/tmp/destroy-reels';
(async()=>{
  const b=await chromium.launch();
  const p=await b.newPage({viewport:{width:900,height:1600},deviceScaleFactor:1.2});
  await p.goto('file://'+R+'/src/tools/splash/splash.html?bare');
  await p.waitForSelector('body[data-ready]'); await p.evaluate(()=>document.fonts.ready); await p.waitForTimeout(300);
  const shot=async(name,hide,clear)=>{
    await p.evaluate(({hide,clear})=>{
      for(const e of document.querySelectorAll('#stage > *')) e.style.visibility='';
      for(const s of hide) for(const e of document.querySelectorAll(s)) e.style.visibility='hidden';
      const c=clear?'transparent':''; document.documentElement.style.background=c; document.body.style.background=c; document.getElementById('stage').style.background=c;
    },{hide,clear});
    await p.locator('#stage').screenshot({path:R+'/art/'+name,omitBackground:clear});
  };
  await shot('bg.png',['.robot','.logo','#front'],false);
  await shot('front.png',['#bg','#mid','.robot','.logo'],true);
  await shot('robot.png',['#bg','#mid','#front','.logo'],true);
  await shot('logo.png',['#bg','#mid','#front','.robot'],true);
  // Profile picture: the app icon, large.
  const q=await b.newPage({viewport:{width:1080,height:1080}});
  await q.goto('file://'+R+'/src/tools/splash/icon.html?layer=full&size=1080');
  await q.waitForSelector('body[data-ready]'); await q.evaluate(()=>document.fonts.ready); await q.waitForTimeout(300);
  await q.locator('#stage').screenshot({path:R+'/out/0_profilbild.png'});
  await b.close();
})();
