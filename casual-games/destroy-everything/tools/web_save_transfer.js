// Real browser check: a save travels from one browser to another as a code, with and without clipboard access.
//   node tools/web_save_transfer.js SITE [picture folder]
// SITE is a web export finished with tools/finish_web_export.py; under a minute. Needs Playwright.
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const [root, pictures] = process.argv.slice(2);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm', '.json': 'application/json', '.png': 'image/png' };
const PORT = 8798, ADDRESS = `http://127.0.0.1:${PORT}/`;
let good = 0, bad = 0;
const check = (ok, text) => { console.log((ok ? 'PASS: ' : 'FAIL: ') + text); ok ? good++ : bad++; };
const server = http.createServer((q, r) => {
	const name = q.url.split('?')[0], file = path.join(root, name === '/' ? 'index.html' : name);
	if (name === '/blank') { r.writeHead(200, { 'Content-Type': 'text/html' }); return r.end('<p>blank'); }
	if (!fs.existsSync(file)) { r.writeHead(404); return r.end(); }
	r.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' }); fs.createReadStream(file).pipe(r);
}).listen(PORT);
// The save inside the browser's storage; `change` is merged into it first when given.
const save = (page, change) => page.evaluate((change) => new Promise((done) => {
	const q = indexedDB.open('/userfs'); q.onerror = () => done(null);
	q.onsuccess = () => { const s = q.result.transaction('FILE_DATA', change ? 'readwrite' : 'readonly').objectStore('FILE_DATA'), k = s.getAllKeys();
		k.onsuccess = () => { const key = k.result.find((n) => /\/progress\.json$/.test(n)); if (!key) return done(null);
			const c = s.get(key); c.onsuccess = () => { const v = c.result, d = JSON.parse(new TextDecoder().decode(v.contents)); if (!change) return done(d);
				Object.assign(d, change); v.contents = new TextEncoder().encode(JSON.stringify(d)); v.timestamp = new Date(); s.put(v, key).onsuccess = () => done(d); }; }; };
}), change);
(async () => {
	const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
	const errors = [];
	// PLAY is the only big green button: once it is in the picture, the menu is there.
	const eye = await (await browser.newContext()).newPage();
	const menuThere = async (page) => (await eye.evaluate(async (data) => {
		const picture = new Image(); picture.src = 'data:image/png;base64,' + data; await picture.decode();
		const c = document.createElement('canvas'); c.width = picture.width; c.height = picture.height;
		const g = c.getContext('2d'); g.drawImage(picture, 0, 0); const d = g.getImageData(0, 0, c.width, c.height).data;
		let green = 0; for (let i = 0; i < d.length; i += 4) if (Math.abs(d[i] - 63) < 14 && Math.abs(d[i + 1] - 209) < 14 && Math.abs(d[i + 2] - 116) < 14) green++;
		return green / (d.length / 4);
	}, (await page.screenshot()).toString('base64'))) > 0.015;
	// A device with a played save: started once, one setting changed, then given its progress.
	const device = async (name, progress, permissions) => {
		const context = await browser.newContext({ viewport: { width: 390, height: 780 }, locale: 'de-DE', permissions, serviceWorkers: 'block', acceptDownloads: true });
		const page = await context.newPage();
		page.on('pageerror', (e) => errors.push(name + ': ' + e.message));
		page.on('console', (m) => { if (/SCRIPT ERROR|USER ERROR/.test(m.text())) errors.push(name + ': ' + m.text()); });
		const running = async () => { await page.waitForFunction(() => { const s = document.getElementById('status'); return !s || getComputedStyle(s).visibility === 'hidden'; }, null, { timeout: 40000 }); for (let i = 0; i < 60 && !await menuThere(page); i++) await page.waitForTimeout(250); await page.waitForTimeout(1000); };
		const click = async (x, y, rest = 900) => { await page.mouse.click(x, y); await page.waitForTimeout(rest); };
		const picture = async (step) => { if (pictures) await page.screenshot({ path: path.join(pictures, `${name}_${step}.png`) }); };
		// Only preparation: on a busy machine the clicks can come before the game listens, then once more.
		let start = null;
		for (let i = 0; i < 3 && !start; i++) {
			await page.goto(ADDRESS); await running();
			await click(314, 22); await click(317, 253); await picture("0_settings"); await click(347, 291);
			// The browser writes its storage a moment later, on a slow machine some seconds.
			for (let k = 0; k < 16 && !await save(page); k++) await page.waitForTimeout(500);
			await page.goto(ADDRESS + 'blank'); start = await save(page, progress);
			if (!start) console.log(`${name}: no save yet, starting again`);
		}
		check(!!start, `${name}: has a save of its own`);
		if (!start) throw new Error(`${name} never got a save, nothing after this would mean anything`);
		await page.goto(ADDRESS); await running(); await picture('1_menu');
		return { page, click, picture };
	};
	const [a, b, c] = await Promise.all([
		device('first', { coins: 54321, eater_wins: 7, eater_best: 9000 }, ['clipboard-read', 'clipboard-write']),
		device('second', { coins: 11, eater_wins: 6, eater_best: 10 }, ['clipboard-read', 'clipboard-write']),
		device('strict', { coins: 22, eater_wins: 6, eater_best: 10 }, [])]);
	const spots = JSON.parse(process.env.SPOTS || '{}');
	const at = Object.assign({ gear: [318, 210], transfer: [195, 528], copy: [195, 81], paste: [195, 216], load: [195, 303] }, spots);
	const transfer = async (d) => { await d.click(...at.gear); await d.picture('2_settings'); await d.click(...at.transfer); };
	await transfer(a); await a.click(...at.copy); await a.picture('3_copied');
	const code = await a.page.evaluate(() => navigator.clipboard.readText());
	check(/^DE1:[A-Za-z0-9+/=]+:[0-9a-f]{8}$/.test(code), `copying puts the code into the clipboard (${code.length} characters)`);
	await a.page.context().close();		// frees the machine for the other two
	// The clipboard of the test browser is shared, like a message that arrived on the second device.
	await transfer(b); await b.click(...at.paste); await b.picture('3_pasted');
	check((await save(b.page)).coins === 11, 'pasting alone changes nothing');
	// The browser writes its storage a moment later, on a slow machine some seconds.
	const arrived = async (d) => { let now; for (let i = 0; i < 40; i++) { now = await save(d.page); if (now.coins === 54321) break; await d.page.waitForTimeout(500); } return now; };
	await b.click(...at.load); const now = await arrived(b); await b.picture('4_loaded');
	check(now.coins === 54321 && now.eater_wins === 7 && now.eater_best === 9000, `the second browser has the progress (${now.coins} coins, ${now.eater_wins} wins)`);
	// Without permission the browser's own input box appears.
	await c.page.evaluate(() => { navigator.clipboard.readText = () => Promise.reject(new Error('denied')); });
	let asked = ''; c.page.on('dialog', (d) => { asked = d.message(); d.accept('Hallo! ' + code); });
	await transfer(c); await c.click(...at.paste, 1500); await c.picture('3_pasted'); await c.click(...at.load);
	const third = await arrived(c); await c.picture('4_loaded');
	check(asked.includes('Spielstand-Code') && third.coins === 54321, 'without clipboard access the browser asks, and the code still loads');
	await transfer(b); await b.click(195, 285); let back; for (let i = 0; i < 40; i++) { back = await save(b.page); if (back.coins === 11) break; await b.page.waitForTimeout(500); }
	check(back.coins === 11 && back.eater_wins === 6, 'the save from before can be brought back');
	check(!errors.length, 'no script errors' + errors.map((e) => '\n   ' + e).join(''));
	console.log(`Web save transfer: ${bad} failures (${good} passed)`);
	await browser.close(); server.close(); process.exit(bad ? 1 : 0);
})().catch((e) => { console.log('FAIL: ' + e.stack); process.exit(1); });
