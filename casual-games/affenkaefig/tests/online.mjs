// Prueft server/server.mjs mit echten Verbindungen: Raeume, Sichtweite, Duell, Schummelgrenzen, Aufraeumen. Start: node tests/online.mjs
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import WebSocket from 'ws';
const PORT = 18600 + process.pid % 400, URL_ = `ws://127.0.0.1:${PORT}`; let bad = 0, n = 0;
const ok = (t, v, d = '') => { n++; if (!v) bad++; console.log(`${v ? 'ok   ' : 'FEHLT'} ${t}  ${d}`); }, wait = ms => new Promise(r => setTimeout(r, ms));
const srv = spawn('node', [fileURLToPath(new URL('../server/server.mjs', import.meta.url))], { env: { ...process.env, PORT, MAX_PLAYERS: 3, MAX_ROOMS: 5, MAX_PER_IP: 12, ORIGINS: 'https://spiel.example' }, stdio: ['ignore', 'pipe', 'inherit'] });
await new Promise(r => srv.stdout.once('data', r));
const health = async () => (await fetch(`http://127.0.0.1:${PORT}/health`)).json();
const join = (hi = {}, o = {}) => new Promise((res, rej) => {
  const ws = new WebSocket(URL_, o), c = { ws, log: [], closed: 0, say: m => ws.send(typeof m === 'string' ? m : JSON.stringify(m)), of: t => c.log.filter(m => m.t === t), go: (x, z, f = 0) => c.say({ t: 'p', p: [x, 0, z, 1, 2, -1, -1, 1, f, 0.2] }) };
  ws.on('message', d => { const m = JSON.parse(d); c.log.push(m); if (m.t === 'you') { c.id = m.id; c.name = m.name; res(c); } if (m.t === 'full') res(c); });
  ws.on('close', k => { c.closed = k || 1; }); ws.on('error', rej); ws.on('open', () => { if (hi) c.say({ t: 'hi', v: 2, look: 'classic', ...hi }); else res(c); });
});
try {
  const a = await join({ look: 'gold' }), b = await join(), old = await join({ v: 1 });
  ok('Namen und Nummern verschieden', a.id !== b.id && a.name !== b.name, `${a.name}, ${b.name}`);
  a.go(0, 0); b.go(10, 0); old.say({ t: 'p', p: [5, 0, 5, 0, 0, -1, -1] }); await wait(350);
  ok('sehen sich gegenseitig', a.of('s').at(-1)?.p[0][0] === b.id && b.of('s').at(-1)?.p[0][0] === a.id && b.of('da').some(m => m.l.some(e => e[0] === a.id && e[2] === 'gold')));
  ok('alte Fassung bleibt getrennt', a.of('s').every(m => m.p.length === 1) && !old.of('s').length);
  const c = await join(), d = await join(); d.go(0, 0); await wait(300); ok('voller Raum oeffnet einen neuen', !d.of('da').some(m => m.l.length) && (await health()).rooms === 3, JSON.stringify(await health()));
  c.go(2000, -1000); await wait(300); ok('weit weg wird nichts gesendet', a.of('s').at(-1).p.length === 1);
  const p1 = await join({ raum: 'ab-c1!' }), p2 = await join({ raum: 'ABC1' }); p1.go(0, 0); p2.go(3, 0); await wait(300); ok('Raum mit Code', p1.of('you')[0].raum === 'ABC1' && p1.of('s').at(-1)?.p[0][0] === p2.id);
  a.say({ t: 'hit', id: b.id, w: 'blaster', n: 40 }); await wait(120); ok('ohne Duell kein Schaden', !b.of('hit').length);
  a.go(0, 0, 4); b.go(10, 0, 4); await wait(100); a.say({ t: 'hit', id: b.id, w: 'blaster', n: 40 }); await wait(100); ok('kurz nach dem Einschalten geschuetzt', !b.of('hit').length); await wait(2600);
  a.say({ t: 'hit', id: b.id, w: 'blaster', n: 9999 }); await wait(120); ok('Schaden wird begrenzt', b.of('hit')[0]?.n === 60 && a.of('traf')[0]?.hp === 40, JSON.stringify(b.of('hit')));
  a.say({ t: 'hit', id: b.id, w: 'klinge', n: 40 }); a.say({ t: 'hit', id: b.id, w: 'toString', n: 40 }); a.say({ t: 'hit', id: b.id, w: 'blaster', n: -40 }); a.say({ t: 'hit', id: a.id, w: 'blaster', n: 40 }); await wait(120); ok('unmoegliche Treffer zaehlen nicht', b.of('hit').length === 1 && !a.of('hit').length);
  a.say({ t: 'hit', id: b.id, w: 'blaster', n: 60 }); await wait(120); ok('gebonkt zaehlt einen Punkt', b.of('aus')[0]?.id === b.id && a.of('aus')[0]?.punkte === 1); await wait(4200); ok('danach wieder dabei', b.of('neu').length === 1 && a.of('s').at(-1).p[0].at(-1) === 0);
  a.say({ t: 'f', a: [0, 100, 0], b: [20, 100, 5] }); a.say({ t: 'f', a: [500, 100, 0], b: [20, 100, 5] }); a.say({ t: 'ruf', n: 3 }); a.say({ t: 'ruf', n: 4 }); a.say({ t: 'ruf', n: 99 }); a.say({ t: 'look', look: '<b>' }); await wait(150);
  ok('Schussspur nur vom eigenen Platz', b.of('f').length === 1); ok('Rufe mit Pause', b.of('ruf').length === 1 && b.of('ruf')[0].n === 3); ok('fremder Text wird kein Aussehen', b.of('da').at(-1).l[0][2] === 'classic');
  const vor = a.of('s').at(-1).p[0][1]; b.say({ t: 'p', p: [1e9, 0, 0, 0, 0, 0, 0, 0, 0, 0] }); b.say({ t: 'p', p: [1, 2] }); b.say({ t: 'p', p: [null, 0, 0, 0, 0, 0, 0, 0, 0, 0] }); b.say({ t: '__proto__' }); b.say({ t: 'constructor' }); await wait(200); ok('unsinnige Orte werden ignoriert', a.of('s').at(-1).p[0][1] === vor && !b.closed);
  const x = await join(null), y = await join(null), z = await join({}); x.say('kein json'); y.say('[' + '1,'.repeat(400) + '1]'); for (let i = 0; i < 80; i++) z.say({ t: 'ruf', n: 1 }); await wait(300); ok('Muell, zu lang, zu viel: getrennt', x.closed && y.closed && z.closed, `${x.closed} ${y.closed} ${z.closed}`);
  const fremd = await join({}, { origin: 'https://boese.example' }).then(() => 'rein', e => e.message), eigen = await join({}, { origin: 'https://spiel.example' }).then(() => 'rein', e => e.message); ok('nur erlaubte Webseiten', fremd !== 'rein' && eigen === 'rein', fremd);
  b.ws.close(); await wait(200); ok('Abmeldung kommt an', a.of('bye').some(m => m.id === b.id));
  for (const q of [a, c, d, p1, p2, old]) q.ws.close(); await wait(300); ok('leere Raeume verschwinden', (await health()).rooms <= 1, JSON.stringify(await health()));
} catch (e) { bad++; console.log('FEHLER', e); }
console.log(`ERGEBNIS Online-Server: ${n - bad} von ${n}`); srv.kill(); process.exit(bad ? 1 : 0);
