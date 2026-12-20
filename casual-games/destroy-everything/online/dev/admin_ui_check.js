// Clicks through the admin dashboard of a LOCAL test server and fails on script errors.
//   python3 server.py --db /tmp/demo.sqlite3 --port 8787 --test-payments &
//   DESTROY_ADMIN_PASSWORD=... python3 dev/seed_demo.py
//   DESTROY_ADMIN_PASSWORD=... node dev/admin_ui_check.js [screenshot-folder]
const { chromium } = require('playwright');
const base = process.env.DESTROY_URL || 'http://127.0.0.1:8787';
const name = process.env.DESTROY_ADMIN_NAME || 'chef';
const password = process.env.DESTROY_ADMIN_PASSWORD || '';
const out = process.argv[2];
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error' && !m.text().includes('401')) errors.push(m.text()); });
  const shot = (file) => (out ? page.screenshot({ path: `${out}/${file}.png`, fullPage: true }) : null);
  const expect = (ok, label) => { console.log((ok ? 'PASS: ' : 'FAIL: ') + label); if (!ok) process.exitCode = 1; };
  await page.goto(base + '/admin');
  await page.fill('input[name=name]', name); await page.fill('input[name=password]', 'wrong-password'); await page.click('button[type=submit]');
  await page.waitForTimeout(400);
  expect((await page.textContent('#login-error')).includes('falsch'), 'wrong password is rejected');
  await page.fill('input[name=password]', password); await page.click('button[type=submit]');
  await page.waitForSelector('.tile');
  expect(await page.isHidden('#login'), 'login form disappears after sign-in');
  await page.hover('.chart .hit >> nth=13'); await page.waitForTimeout(100);
  expect(await page.isVisible('#tooltip'), 'chart tooltip on hover');
  await shot('overview');
  await page.click('nav >> text=Spieler'); await page.waitForSelector('tbody tr.click'); await shot('players');
  await page.click('tbody tr.click >> nth=0'); await page.waitForSelector('text=Cloud-Spielstand'); await shot('player');
  expect(!(await page.textContent('#view')).includes('null'), 'no stray null in player page');
  await page.selectOption('select[aria-label=Item]', 'skin_magma'); await page.click('button:text("Vergeben")'); await page.waitForTimeout(500);
  expect((await page.textContent('#view')).includes('skin_magma'), 'item granted from the dashboard');
  await page.click('button:text("Sperren")'); await page.fill('dialog textarea[name=reason]', 'UI-Test'); await page.click('#dialog-ok'); await page.waitForTimeout(500);
  expect(await page.isVisible('h1 >> text=gesperrt'), 'player suspended');
  await page.click('button:text("Entsperren")'); await page.waitForTimeout(400);
  for (const [nav, marker] of [['Käufe', 'Bestellungen'], ['Werbung', 'Meiste Belohnungen'], ['Gilden & Ranglisten', 'Weltboss diese Woche'], ['Einstellungen', 'Update-Hinweis'], ['Admins', 'Admin anlegen'], ['Protokoll', 'Jede Admin-Aktion'], ['Mein Konto', 'Passwort ändern']]) {
    await page.click(`nav >> text=${nav}`); await page.waitForSelector(`text=${marker}`);
    await shot(nav.replace(/\W+/g, '_'));
  }
  expect(errors.length === 0, 'no script errors ' + JSON.stringify(errors));
  await browser.close();
})();
