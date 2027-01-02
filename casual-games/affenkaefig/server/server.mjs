// Mendig Online. Start: PORT=8090 node server/server.mjs
// Eine Welt fuer alle, dazu Raeume mit Code fuer Freunde. Speichert nichts, vergibt Zufallsnamen, kein freier Chat. Jede Nachricht wird geprueft.
// Dieser Thread fuehrt die Spielregeln, die Verbindungen halten die Threads in leitung.mjs (gemeinsamer Speicher: lage.mjs).
// Umgebung: PORT, MAX_WELT (Spieler auf der Karte), MAX_PLAYERS (je Raum mit Code), MAX_ROOMS, MAX_PER_IP, THREADS, ORIGINS (erlaubte Webseiten, mit Komma), PROXY=1 (steht hinter Caddy oder nginx)
// ROYALE_WAIT (Sekunden bis zum Start, 20), ROYALE_SPEED (Tempo der Runde, nur zum Testen hoeher als 1)
import { Worker } from 'node:worker_threads';
import { availableParallelism } from 'node:os';
import { speicher, sicht, raster, naechste, nameVon } from './lage.mjs';

const env = (name, fallback) => { const v = Number(process.env[name]); return Number.isFinite(v) && v >= 0 && process.env[name] ? v : fallback; };
const PORT = env('PORT', 8090), WELT = env('MAX_WELT', 12000), MAX = env('MAX_PLAYERS', 100), MAX_ROOMS = env('MAX_ROOMS', 200), PER_IP = env('MAX_PER_IP', 8);
const ORIGINS = (process.env.ORIGINS || '').split(',').map(s => s.trim()).filter(Boolean), PROXY = process.env.PROXY === '1';
const [NV, NN] = process.versions.node.split('.').map(Number), TEILEN = process.platform === 'linux' && (NV > 23 || NV === 23 && NN >= 1 || NV === 22 && NN >= 12), THREADS = TEILEN ? env('THREADS', Math.max(1, Math.min(32, availableParallelism() - 1))) || 1 : 1;
const PLACES = [[-150, 60], [-2060, -968], [-1449, -640]];                 // Flugplatz, Marktplatz, Bahnhof
const ZONE = { r: 260, first: 150, calm: 25, step: 38, waves: 6 }, CRATES = 20, WAIT = env('ROYALE_WAIT', 20), SPEED = env('ROYALE_SPEED', 1) || 1;
const GRID = 3, PART_HP = 150, MAX_PARTS = 60000, FELD = 64, ROYALE_MAX = 100, MAX_OWN = 120, PART_AGE = 15 * 60000; // Bauteile: Rastermass wie in godot/bauen.gd
const SHOT_NEAR = 250, HOERT = 450, TICK = 100, PHRASES = 8;
const HEAL_AFTER = 6000, HEAL = 12, RESPAWN = 4000, SAFE = 2500;          // ms, Leben je s, ms, ms
// Schaden je Treffer, Reichweite in m, Schaden je Sekunde: hoeher laesst der Server nicht zu. Werte passen zu godot/kampf.gd samt Kopftreffer und Level
const WEAPONS = { blaster: [60, 90, 220], sturm: [45, 140, 380], pumpe: [260, 32, 330], fern: [220, 320, 240], werfer: [140, 200, 200], klinge: [70, 4, 210], kraft: [220, 210, 260], hammer: [55, 4, 130] };

