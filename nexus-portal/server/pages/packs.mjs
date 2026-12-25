// Review packs as the owner sees them: make, copy, share, revoke.
import { h } from '../html.mjs';
import { HttpError, readForm, redirect, json } from '../http.mjs';
import { secretText } from '../auth.mjs';
import { ago, count, date, number, time } from '../format.mjs';
import { card, dataBlock, empty, heading, icon } from '../layout.mjs';
import { KINDS, MATURITIES, ORIGINS, STAGES } from '../words.mjs';
import { ID } from '../sync.mjs';
import { below, dressed, picturesIn, urlsFor, view } from './shared.mjs';

export const TOKEN = /^[A-Za-z0-9_-]{22}$/;
const MOST = 200;
const TERMS = { nie: 'Kein Ablauf', 1: '1 Tag', 7: '7 Tage', 30: '30 Tage', tag: 'Eigenes Datum' };

export const packState = (pack, now) => (pack.revoked_at ? 'widerrufen' : pack.expires_at && Date.parse(pack.expires_at) <= now ? 'abgelaufen' : 'gueltig');
const STATE = { gueltig: 'Gültig', widerrufen: 'Widerrufen', abgelaufen: 'Abgelaufen' };
const stateLabel = (state) => h`<span class="schild${state === 'gueltig' ? ' h-spielbild' : ''}">${icon(state === 'gueltig' ? 'link' : state === 'abgelaufen' ? 'uhr' : 'zu')}${STATE[state]}</span>`;

const listOf = (text) => [text ?? []].flat().flatMap((t) => String(t).split(',')).map((t) => t.trim()).filter((t) => ID.test(t));

// What belongs to a chosen content: both sides of a comparison, pictures in a report, everything below an entry.
async function companions(ctx, lib, items) {
  const chosen = new Set(items.map((i) => i.id));
  const needed = new Map();
  const useful = new Map();
  const bodies = items.some((i) => i.kind === 'dokument') ? await ctx.library.texts(ctx.settings.stamp ?? null) : new Map();
  const add = (map, item, owner) => { if (item && !chosen.has(item.id) && !needed.has(item.id) && !useful.has(item.id)) map.set(item.id, { item, owner }); };
  const pairs = (item, owner) => (item.data.pairs ?? []).forEach((p) => { add(needed, lib.get(p?.before), owner); add(needed, lib.get(p?.after), owner); });
  for (const item of items) if (item.kind === 'vergleich') pairs(item, item.id);
  for (const item of items) {
    if (item.kind === 'dokument') picturesIn(lib, item, bodies.get(item.id)).forEach((p) => add(useful, p, item.id));
    for (const child of below(lib, item)) add(useful, child, item.id);
  }
  return { needed: [...needed.values()], useful: [...useful.values()] };
}

export function packSummary(ctx, pack, items) {
  const link = `${ctx.origin}/s/${pack.token}`;
  return [
    `Nexus Ascension: ${pack.title}`, pack.text, '',
    `${count(items.length, 'Inhalt', 'Inhalte')}${pack.expires_at ? `, gültig bis ${date(pack.expires_at)}` : ''}`,
    `Ansehen: ${link}`, `Als Text für KI-Assistenten: ${link}.md`, `Schlichte Seite mit großen Bildern: ${link}/einfach`, '',
    ...items.map((i, n) => `${n + 1}. ${i.title} (${[KINDS[i.kind], ORIGINS[i.origin], STAGES[i.stage], MATURITIES[i.maturity], i.version && `Version ${i.version}`].filter(Boolean).join(', ')})${i.summary ? `: ${i.summary}` : ''}`),
  ].filter((l) => l !== null && l !== undefined).join('\n');
}

export const packs = view(async (ctx) => {
  const list = await ctx.store.select('np_packs', { order: ['-created_at'] });
  const state = (p) => packState(p, ctx.now);
  const line = (p) => h`<div class="eintrag-zeile"><div><b><a href="/pakete/${p.token}">${p.title}</a></b><small>${count(p.items.length, 'Inhalt', 'Inhalte')}, angelegt ${ago(p.created_at, ctx.now)}. ${p.opened ? `${number(p.opened)} mal geöffnet, zuletzt ${ago(p.last_opened, ctx.now)}` : 'Noch nicht geöffnet'}. ${p.expires_at ? `Gültig bis ${time(p.expires_at)}` : 'Ohne Ablauf'}.</small></div>${stateLabel(state(p))}${state(p) === 'gueltig' && h`<button class="knopf klein" type="button" data-kopieren="${ctx.origin}/s/${p.token}" data-nur-skript hidden>${icon('kopieren')}Link</button>`}</div>`;
  const good = list.filter((p) => state(p) === 'gueltig');
  const past = list.filter((p) => state(p) !== 'gueltig');
  return {
    title: 'Pakete', active: '/pakete',
    body: h`<div class="stueck-kopf"><h1>Pakete</h1><p class="lang">Ein Paket macht ausgewählte Fassungen über einen einzigen Link sichtbar, auch für Menschen und KI-Assistenten ohne Zugang. Alles andere bleibt verschlossen.</p>
<div class="knopf-reihe"><a class="knopf haupt" href="/pakete/neu">${icon('plus')}Neues Paket</a></div></div>
${good.map(line)}
${!list.length && empty('Noch kein Paket angelegt. In jeder Galerie kannst du Bilder lange drücken, mehrere auswählen und daraus ein Paket machen.')}
${past.length > 0 && h`<details class="falten absatz"><summary>Nicht mehr gültig <span class="zahl-leise">${past.length}</span>${icon('runter')}</summary>${past.map(line)}</details>`}`,
  };
});

