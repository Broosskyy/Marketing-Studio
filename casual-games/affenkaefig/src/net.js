import { LOOKS, makeApe, sign } from './kit.js';
import { makeCar, TYPES } from './cars.js';
import { alt } from './geo.js';

// Online: gemeinsam durch Mendig. Adresse kommt aus <meta name="game-server"> oder ?server=wss://...
const url = () => new URLSearchParams(location.search).get('server') || document.querySelector('meta[name="game-server"]')?.content || '';
let ws, api, sendT = 0, id = null, tries = 0, timer;
export const net = {
  ghosts: new Map(), get available() { return !!url(); }, get online() { return ws?.readyState === 1; }, get id() { return id; },
  join(a) {
    api = a; const u = url(); if (!u) { a.app.ui.toast('Der Online-Server ist noch nicht geschaltet', 3000); return; } clearTimeout(timer);
    try { ws = new WebSocket(u); } catch { a.app.ui.toast('Keine Verbindung zum Server', 2500); return; } const me = ws;
    ws.onopen = () => { tries = 0; ws.send(JSON.stringify({ t: 'hi', look: a.app.save.look })); }; ws.onmessage = e => { if (ws === me) this.read(e.data); };
    ws.onclose = () => { if (ws !== me) return; this.clear(); id = null; if (api && tries++ < 5) { api.app.ui.toast('Verbindung verloren, neuer Versuch …', 1800); timer = setTimeout(() => api && this.join(api), 1500 * tries); } };
  },
  leave() { clearTimeout(timer); const s = ws; ws = null; if (s) s.close(); this.clear(); api = null; id = null; tries = 0; },
  clear() { this.ghosts.forEach(g => { api?.scene.remove(g.o); if (g.car) api?.scene.remove(g.car.g); }); this.ghosts.clear(); },
  read(d) {
    let m; try { m = JSON.parse(d); } catch { return; } if (m.t === 'you') { id = m.id; api.app.ui.toast(`Online als ${m.name}`, 2500); } else if (m.t === 'full') { api.app.ui.toast('Der Server ist gerade voll', 2500); tries = 9; }
    else if (m.t === 'bye') { const g = this.ghosts.get(m.id); if (g) { api.scene.remove(g.o); if (g.car) api.scene.remove(g.car.g); this.ghosts.delete(m.id); } }
    else if (m.t === 's') for (const [i, name, look, x, y, z, a, v, car, emo] of m.p) { if (i === id) continue; let g = this.ghosts.get(i); if (!g) { const o = makeApe(LOOKS.find(l => l.id === look) || LOOKS[0], false, true); o.scale.setScalar(0.82); const s = sign(String(name).slice(0, 20), { w: 2.2, bg: '#17351f', line: false, hdr: 1 }); s.position.y = 3; o.add(s); api.scene.add(o); g = { o, s, x, y, z, a, ph: 0 }; this.ghosts.set(i, g); } Object.assign(g, { tx: x, ty: y, tz: z, ta: a, v, emo }); const ty = Object.keys(TYPES)[car]; if ((g.car?.type || '') !== (ty || '')) { if (g.car) api.scene.remove(g.car.g); g.car = ty ? makeCar(ty, 0.1) : null; if (g.car) api.scene.add(g.car.g); } }
  },
  update(dt, a, beat) {
    if (!api) return; if (this.online && id !== null && (sendT -= dt) <= 0) { sendT = 0.1; const m = a.me, c = m.car; ws.send(JSON.stringify({ t: 'p', p: [m.x, m.y, m.z, c ? c.a : m.a, c ? c.v : Math.hypot(m.vx, m.vz), c ? Object.keys(TYPES).indexOf(c.type) : -1, m.emote].map(v => Math.round(v * 100) / 100) })); }
    this.ghosts.forEach(g => { const k = Math.min(1, dt * 9); if (Math.hypot(g.tx - g.x, g.tz - g.z) > 60) { g.x = g.tx; g.z = g.tz; } g.x += (g.tx - g.x) * k; g.y += (g.ty - g.y) * k; g.z += (g.tz - g.z) * k; g.a += Math.atan2(Math.sin(g.ta - g.a), Math.cos(g.ta - g.a)) * k; const u = g.o.userData; g.o.position.set(g.x, alt(g.x, g.z, g.y), g.z); g.o.rotation.y = g.a; g.s.rotation.y = a.look.a + Math.PI - g.a; if (g.car) { Object.assign(g.car, { x: g.x, y: g.y, z: g.z, a: g.a, v: g.v }); g.car.sync(dt); u.sit(); g.o.position.y += 0.6; } else if (g.emo >= 0) u.dance(beat, g.emo); else if (g.y > 0.1) u.air(); else { g.ph += dt * g.v * 1.75; u.run(g.ph, Math.min(1, g.v / 7)); } });
  },
};
