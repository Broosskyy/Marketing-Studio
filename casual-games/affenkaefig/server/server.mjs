// Mendig Online. Start: PORT=8090 node server/server.mjs
// Speichert nichts, vergibt Zufallsnamen, kein freier Chat. Jede Nachricht wird geprueft.
// Umgebung: PORT, MAX_PLAYERS (je Raum), MAX_ROOMS, MAX_PER_IP, ORIGINS (erlaubte Webseiten, mit Komma), PROXY=1 (steht hinter Caddy oder nginx)
// ROYALE_WAIT (Sekunden bis zum Start, 20), ROYALE_SPEED (Tempo der Runde, nur zum Testen hoeher als 1)
import { createServer } from 'node:http';
import { WebSocketServer } from 'ws';

const env = (name, fallback) => { const v = Number(process.env[name]); return Number.isFinite(v) && v >= 0 && process.env[name] ? v : fallback; };
const PORT = env('PORT', 8090), MAX = env('MAX_PLAYERS', 32), MAX_ROOMS = env('MAX_ROOMS', 20), PER_IP = env('MAX_PER_IP', 8);
const ORIGINS = (process.env.ORIGINS || '').split(',').map(s => s.trim()).filter(Boolean), PROXY = process.env.PROXY === '1';

const FIRST = ['Wilder', 'Goldener', 'Lauter', 'Schneller', 'Frecher', 'Dicker', 'Tanzender', 'Rasender'];
const LAST = ['Gorilla', 'Schimpanse', 'Pavian', 'Kapuziner', 'Orang-Utan', 'Makake', 'Gibbon', 'Brüllaffe'];
const BOX = { x: [-5400, 2100], z: [-6900, 1450], y: [-60, 1500] };       // Spielwelt
const PLACES = [[-150, 60], [-2060, -968], [-1449, -640]];                 // Flugplatz, Marktplatz, Bahnhof
const ZONE = { r: 260, first: 150, calm: 25, step: 38, waves: 6 }, CRATES = 20, WAIT = env('ROYALE_WAIT', 20), SPEED = env('ROYALE_SPEED', 1) || 1;
const GRID = 3, PART_HP = 150, MAX_PARTS = 500, MAX_OWN = 120, PART_AGE = 15 * 60000; // Bauteile: Rastermass wie in godot/bauen.gd
const NEAR = 900, SHOT_NEAR = 250, TICK = 100, PHRASES = 8;
const HEAL_AFTER = 6000, HEAL = 12, RESPAWN = 4000, SAFE = 2500;          // ms, Leben je s, ms, ms
// Schaden je Treffer, Reichweite in m, Schaden je Sekunde: hoeher laesst der Server nicht zu. Werte passen zu godot/kampf.gd samt Kopftreffer und Level
const WEAPONS = { blaster: [60, 90, 220], sturm: [45, 140, 380], pumpe: [260, 32, 330], fern: [220, 320, 240], werfer: [140, 200, 200], klinge: [70, 4, 210], kraft: [220, 210, 260], hammer: [55, 4, 130] };

const rooms = new Map(), perIp = new Map();
let nextId = 1;

