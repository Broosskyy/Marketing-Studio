// What a review link shows to anybody: exactly the chosen revisions and nothing else, readable without a script.
import { h } from '../html.mjs';
import { HttpError, html, json, plain, readCookies, securityHeaders } from '../http.mjs';
import { cookieName, findDevice } from '../auth.mjs';
import { count, date, meters, number, time } from '../format.mjs';
import { altText, icon, image, labels, openPage, pictureOf } from '../layout.mjs';
import { jsonText } from '../html.mjs';
import { selectIn } from '../content.mjs';
import { markdown } from '../markdown.mjs';
import { KINDS, MATURITIES, ORIGINS, ORIGIN_TEXT, ROLES, SECTIONS, STAGES } from '../words.mjs';
import { posix } from 'node:path';
import { itemAt } from './item.mjs';
import { metricTable, sumOf, testTable } from './quality.mjs';
import { resultLabel } from '../charts.mjs';
import { buildFacts, comparedValues, facts, film, pair } from './parts.mjs';
import { asked, nextMonth } from '../traffic.mjs';
import { TOKEN, packState } from './packs.mjs';

const GONE = 'Dieses Paket ist nicht mehr verfügbar.';
const PICTURES = new Set(['image/webp', 'image/jpeg', 'image/png']);
// Fields of "data" that may leave the portal. The path of the source is not among them.
const OPEN_DATA = ['family', 'code', 'size_m', 'facts', 'compare', 'metrics', 'rows', 'build', 'state', 'severity', 'version', 'platform',
  'built_at', 'bytes', 'sha256', 'recommended', 'changes', 'problems'];

async function open(ctx) {
  const [pack] = TOKEN.test(ctx.params.token) ? await ctx.store.select('np_packs', { where: { token: ctx.params.token } }) : [];
  if (!pack) throw new HttpError(404, 'Dieses Paket gibt es nicht.');
  if (packState(pack, ctx.now) !== 'gueltig') throw new HttpError(410, GONE);
  return pack;
}

async function load(ctx) {
  const pack = await open(ctx);
  const [revisions, rows] = await Promise.all([
    ctx.library.revisions(pack.items),
    selectIn(ctx.store, 'np_items', 'id', pack.items.map((p) => p.item), { columns: ['id', 'removed_at'] }),
  ]);
  const there = new Set(rows.filter((r) => !r.removed_at).map((r) => r.id));
  const items = pack.items.filter((p) => there.has(p.item)).map((p) => {
    const revision = revisions.get(`${p.item}@${p.rev}`);
    return revision && { ...itemAt({ id: p.item }, revision), body: revision.content?.body ?? null, for: p.for ?? null };
  }).filter(Boolean);
  // The owner looking at the own pack is not a reader.
  const own = readCookies(ctx.request)[cookieName(ctx)] ? await findDevice(ctx) : null;
  if (!own && ctx.request.method === 'GET') {
    await ctx.store.update('np_packs', { token: pack.token }, { opened: (pack.opened ?? 0) + 1, last_opened: new Date(ctx.now).toISOString() });
  }
  const pause = await ctx.traffic.full(ctx.now) ? `Bilder und Filme pausieren bis zum ${date(nextMonth(ctx.now))}: Das kostenlose Datenvolumen der Freigabelinks ist für diesen Monat aufgebraucht. Alle Texte und Werte sind da.` : null;
  return { pack, items, pause, get: (id) => items.find((i) => i.id === id) ?? null };
}

const base = (ctx, pack) => `${ctx.origin}/s/${pack.token}`;
const fileUrl = (ctx, pack, item, role) => `${base(ctx, pack)}/datei/${item.id}/${role}`;

// The pages work with "path -> address" like everywhere else, only that the addresses belong to the pack.
const urlMap = (ctx, pack, items) => Object.fromEntries(items.flatMap((i) => Object.values(i.files).map((f) => [f.path, fileUrl(ctx, pack, i, f.role)])));

function linker(ctx, data, item, urls, plainPage) {
  const byPath = new Map(data.items.filter((i) => typeof i.data.path === 'string').map((i) => [posix.normalize(i.data.path), i]));
  const find = (href) => (typeof item.data.path === 'string' ? byPath.get(posix.normalize(posix.join(posix.dirname(item.data.path), href.split('#')[0]))) : null);
  return {
    skipTitle: true,
    link: (href) => { const to = find(href); return to ? { href: `#i-${to.id}` } : null; },
    image: (src, alt) => {
      const to = find(src);
      const picture = to && image(to, urls, { role: 'view' });
      return picture && h`<figure>${picture}<figcaption>${alt || to.title}${plainPage && ` (${ORIGINS[to.origin] ?? 'Bild'})`}</figcaption></figure>`;
    },
  };
}

