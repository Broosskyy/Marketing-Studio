// Real browser check of the web build: installable, starts offline, updates by itself, keeps the save.
//   node tools/web_update_check.js OLD_SITE NEW_SITE [picture folder]
// Both folders are web exports finished with tools/finish_web_export.py; about one minute. Needs Playwright.
const http = require('http'), fs = require('fs'), os = require('os'), path = require('path');
const { chromium } = require('playwright');
const [oldSite, newSite, pictures] = process.argv.slice(2);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm', '.json': 'application/json', '.png': 'image/png' };
let good = 0, bad = 0;
const check = (ok, text) => { console.log((ok ? 'PASS: ' : 'FAIL: ') + text); ok ? good++ : bad++; };
// Like GitHub Pages: files may be reused for ten minutes, and carry a fingerprint.
const site = { root: oldSite, server: null, log: [] };
const start = () => site.server = http.createServer((q, r) => {
	const name = q.url.split('?')[0]; site.log.push(name);
	const file = path.join(site.root, name === '/' ? 'index.html' : name);
	if (!fs.existsSync(file)) { r.writeHead(404); return r.end(); }
	const tag = '"' + fs.statSync(file).size + site.root.length + fs.statSync(file).mtimeMs + '"';
	const head = { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream', 'Cache-Control': 'max-age=600', ETag: tag };
	if (q.headers['if-none-match'] === tag) { r.writeHead(304, head); return r.end(); }
	r.writeHead(200, head); fs.createReadStream(file).pipe(r);
}).listen(8797);
const stop = () => { site.server.closeAllConnections(); return new Promise((done) => site.server.close(done)); };
(async () => {
	const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'de-web-')); start();
	const browser = await chromium.launchPersistentContext(profile, { viewport: { width: 390, height: 780 }, locale: 'de-DE', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
	const errors = [];
	const open = async () => {
		const page = await browser.newPage();
		page.on('pageerror', (e) => errors.push(e.message));
		page.on('console', (m) => { if (/SCRIPT ERROR|USER ERROR/.test(m.text())) errors.push(m.text()); });
		await page.goto('http://127.0.0.1:8797/'); return page;
	};
	const until = async (page, test, ms = 15000) => { for (const end = Date.now() + ms; Date.now() < end; await page.waitForTimeout(250)) if (await page.evaluate(test).catch(() => false)) return true; return false; };
	const running = async (page) => { await until(page, () => { const s = document.getElementById('status'); return !s || getComputedStyle(s).visibility === 'hidden'; }); await page.waitForTimeout(4500); };
	const stored = (page) => page.evaluate(() => caches.keys());
	const save = (page) => page.evaluate(() => new Promise((done) => { const q = indexedDB.open('/userfs'); q.onerror = () => done(''); q.onsuccess = () => { const t = q.result.transaction('FILE_DATA').objectStore('FILE_DATA'), k = t.getAllKeys(); k.onsuccess = () => { const key = k.result.find((n) => /progress\.json$/.test(n)); if (!key) return done(''); const c = t.get(key); c.onsuccess = () => done(new TextDecoder().decode(c.result.contents)); }; }; }));
	const picture = async (page, name) => { if (pictures) await page.screenshot({ path: path.join(pictures, name + '.png') }); };
	const important = (text) => { try { const d = JSON.parse(text); return JSON.stringify([d.coins, d.sound, d.music, d.hero, d.language, d.vibration]); } catch (e) { return 'no save'; } };
	// First visit; a setting is changed (menu, gear, vibration) and nothing else.
	let page = await open(); await running(page);
	check(await until(page, async () => { const r = await navigator.serviceWorker.getRegistration(); return r && r.active; }), 'first visit stores the version in the background');
	const first = await stored(page); check(first.length === 1, 'one version is stored: ' + first);
	await page.mouse.click(314, 22); await page.waitForTimeout(1000); await page.mouse.click(317, 253); await page.waitForTimeout(1000); await page.mouse.click(347, 291); await page.waitForTimeout(2200);
	await picture(page, 'web_1_setting');
	const before = await save(page); check(before.includes('"vibration":false'), 'a changed setting is saved at once');
	const manifest = await page.evaluate(async () => (await fetch(document.querySelector('link[rel=manifest]').href)).json());
	check(manifest.display === 'standalone' && manifest.icons.length >= 3 && await page.evaluate(() => !!document.querySelector('link[rel="apple-touch-icon"]')), 'can be installed (manifest, icons, iPhone icon)');
	await page.close();
	await stop(); page = await open(); await running(page); await picture(page, 'web_2_offline');
	check(await page.evaluate(() => !!document.querySelector('canvas') && document.title === 'Destroy Everything'), 'starts without a connection'); await page.close();
	// New release: the next start fetches it, the following one runs it.
	site.root = newSite; site.log = []; start(); page = await open(); await running(page);
	check(await until(page, async () => { const r = await navigator.serviceWorker.getRegistration(); return r && (r.waiting || (await caches.keys()).length === 1); }), 'new version is stored completely');
	check(site.log.includes('/index.pck') && site.log.includes('/index.wasm'), 'its files come from the server'); await picture(page, 'web_3_ready'); await page.close();
	page = await open(); await running(page); await page.waitForTimeout(2500); await picture(page, 'web_4_updated');
	const last = await stored(page); check(last.length === 1 && last[0] !== first[0], 'next start: new version is on, the old one is gone: ' + last);
	check(important(before) === important(await save(page)), 'the save is unchanged');
	check(errors.length === 0, 'no script errors ' + errors.slice(0, 3).join(' | '));
	await browser.close(); await stop(); fs.rmSync(profile, { recursive: true, force: true });
	console.log('Web update check: ' + bad + ' failures (' + good + ' passed)'); process.exit(bad ? 1 : 0);
})().catch((e) => { console.log('FAIL: ' + e.message); process.exit(2); });
