// The page of one content, in its current or an earlier revision.
import { h } from '../html.mjs';
import { HttpError } from '../http.mjs';
import { bytes, count, date, dateShort, meters, number, time } from '../format.mjs';
import { cards, dataBlock, heading, icon, image, labels, pictureOf, statusLabel } from '../layout.mjs';
import { GROUPS, KINDS, MATURITIES, ORIGINS, SECTIONS, SEVERITIES, STAGES } from '../words.mjs';
import { STATUS } from '../status.mjs';
import { lineChart, resultLabel, series } from '../charts.mjs';
import { metricTable, sumOf, testTable } from './quality.mjs';
import { buildFacts, comparedValues, downloadUrl, facts, fileName, film, pair } from './parts.mjs';
import { row } from './sections.mjs';
import { below, coverOf, dressed, renderDocument, view } from './shared.mjs';

// The content as it was in this revision.
export function itemAt(item, revision) {
  if (!revision) return item;
  const { tags, data, ...rest } = revision.content ?? {};
  return {
    ...item, ...rest, tags: tags ?? [], data: data ?? {}, rev: revision.rev, version: revision.version ?? rest.version ?? null,
    files: Object.fromEntries((revision.files ?? []).map((f) => [f.role, f])), revised_at: revision.created_at,
  };
}

export const spotsOf = (item, rev) => item.reviews.filter((r) => r.rev === rev && r.spot).map((r, i) => ({ ...r, n: i + 1 }));

export function spotLayer(spots) {
  return spots.length > 0 && h`<svg class="stellen" aria-label="${count(spots.length, 'markierte Stelle', 'markierte Stellen')}">${spots.map((s) => {
    const [x, y] = [s.spot.x, s.spot.y].map((v) => `${(Math.min(1, Math.max(0, Number(v) || 0)) * 100).toFixed(2)}%`);
    return h`<a href="#r-${s.id}" aria-label="Stelle ${s.n}: ${s.text}"><circle cx="${x}" cy="${y}" r="13"/><text x="${x}" y="${y}">${s.n}</text></a>`;
  })}</svg>`;
}

export function reviewForm(item, { next = null } = {}) {
  const picture = pictureOf(item, 'view') && !item.files.video;
  return h`<form class="urteil" id="urteil" method="post" action="/aktion/beurteilen" data-urteil>
<h2>Deine Beurteilung</h2><p class="leise">Gilt für Fassung ${item.rev}. Kommt eine neue Fassung, fragt das Portal dich wieder.</p>
<input type="hidden" name="item" value="${item.id}"><input type="hidden" name="rev" value="${item.rev}">${next && h`<input type="hidden" name="weiter" value="${next}">`}
<input type="hidden" name="x"><input type="hidden" name="y">
<div class="feld"><label for="urteil-text">Was soll sich ändern, was gefällt dir?</label><textarea id="urteil-text" name="text" maxlength="8000"></textarea></div>
${picture && h`<p class="knopf-reihe" data-nur-skript hidden><button class="knopf klein" type="button" data-stelle>${icon('marke')}<span>Stelle im Bild zeigen</span></button></p>`}
<div class="urteil-knoepfe"><button class="knopf gut" name="status" value="freigegeben">${icon('freigegeben')}Freigeben</button>
<button class="knopf" name="status" value="ueberarbeitung">${icon('ueberarbeitung')}Änderung wünschen</button>
<button class="knopf" name="status" value="abgelehnt">${icon('abgelehnt')}Ablehnen</button>
<button class="knopf" name="status" value="">${icon('kommentar')}Nur kommentieren</button>
<button class="knopf" name="status" value="in_pruefung">${icon('in_pruefung')}In Prüfung</button></div></form>`;
}