function jsonLd(ctx, { pack, items }) {
  const link = base(ctx, pack);
  return h`<script type="application/ld+json">${jsonText({
    '@context': 'https://schema.org', '@type': 'CollectionPage', name: pack.title, description: pack.text ?? undefined, url: link, inLanguage: 'de',
    dateCreated: pack.created_at, expires: pack.expires_at ?? undefined, about: { '@type': 'VideoGame', name: 'Nexus Ascension' },
    hasPart: items.map((i) => {
      const view = pictureOf(i, 'view');
      const common = { name: i.title, description: i.summary ?? undefined, dateCreated: i.captured_at ?? undefined, version: i.version ?? undefined, creditText: ORIGINS[i.origin] ?? undefined };
      if (i.files.video) return { '@type': 'VideoObject', ...common, contentUrl: fileUrl(ctx, pack, i, 'video'), thumbnailUrl: view ? fileUrl(ctx, pack, i, view.role) : undefined, uploadDate: i.captured_at ?? i.revised_at, duration: i.files.video.seconds ? `PT${Math.round(i.files.video.seconds)}S` : undefined };
      if (view) return { '@type': 'ImageObject', ...common, caption: altText(i), contentUrl: fileUrl(ctx, pack, i, i.files.full ? 'full' : view.role), thumbnailUrl: fileUrl(ctx, pack, i, pictureOf(i).role), width: view.w, height: view.h };
      return { '@type': i.kind === 'dokument' ? 'Article' : 'CreativeWork', ...common };
    }),
  })}</script>`;
}

function headOf(ctx, data) {
  const { pack, items } = data;
  const first = items.find((i) => pictureOf(i, 'view'));
  // Some previews do not know WebP, so a JPEG is taken when there is one that is not too heavy.
  const jpeg = first?.files.full;
  const file = jpeg?.type === 'image/jpeg' && jpeg.bytes < 600_000 ? jpeg : first && pictureOf(first, 'view');
  const text = pack.text ?? `${count(items.length, 'Inhalt', 'Inhalte')} aus der Entwicklung von Nexus Ascension.`;
  return h`<meta name="description" content="${text.slice(0, 300)}">
<meta property="og:title" content="${pack.title}"><meta property="og:description" content="${text.slice(0, 300)}"><meta property="og:type" content="website"><meta property="og:site_name" content="Nexus Ascension"><meta property="og:url" content="${base(ctx, pack)}"><meta property="og:locale" content="de_DE">
${file && h`<meta property="og:image" content="${fileUrl(ctx, pack, first, file.role)}"><meta property="og:image:type" content="${file.type}">${file.w && h`<meta property="og:image:width" content="${file.w}"><meta property="og:image:height" content="${file.h}">`}<meta property="og:image:alt" content="${altText(first)}"><meta name="twitter:card" content="summary_large_image">`}
<link rel="alternate" type="application/json" href="${base(ctx, pack)}.json"><link rel="alternate" type="text/markdown" href="${base(ctx, pack)}.md">
${jsonLd(ctx, data)}`;
}

function piece(ctx, data, item, urls) {
  const { pack } = data;
  const pairs = (item.data.pairs ?? []).map((p) => ({ label: p.label, before: data.get(p.before), after: data.get(p.after) })).filter((p) => p.before || p.after);
  const view = pictureOf(item, 'view');
  const role = item.files.full ? 'full' : view?.role;
  return h`<article class="paket-stueck" id="i-${item.id}">
<h2>${item.data.code && h`<span class="code">${item.data.code}</span> `}${item.title}</h2>
${labels(item)}
${item.files.video ? h`<div class="buehne">${film(item, urls)}</div>` : view && h`<div class="buehne karte" data-fest data-id="${item.id}"><a class="buehne-bild" href="${fileUrl(ctx, pack, item, role)}" data-schau data-titel="${item.title}" data-bild="${fileUrl(ctx, pack, item, view.role)}" data-voll="${fileUrl(ctx, pack, item, role)}">${image(item, urls, { role: 'view' })}</a></div>`}
${item.summary && h`<p class="lang">${item.summary}</p>`}
${item.origin && h`<p class="leise">${ORIGIN_TEXT[item.origin]}</p>`}
${facts([Number.isFinite(item.data.size_m) && { name: 'Größe', value: meters(item.data.size_m) }, item.data.family && { name: 'Familie', value: item.data.family }, ...(item.data.facts ?? []), ...(item.data.compare ?? [])].filter(Boolean))}
${pairs.map((p) => pair(p, urls))}
${item.kind === 'vergleich' && comparedValues(item.data.metrics)}
${item.kind === 'messung' && metricTable(item)}
${item.kind === 'pruefung' && h`<p>${resultLabel(sumOf(item).result)}</p>${testTable(item)}`}
${item.kind === 'build' && buildFacts(item)}
${item.body && h`<div class="doku absatz">${markdown(item.body, linker(ctx, data, item, urls, false)).html}</div>`}
</article>`;
}