const pick = a => a[Math.floor(Math.random() * a.length)];
const isNum = v => typeof v === 'number' && Number.isFinite(v);
const nums = (a, n) => Array.isArray(a) && a.length === n && a.every(isNum);
const round = v => Math.round(v * 100) / 100;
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
  const r = { key, v, code, players: new Map(), parts: new Map(), queue: new Set(), startAt: 0, round: null }; rooms.set(key, r); return r;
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
    room.players.set(c.id, c); if (v !== 2) return;
    const parts = [...room.parts.values()].map(q => q.q); for (let i = 0; i < parts.length; i += 200) send(c, { t: 'bau', von: 0, l: parts.slice(i, i + 200) });
    if (room.round) send(c, { t: 'rl', k: [room.round.x, room.round.z, room.round.r, room.round.to], l: [...room.round.alive].map(o => o.id) }); else if (room.queue.size) lobby(room);
  },
  // Fassung 1: [x,y,z,a,v,auto,tanz]. Fassung 2 zusaetzlich: Waffe, Schalter (1 gleitet, 2 schwebt, 4 Duell, 8 faehrt mit), Blickneigung
  p(c, m) {
    const n = c.room.v === 2 ? 10 : 7; if (!nums(m.p, n)) return;
    const p = m.p, y = c.room.v === 2 ? BOX.y : [0, 200]; if (!inBox(p[0], p[1], p[2]) || p[1] < y[0] || p[1] > y[1]) return;
    c.p = [p[0], p[1], p[2], p[3] % 6.2832, clamp(p[4], -30, 120), clamp(p[5] | 0, -1, 20), clamp(p[6] | 0, -1, 9)];
    if (n === 10) { c.p.push(clamp(p[7] | 0, 0, 9), p[8] & 15, clamp(p[9], -1.5, 1.5)); const d = !!(p[8] & 4); if (d && !c.duel && !c.royal) { c.hp = 100; c.safe = Date.now() + SAFE; } c.duel = d; }
  },
  look(c, m) { const l = look(m.look); if (l !== c.look) { c.look = l; all(c.room, { t: 'da', l: [card(c)] }, c); } },
  ruf(c, m) { const now = Date.now(); if (!Number.isInteger(m.n) || m.n < 0 || m.n >= PHRASES || now - c.calledAt < 1500) return; c.calledAt = now; all(c.room, { t: 'ruf', id: c.id, n: m.n }, c); },
  // Schussspur, nur zum Ansehen
  f(c, m) { if (!c.p || !nums(m.a, 3) || !nums(m.b, 3) || dist(m.a, c.p) > 12 || dist(m.a, m.b) > 400) return; const s = JSON.stringify({ t: 'f', id: c.id, a: m.a, b: m.b }); c.room.players.forEach(o => { if (o !== c && o.p && dist(o.p, c.p) < SHOT_NEAR) send(o, s); }); },
  royal(c, m) { // Anmelden, abmelden oder aufgeben
    const room = c.room; if (m.an === true && !c.royal) room.queue.add(c); else if (m.an === false) { room.queue.delete(c); if (c.royal) { all(room, { t: 'aus', id: c.id, von: 0, punkte: 0, platz: room.round.alive.size, auf: 1 }); leaveRound(c); } }
    checkQueue(room);
  },
  kiste(c, m) { // wer zuerst kommt
    const r = c.room.round, now = Date.now(); if (!r || !c.royal || !Number.isInteger(m.i) || m.i < 0 || m.i >= CRATES + r.players.size || r.open.has(m.i) || now - c.crateAt < 700) return;
    c.crateAt = now; r.open.add(m.i); c.shield = Math.min(100, c.shield + 25); all(c.room, { t: 'kiste', i: m.i, von: c.id, s: c.shield });
  },
  // Bauteil [Art, x, z, Ebene, Drehung]; der Schluessel ist derselbe wie in godot/bauen.gd
  bau(c, m) {
    const q = m.q; if (!c.p || !nums(q, 5) || !q.every(Number.isInteger) || q[0] < 0 || q[0] > 3 || q[3] < 0 || q[3] > 60 || q[4] < 0 || q[4] > 3) return;
    const k = partKey(q), parts = c.room.parts, now = Date.now(); if (parts.has(k)) return;
    if (now - c.builtAt > 1000) { c.builtAt = now; c.built = 0; }
    if (Math.hypot((q[1] + 0.5) * GRID - c.p[0], (q[2] + 0.5) * GRID - c.p[2]) > 14 || q[3] * GRID > c.p[1] + 16 || ++c.built > 9 || parts.size >= MAX_PARTS) return send(c, { t: 'bauweg', l: [k] });
    const own = [...parts].filter(([, o]) => o.by === c.id); if (own.length >= MAX_OWN) dropParts(c.room, [own[0][0]]);
    parts.set(k, { q, hp: PART_HP, by: c.id, at: now }); all(c.room, { t: 'bau', von: c.id, l: [q] }, c);
  },
  bruch(c, m) { const q = typeof m.k === 'string' && c.room.parts.get(m.k); if (!q || !c.p || !isNum(m.n) || m.n <= 0 || Math.hypot(q.q[1] * GRID - c.p[0], q.q[2] * GRID - c.p[2]) > 330) return; const now = Date.now(); if (now - c.brokeAt > 1000) { c.brokeAt = now; c.broke = 0; } const n = Math.min(m.n, 1500 - c.broke); if (n <= 0) return; c.broke += n; q.hp -= n; if (q.hp <= 0) dropParts(c.room, [m.k]); },
  // Treffer meldet der Schuetze, Leben fuehrt der Server. Nur wenn beide das Duell eingeschaltet haben.
  hit(c, m) {
    const o = c.room.players.get(m.id), w = Object.hasOwn(WEAPONS, m.w) ? WEAPONS[m.w] : null, now = Date.now();
    if (!o || o === c || !w || !isNum(m.n) || m.n <= 0 || !c.p || !o.p || c.royal !== o.royal || (!c.royal && (!c.duel || !o.duel)) || c.out || o.out || now < o.safe || now < c.safe) return;
    if (dist(c.p, o.p) > w[1] + 3 + 0.35 * (Math.abs(c.p[4]) + Math.abs(o.p[4]))) return; // Spielraum fuer die Laufzeit der Meldungen
    if (now - c.dmgAt > 1000) { c.dmgAt = now; c.dmg = 0; } const n = Math.min(m.n, w[0], w[2] - c.dmg); if (n <= 0) return; c.dmg += n;
    hurt(o, n, c); send(c, { t: 'traf', id: o.id, n, hp: Math.max(0, o.hp) });
  },
};
const partKey = ([t, x, z, e, d]) => `${t === 0 ? `wand${d}` : t === 2 ? 'boden' : 'b'}${x},${z},${e}`;
const dropParts = (room, keys) => { keys.forEach(k => room.parts.delete(k)); all(room, { t: 'bauweg', l: keys }); };
const alive = c => !c.out && c.ws.readyState === 1;
function hurt(o, n, by) { // by = null: der Sturm
  const shield = Math.min(o.shield, n), now = Date.now(); o.shield -= shield; o.hp -= n - shield; o.hurtAt = now;
  send(o, { t: 'hit', von: by ? by.id : 0, n: round(n), hp: Math.max(0, round(o.hp)), s: round(o.shield) });
  if (o.hp > 0) return;
  o.out = true; const room = o.room, m = { t: 'aus', id: o.id, von: by ? by.id : 0, punkte: 0 };
  if (by) m.punkte = o.royal ? ++by.kills : ++by.score;
  if (o.royal) m.platz = room.round.alive.size;
  all(room, m); if (o.royal) leaveRound(o);
  setTimeout(() => { o.out = false; o.hp = 100; o.shield = 0; o.safe = Date.now() + SAFE; send(o, { t: 'neu' }); }, RESPAWN);
}

