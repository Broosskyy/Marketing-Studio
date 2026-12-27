// Mendig Online. Start: PORT=8090 node server/server.mjs
// Speichert nichts, vergibt Zufallsnamen, kein freier Chat. Jede Nachricht wird geprueft.
// Umgebung: PORT, MAX_PLAYERS (je Raum), MAX_ROOMS, MAX_PER_IP, ORIGINS (erlaubte Webseiten, mit Komma), PROXY=1 (steht hinter Caddy oder nginx)
import { createServer } from 'node:http';
import { WebSocketServer } from 'ws';

const env = (name, fallback) => { const v = Number(process.env[name]); return Number.isFinite(v) && v >= 0 && process.env[name] ? v : fallback; };
const PORT = env('PORT', 8090), MAX = env('MAX_PLAYERS', 32), MAX_ROOMS = env('MAX_ROOMS', 20), PER_IP = env('MAX_PER_IP', 8);
const ORIGINS = (process.env.ORIGINS || '').split(',').map(s => s.trim()).filter(Boolean), PROXY = process.env.PROXY === '1';

const FIRST = ['Wilder', 'Goldener', 'Lauter', 'Schneller', 'Frecher', 'Dicker', 'Tanzender', 'Rasender'];
const LAST = ['Gorilla', 'Schimpanse', 'Pavian', 'Kapuziner', 'Orang-Utan', 'Makake', 'Gibbon', 'Brüllaffe'];
const BOX = { x: [-5400, 2100], z: [-6900, 1450], y: [-60, 1500] };       // Spielwelt
const NEAR = 900, SHOT_NEAR = 250, TICK = 100, PHRASES = 8;
const HEAL_AFTER = 6000, HEAL = 12, RESPAWN = 4000, SAFE = 2500;          // ms, Leben je s, ms, ms
// Schaden je Treffer, Reichweite in m, Schaden je Sekunde: hoeher laesst der Server nicht zu. Werte passen zu godot/kampf.gd samt Kopftreffer und Level
const WEAPONS = { blaster: [60, 90, 220], sturm: [45, 140, 380], pumpe: [260, 32, 330], fern: [220, 320, 240], werfer: [140, 200, 200], klinge: [70, 4, 210], kraft: [220, 210, 260], hammer: [55, 4, 130] };

const rooms = new Map(), perIp = new Map();
let nextId = 1;

const pick = a => a[Math.floor(Math.random() * a.length)];
const isNum = v => typeof v === 'number' && Number.isFinite(v);
const nums = (a, n) => Array.isArray(a) && a.length === n && a.every(isNum);
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
const inBox = (x, y, z) => x >= BOX.x[0] && x <= BOX.x[1] && z >= BOX.z[0] && z <= BOX.z[1] && y >= BOX.y[0] && y <= BOX.y[1];
const dist = (a, b) => Math.hypot(a[0] - b[0], a[2] - b[2]);
const send = (c, m) => { if (c.ws.readyState === 1 && c.ws.bufferedAmount < 65536) c.ws.send(typeof m === 'string' ? m : JSON.stringify(m)); };
const all = (room, m, but) => { const s = JSON.stringify(m); room.players.forEach(o => { if (o !== but) send(o, s); }); };
const card = c => [c.id, c.name, c.look];

// Oeffentliche Raeume fuellen sich der Reihe nach, private oeffnet, wer den Code kennt. Fassung 1 (alte Browserfassung) und 2 (Godot) bleiben getrennt.
function findRoom(v, code) {
  if (code) return open(`${v}:p:${code}`, v, code);
  for (const r of rooms.values()) if (r.v === v && !r.code && r.players.size < MAX) return r;
  for (let i = 1; ; i++) if (!rooms.has(`${v}:${i}`)) return open(`${v}:${i}`, v, '');
}
function open(key, v, code) {
  const old = rooms.get(key); if (old) return old.players.size < MAX ? old : null;
  if (rooms.size >= MAX_ROOMS) return null;
  const r = { key, v, code, players: new Map() }; rooms.set(key, r); return r;
}