export async function packView(ctx) {
  const data = await load(ctx);
  const { pack, items, pause } = data;
  const urls = urlMap(ctx, pack, items);
  const link = base(ctx, pack);
  // Both sides of a comparison are shown inside it and not a second time below.
  const inside = new Set(items.flatMap((i) => (i.data.pairs ?? []).flatMap((p) => [p.before, p.after])));
  const shown = items.filter((i) => !(i.for && inside.has(i.id)));
  const films = items.some((i) => i.files.video || i.kind === 'vergleich');
  return html(ctx, openPage(ctx, {
    title: `${pack.title} | Nexus Ascension`, extra: headOf(ctx, data), js: films ? ['film.js'] : [],
    body: h`<header class="paket-kopf"><h1>${pack.title}</h1>${pack.text && h`<p>${pack.text}</p>`}
<p class="leise">${count(shown.length, 'Inhalt', 'Inhalte')} aus der Entwicklung von Nexus Ascension, zusammengestellt am ${date(pack.created_at)}.${pack.expires_at && ` Der Link gilt bis ${time(pack.expires_at)}.`}</p>
<p class="knopf-reihe"><a class="knopf klein" href="${link}/einfach">Schlichte Seite</a><a class="knopf klein" href="${link}.md">Als Text</a><a class="knopf klein" href="${link}.json">Als Daten</a></p>${pause && h`<p class="meldung" role="status">${icon('warnung')}<span>${pause}</span></p>`}</header>
${shown.length > 3 && h`<nav aria-label="Inhalt"><details class="falten"><summary>Inhalt <span class="zahl-leise">${shown.length}</span>${icon('runter')}</summary><ol>${shown.map((i) => h`<li><a href="#i-${i.id}">${i.title}</a></li>`)}</ol></details></nav>`}
${shown.map((i) => piece(ctx, data, i, urls))}`,
  }), { referrer: 'no-referrer' });
}

// Lines of plain facts, used by the plain page and the Markdown version.
function factLines(item) {
  return [
    ['Art', KINDS[item.kind]], ['Bereich', SECTIONS[item.section]?.title], ['Herkunft', item.origin && `${ORIGINS[item.origin]}. ${ORIGIN_TEXT[item.origin]}`],
    ['Umsetzung', STAGES[item.stage]], ['Reife', MATURITIES[item.maturity]], ['Version', item.version], ['Aufgenommen', item.captured_at && time(item.captured_at)],
    ['Größe', Number.isFinite(item.data.size_m) && meters(item.data.size_m)], ['Familie', item.data.family], ['Fassung', String(item.rev)],
    ...[...(item.data.facts ?? []), ...(item.data.compare ?? [])].map((f) => [f.name, String(f.value ?? '')]),
  ].filter(([, v]) => v);
}

