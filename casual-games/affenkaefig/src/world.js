import * as T from 'three';
import { C, E, M, LOOKS, sky, makeApe, mesh, cube, cyl, box, stage, tent, ferris, crowd, bulbs, festoon, beam, sign, dust, confetti, shards, halo, rnd, pick, beatK, trussParts, lit } from './kit.js';
import { makeTown, PLACES, place } from './map.js';
import { makeCar, drive, TYPES } from './cars.js';
import { U } from './gfx.js';
import { alt, groundH as H } from './geo.js';
import { music } from './audio.js';
import { makeStory } from './story.js';
import { makeRoyale } from './royale.js';
import { net } from './net.js';

// Offene Welt: ganz Mendig. Traegt Freies Spiel, Story, Battle Royale und Online.
const TIMES = [ // Tagesverlauf, Farben werden dazwischen gemischt
  { top: 0x2f6cc0, hor: 0xb4cde2, glow: 0, stars: 0, moon: 0, sun: 0xfff0d6, sunI: 4.6, amb: 0xdfe4f0, gnd: 0x7a7256, ambI: 0.6, rim: 0x2c2b28, night: 0, disc: 1, env: 0.85, vig: 0.35, d: [-46, 62, 34] },
  { top: 0x35589c, hor: 0xf0b98a, glow: 0, stars: 0, moon: 0.1, sun: 0xffc488, sunI: 4.4, amb: 0xb4bdf0, gnd: 0x6a5040, ambI: 0.55, rim: 0x6a4a30, night: 0.25, disc: 1, env: 0.8, vig: 0.5, d: [-66, 30, 24] },
  { top: 0x1b2450, hor: 0xc0687a, glow: 0, stars: 0.4, moon: 0.7, sun: 0xff9c86, sunI: 1.5, amb: 0x8f98e8, gnd: 0x50404c, ambI: 0.75, rim: 0xb05a4c, night: 0.9, disc: 0.35, env: 0.8, vig: 0.8, d: [-66, 22, 26] },
  { top: 0x050818, hor: 0x1c2244, glow: 0, stars: 1, moon: 1, sun: 0xa8bcff, sunI: 1.15, amb: 0x6a7ad0, gnd: 0x302a3a, ambI: 0.95, rim: 0x5a6cc0, night: 1.25, disc: 0, env: 0.9, vig: 0.9, d: [-28, 56, -56] },
  { top: 0x3a62ac, hor: 0xf0cdb0, glow: 0, stars: 0, moon: 0, sun: 0xffd8ae, sunI: 3.6, amb: 0xb0bef0, gnd: 0x605a48, ambI: 0.6, rim: 0x5a4a3c, night: 0.2, disc: 1, env: 0.8, vig: 0.5, d: [54, 30, 34] }];
const LEN = [330, 130, 80, 170, 80], KEYS = Object.keys(TIMES[0]).filter(k => k !== 'd'), ca = new T.Color(), cb = new T.Color();

