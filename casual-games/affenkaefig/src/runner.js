import * as T from 'three';
import { C, sky, mesh, box, cyl, trussParts, speaker, tent, crowd, halo, makeApe, bananaGeo, bananaMat, rnd, pick, beam, shards } from './kit.js';
import { music } from './audio.js';

// Strecke wird in SCHLAEGEN gemessen: jede Hindernisreihe trifft genau auf einen Beat.
export const UNIT = 8, LANE = 2.5, JUMP = 1.5, SLIDE = 1.35;
const HIT = 0.17; // Toleranz fuer "Im Takt" in Schlaegen
const WORLDS = [
  { n: 'Festivalgelände', bg: 0x1c1018, floor: 0x40363c, a: C.red, b: C.banana },
  { n: 'Zirkuszelt', bg: 0x3a0c12, floor: 0x7a2024, a: C.white, b: C.banana },
  { n: 'Fabrikhalle', bg: 0x0e1c20, floor: 0x29393c, a: C.teal, b: C.white },
  { n: 'Sonnenaufgang', bg: 0xc4583a, floor: 0x6b4038, a: C.banana, b: C.white },
];

// Naechste Reihe bauen. Es gibt immer eine schaffbare Spur (safe), hoechstens eine Spur weiter.
export function nextRow(beat, prev, rand = Math.random) {
  const lvl = Math.min(1, beat / 256), safe = Math.max(0, Math.min(2, prev + Math.floor(rand() * 3) - 1));
  const kinds = [0, 1, 2].map(l => {
    const r = rand();
    if (l !== safe) return r < 0.42 + lvl * 0.3 ? 'tall' : r < 0.7 ? 'low' : r < 0.88 ? 'high' : null;
    return r < 0.35 + lvl * 0.35 ? (rand() < 0.55 ? 'low' : 'high') : null;
  });
  return { beat, safe, kinds };
}
export const rowGap = beat => beat < 56 ? 4 : beat < 184 ? 3 : 2;

