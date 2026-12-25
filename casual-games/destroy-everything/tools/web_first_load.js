// Real browser check: the first visit on a phone. Loading bar, link preview, a lost connection, and how much is loaded.
//   node tools/web_first_load.js SITE [picture folder] [Mbit/s]
// SITE is a web export finished with tools/finish_web_export.py; under a minute. Needs Playwright.
// The server compresses like GitHub Pages does. With a speed it also prints how long the first start takes.
const http = require('http'), fs = require('fs'), path = require('path'), zlib = require('zlib');
const { chromium } = require('playwright');
const [root, pictures, speed] = process.argv.slice(2);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg' };
const LIMIT = 36; // MB for the first visit; 31 on 24.12.2026. Lossless pictures alone would add 27.
const PORT = 8796, ADDRESS = `http://127.0.0.1:${PORT}/`;
let good = 0, bad = 0, sent = 0, mode = 'good', broken = 0;
const check = (ok, text) => { console.log((ok ? 'PASS: ' : 'FAIL: ') + text); ok ? good++ : bad++; };
const packed = {};
const body = (file) => packed[file] || (packed[file] = zlib.gzipSync(fs.readFileSync(file), { level: 6 }));
const server = http.createServer((q, r) => {
	const name = q.url.split('?')[0], file = path.join(root, name === '/' ? 'index.html' : name), end = path.extname(file);
	if (!fs.existsSync(file)) { r.writeHead(404); return r.end(); }
	const small = ['.html', '.js', '.wasm', '.json'].includes(end), data = small ? body(file) : fs.readFileSync(file);
	const head = { 'Content-Type': TYPES[end] || 'application/octet-stream', 'Content-Length': data.length }; if (small) head['Content-Encoding'] = 'gzip';
	r.writeHead(200, head);
	// Only a part of the game arrives, then the line stands still or breaks.
	if (mode !== 'good' && end === '.pck') { r.write(data.subarray(0, data.length >> 2)); if (mode !== 'stop') setTimeout(() => r.destroy(), 700); broken++; if (mode === 'once') mode = 'good'; return; }
	sent += data.length; r.end(data);
}).listen(PORT);
(async () => {
	body(path.join(root, 'index.wasm'));
	const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
	const open = async (width, height, locale, errors = []) => {
		const context = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 1, isMobile: true, hasTouch: true, locale, serviceWorkers: 'block' });
		const page = await context.newPage(); page.on('pageerror', (e) => errors.push(e.message));
		page.on('console', (m) => { if (/SCRIPT ERROR|USER ERROR/.test(m.text())) errors.push(m.text()); }); return page;
	};
	const picture = async (page, name) => { if (pictures) { fs.mkdirSync(pictures, { recursive: true }); await page.screenshot({ path: path.join(pictures, name + '.png') }); } };
	const text = (page) => page.evaluate(() => document.getElementById('status-text').textContent);
	const failed = () => getComputedStyle(document.getElementById('status-notice')).display !== 'none';
	// The line stands still: the bar shows how far it is, between the sentences (83.6 %) and "Made with" (89.6 % of the picture).
	mode = 'stop';
	await Promise.all([[390, 664, 'de-DE', 'Lade'], [390, 844, 'en-US', 'Loading'], [844, 390, 'de-DE', 'Lade'], [320, 568, 'en-US', 'Loading']].map(async ([w, h, locale, word]) => {
		const page = await open(w, h, locale); await page.goto(ADDRESS, { waitUntil: 'domcontentloaded' });
		await page.waitForFunction(() => / [1-9]\d? %$/.test(document.getElementById('status-text').textContent), null, { timeout: 20000 }).catch(() => {});
		const shown = await text(page), box = await page.evaluate(() => { const b = document.getElementById('status-progress').getBoundingClientRect(); return [b.left, b.right, b.top, b.bottom]; });
		const tall = Math.min(h, w * 16 / 9), top = (h - tall) / 2;
		check(new RegExp(`^${word} … \\d+ %$`).test(shown) && box[0] > 0 && box[1] < w && box[2] >= top + tall * 0.836 - 1 && box[3] <= top + tall * 0.896 + 1, `${w}x${h}: "${shown}" stands in the free strip of the picture`);
		await picture(page, `bar_${w}x${h}`); await page.close();
	}));
	const german = await open(390, 780, 'de-DE'); await german.goto(ADDRESS, { waitUntil: 'domcontentloaded' });
	check(await german.waitForFunction(() => /^Warte auf Verbindung … \d+ %$/.test(document.getElementById('status-text').textContent), null, { timeout: 25000 }).then(() => true, () => false), 'a line that stands still is named');
	await picture(german, 'waiting'); await german.close();
	mode = 'break'; broken = 0;
	const page = await open(390, 780, 'de-DE'); await page.goto(ADDRESS, { waitUntil: 'domcontentloaded' });
	await page.waitForFunction(failed, null, { timeout: 25000 }).catch(() => {});
	const notice = await page.evaluate(() => document.getElementById('status-notice').innerText); await picture(page, 'lost_connection');
	check(notice.includes('konnte nicht geladen werden') && notice.includes('Noch einmal laden') && await page.evaluate(() => getComputedStyle(document.getElementById('status-text')).display === 'none'), `a lost connection is tried again and then explained, with a button (${broken} attempts)`);
	mode = 'once'; broken = 0;
	await page.click('#status-notice button').catch(() => {});
	const running = (p) => p.waitForFunction(() => !document.getElementById('status'), null, { timeout: 40000 }).then(() => true, () => false);
	check(await running(page) && broken === 1, 'the button loads the game, one more broken line does not stop it'); await page.close(); mode = 'good';
	const errors = [], first = await open(390, 780, 'de-DE', errors); sent = 0;
	// The engine may report its progress once more when the picture of the start is already gone. Here it always does.
	await first.addInitScript(() => { const frame = window.requestAnimationFrame.bind(window);
		window.requestAnimationFrame = (f) => { if (f.name !== 'animateProgress') return frame(f); const late = () => document.getElementById('status') ? setTimeout(late, 100) : frame(f); return setTimeout(late, 100); }; });
	if (speed) { const line = await first.context().newCDPSession(first); await line.send('Network.enable'); await line.send('Network.emulateNetworkConditions', { offline: false, latency: 60, downloadThroughput: speed * 125000, uploadThroughput: 250000 }); }
	const begin = Date.now(); await first.goto(ADDRESS, { waitUntil: 'commit' }); const started = await running(first), seconds = (Date.now() - begin) / 1000;
	check(started && sent / 1e6 < LIMIT, `the first visit loads ${(sent / 1e6).toFixed(1)} MB (limit ${LIMIT})` + (speed ? `, started after ${seconds.toFixed(0)} s at ${speed} Mbit/s` : ''));
	await first.waitForTimeout(4500); await picture(first, 'started');
	const card = await first.evaluate(() => Object.fromEntries([...document.querySelectorAll('meta[property^="og:"], meta[name="description"]')].map((m) => [m.getAttribute('property') || m.name, m.content])));
	const share = path.join(root, 'share.jpg');
	check(card['og:title'] && card.description && (!card['og:image'] || (/^https:\/\/.+\/share\.jpg$/.test(card['og:image']) && fs.existsSync(share) && fs.statSync(share).size < 300000)), 'shared links have a title, a sentence' + (card['og:image'] ? ' and a picture' : ''));
	check(!errors.length, 'no script errors' + errors.map((e) => '\n   ' + e).join(''));
	console.log(`Web first load: ${bad} failures (${good} passed)`);
	await browser.close(); server.closeAllConnections(); server.close(); process.exit(bad ? 1 : 0);
})().catch((e) => { console.log('FAIL: ' + e.stack); process.exit(1); });
