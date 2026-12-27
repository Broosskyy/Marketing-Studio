import '@fontsource/bowlby-one/latin-400.css';
import '@fontsource/barlow/latin-500.css';
import '@fontsource/barlow/latin-700.css';
import './style.css';
import * as T from 'three';
import { GEO, loadGeo } from './geo.js';
import { music } from './audio.js';
import { LOOKS, RARE, SHELLS, crowdTick } from './kit.js';
import { Gfx } from './gfx.js';
import { WORLDS } from './worlds.js';
import { makeHub } from './hub.js';
import { makeRunner } from './runner.js';
import { makeArena } from './arena.js';
import { makeFest } from './fest.js';
import { makeWorld } from './world.js';
import { MISSIONS } from './story.js';
import { net } from './net.js';

const $ = id => document.getElementById(id), KEY = 'affenkaefig-v1';
const fresh = { bananas: 0, best: { runner: 0, arena: 0, royale: 0 }, found: [], look: 'classic', owned: ['classic'], fest: null, muted: false, q: 'auto', tier: 2, story: 0, wins: 0, pos: null };
let save = structuredClone(fresh);
try { const s = JSON.parse(localStorage.getItem(KEY)); if (s) save = { ...save, ...s, best: { ...save.best, ...s.best } }; } catch { /* privater Modus: ohne Speicherstand spielen */ }
const persist = () => { try { localStorage.setItem(KEY, JSON.stringify(save)); } catch { /* s. o. */ } };

const gfx = new Gfx($('view')), renderer = gfx.r, forced = new URLSearchParams(location.search).get('q');
let started = false;
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; };

let toastT, popT, statSig = '';
const ui = {
  hud(m) { document.body.dataset.mode = m; statSig = ''; $('stats').replaceChildren(); $('lives').replaceChildren(); $('hint').textContent = ''; $('panel').hidden = m !== 'fest'; ui.zone(null); gfx.flash = gfx.kick = 0; $('wallet').textContent = save.bananas; },
  stats(list, lives) {
    const sig = JSON.stringify([list, lives]); if (sig === statSig) return; statSig = sig;
    $('stats').replaceChildren(...list.map(([k, v]) => { const d = el('div'); d.append(el('b', '', v), el('span', '', k)); return d; }));
    if (lives !== undefined) { $('lives').replaceChildren(...[0, 1, 2].map(i => el('i', i < lives ? 'on' : ''))); $('lives').setAttribute('aria-label', `${lives} Leben`); }
  },
  zone(z) { $('zone').hidden = !z; if (z) { $('zoneT').textContent = z.t; $('zoneS').textContent = z.s; } },
  mission(t, h = '') { $('mission').hidden = !t; $('missionT').textContent = t; $('missionH').textContent = h; },
  use(t) { $('use').hidden = !t; if ($('use').textContent !== t) $('use').textContent = t; },
  fireLabel(f, j) { if ($('fire').textContent !== f) $('fire').textContent = f; if ($('jump').textContent !== j) $('jump').textContent = j; },
  dialog(name, lines, cb) {
    if (!name) { $('dlgBox').hidden = true; return; } let i = 0; const show = () => { $('dlgN').textContent = name; $('dlgT').textContent = lines[i]; }; show(); $('dlgBox').hidden = false; $('dlgGo').focus({ preventScroll: true });
    $('dlgGo').onclick = () => { if (++i < lines.length) show(); else { $('dlgBox').hidden = true; $('dlgGo').blur(); cb(); } };
  },
  setGuides(zs) { $('guides').replaceChildren(...zs.map(z => { const b = el('button', '', z.t); b.onclick = () => app.go(z.go); return b; })); },
  guides(list) {
    const w = innerWidth, h = innerHeight;
    const btn = [...$('guides').children]; btn.forEach((b, i) => { b.hidden = list[i] === null; });
    for (const right of [false, true]) {
      const side = btn.map((b, i) => ({ b, a: list[i] })).filter(q => q.a !== null && Math.cos(q.a) > 0 === right)
        .map(q => ({ ...q, y: Math.max(100, Math.min(h - 200, h * (0.5 + 0.3 * Math.sin(q.a)))) })).sort((p, q) => p.y - q.y);
      for (let i = side.length - 2; i >= 0; i--) side[i].y = Math.min(side[i].y, side[i + 1].y - 50); // nie uebereinander
      side.forEach(({ b, y }) => { b.className = right ? 'r' : 'l'; b.style.transform = `translate(${right ? w - b.offsetWidth : 0}px,${y}px)`; });
    }
  },
  toast(t, ms = 2200, big = false) { const e = $('toast'); e.textContent = t; e.className = big ? 'on big' : 'on'; clearTimeout(toastT); toastT = setTimeout(() => { e.className = ''; }, ms); },
  pop(t, n) { const e = $('pop'); e.textContent = n > 1 ? `${t} ${n}` : t; e.classList.remove('on'); void e.offsetWidth; e.classList.add('on'); clearTimeout(popT); popT = setTimeout(() => e.classList.remove('on'), 500); },
  energy(v) { $('superBar').style.transform = `scaleX(${v})`; $('super').classList.toggle('on', v >= 1); $('super').disabled = v < 1; },
  pulse(b) { $('pulse').style.transform = `scale(${0.55 + (1 - (b - Math.floor(b))) * 0.45})`; },
  hint(t) { if ($('hint').textContent !== t) $('hint').textContent = t; },
  panel(v, money, cb) {
    const p = $('panel'), head = el('header'); head.append(el('h2', '', v.title)); if (v.close) { const c = el('button', 'x', 'Zurück'); c.onclick = () => cb('close'); head.append(c); }
    const row = el('div', 'items'); for (const i of v.items) { const b = el('button', 'item'); b.dataset.cost = i.cost; b.dataset.id = i.id; b.append(el('b', '', i.n), el('span', '', i.d)); if (i.cost) b.append(el('em', '', i.cost.toLocaleString('de-DE') + ' €')); b.onclick = () => cb(i.id); row.append(b); }
    p.replaceChildren(head, ...(v.text ? [el('p', '', v.text)] : []), row); ui.afford(money);
  },
  afford(m) { document.querySelectorAll('#panel .item').forEach(b => { b.disabled = +b.dataset.cost > m; }); },
};