// Battle Royale: Wer mitmacht, steht in room.queue. Ab zwei laeuft der Zaehler, dann eine Runde je Raum. Kreis, Leben und Kisten fuehrt der Server.
const lobby = room => all(room, { t: 'rw', n: room.queue.size, in: room.startAt ? Math.max(0, round((room.startAt - Date.now()) / 1000)) : -1, l: [...room.queue].map(c => c.id) });
function checkQueue(room) {
  if (room.round || room.queue.size < 2) room.startAt = 0; else if (!room.startAt) room.startAt = Date.now() + WAIT * 1000;
  lobby(room);
}
function leaveRound(c) { const r = c.room.round; c.royal = false; if (!r || !r.alive.delete(c)) return; r.places.push([c.id, r.alive.size + 1, c.kills]); }
function startRound(room) {
  const now = Date.now(), [x, z] = PLACES[Math.floor(Math.random() * PLACES.length)], players = [...room.queue].filter(alive);
  room.startAt = 0; if (players.length < 2) return checkQueue(room); // wer gerade erst ausgeschieden ist, bleibt angemeldet
  players.forEach(c => room.queue.delete(c));
  room.round = { x, z, r: ZONE.r, to: ZONE.first, wave: 0, start: now, t: 0, alive: new Set(players), places: [], open: new Set(), players: new Set(players), sentAt: 0 };
  players.forEach(c => Object.assign(c, { royal: true, kills: 0, hp: 100, shield: 0, safe: now + 45000, crateAt: 0 }));
  const near = [...room.parts].filter(([, q]) => Math.hypot(q.q[1] * GRID - x, q.q[2] * GRID - z) < ZONE.r + 60).map(([k]) => k); near.forEach(k => room.parts.delete(k)); if (near.length) for (let i = 0; i < near.length; i += 200) all(room, { t: 'bauweg', l: near.slice(i, i + 200) });
  all(room, { t: 'rs', saat: Math.floor(Math.random() * 1e9), l: players.map(c => c.id), k: [x, z, ZONE.r, ZONE.first], kisten: CRATES + players.length });
}
function tickRound(room, dt) {
  if (!room.round) { if (room.startAt && Date.now() >= room.startAt) startRound(room); return; }
  const r = room.round, now = Date.now(); r.t += dt * SPEED;
  if (r.t > ZONE.calm + ZONE.step * (r.wave + 1)) { r.wave++; r.to = r.wave >= ZONE.waves ? 0 : Math.max(14, r.to * 0.58); }
  if (r.t > ZONE.calm) r.r = r.r > r.to ? Math.max(r.to, r.r - 3.4 * SPEED * dt) : r.to;
  if (now - r.sentAt >= 950) { // Sturmschaden und Kreis einmal je Sekunde; am Anfang kann noch der Ort von vor dem Absprung stehen
    const s = r.sentAt ? (now - r.sentAt) / 1000 : 0; r.sentAt = now;
    for (const c of [...r.alive]) { if (c.p && c.p[1] < 1 && now - r.start > 3000) c.safe = Math.min(c.safe, now + 1500); if (s && c.p && r.t > 10 && (r.r < 0.5 || Math.hypot(c.p[0] - r.x, c.p[2] - r.z) > r.r) && (c.p[1] < 40 || r.wave > 0)) hurt(c, (3 + r.wave * 2) * s * SPEED, null); }
    all(room, { t: 'rk', r: round(r.r), zr: round(r.to), w: r.wave, in: round(Math.max(0, (r.t < ZONE.calm ? ZONE.calm : ZONE.calm + ZONE.step * (r.wave + 1)) - r.t) / SPEED), n: r.alive.size });
  }
  if (r.alive.size > 1) return;
  const win = [...r.alive][0]; if (win) { r.places.push([win.id, 1, win.kills]); win.royal = false; win.hp = 100; win.safe = now + SAFE; }
  room.round = null; all(room, { t: 're', sieger: win ? win.id : 0, l: r.places.reverse().slice(0, 32) }); checkQueue(room);
}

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
  const c = { ws, room: null, p: null, hp: 100, score: 0, duel: false, out: false, safe: 0, hurtAt: 0, dmg: 0, dmgAt: 0, calledAt: 0, alive: true, shield: 0, royal: false, kills: 0, crateAt: 0, built: 0, builtAt: 0, broke: 0, brokeAt: 0 };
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
    if (!c.room) return; c.room.players.delete(c.id); leaveRound(c); all(c.room, { t: 'bye', id: c.id }); if (c.room.queue.delete(c)) checkQueue(c.room); if (!c.room.players.size) rooms.delete(c.room.key);
  });
});

