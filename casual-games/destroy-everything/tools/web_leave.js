// Real browser check of what happens around a run on a phone: another app on top, coming back,
// turning the phone. (Windows that are open while turning: tools/layout_check.gd -- turn)
// node tools/web_leave.js SITE [PICTUREDIR]
const http=require('http'),fs=require('fs'),path=require('path');
const {chromium}=require('playwright');
const [root,out]=process.argv.slice(2);
if(!root){console.error('usage: node tools/web_leave.js SITE [PICTUREDIR]');process.exit(2);}
if(out) fs.mkdirSync(out,{recursive:true});
const TYPES={'.html':'text/html','.js':'text/javascript','.wasm':'application/wasm','.json':'application/json','.png':'image/png'};
let failures=0,passed=0;
const check=(ok,text)=>{console.log((ok?'PASS: ':'FAIL: ')+text);ok?passed++:failures++;};
const server=http.createServer((q,r)=>{
	const name=q.url.split('?')[0],file=path.join(root,name==='/'?'index.html':name);
	if(!fs.existsSync(file)){r.writeHead(404);return r.end();}
	r.writeHead(200,{'Content-Type':TYPES[path.extname(file)]||'application/octet-stream'});fs.createReadStream(file).pipe(r);
});
(async()=>{
	await new Promise(done=>server.listen(0,'127.0.0.1',done));
	const browser=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required']});
	const context=await browser.newContext({viewport:{width:390,height:664},isMobile:true,hasTouch:true,locale:'de-DE',serviceWorkers:'block'});
	const page=await context.newPage(),eye=await context.newPage();
	const errors=[];page.on('pageerror',e=>errors.push(e.message));page.on('console',m=>{if(/SCRIPT ERROR/.test(m.text()))errors.push(m.text());});
	// A hidden tab gets no frames. The test browser never hides one, so this does it.
	await page.addInitScript(()=>{
		const frame=window.requestAnimationFrame.bind(window),held=[];let away=false;
		window.requestAnimationFrame=f=>frame(t=>{away?held.push(f):f(t);});
		window.testLeave=v=>{
			away=v;
			Object.defineProperty(document,'hidden',{get:()=>v,configurable:true});
			Object.defineProperty(document,'visibilityState',{get:()=>v?'hidden':'visible',configurable:true});
			document.dispatchEvent(new Event('visibilitychange'));
			if(!v) held.splice(0).forEach(f=>frame(f));
		};
		window.testSound=[];const Real=window.AudioContext;
		window.AudioContext=class extends Real{constructor(...a){super(...a);window.testSound.push(this);}};
	});
	const rest=ms=>page.waitForTimeout(ms);
	let number=0;
	// Share of pixels in the green of PLAY / CONTINUE and in the red of the close and leave buttons.
	const look=async name=>{
		const shot=await page.screenshot(out?{path:path.join(out,`${number++}_${name}.png`)}:{});
		return eye.evaluate(async data=>{
			const picture=new Image();picture.src='data:image/png;base64,'+data;await picture.decode();
			const c=document.createElement('canvas');c.width=picture.width;c.height=picture.height;
			const g=c.getContext('2d');g.drawImage(picture,0,0);const d=g.getImageData(0,0,c.width,c.height).data;
			let green=0,red=0;
			for(let i=0;i<d.length;i+=4){
				const [r,gr,b]=[d[i],d[i+1],d[i+2]];
				if(Math.abs(r-63)<14&&Math.abs(gr-209)<14&&Math.abs(b-116)<14) green++;
				if(r>215&&gr>70&&gr<115&&b>60&&b<110) red++;
			}
			return {green:green/(d.length/4),red:red/(d.length/4),height:c.height,width:c.width};
		},shot.toString('base64'));
	};
	const sound=()=>page.evaluate(()=>window.testSound.map(c=>c.state).join(','));
	await page.goto(`http://127.0.0.1:${server.address().port}/`);
	await page.waitForFunction(()=>!document.getElementById('status'),null,{timeout:60000});
	// Waits for what the picture or the sound shows, never for a fixed time: machines differ too much.
	const until=async(ask,good,seconds=15)=>{const end=Date.now()+seconds*1000;for(;;){const now=await ask();if(good(now)||Date.now()>end) return now;await rest(200);}};
	const percent=v=>`green ${(v.green*100).toFixed(1)} %`;
	const waits=v=>v.green>0.01&&v.red>0.01,runs=v=>v.green<0.004;
	const menu=await until(()=>look('menu'),v=>v.green>0.02,30);
	check(menu.green>0.02,`the menu is there (${percent(menu)})`);
	// A tap that comes before the game listens is lost, so once more then.
	let running;
	for(let i=0;i<3&&!(running&&runs(running));i++){await page.touchscreen.tap(195,633);running=await until(()=>look('running'),runs,5);}
	check(runs(running),`a run is on (${percent(running)})`);
	check(await until(sound,v=>v==='running')==='running','sound plays');
	await page.evaluate(()=>testLeave(true));
	check(await until(sound,v=>v==='suspended')==='suspended','another app on top: sound stops');
	await rest(500);
	await page.evaluate(()=>testLeave(false));
	check(await until(sound,v=>v==='running')==='running','back again: sound goes on');
	const back=await until(()=>look('back'),waits);
	check(waits(back),`the run waits for CONTINUE (${percent(back)})`);
	await page.touchscreen.tap(195,371);
	check(runs(await until(()=>look('goes_on'),runs)),'CONTINUE: the run goes on');
	// The new shape needs a moment, and the pause card has to be there in that shape.
	const turn=async(width,height)=>{await page.setViewportSize({width,height});const v=await until(()=>look('turned'),x=>x.width===width&&x.green>0.01,6);return v.width===width&&v.green>0.01;};
	let turned=await turn(664,390);
	// The first upgrade can come up at the same moment. It holds the run as well: take one, turn again.
	if(!turned){await page.touchscreen.tap(332,195);await rest(1000);turned=await turn(390,664);}
	check(turned,'phone turned: the run waits');
	console.log(errors.length?errors.slice(0,3).join('\n'):'');
	check(errors.length===0,'no script errors');
	console.log(`Web leave: ${failures} failures (${passed} passed)`);
	await browser.close();server.close();process.exit(failures?1:0);
})().catch(e=>{console.error('FAIL: '+e.stack);process.exit(1);});