export async function plainView(ctx) {
  const data = await load(ctx);
  const { pack, items, pause } = data;
  const urls = urlMap(ctx, pack, items);
  return html(ctx, openPage(ctx, {
    title: `${pack.title} | Nexus Ascension`, extra: headOf(ctx, data), plain: true,
    body: h`<h1>${pack.title}</h1>${pack.text && h`<p>${pack.text}</p>`}${pause && h`<p>${pause}</p>`}
<p>${count(items.length, 'Inhalt', 'Inhalte')} aus der Entwicklung des Spiels Nexus Ascension, Stand ${date(pack.created_at)}. Als Text: <a href="${base(ctx, pack)}.md">Markdown</a>, <a href="${base(ctx, pack)}.json">JSON</a>.</p>
${items.map((i, n) => {
    const view = pictureOf(i, 'view');
    const pairs = (i.data.pairs ?? []).map((p) => ({ ...p, a: data.get(p.before), b: data.get(p.after) })).filter((p) => p.a || p.b);
    return h`<article id="i-${i.id}"><h2>${n + 1}. ${i.title}</h2>
${i.files.video ? h`<video src="${urls[i.files.video.path]}" controls preload="none"${view && h` poster="${urls[view.path]}"`}></video><p><a href="${urls[i.files.video.path]}">Video öffnen</a></p>` : view && h`<a href="${fileUrl(ctx, pack, i, i.files.full ? 'full' : view.role)}"><img src="${urls[view.path]}"${view.w && h` width="${view.w}" height="${view.h}"`} alt="${altText(i)}"></a>`}
${i.summary && h`<p>${i.summary}</p>`}
<ul>${factLines(i).map(([k, v]) => h`<li>${k}: ${v}</li>`)}</ul>
${pairs.map((p) => h`<p>Vergleich${p.label && ` „${p.label}“`}: vorher ${p.a ? h`<a href="#i-${p.a.id}">${p.a.title}</a>` : 'fehlt'}, nachher ${p.b ? h`<a href="#i-${p.b.id}">${p.b.title}</a>` : 'fehlt'}</p>`)}
${i.kind === 'vergleich' ? comparedValues(i.data.metrics) : metricTable(i)}${i.kind === 'pruefung' && testTable(i)}${i.kind === 'build' && buildFacts(i)}
${i.body && markdown(i.body, linker(ctx, data, i, urls, true)).html}</article>`;
  })}`,
  }), { referrer: 'no-referrer' });
}

export async function jsonView(ctx) {
  const data = await load(ctx);
  const { pack, items, pause } = data;
  const link = base(ctx, pack);
  return json({
    project: 'Nexus Ascension', type: 'review-pack', language: 'de', title: pack.title, text: pack.text, created_at: pack.created_at, expires_at: pack.expires_at, notice: pause ?? undefined,
    urls: { page: link, plain: `${link}/einfach`, markdown: `${link}.md`, json: `${link}.json` },
    words: { origin: ORIGIN_TEXT, stage: STAGES, maturity: MATURITIES },
    items: items.map((i) => ({
      id: i.id, revision: i.rev, title: i.title, kind: i.kind, section: i.section, origin: i.origin, stage: i.stage, maturity: i.maturity, version: i.version,
      captured_at: i.captured_at, summary: i.summary, tags: i.tags, belongs_to: i.for, text_markdown: i.body, description: altText(i),
      data: Object.fromEntries(OPEN_DATA.filter((k) => i.data[k] !== undefined).map((k) => [k, i.data[k]])),
      pairs: i.data.pairs?.filter((p) => data.get(p.before) || data.get(p.after)).map((p) => ({ label: p.label, before: data.get(p.before)?.id ?? null, after: data.get(p.after)?.id ?? null })),
      files: Object.values(i.files).map((f) => ({ role: f.role, url: fileUrl(ctx, pack, i, f.role), type: f.type, bytes: f.bytes, width: f.w, height: f.h, seconds: f.seconds })),
    })),
  }, 200, { 'access-control-allow-origin': '*' });
}

const cell = (v) => String(v ?? '').replace(/\|/g, '\\|').replace(/\n/g, ' ');
const mdTable = (head, rows) => [`| ${head.join(' | ')} |`, `|${head.map(() => '---').join('|')}|`, ...rows.map((r) => `| ${r.map(cell).join(' | ')} |`)].join('\n');
const oneLine = (t) => String(t ?? '').replace(/\s+/g, ' ').replace(/([[\]])/g, '\\$1');

