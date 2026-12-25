// Both kinds of data access have to behave the same: the folder on this PC and the edge function with the database behind it.
import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { KINDS_OF_STORE, file, openStore } from './helfer.mjs';

const T = (n) => new Date(Date.UTC(2026, 11, 1, 0, 0, n)).toISOString();
const item = (id, more = {}) => ({ id, section: 'medien', kind: 'bild', title: id, rev: 1, created_at: T(0), updated_at: T(0), ...more });

for (const kind of KINDS_OF_STORE) {
  describe(`store ${kind}`, () => {
    let at;
    let store;
    before(async () => { at = await openStore(kind); store = at.store; });
    after(() => at.end());

    test('writes, reads, orders, limits and chooses columns', async () => {
      const rows = await store.insert('np_items', [item('b', { sort: 2 }), item('a', { sort: 2.5, tags: ['x'], data: { z: 1, a: { lang: 'ä"\\,)' } } }), item('c')]);
      assert.equal(rows.length, 3);
      assert.deepEqual((await store.select('np_items', { order: ['sort'] })).map((r) => r.id), ['b', 'a', 'c'], 'empty values last');
      assert.deepEqual((await store.select('np_items', { order: ['-sort'] })).map((r) => r.id), ['a', 'b', 'c'], 'empty values last, also downwards');
      assert.deepEqual(await store.select('np_items', { order: ['-id'], limit: 1, columns: ['id', 'removed_at'] }), [{ id: 'c', removed_at: null }]);
      const [a] = await store.select('np_items', { where: { id: 'a' } });
      assert.deepEqual([a.tags, a.data, a.sort, a.summary, a.created_at], [['x'], { z: 1, a: { lang: 'ä"\\,)' } }, 2.5, null, T(0)]);
    });

    test('conditions', async () => {
      const ids = async (where) => (await store.select('np_items', { where, order: ['id'] })).map((r) => r.id);
      assert.deepEqual(await ids({ id: ['a', 'c', 'nicht da'] }), ['a', 'c']);
      assert.deepEqual(await ids({ id: [] }), []);
      assert.deepEqual(await ids({ sort: null }), ['c']);
      assert.deepEqual(await ids({ sort: { gt: 2 } }), ['a']);
      assert.deepEqual(await ids({ sort: { gte: 2, lt: 2.5 } }), ['b']);
      assert.deepEqual(await ids({ sort: { neq: 2 } }), ['a'], 'an empty value is not "different"');
      assert.deepEqual(await ids({ created_at: { lte: T(0) }, id: { neq: 'b' } }), ['a', 'c']);
      const odd = 'eq.1,"x"\\) or 1=1 &id=is.null';
      await store.insert('np_items', [item('odd', { title: odd })]);
      assert.deepEqual(await ids({ title: odd }), ['odd']);
      assert.deepEqual(await ids({ title: [odd, 'a'] }), ['a', 'odd']);
    });

    test('a double key is refused, upsert changes only what it names', async () => {
      await assert.rejects(store.insert('np_items', [item('a')]), { status: 409 });
      await store.upsert('np_items', [{ id: 'a', section: 'medien', kind: 'bild', title: 'neu' }, item('d')]);
      const [a] = await store.select('np_items', { where: { id: 'a' } });
      assert.deepEqual([a.title, a.sort, a.tags], ['neu', 2.5, ['x']]);
      assert.equal((await store.select('np_items', { where: { id: 'd' } })).length, 1);
    });

    test('update and remove give back what they touched and never work without a condition', async () => {
      assert.deepEqual((await store.update('np_items', { id: ['b', 'c'] }, { removed_at: T(5) })).map((r) => [r.id, r.removed_at]).sort(), [['b', T(5)], ['c', T(5)]]);
      assert.deepEqual(await store.update('np_items', { id: 'b', removed_at: null }, { title: 'x' }), []);
      assert.deepEqual((await store.remove('np_items', { id: 'd' })).map((r) => r.id), ['d']);
      await assert.rejects(store.update('np_items', {}, { title: 'x' }));
      await assert.rejects(store.remove('np_items', {}));
      await assert.rejects(store.remove('np_items'));
    });

    test('reviews are only added to', async () => {
      const row = { id: 'o-1', item: 'a', rev: 1, status: 'freigegeben', by: 'owner', created_at: T(1) };
      await store.insert('np_reviews', [row]);
      await assert.rejects(store.upsert('np_reviews', [{ ...row, status: 'abgelehnt' }]));
      await assert.rejects(store.update('np_reviews', { id: 'o-1' }, { status: null }));
      await assert.rejects(store.remove('np_reviews', { id: 'o-1' }));
      assert.equal((await store.select('np_reviews'))[0].status, 'freigegeben');
    });

    test('unknown tables, columns, operators and paths are refused', async () => {
      for (const table of ['np_gateway', 'auth.users', 'np_items?select=*', '__proto__', 'constructor']) await assert.rejects(store.select(table), undefined, table);
      await assert.rejects(store.select('np_items', { where: { 'data->>x': 1 } }));
      await assert.rejects(store.select('np_items', { where: { id: { like: '%' } } }));
      await assert.rejects(store.select('np_items', { order: ['id;drop'] }));
      await assert.rejects(store.select('np_items', { columns: ['*'] }));
      await assert.rejects(store.insert('np_items', [{ id: 'x', evil: 1 }]));
      await assert.rejects(store.insert('np_items', [{ title: 'ohne id' }]));
      for (const path of ['../secret', '0123456789abcdef/../x.webp', '/0123456789abcdef/view.webp', '0123456789abcdef/view.webp?x=1', '0123456789ABCDEF/view.webp', '']) {
        for (const op of ['signUploads', 'signUrls', 'stat', 'deleteFiles']) await assert.rejects(store[op]([path], 60), undefined, `${op} ${path}`);
      }
    });

    test('files: upload, size, signed address, delete', async () => {
      const { body, entry } = file('view', 'eine Datei');
      const [up] = await store.signUploads([entry.path]);
      assert.equal(up.path, entry.path);
      assert.deepEqual(await store.stat([entry.path]), {});
      assert.equal((await at.reach(up.url, { method: 'PUT', headers: up.headers, body })).ok, true);
      assert.deepEqual(await store.stat([entry.path, '0000000000000000/view.webp']), { [entry.path]: body.length });
      const { [entry.path]: link } = await store.signUrls([entry.path], 60);
      const got = await store.open(link);
      assert.deepEqual([got.status, got.headers.get('content-type'), Buffer.from(await got.arrayBuffer()).equals(body)], [200, 'image/webp', true]);
      assert.equal((await store.open(link.replace(/(s|token)=[^&]+/, '$1=falsch'))).ok, false);
      const usage = await store.usage();
      assert.deepEqual([usage.files, usage.bytes, usage.database > 0], [1, body.length, true]);
      await store.deleteFiles([entry.path]);
      assert.deepEqual(await store.stat([entry.path]), {});
    });

    test('more rows than one page of the database', async () => {
      const rows = Array.from({ length: 1234 }, (_, i) => ({ id: `t${i}`, who: 'x', at: T(i % 50), ok: null }));
      for (let i = 0; i < rows.length; i += 400) await store.insert('np_tries', rows.slice(i, i + 400));
      const all = await store.select('np_tries', { order: ['at'] });
      assert.equal(new Set(all.map((r) => r.id)).size, 1234);
      assert.equal((await store.select('np_tries', { limit: 1100 })).length, 1100);
    });
  });
}