const app = {
  save, ui, persist, running: () => started, look: () => LOOKS.find(l => l.id === save.look) || LOOKS[0],
  earn(n) { save.bananas += n; $('wallet').textContent = save.bananas; persist(); },
  startWorld: 0, worldMode: 'free', tier: () => gfx.tier, skyEnv: (s, d) => gfx.skyEnv(s, d), refreshTier: () => setTier(gfx.tier), fx(f, k) { gfx.flash = f * 0.75; gfx.kick = k; },
  go(m) { if (['story', 'royale', 'free', 'online'].includes(m)) { if (m === 'online' && !net.available) return open('onlineBox'); app.worldMode = m; return switchTo('world'); } if (m === 'storyList') return storyList(); if (m === 'runner' && !$('worldBox').contains(document.activeElement)) return worlds(); if (m === 'shop') return shop(); if (m === 'tickets') return open('ticketsBox'); switchTo(m); },
  finish(m, r) {
    const rec = r.score > save.best[m]; if (rec) save.best[m] = r.score; app.earn(r.coins); music.setMode('hub');
    setTimeout(() => { if (cur !== modes[m === 'royale' ? 'world' : m]) return; $('endT').textContent = r.title ? r.title : rec ? 'Neuer Rekord!' : m === 'arena' ? 'Zeit ist um' : 'Raus aus dem Takt'; $('endScore').textContent = r.score.toLocaleString('de-DE'); $('endInfo').textContent = r.info; $('endCoins').textContent = `+${r.coins} Bananen · Rekord ${save.best[m].toLocaleString('de-DE')}`; open('endBox'); }, m === 'royale' ? 2600 : 900);
  },
};
const modes = {}, makers = { hub: makeHub, runner: makeRunner, arena: makeArena, fest: makeFest, world: makeWorld };
let cur, curName, paused = false;
let hop = 0;
function switchTo(m) {
  const my = ++hop, F = $('fade'); F.classList.add('on');
  if (m === 'world' && !GEO.ready) { // Mendig nachladen, mit Anzeige
    F.textContent = 'Mendig wird geladen …'; loadGeo().then(() => { F.textContent = 'Häuser werden gebaut …'; if (my === hop) switchTo(m); }, () => { F.textContent = ''; if (my !== hop) return; F.classList.remove('on'); ui.toast('Mendig konnte nicht geladen werden. Bitte Verbindung prüfen', 3500, true); if (curName === 'hub') { closeAll(); ui.hud('hub'); } }); return;
  }
  setTimeout(() => { if (my !== hop) return; closeAll(); cur?.leave?.(); const isNew = !modes[m]; modes[m] ||= makers[m](app); cur = modes[m]; curName = m; resize(); gfx.flash = gfx.kick = 0; cur.enter(); if (isNew) setTier(gfx.tier); last = performance.now(); F.classList.remove('on'); setTimeout(() => { if (my === hop) F.textContent = ''; }, 300); }, 180);
}
function open(id) { closeAll(); $(id).hidden = false; $(id).querySelector('button,a')?.focus({ preventScroll: true }); if (id === 'pauseBox') { paused = true; music.pause(true); } }
function closeAll() { document.querySelectorAll('.box').forEach(b => { b.hidden = true; }); if (paused) { paused = false; music.pause(false); } }
function storyList() {
  const n = Math.min(save.story || 0, MISSIONS.length); $('missions').replaceChildren(...MISSIONS.map((m, i) => { const b = el('button', 'item' + (i === n ? ' sel' : '')); b.append(el('b', '', `${i + 1}. ${m.n}`), el('span', '', i < n ? 'Geschafft, nochmal spielen' : i === n ? 'Weiterspielen' : 'Noch gesperrt')); b.disabled = i > n; b.onclick = () => { app.storyFrom = i; app.go('story'); }; return b; })); open('storyBox');
}
function bigMap() { // Karte: antippen setzt ein Ziel
  const W = modes.world, w = W.api.w, c = $('bigmap'), x = c.getContext('2d'), V = bigMap.all ? [w.box[0], w.box[2], w.box[1] - w.box[0]] : [-3300, -2700, 4400], k = c.width / V[2], P = W.api.pos(); x.fillStyle = '#29332a'; x.fillRect(0, 0, c.width, c.height); x.drawImage(w.mini, (w.X0 - V[0]) * k, (w.Z0 - V[1]) * k, w.mini.width / w.sx * k, w.mini.height / w.sz * k);
  const dot = (a, b, col, r) => { x.fillStyle = col; x.strokeStyle = '#000'; x.lineWidth = 3; x.beginPath(); x.arc((a - V[0]) * k, (b - V[1]) * k, r, 0, 7); x.fill(); x.stroke(); }; const F = Math.round(14 * c.width / (c.getBoundingClientRect().width || 330)); x.font = `700 ${F}px Barlow`; x.textAlign = 'center'; const used = [];
  W.places.forEach(p => { const X = (p.x - V[0]) * k, Y = (p.z - V[1]) * k; if (X < 0 || Y < 0 || X > c.width || Y > c.height) return; dot(p.x, p.z, '#ffb80a', 10); const tw = x.measureText(p.n).width / 2 + 8, tx = Math.max(tw, Math.min(c.width - tw, X)); let ty = Y - 18; while (used.some(u => Math.abs(u[1] - ty) < F && Math.abs(u[0] - tx) < u[2] + tw)) ty -= F; used.push([tx, ty, tw]); x.lineWidth = 6; x.strokeStyle = '#140c12'; x.strokeText(p.n, tx, ty); x.fillStyle = '#fff'; x.fillText(p.n, tx, ty); });
  if (W.state.mark) dot(W.state.mark.x, W.state.mark.z, '#ff2f4a', 13); dot(P.x, P.z, '#fff', 13); c.onclick = e => { const r = c.getBoundingClientRect(), s = V[2] / r.width; W.waypoint(V[0] + (e.clientX - r.left) * s, V[1] + (e.clientY - r.top) * s); bigMap(); }; $('zoomMap').textContent = bigMap.all ? 'Nur Mendig zeigen' : 'Auch Laacher See zeigen';
}
function worlds() {
  $('worlds').replaceChildren(...WORLDS.map((w, i) => { const b = el('button', 'item world'); const c = x => '#' + (x ?? 0x3a1420).toString(16).padStart(6, '0'); b.style.background = `linear-gradient(150deg, ${c(w.sky.top ?? 0x080a1c)}, ${c(w.sky.hor)} 62%, ${c(w.a)} 63%, ${c(w.a)} 69%, #17151b 70%)`; b.append(el('b', '', w.n)); b.onclick = () => { app.startWorld = i; switchTo('runner'); }; return b; })); open('worldBox');
}
function shop() {
  $('looks').replaceChildren(...LOOKS.map(l => {
    const own = save.owned.includes(l.id), b = el('button', 'item' + (save.look === l.id ? ' sel' : '')), sw = el('i', 'fur'); sw.style.background = '#' + l.fur.toString(16).padStart(6, '0');
    const rar = el('small', '', RARE[l.r][0]); rar.style.color = RARE[l.r][1]; b.style.borderBottom = `5px solid ${RARE[l.r][1]}`; b.append(sw, rar, el('b', '', l.name), el('span', '', save.look === l.id ? 'Angezogen' : own ? 'Anziehen' : `${l.cost} Bananen`)); b.disabled = !own && save.bananas < l.cost;
    b.onclick = () => { if (!own) { save.bananas -= l.cost; save.owned.push(l.id); } save.look = l.id; app.earn(0); music.sfx('beat'); modes.hub.enter(); shop(); }; return b;
  })); open('shopBox');
}

