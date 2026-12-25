// Who gets in, and that nobody else sees anything.
import assert from 'node:assert/strict';
import { after, before, describe, mock, test } from 'node:test';
import { ROUTES } from '../server/routes.mjs';
import { HOME, KINDS_OF_STORE, SYNC_KEY, openPortal, picture, sha } from './helfer.mjs';

const SECRET = 'Streng-geheimer-Titel';
const fill = (path) => path.replace(':id', 'bild.eins').replace(':token', 'A'.repeat(22)).replace(':code', 'B'.repeat(32)).replace(':item', 'bild.eins').replace(':role', 'view').replace(':what', 'feedback');

for (const kind of KINDS_OF_STORE) {
  describe(`access with ${kind}`, () => {
    let p;
    let phone;
    before(async () => {
      p = await openPortal(kind);
      await p.bring(picture('bild.eins', { title: SECRET, summary: SECRET, body: SECRET }));
      await p.tool('POST', 'board', { version: '9.9.9', summary: SECRET });
      phone = await p.couple();
    });
    after(() => p.end());

    test('without a session every private address leads to the door and says nothing', async () => {
      const closed = ROUTES.filter((r) => !r.open);
      assert.ok(closed.length >= 30);
      const visitors = { nobody: undefined, wrong: '__Host-nexus=falsch', empty: '__Host-nexus=', 'hash instead of the token': `__Host-nexus=${sha(phone.split('=')[1])}` };
      for (const [who, cookie] of Object.entries(visitors)) {
        for (const route of [...closed, { method: 'GET', path: '/gibt-es-nicht' }, { method: 'GET', path: '/i/unbekannt' }, { method: 'POST', path: '/gibt-es-nicht' }]) {
          const name = `${who}: ${route.method} ${route.path}`;
          const response = await p.call(route.method, fill(route.path), { cookie, form: route.method === 'POST' ? { item: 'bild.eins', rev: 1, status: 'freigegeben' } : undefined });
          const text = await response.text();
          if (route.method === 'POST') assert.equal(response.status, 401, name);
          else { assert.equal(response.status, 303, name); assert.match(response.headers.get('location'), /^\/anmelden(\?weiter=|$)/, name); }
          assert.doesNotMatch(text, new RegExp(SECRET), name);
          assert.equal(response.headers.get('set-cookie'), null, name);
          assert.equal((await p.call(route.method, fill(route.path), { cookie, headers: { accept: 'application/json' }, form: route.method === 'POST' ? {} : undefined })).status, 401, name);
        }
      }
      assert.equal((await p.store.select('np_reviews')).length, 0);
    });

    test('open addresses say nothing private either', async () => {
      for (const route of ROUTES.filter((r) => r.open)) {
        const response = await p.call(route.method, fill(route.path), { form: route.method === 'POST' ? {} : undefined });
        assert.doesNotMatch(await response.text(), new RegExp(SECRET), route.path);
        assert.match(response.headers.get('x-robots-tag'), /noindex/, route.path);
      }
    });

    test('with a session every page opens, with strict headers', async () => {
      for (const route of ROUTES.filter((r) => !r.open && r.method === 'GET' && r.path !== '/pakete/:token')) {
        const response = await p.call('GET', fill(route.path), { cookie: phone });
        assert.equal(response.status, 200, route.path);
        const text = await response.text();
        assert.match(response.headers.get('cache-control'), /no-store/, route.path);
        assert.match(response.headers.get('x-robots-tag'), /noindex/, route.path);
        if (!response.headers.get('content-type').startsWith('text/html')) continue;
        const policy = response.headers.get('content-security-policy');
        assert.match(policy, /default-src 'none'/);
        assert.doesNotMatch(policy, /unsafe|\*/);
        const nonce = /script-src 'nonce-([^']+)'/.exec(policy)[1];
        for (const [, attributes] of text.matchAll(/<script([^>]*)>/g)) assert.ok(attributes.includes(`nonce="${nonce}"`) || attributes.includes('type="application/'), `${route.path}: ${attributes}`);
      }
      const nonces = await Promise.all([1, 2].map(async () => (await p.call('GET', '/', { cookie: phone })).headers.get('content-security-policy')));
      assert.notEqual(nonces[0], nonces[1]);
    });

    test('a coupling link is used up by the button, not by opening it, and only once', async () => {
      const { url, expires_at } = await p.tool('POST', 'pair', { hours: 2 });
      const path = new URL(url).pathname;
      assert.ok(Date.parse(expires_at) > Date.now() + 7_000_000);
      assert.doesNotMatch(JSON.stringify(await p.store.select('np_pairs')), new RegExp(path.split('/')[2]), 'only the hash is stored');
      for (let i = 0; i < 3; i += 1) {
        const page = await p.call('GET', path);
        assert.equal(page.status, 200);
        assert.equal(page.headers.get('set-cookie'), null);
      }
      assert.equal((await p.call('HEAD', path)).status, 200);
      const both = await Promise.all([p.call('POST', path), p.call('POST', path)]);
      assert.deepEqual(both.map((r) => r.status).sort(), [303, 410], 'two presses at the same time: one gets in');
      const cookie = both.find((r) => r.status === 303).headers.get('set-cookie');
      assert.match(cookie, /^__Host-nexus=[\w-]{43}; Path=\/; Max-Age=\d+; HttpOnly; Secure; SameSite=Lax$/);
      assert.equal((await p.call('GET', '/', { cookie: cookie.split(';')[0] })).status, 200);
      assert.equal((await p.call('GET', path)).status, 410);
      assert.equal((await p.call('POST', path)).status, 410);
      assert.equal((await p.call('GET', `/koppeln/${'x'.repeat(32)}`)).status, 404);
      const devices = await p.store.select('np_devices');
      assert.doesNotMatch(JSON.stringify(devices), new RegExp(cookie.split(/[=;]/)[1]));
    });

    test('a coupling link runs out', async () => {
      const start = Date.now();
      const { url } = await p.tool('POST', 'pair', { hours: 1 });
      const path = new URL(url).pathname;
      mock.timers.enable({ apis: ['Date'], now: start + 3_601_000 });
      try {
        assert.equal((await p.call('GET', path)).status, 410);
        const response = await p.call('POST', path);
        assert.deepEqual([response.status, response.headers.get('set-cookie')], [410, null]);
      } finally { mock.timers.reset(); }
    });

    test('writing needs the own origin', async () => {
      const posts = ROUTES.filter((r) => r.method === 'POST' && !r.token);
      const before = await p.store.select('np_devices');
      for (const origin of [null, 'null', 'https://boese.example', 'http://127.0.0.1:4318', `${HOME}.boese.example`, 'https://127.0.0.1:4317']) {
        for (const route of posts) {
          const response = await p.call('POST', fill(route.path), { cookie: phone, origin, form: { item: 'bild.eins', rev: 1, status: 'freigegeben', id: before[0].id } });
          assert.equal(response.status, 403, `${origin} ${route.path}`);
        }
      }
      for (const site of ['cross-site', 'same-site', 'none']) {
        assert.equal((await p.call('POST', '/aktion/beurteilen', { cookie: phone, headers: { 'sec-fetch-site': site }, form: { item: 'bild.eins', rev: 1, status: 'freigegeben' } })).status, 403, site);
      }
      assert.equal((await p.store.select('np_reviews')).length, 0);
      assert.deepEqual(await p.store.select('np_devices'), before);
    });

    test('a device whose access was ended is out at once', async () => {
      const other = await p.couple();
      assert.equal((await p.call('GET', '/medien', { cookie: other })).status, 200);
      const { id } = (await p.store.select('np_devices', { where: { token_sha: sha(other.split('=')[1]) } }))[0];
      assert.equal((await p.call('POST', '/aktion/geraet', { cookie: phone, form: { id } })).status, 303);
      assert.equal((await p.call('GET', '/medien', { cookie: other })).status, 303);
      assert.equal((await p.call('POST', '/aktion/beurteilen', { cookie: other, form: { item: 'bild.eins', rev: 1, status: 'freigegeben' } })).status, 401);
      assert.equal((await p.call('GET', '/medien', { cookie: phone })).status, 200);
      const third = await p.couple();
      const out = await p.call('POST', '/abmelden', { cookie: third });
      assert.match(out.headers.get('set-cookie'), /Max-Age=0/);
      assert.equal((await p.call('GET', '/', { cookie: third })).status, 303, 'signing out ends the session on the server too');
    });

    test('a session that is not used for half a year ends', async () => {
      const cookie = await p.couple();
      mock.timers.enable({ apis: ['Date'], now: Date.now() + 181 * 86_400_000 });
      try { assert.equal((await p.call('GET', '/', { cookie })).status, 303); } finally { mock.timers.reset(); }
    });

    test('password: set, sign in, lock after wrong ones, open again', async () => {
      const login = (passwort, address, weiter = '/medien') => p.call('POST', '/anmelden', { form: { passwort, weiter }, headers: address ? { 'x-real-ip': address } : {} });
      assert.equal((await login('')).status, 403, 'no password is set, so none fits');
      const own = await p.couple();
      const set = (form) => p.call('POST', '/aktion/passwort', { cookie: own, form });
      assert.match((await set({ neu: 'kurz', nochmal: 'kurz' })).headers.get('location'), /fehler=kurz/);
      assert.match((await set({ neu: 'ein langes Wort', nochmal: 'ein anderes Wort' })).headers.get('location'), /fehler=ungleich/);
      assert.match((await set({ neu: 'ein langes Wort', nochmal: 'ein langes Wort' })).headers.get('location'), /gut=passwort/);
      const [{ value }] = await p.store.select('np_settings', { where: { key: 'password' } });
      assert.doesNotMatch(JSON.stringify(value), /langes/);

      const good = await login('ein langes Wort', '10.0.0.1');
      assert.deepEqual([good.status, good.headers.get('location')], [303, '/medien']);
      assert.equal((await p.call('GET', '/medien', { cookie: p.cookieOf(good) })).status, 200);
      for (const bad of ['//boese.example', '/\\boese.example', 'https://boese.example', 'javascript:alert(1)']) assert.equal((await login('ein langes Wort', '10.0.0.1', bad)).headers.get('location'), '/', bad);

      const start = Date.now();
      for (let i = 0; i < 5; i += 1) {
        const response = await login(`falsch ${i}`, '10.0.0.2');
        assert.deepEqual([response.status, response.headers.get('set-cookie')], [403, null]);
      }
      const locked = await login('ein langes Wort', '10.0.0.2');
      assert.deepEqual([locked.status, locked.headers.get('retry-after'), locked.headers.get('set-cookie')], [429, '900', null], 'even the right one is refused now');
      assert.equal((await login('ein langes Wort', '10.0.0.3')).status, 303, 'another place is not locked');
      mock.timers.enable({ apis: ['Date'], now: start + 16 * 60_000 });
      try { assert.equal((await login('ein langes Wort', '10.0.0.2')).status, 303); } finally { mock.timers.reset(); }
    });

    test('many wrong passwords from many places lock the door for all', async () => {
      const at = new Date().toISOString();
      await p.store.insert('np_tries', Array.from({ length: 30 }, (_, i) => ({ id: `viele${i}`, who: `ort${i}`, at, ok: false })));
      assert.equal((await p.call('POST', '/anmelden', { form: { passwort: 'ein langes Wort' }, headers: { 'x-real-ip': '10.1.0.1' } })).status, 429);
      assert.equal((await p.call('GET', '/', { cookie: phone })).status, 200, 'who is signed in stays signed in');
    });

    test('changing the password later needs the old one and can end all other devices', async () => {
      const own = await p.couple();
      const other = await p.couple();
      const change = (form) => p.call('POST', '/aktion/passwort', { cookie: own, form: { neu: 'noch ein langes Wort', nochmal: 'noch ein langes Wort', ...form } });
      await p.store.update('np_tries', { ok: false }, { at: new Date(Date.now() - 3_600_000).toISOString() });
      await p.store.update('np_devices', { token_sha: sha(own.split('=')[1]) }, { created_at: new Date(Date.now() - 7_200_000).toISOString() });
      assert.match((await change({ alt: 'falsch' })).headers.get('location'), /fehler=alt/);
      assert.match((await change({ alt: 'ein langes Wort', andere: '1' })).headers.get('location'), /gut=passwort/);
      assert.equal((await p.call('GET', '/', { cookie: other })).status, 303);
      assert.equal((await p.call('GET', '/', { cookie: own })).status, 200);
    });
  });
}

test('the key of the tool opens only the sync addresses, and nothing works without a set key', async () => {
  const p = await openPortal();
  const headers = { authorization: `Bearer ${SYNC_KEY}` };
  assert.equal((await p.call('GET', '/', { headers })).status, 303);
  assert.equal((await p.call('POST', '/aktion/beurteilen', { headers, form: {} })).status, 401);
  for (const what of ['plan', 'commit', 'board', 'answer', 'pair', 'run', 'remove']) assert.equal((await p.tool('POST', what, {}, 'falscher-schluessel-0123456789')).status, 401, what);
  for (const what of ['feedback', 'usage']) assert.equal((await p.tool('GET', what, undefined, 'falscher-schluessel-0123456789')).status, 401, what);
  assert.equal((await p.tool('GET', 'unbekannt')).status, 404);
  await p.end();
  for (const syncKey of [null, '', 'zu kurz']) {
    const q = await openPortal('local', { syncKey });
    assert.equal((await q.tool('GET', 'usage', undefined, syncKey || 'x')).status, 401);
    await q.end();
  }
});
