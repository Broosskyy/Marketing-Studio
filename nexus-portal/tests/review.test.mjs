// A judgement belongs to one revision.
import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { statusOf } from '../server/status.mjs';
import { KINDS_OF_STORE, openPortal, picture } from './helfer.mjs';

const r = (rev, status, by = 'owner') => ({ rev, status, by });

test('rules for the status', () => {
  const is = (rev, reviews, status) => assert.equal(statusOf(rev, reviews).status, status, JSON.stringify([rev, reviews]));
  is(1, [], 'neu');
  is(1, [r(1, null)], 'neu');
  is(1, [r(1, 'freigegeben')], 'freigegeben');
  is(1, [r(1, 'freigegeben'), r(1, 'offen')], 'offen');
  is(1, [r(1, 'freigegeben'), r(1, null)], 'freigegeben');
  is(2, [], 'offen');
  is(2, [r(1, 'freigegeben')], 'offen');
  is(2, [r(1, 'abgelehnt')], 'offen');
  is(2, [r(1, 'ueberarbeitung')], 'ueberarbeitet');
  is(3, [r(1, 'ueberarbeitung')], 'ueberarbeitet');
  is(3, [r(1, 'ueberarbeitung'), r(2, 'freigegeben')], 'offen');
  is(2, [r(1, 'ueberarbeitung'), r(2, 'in_pruefung', 'claude')], 'in_pruefung');
  is(1, [r(1, 'freigegeben', 'claude')], 'neu');
  is(1, [r(1, 'ueberarbeitung'), r(1, 'freigegeben', 'claude')], 'ueberarbeitung');
  assert.equal(statusOf(3, [r(1, 'freigegeben')]).approved.rev, 1);
  assert.equal(statusOf(3, [r(1, 'freigegeben'), r(1, 'abgelehnt')]).approved, null);
  assert.equal(statusOf(1, [r(1, 'freigegeben')]).approved, null);
});

