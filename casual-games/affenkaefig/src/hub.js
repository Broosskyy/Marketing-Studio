import * as T from 'three';
import { C, sky, stage, tent, cage, mesh, box, cyl, crowd, halo, sign, speaker, makeApe, bananaGeo, bananaMat, rnd, trussParts, shadow } from './kit.js';
import { music } from './audio.js';

// Das Festivalgelaende: frei begehbar, von hier aus startet alles.
export function makeHub(app) {
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(55, 1, 0.1, 160);
  sky(scene, 0x1c1018, 34, 105);
  const floor = new T.Mesh(new T.PlaneGeometry(200, 200).rotateX(-Math.PI / 2), new T.MeshLambertMaterial({ color: 0x4a3a35 })); scene.add(floor);
  // Landebahn: das Festival steht auf einem Flugplatz
  const lane = [box(9, 0.02, 60, 0x37333b, 0, 0.01, 6)];
  for (let i = 0; i < 9; i++) lane.push(box(0.35, 0.02, 2.6, C.white, 0, 0.025, -10 + i * 6));
  scene.add(mesh(lane));
  const lamps = [];
  for (let i = 0; i < 9; i++) for (const s of [-1, 1]) { const h = halo(C.banana, 1.5); h.position.set(s * 4.9, 0.3, -12 + i * 6); scene.add(h); lamps.push(h); }

  const main = stage(); main.position.z = -36; scene.add(main);
  const spots = [];
  while (spots.length < 260) { const x = rnd(-17, 17), z = rnd(-29, -15); if (Math.abs(x) > 2.4 || z < -22) spots.push([x, z]); }
  scene.add(crowd(spots));

  const solid = [[0, -36, 11]];
  const put = (o, x, z, r, ry = 0) => { o.position.set(x, 0, z); o.rotation.y = ry; scene.add(o); if (r) solid.push([x, z, r]); return o; };
  put(tent(7, 4.5), -29, -16, 7.8, 0.9); put(tent(7, 4.5), 29, -16, 7.8, -0.9);

  // Tor zum Runner
  const gate = put(mesh([...trussParts(6, -3, 3, 0, true), ...trussParts(6, 3, 3, 0, true), ...trussParts(6.4, 0, 6, 0), box(5.6, 0.06, 5, C.red, 0, 0.04, 0)]), -16, 0, 0, Math.PI / 2);
  const add = (p, text, w, y, z, opt) => { const s = sign(text, { w, ...opt }); s.position.set(0, y, z); p.add(s); return s; };
  add(gate, 'RAVE RUNNER', 5.6, 6.1, 0.3);
  // Kaefig zur Arena
  const cg = put(mesh([...cage(4.2, 5, 26, 0.35), cyl(4.4, 4.4, 0.2, 30, C.dark, 0, 0.1, 0)]), 17, 0, 4.7, -Math.PI / 2);
  add(cg, 'AFFEN-ARENA', 5.6, 5.8, 4.3, { bg: '#ffd21f', fg: '#1d1a20' });
  const wild = makeApe({ fur: 0x3a2a26 }); wild.scale.setScalar(1.5); wild.position.y = 0.2; cg.add(wild);
  // Veranstalterbuero
  const off = put(mesh([box(6, 2.8, 2.8, C.blue, 0, 1.4, 0), ...Array.from({ length: 11 }, (_, i) => box(0.08, 2.5, 0.06, 0x2566b8, -2.7 + i * 0.54, 1.4, 1.42)), box(2, 1.1, 0.08, 0xffe7a8, 1.3, 1.6, 1.46), box(1, 2.1, 0.08, C.dark, -1.6, 1.05, 1.46)]), 15, 17, 3.4, -0.9);
  add(off, 'FESTIVAL-BÜRO', 5.4, 3.6, 1.2, { bg: '#f6efe4', fg: '#1d1a20' });
  // Garderobe
  const gar = put(tent(3, 2.6), -15, 17, 3.5, 0.9);
  add(gar, 'GARDEROBE', 4, 3.1, 3.3, { bg: '#1d1a20', fg: '#ffd21f' });
  // Ticketbude
  const tik = put(mesh([box(3, 2.6, 2.2, C.red, 0, 1.3, 0), box(2.3, 1, 0.1, 0xffe7a8, 0, 1.7, 1.1), box(2.8, 0.14, 0.7, C.white, 0, 1.12, 1.3), box(3.5, 0.2, 2.8, C.white, 0, 2.7, 0.1)]), 8.5, 27, 2.2, -0.35);
  add(tik, 'TICKETS', 3, 3.3, 1.2, { bg: '#ffd21f', fg: '#1d1a20' });
  // Altes Propellerflugzeug, Kisten, Boxen
  put(mesh([cyl(0.9, 0.4, 7, 12, C.white, 0, 1.5, 0, Math.PI / 2), box(10, 0.16, 1.5, C.red, 0, 1.9, 1), box(3.2, 0.12, 0.8, C.red, 0, 1.6, -3.1), box(0.12, 1.4, 0.9, C.red, 0, 2.2, -3.1), box(0.16, 2.6, 0.08, C.dark, 0, 1.5, 3.6, 0, 0, 0.5), cyl(0.35, 0.35, 0.2, 10, C.dark, -1, 0.35, 1.4, 0, 0, Math.PI / 2), cyl(0.35, 0.35, 0.2, 10, C.dark, 1, 0.35, 1.4, 0, 0, Math.PI / 2)]), -24, 30, 4, 0.6);
  for (const [x, z] of [[-23, 9], [24, 9]]) put(speaker(2, 3.4, 1.6), x, z, 1.4, x < 0 ? 0.6 : -0.6);

  const zones = [
    { x: -14, z: 0, r: 4.4, t: 'Rave Runner', s: 'Lauf im Takt durchs Gelände', go: 'runner' },
    { x: 10.6, z: 0, r: 4.2, t: 'Affen-Arena', s: '60 Sekunden alles zerlegen', go: 'arena' },
    { x: 11.6, z: 14.4, r: 4, t: 'Festival-Büro', s: 'Bau dein eigenes Festival', go: 'fest' },
    { x: -11.6, z: 14.4, r: 4, t: 'Garderobe', s: 'Neue Looks für Bananen', go: 'shop' },
    { x: 7, z: 23.6, r: 3.4, t: 'Ticketbude', s: 'Das echte Affenkäfig Festival', go: 'tickets' },
  ];
  const ringGeo = new T.RingGeometry(1.7, 2, 36).rotateX(-Math.PI / 2);
  zones.forEach(z => { z.ring = new T.Mesh(ringGeo, new T.MeshBasicMaterial({ color: C.banana, transparent: true, depthWrite: false })); z.ring.position.set(z.x, 0.06, z.z); scene.add(z.ring); });

  // Zehn versteckte Bananen
  const bg = bananaGeo();
  const hidden = [[-29, -27], [29, -27], [-37, -14], [37, -14], [-24, 36], [22, 18], [-20, 21.5], [15, 28], [-13, -33], [13, -33]].map(([x, z], i) => {
    const m = new T.Mesh(bg, bananaMat); m.scale.setScalar(1.9); m.position.set(x, 1.3, z); m.add(halo(C.banana, 2.2, 0.5)); scene.add(m); return { m, i };
  });

  const p3 = new T.Vector3();
  let ape, v = new T.Vector3(), phase = 0, near = null, look = '';
  const pos = new T.Vector3(0, 0, 12), sh = shadow(1); sh.visible = false;
  let dir = 0; // beim Start schaut der Affe in die Kamera
  return {
    scene, cam, zones, pos,
    enter() {
      if (music.mode !== 'hub') { music.bpm = 132; music.setMode('hub'); }
      if (look !== app.save.look) { if (ape) scene.remove(ape); ape = makeApe(app.look()); scene.add(ape); look = app.save.look; }
      hidden.forEach(h => { h.m.visible = !app.save.found.includes(h.i); });
      near = null; app.ui.zone(null); if (app.running()) app.ui.hud('hub'); app.ui.setGuides(zones);
    },
    update(dt, inp) {
      const b = music.beat, k = 1 - (b - Math.floor(b));
      v.x += (inp.x * 9 - v.x) * Math.min(1, dt * 9); v.z += (inp.y * 9 - v.z) * Math.min(1, dt * 9);
      pos.addScaledVector(v, dt);
      for (const [x, z, r] of solid) { const dx = pos.x - x, dz = pos.z - z, d = Math.hypot(dx, dz) || 1, m = r + 0.5; if (d < m) { pos.x = x + dx / d * m; pos.z = z + dz / d * m; } }
      pos.x = T.MathUtils.clamp(pos.x, -40, 40); pos.z = T.MathUtils.clamp(pos.z, -34, 40);
      const sp = Math.hypot(v.x, v.z);
      if (sp > 0.6) { let d = Math.atan2(v.x, v.z) - dir; d = Math.atan2(Math.sin(d), Math.cos(d)); dir += d * Math.min(1, dt * 12); phase += dt * sp * 1.5; ape.userData.run(phase, Math.min(1, sp / 6)); }
      else ape.userData.dance(b / 2);
      ape.position.copy(pos); ape.rotation.y = dir;
      const tall = cam.aspect < 0.8;
      cam.position.lerp(new T.Vector3(pos.x * 0.9, tall ? 11 : 8, pos.z + (tall ? 15 : 13)), cam.userData.set ? Math.min(1, dt * 5) : 1); cam.userData.set = true;
      cam.lookAt(cam.position.x, 2.5, cam.position.z - (tall ? 17 : 16));
      main.userData.tick(); wild.userData.dance(b);
      lamps.forEach((l, i) => { l.material.opacity = (Math.floor(b * 2) + i >> 1) % 3 ? 0.25 : 0.9; });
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
    action() { if (near) app.go(near.go); },
  };
}
