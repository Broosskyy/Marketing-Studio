// Room for a new version: replaced revisions give up their big files, everything somebody relies on stays whole.
import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { KINDS_OF_STORE, file, openPortal, picture, sha } from './helfer.mjs';

for (const kind of KINDS_OF_STORE) {
  describe(`slim with ${kind}`, () => {
    let p;
    let phone;
    const film = (rev) => { const files = ['thumb', 'poster', 'video'].map((r) => file(r, `film ${rev}`)); return { item: { id: 'film', section: 'medien', kind: 'video', title: 'Film', sha: sha(`film ${rev}`), files: files.map((f) => f.entry) }, bodies: files }; };
    const roles = async (id) => Object.fromEntries((await p.store.select('np_revs', { where: { item: id }, order: ['rev'] })).map((r) => [r.rev, r.files.map((f) => f.role).join(' ')]));
    const whole = async () => {
      for (const r of await p.store.select('np_revs')) for (const [path, bytes] of Object.entries(await p.store.stat(r.files.map((f) => f.path)))) assert.ok(bytes > 0, `${r.item}@${r.rev} ${path}`);
    };
    before(async () => { p = await openPortal(kind); phone = await p.couple(); });
    after(() => p.end());

    test('nothing to give while every revision is the current one', async () => {
      await p.bring(picture('a'), picture('gut'), picture('paket'), picture('doppelt'), picture('zwilling'), film(1));
      const now = await p.tool('POST', 'slim', { need: 1e9 });
      assert.deepEqual([now.freed, now.revisions, now.possible], [0, 0, 0]);
      const soon = await p.tool('POST', 'slim', { need: 0, coming: ['a'] });
      assert.equal(soon.possible, file('full', 'a 1').entry.bytes);
      assert.equal(soon.freed, 0);
      assert.equal((await roles('a'))[1], 'thumb view full');
    });

    test('approved revisions, valid packs and current revisions stay whole', async () => {
      await p.judge(phone, { item: 'gut', rev: 1, status: 'freigegeben' });
      const pack = await p.pack(phone, { title: 'P', items: ['paket'] });
      await p.bring(picture('a', { rev: 2 }), picture('gut', { rev: 2 }), picture('paket', { rev: 2 }), film(2));
      const { freed, revisions, possible } = await p.tool('POST', 'slim', { need: 1e9 });
      assert.deepEqual([freed, revisions, possible], [file('full', 'a 1').entry.bytes + file('video', 'film 1').entry.bytes, 2, 0]);
      assert.deepEqual(await roles('a'), { 1: 'thumb view', 2: 'thumb view full' });
      assert.deepEqual(await roles('film'), { 1: 'thumb poster', 2: 'thumb poster video' });
      assert.equal((await roles('gut'))[1], 'thumb view full');
      assert.equal((await roles('paket'))[1], 'thumb view full');
      await whole();
      assert.match(await p.text('GET', '/i/a/fassungen?a=1&b=2', { cookie: phone }), /Von Fassung 1 gibt es hier nur noch ein kleineres Bild/);
      assert.match(await p.text('GET', '/i/film/fassungen?a=1&b=2', { cookie: phone }), /nur noch ein Standbild/);
      assert.doesNotMatch(await p.text('GET', '/i/gut/fassungen?a=1&b=2', { cookie: phone }), /gibt es hier nur noch/);
      await p.call('POST', '/aktion/paket-widerruf', { cookie: phone, form: { token: pack.token } });
      assert.equal((await p.tool('POST', 'slim', { need: 1 })).revisions, 1, 'a revoked pack holds nothing back');
    });

    test('two behind keep only the small picture, one behind keeps its view, and it stops when there is enough', async () => {
      await p.bring(picture('a', { rev: 3 }));
      const first = await p.tool('POST', 'slim', { need: 1 });
      assert.equal(first.revisions, 1);
      assert.deepEqual(await roles('a'), { 1: 'thumb view', 2: 'thumb view', 3: 'thumb view full' });
      await p.tool('POST', 'slim', { need: 1e9 });
      assert.deepEqual(await roles('a'), { 1: 'thumb', 2: 'thumb view', 3: 'thumb view full' });
      await whole();
      for (const path of ['/i/a', '/i/a?fassung=1', '/i/a/fassungen?a=1&b=3']) assert.equal((await p.call('GET', path, { cookie: phone })).status, 200, path);
    });

    test('a file that another content still shows is not taken away', async () => {
      const one = picture('doppelt');
      await p.bring({ item: { ...one.item, id: 'mit', sha: sha('mit') }, bodies: one.bodies });
      await p.bring(picture('doppelt', { rev: 2 }));
      await p.tool('POST', 'slim', { need: 1e9 });
      assert.equal((await roles('mit'))[1], 'thumb view full');
      await whole();
    });

    test('only the tool may ask, and only properly', async () => {
      assert.equal((await p.call('POST', '/api/sync/slim', { cookie: phone, body: { need: 1 } })).status, 401);
      for (const body of [{}, { need: -1 }, { need: '5' }, { need: 1, coming: 'a' }, { need: 1, coming: ['../x'] }]) assert.equal((await p.tool('POST', 'slim', body)).status, 400, JSON.stringify(body));
    });
  });
}