const SLOTS = Math.min(60000, WELT + 2000), sp = speicher(SLOTS), M = sicht(sp), frei = Array.from({ length: SLOTS }, (_, i) => SLOTS - 1 - i), leute = new Map(), plaetze = new Array(SLOTS).fill(null), wund = new Set();
const rooms = new Map(); let nextId = 1, nextRoom = 2;  // Raum 1 ist die Welt
// Ein Spieler: Ort und Schalter stehen im gemeinsamen Speicher, der Rest hier
class Spieler {
  constructor(key) { Object.assign(this, { key, slot: -1, id: 0, room: null, hp: 100, score: 0, duel: false, aus_: false, safe: 0, hurtAt: 0, dmg: 0, dmgAt: 0, calledAt: 0, shield: 0, royal: null, kills: 0, crateAt: 0, built: 0, builtAt: 0, broke: 0, brokeAt: 0, own: [], felder: new Set(), feldAt: '' }); }
  get p() { if (!M.B[this.slot * 8]) return null; const q = this.slot * 5; return [M.P[q], M.P[q + 1], M.P[q + 2], M.P[q + 3], M.P[q + 4]]; }
  get out() { return this.aus_; } set out(v) { this.aus_ = v; M.B[this.slot * 8 + 6] = v ? 1 : 0; }
}

const pick = a => a[Math.floor(Math.random() * a.length)];
const isNum = v => typeof v === 'number' && Number.isFinite(v);
const nums = (a, n) => Array.isArray(a) && a.length === n && a.every(isNum);
const round = v => Math.round(v * 100) / 100;
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
const dist = (a, b) => Math.hypot(a[0] - b[0], a[2] - b[2]);
// Post an die Threads, gebuendelt je Runde der Ereignisschleife
const post = Array.from({ length: THREADS }, () => []); let offen = false;
function raus(w, an, m) { if (!offen) { offen = true; setImmediate(() => { offen = false; post.forEach((l, i) => { if (l.length) { threads[i].postMessage(l); post[i] = []; } }); }); } post[w].push([an, m]); }
const text = m => typeof m === 'string' ? m : JSON.stringify(m);
const send = (c, m) => raus(c.key[0], c.key[1], text(m));
function an(l, m, but) { const s = text(m), t = Array.from({ length: THREADS }, () => []); for (const c of l) if (c !== but) t[c.key[0]].push(c.key[1]); t.forEach((q, i) => { if (q.length) raus(i, q, s); }); }
// Wer bekommt es mit: in Raeumen mit Code alle, in der Welt nur die Umgebung
let rasterAt = 0; const umkreis = (room, x, z, weit, k = 200) => { const n = Date.now(); if (n - rasterAt > TICK) { raster(M); rasterAt = n; } return naechste(M, x, z, room.nr, -1, k, weit).map(i => plaetze[i]).filter(Boolean); };
const nah = (c, m, but) => { if (c.room.code) return an(c.room.players.values(), m, but); const p = c.p; if (p) { const l = umkreis(c.room, p[0], p[2], HOERT); an(l, m, but); if (c !== but && !l.includes(c)) send(c, m); } else if (c !== but) send(c, m); };
// Die Welt ist immer offen, Raeume mit Code oeffnet, wer den Code kennt
function findRoom(code) {
  const key = code ? `p:${code}` : 'welt', old = rooms.get(key); if (old) return old.players.size < (code ? MAX : WELT) ? old : null;
  if (rooms.size >= MAX_ROOMS) return null;
  const r = { key, nr: code ? nextRoom++ : 1, code, players: new Map(), parts: new Map(), felder: new Map(), queue: new Set(), startAt: 0, runden: new Set() }; rooms.set(key, r); return r;
}

