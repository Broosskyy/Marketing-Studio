import { h } from '../html.mjs';
import { compareVersions, count, dateShort } from '../format.mjs';
import { cards, chips, empty, icon, plate, pictureOf } from '../layout.mjs';
import { KINDS, ORIGINS, SECTIONS } from '../words.mjs';
import { STATUS } from '../status.mjs';
import { searchBox, urlsFor, view, withQuery } from './shared.mjs';

const PER_PAGE = 150;
const TIMES = { besuch: 'Seit dem letzten Besuch', heute: 'Heute', woche: 'Letzte 7 Tage', monat: 'Letzte 30 Tage' };

export const media = view(async (ctx) => {
  const { lib, query, visit, now } = ctx;
  const all = lib.items.filter((i) => ['bild', 'video'].includes(i.kind));
  const want = (name, allowed) => (Object.hasOwn(allowed, query.get(name) ?? '') ? query.get(name) : null);
  const kind = want('art', { bild: 1, video: 1 });
  const origin = want('herkunft', ORIGINS);
  const section = want('bereich', SECTIONS);
  const status = want('stand', STATUS);
  const time = want('zeit', TIMES);
  const mark = want('liste', { favorit: 1, spaeter: 1 });
  const version = query.get('version');
  const from = time === 'besuch' ? Date.parse(visit.before ?? 0) || 0
    : time === 'heute' ? new Date(now).setHours(0, 0, 0, 0) : time === 'woche' ? now - 7 * 864e5 : time === 'monat' ? now - 30 * 864e5 : null;
  const when = (i) => Date.parse(i.captured_at ?? i.revised_at);
  const shown = all.filter((i) => (!kind || i.kind === kind) && (!origin || i.origin === origin) && (!section || i.section === section)
    && (!status || i.state.status === status) && (!version || i.version === version) && (!mark || i[mark])
    && (from === null || Date.parse(i.revised_at) > from));
  const oldest = query.get('folge') === 'alt';
  shown.sort((a, b) => (oldest ? when(a) - when(b) : when(b) - when(a)) || a.id.localeCompare(b.id));
  const start = Math.max(0, Number.parseInt(query.get('ab') ?? '0', 10) || 0);
  const part = shown.slice(start, start + PER_PAGE);
  const urls = await urlsFor(ctx, part);
  const versions = [...new Set(all.map((i) => i.version).filter(Boolean))].sort(compareVersions).reverse();
  const used = [origin, section, status, time, version, oldest].filter(Boolean).length;
  const option = (value, text, on) => h`<option value="${value}"${on && h` selected`}>${text}</option>`;
  const pick = (name, label, entries, on) => h`<label>${label}<select name="${name}" data-sofort>${option('', 'Alle', !on)}${entries.map(([v, t]) => option(v, t, v === on))}</select></label>`;

  return {
    title: 'Bilder und Videos', active: 'medien', world: 'medien',
    body: h`${plate('medien', { text: all.length ? count(all.length, 'Aufnahme', 'Aufnahmen') : 'Noch leer' })}
${!all.length ? empty('Noch keine Bilder oder Videos synchronisiert.') : h`
${chips([{ href: withQuery(ctx, { art: null, liste: null, ab: null }), text: 'Alle', on: !kind && !mark },
    { href: withQuery(ctx, { art: 'bild', ab: null }), text: 'Bilder', on: kind === 'bild', n: all.filter((i) => i.kind === 'bild').length },
    { href: withQuery(ctx, { art: 'video', ab: null }), text: 'Videos', on: kind === 'video', n: all.filter((i) => i.kind === 'video').length },
    { href: withQuery(ctx, { liste: 'favorit', ab: null }), text: 'Favoriten', on: mark === 'favorit', n: all.filter((i) => i.favorit).length },
    { href: withQuery(ctx, { liste: 'spaeter', ab: null }), text: 'Später prüfen', on: mark === 'spaeter', n: all.filter((i) => i.spaeter).length }], 'Art')}
<details class="filter"${used > 0 && h` open`}><summary>${icon('filter')}Filter${used > 0 && h` <span class="zahl-leise">${used} aktiv</span>`}<span class="runter">${icon('runter')}</span></summary>
<form action="/medien">${kind && h`<input type="hidden" name="art" value="${kind}">`}${mark && h`<input type="hidden" name="liste" value="${mark}">`}
${pick('version', 'Version', versions.map((v) => [v, v]), version)}
${pick('herkunft', 'Herkunft', Object.entries(ORIGINS).filter(([o]) => all.some((i) => i.origin === o)), origin)}
${pick('bereich', 'Bereich', Object.entries(SECTIONS).filter(([s]) => all.some((i) => i.section === s)).map(([s, v]) => [s, v.title]), section)}
${pick('stand', 'Freigabe', Object.entries(STATUS), status)}
${pick('zeit', 'Zeitraum', Object.entries(TIMES).filter(([t]) => t !== 'besuch' || visit.before), time)}
<label>Reihenfolge<select name="folge" data-sofort>${option('', 'Neueste zuerst', !oldest)}${option('alt', 'Älteste zuerst', oldest)}</select></label>
<button class="knopf klein" type="submit">Anwenden</button>${used > 0 && h`<a class="knopf klein" href="/medien">Alles zurücksetzen</a>`}</form></details>
${searchBox('In dieser Auswahl filtern')}
${shown.length ? h`<p class="leise">${count(shown.length, 'Treffer', 'Treffer')}${shown.length > PER_PAGE && `, ${start + 1} bis ${start + part.length}`}. Aufgenommen ${dateShort(new Date(when(part.at(-1))).toISOString())} bis ${dateShort(new Date(when(part.at(0))).toISOString())}.</p>
<div class="absatz">${cards(part, urls, { fit: true, first: 4 })}</div>` : empty('Dazu passt keine Aufnahme.', { more: h`<a class="knopf" href="/medien">Filter zurücksetzen</a>` })}
<div class="knopf-reihe">${start > 0 && h`<a class="knopf" href="${withQuery(ctx, { ab: start - PER_PAGE > 0 ? start - PER_PAGE : null })}">${icon('links')}Vorherige</a>`}
${start + PER_PAGE < shown.length && h`<a class="knopf" href="${withQuery(ctx, { ab: start + PER_PAGE })}">Nächste ${Math.min(PER_PAGE, shown.length - start - PER_PAGE)}${icon('rechts')}</a>`}</div>`}`,
  };
});

