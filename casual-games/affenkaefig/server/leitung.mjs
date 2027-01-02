// Ein Thread: haelt Verbindungen, prueft und schreibt Orte, schickt jedem seine Umgebung. Alles andere geht an server.mjs.
import { createServer } from 'node:http';
import { parentPort, workerData as W } from 'node:worker_threads';
import { WebSocketServer } from 'ws';
import { BOX, SICHT, MEISTE, NAH, TAKT, sicht, nameVon, raster, naechste } from './lage.mjs';
const M = sicht(W.sp), { P, I, B, L } = M, { PORT, PER_IP, ORIGINS, PROXY } = W, perIp = new Map(), leute = new Map(); let post = [], takt = 0;
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v)), melde = m => { if (!post.length) setImmediate(() => { parentPort.postMessage(post); post = []; }); post.push(m); };
const http = createServer((q, r) => {
  if (q.url !== '/health') { r.writeHead(404); return r.end(); }
  let players = 0; const raeume = new Set(); for (let i = 0; i < M.n; i++) if (I[i * 3]) { players++; raeume.add(I[i * 3 + 1]); }
  r.writeHead(200, { 'content-type': 'application/json' }); r.end(JSON.stringify({ ok: true, rooms: raeume.size, players }));
});
const ipOf = q => (PROXY && String(q.headers['x-forwarded-for'] || '').split(',').pop().trim()) || q.socket.remoteAddress;
const wss = new WebSocketServer({ server: http, maxPayload: 512, verifyClient: ({ origin, req }) => (!ORIGINS.length || !origin || ORIGINS.includes(origin)) && (perIp.get(ipOf(req)) || 0) < PER_IP }); // ohne Origin: die App
let nr = 0;
wss.on('connection', (ws, req) => {
  const ip = ipOf(req); perIp.set(ip, (perIp.get(ip) || 0) + 1);
  const c = { ws, nr: ++nr, slot: -1, hi: false, duell: false, alive: true, kennt: new Map(), nah: null }; let count = 0, since = Date.now(); leute.set(c.nr, c); ws.client = c;
  const lazy = setTimeout(() => { if (!c.hi) ws.close(1008); }, 8000);
  ws.on('pong', () => { c.alive = true; }); ws.on('error', () => {});
  ws.on('message', (raw, bin) => {
    const now = Date.now(); if (now - since > 1000) { since = now; count = 0; } if (++count > 45) return ws.close(1008);
    if (bin) return ort(c, raw);
    let m; try { m = JSON.parse(raw); } catch { return ws.close(1003); }
    if (!m || typeof m !== 'object' || typeof m.t !== 'string') return ws.close(1003);
    if (m.t === 'hi') { if (!c.hi) { c.hi = true; melde([c.nr, m]); } } else if (c.slot >= 0) melde([c.nr, m]);
  });
  ws.on('close', () => { clearTimeout(lazy); leute.delete(c.nr); const n = perIp.get(ip) - 1; if (n > 0) perIp.set(ip, n); else perIp.delete(ip); if (c.hi) melde([c.nr, null]); });
});
// Ort, 21 Bytes: 1, x y z (f32), Richtung (i16, /10000), Tempo (i16, /100), Auto, Tanz, Waffe, Schalter. Schalter: 1 gleitet, 2 schwebt, 4 Duell, 8 faehrt mit. Dahinter Neigung (i8, /80)
function ort(c, b) {
  if (c.slot < 0 || b.length !== 22 || b[0] !== 1) return;
  const x = b.readFloatLE(1), y = b.readFloatLE(5), z = b.readFloatLE(9); if (!(x >= BOX.x[0] && x <= BOX.x[1] && z >= BOX.z[0] && z <= BOX.z[1] && y >= BOX.y[0] && y <= BOX.y[1])) return;
  const p = c.slot * 5, q = c.slot * 8, fl = b[20] & 15; P[p] = x; P[p + 1] = y; P[p + 2] = z; P[p + 3] = b.readInt16LE(13) / 10000; P[p + 4] = clamp(b.readInt16LE(15) / 100, -30, 120);
  B[q + 1] = clamp(b.readInt8(17), -1, 20); B[q + 2] = clamp(b.readInt8(18), -1, 9); B[q + 3] = clamp(b.readInt8(19), 0, 9); B[q + 4] = fl; B[q + 5] = b.readInt8(21); B[q] = 1;
  if (!!(fl & 4) !== c.duell) { c.duell = !c.duell; melde([c.nr, { t: 'duell', an: c.duell }]); }
}
parentPort.on('message', l => { for (const [an, m] of l) { // an: Nummer oder Liste; m: Text, oder Platz zuweisen
  if (typeof m !== 'string') { const c = leute.get(an); if (c) { if (m.zu) c.ws.close(m.zu); else c.slot = m.slot; } continue; }
  for (const i of typeof an === 'number' ? [an] : an) { const c = leute.get(i); if (c && c.ws.readyState === 1 && c.ws.bufferedAmount < 262144) c.ws.send(m); } } });
