// The list pages of the sections: figures, worlds, pilots, entries, weapons, equipment, abilities, and the list of all of them.
import { h } from '../html.mjs';
import { count, meters } from '../format.mjs';
import { card, cards, chips, empty, heading, icon, image, plate, table, stageLabel, statusLabel, pictureOf } from '../layout.mjs';
import { SECTIONS, STAGES } from '../words.mjs';
import { below, dressed, narrow, searchBox, urlsFor, view, withQuery } from './shared.mjs';

const WIDE = new Set(['vorschau', 'welten', 'piloten', 'einstiege', 'faehigkeiten']);
const NOTHING = {
  vorschau: 'Noch keine Aufnahmen aus der laufenden Entwicklung synchronisiert.',
  figuren: 'Noch keine Figuren synchronisiert.',
  welten: 'Noch keine Welten synchronisiert.',
  piloten: 'Noch keine Piloten synchronisiert.',
  einstiege: 'Noch keine Einstiege synchronisiert.',
  waffen: 'Noch keine Waffen synchronisiert.',
  ausruestung: 'Zu Anzügen, Formen und Geräten gibt es noch keine Inhalte.',
  faehigkeiten: 'Zu Fähigkeiten und Effekten gibt es noch keine Inhalte.',
};

const families = (items) => {
  const out = new Map();
  for (const item of items) {
    const name = item.data.family || 'Ohne Zuordnung';
    if (!out.has(name)) out.set(name, []);
    out.get(name).push(item);
  }
  return out;
};

// Every single entry of a section, however deep it lies. Entries that only hold others together become links.
const single = (item) => item.kind === 'eintrag' && !item.data.collection;

export const contents = view((ctx) => ({
  title: 'Inhalte', active: '/inhalte',
  body: h`<div class="stueck-kopf"><h1>Inhalte</h1><p class="leise">Dreizehn Bereiche. Jeder hat seine Farbe und seine Kante, daran erkennst du ihn überall wieder.</p></div>
<ul class="schicht-liste">${Object.entries(SECTIONS).map(([name, s], i) => {
    const all = name === 'medien' ? ctx.lib.items.filter((x) => ['bild', 'video'].includes(x.kind)) : name === 'vergleiche' ? ctx.lib.items.filter((x) => x.kind === 'vergleich') : ctx.lib.section(name);
    const entries = all.filter(single);
    const top = ['medien', 'vergleiche'].includes(name) ? all : entries.length > 1 && name !== 'dokumente' && name !== 'qualitaet' && name !== 'builds' ? entries : all.filter((x) => !x.parent);
    return h`<li><a class="schicht z${13 - i}" href="/${name}" data-welt="${name}">${icon(name)}<div><b>${s.title}</b><small>${top.length ? s.text : 'Noch leer'}</small></div><span class="schicht-n">${top.length || ''}</span></a></li>`;
  })}</ul>`,
}));

export const section = (name) => view(async (ctx) => {
  const { lib, query } = ctx;
  const all = lib.section(name).filter((i) => !i.parent || !lib.get(i.parent));
  const entries = lib.section(name).filter(single).map((i) => dressed(lib, i));
  const collections = lib.section(name).filter((i) => i.kind === 'eintrag' && i.data.collection);
  const holder = (title) => collections.find((c) => c.parent && c.data.family === title);
  const sheets = all.filter((i) => ['bild', 'video'].includes(i.kind));
  const others = all.filter((i) => !['eintrag', 'bild', 'video'].includes(i.kind));
  const groups = families(entries);
  const family = query.get('familie');
  const stage = STAGES[query.get('stand')] ? query.get('stand') : null;
  const filter = narrow(ctx, entries);
  const shown = entries.filter((i) => filter.fits(i) && (!family || (i.data.family || 'Ohne Zuordnung') === family) && (!stage || i.stage === stage));
  const stages = Object.keys(STAGES).filter((s) => entries.some((i) => i.stage === s));
  const compared = name === 'einstiege' ? entries : [];
  const urls = await urlsFor(ctx, [...shown, ...sheets, ...compared.flatMap((i) => below(lib, i))]);
  const wide = WIDE.has(name);
  const note = (i) => (i.data.size_m ? h`<span class="leise">${meters(i.data.size_m)}</span>` : null);

  return {
    title: SECTIONS[name].title, active: name, world: name,
    js: name === 'einstiege' ? ['pruefen.js'] : [],
    body: h`${plate(name)}
${!all.length && empty(NOTHING[name] ?? 'In diesem Bereich gibt es noch nichts.', { more: h`<a class="knopf" href="/inhalte">Andere Bereiche</a>` })}
${entries.length > 8 && searchBox(`${SECTIONS[name].title} filtern`)}
${groups.size > 1 && chips([{ href: withQuery(ctx, { familie: null }), text: 'Alle', on: !family, n: entries.length },
    ...[...groups].map(([text, list]) => ({ href: withQuery(ctx, { familie: text }), text, on: family === text, n: list.length }))], 'Gruppen')}
${stages.length > 1 && chips([{ href: withQuery(ctx, { stand: null }), text: 'Jeder Stand', on: !stage },
    ...stages.map((s) => ({ href: withQuery(ctx, { stand: s }), text: STAGES[s], on: stage === s, n: entries.filter((i) => i.stage === s).length }))], 'Umsetzungsstand')}
${filter.box}
${entries.length > 0 && !shown.length && h`<p class="leise">Dazu passt gerade nichts.</p>`}
${name === 'piloten' ? pilots(ctx, shown, urls)
    : groups.size > 1 || [...groups.keys()].some(holder) ? [...families(shown)].map(([title, list], g) => h`<section data-gruppe>${heading(title, holder(title) ? { href: `/i/${holder(title).id}`, more: 'Zur Familie' } : undefined)}${cardsWith(list, urls, wide, note, g ? 0 : 4)}</section>`)
      : shown.length > 0 && cardsWith(shown, urls, wide, note, 4)}
${compared.length > 1 && compare(ctx, compared, urls)}
${collections.some((c) => !c.parent) && !family && !stage && !filter.version && !filter.status && h`<section>${heading('Sammlungen')}<ul class="liste">${collections.filter((c) => !c.parent).map((i) => row(i))}</ul></section>`}
${sheets.length > 0 && h`<section>${heading('Bögen und Übersichten')}${cards(sheets, urls, { fit: true, className: 'gross' })}</section>`}
${others.length > 0 && h`<section>${heading('Dazu gehört')}<ul class="liste">${others.map((i) => row(i))}</ul></section>`}`,
  };
});

