// The list of what waits, and the way through it with one thumb: one item per screen.
import { h } from '../html.mjs';
import { html } from '../http.mjs';
import { count, date } from '../format.mjs';
import { cards, chips, dataBlock, empty, icon, image, originLabel, pictureOf, stageLabel, statusLabel } from '../layout.mjs';
import { KINDS, SECTIONS } from '../words.mjs';
import { STATUS } from '../status.mjs';
import { videoTag } from './parts.mjs';
import { reviewBar, reviewForm } from './item.mjs';
import { row } from './sections.mjs';
import { dressed, judgeable, narrow, queue, urlsFor, view, withQuery } from './shared.mjs';

function selected(ctx) {
  const { lib, query } = ctx;
  const section = SECTIONS[query.get('bereich')] ? query.get('bereich') : null;
  const status = STATUS[query.get('stand')] ? query.get('stand') : null;
  // Without a filter only what needs the owner, with one everything that can be judged and has this status.
  const waits = queue(lib, status ? judgeable : undefined);
  const filter = narrow(ctx, status ? lib.items.filter((i) => i.state.status === status) : waits, { status: false });
  return { section, status, version: filter.version, filter, list: waits.filter((i) => filter.fits(i) && (!section || i.section === section) && (!status || i.state.status === status)) };
}

const suffix = ({ section, status, version }, more = {}) => {
  const query = new URLSearchParams({ ...(section && { bereich: section }), ...(status && { stand: status }), ...(version && { version }), ...more }).toString();
  return query ? `?${query}` : '';
};

export const approvals = view(async (ctx) => {
  const { lib } = ctx;
  const all = queue(lib);
  const every = queue(lib, judgeable);
  const pick = selected(ctx);
  const done = lib.items.filter((i) => !i.state.derived && ['freigegeben', 'abgelehnt', 'ueberarbeitung'].includes(i.state.status))
    .sort((a, b) => Date.parse(b.state.review.created_at) - Date.parse(a.state.review.created_at));
  const settled = ['freigegeben', 'abgelehnt', 'ueberarbeitung'].includes(pick.status);
  const list = settled ? done.filter((i) => i.state.status === pick.status && pick.filter.fits(i) && (!pick.section || i.section === pick.section)) : pick.list;
  const shown = list.slice(0, 120).map((i) => dressed(lib, i));
  const urls = await urlsFor(ctx, shown);
  const seen = shown.filter((i) => pictureOf(i));
  const asked = shown.filter((i) => !pictureOf(i) && i.data.decide).map((i) => ({ ...i, summary: i.data.decide }));
  const bare = shown.filter((i) => !pictureOf(i) && !i.data.decide);
  const amount = (s) => (['freigegeben', 'abgelehnt', 'ueberarbeitung'].includes(s) ? done : every).filter((i) => i.state.status === s && pick.filter.fits(i) && (!pick.section || i.section === pick.section)).length;
  const sections = Object.keys(SECTIONS).filter((s) => (settled ? done : pick.status ? every : all).some((i) => i.section === s));
  return {
    title: 'Freigaben', active: '/freigaben',
    body: h`<div class="stueck-kopf"><h1>Freigaben</h1><p class="leise">Jede Beurteilung gilt für genau eine Fassung.</p></div>
${pick.list.length > 0 && !settled && h`<a class="wartet" href="/freigaben/einzeln${suffix(pick)}">${icon('freigegeben')}<div><b>Der Reihe nach durchgehen</b><span>${count(pick.list.length, 'Inhalt', 'Inhalte')}, einer je Bildschirm</span></div>${icon('rechts')}</a>`}
${chips([{ href: withQuery(ctx, { stand: null }), text: 'Wartet', on: !pick.status, n: all.filter((i) => pick.filter.fits(i) && (!pick.section || i.section === pick.section)).length },
    ...['ueberarbeitet', 'offen', 'neu', 'in_pruefung', 'ueberarbeitung', 'freigegeben', 'abgelehnt'].map((s) => ({ href: withQuery(ctx, { stand: s }), text: STATUS[s], on: pick.status === s, n: amount(s) }))], 'Stand')}
${sections.length > 1 && chips([{ href: withQuery(ctx, { bereich: null }), text: 'Alle Bereiche', on: !pick.section }, ...sections.map((s) => ({ href: withQuery(ctx, { bereich: s }), text: SECTIONS[s].title, on: pick.section === s }))], 'Bereich')}
${pick.filter.box}
${shown.length ? h`${asked.length > 0 && h`<ul class="liste absatz">${asked.map((i) => row(i))}</ul>`}${seen.length > 0 && h`<div class="absatz">${cards(seen, urls, { fit: true, note: (i) => h`<span class="leise">${i.data.decide ?? KINDS[i.kind]}</span>` })}</div>`}${bare.length > 0 && h`<ul class="liste absatz">${bare.map((i) => row(i))}</ul>`}${list.length > shown.length && h`<p class="leise absatz">Und ${list.length - shown.length} weitere.</p>`}`
    : empty(settled ? 'Hier ist noch nichts.' : all.length ? 'In dieser Auswahl wartet nichts.' : 'Gerade wartet nichts auf dich.')}`,
  };
});

