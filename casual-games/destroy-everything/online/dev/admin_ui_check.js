// Clicks through the admin dashboard of a LOCAL test server and fails on script errors.
//   python3 server.py --db /tmp/demo.sqlite3 --port 8787 --test-payments &
//   DESTROY_ADMIN_PASSWORD=... python3 dev/seed_demo.py
//   DESTROY_ADMIN_PASSWORD=... node dev/admin_ui_check.js [screenshot-folder]
const { chromium } = require('playwright');
const crypto = require('crypto');
const base = process.env.DESTROY_URL || 'http://127.0.0.1:8787';
const name = process.env.DESTROY_ADMIN_NAME || 'chef';
const password = process.env.DESTROY_ADMIN_PASSWORD || '';
const out = process.argv[2];
// RFC 6238 code, as an authenticator app shows it
function totp(secret, step) {
  const alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567';
  let bits = '';
  for (const c of secret.replace(/\s+/g, '')) bits += alphabet.indexOf(c).toString(2).padStart(5, '0');
  const key = Buffer.from(bits.match(/.{8}/g).map((b) => parseInt(b, 2)));
  const msg = Buffer.alloc(8); msg.writeBigUInt64BE(BigInt(step));
  const d = crypto.createHmac('sha1', key).update(msg).digest();
  const o = d[d.length - 1] & 15;
  return String((d.readUInt32BE(o) & 0x7fffffff) % 1000000).padStart(6, '0');
}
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
  // two-factor: set up, sign in with code, switch off again (leaves the account as it was)
  await page.click('button:text("Zwei-Faktor einrichten")'); await page.waitForSelector('dialog .secret');
  const secret = await page.textContent('dialog .secret');
  const step = Math.floor(Date.now() / 30000);
  await page.fill('dialog input[name=code]', totp(secret, step)); await page.click('#dialog-ok');
  await page.waitForSelector('button:text("Zwei-Faktor ausschalten")');
  await shot('Zwei_Faktor');
  await page.click('#logout'); await page.waitForSelector('#login-form');
  await page.fill('input[name=name]', name); await page.fill('input[name=password]', password); await page.click('button[type=submit]');
  await page.waitForSelector('#code-row:not([hidden])');
  expect(true, 'sign-in asks for the authenticator code');
  await page.fill('input[name=code]', totp(secret, step + 1)); await page.click('button[type=submit]');
  await page.waitForSelector('.tile');
  expect(await page.isHidden('#login'), 'sign-in with code works');
  await page.click('nav >> text=Mein Konto'); await page.click('button:text("Zwei-Faktor ausschalten")');
  await page.fill('dialog input[name=password]', password); await page.click('#dialog-ok');
  await page.waitForSelector('button:text("Zwei-Faktor einrichten")');
  expect(true, 'two-factor switched off again');
  expect(!(await page.textContent('#flags')).includes('null'), 'no stray null in the status flags');
  expect(errors.length === 0, 'no script errors ' + JSON.stringify(errors));
  await browser.close();
})();
