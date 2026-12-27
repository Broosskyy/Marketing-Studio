import * as T from 'three';
import { C, E, M, sky, ground, dust, mesh, box, cube, cyl, ball, tor, part, cage, speaker, crowd, makeApe, rnd, pick, beam, bulbs, screen, kingHead, shards, shadow, beatK, halo } from './kit.js';
import { music } from './audio.js';

const R = 15;
export function makeArena(app) {
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(55, 1, 0.1, 120); const light = sky(scene, { top: 0x14060a, hor: 0x3a0c10, glow: 0x8a2014, stars: 0.4, moon: 0, fog: [36, 95], sun: 0xfff0dc, sunI: 3, amb: 0x9aa0d0, gnd: 0x4a2a24, ambI: 0.9 });
  scene.userData.mirror = true; scene.add(ground('sand', { a: 0x5e4630, b: 0x86664a }), dust());
  scene.add(mesh([...cage(R + 1, 9, 40, Math.PI * 0.93, Math.PI * 2.07), ...cage(R + 1, 1.3, 30, Math.PI * 0.07, Math.PI * 0.93)]));
  const bl = []; for (let i = 0; i <= 44; i++) { const a = Math.PI * 0.93 + i / 44 * Math.PI * 1.14; bl.push([Math.cos(a) * (R + 1), 9.2, Math.sin(a) * (R + 1), i % 2 ? C.banana : C.red]); } scene.add(bulbs(bl, 0.9));
  const king = kingHead(0.75); king.position.set(0, 0, -31); scene.add(king); const scr = [-1, 1].map(s => { const q = screen(9, 6, s + 1); q.position.set(s * 17, 7, -25); q.rotation.y = -s * 0.5; scene.add(q); return q; }), hot = new T.PointLight(0xff4a20, 500, 40, 1.7); hot.position.set(0, 7, -20); scene.add(hot);
  const cr = []; for (let i = 0; i < 260; i++) { const a = rnd(0, Math.PI * 2), r = rnd(R + 2.6, R + 9); if (Math.sin(a) > 0.75 || (Math.abs(Math.cos(a) * r) < 8 && Math.sin(a) * r < -21)) continue; cr.push([Math.cos(a) * r, Math.sin(a) * r, Math.atan2(-Math.cos(a), -Math.sin(a))]); } scene.add(crowd(cr));
  const beams = [0, 1, 2, 3, 4, 5].map(i => { const b = beam(i % 2 ? C.red : C.banana), a = i / 6 * Math.PI * 2; b.position.set(Math.cos(a) * 24, 0, Math.sin(a) * 24); scene.add(b); return b; });
  const fx = shards(scene, 320);
  const wave = new T.Mesh(new T.RingGeometry(0.86, 1, 40).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ color: C.banana, transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide })); wave.position.y = 0.1; scene.add(wave);

  const TYPES = [
    { hp: 1, pts: 10, r: 0.8, col: [C.wood, 0x7d4f2a], m: () => mesh([box(1.3, 1.3, 1.3, C.wood, 0, 0.65, 0), box(1.34, 0.16, 1.34, 0x7d4f2a, 0, 0.12, 0), box(1.34, 0.16, 1.34, 0x7d4f2a, 0, 1.18, 0)]) },
    { hp: 1, pts: 15, r: 0.7, col: [C.banana, C.white], m: () => mesh([cyl(0.55, 0.55, 1.5, 14, C.banana, 0, 0.75, 0), cyl(0.58, 0.58, 0.1, 14, C.steel, 0, 0.35, 0), cyl(0.58, 0.58, 0.1, 14, C.steel, 0, 1.15, 0)]) },
    { hp: 2, pts: 40, r: 1.1, col: [C.dark, 0x4b4650, C.red], m: () => speaker(1.8, 2.8, 1.4) },
    { hp: 2, pts: 50, r: 1, col: [C.blue, C.white], m: () => mesh([box(1.4, 2.5, 1.4, C.blue, 0, 1.25, 0), box(1.5, 0.16, 1.5, C.white, 0, 2.55, 0), box(1, 2, 0.06, 0x5fa0ee, 0, 1.15, 0.72), box(0.12, 0.12, 0.1, C.dark, 0.36, 1.2, 0.77)]) },
    { hp: 1, pts: 80, r: 0.8, col: [C.white, C.steel, C.teal], m: () => mesh([cyl(0.08, 0.3, 1, 8, C.steel, 0, 0.5, 0), part12()]) },
  ];
  function part12() { return part(new T.IcosahedronGeometry(0.74, 2), M(0xffffff, 0.06, 1), 0, 1.6, 0); }
  const guardLook = { fur: 0x2c2a33, shades: 0x000000, vest: 0x111114, hat: 'cap' };
  // Bassbombe: hinstellen und entschaerfen, sonst kostet sie Zeit
  const bomb = mesh([box(1.2, 0.5, 0.8, M(0x1a1a1f, 0.4, 0.4), 0, 0.25, 0), cyl(0.24, 0.24, 0.12, 20, C.steel, -0.28, 0.54, 0), cube(0.4, 0.05, 0.3, { c: C.red, s: [0.4, 0, -10] }, 0.3, 0.53, 0), cyl(0.02, 0.02, 0.8, 5, C.steel, 0.5, 0.9, -0.3)]); bomb.visible = false; scene.add(bomb); const bRing = new T.Mesh(new T.RingGeometry(1.75, 2, 40).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ color: new T.Color(3, 0.3, 0.2) })); bRing.position.y = 0.08; bomb.add(bRing);
  const ray = new T.Mesh(new T.CylinderGeometry(0.75, 0.5, 34, 20, 1, true).rotateX(Math.PI / 2).translate(0, 1.5, 18), new T.MeshBasicMaterial({ color: new T.Color(5, 2.6, 0.4), transparent: true, opacity: 0.55, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide })), core = new T.Mesh(new T.CylinderGeometry(0.3, 0.2, 34, 12).rotateX(Math.PI / 2).translate(0, 1.5, 18), new T.MeshBasicMaterial({ color: new T.Color(9, 7, 4) })), orb = halo(C.banana, 4.5, 1, 4); orb.position.set(0, 1.5, 1.3); ray.add(core, orb); ray.visible = false; scene.add(ray);
  let energy = 0, superT = 0, bombT = 0, bombNext = 12, defuse = 0, defused = 0, beep = 0;
  let ape, pos, v, dir, phase, things, guards, time, score, combo, comboT, cd, hop, hopBeat, stun, shake, over, smashed;
  const free = (r, far = 0) => { for (let i = 0; i < 60; i++) { const a = rnd(0, 6.283), d = Math.sqrt(Math.random()) * (R - 1.5), x = Math.cos(a) * d, z = Math.sin(a) * d; if (Math.hypot(x - pos.x, z - pos.z) > 2.5 + far && things.every(t => Math.hypot(x - t.o.position.x, z - t.o.position.z) > r + t.t.r + 0.4)) return [x, z]; } return null; };
  const spawn = () => { const t = TYPES[pick([0, 0, 0, 1, 1, 2, 2, 3, 4])], f = free(t.r); if (!f) return; const o = t.m(); o.add(shadow(t.r * 3.2)); o.position.set(f[0], 9, f[1]); o.rotation.y = rnd(-0.6, 0.6); scene.add(o); things.push({ o, t, hp: t.hp }); };
  const guard = () => { const o = makeApe(guardLook), f = free(1, 6) || [0, -R + 2]; o.scale.setScalar(1.12); o.position.set(f[0], 0, f[1]); scene.add(o); guards.push({ o, out: 0, p: 0 }); };
  const drop = o => { scene.remove(o); o.traverse(c => { if (c.isMesh && !c.userData.keep && c.material.map === undefined) c.geometry.dispose(); }); };

  const g = {
    scene, cam, get state() { return { things, guards, pos, time, score, over }; },
    enter() {
      things?.forEach(t => scene.remove(t.o)); guards?.forEach(t => scene.remove(t.o)); if (ape) scene.remove(ape);
      ape = makeApe(app.look(), true); ape.scale.setScalar(1.15); scene.add(ape); pos = new T.Vector3(0, 0, 3); v = new T.Vector3(); dir = 0; phase = 0; things = []; guards = [];
      time = 60; score = combo = comboT = cd = hop = stun = shake = smashed = 0; over = false; energy = superT = bombT = defuse = defused = 0; bombNext = 12; bomb.visible = ray.visible = false; app.ui.energy(0); light.use(); for (let i = 0; i < 20; i++) spawn(); things.forEach(t => { t.o.position.y = 0; }); guard();
      music.restart('arena', 145); app.ui.hud('arena'); app.ui.toast('Zerleg alles! Auf den Beat schlägst du doppelt.', 3200);
    },
    swipe() {},
    charge(v) { if (superT > 0) return; const w = energy; energy = Math.min(1, energy + v); if (w < 1 && energy === 1) { music.sfx('beat'); app.ui.toast('SUPER bereit!', 1300); } app.ui.energy(energy); },
    super() { if (over || energy < 1) return; energy = 0; superT = 4; ape.userData.superOn(true); music.sfx('super'); app.ui.toast('BANANEN-STRAHL!', 1300, true); shake = 0.8; },
    kill(i, m = 1) { const t = things[i]; fx.burst(t.o.position, t.t.col, 16, 7); drop(t.o); things.splice(i, 1); combo++; smashed++; comboT = 2.2; score += t.t.pts * m * Math.min(8, 1 + Math.floor(combo / 5)); g.charge(0.05); },
    boot(q) { q.out = 1; q.vx = (q.o.position.x - pos.x) * 4; q.vz = (q.o.position.z - pos.z) * 4; score += 30; combo++; comboT = 2.2; g.charge(0.06); },
    action() { if (over || cd > 0 || stun > 0) return; cd = 0.36; hop = 0.24; hopBeat = music.offBeat() < 0.18; music.sfx('jump'); },
    land() {
      const rad = hopBeat ? 4.4 : 3, dmg = hopBeat ? 2 : 1; let hit = 0; shake = hopBeat ? 0.6 : 0.3;
      wave.userData.t = 0.35; wave.userData.r = rad; wave.position.set(pos.x, 0.1, pos.z); wave.material.color.set(hopBeat ? C.banana : C.white);
      for (let i = things.length - 1; i >= 0; i--) {
        const t = things[i], p = t.o.position; if (Math.hypot(p.x - pos.x, p.z - pos.z) > rad + t.t.r * 0.5 || p.y > 2) continue;
        hit++; t.hp -= dmg; if (t.hp > 0) { t.o.rotation.z = 0.25; fx.burst(p, t.t.col, 6, 4); continue; }
        g.kill(i);
      }
      for (const q of guards) if (!q.out && Math.hypot(q.o.position.x - pos.x, q.o.position.z - pos.z) < rad) { g.boot(q); hit++; }
      if (hit) { music.sfx('smash'); navigator.vibrate?.(30); if (hopBeat) app.ui.pop('Im Takt!', combo); }
    },
    update(dt, inp) {
      const b = music.beat, k = beatK(b); hot.intensity = 120 + k * 380; light.follow(pos.x, pos.z);
      beams.forEach((m, i) => { m.rotation.set(Math.sin(b * 0.3 + i) * 0.35, 0, Math.cos(b * 0.35 + i) * 0.35); m.material.uniforms.a.value = 0.14 + k * 0.45; }); app.fx(0, shake + (superT > 0 ? 0.5 : 0));
      fx.update(dt); if (over) { ape.userData.dance(b); return; }
      time -= dt; cd -= dt; stun -= dt; comboT -= dt; if (comboT <= 0) combo = 0;
      const sp0 = stun > 0 ? 0 : 9.5;
      v.x += (inp.x * sp0 - v.x) * Math.min(1, dt * 11); v.z += (inp.y * sp0 - v.z) * Math.min(1, dt * 11); pos.addScaledVector(v, dt);
      for (const t of things) { const p = t.o.position; p.y = Math.max(0, p.y - dt * 16); t.o.rotation.z *= 0.85; if (p.y > 2) continue; const dx = pos.x - p.x, dz = pos.z - p.z, d = Math.hypot(dx, dz) || 1, m = t.t.r + 0.5; if (d < m) { pos.x = p.x + dx / d * m; pos.z = p.z + dz / d * m; } }
      const d = Math.hypot(pos.x, pos.z); if (d > R - 0.6) { pos.x *= (R - 0.6) / d; pos.z *= (R - 0.6) / d; }
      const sp = Math.hypot(v.x, v.z), u = ape.userData; if (sp > 0.6) { let e = Math.atan2(v.x, v.z) - dir; e = Math.atan2(Math.sin(e), Math.cos(e)); dir += e * Math.min(1, dt * 14); phase += dt * sp * 1.5; }
      ape.position.copy(pos); ape.rotation.y = dir;
      if (superT > 0) {
        superT -= dt; app.ui.energy(superT / 4); hop = 0; u.cast(); u.setY(0.15 + Math.abs(Math.sin(b * 6)) * 0.05); shake = Math.max(shake, 0.25); ray.visible = true; ray.position.copy(pos); ray.rotation.y = dir; ray.scale.set(1 + Math.sin(b * 40) * 0.12, 1 + Math.sin(b * 33) * 0.12, 1);
        const sx = Math.sin(dir), cz = Math.cos(dir), inRay = (p, r) => { const dx = p.x - pos.x, dz = p.z - pos.z, f = dx * sx + dz * cz; return f > 0 && Math.abs(dx * cz - dz * sx) < r; };
        for (let i = things.length - 1; i >= 0; i--) if (things[i].o.position.y < 2 && inRay(things[i].o.position, things[i].t.r + 0.8)) { g.kill(i); music.sfx('smash'); } guards.forEach(q => { if (!q.out && inRay(q.o.position, 1.3)) g.boot(q); });
        if (superT <= 0) { ray.visible = false; ape.userData.superOn(false); app.ui.energy(0); }
      } else if (hop > 0) { hop -= dt; u.air(); u.setY(Math.sin(Math.max(0, hop) / 0.24 * Math.PI) * 1.7); if (hop <= 0) g.land(); }
      else if (stun > 0) { u.run(0, 0); u.body.rotation.x = -1.2; u.setY(0.3); } else { u.run(phase, Math.min(1, sp / 6)); u.setY(u.body.position.y); }
      if (things.length < 20 && Math.random() < dt * 5) spawn();
      if (guards.length < 1 + Math.floor((60 - time) / 14)) guard();
      for (const q of guards) {
        const p = q.o.position;
        if (q.out) { q.out += dt; p.x += q.vx * dt; p.z += q.vz * dt; p.y = Math.max(0, Math.sin(Math.min(1, (q.out - 1) / 0.8) * Math.PI) * 4); q.o.rotation.x = -(q.out - 1) * 7; if (q.out > 1.9) { p.y = -20; } if (q.out > 5) { const f = free(1, 5) || [0, 0]; p.set(f[0], 0, f[1]); q.o.rotation.x = 0; q.out = 0; } continue; }
        const dx = pos.x - p.x, dz = pos.z - p.z, l = Math.hypot(dx, dz) || 1, s = 3.6 + (60 - time) / 30; p.x += dx / l * s * dt; p.z += dz / l * s * dt; q.p += dt * s * 1.6; q.o.rotation.y = Math.atan2(dx, dz); q.o.userData.run(q.p);
        if (l < 1.15 && stun <= -1.2 && hop <= 0) { stun = 0.7; time -= 3; combo = 0; shake = 0.6; music.sfx('hurt'); navigator.vibrate?.(80); app.ui.toast('Erwischt! −3 Sekunden', 1200); }
      }
      if (!bomb.visible && (bombNext -= dt) <= 0 && time > 14) { const f = free(1.2, 3); if (f) { bomb.position.set(f[0], 0, f[1]); bomb.visible = true; bombT = 11; defuse = 0; app.ui.toast('Bassbombe! Stell dich in den roten Kreis', 2200); } }
      if (bomb.visible) {
        bombT -= dt; if ((beep -= dt) <= 0) { beep = Math.max(0.1, bombT / 11); music.sfx('tick'); } const on = Math.hypot(pos.x - bomb.position.x, pos.z - bomb.position.z) < 2.2; defuse = Math.max(0, defuse + (on ? dt : -dt)); bRing.scale.setScalar(1 - defuse / 2.2 * 0.7);
        if (defuse >= 2) { bomb.visible = false; bombNext = 14; score += 500; defused++; g.charge(0.3); music.sfx('beat'); app.ui.toast('Entschärft! +500', 1500, true); }
        else if (bombT <= 0) { bomb.visible = false; bombNext = 14; time -= 8; shake = 1; fx.burst(bomb.position, [C.red, C.banana, C.dark], 60, 12); music.sfx('drop'); app.ui.toast('BOOM! −8 Sekunden', 1600, true); }
      }
      const w = wave.userData; w.t = (w.t || 0) - dt; wave.visible = w.t > 0; if (wave.visible) { wave.scale.setScalar(w.r * (1.15 - w.t / 0.35)); wave.material.opacity = w.t / 0.35; }
      shake = Math.max(0, shake - dt * 2);
      const tall = cam.aspect < 0.8;
      cam.position.set(pos.x * 0.75 + rnd(-1, 1) * shake * 0.4, tall ? 13.5 : 9.5, pos.z * 0.75 + (tall ? 13.5 : 12)); cam.lookAt(pos.x * 0.75, 1, pos.z * 0.75 - 2.6);
      app.ui.stats([['Punkte', score], ['Zeit', Math.max(0, Math.ceil(time))], ['Serie', '×' + Math.min(8, 1 + Math.floor(combo / 5))]]); app.ui.pulse(b);
      if (time <= 0) { over = true; app.finish('arena', { score, coins: Math.floor(score / 40), info: `${smashed} Teile zerlegt · ${defused} Bomben entschärft` }); }
    },
  };
  return g;
}