const cardsWith = (list, urls, wide, note, first) => cards(list, urls, { note, first, className: wide ? 'breit' : '' });

export const row = (item, side = null) => h`<li><a class="zeile" href="/i/${item.id}" data-welt="${item.section}">${icon(item.kind === 'problem' ? 'warnung' : item.section)}<div><b>${item.title}</b>${item.summary && h`<small>${item.summary.slice(0, 160)}${item.summary.length > 160 && ' …'}</small>`}</div>${side ?? statusLabel(item.state.status, { short: true })}</a></li>`;

function pilots(ctx, list, urls) {
  return h`<div class="gitter breit">${list.map((item) => {
    const facts = (item.data.facts ?? []).slice(0, 3);
    return h`<article class="karte" data-id="${item.id}" data-rev="${item.rev}" data-welt="piloten">
<a class="karte-bild${pictureOf(item) ? '' : ' ohne'}" href="/i/${item.id}" aria-label="${item.title}">${image(item, urls) ?? h`<span class="karte-zeichen">${icon('piloten')}</span>`}</a>
<div class="karte-fuss"><a class="karte-titel" href="/i/${item.id}" tabindex="-1">${item.data.code && h`<span class="code">${item.data.code}</span> `}${item.title}</a>
${item.summary && h`<p class="leise">${item.summary}</p>`}
${facts.length > 0 && h`<p class="leise">${facts.map((f) => `${f.name}: ${f.value}`.replace(/([^.!?])$/, '$1.')).join(' ')}</p>`}
<div class="karte-zeile">${stageLabel(item.stage)}${statusLabel(item.state.status)}</div></div></article>`;
  })}</div>`;
}

// All entries in one table, and two of them side by side.
function compare(ctx, list, urls) {
  const { lib, query } = ctx;
  const names = [...new Set(list.flatMap((i) => (i.data.compare ?? []).map((c) => c.name)))];
  const value = (item, name) => (item.data.compare ?? []).find((c) => c.name === name)?.value ?? 'nicht angegeben';
  const pick = (name, or) => list.find((i) => i.id === query.get(name)) ?? list[or];
  const [a, b] = [pick('a', 0), pick('b', 1)];
  const [pa, pb] = [a, b].map((item) => [item, ...below(lib, item)].filter((i) => pictureOf(i)));
  const head = (item) => h`<div><h3>${item.data.code && h`<span class="code">${item.data.code}</span> `}<a href="/i/${item.id}">${item.title}</a></h3>${item.summary && h`<p class="leise">${item.summary}</p>`}</div>`;
  const select = (name, on) => h`<label class="feld">${name === 'a' ? 'Links' : 'Rechts'}<select name="${name}" data-sofort>${list.map((i) => h`<option value="${i.id}"${i === on && h` selected`}>${i.title}</option>`)}</select></label>`;
  return h`<section id="gegenueber">${heading('Zwei nebeneinander')}
<form action="/einstiege#gegenueber"><div class="doppel">${select('a', a)}${select('b', b)}</div><button class="knopf klein" type="submit" data-nur-ohne-skript>Vergleichen</button></form>
<div class="doppel">${head(a)}${head(b)}</div>
${names.length > 0 && h`<table class="doppel-werte"><tbody>${names.map((name) => h`<tr><th scope="row" colspan="2">${name}</th></tr><tr><td>${value(a, name)}</td><td>${value(b, name)}</td></tr>`)}</tbody></table>`}
<div class="doppel absatz">${Array.from({ length: Math.max(pa.length, pb.length) }, (_, i) => [pa[i], pb[i]].map((p) => (p ? card(p, urls, { fit: true }) : h`<div></div>`)))}</div></section>
${names.length > 0 && h`<section>${heading('Alle auf einen Blick')}${table(['', ...list.map((i) => ({ text: i.title }))], names.map((name) => [name, ...list.map((i) => value(i, name))]), { caption: `${count(list.length, 'Einstieg', 'Einstiege')} im Vergleich` })}</section>`}`;
}