const on = {
  hi(c, m) {
    if (c.room) return;
    const code = typeof m.raum === 'string' ? m.raum.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 6) : '';
    const room = m.v === 3 ? findRoom(code) : null; if (!room || !frei.length) { send(c, { t: m.v === 3 ? 'full' : 'alt' }); return raus(c.key[0], c.key[1], { zu: 1013 }); }
    const i = frei.pop(), nr = Math.floor(Math.random() * (code ? 256 : 65536)); c.slot = i; c.id = nextId++; c.room = room; plaetze[i] = c; M.B.fill(0, i * 8, i * 8 + 8); setLook(c, look(m.look)); M.I[i * 3 + 1] = room.nr; M.I[i * 3 + 2] = nr; M.I[i * 3] = c.id; room.players.set(c.id, c);
    raus(c.key[0], c.key[1], { slot: i }); send(c, { t: 'you', id: c.id, name: nameVon(nr), raum: code, zeit: Date.now() / 1000, n: room.players.size });
    if (code) { const r = [...room.runden][0]; if (r) send(c, { t: 'rl', k: [r.x, r.z, r.r, r.to], l: [...r.alive].map(o => o.id) }); } if (room.queue.size) send(c, rw(room));
  },
  duell(c, m) { if (m.an && !c.duel && !c.royal) { c.hp = 100; c.safe = Date.now() + SAFE; } c.duel = m.an === true; },
  look(c, m) { const l = look(m.look); if (l !== c.look) { setLook(c, l); nah(c, { t: 'da', l: [[c.id, nameVon(M.I[c.slot * 3 + 2]), l]] }, c); } },
  ruf(c, m) { const now = Date.now(); if (!Number.isInteger(m.n) || m.n < 0 || m.n >= PHRASES || now - c.calledAt < 1500) return; c.calledAt = now; nah(c, { t: 'ruf', id: c.id, n: m.n }, c); },
  // Schussspur, nur zum Ansehen: die naechsten 24 in Hoerweite
  f(c, m) { const p = c.p; if (!p || !nums(m.a, 3) || !nums(m.b, 3) || dist(m.a, p) > 12 || dist(m.a, m.b) > 400) return; an(umkreis(c.room, p[0], p[2], SHOT_NEAR, 25), { t: 'f', id: c.id, a: m.a, b: m.b }, c); },
  // Was jemand mit einem Bewohner anstellt: Nummer und Art, damit ihn alle ringsum fliegen sehen
  npc(c, m) { const now = Date.now(); if (!c.p || !Number.isInteger(m.i) || m.i < 0 || m.i >= 100000 || !Number.isInteger(m.w) || m.w < 0 || m.w > 9 || now - (c.npcAt || 0) < 80) return; c.npcAt = now; an(umkreis(c.room, c.p[0], c.p[2], SHOT_NEAR, 60), { t: 'npc', von: c.id, i: m.i, w: m.w }, c); },
  royal(c, m) { // Anmelden, abmelden oder aufgeben
    const room = c.room; if (m.an === true && !c.royal) room.queue.add(c); else if (m.an === false) { room.queue.delete(c); const r = c.royal; if (r) { an(horcher(r), { t: 'aus', id: c.id, von: 0, punkte: 0, platz: r.alive.size, auf: 1 }); leaveRound(c); } send(c, rw(room)); }
    checkQueue(room);
  },
  kiste(c, m) { // wer zuerst kommt
    const r = c.royal, now = Date.now(); if (!r || !Number.isInteger(m.i) || m.i < 0 || m.i >= r.kisten || r.open.has(m.i) || now - c.crateAt < 700) return;
    c.crateAt = now; r.open.add(m.i); c.shield = Math.min(100, c.shield + 25); an(horcher(r), { t: 'kiste', i: m.i, von: c.id, s: c.shield });
  },
  // Bauteil [Art, x, z, Ebene, Drehung]; der Schluessel ist derselbe wie in godot/bauen.gd
  bau(c, m) {
    const q = m.q, p = c.p; if (!p || !nums(q, 5) || !q.every(Number.isInteger) || q[0] < 0 || q[0] > 3 || q[3] < 0 || q[3] > 60 || q[4] < 0 || q[4] > 3) return;
    const k = partKey(q), parts = c.room.parts, now = Date.now(); if (parts.has(k)) return;
    if (now - c.builtAt > 1000) { c.builtAt = now; c.built = 0; }
    if (Math.hypot((q[1] + 0.5) * GRID - p[0], (q[2] + 0.5) * GRID - p[2]) > 14 || q[3] * GRID > p[1] + 16 || ++c.built > 9 || parts.size >= MAX_PARTS) return send(c, { t: 'bauweg', l: [k] });
    c.own = c.own.filter(o => parts.get(o)?.by === c.id); if (c.own.length >= MAX_OWN) dropParts(c.room, [c.own.shift()]);
    parts.set(k, { q, hp: PART_HP, by: c.id, at: now }); c.own.push(k); const f = feldVon(q), neu = !c.room.felder.has(f); if (neu) c.room.felder.set(f, new Set()); c.room.felder.get(f).add(k);
    const l = beiFeld(c.room, q); if (neu) for (const o of l) if (nahFeld(o, q)) o.felder.add(f); an(l.filter(o => o.felder.has(f)), { t: 'bau', von: c.id, l: [q] }, c); // wer das Feld noch nicht kennt, bekommt es gleich ganz
  },
  bruch(c, m) { const q = typeof m.k === 'string' && c.room.parts.get(m.k), p = c.p; if (!q || !p || !isNum(m.n) || m.n <= 0 || Math.hypot(q.q[1] * GRID - p[0], q.q[2] * GRID - p[2]) > 330) return; const now = Date.now(); if (now - c.brokeAt > 1000) { c.brokeAt = now; c.broke = 0; } const n = Math.min(m.n, 1500 - c.broke); if (n <= 0) return; c.broke += n; q.hp -= n; if (q.hp <= 0) dropParts(c.room, [m.k]); },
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
// Bauteile liegen in Feldern von 64 m. Wer in die Naehe kommt, bekommt den ganzen Inhalt des Feldes, danach nur noch Aenderungen.
const feldVon = q => `${Math.floor(q[1] * GRID / FELD)},${Math.floor(q[2] * GRID / FELD)}`, beiFeld = (room, q) => umkreis(room, q[1] * GRID, q[2] * GRID, HOERT, 400);
const nahFeld = (c, q) => { const p = c.p; return p && Math.abs(Math.floor(p[0] / FELD) - Math.floor(q[1] * GRID / FELD)) <= 4 && Math.abs(Math.floor(p[2] / FELD) - Math.floor(q[2] * GRID / FELD)) <= 4; };
function dropParts(room, keys) {
  const je = new Map(); for (const k of keys) { const o = room.parts.get(k); if (!o) continue; room.parts.delete(k); const f = feldVon(o.q); room.felder.get(f)?.delete(k); if (!room.felder.get(f)?.size) room.felder.delete(f); if (!je.has(f)) je.set(f, [o.q, []]); je.get(f)[1].push(k); }
  for (const [q, l] of je.values()) for (let i = 0; i < l.length; i += 200) an(beiFeld(room, q), { t: 'bauweg', l: l.slice(i, i + 200) });
}
function felderZu(c) { // neue Felder ringsum, sobald jemand sein Feld wechselt
  const p = c.p; if (!p || !c.room.parts.size && !c.felder.size) return; const x = Math.floor(p[0] / FELD), z = Math.floor(p[2] / FELD), da = new Set();
  for (let a = -4; a <= 4; a++) for (let b = -4; b <= 4; b++) { const f = `${x + a},${z + b}`; if (c.felder.has(f)) { da.add(f); continue; } const t = c.room.felder.get(f); if (!t) continue; da.add(f); const l = [...t].map(k => c.room.parts.get(k).q); for (let i = 0; i < l.length; i += 200) send(c, { t: 'bau', von: 0, l: l.slice(i, i + 200) }); }
  for (const f of c.felder) if (!da.has(f)) send(c, { t: 'bauleer', f: f.split(',').map(Number) }); c.felder = da;
}
const alive = c => !c.out && leute.has(c.key.join());
function hurt(o, n, by) { // by = null: der Sturm
  const shield = Math.min(o.shield, n), now = Date.now(); o.shield -= shield; o.hp -= n - shield; o.hurtAt = now; wund.add(o);
  send(o, { t: 'hit', von: by ? by.id : 0, n: round(n), hp: Math.max(0, round(o.hp)), s: round(o.shield) });
  if (o.hp > 0) return;
  o.out = true; const r = o.royal, m = { t: 'aus', id: o.id, von: by ? by.id : 0, punkte: 0 };
  if (by) m.punkte = o.royal ? ++by.kills : ++by.score;
  if (r) { m.platz = r.alive.size; an(horcher(r), m); leaveRound(o); } else nah(o, m);
  setTimeout(() => { if (o.slot < 0) return; o.out = false; o.hp = 100; o.shield = 0; o.safe = Date.now() + SAFE; send(o, { t: 'neu' }); }, RESPAWN);
}