export const newPack = view(async (ctx) => {
  const { lib, query } = ctx;
  const items = [...new Set(listOf(query.get('items')))].map((id) => lib.get(id)).filter(Boolean).slice(0, MOST);
  const { needed, useful } = await companions(ctx, lib, items);
  const offer = items.length ? items : lib.newest(lib.items.filter((i) => i.kind !== 'problem')).slice(0, 60);
  const shown = offer.map((i) => dressed(lib, i));
  const urls = await urlsFor(ctx, shown);
  const title = items.length === 1 ? items[0].title : '';
  return {
    title: 'Neues Paket', active: '/pakete', back: { href: '/pakete', text: 'Pakete' },
    body: h`<div class="stueck-kopf"><h1>Neues Paket</h1><p class="leise">${items.length ? `${count(items.length, 'Inhalt', 'Inhalte')} ausgewählt` : 'Wähle unten aus, was hinein soll. Am schnellsten geht es, wenn du in einer Galerie ein Bild lange drückst.'}</p></div>
<form method="post" action="/aktion/paket">
<div class="schmal-form"><div class="feld"><label for="titel">Titel</label><input id="titel" type="text" name="title" value="${title}" required maxlength="200" autocomplete="off"></div>
<div class="feld"><label for="text">Worum geht es? Was soll beurteilt werden?</label><textarea id="text" name="text" maxlength="4000"></textarea></div>
<fieldset class="feld"><legend>Gültig</legend><div class="wahl-reihe">${Object.entries(TERMS).map(([value, text]) => h`<label class="wahl"><input type="radio" name="ablauf" value="${value}"${value === '7' && h` checked`}>${text}</label>`)}</div>
<label class="feld">Bis einschließlich (nur bei eigenem Datum)<input type="date" name="tag" min="${new Date(ctx.now).toISOString().slice(0, 10)}"></label></fieldset>
${needed.length > 0 && h`<p class="leise absatz">Beide Seiten der Vergleiche kommen mit hinein: ${count(needed.length, 'weiterer Inhalt', 'weitere Inhalte')}.</p>`}
${useful.length > 0 && h`<label class="wahl absatz"><input type="checkbox" name="dazu" value="1" checked>Zugehöriges mitnehmen: ${count(useful.length, 'weiterer Inhalt', 'weitere Inhalte')} (Bilder in Dokumenten, Ansichten unter Einträgen)</label>`}</div>
<div class="gitter absatz">${shown.map((i) => h`<label class="wahl-karte">${card(i, urls)}<span class="wahl"><input type="checkbox" name="items" value="${i.id}"${items.length > 0 && h` checked`}>${items.length ? 'Im Paket' : 'Auswählen'}</span></label>`)}</div>
<div class="knopf-reihe"><button class="knopf haupt" type="submit">${icon('pakete')}Link erstellen</button></div></form>`,
  };
});

export async function createPack(ctx) {
  const form = await readForm(ctx.request);
  const lib = await ctx.library.read(ctx.settings.stamp ?? null);
  const items = [...new Set(listOf(form.items))].map((id) => lib.get(id)).filter(Boolean);
  if (!items.length) throw new HttpError(400, 'Wähle mindestens einen Inhalt aus.');
  const title = String(form.title ?? '').trim().slice(0, 200);
  if (!title) throw new HttpError(400, 'Das Paket braucht einen Titel.');
  const term = Object.hasOwn(TERMS, form.ablauf ?? '') ? form.ablauf : '7';
  let expires = null;
  if (term === 'tag') {
    // The end of the chosen day in Germany; 22 or 23 o'clock UTC, one hour more or less does no harm.
    expires = Date.parse(`${form.tag}T22:59:59Z`);
    if (!Number.isFinite(expires) || expires <= ctx.now) throw new HttpError(400, 'Das Datum liegt nicht in der Zukunft.');
  } else if (term !== 'nie') expires = ctx.now + Number(term) * 86_400_000;
  const { needed, useful } = await companions(ctx, lib, items);
  const more = [...needed, ...(form.dazu ? useful : [])];
  const chosen = [...items.map((i) => ({ item: i.id, rev: i.rev })), ...more.map(({ item, owner }) => ({ item: item.id, rev: item.rev, for: owner }))];
  if (chosen.length > MOST) throw new HttpError(400, `Ein Paket fasst höchstens ${MOST} Inhalte, das wären ${chosen.length}.`);
  const token = secretText(16);
  await ctx.store.insert('np_packs', [{
    token, title, text: String(form.text ?? '').trim().slice(0, 4000) || null, items: chosen, created_at: new Date(ctx.now).toISOString(),
    expires_at: expires ? new Date(expires).toISOString() : null, revoked_at: null, opened: 0, last_opened: null,
  }]);
  const link = `${ctx.origin}/s/${token}`;
  if ((ctx.request.headers.get('accept') ?? '').startsWith('application/json')) return json({ token, link, page: `/pakete/${token}` });
  return redirect(`/pakete/${token}?neu=1`);
}