// What the viewer needs for a few items, asked for when somebody looks at them.
export async function viewerData(ctx) {
  const lib = await ctx.library.read(ctx.settings.stamp ?? null);
  const items = (ctx.query.get('ids') ?? '').split(',').slice(0, 24).map((id) => lib.get(id)).filter((i) => i && (pictureOf(i, 'view') || i.files.video));
  const paths = items.flatMap((i) => ['view', 'full', 'video', 'poster', 'thumb'].map((r) => i.files[r]?.path)).filter(Boolean);
  const urls = await ctx.library.urls(paths);
  const file = (item, role) => {
    const f = item.files[role];
    return f && urls[f.path] ? { url: urls[f.path], type: f.type, bytes: f.bytes, w: f.w, h: f.h, seconds: f.seconds, fps: f.fps, audio: f.audio } : null;
  };
  return Response.json(items.map((i) => ({
    id: i.id, rev: i.rev, title: i.title, kind: KINDS[i.kind], origin: ORIGINS[i.origin] ?? null, status: i.state.status, statusText: STATUS[i.state.status],
    version: i.version, page: `/i/${i.id}`, thumb: file(i, 'thumb'), view: file(i, 'view'), full: file(i, 'full'), video: file(i, 'video'), poster: file(i, 'poster'),
  })), { headers: { 'cache-control': 'private, no-store', 'x-content-type-options': 'nosniff' } });
}
