// Lasttest: N Spieler in EINER Welt, 60 % am Festival. Misst Prozessor, Speicher, Datenmenge und wie gleichmaessig die Bilder kommen. Start: node tests/online-last.mjs 10000 [Sekunden] [eng]
import { spawn } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { Worker } from 'node:worker_threads';
const N = +process.argv[2] || 1000, SEK = +process.argv[3] || 12, eng = process.argv[4] === 'eng', T = 2, PORT = +process.env.PORT || 19100 + process.pid % 400, wait = ms => new Promise(r => setTimeout(r, ms));
const srv = spawn('node', [fileURLToPath(new URL('../server/server.mjs', import.meta.url))], { env: { ...process.env, PORT, MAX_PER_IP: 99999, MAX_WELT: N + 10 }, stdio: ['ignore', 'pipe', 'inherit'] }); await new Promise(r => srv.stdout.once('data', r));
const G = Array.from({ length: T }, (_, i) => new Worker(new URL('./last.mjs', import.meta.url), { workerData: { PORT, N: N / T | 0, ab: i * (N / T | 0), eng } })), frag = () => Promise.all(G.map(g => new Promise(r => { g.once('message', r); g.postMessage('?'); })));
const cpu = () => { const f = readFileSync(`/proc/${srv.pid}/stat`, 'utf8').split(' '); return (+f[13] + +f[14]) / 100; }, ram = () => +readFileSync(`/proc/${srv.pid}/status`, 'utf8').match(/VmRSS:\s+(\d+)/)[1] / 1024;
for (let i = 0; i < 120; i++) { await wait(500); if ((await frag()).reduce((a, g) => a + g.offen, 0) >= N) break; } await wait(3000); G.forEach(g => g.postMessage('null')); const c0 = cpu(); await wait(SEK * 1000); const c1 = cpu(), r = await frag(), su = k => r.reduce((a, g) => a + g[k], 0), h = await (await fetch(`http://127.0.0.1:${PORT}/health`)).json();
console.log(`${h.players} von ${N} Spielern auf einer Karte${eng ? ', dicht gedraengt' : ''}: Server ${((c1 - c0) / SEK).toFixed(2)} Kerne, ${ram().toFixed(0)} MB. Hinaus ${(su('bytes') / SEK / 1048576).toFixed(1)} MB/s, je Spieler ${(su('bytes') / SEK / 1024 / N).toFixed(1)} kB/s, ${(su('bilder') / SEK / N).toFixed(1)} Bilder/s mit ${(su('sichtbar') / su('bilder')).toFixed(0)} Leuten, Abstand Mitte ${Math.max(...r.map(g => g.p50)).toFixed(0)} ms, 99 % unter ${Math.max(...r.map(g => g.p99)).toFixed(0)} ms, ${su('weg')} verloren`);
srv.kill(); process.exit(0);