async function load(ctx, token) {
  const [pack] = TOKEN.test(token ?? '') ? await ctx.store.select('np_packs', { where: { token } }) : [];
  if (!pack) throw new HttpError(404, 'Dieses Paket gibt es nicht.');
  return pack;
}

export const packPage = view(async (ctx) => {
  const { lib } = ctx;
  const pack = await load(ctx, ctx.params.token);
  const state = packState(pack, ctx.now);
  const link = `${ctx.origin}/s/${pack.token}`;
  const items = pack.items.map((p) => ({ ...p, now: lib.get(p.item) }));
  const there = items.filter((p) => p.now);
  const main = there.filter((p) => !p.for);
  const shown = there.map((p) => dressed(lib, p.now));
  const urls = await urlsFor(ctx, shown);
  const newer = there.filter((p) => p.now.rev > p.rev).length;
  const text = packSummary(ctx, pack, main.map((p) => p.now));
  return {
    title: pack.title, active: '/pakete', back: { href: '/pakete', text: 'Pakete' },
    body: h`<div class="stueck-kopf"><h1>${pack.title}</h1><div class="schilder">${stateLabel(state)}</div>
${pack.text && h`<p class="lang stimme-text">${pack.text}</p>`}</div>
${state === 'gueltig' ? h`
<div class="feld schmal-form"><label for="link">Link</label><input id="link" type="text" readonly value="${link}" data-alles-markieren></div>
<div class="knopf-reihe"><button class="knopf haupt" type="button" data-kopieren="${link}" data-nur-skript hidden>${icon('kopieren')}Link kopieren</button>
<button class="knopf" type="button" data-link-teilen="${link}" data-titel="${pack.title}" data-nur-skript hidden>${icon('teilen')}Teilen</button>
<button class="knopf" type="button" data-kopieren="${text}" data-nur-skript hidden>${icon('text')}Zusammenfassung kopieren</button>
<a class="knopf" href="${link}" target="_blank" rel="noopener">${icon('extern')}Ansehen</a></div>
<p class="leise absatz">Für ChatGPT: Kopiere den Link oder die Zusammenfassung. Wenn der Assistent die Bilder über den Link nicht laden kann, teile die Bilder selbst: in einer Galerie auswählen, dann „Teilen“.</p>` : h`<p class="meldung">${icon('zu')}<span>Der Link zeigt nichts mehr an.</span></p>`}
<dl class="fakten schmal-form"><dt>Angelegt</dt><dd>${time(pack.created_at)}</dd><dt>Gültig bis</dt><dd>${pack.expires_at ? time(pack.expires_at) : 'ohne Ablauf'}</dd>${pack.revoked_at && h`<dt>Widerrufen</dt><dd>${time(pack.revoked_at)}</dd>`}
<dt>Geöffnet</dt><dd>${number(pack.opened)} mal${pack.last_opened && `, zuletzt ${time(pack.last_opened)}`}. Automatische Vorschauen von Nachrichten-Apps zählen mit.</dd></dl>
${state === 'gueltig' && h`<form method="post" action="/aktion/paket-widerruf" class="knopf-reihe" data-frage="Paket widerrufen? Der Link zeigt dann sofort nichts mehr, und das lässt sich nicht zurücknehmen." data-ja="Widerrufen"><input type="hidden" name="token" value="${pack.token}"><button class="knopf" type="submit">${icon('zu')}Widerrufen</button></form>`}
${heading(`${count(items.length, 'Inhalt', 'Inhalte')} im Paket`)}
${newer > 0 && h`<p class="leise">Das Paket zeigt die Fassungen von damals. Bei ${count(newer, 'Inhalt', 'Inhalten')} gibt es inzwischen eine neuere.</p>`}
${there.length < items.length && h`<p class="leise">${count(items.length - there.length, 'Inhalt wurde', 'Inhalte wurden')} aus dem Portal genommen und ${items.length - there.length === 1 ? 'fehlt' : 'fehlen'} auch im Paket.</p>`}
<div class="reihen absatz">${there.map((p, i) => card(shown[i], urls, { fit: true, note: h`<span class="leise">Fassung ${p.rev}</span>` }))}</div>
${dataBlock('paket', { link, title: pack.title })}`,
  };
});

export async function revokePack(ctx) {
  const form = await readForm(ctx.request);
  const pack = await load(ctx, form.token);
  if (!pack.revoked_at) await ctx.store.update('np_packs', { token: pack.token }, { revoked_at: new Date(ctx.now).toISOString() });
  return redirect(`/pakete/${pack.token}`);
}

