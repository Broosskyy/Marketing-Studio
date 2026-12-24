// Comparisons, documents, builds, search.
import { h, escape, raw } from '../html.mjs';
import { bytes, count, date, number } from '../format.mjs';
import { cards, chips, empty, heading, icon, plate, statusLabel, when } from '../layout.mjs';
import { KINDS, SECTIONS } from '../words.mjs';
import { buildFacts } from './parts.mjs';
import { dressed, searchBox, urlsFor, view, withQuery } from './shared.mjs';

export const comparisons = view(async (ctx) => {
  const { lib, query } = ctx;
  const all = lib.newest(lib.items.filter((i) => i.kind === 'vergleich'));
  const section = SECTIONS[query.get('bereich')] ? query.get('bereich') : null;
  const shown = all.filter((i) => !section || i.section === section).map((i) => dressed(lib, i));
  const urls = await urlsFor(ctx, shown);
  const used = Object.keys(SECTIONS).filter((s) => all.some((i) => i.section === s));
  return {
    title: 'Vergleiche', active: 'vergleiche', world: 'vergleiche',
    body: h`${plate('vergleiche')}
${!all.length ? empty('Noch keine Vergleiche synchronisiert.') : h`
${used.length > 1 && chips([{ href: '/vergleiche', text: 'Alle', on: !section, n: all.length }, ...used.map((s) => ({ href: withQuery(ctx, { bereich: s }), text: SECTIONS[s].title, on: section === s, n: all.filter((i) => i.section === s).length }))], 'Bereich')}
${cards(shown, urls, { className: 'breit', note: (i) => h`<span class="leise">${[count(i.data.pairs?.length ?? 0, 'Paar', 'Paare'), i.data.metrics?.length && count(i.data.metrics.length, 'Messwert', 'Messwerte')].filter(Boolean).join(', ')}</span>` })}`}
<p class="leise absatz">Zwei Fassungen desselben Inhalts vergleichst du auf seiner Seite unter „Verlauf“.</p>`,
  };
});

// The first sentences of a report often carry Markdown signs.
const shorten = (text) => { const t = text.replace(/!?\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/\*\*|__|`/g, ''); return t.length > 150 ? `${t.slice(0, 150).trimEnd()} …` : t; };

export const documents = view(async (ctx) => {
  const { lib } = ctx;
  const all = lib.items.filter((i) => i.kind === 'dokument');
  const groups = new Map();
  for (const item of all) {
    const name = item.data.family ?? item.tags[0] ?? (item.section === 'dokumente' ? 'Pläne und Berichte' : SECTIONS[item.section].title);
    if (!groups.has(name)) groups.set(name, []);
    groups.get(name).push(item);
  }
  return {
    title: 'Dokumente', active: 'dokumente', world: 'dokumente',
    body: h`${plate('dokumente')}
${!all.length ? empty('Noch keine Dokumente synchronisiert.') : h`${searchBox('Dokumente filtern')}
${[...groups].map(([name, list]) => h`<section data-gruppe>${heading(name)}<ul class="liste">${list.map((i) => h`<li data-filterbar><a class="zeile" href="/i/${i.id}" data-welt="dokumente">${icon('dokumente')}<div><b>${i.title}</b><small>${i.summary && `${shorten(i.summary)} `}${when(i.revised_at, ctx.now)}${i.rev > 1 && `, Fassung ${i.rev}`}</small></div>${statusLabel(i.state.status, { short: true })}</a></li>`)}</ul></section>`)}`}`,
  };
});

export const builds = view(async (ctx) => {
  const { lib } = ctx;
  const all = lib.items.filter((i) => i.kind === 'build')
    .sort((a, b) => (b.data.recommended === true) - (a.data.recommended === true) || Date.parse(b.data.built_at ?? b.revised_at) - Date.parse(a.data.built_at ?? a.revised_at));
  return {
    title: 'Builds', active: 'builds', world: 'builds',
    body: h`${plate('builds')}
${!all.length ? empty('Noch kein Build synchronisiert.') : all.map((item, i) => h`<section class="absatz" data-id="${item.id}">
<div class="zwischen"><h2><a href="/i/${item.id}">${item.title}</a></h2>${item.data.recommended && h`<span class="schild h-spielbild">${icon('bestanden')}Empfohlen</span>`}</div>
<div class="karte-zeile">${statusLabel(item.state.status)}${item.data.bytes && h`<span class="leise">${bytes(item.data.bytes)}</span>`}</div>
${item.summary && h`<p class="lang absatz">${item.summary}</p>`}
${i < 2 ? buildFacts(item) : h`<details class="falten"><summary>Einzelheiten${icon('runter')}</summary>${buildFacts(item)}</details>`}</section>`)}`,
  };
});

const fold = (text) => String(text ?? '').toLowerCase().normalize('NFC');

function excerpt(text, words) {
  const low = fold(text);
  const at = Math.min(...words.map((w) => low.indexOf(w)).filter((n) => n >= 0));
  if (!Number.isFinite(at)) return null;
  const from = Math.max(0, at - 70);
  const part = text.slice(from, at + 150).replace(/[#*`|>]+/g, ' ').replace(/\s+/g, ' ');
  return h`${from > 0 && '… '}${marked(part, words)} …`;
}