export function makeRunner(app) {
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(62, 1, 0.1, 140), light = sky(scene, WORLDS[0].bg, 34, 88);
  const floor = new T.Mesh(new T.PlaneGeometry(90, 220).rotateX(-Math.PI / 2), new T.MeshLambertMaterial({ color: WORLDS[0].floor })); scene.add(floor);
  const fx = shards(scene, 160);
  // Kulisse in sechs wiederkehrenden Abschnitten
  const SEG = 32, segs = Array.from({ length: 5 }, (_, i) => {
    const g = new T.Group(); g.userData.i = i;
    const p = [box(8.4, 0.03, SEG, 0x241f28, 0, 0.01, 0)];
    for (const x of [-LANE / 2, LANE / 2]) for (let j = 0; j < 4; j++) p.push(box(0.12, 0.02, 3.4, C.white, x, 0.035, -12 + j * 8));
    for (const s of [-1, 1]) { p.push(box(0.14, 0.12, SEG, C.red, s * 4.2, 0.06, 0)); for (let j = 0; j < 8; j++) p.push(cyl(0.05, 0.05, 1.1, 5, C.steel, s * 4.9, 0.55, -14 + j * 4)); p.push(box(0.07, 0.07, SEG, C.steel, s * 4.9, 1.1, 0)); }
    p.push(...trussParts(7, -5.6, 3.5, 0, true), ...trussParts(7, 5.6, 3.5, 0, true), ...trussParts(11.5, 0, 7, 0));
    g.add(mesh(p));
    const cr = []; for (let j = 0; j < 44; j++) { const s = j % 2 ? 1 : -1; cr.push([s * rnd(5.8, 10.5), rnd(-15, 15), -s * Math.PI / 2]); } g.add(crowd(cr));
    for (const s of [-1, 1]) { const o = (i + (s > 0)) % 2 ? tent(5, 3.6) : speaker(4, 6.4, 3); o.position.set(s * 16, 0, 6 * s); if (s && (i + (s > 0)) % 2 === 0) o.rotation.y = -s * 0.8; g.add(o); }
    const h = [-3, 0, 3].map(x => { const q = halo(C.banana, 3.2); q.position.set(x, 6.7, 0.3); g.add(q); return q; });
    g.userData.h = h; scene.add(g); return g;
  });
  const beams = [-7, -4, 4, 7].map((x, i) => { const b = beam(i % 2 ? C.red : C.banana); b.position.set(x, 0, 0); scene.add(b); return b; });

  const make = {
    low: () => mesh([box(2.1, 0.85, 0.8, C.wood, 0, 0.43, 0), box(2.14, 0.14, 0.84, 0x7d4f2a, 0, 0.12, 0), box(2.14, 0.14, 0.84, 0x7d4f2a, 0, 0.76, 0), box(0.5, 0.3, 0.02, C.banana, 0, 0.44, 0.42)]),
    high: () => mesh([box(0.12, 3, 0.12, C.steel, -1.1, 1.5, 0), box(0.12, 3, 0.12, C.steel, 1.1, 1.5, 0), box(2.3, 1.5, 0.3, C.red, 0, 2.15, 0), ...[0, 1, 2, 3].map(i => box(0.28, 1.5, 0.32, C.white, -0.85 + i * 0.57, 2.15, 0))]),
    tall: () => speaker(2, 3.4, 1.2),
  };
  const pool = { low: [], high: [], tall: [] }, live = [];
  const take = k => { const o = pool[k].pop() || make[k](); scene.add(o); return o; };
  const MAXB = 90, bm = new T.InstancedMesh(bananaGeo(), bananaMat, MAXB); bm.frustumCulled = false; scene.add(bm);
  let bans = [];
  const o3 = new T.Object3D();

  let ape, lane, x, act, actAt, next, prevSafe, rows, score, coins, combo, best, lives, safeUntil, world, over, flash, shake, y;
  const g = {
    scene, cam,
    get state() { return { lane, act, rows, score, lives, coins, combo, over, beat: music.beat }; },
    enter() {
      if (ape) scene.remove(ape); ape = makeApe(app.look()); ape.rotation.y = Math.PI; scene.add(ape);
      live.forEach(l => { scene.remove(l.o); pool[l.k].push(l.o); }); live.length = 0;
      lane = 1; x = 0; y = 0; act = null; actAt = 0; next = 8; prevSafe = 1; rows = []; score = coins = combo = best = 0; lives = 3; safeUntil = 0; world = -1; over = false; flash = shake = 0; bans = [];
      music.restart('run', 132); app.ui.hud('runner'); app.ui.toast('Wischen: links, rechts, hoch, runter – im Takt!', 3500);
      g.setWorld(0);
    },
    setWorld(i) {
      if (i === world) return; const w = WORLDS[i % WORLDS.length]; if (world >= 0) { app.ui.toast('DROP! ' + w.n, 1800, true); music.sfx('drop'); flash = 1; shake = 0.5; }
      world = i; scene.background.set(w.bg); scene.fog.color.set(w.bg); floor.material.color.set(w.floor);
      beams.forEach((b, j) => b.material.uniforms.c.value.set(j % 2 ? w.a : w.b)); segs.forEach(s => s.userData.h.forEach((h, j) => h.material.color.set(j === 1 ? w.b : w.a)));
    },
    spawn(b) {
      while (next < b + 11) {
        const f = next % 64, z = -next * UNIT;
        if (f >= 55) { // Break vor dem Drop: nur Bananen
          const c = Math.floor(rnd(0, 3)); for (let i = 0; i < 16; i++) bans.push({ x: (Math.round(Math.sin(i / 16 * Math.PI * 2) + c - 0.01) % 3 + 3) % 3 * LANE - LANE, y: 0.9, z: z - i * UNIT / 2 });
          next = Math.floor(next / 64) * 64 + 66; prevSafe = 1; continue;
        }
        const row = nextRow(next, prevSafe); rows.push(row); prevSafe = row.safe;
        row.kinds.forEach((k, l) => { if (!k) return; const o = take(k); o.position.set((l - 1) * LANE, 0, z); live.push({ o, k, l, beat: next, done: false }); });
        const k = row.kinds[row.safe];
        for (let i = -2; i <= 2; i++) bans.push({ x: (row.safe - 1) * LANE, y: k === 'low' ? 2.2 - Math.abs(i) * 0.35 : k === 'high' ? 0.5 : 0.9, z: z + i * 1.7 });
        next += rowGap(next);
      }
      if (bans.length > MAXB) bans = bans.slice(-MAXB);
    },
    swipe(d) {
      if (over) return;
      const b = music.beat; let did = false;
      if (d === 'left' && lane > 0) { lane--; did = true; }
      if (d === 'right' && lane < 2) { lane++; did = true; }
      if (d === 'up' && act !== 'jump') { act = 'jump'; actAt = b; did = true; music.sfx('jump'); }
      if (d === 'down') { act = 'slide'; actAt = b; did = true; }
      if (!did || b < 0) return;
      if (music.offBeat() < HIT) { combo++; best = Math.max(best, combo); score += 25 * g.mult(); app.ui.pop('Im Takt!', combo); } else { combo = Math.max(0, combo - 2); }
    },
    action() { g.swipe('up'); },
    mult() { return Math.min(5, 1 + Math.floor(combo / 4)); },
    update(dt) {
      if (over) { ape.userData.dance(music.beat); return; }
      const b = music.beat, k = 1 - (b - Math.floor(b)), pz = -b * UNIT;
      music.bpm = Math.min(168, 132 + Math.max(0, b) / 64 * 6);
      g.setWorld(Math.max(0, Math.floor(b / 64))); g.spawn(b);
      x += ((lane - 1) * LANE - x) * Math.min(1, dt * 16);
      const p = b - actAt; y = 0;
      if (act === 'jump') { const q = p / JUMP; if (q >= 1) act = null; else y = 4 * q * (1 - q) * 2.3; }
      if (act === 'slide' && p >= SLIDE) act = null;
      const u = ape.userData;
      ape.position.set(x, 0, pz); ape.rotation.z = (x - (lane - 1) * LANE) * 0.12;
      if (act === 'jump') { u.air(); u.setY(y); } else if (act === 'slide') { u.run(0, 0); u.body.rotation.x = -1.35; u.setY(0.15); } else { u.run(b * Math.PI); u.setY(u.body.position.y); }
      ape.visible = b > safeUntil || Math.floor(b * 8) % 2 === 0;
      score += dt * 12 * g.mult();

      for (let i = live.length - 1; i >= 0; i--) {
        const l = live[i], dz = l.o.position.z - pz;
        if (dz > 9) { scene.remove(l.o); pool[l.k].push(l.o); live.splice(i, 1); continue; }
        if (l.done || Math.abs(dz) > 0.8 || Math.abs((l.l - 1) * LANE - x) > 1.35 || b < safeUntil) continue;
        if (l.k === 'low' ? y < 0.75 : l.k === 'high' ? act !== 'slide' : true) {
          l.done = true; lives--; combo = 0; safeUntil = b + 3; shake = 0.6; music.sfx('hurt'); navigator.vibrate?.(80);
          fx.burst(l.o.position, l.k === 'low' ? [C.wood, C.banana] : l.k === 'high' ? [C.red, C.white] : [C.dark, C.steel], 22, 6); l.o.position.y = -20;
          if (lives <= 0) { over = true; ape.visible = true; app.finish('runner', { score: Math.floor(score), coins, info: `Längste Takt-Serie: ${best} · ${WORLDS[world % 4].n} erreicht` }); return; }
        }
      }
      while (rows.length && rows[0].beat < b - 1) rows.shift();
      let n = 0;
      bans = bans.filter(q => {
        if (q.z > pz + 6) return false;
        if (Math.abs(q.z - pz) < 0.9 && Math.abs(q.x - x) < 1.1 && Math.abs(q.y - (y + 0.9)) < 1.4) { coins++; score += 5 * g.mult(); music.sfx('coin'); return false; }
        if (n < MAXB) { o3.position.set(q.x, q.y + k * 0.12, q.z); o3.rotation.y = b * 1.6 + q.z; o3.updateMatrix(); bm.setMatrixAt(n++, o3.matrix); }
        return true;
      });
      bm.count = n; bm.instanceMatrix.needsUpdate = true;

      segs.forEach(s => { const len = SEG * segs.length; let z = -s.userData.i * SEG; z -= Math.floor((z - pz + len - 24) / len) * len - 0; while (z > pz + 24) z -= len; while (z < pz + 24 - len) z += len; s.position.z = z; s.userData.h.forEach(h => { h.material.opacity = 0.2 + k * 0.75; }); });
      beams.forEach((m, i) => { m.position.z = pz - 46; m.rotation.set(0.25, 0, Math.sin(b * 0.4 + i * 1.7) * 0.6); m.material.uniforms.a.value = 0.15 + k * 0.4; });
      floor.position.z = pz - 60; light.key.intensity = 2 + k * 0.7; fx.update(dt);
      flash = Math.max(0, flash - dt * 1.6); shake = Math.max(0, shake - dt * 1.5); app.ui.flash(flash);
      const tall = cam.aspect < 0.8;
      cam.position.set(x * 0.6 + rnd(-1, 1) * shake * 0.3, (tall ? 5.2 : 4.2) + k * 0.06, pz + (tall ? 8.6 : 7)); cam.lookAt(x * 0.5, 1.5, pz - 7);
      app.ui.stats([['Punkte', Math.floor(score)], ['Bananen', coins], ['Takt', '×' + g.mult()]], lives); app.ui.pulse(b);
    },
  };
  return g;
}
