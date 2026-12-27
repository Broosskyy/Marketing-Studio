// Startet den Godot-Webexport und macht Bilder: node tests/godot-shot.cjs <Bild.png> [Wartezeit s] [Query] [breit]
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), root = path.resolve(__dirname, '../dist-godot'), T = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm' };
(async () => {
  const [, , out, sec = '6', query = '', wide] = process.argv, s = http.createServer((q, r) => { const f = path.join(root, q.url.split('?')[0].replace(/\/$/, '/index.html')); fs.readFile(f, (e, d) => e ? r.writeHead(404).end() : r.writeHead(200, { 'Content-Type': T[path.extname(f)] || 'application/octet-stream' }).end(d)); }); await new Promise(r => s.listen(0, r));
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] }), p = await b.newPage({ viewport: wide ? { width: 1100, height: 620 } : { width: 390, height: 780 } }); let bad = 0;
  p.on('console', m => { const t = m.text(); if (!/GPU stall/.test(t)) console.log(t.slice(0, 400)); if (/ERROR/.test(t)) bad = 1; }); p.on('pageerror', e => { bad = 1; console.log('ERR', e.message.slice(0, 400)); });
  await p.goto(`http://127.0.0.1:${s.address().port}/index.html?${query}`); await p.waitForTimeout(sec * 1000); await p.screenshot({ path: out, timeout: 60000 }); await b.close(); s.close(); process.exitCode = bad;
})();