// Battle Royale: Wer mitmacht, steht in room.queue. Ab zwei laeuft der Zaehler. In der Welt laufen beliebig viele Runden zu hoechstens 100 nebeneinander, in Raeumen mit Code eine.
const rw = room => ({ t: 'rw', n: room.queue.size, in: room.startAt ? Math.max(0, round((room.startAt - Date.now()) / 1000)) : -1, l: room.queue.size <= 200 ? [...room.queue].map(c => c.id) : [] });
const horcher = r => r.room.code ? r.room.players.values() : r.players;
function lobby(room) { if (room.code) return an(room.players.values(), rw(room)); room.neu = true; }          // in der Welt sammelt der Takt, sonst schriebe jeder Beitritt an alle
function checkQueue(room) {
  if (room.code && room.runden.size || room.queue.size < 2) room.startAt = 0; else if (!room.startAt) room.startAt = Date.now() + WAIT * 1000;
  lobby(room);
}
function leaveRound(c) { const r = c.royal; c.royal = null; if (!r || !r.alive.delete(c)) return; r.places.push([c.id, r.alive.size + 1, c.kills]); }
function startRound(room) {
  const now = Date.now(), players = [...room.queue].filter(alive).slice(0, ROYALE_MAX); room.startAt = 0; if (players.length < 2) return checkQueue(room); // wer gerade erst ausgeschieden ist, bleibt angemeldet
  const belegt = [...room.runden].map(r => r.ort), ort = PLACES.map((_, i) => i).filter(i => !belegt.includes(i)), [x, z] = PLACES[room.ort = ort.length ? pick(ort) : Math.floor(Math.random() * PLACES.length)];
  players.forEach(c => room.queue.delete(c));
  const r = { room, ort: room.ort, x, z, r: ZONE.r, to: ZONE.first, wave: 0, start: now, t: 0, alive: new Set(players), places: [], open: new Set(), players: new Set(players), sentAt: 0, kisten: CRATES + players.length }; room.runden.add(r);
  players.forEach(c => Object.assign(c, { royal: r, kills: 0, hp: 100, shield: 0, safe: now + 45000, crateAt: 0 }));
  dropParts(room, [...room.parts].filter(([, q]) => Math.hypot(q.q[1] * GRID - x, q.q[2] * GRID - z) < ZONE.r + 60).map(([k]) => k));
  an(horcher(r), { t: 'rs', saat: Math.floor(Math.random() * 1e9), l: players.map(c => c.id), k: [x, z, ZONE.r, ZONE.first], kisten: r.kisten }); if (room.queue.size) checkQueue(room);
}
function tickRound(r, dt) {
  const room = r.room, now = Date.now(); r.t += dt * SPEED;
  if (r.t > ZONE.calm + ZONE.step * (r.wave + 1)) { r.wave++; r.to = r.wave >= ZONE.waves ? 0 : Math.max(14, r.to * 0.58); }
  if (r.t > ZONE.calm) r.r = r.r > r.to ? Math.max(r.to, r.r - 3.4 * SPEED * dt) : r.to;
  if (now - r.sentAt >= 950) { // Sturmschaden und Kreis einmal je Sekunde; am Anfang kann noch der Ort von vor dem Absprung stehen
    const s = r.sentAt ? (now - r.sentAt) / 1000 : 0; r.sentAt = now;
    for (const c of [...r.alive]) { const p = c.p; if (p && p[1] < 1 && now - r.start > 3000) c.safe = Math.min(c.safe, now + 1500); if (s && p && r.t > 10 && (r.r < 0.5 || Math.hypot(p[0] - r.x, p[2] - r.z) > r.r) && (p[1] < 40 || r.wave > 0)) hurt(c, (3 + r.wave * 2) * s * SPEED, null); }
    an(horcher(r), { t: 'rk', r: round(r.r), zr: round(r.to), w: r.wave, in: round(Math.max(0, (r.t < ZONE.calm ? ZONE.calm : ZONE.calm + ZONE.step * (r.wave + 1)) - r.t) / SPEED), n: r.alive.size });
  }
  if (r.alive.size > 1) return;
  const win = [...r.alive][0]; if (win) { r.places.push([win.id, 1, win.kills]); win.royal = null; win.hp = 100; win.safe = now + SAFE; }
  room.runden.delete(r); an([...horcher(r)].filter(c => c.slot >= 0), { t: 're', sieger: win ? win.id : 0, l: r.places.reverse().slice(0, 32) }); checkQueue(room);
}