// ---------- Eingabe: Wischen, Joystick, Tasten ----------
const inp = { x: 0, y: 0 }, keys = new Set(); let stick = null, sw = null, lk = null;
const busy = () => [...document.querySelectorAll('.box')].some(b => !b.hidden);
$('view').addEventListener('pointerdown', e => {
  music.unlock(); if (!cur || busy()) return; $('view').setPointerCapture?.(e.pointerId);
  if (cur.looks && (e.pointerType === 'mouse' || e.clientX > innerWidth * 0.5)) { lk ||= { id: e.pointerId, x: e.clientX, y: e.clientY }; return; }
  if (curName === 'hub' || curName === 'arena' || cur.looks) { if (!stick) { stick = { id: e.pointerId, x: e.clientX, y: e.clientY }; $('stick').style.cssText = `display:block;left:${e.clientX}px;top:${e.clientY}px`; $('knob').style.transform = ''; } }
  else sw = { id: e.pointerId, x: e.clientX, y: e.clientY };
});
addEventListener('pointermove', e => {
  if (lk?.id === e.pointerId) { cur.turn?.(e.clientX - lk.x, e.clientY - lk.y); lk.x = e.clientX; lk.y = e.clientY; }
  if (stick?.id === e.pointerId) { let dx = e.clientX - stick.x, dy = e.clientY - stick.y; const l = Math.hypot(dx, dy), k = Math.min(1, 52 / (l || 1)); dx *= k; dy *= k; stick.vx = dx / 52; stick.vy = dy / 52; $('knob').style.transform = `translate(${dx}px,${dy}px)`; }
  if (sw?.id === e.pointerId && curName === 'runner') { const dx = e.clientX - sw.x, dy = e.clientY - sw.y; if (Math.max(Math.abs(dx), Math.abs(dy)) > 26) { cur.swipe(Math.abs(dx) > Math.abs(dy) ? dx < 0 ? 'left' : 'right' : dy < 0 ? 'up' : 'down'); sw = null; } }
});
const release = e => {
  if (lk?.id === e.pointerId) lk = null;
  if (stick?.id === e.pointerId) { stick = null; $('stick').style.display = 'none'; }
  if (sw?.id === e.pointerId) { if (e.type === 'pointerup' && curName === 'fest') cur.tap(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); sw = null; }
};
addEventListener('pointerup', release); addEventListener('pointercancel', release);
const DIR = { ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right', ArrowUp: 'up', KeyW: 'up', ArrowDown: 'down', KeyS: 'down' };
addEventListener('keydown', e => {
  if (e.repeat || !started) return; if (e.code === 'Escape' && cur) { if (!$('endBox').hidden || !$('dlgBox').hidden) return; busy() ? closeAll() : curName !== 'hub' && open('pauseBox'); return; }
  if (busy() || !cur) return; if (curName === 'world') { if (e.code === 'KeyE') return cur.use(); if (e.code === 'KeyF') return cur.fire(true); if (e.code === 'KeyM') return $('mini').click(); if (e.code === 'Space') cur.brake = true; } if (e.code === 'KeyQ' || e.code === 'KeyF') { cur.super?.(); return; } if (e.code === 'KeyT' && curName === 'hub') { $('emote').click(); return; } const d = DIR[e.code]; if (d) { keys.add(d); if (curName === 'runner') cur.swipe(d); e.preventDefault(); }
  if ((e.code === 'Space' || e.code === 'Enter' || e.code === 'KeyE') && !(document.activeElement?.closest('#panel'))) { cur.action(); e.preventDefault(); }
});
addEventListener('keyup', e => { keys.delete(DIR[e.code]); if (curName === 'world') { if (e.code === 'KeyF') cur.fire(false); if (e.code === 'Space') cur.brake = false; } }); addEventListener('blur', () => keys.clear());
$('smash').addEventListener('pointerdown', e => { e.preventDefault(); music.unlock(); if (!busy()) cur?.action(); });
$('super').addEventListener('pointerdown', e => { e.preventDefault(); cur?.super?.(); });
const hold = (id, on, off) => { const b = $(id); b.addEventListener('pointerdown', e => { e.preventDefault(); music.unlock(); b.setPointerCapture?.(e.pointerId); if (!busy()) on(); }); for (const t of ['pointerup', 'pointercancel']) b.addEventListener(t, () => off?.()); };
hold('jump', () => { cur.brake = true; cur.action(); }, () => { cur.brake = false; }); hold('fire', () => cur.fire?.(true), () => cur.fire?.(false)); hold('use', () => cur.use?.());
$('mini').onclick = () => { if (busy()) return; open('mapBox'); bigMap(); }; $('zoomMap').onclick = () => { bigMap.all = !bigMap.all; bigMap(); };
$('emote').onclick = () => { const n = modes.hub.emote(); if (n) ui.toast(n, 900); $('emote').blur(); };
$('zone').onclick = () => cur?.action();
const begin = m => { music.unlock(); if (m === 'online' && !net.available) return open('onlineBox'); started = true; $('title').classList.add('gone'); setTimeout(() => { $('title').hidden = true; }, 400); document.activeElement?.blur(); if (m === 'hub') { ui.hud('hub'); ui.toast('Lauf los: Finger ziehen oder Pfeiltasten', 3500); } else if (m === 'story' && save.story) { ui.hud('hub'); storyList(); } else app.go(m); };
document.querySelectorAll('[data-start]').forEach(b => { b.onclick = () => begin(b.dataset.start); });
$('pause').onclick = () => { curName === 'hub' ? open('menuBox') : open('pauseBox'); };
document.querySelectorAll('[data-do]').forEach(b => { b.onclick = () => { const d = b.dataset.do; if (d === 'close') closeAll(); else if (d === 'again') switchTo(curName); else if (d === 'hub') switchTo('hub'); else app.go(d); }; });
const muteUi = () => { document.querySelectorAll('.mute').forEach(b => { b.textContent = save.muted ? 'Musik einschalten' : 'Musik ausschalten'; }); music.setMuted(save.muted); };
document.querySelectorAll('.mute').forEach(b => { b.onclick = () => { save.muted = !save.muted; persist(); muteUi(); }; });
document.addEventListener('visibilitychange', () => { if (document.hidden) { persist(); if (!cur || !started) return; if (curName !== 'hub' && !busy()) open('pauseBox'); else music.pause(true); } else { last = performance.now(); if (!paused) music.pause(false); } });

function resize() {
  const w = innerWidth, h = innerHeight; if (gfx.w !== w || gfx.h !== h) gfx.resize(w, h);
  if (cur) { const c = cur.cam; c.aspect = w / h; c.userData.fov ||= c.fov; c.fov = c.userData.base = c.userData.fov + (w < h ? 8 : 0); c.updateProjectionMatrix(); }
}
// Grafikstufe: automatisch passend zum Geraet, im Menue fest waehlbar
const NAMES = ['Niedrig', 'Mittel', 'Hoch'];
function setTier(t) { SHELLS.n = [0, 8, 14][t]; gfx.setTier(t); Object.values(modes).forEach(m => m.scene.traverse(o => { if (o.isDirectionalLight) o.castShadow = t > 0; if (o.geometry?.attributes.shell) { o.visible = t > 0; o.geometry.instanceCount = Math.max(1, SHELLS.n); } })); }
function gfxUi() { document.querySelectorAll('.gfx').forEach(b => { b.textContent = save.q === 'auto' ? `Grafik: Automatisch (${NAMES[gfx.tier]})` : `Grafik: ${NAMES[save.q]}`; }); }
document.querySelectorAll('.gfx').forEach(b => { b.onclick = () => { save.q = { auto: 2, 2: 1, 1: 0, 0: 'auto' }[save.q]; gfx.scale = 1; setTier(save.q === 'auto' ? save.tier : save.q); persist(); gfxUi(); }; });
addEventListener('resize', resize);
let last = performance.now(), slow = 0;
function frame(now) {
  requestAnimationFrame(frame); const dt = Math.max(0, Math.min(0.05, (now - last) / 1000)), raw = now - last; last = now;
  if (!cur || paused) return;
  // Schwache Geraete: erst Aufloesung, dann Stufe senken, statt zu ruckeln
  if (raw > 25 && raw < 250) slow += raw > 45 ? 3 : 1; else slow = Math.max(0, slow - 0.6);
  if (slow > 80 && save.q === 'auto' && forced === null) { slow = 0; if (gfx.scale > 0.75) { gfx.scale -= 0.18; gfx.resize(innerWidth, innerHeight); } else if (gfx.tier > 0) { gfx.scale = 1; save.tier = gfx.tier - 1; setTier(save.tier); gfxUi(); } }
  const kx = keys.has('right') - keys.has('left'), ky = keys.has('down') - keys.has('up'), kl = Math.hypot(kx, ky) || 1, off = busy() || !started;
  inp.x = off ? 0 : stick?.vx ?? kx / kl; inp.y = off ? 0 : stick?.vy ?? ky / kl;
  music.update(dt); crowdTick(dt); cur.update(dt, inp); gfx.render(cur.scene, cur.cam);
}
setInterval(persist, 10000); addEventListener('pagehide', persist);
modes.hub = makeHub(app); cur = modes.hub; curName = 'hub'; resize(); cur.enter(); setTier(forced !== null ? +forced : save.q === 'auto' ? save.tier : save.q); gfxUi(); document.body.dataset.mode = 'title'; muteUi(); requestAnimationFrame(frame);
window.__game = { app, net, begin, music, modes, renderer, gfx, switchTo, step(n = 1) { for (let i = 0; i < n; i++) { music.beat += music.bpm / 3600; crowdTick(1 / 60); cur.update(1 / 60, inp); } gfx.render(cur.scene, cur.cam); }, hold(p) { paused = p; }, get mode() { return curName; } };

loadGeo(p => { if ($('fade').textContent.startsWith('Mendig wird')) $('fade').textContent = `Mendig wird geladen … ${Math.round(p * 100)} %`; }).catch(() => {});
