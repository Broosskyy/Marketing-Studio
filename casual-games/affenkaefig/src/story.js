import * as T from 'three';
import { alt, groundH as H } from './geo.js';
import { C, E, M, mesh, box, cube, cyl, tor, speaker, halo, bananaGeo, lit, LOOKS } from './kit.js';
import { music } from './audio.js';

// Story: Team Stille hat dem Festival den Bass geklaut. Jede Mission ist eine Liste von Schritten.
const K = 'Kong Karl', F = 'DJ Flaute';
export const MISSIONS = [
  { n: 'Ankunft in Mendig', s: [{ talk: K, at: ['rathaus', 7, 3], l: ['Da bist du ja endlich! Ich bin Kong Karl, ich leite das Festival.', 'Morgen geht es auf dem Flugplatz los. Aber Team Stille ist in der Stadt. Die wollen, dass in Mendig nie wieder ein Bass läuft.', 'Schnapp dir den Wagen da drüben und fahr zum Flugplatz.'] }, { enter: 1, t: 'Steig in ein Auto' }, { goto: ['fest', 0, 52], r: 11, t: 'Fahr zum Festival auf dem Flugplatz' }, { say: K, l: ['Das ist sie: unsere Bühne. Nur ... hörst du was? Genau. Nichts. Irgendwer hat uns die Boxen geklaut!'] }] },
  { n: 'Boxen-Klau', s: [{ goto: ['cyriakus', 0, 0], r: 26, t: 'Fahr zur Kirche St. Cyriakus' }, { say: F, l: ['Zu spät, ihr Affen! Eure Boxen stehen jetzt in ganz Mendig verteilt. Viel Spaß beim Suchen. Leise.'] }, { collect: 'box', pts: [['cyriakus', 40, 30], ['rathaus', -60, 40], ['rathaus', 120, 160], ['dome', 70, 40], ['brau', -80, 90]], t: 'Sammle die fünf Boxen ein' }, { goto: ['brau', 0, 0], r: 24, t: 'Bring die Boxen zur Brauerei' }, { say: K, l: ['Stark! Eine fehlt aber noch, die größte. Und unsere Platten sind auch weg. Schau mal beim Lavakeller.'] }] },
  { n: 'Kellerbass', s: [{ goto: ['keller', 0, 0], r: 20, t: 'Fahr zum Lavakeller' }, { say: F, l: ['Dreißig Meter unter der Erde hört euch keiner. Ich werfe eure Platten jetzt einzeln weg!'] }, { collect: 'disc', time: 100, pts: [['keller', 25, 0], ['keller', 40, 45], ['keller', -20, 60], ['keller', -70, 30], ['keller', -50, -40], ['keller', 20, -60], ['keller', 80, -30]], t: 'Fang die sieben Platten' }, { say: K, l: ['Du hast sie alle! Aber Flaute haut mit dem Van ab. Hinterher!'] }] },
  { n: 'Hinterher!', s: [{ enter: 1, t: 'Steig in ein Auto', give: 'sport' }, { chase: 4, t: 'Ramme Flautes Van' }, { say: F, l: ['Mein schöner Van! Na wartet. Ohne Strom läuft bei euch morgen gar nichts!'] }] },
  { n: 'Strom für die Stage', s: [{ enter: 1, t: 'Steig in ein Auto' }, { collect: 'gen', time: 210, pts: [['rathaus', 0, 0], ['dome', 0, 0], ['brau', 0, 0], ['keller', 60, 60], ['cyriakus', 0, 0]], t: 'Schalte die fünf Generatoren ein' }, { say: K, l: ['Es werde Licht! Jetzt brauchen wir nur noch den Goldenen Bass. Flaute hat ihn über dem Laacher See versteckt. Ja, darüber. An Ballons.'] }] },
  { n: 'Über den Laacher See', s: [{ goto: ['bahn', 0, -26], r: 16, t: 'Komm zum Doppeldecker an der Landebahn', fly: 1 }, { enter: 'plane', t: 'Steig in den Doppeldecker' }, { rings: [[200, 60, -290], [-300, 80, -900], [-1100, 95, -1700], [-1900, 105, -2700], [-2600, 110, -3700], [-3000, 90, -4700], [-3000, 60, -5400]], t: 'Flieg durch die Ringe zum See' }, { say: K, l: ['Du hast den Goldenen Bass! Komm zurück. Schnell, hier ticken komische Kisten!'] }] },
  { n: 'Bassbomben', s: [{ start: ['fest', 0, 80] }, { defuse: [['fest', 30, 60], ['fest', -45, 60], ['fest', 60, -10], ['fest', -75, -40]], time: 100, t: 'Entschärfe die vier Bassbomben' }, { say: F, l: ['Unmöglich! Wie könnt ihr so schnell sein, wenn ihr die ganze Zeit tanzt?'] }] },
  { n: 'Der Drop', s: [{ start: ['rathaus', 6, 0], give: 'sport' }, { say: K, l: ['Mendig ist wach, 9.000 Affen warten. Bring den Goldenen Bass zur Bühne, bevor es zu spät ist!'] }, { goto: ['fest', 0, 52], r: 11, time: 170, t: 'Bring den Goldenen Bass zum Festival' }, { finale: 1 }] },
];