const look = i => { let s = ''; for (let j = i * 16; j < i * 16 + 16 && L[j]; j++) s += String.fromCharCode(L[j]); return s; };
// Wo alle sind: je belegtem Feld von 64 m drei Bytes (x, z, Anzahl bis 255), alle 4 s an jeden der Welt
let dichte = null, dichteAt = 0;
function karte() {
  const d = new Map(); for (let i = 0; i < M.n; i++) if (I[i * 3] && B[i * 8] && I[i * 3 + 1] === 1) { const k = ((P[i * 5] - BOX.x[0]) / 64 | 0) << 8 | (P[i * 5 + 2] - BOX.z[0]) / 64 | 0; d.set(k, (d.get(k) || 0) + 1); }
  const b = Buffer.alloc(5 + d.size * 3); b[0] = 3; let o = 5, n = 0; for (const [k, v] of d) { b[o] = k >> 8; b[o + 1] = k & 255; b[o + 2] = Math.min(255, v); o += 3; n += v; } b.writeUInt32LE(n, 1); return b;
}
// Umgebung: Kopf 13 Bytes (2, eigener Bezugspunkt x y z), dann je Mitspieler 20 Bytes. Die naechsten 16 jedes Mal, der Rest reihum.
const buf = Buffer.allocUnsafe(13 + 20 * MEISTE);
setInterval(() => {
  takt++; raster(M);
  for (const c of leute.values()) {
    if (c.slot < 0 || !B[c.slot * 8] || c.ws.readyState !== 1 || c.ws.bufferedAmount > 65536) continue;
    const p = c.slot * 5, x = P[p], y = P[p + 1], z = P[p + 2], l = !c.nah || (takt + c.nr) % 3 === 0 ? (c.nah = naechste(M, x, z, I[c.slot * 3 + 1], c.slot, MEISTE, SICHT)) : c.nah; 
    buf[0] = 2; buf.writeFloatLE(x, 1); buf.writeFloatLE(y, 5); buf.writeFloatLE(z, 9); let o = 13, neu = null;
    for (let j = 0; j < l.length; j++) {
      const i = l[j], id = I[i * 3]; if (!id) continue; const alt = c.kennt.get(id); if (!alt) (neu ||= []).push([id, nameVon(I[i * 3 + 2]), look(i)]); c.kennt.set(id, takt); if (alt && j >= NAH && (j + takt) % 4) continue;
      const q = i * 5, r = i * 8; if (Math.abs(P[q] - x) > 500 || Math.abs(P[q + 2] - z) > 500) continue; // gerade weggesprungen
      buf.writeUInt32LE(id, o); buf.writeInt16LE((P[q] - x) * 64, o + 4); buf.writeInt16LE(clamp((P[q + 1] - y) * 20, -32768, 32767), o + 6); buf.writeInt16LE((P[q + 2] - z) * 64, o + 8); buf.writeInt16LE(P[q + 3] * 5000, o + 10); buf.writeInt16LE(P[q + 4] * 100, o + 12);
      buf[o + 14] = B[r + 1]; buf[o + 15] = B[r + 2]; buf[o + 16] = B[r + 3]; buf[o + 17] = B[r + 4]; buf[o + 18] = B[r + 5]; buf[o + 19] = B[r + 6]; o += 20;
    }
    if ((takt + c.nr) % 40 === 0 && I[c.slot * 3 + 1] === 1) { if (takt - dichteAt > 20 || !dichte) { dichte = karte(); dichteAt = takt; } c.ws.send(dichte); }
    if (neu) c.ws.send(JSON.stringify({ t: 'da', l: neu }));
    if (o > 13) c.ws.send(Buffer.from(buf.subarray(0, o)));
    if (c.kennt.size > l.length && (takt + c.nr) % 5 === 0) { const weg = []; for (const [id, t] of c.kennt) if (takt - t > 20) { weg.push(id); c.kennt.delete(id); } if (weg.length) c.ws.send(JSON.stringify({ t: 'bye', l: weg })); }
  }
}, TAKT);
setInterval(() => wss.clients.forEach(ws => { if (!ws.client.alive) return ws.terminate(); ws.client.alive = false; ws.ping(); }), 20000);
http.listen({ port: PORT, reusePort: W.viele }, () => parentPort.postMessage('bereit'));
