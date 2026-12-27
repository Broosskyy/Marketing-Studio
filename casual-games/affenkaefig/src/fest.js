import * as T from 'three';
import { C, E, M, sky, dust, mesh, box, cube, cyl, tent, speaker, trussParts, crowd, bulbs, festoon, beam, screen, flame, shards, makeApe, rnd, LOOKS, beatK } from './kit.js';
import { music } from './audio.js';

// Kleine Wirtschaftssimulation. Reine Rechenregeln, damit sie testbar bleiben.
export const BUILD = {
  stage: { n: 'Techno-Stage', cost: 200, d: 'Zieht 180 Gäste an', pull: 180 },
  tent: { n: 'Zirkuszelt', cost: 450, d: 'Zieht 380 Gäste an', pull: 380 },
  bar: { n: 'Bananen-Bar', cost: 120, d: 'Versorgt 350 Gäste', food: 350 },
  wc: { n: 'Toiletten', cost: 80, d: 'Reicht für 400 Gäste', wc: 400 },
  camp: { n: 'Campingplatz', cost: 160, d: 'Platz für 450 Gäste', camp: 450 },
};
export const DJS = [
  { n: 'DJ Kong Kick', cost: 300, f: 0.15 }, { n: 'Banana Bassline', cost: 900, f: 0.25 },
  { n: 'Gorilla 909', cost: 2500, f: 0.4 }, { n: 'Silberrücken Live', cost: 7000, f: 0.7 },
];
export const GOALS = [250, 1000, 2500, 5000, 9000];
export const MAXLVL = 5;
export const newFest = () => ({ money: 500, slots: Array(9).fill(null), djs: 0, guests: 0, goal: 0 });
export const price = (k, lvl) => Math.round(BUILD[k].cost * 1.75 ** lvl / 10) * 10;
export function calc(f) {
  const s = { pull: 40, food: 80, wc: 80, camp: 80 };
  for (const x of f.slots) if (x) for (const k in s) s[k] += (BUILD[x.k][k] || 0) * x.l * (1 + (x.l - 1) * 0.15);
  s.pull *= 1 + DJS.slice(0, f.djs).reduce((a, d) => a + d.f, 0);
  const n = Math.max(1, f.guests), cov = k => Math.min(1, s[k] / n);
  s.cov = { food: cov('food'), wc: cov('wc'), camp: cov('camp') };
  s.mood = (s.cov.food + s.cov.wc + s.cov.camp) / 3 * 0.5 + Math.min(s.cov.food, s.cov.wc, s.cov.camp) * 0.5;
  s.target = s.pull * (s.mood < 0.98 ? 0.35 + s.mood * 0.65 : 1);
  s.income = f.guests * s.mood * 0.045;
  return s;
}
export function tick(f, dt) { const s = calc(f); f.guests += (s.target - f.guests) * Math.min(1, dt * 0.12); f.money += s.income * dt; return s; }