function marked(text, words) {
  const pattern = new RegExp(`(${words.map((w) => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|')})`, 'gi');
  return raw(String(text).split(pattern).map((p, i) => (i % 2 ? `<mark>${escape(p)}</mark>` : escape(p))).join(''));
}

export const search = view(async (ctx) => {
  const { lib, query } = ctx;
  const text = (query.get('q') ?? '').trim().slice(0, 100);
  const words = fold(text).split(/\s+/).filter(Boolean).slice(0, 6);
  let hits = [];
  if (words.length) {
    const bodies = await ctx.library.texts(ctx.settings.stamp ?? null);
    hits = lib.items.map((item) => {
      const title = fold(`${item.title} ${item.data.code ?? ''} ${item.id}`);
      const near = fold(`${item.summary} ${item.tags.join(' ')} ${item.data.family ?? ''} ${SECTIONS[item.section]?.title} ${KINDS[item.kind]} ${item.version ?? ''}`);
      const body = bodies.get(item.id) ?? '';
      const long = fold(body);
      let score = 0;
      for (const w of words) {
        const s = title.startsWith(w) ? 12 : title.includes(w) ? 8 : near.includes(w) ? 4 : long.includes(w) ? 1 : 0;
        if (!s) return null;
        score += s;
      }
      return { item, score: score + (item.kind === 'eintrag' ? 2 : 0), body };
    }).filter(Boolean).sort((a, b) => b.score - a.score || Date.parse(b.item.revised_at) - Date.parse(a.item.revised_at));
  }
  const pictures = hits.filter((x) => ['bild', 'video', 'eintrag', 'vergleich'].includes(x.item.kind)).slice(0, 60).map((x) => dressed(lib, x.item));
  const others = hits.filter((x) => !['bild', 'video', 'eintrag', 'vergleich'].includes(x.item.kind)).slice(0, 60);
  const urls = await urlsFor(ctx, pictures);
  return {
    title: text ? `Suche: ${text}` : 'Suche', active: '/suche',
    body: h`<div class="stueck-kopf"><h1>Suche</h1></div>
<form class="werkzeug" action="/suche" role="search"><input type="search" name="q" value="${text}" placeholder="Figur, Welt, Bericht, Version" aria-label="Suchbegriff" autocomplete="off" enterkeyhint="search"${!text && h` autofocus`}><button class="knopf haupt" type="submit" aria-label="Suchen">${icon('suche')}</button></form>
${text && h`<p class="leise">${hits.length ? count(hits.length, 'Treffer', 'Treffer') : `Nichts gefunden zu „${text}“. Versuche ein kürzeres Wort.`}</p>`}
${pictures.length > 0 && h`<div class="absatz">${cards(pictures, urls, { fit: true })}</div>`}
${others.length > 0 && h`<ul class="liste absatz">${others.map(({ item, body }) => h`<li><a class="zeile" href="/i/${item.id}" data-welt="${item.section}">${icon(item.kind === 'problem' ? 'warnung' : item.section)}<div><b>${marked(item.title, words)}</b><small>${KINDS[item.kind]}, ${date(item.revised_at)}</small><small>${excerpt(item.summary ?? '', words) ?? excerpt(body, words)}</small></div></a></li>`)}</ul>`}
${!text && h`<p class="leise">Gesucht wird in Titeln, Beschreibungen, Stichworten und in den Texten aller ${number(lib.items.length)} Inhalte.</p>`}`,
  };
});