const look = l => typeof l === 'string' && /^[a-z0-9_]{1,16}$/.test(l) ? l : 'classic';
const setLook = (c, l) => { c.look = l; for (let j = 0; j < 16; j++) M.L[c.slot * 16 + j] = j < l.length ? l.charCodeAt(j) : 0; };
const INTERN = new Set(['hi', 'duell']);
function geht(c) {
  leute.delete(c.key.join()); const room = c.room; if (!room) return; room.players.delete(c.id); leaveRound(c); wund.delete(c); if (room.queue.delete(c)) checkQueue(room);
  const i = c.slot; M.I[i * 3] = 0; M.B[i * 8] = 0; plaetze[i] = null; c.slot = -1; setTimeout(() => frei.push(i), 2500); if (!room.players.size) rooms.delete(room.key); // Platz erst frei, wenn alle Threads ihn vergessen haben
}
const threads = Array.from({ length: THREADS }, (_, w) => { const t = new Worker(new URL('./leitung.mjs', import.meta.url), { workerData: { sp, PORT, PER_IP, ORIGINS, PROXY, viele: THREADS > 1 } });
  t.on('message', l => { if (l === 'bereit') { if (++da === THREADS) console.log(`Mendig Online laeuft auf Port ${PORT}, bis zu ${WELT} Spieler in der Welt, ${THREADS} Threads`); return; }
    for (const [nr, m] of l) { const k = `${w},${nr}`; let c = leute.get(k); if (!m) { if (c) geht(c); continue; } if (m.t === 'hi') { if (!c) { c = new Spieler([w, nr]); leute.set(k, c); on.hi(c, m); } } else if (c && c.room && Object.hasOwn(on, m.t) && (!INTERN.has(m.t) || m.t === 'duell' && typeof m.an === 'boolean')) on[m.t](c, m); } });
  t.on('error', e => { console.error('Thread', w, e); process.exit(1); }); return t; });
let da = 0, at = Date.now(), n10 = 0;
setInterval(() => {
  const now = Date.now(), dt = Math.min(1, (now - at) / 1000); at = now; n10++;
  for (const o of wund) { if (!o.out && now - o.hurtAt > HEAL_AFTER) o.hp = Math.min(100, o.hp + HEAL * dt); if (o.hp >= 100) wund.delete(o); }
  for (const room of rooms.values()) {
    if (room.startAt && now >= room.startAt) startRound(room); for (const r of [...room.runden]) tickRound(r, dt);
    if (room.neu && !room.code && n10 % 10 === 0) { room.neu = false; an(room.queue, rw(room)); } if (!room.code && n10 % 100 === 0) an(room.players.values(), { t: 'welt', n: room.players.size, rw: room.queue.size });
  }
  let i = 0; for (const c of leute.values()) if ((i++ + n10) % 5 === 0 && c.room) felderZu(c);
}, TICK);
setInterval(() => rooms.forEach(r => { const old = []; for (const [k, q] of r.parts) { if (Date.now() - q.at <= PART_AGE) break; old.push(k); if (old.length >= 2000) break; } if (old.length) dropParts(r, old); }), 10000);
for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => process.exit(0));