const on = {
  hi(c, m) {
    if (c.room) return;
    const v = m.v === 2 ? 2 : 1, code = typeof m.raum === 'string' ? m.raum.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 6) : '';
    const room = findRoom(v, code); if (!room) { send(c, { t: 'full' }); return c.ws.close(1013); }
    const taken = new Set([...room.players.values()].map(o => o.name));
    let name; for (let i = 0; i < 40 && (!name || taken.has(name)); i++) name = `${pick(FIRST)} ${pick(LAST)}`;
    Object.assign(c, { id: nextId++, name, look: look(m.look), room });
    send(c, { t: 'you', id: c.id, name, raum: code, zeit: Date.now() / 1000 });
    if (v === 2) { send(c, { t: 'da', l: [...room.players.values()].map(card) }); all(room, { t: 'da', l: [card(c)] }); }
    room.players.set(c.id, c);
  },
  // Fassung 1: [x,y,z,a,v,auto,tanz]. Fassung 2 zusaetzlich: Waffe, Schalter (1 gleitet, 2 schwebt, 4 Duell, 8 faehrt mit), Blickneigung
  p(c, m) {
    const n = c.room.v === 2 ? 10 : 7; if (!nums(m.p, n)) return;
    const p = m.p, y = c.room.v === 2 ? BOX.y : [0, 200]; if (!inBox(p[0], p[1], p[2]) || p[1] < y[0] || p[1] > y[1]) return;
    c.p = [p[0], p[1], p[2], p[3] % 6.2832, clamp(p[4], -30, 120), clamp(p[5] | 0, -1, 20), clamp(p[6] | 0, -1, 9)];
    if (n === 10) { c.p.push(clamp(p[7] | 0, 0, 9), p[8] & 15, clamp(p[9], -1.5, 1.5)); const d = !!(p[8] & 4); if (d && !c.duel) { c.hp = 100; c.safe = Date.now() + SAFE; } c.duel = d; }
  },
  look(c, m) { const l = look(m.look); if (l !== c.look) { c.look = l; all(c.room, { t: 'da', l: [card(c)] }, c); } },
  ruf(c, m) { const now = Date.now(); if (!Number.isInteger(m.n) || m.n < 0 || m.n >= PHRASES || now - c.calledAt < 1500) return; c.calledAt = now; all(c.room, { t: 'ruf', id: c.id, n: m.n }, c); },
  // Schussspur, nur zum Ansehen
  f(c, m) { if (!c.p || !nums(m.a, 3) || !nums(m.b, 3) || dist(m.a, c.p) > 12 || dist(m.a, m.b) > 400) return; const s = JSON.stringify({ t: 'f', id: c.id, a: m.a, b: m.b }); c.room.players.forEach(o => { if (o !== c && o.p && dist(o.p, c.p) < SHOT_NEAR) send(o, s); }); },
  // Treffer meldet der Schuetze, Leben fuehrt der Server. Nur wenn beide das Duell eingeschaltet haben.
  hit(c, m) {
    const o = c.room.players.get(m.id), w = Object.hasOwn(WEAPONS, m.w) ? WEAPONS[m.w] : null, now = Date.now();
    if (!o || o === c || !w || !isNum(m.n) || m.n <= 0 || !c.p || !o.p || !c.duel || !o.duel || c.out || o.out || now < o.safe || now < c.safe) return;
    if (dist(c.p, o.p) > w[1] + 3 + 0.35 * (Math.abs(c.p[4]) + Math.abs(o.p[4]))) return; // Spielraum fuer die Laufzeit der Meldungen
    if (now - c.dmgAt > 1000) { c.dmgAt = now; c.dmg = 0; } const n = Math.min(m.n, w[0], w[2] - c.dmg); if (n <= 0) return; c.dmg += n;
    o.hp -= n; o.hurtAt = now; send(o, { t: 'hit', von: c.id, n, hp: Math.max(0, o.hp) }); send(c, { t: 'traf', id: o.id, n, hp: Math.max(0, o.hp) });
    if (o.hp <= 0) { o.out = true; c.score++; all(c.room, { t: 'aus', id: o.id, von: c.id, punkte: c.score }); setTimeout(() => { o.out = false; o.hp = 100; o.safe = Date.now() + SAFE; send(o, { t: 'neu' }); }, RESPAWN); }
  },
};
const look = l => typeof l === 'string' && /^[a-z0-9_]{1,16}$/.test(l) ? l : 'classic';
const V1 = new Set(['p']), MAX_MSG = 45;

