// Text from outside is text: in titles, comments, values, reports and in the public pages.
import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { markdown } from '../server/markdown.mjs';
import { ROUTES } from '../server/routes.mjs';
import { openPortal, picture, sha, tags } from './helfer.mjs';

const EVIL = `"'><xss-marke onload=alert(1)><script>alert('x')</script><img src=x onerror=alert(1)></textarea></title><!--`;
const DOC = `# Titel ${EVIL}

<script>alert(1)</script>

<xss-marke onclick="x">[klick](javascript:alert(1)) [zwei]( JaVaScRiPt:alert(1)) [drei](data:text/html,<script>alert(1)</script>) [vier](vbscript:x) [fünf](java&#115;cript:alert(1)) [sechs](//boese.example/x)
[sieben](https://example.org/"onmouseover="alert(1)) <https://example.org/><xss-marke>
![bild](javascript:alert(1)) ![b"onerror="alert(1)](https://boese.example/zaehler.gif) ![](data:image/svg+xml,<svg onload=alert(1)>)

[ref]: javascript:alert(1)
[acht][ref]

| ${EVIL.replaceAll('|', '')} | b |
|---|---|
| [x](javascript:alert(1)) | <img src=x onerror=alert(1)> |

\`\`\`html"><xss-marke>
</code></pre><script>alert(1)</script>
\`\`\`

- \`<xss-marke>\` **<xss-marke>** _${EVIL}_

> ${EVIL}
`;

