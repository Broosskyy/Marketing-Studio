import * as T from 'three';
import { C, sky, ground, dust, confetti, makeApe, bananaGeo, bananaMat, rnd, beam, shards, beatK, ferris } from './kit.js';
import { WORLDS, defaultOb } from './worlds.js';
import { music, PHRASE } from './audio.js';

// Strecke wird in SCHLAEGEN gemessen: jede Hindernisreihe trifft genau auf einen Beat.
export const UNIT = 8, LANE = 2.5, JUMP = 1.5, SLIDE = 1.35;
const HIT = 0.17; // Toleranz fuer "Im Takt" in Schlaegen
export const SUPER = 16; // Schlaege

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
export const rowGap = beat => beat < PHRASE ? 4 : beat < PHRASE * 4 ? 3 : 2;

export function makeRunner(app) {
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(62, 1, 0.1, 170), light = sky(scene, WORLDS[0].sky);
  const floor = ground('road'); scene.add(floor); const motes = dust(), rain = dust(0x8fd8ff, 500, true); scene.add(motes, rain);
  const fx = shards(scene, 200), conf = confetti(scene), glowL = new T.PointLight(0xffffff, 0, 34, 1.7), glowR = glowL.clone(); scene.add(glowL, glowR);
  const wheel = ferris(12); wheel.rotation.y = 0.5; scene.add(wheel);
  // Kulisse: fuenf Abschnitte je Welt, zwei Varianten, erst beim ersten Betreten gebaut
  const SEG = 32, NSEG = 5, sets = {}, segsOf = i => sets[i] ||= (() => { const v = [WORLDS[i].seg(0), WORLDS[i].seg(1)]; return Array.from({ length: NSEG }, (_, j) => { const g = j < 2 ? v[j] : v[j % 2].clone(); g.userData = { i: j }; g.visible = false; scene.add(g); return g; }); })();
  let segs = [];
  const beams = [-7, -4, 4, 7].map((x, i) => { const b = beam(i % 2 ? C.red : C.banana); b.position.set(x, 0, 0); scene.add(b); return b; });

  const pool = {}, live = [], builders = {}, take = k => { const id = world + k, o = (pool[id] ||= []).pop() || (builders[world] ||= defaultOb(WORLDS[world]))[k](); o.userData.id = id; o.traverse(c => { c.castShadow = true; }); scene.add(o); return o; }, give = o => { scene.remove(o); pool[o.userData.id].push(o); };
  const MAXB = 90, bm = new T.InstancedMesh(bananaGeo(), bananaMat, MAXB); bm.frustumCulled = false; scene.add(bm);
  let bans = [];
  const o3 = new T.Object3D();

  let energy = 0, superTill = -99, first = 0, roll = 0, phase = 0, ape, lane, x, act, actAt, next, prevSafe, rows, score, coins, combo, best, lives, safeUntil, world, over, flash, shake, y;
  const g = {
    scene, cam,
    get state() { return { lane, act, rows, score, lives, coins, combo, over, beat: music.beat }; },
    enter() {
      if (ape) scene.remove(ape); ape = makeApe(app.look(), true); ape.rotation.y = Math.PI; scene.add(ape);
      live.forEach(l => give(l.o)); live.length = 0;
      lane = 1; x = 0; y = 0; act = null; actAt = 0; next = 8; prevSafe = 1; rows = []; score = coins = combo = best = 0; lives = 3; safeUntil = 0; world = -1; over = false; flash = shake = roll = phase = 0; energy = 0; superTill = -99; first = app.startWorld || 0; bans = []; app.ui.energy(0);
      music.restart('run', 132); app.ui.hud('runner'); app.ui.toast('Wischen: links, rechts, hoch, runter – im Takt!', 3500);
      g.setWorld(first);
    },
    setWorld(i) {
      i %= WORLDS.length; if (i === world) return; const w = WORLDS[i]; if (world >= 0) { app.ui.toast('DROP! ' + w.n, 1800, true); music.sfx('drop'); flash = 1; shake = 0.5; conf.burst(0, 5, -music.beat * UNIT - 14, 9); }
      segs.forEach(q => { q.visible = false; }); world = i; segs = segsOf(i); segs.forEach(q => { q.visible = true; });
      light.d = [-9, 20, 13]; light.set(w.sky); const u = floor.userData.u; u.uA.value.set(w.ground[0]); u.uB.value.set(w.ground[1]); u.uR.value.set(w.ground[2]); u.uW.value = w.ground[3]; scene.userData.mirror = w.mirror;
      rain.visible = !!w.rain; wheel.visible = w.id === 'fest'; motes.material.uniforms.c.value.set(w.b); glowL.color.set(w.a); glowR.color.set(w.b);
      beams.forEach((b, j) => { b.visible = !['block', 'dust', 'circus'].includes(w.id); b.material.uniforms.c.value.set(j % 2 ? w.a : w.b); });
    },
    charge(v) { if (music.beat < superTill) return; const was = energy; energy = Math.min(1, energy + v); if (was < 1 && energy === 1) { music.sfx('beat'); app.ui.toast('SUPER bereit!', 1500); } app.ui.energy(energy); },
    super() { if (over || energy < 1) return; superTill = music.beat + SUPER; energy = 0; ape.userData.superOn(true); music.sfx('super'); flash = 0.7; shake = 0.6; app.ui.toast('SUPER-AFFE!', 1500, true); },
    spawn(b) {
      while (next < b + 11) {
        const f = next % PHRASE, z = -next * UNIT;
        if (f >= PHRASE - 9) { // Break vor dem Drop: nur Bananen
          const c = Math.floor(rnd(0, 3)); for (let i = 0; i < 16; i++) bans.push({ x: (Math.round(Math.sin(i / 16 * Math.PI * 2) + c - 0.01) % 3 + 3) % 3 * LANE - LANE, y: 0.9, z: z - i * UNIT / 2 });
          next = Math.floor(next / PHRASE) * PHRASE + PHRASE + 2; prevSafe = 1; continue;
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
      if (music.offBeat() < HIT) { combo++; best = Math.max(best, combo); score += 25 * g.mult(); g.charge(0.09); app.ui.pop('Im Takt!', combo); } else { combo = Math.max(0, combo - 2); }
    },
    action() { g.swipe('up'); },
    mult() { return Math.min(5, 1 + Math.floor(combo / 4)); },
    update(dt) {
      if (over) { ape.userData.dance(music.beat); conf.update(dt); fx.update(dt); return; }
      const b = music.beat, k = beatK(b), pz = -b * UNIT;
      music.bpm = Math.min(168, 132 + Math.max(0, b) / PHRASE * 4.5);
      g.setWorld(first + Math.max(0, Math.floor(b / PHRASE))); if (b % PHRASE > PHRASE - 7) segsOf((world + 1) % WORLDS.length);
      const sup = b < superTill; if (!sup && superTill > -50) { superTill = -99; ape.userData.superOn(false); safeUntil = b + 2; } if (sup) app.ui.energy((superTill - b) / SUPER); g.spawn(b);
      x += ((lane - 1) * LANE - x) * Math.min(1, dt * 16);
      const p = b - actAt; y = 0;
      if (act === 'jump') { const q = p / JUMP; if (q >= 1) act = null; else y = 4 * q * (1 - q) * 2.3; }
      if (act === 'slide' && p >= SLIDE) act = null;
      const u = ape.userData;
      ape.position.set(x, 0, pz); ape.rotation.z = (x - (lane - 1) * LANE) * 0.12;
      if (act === 'jump') { u.air(); u.setY(y); } else if (act === 'slide') { u.run(0, 0); u.body.rotation.x = -1.2; u.setY(0.25); } else { u.run(b * Math.PI); u.setY(u.body.position.y); }
      ape.visible = sup || b > safeUntil || Math.floor(b * 8) % 2 === 0;
      score += dt * 12 * g.mult();

      for (let i = live.length - 1; i >= 0; i--) {
        const l = live[i], dz = l.o.position.z - pz;
        if (dz > 9) { give(l.o); live.splice(i, 1); continue; }
        if (l.done || Math.abs(dz) > 0.8 || Math.abs((l.l - 1) * LANE - x) > 1.35 || (b < safeUntil && !sup)) continue;
        if (sup) { l.done = true; score += 50; fx.burst(l.o.position, [WORLDS[world].a, WORLDS[world].b, C.white], 20, 10); l.o.position.y = -30; music.sfx('smash'); shake = 0.35; continue; }
        if (l.k === 'low' ? y < 0.75 : l.k === 'high' ? act !== 'slide' : true) {
          l.done = true; lives--; combo = 0; safeUntil = b + 3; shake = 0.6; music.sfx('hurt'); navigator.vibrate?.(80);
          fx.burst(l.o.position, l.k === 'low' ? [C.wood, C.banana] : l.k === 'high' ? [C.red, C.white] : [C.dark, C.steel], 22, 6); l.o.position.y = -20;
          if (lives <= 0) { over = true; ape.visible = true; app.finish('runner', { score: Math.floor(score), coins, info: `Längste Takt-Serie: ${best} · ${WORLDS[world].n} erreicht` }); return; }
        }
      }
      while (rows.length && rows[0].beat < b - 1) rows.shift();
      let n = 0;
      bans = bans.filter(q => {
        if (q.z > pz + 6) return false;
        if (Math.abs(q.z - pz) < 0.9 && Math.abs(q.x - x) < 1.1 && Math.abs(q.y - (y + 0.9)) < 1.4) { coins++; score += 5 * g.mult(); g.charge(0.012); music.sfx('coin'); return false; }
        if (n < MAXB) { o3.position.set(q.x, q.y + k * 0.12, q.z); o3.rotation.y = b * 1.6 + q.z; o3.updateMatrix(); bm.setMatrixAt(n++, o3.matrix); }
        return true;
      });
      bm.count = n; bm.instanceMatrix.needsUpdate = true;

      const len = SEG * NSEG; segs.forEach(q => { let z = -q.userData.i * SEG; z += Math.ceil((pz + 24 - len - z) / len) * len; q.position.z = z; });
      beams.forEach((m, i) => { m.position.z = pz - 60; m.rotation.set(0.25, 0, Math.sin(b * 0.4 + i * 1.7) * 0.6); m.material.uniforms.a.value = 0.2 + k * 0.6; });
      floor.position.z = pz - 60; wheel.position.set(34, 0, pz - 70); wheel.userData.tick(); light.follow(x * 0.3, pz - 8); glowL.position.set(-5, 5, pz - 9); glowR.position.set(5, 5, pz - 9); glowL.intensity = 40 + k * 170; glowR.intensity = 30 + (1 - k) * 80; fx.update(dt); conf.update(dt);
      flash = Math.max(0, flash - dt * 1.6); shake = Math.max(0, shake - dt * 1.5); app.fx(flash, shake + (sup ? 0.4 : 0) + k * 0.05);
      const tall = cam.aspect < 0.8, tilt = ((lane - 1) * LANE - x) * -0.03; roll += (tilt - roll) * Math.min(1, dt * 8);
      cam.position.set(x * 0.6 + rnd(-1, 1) * shake * 0.25, (tall ? 4.9 : 3.9) + k * 0.06, pz + (tall ? 8.2 : 6.8)); cam.lookAt(x * 0.5, 1.7, pz - 7); cam.rotateZ(roll);
      const fov = cam.userData.base + (sup ? 12 : 0) + (music.bpm - 132) * 0.2 - k * 0.8; if (Math.abs(fov - cam.fov) > 0.05) { cam.fov += (fov - cam.fov) * Math.min(1, dt * 5); cam.updateProjectionMatrix(); }
      app.ui.stats([['Punkte', Math.floor(score)], ['Bananen', coins], ['Takt', '×' + g.mult()]], lives); app.ui.pulse(b);
    },
  };
  return g;
}
