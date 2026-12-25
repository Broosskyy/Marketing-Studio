// Clicks through the website of a LOCAL test server (see admin_ui_check.js) and fails on script errors.
//   node dev/site_ui_check.js [screenshot-folder]
const { chromium } = require('playwright');
const base = process.env.DESTROY_URL || 'http://127.0.0.1:8787';
const out = process.argv[2];
(async () => {
  const browser = await chromium.launch();
  const expect = (ok, label) => { console.log((ok ? 'PASS: ' : 'FAIL: ') + label); if (!ok) process.exitCode = 1; };
  const errors = [], foreign = [];
  const context = await browser.newContext({ viewport: { width: 1280, height: 860 }, locale: 'de-DE' });
  context.on('request', (r) => { if (!r.url().startsWith(base) && !/^(blob|data):/.test(r.url())) foreign.push(r.url()); });
  const page = await context.newPage(); page.setDefaultTimeout(6000);
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error' && !/status of (401|400|404|409)/.test(m.text())) errors.push(m.text()); });
  const shot = async (file, full = true) => { if (out) await page.screenshot({ path: `${out}/${file}.png`, fullPage: full }); };
  const wide = () => page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
  // start page
  await page.goto(base + '/'); await page.waitForSelector('#look-grid figure'); await page.waitForTimeout(500);
  await shot('site_top', false);
  for (let i = 0; i < 5; i++) { await page.click('.scene button:not([disabled]) >> nth=0'); await page.waitForTimeout(160); }
  await page.waitForSelector('.scene.done'); await page.waitForTimeout(1000); await page.evaluate(() => scrollTo(0, 0)); await shot('site_scene', false);
  expect((await page.textContent('#scene-note')).includes('Boss'), 'demo scene ends with the boss');
  await page.click('#look-tabs button >> nth=3'); expect((await page.$$('#look-grid figure')).length > 3, 'looks can be browsed');
  await page.evaluate(() => scrollTo(0, 9e9)); await page.waitForTimeout(400); await shot('site_full');
  expect((await page.getAttribute('#get-web', 'href')).startsWith('https://'), 'browser version is linked from the settings');
  expect((await page.getAttribute('#get-play', 'aria-disabled')) === 'true', 'missing store link is shown as coming soon');
  expect((await page.textContent('#top-score_week')).includes('_'), 'real top list');
  await page.click('#lang'); expect((await page.textContent('h2')).includes('Every bite'), 'English version');
  expect((await page.getAttribute('.shots img', 'src')).includes('en_'), 'English screenshots'); await shot('site_en'); await page.click('#lang');
  for (const [path, word] of [['/regeln', 'Beleidigungen'], ['/impressum', 'noch nicht ausgefüllt'], ['/datenschutz', 'noch nicht ausgefüllt']]) { await page.goto(base + path); await page.waitForSelector('.legal'); expect((await page.textContent('#text')).includes(word), path); }
  // account: register, recovery code, voucher, inbox, support, sign out, recover, delete
  const name = 'Web_' + String(Date.now()).slice(-8);
  await page.goto(base + '/konto#neu'); await page.waitForSelector('#sign-in'); await shot('konto_register');
  await page.fill('[name=name]', name); await page.fill('[name=password]', 'erstes-passwort'); await page.check('#sign-in label.check input[required]'); await page.click('#sign-in button[type=submit]');
  await page.waitForSelector('.code'); const code = await page.textContent('.code'); await shot('konto_code'); await page.click('button:text("Ich habe ihn gesichert")');
  await page.waitForSelector(`h1:has-text("${name}")`); await shot('konto_home');
  await page.fill('.panel:has-text("Code einlösen") input', 'falsch-code'); await page.click('button:text("Einlösen")'); await page.waitForTimeout(400);
  expect((await page.textContent('.panel:has-text("Code einlösen") .msg')).includes('gibt es nicht'), 'wrong voucher code is explained in German');
  await page.fill('.panel:has-text("Code einlösen") input', 'beta2026'); await page.click('button:text("Einlösen")'); await page.waitForSelector('.notice >> text=Postfach');
  expect((await page.textContent('.list')).includes('Danke fürs Testen'), 'voucher lands in the inbox');
  await page.click('.tab:has-text("Hilfe")'); await page.fill('[name=subject]', 'Test'); await page.fill('[name=text]', 'Das ist ein Test.'); await page.click('button:text("Absenden")'); await page.waitForSelector('details:has-text("wartet auf Antwort")'); await shot('konto_help');
  await page.click('.tab:has-text("Looks")'); await page.waitForSelector('text=Noch keine Käufe'); await page.click('.tab:has-text("Einstellungen")'); await page.waitForSelector('text=Konto löschen'); await shot('konto_settings');
  await page.click('button:text("Abmelden")'); await page.waitForSelector('#sign-in'); await page.click('.tab:has-text("Passwort vergessen")');
  await page.fill('[name=name]', name); await page.fill('[name=code]', code); await page.fill('[name=new]', 'zweites-passwort'); await page.click('#sign-in button[type=submit]');
  await page.waitForSelector('.code'); expect((await page.textContent('.code')) !== code, 'recovery works and gives a new code'); await page.click('button:text("Ich habe ihn gesichert")');
  await page.waitForSelector('.tab:has-text("Einstellungen")'); await page.click('.tab:has-text("Einstellungen")'); const box = '.panel:has-text("Konto löschen")';
  // On a slow line nobody may type into a page that is about to be replaced: the words would be gone.
  await page.waitForSelector('#view:not([inert])'); await page.route('**/account', (route) => setTimeout(() => route.continue(), 500)); await page.click('.tab:has-text("Einstellungen")');
  expect(await page.$eval('#view', (v) => v.inert), 'a page that is loading takes no input'); await page.waitForSelector('#view:not([inert])'); await page.unroute('**/account');
  await page.waitForSelector('#view:not([inert]) ' + box); await page.fill(box + ' [name=password]', 'zweites-passwort'); await page.check(box + ' [type=checkbox]'); await page.click(box + ' button'); await page.waitForSelector('text=Dein Konto wurde gelöscht');
  expect(true, 'account deleted on the website');
  // phone width
  await page.setViewportSize({ width: 360, height: 740 });
  for (const path of ['/', '/konto', '/regeln']) { await page.goto(base + path); await page.waitForTimeout(600); expect(await wide() <= 0, `no sideways scrolling at 360 px on ${path}`); await shot('phone_' + (path.slice(1) || 'home')); }
  expect(foreign.length === 0, 'no requests to other servers ' + JSON.stringify(foreign.slice(0, 3)));
  expect(errors.length === 0, 'no script errors ' + JSON.stringify(errors.slice(0, 5)));
  await browser.close();
})().catch((e) => { console.log('FAIL: ' + e.message.slice(0, 600)); process.exit(1); });