export function makeWorld(app) {
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(58, 1, 0.3, 9000), light = sky(scene, { fog: [250, 7000], open: true }), town = makeTown(scene, app.tier), w = town.w; light.size([30, 38, 52][app.tier()], 260, [1024, 1536, 2560][app.tier()]);
  const fx0 = shards(scene, 220, H), conf0 = confetti(scene, 420), fx = { burst: (p, ...a) => fx0.burst({ x: p.x, y: alt(p.x, p.z, p.y || 0), z: p.z }, ...a) }, conf = { burst: (x, y, z, s) => conf0.burst(x, alt(x, z, y), z, s, H(x, z)) }, motes = dust(), head = new T.SpotLight(0xffe6c0, 0, 70, 0.55, 0.6, 1.2); scene.add(head, head.target, motes);
  // ---- Festival auf dem Flugplatz
  const fest = new T.Group(), st = stage(); st.position.z = -24; fest.add(st); { const s = []; while (s.length < 300) { const x = rnd(-20, 20), z = rnd(-11, 26); if (Math.abs(x) > 2.4) s.push([x, z]); } fest.add(crowd(s)); }
  for (const [x, z, r] of [[-38, 4, 9], [40, 8, 9], [-36, 34, 6], [38, 38, 6]]) { const t = tent(r, r * 0.62); t.position.set(x, 0, z); t.rotation.y = x < 0 ? 0.9 : -0.9; fest.add(t); } const wheel = ferris(14); wheel.position.set(-52, 0, -22); wheel.rotation.y = 0.5; fest.add(wheel);
  { const p = [], l = []; for (const s of [-1, 1]) for (let i = 0; i < 4; i++) { const z = 4 + i * 15; p.push(cyl(0.1, 0.14, 7.6, 7, C.steel, s * 24, 3.8, z)); if (i < 3) l.push(...festoon([s * 24, 7.4, z], [s * 24, 7.4, z + 15], 14, 1.8, [C.banana, C.white, C.red])); l.push(...festoon([-24, 7.4, z], [24, 7.4, z], 34, 3, [C.banana])); } p.push(...trussParts(9, -7, 4.5, 60, true), ...trussParts(9, 7, 4.5, 60, true), ...trussParts(14.4, 0, 9, 60)); fest.add(mesh(p), bulbs(l, 0.7)); const q = sign('AFFENKÄFIG FESTIVAL', { w: 11 }); q.position.set(0, 9.2, 60.35); fest.add(q); }
  const far = [0, 1, 2, 3].map(i => { const b = beam(i % 2 ? C.red : C.banana); b.scale.set(5, 9, 5); b.position.set(-30 + i * 20, 0, -34); scene.add(b); return b; }); scene.add(fest);
  const gate = new T.Mesh(new T.RingGeometry(3, 3.4, 40).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ color: new T.Color(2.6, 1.7, 0.1), transparent: true })); gate.position.set(0, 0.08, 66); scene.add(gate);
  const solids = [[0, -24, 15], [-38, 4, 9.5], [40, 8, 9.5], [-36, 34, 6.5], [38, 38, 6.5], [-52, -22, 6]];
  const pushAll = (p, r, y = 0) => { let h = w.push(p, r, y); if (y < 12 && Math.abs(p.x) < 80 && Math.abs(p.z) < 80) for (const [x, z, R] of solids) { const dx = p.x - x, dz = p.z - z, d = Math.hypot(dx, dz) || 1; if (d < R + r) { p.x = x + dx / d * (R + r); p.z = z + dz / d * (R + r); w.n = [dx / d, dz / d]; h = Math.max(h, R + r - d); } } return h; }, W = { ...w, push: pushAll, get n() { return w.n; } };
  // ---- Zielmarke, Lichtsaeule
  const pillar = new T.Mesh(new T.CylinderGeometry(1.6, 1.6, 90, 20, 1, true).translate(0, 45, 0), new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide, uniforms: { c: { value: new T.Color(C.banana) }, k: { value: 1 } }, vertexShader: 'varying float h;void main(){h=position.y/90.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform vec3 c;uniform float k;varying float h;void main(){gl_FragColor=vec4(c*1.8,pow(1.-h,2.)*.55*k);}' })); pillar.visible = false; scene.add(pillar);

  const me = { x: 0, y: 0, z: 0, vx: 0, vz: 0, vy: 0, a: 0, car: null, phase: 0, emote: -1 }, look = { a: 0, p: 0.28, idle: 9 }, tmp = new T.Vector3(), eye = new T.Vector3();
  let ape, apeLook, clock = 60, mode = 'free', cars = [], traffic = [], peds = [], cops = [], heat = 0, busted = 0, mark = null, path = [], pathT = 0, street = '', streetT = 0, near = null, tick = 0, shake = 0, sub = null, npc = [], bumpT = 0, started = false, mapT = 0;
  const cars0 = () => [...cars, ...traffic, ...cops];
  const spots = []; town.onBuild = g => g.userData.spots.forEach(s => spots.push(Object.assign(s, { g }))); town.onDrop = g => { for (let i = spots.length - 1; i >= 0; i--) if (spots[i].g === g) spots.splice(i, 1); };
  const kill = c => scene.remove(c.g), spawn = (type, x, z, a, keep = true) => { const c = makeCar(type); c.place(x, z, a); c.keep = keep; scene.add(c.g); cars.push(c); return c; };
  const onRoad = (x, z, max = 4) => w.nodes[w.near(x, z, max)], dirOf = n => { const m = w.nodes[n.e[0][0]]; return Math.atan2(m.x - n.x, m.z - n.z); };

  function teleport(x, z, a = 0) { me.car = null; streetT = 0; Object.assign(me, { x, y: 0, z, vx: 0, vz: 0, vy: 0, a }); look.a = a; pushAll(me, 0.6); if (w.solid(me.x, me.z, 1)) { const n = onRoad(x, z); me.x = n.x; me.z = n.z; } town.update(x, z, 1, 12); cam.userData.snap = true; }
  function enterCar(c) { me.car = c; c.k = 0; c.spot && (c.spot.used = true); c.keep = true; me.emote = -1; music.setMode('fest'); app.ui.toast(c.t.n + (c.t.fly ? ' · Gas geben, dann hochziehen' : ''), 1800); if (cops.includes(c)) { cops.splice(cops.indexOf(c), 1); cars.push(c); alarm(1); } if (traffic.includes(c)) { traffic.splice(traffic.indexOf(c), 1); cars.push(c); c.driver && c.g.remove(c.driver); alarm(0.5); } sub?.onCar?.(c); }
  function leaveCar() { const c = me.car; if (!c) return; me.car = null; const s = c.t.w / 2 + 0.9; me.x = c.x + Math.cos(c.a) * s; me.z = c.z - Math.sin(c.a) * s; me.y = c.y; me.vy = 0; me.a = c.a; if (c.y < 1) pushAll(me, 0.6); else { c.v *= 0.5; c.fall = true; } c.on = false; music.setMode('hub'); music.engine(0); }
  function alarm(v) { if (mode === 'royale') return; const was = Math.ceil(heat); heat = Math.min(3, heat + v); if (Math.ceil(heat) > was) app.ui.toast(`Security-Alarm Stufe ${Math.ceil(heat)}`, 1800); }
  function setMark(x, z, label) { mark = x === null ? null : { x, z, label }; pathT = 0; path = []; pillar.visible = !!mark; if (mark) pillar.position.set(x, H(x, z), z); }
  function knock(c, vx, vz) { c.k = 2.6; c.kx = vx; c.kz = vz; c.ks = rnd(-4, 4); }
  function crashFx(x, z, s) { fx.burst({ x, y: 0.4, z }, [C.steel, C.dark, C.banana], Math.min(26, 6 + s), 3 + s * 0.2); music.sfx('smash'); shake = Math.min(1, shake + s * 0.03); navigator.vibrate?.(30); }

  const api = { scene, w: W, me, look, cam, app, fx, conf, spawn, onRoad, dirOf, teleport, setMark, enterCar, leaveCar, alarm, knock, crashFx, pushAll, place, clearHeat() { heat = 0; cops.forEach(kill); cops = []; }, get ape() { return ape; }, get mark() { return mark; }, get heat() { return heat; }, shake(v) { shake = Math.max(shake, v); }, st, hasCar: f => cars.some(f), removeCar(c) { kill(c); cars = cars.filter(q => q !== c); }, pos: () => me.car ? me.car : me, setTime(t) { clock = t; },
    person(l, x, z, a = 0, name) { const o = makeApe(typeof l === 'string' ? LOOKS.find(q => q.id === l) : l, false, true); o.scale.setScalar(0.82); o.position.set(x, H(x, z), z); o.rotation.y = a; scene.add(o); const p = { o, x, z, name }; if (name) { const s = sign(name, { w: 2, bg: '#1d1a20', line: false, hdr: 1 }); s.position.y = 3; o.add(s); p.s = s; } npc.push(p); return p; }, dropPerson(p) { scene.remove(p.o); npc = npc.filter(q => q !== p); } };
  const story = makeStory(api), royale = makeRoyale(api);

  function dressApe() { if (ape && apeLook === app.save.look) return; if (ape) scene.remove(ape); ape = makeApe(app.look(), true); ape.scale.setScalar(0.82); scene.add(ape); apeLook = app.save.look; app.refreshTier(); }
  const mm = document.getElementById('mini'), mx = mm.getContext('2d');
  function drawMini() {
    const p = api.pos(), S = mm.width, z = (me.car ? 0.62 : 1.05) * (mode === 'royale' ? 0.45 : 1), a = look.a, k = z / w.sx; mx.save(); mx.fillStyle = '#29332a'; mx.fillRect(0, 0, S, S); mx.translate(S / 2, S * 0.6); mx.rotate(a + Math.PI); mx.scale(z, z); mx.drawImage(w.mini, w.X0 - p.x, w.Z0 - p.z, w.mini.width / w.sx, w.mini.height / w.sz);
    if (path.length > 1) { mx.strokeStyle = '#ff2f4a'; mx.lineWidth = 7 / z ** 0.5; mx.lineJoin = 'round'; mx.beginPath(); mx.moveTo(0, 0); path.forEach(i => mx.lineTo(w.nodes[i].x - p.x, w.nodes[i].z - p.z)); mark && mx.lineTo(mark.x - p.x, mark.z - p.z); mx.stroke(); }
    const dot = (x, y, c, r = 5) => { mx.fillStyle = c; mx.strokeStyle = '#000'; mx.lineWidth = 1.5 / z; mx.beginPath(); mx.arc(x - p.x, y - p.z, r / z, 0, 7); mx.fill(); mx.stroke(); };
    dot(0, 20, '#ffb80a', 7); cops.forEach(c => dot(c.x, c.z, '#4aa8ff', 5)); sub?.dots?.(dot, mx, p, z); net.ghosts.forEach(q => dot(q.x, q.z, '#7dff9a', 5)); if (mark) { const dx = mark.x - p.x, dz = mark.z - p.z, l = Math.hypot(dx, dz), m = Math.min(l, S * 0.42 / z); dot(p.x + dx / (l || 1) * m, p.z + dz / (l || 1) * m, '#ff2f4a', 7); }
    mx.restore(); mx.save(); mx.translate(S / 2, S * 0.6); mx.rotate(a - (me.car ? me.car.a : me.a)); mx.fillStyle = '#fff'; mx.strokeStyle = '#000'; mx.lineWidth = 2; mx.beginPath(); mx.moveTo(0, -11); mx.lineTo(8, 9); mx.lineTo(0, 4); mx.lineTo(-8, 9); mx.closePath(); mx.fill(); mx.stroke(); mx.restore();
  }
  let envC = -99;
  function setLight(dt) {
    clock += dt; const n = TIMES.length; let t = clock % LEN.reduce((a, b) => a + b), i = 0; while (t > LEN[i]) { t -= LEN[i]; i++; } const a = TIMES[i], b = TIMES[(i + 1) % n], f0 = Math.max(0, (t / LEN[i] - 0.45) / 0.55), f = f0 * f0 * (3 - 2 * f0), o = {};
    for (const k of KEYS) o[k] = a[k] > 255 || b[k] > 255 ? ca.set(a[k]).lerp(cb.set(b[k]), f).getHex() : a[k] + (b[k] - a[k]) * f; o.d = a.d.map((v, j) => v + (b.d[j] - v) * f); const l = Math.hypot(...o.d); o.d = o.d.map(v => v / l * 95); if (o.d[1] < 24) o.d[1] = 24;
    U.night.value = o.night; U.vig.value = o.vig; o.fog = [250, 7000]; if (mode === 'royale') { o.storm = 0.35; o.fog = [150, 3500]; } light.set(o); scene.environmentIntensity = o.env; motes.visible = o.night > 0.4; far.forEach(q => { q.userData.n = Math.min(1, o.night); });
    if (!scene.environment || Math.abs(clock - envC) > 9) { envC = clock; app.skyEnv(scene, light.dome); }
  }
  const g = {
    scene, cam, api, town, me, look, story, royale, looks: true, get state() { return { mode, cars, traffic, peds, cops, heat, mark, path, sub, clock, spots }; },
    enter() {
      mode = app.worldMode || 'free'; dressApe(); cars.forEach(kill); cars = []; traffic.forEach(kill); traffic = []; cops.forEach(kill); cops = []; peds.forEach(p => scene.remove(p.o)); peds = []; heat = 0; me.car = null; npc.slice().forEach(api.dropPerson); setMark(null); sub?.stop?.(); sub = null; spots.forEach(s => { s.c = null; s.used = false; });
      net.leave(); music.bpm = 132; music.setMode('hub'); app.ui.hud('world'); app.ui.mission(''); app.ui.energy(0);
      const s = app.save.pos && mode === 'free' ? app.save.pos : null, r = onRoad(place('rathaus').x, place('rathaus').z); teleport(s ? s[0] : r.x + 3, s ? s[1] : r.z, dirOf(r)); if (!s) { spawn('kombi', r.x + Math.sin(dirOf(r)) * 9, r.z + Math.cos(dirOf(r)) * 9, dirOf(r)); }
      spawn('plane', -300, -146, 1.306); spawn('sport', 14, 74, 1.5); spawn('van', -14, 74, -1.5); setLight(0);
      if (mode === 'story') { sub = story; story.start(); } else if (mode === 'royale') { sub = royale; royale.start(); } else if (mode === 'online') { net.join(api); } else if (!started) app.ui.toast('Willkommen in Mendig! Tippe auf die Karte, um ein Ziel zu setzen', 4500); started = true;
    },
    leave() { sub?.stop?.(); sub = null; net.leave(); music.engine(0); U.vig.value = 1; if (mode === 'free') { const p = api.pos(); app.save.pos = [Math.round(p.x), Math.round(p.z)]; } },
    waypoint(x, z) { if (mode === 'free' || mode === 'online') setMark(x, z, 'Wegpunkt'); }, places: PLACES,
    turn(dx, dy) { look.a -= dx * 0.0058; look.p = Math.max(-0.15, Math.min(1.1, look.p + dy * 0.004)); look.idle = 0; },
    action() { if (sub?.blocked?.()) return; if (me.car) return; if (me.y < 0.05) { me.vy = 8.6; me.y = 0.06; music.sfx('jump'); me.emote = -1; } },
    use() { if (sub?.blocked?.()) return; if (me.car) { if (!sub?.stay?.()) leaveCar(); return; } if (near?.car) enterCar(near.car); else near?.go?.(); },
    fire(on) { if (sub?.fire) sub.fire(on); else if (on && me.car) music.sfx('horn'); else if (on) { me.emote = (me.emote + 1) % 4; } },
    update(dt, inp) {
      const b = music.beat, k = beatK(b); tick += dt; setLight(dt); const P = api.pos(), blocked = sub?.blocked?.(); look.idle += dt; bumpT -= dt;
      const ix = blocked ? 0 : inp.x, iy = blocked ? 0 : inp.y, il = Math.min(1, Math.hypot(ix, iy));
      if (me.car) {
        const c = me.car, hit = drive(c, { gas: -iy, steer: ix, brake: g.brake, climb: -iy }, dt, W); if (hit > 7 && bumpT <= 0) { bumpT = 0.3; crashFx(c.x, c.z, hit); if (hit > 15) alarm(0.15); }
        for (const o of cars0()) { if (o === c || c.y > 2) continue; const dx = o.x - c.x, dz = o.z - c.z, d = Math.hypot(dx, dz), R = (c.t.len + o.t.len) * 0.3; if (d < R && d > 0.01) { const nx = dx / d, nz = dz / d, v = Math.max(0, (c.vx - (o.k > 0 ? o.kx : o.vx || 0)) * nx + (c.vz - (o.k > 0 ? o.kz : o.vz || 0)) * nz); o.x += nx * (R - d); o.z += nz * (R - d); if (v > 2) { knock(o, nx * v * 0.95 + c.vx * 0.15, nz * v * 0.95 + c.vz * 0.15); c.vx -= nx * v * 0.45; c.vz -= nz * v * 0.45; c.v = c.vx * Math.sin(c.a) + c.vz * Math.cos(c.a); if (v > 5 && bumpT <= 0) { bumpT = 0.3; crashFx(c.x + nx * 2, c.z + nz * 2, v); if (traffic.includes(o)) alarm(0.35); if (cops.includes(o)) alarm(0.25); sub?.onRam?.(o, v); } } } }
        if (w.water(c.x, c.z) && c.y < 0.3) { crashFx(c.x, c.z, 20); const n = onRoad(c.x, c.z); c.place(n.x, n.z, dirOf(n)); app.ui.toast('Platsch! Zurück auf die Straße', 1800); }
        me.x = c.x; me.y = c.y; me.z = c.z; me.a = c.a; const r = Math.abs(c.v) / c.t.max; music.engine(1, c.t.fly ? 0.5 + r * 0.5 : (r * 3.3) % 1 * 0.6 + r * 0.4); if (look.idle > 0.9) { let d = c.a + (c.v < -2 ? 0 : 0) - look.a; d = Math.atan2(Math.sin(d), Math.cos(d)); look.a += d * Math.min(1, dt * 3.2); look.p += (0.24 - look.p) * Math.min(1, dt * 2); }
        ape.visible = ['trecker', 'plane'].includes(c.type); if (ape.visible) { ape.userData.sit(); ape.position.set(c.x + Math.sin(c.a) * (c.type === 'plane' ? -0.35 : -0.7), c.gy + (c.type === 'plane' ? 0.95 : 1), c.z + Math.cos(c.a) * (c.type === 'plane' ? -0.35 : -0.7)); ape.rotation.set(0, c.a, c.tilt * 0.6); }
      } else {
        ape.visible = true; const sp = (sub?.speed ?? 8.4), fx2 = Math.sin(look.a), fz = Math.cos(look.a), wx = (fx2 * -iy - fz * ix) * sp, wz = (fz * -iy + fx2 * ix) * sp; me.vx += (wx - me.vx) * Math.min(1, dt * 10); me.vz += (wz - me.vz) * Math.min(1, dt * 10); if (!sub?.move?.(dt, me)) { me.x += me.vx * dt; me.z += me.vz * dt; if (me.y > 0) { const glide = me.y > 6; me.vy = glide ? Math.max(me.vy - 22 * dt, -9) : me.vy - 24 * dt; me.y = Math.max(0, me.y + me.vy * dt); } }
        for (let i = 0; i < 4 && pushAll(me, 0.55, me.y) > 0.02; i++); if (w.solid(me.x, me.z, me.y)) { const n = onRoad(me.x, me.z); me.x = n.x; me.z = n.z; } if (w.water(me.x, me.z) && me.y < 0.2) { me.x -= me.vx * dt * 1.05; me.z -= me.vz * dt * 1.05; }
        for (const o of cars0()) { const dx = me.x - o.x, dz = me.z - o.z, d = Math.hypot(dx, dz) || 1; if (d < 1.75 && me.y < 1.4) { me.x = o.x + dx / d * 1.75; me.z = o.z + dz / d * 1.75; } }
        const v = Math.hypot(me.vx, me.vz), u = ape.userData; if (sub?.aim) { let d = sub.aim.a - me.a; me.a += Math.atan2(Math.sin(d), Math.cos(d)) * Math.min(1, dt * 18); } else if (v > 0.5) { let d = Math.atan2(me.vx, me.vz) - me.a; me.a += Math.atan2(Math.sin(d), Math.cos(d)) * Math.min(1, dt * 12); }
        me.phase += dt * v * 1.75; if (me.y > 0.05) { u.air(); u.setY(0); } else if (v > 0.6) { me.emote = -1; sub?.aim ? u.aim(me.phase, Math.min(1, v / 7)) : u.run(me.phase, Math.min(1, v / 7)); } else if (me.emote >= 0) u.dance(b, me.emote); else if (sub?.aim) u.aim(0, 0); else { u.run(0, 0); u.setY(k * 0.03); }
        ape.position.set(me.x, alt(me.x, me.z, me.y), me.z); ape.rotation.set(0, me.a, 0); if (look.idle > 2.2 && v > 3 && !sub?.aim) { let d = me.a - look.a; d = Math.atan2(Math.sin(d), Math.cos(d)); if (Math.abs(d) < 2.4) look.a += d * dt * 0.7; }
      }
      // Welt um den Spieler
      town.update(P.x, P.z, [2, 2, 3][app.tier()], 1); town.grass.visible = app.tier() > 0 && !(P.y > 25); town.grass.userData.at(P.x + Math.sin(look.a) * 17, P.z + Math.cos(look.a) * 17); light.follow(P.x + Math.sin(look.a) * 17, P.z + Math.cos(look.a) * 17, alt(P.x, P.z, P.y || 0)); const df = Math.hypot(P.x, P.z); fest.visible = df < 760; if (fest.visible) { st.userData.tick(); wheel.userData.tick(); } far.forEach((m, i) => { m.rotation.set(Math.sin(b * 0.12 + i * 1.7) * 0.4, 0, Math.cos(b * 0.1 + i) * 0.4); m.material.uniforms.a.value = (0.1 + k * 0.22) * m.userData.n; }); gate.material.opacity = 0.5 + k * 0.5; conf0.update(dt); fx0.update(dt);
      if (!me.car) music.setMode(df < 160 ? 'fest' : 'hub');
      const c = me.car; head.intensity = c && !c.t.fly ? 260 * Math.min(1, U.night.value) : 0; if (c) { const s = Math.sin(c.a), z = Math.cos(c.a); head.position.set(c.x + s * 1.6, c.gy + 1.1, c.z + z * 1.6); head.target.position.set(c.x + s * 14, H(c.x + s * 14, c.z + z * 14) + 0.2, c.z + z * 14); }
      if (mode !== 'royale') g.life(dt, P); else traffic.length && (traffic.forEach(kill), traffic = []);
      for (const o of cars0()) if (o.k > 0) { o.k -= dt; o.x += o.kx * dt; o.z += o.kz * dt; o.a += o.ks * dt; const f = Math.exp(-dt * 1.7); o.kx *= f; o.kz *= f; o.ks *= f; const p = { x: o.x, z: o.z }; if (pushAll(p, 1.2)) { o.x = p.x; o.z = p.z; o.kx *= -0.3; o.kz *= -0.3; } o.v = 0; o.vx = o.vz = 0; o.sync(0); } else if (o.fall) { o.y = Math.max(0, o.y - 14 * dt); if (!o.y) { o.fall = false; crashFx(o.x, o.z, 24); } o.sync(0); }
      sub?.update?.(dt, P); net.update(dt, api, b);
      // Was kann man hier tun?
      near = null; if (!me.car && !blocked) { let bd = 3.6; for (const o of cars0()) { const D = Math.hypot(o.x - me.x, o.z - me.z), d = D < 5 && o.type === sub?.want ? -1 : D; if (d < bd && !(o.k > 0) && sub?.cars !== false) { bd = d; near = { car: o, t: o.t.n }; } } near = sub?.near?.(me) || near; if (!near && mode !== 'royale' && Math.hypot(me.x, me.z - 66) < 3.6) near = { t: 'Festivalgelände', go: () => app.go('hub') }; }
      app.ui.use(me.car ? (sub?.stay?.() ? '' : 'Aussteigen') : near ? near.t : ''); app.ui.fireLabel(sub?.fireLabel || (me.car ? 'Hupe' : 'Tanzen'), me.car ? (me.car.t.fly ? 'Bremse' : 'Drift') : 'Springen');
      if (mark) { const d = Math.hypot(mark.x - P.x, mark.z - P.z); pillar.material.uniforms.k.value = Math.max(0, Math.min(1, (d - 9) / 25)); if (mark.label === 'Wegpunkt' && d < 12) { setMark(null); app.ui.toast('Ziel erreicht', 1200); } else if ((pathT -= dt) <= 0) { pathT = 1.6; path = d > 60 && !(me.car?.y > 5) ? w.route(w.near(P.x, P.z), w.near(mark.x, mark.z)) : []; } }
      if ((streetT -= dt) <= 0) { streetT = 1; street = w.street(P.x, P.z) || (df < 170 ? 'Festivalgelände' : ''); } if ((mapT -= dt) <= 0) { mapT = 0.07; drawMini(); }
      if (!sub?.hud?.()) app.ui.stats([[me.car ? 'km/h' : 'Bananen', me.car ? Math.round(Math.abs(me.car.v) * 3.6) : app.save.bananas], ...(heat > 0 ? [['Alarm', '★'.repeat(Math.ceil(heat))]] : []), ...(mark ? [['Entfernung', Math.hypot(mark.x - P.x, mark.z - P.z) > 950 ? (Math.hypot(mark.x - P.x, mark.z - P.z) / 1000).toFixed(1).replace('.', ',') + ' km' : Math.round(Math.hypot(mark.x - P.x, mark.z - P.z)) + ' m'] ] : [])]); app.ui.hint(street);
      // Kamera
      shake = Math.max(0, shake - dt * 1.8); app.fx(sub?.flash || 0, shake); const portrait = cam.aspect < 0.8, sp = me.car ? Math.abs(me.car.v) : 0, dist = (me.car ? (me.car.t.fly ? 12 : 7.4) + sp * 0.05 : sub?.camD ?? 5.4) * (portrait ? 1.22 : 1), hgt = me.car ? 1.5 : 1.7, _ = 0; tmp.set(P.x, (me.car ? P.gy : alt(P.x, P.z, P.y || 0)) + hgt, P.z);
      if (cam.userData.tx === undefined || cam.userData.snap) { eye.copy(tmp); cam.userData.tx = 1; cam.userData.snap = false; } eye.lerp(tmp, Math.min(1, dt * 16)); // Kamera hinter Hauswaenden: erst hoeher schwenken, dann naeher ran
      let dd = 0, lift = 0; for (const up of [0, 0.3, 0.55]) { const p = Math.min(1.1, look.p + up), c = Math.cos(p), s = Math.sin(p); let f = dist; for (let i = 1; i <= 12; i++) { const q = dist * i / 12, X = eye.x - Math.sin(look.a) * c * (q + 0.4), Z = eye.z - Math.cos(look.a) * c * (q + 0.4); if (w.solid(X, Z, eye.y + s * q - H(X, Z))) { f = dist * (i - 1) / 12; break; } } if (f > dd + 0.5) { dd = f; lift = up; } if (dd > dist * 0.7) break; } dd = Math.max(2.9, dd);
      cam.userData.lift = (cam.userData.lift || 0) + (lift - (cam.userData.lift || 0)) * Math.min(1, dt * 6); const pp = Math.min(1.1, look.p + cam.userData.lift), cpp = Math.cos(pp), cx = -Math.sin(look.a) * cpp, cz = -Math.cos(look.a) * cpp, cy = Math.sin(pp);
      cam.userData.d = (cam.userData.d ?? dd) + (dd - (cam.userData.d ?? dd)) * Math.min(1, dt * (dd < (cam.userData.d ?? dd) ? 20 : 4)); const q = cam.userData.d; cam.position.set(eye.x + cx * q + rnd(-1, 1) * shake * 0.2, Math.max(H(eye.x + cx * q, eye.z + cz * q) + 0.45, eye.y + cy * q), eye.z + cz * q); const side = sub?.aim ? 0.75 : 0, fw = 3 * (1 - cam.userData.lift); cam.position.x -= Math.cos(look.a) * side; cam.position.z += Math.sin(look.a) * side; cam.lookAt(eye.x + Math.sin(look.a) * fw - Math.cos(look.a) * side, eye.y + 0.25 - (look.p - 0.28) * 1.2, eye.z + Math.cos(look.a) * fw + Math.sin(look.a) * side);
      const fov = cam.userData.base + sp * 0.28; if (Math.abs(fov - cam.fov) > 0.05) { cam.fov += (fov - cam.fov) * Math.min(1, dt * 4); cam.updateProjectionMatrix(); }
    },
    life(dt, P) { // Parkende Autos, Verkehr, Fussgaenger, Security
      if ((g.lt = (g.lt || 0) - dt) <= 0) {
        g.lt = 0.4; for (const s of spots) { const d = Math.hypot(s.x - P.x, s.z - P.z); if (s.used) continue; if (d < 130 && !s.c && cars.length < 26) { const t = s.r < 0.6 ? 'kombi' : s.r < 0.78 ? 'van' : s.r < 0.92 ? 'sport' : 'trecker'; s.c = makeCar(t, s.r * 7.3 % 1); s.c.place(s.x, s.z, s.a); s.c.spot = s; scene.add(s.c.g); cars.push(s.c); } } cars = cars.filter(c => { const d = Math.hypot(c.x - P.x, c.z - P.z); if (c === me.car || (c.keep && d < 4000)) { c.g.visible = d < 420; return true; } if (d > 170) { kill(c); if (c.spot) c.spot.c = null; return false; } return true; });
        const ring = (lo, hi) => { for (let i = 0; i < 24; i++) { const n = w.nodes[Math.floor(Math.random() * w.nodes.length)], d = Math.hypot(n.x - P.x, n.z - P.z); if (d > lo && d < hi && n.e.some(e => e[2] < 5)) return n; } const l = w.nodes.filter(n => { const d = Math.hypot(n.x - P.x, n.z - P.z); return d > lo && d < hi && n.e.some(e => e[2] > 0 && e[2] < 5); }); return l.length ? pick(l) : null; };
        if (traffic.length < (app.tier() ? 11 : 6)) { const n = ring(110, 330); if (n) { const e = pick(n.e.filter(q => q[2] > 0 && q[2] < 5)); if (e) { const c = makeCar(pick(['kombi', 'kombi', 'kombi', 'sport', 'van', 'trecker'])); c.from = n; c.to = w.nodes[e[0]]; c.lane = e[2]; c.place(n.x, n.z, Math.atan2(c.to.x - n.x, c.to.z - n.z)); scene.add(c.g); traffic.push(c); } } }
        traffic = traffic.filter(c => { if (Math.hypot(c.x - P.x, c.z - P.z) > 400) { kill(c); return false; } return true; });
        if (peds.length < (app.tier() ? 11 : 5)) { const n = ring(25, 110); if (n) { const e = pick(n.e.filter(q => q[2] > 1)); if (e) { const o = makeApe(pick(LOOKS.slice(0, 8)), false, true); o.scale.setScalar(rnd(0.7, 0.85)); scene.add(o); peds.push({ o, x: n.x, z: n.z, y: 0, from: n, to: w.nodes[e[0]], s: Math.random() < 0.5 ? 1 : -1, ph: rnd(0, 6), v: rnd(1.4, 2.4), fly: 0, dance: Math.random() < 0.15 }); } } } peds = peds.filter(p => { if (Math.hypot(p.x - P.x, p.z - P.z) > 150) { scene.remove(p.o); return false; } return true; });
        const want = Math.ceil(heat); if (cops.length < want) { const n = ring(90, 200); if (n) { const c = makeCar('patrol'); c.place(n.x, n.z, 0); c.rt = 0; scene.add(c.g); cops.push(c); } } if (!want || cops.length > 3) { cops.forEach(kill); cops = []; }
      }
      for (const c of traffic) {
        if (c.k > 0) continue; const dx = c.to.x - c.from.x, dz = c.to.z - c.from.z, l = Math.hypot(dx, dz) || 1, ox = -dz / l * 1.55, oz = dx / l * 1.55, tx = c.to.x + ox, tz = c.to.z + oz; let d = Math.atan2(tx - c.x, tz - c.z) - c.a; d = Math.atan2(Math.sin(d), Math.cos(d)); let max = c.lane < 2 ? 17 : 11; if (Math.abs(d) > 0.4) max = 5;
        for (const o of [P, ...cars0(), ...peds]) { if (o === c) continue; const ax = o.x - c.x, az = o.z - c.z, f = ax * Math.sin(c.a) + az * Math.cos(c.a), s = Math.abs(ax * Math.cos(c.a) - az * Math.sin(c.a)); if (f > 0 && f < 9 && s < 1.7 && !(o.y > 3)) max = Math.min(max, Math.max(0, (f - 5) * 2)); }
        c.v += (max - c.v) * Math.min(1, dt * 2.5); c.steer = -d; c.a += Math.max(-2.4, Math.min(2.4, d * 4)) * dt * Math.min(1, c.v / 3); c.x += Math.sin(c.a) * c.v * dt; c.z += Math.cos(c.a) * c.v * dt; c.vx = Math.sin(c.a) * c.v; c.vz = Math.cos(c.a) * c.v; c.sync(dt);
        if (Math.hypot(tx - c.x, tz - c.z) < 3.4 || (tx - c.x) * dx + (tz - c.z) * dz < 0) { const o = c.to.e.filter(e => e[2] < 5 && w.nodes[e[0]] !== c.from), e = o.length ? pick(o) : c.to.e[0]; c.from = c.to; c.to = w.nodes[e[0]]; c.lane = e[2]; }
      }
      for (const p of peds) {
        const u = p.o.userData; if (p.fly > 0) { p.fly -= dt; p.vy -= 20 * dt; p.y = Math.max(0, p.y + p.vy * dt); p.x += p.fx * dt; p.z += p.fz * dt; if (!p.y) { p.fx *= 0.9; p.fz *= 0.9; } p.o.rotation.x = p.y > 0 ? p.o.rotation.x - dt * 9 : 0; if (p.fly <= 0) p.o.rotation.x = 0; p.o.position.set(p.x, H(p.x, p.z) + p.y, p.z); continue; }
        const c = me.car, d = Math.hypot(p.x - P.x, p.z - P.z); if (c && Math.abs(c.v) > 5 && c.y < 2) { if (d < 2) { p.fly = 2.4; p.vy = 7; p.fx = c.vx * 0.55; p.fz = c.vz * 0.55; fx.burst({ x: p.x, y: 1, z: p.z }, [C.banana, C.white, C.red], 14, 5); music.sfx('hurt'); alarm(0.5); continue; } const f = (p.x - c.x) * Math.sin(c.a) + (p.z - c.z) * Math.cos(c.a), s = (p.x - c.x) * Math.cos(c.a) - (p.z - c.z) * Math.sin(c.a); if (f > 0 && f < c.v * 0.9 && Math.abs(s) < 2.6) { p.x += Math.cos(c.a) * Math.sign(s || 1) * 8 * dt; p.z -= Math.sin(c.a) * Math.sign(s || 1) * 8 * dt; u.air(); p.o.position.set(p.x, H(p.x, p.z) + 0.3, p.z); continue; } }
        if (p.dance || (d < 7 && me.emote >= 0 && !me.car)) { u.dance(music.beat, p.dance ? 0 : me.emote); p.o.position.set(p.x, H(p.x, p.z), p.z); continue; }
        const dx = p.to.x - p.from.x, dz = p.to.z - p.from.z, l = Math.hypot(dx, dz) || 1, tx = p.to.x - dz / l * 4 * p.s, tz = p.to.z + dx / l * 4 * p.s, a = Math.atan2(tx - p.x, tz - p.z); p.x += Math.sin(a) * p.v * dt; p.z += Math.cos(a) * p.v * dt; pushAll(p, 0.5); p.ph += dt * p.v * 2.4; u.run(p.ph, 0.45); p.o.position.set(p.x, H(p.x, p.z), p.z); p.o.rotation.y = a; if (Math.hypot(tx - p.x, tz - p.z) < 1.5) { const e = pick(p.to.e); p.from = p.to; p.to = w.nodes[e[0]]; }
      }
      // Security: verfolgt ueber das Strassennetz, stellt den Spieler, wenn er steht
      let close = false; for (const c of cops) {
        if (c.k > 0) continue; const d = Math.hypot(P.x - c.x, P.z - c.z); if (d < 80) close = true; let tx = P.x, tz = P.z; if (d > 35) { if ((c.rt -= dt) <= 0) { c.rt = 1.2 + Math.random(); c.path = w.route(w.near(c.x, c.z), w.near(P.x, P.z)); c.pi = 1; } while (c.path && c.pi < c.path.length - 1 && Math.hypot(w.nodes[c.path[c.pi]].x - c.x, w.nodes[c.path[c.pi]].z - c.z) < 9) c.pi++; const n = c.path && w.nodes[c.path[c.pi]]; if (n) { tx = n.x; tz = n.z; } }
        let e = Math.atan2(tx - c.x, tz - c.z) - c.a; e = Math.atan2(Math.sin(e), Math.cos(e)); const far2 = d > 5.5; drive(c, { gas: far2 ? Math.abs(e) > 1.2 ? 0.4 : c.v > (d > 35 ? 27 : 20) ? 0 : 1 : -0.6, steer: Math.max(-1, Math.min(1, -e * 2)), brake: false }, dt, W); if (Math.abs(c.v) < 1 && far2) { c.stuck = (c.stuck || 0) + dt; if (c.stuck > 2) { const n = onRoad(c.x, c.z); c.place(n.x, n.z, Math.atan2(P.x - n.x, P.z - n.z)); c.stuck = 0; } } else c.stuck = 0;
        if (d < 6 && (!me.car || Math.abs(me.car.v) < 4) && !(me.y > 1)) busted += dt; }
      if (!close) { heat = Math.max(0, heat - dt * 0.055); busted = 0; } else busted = Math.max(0, busted - dt * 0.4);
      if (busted > 1.5) { busted = 0; heat = 0; cops.forEach(kill); cops = []; const f = Math.min(50, Math.floor(app.save.bananas * 0.1)); app.earn(-f); app.ui.toast(`Erwischt! ${f} Bananen Strafe`, 2600, true); const n = onRoad(place('rathaus').x, place('rathaus').z); if (mode !== 'story') teleport(n.x + 2, n.z, dirOf(n)); }
      npc.forEach(p => { if (p.s) p.s.rotation.y = look.a + Math.PI - p.o.rotation.y; if (!p.busy) p.o.userData.dance(music.beat, 2); });
    },
  };
  return g;
}