export async function markdownView(ctx) {
  const data = await load(ctx);
  const { pack, items, pause } = data;
  const link = base(ctx, pack);
  const out = [`# ${oneLine(pack.title)}`, pack.text, pause, `Projekt: Nexus Ascension. ${count(items.length, 'Inhalt', 'Inhalte')}, zusammengestellt am ${date(pack.created_at)}.${pack.expires_at ? ` Gültig bis ${time(pack.expires_at)}.` : ''}`, `Gestaltete Seite: ${link}`];
  items.forEach((i, n) => {
    out.push(`## ${n + 1}. ${oneLine(i.title)}`);
    const view = pictureOf(i, 'view');
    if (view) out.push(`![${oneLine(altText(i))}](${fileUrl(ctx, pack, i, view.role)})`);
    if (i.files.full) out.push(`Volle Auflösung: ${fileUrl(ctx, pack, i, 'full')}`);
    if (i.files.video) out.push(`Video (${number(Math.round(i.files.video.seconds ?? 0))} Sekunden): ${fileUrl(ctx, pack, i, 'video')}`);
    if (i.files.data) out.push(`Messdaten: ${fileUrl(ctx, pack, i, 'data')}`);
    if (i.summary) out.push(i.summary);
    out.push(factLines(i).map(([k, v]) => `- ${k}: ${oneLine(v)}`).join('\n'));
    for (const p of i.data.pairs ?? []) {
      const [a, b] = [data.get(p.before), data.get(p.after)];
      if (a || b) out.push(`Vergleich${p.label ? ` „${oneLine(p.label)}“` : ''}: vorher „${oneLine(a?.title ?? 'fehlt')}“, nachher „${oneLine(b?.title ?? 'fehlt')}“.`);
    }
    if (i.kind === 'vergleich' && i.data.metrics?.length) out.push(mdTable(['Messwert', 'Vorher', 'Nachher', 'Einheit', 'Quelle'], i.data.metrics.map((m) => [m.name, number(m.before), number(m.after), m.unit, m.source])));
    if (i.kind === 'messung' && i.data.metrics?.length) out.push(mdTable(['Messung', 'Wert', 'Einheit', 'Quelle'], i.data.metrics.map((m) => [m.name, number(m.value), m.unit, m.source])));
    if (i.kind === 'pruefung' && i.data.rows?.length) out.push(mdTable(['Teil', 'Ergebnis', 'Bestanden', 'Fehlgeschlagen', 'Fehler'], i.data.rows.map((r) => [r.part, r.result, r.passed, r.failed, r.errors])));
    if (i.body) out.push(i.body.replace(/^(#{1,4}) /gm, '##$1 '));
  });
  return plain(`${out.filter(Boolean).join('\n\n')}\n`, 'text/markdown; charset=utf-8');
}

export async function packFile(ctx) {
  const pack = await open(ctx);
  const { item, role } = ctx.params;
  const chosen = pack.items.find((p) => p.item === item);
  const missing = new HttpError(404, 'Diese Datei gehört nicht zu diesem Paket.');
  if (!chosen || !ROLES.includes(role)) throw missing;
  const [[revision], [row]] = await Promise.all([
    ctx.store.select('np_revs', { where: { item, rev: chosen.rev }, columns: ['files'] }),
    ctx.store.select('np_items', { where: { id: item }, columns: ['id', 'removed_at'] }),
  ]);
  const file = revision?.files?.find((f) => f.role === role);
  if (!file || !row || row.removed_at) throw missing;

  if (file.type === 'video/mp4') {
    if (ctx.request.method !== 'HEAD') await ctx.traffic.take(ctx.now, asked(ctx.request.headers.get('range'), file.bytes));
    const urls = await ctx.store.signUrls([file.path], 600);
    if (!urls[file.path]) throw missing;
    return plain(null, 'text/plain', { status: 302, headers: { location: new URL(urls[file.path], ctx.origin).href } });
  }
  // The browser may keep the picture but has to ask every time, so that a revoked pack is closed at once.
  const headers = {
    ...securityHeaders({ nonce: ctx.nonce, mediaOrigin: null, referrer: 'no-referrer' }),
    'content-security-policy': "default-src 'none'; frame-ancestors 'none'",
    'cache-control': 'private, no-cache', etag: `"${file.path}"`, 'access-control-allow-origin': '*',
    'content-type': PICTURES.has(file.type) ? file.type : file.type === 'text/csv' ? 'text/csv; charset=utf-8' : file.type === 'application/json' ? 'application/json' : 'application/octet-stream',
  };
  if (ctx.request.headers.get('if-none-match') === headers.etag) return new Response(null, { status: 304, headers });
  headers['content-length'] = String(file.bytes);
  if (ctx.request.method === 'HEAD') return new Response(null, { status: 200, headers });
  await ctx.traffic.take(ctx.now, file.bytes);
  const url = (await ctx.library.urls([file.path]))[file.path];
  const answer = url && await ctx.store.open(url);
  if (!answer?.ok) throw new HttpError(502, 'Die Datei ist gerade nicht erreichbar.');
  return new Response(answer.body, { status: 200, headers });
}

