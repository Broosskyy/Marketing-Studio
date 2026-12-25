// A review link shows its own contents and nothing else, and stops at once.
import assert from 'node:assert/strict';
import { after, before, describe, mock, test } from 'node:test';
import { HOME, KINDS_OF_STORE, file, openPortal, picture, sha } from './helfer.mjs';

const VIEWS = ['', '/einfach', '.json', '.md'];

for (const kind of KINDS_OF_STORE) {
  describe(`packs with ${kind}`, () => {
    let p;
    let phone;
    let mine;
    const doc = (body) => ({ id: 'bericht', section: 'dokumente', kind: 'dokument', title: 'Bericht', body, data: { path: 'Docs/BERICHT.md' }, sha: sha(body) });
    const film = file('video', 'film', { seconds: 3, fps: 30, audio: false });
    before(async () => {
      p = await openPortal(kind);
      await p.bring(picture('bild.drin', { title: 'Drin', data: { path: 'Docs/bilder/drin.jpg', facts: [{ name: 'Ort', value: 'Halle' }] } }), picture('bild.fremd', { title: 'FREMD-TITEL', data: { path: 'Docs/bilder/fremd.jpg' } }),
        picture('vorher'), picture('nachher'),
        { id: 'vergleich', section: 'vergleiche', kind: 'vergleich', title: 'Licht', sha: sha('v'), data: { pairs: [{ before: 'vorher', after: 'nachher', label: 'Halle' }], metrics: [{ name: 'Bildzeit', before: 10, after: 9, unit: 'ms', better: 'low', source: 'messung.csv' }] } },
        { item: { id: 'film', section: 'medien', kind: 'video', title: 'Film', origin: 'spielbild', sha: sha('film'), files: [film.entry] }, bodies: [film] },
        doc('# Bericht\n\nText mit [Verweis](FREMD.md) und ![Bild](bilder/drin.jpg) und ![Fremdes Bild](bilder/fremd.jpg).'));
      phone = await p.couple();
      mine = await p.pack(phone, { title: 'Mein Paket', text: 'Bitte ansehen', items: ['bild.drin', 'vergleich', 'film'] });
    });
    after(() => p.end());

    const files = async (token) => (await (await p.call('GET', `/s/${token}.json`)).json()).items.flatMap((i) => i.files.map((f) => f.url));

    test('all four views show the chosen contents, both sides of a comparison and nothing else', async () => {
      assert.equal(mine.code, 200);
      assert.match(mine.token, /^[\w-]{22}$/);
      for (const v of VIEWS) {
        const response = await p.call('GET', `/s/${mine.token}${v}`);
        const text = await response.text();
        assert.equal(response.status, 200, v);
        for (const word of ['Mein Paket', 'Bitte ansehen', 'Drin', 'Licht', 'Film', 'Bildzeit']) assert.ok(text.includes(word), `${v}: ${word}`);
        assert.doesNotMatch(text, /FREMD-TITEL|bild\.fremd|Docs\/|lokal\/datei|storage\/v1|\/i\/|\/medien|\/aktion/, v);
        assert.equal(response.headers.get('referrer-policy'), 'no-referrer', v);
        assert.match(response.headers.get('x-robots-tag'), /noindex/);
        assert.equal(response.headers.get('set-cookie'), null);
      }
      const data = await (await p.call('GET', `/s/${mine.token}.json`)).json();
      assert.deepEqual(data.items.map((i) => [i.id, i.revision, i.belongs_to]), [['bild.drin', 1, null], ['vergleich', 1, null], ['film', 1, null], ['vorher', 1, 'vergleich'], ['nachher', 1, 'vergleich']]);
      assert.ok(data.items[0].files.every((f) => f.url.startsWith(`${HOME}/s/${mine.token}/datei/`)));
      const page = await p.text('GET', `/s/${mine.token}`);
      assert.match(page, /<meta property="og:image" content="http/);
      const machine = JSON.parse(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/.exec(page)[1]);
      assert.equal(machine.hasPart.length, 5);
      assert.match(page, /alt="Drin \(Spielbild, Version 0\.2\.4\)/);
    });

    test('every file of the pack arrives, no other', async () => {
      for (const url of await files(mine.token)) {
        const response = await p.call('GET', new URL(url).pathname);
        if (url.endsWith('/video')) {
          assert.equal(response.status, 302);
          assert.equal((await p.reach(response.headers.get('location'))).status, 200);
        } else {
          assert.equal(response.status, 200, url);
          assert.match(await response.text(), /^(thumb|view|full):/);
          assert.equal((await p.call('GET', new URL(url).pathname, { headers: { 'if-none-match': response.headers.get('etag') } })).status, 304);
        }
      }
      const tricks = ['bild.fremd/view', 'bild.fremd/full', 'bild.drin/data', 'bild.drin/video', 'bild.drin/toString', 'bild.drin/__proto__', '..%2Fbild.fremd/view', 'bild.drin%2F..%2Fbild.fremd/view', 'bild.drin/..%2F..%2Fsecret', 'bild.drin/view.webp', 'bild.drin/view%00',
        `bild.drin/${encodeURIComponent('../../bild.fremd/view')}`, 'unbekannt/view'];
      for (const path of tricks) assert.equal((await p.call('GET', `/s/${mine.token}/datei/${path}`)).status, 404, path);
      for (const path of ['/s/../i/bild.fremd', `/s/${mine.token}/../../i/bild.fremd`, `/s/${mine.token}/%2e%2e/%2e%2e/medien`, `/s/${mine.token}//i/bild.fremd`, `/s/${mine.token}/datei`, `/s/${mine.token}/datei/%2e%2e/view`, `/s/${mine.token}/datei/bild.drin/view/x`, `/s/${mine.token}/freigaben`]) {
        const response = await p.call('GET', path);
        assert.ok([303, 404].includes(response.status), path);
        assert.doesNotMatch(await response.text(), /FREMD/);
      }
      assert.equal((await p.call('GET', `/s/${mine.token}/datei/%E0%A4%A/view`)).status, 400);
    });

    test('a report brings its own picture along, foreign ones stay words', async () => {
      const without = await p.pack(phone, { items: ['bericht'] });
      const page = await p.text('GET', `/s/${without.token}`);
      assert.match(page, /Verweis/);
      assert.doesNotMatch(page, /FREMD\.md|bilder\/|<img/);
      const all = await p.pack(phone, { items: ['bericht'], dazu: '1' });
      assert.deepEqual((await (await p.call('GET', `/s/${all.token}.json`)).json()).items.map((i) => i.id).sort(), ['bericht', 'bild.drin', 'bild.fremd']);
    });

    test('the pack keeps the chosen revision, the newer one does not show', async () => {
      const old = await p.pack(phone, { items: ['bild.drin'] });
      const [before] = (await files(old.token)).filter((u) => u.endsWith('/view'));
      const bytes = await p.text('GET', new URL(before).pathname);
      await p.bring(picture('bild.drin', { rev: 2, title: 'ZWEITE-FASSUNG', data: { path: 'Docs/bilder/drin.jpg' } }));
      const text = await p.text('GET', `/s/${old.token}.json`);
      assert.doesNotMatch(text, /ZWEITE-FASSUNG/);
      assert.equal(await p.text('GET', new URL(before).pathname), bytes);
      await p.bring(picture('bild.drin', { rev: 3, title: 'Drin' }));
    });

    test('what is taken out of the portal is gone from the pack as well', async () => {
      const one = await p.pack(phone, { items: ['vorher', 'nachher'] });
      await p.tool('POST', 'remove', { ids: ['vorher'] });
      assert.deepEqual((await (await p.call('GET', `/s/${one.token}.json`)).json()).items.map((i) => i.id), ['nachher']);
      assert.equal((await p.call('GET', `/s/${one.token}/datei/vorher/view`)).status, 404);
      await p.bring(picture('vorher'));
    });

    test('openings are counted, those of the owner are not', async () => {
      const one = await p.pack(phone, { items: ['film'] });
      const opened = async () => (await p.store.select('np_packs', { where: { token: one.token } }))[0].opened;
      await p.call('GET', `/s/${one.token}`, { cookie: phone });
      await p.call('HEAD', `/s/${one.token}`);
      assert.equal(await opened(), 0);
      await p.call('GET', `/s/${one.token}`);
      await p.call('GET', `/s/${one.token}.md`);
      assert.equal(await opened(), 2);
    });

    test('revoked: 410 at once for every page and every file, without contents', async () => {
      const list = await files(mine.token);
      assert.equal(list.length, 10);
      const revoke = await p.call('POST', '/aktion/paket-widerruf', { cookie: phone, form: { token: mine.token } });
      assert.equal(revoke.status, 303);
      for (const path of [...VIEWS.map((v) => `/s/${mine.token}${v}`), ...list.map((u) => new URL(u).pathname), `/s/${mine.token}/datei/bild.fremd/view`]) {
        for (const cookie of [undefined, phone]) {
          const response = await p.call('GET', path, { cookie });
          assert.equal(response.status, 410, path);
          assert.doesNotMatch(await response.text(), /Mein Paket|Bitte ansehen|Drin|FREMD/, path);
          assert.match(response.headers.get('cache-control'), /no-store/);
        }
      }
      assert.match(await p.text('GET', '/pakete', { cookie: phone }), /Widerrufen/);
    });

    test('expired: 410 at once, also for files', async () => {
      const one = await p.pack(phone, { items: ['bild.drin'], ablauf: '1' });
      const list = await files(one.token);
      mock.timers.enable({ apis: ['Date'], now: Date.now() + 86_400_000 + 1000 });
      try {
        for (const path of [...VIEWS.map((v) => `/s/${one.token}${v}`), ...list.map((u) => new URL(u).pathname)]) assert.equal((await p.call('GET', path)).status, 410, path);
      } finally { mock.timers.reset(); }
    });

    test('making a pack: terms and wrong requests', async () => {
      const until = async (form) => (await p.store.select('np_packs', { where: { token: (await p.pack(phone, { items: ['film'], ...form })).token } }))[0].expires_at;
      const days = (t) => Math.round((Date.parse(t) - Date.now()) / 86_400_000);
      assert.equal(await until({ ablauf: 'nie' }), null);
      assert.deepEqual([days(await until({ ablauf: '1' })), days(await until({ ablauf: '7' })), days(await until({ ablauf: '30' })), days(await until({ ablauf: 'ewig' }))], [1, 7, 30, 7]);
      const day = new Date(Date.now() + 3 * 86_400_000).toISOString().slice(0, 10);
      assert.ok((await until({ ablauf: 'tag', tag: day })).startsWith(day));
      for (const form of [{ items: [] }, { items: ['unbekannt'] }, { items: ['film'], title: ' ' }, { items: ['film'], ablauf: 'tag', tag: '2020-01-01' }, { items: ['film'], ablauf: 'tag', tag: 'x' }]) assert.equal((await p.pack(phone, form)).code, 400, JSON.stringify(form));
      assert.equal((await p.call('GET', `/s/${'A'.repeat(22)}`)).status, 404);
      assert.equal((await p.call('GET', '/s/kurz')).status, 404);
      assert.equal((await p.call('POST', '/aktion/paket-widerruf', { cookie: phone, form: { token: 'x' } })).status, 404);
    });
  });
}