export const reviewBar = (item) => h`<div class="tafel" role="group" aria-label="Beurteilen" data-tafel="${item.id}" data-rev="${item.rev}">
<button class="knopf" type="submit" form="urteil" name="status" value="abgelehnt">${icon('abgelehnt')}Ablehnen</button>
<button class="knopf" type="submit" form="urteil" name="status" value="ueberarbeitung">${icon('ueberarbeitung')}Ändern</button>
<button class="knopf gut" type="submit" form="urteil" name="status" value="freigegeben">${icon('freigegeben')}Freigeben</button>
<a class="knopf mehr" href="#urteil" aria-label="Mehr: Kommentar, Favorit, später prüfen, teilen" data-mehr>${icon('mehr')}</a></div>`;

export function history(item, spots) {
  const number2 = new Map(spots.map((s) => [s.id, s.n]));
  return h`<section id="verlauf">${heading('Verlauf', item.revs.length > 1 ? { href: `/i/${item.id}/fassungen`, more: 'Fassungen vergleichen' } : {})}
<ol class="chronik" reversed>${item.revs.toReversed().map((r) => {
    const notes = item.reviews.filter((x) => x.rev === r.rev).toReversed();
    return h`<li><div class="chronik-kopf"><b>${r.rev === item.revs.at(-1).rev ? h`Fassung ${r.rev}` : h`<a href="/i/${item.id}?fassung=${r.rev}">Fassung ${r.rev}</a>`}</b><span class="leise">${r.version && `Version ${r.version}, `}${time(r.created_at)}</span></div>
${r.note && h`<p class="leise">${r.note}</p>`}
${notes.length ? h`<ul class="stimmen">${notes.map((x) => h`<li id="r-${x.id}"><div class="stimme-wer">${x.status ? statusLabel(x.status) : h`<span class="stand">${icon('kommentar')}Kommentar</span>`}${number2.has(x.id) && h`<span class="schild">Stelle ${number2.get(x.id)}</span>`}<span>${x.by === 'owner' ? 'Du' : 'Claude'}, ${time(x.created_at)}</span></div>${x.text && h`<p class="stimme-text">${x.text}</p>`}</li>`)}</ul>` : h`<p class="leise">Noch nicht beurteilt.</p>`}</li>`;
  })}</ol></section>`;
}

export function statusLine(item) {
  const { status, approved } = item.state;
  return h`<div class="stueck-stand" data-stand>${statusLabel(status)}<span class="leise">Fassung ${item.rev}</span></div>
${approved && h`<p class="alte-freigabe">Fassung ${approved.rev} wurde am ${date(approved.created_at)} freigegeben. Für Fassung ${item.rev} zählt das nicht.</p>`}`;
}

async function urlsOf(ctx, items) {
  return ctx.library.urls(items.filter(Boolean).flatMap((i) => Object.values(i.files).map((f) => f.path)));
}

