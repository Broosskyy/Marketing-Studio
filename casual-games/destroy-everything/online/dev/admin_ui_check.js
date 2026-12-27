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
  page.setDefaultTimeout(6000);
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
  await page.click('nav [data-view=players]'); await page.waitForSelector('tbody tr.click'); await shot('players');
  await page.click('tbody tr.click >> nth=0'); await page.waitForSelector('text=Cloud-Spielstand'); await shot('player');
  expect(!(await page.textContent('#view')).includes('null'), 'no stray null in player page');
  await page.selectOption('select[aria-label=Item]', 'mech_magma'); await page.click('button:text("Vergeben")'); await page.waitForTimeout(500);
  expect((await page.textContent('#view')).includes('mech_magma'), 'item granted from the dashboard');
  await page.click('button:text("Sperren")'); await page.fill('dialog textarea[name=reason]', 'UI-Test'); await page.click('#dialog-ok'); await page.waitForTimeout(500);
  expect(await page.isVisible('h1 >> text=gesperrt'), 'player suspended');
  await page.click('button:text("Entsperren")'); await page.waitForTimeout(400);
  const open = async (id, marker) => { await page.click(`nav [data-view=${id}]`); await page.waitForSelector(`#view >> text=${marker}`); };
  for (const [id, marker] of [['orders', 'Google-Kaufs'], ['ads', 'Meiste Belohnungen'], ['community', 'Weltboss diese Woche'], ['scores', 'meldet das Spiel selbst'], ['events', 'Münz-Bonus'], ['reports', 'Gemeldet von'], ['settings', 'Älteste erlaubte Version'], ['admins', 'Admin anlegen'], ['audit', 'Jede Admin-Aktion'], ['account', 'Passwort ändern']]) {
    await open(id, marker); await shot(id);
  }
  await open('stats', 'Wer kommt wieder?'); await page.click('button:text("7 Tage")'); await page.waitForSelector('button[aria-pressed=true]:text("7 Tage")'); await page.click('button:text("90 Tage")'); await page.waitForSelector('button[aria-pressed=true]:text("90 Tage")');
  expect((await page.locator('.chart').count()) === 3 && !/null|NaN|undefined/.test(await page.textContent('#view')), 'statistics for 7 and 90 days'); await shot('stats');
  await open('system', 'Letzte Sicherung'); expect(!/null|NaN|undefined/.test(await page.textContent('#view')), 'state of the server'); await shot('system');
  await open('orders', 'Buchhaltung'); await page.click('button:text("Als Tabelle laden")'); await page.waitForSelector('#toast:has-text("keine echten Käufe")');
  expect(true, 'export for the books says when there is nothing');
  // shop: build a package, see it in the list, change it, switch it off, delete it
  const stamp = String(Date.now()).slice(-6);
  await open('products', 'Neues Paket'); await shot('products');
  await page.click('button:text("Neues Paket")'); await page.waitForSelector('.offer');
  await page.fill('input[name=id]', 'ui_test_' + stamp); await page.fill('input[name=title_de]', 'UI Testpaket'); await page.fill('input[name=title_en]', 'UI test pack');
  await page.fill('input[name=price]', '2,49'); await page.click('.look:has(input[value=mech_magma])');
  expect((await page.textContent('.offer')).includes('2,49'), 'shop preview shows the price');
  expect(await page.isHidden('.amounts'), 'no coins in packages for real money');
  await shot('product_new'); await page.click('button:text("Speichern")'); await page.waitForSelector('#view >> text=UI Testpaket');
  await page.click('tr:has-text("UI Testpaket") button:text("Bearbeiten")'); await page.waitForSelector('.offer');
  await page.selectOption('select[name=pay]', 'coins'); await page.fill('input[name=price]', '900'); await page.check('input[name=active]');
  expect((await page.textContent('.offer')).includes('900 Münzen'), 'package can be changed to coins');
  await page.click('button:text("Speichern")'); await page.waitForSelector('tr:has-text("UI Testpaket"):has-text("im Shop")');
  await page.click('tr:has-text("UI Testpaket") button:text("Ausschalten")'); await page.waitForSelector('tr:has-text("UI Testpaket"):has-text("aus")');
  await page.click('tr:has-text("UI Testpaket") button:text("Bearbeiten")'); await page.waitForSelector('.offer');
  await page.click('button:text("Löschen")'); await page.click('#dialog-ok'); await page.waitForSelector('button:text("Neues Paket")');
  expect(!(await page.textContent('#view')).includes('UI Testpaket'), 'unsold package can be deleted');
  // vouchers: a batch of three
  await open('vouchers', 'Vorhandene Codes'); await page.click('summary:text("Neuer Gutschein")');
  await page.fill('label:has-text("Name (sieht") input', 'UI-Codes ' + stamp); await page.fill('label:has-text("Anzahl Codes") input', '3'); await page.fill('.amounts label:has-text("Münzen") input', '100');
  await shot('voucher_new'); await page.click('#view button:text("Erstellen")'); await page.waitForSelector('dialog .codes');
  expect((await page.inputValue('dialog .codes')).trim().split('\n').length === 3, 'three voucher codes created');
  await page.click('#dialog-ok'); await page.waitForSelector(`tr:has-text("UI-Codes ${stamp}")`); await shot('vouchers');
  // gift to everyone, support answer, event
  await open('gifts', 'Gesendet'); await page.fill('input[name=title_de]', 'UI-Nachricht'); await page.fill('input[name=title_en]', 'UI message'); await page.fill('textarea[name=text_de]', 'Hallo'); await page.fill('textarea[name=text_en]', 'Hello');
  await page.click('#view button:text("Senden")'); await page.waitForSelector('dialog >> text=ALLE Spieler'); await page.click('#dialog-ok'); await page.waitForSelector('tr:has-text("UI-Nachricht")');
  await shot('gifts'); expect(true, 'message sent to everyone');
  await open('support', 'offen'); await shot('support'); await page.click('tbody tr.click >> nth=0'); await page.waitForSelector('textarea[aria-label=Antwort]');
  await page.fill('textarea[aria-label=Antwort]', 'Antwort aus dem UI-Test'); await page.click('button:text("Antworten")'); await page.waitForSelector('.bubble.support >> text=Antwort aus dem UI-Test');
  await shot('ticket'); expect(true, 'support request answered');
  // price promotion on a package, ready-made event with its theme
  await open('products', 'Neues Paket');
  const row = 'tr:has-text("set_neon")';
  await page.click(`${row} button:text-is("Aktion")`); await page.fill('dialog [name=price]', '5,99'); await page.click('#dialog-ok'); await page.waitForTimeout(400);
  expect(!(await page.textContent(row)).includes('5,99'), 'a promotion above the normal price is refused');
  errors.splice(errors.findIndex((e) => String(e).includes('400')), 1);  // the browser notes the refusal that was wanted here
  await open('products', 'Neues Paket');
  await page.click(`${row} button:text-is("Aktion")`); await page.fill('dialog [name=price]', '2,99'); await shot('promotion'); await page.click('#dialog-ok'); await page.waitForSelector(`${row}:has-text("Aktion 2,99")`);
  await page.click(`${row} button:text("Aktion beenden")`); await page.waitForFunction(() => ![...document.querySelectorAll('tr')].some((r) => r.textContent.includes('set_neon') && r.textContent.includes('2,99')));
  expect((await page.textContent('tr:has-text("event_winter")')).includes('Winter'), 'promotion started and ended, event package names its theme');
  await open('events', 'Neues Event'); await page.click('button:text("Vorlage Winter-Event")');
  expect(await page.inputValue('dialog [name=theme]') === 'winter' && (await page.inputValue('dialog [name=title_de]')) === 'Winter-Event' && (await page.inputValue('dialog [name=ends]')) > (await page.inputValue('dialog [name=starts]')), 'event template fills in the form');
  await shot('event_template'); await page.click('#dialog-ok'); await page.waitForSelector('tr:has-text("Winter-Event"):has-text("+25 %")');
  await page.click('tr:has-text("Winter-Event") button:text("Löschen")'); await page.click('#dialog-ok'); await page.waitForTimeout(400);
  await open('events', 'Neues Event'); await page.click('button:text("Neues Event")'); await page.fill('dialog [name=title_de]', 'UI-Event'); await page.fill('dialog [name=title_en]', 'UI event'); await page.fill('dialog [name=coin_bonus]', '25');
  await page.click('#dialog-ok'); await page.waitForSelector('tr:has-text("UI-Event"):has-text("+25 %")');
  await page.click('tr:has-text("UI-Event") button:text("Löschen")'); await page.click('#dialog-ok'); await page.waitForTimeout(500);
  expect(!(await page.textContent('#view')).includes('UI-Event'), 'event created and deleted');
  await open('account', 'Passwort ändern');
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
  await page.click('nav [data-view=account]'); await page.click('button:text("Zwei-Faktor ausschalten")');
  await page.fill('dialog input[name=password]', password); await page.click('#dialog-ok');
  await page.waitForSelector('button:text("Zwei-Faktor einrichten")');
  expect(true, 'two-factor switched off again');
  expect(!(await page.textContent('#flags')).includes('null'), 'no stray null in the status flags');
  expect(errors.length === 0, 'no script errors ' + JSON.stringify(errors));
  await browser.close();
})().catch((e) => { console.log("FAIL: " + e.message.slice(0, 600)); process.exit(1); });
