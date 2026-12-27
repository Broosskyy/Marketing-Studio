// Mendig Online: verteilt Positionen an alle Spieler im Raum. Start: PORT=8090 node server/server.mjs
// Speichert nichts, vergibt zufaellige Namen, prueft jede Nachricht. ORIGINS (mit Komma) begrenzt erlaubte Webseiten.
import { WebSocketServer } from 'ws';
const PORT = +process.env.PORT || 8090, MAX = +process.env.MAX_PLAYERS || 32, ORIGINS = (process.env.ORIGINS || '').split(',').filter(Boolean);
const A = ['Wilder', 'Goldener', 'Lauter', 'Schneller', 'Frecher', 'Dicker', 'Tanzender', 'Rasender'], B = ['Gorilla', 'Schimpanse', 'Pavian', 'Kapuziner', 'Orang-Utan', 'Makake', 'Gibbon', 'Brüllaffe'];
const LOOKS = new Set(['classic', 'shades', 'bucket', 'tactic', 'circus', 'storm', 'white', 'block', 'cyber', 'gold', 'super']), BOX = [-5400, 2100, -6900, 1450], rooms = [new Map()]; let next = 1;
const pick = a => a[Math.floor(Math.random() * a.length)], num = v => typeof v === 'number' && Number.isFinite(v);
const wss = new WebSocketServer({ port: PORT, maxPayload: 512, verifyClient: ({ origin }) => !ORIGINS.length || ORIGINS.includes(origin) });
wss.on('connection', ws => {
  let me, room, n = 0, t0 = Date.now(); ws.alive = true; ws.on('pong', () => { ws.alive = true; }); ws.on('error', () => {});
  ws.on('message', raw => {
    if (Date.now() - t0 > 1000) { t0 = Date.now(); n = 0; } if (++n > 25) return ws.close(1008); let m; try { m = JSON.parse(raw); } catch { return ws.close(1003); } if (!m || typeof m !== 'object') return ws.close(1003);
    if (m.t === 'hi' && !me) { room = rooms.find(r => r.size < MAX); if (!room) { if (rooms.length >= 8) { ws.send('{"t":"full"}'); return ws.close(); } rooms.push(room = new Map()); } me = { ws, id: next++, name: `${pick(A)} ${pick(B)}`, look: LOOKS.has(m.look) ? m.look : 'classic', p: null, at: 0 }; room.set(me.id, me); ws.send(JSON.stringify({ t: 'you', id: me.id, name: me.name })); }
    else if (m.t === 'p' && me && Array.isArray(m.p) && m.p.length === 7 && m.p.every(num)) { const [x, y, z, a, v, c, e] = m.p, now = Date.now(); if (x < BOX[0] || x > BOX[1] || z < BOX[2] || z > BOX[3] || y < 0 || y > 200) return; me.p = [x, y, z, a % 6.2832, Math.max(-20, Math.min(70, v)), c | 0, e | 0]; me.at = now; }
  });
  ws.on('close', () => { if (!me) return; room.delete(me.id); room.forEach(o => o.ws.send(JSON.stringify({ t: 'bye', id: me.id }))); });
});
setInterval(() => rooms.forEach(r => { if (r.size < 2) return; const all = [...r.values()].filter(q => q.p); r.forEach(o => { if (!o.p) return; const p = all.filter(q => q !== o && Math.hypot(q.p[0] - o.p[0], q.p[2] - o.p[2]) < 900).map(q => [q.id, q.name, q.look, ...q.p]); if (p.length && o.ws.bufferedAmount < 65536) o.ws.send(JSON.stringify({ t: 's', p })); }); }), 100);
setInterval(() => wss.clients.forEach(c => { if (!c.alive) return c.terminate(); c.alive = false; c.ping(); }), 20000);
console.log(`Mendig Online laeuft auf Port ${PORT}, bis zu ${MAX} Spieler je Raum`);