export const itemPage = view(async (ctx) => {
  const { lib, params, query } = ctx;
  const now = lib.get(params.id);
  if (!now) throw new HttpError(404, lib.all.has(params.id) ? 'Dieser Inhalt wurde aus dem Portal genommen.' : 'Diesen Inhalt gibt es nicht.');
  const wanted = query.has('fassung') ? Number(query.get('fassung')) : now.rev;
  if (!now.revs.some((r) => r.rev === wanted)) throw new HttpError(404, 'Diese Fassung gibt es nicht.');
  const old = wanted !== now.rev;
  const revision = await ctx.library.revision(now.id, wanted);
  const item = itemAt(now, revision);
  item.state = now.state;
  const parent = item.parent && lib.get(item.parent);
  const children = lib.children(now.id);
  const pairs = (item.data.pairs ?? []).filter((p) => p && (p.before || p.after)).map((p) => ({ label: p.label, before: lib.get(p.before), after: lib.get(p.after) }));
  const dressedChildren = children.map((c) => dressed(lib, c));
  const thumbs = await ctx.library.urls(dressedChildren.map((c) => pictureOf(c)?.path));
  const cover = pictureOf(item) || item.files.video ? item : item.kind === 'eintrag' ? coverOf(lib, now) : null;
  const urls = { ...thumbs, ...(await urlsOf(ctx, [item, cover, ...pairs.flatMap((p) => [p.before, p.after])])) };
  const spots = spotsOf(now, wanted);
  const text = revision?.content?.body ? await renderDocument(ctx, item, revision.content.body, { skipTitle: item.kind === 'dokument' }) : null;
  const siblings = parent ? lib.children(parent.id) : lib.section(item.section).filter((i) => !i.parent && i.kind === item.kind);
  const at = siblings.findIndex((i) => i.id === item.id);
  const full = item.files.video ?? item.files.full ?? item.files.view;

  const groups = new Map();
  for (const child of dressedChildren) {
    const key = Object.hasOwn(GROUPS, child.data.group ?? '') ? child.data.group : child.kind === 'eintrag' ? 'eintraege' : ['bild', 'video'].includes(child.kind) ? 'ansichten' : 'weitere';
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(child);
  }
  const titles = { ...GROUPS, eintraege: 'Gehört dazu', weitere: 'Unterlagen' };
  const lines = item.kind === 'messung' ? series(await ctx.library.histories([item.id])).filter((l) => l.points.length > 1) : [];

  const stage = item.files.video ? h`<div class="buehne">${film(item, urls)}</div>`
    : cover && pictureOf(cover, 'view') ? h`<div class="buehne karte" data-id="${cover.id}" data-rev="${cover.rev}" data-fest><a class="buehne-bild" href="${urls[(cover.files.full ?? pictureOf(cover, 'view')).path] ?? `/i/${cover.id}`}"${!old && h` data-schau`}>${image(cover, urls, { role: 'view', eager: true })}${cover.id === item.id && spotLayer(spots)}</a></div>` : null;

  const body = h`
<div class="stueck-kopf">
<a class="bereich" href="${parent ? `/i/${parent.id}` : `/${item.section}`}" data-welt="${item.section}"><i class="farbe"></i>${parent ? parent.title : SECTIONS[item.section].title}</a>
<h1>${item.data.code && h`<span class="code">${item.data.code}</span> `}${item.title}</h1>
${old ? h`<p class="meldung">${icon('verlauf')}<span>Du siehst Fassung ${wanted}. <a href="/i/${item.id}">Zur aktuellen Fassung ${now.rev}</a></span></p>` : statusLine(now)}
</div>
${stage}
${stage && h`<div class="taten" data-id="${item.id}">
${full && urls[full.path] && h`<button class="knopf klein" type="button" data-teilen="${item.id}" data-nur-skript hidden>${icon('teilen')}Teilen</button>
<a class="knopf klein" href="${downloadUrl(urls[full.path], fileName(item, full))}" download>${icon('laden')}Original, ${bytes(full.bytes)}</a>`}
<a class="knopf klein" href="/pakete/neu?items=${item.id}">${icon('pakete')}Paket</a></div>`}
${labels(item)}
${item.data.decide && h`<p class="frage absatz">${item.data.decide}</p>`}
${item.summary && !(item.kind === 'dokument' && text) && h`<p class="lang absatz">${item.summary}</p>`}
${facts([Number.isFinite(item.data.size_m) && { name: 'Größe', value: meters(item.data.size_m) }, item.data.family && item.kind !== 'dokument' && { name: 'Familie', value: item.data.family }, ...(item.data.facts ?? []), ...(item.data.compare ?? [])].filter(Boolean))}
${item.kind === 'problem' && h`<p class="absatz"><span class="schild">${icon(item.data.state === 'geloest' ? 'bestanden' : 'warnung')}${item.data.state === 'geloest' ? 'Gelöst' : 'Offen'}</span> ${item.data.severity && h`<span class="schild">${SEVERITIES[item.data.severity]}</span>`}</p>`}
${pairs.map((p) => pair(p, urls))}
${comparedValues(item.kind === 'vergleich' ? item.data.metrics : null)}
${item.kind === 'messung' && metricTable(item)}
${lines.length > 0 && h`<section>${heading('Verlauf der Werte')}<div class="kurven">${lines.map((l) => lineChart(l))}</div></section>`}
${item.kind === 'pruefung' && h`<p class="absatz">${resultLabel(sumOf(item).result)} <span class="leise">Das ist ein Prüfergebnis, keine Freigabe.</span></p>${testTable(item)}`}
${item.kind === 'build' && buildFacts(item)}
${text && (item.kind === 'dokument' && text.toc.length > 3 ? h`<div class="doku-rahmen absatz">${contentsList(text.toc)}<article class="doku">${text.html}</article></div>` : h`<article class="doku absatz">${text.html}</article>`)}
${[...groups].sort(([a], [b]) => Object.keys(titles).indexOf(a) - Object.keys(titles).indexOf(b)).map(([key, list]) => h`<section>${heading(titles[key])}${key === 'weitere' ? h`<ul class="liste">${list.map((c) => row(c))}</ul>` : cards(list, thumbs, { fit: true, className: 'gross' })}</section>`)}
${reviewForm(item)}
${history(now, spots)}
<div class="nachbarn">${at > 0 && h`<a class="knopf" href="/i/${siblings[at - 1].id}" rel="prev">${icon('links')}<span>${siblings[at - 1].title}</span></a>`}${at >= 0 && at < siblings.length - 1 && h`<a class="knopf" href="/i/${siblings[at + 1].id}" rel="next"><span>${siblings[at + 1].title}</span>${icon('rechts')}</a>`}</div>
<p class="leise absatz">${KINDS[item.kind]}, ${count(now.revs.length, 'Fassung', 'Fassungen')}${item.captured_at && `, aufgenommen am ${date(item.captured_at)}`}${full && full.w && `, ${number(full.w)} mal ${number(full.h)} Bildpunkte`}${item.tags.length > 0 && `. Stichworte: ${item.tags.join(', ')}`}</p>
${dataBlock('stueck', { id: item.id, rev: item.rev, title: item.title, favorit: now.favorit, spaeter: now.spaeter, status: now.state.status, statusText: STATUS[now.state.status], dazu: below(lib, now).length })}`;

  return {
    title: item.title, active: item.section, world: item.section, body, bar: reviewBar(item),
    back: { href: parent ? `/i/${parent.id}` : `/${item.section}`, text: parent ? parent.title : SECTIONS[item.section].title },
    js: ['pruefen.js', ...(item.files.video || pairs.length ? ['film.js'] : [])],
  };
});