function check(html, name) {
  assert.ok(html.length > 50, name);
  for (const [tag, attributes] of tags(html)) {
    assert.notEqual(tag, 'xss-marke', name);
    if (tag === 'script') assert.ok(attributes.nonce || /^application\/(ld\+)?json$/.test(attributes.type), `${name}: script`);
    if (tag === 'iframe' || tag === 'object' || tag === 'embed' || tag === 'base') assert.fail(`${name}: ${tag}`);
    for (const [key, value] of Object.entries(attributes)) {
      assert.ok(!key.startsWith('on'), `${name}: <${tag} ${key}>`);
      assert.notEqual(key, 'style', `${name}: <${tag} style>`);
      if (['href', 'src', 'action', 'poster', 'formaction', 'srcset'].includes(key)) {
        assert.doesNotMatch(value.replace(/&#(\d+);/g, (_, n) => String.fromCharCode(n)).trim(), /^(javascript|vbscript|data):/i, `${name}: ${key}`);
        if (tag === 'img' || tag === 'video' || tag === 'source') assert.doesNotMatch(value, /boese\.example/, `${name}: a foreign picture tells its owner who reads`);
      }
    }
  }
}

test('the search for tags finds what it should find', () => {
  assert.throws(() => check(`${'x'.repeat(60)}<p title="a"><xss-marke onload=alert(1)>`, 'a'));
  assert.throws(() => check(`${'x'.repeat(60)}<img src=x onerror=alert(1)>`, 'b'));
  assert.throws(() => check(`${'x'.repeat(60)}<script>alert(1)</script>`, 'c'));
  assert.throws(() => check(`${'x'.repeat(60)}<a href="javascript:alert(1)">`, 'd'));
});

test('Markdown makes no tags of its own accord', () => {
  const { html } = markdown(DOC);
  check(String(html), 'markdown');
  assert.match(String(html), /klick/);
  assert.match(String(html), /&lt;script&gt;/);
  for (const source of ['[a](javascript:alert(1))', '[a](JAVASCRIPT:alert(1))', '[a](java\tscript:alert(1))', '[a](java\nscript:alert(1))', '[a](\u0001javascript:alert(1))', '[a](&#106;avascript:alert(1))', '<javascript:alert(1)>', '[a](javascript&colon;alert(1))', '[a]( data:text/html;base64,xx)']) {
    const out = String(markdown(source).html);
    for (const [tag, attributes] of tags(out)) if (tag === 'a') assert.match(attributes.href, /^(https?:|mailto:|#|\/i\/)/, `${JSON.stringify(source)} -> ${out}`);
  }
});

test('Markdown stays quick with nasty texts', () => {
  for (const text of ['['.repeat(20000), '*'.repeat(20000), '`'.repeat(20001), '![a]('.repeat(5000), '> '.repeat(5000), '| '.repeat(10000), '_a'.repeat(10000), '<'.repeat(20000), `${' '.repeat(20000)}x`, '- '.repeat(5000)]) {
    const start = performance.now();
    markdown(text);
    assert.ok(performance.now() - start < 1500, `${text.slice(0, 8)}: ${Math.round(performance.now() - start)} ms`);
  }
});

describe('pages with hostile contents', () => {
  let p;
  let phone;
  let token;
  const evil = (id, more) => ({ title: EVIL, summary: EVIL, tags: [EVIL.slice(0, 50)], version: EVIL.slice(0, 50), body: DOC, ...more, id, sha: sha(id) });
  before(async () => {
    p = await openPortal();
    const facts = { family: EVIL, code: EVIL.slice(0, 20), facts: [{ name: EVIL, value: EVIL }], compare: [{ name: EVIL, value: EVIL }], group: EVIL };
    const items = [
      picture('bild.eins', { title: EVIL, summary: EVIL, data: { ...facts, path: 'Docs/a.jpg' } }), picture('bild.zwei', { title: EVIL }),
      ...['vorschau', 'figuren', 'welten', 'piloten', 'einstiege', 'waffen', 'ausruestung', 'faehigkeiten'].map((section) => evil(`e.${section}`, { section, kind: 'eintrag', data: facts })),
      evil('d.eins', { section: 'dokumente', kind: 'dokument', data: { path: 'Docs/a.md' } }),
      evil('v.eins', { section: 'vergleiche', kind: 'vergleich', data: { pairs: [{ before: 'bild.eins', after: 'bild.zwei', label: EVIL }], metrics: [{ name: EVIL, before: 1, after: EVIL, unit: EVIL, better: 'low', source: EVIL }] } }),
      evil('p.eins', { section: 'qualitaet', kind: 'pruefung', data: { build: EVIL, rows: [{ part: EVIL, passed: 1, failed: 2, errors: 0, result: 'fehlgeschlagen' }, { part: EVIL, passed: EVIL, failed: null, errors: {}, result: EVIL }] } }),
      ...[1, 2].map((n) => evil(`m.${n}`, { section: 'qualitaet', kind: 'messung', version: `0.${n}`, data: { build: EVIL, metrics: [{ name: EVIL, value: n, unit: EVIL, better: 'low', limit: 5, source: EVIL }, { name: 'x', value: EVIL }] } })),
      evil('x.eins', { section: 'qualitaet', kind: 'problem', data: { state: 'offen', severity: EVIL } }),
      evil('b.eins', { section: 'builds', kind: 'build', data: { version: EVIL, platform: EVIL, built_at: EVIL, bytes: EVIL, sha256: EVIL, download: 'javascript:alert(1)', recommended: true, changes: [EVIL, 7], problems: [EVIL] } }),
    ];
    const done = await p.bring(...items);
    assert.equal(done.status, 200, JSON.stringify(done).slice(0, 500));
    await p.tool('POST', 'board', { version: EVIL.slice(0, 60), summary: EVIL, phase: { name: EVIL, text: EVIL, done: 1, total: 3 }, running: [{ title: EVIL, text: EVIL, item: 'bild.eins' }], done: [{ title: EVIL }], open: [{ title: EVIL }], problems: [{ title: EVIL, text: EVIL }] });
    await p.tool('POST', 'run', { id: 'lauf', errors: [EVIL] });
    const { url } = await p.tool('POST', 'pair', {});
    phone = p.cookieOf(await p.call('POST', new URL(url).pathname, { headers: { 'user-agent': EVIL } }));
    await p.judge(phone, { item: 'bild.eins', rev: 1, status: 'ueberarbeitung', text: EVIL });
    await p.judge(phone, { item: 'd.eins', rev: 1, text: EVIL });
    await p.tool('POST', 'answer', { item: 'bild.eins', rev: 1, text: EVIL });
    await p.bring(picture('bild.eins', { rev: 2, title: EVIL, summary: EVIL, note: EVIL }));
    token = (await p.pack(phone, { title: EVIL, text: EVIL, items: items.map((i) => (i.item ?? i).id), dazu: '1' })).token;
  });
  after(() => p.end());

  test('private pages', async () => {
    const ids = (await p.store.select('np_items', { columns: ['id'] })).map((r) => r.id);
    const paths = [
      ...ROUTES.filter((r) => !r.open && r.method === 'GET' && !r.path.includes(':') && !r.path.startsWith('/daten') && !r.path.endsWith('.md')).map((r) => r.path),
      ...ids.map((id) => `/i/${id}`), '/i/bild.eins/fassungen', '/i/bild.eins?fassung=1', `/pakete/${token}`, `/pakete/neu?items=${ids.join(',')}`, '/pakete/neu', '/einstiege?vergleich=1', '/freigaben/einzeln?i=d.eins', '/freigaben/einzeln?teil=1',
      `/suche?q=${encodeURIComponent(EVIL)}`, '/suche?q=xss', `/medien?version=${encodeURIComponent(EVIL)}`, `/medien?q=${encodeURIComponent(EVIL)}&art=${encodeURIComponent(EVIL)}`, `/figuren?familie=${encodeURIComponent(EVIL)}`, `/freigaben?stand=${encodeURIComponent(EVIL)}`, `/einstellungen?fehler=${encodeURIComponent(EVIL)}`,
    ];
    assert.ok(paths.length > 40);
    for (const path of paths) {
      const response = await p.call('GET', path, { cookie: phone });
      assert.equal(response.status, 200, path);
      check(await response.text(), path);
    }
  });

  test('public pages', async () => {
    for (const v of ['', '/einfach']) {
      const response = await p.call('GET', `/s/${token}${v}`);
      assert.equal(response.status, 200, v);
      check(await response.text(), `/s/…${v}`);
    }
    const page = await p.text('GET', `/s/${token}`);
    for (const [, block] of page.matchAll(/<script type="application\/(?:ld\+)?json"[^>]*>([\s\S]*?)<\/script>/g)) {
      assert.doesNotMatch(block, /</);
      JSON.parse(block);
    }
    const data = await p.call('GET', `/s/${token}.json`);
    assert.match(data.headers.get('content-type'), /^application\/json/);
    assert.equal((await data.json()).title, EVIL.trim());
    assert.match((await p.call('GET', `/s/${token}.md`)).headers.get('content-type'), /^text\/markdown/);
  });

  test('doors', async () => {
    check(await p.text('GET', `/anmelden?weiter=${encodeURIComponent(`/${EVIL}`)}`), 'anmelden');
    check(await p.text('GET', `/koppeln/${encodeURIComponent(EVIL)}`), 'koppeln');
    check(await p.text('GET', `/${encodeURIComponent(EVIL)}`, { cookie: phone }), 'nicht gefunden');
  });
});
