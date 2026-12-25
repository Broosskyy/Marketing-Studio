// The free amount of data: review links stop their pictures and films in time, the texts stay.
import assert from 'node:assert/strict';
import { after, before, describe, mock, test } from 'node:test';
import { KINDS_OF_STORE, file, openPortal, picture, sha } from './helfer.mjs';
import { asked, createTraffic, nextMonth } from '../server/traffic.mjs';

test('a piece of a film counts as this piece', () => {
  for (const [range, bytes] of [[null, 100], ['bytes=0-', 100], ['bytes=40-', 60], ['bytes=0-1', 2], ['bytes=90-900', 10], ['bytes=-5', 5], ['bytes=200-', 0], ['items=1', 100], ['bytes=-', 100]]) assert.equal(asked(range, 100), bytes, String(range));
  assert.equal(nextMonth(Date.parse('2026-12-25T10:00:00Z')), '2027-01-01T00:00:00.000Z');
});

for (const kind of KINDS_OF_STORE) {
  describe(`traffic with ${kind}`, () => {
    let p;
    let phone;
    let pack;
    const film = file('video', 'film', { seconds: 3, fps: 30, audio: false });
    const size = file('view', 'bild 1').entry.bytes;
    before(async () => {
      p = await openPortal(kind, { monthly: size * 3 + film.entry.bytes });
      await p.bring(picture('bild', { title: 'Ein Bild' }), { item: { id: 'film', section: 'medien', kind: 'video', title: 'Film', origin: 'spielbild', sha: sha('film'), files: [film.entry] }, bodies: [film] });
      phone = await p.couple();
      pack = await p.pack(phone, { title: 'Paket', items: ['bild', 'film'] });
    });
    after(() => p.end());
    const get = (role, item = 'bild', more = {}) => p.call('GET', `/s/${pack.token}/datei/${item}/${role}`, more);

    test('counts what goes out, not what the reader already has', async () => {
      const first = await get('view');
      assert.equal(first.status, 200);
      await first.text();
      assert.equal((await get('view', 'bild', { headers: { 'if-none-match': first.headers.get('etag') } })).status, 304);
      assert.equal((await p.call('HEAD', `/s/${pack.token}/datei/bild/view`)).status, 200);
      assert.equal((await get('video', 'film')).status, 302);
      const rows = await p.store.select('np_traffic');
      assert.equal(rows.length, 1);
      assert.equal(Number(rows[0].bytes), size + film.entry.bytes);
      assert.match(await p.text('GET', '/einstellungen', { cookie: phone }), /Datenvolumen der Freigabelinks/);
    });

    test('many at once are all counted', async () => {
      const traffic = createTraffic(p.store, 1000);
      const now = Date.parse('2031-05-05T00:00:00Z');
      await Promise.all(Array.from({ length: 30 }, () => traffic.take(now, 10)));
      const [row] = await p.store.select('np_traffic', { where: { month: '2031-05' } });
      assert.equal(Number(row.bytes), 300);
      const second = createTraffic(p.store, 1000);
      await second.take(now, 100);
      assert.equal(await second.used(now), 400);
      await assert.rejects(second.take(now, 601), { status: 429 });
      assert.equal(await second.used(Date.parse('2031-06-01T00:00:00Z')), 0);
    });

    test('at the limit pictures and films stop, texts stay, the next month opens again', async () => {
      while ((await get('view')).status === 200);
      assert.equal((await get('view')).status, 429);
      assert.equal((await get('video', 'film')).status, 429);
      await createTraffic(p.store).take(Date.now(), size * 3);
      mock.timers.enable({ apis: ['Date'], now: Date.now() + 61_000 });
      try {
        for (const v of ['', '/einfach', '.json', '.md']) {
          const response = await p.call('GET', `/s/${pack.token}${v}`);
          const text = await response.text();
          assert.equal(response.status, 200, v);
          assert.match(text, /pausieren bis zum/, v);
          assert.match(text, /Ein Bild/, v);
        }
        assert.match(await p.text('GET', '/einstellungen', { cookie: phone }), /pausieren bis zum/);
        mock.timers.setTime(Date.parse(nextMonth(Date.now())) + 1000);
        const later = await p.pack(phone, { title: 'Neu', items: ['bild'] });
        assert.equal((await p.call('GET', `/s/${later.token}/datei/bild/view`)).status, 200);
      } finally {
        mock.timers.reset();
      }
    });
  });
}
