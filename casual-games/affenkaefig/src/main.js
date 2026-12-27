import '@fontsource/bowlby-one/latin-400.css';
import '@fontsource/barlow/latin-500.css';
import '@fontsource/barlow/latin-700.css';
import './style.css';
import * as T from 'three';
import { music } from './audio.js';
import { LOOKS, RARE, SHELLS, crowdTick } from './kit.js';
import { Gfx } from './gfx.js';
import { WORLDS } from './worlds.js';
import { makeHub } from './hub.js';
import { makeRunner } from './runner.js';
import { makeArena } from './arena.js';
import { makeFest } from './fest.js';

const $ = id => document.getElementById(id), KEY = 'affenkaefig-v1';
const fresh = { bananas: 0, best: { runner: 0, arena: 0 }, found: [], look: 'classic', owned: ['classic'], fest: null, muted: false, q: 'auto', tier: 2 };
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
  startWorld: 0, fx(f, k) { gfx.flash = f * 0.75; gfx.kick = k; },
  go(m) { if (m === 'runner' && !$('worldBox').contains(document.activeElement)) return worlds(); if (m === 'shop') return shop(); if (m === 'tickets') return open('ticketsBox'); switchTo(m); },
  finish(m, r) {
    const rec = r.score > save.best[m]; if (rec) save.best[m] = r.score; app.earn(r.coins); music.setMode('hub');
    setTimeout(() => { if (cur !== modes[m]) return; $('endT').textContent = rec ? 'Neuer Rekord!' : m === 'arena' ? 'Zeit ist um' : 'Raus aus dem Takt'; $('endScore').textContent = r.score.toLocaleString('de-DE'); $('endInfo').textContent = r.info; $('endCoins').textContent = `+${r.coins} Bananen · Rekord ${save.best[m].toLocaleString('de-DE')}`; open('endBox'); }, 900);
  },
};
const modes = {}, makers = { hub: makeHub, runner: makeRunner, arena: makeArena, fest: makeFest };
let cur, curName, paused = false;
function switchTo(m) {
  $('fade').classList.add('on');
  setTimeout(() => { closeAll(); const isNew = !modes[m]; modes[m] ||= makers[m](app); cur = modes[m]; curName = m; resize(); gfx.flash = gfx.kick = 0; cur.enter(); if (isNew) setTier(gfx.tier); last = performance.now(); $('fade').classList.remove('on'); }, 180);
}
function open(id) { closeAll(); $(id).hidden = false; $(id).querySelector('button,a')?.focus({ preventScroll: true }); if (id === 'pauseBox') { paused = true; music.pause(true); } }
function closeAll() { document.querySelectorAll('.box').forEach(b => { b.hidden = true; }); if (paused) { paused = false; music.pause(false); } }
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
const inp = { x: 0, y: 0 }, keys = new Set(); let stick = null, sw = null;
const busy = () => [...document.querySelectorAll('.box')].some(b => !b.hidden);
$('view').addEventListener('pointerdown', e => {
  music.unlock(); if (!cur || busy()) return; $('view').setPointerCapture?.(e.pointerId);
  if (curName === 'hub' || curName === 'arena') { if (!stick) { stick = { id: e.pointerId, x: e.clientX, y: e.clientY }; $('stick').style.cssText = `display:block;left:${e.clientX}px;top:${e.clientY}px`; $('knob').style.transform = ''; } }
  else sw = { id: e.pointerId, x: e.clientX, y: e.clientY };
});
addEventListener('pointermove', e => {
  if (stick?.id === e.pointerId) { let dx = e.clientX - stick.x, dy = e.clientY - stick.y; const l = Math.hypot(dx, dy), k = Math.min(1, 52 / (l || 1)); dx *= k; dy *= k; stick.vx = dx / 52; stick.vy = dy / 52; $('knob').style.transform = `translate(${dx}px,${dy}px)`; }
  if (sw?.id === e.pointerId && curName === 'runner') { const dx = e.clientX - sw.x, dy = e.clientY - sw.y; if (Math.max(Math.abs(dx), Math.abs(dy)) > 26) { cur.swipe(Math.abs(dx) > Math.abs(dy) ? dx < 0 ? 'left' : 'right' : dy < 0 ? 'up' : 'down'); sw = null; } }
});
const release = e => {
  if (stick?.id === e.pointerId) { stick = null; $('stick').style.display = 'none'; }
  if (sw?.id === e.pointerId) { if (e.type === 'pointerup' && curName === 'fest') cur.tap(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); sw = null; }
};
addEventListener('pointerup', release); addEventListener('pointercancel', release);
const DIR = { ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right', ArrowUp: 'up', KeyW: 'up', ArrowDown: 'down', KeyS: 'down' };
addEventListener('keydown', e => {
  if (e.repeat || !started) return; if (e.code === 'Escape' && cur) { if (!$('endBox').hidden) return; busy() ? closeAll() : curName !== 'hub' && open('pauseBox'); return; }
  if (busy() || !cur) return; if (e.code === 'KeyQ' || e.code === 'KeyF') { cur.super?.(); return; } if (e.code === 'KeyT' && curName === 'hub') { $('emote').click(); return; } const d = DIR[e.code]; if (d) { keys.add(d); if (curName === 'runner') cur.swipe(d); e.preventDefault(); }
  if ((e.code === 'Space' || e.code === 'Enter' || e.code === 'KeyE') && !(document.activeElement?.closest('#panel'))) { cur.action(); e.preventDefault(); }
});
addEventListener('keyup', e => keys.delete(DIR[e.code])); addEventListener('blur', () => keys.clear());
$('smash').addEventListener('pointerdown', e => { e.preventDefault(); music.unlock(); if (!busy()) cur?.action(); });
$('super').addEventListener('pointerdown', e => { e.preventDefault(); cur?.super?.(); });
$('emote').onclick = () => { const n = modes.hub.emote(); if (n) ui.toast(n, 900); $('emote').blur(); };
$('zone').onclick = () => cur?.action();
$('start').onclick = () => { music.unlock(); started = true; $('title').classList.add('gone'); setTimeout(() => { $('title').hidden = true; }, 400); ui.hud('hub'); $('start').blur(); ui.toast('Lauf los: Finger ziehen oder Pfeiltasten', 3500); };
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
  requestAnimationFrame(frame); const dt = Math.min(0.05, (now - last) / 1000), raw = now - last; last = now;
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
window.__game = { app, music, modes, renderer, gfx, switchTo, step(n = 1) { for (let i = 0; i < n; i++) { music.beat += music.bpm / 3600; crowdTick(1 / 60); cur.update(1 / 60, inp); } gfx.render(cur.scene, cur.cam); }, hold(p) { paused = p; }, get mode() { return curName; } };