export const single = view(async (ctx) => {
  const { lib, query } = ctx;
  const pick = selected(ctx);
  const seen = (query.get('nach') ?? '').split(',').filter(Boolean);
  // "nach" names what was looked at in this round, so that skipping something does not bring it back at once.
  const rest = pick.list.filter((i) => !seen.includes(i.id));
  const now = (query.has('i') && lib.get(query.get('i'))) || rest[0];
  const total = pick.list.length;
  const next = (id) => `/freigaben/einzeln${suffix(pick, { nach: [...seen, id].slice(-60).join(',') })}`;

  if (!now) {
    const body = h`<div class="einzeln-karte" data-ende><div class="einzeln-bild"><div class="leer"><p>${total ? 'Du bist einmal durch. Übersprungenes wartet weiter auf dich.' : 'Alles beurteilt. Gerade wartet nichts auf dich.'}</p>${total > 0 && h`<a class="knopf" href="/freigaben/einzeln${suffix(pick)}">Noch einmal durchgehen</a> `}<a class="knopf haupt" href="/freigaben">Zur Liste</a></div></div></div>`;
    if (query.has('teil')) return html(ctx, body);
    return { title: 'Freigaben', active: '/freigaben', main: 'einzeln', body, back: { href: '/freigaben', text: 'Freigaben' }, js: ['pruefen.js'] };
  }
  const item = dressed(lib, now);
  const urls = { ...(await urlsFor(ctx, [item], 'view', 'poster')), ...(item.files.video ? await ctx.library.urls([item.files.video.path]) : {}) };
  const wish = now.state.status === 'ueberarbeitet' ? now.reviews.findLast((r) => r.status === 'ueberarbeitung' && r.rev < now.rev) : null;
  const picture = item.files.video ? videoTag(item, urls) : pictureOf(item, 'view') ? h`<a href="/i/${now.id}" data-schau>${image(item, urls, { role: 'view', eager: true })}</a>` : h`<a class="ohne" href="/i/${now.id}" data-welt="${now.section}">${icon(now.section)}</a>`;
  const body = h`<div class="einzeln-karte karte" data-id="${now.id}" data-rev="${now.rev}" data-weiter="${next(now.id)}" data-fest>
<div class="einzeln-bild"><div class="einzeln-oben">${originLabel(item.origin)}<span class="schild">noch ${rest.length || 1}</span></div>${picture}
<div class="wisch gut" aria-hidden="true"><span>${icon('freigegeben')}Freigeben</span></div><div class="wisch spaeter" aria-hidden="true"><span>${icon('rechts')}Weiter</span></div></div>
<div class="einzeln-text"><h1><a href="/i/${now.id}">${now.title}</a></h1>
<div class="karte-zeile">${statusLabel(now.state.status)}<span class="leise">${KINDS[now.kind]}, Fassung ${now.rev}</span>${stageLabel(now.stage)}</div>
${wish && h`<p><b>Dein Wunsch vom ${date(wish.created_at)}:</b> ${wish.text ?? 'ohne Text'}</p>`}
${now.data.decide && h`<p class="frage">${now.data.decide}</p>`}
${now.revs.at(-1)?.note && h`<p>${now.revs.at(-1).note}</p>`}
${now.summary && h`<p>${now.summary}</p>`}
<p class="knopf-reihe"><a class="knopf klein" href="${next(now.id)}" data-weiter-knopf>${icon('rechts')}Überspringen</a>${now.rev > 1 && h`<a class="knopf klein" href="/i/${now.id}/fassungen">${icon('vergleiche')}Mit Fassung ${now.rev - 1} vergleichen</a>`}</p></div>
<div hidden>${reviewForm(now, { next: next(now.id) })}</div>
${dataBlock('stueck', { id: now.id, rev: now.rev, title: now.title, favorit: now.favorit, spaeter: now.spaeter, status: now.state.status })}</div>`;
  // The script asks only for the next card.
  if (query.has('teil')) return html(ctx, h`${body}${reviewBar(now)}`);
  return { title: 'Freigaben', active: '/freigaben', main: 'einzeln', body, bar: reviewBar(now), back: { href: '/freigaben', text: 'Freigaben' }, js: ['pruefen.js', 'film.js'] };
});

