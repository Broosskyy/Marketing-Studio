// The API of the local tool.
import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { KINDS_OF_STORE, file, openPortal, picture } from './helfer.mjs';

for (const kind of KINDS_OF_STORE) {
  describe(`sync with ${kind}`, () => {
    let p;
    before(async () => { p = await openPortal(kind); });
    after(() => p.end());
    const rows = (table, where) => p.store.select(table, { where });

    test('the second run changes nothing and uploads nothing', async () => {
      const things = [picture('bild.a', { tags: ['b', 'a'], sort: 1.5, data: { path: 'Docs/bilder/a.jpg', zahl: 0.1, tief: { x: [1, null, 'ä'] } }, captured_at: '2026-12-24T19:00:00+01:00', summary: 'Zeile\nzwei' }), picture('bild.b')];
      const first = await p.bring(...things);
      assert.deepEqual([first.plan.created, first.plan.uploads.length, first.created], [['bild.a', 'bild.b'], 6, ['bild.a', 'bild.b']]);
      const all = async () => JSON.stringify([await rows('np_items'), await rows('np_revs')]);
      const before = await all();
      const stamp = (await rows('np_settings', { key: 'stamp' }))[0].value;
      const second = await p.bring(...things);
      assert.deepEqual([second.plan.known, second.plan.uploads, second.unchanged, second.created, second.revised, second.updated], [['bild.a', 'bild.b'], [], ['bild.a', 'bild.b'], [], [], []]);
      assert.equal(await all(), before);
      assert.equal((await rows('np_settings', { key: 'stamp' }))[0].value, stamp, 'pages do not have to be read again');
      assert.equal((await rows('np_items', { id: 'bild.a' }))[0].captured_at, '2026-12-24T18:00:00.000Z');
    });

    test('a new sha makes a new revision, new words with the same sha do not', async () => {
      const words = picture('bild.a', { title: 'Neuer Titel' });
      assert.deepEqual((await p.bring(words)).updated, ['bild.a']);
      assert.deepEqual((await rows('np_items', { id: 'bild.a' })).map((r) => [r.rev, r.title]), [[1, 'Neuer Titel']]);
      assert.deepEqual((await p.bring(picture('bild.a', { rev: 2, title: 'Zweite' }))).revised, ['bild.a']);
      const revs = (await rows('np_revs', { item: 'bild.a' })).sort((a, b) => a.rev - b.rev);
      assert.deepEqual(revs.map((r) => [r.rev, r.content.title]), [[1, 'Neuer Titel'], [2, 'Zweite']], 'the old revision keeps its words and files');
      assert.notEqual(revs[0].files[0].path, revs[1].files[0].path);
    });

    test('commit refuses the whole parcel when a file is missing or has another size', async () => {
      const good = picture('bild.gut');
      const lost = picture('bild.verloren');
      const items = [good.item, lost.item];
      const plan = await p.tool('POST', 'plan', { items });
      for (const up of plan.uploads.filter((u) => !u.path.startsWith(lost.item.files[2].path.slice(0, 16)))) {
        const body = [...good.bodies, ...lost.bodies].find((f) => f.entry.path === up.path).body;
        await p.reach(up.url, { method: 'PUT', headers: up.headers, body });
      }
      const refused = await p.tool('POST', 'commit', { items });
      assert.deepEqual([refused.status, refused.error, refused.missing], [409, 'dateien_fehlen', [lost.item.files[2].path]]);
      assert.equal((await rows('np_items', { id: ['bild.gut', 'bild.verloren'] })).length, 0);
      const wrong = structuredClone(good.item);
      wrong.files[0].bytes += 1;
      assert.equal((await p.tool('POST', 'commit', { items: [wrong] })).status, 409);
      assert.deepEqual((await p.bring(good, lost)).created, ['bild.gut', 'bild.verloren']);
    });

    test('a file with the same content is asked for only once', async () => {
      const f = file('view', 'geteilt');
      const make = (id) => ({ item: { ...picture(id).item, files: [f.entry] }, bodies: [f] });
      assert.equal((await p.bring(make('teil.1'), make('teil.2'))).plan.uploads.length, 1);
      assert.equal((await p.bring(make('teil.3'))).plan.uploads.length, 0);
    });

    test('wrong contents are refused and named', async () => {
      const ok = picture('x').item;
      const cases = {
        id: [{ id: 'Groß' }, { id: '../x' }, { id: 'a/b' }, { id: '' }, { id: 7 }, { id: 'a'.repeat(121) }, { id: '.x' }],
        section: [{ section: 'loot' }, { section: 'toString' }, { section: null }], kind: [{ kind: 'spiel' }], origin: [{ origin: 'echt' }], stage: [{ stage: 'fertig' }], maturity: [{ maturity: 'x' }],
        title: [{ title: '' }, { title: null }, { title: 5 }, { title: 'x'.repeat(301) }], sha: [{ sha: 'kein' }, { sha: null }],
        parent: [{ parent: 'x' }, { parent: 'A B' }], tags: [{ tags: 'a' }, { tags: [1] }], data: [{ data: [] }],
        'data.pairs': [{ data: { pairs: {} } }, { data: { pairs: ['a'] } }], 'data.rows': [{ data: { rows: 'x' } }, { data: { rows: [null] } }], 'data.changes': [{ data: { changes: [{}] } }], 'data.facts': [{ data: { facts: [[]] } }],
        'data.path': ['C:/x/a.md', 'c:a.md', '/etc/passwd', '\\\\pc\\a', '~/a', 'a/../../b', 'a\\b'].map((path) => ({ data: { path } })),
        files: [{ files: [{ role: 'thumb' }] }, ...['../../x/view.webp', '0123456789abcdef/view.webp/..', 'http://x/view.webp'].map((path) => ({ files: [{ role: 'view', path, type: 'image/webp', bytes: 5 }] })),
          { files: [{ ...ok.files[0], bytes: 50 * 1024 * 1024 + 1 }] }, { files: [{ ...ok.files[0], role: 'exe' }] }, { files: [ok.files[0], ok.files[0]] }, { files: [{ ...ok.files[0], type: 'text/html; x' }] }],
        captured_at: [{ captured_at: 'gestern' }],
      };
      for (const [field, list] of Object.entries(cases)) {
        for (const change of list) {
          const got = await p.tool('POST', 'commit', { items: [{ ...ok, ...change }] });
          assert.equal(got.status, 400, JSON.stringify(change).slice(0, 100));
          assert.ok(got.problems.some((x) => x.field === field), `${field}: ${JSON.stringify(got.problems)}`);
        }
      }
      assert.equal((await p.tool('POST', 'commit', { items: [ok, ok] })).status, 400, 'twice the same id');
      assert.equal((await p.tool('POST', 'commit', { items: Array(101).fill(ok) })).status, 400);
      assert.equal((await p.tool('POST', 'commit', { items: 'x' })).status, 400);
      assert.equal((await p.tool('POST', 'plan', 'kein json')).status, 400);
      assert.equal((await rows('np_items', { id: 'x' })).length, 0);
      assert.equal((await p.tool('POST', 'commit', { items: [], fett: 'x'.repeat(4 * 1024 * 1024) })).status, 413);
    });

    test('start page, runs and usage', async () => {
      const board = { version: '0.2.4', phase: { name: 'Pilotphase', done: 4, total: 9 }, running: [{ title: 'Licht', item: 'bild.a' }], problems: [{ title: 'P', severity: 'hoch' }, { title: 'Q', severity: 'riesig' }] };
      assert.deepEqual((({ ok, changed }) => [ok, changed])(await p.tool('POST', 'board', board)), [true, true]);
      assert.equal((await p.tool('POST', 'board', board)).changed, false);
      assert.equal((await p.tool('POST', 'board', { running: [{}] })).status, 400);
      const { value } = (await rows('np_settings', { key: 'board' }))[0];
      assert.deepEqual([value.problems[0].severity, value.problems[1].severity], ['hoch', undefined]);
      const run = { id: 'lauf-1', started_at: '2026-12-25T10:00:00Z', finished_at: '2026-12-25T10:01:00Z', created: 1, bytes: 5_000_000_000, errors: ['eins'] };
      assert.equal((await p.tool('POST', 'run', run)).ok, true);
      assert.equal((await p.tool('POST', 'run', { ...run, created: 2 })).ok, true);
      assert.deepEqual((await rows('np_runs')).map((r) => [r.created, r.bytes, r.errors]), [[2, 5_000_000_000, ['eins']]]);
      const usage = await p.tool('GET', 'usage');
      assert.ok(usage.files > 0 && usage.bytes > 0 && usage.budget === 800_000_000);
    });

    test('hidden contents are gone everywhere, their judgements stay, a new commit brings them back', async () => {
      const cookie = await p.couple();
      await p.judge(cookie, { item: 'bild.b', rev: 1, status: 'freigegeben' });
      assert.deepEqual((await p.tool('POST', 'remove', { ids: ['bild.b', 'unbekannt'] })).removed, ['bild.b']);
      assert.deepEqual((await p.tool('POST', 'remove', { ids: ['bild.b'] })).removed, []);
      assert.equal((await p.call('GET', '/i/bild.b', { cookie })).status, 404);
      assert.doesNotMatch(await p.text('GET', '/medien', { cookie }), /bild\.b"/);
      assert.equal((await p.judge(cookie, { item: 'bild.b', rev: 1, status: 'abgelehnt' })).code, 404);
      assert.deepEqual((await p.bring(picture('bild.b'))).updated, ['bild.b']);
      assert.equal((await p.tool('GET', 'feedback')).states['bild.b'].status, 'freigegeben', 'the same revision, so the same judgement');
    });

    test('the tool answers, but it can never approve or reject', async () => {
      const at = { item: 'bild.a', rev: 2 };
      for (const status of ['freigegeben', 'abgelehnt', 'ueberarbeitung', 'neu', 'offen', 'x', '']) assert.equal((await p.tool('POST', 'answer', { ...at, status, text: 'x' })).status, 400, status);
      assert.equal((await p.tool('POST', 'answer', { ...at, rev: 9, text: 'x' })).status, 404);
      assert.equal((await p.tool('POST', 'answer', { ...at, status: null })).status, 400);
      const one = await p.tool('POST', 'answer', { ...at, status: 'in_pruefung', text: 'Schaue ich an.' });
      const two = await p.tool('POST', 'answer', { ...at, status: 'in_pruefung', text: 'Schaue ich an.' });
      assert.deepEqual([one.created, two.created, one.id === two.id], [true, false, true]);
      const own = await p.tool('POST', 'answer', { ...at, id: 'o-ich-bin-der-besitzer', text: 'x' });
      assert.match(own.id, /^c-/);
      assert.deepEqual([...new Set((await rows('np_reviews', { item: 'bild.a' })).map((r) => r.by))], ['claude']);
      const { reviews, now } = await p.tool('GET', 'feedback');
      assert.equal(reviews.length, 3);
      assert.deepEqual((await p.tool('GET', `feedback?since=${encodeURIComponent(now)}`)).reviews, []);
      assert.equal((await p.tool('GET', 'feedback?since=morgen')).status, 400);
    });
  });
}

