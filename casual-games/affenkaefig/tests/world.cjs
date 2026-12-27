// Prueft die offene Welt im Browser: node tests/world.cjs <story|royale> [Bildordner]
const { chromium } = require('playwright'), path = require('path'), assert = require('assert'), { spawn } = require('child_process');
const errs = [], serve = require('./serve.cjs');
(async () => {
  const web = await serve(), part = process.argv[2] || 'story', out = process.argv[3], b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  const page = async q => { const p = await b.newPage({ viewport: { width: 390, height: 780 }, hasTouch: true, deviceScaleFactor: 1 }); p.setDefaultTimeout(60000); p.on('pageerror', e => errs.push(e.stack)); p.on('console', m => m.type() === 'error' && errs.push(m.text())); await p.goto(web.url + '?q=0' + (q || '')); await p.waitForFunction(() => window.__game?.mode); return p; };
  const p = await page(), shot = n => out && p.screenshot({ path: path.join(out, n + '.png') });
  if (part === 'story') {
    await p.click('[data-start=free]'); await p.waitForFunction(() => __game.mode === 'world'); await p.waitForTimeout(400); await shot('w1-frei');
    // Fahr-Autopilot: vom Rathaus ueber das echte Strassennetz zum Festival
    const d = await p.evaluate(() => {
      const G = __game, g = G.modes.world, m = G.music; G.hold(true); m.pause(true); const a = g.api, n = a.onRoad(-2187, -1012), c = a.spawn('kombi', n.x, n.z, a.dirOf(n)); a.enterCar(c); a.setMark(0, 60, 'test'); let t = 0, stuck = 0, top = 0, path, i = 1, resets = 0, tm = 0, pm = 0;
      const inp = { x: 0, y: 0 }; for (; t < 420 && Math.hypot(c.x, c.z - 60) > 25; t += 1 / 30) { if (!path || i >= path.length) { path = a.w.route(a.w.near(c.x, c.z), a.w.near(0, 60)); i = 1; } while (i < path.length - 1 && Math.hypot(a.w.nodes[path[i]].x - c.x, a.w.nodes[path[i]].z - c.z) < 9) i++; const q = a.w.nodes[path[i]] || { x: 0, z: 60 }, e = Math.atan2(q.x - c.x, q.z - c.z) - c.a, r = Math.atan2(Math.sin(e), Math.cos(e)); inp.x = Math.max(-1, Math.min(1, -r * 2)); inp.y = Math.abs(r) > 0.6 && c.v > 7 ? 1 : c.v > 19 ? 0 : -1; g.api.clearHeat(); g.update(1 / 30, inp); top = Math.max(top, c.v); tm = Math.max(tm, g.state.traffic.length); pm = Math.max(pm, g.state.peds.length); if (Math.abs(c.v) < 0.8) { if ((stuck += 1 / 30) > 3) { resets++; stuck = 0; c.place(q.x, q.z, c.a); } } else stuck = 0; if (Math.hypot(c.x, c.z - 60) < 200 && i >= path.length - 1) break; }
      return { sek: Math.round(t), rest: Math.round(Math.hypot(c.x, c.z - 60)), kmh: Math.round(top * 3.6), resets, kacheln: g.town.chunks.size, autos: g.state.cars.length, verkehr: tm, affen: pm };
    }); console.log('Fahrt', d); assert(d.rest < 220, 'Festival nicht erreicht'); assert(d.resets < 4, 'zu oft festgefahren'); assert(d.verkehr > 2 && d.affen > 1);
    // Security: Alarm ausloesen, Streife kommt, stellt den stehenden Spieler
    const s = await p.evaluate(() => { const g = __game.modes.world, a = g.api; a.leaveCar(); a.teleport(-2187, -1000, 0); a.alarm(1.5); let seen = 0, t = 0; for (; t < 90 && (g.state.heat > 0 || !t); t += 1 / 30) { g.update(1 / 30, { x: 0, y: 0 }); seen = Math.max(seen, g.state.cops.length); } return { seen, t: Math.round(t) }; }); console.log('Security', s); assert(s.seen > 0 && s.t < 90);
    // Zeitsprung rueckwaerts darf keinen Alarm ausloesen
    assert.equal(await p.evaluate(() => { __game.app.go('free'); return new Promise(r => setTimeout(() => r(__game.modes.world.state.cops.length + __game.modes.world.state.heat), 900)); }), 0, 'Alarm ohne Grund');
    // Story komplett: Ziele werden angesprungen, die Logik jeder Mission laeuft echt
    await p.evaluate(() => { __game.app.save.story = 0; __game.app.go('story'); }); await p.waitForTimeout(500);
    const r = await p.evaluate(() => {
      const G = __game, g = G.modes.world, a = g.api, st = g.story, seen = []; G.hold(true); G.music.pause(true); let n = 0; const go = document.getElementById('dlgGo');
      const at = (x, z, y = 0) => { const c = g.me.car; if (c) { c.x = x; c.z = z; c.y = y; c.v = y ? 30 : 0; c.vx = c.vz = 0; c.vy = 0; } else { g.me.x = x; g.me.z = z; } };
      for (; n < 60 * 400 && (st.info.mi < 8); n++) { const i = st.info, S = i.step; if (i.dlg) { go.click(); continue; } if (seen.at(-1) !== i.mi) seen.push(i.mi); G.music.beat += 140 / 1800;
        if (S && n % 12 === 0 && i.wait <= 0) { if (S.talk) { at(a.mark.x + 1.5, a.mark.z); g.update(1 / 30, { x: 0, y: 0 }); g.use(); } else if (S.enter && g.me.car) a.leaveCar(); else if (S.enter) { const want = S.enter === 'plane' ? 'plane' : null, c = g.state.cars.find(c => !want ? c.type !== 'plane' : c.type === want); if (c) { at(c.x + 2.2, c.z); g.update(1 / 30, { x: 0, y: 0 }); if (!g.me.car) g.use(); } else a.spawn('kombi', g.me.x + 3, g.me.z, 0); } else if (S.goto && a.mark) at(a.mark.x, a.mark.z); else if (S.rings && i.items[0]) at(i.items[0].x, i.items[0].z, i.items[0].y); else if (S.collect && i.items[0]) at(i.items[0].x, i.items[0].z); else if (S.defuse && i.items[0]) { if (g.me.car) a.leaveCar(); if (Math.hypot(g.me.x - i.items[0].x, g.me.z - i.items[0].z) > 3) at(i.items[0].x + 2, i.items[0].z); } else if (S.chase && i.foe && !(i.foe.k > 0)) { const f = i.foe, c = g.me.car; at(f.x - Math.sin(f.a) * 4.5, f.z - Math.cos(f.a) * 4.5); c.a = f.a; c.v = f.v + 22; c.vx = Math.sin(c.a) * c.v; c.vz = Math.cos(c.a) * c.v; } }
        g.update(1 / 30, { x: 0, y: S?.chase ? -1 : 0 }); }
      return { mi: st.info.mi, si: st.info.si, n, seen, saved: G.app.save.story, sup: G.app.save.owned.includes('super'), coins: G.app.save.bananas };
    }); await shot('w2-story'); console.log("Story", r); if (r.mi < 8) console.log(await p.evaluate(() => { const g = __game.modes.world; return JSON.stringify([g.me.x, g.me.y, g.me.z, g.me.car?.type, g.state.cars.map(c => [c.type, c.x | 0, c.z | 0, c.k])]); })); assert.equal(r.mi, 8, 'Story haengt'); assert(r.sup);
  } else {
    await p.click('[data-start=royale]'); await p.waitForFunction(() => __game.mode === 'world'); await p.waitForTimeout(500); await shot('w3-absprung');
    const r = await p.evaluate(() => {
      const G = __game, g = G.modes.world, R = g.royale; G.hold(true); G.music.pause(true); let t = 0, land = 0, dmg = 0; for (; t < 400 && !R.info.over; t += 1 / 30) { const i = R.info, z = i.zone; if (!i.drop && !land) land = t; const dx = z.tx - g.me.x, dz = z.tz - g.me.z, l = Math.hypot(dx, dz) || 1, foe = i.list.filter(e => e.bot && !e.dead).sort((a, b) => Math.hypot(a.x - g.me.x, a.z - g.me.z) - Math.hypot(b.x - g.me.x, b.z - g.me.z))[0]; if (foe) g.look.a = Math.atan2(foe.x - g.me.x, foe.z - g.me.z); g.fire(!!R.aim?.bt); const wx = l > 15 ? dx / l : Math.sin(t), wz = l > 15 ? dz / l : Math.cos(t), s = Math.sin(g.look.a), c = Math.cos(g.look.a); g.update(1 / 30, { x: -(wx * c - wz * s), y: -(wx * s + wz * c) }); dmg = Math.max(dmg, 100 - i.player.hp); }
      const i = R.info; return { t: Math.round(t), land: Math.round(land), rest: i.list.filter(e => !e.dead).length, phase: i.phase, kills: i.kills, hits: i.hits, dmg: Math.round(dmg), platz: i.player.dead ? i.player.place : 1 };
    }); console.log('Royale', r); assert(r.t < 400 && r.dmg > 0, 'Royale endet nicht'); await p.waitForSelector('#endBox:not([hidden])', { timeout: 8000 }); await shot('w4-royale-ende');
    // Online: zwei Spieler sehen sich ueber den echten Server
    const port = 18090 + process.pid % 1000, srv = spawn('node', [path.resolve(__dirname, '../server/server.mjs')], { env: { ...process.env, PORT: port } }); await new Promise(r => srv.stdout.once('data', r));
    try {
      const q = `&server=ws://127.0.0.1:${port}`, [x, y] = await Promise.all([page(q), page(q)]); for (const s of [x, y]) { await s.click('[data-start=online]'); await s.waitForFunction(() => __game.mode === 'world' && __game.net.online, { timeout: 15000 }); }
      await Promise.all([x, y].map(s => s.waitForFunction(() => __game.net.ghosts.size === 1, { timeout: 20000 }))); await y.evaluate(() => __game.modes.world.api.enterCar(__game.modes.world.state.cars[0])); await x.waitForFunction(() => [...__game.net.ghosts.values()][0]?.car, { timeout: 20000 }); if (out) await x.screenshot({ path: path.join(out, 'w5-online.png') });
      await y.close(); await x.waitForFunction(() => __game.net.ghosts.size === 0, { timeout: 20000 }); console.log('Online ok'); await x.close();
    } finally { srv.kill(); }
  }
  assert.deepEqual(errs, [], 'Fehler im Browser'); console.log(part, 'ok'); await b.close(); web.close();
})().catch(e => { console.error(e.message, errs.slice(0, 3)); process.exit(1); });