export const contentsList = (toc) => h`<details class="falten inhaltsliste" data-inhaltsliste><summary>Inhalt <span class="zahl-leise">${toc.length}</span>${icon('runter')}</summary><ol>${toc.filter((t) => t.level < 4).map((t) => h`<li class="t${t.level}"><a href="#${t.id}">${t.text}</a></li>`)}</ol></details>`;

export const revisionsPage = view(async (ctx) => {
  const { lib, params, query } = ctx;
  const now = lib.get(params.id);
  if (!now) throw new HttpError(404, 'Diesen Inhalt gibt es nicht.');
  const number1 = (name, or) => (now.revs.some((r) => r.rev === Number(query.get(name))) ? Number(query.get(name)) : or);
  const b = number1('b', now.rev);
  const a = number1('a', now.revs.filter((r) => r.rev < b).at(-1)?.rev ?? b);
  const [ra, rb] = await Promise.all([ctx.library.revision(now.id, a), ctx.library.revision(now.id, b)]);
  const [before, after] = [itemAt(now, ra), itemAt(now, rb)];
  const urls = await urlsOf(ctx, [before, after]);
  const seen = pictureOf(before, 'view') || before.files.video || pictureOf(after, 'view') || after.files.video;
  const select = (name, on, label) => h`<label class="feld">${label}<select name="${name}" data-sofort>${now.revs.map((r) => h`<option value="${r.rev}"${r.rev === on && h` selected`}>Fassung ${r.rev}, ${dateShort(r.created_at)}</option>`)}</select></label>`;
  const metrics = (after.data.metrics ?? []).map((m) => {
    const first = (before.data.metrics ?? []).find((o) => o.name === m.name && o.unit === m.unit);
    return Number.isFinite(m.value) && Number.isFinite(first?.value) ? { ...m, before: first.value, after: m.value } : null;
  }).filter(Boolean);
  const changed = ['title', 'summary', 'version', 'stage', 'maturity', 'origin'].filter((k) => before[k] !== after[k]);
  const names = { title: 'Titel', summary: 'Beschreibung', version: 'Version', stage: 'Umsetzung', maturity: 'Reife', origin: 'Herkunft' };
  const word = (k, v) => ({ stage: STAGES, maturity: MATURITIES, origin: ORIGINS }[k]?.[v] ?? v ?? 'leer');
  const words = a === b ? null : textChanges(ra?.content?.body, rb?.content?.body);

  return {
    title: `${now.title}: Fassungen`, active: now.section, world: now.section, js: ['film.js'],
    back: { href: `/i/${now.id}`, text: now.title },
    body: h`<div class="stueck-kopf"><h1>${now.title}</h1><p class="leise">Zwei Fassungen im Vergleich</p></div>
<form><div class="doppel">${select('a', a, 'Erste')}${select('b', b, 'Zweite')}</div><button class="knopf klein" type="submit" data-nur-ohne-skript>Vergleichen</button></form>
${a === b ? h`<p class="leer">Es gibt erst eine Fassung. Sobald eine neue synchronisiert wird, kannst du hier vergleichen.</p>` : h`
${seen && pair({ before, after, beforeText: `Fassung ${a}`, afterText: `Fassung ${b}` }, urls)}
${[[a, before], [b, after]].filter(([rev, side]) => slimmed(now, rev, side)).map(([rev]) => h`<p class="leise">Von Fassung ${rev} gibt es hier nur noch ein ${now.kind === 'video' ? 'Standbild' : 'kleineres Bild'}. Das hält den kostenlosen Speicher frei, das Original liegt auf dem PC.</p>`)}
${rb?.note && h`<p class="absatz">${rb.note}</p>`}
${changed.length > 0 && facts(changed.map((k) => ({ name: names[k], value: `Vorher: ${word(k, before[k])}. Nachher: ${word(k, after[k])}` })))}
${metrics.length > 0 && comparedValues(metrics)}
${words}`}`,
  };
});

