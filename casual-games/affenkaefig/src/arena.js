import * as T from 'three';
import { C, sky, mesh, box, cyl, ball, cage, speaker, crowd, makeApe, rnd, pick, beam, shards, shadow } from './kit.js';
import { music } from './audio.js';

const R = 15;
export function makeArena(app) {
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(55, 1, 0.1, 120); sky(scene, 0x2a0b10, 32, 75);
  const ring = [cyl(R + 1, R + 1, 0.1, 48, 0xb9804a, 0, -0.05, 0), cyl(R * 0.62, R * 0.62, 0.02, 48, C.red, 0, 0.015, 0), cyl(R * 0.58, R * 0.58, 0.02, 48, 0xb9804a, 0, 0.025, 0), cyl(2.6, 2.6, 0.02, 5, C.banana, 0, 0.035, 0), cyl(60, 60, 0.1, 24, 0x3a1518, 0, -0.12, 0)];
  scene.add(mesh(ring));
  const bars = mesh(cage(R + 1, 7, 60), new T.MeshLambertMaterial({ vertexColors: true, transparent: true, opacity: 0.55, depthWrite: false })); scene.add(bars);
  const cr = []; for (let i = 0; i < 230; i++) { const a = rnd(0, Math.PI * 2), r = rnd(R + 2.6, R + 9); cr.push([Math.cos(a) * r, Math.sin(a) * r, Math.atan2(-Math.cos(a), -Math.sin(a))]); } scene.add(crowd(cr));
  const beams = [0, 1, 2, 3, 4, 5].map(i => { const b = beam(i % 2 ? C.red : C.banana), a = i / 6 * Math.PI * 2; b.position.set(Math.cos(a) * 24, 0, Math.sin(a) * 24); scene.add(b); return b; });
  const fx = shards(scene, 320);
  const wave = new T.Mesh(new T.RingGeometry(0.86, 1, 40).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ color: C.banana, transparent: true, depthWrite: false, side: T.DoubleSide })); wave.position.y = 0.1; scene.add(wave);

  const TYPES = [
    { hp: 1, pts: 10, r: 0.8, col: [C.wood, 0x7d4f2a], m: () => mesh([box(1.3, 1.3, 1.3, C.wood, 0, 0.65, 0), box(1.34, 0.16, 1.34, 0x7d4f2a, 0, 0.12, 0), box(1.34, 0.16, 1.34, 0x7d4f2a, 0, 1.18, 0)]) },
    { hp: 1, pts: 15, r: 0.7, col: [C.banana, C.white], m: () => mesh([cyl(0.55, 0.55, 1.5, 14, C.banana, 0, 0.75, 0), cyl(0.58, 0.58, 0.1, 14, C.steel, 0, 0.35, 0), cyl(0.58, 0.58, 0.1, 14, C.steel, 0, 1.15, 0)]) },
    { hp: 2, pts: 40, r: 1.1, col: [C.dark, 0x4b4650, C.red], m: () => speaker(1.8, 2.8, 1.4) },
    { hp: 2, pts: 50, r: 1, col: [C.blue, C.white], m: () => mesh([box(1.4, 2.5, 1.4, C.blue, 0, 1.25, 0), box(1.5, 0.16, 1.5, C.white, 0, 2.55, 0), box(1, 2, 0.06, 0x5fa0ee, 0, 1.15, 0.72), box(0.12, 0.12, 0.1, C.dark, 0.36, 1.2, 0.77)]) },
    { hp: 1, pts: 80, r: 0.8, col: [C.white, C.steel, C.teal], m: () => mesh([cyl(0.08, 0.3, 1, 8, C.steel, 0, 0.5, 0), part12()]) },
  ];
  function part12() { return ball(0.72, 0xd8e6ea, 0, 1.6, 0); }
  const guardLook = { fur: 0x2c2a33, shades: 0x000000, vest: C.banana };
  let ape, pos, v, dir, phase, things, guards, time, score, combo, comboT, cd, hop, hopBeat, stun, shake, over, smashed;
  const free = (r, far = 0) => { for (let i = 0; i < 60; i++) { const a = rnd(0, 6.283), d = Math.sqrt(Math.random()) * (R - 1.5), x = Math.cos(a) * d, z = Math.sin(a) * d; if (Math.hypot(x - pos.x, z - pos.z) > 2.5 + far && things.every(t => Math.hypot(x - t.o.position.x, z - t.o.position.z) > r + t.t.r + 0.4)) return [x, z]; } return null; };
  const spawn = () => { const t = TYPES[pick([0, 0, 0, 1, 1, 2, 2, 3, 4])], f = free(t.r); if (!f) return; const o = t.m(); o.add(shadow(t.r * 3.2)); o.position.set(f[0], 9, f[1]); o.rotation.y = rnd(-0.6, 0.6); scene.add(o); things.push({ o, t, hp: t.hp }); };
  const guard = () => { const o = makeApe(guardLook), f = free(1, 6) || [0, -R + 2]; o.scale.setScalar(1.12); o.position.set(f[0], 0, f[1]); scene.add(o); guards.push({ o, out: 0, p: 0 }); };
  const drop = o => { scene.remove(o); o.traverse(c => { if (c.isMesh && !c.userData.keep && c.material.map === undefined) c.geometry.dispose(); }); };

  const g = {
    scene, cam, get state() { return { things, guards, pos, time, score, over }; },
    enter() {
      things?.forEach(t => scene.remove(t.o)); guards?.forEach(t => scene.remove(t.o)); if (ape) scene.remove(ape);
      ape = makeApe(app.look()); ape.scale.setScalar(1.15); scene.add(ape); pos = new T.Vector3(0, 0, 3); v = new T.Vector3(); dir = 0; phase = 0; things = []; guards = [];
      time = 60; score = combo = comboT = cd = hop = stun = shake = smashed = 0; over = false; for (let i = 0; i < 20; i++) spawn(); things.forEach(t => { t.o.position.y = 0; }); guard();
      music.restart('arena', 145); app.ui.hud('arena'); app.ui.toast('Zerleg alles! Auf den Beat schlägst du doppelt.', 3200);
    },
    swipe() {},
    action() { if (over || cd > 0 || stun > 0) return; cd = 0.36; hop = 0.24; hopBeat = music.offBeat() < 0.18; music.sfx('jump'); },
    land() {
      const rad = hopBeat ? 4.4 : 3, dmg = hopBeat ? 2 : 1; let hit = 0; shake = hopBeat ? 0.6 : 0.3;
      wave.userData.t = 0.35; wave.userData.r = rad; wave.position.set(pos.x, 0.1, pos.z); wave.material.color.set(hopBeat ? C.banana : C.white);
      for (let i = things.length - 1; i >= 0; i--) {
        const t = things[i], p = t.o.position; if (Math.hypot(p.x - pos.x, p.z - pos.z) > rad + t.t.r * 0.5 || p.y > 2) continue;
        hit++; t.hp -= dmg; if (t.hp > 0) { t.o.rotation.z = 0.25; fx.burst(p, t.t.col, 6, 4); continue; }
        fx.burst(p, t.t.col, 16, 7); drop(t.o); things.splice(i, 1); combo++; smashed++; comboT = 2.2; score += t.t.pts * Math.min(8, 1 + Math.floor(combo / 5));
      }
      for (const q of guards) if (!q.out && Math.hypot(q.o.position.x - pos.x, q.o.position.z - pos.z) < rad) { q.out = 1; q.vx = (q.o.position.x - pos.x) * 4; q.vz = (q.o.position.z - pos.z) * 4; score += 30; hit++; combo++; comboT = 2.2; }
      if (hit) { music.sfx('smash'); navigator.vibrate?.(30); if (hopBeat) app.ui.pop('Im Takt!', combo); }
    },
    update(dt, inp) {
      const b = music.beat, k = 1 - (b - Math.floor(b));
      beams.forEach((m, i) => { m.rotation.set(Math.sin(b * 0.3 + i) * 0.35, 0, Math.cos(b * 0.35 + i) * 0.35); m.material.uniforms.a.value = 0.1 + k * 0.3; });
      fx.update(dt); if (over) { ape.userData.dance(b); return; }
      time -= dt; cd -= dt; stun -= dt; comboT -= dt; if (comboT <= 0) combo = 0;
      const sp0 = stun > 0 ? 0 : 9.5;
      v.x += (inp.x * sp0 - v.x) * Math.min(1, dt * 11); v.z += (inp.y * sp0 - v.z) * Math.min(1, dt * 11); pos.addScaledVector(v, dt);
      for (const t of things) { const p = t.o.position; p.y = Math.max(0, p.y - dt * 16); t.o.rotation.z *= 0.85; if (p.y > 2) continue; const dx = pos.x - p.x, dz = pos.z - p.z, d = Math.hypot(dx, dz) || 1, m = t.t.r + 0.5; if (d < m) { pos.x = p.x + dx / d * m; pos.z = p.z + dz / d * m; } }
      const d = Math.hypot(pos.x, pos.z); if (d > R - 0.6) { pos.x *= (R - 0.6) / d; pos.z *= (R - 0.6) / d; }
      const sp = Math.hypot(v.x, v.z), u = ape.userData; if (sp > 0.6) { let e = Math.atan2(v.x, v.z) - dir; e = Math.atan2(Math.sin(e), Math.cos(e)); dir += e * Math.min(1, dt * 14); phase += dt * sp * 1.5; }
      ape.position.copy(pos); ape.rotation.y = dir;
      if (hop > 0) { hop -= dt; u.air(); u.setY(Math.sin(Math.max(0, hop) / 0.24 * Math.PI) * 1.7); if (hop <= 0) g.land(); }
      else if (stun > 0) { u.run(0, 0); u.body.rotation.x = -1.2; u.setY(0.1); } else { u.run(phase, Math.min(1, sp / 6)); u.setY(u.body.position.y); }
      if (things.length < 20 && Math.random() < dt * 5) spawn();
      if (guards.length < 1 + Math.floor((60 - time) / 14)) guard();
      for (const q of guards) {
        const p = q.o.position;
        if (q.out) { q.out += dt; p.x += q.vx * dt; p.z += q.vz * dt; p.y = Math.max(0, Math.sin(Math.min(1, (q.out - 1) / 0.8) * Math.PI) * 4); q.o.rotation.x = -(q.out - 1) * 7; if (q.out > 1.9) { p.y = -20; } if (q.out > 5) { const f = free(1, 5) || [0, 0]; p.set(f[0], 0, f[1]); q.o.rotation.x = 0; q.out = 0; } continue; }
        const dx = pos.x - p.x, dz = pos.z - p.z, l = Math.hypot(dx, dz) || 1, s = 3.6 + (60 - time) / 30; p.x += dx / l * s * dt; p.z += dz / l * s * dt; q.p += dt * s * 1.6; q.o.rotation.y = Math.atan2(dx, dz); q.o.userData.run(q.p);
        if (l < 1.15 && stun <= -1.2 && hop <= 0) { stun = 0.7; time -= 3; combo = 0; shake = 0.6; music.sfx('hurt'); navigator.vibrate?.(80); app.ui.toast('Erwischt! −3 Sekunden', 1200); }
      }
      const w = wave.userData; w.t = (w.t || 0) - dt; wave.visible = w.t > 0; if (wave.visible) { wave.scale.setScalar(w.r * (1.15 - w.t / 0.35)); wave.material.opacity = w.t / 0.35; }
      shake = Math.max(0, shake - dt * 2);
      const tall = cam.aspect < 0.8;
      cam.position.set(pos.x * 0.75 + rnd(-1, 1) * shake * 0.4, tall ? 16 : 12, pos.z * 0.75 + (tall ? 14 : 12.5)); cam.lookAt(pos.x * 0.75, 0.5, pos.z * 0.75 - 1.5);
      app.ui.stats([['Punkte', score], ['Zeit', Math.max(0, Math.ceil(time))], ['Serie', '×' + Math.min(8, 1 + Math.floor(combo / 5))]]); app.ui.pulse(b);
      if (time <= 0) { over = true; app.finish('arena', { score, coins: Math.floor(score / 40), info: `${smashed} Teile zerlegt` }); }
    },
  };
  return g;
}