export function makeFest(app) {
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(45, 1, 0.1, 160); const light = sky(scene, { fog: [70, 170], sunI: 3, ambI: 1.4, d: [-16, 26, 14] }); light.size(24);
  scene.add(mesh([cube(160, 0.1, 160, M(0x33291e, 0.95), 0, -0.1, 0), cube(31, 0.1, 31, M(0x4d3e2e, 0.95), 0, -0.04, 0), ...[-5, 5].flatMap(q => [cube(1.8, 0.04, 31, M(0x7d6a55, 0.9), q, 0.02, 0), cube(31, 0.042, 1.8, M(0x7d6a55, 0.9), 0, 0.021, q)])], undefined, false), dust());
  const lamps = []; for (const s of [-15, -5, 5, 15]) lamps.push(...festoon([s, 4.6, -15], [s, 4.6, 0], 12, 1.2), ...festoon([s, 4.6, 0], [s, 4.6, 15], 12, 1.2)); scene.add(bulbs(lamps, 0.75), mesh([-15, -5, 5, 15].flatMap(x => [-15, 0, 15].map(z => cyl(0.07, 0.1, 4.7, 6, C.steel, x, 2.35, z)))));
  const fence = []; for (let i = 0; i < 21; i++) for (const [a, b] of [[-15.5 + i * 1.55, -15.5], [-15.5 + i * 1.55, 15.5], [-15.5, -15.5 + i * 1.55], [15.5, -15.5 + i * 1.55]]) if (!(b === 15.5 && Math.abs(a) < 3)) fence.push(box(0.12, 1.2, 0.12, C.steel, a, 0.6, b)); scene.add(mesh(fence));
  const at = i => [(i % 3 - 1) * 10, (Math.floor(i / 3) - 1) * 10];
  const pads = Array.from({ length: 9 }, (_, i) => { const [x, z] = at(i), m = new T.Mesh(new T.PlaneGeometry(7.4, 7.4).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ color: new T.Color(C.banana).multiplyScalar(1.4), transparent: true, opacity: 0.2, depthWrite: false })); m.position.set(x, 0.05, z); m.userData.i = i; scene.add(m); return m; });
  const plus = pads.map(p => { const m = mesh([cube(1.6, 0.1, 0.35, { c: C.banana, s: [0.4, 0, -4] }), cube(0.35, 0.1, 1.6, { c: C.banana, s: [0.4, 0, -4] })]); m.position.copy(p.position); m.position.y = 0.3; scene.add(m); return m; });
  const fx = shards(scene, 120), spots = [];
  while (spots.length < 420) { const h = Math.random() < 0.5, l = (Math.random() < 0.5 ? -5 : 5) + rnd(-1.3, 1.3), m = rnd(-15, 15); spots.push(h ? [l, m, rnd(0, 6)] : [m, l, rnd(0, 6)]); }
  const people = crowd(spots); people.count = 0; scene.add(people);
  const models = {
    stage(g, l) { g.add(mesh([box(6, 0.8, 3.4, C.dark, 0, 0.4, -1), box(2, 0.9, 0.7, C.red, 0, 1.2, -0.6), ...trussParts(4, -2.9, 2.6, 0.4, true), ...trussParts(4, 2.9, 2.6, 0.4, true), ...trussParts(6, 0, 4.6, 0.4), cube(6, 0.07, 0.07, { c: C.red, s: [0.4, 0, -7] }, 0, 0.78, 0.72)])); const sc = screen(4.8, 2.6, l); sc.position.set(0, 2.9, -2.2); g.add(sc); const fl = l > 2 ? [-2.7, 2.7].map(x => { const q = flame(3.5); q.position.set(x, 0.8, 0.5); g.add(q); return q; }) : []; const d = makeApe(LOOKS[1]); d.position.set(0, 0.8, -1.4); g.add(d); for (const x of [-2.3, 2.3]) { const s = speaker(1, 1.2 + l * 0.4, 0.8); s.position.set(x, 0.8, 0); g.add(s); } const b = [-2, 2].map((x, i) => { const q = beam(i ? C.red : C.banana); q.scale.setScalar(0.5); q.position.set(x, 4.6, 0.4); g.add(q); return q; }); return t => { d.userData.dance(t); b.forEach((q, i) => { q.rotation.set(0.5, 0, Math.sin(t * 0.6 + i * 2) * 0.6); q.material.uniforms.a.value = 0.2 + beatK(t) * 0.6; }); fl.forEach(q => q.userData.fire(t % 16 < 2 ? Math.sin(t % 16 / 2 * Math.PI) : 0)); }; },
    tent(g, l) { const t = tent(2.6 + l * 0.12, 1.9 + l * 0.12); g.add(t); return b => { t.scale.y = 1 + beatK(b) * 0.03; }; },
    bar(g, l) { g.add(mesh([box(4.6, 1.1, 1.2, C.banana, 0, 0.55, 0.6), box(4.8, 0.12, 1.5, C.wood, 0, 1.15, 0.6), box(4.6, 2.6, 0.2, 0x7d4f2a, 0, 1.3, -1), cube(4.2, 0.12, 0.12, E(0xffc060, 4), 0, 2.3, -0.85), ...Array.from({ length: 6 }, (_, i) => box(0.8, 0.12, 3, i % 2 ? C.white : C.banana, -2 + i * 0.8, 2.75, 0.2, 0.18)), ...Array.from({ length: l * 2 }, (_, i) => cyl(0.12, 0.09, 0.35, 8, C.white, -1.9 + i * 0.42, 1.38, 0.8))])); },
    wc(g, l) { g.add(mesh(Array.from({ length: l + 1 }, (_, i) => [box(0.9, 2.1, 1, C.blue, -l * 0.52 + i * 1.04, 1.05, 0), box(0.66, 1.7, 0.05, 0x5fa0ee, -l * 0.52 + i * 1.04, 0.95, 0.52), cube(0.5, 0.08, 0.05, E(C.white, 4), -l * 0.52 + i * 1.04, 1.95, 0.55), box(0.98, 0.12, 1.08, C.white, -l * 0.52 + i * 1.04, 2.15, 0)]).flat())); },
    camp(g, l) { const p = []; for (let i = 0; i < 2 + l * 2; i++) p.push(part3(i)); g.add(mesh(p)); },
  };
  const part3 = i => cyl(0.05, 1.05, 1.2, 4, [C.red, C.teal, C.banana, C.blue, C.white][i % 5], -2.3 + i % 4 * 1.55, 0.6, -2 + Math.floor(i / 4) * 1.9, 0, 0.78);
  let f, built = [], sel = null, uiT = 0, ray = new T.Raycaster(), spin = 0;
  const show = i => {
    if (built[i]) { scene.remove(built[i].g); built[i] = null; } const s = f.slots[i]; plus[i].visible = !s; if (!s) return;
    const g = new T.Group(), [x, z] = at(i); g.position.set(x, 0, z); const t = models[s.k](g, s.l); scene.add(g); built[i] = { g, t, pop: 1 };
  };
  const g = {
    scene, cam, pads, get state() { return f; },
    enter() { light.use(); f = app.save.fest ||= newFest(); for (let i = 0; i < 9; i++) show(i); sel = null; music.bpm = 132; music.setMode('fest'); app.ui.hud('fest'); g.panel(); if (f.slots.every(s => !s)) app.ui.toast('Tippe auf ein Feld und bau deine erste Stage', 3500); },
    swipe() {}, action() {},
    tap(nx, ny) { ray.setFromCamera(new T.Vector2(nx, ny), cam); const h = ray.intersectObjects(pads)[0]; sel = h ? h.object.userData.i : null; g.panel(); },
    build(k) { const c = price(k, 0); if (sel === null || f.slots[sel] || f.money < c) return; f.money -= c; f.slots[sel] = { k, l: 1 }; g.done(); },
    upgrade() { const s = f.slots[sel]; if (!s || s.l >= MAXLVL) return; const c = price(s.k, s.l); if (f.money < c) return; f.money -= c; s.l++; g.done(); },
    remove() { const s = f.slots[sel]; if (!s) return; f.money += Math.round(price(s.k, 0) * 0.5); f.slots[sel] = null; g.done(); },
    dj() { const d = DJS[f.djs]; if (!d || f.money < d.cost) return; f.money -= d.cost; f.djs++; music.sfx('drop'); app.ui.toast(`${d.n} ist gebucht!`); app.persist(); g.panel(); },
    done() { show(sel); music.sfx('build'); fx.burst(pads[sel].position, [C.banana, C.white, C.red], 24, 5); app.persist(); g.panel(); },
    panel() {
      const s = sel === null ? null : f.slots[sel]; let v;
      if (sel === null) { const d = DJS[f.djs]; v = { title: 'Dein Festival', text: 'Tippe auf ein Feld, um zu bauen oder auszubauen.', items: d ? [{ id: 'dj', n: `${d.n} buchen`, d: `+${Math.round(d.f * 100)} % Anziehung`, cost: d.cost }] : [] }; }
      else if (!s) v = { title: 'Was soll hier hin?', close: true, items: Object.entries(BUILD).map(([k, b]) => ({ id: 'build:' + k, n: b.n, d: b.d, cost: price(k, 0) })) };
      else v = { title: `${BUILD[s.k].n} · Stufe ${s.l}`, close: true, items: [...(s.l < MAXLVL ? [{ id: 'up', n: 'Ausbauen', d: `auf Stufe ${s.l + 1}`, cost: price(s.k, s.l) }] : []), { id: 'del', n: 'Abreißen', d: `${Math.round(price(s.k, 0) * 0.5)} € zurück`, cost: 0 }] };
      app.ui.panel(v, f.money, id => { if (id === 'close') { sel = null; g.panel(); } else if (id === 'dj') g.dj(); else if (id === 'up') g.upgrade(); else if (id === 'del') g.remove(); else g.build(id.slice(6)); });
    },
    update(dt) {
      const b = music.beat, s = tick(f, dt); built.forEach(x => { if (!x) return; x.t?.(b); x.pop = Math.max(0, x.pop - dt * 3); x.g.scale.setScalar(1 + Math.sin(x.pop * Math.PI) * 0.18); });
      pads.forEach((p, i) => { p.material.opacity = i === sel ? 0.65 : f.slots[i] ? 0.06 : 0.16 + beatK(b) * 0.14; }); people.count = Math.min(420, Math.floor(f.guests / 9000 * 380 + Math.min(40, f.guests / 5))); fx.update(dt); app.fx(0, 0);
      if (f.goal < GOALS.length && f.guests >= GOALS[f.goal]) { const c = 50 * (f.goal + 1); app.earn(c); app.ui.toast(`Ziel geschafft: ${GOALS[f.goal].toLocaleString('de-DE')} Gäste! +${c} Bananen`, 3000); music.sfx('beat'); f.goal++; app.persist(); }
      uiT -= dt; if (uiT <= 0) { uiT = 0.25; app.ui.afford(f.money); const low = Object.entries(s.cov).sort((a, z) => a[1] - z[1])[0], names = { food: 'Es fehlen Bars', wc: 'Zu wenig Toiletten', camp: 'Camping ist voll' };
        app.ui.stats([['Kasse', Math.floor(f.money).toLocaleString('de-DE') + ' €'], ['Gäste', Math.floor(f.guests).toLocaleString('de-DE')], ['Stimmung', Math.round(s.mood * 100) + ' %']]);
        app.ui.hint(low[1] < 0.97 ? names[low[0]] : f.goal < GOALS.length ? `Nächstes Ziel: ${GOALS[f.goal].toLocaleString('de-DE')} Gäste` : 'Alle Ziele geschafft – Legende!'); }
      spin += dt; const tall = cam.aspect < 0.8, d = tall ? 62 : 38; cam.position.set(Math.sin(spin * 0.08) * 3, d * 0.68, d * 0.74); cam.lookAt(0, 0, tall ? 8 : 4);
    },
  };
  return g;
}