export function makeStory(api) {
  const { scene, app, me } = api; let mi = 0, si = 0, step, items = [], karl, timer = 0, foe, state = '', wait = 0, prog = 0, dlg = false, on = false;
  const at = ([id, dx = 0, dz = 0], road = true) => { const p = api.place(id), x = p.x + dx, z = p.z + dz; if (id === 'fest' || id === 'bahn' || !road) return { x, z }; const n = api.onRoad(x, z); return { x: n.x, z: n.z }; };
  const M3 = {
    box: () => { const s = speaker(1.2, 2, 1); return s; }, disc: () => mesh([cyl(1, 1, 0.08, 32, M(0x0c0c10, 0.15, 0.4), 0, 1.4, 0, Math.PI / 2), cyl(0.36, 0.36, 0.1, 24, E(C.red, 2), 0, 1.4, 0, Math.PI / 2)]),
    gen: () => mesh([box(1.8, 1.2, 1.1, M(C.banana, 0.4), 0, 0.7, 0), box(0.5, 0.4, 0.06, E(C.red, 4), 0.4, 0.8, 0.57), cyl(0.09, 0.09, 0.8, 8, C.steel, -0.6, 1.6, 0)]), ring: () => mesh([tor(9, 0.55, E(C.banana, 4), 0, 0, 0)]),
    bomb: () => mesh([box(1.6, 0.7, 1.1, M(0x1a1a1f, 0.4, 0.4), 0, 0.35, 0), cube(0.7, 0.06, 0.5, { c: C.red, s: [0.4, 0, -10] }, 0.3, 0.73, 0), cyl(0.3, 0.3, 0.16, 20, C.steel, -0.4, 0.76, 0), tor(3, 0.07, E(C.red, 4), 0, 0.1, 0, Math.PI / 2)]),
  };
  const put = (k, p, y = 0) => { const o = M3[k](); o.position.set(p.x, alt(p.x, p.z, y), p.z); const h = halo(C.banana, 7, 0.5); h.position.y = k === 'ring' ? 0 : 1.4; o.add(h); scene.add(o); items.push({ o, x: p.x, y, z: p.z, k, d: 0 }); }, clear = () => { items.forEach(i => scene.remove(i.o)); items = []; if (foe) { api.removeCar(foe); foe = null; } };
  const target = () => { const p = api.pos(), l = items.slice().sort((a, b) => step.rings ? 0 : Math.hypot(a.x - p.x, a.z - p.z) - Math.hypot(b.x - p.x, b.z - p.z)); if (l[0]) api.setMark(l[0].x, l[0].z, 'm'); };
  const say = (n, l, cb) => { dlg = true; app.ui.dialog(n, l, () => { dlg = false; cb(); }); };
  function next() { si++; if (si >= MISSIONS[mi].s.length) return done(); begin(); }
  function done() { clear(); api.setMark(null); api.clearHeat(); app.earn(100 + mi * 25); music.sfx('drop'); const p = api.pos(); api.conf.burst(p.x, (p.y || 0) + 2, p.z, 6); app.ui.toast(`Mission geschafft! +${100 + mi * 25} Bananen`, 2800, true); app.save.story = Math.max(app.save.story || 0, mi + 1); app.persist(); mi++; si = 0; state = ''; app.ui.mission(''); if (mi < MISSIONS.length) wait = 3.2; else { on = false; app.ui.mission('Story geschafft! Mendig gehört dir.'); } }
  function fail(t) { clear(); app.ui.toast(t, 2600, true); state = ''; wait = 2.6; si = Math.max(0, MISSIONS[mi].s.findIndex((s, i) => i <= si && (s.collect || s.defuse || s.chase || s.start || s.time) && (s === step || s.start))); }
  function begin() {
    step = MISSIONS[mi].s[si]; state = 'run'; prog = 0; timer = step.time || 0; if (karl) { api.dropPerson(karl); karl = null; } const S = step;
    if (S.start) { const p = at(S.start), n = api.onRoad(p.x, p.z); api.teleport(p.x, p.z, S.start[0] === 'fest' ? Math.PI : api.dirOf(n)); if (S.give) { const a = api.dirOf(n); api.enterCar(api.spawn(S.give, p.x, p.z, a)); } return next(); }
    if (S.talk) { const n = api.onRoad(at(S.at).x, at(S.at).z), a = api.dirOf(n), p = { x: n.x + Math.sin(a) * 5 + 4.5, z: n.z + Math.cos(a) * 5 }; api.pushAll(p, 1); karl = api.person('circus', p.x, p.z, a + Math.PI, K); api.setMark(karl.x, karl.z, 'm'); app.ui.mission('Sprich mit Kong Karl', MISSIONS[mi].n); return; }
    if (S.say) return say(S.say, S.l, next);
    if (S.enter) { if (me.car && (S.enter === 1 || me.car.type === S.enter)) return next(); api.setMark(null); if (S.give) { const n = api.onRoad(me.x + 8, me.z), a = api.dirOf(n), c = api.spawn(S.give, n.x, n.z, a); api.setMark(c.x, c.z, 'm'); } if (S.enter === 1 && !S.give && !api.hasCar(q => q.type !== 'plane' && Math.hypot(q.x - me.x, q.z - me.z) < 60)) { const n = api.onRoad(me.x + 6, me.z), c = api.spawn('kombi', n.x, n.z, api.dirOf(n)); api.setMark(c.x, c.z, 'm'); }
      if (S.enter === 'plane') { const p = at(['bahn', 0, -26]); if (!api.hasCar(q => q.type === 'plane' && Math.hypot(q.x - p.x, q.z - p.z) < 40)) api.spawn('plane', p.x, p.z, 1.306); api.setMark(p.x, p.z, 'm'); } }
    if (S.goto) { const p = at(S.goto); api.setMark(p.x, p.z, 'm'); }
    if (S.collect) { S.pts.forEach(p => put(S.collect, at(p))); target(); }
    if (S.defuse) { S.defuse.forEach(p => put('bomb', at(p))); target(); }
    if (S.rings) { S.rings.forEach(([x, y, z], i) => { put('ring', { x, z }, y); const n = S.rings[i + 1] || [x, y, z - 1], o = items[i].o; o.lookAt(n[0], alt(n[0], n[2], n[1]), n[2]); o.visible = i < 3; }); target(); }
    if (S.chase) { const p = api.pos(), n = api.onRoad(p.x + 45, p.z + 25); foe = api.spawn('van', n.x, n.z, api.dirOf(n)); foe.from = n; foe.to = api.w.nodes[n.e[0][0]]; foe.hits = 0; api.setMark(foe.x, foe.z, 'm'); }
    if (S.finale) { api.setMark(null); api.setTime(600); api.leaveCar(); prog = 0.001; say(K, ['Mendig, seid ihr bereit?!', 'Du hast den Bass zurückgebracht. Dieser Drop gehört dir!'], () => { music.restart('run', 140); music.beat = 40; music.sync(); prog = 1; }); }
    if (S.t) app.ui.mission(S.t, MISSIONS[mi].n);
  }
  return {
    get info() { return { mi, si, step, items, foe, timer, on, dlg, wait }; }, flash: 0,
    start(i) { on = true; clear(); mi = i ?? app.storyFrom ?? Math.min(app.save.story || 0, MISSIONS.length - 1); app.storyFrom = null; si = 0; wait = 0.6; state = ''; }, stop() { on = false; clear(); if (karl) api.dropPerson(karl); karl = null; api.setMark(null); app.ui.mission(''); app.ui.dialog(null); dlg = false; },
    get want() { return state && step?.enter; }, blocked: () => dlg, near: p => karl && Math.hypot(p.x - karl.x, p.z - karl.z) < 3.4 ? { t: 'Reden', go: () => say(step.talk, step.l, next) } : null,
    onRam(o, v) { if (o === foe && v > 5) { foe.hits++; app.ui.toast(`Treffer ${foe.hits}/${step.chase}`, 1000); if (foe.hits >= step.chase) { api.fx.burst(foe, [C.red, C.white, C.banana], 60, 11); api.shake(1); clear(); next(); } } },
    dots(dot) { items.forEach(i => dot(i.x, i.z, '#ffb80a', 5)); if (foe) dot(foe.x, foe.z, '#ff2f4a', 7); },
    skip() { if (state === 'run' && !dlg) { clear(); next(); } },
    update(dt) {
      if (!on || dlg) return; if (!state) { if ((wait -= dt) <= 0) { app.ui.toast(`Mission ${mi + 1}: ${MISSIONS[mi].n}`, 2600, true); begin(); } return; } const S = step, p = api.pos(), d = (a, y) => Math.hypot(a.x - p.x, a.z - p.z, y ? a.y - (p.y || 0) : 0);
      if (timer > 0) { timer -= dt; app.ui.mission(S.t, `${MISSIONS[mi].n} · ${Math.max(0, Math.ceil(timer))} s`); if (timer <= 0) return fail('Zeit abgelaufen! Nochmal'); }
      items.forEach((i, n) => { if (i.k === 'disc' || i.k === 'box') { i.o.rotation.y += dt * 2; i.o.position.y = H(i.x, i.z) + Math.sin(music.beat * Math.PI) * 0.12 + 0.12; } });
      if (S.enter && me.car && (S.enter === 1 || me.car.type === S.enter)) return next();
      if (S.goto && d(api.mark) < S.r && !(p.y > 6)) return next();
      if (S.collect) { const i = items.findIndex(q => d(q) < (me.car ? 5 : 2.4)); if (i >= 0) { const q = items[i]; api.fx.burst(q, [C.banana, C.white], 14, 5); scene.remove(q.o); items.splice(i, 1); music.sfx('beat'); const n = S.pts.length; app.ui.toast(`${n - items.length}/${n}`, 900); if (!items.length) return next(); target(); } }
      if (S.defuse) for (const q of items) { if (d(q) < 3.2 && !me.car) { q.d += dt; app.ui.energy(q.d / 2); if (Math.floor(q.d * 6) !== Math.floor((q.d - dt) * 6)) music.sfx('tick'); if (q.d > 2) { scene.remove(q.o); items = items.filter(z => z !== q); music.sfx('beat'); app.ui.energy(0); app.ui.toast(`Entschärft! Noch ${items.length}`, 1100); if (!items.length) return next(); target(); break; } } else if (q.d) { q.d = 0; app.ui.energy(0); } }
      if (S.rings && items[0] && d(items[0], 1) < 14) { scene.remove(items[0].o); items.shift(); music.sfx('coin'); items.slice(0, 3).forEach(q => { q.o.visible = true; }); app.ui.toast(`Ring ${S.rings.length - items.length}/${S.rings.length}`, 900); if (!items.length) return next(); target(); }
      if (S.chase && foe) { api.setMark(foe.x, foe.z, 'm'); if (!(foe.k > 0)) { const c = foe, tx = c.to.x, tz = c.to.z; let e = Math.atan2(tx - c.x, tz - c.z) - c.a; e = Math.atan2(Math.sin(e), Math.cos(e)); const dist = d(c), max = Math.abs(e) > 0.5 ? 6 : dist > 120 ? 9 : 21; c.v += (max - c.v) * Math.min(1, dt * 1.6); c.a += Math.max(-3, Math.min(3, e * 5)) * dt; c.x += Math.sin(c.a) * c.v * dt; c.z += Math.cos(c.a) * c.v * dt; c.vx = Math.sin(c.a) * c.v; c.vz = Math.cos(c.a) * c.v; c.sync(dt); if (Math.hypot(tx - c.x, tz - c.z) < 4) { const o = c.to.e.filter(q => q[2] < 5 && api.w.nodes[q[0]] !== c.from).map(q => api.w.nodes[q[0]]).sort((a, b) => Math.hypot(b.x - p.x, b.z - p.z) - Math.hypot(a.x - p.x, a.z - p.z)), n = o[0] || c.from; c.from = c.to; c.to = n; } } }
      if (S.finale && prog) { prog += dt; const b = music.beat; if (b > 48 && prog < 100) { prog = 100; music.sfx('drop'); api.shake(1); app.fx(1, 1); api.st.userData.fire(); for (let i = 0; i < 3; i++) api.fx.burst({ x: (i - 1) * 9, y: 5, z: -4 }, [C.red, C.banana, C.white], 60, 16); api.conf.burst(0, 6, 10, 20); me.emote = 0; app.ui.toast('DROP!', 2500, true); } if (prog > 109) { if (!app.save.owned.includes('super')) { app.save.owned.push('super'); app.ui.toast('Neuer Look freigeschaltet: Super-Affe', 4000, true); } prog = 0; music.setMode('fest'); return next(); } }
    },
  };
}