// Replaced revisions may have given up their big files, see slim.mjs.
const slimmed = (now, rev, side) => rev < now.rev && (now.kind === 'video' ? !side.files.video && side.files.thumb : side.files.thumb && !side.files.full && now.files.full);

// Paragraphs that came or went. Enough to see what changed in a report, no word by word comparison.
function textChanges(a, b) {
  if (!a && !b) return null;
  const parts = (t) => (t ?? '').replace(/\r\n/g, '\n').split(/\n{2,}|\n(?=[|#*-])/).map((x) => x.trim()).filter(Boolean);
  const [pa, pb] = [parts(a), parts(b)];
  const [sa, sb] = [new Set(pa), new Set(pb)];
  const gone = pa.filter((p) => !sb.has(p));
  const came = pb.filter((p) => !sa.has(p));
  if (!gone.length && !came.length) return h`<p class="leise absatz">Der Text ist gleich geblieben.</p>`;
  const list = (title, items, sign) => items.length > 0 && h`<section>${heading(`${title} (${items.length})`)}<ul class="arbeit">${items.slice(0, 80).map((p) => h`<li>${icon(sign)}<span class="stimme-text">${p.slice(0, 1200)}</span></li>`)}</ul>${items.length > 80 && h`<p class="leise">Und ${items.length - 80} weitere.</p>`}</section>`;
  return h`${list('Neu im Text', came, 'plus')}${list('Nicht mehr im Text', gone, 'minus')}`;
}
