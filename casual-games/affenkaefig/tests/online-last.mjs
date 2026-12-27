// Lasttest: N Spieler in Raeumen zu 32, alle dicht beisammen (schlimmster Fall). Misst Prozessorzeit und Datenmenge. Start: node tests/online-last.mjs 96
import { spawn } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import WebSocket from 'ws';
const N = +process.argv[2] || 96, SEK = +process.argv[3] || 15, PORT = 19100 + process.pid % 400;
const srv = spawn('node', [fileURLToPath(new URL('../server/server.mjs', import.meta.url))], { env: { ...process.env, PORT, MAX_PER_IP: 9999 }, stdio: ['ignore', 'pipe', 'inherit'] }); await new Promise(r => srv.stdout.once('data', r));
let bytes = 0, msgs = 0, lost = 0; const all = [];
for (let i = 0; i < N; i++) { const ws = new WebSocket(`ws://127.0.0.1:${PORT}`); ws.on('message', d => { bytes += d.length; msgs++; }); ws.on('close', () => { lost++; }); await new Promise(r => ws.on('open', r)); ws.send('{"t":"hi","v":2,"look":"classic"}'); all.push(ws); }
const t = setInterval(() => all.forEach((ws, i) => ws.send(JSON.stringify({ t: 'p', p: [100 + i + Math.random(), 0, 50 + Math.random() * 9, 1.23, 6.5, -1, -1, 2, 0, 0.21] }))), 100);
const cpu = () => { const f = readFileSync(`/proc/${srv.pid}/stat`, 'utf8').split(' '); return (+f[13] + +f[14]) / 100; }, ram = () => +readFileSync(`/proc/${srv.pid}/status`, 'utf8').match(/VmRSS:\s+(\d+)/)[1] / 1024;
await new Promise(r => setTimeout(r, 2000)); bytes = msgs = 0; const c0 = cpu(); await new Promise(r => setTimeout(r, SEK * 1000));
console.log(`${N} Spieler, ${SEK} s: Prozessor ${((cpu() - c0) / SEK * 100).toFixed(0)} % eines Kerns, ${ram().toFixed(0)} MB Speicher, ${(bytes / SEK / 1024).toFixed(0)} kB/s hinaus, je Spieler ${(bytes / SEK / 1024 / N).toFixed(1)} kB/s, ${(msgs / SEK / N).toFixed(1)} Meldungen/s, ${lost} verloren`);
clearInterval(t); srv.kill(); process.exit(0);
