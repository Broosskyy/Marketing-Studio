import * as T from 'three';
import { C, E, M, sky, ground, stage, tent, cage, mesh, box, cube, cyl, part, crowd, halo, sign, speaker, makeApe, bananaGeo, bananaMat, rnd, trussParts, bulbs, festoon, ferris, dust, confetti, lit, beatK } from './kit.js';
import { music } from './audio.js';
import { U } from './gfx.js';

// Das Festivalgelaende: frei begehbar, von hier aus startet alles.
export function makeHub(app) {
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(55, 1, 0.1, 160);
  const light = sky(scene, { fog: [45, 150] }); scene.userData.mirror = true;
  scene.add(ground('field', { a: 0x2c2218, b: 0x3f3423 }), dust(), );
  const red = new T.PointLight(0xff2a18, 900, 46, 1.7), amb = new T.PointLight(0xffa030, 700, 46, 1.7); red.position.set(-9, 8, -24); amb.position.set(9, 8, -24); scene.add(red, amb);
  const lampL = []; for (let i = 0; i < 9; i++) for (const s of [-1, 1]) lampL.push([s * 4.9, 0.25, -12 + i * 6, C.banana, i / 4]); scene.add(bulbs(lampL, 0.5));
  // Lichterketten an Masten ueber dem Gelaende
  const poles = [], fl = []; for (const s of [-1, 1]) for (let i = 0; i < 4; i++) { const z = -10 + i * 13; poles.push(cyl(0.09, 0.13, 7.4, 8, C.steel, s * 7.2, 3.7, z)); if (i < 3) fl.push(...festoon([s * 7.2, 7.2, z], [s * 7.2, 7.2, z + 13], 13, 1.8, [C.banana, C.white, C.red])); if (i % 2 === 0) fl.push(...festoon([-7.2, 7.2, z], [7.2, 7.2, z], 14, 1.6, [C.banana])); } scene.add(mesh(poles), bulbs(fl, 0.6));
  const wheel = ferris(12); wheel.position.set(36, 0, -30); wheel.rotation.y = -0.5; scene.add(wheel);
  const conf = confetti(scene, 420);

  const main = stage(); main.position.z = -40; scene.add(main);
  const spots = [];
  while (spots.length < 300) { const x = rnd(-17, 17), z = rnd(-29, -15); if (Math.abs(x) > 2.4 || z < -22) spots.push([x, z]); }
  scene.add(crowd(spots));

  const solid = [[0, -40, 14], [36, -30, 6]];
  const put = (o, x, z, r, ry = 0) => { o.position.set(x, 0, z); o.rotation.y = ry; scene.add(o); if (r) solid.push([x, z, r]); return o; };
  put(tent(7, 4.5), -29, -16, 7.8, 0.9); put(tent(7, 4.5), 29, -16, 7.8, -0.9);

  // Tor zum Runner
  const gate = put(mesh([...trussParts(6, -3, 3, 0, true), ...trussParts(6, 3, 3, 0, true), ...trussParts(6.4, 0, 6, 0), cube(5.6, 0.06, 5, M(0x7a1014, 0.7), 0, 0.04, 0), cube(0.1, 5.8, 0.1, { c: C.red, s: [0.4, 0, -8] }, -2.72, 3, 0.2), cube(0.1, 5.8, 0.1, { c: C.red, s: [0.4, 0, -8] }, 2.72, 3, 0.2)]), -16, 0, 0, Math.PI / 2);
  const add = (p, text, w, y, z, opt) => { const s = sign(text, { w, ...opt }); s.position.set(0, y, z); p.add(s); return s; };
  add(gate, 'RAVE RUNNER', 5.6, 6.1, 0.3);
  // Kaefig zur Arena
  const cg = put(mesh([...cage(4.2, 5, 22, Math.PI / 2 + 0.4, Math.PI * 2.5 - 0.4), cyl(4.4, 4.4, 0.2, 30, C.dark, 0, 0.1, 0)]), 17, 0, 4.7, -Math.PI / 2);
  add(cg, 'AFFEN-ARENA', 5.6, 5.8, 4.3, { bg: '#ffd21f', fg: '#1d1a20' });
  const wild = makeApe({ fur: 0x3a2a26 }); wild.scale.setScalar(1.5); wild.position.y = 0.2; cg.add(wild);
  // Veranstalterbuero
  const off = put(mesh([box(6, 2.8, 2.8, C.blue, 0, 1.4, 0), ...Array.from({ length: 11 }, (_, i) => cube(0.1, 2.5, 0.07, 0x2566b8, -2.7 + i * 0.54, 1.4, 1.42)), box(2, 1.1, 0.08, E(0xffd890, 1.8), 1.3, 1.6, 1.46), box(1, 2.1, 0.08, C.dark, -1.6, 1.05, 1.46)]), 15, 17, 3.4, -0.9);
  add(off, 'FESTIVAL-BÜRO', 5.4, 3.6, 1.2, { bg: '#f6efe4', fg: '#1d1a20' });
  // Garderobe
  const gar = put(tent(3, 2.6), -15, 17, 3.5, 0.9);
  add(gar, 'GARDEROBE', 4, 3.1, 3.3, { bg: '#1d1a20', fg: '#ffd21f' });
  // Ticketbude
  const tik = put(mesh([box(3, 2.6, 2.2, C.red, 0, 1.3, 0), box(2.3, 1, 0.1, E(0xffd890, 1.8), 0, 1.7, 1.1), box(2.8, 0.14, 0.7, C.white, 0, 1.12, 1.3), box(3.5, 0.2, 2.8, C.white, 0, 2.7, 0.1)]), 8.5, 27, 2.2, -0.35);
  add(tik, 'TICKETS', 3, 3.3, 1.2, { bg: '#ffd21f', fg: '#1d1a20' });
  // Altes Propellerflugzeug, Kisten, Boxen
  put(mesh([cyl(0.9, 0.4, 7, 12, C.white, 0, 1.5, 0, Math.PI / 2), box(10, 0.16, 1.5, C.red, 0, 1.9, 1), box(3.2, 0.12, 0.8, C.red, 0, 1.6, -3.1), box(0.12, 1.4, 0.9, C.red, 0, 2.2, -3.1), box(0.16, 2.6, 0.08, C.dark, 0, 1.5, 3.6, 0, 0, 0.5), cyl(0.35, 0.35, 0.2, 10, C.dark, -1, 0.35, 1.4, 0, 0, Math.PI / 2), cyl(0.35, 0.35, 0.2, 10, C.dark, 1, 0.35, 1.4, 0, 0, Math.PI / 2)]), -24, 30, 4, 0.6);
  for (const [x, z] of [[-23, 9], [24, 9]]) put(speaker(2, 3.4, 1.6), x, z, 1.4, x < 0 ? 0.6 : -0.6);

  const zones = [
    { x: -14, z: 0, r: 4.4, t: 'Rave Runner', s: 'Lauf im Takt durchs Gelände', go: 'runner' },
    { x: 10.6, z: 0, r: 4.2, t: 'Affen-Arena', s: '60 Sekunden alles zerlegen', go: 'arena' },
    { x: 11.6, z: 14.4, r: 4, t: 'Festival-Büro', s: 'Bau dein eigenes Festival', go: 'fest' },
    { x: -11.6, z: 14.4, r: 4, t: 'Garderobe', s: 'Neue Looks für Bananen', go: 'shop' },
    { x: 0, z: 36, r: 4, t: 'Ausgang nach Mendig', s: 'Raus in die offene Welt', go: 'free' },
    { x: 7, z: 23.6, r: 3.4, t: 'Ticketbude', s: 'Das echte Affenkäfig Festival', go: 'tickets' },
  ];
  const ringGeo = new T.RingGeometry(1.7, 2, 36).rotateX(-Math.PI / 2);
  zones.forEach(z => { z.ring = new T.Mesh(ringGeo, new T.MeshBasicMaterial({ color: new T.Color(C.banana).multiplyScalar(2.6), transparent: true, depthWrite: false })); z.ring.position.set(z.x, 0.06, z.z); scene.add(z.ring); });

  // Zehn versteckte Bananen
  const bg = bananaGeo();
  const hidden = [[-29, -27], [29, -27], [-37, -14], [37, -14], [-24, 36], [22, 18], [-20, 21.5], [15, 28], [-13, -33], [13, -33]].map(([x, z], i) => {
    const m = new T.Mesh(bg, bananaMat); m.scale.setScalar(1.9); m.position.set(x, 1.3, z); m.castShadow = true; m.add(halo(C.banana, 2.2, 0.5)); scene.add(m); return { m, i };
  });

  const p3 = new T.Vector3(), want = new T.Vector3(), look3 = new T.Vector3();
  let ape, v = new T.Vector3(), phase = 0, near = null, look = '';
  const pos = new T.Vector3(0, 0, 12);
  let title = 1, emote = -1, dir = 0; // beim Start schaut der Affe in die Kamera
  return {
    scene, cam, zones, pos,
    enter() {
      if (music.mode !== 'hub') { music.bpm = 132; music.setMode('hub'); }
      if (look !== app.save.look) { if (ape) scene.remove(ape); ape = makeApe(app.look(), true); scene.add(ape); look = app.save.look; }
      hidden.forEach(h => { h.m.visible = !app.save.found.includes(h.i); });
      light.use(); near = null; app.ui.zone(null); if (app.running()) app.ui.hud('hub'); app.ui.setGuides(zones);
    },
    update(dt, inp) {
      const b = music.beat, k = beatK(b);
      v.x += (inp.x * 9 - v.x) * Math.min(1, dt * 9); v.z += (inp.y * 9 - v.z) * Math.min(1, dt * 9);
      pos.addScaledVector(v, dt);
      for (const [x, z, r] of solid) { const dx = pos.x - x, dz = pos.z - z, d = Math.hypot(dx, dz) || 1, m = r + 0.5; if (d < m) { pos.x = x + dx / d * m; pos.z = z + dz / d * m; } }
      pos.x = T.MathUtils.clamp(pos.x, -40, 40); pos.z = T.MathUtils.clamp(pos.z, -34, 40);
      const sp = Math.hypot(v.x, v.z);
      if (sp > 0.6) { let d = Math.atan2(v.x, v.z) - dir; d = Math.atan2(Math.sin(d), Math.cos(d)); dir += d * Math.min(1, dt * 12); phase += dt * sp * 1.5; ape.userData.run(phase, Math.min(1, sp / 6)); }
      else ape.userData.dance(emote < 0 ? b / 2 : b, emote < 0 ? 0 : emote);
      if (sp > 0.6) emote = -1;
      ape.position.copy(pos); ape.rotation.y = dir;
      const tall = cam.aspect < 0.8; title += ((app.running() ? 0 : 1) - title) * Math.min(1, dt * 2.4);
      want.set(pos.x * 0.92, tall ? 7.4 : 5.6, pos.z + (tall ? 12.5 : 10.5)); look3.set(pos.x * 0.92, tall ? 3.4 : 3, pos.z - 9);
      if (title > 0.002) { const t = U.time.value * 0.16, e = title * title * (3 - 2 * title); want.lerp(p3.set(pos.x + Math.sin(t) * 1.3 + (tall ? 0 : 1.1), 0.75, pos.z + (tall ? 5.4 : 5)), e); look3.lerp(p3.set(pos.x + (tall ? 0 : -1.6), tall ? 2.6 : 2.2, pos.z - 2), e); }
      cam.position.lerp(want, cam.userData.set && title < 0.5 ? Math.min(1, dt * 6) : 1); cam.userData.set = true; cam.lookAt(look3);
      light.follow(pos.x, pos.z - 4); red.intensity = 350 + k * 650; amb.intensity = 160 + (1 - k) * 260; wheel.userData.tick(); conf.update(dt); if (b % 32 < dt * 4 && b > 8) conf.burst(0, 8, -26, 16);
      main.userData.tick(); wild.userData.dance(b);
      const z = zones.find(q => Math.hypot(pos.x - q.x, pos.z - q.z) < q.r) || null;
      zones.forEach(q => { q.ring.scale.setScalar(1 + k * 0.18); q.ring.material.opacity = q === z ? 1 : 0.55; });
      app.ui.guides(zones.map(q => { // Wegweiser am Bildrand, solange der Eingang nicht im Bild ist
        p3.set(q.x, 1, q.z).project(cam); const seen = p3.z < 1 && Math.abs(p3.x) < 0.9 && Math.abs(p3.y) < 0.85;
        return seen ? null : Math.atan2(q.z - pos.z, q.x - pos.x);
      }));
      if (z !== near) { near = z; app.ui.zone(z); }
      for (const h of hidden) if (h.m.visible) {
        h.m.rotation.y += dt * 2;
        if (Math.hypot(pos.x - h.m.position.x, pos.z - h.m.position.z) < 1.8) {
          h.m.visible = false; app.save.found.push(h.i); app.earn(25); music.sfx('beat');
          app.ui.toast(app.save.found.length === 10 ? 'Alle 10 Geheim-Bananen gefunden!' : `Geheim-Banane ${app.save.found.length}/10 · +25`);
        }
      }
    },
    emote() { emote = (emote + 1) % 4; music.sfx('jump'); return ['Arme hoch', 'Käfig-Shuffle', 'Brust trommeln', 'Bananen-Kreisel'][emote]; },
    action() { if (near) app.go(near.go); },
  };
}