setInterval(() => rooms.forEach(room => {
  if (room.v === 2) { const n = Date.now(); tickRound(room, Math.min(1, (n - (room.at || n)) / 1000)); room.at = n; }
  const now = Date.now(), list = [...room.players.values()].filter(o => o.p);
  list.forEach(o => { if (!o.out && o.hp < 100 && now - o.hurtAt > HEAL_AFTER) o.hp = Math.min(100, o.hp + HEAL * TICK / 1000); });
  if (list.length < 2) return;
  const row = new Map(list.map(o => [o, JSON.stringify([...(room.v === 2 ? [o.id] : card(o)), ...o.p.map(round), ...(room.v === 2 ? [o.out ? 1 : 0] : [])])]));
  list.forEach(o => { const p = list.filter(q => q !== o && dist(q.p, o.p) < NEAR); if (p.length) send(o, `{"t":"s","p":[${p.map(q => row.get(q)).join(',')}]}`); });
}), TICK);
setInterval(() => rooms.forEach(r => { const old = [...r.parts].filter(([, q]) => Date.now() - q.at > PART_AGE).map(([k]) => k); if (old.length) dropParts(r, old.slice(0, 200)); }), 10000);
setInterval(() => wss.clients.forEach(ws => { if (!ws.client.alive) return ws.terminate(); ws.client.alive = false; ws.ping(); }), 20000);

http.listen(PORT, () => console.log(`Mendig Online laeuft auf Port ${PORT}, bis zu ${MAX} Spieler je Raum`));
for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => { wss.clients.forEach(ws => ws.close(1001)); http.close(); setTimeout(() => process.exit(0), 300); });
