// Spielt das gebaute Spiel im Browser an: node tests/smoke.cjs <runner|modes> [Bildordner]
const { chromium } = require('playwright'), path = require('path'), assert = require('assert');
const errs = [], serve = require('./serve.cjs');
(async () => {
  const web = await serve(), part = process.argv[2] || 'runner', out = process.argv[3], b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  const p = await b.newPage({ viewport: { width: 390, height: 780 }, hasTouch: true, deviceScaleFactor: 1 });
  p.on('pageerror', e => errs.push(e.stack)); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
  const shot = n => out && p.screenshot({ path: path.join(out, n + '.png') }), wait = ms => p.waitForTimeout(ms);
  const to = async m => { await p.evaluate(x => __game.switchTo(x), m); await p.waitForFunction(x => __game.mode === x, m); await wait(500); };
  await p.goto(web.url + '?q=0'); await wait(1500); await shot('1-titel');
  await p.click('[data-start=hub]'); await wait(1500); await shot('2-gelaende');
  if (part === 'runner') {
  await p.evaluate(() => __game.modes.hub.pos.set(-13, 0, 3)); await p.waitForSelector('#zone:not([hidden])'); await wait(900); await shot('3-tor');
  const ov = await p.evaluate(() => { const r = [...document.querySelectorAll('#guides button:not([hidden])')].map(b => b.getBoundingClientRect()); return r.some((a, i) => r.some((c, j) => j > i && a.left < c.right && c.left < a.right && a.top < c.bottom && c.top < a.bottom)); });
  assert(!ov, 'Wegweiser ueberlappen');
  await p.click('#zone'); await p.click('#worlds .item:first-child'); await p.waitForFunction(() => __game.mode === 'runner');

  // Autopilot: haelt nur die als sicher markierte Spur ein. Verliert er ein Leben, ist die Strecke unfair.
  // Feste Schrittweite, damit der langsame Test-Renderer das Ergebnis nicht verfaelscht.
  const run = await p.evaluate(() => {
    const g = __game.modes.runner, m = __game.music; m.pause(true); g.enter(); let min = 3;
    for (let i = 0; i < 60 * 150; i++) {
      m.beat += m.bpm / 3600; g.update(1 / 60); const s = g.state, r = s.rows.find(q => q.beat > s.beat - 0.15);
      if (r) { const d = r.beat - s.beat; if (d < 1.6 && s.lane !== r.safe) g.swipe(s.lane < r.safe ? 'right' : 'left'); const k = r.kinds[r.safe]; if (d < 0.7 && d > 0 && k === 'low' && s.act !== 'jump') g.swipe('up'); if (d < 0.6 && d > 0 && k === 'high' && s.act !== 'slide') g.swipe('down'); }
      min = Math.min(min, g.state.lives); if (g.state.over) break;
    }
    const s = g.state; return { min, beat: s.beat, score: s.score, coins: s.coins, bpm: m.bpm };
  });
  console.log('Runner', run); assert.equal(run.min, 3, 'Strecke nicht schaffbar'); assert(run.beat > 48 * 6, 'Nicht alle Welten durchlaufen');
  const sup = await p.evaluate(() => { const g = __game.modes.runner, m = __game.music; m.pause(true); g.enter(); g.charge(1); g.super(); let n = 0; for (let i = 0; i < 60 * 9; i++) { m.beat += m.bpm / 3600; if (m.beat < 14) g.update(1 / 60); n = g.state.lives; } return n; }); assert.equal(sup, 3, 'Super-Affe muss unverwundbar sein'); assert(run.coins > 50);
  await p.evaluate(() => { const m = __game.music; m.pause(false); __game.modes.runner.enter(); m.beat = 6.2; m.sync(); }); await wait(300); await shot('4-runner');
  const over = await p.evaluate(() => { const g = __game.modes.runner, m = __game.music; for (let i = 0; i < 60 * 120 && !g.state.over; i++) { m.beat += m.bpm / 3600; g.update(1 / 60); } return g.state.over; });
  assert(over, 'Ohne Eingabe muss die Runde enden'); await p.waitForSelector('#endBox:not([hidden])'); await wait(300); await shot('5-ende');
  } else {

  await to('arena'); await wait(500); await shot('6-arena');
  const ar = await p.evaluate(() => { const g = __game.modes.arena; __game.music.pause(true); for (let i = 0; i < 60 * 70 && !g.state.over; i++) { __game.music.beat += 145 / 3600; const s = g.state, t = s.things.filter(q => q.o.position.y < 1).sort((a, b) => a.o.position.distanceTo(s.pos) - b.o.position.distanceTo(s.pos))[0]; let x = 0, y = 0; if (t) { const d = t.o.position.clone().sub(s.pos); x = d.x / (d.length() || 1); y = d.z / (d.length() || 1); if (d.length() < 2.5) g.action(); } g.update(1 / 60, { x, y }); } __game.music.pause(false); return { score: g.state.score, over: g.state.over }; });
  console.log('Arena', ar); assert(ar.over && ar.score > 500); await wait(1200);

  await to('fest'); await p.evaluate(() => { const g = __game.modes.fest, f = g.state; f.money = 1e5; f.slots = ['stage', 'tent', 'stage', 'bar', 'wc', 'camp', 'bar', 'tent', null].map((k, i) => k && { k, l: 1 + i % 3 }); f.guests = 1500; g.enter(); }); await wait(700); await shot('7-manager');
  const hit = await p.evaluate(() => { const g = __game.modes.fest, v = g.pads[8].position.clone().project(g.cam); return [(v.x + 1) / 2 * innerWidth, (1 - v.y) / 2 * innerHeight]; }); await p.mouse.click(...hit); await p.click('[data-id="build:bar"]'); assert.equal(await p.evaluate(() => __game.modes.fest.state.slots[8]?.k), 'bar');
  await to('hub'); await p.evaluate(() => { __game.app.earn(200); __game.app.go('shop'); }); await p.click('#looks .item:nth-child(2)'); await wait(300); await shot('8-garderobe');
  const info = await p.evaluate(() => ({ calls: __game.renderer.info.render.calls, tris: __game.renderer.info.render.triangles, look: __game.app.save.look })); console.log(info); assert.equal(info.look, 'shades');
  await p.click('#shopBox [data-do=close]'); await p.setViewportSize({ width: 1280, height: 720 }); await wait(700); await shot('9-desktop');
  await p.reload(); await wait(800); assert.equal(await p.evaluate(() => __game.app.save.look), 'shades', 'Spielstand fehlt nach Neustart');
  }
  assert.deepEqual(errs, []); console.log('OK'); await b.close(); web.close();
})().catch(e => { console.error(e.message.split('\n')[0], errs); process.exit(1); });