const http = createServer((q, r) => {
  if (q.url !== '/health') { r.writeHead(404); return r.end(); }
  let players = 0; rooms.forEach(x => { players += x.players.size; });
  r.writeHead(200, { 'content-type': 'application/json' }); r.end(JSON.stringify({ ok: true, rooms: rooms.size, players }));
});
const ipOf = q => (PROXY && String(q.headers['x-forwarded-for'] || '').split(',').pop().trim()) || q.socket.remoteAddress;
const wss = new WebSocketServer({ server: http, maxPayload: 512, verifyClient: ({ origin, req }) => (!ORIGINS.length || !origin || ORIGINS.includes(origin)) && (perIp.get(ipOf(req)) || 0) < PER_IP }); // ohne Origin: die App

wss.on('connection', (ws, req) => {
  const ip = ipOf(req); perIp.set(ip, (perIp.get(ip) || 0) + 1);
  const c = { ws, room: null, p: null, hp: 100, score: 0, duel: false, out: false, safe: 0, hurtAt: 0, dmg: 0, dmgAt: 0, calledAt: 0, alive: true };
  let count = 0, since = Date.now(); const lazy = setTimeout(() => { if (!c.room) ws.close(1008); }, 8000);
  ws.on('pong', () => { c.alive = true; }); ws.on('error', () => {}); ws.client = c;
  ws.on('message', raw => {
    const now = Date.now(); if (now - since > 1000) { since = now; count = 0; } if (++count > MAX_MSG) return ws.close(1008);
    let m; try { m = JSON.parse(raw); } catch { return ws.close(1003); }
    if (!m || typeof m !== 'object' || typeof m.t !== 'string') return ws.close(1003);
    if (m.t === 'hi') on.hi(c, m); else if (c.room && Object.hasOwn(on, m.t) && (c.room.v === 2 || V1.has(m.t))) on[m.t](c, m);
  });
  ws.on('close', () => {
    clearTimeout(lazy); const n = perIp.get(ip) - 1; if (n > 0) perIp.set(ip, n); else perIp.delete(ip);
    if (!c.room) return; c.room.players.delete(c.id); all(c.room, { t: 'bye', id: c.id }); if (!c.room.players.size) rooms.delete(c.room.key);
  });
});

const round = v => Math.round(v * 100) / 100;
setInterval(() => rooms.forEach(room => {
  const now = Date.now(), list = [...room.players.values()].filter(o => o.p);
  list.forEach(o => { if (!o.out && o.hp < 100 && now - o.hurtAt > HEAL_AFTER) o.hp = Math.min(100, o.hp + HEAL * TICK / 1000); });
  if (list.length < 2) return;
  const row = new Map(list.map(o => [o, JSON.stringify([...(room.v === 2 ? [o.id] : card(o)), ...o.p.map(round), ...(room.v === 2 ? [o.out ? 1 : 0] : [])])]));
  list.forEach(o => { const p = list.filter(q => q !== o && dist(q.p, o.p) < NEAR); if (p.length) send(o, `{"t":"s","p":[${p.map(q => row.get(q)).join(',')}]}`); });
}), TICK);
setInterval(() => wss.clients.forEach(ws => { if (!ws.client.alive) return ws.terminate(); ws.client.alive = false; ws.ping(); }), 20000);

http.listen(PORT, () => console.log(`Mendig Online laeuft auf Port ${PORT}, bis zu ${MAX} Spieler je Raum`));
for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => { wss.clients.forEach(ws => ws.close(1001)); http.close(); setTimeout(() => process.exit(0), 300); });
