// Schreibt die fertige Stadt (Haeuser, Strassen, Laternen, Parkplaetze) je Kachel fuer Godot heraus: node tools/dump-town.cjs <Zielordner>
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => {
  const { createServer } = await import('vite'), srv = await createServer({ root: path.resolve(__dirname, '..'), server: { port: 5198 }, logLevel: 'error', configFile: false }); await srv.listen(); const dir = process.argv[2]; fs.mkdirSync(dir, { recursive: true });
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage(); p.on('pageerror', e => console.log('ERR', e.stack)); p.setDefaultTimeout(60000);
  await p.goto('http://localhost:5198/index.html?q=0'); await p.waitForFunction(() => window.__game?.mode); await p.exposeFunction('__save', (n, d) => fs.writeFileSync(path.join(dir, n), Buffer.from(d, 'base64')));
  const r = await p.evaluate(async () => {
    __game.hold(true); const T = await import('/node_modules/.vite/deps/three.js'), { loadGeo } = await import('/src/geo.js'); await loadGeo(); const M = await import('/src/map.js'); let D; globalThis.__dumpTown = d => { D = d; }; M.makeTown(new T.Scene(), () => 2);
    const b64 = a => { const u = new Uint8Array(a.buffer, a.byteOffset, a.byteLength); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode(...u.subarray(i, i + 32768)); return btoa(s); }, save = async (n, L) => { const f = new Float32Array(L.reduce((a, l) => a + l.length, 0)); let o = 0; for (const l of L) { f.set(l, o); o += l.length; } await __save(n, b64(f)); };
    const meta = {}; let hv = 0, rv = 0; for (const [k, L] of D.byB) { const G = new D.Geo(); L.forEach(b => { b.ch = 0; D.house(G, b, D.w); }); const n = G.p.length / 3; if (!n) continue; hv += n; await save(k.replace(',', '_') + '.h', [G.p, G.n, G.c, G.w, G.e]); (meta[k] ||= {}).h = n; }
    for (const [k, R] of D.byR) { const town = (D.byB.get(k) || []).length > 5; R.sort((a, b) => b.t - a.t); const L = [D.ribbon(town ? R.filter(s => s.t < 4 && s.t > 0) : [], 1.6, 9, 0, null), D.ribbon(R.filter(s => s.t < 7), 0, undefined, 0, null)].filter(Boolean).map(m => m.geometry); if (!L.length) continue; const pos = [], rd = []; for (const g of L) { pos.push(...g.attributes.position.array); rd.push(...g.attributes.rd.array); } rv += pos.length / 3; await save(k.replace(',', '_') + '.r', [pos, rd]); (meta[k] ||= {}).r = pos.length / 3; }
    for (const k of Object.keys(meta)) { const g = D.build(k); meta[k].lamps = g.userData.lamps.map(l => [l[0], l[2], l[5]].map(v => +v.toFixed(2))); meta[k].spots = g.userData.spots.map(s => [s.x, s.z, s.a, s.r].map(v => +v.toFixed(3))); }
    return { meta, hv, rv };
  });
  fs.writeFileSync(path.join(dir, 'meta.json'), JSON.stringify(r.meta)); console.log('Kacheln', Object.keys(r.meta).length, 'Haus-Ecken', r.hv, 'Strassen-Ecken', r.rv); await b.close(); await srv.close();
})().catch(e => { console.error(e); process.exit(1); });
