// Ein Teil des Lasttests: haelt viele nackte Verbindungen offen (ohne ws-Bibliothek, sonst misst man sich selbst). Gestartet von online-last.mjs
import net from 'node:net';
import { workerData as W, parentPort } from 'node:worker_threads';
let bytes = 0, bilder = 0, sichtbar = 0, offen = 0, weg = 0; const L = [], spaet = [];
const kopf = `GET / HTTP/1.1\r\nHost: x\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==\r\nSec-WebSocket-Version: 13\r\n\r\n`;
const rahmen = b => Buffer.concat([Buffer.from([b.bin ? 0x82 : 0x81, 0x80 | b.d.length, 0, 0, 0, 0]), b.d]);
const ORTE = [[-150, 60], [-2060, -968], [-1449, -640], [-420, 200], [-2400, -900]];
function ein(i) {
  const s = net.connect({ port: W.PORT, host: `127.0.0.${1 + i % 4}` }), o = ORTE[i % 10 < 6 ? 0 : 1 + i % 4], w = Math.random() * 6.28, d = Math.sqrt(Math.random()) * (W.eng ? 120 : 380);
  const c = { s, x: o[0] + Math.sin(w) * d, z: o[1] + Math.cos(w) * d, a: w, rein: false, rest: null, geht: Math.random() < 0.6, n: i, ping: 0 }; L.push(c);
  s.setNoDelay(true); s.on('error', () => {}); s.on('close', () => { weg++; c.rein = false; }); s.write(kopf);
  s.on('data', b => { bytes += b.length; if (!c.rein) { c.rein = true; offen++; s.write(rahmen({ d: Buffer.from('{"t":"hi","v":3,"look":"classic"}') })); return; }
    if (c.rest) b = Buffer.concat([c.rest, b]); let p = 0; // Rahmen zaehlen
    while (p + 2 <= b.length) { let n = b[p + 1] & 127, h = 2; if (n === 126) { if (p + 4 > b.length) break; n = b.readUInt16BE(p + 2); h = 4; } else if (n === 127) { if (p + 10 > b.length) break; n = Number(b.readBigUInt64BE(p + 2)); h = 10; } if (p + h + n > b.length) break;
      const op = b[p] & 15; if (op === 2 && b[p + h] === 2) { bilder++; sichtbar += (n - 13) / 20; const t = c.letzt; c.letzt = performance.now(); if (t) spaet.push(c.letzt - t); } else if (op === 9) s.write(Buffer.from([0x8a, 0x80, 0, 0, 0, 0])); p += h + n; }
    c.rest = p < b.length ? Buffer.from(b.subarray(p)) : null; });
}
let i = 0; const auf = setInterval(() => { for (let k = 0; k < 25 && i < W.N; k++) ein(W.ab + i++); if (i >= W.N) clearInterval(auf); }, 20);
let t = 0; setInterval(() => { t++; for (const c of L) { if (!c.rein || !c.geht && (t + c.n) % 10) continue; if (c.geht) { c.a += 0.05; c.x += Math.sin(c.a) * 0.6; c.z += Math.cos(c.a) * 0.6; } const d = Buffer.alloc(22); d[0] = 1; d.writeFloatLE(c.x, 1); d.writeFloatLE(c.z, 9); d.writeInt16LE((c.a % 3.1) * 10000, 13); d.writeInt16LE(600, 15); d.writeInt8(-1, 17); d.writeInt8(-1, 18); c.s.write(rahmen({ bin: 1, d })); } }, 100);
parentPort.on('message', m => { if (m === 'null') { bytes = bilder = sichtbar = 0; spaet.length = 0; } else { spaet.sort((a, b) => a - b); parentPort.postMessage({ bytes, bilder, sichtbar, offen, weg, p50: spaet[spaet.length >> 1] || 0, p99: spaet[Math.floor(spaet.length * .99)] || 0 }); } });
