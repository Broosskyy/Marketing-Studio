// Pages without contents say so in plain words, and nowhere does a missing value show through.
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { ROUTES } from '../server/routes.mjs';
import { file, openPortal, picture, sha } from './helfer.mjs';

const LEFTOVER = /\bundefined\b|\bNaN\b|\[object |Invalid Date|\bInfinity\b|>null</;
const PAGES = ROUTES.filter((r) => !r.open && r.method === 'GET' && !r.path.includes(':')).map((r) => r.path);
const visible = (html) => html.replace(/<script[\s\S]*?<\/script>/g, '').replace(/<svg[\s\S]*?<\/svg>/g, '');

test('an empty portal', async () => {
  const p = await openPortal();
  const phone = await p.couple();
  for (const path of [...PAGES, '/suche?q=x', '/medien?art=video', '/freigaben?stand=freigegeben']) {
    const response = await p.call('GET', path, { cookie: phone });
    assert.equal(response.status, 200, path);
    const text = await response.text();
    assert.doesNotMatch(visible(text), LEFTOVER, path);
    if (/^\/(figuren|welten|piloten|einstiege|waffen|ausruestung|faehigkeiten|medien|vergleiche|qualitaet|dokumente|builds)$/.test(path)) {
      assert.match(text, /[Nn]och (nichts|kein)|[Kk]eine? /, path);
      assert.doesNotMatch(text, /<img/, `${path}: nothing that looks like content`);
    }
  }
  await p.end();
});

test('contents that only say the least', async () => {
  const p = await openPortal();
  const film = file('video', 'x');
  const bare = (id, section, kind) => ({ id, section, kind, title: id, sha: sha(id) });
  const ids = ['figuren', 'welten', 'piloten', 'einstiege', 'waffen', 'ausruestung', 'faehigkeiten'].map((s) => bare(`e.${s}`, s, 'eintrag'));
  const more = [bare('v', 'vergleiche', 'vergleich'), bare('m', 'qualitaet', 'messung'), bare('p', 'qualitaet', 'pruefung'), bare('x', 'qualitaet', 'problem'), bare('d', 'dokumente', 'dokument'), bare('b', 'builds', 'build')];
  await p.bring(...ids, ...more, { item: { ...bare('f', 'medien', 'video'), files: [film.entry] }, bodies: [film] }, picture('nur.bild', { origin: null, stage: null, version: null }),
    { ...bare('v2', 'vergleiche', 'vergleich'), data: { pairs: [{ before: 'weg', after: 'nur.bild' }, { before: 'weg', after: 'auch.weg' }, {}], metrics: [{ name: 'a' }] } },
    { ...bare('m2', 'qualitaet', 'messung'), version: '1', data: { metrics: [{ name: 'a' }, { name: 'b', value: 0 }, { name: 'c', value: 1, limit: 0 }] } },
    { ...bare('m3', 'qualitaet', 'messung'), version: '2', data: { metrics: [{ name: 'b', value: 0 }, { name: 'c', value: 1 }] } },
    { ...bare('p2', 'qualitaet', 'pruefung'), data: { rows: [{ part: 'a' }, { part: 'b', result: 'nicht_getestet' }, {}] } });
  const phone = await p.couple();
  const all = (await p.store.select('np_items', { columns: ['id'] })).map((r) => r.id);
  const { token } = await p.pack(phone, { items: all, ablauf: 'nie' });
  for (const path of [...PAGES, ...all.flatMap((id) => [`/i/${id}`, `/i/${id}/fassungen`, `/freigaben/einzeln?i=${id}`]), `/pakete/${token}`, `/s/${token}`, `/s/${token}/einfach`, `/s/${token}.md`]) {
    const response = await p.call('GET', path, { cookie: phone });
    assert.equal(response.status, 200, path);
    assert.doesNotMatch(visible(await response.text()), LEFTOVER, path);
  }
  await p.end();
});