for (const kind of KINDS_OF_STORE) {
  describe(`review with ${kind}`, () => {
    let p;
    let phone;
    before(async () => { p = await openPortal(kind); await p.bring(picture('a'), picture('b')); phone = await p.couple(); });
    after(() => p.end());
    const state = async (id) => (await p.tool('GET', 'feedback')).states[id];

    test('a new revision never inherits an approval', async () => {
      assert.equal((await p.judge(phone, { item: 'a', rev: 1, status: 'freigegeben' })).status, 'freigegeben');
      assert.deepEqual(await state('a'), { rev: 1, status: 'freigegeben' });
      await p.bring(picture('a', { rev: 2 }));
      assert.deepEqual(await state('a'), { rev: 2, status: 'offen' });
      const page = await p.text('GET', '/i/a', { cookie: phone });
      assert.match(page, /Fassung 1 wurde am [^<]*freigegeben/);
      assert.match(await p.text('GET', '/freigaben', { cookie: phone }), /data-id="a"/);
      const old = await p.judge(phone, { item: 'a', rev: 1, status: 'freigegeben' });
      assert.deepEqual([old.current, old.status], [false, 'offen'], 'judging the old one does not touch the new one');
      assert.match(old.message, /für sie zählt das nicht/);
    });

    test('only questions and what was judged before wait for the owner', async () => {
      await p.bring(picture('still'), picture('frage', { data: { decide: 'Soll das so bleiben?', decide_sort: 0 } }));
      const queue = await p.text('GET', '/freigaben', { cookie: phone });
      assert.match(queue, /data-id="frage"/);
      assert.doesNotMatch(queue, /data-id="still"/);
      assert.match(await p.text('GET', '/freigaben?stand=neu', { cookie: phone }), /data-id="still"/, 'everything new stays within reach');
      assert.match(await p.text('GET', '/freigaben/einzeln?i=frage', { cookie: phone }), /Soll das so bleiben\?/);
      assert.match(await p.text('GET', '/i/frage', { cookie: phone }), /Soll das so bleiben\?/);
      await p.judge(phone, { item: 'frage', rev: 1, status: 'freigegeben' });
      assert.doesNotMatch(await p.text('GET', '/freigaben', { cookie: phone }), /data-id="frage"/);
    });

    test('a section shows every single entry, collections are only links', async () => {
      const entry = (id, more) => picture(id, { section: 'figuren', kind: 'eintrag', ...more });
      await p.bring(entry('alle', { data: { collection: true, family: 'Entwürfe' } }), entry('sippe', { parent: 'alle', data: { collection: true, family: 'Seltsames' } }), entry('tief', { parent: 'sippe', data: { family: 'Seltsames' } }));
      const page = await p.text('GET', '/figuren', { cookie: phone });
      assert.match(page, /<article[^>]*data-id="tief"/);
      assert.doesNotMatch(page, /<article[^>]*data-id="(alle|sippe)"/);
      assert.match(page, /href="\/i\/sippe"/);
      assert.match(page, /href="\/i\/alle"/);
    });

    test('a wish for a change needs words, and the next revision says it is done', async () => {
      assert.equal((await p.judge(phone, { item: 'b', rev: 1, status: 'ueberarbeitung' })).code, 400);
      assert.equal((await p.judge(phone, { item: 'b', rev: 1, status: 'ueberarbeitung', text: 'Heller', x: 0.25, y: 0.123456 })).status, 'ueberarbeitung');
      const { reviews } = await p.tool('GET', 'feedback');
      assert.deepEqual((({ spot, text, by, current }) => ({ spot, text, by, current }))(reviews.at(-1)), { spot: { x: 0.25, y: 0.1235 }, text: 'Heller', by: 'owner', current: true });
      await p.bring(picture('b', { rev: 2 }));
      assert.equal((await state('b')).status, 'ueberarbeitet');
    });

    test('nothing is overwritten, wrong requests change nothing', async () => {
      const before = (await p.store.select('np_reviews')).length;
      await p.judge(phone, { item: 'b', rev: 2, status: 'abgelehnt' });
      await p.judge(phone, { item: 'b', rev: 2, status: 'offen' });
      await p.judge(phone, { item: 'b', rev: 2, text: 'Nur ein Satz' });
      assert.equal((await p.store.select('np_reviews')).length, before + 3);
      assert.equal((await state('b')).status, 'offen');
      const bad = [{ item: 'b', rev: 3, status: 'freigegeben' }, { item: 'b', rev: 0, status: 'freigegeben' }, { item: 'b', status: 'freigegeben' }, { item: 'nichts', rev: 1, status: 'freigegeben' }, { item: '../b', rev: 1, status: 'freigegeben' },
        { item: 'b', rev: 2, status: 'bestanden' }, { item: 'b', rev: 2, status: 'neu' }, { item: 'b', rev: 2 }, { item: 'b', rev: 2, text: '   ' }, { item: 'b', rev: 2, text: 'x', x: 2, y: 0 }, { item: 'b', rev: 2, text: 'x', x: 'a', y: 0 }];
      for (const body of bad) assert.ok([400, 404].includes((await p.judge(phone, body)).code), JSON.stringify(body));
      assert.equal((await p.store.select('np_reviews')).length, before + 3);
    });

    test('marks and the plain form without a script', async () => {
      const post = (path, form) => p.call('POST', path, { cookie: phone, form });
      assert.equal((await post('/aktion/merken', { item: 'a', kind: 'favorit', an: '1' })).headers.get('location'), '/i/a');
      await post('/aktion/merken', { item: 'a', kind: 'favorit', an: '1' });
      assert.deepEqual((await p.tool('GET', 'feedback')).marks, [{ item: 'a', kind: 'favorit' }]);
      await post('/aktion/merken', { item: 'a', kind: 'favorit' });
      assert.deepEqual((await p.tool('GET', 'feedback')).marks, []);
      assert.equal((await post('/aktion/merken', { item: 'a', kind: 'x', an: '1' })).status, 400);
      const done = await post('/aktion/beurteilen', { item: 'a', rev: '2', status: 'freigegeben', weiter: '//boese.example' });
      assert.deepEqual([done.status, done.headers.get('location')], [303, '/']);
      assert.equal((await state('a')).status, 'freigegeben');
    });

    test('a passed test does not look like an approval', async () => {
      const test1 = { id: 'pruefung.1', section: 'qualitaet', kind: 'pruefung', title: 'Regeln', sha: 'a'.repeat(16), data: { build: '0.2.4', rows: [{ part: 'Kampf', passed: 5, failed: 0, errors: 0, result: 'bestanden' }] } };
      await p.bring(test1);
      const page = await p.text('GET', '/i/pruefung.1', { cookie: phone });
      assert.match(page, /Bestanden/);
      assert.match(page, /Neu/);
      const head = page.slice(page.indexOf('<main'), page.indexOf('</main>'));
      assert.doesNotMatch(head, /class="stand s-freigegeben"/);
      assert.match(await p.text('GET', '/qualitaet', { cookie: phone }), /keine Freigabe/);
    });
  });
}
